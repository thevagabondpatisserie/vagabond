# -*- coding: utf-8 -*-
"""Hồ sơ thanh toán nhà cung cấp (APP) - lập, duyệt hai cấp, trả tiền, báo NCC.

Anh Việt 13/08/2026: "anh thấy thao tác trên desktop bị rối quá nên mình
làm trên app". Luồng thật ở tiệm:

  Thu mua gom hoá đơn mua đến hạn của MỘT nhà cung cấp thành một hồ sơ
  -> gửi kế toán (FIN) duyệt
  -> gửi giám đốc duyệt
  -> kế toán chuyển tiền
  -> máy dò SePay khớp giao dịch, sinh Payment Entry để clear công nợ
  -> bấm một nút gửi thư báo nhà cung cấp đã thanh toán

Vì sao KHÔNG dùng thẳng Payment Entry của ERPNext làm hồ sơ: Payment Entry
là bút toán chi tiền, nó sinh ra SAU khi đã duyệt. Cái thiếu là khúc TRƯỚC
đó - đề nghị, duyệt hai cấp, và dấu vết ai duyệt lúc nào. Doctype
Vagabond Ho So TT giữ khúc đó; đến lúc trả tiền mới sinh Payment Entry thật.

Ba điều phải giữ:
  1. Một hoá đơn không nằm trong hai hồ sơ còn hiệu lực (chặn ở doctype).
  2. Duyệt phải ĐÚNG THỨ TỰ: kế toán trước, giám đốc sau. Nhảy cóc là mất
     lớp kiểm soát.
  3. Người lập KHÔNG tự duyệt hồ sơ của chính mình.
"""

import base64
import io
import re

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

from vagabond import ten_ho_so as ths
from vagabond import chon_ncc, thu_ncc
from vagabond.bo_loc_luu import chu_loc, dieu_kien, khop_loc, qua, tri
from vagabond.lib import cfg

# Truoc buoc nao thi con go uy nhiem chi ra duoc. Lay tu tra_tien_app de hai
# ben khong bao gio lech nhau.
from vagabond.tra_tien_app import TT_GO_DUOC_UNC as TT_GO_DUOC_UNC_MAN
from vagabond.tra_tien_app import tach_ma as tach_ma_unc

# Bốn vai được đụng tới hồ sơ. Thu mua lập, kế toán duyệt cấp một, giám đốc
# duyệt cấp hai. System Manager có hết vì đó là anh Việt.
#
# Sửa 14/08/2026: trước đây VAI_GD nhận cả "Accounts Manager". Chị Dung mang
# vai đó, mà anh Việt lại vừa cho chị lập hồ sơ được bỏ qua bước FIN, nên
# chị vừa lập vừa duyệt cấp cuối được cho chính tờ mình lập - hai cấp duyệt
# coi như không còn. Giờ cấp giám đốc chỉ nhận vai "AP Giám đốc" (anh Việt
# và Dễ đang giữ), còn "Vagabond Giam doc" trong mã cũ vốn là vai KHÔNG TỒN
# TẠI trên site nên chưa bao giờ khớp với ai.
VAI_LAP = {"Purchase User", "Purchase Manager", "Accounts User", "Accounts Manager", "System Manager"}
VAI_FIN = {"Accounts User", "Accounts Manager", "AP Kiểm soát (FIN)", "System Manager"}
VAI_GD = {"AP Giám đốc", "System Manager"}

# Hop thu gui thu bao thanh toan cho nha cung cap, va hop thu nhan ban sao.
# De o day chu khong go thang trong ham: hai cho dung chung, va doi hop thu
# thi sua mot dong.
EMAIL_THU_MUA = "purchasing@thevagabondpatisserie.com"
EMAIL_KE_TOAN = "account@thevagabondpatisserie.com"
TEN_TIEM = "The Vagabond Pâtisserie"

# Ba loai ho so, khac nhau ca ve chung tu lan ve duong tien:
#   NCC        - cong ty no nha cung cap, tra thang cho ho tu MB
#   Hoan ung HD- Uyen da ung tien OCB mua hang CO hoa don, hang da nhap kho.
#                Gom cac hoa don CON NO lai, cong ty tra cho Uyen mot lan,
#                cong no nha cung cap sach luon (anh Viet chot 13/08/2026)
#   Hoan ung   - khoan le KHONG hoa don: hang test, phat sinh, bao tri.
#                Go tay tung khoan, gan voi giao dich chi ra tu OCB
LOAI_NCC = "NCC"
LOAI_HU_HD = "Hoan ung HD"
LOAI_HU = "Hoan ung"
LOAI_TKCT = "TK cong ty"

# Luong thu nam, KHONG phai mot ban ghi cua bang nay. Phieu tra truoc la mot
# Payment Entry: tien di truoc khi chua co hoa don nao. Man Ho so thanh toan
# van phai bay no ra, vi day la cho nguoi lap di tim no. Xem `tra_truoc.py`.
LOAI_TRA_TRUOC = "Tra truoc"

NHAN_LOAI = {
	LOAI_NCC: "Công nợ nhà cung cấp",
	LOAI_HU_HD: "Hoàn ứng có hoá đơn",
	LOAI_HU: "Hoàn ứng không hoá đơn",
	LOAI_TKCT: "Thanh toán từ TK công ty",
	LOAI_TRA_TRUOC: "Trả trước cho nhà cung cấp",
}

# Bóc tách chi phí lúc quyết toán thuế TNDN: khoản nào có hoá đơn GTGT mang
# tên Vagabond mới được trừ. Ghi ngay lúc lập hồ sơ, cuối năm khỏi ngồi đoán.
CP_HOP_LE = "Chi phi hop le"
CP_KHONG_HOP_LE = "Chi phi khong hop le"
NHAN_CP_THUE = {
	CP_HOP_LE: "Chi phí hợp lệ (có hoá đơn GTGT tên Vagabond)",
	CP_KHONG_HOP_LE: "Chi phí không hợp lệ tính thuế",
}

# Tai khoan quy tam ung OCB. Doc theo tai khoan ke toan 1411 chu khong theo
# ten Bank Account: ten thi ai doi cung duoc, con 1411 la tai khoan so cai
# da chot 04/08/2026 nen no gan nhu khong doi.
TK_QUY_TAM_UNG = "1411"

# Ca NHOM tai khoan tam ung, khong rieng OCB. Ngay 22/08/2026 v279 len that
# thi bang chon tai khoan hoan ung chi hien mot dong OCB, mat ACB, vi ACB nam
# o so cai 1412 chu khong phai 1411. Doi voi cau hoi "day co phai tai khoan
# tam ung khong" thi phai hoi ca nhom 141, con TK_QUY_TAM_UNG chi dung cho
# cho nao that su can dung ACB hay OCB cu the.
TK_NHOM_TAM_UNG = "141"

TT_NHAP = "Nhap"
TT_CHO_FIN = "Cho ke toan"
TT_CHO_GD = "Cho giam doc"
TT_DA_DUYET = "Da duyet"
TT_DA_TRA = "Da thanh toan"
TT_TU_CHOI = "Tu choi"
TT_HUY = "Huy"

# Tên hiển thị trên app. Cất trong mã bằng chữ không dấu để tránh lệ thuộc
# bảng mã của cột Select, còn màn hình thì luôn đọc bảng này.
NHAN = {
	TT_NHAP: "Nháp",
	TT_CHO_FIN: "Chờ kế toán duyệt",
	TT_CHO_GD: "Chờ giám đốc duyệt",
	TT_DA_DUYET: "Đã duyệt, chờ chuyển tiền",
	TT_DA_TRA: "Đã thanh toán",
	TT_TU_CHOI: "Từ chối",
	TT_HUY: "Huỷ",
}
THU_TU = [TT_NHAP, TT_CHO_FIN, TT_CHO_GD, TT_DA_DUYET, TT_DA_TRA, TT_TU_CHOI, TT_HUY]


def loi_hoan_ung_tam_ung(so):
	"""Cau bao khi ho so hoan ung moi bi nhap tru tam ung. THUAN."""
	return (
		"Hồ sơ hoàn ứng không trừ tạm ứng (đang nhập %s đ). Người ứng đã trả "
		"trước toàn bộ tiền hàng từ tài khoản ứng, công ty hoàn đúng số đã chi; "
		"số dư sẵn có của tài khoản ứng hay số đã trả nhà cung cấp không phải "
		"khoản tạm ứng đã trừ. Để 0 rồi lưu lại." % _tien(so)
	)

# Ma ho so: APP.26.08.027 - anh Viet chot 13/08/2026, theo dung dang chung tu
# Uyen dang lap bang Excel (APP.26.08.027) va dang phieu thu tu dong da chay
# trong he (APP-26-08-001). So thu tu chay lai tu 001 moi thang.
#
# Ngan hang hay CAT dau cham trong noi dung chuyen khoan, nen khi do SePay
# phai so tren ban DA BO het dau cham va gach: APP2608027. Neu chi tim dung
# chuoi co dau cham thi gap giao dich that cung khong nhan ra.
RE_MA_APP = re.compile(r"APP\.?(\d{2})\.?(\d{2})\.?(\d{3})")
RE_MA_TRAN = re.compile(r"APP(\d{2})(\d{2})(\d{3})")


def _tran(s):
	"""Bo moi ky tu khong phai chu va so, viet hoa - de so ma tren noi dung
	chuyen khoan da bi ngan hang cat bot dau."""
	return re.sub(r"[^A-Z0-9]", "", str(s or "").upper())


def _vai():
	return set(frappe.get_roles())


def _kiem(nhom, viec):
	if not (nhom & _vai()):
		frappe.throw("Tài khoản của bạn không có quyền %s." % viec)


def _sinh_ma(ngay=None):
	"""Mã hồ sơ dạng APP.26.08.027 - năm hai số, tháng hai số, số thứ tự ba số.

	Số thứ tự chạy lại từ 001 mỗi tháng. Đếm theo tiền tố của đúng tháng đó
	chứ không đếm tổng số hồ sơ: xoá một hồ sơ giữa tháng mà đếm tổng thì
	tháng sau sinh trùng mã, mà mã này đi vào nội dung chuyển khoản.
	"""
	d = getdate(ngay or nowdate())
	# v680 (anh Việt chốt 21/11/2026): từ 01/12/2026 theo chuẩn chung
	# APP-yymmdd-nnnnnn, CHUNG một dãy số với phiếu chi APP (Payment Entry) để
	# không bao giờ có hai chứng từ cùng một chuỗi trên sao kê. Xem ma_chung_tu.
	from vagabond import ma_chung_tu

	if ma_chung_tu.da_ap(d):
		return ma_chung_tu.cap_ma("APP", "Vagabond Ho So TT", d, truong="ma")
	tien_to = "APP.%02d.%02d." % (d.year % 100, d.month)
	da_co = frappe.get_all(
		"Vagabond Ho So TT",
		filters={"ma": ["like", tien_to + "%"]},
		pluck="ma",
		limit_page_length=0,
	)
	lon_nhat = 0
	for m in da_co:
		duoi = str(m or "").rsplit(".", 1)[-1]
		if duoi.isdigit():
			lon_nhat = max(lon_nhat, int(duoi))
	for i in range(lon_nhat + 1, lon_nhat + 400):
		ma = tien_to + "%03d" % i
		if not frappe.db.exists("Vagabond Ho So TT", ma):
			return ma
	frappe.throw("Không sinh được mã hồ sơ, vui lòng thử lại.")


def _tien(v):
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".")
	except Exception:
		return str(v)


def _ngay_vn(s):
	t = str(s or "")
	return "/".join(reversed(t.split("-"))) if t else ""


def _ten_nguoi(email):
	"""Ten that thay vi dia chi thu.

	Anh Viet 13/08/2026 khoanh do man ho so: "hien thi ten dang hoang, chu
	khong phai hien email the nay". Phep doi da don ve mot cho duy nhat
	ngay 02/09/2026, xem `vagabond/ten_nguoi.py`.
	"""
	from vagabond import ten_nguoi

	return ten_nguoi.ten(email)


def _bo_doi_ten_trong_luot():
	"""Mỗi người chỉ qua bộ đổi tên một lần trong request danh sách.

	Không dùng cache toàn cục: lần tải sau vẫn đọc chính sách tên hiện hành,
	gồm fallback Employee khi User chưa có tên, giống _ten_nguoi trước đây.
	"""
	nho = {}
	def doi(email):
		if email not in nho:
			nho[email] = _ten_nguoi(email)
		return nho[email]
	return doi


def _tk_nhan(ma_ncc):
	"""So tai khoan nhan tien cua mot nha cung cap, doc tu Bank Account.

	Tra ve dict rong neu chua khai - man hinh se bay o trong cho chi Dung
	go tay, khong chan luong.
	"""
	r = frappe.get_all(
		"Bank Account",
		filters={"party_type": "Supplier", "party": ma_ncc},
		fields=["account_name", "bank_account_no", "bank", "iban"],
		order_by="is_default desc, modified desc",
		limit_page_length=1,
	)
	if not r:
		return {}
	o = r[0]
	return {
		"ten_nhan": (o.get("account_name") or "").strip(),
		"stk_nhan": (o.get("bank_account_no") or o.get("iban") or "").strip(),
		"ngan_hang_nhan": (o.get("bank") or "").strip(),
	}


def _bo_dau(s):
	"""Bo dau tieng Viet - ngan hang chi nhan chu khong dau trong noi dung
	chuyen khoan, go co dau vao la ho bien thanh dau hoi."""
	import unicodedata

	t = unicodedata.normalize("NFD", str(s or ""))
	t = "".join(c for c in t if unicodedata.category(c) != "Mn")
	return t.replace("đ", "d").replace("Đ", "D")


# ------------------------------------------------------- chọn hoá đơn để lập


@frappe.whitelist()
def hoa_don_cho_tra(ncc=None, so_ngay=180, chi_qua_han=0, tu_khoa=""):
	"""Hoá đơn mua còn nợ của một nhà cung cấp, để thu mua tick vào hồ sơ.

	Bỏ sẵn những hoá đơn đang nằm trong hồ sơ khác còn hiệu lực - tick vào
	cũng bị chặn lúc lưu, bày ra chỉ tổ mất công.
	"""
	_kiem(VAI_LAP, "xem công nợ phải trả")
	loc = {"docstatus": 1, "outstanding_amount": [">", 0]}
	if ncc:
		loc["supplier"] = ncc
	if cint(so_ngay):
		loc["posting_date"] = [">=", add_days(nowdate(), -int(so_ngay))]
	ds = frappe.get_all(
		"Purchase Invoice",
		filters=loc,
		fields=[
			"name", "supplier", "supplier_name", "posting_date", "due_date",
			"grand_total", "outstanding_amount", "bill_no", "bill_date",
		],
		order_by="due_date asc, posting_date asc",
		limit_page_length=0,
	)
	from vagabond.phan_bo_app import dang_giu
	da_gom = dang_giu()
	hom_nay = getdate(nowdate())
	q = (tu_khoa or "").strip().lower()
	ra = []
	for r in ds:
		if flt(r.outstanding_amount) <= float(da_gom.get(r.name, 0)):
			continue
		tre = (hom_nay - getdate(r.due_date)).days if r.due_date else 0
		if cint(chi_qua_han) and tre <= 0:
			continue
		# TIM NGAY LUC LAP. Codex neu tren #196: tim trong lich su sau khi
		# thanh toan khong thay duoc viec nay. Ho so hoan ung gom hang chuc
		# to cua nhieu nha, do bang mat het bang la cach de sot.
		# Khop ca ma hoa don trong he, so hoa don cua nha cung cap, va ten
		# nha - vi chi Dung cam to giay trong tay thi chi doc duoc so cua ho.
		if q and q not in (
				(r.name or "") + " " + (r.bill_no or "") + " "
				+ (r.supplier_name or "") + " " + (r.supplier or "")).lower():
			continue
		ra.append({
			"hoa_don": r.name,
			"ncc": r.supplier,
			"ten_ncc": r.supplier_name or r.supplier,
			"so_hd_ncc": r.bill_no or "",
			"ngay_hd": str(r.bill_date or r.posting_date or ""),
			"han_tra": str(r.due_date or ""),
			"tre_ngay": tre if tre > 0 else 0,
			"tong_hd": flt(r.grand_total),
			"con_no": flt(r.outstanding_amount),
			"dang_giu": float(da_gom.get(r.name, 0)),
			"co_the_chi": max(0, flt(r.outstanding_amount) - float(da_gom.get(r.name, 0))),
		})
	return {
		"rows": ra,
		"tong": sum(x["con_no"] for x in ra),
		"qua_han": sum(x["con_no"] for x in ra if x["tre_ngay"] > 0),
		"so_hd": len(ra),
	}


@frappe.whitelist()
def ds_ncc_chon(so_ngay=365):
	"""Nguon du lieu cho O CHON nha cung cap (Issue #196).

	Man cu bay HET nha cung cap thanh mot bang chip dai, anh Viet keu roi.
	Doi thanh o chon thu gon, cham moi mo tam truot len co o tim. Muon tim
	duoc CA nha chi con hoa don nhap thi khong the dung `ds_ncc_con_no()`:
	ham do chi biet hoa don da ghi so.

	Gom so theo LO bang hai truy van group by, khong hoi tung nha mot. Site
	dang co hon nam tram nha cung cap, hoi tung nha la nam tram vong.

	Moi nha tra ve bon con so KHAC NHAU, va phai giu chung tach bach:
	  no_ghi_so    - tong con no tren hoa don da ghi so, khong gioi han ngay
	  lap_duoc_*   - phan THAT SU tick duoc ngay bay gio, tuc la da tru to
	                 dang nam trong ho so khac va to ngoai khoang ngay
	  qua_han_tien - phan qua han trong so lap duoc
	  nhap_*       - hoa don con nhap, KHONG cong vao no_ghi_so
	Codex neu tren #196: khong tach ra thi se co chip bao no ma mo bang ra
	trong, va tien nhap bi cong lan vao no la sai so.
	"""
	_kiem(VAI_LAP, "xem công nợ phải trả")
	moc = add_days(nowdate(), -int(cint(so_ngay) or 365))
	hom_nay = getdate(nowdate())
	from vagabond.phan_bo_app import dang_giu
	da_gom = dang_giu()
	gom = {}

	def o_cua(ma, ten):
		return gom.setdefault(ma, {
			"ncc": ma, "ten": ten or ma,
			"no_ghi_so": 0.0, "so_hd_no": 0,
			"lap_duoc_tien": 0.0, "lap_duoc_so": 0, "qua_han_tien": 0.0,
			"nhap_tien": 0.0, "nhap_so": 0,
		})

	for r in frappe.get_all(
		"Purchase Invoice",
		filters={"docstatus": 1, "outstanding_amount": [">", 0]},
		fields=["name", "supplier", "supplier_name", "outstanding_amount",
			"posting_date", "due_date"],
		limit_page_length=0,
	):
		o = o_cua(r.supplier, r.supplier_name)
		o["no_ghi_so"] += flt(r.outstanding_amount)
		o["so_hd_no"] += 1
		co_the_chi = max(0, flt(r.outstanding_amount) - float(da_gom.get(r.name, 0)))
		if not co_the_chi:
			continue
		if r.posting_date and str(r.posting_date) < str(moc):
			continue
		o["lap_duoc_tien"] += co_the_chi
		o["lap_duoc_so"] += 1
		if r.due_date and getdate(r.due_date) < hom_nay:
			o["qua_han_tien"] += co_the_chi

	for r in frappe.get_all(
		"Purchase Invoice",
		filters={"docstatus": 0, "vgb_huy": ["!=", 1]},
		fields=["supplier", "supplier_name", "grand_total"],
		limit_page_length=0,
	):
		o = o_cua(r.supplier, r.supplier_name)
		o["nhap_so"] += 1
		o["nhap_tien"] += flt(r.grand_total)

	# DANH MUC DAY DU. Codex neu tren PR #198: gom o tren chi dung tu hoa don
	# con no va hoa don nhap, nen nha chi con hoa don DA TRA hoac DA HUY thi
	# khong tim ra, ma cung khong mo duoc "Vi sao thieu" de doc chinh nhung
	# ly do do. Nap them ca danh muc, nha khong co gi thi cac con so bang 0
	# va `xep_ncc` xep no xuong cuoi.
	for r in frappe.get_all(
		"Supplier",
		filters={"disabled": 0},
		fields=["name", "supplier_name"],
		limit_page_length=0,
	):
		o_cua(r.name, r.supplier_name)

	ra = chon_ncc.xep_ncc(list(gom.values()))
	for o in ra:
		o["chip"] = chon_ncc.chip_ncc(o)
	return {
		"ncc": ra,
		"so_ngay": int(cint(so_ngay) or 365),
		"moc_ngay": str(moc),
		"tong_lap_duoc": sum(x["lap_duoc_tien"] for x in ra),
		"tong_no": sum(x["no_ghi_so"] for x in ra),
	}


@frappe.whitelist()
def ly_do_thieu_hd(ncc=None, so_ngay=365, tu_khoa=""):
	"""Man "Xem vi sao thieu" (Issue #196, anh Viet chot 05/09/2026).

	Chi Dung noi *"list ra ma thieu co nghia la chua hach toan"*. Cau do
	khong dung: `hoa_don_cho_tra()` con loc theo ngay va con loai to dang
	nam trong ho so khac. Neu tin theo cau do ma moi nguoi go tay lai mot
	khoan da co to hoa don nhap, thi buoc giam doc duyet se sinh them mot
	hoa don mua nua - hoa don trung tren so.

	Nen o day liet ke DUNG ly do cua tung to, kem ma ho so dang giu no.
	Ham nay chi DOC. Khong sinh, khong sua, khong go to nao.
	"""
	_kiem(VAI_LAP, "xem công nợ phải trả")
	ncc = (ncc or "").strip()
	if not ncc:
		frappe.throw("Chưa chọn nhà cung cấp.")
	moc = add_days(nowdate(), -int(cint(so_ngay) or 365))
	ho_so_giu = _hd_ho_so_giu()
	ds = frappe.get_all(
		"Purchase Invoice",
		# KHONG loc docstatus o day. Codex neu tren PR #198: loc "< 2" la
		# vut to DA HUY di TRUOC khi `vi_sao_thieu` kip phan loai, nen nhan
		# "Da huy" khong bao gio hien ra, va man hinh con co the noi rang moi
		# to deu dang thay - trong khi to da huy dung la khong thay.
		filters={"supplier": ncc},
		fields=["name", "docstatus", "outstanding_amount", "grand_total",
			"posting_date", "due_date", "bill_no"],
		order_by="posting_date desc",
		limit_page_length=0,
	)
	hd = [{
		"name": r.name, "docstatus": r.docstatus,
		"outstanding": flt(r.outstanding_amount),
		"posting_date": str(r.posting_date or ""),
		"tong": flt(r.grand_total), "so_hd_ncc": r.bill_no or "",
	} for r in ds]
	# TIM TREN MAY CHU, khong chi loc tren man hinh.
	#
	# Codex neu vong hai tren PR #198: cat 500 to moi NHOM roi de man hinh
	# loc tren DOM thi to thu 501 khong bao gio tra ra duoc, du du lieu co
	# that. Loc theo tu khoa TRUOC khi cat thi go so hoa don nao cung ra,
	# ke ca to nam ngoai 500 to dau.
	q = (tu_khoa or "").strip()
	if q:
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		from vagabond import tim_kiem

		hd = [x for x in hd if tim_kiem.khop([x["name"], x["so_hd_ncc"]], q)]
	nhom, chon_duoc = chon_ncc.gom_ly_do(hd, str(moc), ho_so_giu)
	ra = []
	for ma in chon_ncc.THU_TU_LY_DO:
		to = nhom.get(ma) or []
		if not to:
			continue
		for x in to:
			giu = ho_so_giu.get(x["name"], "")
			x["ho_so_giu"] = giu.get("ma", "") if isinstance(giu, dict) else giu
		# Truoc day cat con 40 to. Codex neu tren PR #198: muc dich cua nut
		# nay la tra ra DUNG to dang thieu de khoi nhap trung, cat di thi to
		# thu 41 khong tra duoc, tuc la nut hong dung cai viec no sinh ra de
		# lam. Van chan tren 500 to MOI NHOM de khong ganh mot goi khong lo
		# ve dien thoai, nhung to nam ngoai khoang do van tra duoc: go tu
		# khoa vao thi bo loc o tren chay TRUOC luc cat.
		ra.append({"ly_do": ma, "so": len(to), "tien": sum(x["tong"] for x in to),
			"hoa_don": to[:500], "bi_cat": 1 if len(to) > 500 else 0})
	return {
		"ncc": ncc,
		"ten": frappe.db.get_value("Supplier", ncc, "supplier_name") or ncc,
		"moc_ngay": str(moc), "so_ngay": int(cint(so_ngay) or 365),
		"tu_khoa": q, "nhom": ra, "chon_duoc": len(chon_duoc),
	}


def _hd_ho_so_giu():
	"""Hoa don con duoc mot APP hieu luc giu, kem ma APP de nguoi dung mo.

	Nhat ky Nhap khong giu tien. APP da ghi so het phan duoc de nghi cung
	khong con giu. Dung cung mot phep voi cua tao APP de man "Vi sao thieu"
	khong noi nguoc voi so tien con de nghi.
	"""
	from vagabond.phan_bo_app import dang_giu_chi_tiet
	ra = {}
	for (_, ma, hoa_don), tien in dang_giu_chi_tiet().items():
		if tien > 0:
			o = ra.setdefault(hoa_don, {"ma": [], "so_tien": 0})
			o["ma"].append(ma)
			o["so_tien"] += float(tien)
	return {hd: {"ma": ", ".join(sorted(set(o["ma"]))), "so_tien": o["so_tien"]}
		for hd, o in ra.items()}


@frappe.whitelist()
def ds_ncc_con_no():
	"""Nhà cung cấp nào còn nợ, để app bày chip chọn."""
	_kiem(VAI_LAP, "xem công nợ phải trả")
	ds = frappe.get_all(
		"Purchase Invoice",
		filters={"docstatus": 1, "outstanding_amount": [">", 0]},
		fields=["supplier", "supplier_name", "outstanding_amount", "due_date"],
		limit_page_length=0,
	)
	da_gom = None
	hom_nay = getdate(nowdate())
	gom = {}
	for r in ds:
		o = gom.setdefault(r.supplier, {
			"ncc": r.supplier, "ten": r.supplier_name or r.supplier,
			"so_hd": 0, "tien": 0.0, "qua_han": 0.0,
		})
		o["so_hd"] += 1
		o["tien"] += flt(r.outstanding_amount)
		if r.due_date and getdate(r.due_date) < hom_nay:
			o["qua_han"] += flt(r.outstanding_amount)
	ra = sorted(gom.values(), key=lambda x: (-x["qua_han"], -x["tien"]))
	return {"ncc": ra, "tong": sum(x["tien"] for x in ra)}


# ------------------------------------------------------------------ lập hồ sơ


def _buoc_ke_tiep_khi_gui(nguoi=None):
	"""Gửi đi duyệt thì rơi vào bước nào.

	Anh Việt 13/08/2026: *"chị Dung cũng có thể tạo hồ sơ thanh toán, và nếu
	là tài khoản chị ấy tạo thì sẽ bỏ qua bước duyệt FIN luôn, mà lên thẳng
	giám đốc duyệt"*. Hợp lý: chị Dung CHÍNH LÀ cấp duyệt kế toán, bắt chị tự
	duyệt hồ sơ của mình chỉ là một cú bấm thừa. Mà quy tắc người lập không
	tự duyệt vẫn còn nguyên - ở đây là bỏ hẳn một cấp, không phải tự duyệt.
	"""
	vai_nguoi = set(frappe.get_roles(nguoi)) if nguoi else _vai()
	return TT_CHO_GD if (VAI_FIN & vai_nguoi) else TT_CHO_FIN


def _dat_buoc_gui(doc, gui_luon):
	"""Cùng dấu duyệt cho Lập và gửi ngay và Gửi hồ sơ nháp.

	Chỉ ghi FIN khi chính người gửi có vai kế toán; không suy ngược chữ
	ký cho hồ sơ lịch sử từ trạng thái đã duyệt.
	"""
	doc.trang_thai = _buoc_ke_tiep_khi_gui() if cint(gui_luon) else TT_NHAP
	if doc.trang_thai == TT_CHO_GD and not doc.get("fin_boi"):
		doc.fin_boi = frappe.session.user
		doc.fin_luc = now_datetime()


@frappe.whitelist()
def tao(ncc=None, hoa_don=None, ghi_chu="", gui_luon=0, loai=None, tk_chi=None,
		loai_cp_thue=None, nguoi_ung=None, tk_hoan=None):
	"""Lập một hồ sơ từ danh sách hoá đơn đã tick.

	hoa_don: danh sách mã Purchase Invoice, hoặc danh sách
	{"hoa_don": ..., "so_tien": ...} khi trả một phần.

	nguoi_ung: bắt buộc với hồ sơ Hoàn ứng có hoá đơn. Đó là người đã ứng
	tiền mua hộ, tức người NHẬN lại tiền - khác hẳn nhà cung cấp trên từng
	dòng hoá đơn.

	tk_hoan: Bank Account nhận tiền, cũng chỉ dùng cho hồ sơ hoàn ứng. Trước
	28/08/2026 màn này không có ô chọn nên máy lấy đại tài khoản mặc định
	của người ứng; người ứng có cả ACB lẫn OCB thì đó là chuyển nhầm ngân
	hàng mà không ai biết. Nay người lập chọn tay, và lựa chọn đó được LƯU
	vào ô `tk_nhan` chứ không tan thành ba chuỗi rời.
	"""
	_kiem(VAI_LAP, "lập hồ sơ thanh toán")
	if isinstance(hoa_don, str):
		hoa_don = frappe.parse_json(hoa_don)
	if not hoa_don:
		frappe.throw("Chưa chọn hoá đơn nào.")

	dong = []
	ncc_thay = set()
	for x in hoa_don:
		ma = x if isinstance(x, str) else x.get("hoa_don")
		hd = frappe.db.get_value(
			"Purchase Invoice", ma,
			["name", "supplier", "supplier_name", "posting_date", "bill_date",
			 "bill_no", "due_date", "grand_total", "outstanding_amount", "docstatus"],
			as_dict=True,
		)
		if not hd:
			frappe.throw("Không có hoá đơn mua %s." % ma)
		if hd.docstatus != 1:
			frappe.throw("Hoá đơn %s chưa ghi sổ nên chưa đề nghị trả được." % ma)
		if flt(hd.outstanding_amount) <= 0:
			frappe.throw("Hoá đơn %s đã trả xong rồi." % ma)
		ncc_thay.add(hd.supplier)
		from vagabond.phan_bo_app import tien_hop_le
		try:
			so_tien = float(tien_hop_le(x["so_tien"] if isinstance(x, dict) and "so_tien" in x else hd.outstanding_amount))
		except ValueError as exc:
			frappe.throw("Hoá đơn %s: %s" % (ma, exc))
		# PHIEU THANH TOAN NOI BO NOI VAO DAY CHI LA CHUNG TU, KHONG PHAI TIEN.
		#
		# Anh Viet chot 04/09/2026. Man hoan ung CO hoa don lay so tien theo
		# HOA DON, phieu noi vao chi de chung minh nhan vien da ung tien mua
		# hoa don do, va de keo anh chung tu cua phieu sang. Khong dong toi
		# mot dong nao cua `so_tien`.
		#
		# Nhung van phai KHOA phieu lai: phieu da dung lam chung tu o day ma
		# van hien trong bang chon cua man hoan ung khong hoa don thi co
		# nguoi noi lai lan hai va de nghi hoan tiep - dung duong chi hai lan
		# ma v413 vua bit ben kia.
		ma_phieu = (x.get("de_nghi_chi") or "").strip() if isinstance(x, dict) else ""
		# v642 (chị Dung 06/11/2026): hoàn ứng CÓ hoá đơn nối được giao dịch sao
		# kê vào từng hoá đơn, như màn không hoá đơn. Giao dịch chỉ là chứng từ
		# tiền đã chi; số tiền vẫn theo hoá đơn. Luồng trả thẳng nhà cung cấp
		# không có người ứng nên không nhận ô này.
		ma_gd = (x.get("ma_giao_dich") or "").strip() if isinstance(x, dict) else ""
		if ma_gd and (loai or "") != LOAI_HU_HD:
			frappe.throw("Chỉ hồ sơ hoàn ứng có hoá đơn mới nối giao dịch sao kê vào từng hoá đơn.")
		dong.append({
			"de_nghi_chi": ma_phieu or None,
			"ma_giao_dich": ma_gd,
			"hoa_don": hd.name,
			"so_hd_ncc": hd.bill_no or "",
			"ngay_hd": hd.bill_date or hd.posting_date,
			"han_tra": hd.due_date,
			"tong_hd": flt(hd.grand_total),
			"con_no": flt(hd.outstanding_amount),
			"so_tien": so_tien,
			# Ten nha cung cap cua RIENG dong nay. Ho so gom nhieu nha thi
			# dau ho so khong con noi duoc dong nay cua ai; khong ghi o day
			# la ke toan phai mo tung hoa don ra doi chieu.
			"ben_ban": hd.supplier_name or hd.supplier or "",
		})

	# Mot ho so mot nha cung cap - NHUNG chi voi hai luong tra thang cho ho.
	#
	# Uyen 19/08/2026, qua anh Viet: *"phai gop duoc nha cung cap luc lam
	# APP hoan ung (hien tai chi lam duoc theo tung NCC rat mat thoi gian vi
	# hoan ung la toan mua le te lat nhat)"*.
	#
	# Ly do cu ghi o day la "chuyen tien la chuyen cho MOT nguoi". Dung voi
	# luong cong no NCC va luong chi tu TK cong ty: tien di thang toi nha
	# cung cap, hai nha trong mot ho so thi khong doi chieu duoc voi ai.
	#
	# Nhung voi HOAN UNG CO HOA DON thi tien KHONG di toi nha cung cap. Uyen
	# da tra ho ho bang tien mat roi; cong ty chuyen tra lai cho UYEN. Nen
	# so nha cung cap trong ho so khong lien quan gi den viec chuyen tien -
	# cai rang buoc do la ap nham tu luong kia sang.
	# Chan truoc khi lam bat cu viec gi khac: mot hoa don chi duoc nam trong
	# MOT ho so con song. Xem _chan_hoa_don_trung de biet vi sao chan cung.
	_chan_hoa_don_trung(dong)
	# `theo_tien=False`: o luong nay so tien lay theo hoa don chu khong theo
	# phieu, nen khong so hai so voi nhau. Van giu hai chot con lai: mot
	# phieu khong duoc noi hai dong, va phieu phai da qua duyet.
	_soi_phieu_noi_bo(dong, theo_tien=False)
	_kiem_gd_hoan_ung(dong, nguoi_ung)

	if (loai or "") == LOAI_TKCT:
		# v531: hồ sơ TK công ty lập từ tờ đã tick mang sẵn nhãn "hợp lệ tính
		# thuế". Tờ không có số hoá đơn thật thì không làm căn cứ đó được.
		from vagabond.hoa_don_sau import la_so_hoa_don_that
		gia = [r for r in dong if not la_so_hoa_don_that(r.get("so_hd_ncc"))]
		if gia:
			frappe.throw(
				"Tờ %s không có số hoá đơn thật (%s), nên không lập được hồ sơ chi phí hợp lệ tính thuế từ tờ "
				"này. Khoản không có hoá đơn thì gõ tay ở màn chi từ TK công ty và chọn không hợp lệ."
				% (", ".join(r["hoa_don"] for r in gia),
					", ".join(('số "%s"' % r["so_hd_ncc"]) if r.get("so_hd_ncc") else "trống số" for r in gia)),
				title="Thiếu số hoá đơn")

	nhieu_ncc = (loai or "") == LOAI_HU_HD
	if len(ncc_thay) > 1 and not nhieu_ncc:
		frappe.throw(
			"Hồ sơ %s chỉ gom hoá đơn của MỘT nhà cung cấp, vì tiền chuyển "
			"thẳng cho họ. Đang chọn %d nhà: %s. Nếu đây là khoản anh chị đã "
			"ứng tiền mua hộ thì lập theo luồng \"Hoàn ứng có hoá đơn\", "
			"luồng đó gom được nhiều nhà cùng lúc."
			% (NHAN_LOAI.get(loai or LOAI_NCC, "thanh toán"),
			   len(ncc_thay), ", ".join(sorted(ncc_thay)))
		)
	ma_ncc = (ncc or "").strip() or sorted(ncc_thay)[0]

	doc = frappe.new_doc("Vagabond Ho So TT")
	doc.ma = _sinh_ma()
	if (loai or "") == LOAI_TKCT:
		# Chi tu TK cong ty, the "chi phi hop le": van tick hoa don GTGT that
		# nhu luong NCC, chi khac o cho tien di tu tai khoan cong ty da chon
		# va ho so mang san phan loai chi phi thue.
		tk_chi = (tk_chi or "").strip()
		if not tk_chi or not frappe.db.exists("Bank Account", tk_chi):
			frappe.throw("Chưa chọn tài khoản ngân hàng của công ty để chi.")
		if (loai_cp_thue or "").strip() != CP_HOP_LE:
			frappe.throw(
				"Luồng chi từ TK công ty có tick hoá đơn chỉ dùng cho chi phí hợp lệ. "
				"Khoản không hoá đơn thì gõ tay từng khoản ở màn riêng."
			)
		doc.loai = LOAI_TKCT
		doc.tk_chi = tk_chi
		doc.loai_cp_thue = CP_HOP_LE
	else:
		doc.loai = LOAI_HU_HD if (loai or "") == LOAI_HU_HD else LOAI_NCC
	doc.ngay = nowdate()
	doc.so_ncc = len(ncc_thay)

	if nhieu_ncc:
		# HO SO HOAN UNG: ben nhan tien la NGUOI DA UNG, khong phai nha cung
		# cap. Truoc day cho nay dien san so tai khoan cua nha cung cap vao
		# o nguoi thu huong roi de nguoi dung sua tay - mot cai bay that su,
		# vi bam Luu ma quen sua la tien di thang toi nha cung cap trong khi
		# ho da duoc tra tien mat roi. Ho so APP.26.08.007 lap 19/08/2026
		# mang dung hinh do: dau ho so ghi AEON, o nguoi thu huong lai la
		# mot ca nhan.
		ma_ung = (nguoi_ung or "").strip()
		if not ma_ung:
			frappe.throw(
				"Chưa chọn người được hoàn ứng. Đây là người đã ứng tiền mua hộ và sẽ nhận lại tiền, vui lòng chọn ở hàng chip trên cùng màn hình."
			)
		if not frappe.db.exists("Supplier", ma_ung):
			frappe.throw(
				"Không có nhà cung cấp %s. Người được hoàn ứng phải có sẵn hồ sơ "
				"nhà cung cấp để còn theo dõi công nợ." % ma_ung
			)
		doc.nguoi_ung = ma_ung
		doc.ten_nguoi_ung = frappe.db.get_value("Supplier", ma_ung, "supplier_name") or ma_ung
		# Dau ho so mang ten NGUOI DUOC HOAN UNG, dung y nhu ho so hoan ung
		# khong hoa don. Nha cung cap cua tung khoan nam o tung dong.
		doc.nha_cung_cap = ma_ung
		doc.ten_ncc = doc.ten_nguoi_ung
		# KHONG dien email nha cung cap: thu bao "da thanh toan" gui cho ho
		# la bao nham, tien cong ty tra la tra cho nguoi ung.
		doc.email_ncc = ""
		lay_tk = ma_ung
	else:
		doc.nha_cung_cap = ma_ncc
		doc.ten_ncc = frappe.db.get_value("Supplier", ma_ncc, "supplier_name") or ma_ncc
		doc.email_ncc = _email_ncc(ma_ncc)
		lay_tk = ma_ncc

	_dat_buoc_gui(doc, gui_luon)
	doc.nguoi_tao = frappe.session.user
	doc.ghi_chu = (ghi_chu or "").strip()
	for k, v in (_tk_nhan(lay_tk) or {}).items():
		doc.set(k, v)
	# Tai khoan nguoi lap CHON de len tren tai khoan mac dinh, y het luong
	# hoan ung khong hoa don. Va lan nay giu lai ca cai LINK, de sau con
	# doi chieu duoc ho so nay da chuyen vao tai khoan nao.
	if nhieu_ncc:
		doc.tk_nhan = _dat_tk_nhan(doc, tk_hoan, doc.nguoi_ung)
	if not doc.ten_nhan:
		doc.ten_nhan = doc.ten_ncc
	for d in dong:
		doc.append("dong", d)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	# Khoa phieu noi bo NGAY SAU khi chen, y het `tao_hoan_ung`. Ham nay nem
	# loi khi phieu da thuoc ho so khac, va vi chua `frappe.db.commit()` nen
	# Frappe cuon nguoc ca ban ghi vua chen.
	_khoa_phieu_noi_bo(doc.name, dong)
	_dap_tep_phieu_noi_bo(doc)

	# Dinh PDF ban the hien cua tung hoa don vao ho so, de ke toan truong
	# duyet ngay tren phieu thay vi tai tay tu M-Invoice (anh Viet
	# 20/08/2026). Ham nay tu nuot loi: M-Invoice sap thi ho so van tao
	# duoc, chi thieu tep.
	from vagabond import minvoice_tep

	so_pdf = minvoice_tep.dinh_vao_ho_so(doc)

	frappe.db.commit()
	return {
		"ok": 1, "ma": doc.name, "tong_tien": flt(doc.tong_tien),
		"trang_thai": doc.trang_thai, "so_pdf_hddt": so_pdf,
	}


# ------------------------------------------------------------- APP hoàn ứng


# Hai mã món của luồng quỹ tạm ứng OCB, chốt 04/08/2026: hàng test và hàng
# mua lẻ KHÔNG nhập kho, KHÔNG qua đơn mua hàng, lập thẳng hoá đơn mua với
# hai mã này. Không theo dõi tồn, đổ vào tài khoản chi phí 6428.
MON_CO_VAT = "CP-MUANHO-HD"
MON_KHONG_VAT = "CP-MUANHO-KHD"


@frappe.whitelist()
def tao_hoan_ung(nguoi_ung=None, dong=None, ghi_chu="", da_tam_ung=0, gui_luon=0,
		tk_hoan=None):
	"""Lập hồ sơ hoàn ứng: gõ tay từng khoản đã chi hộ bằng tiền tạm ứng.

	Anh Việt 13/08/2026: "APP này có khả năng đính kèm các hoá đơn từ nhiều
	NCC nhỏ lẻ khác nhau, bao gồm cả hàng test không nhập kho, hàng phát
	sinh, chi phí (bảo trì,...)".

	Khác hẳn hồ sơ NCC ở chỗ: lúc lập CHƯA có hoá đơn mua nào trong hệ. Máy
	chỉ giữ những gì Uyên gõ; đến bước giám đốc duyệt mới sinh hoá đơn mua
	thật, xem _sinh_hoa_don_hoan_ung. Làm vậy để hồ sơ bị từ chối giữa chừng
	không để lại rác trên sổ.

	dong: danh sách {ngay_hd, so_hd_ncc, noi_dung, ben_ban, loai_chi,
	co_vat, so_tien, ghi_chu}.
	"""
	_kiem(VAI_LAP, "lập hồ sơ hoàn ứng")
	if isinstance(dong, str):
		dong = frappe.parse_json(dong)
	if not dong:
		frappe.throw("Chưa nhập khoản chi nào.")
	# LUONG HOAN UNG CHUAN KHONG TRU TAM UNG (anh Viet va Codex, #225 07/09/2026).
	#
	# Uyen tra truoc TOAN BO tien hang tu ACB, lap ho so, cong ty hoan dung
	# so do ve ACB. So du san co cua ACB hay so Uyen da tra nha cung cap
	# KHONG phai "tam ung da tru": nhap vao o nay la so hoan thanh 0 va cong
	# ty khong tra lai ai. Tham so giu ten de man hinh cu nhan cau bao ro.
	# Ho so cu dang mang gia tri thi giu nguyen, khong reset (dieu 11).
	if flt(da_tam_ung) > 0:
		frappe.throw(loi_hoan_ung_tam_ung(flt(da_tam_ung)), title="Hoàn ứng không trừ tạm ứng")

	# Anh Viet 22/08/2026: man nay khong bat chon nha cung cap nua, chi chon
	# TAI KHOAN nhan tien (ACB hay OCB). Ma nha cung cap van phai co, vi so
	# cai treo cong no theo ma - nhung nay may tu suy tu tai khoan chu khong
	# bat nguoi lap doi trong danh sach vai tram dong.
	tk_hoan = (tk_hoan or "").strip()
	ma_ncc = (nguoi_ung or "").strip()
	if tk_hoan and not ma_ncc:
		ma_ncc = _ncc_cua_tk_hoan(tk_hoan)
	if not ma_ncc:
		frappe.throw(
			"Tài khoản %s chưa gắn với mã nhà cung cấp nào nên máy không treo công nợ được. Mở Bank Account đó bên Next, điền ô Party là mã người ứng, rồi lập lại." % tk_hoan
			if tk_hoan else
			"Chưa chọn tài khoản nhận tiền hoàn ứng. Vui lòng chọn ACB hay OCB."
		)
	if not frappe.db.exists("Supplier", ma_ncc):
		frappe.throw(
			"Không có nhà cung cấp %s. Người được hoàn ứng phải có sẵn hồ sơ "
			"nhà cung cấp để còn theo dõi công nợ." % ma_ncc
		)

	sach = []
	for x in dong:
		if not isinstance(x, dict):
			frappe.throw("Dòng hoàn ứng phải là một khoản chi có nội dung và số tiền.")
		tien = flt(x.get("so_tien"))
		noi_dung = (x.get("noi_dung") or "").strip()
		if tien <= 0:
			frappe.throw("Khoản \"%s\" ghi 0 đồng." % (noi_dung or "chưa đặt tên"))
		if not noi_dung:
			frappe.throw("Có khoản %s đ chưa ghi nội dung chi." % _tien(tien))
		# Chung tu cua rieng dong nay (anh Viet 22/08/2026, siet ho so hoan
		# ung). Loc qua _tep_hop_le de khong luu ma tep ma ma khong con tren
		# may chu: ban in gap ma la se im lang bo qua, ke toan tuong co anh
		# ma mo ra khong thay gi.
		ma_tep = _tep_hop_le(x.get("tep"))
		sach.append({
			"ngay_hd": x.get("ngay_hd") or nowdate(),
			"so_hd_ncc": (x.get("so_hd_ncc") or "").strip(),
			"noi_dung": noi_dung,
			"ben_ban": (x.get("ben_ban") or "").strip(),
			"loai_chi": (x.get("loai_chi") or "").strip(),
			"co_vat": 1 if cint(x.get("co_vat")) else 0,
			"cho_hoa_don": 1 if cint(x.get("cho_hoa_don")) else 0,
			"so_tien": tien,
			"ma_giao_dich": (x.get("ma_giao_dich") or "").strip(),
			"ghi_chu": (x.get("ghi_chu") or "").strip(),
			"loai_chung_tu": (x.get("loai_chung_tu") or "").strip() or None,
			"tep": "\n".join(ma_tep),
			"de_nghi_chi": (x.get("de_nghi_chi") or "").strip() or None,
		})

	# Hang rao chung tu: chi chan khi GUI di duyet, luu nhap thi khong.
	# Nhap la cho lam do, bat du giay to ngay tu dong dau thi khong ai luu
	# nhap duoc nua (anh Viet chot 22/08/2026).
	# Chan hoa don trung o CA HAI luc, luu nhap lan gui di duyet. Khac voi
	# hang rao chung tu: thieu giay to thi con bo sung duoc nen chi chan luc
	# gui, con hoa don trung thi luu nhap da la sai roi.
	_chan_hoa_don_trung(sach)
	_soi_phieu_noi_bo(sach)

	if cint(gui_luon):
		_chan_thieu_chung_tu(sach)
		_chan_vat_thieu_so(sach)

	doc = frappe.new_doc("Vagabond Ho So TT")
	doc.ma = _sinh_ma()
	doc.loai = LOAI_HU
	doc.ngay = nowdate()
	doc.nha_cung_cap = ma_ncc
	doc.ten_ncc = frappe.db.get_value("Supplier", ma_ncc, "supplier_name") or ma_ncc
	doc.email_ncc = _email_ncc(ma_ncc)
	doc.da_tam_ung = 0.0
	_dat_buoc_gui(doc, gui_luon)
	doc.nguoi_tao = frappe.session.user
	doc.ghi_chu = (ghi_chu or "").strip()
	for k, v in (_tk_nhan(ma_ncc) or {}).items():
		doc.set(k, v)
	# Tai khoan nguoi lap CHON de len tren tai khoan mac dinh cua ma NCC:
	# nguoi ung co ca ACB lan OCB, cai chon tay moi la cai dung cho to nay.
	# Giu ca cai LINK chu khong chi ba chuoi, de sau con doi chieu duoc.
	doc.tk_nhan = _dat_tk_nhan(doc, tk_hoan, ma_ncc)
	if not doc.ten_nhan:
		doc.ten_nhan = doc.ten_ncc
	for d in sach:
		doc.append("dong", d)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	# Tep cua tung dong phai THUOC VE ho so, khong thi don don tep mo coi cua
	# Frappe don mat sau vai ngay va bo ho so thanh rong ruot.
	_gan_tep_ve_ho_so(doc.name, sach)
	# Dong nao lay tu phieu noi bo thi dong dau phieu do lai, khong cho nguoi
	# khac noi lan hai vao mot ho so khac.
	_khoa_phieu_noi_bo(doc.name, sach)
	frappe.db.commit()
	return {
		"ok": 1, "ma": doc.name, "tong_tien": flt(doc.tong_tien),
		"con_lai": flt(doc.con_lai), "trang_thai": doc.trang_thai,
	}



@frappe.whitelist()
def tao_chi_cong_ty(ncc=None, tk_chi=None, loai_cp_thue=None, dong=None, ghi_chu="", gui_luon=0,
		loai_chung_tu=None, tep=None):
	"""Cửa màn hình của `_lap_chi_cong_ty`. Màn không nối được phiếu nội bộ vào
	đây: chỉ đường Duyệt chi trước (v871, de_nghi_chi.duyet) gọi thẳng hàm
	trong với mã phiếu đã khoá và đã kiểm."""
	return _lap_chi_cong_ty(ncc=ncc, tk_chi=tk_chi, loai_cp_thue=loai_cp_thue, dong=dong,
		ghi_chu=ghi_chu, gui_luon=gui_luon, loai_chung_tu=loai_chung_tu, tep=tep)


def _lap_chi_cong_ty(ncc=None, tk_chi=None, loai_cp_thue=None, dong=None, ghi_chu="", gui_luon=0,
		loai_chung_tu=None, tep=None, de_nghi_chi=None):
	"""Lập hồ sơ chi thẳng từ tài khoản công ty, không qua Purchasing.

	Luồng thứ tư, anh Việt chốt 17/08/2026. Ba luồng cũ đều kết thúc bằng một
	hoá đơn mua và một Payment Entry xoá công nợ. Luồng này thì không: tiền đi
	thẳng từ tài khoản ngân hàng công ty cho các khoản phát sinh không qua bộ
	phận mua hàng - tiền điện, tiền nước, phí bảo trì. Trước đây kế toán phải
	mượn tạm luồng hoàn ứng, ghi sai bản chất dòng tiền.

	Kế toán tự định khoản: mỗi dòng tự chọn TK Nợ, TK Có để trống thì lấy tài
	khoản sổ cái của ngân hàng chi. Máy không gán cứng tài khoản chi phí nào.

	loai_cp_thue bắt buộc, để cuối năm lọc ra các khoản không được trừ khi
	quyết toán thuế TNDN mà không phải mở lại từng chứng từ.

	Chứng từ đính kèm nằm ở TỪNG DÒNG, không phải ở hồ sơ (anh Việt
	24/08/2026). Trước đó cả hồ sơ dùng chung một ô đính kèm và một loại
	chứng từ, nên một phiếu chi tiền điện, tiền nước và phí bảo trì chỉ khai
	được một loại, còn ba tệp thì nằm chung một rổ không biết tờ nào của
	khoản nào. Hai tham số `loai_chung_tu` và `tep` ở đây giữ lại cho những
	màn cũ còn gọi kiểu cũ: chúng chỉ được dùng khi dòng KHÔNG tự mang tệp.
	"""
	_kiem(VAI_LAP | VAI_FIN, "lập hồ sơ chi từ tài khoản công ty")
	if isinstance(dong, str):
		dong = frappe.parse_json(dong)
	if not dong:
		frappe.throw("Chưa nhập khoản chi nào.")

	ma_ncc = (ncc or "").strip()
	if not ma_ncc or not frappe.db.exists("Supplier", ma_ncc):
		frappe.throw("Chưa chọn bên nhận tiền, hoặc bên nhận chưa có hồ sơ nhà cung cấp.")

	tk_chi = (tk_chi or "").strip()
	if not tk_chi or not frappe.db.exists("Bank Account", tk_chi):
		frappe.throw("Chưa chọn tài khoản ngân hàng của công ty để chi.")
	tk_so_cai = frappe.db.get_value("Bank Account", tk_chi, "account")
	if not tk_so_cai:
		frappe.throw(
			"Tài khoản ngân hàng %s chưa gắn tài khoản sổ cái, chưa hạch toán được. Vui lòng mở Bank Account bên Next điền ô Account." % tk_chi
		)

	if isinstance(tep, str):
		tep = frappe.parse_json(tep)
	tep = tep or []
	loai_cp_thue = (loai_cp_thue or "").strip()
	loai_chung_tu = (loai_chung_tu or "").strip()
	if loai_cp_thue not in (CP_HOP_LE, CP_KHONG_HOP_LE):
		frappe.throw(
			"Chưa chọn loại chi phí thuế. Có hoá đơn GTGT mang tên Vagabond thì chọn "
			"chi phí hợp lệ, còn biên lai nội bộ hay hoá đơn đứng tên chủ nhà thì chọn "
			"không hợp lệ."
		)

	sach = []
	for x in dong:
		if not isinstance(x, dict):
			frappe.throw("Dòng chi phải là một khoản có nội dung và số tiền.")
		tien = flt(x.get("so_tien"))
		noi_dung = (x.get("noi_dung") or "").strip()
		if tien <= 0:
			frappe.throw("Khoản \"%s\" ghi 0 đồng." % (noi_dung or "chưa đặt tên"))
		if not noi_dung:
			frappe.throw("Có khoản %s đ chưa ghi nội dung chi." % _tien(tien))
		tk_no = (x.get("tk_no") or "").strip()
		# v551: khoản hoá đơn đến sau ghi phiếu chi trả trước NCC (Nợ 331), tài
		# khoản chi phí đi theo tờ hoá đơn khi về. Không bắt chọn tài khoản Nợ.
		if not tk_no and not (cint(x.get("cho_hoa_don")) and ma_ncc):
			frappe.throw("Khoản \"%s\" chưa chọn tài khoản Nợ." % noi_dung)
		if tk_no:
			_kiem_tk_ghi_so_duoc(tk_no, "Nợ")
		# Kiem tai khoan Co THUC SU DUOC GHI, tuc la sau khi da roi ve tai
		# khoan so cai cua ngan hang. Kiem moi `tk_co` do nguoi dung gui len la
		# bo lot ca duong mac dinh: Bank Account tro toi mot tai khoan nhom hay
		# mot tai khoan da ngung dung thi van ghi vao duoc. Codex neu vong nam.
		tk_co = (x.get("tk_co") or "").strip() or tk_so_cai
		_kiem_tk_ghi_so_duoc(tk_co, "Có")
		ma_tep = _tep_hop_le(x.get("tep"))
		sach.append({
			"ngay_hd": x.get("ngay_hd") or nowdate(),
			"so_hd_ncc": (x.get("so_hd_ncc") or "").strip(),
			"noi_dung": noi_dung,
			"ben_ban": (x.get("ben_ban") or "").strip(),
			"loai_chi": (x.get("loai_chi") or "").strip(),
			"co_vat": 1 if cint(x.get("co_vat")) else 0,
			"cho_hoa_don": 1 if cint(x.get("cho_hoa_don")) else 0,
			"tk_no": tk_no,
			"tk_co": tk_co,
			"so_tien": tien,
			"ma_giao_dich": (x.get("ma_giao_dich") or "").strip(),
			"ghi_chu": (x.get("ghi_chu") or "").strip(),
			"loai_chung_tu": (x.get("loai_chung_tu") or "").strip() or None,
			"tep": "\n".join(ma_tep),
			# v871: chỉ đường Duyệt chi trước truyền mã phiếu, không đọc từ dòng.
			"de_nghi_chi": de_nghi_chi or None,
		})

	# Luong chi tu TK cong ty cung phai chan: dong o day co the mang hoa don.
	_chan_hoa_don_trung(sach)

	# Chung tu: xet TUNG DONG. Doi cu la mot o dinh kem chung cho ca ho so,
	# nay moi khoan tu mang giay to cua no. Van nhan duong cu (`loai_chung_tu`
	# va `tep` o muc ho so) cho dong nao khong tu mang gi, de ban app cu tren
	# may nguoi ta chua tai lai van lap duoc phieu.
	if loai_cp_thue == CP_KHONG_HOP_LE:
		# Khong co hoa don he thong thi ho so chi con dua vao chung tu roi.
		# Bat o day chu khong doi den luc duyet: de trong ma van luu duoc thi
		# ho so nam do khong ai nho quay lai dinh kem.
		chung = _tep_hop_le(tep)
		thieu = []
		for i, d in enumerate(sach):
			# v526 (anh Việt 23/09/2026): khoản "Hoá đơn đến sau" thì chứng từ
			# chính là tờ hoá đơn sẽ nối vào sau, lúc lập chưa có gì để đính.
			if d["cho_hoa_don"] and not d["tep"]:
				continue
			if not d["tep"] and chung:
				d["loai_chung_tu"] = d["loai_chung_tu"] or loai_chung_tu or None
				d["tep"] = "\n".join(chung)
			if not d["tep"]:
				thieu.append("  · Khoản %d - %s: chưa đính kèm chứng từ" % (i + 1, d["noi_dung"]))
			elif not d["loai_chung_tu"]:
				thieu.append("  · Khoản %d - %s: chưa chọn loại chứng từ" % (i + 1, d["noi_dung"]))
		if thieu:
			frappe.throw(
				"Chi không hoá đơn thì mỗi khoản phải tự mang chứng từ của nó:\n\n%s\n\n"
				"Bấm vào ô đính kèm ngay trên dòng đó để tải giấy tờ lên."
				% "\n".join(thieu)
			)

	doc = frappe.new_doc("Vagabond Ho So TT")
	doc.ma = _sinh_ma()
	doc.loai = LOAI_TKCT
	doc.ngay = nowdate()
	doc.tk_chi = tk_chi
	doc.loai_cp_thue = loai_cp_thue
	# O muc ho so chi con la NHAN cho de nhin tren danh sach: loai that
	# nam o tung dong. De trong het thi lay loai cua khoan dau tien.
	doc.loai_chung_tu = loai_chung_tu or next(
		(d["loai_chung_tu"] for d in sach if d.get("loai_chung_tu")), None
	)
	doc.nha_cung_cap = ma_ncc
	doc.ten_ncc = frappe.db.get_value("Supplier", ma_ncc, "supplier_name") or ma_ncc
	doc.email_ncc = _email_ncc(ma_ncc)
	_dat_buoc_gui(doc, gui_luon)
	doc.nguoi_tao = frappe.session.user
	doc.ghi_chu = (ghi_chu or "").strip()
	for k, v in (_tk_nhan(ma_ncc) or {}).items():
		doc.set(k, v)
	if not doc.ten_nhan:
		doc.ten_nhan = doc.ten_ncc
	for d in sach:
		doc.append("dong", d)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)

	# File da duoc tai len truoc khi ho so ton tai (khong the lam nguoc lai),
	# gio moi tro ve ho so. Dung db.set_value chu khong save: File co validate
	# rieng, ma o day chi can doi con tro.
	_gan_tep_ve_ho_so(doc.name, sach)
	da_gan = sum(len(_tep_cua_dong(d.get("tep"))) for d in sach)
	if loai_cp_thue == CP_KHONG_HOP_LE and not da_gan and not all(d["cho_hoa_don"] for d in sach):
		frappe.throw("Không gắn được chứng từ nào vào hồ sơ, vui lòng thử tải lại file.")

	frappe.db.commit()
	_ghi_vet(doc.name, "Lập hồ sơ chi từ TK công ty %s đ · %d chứng từ trên %d khoản" % (
		_tien(doc.tong_tien), da_gan, len(sach),
	))
	return {"ok": 1, "ma": doc.name, "trang_thai": doc.trang_thai}


def app_cua_phieu_dct(ma_dnc):
	"""Hồ sơ còn sống đã lập từ một phiếu Duyệt chi trước (v871), hoặc None.

	Dò theo dòng nối phiếu chứ không tin ô ho_so_tt trên phiếu: hồ sơ được ghi
	và commit TRƯỚC khi phiếu đổi trạng thái, nên lần bấm lại sau một lỗi giữa
	chừng phải tìm ra hồ sơ cũ thay vì lập hồ sơ thứ hai."""
	r = frappe.db.sql(
		"""select h.name from `tabVagabond Ho So TT Dong` d
		join `tabVagabond Ho So TT` h on h.name = d.parent
		where d.parenttype = 'Vagabond Ho So TT' and d.de_nghi_chi = %s
		and h.trang_thai not in (%s, %s) limit 1""",
		(ma_dnc, TT_TU_CHOI, TT_HUY))
	return r[0][0] if r else None


def lap_tu_duyet_chi_truoc(dnc, tk_chi):
	"""Kế toán duyệt phiếu Duyệt chi trước: máy soạn hồ sơ chi thẳng (v871).

	Anh Việt chốt 16/12/2026: khoản đề nghị nạp tiền trước (ZBS, ShopeeFood,
	Google, TikTok) chỉ KẾ TOÁN duyệt, không qua Thu mua, không qua giám đốc.
	Nên hồ sơ lập ra đi thẳng Đã duyệt, chờ chuyển tiền, chữ ký kế toán là
	người bấm. Đây là chính sách anh đã duyệt cho cổng H10.5.

	Mỗi khoản là trả trước nhà cung cấp chờ hoá đơn (Nợ 331), tài khoản chi
	phí đi theo tờ hoá đơn khi về, đúng luồng v551 của chị Dung. Gọi khi đã
	khoá dòng phiếu (de_nghi_chi.duyet)."""
	cu = app_cua_phieu_dct(dnc.name)
	if cu:
		# Lần trước có thể đã ghi hồ sơ rồi hỏng trước bước duyệt (Codex #824):
		# hồ sơ còn ở Nháp, Chờ kế toán hay Chờ giám đốc thì làm nốt bước duyệt.
		_hoan_tat_duyet_dct(cu, dnc.name)
		return cu
	from vagabond import de_nghi_chi as dc
	dong = [{
		"noi_dung": " - ".join(x for x in (d.get("phan_loai"), d.get("noi_dung")) if x),
		"so_tien": flt(d.get("so_tien")),
		"loai_chi": dc.loai_chi_ho_so(d.get("phan_loai")), "cho_hoa_don": 1, "co_vat": 0,
		"ben_ban": frappe.db.get_value("Supplier", dnc.nha_cung_cap, "supplier_name") or dnc.nha_cung_cap,
		"ngay_hd": nowdate(),
		"ghi_chu": "Duyệt chi trước %s" % dnc.name,
	} for d in (dnc.get("cac_khoan") or [])]
	ra = _lap_chi_cong_ty(ncc=dnc.nha_cung_cap, tk_chi=tk_chi, loai_cp_thue=CP_HOP_LE, dong=dong,
		ghi_chu=("Máy soạn từ đề nghị %s (Duyệt chi trước) của %s. %s" % (
			dnc.name, dnc.get("nguoi_tao") or "", dnc.get("dien_giai") or "")).strip(),
		gui_luon=1, de_nghi_chi=dnc.name)
	ma = ra["ma"]
	_hoan_tat_duyet_dct(ma, dnc.name)
	return ma


TT_CHUA_DUYET_DCT = (TT_NHAP, TT_CHO_FIN, TT_CHO_GD)


def _hoan_tat_duyet_dct(ma, ma_dnc):
	"""Đưa hồ sơ máy soạn từ Duyệt chi trước sang Đã duyệt, chữ ký kế toán là
	người bấm. Dùng chung cho hồ sơ vừa lập và hồ sơ tìm lại sau lỗi giữa chừng;
	hồ sơ đã Đã duyệt hay đã thanh toán thì để nguyên (bấm lại không đổi gì)."""
	doc = frappe.get_doc("Vagabond Ho So TT", ma)
	if doc.trang_thai not in TT_CHUA_DUYET_DCT:
		return
	if not doc.get("fin_boi"):
		doc.fin_boi, doc.fin_luc = frappe.session.user, now_datetime()
	doc.trang_thai = TT_DA_DUYET
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	_ghi_vet(ma, "Duyệt chi trước %s: kế toán duyệt, không qua giám đốc theo quy định Duyệt chi trước." % ma_dnc)


def phieu_dct_da_roi(dong, phieu):
	"""Mã phiếu Duyệt chi trước mà hồ sơ này không còn giữ (THUẦN).

	dong: các dòng hồ sơ (mỗi dòng có de_nghi_chi). phieu: {mã phiếu: {loai,
	ho_so_tt}} đọc từ phiếu. Hồ sơ bị từ chối thì phiếu đã trả về kế toán và có
	thể đã ra hồ sơ thay thế: gửi lại hồ sơ cũ là một khoản chi hai lần
	(Codex #824)."""
	from vagabond import de_nghi_chi as dc
	ra = []
	for d in dong or []:
		ma = ((d.get("de_nghi_chi") if isinstance(d, dict) else getattr(d, "de_nghi_chi", "")) or "").strip()
		r = phieu.get(ma) if ma else None
		if r and dc.la_duyet_truoc(r.get("loai_nghiep_vu")) and r.get("ho_so_tt") != r.get("_ho_so_nay") and ma not in ra:
			ra.append(ma)
	return ra


def phieu_dct_bi_go(ma_cu, ma_moi, la_dct):
	"""Mã phiếu Duyệt chi trước có trên bản đã lưu mà bản đang lưu không còn (THUẦN).

	Liên kết dòng hồ sơ với phiếu Duyệt chi trước là nguồn của hàng rào chống chi
	hai lần, nên không gỡ được ở bất kỳ trạng thái nào (Codex #824 vòng 3: gỡ khi
	hồ sơ còn Từ chối rồi lần lưu sau mới mở lại)."""
	moi = set(ma_moi or [])
	return sorted(m for m in set(ma_cu or []) if m and m not in moi and la_dct(m))


def _ma_phieu_dong(doc):
	return {(getattr(d, "de_nghi_chi", "") or "").strip() for d in ((doc.dong or []) if doc else [])} - {""}


def _chan_go_phieu_dct(doc, cu):
	if not cu:
		return
	from vagabond import de_nghi_chi as dc
	go = phieu_dct_bi_go(_ma_phieu_dong(cu), _ma_phieu_dong(doc),
		lambda m: dc.la_duyet_truoc(frappe.db.get_value(DNC, m, "loai_nghiep_vu")))
	if go:
		frappe.throw(
			"Không gỡ được phiếu Duyệt chi trước %s khỏi hồ sơ %s: liên kết này giữ cho một "
			"đề nghị không bị chi hai lần." % (", ".join(go), doc.name))


def _chan_gui_lai_dct(doc, cu=None):
	"""Hàng rào cho mọi cửa đưa hồ sơ đã chết (Từ chối, Huỷ) sống lại: nút Gửi
	và lưu thẳng qua Document/Desk (Codex #824 vòng 2). cu: bản đã lưu, để người
	gọi không lách được bằng cách xoá ô phiếu trên dòng trong cùng lần lưu."""
	dong = list(doc.dong or []) + list((cu.dong or []) if cu else [])
	ma = sorted({(getattr(d, "de_nghi_chi", "") or "").strip() for d in dong} - {""})
	if not ma:
		return
	phieu = {}
	for m in ma:
		r = frappe.db.get_value(DNC, m, ["loai_nghiep_vu", "ho_so_tt"], as_dict=True, for_update=True) or {}
		r["_ho_so_nay"] = doc.name
		phieu[m] = r
	roi = phieu_dct_da_roi([{"de_nghi_chi": m} for m in ma], phieu)
	if roi:
		frappe.throw(
			"Hồ sơ %s lập từ phiếu Duyệt chi trước %s đã bị trả lại; phiếu đã quay về kế toán "
			"duyệt lại ra hồ sơ mới. Không gửi lại hồ sơ này được, dùng hồ sơ mới của phiếu."
			% (doc.name, ", ".join(roi)))

def _tao_but_toan_tkct(doc, ngay, phuong_thuc):
	"""Chi thẳng từ tài khoản công ty: sinh Journal Entry theo định khoản kế toán chọn.

	Không đi qua Payment Entry vì không có hoá đơn mua nào để xoá công nợ.
	Mỗi dòng một bút toán Nợ; các dòng cùng TK Có thì gộp lại cho sổ gọn.
	"""
	from vagabond.tra_tien_app import chep_unc
	from vagabond import tra_truoc_ncc as ttn

	if not [d for d in doc.dong if flt(d.so_tien) > 0]:
		frappe.throw("Hồ sơ %s không có khoản chi nào." % doc.name)
	# v551 (chị Dung 01/10/2026): khoản chờ hoá đơn là TRẢ TRƯỚC nhà cung cấp,
	# ghi phiếu chi Nợ 331 / Có ngân hàng, không ghi chi phí. Hoá đơn về thì
	# máy phân bổ phiếu chi vào tờ. Khoản còn lại (không hoá đơn) giữ bút
	# toán theo định khoản như trước.
	tien_tt, i_tt, _i_khac = ttn.tach(doc)
	ra = []
	if tien_tt > 0:
		# Dấu trên khoản, đặt TRƯỚC khi lập phiếu: từ đây kế hoạch đối chiếu
		# đọc dấu này, không suy lại từ cờ chờ hoá đơn (còn đổi được sau).
		for i in i_tt:
			doc.dong[i].tra_truoc = 1
		ra.append(ttn.tao_phieu(doc, tien_tt, ngay, phuong_thuc))
	dong = [d for i, d in enumerate(doc.dong) if flt(d.so_tien) > 0 and i not in set(i_tt)]
	if not dong:
		return ", ".join(ra)

	tk_ngan_hang = frappe.db.get_value("Bank Account", doc.tk_chi, "account") if doc.tk_chi else None
	cong_ty = frappe.db.get_single_value("Global Defaults", "default_company")
	ttcp = frappe.db.get_value("Company", cong_ty, "cost_center")

	je = frappe.new_doc("Journal Entry")
	je.voucher_type = "Bank Entry"
	je.company = cong_ty
	je.posting_date = ngay
	je.cheque_no = doc.ma_giao_dich or doc.name
	je.cheque_date = ngay
	je.user_remark = "Hồ sơ thanh toán %s - %s - %s" % (
		doc.name, doc.ten_ncc or doc.nha_cung_cap, NHAN_CP_THUE.get(doc.loai_cp_thue, "")
	)

	gom_co = {}
	for d in dong:
		tk_no = d.tk_no
		if not tk_no:
			frappe.throw("Khoản \"%s\" chưa chọn tài khoản Nợ, chưa hạch toán được." % (d.noi_dung or ""))
		hang = {
			"account": tk_no,
			"debit_in_account_currency": flt(d.so_tien),
			"cost_center": ttcp,
			"user_remark": d.noi_dung or "",
		}
		loai_tk = frappe.db.get_value("Account", tk_no, "account_type")
		if loai_tk in ("Payable", "Receivable"):
			hang["party_type"] = "Supplier" if loai_tk == "Payable" else "Customer"
			hang["party"] = doc.nha_cung_cap
		je.append("accounts", hang)
		tk_co = d.tk_co or tk_ngan_hang
		if not tk_co:
			frappe.throw("Khoản \"%s\" chưa có tài khoản Có." % (d.noi_dung or ""))
		gom_co[tk_co] = gom_co.get(tk_co, 0.0) + flt(d.so_tien)

	for tk_co, tien in gom_co.items():
		hang = {
			"account": tk_co,
			"credit_in_account_currency": flt(tien),
			"cost_center": ttcp,
		}
		loai_tk = frappe.db.get_value("Account", tk_co, "account_type")
		if loai_tk in ("Payable", "Receivable"):
			hang["party_type"] = "Supplier" if loai_tk == "Payable" else "Customer"
			hang["party"] = doc.nha_cung_cap
		je.append("accounts", hang)

	# Ho so tu khai la cha cua but toan nay, y het Payment Entry o
	# `_tao_but_toan`. Truoc v445 nhanh nay KHONG co dau vet nguoc: bam lai
	# sau khi mat phan hoi thi khong co cach nao tim lai but toan da sinh,
	# nen sinh them mot cai nua (Codex #225 R1).
	je.vgb_ho_so_tt = doc.name
	je.flags.ignore_permissions = True
	je.insert(ignore_permissions=True)
	chep_unc(doc.name, "Journal Entry", je.name)
	je.submit()
	# KHONG commit o day. Ham ngoai (`danh_dau_da_tra`) giu MOT giao dich cho
	# ca but toan lan trang thai ho so; commit som o day la nha khoa ho so
	# trong khi ho so van "Da duyet" (Codex #225 R1).
	ra.append(je.name)
	return ", ".join(ra)


def _bank_account_quy():
	"""Bank Account cua quy tam ung dang dung, de lay sao ke mac dinh.

	Truoc 28/08/2026 ham nay go cung 1411, tuc quy OCB. Anh Viet bo tai
	khoan OCB ngay 28/08/2026, nen go cung nhu vay la man hinh doi mai mot
	sao ke khong bao gio ve nua.

	Nay hoi ca nhom 141 nhung CHI LAY TAI KHOAN CON BAT. Tat mot tai khoan
	ben Next la ham nay tu chuyen sang cai con lai, khong phai sua ma nguon.
	Uu tien 1411 neu no van con bat, de nhung ky so lieu cu doc ra khong
	doi cho.
	"""
	dang = frappe.get_all(
		"Bank Account",
		filters={
			"is_company_account": 1,
			"disabled": 0,
			"account": ["like", TK_NHOM_TAM_UNG + "%"],
		},
		fields=["name", "account"],
		order_by="name asc",
		limit_page_length=0,
	)
	if not dang:
		return None
	for b in dang:
		if str(b.get("account") or "").strip().startswith(TK_QUY_TAM_UNG):
			return b["name"]
	return dang[0]["name"]


def _kiem_gd_hoan_ung(dong, nguoi_ung):
	"""Giao dịch sao kê nối vào hoá đơn hoàn ứng phải là khoản CHI RA từ tài
	khoản của chính người được hoàn ứng. Trùng giao dịch giữa các hồ sơ thì
	cửa lưu hồ sơ (doctype validate, khoa_ma_giao_dich) chặn như mọi luồng."""
	from vagabond.hoan_ung_noi_bo import giao_dich, loi_gd_hoan_ung

	ma = [d["ma_giao_dich"] for d in dong if d.get("ma_giao_dich")]
	if not ma:
		return
	nguoi = (nguoi_ung or "").strip()
	kq = ds_tk_hoan_ung(nguoi)
	# Codex #545 vòng 1: người chưa gắn tài khoản nào vào quỹ tạm ứng thì danh
	# sách là bản ĐOÁN (tài khoản của người khác, hoặc mọi tài khoản công ty).
	# Bản đoán chỉ để chọn tài khoản nhận tiền, không phải bằng chứng ai đã
	# chi: nhận nó thì khoản chi của người khác thành chứng từ cho người này.
	if cint(kq.get("doan")):
		frappe.throw(
			"Người được hoàn ứng chưa gắn tài khoản ngân hàng nào vào quỹ tạm ứng, nên chưa nối được "
			"giao dịch sao kê. Nhờ Kế toán gắn tài khoản của người này vào 1411 trên Desk, hoặc bỏ nối sao kê.",
			title="Giao dịch sao kê chưa đúng")
	# Chỉ tài khoản thật sự đứng tên người này (chủ là đúng mã nhà cung cấp).
	tk = {x["ma"] for x in kq.get("tk") or [] if (x.get("nguoi") or "") == nguoi}
	for m in ma:
		loi = loi_gd_hoan_ung(giao_dich(m), tk, m)
		if loi:
			frappe.throw(loi, title="Giao dịch sao kê chưa đúng")


def _gd_da_gom():
	"""Mã giao dịch đã có chủ: nằm trong một hồ sơ còn hiệu lực, hoặc là tiền
	hoàn cọc khách đã nối phiếu hoàn cọc (v1023). MỘT nguồn cho màn Sao kê quỹ
	tạm ứng và màn tìm giao dịch để nối hoá đơn hoàn ứng."""
	from vagabond import hoan_coc

	rows = frappe.db.sql(
		"""select d.ma_giao_dich from `tabVagabond Ho So TT Dong` d
		inner join `tabVagabond Ho So TT` p on p.name = d.parent
		where ifnull(d.ma_giao_dich, '') != ''
		and p.trang_thai in ('Nhap', 'Cho ke toan', 'Cho giam doc', 'Da duyet', 'Da thanh toan')""",
		as_dict=True,
	)
	return set((r["ma_giao_dich"] or "").strip() for r in rows) | set(hoan_coc.gd_da_giu())


@frappe.whitelist()
def sepay_ocb(so_ngay=60, chi_chua_gom=1, tai_khoan=None):
	"""Giao dịch CHI RA từ quỹ tạm ứng OCB, để Uyên tick thay vì gõ tay.

	Anh Việt 13/08/2026: *"tất cả các loại hoàn ứng thì đều là trả lại tiền
	đã ứng cho tài khoản OCB của Uyên"*. Đúng vậy, nên nguồn đáng tin nhất
	không phải trí nhớ mà là sao kê: mỗi khoản đã chi đều có một giao dịch
	ngân hàng với ngày, số tiền và nội dung sẵn.

	Lấy giao dịch làm gốc thì hai cái lợi: số tiền và ngày không thể gõ sai,
	và mỗi khoản gắn đúng một giao dịch nên số dư quỹ 1411 tự khớp. Bỏ sẵn
	giao dịch đã nằm trong hồ sơ khác - tick vào cũng bị chặn lúc lưu.
	"""
	_kiem(VAI_LAP, "xem giao dịch quỹ tạm ứng")
	# Anh Viet 22/08/2026 mo them cua sao ke ACB. Truyen tai khoan thi doc
	# dung tai khoan do; bo trong thi giu nguyen nep cu, tu tim quy 1411.
	# Mot ham cho ca hai ngan hang, khong tach doi: tach doi la sau nay sua
	# mot ben quen ben kia.
	tk = (tai_khoan or "").strip() or _bank_account_quy()
	if not tk:
		return {"rows": [], "loi": "Chưa khai Bank Account nào trỏ vào tài khoản %s." % TK_QUY_TAM_UNG}
	if not frappe.db.exists("Bank Account", tk):
		return {"rows": [], "loi": "Không có tài khoản ngân hàng %s." % tk}
	ds = frappe.get_all(
		"Bank Transaction",
		filters={
			"bank_account": tk,
			"withdrawal": [">", 0],
			"date": [">=", add_days(nowdate(), -int(so_ngay or 60))],
			"docstatus": ["<", 2],
		},
		fields=["name", "date", "withdrawal", "description", "reference_number", "status"],
		order_by="date desc, creation desc",
		limit_page_length=0,
	)
	da_gom = _gd_da_gom() if cint(chi_chua_gom) else set()
	ra = []
	for r in ds:
		ma = (r.reference_number or r.name or "").strip()
		if ma in da_gom or r.name in da_gom:
			continue
		ra.append({
			"ma_giao_dich": ma,
			"ngay": str(r.date or ""),
			"so_tien": flt(r.withdrawal),
			"noi_dung": (r.description or "").strip(),
			"trang_thai": r.status or "",
		})
	nh = frappe.db.get_value("Bank Account", tk, ["bank", "bank_account_no"], as_dict=True) or {}
	from vagabond import hoan_coc

	return {
		"rows": ra,
		# v1023: phiếu hoàn cọc chưa nối thì lệnh trả khách còn nằm lẫn trong danh sách này.
		"hoan_coc_cho": hoan_coc.chua_noi(tk),
		"tong": sum(x["so_tien"] for x in ra),
		"tai_khoan": tk,
		"ngan_hang": (nh.get("bank") or "").strip(),
		"so_tk": (nh.get("bank_account_no") or "").strip(),
		"so_gd": len(ra),
	}


@frappe.whitelist()
def ds_nguoi_ung(tu_khoa=""):
	"""Nhà cung cấp để chọn làm người được hoàn ứng.

	Bày sẵn những người đã từng đứng tên hồ sơ hoàn ứng lên đầu - ở tiệm
	chỉ vài người ứng tiền, ngày nào cũng phải cuộn hết danh sách nhà cung
	cấp thì mệt.
	"""
	_kiem(VAI_LAP, "lập hồ sơ hoàn ứng")
	hay = frappe.get_all(
		"Vagabond Ho So TT",
		filters={"loai": ["in", [LOAI_HU, LOAI_HU_HD]]},
		fields=["nha_cung_cap", "ten_ncc"],
		order_by="creation desc",
		limit_page_length=200,
	)
	quen, thu_tu = {}, []
	for r in hay:
		if r.nha_cung_cap not in quen:
			quen[r.nha_cung_cap] = r.ten_ncc or r.nha_cung_cap
			thu_tu.append(r.nha_cung_cap)

	from vagabond import tim_kiem

	q = (tu_khoa or "").strip()
	ds = frappe.get_all(
		"Supplier",
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		filters=tim_kiem.them_loc({"disabled": 0}, "Supplier", q, ["name", "supplier_name", "tax_id"]),
		fields=["name", "supplier_name"],
		order_by="supplier_name asc", limit_page_length=300,
	)
	ten = {r.name: (r.supplier_name or r.name) for r in ds}
	ra = [{"ncc": m, "ten": quen[m], "hay_dung": 1} for m in thu_tu if not q or q.lower() in (quen[m] or "").lower()]
	da_co = set(thu_tu)
	for r in ds:
		if r.name in da_co:
			continue
		ra.append({"ncc": r.name, "ten": ten[r.name], "hay_dung": 0})
	return {"ncc": ra, "mon": {"co_vat": MON_CO_VAT, "khong_vat": MON_KHONG_VAT}}



@frappe.whitelist()
def ds_tk_cong_ty():
	"""Các tài khoản ngân hàng của công ty dùng để chi thẳng.

	Bỏ quỹ tạm ứng 1411 ra: quỹ đó là tiền Uyên ứng, không phải tiền công ty,
	chi từ đó là luồng hoàn ứng chứ không phải luồng này.
	"""
	_kiem(VAI_LAP | VAI_FIN, "xem tài khoản ngân hàng công ty")
	return {"tk": _tk_cong_ty()}


def _tk_cong_ty(cong_ty=None):
	"""Danh sách tài khoản công ty được chi. Một nguồn cho ô chọn và cửa ghi."""
	loc = {"is_company_account": 1, "disabled": 0}
	if cong_ty:
		loc["company"] = cong_ty
	ra = []
	for b in frappe.get_all(
		"Bank Account",
		filters=loc,
		fields=["name", "account_name", "bank", "bank_account_no", "account"],
		limit_page_length=0,
	):
		if not b.account:
			continue
		if str(b.account).strip().startswith(TK_NHOM_TAM_UNG):
			continue
		ra.append({
			"ma": b.name,
			"ten": b.account_name or b.name,
			"ngan_hang": b.bank or "",
			"so_tk": b.bank_account_no or "",
			"tk_so_cai": b.account,
		})
	return ra


def _kiem_tk_ghi_so_duoc(ma_tk, vai="Nợ"):
	"""Chặn tài khoản không ghi sổ được NGAY LÚC NHẬN, không để tới lúc ghi sổ.

	Ba điều kiện, ĐỌC LẠI TỪ MÁY CHỦ chứ không tin bản danh mục ở máy người
	dùng: đúng công ty của chứng từ, chưa ngưng dùng, và không phải tài khoản
	nhóm. Đúng ba điều kiện mà `ds_tai_khoan` đang lọc.

	Vì sao phải đọc lại: ô chọn giữ danh mục trong `huTkDs` suốt phiên. Ai mở
	app từ sáng rồi kế toán khoá một tài khoản lúc trưa thì chiều họ vẫn thấy
	và vẫn chọn được cái đã khoá. Codex nêu vòng năm trên PR #211.
	"""
	from vagabond import chon_ncc

	ho_so = None
	if ma_tk:
		ho_so = frappe.db.get_value(
			"Account", ma_tk, ["company", "disabled", "is_group"], as_dict=True)
	loi = chon_ncc.loi_tk_khong_ghi_so_duoc(ma_tk, ho_so, _cong_ty_chung_tu(), vai)
	if loi:
		frappe.throw(loi, title="Tài khoản không ghi sổ được")


def _cong_ty_chung_tu():
	"""Công ty mà mọi bút toán của phần hồ sơ thanh toán ghi vào.

	Một chỗ duy nhất, để ô chọn tài khoản và cửa nhận dữ liệu không bao giờ
	lệch nhau. Đổi chỗ này là đổi cả hai.
	"""
	return frappe.db.get_single_value("Global Defaults", "default_company")


@frappe.whitelist()
def ds_tai_khoan(tu_khoa="", gioi_han=40):
	"""Tra tài khoản sổ cái cho kế toán tự định khoản trên điện thoại.

	`gioi_han=0` nghĩa là LẤY HẾT danh mục, không cắt. Màn hình dùng đường đó
	để bày cả danh mục vào ô chọn rồi lọc ngay trên máy, khỏi bắt người ta
	đoán từ khoá trước khi được nhìn thấy gì.

	Hệ thống tài khoản là bảng có hạn, vài trăm dòng, nên lấy hết là an toàn.
	Đừng bắt chước chỗ này cho hoá đơn hay chứng từ: những bảng đó lớn dần
	theo thời gian.
	"""
	_kiem(VAI_LAP | VAI_FIN, "tra hệ thống tài khoản")
	q = (tu_khoa or "").strip()
	# Loc theo CONG TY cua chung tu. But toan o `_tao_but_toan_tkct` lay cong
	# ty tu `Global Defaults.default_company`, nen danh muc bay ra phai cung
	# mot cong ty do, khong thi nguoi ta chon duoc mot tai khoan ma toi luc ghi
	# so ERPNext moi tu choi. Ngay 06/09/2026 site that co 158 tai khoan dang
	# dung thi 14 tai khoan duoi "- TVD" thuoc cong ty demo.
	loc = {"is_group": 0, "disabled": 0, "company": _cong_ty_chung_tu()}
	# Phep tinh so dong toi da nam o `chon_ncc.gioi_han_tk`, la phep THUAN nen
	# ca kiem goi that duoc chu khong chi do chuoi trong ma nguon (Codex neu
	# tren PR #207). Dau vao xau thi NEM LOI CO CHU, khong doan bua.
	from vagabond import chon_ncc

	try:
		han = chon_ncc.gioi_han_tk(gioi_han)
	except chon_ncc.GioiHanXau:
		frappe.throw(
			"Số dòng tối đa gửi lên không đọc được: %r. Gửi số nguyên không âm, "
			"hoặc gửi 0 để lấy hết danh mục, hoặc bỏ hẳn ô này để lấy %d dòng "
			"như mặc định." % (gioi_han, chon_ncc.HAN_TK_MAC_DINH),
			title="Số dòng tối đa không hợp lệ",
		)
	ds = []
	if q:
		from vagabond import tim_kiem

		ds = frappe.get_all(
			"Account",
			# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
			filters=tim_kiem.them_loc(loc, "Account", q, ["name", "account_name", "account_number"]),
			fields=["name", "account_name", "account_type", "root_type"],
			order_by="name asc", limit_page_length=han,
		)
	else:
		ds = frappe.get_all(
			"Account", filters=loc,
			fields=["name", "account_name", "account_type", "root_type"],
			order_by="name asc", limit_page_length=han,
		)
	return {"tk": [{
		"ma": a.name, "ten": a.account_name or a.name,
		"loai": a.root_type or "",
	} for a in ds]}


def _sinh_hoa_don_hoan_ung(doc):
	"""Dựng hoá đơn mua cho các khoản gõ tay, gắn ngược lại vào dòng hồ sơ.

	Chia làm hai kiểu, có lý do kế toán chứ không phải cho vui:
	  - Khoản CÓ hoá đơn VAT: mỗi số hoá đơn một Hoá đơn mua riêng, vì kê
	    khai thuế đầu vào đi theo từng số hoá đơn.
	  - Khoản KHÔNG có hoá đơn: gom hết vào MỘT hoá đơn mua nhiều dòng, đỡ
	    rác sổ.

	KHÔNG tự tách thuế GTGT: máy không biết thuế suất từng khoản, đoán bừa
	là sai số kê khai. Tổng ghi đúng bằng số tiền Uyên gõ; kế toán mở hoá
	đơn bên Next thêm dòng thuế nếu cần khấu trừ.
	"""
	da_co = [d.hoa_don for d in doc.dong if d.hoa_don]
	if da_co:
		return da_co

	for mon in (MON_CO_VAT, MON_KHONG_VAT):
		if not frappe.db.exists("Item", mon):
			frappe.throw(
				"Chưa có mã món <b>%s</b> trong hệ. Đây là mã dùng cho hàng mua lẻ không nhập kho; nhờ Kế toán tạo trước rồi duyệt lại." % mon
			)

	cong_ty = frappe.db.get_single_value("Global Defaults", "default_company")
	if not cong_ty:
		ds_ct = frappe.get_all("Company", pluck="name", limit_page_length=2)
		cong_ty = ds_ct[0] if ds_ct else None
	if not cong_ty:
		frappe.throw("Chưa khai công ty mặc định nên chưa lập được hoá đơn mua.")

	def _mot_hd(cac_dong, so_hd, ngay_hd, mon):
		pi = frappe.new_doc("Purchase Invoice")
		pi.company = cong_ty
		pi.supplier = doc.nha_cung_cap
		pi.set_posting_time = 1
		pi.posting_date = ngay_hd or doc.ngay or nowdate()
		# v531 (anh Việt 27/09/2026): KHÔNG lấy mã hồ sơ điền vào ô số hoá
		# đơn. Tờ không có hoá đơn thì ô này để trống; mã hồ sơ đã nằm ở
		# ghi chú bên dưới. Trước đây HDM-26-08-00027 mang "APP.26.08.004",
		# trông như có số hoá đơn rồi bị nối làm căn cứ hợp lệ tính thuế.
		if so_hd:
			pi.bill_no = so_hd
		pi.bill_date = ngay_hd or doc.ngay
		pi.due_date = doc.ngay or nowdate()
		pi.update_stock = 0
		pi.remarks = "Hoàn ứng %s - %s" % (doc.name, doc.ten_ncc or doc.nha_cung_cap)
		for d in cac_dong:
			mo_ta = d.noi_dung or ""
			if d.ben_ban:
				mo_ta += " (mua của %s)" % d.ben_ban
			if d.loai_chi:
				mo_ta += " [%s]" % d.loai_chi
			pi.append("items", {
				"item_code": mon,
				"item_name": (d.noi_dung or mon)[:140],
				"description": mo_ta,
				"qty": 1,
				"rate": flt(d.so_tien),
				"uom": frappe.db.get_value("Item", mon, "stock_uom") or "Nos",
			})
		pi.flags.ignore_permissions = True
		pi.insert(ignore_permissions=True)
		pi.submit()
		return pi.name

	# v531: khoản đánh dấu CÓ hoá đơn VAT thì phải có số hoá đơn thật, mỗi số
	# một tờ. Hồ sơ đã lọt qua cửa gửi duyệt từ trước v531 dừng ở đây, trước
	# khi sinh gì vào sổ.
	_chan_vat_thieu_so([_dong_dict(d) for d in doc.dong])
	sinh = []
	try:
		co_vat = [d for d in doc.dong if cint(d.co_vat)]
		khong_vat = [d for d in doc.dong if not cint(d.co_vat)]
		for d in co_vat:
			ten_pi = _mot_hd([d], d.so_hd_ncc, d.ngay_hd, MON_CO_VAT)
			d.db_set("hoa_don", ten_pi, update_modified=False)
			sinh.append(ten_pi)
		if khong_vat:
			ngay = min([getdate(d.ngay_hd) for d in khong_vat if d.ngay_hd] or [getdate(doc.ngay or nowdate())])
			ten_pi = _mot_hd(khong_vat, None, ngay, MON_KHONG_VAT)
			for d in khong_vat:
				d.db_set("hoa_don", ten_pi, update_modified=False)
			sinh.append(ten_pi)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: sinh hoa don hoan ung %s" % doc.name)
		frappe.throw(
			"Không lập được hoá đơn mua cho hồ sơ hoàn ứng %s. Hồ sơ giữ nguyên "
			"ở bước chờ giám đốc, chưa có gì vào sổ. Nhờ Kế toán xem lại mã món "
			"%s / %s và kỳ kế toán rồi duyệt lại." % (doc.name, MON_CO_VAT, MON_KHONG_VAT)
		)
	frappe.db.commit()
	_ghi_vet(doc.name, "Sinh hoá đơn mua cho hoàn ứng: %s" % ", ".join(sinh))
	return sinh


def _email_ncc(ma):
	"""Email nhà cung cấp: ưu tiên liên hệ chính, rồi tới email trên hồ sơ."""
	e = frappe.db.get_value("Supplier", ma, "email_id")
	if e:
		return e
	lh = frappe.db.get_value("Supplier", ma, "supplier_primary_contact")
	if lh:
		e = frappe.db.get_value("Contact", lh, "email_id")
		if e:
			return e
	rows = frappe.db.sql(
		"""select c.email_id from `tabContact` c
		inner join `tabDynamic Link` l on l.parent = c.name
		where l.link_doctype = 'Supplier' and l.link_name = %s
		and ifnull(c.email_id, '') != '' limit 1""",
		ma,
	)
	return rows[0][0] if rows else ""


# ------------------------------------------------------------------ danh sách


def _cho_doi_chieu_sau(doc):
	"""Lý do được giữ làm lịch sử; chỉ hết chờ khi phân bổ lõi đã đủ."""
	if doc.get("trang_thai") != TT_DA_TRA or not doc.get("vgb_tt_ly_do_som"):
		return False
	if not doc.get("dong"):
		doc = frappe.get_doc("Vagabond Ho So TT", doc.get("name") or doc.get("ma"))
	can = _so_phai_chuyen(doc, _do_chinh_xac())["con"]
	if can <= 0:
		return False
	# #477 (Codex): JE cấn tạm ứng không phải tiền ra ngân hàng, không tính
	# vào phần sao kê đã đối chiếu (cùng cách doi_chieu_app.noi_but_toan lọc).
	bo = [b for b in _but_toan_cua_ho_so(doc.name) if b["name"] != doc.get("vgb_can_ung")]
	da = 0.0
	for ct in bo:
		for r in frappe.get_all("Bank Transaction Payments", filters={
			"payment_document": ct["doctype"], "payment_entry": ct["name"]},
			fields=["allocated_amount"], limit_page_length=0):
			da += flt(r.allocated_amount)
	return da + 0.001 < can


@frappe.whitelist()
def danh_sach(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None):
	_kiem_cua_doc_cu()
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán")
	return _doc_danh_sach(trang_thai=trang_thai, ncc=ncc, tu=tu, den=den, tu_khoa=tu_khoa, so_ngay=so_ngay, loai=loai, loai_cp_thue=loai_cp_thue, tk_chi=tk_chi)


def _doc_danh_sach(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None, cong_ty=None, chi_doc=False):
	"""Màn Hồ sơ thanh toán: danh sách kèm đếm theo trạng thái cho chip.

	`tk_chi` lọc theo tài khoản ngân hàng công ty đã chi. Lọc ở CUỐI hàm y
	hệt `trang_thai`, không đưa vào `loc` của `get_all`: bảng chip phải đếm
	trên bộ CHƯA lọc, đưa vào `loc` thì bấm một chip xong các chip kia rỗng
	hết và không bấm lại được.
	"""

	if tu and den:
		loc = {"ngay": ["between", [str(tu), str(den)]]}
	else:
		loc = {"ngay": [">=", add_days(nowdate(), -int(so_ngay or 90))]}
	if cong_ty is not None:
		loc["name"] = ["in", _ma_doc_cong_ty(cong_ty)]
	if ncc:
		loc["nha_cung_cap"] = ncc
	if loai:
		loc["loai"] = dieu_kien(loai)
	if loai_cp_thue:
		loc["loai_cp_thue"] = loai_cp_thue
	ds = frappe.get_all(
		"Vagabond Ho So TT",
		filters=loc,
		fields=[
			"name", "ma", "loai", "ngay", "nha_cung_cap", "ten_ncc", "trang_thai",
			"tong_tien", "da_tra", "da_tam_ung", "con_lai",
			"han_tra_som_nhat", "nguoi_tao",
			"fin_boi", "gd_boi", "ngay_thanh_toan", "ma_giao_dich",
			"email_da_gui", "ly_do_tu_choi", "ghi_chu",
			"loai_cp_thue", "tk_chi", "unc_tep", "vgb_tt_ly_do_som",
		],
		order_by="ngay desc, creation desc",
		limit_page_length=0,
	)
	so_dong = {}
	khoan_cua = {}
	cho_hoa_don, da_noi_hoa_don = {}, {}
	if ds:
		# Dem bang get_all chu khong viet SQL "in %s": danh sach mot phan tu
		# thi tuple Python ra ('X',) va cu phap SQL do khong chac chan giua
		# cac ban MariaDB.
		for d in frappe.get_all(
			"Vagabond Ho So TT Dong",
			filters={"parent": ["in", [r.name for r in ds]]},
			fields=["parent", "cho_hoa_don", "hoa_don_bo_sung", "hoa_don", "so_tien", "tk_no", "tra_truoc"],
			limit_page_length=0,
		):
			so_dong[d.parent] = so_dong.get(d.parent, 0) + 1
			khoan_cua.setdefault(d.parent, []).append(d)
		# v530: hồ sơ có tờ nối mức hồ sơ thì khoản chờ chưa nối kiểu cũ tính
		# theo mức phủ của cả hồ sơ: phủ đủ là đã nối, chưa đủ là còn chờ.
		# Codex #374 vòng 5: gắn cờ công nợ bằng CÙNG hàm màn chi tiết dùng,
		# rồi đếm bằng một hàm thuần duy nhất; không tự tính mức phủ ở đây.
		from vagabond.ho_so_bo_sung import _co_hd_sau, gan_cong_no
		from vagabond.hoa_don_sau import dem_theo_ho_so
		lk = {}
		if _co_hd_sau():
			for r in frappe.get_all("Vagabond Ho So TT HD Sau",
					filters={"parent": ["in", [r.name for r in ds]]},
					fields=["parent", "tien_khop"], limit_page_length=0):
				lk.setdefault(r.parent, []).append(r)
		loai_tk = {}
		for cha in lk:
			gan_cong_no(khoan_cua.get(cha, []), loai_tk)
		cho_hoa_don, da_noi_hoa_don = dem_theo_ho_so(khoan_cua, lk)

	from vagabond.doi_chieu_app import canh_bao_mo_lai
	canh_bao = canh_bao_mo_lai(ds)
	doi_ten = _bo_doi_ten_trong_luot()
	hom_nay = getdate(nowdate())
	q = (tu_khoa or "").strip().lower()
	ra = []
	for r in ds:
		o = dict(r)
		if chi_doc:
			for key in ("tk_chi", "ma_giao_dich", "unc_tep"):
				o[key] = ""
		o["canh_bao_doi_chieu"] = canh_bao.get(r.name, "")
		o["so_hd"] = so_dong.get(r.name, 0)
		o["so_cho_hoa_don"] = cho_hoa_don.get(r.name, 0)
		o["so_da_noi_hoa_don"] = da_noi_hoa_don.get(r.name, 0)
		o["nhan"] = "Đã duyệt, cần kiểm tra lại" if o["canh_bao_doi_chieu"] else NHAN.get(r.trang_thai, r.trang_thai)
		o["loai"] = r.loai or "NCC"
		o["nhan_cp_thue"] = NHAN_CP_THUE.get(r.loai_cp_thue, "")
		# Ho so nao con thieu uy nhiem chi. De chi Dung nhin mot cai la biet
		# to nao can tai UNC ve truoc, khoi mo tung ho so ra do.
		o["co_unc"] = 0 if chi_doc else (1 if tach_ma_unc(r.get("unc_tep")) else 0)
		o["nguoi_tao_ten"] = doi_ten(r.nguoi_tao)
		o["fin_ten"] = doi_ten(r.fin_boi)
		o["gd_ten"] = doi_ten(r.gd_boi)
		o["tre_ngay"] = (
			(hom_nay - getdate(r.han_tra_som_nhat)).days
			if r.han_tra_som_nhat
			and getdate(r.han_tra_som_nhat) < hom_nay
			and r.trang_thai not in (TT_DA_TRA, TT_TU_CHOI, TT_HUY)
			else 0
		)
		if q and q not in ((r.ma or "") + " " + (r.ten_ncc or "") + " " + (r.ghi_chu or "")).lower():
			continue
		ra.append(o)

	# GHEP PHIEU TRA TRUOC VAO CUNG DANH SACH.
	#
	# Uyen 03/09/2026: lap phieu tra truoc xong thi tren app khong thay no o
	# dau. Dung vay: phieu tra truoc la Payment Entry, con vong lap tren chi
	# doc bang "Vagabond Ho So TT". Man Duyet phieu chi co thay, nhung man do
	# chia tab theo VAI nen nguoi lap khong mang vai duyet la khong thay buoc
	# nao. Ghep vao day de phieu quay ve dung cho nguoi ta di tim.
	#
	# Chi ghep khi nguoi dung dang xem "tat ca" hoac dang loc dung chip tra
	# truoc. Hong thi bo qua chu khong lam chet ca man: danh sach ho so that
	# quan trong hon cai cua so nhin them nay.
	if khop_loc(loai, LOAI_TRA_TRUOC):
		try:
			from vagabond import tra_truoc as tt

			phieu = []
			for o in tt.gom_phieu(so_ngay=so_ngay, tu=tu, den=den, tu_khoa=tu_khoa, **({"cong_ty": cong_ty, "chi_doc": True} if chi_doc else {})):
				if ncc and o.get("nha_cung_cap") != ncc:
					continue
				o["nhan"] = NHAN.get(o["trang_thai"], o["trang_thai"])
				o["nhan_cp_thue"] = ""
				o["nguoi_tao_ten"] = doi_ten(o.get("nguoi_tao"))
				o["fin_ten"] = ""
				o["gd_ten"] = ""
				phieu.append(o)
			ra.extend(phieu)
			_dau_thu_tra_truoc(phieu)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: ghep phieu tra truoc loi")
		ra.sort(key=lambda o: str(o.get("ngay") or ""), reverse=True)

	from vagabond.chip_ho_so_tt import chip_cua_dong, NHAN as NHAN_CHIP, MO_TA as MO_TA_CHIP
	for o in ra:
		o["cho_doi_chieu_sau"] = _cho_doi_chieu_sau(o)
		o["chip_nghiep_vu"] = chip_cua_dong(o)
	dem, tien = {}, {}
	for o in ra:
		dem[o["trang_thai"]] = dem.get(o["trang_thai"], 0) + 1
		tien[o["trang_thai"]] = tien.get(o["trang_thai"], 0) + flt(o["tong_tien"])
	# Chi bay chip cho nhung tai khoan CO THAT trong ky dang xem. Bay ca danh
	# muc ngan hang thi phan lon chip bam vao ra rong.
	tk_co = []
	for o in ra:
		t = (o.get("tk_chi") or "").strip()
		if t and t not in tk_co:
			tk_co.append(t)
	tk_co.sort()

	loc_ra = [o for o in ra if khop_loc(trang_thai, o["trang_thai"])]
	if tk_chi:
		loc_ra = [o for o in loc_ra if khop_loc(tk_chi, o.get("tk_chi"))]
	return {
		"rows": loc_ra,
		"tong_dong": len(loc_ra),
		"tong_tien": sum(flt(o["tong_tien"]) for o in loc_ra),
		"tat_ca": len(ra),
		"dem": dem,
		"tien": tien,
		"trang_thai_co": THU_TU,
		"tk_chi_co": tk_co,
		"nhan": NHAN,
		"nhan_chip": NHAN_CHIP,
		"mo_ta_chip": MO_TA_CHIP,
		"quyen": {
			"lap": 1 if (VAI_LAP & _vai()) else 0,
			"fin": 1 if (VAI_FIN & _vai()) else 0,
			"gd": 1 if (VAI_GD & _vai()) else 0,
			"ngoai_le_sepay": 1 if ({"Accounts Manager", "System Manager"} & _vai()) else 0,
		},
	}


def _truong_hddt_pi():
	"""Những cột trên Hoá đơn mua đang giữ thông tin hoá đơn điện tử.

	Dò theo meta chứ không viết cứng tên cột: các trường này do bên m-invoice
	sinh ra, đặt cứng thì hôm nào đội kia đổi tên là màn hình trống trơn mà
	không ai biết vì sao.
	"""
	ra = []
	try:
		meta = frappe.get_meta("Purchase Invoice")
	except Exception:
		return ra
	for f in meta.fields:
		ten = (f.fieldname or "").lower()
		if f.fieldtype in ("Section Break", "Column Break", "Tab Break", "HTML"):
			continue
		if "hddt" in ten or "minvoice" in ten or "m_invoice" in ten or "hoa_don_dien_tu" in ten:
			ra.append((f.fieldname, f.label or f.fieldname))
	return ra


def _da_ghi_so(doctype, ten_ds):
	"""Lọc lấy những chứng từ ĐÃ GHI SỔ (docstatus = 1), giữ nguyên thứ tự.

	Nháp (0) và đã huỷ (2) đều bị loại. Hàm gọn để ca kiểm gọi thẳng.
	"""
	if not ten_ds:
		return []
	try:
		ok = {
			r["name"]
			for r in frappe.get_all(
				doctype,
				filters={"name": ["in", list(ten_ds)], "docstatus": 1},
				fields=["name"],
				limit_page_length=0,
			)
		}
	except Exception:
		return list(ten_ds)
	return [x for x in ten_ds if x in ok]


def _ho_so_chung_tu(ten_pi, cong_ty=None, hop_le=None, name=None, cua="apptt"):
	"""Đơn mua hàng, phiếu nhập kho và bản scan gắn với một hoá đơn mua.

	Anh Việt 13/08/2026: "trong APP cũng chưa thấy hiển thị PO và Phiếu Nhập
	kho, bản scan chứng từ nhập kho của bên Kiên đính kèm vào".
	"""
	po, pnk = [], []
	try:
		for r in frappe.get_all(
			"Purchase Invoice Item",
			filters={"parent": ten_pi},
			fields=["purchase_order", "purchase_receipt"],
			limit_page_length=0,
		):
			if r.purchase_order and r.purchase_order not in po:
				po.append(r.purchase_order)
			if r.purchase_receipt and r.purchase_receipt not in pnk:
				pnk.append(r.purchase_receipt)
	except Exception:
		pass

	# CHI LAY CHUNG TU DA GHI SO (docstatus = 1).
	#
	# Anh Viet 23/08/2026: *"he thong dang keo/noi nham ban in PNK Nhap (ban
	# cho kiem dem, khong co so thuc nhan)"*.
	#
	# Da doi chieu tren site: rieng ho so APP.26.08.011 thi PNK-2026-00054
	# dang docstatus 1, so thuc nhan day du, va to giay trong bo ho so la ANH
	# SCAN kho dinh kem chu khong phai ban in may sinh ra. Nghia la ca do
	# khong phai do doan nay.
	#
	# Nhung van chot lai, vi hien tai KHONG co bo loc nao ca: mot phieu nhap
	# con nhap ma lot vao day thi bo ho so mang so luong chua kiem dem di
	# duyet chi tien. Doc chung tu da huy (docstatus 2) cung vay. Chan o day
	# re hon nhieu so voi phat hien sau khi tien da chuyen.
	po = _da_ghi_so("Purchase Order", po)
	pnk = _da_ghi_so("Purchase Receipt", pnk)
	if cong_ty is not None:
		po = frappe.get_all("Purchase Order", filters={"name": ["in", po], "company": cong_ty}, pluck="name", limit_page_length=0) if po else []
		pnk = frappe.get_all("Purchase Receipt", filters={"name": ["in", pnk], "company": cong_ty}, pluck="name", limit_page_length=0) if pnk else []
	kw = {"hop_le": hop_le, "name": name, "cua": cua} if hop_le is not None else {}
	scan = _dinh_kem([("Purchase Invoice", ten_pi)]
		+ [("Purchase Order", x) for x in po]
		+ [("Purchase Receipt", x) for x in pnk], **kw)
	return {"po": po, "pnk": pnk, "scan": scan}


def _unc_cho_man(name):
	"""Danh sách uỷ nhiệm chi của hồ sơ, dạng màn hình đọc được."""
	from vagabond.tra_tien_app import ds_unc_tho

	ra = []
	try:
		for f in ds_unc_tho(name):
			ra.append({
				"file": f.name, "ten": ths.ten_hien(f),
				"url": f.file_url or "", "co": cint(f.file_size),
			})
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc danh sach UNC")
	return ra


def _dinh_kem(cap, hop_le=None, name=None, cua="apptt"):
	"""File đính kèm của một loạt chứng từ, gộp lại thành một danh sách."""
	if hop_le is not None:
		ma = []
		for dt, dn in cap:
			ma += frappe.get_all("File", filters={"attached_to_doctype": dt,
				"attached_to_name": dn, "name": ["in", sorted(hop_le)]}, pluck="name", limit_page_length=0)
		return _ho_tep(ma, hop_le=hop_le, name=name, cua=cua)
	ra = []
	for dt, dn in cap:
		try:
			for f in frappe.get_all(
				"File",
				filters={"attached_to_doctype": dt, "attached_to_name": dn},
				fields=["name", "file_name", "file_url", "is_private", "file_size"] + ths.cot(),
				limit_page_length=0,
			):
				ra.append({
					"file": f.name, "ten": ths.ten_hien(f),
					"url": f.file_url or "", "rieng": cint(f.is_private),
					"co": cint(f.file_size), "tu": "%s %s" % (dt, dn),
				})
		except Exception:
			continue
	return ra


def _hd_sau_cho_man(doc, cong_ty=None, hop_le=None, name=None, cua="apptt"):
	"""Tờ nối mức hồ sơ (v530) kèm trạng thái HIỆN TẠI của tờ và giấy tờ quét."""
	from vagabond.hoa_don_sau import nhan_to
	ra = []
	for r in (doc.get("hd_sau") or []):
		hd = frappe.db.get_value("Purchase Invoice", r.hoa_don,
			["docstatus", "outstanding_amount", "grand_total", "supplier_name", "bill_date"], as_dict=True) or {}
		ct = _ho_so_chung_tu(r.hoa_don, **({"cong_ty": cong_ty, "hop_le": hop_le, "name": name, "cua": cua} if hop_le is not None else {}))
		ra.append({
			"hoa_don": r.hoa_don, "so_hd_ncc": r.so_hd_ncc or "", "ncc_ten": hd.get("supplier_name") or r.ncc or "",
			"ngay_hd": str(hd.get("bill_date") or ""), "tong_hd": flt(r.tong_hd), "tien_khop": flt(r.tien_khop),
			"da_ghi_so": cint(r.da_ghi_so), "bu_tru": flt(r.bu_tru), "but_toan": r.but_toan or "", "phieu_chi": r.get("phieu_chi") or "",
			"ngoai_ncc": cint(r.ngoai_ncc), "nhan": nhan_to(hd) if hd else "Không còn tờ này",
			"scan": ct["scan"],
		})
	return ra


def _phu_hd_sau(doc):
	from vagabond.ho_so_bo_sung import phu_cua
	return phu_cua(doc)


@frappe.whitelist()
def chi_tiet(name):
	_kiem_cua_doc_cu()
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.doc_chi_tiet(name)
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán")
	return _doc_chi_tiet(name=name)


def _doc_chi_tiet(name, cong_ty=None, chi_doc=False, cua_tep="apptt"):
	from vagabond.doi_chieu_app import canh_bao_mo_lai

	_kiem_cong_ty_doc(name, cong_ty)
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	hop_le = _tap_tep_doc(doc, cong_ty) if chi_doc else None
	kw = {"hop_le": hop_le, "name": name, "cua": cua_tep} if chi_doc else {}
	truong_hddt = [] if chi_doc else _truong_hddt_pi()
	dong = []
	for d in doc.dong:
		o = {
			"cho_hoa_don": cint(d.get("cho_hoa_don")),
			"tra_truoc": cint(d.get("tra_truoc")),
			"hoa_don_bo_sung": d.get("hoa_don_bo_sung") or "",
			"hoa_don": d.hoa_don or "", "so_hd_ncc": d.so_hd_ncc or "",
			"ngay_hd": str(d.ngay_hd or ""), "han_tra": str(d.han_tra or ""),
			"tong_hd": flt(d.tong_hd), "con_no_luc_lap": flt(d.con_no),
			"con_no_hien_tai": 0.0, "so_tien": flt(d.so_tien),
			"noi_dung": d.noi_dung or "", "ben_ban": d.ben_ban or "",
			"loai_chi": d.loai_chi or "", "co_vat": cint(d.co_vat),
			"ma_giao_dich": d.ma_giao_dich or "",
			"tk_no": d.tk_no or "", "tk_co": d.tk_co or "",
			"ghi_chu": d.ghi_chu or "",
			"po": [], "pnk": [], "scan": [], "hddt": [],
			"ncc_hd": "", "trang_thai_hd": "",
			# Chung tu cua rieng dong nay (v278). `tep_dong` tach khoi `scan`
			# la co y: `scan` la giay to keo theo tu hoa don mua, con day la
			# thu nguoi lap tu dinh vao khoan chi. Tron hai thu vao nhau thi
			# ban in khong con noi duoc anh nao tu dau ra.
			"loai_chung_tu": d.get("loai_chung_tu") or "",
			"de_nghi_chi": d.get("de_nghi_chi") or "",
			"tep_dong": _ho_tep(_tep_cua_dong(d.get("tep")), **kw),
		}
		if d.hoa_don:
			hd = frappe.db.get_value(
				"Purchase Invoice", d.hoa_don,
				["outstanding_amount", "grand_total", "supplier_name", "status", "bill_no", "bill_date"],
				as_dict=True,
			) or {}
			o["con_no_hien_tai"] = flt(hd.get("outstanding_amount"))
			o["lich_su_chi"] = frappe.db.sql("""select pe.name, pe.posting_date, pe.vgb_ho_so_tt,
				r.allocated_amount from `tabPayment Entry Reference` r
				join `tabPayment Entry` pe on pe.name=r.parent
				where pe.docstatus=1 and r.reference_doctype='Purchase Invoice'
				and r.reference_name=%s""" + (" and pe.company=%s" if chi_doc else "") + " order by pe.posting_date, pe.name", (d.hoa_don,) + ((cong_ty,) if chi_doc else ()), as_dict=True)
			o["ncc_hd"] = hd.get("supplier_name") or ""
			o["trang_thai_hd"] = hd.get("status") or ""
			if hd.get("bill_no") and not o["so_hd_ncc"]:
				o["so_hd_ncc"] = hd.get("bill_no")
			if hd.get("bill_date") and not o["ngay_hd"]:
				o["ngay_hd"] = str(hd.get("bill_date"))
			if truong_hddt:
				gt = frappe.db.get_value(
					"Purchase Invoice", d.hoa_don, [t[0] for t in truong_hddt], as_dict=True
				) or {}
				for ten_truong, nhan_truong in truong_hddt:
					v = gt.get(ten_truong)
					if v not in (None, "", 0):
						o["hddt"].append({"nhan": nhan_truong, "gia_tri": str(v)})
			ct = _ho_so_chung_tu(d.hoa_don, **({"cong_ty": cong_ty, **kw} if chi_doc else {}))
			o["po"], o["pnk"], o["scan"] = ct["po"], ct["pnk"], ct["scan"]
		if d.get("hoa_don_bo_sung"):
			ct_bo_sung = _ho_so_chung_tu(d.hoa_don_bo_sung, **({"cong_ty": cong_ty, **kw} if chi_doc else {}))
			o["scan"] += ct_bo_sung["scan"]
			o["po"] = list(dict.fromkeys(o["po"] + ct_bo_sung["po"]))
			o["pnk"] = list(dict.fromkeys(o["pnk"] + ct_bo_sung["pnk"]))
		dong.append(o)

	canh_bao = canh_bao_mo_lai([doc]).get(doc.name, "")
	ra = {
		"ho_so": {
			"canh_bao_doi_chieu": canh_bao,
			"ma": doc.name, "loai": doc.loai or "NCC", "ngay": str(doc.ngay or ""),
			"loai_cp_thue": doc.loai_cp_thue or "",
			"nhan_cp_thue": NHAN_CP_THUE.get(doc.loai_cp_thue, ""),
			"tk_chi": doc.tk_chi or "",
			"nguon_chi": None if chi_doc else _nguon_chi_cho_man(doc),
			"loai_chung_tu": doc.loai_chung_tu or "",
			"tep_dinh_kem": [] if chi_doc else [
				{"ten": ths.ten_hien(f), "url": f.file_url or ""}
				for f in frappe.get_all(
					"File",
					filters={"attached_to_doctype": "Vagabond Ho So TT", "attached_to_name": doc.name},
					fields=["file_name", "file_url"] + ths.cot(), limit_page_length=0,
				)
			],
			"ncc": doc.nha_cung_cap, "ten_ncc": doc.ten_ncc,
			"nguoi_ung": doc.get("nguoi_ung") or "",
			"ten_nguoi_ung": doc.get("ten_nguoi_ung") or "",
			# So nha cung cap that su co mat trong ho so. Doc lai tu cac dong
			# chu khong tin o o da luu: ho so cu lap truoc 19/08/2026 chua co
			# o nay, va man hinh van phai hien dung.
			"so_ncc": len({((d.get("ben_ban") or d.get("ncc_hd") or "").strip()) for d in dong
			               if (d.get("ben_ban") or d.get("ncc_hd") or "").strip()}),
			"email_ncc": ", ".join(thu_ncc.nguon_email_ncc(doc.nha_cung_cap, doc.email_ncc)),
			"thu_bang_chung": [] if chi_doc else thu_ncc.bang_chung(doc.name),
			"thu_mo_hang_doi": bool(frappe.has_permission("Email Queue", "read")),
			"trang_thai": doc.trang_thai,
			"nhan": "Đã duyệt, cần kiểm tra lại" if canh_bao else NHAN.get(doc.trang_thai, doc.trang_thai),
			"tong_tien": flt(doc.tong_tien), "da_tra": flt(doc.da_tra),
			"da_tam_ung": flt(doc.da_tam_ung), "con_lai": flt(doc.con_lai),
			"vgb_can_ung": doc.get("vgb_can_ung") or "", "tk_nhan": doc.get("tk_nhan") or "",
			"han_tra_som_nhat": str(doc.han_tra_som_nhat or ""),
			"nguoi_tao": doc.nguoi_tao, "nguoi_tao_ten": _ten_nguoi(doc.nguoi_tao),
			"fin_boi": doc.fin_boi, "fin_ten": _ten_nguoi(doc.fin_boi),
			"fin_luc": str(doc.fin_luc or ""),
			"gd_boi": doc.gd_boi, "gd_ten": _ten_nguoi(doc.gd_boi),
			"gd_luc": str(doc.gd_luc or ""), "ly_do_tu_choi": doc.ly_do_tu_choi or "",
			"ngay_thanh_toan": str(doc.ngay_thanh_toan or ""),
			"ma_giao_dich": doc.ma_giao_dich or "", "phuong_thuc": doc.phuong_thuc or "",
			"ly_do_som": doc.get("vgb_tt_ly_do_som") or "",
			"cho_doi_chieu_sau": _cho_doi_chieu_sau(doc),
			"ten_nhan": doc.ten_nhan or "", "stk_nhan": doc.stk_nhan or "",
			"ngan_hang_nhan": doc.ngan_hang_nhan or "",
			# Chua ai bam nut sinh noi dung thi TU SINH tai cho, dung de ban
			# in ra dong "..............." roi ke toan go tay moi lan.
			#
			# Chi tinh de HIEN, khong ghi xuong co so du lieu o day: ham nay
			# la ham DOC, mot ham doc ma lang le ghi thi kho lan ra khi so
			# lieu sai. Nut "Sinh noi dung chuyen khoan" van la cho ghi.
			"noi_dung_ck": "" if chi_doc else (doc.noi_dung_ck or _noi_dung_ck(doc)),
			"email_da_gui": cint(doc.email_da_gui),
			"email_gui_luc": str(doc.email_gui_luc or ""),
			"email_gui_toi": doc.email_gui_toi or "",
			"ghi_chu": doc.ghi_chu or "",
		},
		"dong": dong,
		# v530: tờ nối ở mức hồ sơ và mức phủ (cần, đã nối, còn thiếu).
		"hd_sau": _hd_sau_cho_man(doc, **({"cong_ty": cong_ty, **kw} if chi_doc else {})),
		"phu_hd_sau": _phu_hd_sau(doc),
		"ho_so_dinh_kem": _dinh_kem([("Vagabond Ho So TT", doc.name)], **kw),
		# UY NHIEM CHI tach thanh khoi rieng tren man hinh, nhung VAN nam
		# trong `ho_so_dinh_kem` de bo ho so xuat ra co day du giay to. Man
		# hinh tu loc trung.
		"unc": [] if chi_doc else _unc_cho_man(doc.name),
		"unc_go_duoc": 1 if doc.trang_thai in TT_GO_DUOC_UNC_MAN else 0,
		"quyen": {
			"lap": 1 if (VAI_LAP & _vai()) else 0,
			"fin": 1 if (VAI_FIN & _vai()) else 0,
			"gd": 1 if (VAI_GD & _vai()) else 0,
			"ngoai_le_sepay": 1 if ({"Accounts Manager", "System Manager"} & _vai()) else 0,
		},
		"nhan": NHAN,
	}

	if chi_doc:
		for key in ("stk_nhan", "ten_nhan", "ngan_hang_nhan", "noi_dung_ck", "ma_giao_dich", "tk_chi", "tk_nhan"):
			ra["ho_so"][key] = ""
		for row in ra["dong"]:
			for key in ("ma_giao_dich", "tk_no", "tk_co"):
				row[key] = ""
		ra["unc_go_duoc"] = 0
		ra["ho_so"]["tep_dinh_kem"] = ra["ho_so_dinh_kem"]
	return ra


# -------------------------------------------------------------------- duyệt


@frappe.whitelist()
def dinh_tep(name=None, tep=None):
	"""Dinh tep vao ho so: ban the hien hoa don, bang ke, giay to kem theo.

	Vi sao lam duong nay thay vi keo PDF tu M-Invoice (anh Viet chot
	21/08/2026: *"Phan ban the hien hoa don chac thoi khoi keo api... Em cho
	nut tai len luc lam APP la duoc roi"*): duong API cua M-Invoice tra 400
	o moi bien the ten tep da thu, va cho mot cai khong chac ay thi ke toan
	truong van khong co gi de duyet. Nguoi lap ho so mo M-Invoice bam tai
	ve, roi dinh len day - mot thao tac, chac chan.

	Tep da nam san tren may chu (man hinh tai len truoc bang upload_file),
	o day chi doi con tro `attached_to` cho no thuoc ve ho so. Dung
	db.set_value chu khong save: File co validate rieng, ma o day khong dung
	den noi dung tep.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đính tệp vào hồ sơ")
	if not frappe.db.exists("Vagabond Ho So TT", name):
		frappe.throw("Không tìm thấy hồ sơ %s. Vui lòng quay lại danh sách rồi mở lại." % name)
	tt = frappe.db.get_value("Vagabond Ho So TT", name, "trang_thai")
	if tt in (TT_HUY, TT_TU_CHOI):
		frappe.throw(
			"Hồ sơ %s đã %s nên không đính thêm giấy tờ được. Lập hồ sơ mới "
			"nếu vẫn cần thanh toán." % (name, NHAN.get(tt, tt).lower())
		)
	if isinstance(tep, str):
		try:
			tep = frappe.parse_json(tep)
		except Exception:
			tep = [tep]
	if isinstance(tep, dict):
		tep = [tep]
	if not tep:
		frappe.throw("Chưa chọn tệp nào. Vui lòng bấm nút chọn tệp rồi thử lại.")
	da_gan = 0
	for t in tep:
		ma_tep = t.get("ma") if isinstance(t, dict) else t
		if not ma_tep or not frappe.db.exists("File", ma_tep):
			continue
		frappe.db.set_value("File", ma_tep, {
			"attached_to_doctype": "Vagabond Ho So TT",
			"attached_to_name": name,
			"is_private": 1,
		}, update_modified=False)
		da_gan += 1
	if not da_gan:
		frappe.throw(
			"Tệp gửi lên không còn trên máy chủ. Vui lòng chọn tệp rồi bấm đính lại."
		)
	try:
		frappe.get_doc("Vagabond Ho So TT", name).add_comment(
			"Comment", "Đính thêm %d tệp chứng từ vào hồ sơ." % da_gan
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: ghi vet dinh tep")
	frappe.db.commit()
	return {
		"ok": 1, "da_gan": da_gan,
		"tep": _dinh_kem([("Vagabond Ho So TT", name)]),
		"ghi_chu": "Đã đính %d tệp vào hồ sơ %s." % (da_gan, name),
	}


@frappe.whitelist()
def go_tep(name=None, tep=None):
	"""Go mot tep dinh nham khoi ho so. KHONG xoa tep, chi bo lien ket."""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "gỡ tệp khỏi hồ sơ")
	if not frappe.db.exists("Vagabond Ho So TT", name):
		frappe.throw("Không tìm thấy hồ sơ %s." % name)
	f = frappe.db.get_value(
		"File", {"name": tep, "attached_to_doctype": "Vagabond Ho So TT", "attached_to_name": name},
		["name", "file_name"], as_dict=True,
	)
	if not f:
		frappe.throw("Tệp này không nằm trên hồ sơ %s. Vui lòng tải lại trang." % name)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	try:
		frappe.get_doc("Vagabond Ho So TT", name).add_comment("Comment", "Gỡ tệp %s khỏi hồ sơ." % (f.file_name or f.name))
	except Exception:
		pass
	frappe.db.commit()
	return {"ok": 1, "tep": _dinh_kem([("Vagabond Ho So TT", name)])}


def _hoa_don_da_sinh(doc):
	"""Không nhầm PI có sẵn của NCC với PI do luồng hoàn ứng tạo.

	Loại Hoan ung giữ chặn bảo thủ cho dữ liệu cũ thiếu dấu nguồn. Dấu
	remarks do _sinh_hoa_don_hoan_ung ghi giúp giữ chặn nếu đổi loại hồ sơ.
	Lỗi đọc CSDL phải nổi lên, không được coi là không có hóa đơn.
	"""
	ra = []
	for ma in sorted({(d.hoa_don or "").strip() for d in (doc.dong or []) if d.hoa_don}):
		pi = frappe.db.get_value("Purchase Invoice", ma, ["docstatus", "remarks"], as_dict=True)
		if not pi or cint(pi.docstatus) != 1:
			continue
		nguon = (pi.remarks or "").startswith("Hoàn ứng %s - " % doc.name)
		if (doc.loai or LOAI_NCC) == LOAI_HU or nguon:
			ra.append(ma)
	return ra


def _chan_giet_ho_so_da_sinh_hoa_don(doc, viec):
	"""Hồ sơ đã sinh hoá đơn mua ghi sổ thì không Từ chối hay Huỷ suông được.

	Bước giám đốc duyệt của luồng hoàn ứng gọi `_sinh_hoa_don_hoan_ung`, hàm
	đó lập VÀ ghi sổ Purchase Invoice thật. Trước 04/09/2026, sau đó bấm Từ
	chối hay Huỷ thì hồ sơ đổi trạng thái còn hoá đơn vẫn nằm nguyên trên sổ,
	công nợ nhà cung cấp treo lại mà không còn chứng từ nào giải thích. Nhìn
	trên app thì tờ đã chết, nhìn trên sổ thì tiền vẫn đang nợ.

	KHÔNG tự huỷ hoá đơn hộ. Huỷ một chứng từ đã ghi sổ là việc động vào sổ
	cái, anh Việt chốt 13/08/2026 là không tự quyết. Nên chặn lại và chỉ rõ
	thứ tự đúng: kế toán huỷ hoá đơn trước, rồi mới huỷ hồ sơ.
	"""
	hd = _hoa_don_da_sinh(doc)
	if not hd:
		return
	frappe.throw(
		"Hồ sơ %s đã sinh %d hoá đơn mua ĐÃ GHI SỔ: %s.\n\n"
		"%s hồ sơ bây giờ thì hoá đơn vẫn nằm trên sổ và công nợ treo lại, "
		"không còn chứng từ nào giải thích.\n\n"
		"Thứ tự đúng: nhờ kế toán huỷ những hoá đơn đó bên Next trước, "
		"rồi quay lại %s hồ sơ này."
		% (doc.name, len(hd), ", ".join(hd), viec, viec.lower()),
		title="Còn hoá đơn đã ghi sổ",
	)


def _nha_het_phieu_noi_bo(doc):
	"""Hồ sơ chết thì trả mọi phiếu nội bộ của nó về trạng thái chưa nối.

	Từ chối và Huỷ là hai cửa tử của một hồ sơ. Trước 04/09/2026 hai cửa
	này chỉ đổi `trang_thai` rồi thôi, phiếu nội bộ vẫn mang mã một hồ sơ đã
	chết. Mà `ds_phieu_noi_bo` lọc bỏ mọi phiếu đã có hồ sơ, `xem_phieu_noi_bo`
	thì ném lỗi "đã nối vào hồ sơ ... rồi". Riêng hồ sơ Huỷ còn không xoá dòng
	được nữa (`_kiem_sua_duoc_ruot` chỉ cho Nháp và Từ chối), nên phiếu KẸT
	VĨNH VIỄN: tiền quản lý đã ứng không bao giờ hoàn được qua máy nữa.

	Cùng đúng cái lý lẽ mà `_chan_hoa_don_trung` đã ghi từ lâu: hồ sơ Từ chối
	và Huỷ không được giữ chỗ, thứ trong đó phải dùng lại được, nếu không thì
	một lần lập nhầm là kẹt vĩnh viễn. Nay áp nốt cho phiếu nội bộ.
	"""
	for d in (doc.dong or []):
		ma = (getattr(d, "de_nghi_chi", "") or "").strip()
		if not ma:
			continue
		try:
			r = frappe.db.get_value(DNC, ma, ["ho_so_tt", "loai_nghiep_vu", "trang_thai"], as_dict=True) or {}
			if r.get("ho_so_tt") == doc.name:
				gt = {"ho_so_tt": None}
				# v871: hồ sơ máy soạn từ Duyệt chi trước bị từ chối hay huỷ thì
				# phiếu quay lại chờ kế toán, để duyệt lại ra hồ sơ mới.
				from vagabond import de_nghi_chi as dc
				if dc.la_duyet_truoc(r.get("loai_nghiep_vu")) and r.get("trang_thai") == dc.TT_HOAN_TAT:
					gt["trang_thai"] = dc.TT_CHO_KE_TOAN
				frappe.db.set_value(DNC, ma, gt, update_modified=False)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: nha phieu noi bo khi ho so chet")


@frappe.whitelist()
def duyet(name, buoc, ly_do=""):
	"""buoc: gui_fin / fin / gd / tu_choi / huy.

	Duyệt phải đúng thứ tự: kế toán trước, giám đốc sau. Người lập không
	tự duyệt hồ sơ của chính mình - đó là cả điểm của việc duyệt hai cấp.
	"""
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	toi = frappe.session.user
	buoc = (buoc or "").strip()

	if buoc == "gui_fin":
		_kiem(VAI_LAP, "gửi hồ sơ đi duyệt")
		if doc.trang_thai not in (TT_NHAP, TT_TU_CHOI):
			frappe.throw("Hồ sơ đang ở trạng thái %s, không gửi lại được." % NHAN.get(doc.trang_thai))
		_chan_gui_lai_dct(doc)
		# Hang rao TAI KHOAN NHAN TIEN, chan ngay o cua gui di duyet.
		# Ho so hoan ung khong co so tai khoan thi ca day duyet phia sau
		# deu vo nghia: den luc chuyen tien khong ai biet chuyen di dau, ma
		# luc do thi ho so da qua hai cap ky roi, tra ve rat mat cong. Chan
		# theo SO TAI KHOAN chu khong theo link, de ho so cu chi go tay ba o
		# van di duoc.
		if (doc.loai or LOAI_NCC) in (LOAI_HU, LOAI_HU_HD) and not (doc.stk_nhan or "").strip():
			frappe.throw(
				"Hồ sơ %s chưa có tài khoản nhận tiền. Bấm nút Chọn TK nhận "
				"trên hồ sơ để chọn đúng ngân hàng của người được hoàn ứng, "
				"rồi gửi lại." % doc.name
			)
		if (doc.loai or LOAI_NCC) == LOAI_HU:
			_chan_vat_thieu_so([_dong_dict(d) for d in doc.dong])
		_dat_buoc_gui(doc, True)
		doc.ly_do_tu_choi = ""

	elif buoc == "fin":
		_kiem(VAI_FIN, "duyệt hồ sơ ở cấp kế toán")
		if doc.trang_thai != TT_CHO_FIN:
			frappe.throw("Hồ sơ đang ở %s, chưa tới lượt kế toán duyệt." % NHAN.get(doc.trang_thai))
		if doc.nguoi_tao == toi and "System Manager" not in _vai():
			frappe.throw("Người lập hồ sơ không tự duyệt được, nhờ người khác duyệt giúp.")
		doc.trang_thai = TT_CHO_GD
		doc.fin_boi = toi
		doc.fin_luc = now_datetime()

	elif buoc == "gd":
		_kiem(VAI_GD, "duyệt hồ sơ ở cấp giám đốc")
		if doc.trang_thai != TT_CHO_GD:
			frappe.throw("Hồ sơ đang ở %s, chưa tới lượt giám đốc duyệt." % NHAN.get(doc.trang_thai))
		# HAI CHOT NAY CAP KE TOAN CO TU LAU, CAP GIAM DOC THI KHONG.
		#
		# Mot tai khoan mang ca vai ke toan lan vai giam doc thi: tu lap ho
		# so, bam Gui, `_buoc_ke_tiep_khi_gui` thay co vai ke toan nen nhay
		# thang len "Cho giam doc" va ghi luon `fin_boi` la chinh nguoi do,
		# roi nguoi do bam Duyet cap giam doc. Ho so sang "Da duyet" voi hai
		# chu ky cung mot cai ten. Ghi chu dau tep noi la da bit lo nay,
		# nhung moi bit o phia VAI chu chua bit o phia NGUOI.
		if doc.nguoi_tao == toi and "System Manager" not in _vai():
			frappe.throw("Người lập hồ sơ không tự duyệt được, nhờ người khác duyệt giúp.")
		if (doc.fin_boi or "") == toi and "System Manager" not in _vai():
			frappe.throw(
				"Bạn đã ký ở cấp kế toán cho hồ sơ này rồi. "
				"Hai cấp duyệt phải là hai người khác nhau."
			)
		# Ho so hoan ung: den day moi sinh hoa don mua that. Dat TRUOC khi
		# doi trang thai - ham nem loi thi ho so con nguyen o buoc cho giam
		# doc, khong co gi nua voi nua chin.
		if (doc.loai or LOAI_NCC) == LOAI_HU:
			_sinh_hoa_don_hoan_ung(doc)
			doc.reload()
		doc.trang_thai = TT_DA_DUYET
		doc.gd_boi = toi
		doc.gd_luc = now_datetime()

	elif buoc == "tu_choi":
		_kiem(VAI_FIN | VAI_GD, "từ chối hồ sơ")
		if not (ly_do or "").strip():
			frappe.throw("Từ chối thì phải ghi lý do, để người lập còn biết sửa gì.")
		if doc.trang_thai in (TT_DA_TRA, TT_HUY):
			frappe.throw("Hồ sơ đã %s, không từ chối được nữa." % NHAN.get(doc.trang_thai))
		_chan_giet_ho_so_da_sinh_hoa_don(doc, "Từ chối")
		doc.trang_thai = TT_TU_CHOI
		doc.ly_do_tu_choi = ly_do.strip()
		_nha_het_phieu_noi_bo(doc)

	elif buoc == "huy":
		_kiem(VAI_LAP, "huỷ hồ sơ")
		if doc.trang_thai == TT_DA_TRA:
			frappe.throw("Hồ sơ đã thanh toán rồi, không huỷ được.")
		_chan_giet_ho_so_da_sinh_hoa_don(doc, "Huỷ")
		doc.trang_thai = TT_HUY
		doc.ly_do_tu_choi = (ly_do or "").strip()
		_nha_het_phieu_noi_bo(doc)

	else:
		frappe.throw("Bước duyệt không hợp lệ: %s." % buoc)

	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_ghi_vet(doc.name, "%s bởi %s%s" % (buoc, toi, (" - " + ly_do) if ly_do else ""))
	ra = {"ok": 1, "trang_thai": doc.trang_thai, "nhan": NHAN.get(doc.trang_thai)}
	if buoc == "gd" and doc.trang_thai == TT_DA_DUYET:
		# v727: kế toán đã chuyển tiền trước thì duyệt xong là xong.
		from vagabond.tu_ghi_nhan_app import thu_sau_duyet
		ra["tu_ghi_nhan"] = thu_sau_duyet(doc.name)
		if ra["tu_ghi_nhan"].get("ok"):
			ra["trang_thai"] = TT_DA_TRA
			ra["nhan"] = NHAN.get(TT_DA_TRA)
	return ra


def _ghi_vet(name, viec):
	try:
		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": "Vagabond Ho So TT", "reference_name": name,
			"content": viec,
		}).insert(ignore_permissions=True)
	except Exception:
		pass


# ------------------------------------------------------- SePay và clear công nợ


def _dau_thu_tra_truoc(ds):
	"""Dấu "đã báo NCC" và ngày trả cho dòng phiếu trả trước đã ghi sổ, như dòng hồ sơ (v1211)."""
	from vagabond import thu_tra_truoc

	xong = [o for o in ds if o.get("trang_thai") == TT_DA_TRA]
	gui = thu_tra_truoc.da_gui([o["name"] for o in xong])
	# Ngày trên dòng sao kê đã nối. Phiếu ghi sổ trước v1211 mang ngày lập nên không lấy ngày phiếu.
	ngay = {r.name: r.clearance_date for r in frappe.get_all("Payment Entry", filters={"name": ["in", [o["name"] for o in xong]]},
		fields=["name", "clearance_date"], limit_page_length=0)} if xong else {}
	for o in xong:
		o["email_da_gui"] = 1 if gui.get(o["name"]) else 0
		o["ngay_thanh_toan"] = str(ngay.get(o["name"]) or "")


def _sepay_theo_ma_app(ds_ma):
	"""Giao dịch NGÂN HÀNG CHI RA có mã hồ sơ trong nội dung.

	Khác chiều với công nợ phải thu: ở đây tiền ĐI RA, nên lấy withdrawal
	trừ deposit. Kế toán chuyển khoản với nội dung chứa mã APPxxxxxx thì
	SePay đẩy về Bank Transaction, máy tự khớp.
	"""
	from vagabond.khop_sao_ke import co_ma

	ds = list(dict.fromkeys(str(m).strip() for m in ds_ma or [] if m))
	if not ds:
		return {}
	gds = frappe.db.sql(
		"""select name, description, deposit, withdrawal, reference_number, date
		from `tabBank Transaction`
		where docstatus = 1 and withdrawal > 0 and ifnull(deposit, 0) = 0
		and (description like %s or reference_number like %s)""",
		("%APP%", "%APP%"), as_dict=True,
	)
	ra = {}
	for g in gds:
		for ten in ds:
			if not (co_ma(g.get("description"), ten) or co_ma(g.get("reference_number"), ten)):
				continue
			o = ra.setdefault(ten, {"chi": 0.0, "so_gd": 0, "ma_gd": "", "ngay": None, "ds_gd": []})
			o["ds_gd"].append(g.get("name") or "")
			o["chi"] += flt(g.get("withdrawal"))
			o["so_gd"] += 1
			if not o["ma_gd"]:
				o["ma_gd"] = g.get("name") or ""
				o["ngay"] = str(g.get("date") or "")
			o["ngay_cuoi"] = max(o.get("ngay_cuoi") or "", str(g.get("date") or ""))
	return ra


@frappe.whitelist()
def kiem_sepay(name=None):
	"""Dò SePay xem hồ sơ đã chuyển tiền chưa. Không ghi gì, chỉ xem."""
	_kiem(VAI_FIN, "đối chiếu SePay")
	if name:
		ds = [frappe.db.get_value("Vagabond Ho So TT", name, ["name", "tong_tien", "con_lai", "trang_thai"], as_dict=True)]
	else:
		ds = frappe.get_all(
			"Vagabond Ho So TT",
			filters={"trang_thai": TT_DA_DUYET},
			fields=["name", "tong_tien", "con_lai", "trang_thai"],
			limit_page_length=0,
		)
	ds = [d for d in ds if d]
	from vagabond import doi_chieu_app
	g, goi_y = {}, {}
	for d in ds:
		hs_doc = frappe.get_doc("Vagabond Ho So TT", d["name"])
		gd = doi_chieu_app.chon(hs_doc)
		if gd:
			g[d["name"]] = {"chi": gd.withdrawal, "so_gd": len(gd.flags.get("bo_sao_ke") or [gd]), "ma_gd": gd.name, "ngay": str(gd.date),
				"theo_mau": 1 if gd.flags.get("theo_mau") else 0}
		elif name and d.get("trang_thai") == TT_DA_DUYET:
			# v528: khoản trả tiện ích qua app ngân hàng không mang mã APP.
			# Chỉ khi xem MỘT hồ sơ: đưa dòng đúng tiền, đúng tài khoản, chưa
			# ai dùng để người bấm chọn. Máy không tự gán theo số tiền.
			goi_y[d["name"]] = doi_chieu_app.goi_y_khong_ma(hs_doc)
	ra = []
	for d in ds:
		o = g.get(d["name"]) or {}
		# SO VOI SO THAT SU CHUYEN DI, khong phai tong tien.
		#
		# Ho so co tru tam ung thi tien ngan hang chuyen di la `con_lai`, va
		# ban in cung ghi ro "CON LAI PHAI CHUYEN". So voi `tong_tien` thi
		# moi ho so co tru tam ung se VINH VIEN bao "chua du tien" du ngan
		# hang da chuyen dung, va ke toan de tuong tien chua di.
		#
		# v445 (Codex #225 R4): `flt(con_lai) or flt(tong_tien)` cua v413 coi so
		# 0 la "chua co so" roi thay bang tong, nen ho so tru HET tam ung (con
		# phai chuyen 0) vinh vien bao thieu tien. Nay 0 la 0. O trong (None)
		# thi khong doan, tra co `chua_tinh` de man hinh noi ro.
		con_lai = d.get("con_lai")
		chua_tinh = 1 if con_lai is None else 0
		phai_chuyen = flt(con_lai) if not chua_tinh else flt(d["tong_tien"])
		ra.append({
			"ma": d["name"], "tong_tien": flt(d["tong_tien"]),
			"phai_chuyen": phai_chuyen, "chua_tinh": chua_tinh,
			"da_chi": flt(o.get("chi")), "so_gd": o.get("so_gd") or 0,
			"ma_gd": o.get("ma_gd") or "", "ngay": o.get("ngay") or "",
			"du": 1 if (not chua_tinh and flt(o.get("chi")) >= phai_chuyen - 1) else 0,
			"theo_mau": o.get("theo_mau") or 0, "goi_y": goi_y.get(d["name"]) or [],
		})
	return {"rows": ra, "so_du": len([x for x in ra if x["du"]])}


@frappe.whitelist()
def danh_dau_da_tra(name, ngay=None, ma_giao_dich=None, phuong_thuc="Chuyển khoản", tao_but_toan=1, gui_thu=1, ly_do_som=None):
	"""Cửa của kế toán: kiểm vai rồi ghi nhận. Thân ở `_ghi_nhan_da_tra`.

	v727: tách vai ra khỏi thân để đường tự ghi nhận lúc giám đốc duyệt
	(tu_ghi_nhan_app, anh Việt chọn 07/12/2026) đi CÙNG một thân, không chép.
	"""
	_kiem(VAI_FIN, "ghi nhận thanh toán")
	return _ghi_nhan_da_tra(name, ngay=ngay, ma_giao_dich=ma_giao_dich, phuong_thuc=phuong_thuc,
		tao_but_toan=tao_but_toan, gui_thu=gui_thu, ly_do_som=ly_do_som)


def _ghi_nhan_da_tra(name, ngay=None, ma_giao_dich=None, phuong_thuc="Chuyển khoản", tao_but_toan=1, gui_thu=1, ly_do_som=None):
	"""Ghi nhận đã chuyển tiền, và sinh Payment Entry để clear công nợ.

	Không kiểm vai: chỉ gọi từ `danh_dau_da_tra` (vai kế toán) hoặc
	`tu_ghi_nhan_app` (ngay sau khi giám đốc duyệt, hoặc khi đính uỷ nhiệm chi
	vào hồ sơ giám đốc đã duyệt).

	Bút toán mới là thứ thật sự xoá nợ trên sổ; hồ sơ chỉ là chứng từ đề
	nghị. Nếu ERPNext từ chối bút toán thì hồ sơ vẫn ở Đã duyệt để kế toán
	xử tay, KHÔNG đánh dấu đã trả - đánh dấu mà nợ vẫn treo là tệ hơn.

	v445 (Codex #225 R1, R2, R4, R6), bon dieu giu chat:
	  1. MOT giao dich cho ca bo but toan lan trang thai ho so. Hai ham con
	     `_tao_but_toan`, `_tao_but_toan_tkct` khong commit; commit duy nhat
	     o cuoi ham nay, sau `doc.save()`. Nem loi o bat ky dau thi Frappe
	     lui ca giao dich, ho so con nguyen "Da duyet".
	  2. Khong giu duoc khoa thi DUNG, khong chay tiep.
	  3. Truoc khi sinh but toan, TRA but toan da ghi so mang `vgb_ho_so_tt`
	     cua ho so. Co roi thi doi chieu voi ke hoach duyet: DU thi khong
	     sinh them, THIEU/THUA/LECH thi dung va liet ke, khong tu sinh bu.
	     Bam lai ho so da xong thi tra ve cung bo chung tu do, khong gui thu.
	  4. `tao_but_toan=0` bi tu choi thang. Duong "da tra ma khong but toan"
	     khong con.
	"""
	from vagabond.tra_tien_app import dem_unc, du_unc, loi_thieu_unc

	# DUONG BO QUA BUT TOAN DA DONG (Codex #225 R2). Giu ten tham so de
	# caller cu nhan duoc cau bao ro, thay vi coi request cu la yeu cau khac.
	if not cint(tao_but_toan):
		frappe.throw(
			"Không còn đường ghi nhận đã thanh toán mà bỏ qua bút toán. Hồ sơ "
			"chỉ hoàn tất khi bút toán xoá công nợ đã ghi sổ trong cùng một lượt.",
			title="Đường ghi nhận không bút toán đã đóng",
		)
	# KHOA BAN GHI TRUOC KHI DOC TRANG THAI.
	#
	# Ham nay doc trang thai roi moi ghi. Khong khoa thi hai lan bam chong
	# nhau (mang chap chon, nguoi dung bam lai) deu doc thay "Da duyet" o cung
	# mot luc, roi ca hai cung sinh Payment Entry. Cong ty ghi so tra tien hai
	# lan cho mot ho so, ma tren man hinh nhin chi thay mot dong "Da thanh toan".
	#
	# `for_update` bat MySQL giu dong lai: lan bam thu hai dung o day cho lan
	# thu nhat xong, doc lai thay "Da thanh toan" va thoat ngay o cau duoi.
	# Phai khoa TRUOC `get_doc`, khoa sau thi da doc so cu roi.
	#
	# Truoc v445 loi lay khoa bi nuot roi cho chay tiep ("tha yeu con hon
	# chet"). Codex #225 R1 chi ra: chay tiep khong khoa la mo lai dung cai
	# dua tranh ma khoa sinh ra de chan. Nay khong giu duoc khoa thi dung.
	try:
		from vagabond.doi_chieu_app import khoa_truoc
		khoa_truoc(name)
		frappe.db.get_value("Vagabond Ho So TT", name, "trang_thai", for_update=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: khong khoa duoc ho so khi ghi nhan")
		frappe.throw(
			"Chưa giữ được khoá hồ sơ %s để ghi nhận (có thể một lượt khác đang "
			"ghi nhận đúng hồ sơ này). Chờ vài giây rồi mở lại hồ sơ xem trạng "
			"thái trước khi bấm lại." % name,
			title="Chưa giữ được khoá hồ sơ",
		)
	doc = frappe.get_doc("Vagabond Ho So TT", name, for_update=True)
	if doc.trang_thai == TT_DA_TRA:
		# Bam lai ho so da xong: tra lai CUNG bo chung tu da co, de nguoi bam
		# thay dung nhung gi da ghi so, khong chi mot chu "da lam roi". Khong
		# sinh gi, khong gui thu lan hai.
		bo = _but_toan_cua_ho_so(doc.name)
		kq = _kiem_bo_chung_tu(_ke_hoach_duyet(doc, doc.get("phuong_thuc") or phuong_thuc), bo, _do_chinh_xac())
		if not kq["du"]:
			# Codex #226 B2: ho so da xong ma bo chung tu doc lai KHONG khop
			# (bi huy, mat lien ket, lech ke hoach) thi KHONG duoc tra "ok".
			# Noi ro chua xac minh duoc va chung tu nao can kiem; khong sinh
			# bu, khong gui thu.
			frappe.throw(
				"Hồ sơ %s đang ghi Đã thanh toán nhưng bộ bút toán đọc lại không khớp "
				"nội dung hồ sơ: %s. Chứng từ đang có: %s. Kế toán mở các bút toán "
				"đó kiểm lại; máy không tự sinh bù."
				% (doc.name, _cau_bo_chung_tu(kq) or "không còn bút toán nào",
					", ".join(kq["ten"]) or "không có"),
				title="Chưa xác minh được bộ chứng từ",
			)
		return {"ok": 1, "da_lam_roi": 1, "trang_thai": doc.trang_thai,
			"but_toan": ", ".join(kq["ten"]), "bo_chung_tu": kq}
	if doc.trang_thai != TT_DA_DUYET:
		frappe.throw(
			"Hồ sơ đang ở %s. Phải duyệt xong hai cấp mới chuyển tiền được."
			% NHAN.get(doc.trang_thai, doc.trang_thai)
		)

	# SO PHAI CHUYEN tinh lai tu dong, 0 la so hop le (Codex #225 R4).
	do = _do_chinh_xac()
	so = _so_phai_chuyen(doc, do)
	phai_chuyen = so["con"]

	# HANG RAO TAM UNG (Codex #225 R4). Ho so co tru tam ung thi but toan
	# hien tai xoa cong no theo TONG, con tien that ra khoi ngan hang chi la
	# `con_lai`; phan tam ung phai bu tru voi quy 141x bang mot chung tu
	# khac. Chi Dung chua chot cap tai khoan bu tru theo tung loai ho so, nen
	# v445 KHONG tu sinh but toan bu tru va cung KHONG hoan tat ho so khi
	# con thieu chung tu do. Ap cho ca tam ung mot phan lan tam ung du.
	#
	# ANH HUONG VAN HANH: ho so nao co tam ung se dung o "Da duyet" cho toi
	# khi co duong bu tru. Da neu trong PR truoc khi de nghi deploy.
	if so["tam_ung"] > 0 and not doc.get("vgb_can_ung"):
		frappe.throw(
			"Hồ sơ %s trừ %s đ tạm ứng (tổng %s đ, còn phải chuyển %s đ). Phần tạm "
			"ứng chưa có chứng từ bù trừ với quỹ tạm ứng nên chưa hoàn tất hồ sơ "
			"được: hoàn tất bây giờ là công nợ được xoá theo tổng trong khi sổ quỹ "
			"tạm ứng vẫn phình. Chờ kế toán trưởng chốt cách bù trừ; hồ sơ giữ ở "
			"Đã duyệt." % (doc.name, _tien(so["tam_ung"]), _tien(so["tong"]), _tien(phai_chuyen)),
			title="Thiếu chứng từ bù trừ tạm ứng",
		)

	# UY NHIEM CHI TRUOC, GHI NHAN SAU. Anh Viet chot 28/08/2026, ap cho
	# MOI loai ho so. Chan o day chu khong chi chan luc ghi so but toan:
	# chan o but toan thi ho so da doi trang thai xong roi moi hong, va
	# nguoi bam tren app khong co cho nao de dinh tep.
	#
	# Khi so phai chuyen bang 0 thi khong co lenh chuyen tien nao de dinh, nen
	# khong doi UNC moi va khong doi giao dich SePay (Codex #225 R4 dong y).
	# Nhanh nay hien khong toi duoc vi hang rao tam ung o tren, giu lai de
	# dung ngay khi co duong bu tru.
	from vagabond import duyet_chi

	ly_do = (ly_do_som or "").strip()
	da_chi = 0.0
	gd_doi_chieu = None
	from vagabond import doi_chieu_app
	if phai_chuyen > 0:
		if not du_unc(dem_unc(doc.name)):
			frappe.throw(loi_thieu_unc(doc.name), title="Chưa có uỷ nhiệm chi")

		# GIAO DICH NGAN HANG PHAI VE. Anh Viet 03/09/2026: *"ke toan chi
		# tien roi dinh kem UNC, khop giao dich SePay vao thi moi ghi so va
		# chuyen trang thai da thanh toan"*.
		#
		# To uy nhiem chi la lenh chuyen tien, khong phai bang chung tien da
		# ra khoi tai khoan. Dong sao ke moi noi duoc tien da di. Duong thoat
		# CO VET cho ke toan truong: chuyen lien ngan hang ngoai gio thi sao
		# ke ve cham vai tieng, ma tien da di that.
		#
		# So voi so THAT SU chuyen di (`con_lai`), khong phai tong tien. Cai
		# bay `flt(con_lai) or flt(tong_tien)` cua v413 da bo o v445: so 0 la
		# so hop le, khong phai "chua co so" (Codex #225 R4).
		gd_doi_chieu = doi_chieu_app.chon(doc, ma_giao_dich, khoa=True)
		da_chi = flt(gd_doi_chieu.withdrawal) if gd_doi_chieu else 0.0
		if not duyet_chi.sepay_du(phai_chuyen, da_chi):
			if not (ly_do and (duyet_chi.VAI_BO_QUA_SEPAY & set(frappe.get_roles()))):
				from vagabond.lo_chi import phan_cua_ho_so
				cau_lo = (phan_cua_ho_so(doc.name, phai_chuyen) or {}).get("cau")
				frappe.throw(
					duyet_chi.cau_thieu(["chua_ve_tien"], phai_chuyen, da_chi) + ("<br><br>" + cau_lo if cau_lo else ""),
					title="Chưa thấy tiền ra khỏi tài khoản",
				)
			doc.vgb_tt_ly_do_som = ly_do

	# v858: ngày chi là ngày tiền ra trên sao kê đã đối chiếu, không phải ngày
	# bấm (hồ sơ duyệt sau khi đã chuyển tiền). Một nguồn cho phiếu chi, bút
	# toán và ô ngày thanh toán của hồ sơ.
	from vagabond.tu_ghi_nhan_app import ngay_chi_that
	ngay = ngay_chi_that(ngay, getattr(gd_doi_chieu, "date", None) if gd_doi_chieu else None) or nowdate()

	# BUT TOAN DA CO CHUA (Codex #225 R1). Lan bam truoc co the da ghi so
	# but toan roi hong o buoc luu ho so (truoc v445 hai buoc do o hai giao
	# dich). Co roi thi doi chieu ke hoach: du thi dung lai bo do, thieu hay
	# thua thi dung, khong tu sinh bu.
	ke = _ke_hoach_duyet(doc, phuong_thuc)
	bo = _but_toan_cua_ho_so(doc.name)
	can_only = doc.get("vgb_can_ung") and len(bo) == 1 and bo[0]["name"] == doc.vgb_can_ung and phai_chuyen > 0
	if bo and not can_only:
		kq = _kiem_bo_chung_tu(ke, bo, do)
		if not kq["du"]:
			frappe.throw(
				"Hồ sơ %s đã có bút toán ghi sổ từ lượt trước (%s) nhưng chưa khớp "
				"nội dung hồ sơ. %s. Máy không tự sinh bù; kế toán kiểm các bút toán "
				"đó rồi xử tay." % (doc.name, ", ".join(kq["ten"]), _cau_bo_chung_tu(kq)),
				title="Bút toán cũ chưa khớp hồ sơ",
			)
		pe = ", ".join(kq["ten"])
	else:
		from vagabond.phan_bo_app import kiem as kiem_phan_bo
		from vagabond.tam_ung_app import dong_con_lai
		kiem_phan_bo(dong_con_lai(doc) if doc.get("vgb_can_ung") else doc.dong, doc.name)
		pe = _tao_but_toan(doc, ngay or nowdate(), phuong_thuc)
		# Doc lai chinh cai vua sinh va doi chieu ke hoach mot lan nua. Ca kiem
		# nay re, va no bat duoc truong hop hook tang duoi sua but toan sau
		# khi minh dung.
		kq = _kiem_bo_chung_tu(ke, _but_toan_cua_ho_so(doc.name), do)
		if not kq["du"]:
			frappe.throw(
				"Bút toán vừa sinh (%s) không khớp nội dung hồ sơ %s: %s. "
				"Đã lùi cả lượt, hồ sơ giữ nguyên." % (pe, doc.name, _cau_bo_chung_tu(kq)),
				title="Bút toán vừa sinh chưa khớp",
			)

	if gd_doi_chieu:
		doi_chieu_app.noi_but_toan(doc, gd_doi_chieu)
		ma_giao_dich = gd_doi_chieu.name
	doc.trang_thai = TT_DA_TRA
	doc.ngay_thanh_toan = ngay or nowdate()
	# CHI GHI DE KHI NGUOI TA THUC SU GO MA.
	#
	# Truoc 04/09/2026 dong nay ghi de vo dieu kien. Ke toan da khop tay mot
	# ma bang `gan_giao_dich`, sau do bam Ghi nhan da thanh toan ma bo trong
	# o hoi ma (man hinh cho phep bo trong) la ma cu bi xoa trang, mat luon
	# dau vet khop tay, phai do lai tu dau.
	if (ma_giao_dich or "").strip():
		doc.ma_giao_dich = ma_giao_dich.strip()
	doc.phuong_thuc = (phuong_thuc or "").strip()
	doc.da_tra = flt(doc.tong_tien)
	doc.flags.ignore_permissions = True
	# Co nay noi voi controller: bo chung tu DA duoc doi chieu trong cung
	# giao dich nay. Controller chan moi duong doi sang "Da thanh toan" ma
	# khong mang co (Desk, API, script), xem vagabond_ho_so_tt.py.
	doc.flags.vgb_bo_chung_tu_da_kiem = True
	doc.save(ignore_permissions=True)
	# COMMIT DUY NHAT cua ca luot: but toan va trang thai cung mot giao dich.
	frappe.db.commit()
	_ghi_vet(doc.name, "Đã thanh toán %s đ%s%s" % (
		_tien(doc.tong_tien),
		(" - bút toán " + pe) if pe else "",
		(" - ghi sổ sớm: " + ly_do) if (ly_do and phai_chuyen > 0 and not duyet_chi.sepay_du(phai_chuyen, da_chi)) else "",
	))
	ma_lo = (getattr(gd_doi_chieu, "flags", None) or {}).get("theo_lo") if gd_doi_chieu else None
	if ma_lo:
		from vagabond.lo_chi import dong_lo_xong
		_ghi_vet(doc.name, "Tiền ra nằm trên dòng sao kê gộp của lô %s: %s, phần của hồ sơ %s đ." % (ma_lo, gd_doi_chieu.name, _tien(phai_chuyen)))
		dong_lo_xong(ma_lo)
	# Thu bao chi di SAU commit, va chi o luot ghi nhan that (luot bam lai
	# thoat o tren, khong toi day).
	thu = _tu_gui_thu_bao(doc, gui_thu)
	return {"ok": 1, "trang_thai": doc.trang_thai, "but_toan": pe or "", "thu": thu,
		"nhac_tam_ung": "", "bo_chung_tu": kq}


def _tu_gui_thu_bao(doc, gui_thu=1):
	"""Tự gửi thư báo thanh toán ngay sau khi ghi nhận.

	Anh Việt 28/08/2026: thư báo phải TỰ đi, không chờ ai nhớ bấm nút.
	Nút gửi tay vẫn giữ, dùng để gửi lại hoặc gửi tới địa chỉ khác.

	Nuốt mọi lỗi: tiền đã ra khỏi tài khoản thật rồi, hồ sơ phải được ghi
	nhận xong xuôi cho dù hộp thư có trục trặc. Gửi hỏng thì trả lý do về
	màn hình để người bấm biết mà gửi tay.
	"""
	if not cint(gui_thu):
		return {"gui": 0, "vi_sao": "Không gửi thư theo yêu cầu."}
	if cint(getattr(doc, "email_da_gui", 0)):
		return {"gui": 0, "vi_sao": "Hồ sơ đã gửi thư báo trước đó. Kiểm lịch sử thư; chỉ bấm Gửi lại nếu cần thông báo lại."}
	if (doc.loai or LOAI_NCC) in (LOAI_HU, LOAI_HU_HD):
		return {"gui": 0, "vi_sao": "Hồ sơ hoàn ứng không gửi thư báo cho nhà cung cấp."}
	tin_cu = list(frappe.local.message_log or [])
	try:
		ket = gui_email_ncc(doc.name, gui_that=1)
		return {"gui": 1, "toi": ket.get("toi", ""), "xep_hang": 1}
	except frappe.ValidationError as loi:
		frappe.local.message_log = tin_cu
		_bao_thu_loi(doc, str(loi)[:200])
		return {"gui": 0, "vi_sao": str(loi)[:200]}
	except Exception as loi:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: tu gui thu bao thanh toan")
		_bao_thu_loi(doc, "Gửi thư báo chưa được: %s" % str(loi)[:200])
		return {"gui": 0, "vi_sao": "Gửi thư báo chưa được: %s" % str(loi)[:200]}


def _bao_thu_loi(doc, vi_sao):
	"""v930 (A5): thư báo thanh toán không tự đi được thì người lập nhận việc Gửi lại thư."""
	from vagabond.tin_ho_so_tt import bao_thu_loi
	bao_thu_loi(doc, vi_sao)


# ------------------------------------------ v445: một giao dịch, đủ bộ chứng từ
#
# Codex #225 R1, R2, R4, R6 (07/09/2026). Cac phep thuan o duoi khong cham
# Frappe ngoai doc, de kiem thu duoc bang ban gia lap.

# Chung tu ke toan ma ho so sinh ra. Ca hai deu mang o `vgb_ho_so_tt`
# (Payment Entry tu truoc, Journal Entry tu v445, khai o nghiep_vu_tien.py).
DT_BUT_TOAN = ("Payment Entry", "Journal Entry")


def _do_chinh_xac(pe=None):
	"""So le cua tien theo khung, khong tu dat dung sai (Codex #225 R4, R6).

	Doc frappe version-16, frappe/model/meta.py get_field_precision(): o
	Currency khong khai precision thi lay `currency_precision` cua he, khong
	co nua thi lay theo dinh dang tien te. `doc.precision(fieldname)` chinh
	la loi goi do. Không đọc được thì dừng, không tự dùng độ chính xác khác.
	"""
	try:
		if pe is None:
			pe = frappe.new_doc("Payment Entry")
		p = pe.precision("paid_amount")
		if p is None:
			raise ValueError("khong doc duoc precision")
		return max(0, cint(p))
	except Exception:
		frappe.throw("Chưa đọc được độ chính xác tiền tệ. Nhờ quản trị kiểm cấu hình trước khi ghi nhận.")


def _kiem_hoa_don_luc_ghi_so(ten_hd, tien, hd, no_luc_duyet, cong_ty, do):
	"""Hoa don co con du no cho phan bo da duyet khong. Nem loi thi DUNG.

	Thuan: nhan du lieu da doc, khong tu doc DB. So TUNG hoa don, khong so
	tong nhom, de du dong nay khong bu duoc thieu dong kia (Codex #225 R6).
	"""
	if cint(hd.get("docstatus")) != 1:
		frappe.throw(
			"Hoá đơn %s không còn ở trạng thái đã ghi sổ (docstatus %s), nên "
			"không xoá công nợ vào nó được. Kế toán mở hồ sơ kiểm lại hoá đơn."
			% (ten_hd, hd.get("docstatus"))
		)
	if cong_ty and hd.get("company") and hd.get("company") != cong_ty:
		frappe.throw(
			"Hoá đơn %s thuộc công ty %s, khác công ty %s của các hoá đơn cùng "
			"nhà cung cấp trong hồ sơ. Không gộp vào một bút toán được."
			% (ten_hd, hd.get("company"), cong_ty)
		)
	no = flt(hd.get("outstanding_amount"), do)
	de_nghi = flt(tien, do)
	if de_nghi > no:
		them = ""
		if no_luc_duyet is not None and flt(no_luc_duyet, do) != no:
			them = (" Lúc duyệt hoá đơn này còn nợ %s đ, nay còn %s đ: đã có khoản "
				"trả hoặc đối trừ khác chen vào sau khi duyệt."
				% (_tien(no_luc_duyet), _tien(no)))
		frappe.throw(
			"Hoá đơn %s chỉ còn nợ %s đ mà hồ sơ đề nghị trả %s đ.%s Máy KHÔNG tự "
			"cắt số phân bổ, vì phần dư sẽ nằm im ở tài khoản phải trả như một "
			"khoản ứng trước không ai duyệt. Hồ sơ giữ nguyên; kế toán sửa số "
			"tiền rồi cho duyệt lại." % (ten_hd, _tien(no), _tien(de_nghi), them),
			title="Công nợ đã đổi sau khi duyệt",
		)


def _ke_hoach_phan_bo(doc):
	"""Ke hoach da duyet: {hoa_don: so_tien} gop theo hoa don. Thuan."""
	ke = {}
	for d in (doc.get("dong") or []):
		hd = (d.get("hoa_don") or "").strip()
		if hd:
			ke[hd] = ke.get(hd, 0.0) + flt(d.get("so_tien"))
	return ke


def _dung_ke_hoach_chi(doc, phuong_thuc=None):
	"""Dữ liệu hiện tại của hồ sơ để đối chiếu cả bộ chứng từ. Chạm hệ.

	Codex #226 B1: "dung tong" khong thay duoc "dung bo". Ke hoach vi vay
	ghi ca cong ty, nguon chi, doi tuong tung hoa don, va voi ho so khong
	hoa don thi ghi tung dong No/Co dung nhu `_tao_but_toan_tkct` se ghi.
	Doc khong ra mot phan (nguon chi, hoa don) thi de None, va phep doi
	chieu coi None la CHUA KIEM DUOC, khong phai khop.
	"""
	from vagabond.tra_tien_app import tk_tien_chi

	phuong_thuc = phuong_thuc or doc.get("phuong_thuc") or "Chuyển khoản"
	ke = {"hoa_don": {}, "tong": flt(doc.get("tong_tien")), "nha_cung_cap": doc.get("nha_cung_cap")}
	phan_bo = _ke_hoach_phan_bo(doc)
	if phan_bo:
		ke["loai"] = "PE"
		for ten_hd, tien in phan_bo.items():
			hd = frappe.db.get_value("Purchase Invoice", ten_hd, ["supplier", "company", "currency", "conversion_rate"], as_dict=True) or {}
			cty = hd.get("company")
			tk, _ba = tk_tien_chi(cty, phuong_thuc, doc.get("tk_chi")) if cty else (None, None)
			ke["hoa_don"][ten_hd] = {"tien": tien, "supplier": hd.get("supplier"),
				"company": cty, "nguon_chi": tk or None,
				"currency": hd.get("currency"), "conversion_rate": hd.get("conversion_rate"),
				"company_currency": frappe.db.get_value("Company", cty, "default_currency") if cty else None,
				"account_currency": frappe.db.get_value("Account", tk, "account_currency") if tk else None}
		return ke
	ke["loai"] = "JE"
	cty = _cong_ty_chung_tu()
	ke["company"] = cty
	ke["company_currency"] = frappe.db.get_value("Company", cty, "default_currency") if cty else None
	tk_nh = frappe.db.get_value("Bank Account", doc.get("tk_chi"), "account") if doc.get("tk_chi") else None
	no, co, doi_tac = {}, {}, {}
	# v551: khoản chờ hoá đơn là phiếu chi trả trước NCC, một nguồn với
	# _tao_but_toan_tkct (tra_truoc_ncc.tach), không tự tính lại ở đây.
	i_tt = set()
	if (doc.get("loai") or "") == LOAI_TKCT:
		from vagabond import tra_truoc_ncc as ttn
		tien_tt, ds_tt, _k = ttn.tach(doc)
		i_tt = set(ds_tt)
		if tien_tt > 0:
			tk_tt, _ba = tk_tien_chi(cty, phuong_thuc, doc.get("tk_chi")) if cty else (None, None)
			ke["tra_truoc"] = {"tien": tien_tt, "supplier": doc.get("nha_cung_cap"), "nguon_chi": tk_tt or None}
	for i, d in enumerate(doc.get("dong") or []):
		if flt(d.get("so_tien")) <= 0 or i in i_tt:
			continue
		tk_no = d.get("tk_no")
		tk_co = d.get("tk_co") or tk_nh
		no[tk_no] = no.get(tk_no, 0.0) + flt(d.get("so_tien"))
		co[tk_co] = co.get(tk_co, 0.0) + flt(d.get("so_tien"))
	for tk in list(no) + list(co):
		if tk and tk not in doi_tac:
			loai_tk = frappe.db.get_value("Account", tk, "account_type")
			if loai_tk in ("Payable", "Receivable"):
				doi_tac[tk] = {"party_type": "Supplier" if loai_tk == "Payable" else "Customer", "party": doc.get("nha_cung_cap")}
	ke.update({"no": no, "co": co, "doi_tac": doi_tac,
		"tien_te_tk": {tk: frappe.db.get_value("Account", tk, "account_currency") if tk else None for tk in set(no) | set(co)}})
	return ke


def _loi_ke_hoach_chi(ke):
	"""Phạm vi VND được kiểm rõ trước khi so các số cùng đơn vị.

	ERPNext accounts/doctype/payment_entry/payment_entry.py set_exchange_rate:
	cùng tiền công ty thì source_exchange_rate = 1, cùng tiền hai tài khoản
	thì target_exchange_rate = source_exchange_rate. Journal Entry
	set_amounts_in_company_currency nhân tiền tài khoản với exchange_rate.
	Vì vậy chỉ so trực tiếp số khi đã xác minh VND và tỷ giá 1.
	"""
	if not isinstance(ke, dict) or ke.get("loai") not in ("PE", "JE"):
		return "chưa xác định được loại hồ sơ"
	if ke["loai"] == "PE":
		if not ke.get("hoa_don"):
			return "hồ sơ không có hoá đơn"
		for hd, k in ke["hoa_don"].items():
			if not all(k.get(t) for t in ("supplier", "company", "nguon_chi")):
				return hd + ": thiếu công ty, nhà cung cấp hoặc nguồn chi"
			if any(k.get(t) != "VND" for t in ("currency", "company_currency", "account_currency")) or flt(k.get("conversion_rate")) != 1:
				return hd + ": chỉ hỗ trợ hoá đơn, tài khoản và sổ công ty bằng VND, tỷ giá 1"
	else:
		if not ke.get("company"):
			return "thiếu công ty của hồ sơ"
		if not ke.get("tra_truoc") and (not ke.get("no") or not ke.get("co")):
			return "thiếu công ty hoặc tài khoản Nợ/Có của hồ sơ"
		tt = ke.get("tra_truoc")
		if tt and not all(tt.get(t) for t in ("supplier", "nguon_chi")):
			return "phần trả trước thiếu nhà cung cấp hoặc tài khoản chi"
		if ke.get("company_currency") != "VND":
			return "sổ công ty chưa xác minh là VND"
		for tk in set(ke["no"]) | set(ke["co"]):
			if not tk or (ke.get("tien_te_tk") or {}).get(tk) != "VND":
				return "tài khoản %s chưa xác minh là VND" % tk
		for dt in (ke.get("doi_tac") or {}).values():
			if not isinstance(dt, dict) or not dt.get("party_type") or not dt.get("party"):
				return "chưa xác định đủ loại và mã đối tượng"
	return ""


def _ke_hoach_duyet(doc, phuong_thuc=None):
	"""Đọc dữ liệu hồ sơ để đối chiếu bút toán ngay lúc ghi nhận.

	Anh Việt yêu cầu giữ quy trình đơn giản: không có bước chốt kế hoạch,
	không buộc hồ sơ cũ quay lại duyệt chỉ vì thiếu bản chụp mới thêm.
	Các kiểm tra số tiền, đối tượng, tài khoản và tiền tệ vẫn chạy như nhau
	cho hồ sơ mới, hồ sơ đã duyệt cũ và lần tra lại chứng từ đã ghi.
	"""
	from vagabond.tam_ung_app import ke_hoach
	return ke_hoach(doc, _dung_ke_hoach_chi(doc, phuong_thuc))


def _but_toan_cua_ho_so(name):
	"""Chung tu DA GHI SO mang `vgb_ho_so_tt` = ho so nay, doc DU de doi chieu.

	Khong doc duoc mot loai chung tu (vi du o tren Journal Entry chua duoc
	dung vi chua migrate) thi NEM LOI chu khong coi la "chua co": chua kiem
	duoc khong phai la sach (Codex #225 R1). Doc CA tham chieu (moi loai),
	tien chua phan bo, nguon chi, doi tuong (Codex #226 B1).
	"""
	ra = []
	for dt in DT_BUT_TOAN:
		try:
			if dt == "Payment Entry":
				ds = frappe.get_all(dt, filters={"vgb_ho_so_tt": name, "docstatus": 1},
					fields=["name", "company", "party_type", "party", "payment_type",
						"paid_from", "paid_amount", "unallocated_amount", "paid_from_account_currency", "paid_to_account_currency", "source_exchange_rate", "target_exchange_rate"], limit_page_length=0)
			else:
				ds = frappe.get_all(dt, filters={"vgb_ho_so_tt": name, "docstatus": 1},
					fields=["name", "company", "total_debit"], limit_page_length=0)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc but toan cua ho so")
			frappe.throw(
				"Chưa đọc được danh sách %s của hồ sơ %s nên chưa dám ghi nhận. "
				"Có thể bản cấu trúc mới chưa được dựng trên site; báo người phụ "
				"trách hệ thống." % (dt, name)
			)
		for r in ds:
			o = dict(r)
			o["doctype"] = dt
			if dt == "Payment Entry":
				o["tham_chieu"] = frappe.get_all(
					"Payment Entry Reference", filters={"parent": r["name"]},
					fields=["reference_doctype", "reference_name", "allocated_amount"],
					limit_page_length=0,
				)
			else:
				o["tong_no"] = flt(r.get("total_debit"))
				o["dong"] = frappe.get_all(
					"Journal Entry Account", filters={"parent": r["name"]},
					fields=["account", "debit_in_account_currency", "credit_in_account_currency",
						"party_type", "party", "account_currency", "exchange_rate", "debit", "credit", "reference_type", "reference_name"],
					limit_page_length=0,
				)
			ra.append(o)
	return ra


def _kiem_bo_chung_tu(ke, bo, do=2):
	"""Bo chung tu da co co DUNG BO theo ke hoach duyet khong. Thuan.

	`ke` la ket qua `_ke_hoach_duyet`. Tra {"du", "thieu", "thua", "lech", "ten"}.
	Mot ho so co the sinh NHIEU Payment Entry (moi nha cung cap mot to), nen
	khong duoc chot "da co mot to" la du (Codex #225 R1). Doi chieu cong ty,
	loai phieu, doi tuong, nguon chi, tien chua phan bo, MOI dong tham chieu;
	ho so khong hoa don thi doi chieu tung dong No/Co va doi tuong cua Journal
	Entry, khong chi tong (Codex #226 B1). Ke hoach doc khong ra (None) la
	chua kiem duoc, tinh la lech.
	"""
	if ke.get("can_ung"):
		from vagabond.tam_ung_app import kiem_bo
		return kiem_bo(ke, bo, do)
	ten = [b["name"] for b in bo]
	thieu, thua, lech = [], [], []
	loi = _loi_ke_hoach_chi(ke)
	if loi:
		return {"du": 0, "thieu": [], "thua": [], "lech": [loi], "ten": ten}
	if ke.get("loai") == "PE":
		da = {}
		for b in bo:
			if b["doctype"] != "Payment Entry":
				thua.append("%s (hồ sơ có hoá đơn không dùng Journal Entry)" % b["name"])
				continue
			if (b.get("payment_type") or "") != "Pay":
				lech.append("%s là phiếu %s, không phải phiếu chi" % (b["name"], b.get("payment_type") or "?"))
			if (b.get("party_type") or "") != "Supplier":
				lech.append("%s không trỏ tới nhà cung cấp" % b["name"])
			if flt(b.get("unallocated_amount"), do) != 0:
				lech.append("%s còn %s đ chưa phân bổ" % (b["name"], _tien(b.get("unallocated_amount"))))
			if any(b.get(t) != "VND" for t in ("paid_from_account_currency", "paid_to_account_currency")) or any(flt(b.get(t)) != 1 for t in ("source_exchange_rate", "target_exchange_rate")):
				lech.append("%s chưa khớp tiền tệ VND và tỷ giá 1" % b["name"])
			tong_pb = 0.0
			for r in (b.get("tham_chieu") or []):
				if r.get("reference_doctype") != "Purchase Invoice":
					thua.append("%s trỏ tới %s %s (%s đ), không thuộc hồ sơ"
						% (b["name"], r.get("reference_doctype"), r.get("reference_name"), _tien(r.get("allocated_amount"))))
					continue
				hd = r.get("reference_name")
				tong_pb += flt(r.get("allocated_amount"))
				da[hd] = da.get(hd, 0.0) + flt(r.get("allocated_amount"))
				k = ke["hoa_don"].get(hd)
				if not k:
					continue
				if k.get("supplier") is None or k.get("company") is None:
					lech.append("%s: chưa đọc được nhà cung cấp hay công ty của hoá đơn" % hd)
				else:
					if b.get("party") != k["supplier"]:
						lech.append("%s ghi nhà cung cấp %s, hoá đơn %s thuộc %s"
							% (b["name"], b.get("party"), hd, k["supplier"]))
					if b.get("company") != k["company"]:
						lech.append("%s thuộc công ty %s, hoá đơn %s thuộc %s"
							% (b["name"], b.get("company"), hd, k["company"]))
				if k.get("nguon_chi") is None:
					lech.append("%s: chưa xác định được tài khoản chi để đối chiếu với %s" % (hd, b["name"]))
				elif b.get("paid_from") != k["nguon_chi"]:
					lech.append("%s chi từ %s, hồ sơ chi từ %s" % (b["name"], b.get("paid_from"), k["nguon_chi"]))
			if flt(b.get("paid_amount"), do) != flt(tong_pb, do):
				lech.append("%s trả %s đ nhưng chỉ phân bổ %s đ" % (b["name"], _tien(b.get("paid_amount")), _tien(tong_pb)))
		for hd, k in ke["hoa_don"].items():
			if hd not in da:
				thieu.append("%s: %s đ" % (hd, _tien(k["tien"])))
			elif flt(da[hd], do) != flt(k["tien"], do):
				lech.append("%s: đã phân bổ %s đ, hồ sơ %s đ" % (hd, _tien(da[hd]), _tien(k["tien"])))
		for hd in da:
			if hd not in ke["hoa_don"]:
				thua.append("%s: %s đ (không có trong hồ sơ)" % (hd, _tien(da[hd])))
	else:
		tt = ke.get("tra_truoc") or None
		tong = flt(flt(ke.get("tong")) - (flt(tt["tien"]) if tt else 0), do)
		je = [b for b in bo if b["doctype"] == "Journal Entry"]
		pe = [b for b in bo if b["doctype"] == "Payment Entry"]
		# v551: phần chờ hoá đơn là MỘT phiếu chi trả trước NCC.
		if tt:
			from vagabond.tra_truoc_ncc import loi_bo_tra_truoc
			if not pe:
				thieu.append("phiếu chi trả trước %s đ cho nhà cung cấp" % _tien(tt["tien"]))
			else:
				lech.extend(loi_bo_tra_truoc(tt, pe[0], do))
				thua.extend("%s (phiếu chi thứ %d)" % (b["name"], i + 2) for i, b in enumerate(pe[1:]))
		else:
			thua.extend("%s (không thuộc luồng không hoá đơn)" % b["name"] for b in pe)
		if not je and tong > 0:
			thieu.append("bút toán %s đ cho hồ sơ không hoá đơn" % _tien(tong))
		elif je and tong <= 0:
			thua.extend("%s (hồ sơ chỉ có phần trả trước)" % b["name"] for b in je)
			je = []
		elif len(je) > 1:
			thua.extend("%s (bút toán thứ %d)" % (b["name"], i + 2) for i, b in enumerate(je[1:]))
		if je:
			j = je[0]
			if j.get("company") != ke["company"]:
				lech.append("%s thuộc công ty %s, hồ sơ thuộc %s" % (j["name"], j.get("company"), ke["company"]))
			if flt(j.get("tong_no"), do) != tong:
				lech.append("%s ghi %s đ, hồ sơ %s đ" % (j["name"], _tien(j.get("tong_no")), _tien(tong)))
			no, co = {}, {}
			for r in (j.get("dong") or []):
				tk = r.get("account")
				if flt(r.get("debit_in_account_currency")):
					no[tk] = no.get(tk, 0.0) + flt(r.get("debit_in_account_currency"))
				if flt(r.get("credit_in_account_currency")):
					co[tk] = co.get(tk, 0.0) + flt(r.get("credit_in_account_currency"))
				if r.get("account_currency") != "VND" or flt(r.get("exchange_rate")) != 1:
					lech.append("%s dòng %s chưa khớp VND và tỷ giá 1" % (j["name"], tk))
				for ben in ("debit", "credit"):
					if r.get(ben) is None or flt(r.get(ben), do) != flt(r.get(ben + "_in_account_currency"), do):
						lech.append("%s dòng %s không khớp số theo tiền sổ" % (j["name"], tk))
				muon = (ke.get("doi_tac") or {}).get(tk) or {"party_type": "", "party": ""}
				if any((r.get(t) or "") != muon[t] for t in ("party_type", "party")):
					lech.append("%s dòng %s ghi đối tượng %s, hồ sơ là %s"
						% (j["name"], tk, r.get("party") or "trống", muon))
			for nhan, mong, co_gi in (("Nợ", ke.get("no") or {}, no), ("Có", ke.get("co") or {}, co)):
				for tk, tien in mong.items():
					if not tk:
						lech.append("hồ sơ có dòng chưa chọn tài khoản %s" % nhan)
					elif tk not in co_gi:
						thieu.append("%s %s: %s đ" % (nhan, tk, _tien(tien)))
					elif flt(co_gi[tk], do) != flt(tien, do):
						lech.append("%s %s ghi %s đ, hồ sơ %s đ" % (nhan, tk, _tien(co_gi[tk]), _tien(tien)))
				for tk, tien in co_gi.items():
					if tk not in mong:
						thua.append("%s %s: %s đ (không có trong hồ sơ)" % (nhan, tk, _tien(tien)))
	return {"du": 1 if bo and not (thieu or thua or lech) else 0,
		"thieu": thieu, "thua": thua, "lech": lech, "ten": ten}


def _cau_bo_chung_tu(kq):
	"""Mot cau tieng Viet mo ta bo chung tu thieu/thua/lech, de nem loi."""
	p = []
	if kq.get("thieu"):
		p.append("thiếu: " + "; ".join(kq["thieu"]))
	if kq.get("thua"):
		p.append("thừa: " + "; ".join(kq["thua"]))
	if kq.get("lech"):
		p.append("lệch: " + "; ".join(kq["lech"]))
	return ". ".join(p)


def _so_phai_chuyen(doc, do=2):
	"""Tinh lai tong, tam ung va so phai chuyen tu DONG cua ho so. Thuan.

	Codex #225 R4: 0 la gia tri hop le, None/thieu khong duoc am tham thanh 0
	hay thanh tong. So am phai la loi can kiem, khong max(0, ...), khong mien
	tru 1 dong.
	"""
	ten = doc.get("name")
	tong = flt(sum(flt(d.get("so_tien")) for d in (doc.get("dong") or [])), do)
	if tong <= 0:
		frappe.throw("Hồ sơ %s không có dòng nào có số tiền, chưa ghi nhận được." % ten)
	tam = doc.get("da_tam_ung")
	if tam is None:
		frappe.throw(
			"Hồ sơ %s chưa có số đã tạm ứng (ô trống, không phải 0). Mở hồ sơ lưu "
			"lại để máy tính, rồi ghi nhận sau." % ten
		)
	tam = flt(tam, do)
	if tam < 0:
		frappe.throw("Hồ sơ %s có số tạm ứng âm %s đ, cần kiểm lại." % (ten, _tien(tam)))
	con = flt(tong - tam, do)
	if con < 0:
		frappe.throw(
			"Hồ sơ %s trừ tạm ứng %s đ nhiều hơn tổng %s đ (âm %s đ). Không ghi "
			"nhận được, kế toán kiểm lại số tạm ứng." % (ten, _tien(tam), _tien(tong), _tien(-con))
		)
	da_luu = doc.get("con_lai")
	if da_luu is not None and flt(da_luu, do) != con:
		frappe.throw(
			"Hồ sơ %s lưu số còn phải chuyển %s đ nhưng tính lại từ các dòng là %s đ. "
			"Mở hồ sơ lưu lại cho khớp rồi ghi nhận." % (ten, _tien(da_luu), _tien(con))
		)
	return {"tong": tong, "tam_ung": tam, "con": con}


def _tao_but_toan(doc, ngay, phuong_thuc):
	"""Sinh Payment Entry trả nhà cung cấp, phân bổ vào đúng từng hoá đơn.

	GOP THEO HOA DON truoc khi phan bo. Ho so hoan ung gom nhieu khoan khong
	hoa don vao MOT hoa don mua, moi khoan mot dong; de nguyen ma duyet tung
	dong thi Payment Entry co hai ba dong tro cung mot Purchase Invoice, va
	ERPNext se phan bo chong len nhau - tra 3 trieu ma so sach ghi tra 9.
	"""
	from vagabond.chung_tu_tien import dat_dien_giai
	from vagabond.tra_tien_app import chep_unc, loi_khong_ro_tk, tk_tien_chi, ty_gia_chi

	con = [d for d in doc.dong if d.hoa_don]
	# Chi tu TK cong ty co hai the: chon hoa don GTGT co that thi van la
	# Payment Entry xoa cong no nhu luong NCC; go tay khoan khong hoa don
	# thi khong co gi de xoa, ghi thang Journal Entry theo dinh khoan.
	if (doc.loai or LOAI_NCC) == LOAI_TKCT and not con:
		return _tao_but_toan_tkct(doc, ngay, phuong_thuc)

	if not con:
		frappe.throw(
			"Hồ sơ %s chưa có hoá đơn mua nào để xoá công nợ. Với hồ sơ hoàn ứng, "
			"hoá đơn được lập ở bước giám đốc duyệt." % doc.name
		)

	from vagabond.tam_ung_app import phan_con_lai
	gom = phan_con_lai(doc)

	# MOT BUT TOAN CHO MOI NHA CUNG CAP.
	#
	# Truoc 19/08/2026 cho nay dung mot Payment Entry duy nhat voi
	# pe.party = doc.nha_cung_cap. Dung chung nao ho so con bi chan mot nha
	# mot ho so. Tu khi ho so hoan ung gom duoc nhieu nha, mot Payment Entry
	# khong the xoa no cua hai ben khac nhau: truong party chi nhan MOT
	# nguoi, va ERPNext se tu choi cac dong tham chieu tro sang hoa don cua
	# ben khac.
	#
	# Nen gom theo NHA CUNG CAP THAT CUA TUNG HOA DON, khong doc dau ho so.
	# Dau ho so cua luong hoan ung mang ten NGUOI DUOC HOAN UNG, dung no lam
	# party la ghi no sai cua.
	# CONG NO LUC DUYET, de doi chieu voi cong no LUC GHI SO (Codex #225 R6).
	no_luc_duyet = {}
	for d in con:
		if d.hoa_don not in no_luc_duyet:
			no_luc_duyet[d.hoa_don] = flt(d.con_no)

	theo_ncc = {}
	for ten_hd, tien in gom.items():
		hd = frappe.db.get_value(
			"Purchase Invoice", ten_hd,
			["supplier", "company", "grand_total", "outstanding_amount", "due_date",
				"docstatus", "currency"],
			as_dict=True,
		) or {}
		if not hd.get("supplier"):
			frappe.throw(
				"Hoá đơn %s không đọc được nhà cung cấp nên chưa sinh bút toán "
				"được. Nhờ kế toán mở hoá đơn đó kiểm lại." % ten_hd
			)
		o = theo_ncc.setdefault(hd["supplier"], {"cong_ty": hd.get("company"), "hd": []})
		o["hd"].append((ten_hd, tien, hd))

	ra = []
	for ma_ncc in sorted(theo_ncc):
		o = theo_ncc[ma_ncc]
		tong_nhom = sum(t for _, t, _ in o["hd"])
		pe = frappe.new_doc("Payment Entry")
		pe.payment_type = "Pay"
		pe.company = o["cong_ty"]
		pe.posting_date = ngay
		pe.party_type = "Supplier"
		pe.party = ma_ncc
		# So tai khoan nhan tien de mau in co, cung nguon voi tra_truoc.
		from vagabond import ncc as _ncc
		pe.party_bank_account = _ncc.tk_mac_dinh(ma_ncc) or None
		pe.paid_amount = flt(tong_nhom)
		pe.received_amount = flt(tong_nhom)
		pe.reference_no = doc.ma_giao_dich or doc.name
		pe.reference_date = ngay
		# Ho so tu khai ra minh la cha cua phieu nay. Day la CHO DUY NHAT
		# biet duoc mot khoan la hoan ung nhan vien hay tra nha cung cap
		# that: khoan hoan ung CO hoa don thi phieu chi lai mang ten nha
		# cung cap doc tu hoa don, khong mang ten nguoi duoc hoan ung, nen
		# nhin vao phieu khong tai nao doan ra. Xem vagabond/nghiep_vu_tien.py
		pe.vgb_ho_so_tt = doc.name
		dat_dien_giai(pe, "Thanh toán công nợ nhà cung cấp %s theo hồ sơ %s. "
			"Gồm %d hoá đơn: %s. Số tiền %s đ.%s" % (
				frappe.db.get_value("Supplier", ma_ncc, "supplier_name") or ma_ncc,
				doc.name, len(o["hd"]),
				", ".join(t for t, _x, _y in o["hd"]),
				"{:,.0f}".format(flt(tong_nhom)),
				(" Ghi chú: %s" % doc.ghi_chu) if doc.get("ghi_chu") else ""))
		if phuong_thuc and frappe.db.exists("Mode of Payment", phuong_thuc):
			pe.mode_of_payment = phuong_thuc
		# DOC LAI TUNG HOA DON NGAY CUA GHI SO, va DUNG khi khong du (Codex
		# #225 R6). Truoc v445 cho nay ghi
		#     allocated_amount = min(tien, outstanding)
		# con paid_amount van la ca tong. Doc erpnext version-16,
		# accounts/doctype/payment_entry/payment_entry.py:
		#   * set_unallocated_amount(): Pay ma tong phan bo nho hon tien tra
		#     thi phan du vao `unallocated_amount`, KHONG bao loi.
		#   * add_party_gl_entries(): `if self.unallocated_amount:` ghi No
		#     party_account (331) khong co against_voucher.
		#   * validate_allocated_amount_with_latest_data(): chi nem loi khi
		#     phan bo VUOT no, hoac khi outstanding tren dong tham chieu lech
		#     voi outstanding moi nhat.
		# Tuc la ho so duyet 100, no con 40, may se tra 100, gach no 40, va
		# 60 con lai nam im o 331 nhu mot khoan ung truoc cho nha cung cap.
		# Khong ai duyet khoan ung truoc do. Nen: du no thi phan bo DU so de
		# nghi, thieu no thi nem loi, ho so giu nguyen (giao dich lui ve).
		# Tra mot phan (no lon hon so de nghi) van hop le.
		do = _do_chinh_xac(pe)
		for ten_hd, tien, hd in o["hd"]:
			_kiem_hoa_don_luc_ghi_so(ten_hd, tien, hd, no_luc_duyet.get(ten_hd), o["cong_ty"], do)
			pe.append("references", {
				"reference_doctype": "Purchase Invoice",
				"reference_name": ten_hd,
				"total_amount": flt(hd.get("grand_total")),
				"outstanding_amount": flt(hd.get("outstanding_amount")),
				"allocated_amount": flt(tien),
				"due_date": hd.get("due_date"),
			})
		# TIEN DI RA TU TAI KHOAN NAO - o bat buoc, va la cho da lam
		# chi Dung ket ngay 28/08/2026 voi cau bao "Ty gia nguon la bat
		# buoc". Truoc do chi ho so "Chi tu TK cong ty" moi dien o nay vi
		# no co o chon tren man hinh; ho so cong no nha cung cap khong co
		# o do nen bo trong, va ERPNext khong the tu doan ra.
		tk_nh, ba = tk_tien_chi(o["cong_ty"], phuong_thuc, doc.tk_chi)
		if not tk_nh:
			frappe.throw(loi_khong_ro_tk(o["cong_ty"]))
		pe.paid_from = tk_nh
		if ba:
			pe.bank_account = ba
		pe.setup_party_account_field()
		pe.set_missing_values()
		# Cung mot loai tien thi ty gia la 1. Khac loai tien thi DUNG LAI
		# chu khong dat bua: dat bua o day la ghi sai so tien len so cai.
		if not flt(pe.source_exchange_rate):
			tg = ty_gia_chi(
				pe.paid_from_account_currency
				or frappe.db.get_value("Account", tk_nh, "account_currency"),
				frappe.db.get_value("Company", o["cong_ty"], "default_currency"),
			)
			if not tg:
				frappe.throw(
					"Tài khoản chi %s không cùng loại tiền với sổ của công ty nên máy "
					"chưa dựng được bút toán. Nhờ kế toán chọn tài khoản chi bằng đồng "
					"Việt Nam, hoặc khai tỷ giá trước." % tk_nh
				)
			pe.source_exchange_rate = tg
		pe.flags.ignore_permissions = True
		pe.insert(ignore_permissions=True)
		# UY NHIEM CHI phai co mat TRUOC khi ghi so: hook
		# `chan_thieu_dinh_kem` dem tep tren chinh but toan nay.
		chep_unc(doc.name, "Payment Entry", pe.name)
		pe.submit()
		ra.append(pe.name)
	# KHONG commit o day: `danh_dau_da_tra` giu MOT giao dich cho ca bo but
	# toan lan trang thai ho so (Codex #225 R1).
	return ", ".join(ra)


# --------------------------------------------------------- thư báo nhà cung cấp


@frappe.whitelist()
def gui_email_ncc(name, email=None, gui_that=1, thu_nghiem=0):
	"""Thư báo đã thanh toán kèm uỷ nhiệm chi, và đề nghị đối chiếu công nợ.

	Anh Việt 13/08/2026: "Purchasing hoặc Kế toán nhắn một cái là có thể
	gửi email thông báo được luôn". Anh mở rộng 28/08/2026: thư phải đính
	uỷ nhiệm chi, phải đề nghị nhà cung cấp đối chiếu công nợ, gửi từ hộp
	thư thu mua và gửi kèm bản sao cho kế toán.

	Vì sao gửi từ hộp THU MUA chứ không phải hộp erp: nhà cung cấp bấm Trả
	lời là thư về đúng người đang làm việc với họ. Hộp erp là hộp máy, không
	ai ngồi đọc.

	Vì sao gửi kèm bản sao cho kế toán: đối chiếu công nợ là việc của kế
	toán, mà thư đối chiếu lại đi từ thu mua. Không có bản sao thì kế toán
	không biết đã hẹn gì với nhà cung cấp.

	gui_that=0 chỉ dựng HTML để xem trước, không gửi cho ai.
	thu_nghiem=1 gửi đúng một địa chỉ để xem thử: không gửi bản sao cho ai,
	không đánh dấu hồ sơ là đã gửi thư.
	"""
	from vagabond.tra_tien_app import ds_unc_tho

	_kiem(VAI_LAP | VAI_FIN, "gửi thư báo nhà cung cấp")
	from vagabond import phieu_tra_truoc_app as ptt
	from vagabond import thu_tra_truoc
	# v1198: phiếu trả trước đi cùng cửa thư này, khác lời thư và chỗ ghi dấu.
	phieu = ptt.la_phieu(name)
	loai_ct = "Payment Entry" if phieu else "Vagabond Ho So TT"
	if cint(gui_that):
		frappe.db.get_value(loai_ct, name, "name", for_update=True)
	doc = thu_tra_truoc.cho_thu(name) if phieu else frappe.get_doc("Vagabond Ho So TT", name)
	# Ho so hoan ung: tien cong ty chuyen la chuyen cho NGUOI DA UNG, con
	# nha cung cap thi da duoc tra tien tu luc mua. Gui thu "chung toi da
	# thanh toan cong no" cho ho la bao mot viec khong xay ra, va voi ho so
	# gom nhieu nha thi con khong biet gui cho ai.
	if (doc.loai or LOAI_NCC) in (LOAI_HU, LOAI_HU_HD):
		frappe.throw(
			"Hồ sơ %s là hồ sơ hoàn ứng: tiền công ty chuyển là trả lại cho "
			"%s, còn nhà cung cấp đã được trả tiền từ lúc mua. Thư báo thanh "
			"toán chỉ dùng cho hồ sơ công nợ nhà cung cấp."
			% (doc.name, doc.ten_ncc or doc.nha_cung_cap)
		)
	# Gui THU thi khong doi ho so da tra: ca muc dich cua no la xem mat la
	# thu truoc khi no den tay nha cung cap. Thu di dung mot dia chi nguoi
	# bam tu go, khong cc ai, va tieu de mang san chu GUI THU.
	if doc.trang_thai != TT_DA_TRA and cint(gui_that) and not cint(thu_nghiem):
		frappe.throw(
			"Hồ sơ chưa ở trạng thái Đã thanh toán, gửi thư báo lúc này là "
			"báo nhầm cho nhà cung cấp. Muốn xem mặt lá thư thì bấm Gửi thử."
		)
	from vagabond import thu_ncc
	thu = cint(thu_nghiem)
	try:
		ds = (thu_ncc.nguon_email_ncc(doc.nha_cung_cap, email, doc.email_ncc) if not cint(gui_that)
			else thu_ncc.tach_email(email) if thu else thu_ncc.dia_chi_ncc(doc.nha_cung_cap, email, doc.email_ncc))
	except ValueError as e:
		frappe.throw(str(e))
	if thu and len(ds) != 1:
		frappe.throw("Gửi thử chỉ nhận đúng một địa chỉ email, không CC ai.")
	if cint(gui_that) and not ds:
		frappe.throw("Chưa có email NCC. Điền email trên nhà cung cấp hoặc liên hệ rồi gửi lại.")
	dinh = _tep_dinh_thu(thu_tra_truoc.ds_unc(name) if phieu else ds_unc_tho(doc.name), doc.name, nghiem=bool(cint(gui_that) and not thu))
	noi_dung = thu_tra_truoc.thu_html(doc, dinh) if phieu else _thu_html(doc, dinh)
	if not dinh:
		noi_dung = "<p><b>BẢN XEM THỬ: chưa có UNC đọc được, chưa đủ điều kiện gửi NCC.</b></p>" + noi_dung
	if not cint(gui_that):
		return {"xem_truoc": 1, "html": noi_dung, "toi": ds[0] if ds else "", "cc": ds[1:]}
	if not dinh and not thu:
		frappe.throw("Chưa đính UNC. Đính uỷ nhiệm chi đọc được vào hồ sơ rồi gửi lại.")
	# Frappe16.27.1 email.sendmail xây Email Queue trong transaction;
	# delayed=True không tạo callback SMTP. Hai thư và dấu hồ sơ commit cùng nhau.
	if not thu and (cint(doc.email_da_gui) or thu_ncc.bang_chung(name, loai_ct)):
		return {"ok": 1, "da_co": 1, "toi": doc.email_gui_toi or ", ".join(ds), "thu_bang_chung": thu_ncc.bang_chung(name, loai_ct)}
	if not thu and doc.trang_thai != TT_DA_TRA:
		frappe.throw("Hồ sơ không còn Đã thanh toán. Kiểm lại trạng thái trước khi gửi thư.")
	tieu_de = "%s%s - Thông báo thanh toán và đề nghị đối chiếu công nợ (%s)" % (
		"[GỬI THỬ] " if thu else "", TEN_TIEM, doc.name)
	if phieu:
		tieu_de = thu_tra_truoc.tieu_de(TEN_TIEM, doc.name, thu)
	frappe.db.savepoint("thu_ncc_hai_ban")
	try:
		q = frappe.sendmail(recipients=ds[:1], cc=[] if thu else ds[1:], sender=EMAIL_THU_MUA,
			subject=tieu_de, message=noi_dung, attachments=dinh,
			reference_doctype=loai_ct, reference_name=doc.name,
			message_id=None if thu else thu_ncc.ma_thu(name,"ncc"), delayed=True, retry=2,
			expose_recipients="header")
		if not q:
			frappe.throw("Chưa tạo được thư. Kiểm hộp thư gửi và địa chỉ NCC.")
		if {r.recipient.lower() for r in q.recipients} != set(ds):
			frappe.throw("Có email NCC chưa được đưa vào thư. Kiểm địa chỉ hoặc trạng thái ngừng nhận thư rồi thử lại.")
		if not thu:
			from vagabond.thu_khung import h
			ban_sao = "<p><b>BẢN SAO KẾ TOÁN</b><br>Thư NCC được xếp hàng lúc %s.<br>Gửi tới: %s<br>CC: %s</p>" % (h(str(now_datetime())),h(ds[0]),h(", ".join(ds[1:])))
			q2 = frappe.sendmail(recipients=[EMAIL_KE_TOAN], cc=[], sender=EMAIL_THU_MUA,
				subject="[BAN SAO] " + tieu_de, message=ban_sao+noi_dung, attachments=dinh,
				reference_doctype=loai_ct, reference_name=doc.name,
				message_id=thu_ncc.ma_thu(name,"ke-toan"), delayed=True, retry=2, expose_recipients="header")
			if not q2:
				frappe.throw("Chưa tạo được bản sao kế toán. Chưa xếp hàng thư NCC; kiểm hộp thư rồi thử lại.")
			doc.db_set("email_da_gui", 1, update_modified=False)
			doc.db_set("email_gui_luc", now_datetime(), update_modified=False)
			doc.db_set("email_gui_toi", ", ".join(ds), update_modified=False)
			if phieu:
				# Vết là dấu đã gửi của phiếu nên phải lưu cùng lượt với thư, không ghi sau.
				frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": loai_ct,
					"reference_name": doc.name, "content": "%s%s, CC %s, kèm %d tệp" % (thu_tra_truoc.VET_DA_GUI, ds[0],
						", ".join(ds[1:]), len(dinh))}).insert(ignore_permissions=True)
	except Exception:
		frappe.db.rollback(save_point="thu_ncc_hai_ban")
		raise
	frappe.db.commit()
	if not phieu:
		_ghi_vet(doc.name, "%s thư tới %s, CC %s, kèm %d tệp; xem trạng thái hàng đợi để biết đã gửi." % ("Xếp hàng gửi thử" if thu else "Xếp hàng", ds[0], ", ".join(ds[1:]), len(dinh)))
	return {"ok": 1, "toi": ds[0], "cc": [] if thu else ds[1:], "thu_nghiem": thu, "tep": len(dinh), "xep_hang": 1}


def _tep_dinh_thu(ds_tep, ma="APP", nghiem=True):
	"""Đọc nội dung tệp lên để đính vào thư.

	Đính bằng NỘI DUNG chứ không bằng đường dẫn: uỷ nhiệm chi để chế độ
	riêng tư, gửi đường dẫn đi thì nhà cung cấp bấm vào chỉ thấy màn đăng
	nhập. Tệp nào đọc không được thì báo để đính lại, không gửi thiếu UNC.
	"""
	ra = []
	for stt, f in enumerate(ds_tep or [], 1):
		try:
			tep = frappe.get_doc("File", f.name)
			from vagabond.thu_ncc import ten_unc
			noi_dung = tep.get_content()
			if not noi_dung:
				raise ValueError("Tệp UNC trống.")
			ra.append({"fname": ten_unc(ma, stt, tep.file_name or f.name), "fcontent": noi_dung})
		except Exception:
			if nghiem:
				frappe.throw("Không đọc được tệp UNC %s. Đính lại tệp rồi gửi thư." % f.name)
	return ra


def _thu_html(doc, dinh=None):
	"""Nội dung thư báo thanh toán. Tách riêng để xem trước được mà không gửi.

	Từ 03/09/2026 đi qua khuôn thư chung (vagabond/thu_khung.py). Bản trước
	(v369 tới v393) HỎNG: nút "Phản hồi đối chiếu" tham chiếu biến phông `mc`
	nằm ngoài phạm vi khai báo, mỗi lần bấm gửi là máy chủ ném NameError. Đây
	đúng là kiểu lỗi mà việc mỗi tệp tự dựng thư sinh ra.
	"""
	from vagabond import thu_khung as _tk

	h = _tk.h
	dong = [
		[h(d.so_hd_ncc or d.noi_dung or d.hoa_don), _ngay_vn(d.ngay_hd), _tien(d.so_tien) + " đ"]
		for d in doc.dong
	]
	bang = _tk.bang(
		[("Số hoá đơn", "left"), ("Ngày", "left"), ("Số tiền", "right")], dong,
		tong=("Tổng thanh toán", _tien(doc.tong_tien) + " đ"), goc_anh=_tk.goc_anh(),
	)

	chi_tiet_tra = [
		"Ngày thanh toán: <b>%s</b>" % _ngay_vn(doc.ngay_thanh_toan),
		"Hình thức: <b>%s</b>" % h(doc.phuong_thuc or "Chuyển khoản"),
	]
	if doc.ma_giao_dich:
		chi_tiet_tra.append("Mã giao dịch: <b>%s</b>" % h(doc.ma_giao_dich))
	if doc.noi_dung_ck:
		chi_tiet_tra.append("Nội dung chuyển khoản: <b>%s</b>" % h(doc.noi_dung_ck))
	chi_tiet_tra.append("Mã hồ sơ bên chúng tôi: <b>%s</b>" % h(doc.name))
	for tep in dinh or []:
		chi_tiet_tra.append("Tệp uỷ nhiệm chi: <b>%s</b>" % h(tep["fname"]))

	than = (
		_tk.doan("Kính gửi <b>%s</b>," % h(doc.ten_ncc or doc.nha_cung_cap))
		+ _tk.doan(
			"%s xin thông báo đã <b>thanh toán</b> cho quý công ty số tiền <b>%s đ</b> "
			"cho %d hoá đơn dưới đây. Vui lòng xem danh sách tệp uỷ nhiệm chi ở phần Thông tin thanh toán."
			% (TEN_TIEM, _tien(doc.tong_tien), len(doc.dong))
		)
		+ bang
		+ _tk.nhan_hoa("Thông tin thanh toán")
		+ _tk.o_kem("<br>".join(chi_tiet_tra), goc_anh=_tk.goc_anh())
		+ _o_doi_chieu()
		+ _tk.doan("Trân trọng cảm ơn quý công ty đã đồng hành cùng chúng tôi.", cach=0)
	)
	return _tk.khung(
		"Thông báo thanh toán và đề nghị đối chiếu công nợ", than,
		nut_html=_nut_doi_chieu(doc), chan="ncc", nhan="Thanh toán công nợ",
		banner="thanh_toan_cong_no",
	)


def _o_doi_chieu():
	"""Khối đề nghị đối chiếu công nợ, viền robin egg cho nổi khỏi phần trên.

	Nói rõ ba việc mong nhà cung cấp làm và một mốc thời gian. Không có
	mốc thì thư này chỉ là thư báo, không thành lời mời đối chiếu.
	"""
	from vagabond import thu_khung as _tk

	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" '
		'style="margin:16px 0 14px"><tr><td style="padding:14px 16px;border:2px solid '
		+ _tk.XANH + ';font-family:' + _tk.PHONG + ';font-size:13.5px;'
		'line-height:1.7;color:' + _tk.MUC + '">'
		'<div style="font-weight:bold;font-size:14px;margin:0 0 6px">Đề nghị đối chiếu công nợ</div>'
		"Kính mong quý công ty kiểm tra và phản hồi giúp ba điều:"
		'<div style="margin:7px 0 0">1. Số tiền trên đã về tài khoản của quý công ty chưa.</div>'
		'<div>2. Các hoá đơn liệt kê ở trên đã được ghi nhận thanh toán đủ chưa.</div>'
		'<div>3. Sau lần thanh toán này, công nợ hai bên còn lại bao nhiêu.</div>'
		'<div style="margin:9px 0 0">Nếu có sai lệch, xin quý công ty gửi lại bảng công nợ để '
		"hai bên soát chung. Không nhận được phản hồi trong <b>05 ngày làm việc</b>, chúng tôi "
		"xin phép hiểu là số liệu đã khớp.</div>"
		"</td></tr></table>"
	)


def _nut_doi_chieu(doc):
	"""Nút trả lời thẳng về hộp thư kế toán, tiêu đề điền sẵn."""
	from vagabond import thu_khung as _tk

	tieu_de = "Doi chieu cong no - %s" % doc.name
	dia_chi = "mailto:%s?subject=%s" % (EMAIL_KE_TOAN, tieu_de.replace(" ", "%20"))
	return (
		_tk.nut(dia_chi, "Phản hồi đối chiếu công nợ", goc_anh=_tk.goc_anh())
		+ '<div style="font-family:' + _tk.PHONG + ';font-size:13px;color:'
		+ _tk.CHU_PHU + ';margin:0 0 8px">Hoặc bấm Trả lời ngay trong thư này.</div>'
	)


# ------------------------------------------------- nội dung chuyển khoản (MB)


# Nguoi ta gioi han noi dung chuyen khoan quanh 90-100 ky tu tuy ngan hang.
# Cat o 90 cho chac, va cat o cho nao khong lam mat ma APP - ma nam ngay dau
# chuoi chinh la vi vay.
DAI_ND_CK = 90


def _so_hd_ncc(doc):
	"""Số hoá đơn của NHÀ CUNG CẤP trên từng dòng, theo đúng thứ tự dòng.

	Lấy số của NCC (bill_no) chứ không lấy mã HDM nội bộ: nhà cung cấp đối
	chiếu công nợ theo số của họ, mã HDM-2026-xxxxx họ không biết là gì.
	"""
	ra = []
	for d in doc.dong or []:
		so = str(getattr(d, "so_hd_ncc", "") or "").strip()
		if not so and getattr(d, "hoa_don", None):
			so = str(frappe.db.get_value("Purchase Invoice", d.hoa_don, "bill_no") or "").strip()
		so = re.sub(r"[^A-Za-z0-9]", "", _bo_dau(so)).upper()
		if so and so not in ra:
			ra.append(so)
	return ra


def _noi_dung_ck(doc):
	"""Nội dung chuyển khoản: mã hồ sơ đứng trước, rồi số hoá đơn NCC.

	Anh Việt 23/08/2026 đề nghị dạng:
	    THE VAGABOND THANH TOAN HD26957 HD26958 MA PHIEU APP.26.08.011

	ĐÃ ĐỔI MỘT ĐIỂM so với đề nghị đó, và đây là lý do, đừng đảo lại:
	mã hồ sơ phải đứng ĐẦU chứ không đứng cuối. Ngân hàng cắt nội dung ở
	ĐUÔI khi vượt hạn mức (quanh 90 ký tự tuỳ ngân hàng). Đặt mã ở cuối thì
	hồ sơ nào nhiều hoá đơn là mã bị cắt mất, mà mã chính là thứ
	`_sepay_theo_ma_app` dò để tự khớp tiền đã chi. Mất mã thì nút "Dò SePay"
	im lặng báo chưa chuyển trong khi tiền đã đi - sai lặng lẽ, không ai
	thấy. Số hoá đơn bị cắt bớt thì nhà cung cấp vẫn đối chiếu được vì đã có
	mã hồ sơ và số tiền.

	Bỏ dấu vì ngân hàng đẩy nội dung có dấu về SePay là thành dấu hỏi.
	"""
	viec = "HOAN UNG" if (doc.loai or LOAI_NCC) in (LOAI_HU, LOAI_HU_HD) else "THANH TOAN"
	if doc.loai == "Tra truoc":
		viec = "TRA TRUOC"
	phan = ["VAGABOND", doc.name, viec]
	phan += ["HD" + x for x in _so_hd_ncc(doc)]
	# Ten NCC dat CUOI CUNG: day la phan duoc phep mat khi ngan hang cat.
	ten = _bo_dau(doc.ten_nhan or doc.ten_ncc or doc.nha_cung_cap or "").upper()
	if ten:
		phan.append(ten)
	nd = " ".join(phan)
	nd = re.sub(r"[^A-Za-z0-9 .]", " ", nd)
	nd = re.sub(r"\s+", " ", nd).strip()
	return nd[:DAI_ND_CK].strip()


@frappe.whitelist()
def noi_dung_chuyen_khoan(name, luu=1):
	"""Sinh sẵn số tài khoản, tên thụ hưởng và nội dung để chị Dung copy.

	Anh Việt 13/08/2026: "generate ra stk, tên người thụ hưởng, nội dung
	chuyển khoản (kèm mã) để chị Dung chỉ việc copy paste vào file chuyển
	khoản theo lô của MB".

	Trả thêm dòng dán thẳng vào file lô: các cột phân cách bằng Tab, dán vào
	Excel là mỗi cột một ô, khỏi phải tách tay.
	"""
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.noi_dung_chuyen_khoan(name)
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán")
	doc = frappe.get_doc("Vagabond Ho So TT", name)

	# Chua khai tai khoan tren ho so thi thu doc lai tu Bank Account - co the
	# ke toan vua khai xong sau khi ho so da lap.
	if not (doc.stk_nhan or "").strip():
		for k, v in (_tk_nhan(doc.nha_cung_cap) or {}).items():
			if v and not doc.get(k):
				doc.set(k, v)
	if not (doc.ten_nhan or "").strip():
		doc.ten_nhan = doc.ten_ncc or doc.nha_cung_cap

	nd = _noi_dung_ck(doc)
	so_tien = flt(doc.con_lai) if doc.con_lai is not None else flt(doc.tong_tien)
	if so_tien <= 0:
		frappe.throw("Hồ sơ không còn tiền phải chuyển. Nếu đã cấn đủ, bấm Hoàn tất quyết toán; không lập thêm lệnh chuyển tiền.")
	if cint(luu):
		doc.db_set("noi_dung_ck", nd, update_modified=False)
		for k in ("ten_nhan", "stk_nhan", "ngan_hang_nhan"):
			if doc.get(k):
				doc.db_set(k, doc.get(k), update_modified=False)
		frappe.db.commit()
	return _ck_cho_man(doc, nd)


def _ck_cho_man(doc, nd=None):
	"""Sáu ô và dòng dán vào tệp lô MB. Một thân cho hồ sơ và phiếu trả trước
	(phiếu đã dựng dạng hồ sơ, xem lo_chi_tra_truoc.doc)."""
	nd = nd or _noi_dung_ck(doc)
	so_tien = flt(doc.con_lai) if doc.con_lai is not None else flt(doc.tong_tien)
	thieu = []
	if not (doc.stk_nhan or "").strip():
		thieu.append("số tài khoản")
	if not (doc.ngan_hang_nhan or "").strip():
		thieu.append("tên ngân hàng")

	# Cau truc cot do ngan_hang.tep_lo quyet, KHONG dung o day nua.
	#
	# Anh Viet chot 17/08/2026: moi nut Xuat MB Biz tren app deu goi chung
	# mot ham backend. Truoc do cho nay va man hoan tien moi cho mot bang
	# cot rieng, va do dung la cai bay "hai ban song song" da lam hong ba
	# viec trong ngay 16/08.
	from vagabond.ngan_hang import tep_lo
	import json as _json

	lo = tep_lo(
		_json.dumps(
			[
				{
					"so_tk": doc.stk_nhan,
					"ten_nhan": doc.ten_nhan,
					"ngan_hang": doc.ngan_hang_nhan,
					"so_tien": so_tien,
					"noi_dung": nd,
				}
			]
		)
	)
	cot = lo["cot"]
	gia_tri = [str(x) for x in lo["bang"][0]]
	return {
		"tsv": lo["tsv"],
		"nhac_lo": lo.get("nhac", []),
		"ma": doc.name,
		"ten_nhan": (doc.ten_nhan or "").strip(),
		"ten_nhan_ck": _bo_dau(doc.ten_nhan or "").upper(),
		"stk": (doc.stk_nhan or "").strip(),
		"ngan_hang": (doc.ngan_hang_nhan or "").strip(),
		"so_tien": so_tien,
		"tong_tien": flt(doc.tong_tien),
		"da_tam_ung": flt(doc.da_tam_ung),
		"noi_dung": nd,
		"cot": cot,
		"dong_mb": "\t".join(gia_tri),
		"thieu": thieu,
	}


def _doi_tk_thi_ky_lai(doc):
	"""Đổi tài khoản nhận tiền sau khi đã duyệt thì phải xin chữ ký giám đốc lại.

	Trước 04/09/2026 hai hàm đổi tài khoản chỉ chặn đúng trạng thái đã thanh
	toán. Hồ sơ ở "Đã duyệt, chờ chuyển tiền" vẫn đổi được ba ô tên, số tài
	khoản, ngân hàng; lại ghi bằng `db_set(update_modified=False)` nên mốc
	sửa cũng không đổi, nhìn vào không thấy tờ đã bị đụng. Sáng hôm sau kế
	toán mở ra thấy trạng thái Đã duyệt, ba ô điền sẵn, nội dung chuyển khoản
	đúng mã hồ sơ, và chuyển tiền vào một tài khoản lạ.

	Không chặn cứng, vì đổi tài khoản là việc có thật (khai nhầm ngân hàng
	thì phải sửa). Nhưng đổi xong thì chữ ký giám đốc không còn giá trị với
	tờ này nữa, nên hạ về bước chờ giám đốc để ký lại.
	"""
	if doc.get("vgb_can_ung"):
		frappe.throw("Hồ sơ đang cấn tiền cấp trước. Bấm Bỏ cấn tạm ứng trước khi đổi tài khoản nhận rồi duyệt lại.")
	if doc.trang_thai != TT_DA_DUYET:
		return ""
	cu = "%s · %s · %s" % (doc.ten_nhan or "-", doc.stk_nhan or "-", doc.ngan_hang_nhan or "-")
	doc.db_set("trang_thai", TT_CHO_GD, update_modified=False)
	doc.db_set("gd_boi", "", update_modified=False)
	doc.db_set("gd_luc", None, update_modified=False)
	# v930 (Codex #915): db_set không chạy on_update nên tin "chờ giám đốc duyệt lại" báo thẳng ở đây,
	# cùng giao dịch với lần đổi (hai cửa sua_tk_nhan, doi_tk_nhan đều qua hàm này rồi mới commit).
	from vagabond.tin_ho_so_tt import bao_ky_lai

	bao_ky_lai(doc)
	return cu


@frappe.whitelist()
def sua_tk_nhan(name, ten_nhan=None, stk_nhan=None, ngan_hang_nhan=None):
	"""Sửa tay tài khoản nhận tiền trên hồ sơ (khi Bank Account chưa khai)."""
	_kiem(VAI_LAP | VAI_FIN, "sửa tài khoản nhận tiền")
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	if doc.trang_thai == TT_DA_TRA:
		frappe.throw("Hồ sơ đã thanh toán rồi, không sửa tài khoản nhận nữa.")
	cu_tk = _doi_tk_thi_ky_lai(doc)
	if ten_nhan is not None:
		doc.db_set("ten_nhan", (ten_nhan or "").strip(), update_modified=False)
	if stk_nhan is not None:
		doc.db_set("stk_nhan", re.sub(r"\s+", "", str(stk_nhan or "")), update_modified=False)
	if ngan_hang_nhan is not None:
		doc.db_set("ngan_hang_nhan", (ngan_hang_nhan or "").strip(), update_modified=False)
	frappe.db.commit()
	_ghi_vet(doc.name, "Sửa tài khoản nhận tiền bởi %s" % frappe.session.user)
	if cu_tk:
		_ghi_vet(doc.name, "Đổi tài khoản nhận SAU khi đã duyệt (cũ: %s), "
			"hồ sơ hạ về chờ giám đốc ký lại." % cu_tk)
	return noi_dung_chuyen_khoan(name, luu=1)


@frappe.whitelist()
def doi_tk_nhan(name, tk_hoan=None):
	"""Đổi tài khoản nhận tiền của một hồ sơ bằng cách CHỌN, không gõ tay.

	QT-31 chốt ô ngân hàng phải là ô chọn. Gõ tay ba ô như đường cũ thì sai
	một chữ trong tên ngân hàng là uỷ nhiệm chi bị trả về, mà không ai biết
	sai ở đâu. Chọn một Bank Account thì cả ba ô lấy nguyên từ hồ sơ ngân
	hàng, và hồ sơ giữ được cái link để đối chiếu.

	Đường gõ tay `sua_tk_nhan` vẫn còn, cho những hồ sơ mà chị Dung chưa kịp
	khai Bank Account bên Next.
	"""
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.doi_tk_nhan(name, tk_hoan)
	_kiem(VAI_LAP | VAI_FIN, "sửa tài khoản nhận tiền")
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	if doc.trang_thai == TT_DA_TRA:
		frappe.throw("Hồ sơ đã thanh toán rồi, không sửa tài khoản nhận nữa.")
	cu_tk = _doi_tk_thi_ky_lai(doc)
	# Hoan ung thi tien ve tui NGUOI UNG, con cong no NCC thi ve tui nha
	# cung cap. Truyen dung chu tai khoan vao de hang rao o `_dat_tk_nhan`
	# soi duoc.
	chu = (doc.nguoi_ung or doc.nha_cung_cap or "").strip()
	doc.tk_nhan = _dat_tk_nhan(doc, tk_hoan, chu)
	for o in ("tk_nhan", "ten_nhan", "stk_nhan", "ngan_hang_nhan"):
		doc.db_set(o, doc.get(o) or "", update_modified=False)
	frappe.db.commit()
	_ghi_vet(doc.name, "Chọn tài khoản nhận tiền %s bởi %s" % (doc.tk_nhan, frappe.session.user))
	if cu_tk:
		_ghi_vet(doc.name, "Đổi tài khoản nhận SAU khi đã duyệt (cũ: %s), "
			"hồ sơ hạ về chờ giám đốc ký lại." % cu_tk)
	return noi_dung_chuyen_khoan(name, luu=1)


# ------------------------------------------------ tài khoản chi của hồ sơ (v1154)

TT_CHON_TK_CHI = (TT_NHAP, TT_TU_CHOI, TT_CHO_FIN, TT_CHO_GD, TT_DA_DUYET)


def _cong_ty_hoa_don(doc):
	"""Công ty của các hoá đơn trong hồ sơ. Rỗng khi không có hoá đơn hay lẫn nhiều công ty."""
	ds = list(_ke_hoach_phan_bo(doc))
	cty = {frappe.db.get_value("Purchase Invoice", t, "company") for t in ds}
	return cty.pop() or "" if len(cty) == 1 else ""


def _nguon_chi_cho_man(doc):
	"""Tiền của hồ sơ đi ra từ tài khoản nào, để màn bày và cho đổi.

	Chỉ hồ sơ có hoá đơn trả bằng phiếu chi. Chi từ TK công ty đã chọn lúc
	lập và ghi vào từng khoản; hoàn ứng không hoá đơn cũng ghi theo khoản."""
	if (doc.loai or LOAI_NCC) not in (LOAI_NCC, LOAI_HU_HD) or doc.trang_thai == TT_HUY:
		return None
	if doc.trang_thai == TT_DA_TRA and not doc.get("tk_chi"):
		# Đã ghi sổ theo mặc định lúc đó; mặc định hôm nay có thể đã khác.
		return None
	cty = _cong_ty_hoa_don(doc)
	if not cty:
		return None
	from vagabond.tra_tien_app import tk_tien_chi

	so_cai, ma = tk_tien_chi(cty, doc.get("phuong_thuc") or "Chuyển khoản", doc.get("tk_chi"))
	b = (frappe.db.get_value("Bank Account", ma, ["account_name", "bank", "bank_account_no"], as_dict=True) if ma else None) or {}
	return {
		"ma": ma or "", "ten": b.get("account_name") or so_cai or "", "ngan_hang": b.get("bank") or "",
		"so_tk": b.get("bank_account_no") or "", "mac_dinh": 0 if doc.get("tk_chi") else 1,
		"doi_duoc": 1 if (VAI_FIN & _vai()) and doc.trang_thai in TT_CHON_TK_CHI and not doc.get("vgb_can_ung") else 0,
	}


@frappe.whitelist()
def ds_tk_chi(name):
	"""Tài khoản công ty chọn được cho hồ sơ này, đúng công ty của hoá đơn."""
	_kiem(VAI_FIN, "chọn tài khoản chi")
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.ds_tk_chi(name)
	cty = _cong_ty_hoa_don(frappe.get_doc("Vagabond Ho So TT", name))
	return {"tk": _tk_cong_ty(cty) if cty else []}


@frappe.whitelist(methods=["POST"])
def chon_tk_chi(name, tk_chi):
	"""Kế toán chọn tiền của hồ sơ đi ra từ tài khoản nào, ví dụ tài khoản thấu chi.

	Trước v1154 hồ sơ nhà cung cấp không có chỗ chọn: máy luôn lấy tài khoản
	mặc định của hình thức Chuyển khoản, nên khoản chi từ thấu chi không khớp
	sao kê, ghi nhận kèm lý do thì trừ nhầm tài khoản.

	Số tiền và người nhận không đổi nên KHÔNG xin giám đốc ký lại. Ở đây không
	ghi sổ: bút toán vẫn chờ kế toán bấm Ghi nhận đã thanh toán.
	"""
	from vagabond.lo_chi import _lo_khac, tk_da_ra

	_kiem(VAI_FIN, "chọn tài khoản chi")
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.chon_tk_chi(name, tk_chi)

	def kiem(doc, tk):
		lo = _lo_khac(doc.name)
		if not lo:
			return
		# v1180 (29/12/2026): lô chuyển hai đợt từ hai tài khoản. Tiền đã ra thì sao
		# kê là căn cứ: chỉ nhận đúng tài khoản có tiền ra, hồ sơ vẫn ở trong lô.
		ra = tk_da_ra(doc.name, _so_phai_chuyen(doc, _do_chinh_xac())["con"])
		if not ra:
			frappe.throw("Hồ sơ đang nằm trong lô %s và sao kê chưa cho biết tiền đã đi từ tài khoản nào. "
				"Chờ sao kê về, hoặc bỏ khỏi lô rồi đổi tài khoản chi." % lo)
		if ra != tk:
			frappe.throw("Sao kê cho thấy tiền của hồ sơ này đã đi từ tài khoản %s. Chọn đúng tài khoản đó." % ra)

	tk = _doi_tk_chi(name, tk_chi, kiem=kiem)
	frappe.db.commit()
	return {"ok": 1, "tk_chi": tk}


def _doi_tk_chi(name, tk_chi, kiem=None, dong=(), vi_sao=""):
	"""Thân đổi tài khoản chi, không commit. Một nguồn cho nút Chọn tài khoản chi và
	lượt Ghi nhận các dòng đã khớp của lô (v1181, máy điền theo sao kê).

	dong: dòng sao kê sẽ dùng ngay sau đó, để khoá theo đúng thứ tự của bo_sao_ke_db."""
	from vagabond import bo_sao_ke_db as bs

	bs.khoa_phieu("Vagabond Ho So TT", name, dong)
	doc = frappe.get_doc("Vagabond Ho So TT", name, for_update=True)
	if doc.trang_thai not in TT_CHON_TK_CHI:
		frappe.throw("Hồ sơ đang ở %s, không đổi tài khoản chi được nữa." % NHAN.get(doc.trang_thai, doc.trang_thai))
	if (doc.loai or LOAI_NCC) not in (LOAI_NCC, LOAI_HU_HD):
		frappe.throw("Loại hồ sơ này đã ghi tài khoản chi theo từng khoản lúc lập. Cần đổi thì huỷ rồi lập lại.")
	if doc.get("vgb_can_ung"):
		frappe.throw("Hồ sơ đang cấn tiền cấp trước. Bấm Bỏ cấn tạm ứng trước khi đổi tài khoản chi.")
	cty = _cong_ty_hoa_don(doc)
	if not cty:
		frappe.throw("Hồ sơ chưa có hoá đơn, hoặc hoá đơn thuộc nhiều công ty. Kiểm lại hoá đơn rồi chọn tài khoản chi.")
	tk = next((t for t in _tk_cong_ty(cty) if t["ma"] == (tk_chi or "").strip()), None)
	if not tk:
		frappe.throw("Tài khoản này không nằm trong danh sách tài khoản chi của công ty. Tải lại hồ sơ rồi chọn lại.")
	if doc.get("tk_chi") == tk["ma"]:
		return tk["ma"]
	if (doc.get("ma_giao_dich") or "").strip() or bs.doc_hien_tai(doc)["dong"]:
		frappe.throw("Hồ sơ đã gắn giao dịch sao kê của tài khoản đang chọn. Bấm Bỏ đối chiếu trước khi đổi tài khoản chi.")
	if _but_toan_cua_ho_so(doc.name):
		frappe.throw("Hồ sơ đã có bút toán ghi sổ nên không đổi tài khoản chi được. Kế toán kiểm bút toán đó trước.")
	if kiem:
		kiem(doc, tk["ma"])
	cu = (_nguon_chi_cho_man(doc) or {}).get("ma") or "chưa xác định"
	doc.db_set("tk_chi", tk["ma"], update_modified=False)
	_ghi_vet(doc.name, "Chọn tài khoản chi %s (trước đó: %s) bởi %s%s" % (tk["ma"], cu, frappe.session.user, vi_sao))
	return tk["ma"]


# --------------------------------------------------------- xuất bộ hồ sơ (ZIP)


@frappe.whitelist()
def xuat_ho_so(name):
	_kiem_cua_doc_cu()
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xuất bộ hồ sơ thanh toán")
	return _doc_xuat_ho_so(name=name)


def _doc_xuat_ho_so(name, cong_ty=None, chi_doc=False, cua_tep="apptt"):
	"""Gói cả bộ chứng từ của một hồ sơ thành MỘT tệp PDF khổ A4 dọc.

	Anh Việt 13/08/2026: *"khi bấm nút này thì sẽ xuất ra 1 file PDF size A4
	dọc combine của tất cả các file hồ sơ lại như file Uyên làm mà anh gửi
	em. Không xuất file Zip em ạ"*.

	Cách làm: dựng MỘT trang HTML dài gồm tờ đề nghị, bản in từng chứng từ,
	rồi mỗi ảnh scan một trang; ngắt trang giữa các phần; đưa qua một lượt
	get_pdf duy nhất. Làm vậy thì ảnh vào thẳng PDF mà không cần thư viện
	ghép, và cỡ giấy do CSS quyết nên chắc chắn A4 dọc.

	Tệp đính kèm là PDF thì không nhét vào HTML được. Có thư viện ghép thì
	nối vào cuối; không có thì liệt kê ở trang mục lục chứ không bỏ im - bộ
	hồ sơ thiếu tờ mà không ai biết là thiếu thì tệ hơn báo lỗi.
	"""

	d = _doc_chi_tiet(name, cong_ty=cong_ty, chi_doc=True, cua_tep=cua_tep) if chi_doc else chi_tiet(name)
	hop_le = _tap_tep_doc(frappe.get_doc("Vagabond Ho So TT", name), cong_ty) if chi_doc else None
	hs = d["ho_so"]
	h = frappe.utils.escape_html

	# Xâu phông dùng chung, xem vagabond/phong_chu.py. Ba khối dưới đây từng
	# khai thẳng Arial, mà máy chủ không có Arial nên chữ có dấu bị mượn
	# phông khác và vỡ nét.
	from vagabond import mau_chuan as mc

	NGAT = '<div style="page-break-after:always"></div>'
	phan = [_to_app_html(name, du_lieu=d) if chi_doc else _to_app_html(name)]
	muc_luc, hong, pdf_rieng = ["Tờ đề nghị thanh toán %s" % hs["ma"]], [], []

	def _in_html(dt, dn, nhan):
		if chi_doc:
			return False
		try:
			noi = frappe.get_print(dt, dn)
			phan.append(NGAT + '<div style="font-family:' + mc.PHONG + '">' + noi + "</div>")
			muc_luc.append("%s %s" % (nhan, dn))
			return True
		except Exception:
			hong.append("%s %s" % (nhan, dn))
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: in %s %s" % (dt, dn))
			return False

	# BAN IN HOA DON CUA ERPNEXT: chi in khi ho so KHONG co ban the hien that.
	#
	# Anh Viet 23/08/2026, chi vao trang do: *"da co trang o tren noi dung nay
	# roi thi khong can trang nay nua, bo di"*. To de nghi o trang mot da liet
	# ke tung khoan chi, va ban the hien hoa don dinh kem moi la to co gia tri
	# phap ly - ban in lai cua ERPNext o giua chi noi lai lan ba.
	#
	# Vi sao van GIU khi chua co ban the hien: ho so nao chua kip tai ban the
	# hien ve ma bo luon ca trang nay thi chi tiet hoa don bien mat khoi bo ho
	# so, ke toan truong khong con gi de doi chieu. Bo mot to thua thi tiet
	# kiem giay; bo mat to duy nhat co so lieu thi hong ca bo.
	co_ban_the_hien = set()
	for x in d["dong"]:
		if not x.get("hoa_don"):
			continue
		for f in (x.get("scan") or []) + (x.get("tep_dong") or []):
			if str(f.get("ten") or "").lower().endswith(".pdf"):
				co_ban_the_hien.add(x["hoa_don"])
				break

	da_po, da_pnk = set(), set()
	for x in d["dong"]:
		if x["hoa_don"] and x["hoa_don"] not in co_ban_the_hien:
			_in_html("Purchase Invoice", x["hoa_don"], "Hoá đơn mua")
		if x.get("hoa_don_bo_sung") and not any(
			f.get("tu") == "Purchase Invoice " + x["hoa_don_bo_sung"]
			and str(f.get("ten") or "").lower().endswith(".pdf") for f in x.get("scan", [])):
			_in_html("Purchase Invoice", x["hoa_don_bo_sung"], "Hóa đơn bổ sung")
		for po in x["po"]:
			if po not in da_po:
				da_po.add(po)
				_in_html("Purchase Order", po, "Đơn mua hàng")
		for pnk in x["pnk"]:
			if pnk not in da_pnk:
				da_pnk.add(pnk)
				_in_html("Purchase Receipt", pnk, "Phiếu nhập kho")

	# v530: tờ nối mức hồ sơ cũng vào bộ hồ sơ, kèm bút toán bù trừ nếu có.
	# In bản của ERPNext cho mọi tờ: bản thể hiện gốc của các tờ này không đi
	# qua _gom_anh_ho_so (chỉ gom giấy tờ theo khoản), nên đây là trang duy
	# nhất mang số liệu tờ trong bộ hồ sơ.
	for dt, dn, nhan in trang_hd_sau(d):
		_in_html(dt, dn, nhan)

	# Mỗi cặp chứng từ có trang A4 ngang riêng; tờ APP giữ khổ dọc.
	# wkhtmltopdf không đổi hướng từng trang ổn định nên render hai phần
	# riêng rồi ghép PDF, không ép cả hồ sơ theo hướng của ảnh.
	anh, bo_qua = _gom_anh_ho_so(d, hop_le=hop_le) if chi_doc else _gom_anh_ho_so(d)
	if anh:
		muc_luc.append("Chứng từ đính kèm: %d ảnh, 2 ảnh trên A4 ngang" % len(anh))
	for f in bo_qua:
		if (f.get("duoi") or "") == "pdf":
			pdf_rieng.append({"file": f.get("file"), "ten": f.get("ten")})
		else:
			hong.append("%s (%s)" % (f.get("ten"), f.get("nhan")))

	# Trang muc luc dat o CUOI: doc xong bo ho so moi doi chieu lai cho tien.
	ml = (
		NGAT
		+ '<div style="font-family:' + mc.PHONG + ';font-size:12.5px">'
		+ '<div style="font-size:16px;font-weight:bold;margin-bottom:10px">MỤC LỤC BỘ HỒ SƠ %s</div>' % h(hs["ma"])
		+ "<ol>" + "".join("<li>%s</li>" % h(x) for x in muc_luc) + "</ol>"
	)
	if pdf_rieng or hong:
		ml += '<div style="margin-top:12px;color:#b3261e"><b>Chưa gộp được vào tệp này, xem trên Next:</b><ul>'
		ml += "".join("<li>%s</li>" % h(f["ten"] or f["file"]) for f in pdf_rieng)
		ml += "".join("<li>%s</li>" % h(x) for x in hong)
		ml += "</ul></div>"
	ml += "</div>"
	phan.append(ml)

	# Le giay lay tu MOT cho duy nhat, xem vagabond/mau_in/le_in.py. Truoc day
	# cho nay tu khai 12mm con ban ghi Print Format khai 15mm, hai luat cho
	# cung mot viec (anh Viet 23/08/2026 bao ban in bi tran le).
	from vagabond.mau_in.le_in import css_trang

	khung = (
		"<html><head><meta charset='utf-8'>"
		+ css_trang(phong=mc.PHONG)
		+ '</head><body><div class="vgb-in">'
		+ "".join(phan)
		+ "</div></body></html>"
	)

	from frappe.utils.pdf import get_pdf

	# Chép bộ phông tiếng Việt vào máy chủ trước khi in. Bộ hồ sơ này dựng
	# khung riêng (`le_in.css_trang`) nên không đi qua `mau_chuan.khung_trang`,
	# vì vậy phải gọi tay. Xem vagabond/phong_chu.py.
	try:
		from vagabond.phong_chu import bao_dam_phong

		bao_dam_phong()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: bao dam phong")

	noi_dung = get_pdf(khung, options={"page-size": "A4", "orientation": "Portrait"})

	if anh:
		from pypdf import PdfReader, PdfWriter
		css_anh = css_trang(phong=mc.PHONG).replace("A4 portrait", "A4 landscape")
		noi_anh = get_pdf(
			"<html><head>" + css_anh + '</head><body><div class="vgb-in">'
			+ luoi_anh(anh) + "</div></body></html>",
			options={"page-size": "A4", "orientation": "Landscape",
				"margin-top": "15mm", "margin-bottom": "15mm",
				"margin-left": "15mm", "margin-right": "15mm"})
		w = PdfWriter()
		for noi in (noi_dung, noi_anh):
			for tr in PdfReader(io.BytesIO(noi)).pages:
				w.add_page(tr)
		bo = io.BytesIO()
		w.write(bo)
		noi_dung = bo.getvalue()

	# Noi them cac tep PDF dinh kem, neu moi truong co thu vien ghep.
	if pdf_rieng:
		try:
			from pypdf import PdfReader, PdfWriter
		except Exception:
			try:
				from PyPDF2 import PdfReader, PdfWriter
			except Exception:
				PdfReader = PdfWriter = None
		if PdfReader:
			try:
				w = PdfWriter()
				for tr in PdfReader(io.BytesIO(noi_dung)).pages:
					w.add_page(tr)
				for f in list(pdf_rieng):
					if hop_le is not None and f["file"] not in hop_le:
						continue
					noi = frappe.get_doc("File", f["file"]).get_content()
					if isinstance(noi, str):
						noi = noi.encode("utf-8")
					for tr in PdfReader(io.BytesIO(noi)).pages:
						w.add_page(tr)
					muc_luc.append("Bản scan %s" % (f["ten"] or f["file"]))
					pdf_rieng.remove(f)
				bo = io.BytesIO()
				w.write(bo)
				noi_dung = bo.getvalue()
			except Exception:
				frappe.log_error(frappe.get_traceback(), "ho_so_tt: ghep PDF dinh kem %s" % name)

	con_thieu = [f["ten"] or f["file"] for f in pdf_rieng] + hong
	return {
		"ten_file": "ho-so-%s.pdf" % hs["ma"].replace(".", "-"),
		"b64": base64.b64encode(noi_dung).decode(),
		"so_tep": len(muc_luc),
		"hong": con_thieu,
		# De doi chieu sau khi deploy: thu vien nao dang dung de doi PDF sang
		# anh, va bao nhieu anh da vao luoi. Rong nghia la may thieu thu vien
		# va bo ho so dang quay ve duong noi PDF cu.
		"raster": _thu_vien_raster(),
		"so_anh": len(anh),
	}


@frappe.whitelist()
def xem_to_app(name):
	"""Tờ đề nghị thanh toán để xem trên màn hình, không cần tải cả bộ."""
	_kiem_cua_doc_cu()
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán")
	from vagabond import phieu_tra_truoc_app as ptt

	return {"html": _to_app_html(name, du_lieu=ptt.to_de_nghi(name) if ptt.la_phieu(name) else None)}


def _to_app_html(name, du_lieu=None):
	"""Tờ đề nghị thanh toán, dựng theo đúng khuôn bản in Đơn mua hàng.

	Anh Việt 14/08/2026: *"em làm theo cái mẫu PO của mình có logo, header,...
	thì đẹp hơn. Em thử cấu hình lại nhé vì file hiện tại hơi đơn giản"*, và
	khoanh đỏ yêu cầu **thêm một cột số hoá đơn NCC** tách khỏi cột số hoá
	đơn nội bộ.

	Dùng lại đúng dải logo, khối thông tin công ty và phông chữ của Print
	Format "Vagabond - Đơn đặt hàng" để hai tờ đứng cạnh nhau trông cùng một
	nhà. Phông DejaVu Sans đứng đầu danh sách là cố ý: wkhtmltopdf trên máy
	chủ chỉ có phông đó dựng đủ dấu tiếng Việt.
	"""
	from vagabond import mau_chuan as mc

	d = chi_tiet(name) if du_lieu is None else du_lieu
	hs, dong = d["ho_so"], d["dong"]
	h = frappe.utils.escape_html
	la_hu = hs["loai"] in (LOAI_HU, LOAI_HU_HD)

	# Lay tu khuon chuan, khong khai lai: khai lai la mo duong cho hai ban in
	# lech phong nhau ma khong ai de y.
	VIEN = mc.VIEN
	def _td(noi, canh="left", dam=False, khong_ngat=False):
		return (
			'<td style="border:%s;padding:5px 7px;font-size:10.5px;text-align:%s;%s%s">%s</td>'
			% (VIEN, canh, "font-weight:bold;" if dam else "",
			   "white-space:nowrap;" if khong_ngat else "", noi)
		)

	nhieu_nha = len({(x["ben_ban"] or x["ncc_hd"] or "").strip() for x in dong
	                 if (x["ben_ban"] or x["ncc_hd"] or "").strip()}) > 1
	hang = []
	for i, x in enumerate(dong, 1):
		phan_bo = ""
		if x.get("hoa_don"):
			phan_bo = "<div style='font-size:9px;line-height:1.4'>" + h(
				"Gốc: %s đ; đã giảm nợ trước khi lập: %s đ; chi đợt này: %s đ; còn nợ lúc in: %s đ." % (
					_tien(x.get("tong_hd")), _tien(max(0, flt(x.get("tong_hd")) - flt(x.get("con_no_luc_lap")))),
					_tien(x.get("so_tien")), _tien(x.get("con_no_hien_tai")))) + "</div>"
			for lan in x.get("lich_su_chi") or []:
				phan_bo += "<div style='font-size:9px'>" + h("%s - %s: %s đ%s" % (
					_ngay_vn(lan.posting_date), lan.name, _tien(lan.allocated_amount),
					(" - " + lan.vgb_ho_so_tt) if lan.vgb_ho_so_tt else "")) + "</div>"
		hang.append(
			"<tr>"
			+ _td(str(i), "center")
			+ _td(_ngay_vn(x["ngay_hd"]) or "-", "center", khong_ngat=True)
			+ _td(h(x.get("so_ct") or x["hoa_don"] or "-"), khong_ngat=True)
			+ _td(h(x["so_hd_ncc"] or "-"), "center", khong_ngat=True)
			# Ho so gom nhieu nha thi ten nha cung cap phai nam TRONG bang,
			# khong the chi ghi mot lan o dau to nhu truoc.
			+ _td(h((("%s - " % (x["ben_ban"] or x["ncc_hd"])) if (nhieu_nha and (x["ben_ban"] or x["ncc_hd"])) else "")
			        + (x["noi_dung"] or ("" if nhieu_nha else (x["ncc_hd"] or "")))) + phan_bo)
			+ _td(_tien(x["so_tien"]), "right", dam=True, khong_ngat=True)
			+ _td(h(x["ghi_chu"] or x["ben_ban"] or ""))
			+ "</tr>"
		)

	def _dong_tong(nhan, tien, dam=True):
		return (
			'<tr><td colspan="5" style="border:%s;padding:6px 7px;font-size:11px;'
			'text-align:right;%s">%s</td>'
			'<td style="border:%s;padding:6px 7px;font-size:11.5px;text-align:right;'
			'white-space:nowrap;%s">%s</td>'
			'<td style="border:%s"></td></tr>'
			% (VIEN, "font-weight:bold;" if dam else "", nhan,
			   VIEN, "font-weight:bold;" if dam else "", tien, VIEN)
		)

	cuoi_bang = _dong_tong(mc.sn("TỔNG CỘNG", "TOTAL", co_en="9px"), _tien(hs["tong_tien"]))
	if flt(hs.get("da_tam_ung")):
		cuoi_bang += _dong_tong(mc.sn("Trừ số tiền đã tạm ứng", "Less advance paid", co_en="9px"), _tien(hs["da_tam_ung"]), dam=False)
		cuoi_bang += _dong_tong(mc.sn("CÒN LẠI PHẢI CHUYỂN", "BALANCE TO TRANSFER", co_en="9px"), _tien(hs["con_lai"]))

	def _o_tt(nhan, gt):
		return (
			'<tr><td style="border:none;padding:1px 0;font-size:11px;color:#555;'
			'white-space:nowrap;width:34%%">%s</td>'
			'<td style="border:none;padding:1px 0;font-size:11px;font-weight:bold">%s</td></tr>'
			% (nhan, gt)
		)

	ben_nhan = (
		'<table style="width:100%;border:none;border-collapse:collapse">'
		+ _o_tt(mc.sn("Đề nghị thanh toán cho:", "Pay to", co_en="9px"),
		        h(hs["ten_nhan"] or hs["ten_ncc"] or hs["ncc"]))
		+ _o_tt(
			mc.sn("Người được hoàn ứng:" if la_hu else "Mã nhà cung cấp:",
			      "Settled to" if la_hu else "Supplier code", co_en="9px"),
			h(hs.get("ten_nguoi_ung") or hs["ncc"]),
		)
		+ (_o_tt(mc.sn("Gồm nhà cung cấp:", "Suppliers included", co_en="9px"),
		         "%d nhà, liệt kê trong bảng dưới" % hs.get("so_ncc", 0))
		   if nhieu_nha else "")
		+ _o_tt(mc.sn("Số tài khoản:", "Account no.", co_en="9px"),
		        h(hs["stk_nhan"] or "..............."))
		+ _o_tt(mc.sn("Ngân hàng:", "Bank", co_en="9px"),
		        h(hs["ngan_hang_nhan"] or "..............."))
		+ _o_tt(mc.sn("Nội dung chuyển khoản:", "Transfer remark", co_en="9px"),
		        h(hs["noi_dung_ck"] or "..............."))
		+ "</table>"
	)

	# KHONG ghep HTML tinh toan san vao chuoi dinh dang %.
	#
	# Ngay 22/08/2026 dung cai bay nay: `mc.dai_logo()` tra ve CSS co
	# `width:45%;`, ghep vao giua mot chuoi dinh dang thi Python doc `%;`
	# thanh mot lenh dinh dang va no "unsupported format character ';'".
	# Ca nut Xuat bo ho so chet, ke toan bam ra loi 500.
	#
	# Nen o day dinh dang TRUOC roi moi noi chuoi, va moi manh HTML dong deu
	# di qua %s chu khong ghep thang vao khuon.
	tieu_de_vi = "GIẤY ĐỀ NGHỊ HOÀN ỨNG" if la_hu else "GIẤY ĐỀ NGHỊ THANH TOÁN"
	tieu_de_en = "Advance Settlement Request" if la_hu else "Payment Request"

	dau_trang = (
		'<div style="text-align:center;margin:14px 0 2px">'
		'<div style="font-size:19px;font-weight:bold;letter-spacing:1px">%s</div>'
		'<div style="font-size:11.5px;font-style:italic;color:#666;margin-top:1px">%s</div>'
		'<div style="font-size:11px;color:#555;margin-top:4px">'
		"Số / No.: <b>%s</b> &nbsp;·&nbsp; Ngày / Date: <b>%s</b></div></div>"
		'<div style="font-size:11px;margin:12px 0 3px">Kính gửi: <b>Ban Giám đốc</b>'
		'<span style="font-style:italic;color:#777"> / To: Board of Directors</span></div>'
	) % (h(tieu_de_vi), h(tieu_de_en), h(hs["ma"]), _ngay_vn(hs["ngay"]))

	bang = (
		'<table style="width:100%%;border-collapse:collapse;margin-top:10px">'
		"<tr>%s%s%s%s%s%s%s</tr>%s%s</table>"
	) % (
		mc.o_th("STT", "No."),
		# Phiếu trả trước chưa có hoá đơn: hai cột này là đơn mua hàng.
		mc.o_th("Ngày chứng từ", "Document date") if hs.get("la_phieu_chi") else mc.o_th("Ngày hoá đơn", "Invoice date"),
		mc.o_th("Số chứng từ", "Document no.") if hs.get("la_phieu_chi") else mc.o_th("Số hoá đơn", "Invoice no."),
		mc.o_th("Số hoá đơn NCC", "Supplier invoice no."),
		mc.o_th("Nội dung", "Description"),
		mc.o_th("Số tiền", "Amount"),
		mc.o_th("Ghi chú", "Remarks"),
		"".join(hang), cuoi_bang,
	)

	# Khoi chu ky CHUAN CHUNG, dung tu vagabond/mau_chuan.py. Moi ho so
	# thanh toan tren APP deu lay tu do ra, sua mot lan la ca he doi theo
	# (anh Viet 22/08/2026).
	chu_ky = mc.khoi_chu_ky({
		"NGƯỜI ĐỀ NGHỊ": hs["nguoi_tao_ten"],
		"KẾ TOÁN TRƯỞNG": hs["fin_ten"],
		"GIÁM ĐỐC": hs["gd_ten"],
	})

	return (
		'<div style="font-family:' + mc.PHONG + ';color:#1c1a17;font-size:12px;'
		'line-height:1.45">'
		+ mc.dai_logo()
		+ dau_trang
		+ ben_nhan
		+ bang
		+ chu_ky
		+ "</div>"
	)



# -------------------------------------------------------------------- Excel


@frappe.whitelist()
def xuat_excel(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None, chip=None):
	_kiem_cua_doc_cu()
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xuất hồ sơ thanh toán")
	return _doc_xuat_excel(trang_thai=trang_thai, ncc=ncc, tu=tu, den=den, tu_khoa=tu_khoa, so_ngay=so_ngay, loai=loai, loai_cp_thue=loai_cp_thue, tk_chi=tk_chi, chip=chip)


def _doc_xuat_excel(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None, chip=None, cong_ty=None, chi_doc=False):
	"""Bộ hồ sơ ra Excel cho kế toán theo dõi: một dòng một hoá đơn.

	NHẬN ĐỦ MỌI Ô LỌC CỦA MÀN HÌNH. Tệp tải về phải đúng bằng cái đang bày
	trên màn: xuất ra một bộ rộng hơn cái người ta đang nhìn là lặng lẽ đưa
	nhầm số liệu, mà không ai đối chiếu lại.
	"""

	doc_ds = _doc_danh_sach if chi_doc else danh_sach
	kq = doc_ds(
		trang_thai=trang_thai, ncc=ncc, tu=tu, den=den,
		tu_khoa=tu_khoa, so_ngay=so_ngay, loai=loai, loai_cp_thue=loai_cp_thue,
		tk_chi=tk_chi, **({"cong_ty": cong_ty, "chi_doc": True} if chi_doc else {}),
	)
	rows = kq["rows"]
	if chip:
		from vagabond.chip_ho_so_tt import NHAN as NHAN_CHIP
		if any(k not in NHAN_CHIP for k in tri(chip)[1]):
			frappe.throw("Bộ lọc nghiệp vụ không còn hợp lệ. Tải lại danh sách rồi xuất Excel.")
		rows = [r for r in rows if qua(chip, lambda k: k in r.get("chip_nghiep_vu", []))]
		kq["tong_tien"] = sum(flt(r["tong_tien"]) for r in rows)
	chi_tiet_dong = {}
	if rows:
		for d in frappe.get_all(
			"Vagabond Ho So TT Dong",
			filters={"parent": ["in", [r["name"] for r in rows]]},
			fields=["parent", "hoa_don", "so_hd_ncc", "ngay_hd", "han_tra",
				"con_no", "so_tien", "noi_dung", "ben_ban", "loai_chi", "co_vat",
				"tk_no", "tk_co"],
			order_by="parent asc, idx asc",
			limit_page_length=0,
		):
			if chi_doc:
				d.tk_no = d.tk_co = ""
			chi_tiet_dong.setdefault(d.parent, []).append(d)

	bang = [
		["HỒ SƠ THANH TOÁN NHÀ CUNG CẤP"],
		["Từ %s đến %s%s" % (
			tu or ("%d ngày gần đây" % int(so_ngay or 90)), den or nowdate(),
			(" · %s" % chu_loc(trang_thai, NHAN)) if trang_thai else "",
		)],
		["Số hồ sơ", len(rows), "Tổng đề nghị trả", kq["tong_tien"]],
		[],
		["Mã hồ sơ", "Loại", "Loại chi phí thuế", "Ngày lập", "Nhà cung cấp", "Trạng thái", "Tổng hồ sơ",
		 "Trừ tạm ứng", "Còn lại chuyển",
		 "Hoá đơn", "Số HĐ NCC", "Ngày HĐ", "Nội dung", "Bên bán", "Loại chi", "Có VAT",
		 "TK Nợ", "TK Có",
		 "Hạn trả", "Còn nợ lúc lập", "Đề nghị trả",
		 "Người lập", "Kế toán duyệt", "Giám đốc duyệt", "Ngày thanh toán",
		 "Mã giao dịch", "Đã báo NCC"],
	]
	for r in rows:
		ds = chi_tiet_dong.get(r["name"]) or [None]
		for i, d in enumerate(ds):
			bang.append([
				r["ma"] if i == 0 else "",
				NHAN_LOAI.get(r.get("loai"), r.get("loai") or "") if i == 0 else "",
				NHAN_CP_THUE.get(r.get("loai_cp_thue"), "") if i == 0 else "",
				str(r["ngay"] or "") if i == 0 else "",
				(r["ten_ncc"] or r["nha_cung_cap"]) if i == 0 else "",
				NHAN.get(r["trang_thai"], r["trang_thai"]) if i == 0 else "",
				flt(r["tong_tien"]) if i == 0 else "",
				flt(r.get("da_tam_ung")) if i == 0 else "",
				flt(r.get("con_lai")) if i == 0 else "",
				(d.hoa_don or "") if d else "",
				(d.so_hd_ncc or "") if d else "",
				str(d.ngay_hd or "") if d else "",
				(d.noi_dung or "") if d else "",
				(d.ben_ban or "") if d else "",
				(d.loai_chi or "") if d else "",
				("Có" if cint(d.co_vat) else "") if d else "",
				(d.tk_no or "") if d else "",
				(d.tk_co or "") if d else "",
				str(d.han_tra or "") if d else "",
				flt(d.con_no) if d else "",
				flt(d.so_tien) if d else "",
				_ten_nguoi(r["nguoi_tao"]) if i == 0 else "",
				_ten_nguoi(r["fin_boi"]) if i == 0 else "",
				_ten_nguoi(r["gd_boi"]) if i == 0 else "",
				str(r["ngay_thanh_toan"] or "") if i == 0 else "",
				r["ma_giao_dich"] or "" if i == 0 else "",
				("Rồi" if cint(r["email_da_gui"]) else "Chưa") if i == 0 else "",
			])
	bang.append([])
	bang.append(["TỔNG", "", "", "", kq["tong_tien"]])

	from frappe.utils.xlsxutils import make_xlsx

	tep = make_xlsx(bang, "Ho so thanh toan")
	noi_dung = tep.getvalue() if isinstance(tep, io.BytesIO) else tep
	return {
		"ten_file": "ho-so-thanh-toan-%s.xlsx" % nowdate(),
		"b64": base64.b64encode(noi_dung).decode(),
	}


# ------------------------------------------- Tim giao dich de khop tay


@frappe.whitelist()
def tim_giao_dich(tu_khoa="", so_ngay=120, so_tien=None, chi_chua_gom=0, tai_khoan=None):
	"""Tra cuu giao dich ngan hang de kế toán tự khớp tay vào hồ sơ.

	Anh Việt 14/08/2026, về hai hồ sơ mang mã SePay cũ không dò được:
	*"tạo chức năng tìm kiếm giao dịch để khớp thủ công được không em? Sao em
	không đề xuất phương án nữa vậy?"*

	Vì sao cần: mã giao dịch trên hồ sơ được gõ tay hoặc lấy từ đợt đồng bộ
	SePay cũ, nên có tờ mang mã mà bảng Bank Transaction hiện tại không có.
	Trước đây gặp vậy thì chịu, không có đường nào nối lại. Màn này bày mọi
	giao dịch ra cho kế toán tự tìm theo số tiền, theo ngày, theo nội dung,
	rồi gán thẳng.

	Chỉ ĐỌC và GÁN MÃ. Không sinh bút toán, không đụng vào sổ - việc ghi sổ
	vẫn đi đường cũ qua danh_dau_da_tra.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "tra cứu giao dịch ngân hàng")
	dk = {
		"date": [">=", add_days(nowdate(), -int(so_ngay or 120))],
		"docstatus": ["<", 2],
	}
	if tai_khoan:
		dk["bank_account"] = tai_khoan
	rows = frappe.get_all(
		"Bank Transaction",
		filters=dk,
		fields=[
			"name", "date", "description", "deposit", "withdrawal",
			"bank_account", "reference_number", "status",
		],
		order_by="date desc, creation desc",
		limit_page_length=0,
	)
	da_gom = _gd_da_gom()
	k = (tu_khoa or "").strip().lower()
	muc = flt(so_tien) if so_tien else 0.0
	ra = []
	for r in rows:
		ma = (r.get("reference_number") or r.get("name") or "").strip()
		tien = flt(r.get("withdrawal")) or flt(r.get("deposit"))
		if muc and abs(tien - muc) > 1:
			continue
		if k and k not in (r.get("description") or "").lower() and k not in ma.lower():
			continue
		daco = ma in da_gom or (r.get("name") or "") in da_gom
		if cint(chi_chua_gom) and daco:
			continue
		ra.append({
			"ma": ma or r["name"],
			"ten_ban_ghi": r["name"],
			"ngay": str(r["date"] or ""),
			"noi_dung": (r.get("description") or "")[:300],
			"chi": flt(r.get("withdrawal")),
			"thu": flt(r.get("deposit")),
			"tien": tien,
			"tai_khoan": r.get("bank_account") or "",
			"da_gom": 1 if daco else 0,
		})
	return {
		"rows": ra[:300],
		"tong": len(ra),
		"con_nua": max(0, len(ra) - 300),
		"tai_khoan_quy": _bank_account_quy(),
		"sua_duoc": 1 if (VAI_FIN & _vai()) else 0,
	}


@frappe.whitelist()
def gan_giao_dich(name, ma_giao_dich, dong=None):
	"""Gán tay một mã giao dịch ngân hàng vào hồ sơ hoặc vào một dòng.

	dong: idx của dòng cần gán. Bỏ trống thì gán vào ô mã giao dịch của cả
	hồ sơ (dùng cho hồ sơ đã thanh toán mà mã cũ không dò ra).
	"""
	if not dong:
		from vagabond.doi_chieu_app import gan
		return gan(name, ma_giao_dich)
	_kiem(VAI_FIN, "gán mã giao dịch")
	ma_gd = (ma_giao_dich or "").strip()
	if not ma_gd:
		frappe.throw("Chưa chọn giao dịch nào.")
	doc = frappe.get_doc("Vagabond Ho So TT", name)

	# Một giao dịch chỉ được nằm ở một chỗ. Chặn ở đây chứ không chỉ ở
	# validate của dòng, vì đường này gán thẳng vào hồ sơ cha.
	trung = frappe.db.sql(
		"""select p.name from `tabVagabond Ho So TT Dong` d
		inner join `tabVagabond Ho So TT` p on p.name = d.parent
		where d.ma_giao_dich = %s and p.name != %s""",
		(ma_gd, name),
	)
	if trung:
		frappe.throw("Giao dịch %s đã nằm trong hồ sơ %s." % (ma_gd, trung[0][0]))
	trung2 = frappe.db.get_value(
		"Vagabond Ho So TT", {"ma_giao_dich": ma_gd, "name": ["!=", name]}, "name"
	)
	if trung2:
		frappe.throw("Giao dịch %s đã gán cho hồ sơ %s." % (ma_gd, trung2))

	if dong:
		idx = cint(dong)
		hang = [d for d in doc.dong if d.idx == idx]
		if not hang:
			frappe.throw("Không thấy dòng số %s trong hồ sơ." % dong)
		hang[0].ma_giao_dich = ma_gd
		cho = "dòng %s" % idx
	else:
		doc.ma_giao_dich = ma_gd
		cho = "hồ sơ"
	doc.flags.ignore_validate_update_after_submit = True
	doc.save(ignore_permissions=True)
	doc.add_comment(
		"Comment",
		"Khớp tay giao dịch %s vào %s, người làm %s"
		% (ma_gd, cho, frappe.session.user),
	)
	return {"ok": 1, "loi_nhan": "Đã gán giao dịch %s vào %s %s." % (ma_gd, cho, name)}


# ============================================================================
# CHỨNG TỪ TỪNG DÒNG: loại chứng từ, tệp đính kèm, nối phiếu nội bộ
# ============================================================================
#
# Anh Việt 22/08/2026: *"Luồng 'Hoàn ứng không hóa đơn' hiện tại đang có rủi
# ro gian lận cao. Kế toán trưởng yêu cầu siết chặt hồ sơ, bắt buộc phải có
# chứng từ đính kèm"*.
#
# Lỗ hổng cụ thể: hồ sơ hoàn ứng không hoá đơn chỉ gồm mấy dòng gõ tay và
# một mã giao dịch ngân hàng. Mã giao dịch chứng minh TIỀN ĐÃ ĐI, không
# chứng minh tiền đi để MUA CÁI GÌ. Ai gõ được số cũng gõ được một dòng.
#
# Ba thứ bịt lỗ đó, và cả ba đều gắn vào TỪNG DÒNG chứ không phải cả hồ sơ:
#
#   1. Loại chứng từ  - khai rõ đang lấy gì làm bằng chứng cho khoản này.
#   2. Tệp chứng từ   - ảnh chụp bill, phiếu thu, biên bản.
#   3. Phiếu nội bộ   - khoản đã có phiếu quản lý duyệt thì nối thẳng vào,
#                       kéo cả số tiền lẫn tệp sang, khỏi khai lại.
#
# Vì sao gắn theo DÒNG chứ không theo hồ sơ: một hồ sơ hoàn ứng gom hàng
# chục khoản của nhiều người bán khác nhau. Đính một xấp ảnh vào hồ sơ thì
# kế toán vẫn phải ngồi đoán ảnh nào của khoản nào. Gắn theo dòng thì bản in
# ghi được "ảnh này thuộc khoản số 3", đối chiếu bằng mắt là xong.

DM_CHUNG_TU = "Vagabond Loai Chung Tu"
DNC = "Vagabond De Nghi Chi"

# Trạng thái phiếu nội bộ được phép nối vào hồ sơ hoàn ứng. Chỉ nhận phiếu
# đã qua cửa duyệt: nối phiếu còn nháp là mở lại đúng cái lỗ hổng vừa bịt.
TT_PHIEU_NOI_BO = ("Hoan tat", "Da chi")


@frappe.whitelist()
def ds_loai_chung_tu():
	"""Danh mục loại chứng từ cho ô chọn trên màn hình.

	Dùng chung đúng một danh mục với phiếu thanh toán nội bộ
	(`Vagabond Loai Chung Tu`), không dựng danh sách riêng. Hai màn khai hai
	bộ tên khác nhau thì đến lúc đối chiếu không ai ghép được.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đọc danh mục chứng từ")
	try:
		from vagabond.de_nghi_chi import dung_danh_muc_chung_tu

		dung_danh_muc_chung_tu()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: dung danh muc chung tu")
	ds = frappe.get_all(
		DM_CHUNG_TU,
		filters={"dang_dung": 1},
		fields=["name", "ten", "la_hoa_don_vat", "bat_buoc_tep", "mo_ta", "thu_tu"],
		order_by="thu_tu asc, name asc",
		limit_page_length=0,
	)
	return {
		"ds": [
			{
				"ma": r["name"],
				"ten": r.get("ten") or r["name"],
				"vat": cint(r.get("la_hoa_don_vat")),
				"bat_buoc_tep": cint(r.get("bat_buoc_tep")),
				"mo_ta": r.get("mo_ta") or "",
			}
			for r in ds
		]
	}


def _tep_cua_dong(chuoi):
	"""Tách chuỗi mã tệp của một dòng thành danh sách. Chuỗi rỗng ra []."""
	return [x.strip() for x in str(chuoi or "").replace(",", "\n").split("\n") if x.strip()]


def _ho_tep(ma_tep, hop_le=None, name=None, cua="apptt"):
	"""Thông tin hiển thị của một loạt mã tệp, giữ nguyên thứ tự đã lưu."""
	ma_tep = [m for m in (ma_tep or []) if m and (hop_le is None or m in hop_le)]
	if not ma_tep:
		return []
	try:
		co = {
			r["name"]: r
			for r in frappe.get_all(
				"File",
				filters={"name": ["in", ma_tep]},
				fields=["name", "file_name", "file_url", "is_private", "file_size"] + ths.cot(),
				limit_page_length=0,
			)
		}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc tep cua dong")
		return []
	ra = []
	for m in ma_tep:
		r = co.get(m)
		if not r:
			continue
		ten = ths.ten_hien(r) or m
		duoi = ten.rsplit(".", 1)[-1].lower() if "." in ten else ""
		ra.append({
			"file": m,
			"ten": ten,
			"url": _url_tep_doc(name, m, cua) if hop_le is not None else (r.get("file_url") or ""),
			"rieng": cint(r.get("is_private")),
			"co": cint(r.get("file_size")),
			"la_anh": 1 if duoi in ("jpg", "jpeg", "png", "gif", "bmp", "webp") else 0,
			"duoi": duoi,
		})
	return ra


@frappe.whitelist()
def ds_phieu_noi_bo(tu_khoa="", so_ngay=180, gioi_han=60, so_tien=0, noi_dung="", ma_giao_dich=""):
	"""Phiếu thanh toán nội bộ đã duyệt, chưa nối vào hồ sơ nào.

	Anh Việt 22/08/2026: *"mở ra một Modal danh sách các 'Phiếu thanh toán
	nội bộ' (của các quản lý) có trạng thái Đã duyệt/Đã chi"*.

	Hai bộ lọc quan trọng:

	  - CHỈ trạng thái đã qua duyệt. Phiếu còn nháp mà nối được thì người
	    lập hồ sơ tự viết phiếu rồi tự nối, cửa duyệt thành vô nghĩa.
	  - CHỈ phiếu chưa nối hồ sơ nào (`ho_so_tt` còn trống). Một phiếu nội
	    bộ nối vào hai hồ sơ là công ty trả tiền hai lần cho một khoản. Đây
	    là rủi ro nặng nhất của cả tính năng này nên chặn ngay ở khâu liệt kê,
	    và chặn lần nữa lúc nối.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đọc phiếu thanh toán nội bộ")
	loc = {
		"trang_thai": ["in", list(TT_PHIEU_NOI_BO)],
		"ho_so_tt": ["in", ["", None]],
	}
	if cint(so_ngay) > 0:
		loc["creation"] = [">=", add_days(nowdate(), -cint(so_ngay))]
	q = (tu_khoa or "").strip()
	from vagabond import tim_kiem

	try:
		ds = frappe.get_all(
			DNC,
			# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
			filters=tim_kiem.them_loc(loc, DNC, q, ["name", "ten_khoan_chi", "nguoi_tao", "dien_giai"]),
			fields=[
				"name", "ten_khoan_chi", "so_tien", "tong_tien", "trang_thai",
				"nguoi_tao", "ngay_can_tt", "dien_giai", "loai_nghiep_vu",
				"phan_loai", "creation", "hinh_thuc", "nha_cung_cap", "ma_gd",
			],
			order_by="creation desc",
			limit_page_length=0,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc ds phieu noi bo")
		return {"ds": [], "loi": "Chưa đọc được danh sách phiếu nội bộ."}
	from vagabond.hoan_ung_noi_bo import giao_dich, xep_goi_y
	g = giao_dich(ma_giao_dich)
	# Gợi ý trước giới hạn: phiếu đúng ở ngoài 60 phiếu mới vẫn phải hiện.
	ds = xep_goi_y(ds, g.withdrawal if g else so_tien,
		g.description if g else noi_dung, g.name if g else "")
	tong = len(ds)
	ds = ds[:max(1, min(cint(gioi_han) or 60, 200))]
	ra = []
	for r in ds:
		tien = flt(r.get("tong_tien")) or flt(r.get("so_tien"))
		ra.append({
			"ma": r["name"],
			"goi_y": r.get("goi_y") or "",
			"ten": r.get("ten_khoan_chi") or r["name"],
			"so_tien": tien,
			"trang_thai": r.get("trang_thai") or "",
			"nguoi_tao": r.get("nguoi_tao") or "",
			"nguoi_ten": _ten_nguoi(r.get("nguoi_tao")),
			"ngay": str(r.get("ngay_can_tt") or "")[:10] or str(r.get("creation") or "")[:10],
			"dien_giai": r.get("dien_giai") or "",
			"loai": r.get("loai_nghiep_vu") or "",
			"phan_loai": r.get("phan_loai") or "",
			"so_tep": len(_dinh_kem([(DNC, r["name"])])),
		})
	return {"ds": ra, "tong": tong}


@frappe.whitelist()
def xem_phieu_noi_bo(phieu=None):
	"""Đọc trọn một phiếu nội bộ để đắp vào dòng hoàn ứng.

	Trả về đúng ba thứ màn hình cần: số tiền, nội dung, và danh sách tệp
	đính kèm. Máy KHÔNG tự ghi vào hồ sơ ở đây - người lập xem rồi mới bấm
	nhận, vì đắp nhầm phiếu thì phải gỡ tay.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đọc phiếu thanh toán nội bộ")
	phieu = (phieu or "").strip()
	if not phieu or not frappe.db.exists(DNC, phieu):
		frappe.throw("Không tìm thấy phiếu thanh toán nội bộ %s." % (phieu or "(trống)"))
	d = frappe.get_doc(DNC, phieu)
	if d.trang_thai not in TT_PHIEU_NOI_BO:
		frappe.throw(
			"Phiếu %s đang ở trạng thái \"%s\" nên chưa nối được. Chỉ nối phiếu "
			"đã duyệt xong hoặc đã chi." % (phieu, d.trang_thai)
		)
	if (d.get("ho_so_tt") or "").strip():
		frappe.throw(
			"Phiếu %s đã nối vào hồ sơ %s rồi. Một phiếu chỉ được nối một lần, "
			"không thì công ty trả tiền hai lần cho cùng một khoản."
			% (phieu, d.ho_so_tt)
		)
	tep = _dinh_kem([(DNC, phieu)])
	# Phieu nhieu dong thi gop noi dung lai cho gon, van giu tung so tien de
	# nguoi lap doi chieu duoc voi tong.
	cac_dong = []
	for r in (d.get("cac_khoan") or []):
		cac_dong.append({
			"noi_dung": r.get("noi_dung") or "",
			"so_tien": flt(r.get("so_tien")),
			"loai_chung_tu": r.get("loai_chung_tu") or "",
			"so_hoa_don": r.get("so_hoa_don") or "",
			"ten_ban": r.get("ten_ban") or "",
		})
	tong = flt(d.get("tong_tien")) or flt(d.get("so_tien"))
	noi_dung = (d.get("ten_khoan_chi") or "").strip()
	if not noi_dung and cac_dong:
		noi_dung = ", ".join(x["noi_dung"] for x in cac_dong if x["noi_dung"])[:180]
	return {
		"ma": phieu,
		"ten": d.get("ten_khoan_chi") or phieu,
		"noi_dung": noi_dung or phieu,
		"so_tien": tong,
		"trang_thai": d.trang_thai,
		"nguoi_tao": d.get("nguoi_tao") or "",
		"nguoi_ten": _ten_nguoi(d.get("nguoi_tao")),
		"ngay": str(d.get("ngay_can_tt") or "")[:10] or str(d.get("creation") or "")[:10],
		"dien_giai": d.get("dien_giai") or "",
		"ben_ban": d.get("nha_cung_cap") or "",
		"so_hoa_don": d.get("so_hoa_don") or "",
		"co_vat": 1 if (d.get("chung_tu_thue") or "").startswith("Có") else 0,
		"loai_chung_tu": (cac_dong[0]["loai_chung_tu"] if cac_dong else ""),
		"cac_dong": cac_dong,
		"tep": [{"ma": t["file"], "ten": t["ten"], "url": t["url"]} for t in tep],
	}


def _tep_hop_le(tep):
	"""Lọc danh sách tệp người dùng gửi lên, chỉ giữ mã còn thật trên máy chủ.

	Nhận cả ba dạng màn hình có thể gửi: chuỗi nhiều dòng, danh sách mã,
	danh sách {ma: ...}. Nhận rộng ở cửa vào để màn hình khỏi phải nhớ đúng
	một dạng, nhưng ra khỏi hàm này thì chỉ còn một dạng duy nhất.
	"""
	if isinstance(tep, str):
		try:
			tep = frappe.parse_json(tep)
		except Exception:
			tep = _tep_cua_dong(tep)
	if isinstance(tep, dict):
		tep = [tep]
	ra = []
	for t in (tep or []):
		ma = (t.get("ma") or t.get("file") or t.get("name")) if isinstance(t, dict) else t
		ma = str(ma or "").strip()
		if not ma or ma in ra:
			continue
		try:
			if frappe.db.exists("File", ma):
				ra.append(ma)
		except Exception:
			continue
	return ra


def _gan_tep_ve_ho_so(ten_ho_so, sach):
	"""Trỏ mọi tệp của mọi dòng về hồ sơ, và để chế độ riêng tư.

	Riêng tư là bắt buộc, không phải tuỳ chọn: hồ sơ thanh toán là giấy tờ
	tiền bạc, để công khai thì ai có đường dẫn cũng mở được.
	"""
	for d in (sach or []):
		for ma in _tep_cua_dong(d.get("tep")):
			try:
				frappe.db.set_value("File", ma, {
					"attached_to_doctype": "Vagabond Ho So TT",
					"attached_to_name": ten_ho_so,
					"is_private": 1,
				}, update_modified=False)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "ho_so_tt: gan tep dong ve ho so")


def _soi_phieu_noi_bo(sach, theo_tien=True):
	"""Soi các dòng có nối phiếu nội bộ TRƯỚC khi ghi. Ba việc, ba lý do.

	Trước 04/09/2026 máy chủ nhận thẳng `de_nghi_chi` và `so_tien` từ màn
	hình mà không đọc lại phiếu lần nào. Ba đường hỏng đi kèm:

	1. **Một phiếu nối vào hai dòng của cùng một hồ sơ.** Bảng chọn không
	   đánh dấu phiếu đã dùng ở dòng khác, nên chọn nhầm là chuyện thường.
	   Máy đè số tiền phiếu lên cả hai dòng, tổng hồ sơ dôi đúng một lần số
	   tiền phiếu. Người duyệt không nhìn ra vì màn hồ sơ không hiện mã phiếu.
	2. **Số tiền dòng khác số tiền phiếu.** Ô số tiền vẫn sửa tay tự do sau
	   khi nối, gõ thừa một số 0 trên điện thoại là hồ sơ đội lên mười lần mà
	   chứng từ đính kèm vẫn là bộ ảnh của phiếu số nhỏ. Gọi thẳng API thì
	   còn không có hàng rào nào cả.
	3. **Phiếu chưa qua duyệt.** `ds_phieu_noi_bo` và `xem_phieu_noi_bo` có
	   lọc trạng thái, nhưng cả hai đều là cửa XEM. Gọi thẳng API với mã một
	   phiếu còn nháp là lọt, đúng cái mà docstring của `ds_phieu_noi_bo` đã
	   cảnh báo: người lập tự viết phiếu rồi tự nối, cửa duyệt thành vô nghĩa.
	"""
	da_thay = {}
	for d in (sach or []):
		ma = (d.get("de_nghi_chi") or "").strip()
		if not ma:
			continue
		if ma in da_thay:
			frappe.throw(
				"Phiếu %s đang nối vào hai khoản trong cùng hồ sơ này. "
				"Mỗi phiếu chỉ được nối một lần, gỡ bớt một khoản đi." % ma
			)
		da_thay[ma] = 1
		r = frappe.db.get_value(
			DNC, ma, ["trang_thai", "tong_tien", "so_tien"], as_dict=True
		)
		if not r:
			frappe.throw("Không thấy phiếu thanh toán nội bộ %s." % ma)
		if r.get("trang_thai") not in TT_PHIEU_NOI_BO:
			frappe.throw(
				"Phiếu %s đang ở bước %s, chưa duyệt xong thì chưa nối vào hồ sơ được."
				% (ma, r.get("trang_thai") or "không rõ")
			)
		tien_phieu = flt(r.get("tong_tien")) or flt(r.get("so_tien"))
		if theo_tien and tien_phieu > 0 and abs(flt(d.get("so_tien")) - tien_phieu) > 1:
			frappe.throw(
				"Khoản nối phiếu %s ghi %s đ nhưng phiếu ghi %s đ. "
				"Số tiền phải bằng đúng số của phiếu."
				% (ma, _tien(d.get("so_tien")), _tien(tien_phieu))
			)


def _dap_tep_phieu_noi_bo(doc):
	"""Kéo tệp chứng từ của phiếu nội bộ sang dòng đã nối nó.

	Người lập nối phiếu vào một dòng hoá đơn là để nói "khoản này nhân viên
	đã ứng tiền mua, đây là phiếu". Bộ ảnh hoá đơn bán lẻ, phiếu thu, sao kê
	nằm bên phiếu; không kéo sang thì người duyệt phải mở hai màn để đối
	chiếu một khoản, và bản in bộ hồ sơ thiếu đúng phần chứng minh đó.

	GIỮ tệp sẵn có của dòng, chỉ THÊM tệp của phiếu vào sau, không đè.
	"""
	co_doi = 0
	for d in (doc.dong or []):
		ma = (getattr(d, "de_nghi_chi", "") or "").strip()
		if not ma:
			continue
		try:
			them = [t["file"] for t in _dinh_kem([(DNC, ma)]) if t.get("file")]
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: dap tep phieu noi bo")
			continue
		cu = _tep_cua_dong(d.tep)
		moi = cu + [m for m in them if m not in cu]
		if moi != cu:
			d.tep = "\n".join(moi)
			co_doi = 1
	if co_doi:
		doc.flags.ignore_permissions = True
		doc.save(ignore_permissions=True)
		_gan_tep_ve_ho_so(doc.name, [{"tep": d.tep} for d in (doc.dong or [])])


def _khoa_phieu_noi_bo(ten_ho_so, sach):
	"""Đóng dấu hồ sơ lên phiếu nội bộ đã nối, để không ai nối lại lần hai.

	Đây là chốt chặn THỨ HAI. Chốt thứ nhất nằm ở `ds_phieu_noi_bo` và
	`xem_phieu_noi_bo`, nhưng hai người lập hai hồ sơ cùng lúc thì cả hai đều
	thấy phiếu còn trống. Chốt ở đây chạy lúc ghi, nên người sau ghi đè lên
	người trước là lộ ra ngay ở nhật ký.
	"""
	for d in (sach or []):
		ma = (d.get("de_nghi_chi") or "").strip()
		if not ma:
			continue
		cu = frappe.db.get_value(DNC, ma, "ho_so_tt")
		if cu and cu != ten_ho_so:
			# DUNG HAN, khong di tiep.
			#
			# Truoc 04/09/2026 cho nay chi ghi Error Log roi `continue`. Ma
			# ham nay chay SAU doc.insert va TRUOC frappe.db.commit, nen ho
			# so cua nguoi sau van ra doi day du, van mang dong so tien do,
			# van di qua hai cap duyet ngon lanh. Hai to nhin rieng deu hop
			# le, khong ai doi chieu, va cong ty chi hai lan cho mot khoan.
			# Nhat ky thi khong ai doc.
			#
			# Nem loi o day thi Frappe cuon nguoc ca ban ghi ho so vua chen.
			frappe.throw(
				"Phiếu %s đã nằm trong hồ sơ %s rồi, không nối lần nữa được. "
				"Có người vừa lập hồ sơ với phiếu này trước bạn một nhịp. "
				"Mở lại bảng chọn phiếu để lấy danh sách mới." % (ma, cu)
			)
		# Dong dau KHONG boc try/except: dong dau hong ma van cho ho so ra
		# doi thi phieu van hien trong bang chon va noi duoc vao ho so thu
		# hai, tuc lai chi hai lan. Tha hong han con hon hong nua voi.
		frappe.db.set_value(DNC, ma, "ho_so_tt", ten_ho_so, update_modified=False)


@frappe.whitelist()
def dinh_tep_dong(name=None, dong=None, tep=None):
	"""Đính thêm tệp cho MỘT dòng của hồ sơ đã lập.

	Dùng khi kế toán mở hồ sơ ra và thấy khoản nào còn thiếu giấy tờ. Lúc
	đang lập thì màn hình giữ tệp trong bộ nhớ rồi gửi một lượt qua
	`tao_hoan_ung`, không đi đường này.

	`dong` đếm từ 1 cho khớp cột STT người dùng nhìn thấy trên màn và trên
	bản in. Đếm từ 0 ở đây là mời gọi lệch một dòng.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đính tệp vào khoản chi")
	if not frappe.db.exists("Vagabond Ho So TT", name):
		frappe.throw("Không tìm thấy hồ sơ %s." % name)
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	if doc.trang_thai in (TT_HUY, TT_TU_CHOI):
		frappe.throw(
			"Hồ sơ %s đã %s nên không đính thêm giấy tờ được."
			% (name, NHAN.get(doc.trang_thai, doc.trang_thai).lower())
		)
	i = cint(dong)
	if i < 1 or i > len(doc.dong):
		frappe.throw("Hồ sơ %s không có khoản số %s." % (name, dong))
	ma_moi = _tep_hop_le(tep)
	if not ma_moi:
		frappe.throw("Tệp gửi lên không còn trên máy chủ. Vui lòng chọn tệp rồi đính lại.")
	d = doc.dong[i - 1]
	da_co = _tep_cua_dong(d.tep)
	d.tep = "\n".join(da_co + [m for m in ma_moi if m not in da_co])
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	_gan_tep_ve_ho_so(name, [{"tep": d.tep}])
	try:
		doc.add_comment("Comment", "Đính %d tệp chứng từ cho khoản số %d." % (len(ma_moi), i))
	except Exception:
		pass
	frappe.db.commit()
	return {"ok": 1, "dong": i, "tep": _ho_tep(_tep_cua_dong(d.tep))}


@frappe.whitelist()
def go_tep_dong(name=None, dong=None, tep=None):
	"""Gỡ một tệp khỏi một dòng. KHÔNG xoá tệp, chỉ bỏ khỏi dòng đó."""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "gỡ tệp khỏi khoản chi")
	if not frappe.db.exists("Vagabond Ho So TT", name):
		frappe.throw("Không tìm thấy hồ sơ %s." % name)
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	# CUA DAN CHUNG TU KHONG DUOC MO SAU KHI DA DUYET.
	#
	# `dinh_tep_dong` co chan, rieng ham nay truoc 04/09/2026 khong kiem
	# trang thai mot dong nao. Nghia la go duoc anh chung tu khoi mot ho so
	# da duyet xong hoac da chi tien, tuc xoa dau vet giai trinh cua mot lan
	# tien that di ra, ma cung khong ghi vet lai.
	if doc.trang_thai in (TT_DA_DUYET, TT_DA_TRA):
		frappe.throw(
			"Hồ sơ đang ở %s, không gỡ chứng từ ra được nữa. "
			"Bộ hồ sơ là giải trình của một lần chuyển tiền, gỡ một tờ ra là "
			"làm thủng bộ đó." % NHAN.get(doc.trang_thai, doc.trang_thai)
		)
	i = cint(dong)
	if i < 1 or i > len(doc.dong):
		frappe.throw("Hồ sơ %s không có khoản số %s." % (name, dong))
	d = doc.dong[i - 1]
	con = [m for m in _tep_cua_dong(d.tep) if m != str(tep or "").strip()]
	d.tep = "\n".join(con)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_ghi_vet(name, "Gỡ chứng từ khỏi khoản %s bởi %s" % (i, frappe.session.user))
	return {"ok": 1, "dong": i, "tep": _ho_tep(con)}


# ------------------------------------------------------- Hai ảnh trên A4 ngang


# Anh Việt 10/09/2026: hai chứng từ trên A4 ngang để đọc được khi in.
# Vùng in cao 180mm, trừ đệm 6mm, nhãn 14mm và cách nhãn 2mm:
# ảnh cao 130mm, còn 28mm dự phòng cho WebKit và đường viền.
ANH_MOI_TRANG = 2
CAO_O_1_HANG = "130mm"
CAO_NHAN = "14mm"
DUOI_ANH = ("jpg", "jpeg", "png", "gif", "bmp", "webp")


def _noi_tep(ma_tep):
	"""Đọc nội dung thô một tệp File thành bytes. Rỗng nếu đọc không được."""
	try:
		noi = frappe.get_doc("File", ma_tep).get_content()
		if isinstance(noi, str):
			noi = noi.encode("utf-8")
		return noi or b""
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc tep %s" % ma_tep)
		return b""


def _anh_b64(ma_tep):
	"""Đọc một tệp ảnh thành chuỗi base64 nhúng thẳng vào HTML.

	Nhúng thẳng thay vì để đường dẫn: tệp để riêng tư, mà wkhtmltopdf gọi
	lại máy chủ thì KHÔNG mang theo phiên đăng nhập nên tải về ảnh rỗng.
	Đã mất một buổi vì đúng chỗ này.
	"""
	try:
		noi = frappe.get_doc("File", ma_tep).get_content()
		if isinstance(noi, str):
			noi = noi.encode("utf-8")
		return base64.b64encode(noi).decode()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc anh %s" % ma_tep)
		return ""


# ---------------------------------------------------------------- PDF -> anh
#
# Anh Viet 23/08/2026: *"he thong dang khong in duoc 'Ban the hien hoa don'
# vi no la dinh dang PDF"*.
#
# Vi sao phai rasterize o MAY CHU
# --------------------------------
# wkhtmltopdf dung mot tep PDF vao giua mot tep PDF khac thi khong lam duoc:
# no chi biet dung HTML. Ban truoc vi vay phai NOI cac PDF dinh kem vao cuoi
# bo ho so bang pypdf, moi to mot trang nguyen kho A4 - mot to hoa don chiem
# tron mot mat giay du noi dung chi bang mot phan tu.
#
# Doi tung trang PDF thanh anh roi tha vao luoi 2x2 thi bon to an mot mat
# giay, va quan trong hon la ban the hien hoa don CUOI CUNG cung vao duoc bo
# ho so thay vi bi bo lai.
#
# Vi sao thu nhieu thu vien
# -------------------------
# PyMuPDF la banh xe thuan, khong can goi he dieu hanh, nen chay duoc tren
# may Frappe Cloud. pdf2image thi phai co binary poppler cua he dieu hanh,
# thuong VANG MAT tren anh Docker cua Frappe Cloud - de o day lam duong lui
# chu khong dat lam duong chinh. Khong co thu vien nao thi tra ve rong va
# ben goi tu quay ve loi cu la noi ca tep PDF vao cuoi, khong mat to nao.

# Do phan giai khi rasterize. 150 dpi du sac de doc so tien tren hoa don ma
# tep khong phinh to; 72 dpi thi con dau va chu ky nhoe thanh vet muc.
DPI_RASTER = 150

# Tran so trang doi tu MOT tep PDF. Mot ban ke ngan hang vai chuc trang lot
# vao day se lam bo ho so phinh ra va may chu ngoi ve anh ca phut.
TRANG_TOI_DA_MOI_PDF = 12


def _nap_pymupdf():
	"""Nạp PyMuPDF, thử tên mới trước tên cũ. None nếu máy không có.

	Bản mới của thư viện đổi tên mô đun thành `pymupdf` và đã in cảnh báo
	"the fitz API is deprecated" cho tên cũ. Thử tên mới trước thì hôm thư
	viện bỏ hẳn tên cũ, bản in vẫn chạy chứ không im lặng rơi về đường lui.
	"""
	try:
		import pymupdf

		return pymupdf
	except Exception:
		pass
	try:
		import fitz

		return fitz
	except Exception:
		return None


def _thu_vien_raster():
	"""Tên thư viện rasterize đang dùng được, hoặc chuỗi rỗng. Không ném lỗi."""
	if _nap_pymupdf() is not None:
		return "pymupdf"
	try:
		import pdf2image  # noqa: F401

		return "pdf2image"
	except Exception:
		pass
	return ""


def _pdf_ra_anh(noi_dung, toi_da=TRANG_TOI_DA_MOI_PDF, dpi=DPI_RASTER):
	"""Một tệp PDF -> danh sách ảnh PNG base64, mỗi trang một ảnh.

	Trả về danh sách RỖNG khi môi trường không có thư viện nào, để bên gọi
	quay về đường cũ. KHÔNG ném lỗi ra ngoài: xuất hồ sơ mà chết giữa chừng
	vì một tệp đính kèm hỏng thì kế toán mất cả bộ, tệ hơn nhiều so với
	thiếu một tờ và có dòng ghi rõ là thiếu.
	"""
	ten = _thu_vien_raster()
	if not ten:
		return []
	try:
		if ten == "pymupdf":
			mu = _nap_pymupdf()
			ra = []
			tap = mu.open(stream=noi_dung, filetype="pdf")
			try:
				for so, trang in enumerate(tap):
					if so >= toi_da:
						break
					px = trang.get_pixmap(dpi=dpi)
					ra.append(base64.b64encode(px.tobytes("png")).decode())
			finally:
				tap.close()
			return ra

		from pdf2image import convert_from_bytes

		ra = []
		for so, hinh in enumerate(convert_from_bytes(noi_dung, dpi=dpi)):
			if so >= toi_da:
				break
			bo = io.BytesIO()
			hinh.save(bo, format="PNG")
			ra.append(base64.b64encode(bo.getvalue()).decode())
		return ra
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: rasterize PDF")
		return []


def _o_anh(x, cao_o, ca_hang=False):
	"""Dựng MỘT ô ảnh kèm dòng nhãn. Hàm THUẦN, không chạm Frappe.

	Ba điều bắt buộc, đừng gỡ cái nào:

	1. Ảnh và nhãn nằm trong CÙNG MỘT khối `page-break-inside:avoid`. Nếu để
	   thành hai khối anh em thì trình in được phép ngắt trang GIỮA chúng.
	   Ngày 23/08/2026 đã ra đúng lỗi đó: ảnh IMG_2710 ở trang 6, dòng nhãn
	   của nó rơi sang trang 7 một mình.

	2. KHÔNG dùng `display:table-cell` cho div bên trong `<td>`. Div mang
	   display:table-cell mà không nằm trong table là cấu trúc không hợp lệ,
	   trình duyệt phải tự dựng bảng ẩn bao quanh, và WebKit đời cũ trong
	   wkhtmltopdf tính chiều cao khối ẩn đó theo cỡ THẬT của ảnh chứ không
	   theo cỡ đã co. Ảnh chụp điện thoại 4032px thành một khối cao vô lý,
	   đẩy hàng thứ hai sang trang mới. Canh giữa dọc bằng `line-height`
	   bằng đúng chiều cao khung, cách này wkhtmltopdf hiểu chắc chắn.

	3. Nhãn có chiều cao CỐ ĐỊNH và `word-break`, để một tên tệp dài không
	   tự ý kéo hàng cao thêm rồi làm vỡ phép tính chỗ.
	"""
	h = frappe.utils.escape_html
	return (
		'<td %sstyle="width:%s;padding:3mm;vertical-align:top;'
		'border:1px solid #e3ded7">'
		# Mot khoi duy nhat: anh va nhan khong bao gio tach trang.
		'<div style="page-break-inside:avoid">'
		'<div style="height:%s;line-height:%s;text-align:center">'
		'<img src="data:image/%s;base64,%s" '
		'style="max-width:100%%;max-height:%s;object-fit:contain;vertical-align:middle">'
		"</div>"
		'<div style="height:%s;overflow:hidden;font-size:9px;color:#555;'
		'margin-top:2mm;line-height:1.35;word-break:break-word">%s</div>'
		"</div></td>"
		% (
			'colspan="2" ' if ca_hang else "",
			"100%" if ca_hang else "50%",
			cao_o, cao_o,
			x.get("kieu") or "jpeg", x.get("b64") or "",
			cao_o,
			CAO_NHAN, h(x.get("nhan") or ""),
		)
	)


def luoi_anh(anh, moi_trang=ANH_MOI_TRANG):
	"""Xếp hai chứng từ trên một trang A4 ngang.

	anh: [{"b64":..., "kieu":"jpeg", "nhan": "Khoản 3 · bill điện"}]

	Trả về HTML đã kèm sẵn ngắt trang giữa các trang. Hàm THUẦN, không chạm
	Frappe, nên kiểm thử được không cần site.

	Dùng BẢNG hai cột chứ không CSS Grid hay Flexbox: bản in đi qua
	wkhtmltopdf (Print Settings của tiệm đang đặt wkhtmltopdf, đã kiểm ngày
	23/08/2026), engine WebKit đời cũ gần như không hỗ trợ Grid, còn Flexbox
	thì vỡ chỗ ngắt trang.
	"""
	if not anh:
		return ""
	if moi_trang != 2:
		raise ValueError("Bộ hồ sơ chỉ in 2 chứng từ trên mỗi trang A4 ngang.")
	trang = []
	for i in range(0, len(anh), moi_trang):
		lo = anh[i:i + moi_trang]
		# Mỗi trang chỉ có một hàng; không giữ hằng số cho hàng thứ hai
		# vì phép kiểm cũ đã đo nhầm hằng số không điều khiển bản in.
		cao_o = CAO_O_1_HANG
		le = len(lo) % 2
		hang = ""
		for j in range(0, len(lo) - le, 2):
			hang += "<tr>" + _o_anh(lo[j], cao_o) + _o_anh(lo[j + 1], cao_o) + "</tr>"
		# Le mot anh thi cho no chiem CA HANG thay vi de mot o trong ben canh.
		# O trong ben canh mot to hoa don la mot nua mat giay khong in gi.
		if le:
			hang += "<tr>" + _o_anh(lo[-1], cao_o, ca_hang=True) + "</tr>"
		trang.append(
			'<div style="%s">'
			'<table style="width:100%%;border-collapse:collapse;table-layout:fixed">'
			% ("page-break-before:always" if i else "")
			+ hang + "</table></div>"
		)
	return "".join(trang)


def trang_hd_sau(d):
	"""Các trang ERPNext cần in cho tờ nối mức hồ sơ (v530): mỗi tờ một trang,
	mỗi bút toán bù trừ MỘT trang dù nhiều tờ chung bút toán (Codex #373 vòng
	1: Mobifone sáu tờ chung một bút toán từng in sáu trang trùng). THUẦN."""
	ra, da_in = [], set()
	for x in d.get("hd_sau") or []:
		ra.append(("Purchase Invoice", x["hoa_don"], "Hoá đơn đến sau"))
		bt = x.get("but_toan")
		if bt and bt not in da_in:
			da_in.add(bt)
			ra.append(("Journal Entry", bt, "Bút toán bù trừ"))
	return ra


def _gom_anh_ho_so(d, hop_le=None):
	"""Gom mọi ảnh của một hồ sơ, mỗi ảnh mang theo nhãn nói rõ nó của đâu.

	Anh Việt 22/08/2026: *"Dưới mỗi ảnh đính kèm trong file PDF, in thêm một
	dòng text nhỏ ghi rõ ảnh này thuộc khoản chi nào (STT dòng hàng) để Kế
	toán dễ đối chiếu"*.

	Thứ tự gom là thứ tự đọc: hết ảnh của khoản 1 rồi mới sang khoản 2, cuối
	cùng mới tới giấy tờ đính chung cho cả hồ sơ. Ảnh trùng chỉ lấy một lần.
	"""
	h = frappe.utils.escape_html
	anh, da_lay, bo_qua = [], set(), []

	def _nap(f, nhan):
		ma = f.get("file")
		if not ma or ma in da_lay or (hop_le is not None and ma not in hop_le):
			return
		da_lay.add(ma)
		ten = f.get("ten") or ma
		duoi = ten.rsplit(".", 1)[-1].lower() if "." in ten else ""
		# Giu ca MA File that: khuc ghep PDF o duoi doc noi dung tep bang ma
		# nay. Chi giu ten hien thi la ghep hong ma khong ai biet vi sao.
		if duoi == "pdf":
			# Ban the hien hoa don gan nhu luon la PDF. Doi tung trang thanh
			# anh de no vao duoc luoi 2x2 nhu moi anh chup khac. Doi khong
			# duoc (may thieu thu vien, tep hong) thi tra ve bo_qua va ben goi
			# noi nguyen ca tep vao cuoi bo ho so nhu duong cu - khong bao gio
			# im lang lam mat mot to.
			trang = _pdf_ra_anh(_noi_tep(ma))
			if not trang:
				bo_qua.append({"file": ma, "ten": ten, "nhan": nhan, "duoi": duoi})
				return
			nhieu = len(trang) > 1
			for so, b64 in enumerate(trang, 1):
				anh.append({
					"b64": b64,
					"kieu": "png",
					"nhan": "%s · %s%s" % (nhan, ten, (" (trang %d/%d)" % (so, len(trang))) if nhieu else ""),
				})
			return
		if duoi not in DUOI_ANH:
			bo_qua.append({"file": ma, "ten": ten, "nhan": nhan, "duoi": duoi})
			return
		b64 = _anh_b64(ma)
		if not b64:
			bo_qua.append({"file": ma, "ten": ten, "nhan": nhan, "duoi": duoi})
			return
		anh.append({
			"b64": b64,
			"kieu": "png" if duoi == "png" else ("gif" if duoi == "gif" else "jpeg"),
			"nhan": "%s · %s" % (nhan, ten),
		})

	for i, x in enumerate(d["dong"], 1):
		# Nhan phai co STT dong, do la ca ly do dong nhan nay ton tai.
		goc = "Khoản %d" % i
		mo_ta = (x.get("noi_dung") or "").strip()
		if mo_ta:
			goc += ": " + mo_ta[:48]
		if x.get("loai_chung_tu"):
			goc += " [%s]" % x["loai_chung_tu"]
		if x.get("de_nghi_chi"):
			goc += " (phiếu %s)" % x["de_nghi_chi"]
		for f in (x.get("tep_dong") or []):
			_nap(f, goc)
		for f in (x.get("scan") or []):
			_nap(f, goc + " · kèm hoá đơn mua")
	# v530 (Codex #373 vòng 1): bản thể hiện gốc của tờ nối mức hồ sơ cũng vào
	# bộ hồ sơ, không chỉ trang in lại của ERPNext.
	for x in d.get("hd_sau") or []:
		goc = "Hoá đơn đến sau %s" % (("số " + x["so_hd_ncc"]) if x.get("so_hd_ncc") else x.get("hoa_don", ""))
		for f in (x.get("scan") or []):
			_nap(f, goc)
	for f in (d.get("ho_so_dinh_kem") or []):
		_nap(f, "Đính chung cả hồ sơ")
	return anh, bo_qua


# ============================================================================
# XOÁ MỘT DÒNG KHỎI HỒ SƠ - quy tắc chung, mọi màn đều phải có
# ============================================================================
#
# Anh Việt 22/08/2026: *"Em cho anh thêm nút xoá cái dòng nữa để có thể xoá
# dòng nếu add nhầm. Em viết hẳn phần này vào backend để tất cả các nơi đều
# phải có dòng xoá để xoá khi thao tác sai rồi mới chốt phiếu."*
#
# Vì sao phải là một cửa CHUNG ở backend chứ không phải mỗi màn tự cắt mảng
# của mình: thêm nhầm một dòng là chuyện xảy ra hàng ngày, mà hồ sơ đã lập
# rồi thì mảng nằm trong cơ sở dữ liệu chứ không còn trong bộ nhớ màn hình.
# Mỗi màn tự xoá kiểu của mình thì sớm muộn có màn quên trừ lại tổng tiền,
# quên gỡ tệp, hoặc cho xoá cả hồ sơ đã duyệt.
#
# Ba điều cửa này giữ, và giữ ở MỘT chỗ:
#
#   1. Chỉ xoá được khi hồ sơ CHƯA qua cửa duyệt nào. Hồ sơ đã gửi kế toán
#      mà người lập vẫn rút dòng ra được thì con số chị Dung nhìn lúc duyệt
#      không còn là con số được duyệt.
#   2. Xoá dòng cuối cùng là xoá hết ruột hồ sơ, chặn - bảo người ta huỷ cả
#      hồ sơ cho rõ ràng, đừng để lại một cái vỏ rỗng trong danh sách.
#   3. Dòng có nối phiếu nội bộ thì TRẢ phiếu đó về trạng thái chưa nối,
#      không thì phiếu kẹt vĩnh viễn, không hồ sơ nào nối lại được.

# Trạng thái còn được sửa ruột hồ sơ. Cố ý chỉ có Nháp và Bị trả lại.
TT_SUA_DUOC_RUOT = (TT_NHAP, TT_TU_CHOI)


def _kiem_sua_duoc_ruot(doc, viec="xoá khoản chi"):
	"""Hồ sơ này còn cho sửa ruột không. Dùng chung cho mọi thao tác cắt dòng."""
	if doc.trang_thai not in TT_SUA_DUOC_RUOT:
		frappe.throw(
			"Hồ sơ %s đang ở trạng thái \"%s\" nên không %s được nữa.\n\n"
			"Hồ sơ đã gửi đi duyệt thì con số phải đứng yên, không thì cái "
			"kế toán duyệt không còn là cái người lập gửi. Muốn sửa thì nhờ "
			"kế toán trả lại hồ sơ, hoặc huỷ rồi lập tờ mới."
			% (doc.name, NHAN.get(doc.trang_thai, doc.trang_thai), viec)
		)


def _tra_phieu_noi_bo(ma_phieu, ten_ho_so):
	"""Cắt dòng có nối phiếu nội bộ thì trả phiếu về trạng thái chưa nối.

	Bỏ bước này là phiếu kẹt vĩnh viễn: nó mang mã một hồ sơ không còn dòng
	nào của nó, mà `ds_phieu_noi_bo` lại lọc bỏ mọi phiếu đã có hồ sơ. Không
	ai nối lại được và cũng không ai hiểu vì sao.
	"""
	ma_phieu = (ma_phieu or "").strip()
	if not ma_phieu:
		return
	try:
		if frappe.db.get_value(DNC, ma_phieu, "ho_so_tt") != ten_ho_so:
			return
		# CON DONG NAO KHAC CUA CHINH HO SO NAY DANG GIU PHIEU THI DUNG NHA.
		#
		# Mot phieu co the bi noi vao hai dong cua cung mot ho so (bang chon
		# khong danh dau phieu da dung o dong khac). Xoa mot trong hai dong
		# ma nha phieu ra la phieu quay lai bang chon trong khi dong kia van
		# dang giu no, roi noi tiep vao mot ho so thu hai. Luc do khong lop
		# nao biet gi ca.
		# SQL thang, dung nep `_gd_da_gom`. `frappe.db.count` tren bang CON
		# di qua tang quyen cua Frappe va da tung hong voi doctype con, mà
		# hong o day thi phieu khong bao gio duoc nha - dung cai benh minh
		# vua chua. Cau nay thi khong the hong vi ly do do.
		con = frappe.db.sql(
			"""select count(*) from `tabVagabond Ho So TT Dong`
			where parent = %s and parenttype = 'Vagabond Ho So TT'
			and ifnull(de_nghi_chi, '') = %s""",
			(ten_ho_so, ma_phieu),
		)
		if con and cint(con[0][0]) > 0:
			return
		frappe.db.set_value(DNC, ma_phieu, "ho_so_tt", None, update_modified=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: tra phieu noi bo khi xoa dong")


@frappe.whitelist()
def xoa_dong(name=None, dong=None):
	"""Xoá một khoản chi khỏi hồ sơ đã lập.

	`dong` đếm từ 1 cho khớp cột STT trên màn và trên bản in.

	KHÔNG xoá tệp khỏi máy chủ, chỉ bỏ dòng. Tệp đính nhầm thì gỡ bằng
	`go_tep_dong`; xoá thẳng tệp ở đây thì người lập bấm nhầm một cái là mất
	ảnh chứng từ không lấy lại được.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xoá khoản chi khỏi hồ sơ")
	if not frappe.db.exists("Vagabond Ho So TT", name):
		frappe.throw("Không tìm thấy hồ sơ %s." % name)
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	_kiem_sua_duoc_ruot(doc, "xoá khoản chi")
	i = cint(dong)
	if i < 1 or i > len(doc.dong):
		frappe.throw("Hồ sơ %s không có khoản số %s." % (name, dong))
	if len(doc.dong) <= 1:
		frappe.throw(
			"Đây là khoản cuối cùng của hồ sơ %s. Xoá nốt thì còn lại một hồ "
			"sơ rỗng nằm trong danh sách mà không ai biết để làm gì.\n\n"
			"Muốn bỏ hẳn thì huỷ cả hồ sơ." % name
		)
	d = doc.dong[i - 1]
	mo_ta = (d.noi_dung or "").strip() or "khoản số %d" % i
	so_tien = flt(d.so_tien)
	phieu = (d.get("de_nghi_chi") or "").strip()
	doc.remove(d)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	_tra_phieu_noi_bo(phieu, name)
	try:
		doc.add_comment(
			"Comment",
			"Xoá khoản số %d: %s (%s đ)%s."
			% (i, mo_ta, _tien(so_tien), ", trả lại phiếu %s" % phieu if phieu else ""),
		)
	except Exception:
		pass
	frappe.db.commit()
	return {
		"ok": 1,
		"da_xoa": mo_ta,
		"con_lai": len(doc.dong),
		"tong_tien": flt(doc.tong_tien),
		"ghi_chu": "Đã xoá %s khỏi hồ sơ %s." % (mo_ta, name),
	}


# ============================================================================
# HÀNG RÀO CHỨNG TỪ: khoản từ 200.000đ trở lên phải có giấy tờ
# ============================================================================
#
# Anh Việt chốt 22/08/2026: *"em cho chặn luôn lúc lập gửi kế toán nhé, và
# ngưỡng tiền miễn trừ là 200k anh đồng ý"*.
#
# Từ đây "siết hồ sơ" không còn là lời nhắc trên màn mà là hàng rào thật:
# thiếu giấy tờ thì máy không cho gửi.
#
# Vì sao có ngưỡng miễn trừ: chặt đều tay mọi khoản thì Uyên phải chụp cả
# hoá đơn gửi xe 5.000đ. Công sức bỏ ra không đáng với rủi ro chặn được, mà
# quy trình nào phiền quá thì người ta tìm đường đi vòng - lúc đó mất cả
# những khoản đáng lẽ chặn được.
#
# Vì sao chặn lúc GỬI chứ không lúc lưu nháp: nháp là chỗ làm dở. Bắt đủ
# giấy tờ ngay từ khi gõ dòng đầu thì không ai lưu nháp được nữa, mà nháp
# chính là thứ giữ cho người ta khỏi phải làm một lèo trong một lần ngồi.

NGUONG_MIEN_CHUNG_TU = 200000.0


def thieu_chung_tu(dong, dm=None, nguong=NGUONG_MIEN_CHUNG_TU):
	"""Những khoản chưa đủ giấy tờ để gửi đi duyệt.

	Hàm THUẦN: không chạm Frappe, nhận sẵn danh mục qua `dm` nên kiểm thử
	được mà không cần site.

	dong: [{noi_dung, so_tien, loai_chung_tu, tep}] - `tep` là danh sách mã
	tệp hoặc chuỗi nhiều dòng.
	dm:   {ten loại chứng từ: {"bat_buoc_tep": 0/1}}

	Trả về danh sách {stt, noi_dung, so_tien, vi_sao}.
	"""
	dm = dm or {}
	ra = []
	for i, x in enumerate(dong or [], 1):
		tien = flt((x or {}).get("so_tien"))
		if tien < flt(nguong):
			continue
		loai = str((x or {}).get("loai_chung_tu") or "").strip()
		tep = (x or {}).get("tep")
		if isinstance(tep, str):
			tep = _tep_cua_dong(tep)
		co_tep = len([t for t in (tep or []) if t])
		mo_ta = str((x or {}).get("noi_dung") or "").strip() or "khoản số %d" % i
		if not loai:
			ra.append({
				"stt": i, "noi_dung": mo_ta, "so_tien": tien,
				"vi_sao": "chưa chọn loại chứng từ",
			})
			continue
		# Loai chung tu nao khai "bat buoc tep" thi phai co tep that. Loai
		# khong bat buoc (Bang ke khong hoa don, Khong co chung tu) van qua
		# duoc - do la cua thoat co chu dinh cho khoan that su khong co giay.
		if cint((dm.get(loai) or {}).get("bat_buoc_tep")) and not co_tep:
			ra.append({
				"stt": i, "noi_dung": mo_ta, "so_tien": tien,
				"vi_sao": 'loại "%s" bắt buộc có tệp chứng từ nhưng chưa đính' % loai,
			})
	return ra


# Trang thai coi la HO SO CON SONG, tuc hoa don trong do dang tren duong di
# lay tien. Chi Tu choi va Huy la chet han, hoa don trong do duoc dung lai.
TT_CON_SONG = (TT_NHAP, TT_CHO_FIN, TT_CHO_GD, TT_DA_DUYET, TT_DA_TRA)


def ho_so_dang_giu(ds_hoa_don, tru_ho_so=""):
	"""Hoá đơn nào trong danh sách đã nằm ở một hồ sơ CÒN SỐNG khác.

	Trả về {mã hoá đơn: [(mã hồ sơ, trạng thái), ...]}. Hàm tra cơ sở dữ
	liệu, ca kiểm gọi qua lớp giả lập.

	`tru_ho_so`: bỏ qua chính hồ sơ đang sửa, nếu không thì sửa lại hồ sơ cũ
	là tự nó báo trùng với chính nó.
	"""
	ds = [str(x or "").strip() for x in (ds_hoa_don or []) if str(x or "").strip()]
	if not ds:
		return {}
	dong = frappe.get_all(
		"Vagabond Ho So TT Dong",
		filters={"hoa_don": ["in", ds], "parenttype": "Vagabond Ho So TT"},
		fields=["hoa_don", "parent"],
		limit_page_length=0,
	)
	if not dong:
		return {}
	cha = {d["parent"] for d in dong if d["parent"] != tru_ho_so}
	if not cha:
		return {}
	tt = {
		r["name"]: r["trang_thai"]
		for r in frappe.get_all(
			"Vagabond Ho So TT",
			filters={"name": ["in", list(cha)], "trang_thai": ["in", list(TT_CON_SONG)]},
			fields=["name", "trang_thai"],
			limit_page_length=0,
		)
	}
	ra = {}
	for d in dong:
		if d["parent"] == tru_ho_so or d["parent"] not in tt:
			continue
		ra.setdefault(d["hoa_don"], []).append((d["parent"], tt[d["parent"]]))
	return ra


def _chan_hoa_don_trung(dong, tru_ho_so=""):
	"""Giữ tên cửa cũ cho mọi đường lập hồ sơ, kiểm theo số tiền."""
	from vagabond.phan_bo_app import kiem
	kiem(dong, tru_ho_so)


def _dong_dict(d):
	return d.as_dict() if hasattr(d, "as_dict") else dict(d or {})


def _chan_vat_thieu_so(dong):
	"""v531: khoản hoàn ứng đánh dấu có hoá đơn VAT mà chưa ghi số hoá đơn
	thật thì không gửi đi duyệt được. Gọi ở cửa gửi duyệt và trước khi sinh
	hoá đơn mua."""
	from vagabond.hoa_don_sau import khoan_vat_thieu_so
	thieu = khoan_vat_thieu_so(dong)
	if not thieu:
		return
	frappe.throw(
		"Chưa gửi được. Khoản đánh dấu có hoá đơn VAT phải ghi đúng số in trên hoá đơn:\n\n%s\n\n"
		"Khoản không có hoá đơn thì bỏ dấu \"có hoá đơn VAT\"." % "\n".join(
			"  · Khoản %d - %s: %s" % (i, nd or "chưa đặt tên", ('đang ghi "%s"' % so) if so else "chưa ghi số")
			for i, nd, so in thieu),
		title="Thiếu số hoá đơn")


def _chan_thieu_chung_tu(dong):
	"""Ném lỗi nếu còn khoản chưa đủ giấy tờ. Gọi ngay trước khi gửi đi duyệt."""
	try:
		from vagabond.de_nghi_chi import _dm_chung_tu

		dm = _dm_chung_tu()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: doc danh muc de chan chung tu")
		return
	thieu = thieu_chung_tu(dong, dm)
	if not thieu:
		return
	dong_loi = "\n".join(
		"  · Khoản %d - %s (%s đ): %s" % (t["stt"], t["noi_dung"], _tien(t["so_tien"]), t["vi_sao"])
		for t in thieu
	)
	frappe.throw(
		"Chưa gửi được. %d khoản từ %s đ trở lên còn thiếu chứng từ:\n\n%s\n\n"
		"Kế toán trưởng chốt 22/08/2026: khoản từ %s đ trở lên phải có giấy "
		"tờ đính kèm mới gửi đi duyệt được. Khoản nhỏ hơn thì không bắt.\n\n"
		"Thật sự không có giấy tờ thì chọn loại \"Bảng kê không hoá đơn\" "
		"hoặc \"Không có chứng từ\", hai loại đó không đòi tệp."
		% (len(thieu), _tien(NGUONG_MIEN_CHUNG_TU), dong_loi, _tien(NGUONG_MIEN_CHUNG_TU))
	)


@frappe.whitelist()
def soat_chung_tu(name=None, dong=None):
	"""Màn hình hỏi trước: hồ sơ này gửi được chưa, thiếu ở khoản nào.

	Cho màn hình bật cảnh báo SỚM, ngay lúc người ta còn đang gõ, thay vì để
	bấm Gửi rồi mới đổ ra một cục lỗi.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "soát chứng từ hồ sơ")
	if isinstance(dong, str):
		dong = frappe.parse_json(dong)
	if not dong and name:
		if not frappe.db.exists("Vagabond Ho So TT", name):
			frappe.throw("Không tìm thấy hồ sơ %s." % name)
		doc = frappe.get_doc("Vagabond Ho So TT", name)
		dong = [
			{
				"noi_dung": d.noi_dung, "so_tien": flt(d.so_tien),
				"loai_chung_tu": d.get("loai_chung_tu"), "tep": d.get("tep"),
			}
			for d in doc.dong
		]
	try:
		from vagabond.de_nghi_chi import _dm_chung_tu

		dm = _dm_chung_tu()
	except Exception:
		dm = {}
	thieu = thieu_chung_tu(dong or [], dm)
	return {
		"nguong": NGUONG_MIEN_CHUNG_TU,
		"thieu": thieu,
		"gui_duoc": 0 if thieu else 1,
	}


# ============================================================================
# HOÀN ỨNG KHÔNG HOÁ ĐƠN: hoàn về TÀI KHOẢN, không phải về nhà cung cấp
# ============================================================================
#
# Anh Việt 22/08/2026: *"không cần chọn danh sách NCC cho dạng hoàn ứng
# không hoá đơn bởi vì hoàn vào chỉ có 1 hoặc là ACB hoặc là OCB thôi (em
# cho hiển thị cả stk nhé)"*.
#
# Màn cũ bắt chọn một nhà cung cấp trong danh sách vài trăm dòng, mà bản
# chất khoản này KHÔNG thuộc về nhà cung cấp nào cả: đây là tiền của người
# ứng đã bỏ ra hộ công ty ở hàng chục chỗ khác nhau, giờ trả lại vào đúng
# một trong hai tài khoản ứng. Bắt chọn nhà cung cấp ở đây vừa vô nghĩa vừa
# là chỗ dễ chọn nhầm nhất trên cả màn hình.
#
# Số tài khoản hiện ra ngay cạnh tên, vì hai tài khoản dễ lẫn khi chỉ nhìn
# tên ngân hàng.

# Tài khoản quỹ tạm ứng: 1411 là nơi tiền ứng nằm. Ngược hẳn `ds_tk_cong_ty`
# vốn LOẠI 1411 ra vì màn kia chi tiền công ty, còn màn này trả tiền ứng.
def _tk_ung(b):
	"""Bank Account nay co phai tai khoan tam ung khong. Ca nhom 141."""
	return str(b.get("account") or "").strip().startswith(TK_NHOM_TAM_UNG)


def _cua_nguoi(b, ma_ncc):
	"""Bank Account nay co phai cua dung nguoi duoc hoan ung khong."""
	return (b.get("party_type") or "") == "Supplier" and (b.get("party") or "").strip() == ma_ncc


def _dat_tk_nhan(doc, tk_hoan, ma_nguoi=""):
	"""Ghi tài khoản nhận tiền lên hồ sơ hoàn ứng, trả về mã Bank Account.

	Một chỗ duy nhất cho cả hai luồng hoàn ứng, để hai màn hình không bao giờ
	cư xử khác nhau. Ba việc, theo đúng thứ tự:

	1. Tài khoản người lập CHỌN đè lên tài khoản mặc định. Người ứng có cả
	   ACB lẫn OCB, chỉ cái chọn tay mới là cái đúng cho tờ này.
	2. Tài khoản phải THUỘC VỀ đúng người được hoàn ứng. Chặn ở đây vì màn
	   hình có thể bị lùi trang, giữ chip cũ của người trước rồi gửi lên.
	   Chuyển tiền hoàn ứng vào túi người khác là mất tiền thật.
	3. Chọn rồi thì ba ô tên - số tài khoản - ngân hàng lấy thẳng từ Bank
	   Account, không ai gõ tay nữa nên không lệch một chữ.

	Không chọn gì thì trả về rỗng và giữ nguyên nếp cũ là đọc tài khoản mặc
	định, để hồ sơ nháp cũ vẫn lưu được.
	"""
	ten = (tk_hoan or "").strip()
	if not ten:
		return ""
	if not frappe.db.exists("Bank Account", ten):
		frappe.throw("Không có tài khoản ngân hàng %s. Vui lòng chọn lại." % ten)
	ma_nguoi = (ma_nguoi or "").strip()
	# Quy tam ung cua CONG TY khong thuoc rieng nguoi nao: do la tui tien
	# chung ma nguoi di mua rut ra, ai duoc hoan ung cung nhan tu do. Chan
	# o day la chan nham. Chi soi nhung tai khoan RIENG cua mot nha cung
	# cap, vi do moi la cho tien chay nham tui nguoi khac duoc.
	if cint(frappe.db.get_value("Bank Account", ten, "is_company_account")):
		for k, v in (_tk_tu_bank_account(ten) or {}).items():
			if v:
				doc.set(k, v)
		return ten
	chu = _ncc_cua_tk_hoan(ten)
	if ma_nguoi and chu and chu != ma_nguoi:
		frappe.throw(
			"Tài khoản %s là của %s, không phải của người được hoàn ứng. "
			"Tiền hoàn ứng phải về đúng túi người đã bỏ tiền ra, vui lòng chọn lại."
			% (ten, frappe.db.get_value("Supplier", chu, "supplier_name") or chu)
		)
	for k, v in (_tk_tu_bank_account(ten) or {}).items():
		if v:
			doc.set(k, v)
	return ten


@frappe.whitelist()
def tk_quy_tam_ung():
	"""Tài khoản sổ cái của quỹ tạm ứng đang dùng, cho màn hình gọi.

	Anh Việt bỏ tài khoản OCB ngày 28/08/2026. Màn phiếu mua hàng test
	trước đây gõ cứng `1411 - Tạm ứng - Nguyễn Hoàng Việt (OCB)` vào ô tài
	khoản chi, nên bỏ OCB rồi mà không sửa thì phiếu vẫn chi từ một quỹ
	không còn dùng.

	Trả về rỗng khi chưa khai tài khoản nào: màn hình sẽ lập phiếu KHÔNG
	đánh dấu đã trả, hơn là lập một phiếu chi sai quỹ.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem quỹ tạm ứng")
	ten = _bank_account_quy()
	if not ten:
		return {"bank_account": "", "tai_khoan": "", "nhan": ""}
	o = frappe.db.get_value(
		"Bank Account", ten, ["account", "bank", "bank_account_no"], as_dict=True
	) or {}
	nh = (o.get("bank") or "").split("-")[0].strip()
	return {
		"bank_account": ten,
		"tai_khoan": o.get("account") or "",
		"nhan": (nh or ten) + ((" · " + o["bank_account_no"]) if o.get("bank_account_no") else ""),
	}


@frappe.whitelist()
def ds_tk_hoan_ung(nguoi=None):
	"""Các tài khoản nhận tiền hoàn ứng: ACB và OCB của người ứng.

	Lấy đúng những Bank Account gắn vào tài khoản sổ cái quỹ tạm ứng 1411.
	Không có cái nào khớp thì trả về mọi tài khoản công ty còn dùng, kèm cờ
	`doan` để màn hình nói rõ đây là bản đoán - thà hiện thừa vài dòng còn
	hơn hiện bảng trống và chặn người ta lập hồ sơ.

	`nguoi` là mã nhà cung cấp của người được hoàn ứng. Truyền vào thì chỉ
	bày tài khoản CỦA CHÍNH người đó, vì tiền hoàn ứng chỉ được chảy về túi
	người đã bỏ tiền ra. Anh Việt 28/08/2026: màn hoàn ứng có hoá đơn trước
	đây không có ô này nên máy tự đoán tài khoản mặc định, người ứng có cả
	ACB lẫn OCB thì đoán sai là chuyển nhầm ngân hàng.

	Người đó chưa khai tài khoản nào trong nhóm 141 thì lùi về danh sách
	chung kèm cờ `doan`, không chặn Uyên lập hồ sơ.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem tài khoản hoàn ứng")
	tat_ca = frappe.get_all(
		"Bank Account",
		filters={"disabled": 0},
		fields=["name", "account_name", "bank", "bank_account_no", "account", "party", "party_type"],
		limit_page_length=0,
	)
	ung = [b for b in tat_ca if _tk_ung(b)]
	doan = 0
	ma_nguoi = (nguoi or "").strip()
	if ma_nguoi:
		rieng = [b for b in ung if _cua_nguoi(b, ma_nguoi)]
		if rieng:
			ung = rieng
		else:
			# Chua gan tai khoan nao cho nguoi nay: bay het nhom 141 va noi
			# ro day la ban doan, hon la de bang trong.
			doan = 1
	if not ung:
		doan = 1
		ung = [b for b in tat_ca if b.get("account")]
	ra = []
	for b in ung:
		ten_nh = (b.get("bank") or "").strip()
		ra.append({
			"ma": b["name"],
			"ten": b.get("account_name") or b["name"],
			"ngan_hang": ten_nh,
			"so_tk": b.get("bank_account_no") or "",
			"tk_so_cai": b.get("account") or "",
			# Nguoi dung tien voi tai khoan nay, de con treo cong no dung ma.
			"nguoi": b.get("party") if b.get("party_type") == "Supplier" else "",
			# Nhan gon cho chip tren man: "ACB · 1234567890"
			"nhan": (ten_nh or b.get("account_name") or b["name"])
			        + ((" · " + b["bank_account_no"]) if b.get("bank_account_no") else ""),
		})
	ra.sort(key=lambda x: x["nhan"])
	return {"tk": ra, "doan": doan}


def _tk_tu_bank_account(ten):
	"""Ba ô tài khoản nhận tiền, đọc từ một Bank Account cụ thể."""
	o = frappe.db.get_value(
		"Bank Account", ten,
		["account_name", "bank_account_no", "bank", "iban"], as_dict=True,
	) or {}
	return {
		"ten_nhan": (o.get("account_name") or "").strip(),
		"stk_nhan": (o.get("bank_account_no") or o.get("iban") or "").strip(),
		"ngan_hang_nhan": (o.get("bank") or "").strip(),
	}


def _ncc_cua_tk_hoan(ten):
	"""Mã nhà cung cấp gắn với một tài khoản hoàn ứng.

	Sổ cái treo công nợ theo MÃ nhà cung cấp, nên dù màn hình không bắt chọn
	nữa thì máy vẫn phải suy ra được mã. Tài khoản chưa gắn Party thì trả về
	rỗng và người gọi sẽ báo lỗi chỉ rõ chỗ phải khai.
	"""
	o = frappe.db.get_value(
		"Bank Account", ten, ["party", "party_type"], as_dict=True
	) or {}
	if (o.get("party_type") or "") == "Supplier" and (o.get("party") or "").strip():
		return o["party"].strip()
	return ""


@frappe.whitelist()
def dinh_tep_hoa_don(hoa_don=None, tep=None):
	"""Đính bản thể hiện của hoá đơn vào THẲNG hoá đơn mua, ngay lúc chọn.

	Anh Việt 22/08/2026: *"khi chọn hoá đơn để hoàn ứng cho đơn vị đó thì em
	cho luôn nút tải lên tệp thể hiện hoá đơn ở kế bên, bỏ cái nút đó ở bước
	sau cho nó chặt chẽ, rồi combine luôn vào file để in ra trong bộ hồ sơ
	pdf"*.

	Vì sao đính vào HOÁ ĐƠN chứ không vào hồ sơ: bản thể hiện là giấy tờ của
	tờ hoá đơn đó, không phải của hồ sơ. Đính vào hồ sơ thì lần sau hoá đơn
	ấy nằm trong hồ sơ khác lại phải tải lên lần nữa, và ai mở hoá đơn trên
	Next cũng không thấy bản thể hiện đâu.

	Đính vào hoá đơn thì `_chung_tu_cua_hoa_don` nhặt được ngay qua đường
	`scan`, nên bộ hồ sơ PDF tự gộp vào mà không phải nối thêm dây nào.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "đính bản thể hiện hoá đơn")
	hoa_don = (hoa_don or "").strip()
	if not hoa_don or not frappe.db.exists("Purchase Invoice", hoa_don):
		frappe.throw("Không tìm thấy hoá đơn mua %s." % (hoa_don or "(trống)"))
	ma_moi = _tep_hop_le(tep)
	if not ma_moi:
		frappe.throw("Tệp gửi lên không còn trên máy chủ. Vui lòng chọn tệp rồi đính lại.")
	for ma in ma_moi:
		try:
			frappe.db.set_value("File", ma, {
				"attached_to_doctype": "Purchase Invoice",
				"attached_to_name": hoa_don,
				"is_private": 1,
			}, update_modified=False)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_tt: dinh ban the hien %s" % hoa_don)
	try:
		frappe.get_doc("Purchase Invoice", hoa_don).add_comment(
			"Comment", "Đính %d bản thể hiện hoá đơn từ app." % len(ma_moi)
		)
	except Exception:
		pass
	frappe.db.commit()
	return {"ok": 1, "hoa_don": hoa_don, "tep": _dinh_kem([("Purchase Invoice", hoa_don)])}



# Truoc buoc nao thi con go duoc ban the hien ra. Da thanh toan roi thi bo
# ho so la giay to giai trinh cua mot lan chuyen tien that: go mot to ra la
# lam thung bo do (QT-20, va luat khong dung vao du lieu qua khu anh Viet
# chot 13/08/2026).
TT_GO_DUOC_TEP = (TT_NHAP, TT_TU_CHOI, TT_CHO_FIN, TT_CHO_GD)


@frappe.whitelist()
def go_tep_hoa_don(name=None, hoa_don=None, tep=None):
	"""Go mot ban the hien dinh nham khoi hoa don mua. KHONG xoa tep.

	Anh Viet 24/08/2026: moi hinh thu nho phai co nut X. Truoc do man nay
	chi dinh vao duoc chu khong go ra duoc, nen dinh nham to cua hoa don
	khac la no nam do va di theo ca bo ho so PDF.

	Nhan ca `name` (ho so) de kiem trang thai: ho so da thanh toan thi
	khong con go duoc nua.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "gỡ bản thể hiện hoá đơn")
	hoa_don = (hoa_don or "").strip()
	if not hoa_don or not frappe.db.exists("Purchase Invoice", hoa_don):
		frappe.throw("Không tìm thấy hoá đơn mua %s." % (hoa_don or "(trống)"))

	if name:
		tt = frappe.db.get_value("Vagabond Ho So TT", name, "trang_thai")
		if tt and tt not in TT_GO_DUOC_TEP:
			frappe.throw(
				"Hồ sơ %s đang ở %s nên không gỡ bản thể hiện ra được nữa. Bộ hồ sơ "
				"này là giấy tờ giải trình của một lần chuyển tiền thật. Đính nhầm thì "
				"đính thêm tờ đúng vào, và báo bộ phận kỹ thuật."
				% (name, NHAN.get(tt, tt))
			)

	f = frappe.db.get_value(
		"File",
		{"name": tep, "attached_to_doctype": "Purchase Invoice", "attached_to_name": hoa_don},
		["name", "file_name"],
		as_dict=True,
	)
	if not f:
		frappe.throw(
			"Tệp này không nằm trên hoá đơn %s. Vui lòng tải lại trang rồi bấm lại." % hoa_don
		)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	try:
		frappe.get_doc("Purchase Invoice", hoa_don).add_comment(
			"Comment", "Gỡ bản thể hiện %s khỏi hoá đơn." % (f.file_name or f.name)
		)
	except Exception:
		pass
	frappe.db.commit()
	return {"ok": 1, "hoa_don": hoa_don, "tep": _dinh_kem([("Purchase Invoice", hoa_don)])}

@frappe.whitelist()
def dem_tep_hoa_don(hoa_don=None):
	"""Mỗi hoá đơn đang có mấy bản thể hiện, để màn hình tô nút cho đúng.

	Nhận một mã hoặc cả danh sách: màn chọn hoá đơn bày vài chục dòng một
	lúc, hỏi từng dòng một là vài chục lượt gọi mạng.
	"""
	_kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem bản thể hiện hoá đơn")
	if isinstance(hoa_don, str):
		try:
			hoa_don = frappe.parse_json(hoa_don)
		except Exception:
			hoa_don = [hoa_don]
	ds = [str(x).strip() for x in (hoa_don or []) if str(x or "").strip()]
	if not ds:
		return {"dem": {}}
	dem = {m: 0 for m in ds}
	try:
		for f in frappe.get_all(
			"File",
			filters={"attached_to_doctype": "Purchase Invoice", "attached_to_name": ["in", ds]},
			fields=["attached_to_name"],
			limit_page_length=0,
		):
			m = f["attached_to_name"]
			dem[m] = dem.get(m, 0) + 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_tt: dem ban the hien hoa don")
	return {"dem": dem}


def _ma_doc_cong_ty(cong_ty, ten=None):
	"""Hồ sơ không có company: đối chiếu mọi nguồn mà đường ghi dùng.

	Hồ sơ chưa có chứng từ dùng công ty mặc định như _cong_ty_chung_tu.
	Chỉ đọc mã và quan hệ ở đây; không đọc tên tệp hay nội dung chứng từ.
	"""
	if ten is not None and not ten:
		return []
	loc = " and h.name in %(ten)s" if ten is not None else ""
	rows = frappe.db.sql("""select h.name from `tabVagabond Ho So TT` h
		where (ifnull(h.tk_chi, '') = '' or exists
			(select 1 from `tabBank Account` b join `tabAccount` a on a.name=b.account
			 where b.name=h.tk_chi and a.company=%(ct)s))
		and not exists (select 1 from `tabVagabond Ho So TT Dong` d
			where d.parent=h.name and (
			(ifnull(d.hoa_don, '') != '' and not exists
				(select 1 from `tabPurchase Invoice` i where i.name=d.hoa_don and i.company=%(ct)s))
			or (ifnull(d.hoa_don_bo_sung, '') != '' and not exists
				(select 1 from `tabPurchase Invoice` i where i.name=d.hoa_don_bo_sung and i.company=%(ct)s))
			or (ifnull(d.de_nghi_chi, '') != '' and not exists
				(select 1 from `tabVagabond De Nghi Chi` p where p.name=d.de_nghi_chi and p.company=%(ct)s))
			or (ifnull(d.tk_no, '') != '' and not exists
				(select 1 from `tabAccount` a where a.name=d.tk_no and a.company=%(ct)s))
			or (ifnull(d.tk_co, '') != '' and not exists
				(select 1 from `tabAccount` a where a.name=d.tk_co and a.company=%(ct)s))))
		and not exists (select 1 from `tabVagabond Ho So TT HD Sau` d
			where d.parent=h.name and not exists
			(select 1 from `tabPurchase Invoice` i where i.name=d.hoa_don and i.company=%(ct)s))
		and (%(mac_dinh)s=%(ct)s or exists
			(select 1 from `tabVagabond Ho So TT Dong` d join `tabPurchase Invoice` i on i.name=d.hoa_don
			where d.parent=h.name and i.company=%(ct)s))""" + loc,
		{"ct": cong_ty, "mac_dinh": _cong_ty_chung_tu(), "ten": tuple(ten or ())}, as_dict=True)
	return [r.name for r in rows]


def _kiem_cong_ty_doc(name, cong_ty):
	if cong_ty is not None and name not in _ma_doc_cong_ty(cong_ty, [name]):
		frappe.throw("Hồ sơ không thuộc công ty đang xem.", frappe.PermissionError)


def _tap_tep_doc(doc, cong_ty):
	"""Mã File thuộc hồ sơ hoặc chứng từ thực sự nối tới, trước metadata."""
	_kiem_cong_ty_doc(doc.name, cong_ty)
	cap = {("Vagabond Ho So TT", doc.name)}
	for d in list(doc.get("dong") or []) + list(doc.get("hd_sau") or []):
		for field, dt in (("hoa_don", "Purchase Invoice"), ("hoa_don_bo_sung", "Purchase Invoice"), ("de_nghi_chi", DNC)):
			ma = d.get(field)
			if ma and frappe.db.get_value(dt, ma, "company") == cong_ty:
				cap.add((dt, ma))
	for dt, ma in list(cap):
		if dt != "Purchase Invoice":
			continue
		for d in frappe.get_all("Purchase Invoice Item", filters={"parent": ma},
				fields=["purchase_order", "purchase_receipt"], limit_page_length=0):
			for field, loai in (("purchase_order", "Purchase Order"), ("purchase_receipt", "Purchase Receipt")):
				if d.get(field) and frappe.db.get_value(loai, d[field], "company") == cong_ty:
					cap.add((loai, d[field]))
	ra = set()
	for dt, ma in sorted(cap):
		ra.update(frappe.get_all("File", filters={"attached_to_doctype": dt, "attached_to_name": ma},
			pluck="name", limit_page_length=0))
	return ra


def _url_tep_doc(name, tep, cua):
	from urllib.parse import urlencode
	return "/api/method/vagabond.ho_so_tt.tai_tep_" + cua + "?" + urlencode({"name": name, "tep": tep})


def _cong_ty_doc_o():
	from vagabond.ncc import _cong_ty_doc
	return None if _vai() & (VAI_LAP | VAI_FIN | VAI_GD) else _cong_ty_doc()


def _tai_tep_doc(name, tep, cong_ty, cua):
	_kiem_cong_ty_doc(name, cong_ty)
	doc = frappe.get_doc("Vagabond Ho So TT", name)
	if cong_ty is not None:
		if tep not in _tap_tep_doc(doc, cong_ty):
			frappe.throw("Tệp không thuộc hồ sơ đang xem.", frappe.PermissionError)
	else:
		# Cửa mới vẫn chỉ tải File gắn đúng hồ sơ; vai cũ có đường File cũ.
		if frappe.db.get_value("File", tep, ["attached_to_doctype", "attached_to_name"]) != ("Vagabond Ho So TT", name):
			frappe.throw("Tệp không thuộc hồ sơ đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", tep)
	frappe.local.response.update({"filename": f.file_name, "filecontent": f.get_content(), "type": "download"})


def _kiem_ho_so_duchi(name, cong_ty):
	if cong_ty is None:
		return
	from vagabond import du_chi
	from vagabond.phan_bo_app import GIU
	loc = {"name": name, "trang_thai": ["in", list(GIU)]}
	if frappe.db.exists("Vagabond Ho So TT", loc):
		_kiem_cong_ty_doc(name, cong_ty)
		return
	dot = du_chi._ma_dot_doc(cong_ty)
	if not dot or not frappe.db.exists(du_chi.DT_DONG, {"parent": ["in", dot], "ho_so_app": name}):
		frappe.throw("Hồ sơ không nằm trong dự chi đang xem.", frappe.PermissionError)
	_kiem_cong_ty_doc(name, cong_ty)


@frappe.whitelist()
def chi_tiet_duchi(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUCHI", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	_kiem_ho_so_duchi(name, ct)
	return _doc_chi_tiet(name, cong_ty=ct, chi_doc=ct is not None, cua_tep="duchi")


@frappe.whitelist()
def xuat_ho_so_duchi(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUCHI", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xuất bộ hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	_kiem_ho_so_duchi(name, ct)
	return _doc_xuat_ho_so(name, cong_ty=ct, chi_doc=ct is not None, cua_tep="duchi")


@frappe.whitelist()
def xem_to_app_duchi(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUCHI", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	_kiem_ho_so_duchi(name, ct)
	return {"html": _to_app_html(name, du_lieu=_doc_chi_tiet(name, cong_ty=ct, chi_doc=ct is not None, cua_tep="duchi"))}


@frappe.whitelist()
def tai_tep_duchi(name, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUCHI", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	_kiem_ho_so_duchi(name, ct)
	return _tai_tep_doc(name, tep, ct, "duchi")


@frappe.whitelist()
def danh_sach_apptt(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	return _doc_danh_sach(trang_thai=trang_thai, ncc=ncc, tu=tu, den=den, tu_khoa=tu_khoa, so_ngay=so_ngay, loai=loai, loai_cp_thue=loai_cp_thue, tk_chi=tk_chi, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def xuat_excel_apptt(trang_thai=None, ncc=None, tu=None, den=None, tu_khoa="", so_ngay=90, loai=None,
		loai_cp_thue=None, tk_chi=None, chip=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xuất hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	return _doc_xuat_excel(trang_thai=trang_thai, ncc=ncc, tu=tu, den=den, tu_khoa=tu_khoa, so_ngay=so_ngay, loai=loai, loai_cp_thue=loai_cp_thue, tk_chi=tk_chi, chip=chip, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def chi_tiet_apptt(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	from vagabond import phieu_tra_truoc_app as ptt

	if ptt.la_phieu(name):
		return ptt.doc_chi_tiet(name, cong_ty=ct, chi_doc=ct is not None)
	return _doc_chi_tiet(name, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def xuat_ho_so_apptt(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xuất bộ hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	return _doc_xuat_ho_so(name, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def xem_to_app_apptt(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	from vagabond import phieu_tra_truoc_app as ptt

	doc = ptt.to_de_nghi if ptt.la_phieu(name) else _doc_chi_tiet
	return {"html": _to_app_html(name, du_lieu=doc(name, cong_ty=ct, chi_doc=ct is not None))}


@frappe.whitelist()
def tai_tep_apptt(name, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	return _tai_tep_doc(name, tep, ct, "apptt")


def _phieu_tra_truoc_doc(name, cong_ty):
	from vagabond import tra_truoc
	p = frappe.db.get_value("Payment Entry", name,
		["company", "party_type", "payment_type", "posting_date", "docstatus"], as_dict=True) or {}
	if p.get("company") != cong_ty or p.get("party_type") != "Supplier" or p.get("payment_type") != "Pay" or p.get("docstatus") == 2:
		frappe.throw("Phiếu không thuộc hồ sơ thanh toán đang xem.", frappe.PermissionError)
	ds = tra_truoc.gom_phieu(tu=p.posting_date, den=p.posting_date, cong_ty=cong_ty, chi_doc=True)
	if name not in {r["name"] for r in ds}:
		frappe.throw("Phiếu không thuộc hồ sơ thanh toán đang xem.", frappe.PermissionError)
	return frappe.get_doc("Payment Entry", name)


@frappe.whitelist()
def phieu_tra_truoc_apptt(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	if ct is None:
		from frappe.client import get
		return get("Payment Entry", name=name)
	d = _phieu_tra_truoc_doc(name, ct)
	ra = {k: d.get(k) for k in ("name", "payment_type", "party_type", "party", "party_name", "posting_date", "paid_amount", "docstatus", "workflow_state", "owner", "mode_of_payment")}
	ra["chi_doc"] = 1
	ra["references"] = [{k: r.get(k) for k in ("reference_doctype", "reference_name", "allocated_amount")}
		for r in d.references if r.reference_doctype in ("Purchase Invoice", "Purchase Order")
		and frappe.db.get_value(r.reference_doctype, r.reference_name, "company") == ct]
	ra["tep"] = tep_phieu_doc(name)
	return ra


def tep_phieu_doc(name):
	"""Tệp của phiếu trả trước cho người chỉ xem, tải qua cửa tep_tra_truoc_apptt."""
	from urllib.parse import urlencode
	return [{"file_name": ths.ten_hien(f), "file_url": "/api/method/vagabond.ho_so_tt.tep_tra_truoc_apptt?" + urlencode({"name": name, "tep": f.name})}
		for f in frappe.get_all("File", filters={"attached_to_doctype": "Payment Entry", "attached_to_name": name},
		fields=["name", "file_name"] + ths.cot(), limit_page_length=0)]


@frappe.whitelist()
def tep_tra_truoc_apptt(name, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("APPTT", lambda: _kiem(VAI_LAP | VAI_FIN | VAI_GD, "xem hồ sơ thanh toán"))
	ct = _cong_ty_doc_o()
	if ct is None:
		frappe.get_doc("Payment Entry", name).check_permission("read")
	else:
		_phieu_tra_truoc_doc(name, ct)
	if not frappe.db.exists("File", {"name": tep, "attached_to_doctype": "Payment Entry", "attached_to_name": name}):
		frappe.throw("Tệp không thuộc phiếu đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", tep)
	frappe.local.response.update({"filename": f.file_name, "filecontent": f.get_content(), "type": "download"})


def _kiem_cua_doc_cu():
	"""Cửa cũ dùng bởi Chờ chi, Duyệt phiếu chi và Việc cần làm.

	Việc cần làm là nhóm dẫn tới hồ sơ, không có mã ô trong bảng quyền.
	Lô chi, Rà hồ sơ và đường sau lập thuộc APPTT/TCCHO; PAY có nhánh
	phiếu chi không tồn tại chuyển sang hồ sơ APP. Không cấp vai qua cửa này.
	"""
	from vagabond.quyen_vao import duoc_vao
	if all(duoc_vao(o) is False for o in ("APPTT", "DUCHI", "TCCHO", "PAY")):
		frappe.throw("Bạn chưa được vào mục này.", frappe.PermissionError)
