"""Ban hang: doanh so ngay tu Pancake thanh Hoa don ban hang (Sales Invoice).

Chot voi anh Viet 01/08/2026:
- MOI don Pancake giao THANH CONG trong ngay (status 3 da nhan, 16 da thu tien,
  loc theo ngay giao estimate_delivery_date) thanh MOT Sales Invoice nhap.
- GIAI DOAN 1 KHONG cap nhat kho (update_stock = 0), chi ghi doanh thu.
- Loan Anh ra soat tren man "Doanh so ngay" cua app /bep roi bam Chot,
  may submit ca loat.
- Don co yeu cau hoa don cong ty (Vagabond Hoa Don) day sang m-invoice
  o che do CHO KY (InvoiceApi78/Save), ke toan ky tay giai doan dau.

LUAT KE TOAN HIEN HANH (anh Viet chot 02/08/2026): MOI don hang phai tuong
ung MOT hoa don VAT. TUYET DOI KHONG gop nhieu don thanh mot hoa don, ke ca
gop cuoi ngay. Vi vay moi Sales Invoice mang san thong tin nguoi mua rieng
cua no o bon truong vgb_xhd_ten / vgb_xhd_mst / vgb_xhd_dia_chi /
vgb_xhd_email, khong dung chung mot ban ghi nguoi mua cho nhieu don.

Chong trung: SI mang custom_pancake_id (id noi bo cua Pancake). Dong bo
chay lai bao nhieu lan cung chi co mot hoa don cho mot don.
"""

from datetime import timedelta

import base64
import hmac
import json
import re
import time
import unicodedata

import frappe
import requests
from frappe.utils import add_days, add_to_date, cint, flt, fmt_money, get_datetime, getdate, now_datetime, nowdate

from vagabond import chiem_sao_ke, gia_pancake, hoa_don_vat
from vagabond.doi_nguoi import giu_phien

# Khoa dung chung giua dong bo Pancake va chuoi cuoi ngay. Nhap phong thu:
# ten module nay tung doi giua cac ban Frappe, ma neu import hong thi CA
# module ban_hang chet theo - mat luon ban hang, cuoi ngay, hoa don. Thieu
# khoa chi la thinh thoang dinh mot don, khong dang doi lay rui ro do.
from contextlib import ExitStack

try:
	from frappe.utils.synchronization import LockTimeoutError, filelock
except Exception:  # pragma: no cover
	import contextlib

	class LockTimeoutError(Exception):
		pass

	@contextlib.contextmanager
	def filelock(ten, timeout=30, **kw):
		yield

from vagabond import chung_tu, cua_tinh_tien, diem_ban, mau_in_quay, may_in, noi_bo, pancake_nhip, pt_thanh_toan, quyen_quay, so_do_ban, tai_khoan
from vagabond import ghi_so_dieu_kien, hddt_bu, hddt_cho_xuat, khop_tien, loi_gian, luat_thanh_toan, ma_bill, pt_ck, qua_tang_don, the_pancake, thue_ban_ra, xuat_khong_chan
from vagabond.kiem_banh import _keo_don, _khoang_unix
from vagabond.vagabond.doctype.anh_xa_ma_si.anh_xa_ma_si import doi_ma as doi_ma_si
from vagabond.lib import TIMEOUT, cache_get, cache_set, cfg, cfg_o, giau_khoa, key

# Trang thai Pancake tinh vao doanh so: 3 da nhan, 16 da thu tien.
TT_DOANH_SO = {3, 16}

KHACH_LE = "Khách lẻ Online"
# v989: hoá đơn quầy của các nguồn này có số điện thoại thì có hồ sơ khách. Đơn
# app giao hàng thì không: số trên đơn là số của app, không phải của khách.
NGUON_TAO_KHACH = ("Tại chỗ", "Mang về")
# DVBH00001 la item "Phí Dịch Vụ Vận Chuyển" co san ben Next (bo ma chuan).
MA_PHI_GIAO = "DVBH00001"

# QUYEN_BAN_HANG thực tế là CỔNG CHUNG của app: hơn 150 lời gọi _kiem_quyen ở
# thông báo, gợi ý YCSX, đề nghị chi, việc cần làm... mà bếp, kho, thu mua
# đi qua nhờ vai "Bộ phận đặt hàng". Codex #398: gỡ vai này khỏi đây là khoá
# việc của họ. Giữ nguyên cổng chung.
QUYEN_BAN_HANG = {"System Manager", "Sales User", "Sales Manager", "Bộ phận đặt hàng"}

# Anh Việt 01/10/2026: "Bộ phận đặt hàng" là vai nhân viên đặt hàng lên cho
# thu mua (bếp, kho, thu mua đều giữ), KHÔNG phải vai bán hàng. Các bước đọc,
# lưu đơn bán và thu tiền khách (màn Công nợ, nút "Khách đã chuyển tiền")
# chỉ cho Sales thật và kế toán.
QUYEN_BAN_HANG_THAT = {"System Manager", "Sales User", "Sales Manager"}
# Cổng bán hàng mở cho Sales thật và kế toán (kế toán chi hoàn tiền, đối soát công
# nợ). Hai kế toán hiện có chỉ vào được nhờ vai Bộ phận đặt hàng, nên phải có kế
# toán ở đây, không thì gỡ vai là khoá luôn kế toán (#398 vòng 4).
QUYEN_BAN_VA_KE_TOAN = QUYEN_BAN_HANG_THAT | {"Accounts User", "Accounts Manager"}


def _kiem_quyen():
	if not QUYEN_BAN_HANG & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền ghi nhận doanh số.")


def _kiem_quyen_ban():
	"""Cổng riêng cho mọi thao tác bán hàng (quầy, doanh số, hoá đơn, hoàn tiền).

	Codex #398 vòng 3: nếu để các hàm ghi đơn bán dùng cổng chung _kiem_quyen thì
	vai "Bộ phận đặt hàng" (đặt hàng lên thu mua) vẫn gọi thẳng được API tạo, sửa,
	chốt hoá đơn bán dù màn hình đã ẩn. Cổng chung giữ cho các mô đun dùng chung.
	"""
	if not QUYEN_BAN_VA_KE_TOAN & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền bán hàng.")


def _kiem_quyen_doc_luu_don():
	"""Các bước đọc/lưu đơn phục vụ Sales và kế toán trước khi ghi sổ."""
	if not QUYEN_BAN_VA_KE_TOAN & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền xem và xử lý đơn bán hàng.")


# ---------- Ma OTP quan ly (anh Viet 09/08/2026) ----------
# Hoa don quay la tien that da thu cua khach. De nhan vien tu do sua/xoa
# thi rat de gian lan, nen moi thao tac sua/xoa deu phai co ma OTP 6 so
# xin tu quan ly. Ma tu sinh theo dong ho (khong luu DB, khong ai doc trom
# duoc trong bang), 10 phut doi mot lan.
OTP_PHUT = 10
OTP_SEP = {
	"ntla.3008@gmail.com",  # Nguyen Thi Loan Anh
	"led70076@gmail.com",  # Le Hoang De
	"long.duyen211234@gmail.com",  # Tran Dinh Uyen Duyen
	"thevagabond.marketing@gmail.com",  # Nguyen Hoang Viet
	"mason110992@gmail.com",  # Ma Thanh Son
	"dung.ngo1587@gmail.com",  # Ngo Hoang Ngoc Dung
}


def _otp_la_sep(user=None):
	return (user or frappe.session.user) in OTP_SEP


def _otp_buoc(luc=None):
	return int((luc if luc is not None else time.time()) // (OTP_PHUT * 60))


def _otp_ma(buoc):
	"""Sinh 6 so tu khoa bi mat cua site - khong luu dau o dau."""
	bi_mat = frappe.local.conf.get("encryption_key") or frappe.local.conf.get("db_password") or "vagabond"
	h = hmac.new(
		str(bi_mat).encode("utf-8"), ("vgb-otp-%d" % buoc).encode("utf-8"), hashlib.sha256
	).hexdigest()
	return "%06d" % (int(h[:12], 16) % 1000000)


@frappe.whitelist()
def otp_hien_tai():
	"""Ma OTP dang hieu luc - chi quan ly duoc xem."""
	_kiem_quyen_ban()
	if not _otp_la_sep():
		frappe.throw(
			"Chỉ quản lý được cấp mã OTP. Bạn cần sửa hoặc xoá hoá đơn thì "
			"liên hệ quản lý ca để xin mã."
		)
	buoc = _otp_buoc()
	con = int((buoc + 1) * OTP_PHUT * 60 - time.time())
	return {"ma": _otp_ma(buoc), "con_lai": max(0, con), "phut": OTP_PHUT}


def _otp_kiem(otp, viec=""):
	"""Sep tu thao tac thi khoi nhap ma; nhan vien phai co ma con hieu luc.
	Chap nhan ca ma cua chu ky truoc de nguoi doc ma qua dien thoai khong
	bi hut ma giua chung."""
	if _otp_la_sep():
		return "quản lý " + (frappe.session.user or "")
	ma = re.sub(r"\D", "", str(otp or ""))
	if not ma:
		frappe.throw(
			"Thao tác này cần mã OTP của quản lý. Bấm xin mã từ quản lý ca rồi nhập vào."
		)
	buoc = _otp_buoc()
	if ma not in (_otp_ma(buoc), _otp_ma(buoc - 1)):
		frappe.throw("Mã OTP không đúng hoặc đã hết hạn. Xin quản lý mã mới rồi nhập lại.")
	return "OTP"


def _ghi_vet(name, viec, cach):
	"""Luu dau vet ai sua/xoa hoa don nao, bang quyen gi."""
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Sales Invoice",
				"reference_name": name,
				"content": "%s - %s (%s)" % (viec, frappe.session.user, cach),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass


def _cong_ty():
	return frappe.db.get_single_value("Global Defaults", "default_company")


def gan_khach_vao_dong(ds):
	"""Gan ten khach, so dien thoai va ma khach vao TUNG DONG don. Tai cho.

	Anh Viet 01/09/2026: *"don ma xem lai thi khong thay duoc thong tin khach
	hang hien thi tren don o moi man luon"*. Dung vay: du lieu von co san,
	nhung moi man tu doc mot kieu nen man nao quen doc la man do trang.

	MOT CHO TINH, MOI MAN DUNG CHUNG (QT-19). Truoc day man Sales tu
	`split(' - ')` tho ngay tren trinh duyet, ma khuon that con co duoi
	"Quay <ma>", nen bill quay hien nham chu "Quay TCV" vao o so dien thoai.
	`tach_ghi_chu_don` da xu ly dung cai duoi do roi, nen goi lai no chu dung
	viet lai phep tach lan thu hai.

	Sau khi chay, moi dong co them ba o:
	  ten_tren_don - ten khach doc duoc, roi ve customer_name neu ghi chu trong
	  sdt_tren_don - so dien thoai, chuoi rong neu khong co
	  ma_khach     - ma ho so khach de man hinh xin the thanh vien, rong voi
	                 don ban le chua gan ho so

	Sua ds tai cho va tra lai chinh no, de goi duoc theo kieu mot dong.
	"""
	try:
		from vagabond.hoan_tien import tach_ghi_chu_don
	except Exception:
		tach_ghi_chu_don = None
	for d in ds or []:
		ten, so = "", ""
		if tach_ghi_chu_don:
			try:
				ten, so = tach_ghi_chu_don(d.get("remarks"))
			except Exception:
				ten, so = "", ""
		d["ten_tren_don"] = ten or d.get("customer_name") or ""
		d["sdt_tren_don"] = so
		# Ma khach chi co nghia khi no tro toi mot ho so that. Khach gop dung
		# chung thi khong phai ho so cua ai, dua len man hinh se ra the thanh
		# vien cua mot nguoi khong ton tai.
		kh = str(d.get("vgb_khach_no") or "").strip()
		if not kh:
			c = str(d.get("customer") or "").strip()
			if c and not c.startswith(KHACH_LE) and c != "Khách bán lẻ":
				kh = c
		d["ma_khach"] = kh
	return ds


def _khach_le():
	"""Khach le online dung chung. Ten that cua khach nam o remarks tung hoa don."""
	if frappe.db.exists("Customer", KHACH_LE):
		return KHACH_LE
	nhom = (
		frappe.db.get_single_value("Selling Settings", "customer_group")
		or frappe.db.get_value("Customer Group", {"is_group": 0}, "name")
	)
	vung = frappe.db.get_single_value("Selling Settings", "territory") or frappe.db.get_value(
		"Territory", {"is_group": 0}, "name"
	)
	kh = frappe.get_doc(
		{
			"doctype": "Customer",
			"customer_name": KHACH_LE,
			"customer_type": "Individual",
			"customer_group": nhom,
			"territory": vung,
		}
	)
	kh.insert(ignore_permissions=True)
	return kh.name


def _item_phi_giao():
	"""Item dich vu phi giao hang thu cua khach - khong ton kho."""
	if frappe.db.exists("Item", MA_PHI_GIAO):
		return MA_PHI_GIAO
	nhom = None
	for ung_vien in ("Dịch vụ", "Services"):
		if frappe.db.exists("Item Group", ung_vien):
			nhom = ung_vien
			break
	if not nhom:
		nhom = frappe.db.get_value("Item Group", {"is_group": 0}, "name")
	it = frappe.get_doc(
		{
			"doctype": "Item",
			"item_code": MA_PHI_GIAO,
			"item_name": "Phí giao hàng",
			"item_group": nhom,
			"stock_uom": "Nos",
			"is_stock_item": 0,
			"is_sales_item": 1,
			"is_purchase_item": 0,
		}
	)
	it.insert(ignore_permissions=True)
	return it.name


def _dong_co_giam(ma, sl, bo_gia):
	"""Mot dong hoa don GIU NGUYEN phan giam gia thay vi nuot vao gia ban.

	Anh Viet 24/08/2026: *"neu dong bo duoc dong giam gia ben Pancake ve erp
	tro thanh dong giam gia thi qua tot, thay vi giam luon vao gia ban giong
	nhu hien tai"*.

	Truoc day dong nay chi mang mot con so `rate` da tru giam. Hai cai gia
	phai tra:

	  - To hoa don ghi 2.090.000 va khong noi gi them. Nhin vao khong biet
	    day la hop banh 2.200.000 duoc giam 5 phan tram hay mot hop banh
	    khac gia 2.090.000. Mat han y nghia thuong mai cua don.
	  - `price_list_rate` khong duoc khai thi ERPNext tu keo gia tu bang gia
	    Standard Selling. Voi ma si duoc anh xa ve ma banh goc (xem doi_ma_si)
	    thi gia trong bang gia KHAC gia si tren dong don, nen cot "giam gia"
	    ERPNext tu tinh ra la mot con so vo nghia.

	Nay khai ro ba thu:
	  price_list_rate      gia goc CUA CHINH DONG DON, khong phai bang gia
	  discount_percentage  chi khai khi Pancake noi la phan tram
	  rate                 gia ban, van do minh tinh chu khong de ERPNext tinh

	Vi sao van tu tinh `rate` thay vi de ERPNext nhan gia goc voi phan tram:
	con so cuoi cung phai khop TUNG DONG voi so khach da chuyen. Cach lam
	tron cua ERPNext khong nhat thiet giong Pancake, va mot dong lech vi lam
	tron thi doi soat SePay bao thieu tien.
	"""
	dong = {
		"item_code": ma,
		"qty": sl,
		"rate": bo_gia["gia_ban"],
	}
	if bo_gia.get("co_giam"):
		dong["price_list_rate"] = bo_gia["gia_goc"]
		if bo_gia.get("giam_pt"):
			dong["discount_percentage"] = bo_gia["giam_pt"]
		else:
			dong["discount_amount"] = bo_gia["giam_tien"]
	return dong


def _dong_hang(o):
	"""Dich items cua don Pancake sang dong hoa don. Tra (rows, thieu_ma)."""
	rows, thieu = [], []
	for it in o.get("items") or []:
		vi = it.get("variation_info") or {}
		ma = str(vi.get("display_id") or "").strip()
		sl = flt(it.get("quantity") or 0)
		if not sl:
			continue
		if ma and not frappe.db.exists("Item", ma):
			# Pancake tu sinh hau to size cho mau ma (vd BAWC00115S16CM,
			# BAWC00127MINI12CM); thu bo hau to de khop ma goc ben Next.
			goc = re.sub(r"(MINI|[SML])\d{1,2}CM$", "", ma, flags=re.IGNORECASE)
			if goc != ma and frappe.db.exists("Item", goc):
				ma = goc
		if not ma or not frappe.db.exists("Item", ma):
			# Nhieu san pham Pancake bi dat ma "1"/"2": thu khop dung ten mon
			# voi item_name ben Next (khong phan biet hoa thuong).
			ten = (vi.get("name") or it.get("product_name") or "").strip()
			ma_theo_ten = frappe.db.get_value("Item", {"item_name": ten}, "name") if ten else None
			if ma_theo_ten:
				ma = ma_theo_ten
			else:
				thieu.append("%s (%s)" % (ma or "(trống)", ten or "?"))
				continue
		gia = flt(vi.get("retail_price") or 0)
		# Ba so cua mot dong hang: gia goc, phan giam, gia ban. Phai di qua
		# gia_pancake vi Pancake gui kem co `is_discount_percent`: con so 5
		# co the la 5 dong ma cung co the la 5 PHAN TRAM. Doc thieu co la don
		# 91853 (22/08/2026) ghi 8.229.970 trong khi khach chuyen dung
		# 7.820.000. Xem gia_pancake.py.
		bo_gia = gia_pancake.dong_gia(gia, it)
		# Anh xa ma si ve ma banh goc (anh Viet chot huong B 03/08/2026): moi
		# khach si co ma rieng tren Pancake nhung ve Next thi gop lai mot ma
		# banh that de ton kho va gia von khong bi chia vun. GIA giu nguyen
		# theo dong don, tuc dung gia si cua khach do, khong lay bang gia cua
		# ma goc. Dong nao chua tich "Dang ap dung" thi giu nguyen ma si.
		ma = doi_ma_si(ma)
		dong = _dong_co_giam(ma, sl, bo_gia)
		if it.get("qua_cho") and not bo_gia["gia_ban"]:
			dong.update(qua_tang_don.DONG_TANG)
		rows.append(dong)
	if rows:
		rows += qua_tang_don.dong_hoa_don(o)
	phi_giao = gia_pancake.phi_thu_khach(o)
	if phi_giao > 0:
		rows.append({"item_code": _item_phi_giao(), "qty": 1, "rate": phi_giao})
	return rows, thieu


def _tong_niem_yet(o):
	"""Tong don theo GIA NIEM YET, chua tru bat ky khoan giam nao.

	Cong gia niem yet nhan so luong cua tung dong hang, cong phi giao cap
	don. Bo qua dong khong doc duoc ma - chinh nhung dong do lam `_dong_hang`
	tra ve `thieu` va nhip dong bo dung lai truoc khi den day.
	"""
	tong = 0.0
	for it in (o or {}).get("items") or []:
		vi = it.get("variation_info") or {}
		tong += flt(vi.get("retail_price") or 0) * flt(it.get("quantity") or 0)
	phi = gia_pancake.phi_thu_khach(o)
	if phi > 0:
		tong += phi
	return tong


def _lech_pancake(o, rows, giam_don=0):
	"""Doi chieu tong don theo GIA NIEM YET voi con so Pancake gui ve.

	Tra 0 khi hai ben khop. Khac 0 nghia la ma cua tiem doc sai gia niem yet,
	sai so luong, hoac bo sot mot dong hang.

	Vi sao doi chieu o MUC NIEM YET chu khong o muc da tru giam gia
	-----------------------------------------------------------------
	v296 doi chieu o muc da tru giam gia va da keu nham hang loat. Ly do:
	truong `total_price` ma duong dong bo cua tiem nhan duoc la tong TRUOC
	khi tru giam gia. Ba so THAT doc duoc tren site ngay 24/08/2026 ngay sau
	khi deploy v296:

	    don 91853  ban tinh 7.820.000  total_price 8.230.000
	    don 91391  ban tinh 3.800.000  total_price 3.850.000 (giam cap don 50.000)
	    don 91511  ban tinh 4.532.500  total_price 4.770.000 (giam cap don 237.500)

	Ca ba deu la don DUNG. Lay 8.230.000 tru di hai khoan giam thi ra dung
	7.820.000. Nghia la con so kia la tong niem yet, va dem ban tinh DA TRU
	giam ra so voi no la so hai thu khac nhau.

	Cong noi bo pos.pancake.vn tra `total_price` DA TRU giam, nen phep do
	tren 1.073 don qua trinh duyet hom truoc moi khop tuyet doi. Hai cong
	cung ten truong ma khac nghia. Bai hoc: phep doi chieu phai chay tren
	DUNG duong du lieu ma ma nguon dung, khong phai tren mot duong tuong tu.

	Vay luoi nay con bat duoc gi
	-----------------------------
	No chot rang gia niem yet va so luong doc ra dung, va khong dong hang
	nao bi bo sot. Rieng loi giam gia phan tram cua v296 thi da co ca kiem
	thu chot bang so that cua don 91853, khong can luoi nay canh nua.

	KHONG chan dong bo va KHONG chan ghi so, chi ghi lai con so de man hinh
	ve dai bang. Chan tu dong o day la mot ngay nao do ca tiem khong chot
	duoc don nao vi mot truong la ben Pancake.

	Bo qua khi Pancake khong gui `total_price`: khong co gi de doi chieu thi
	im lang, khong bia ra mot con so lech.
	"""
	tong_pk = flt((o or {}).get("total_price") or 0)
	if tong_pk <= 0 or (o or {}).get("so_don_erp"):
		return 0.0
	# v988: total_price khi gồm khi không gồm phí giao, khớp một trong hai là khớp.
	phi = gia_pancake.phi_thu_khach(o)
	d = flt(gia_pancake.lech_niem_yet(_tong_niem_yet(o) - phi, phi, tong_pk, nguong=1.0))
	if d:
		# v988: nhịp kéo đơn 30 phút một lượt, mỗi đơn lệch chỉ ghi một dòng trong 24 giờ.
		loi_gian.ghi(
			"ban_hang: lech tong don Pancake %s" % ((o or {}).get("display_id") or (o or {}).get("id") or "?"),
			"Đơn %s lệch %s đồng. Tổng theo giá niêm yết của hệ thống %s, "
			"tổng trong sổ đơn %s. Phí giao %s, phụ thu %s, giảm cấp đơn %s."
			% (
				(o or {}).get("display_id") or (o or {}).get("id") or "?",
				d, _tong_niem_yet(o), tong_pk, phi,
				flt((o or {}).get("surcharge") or 0), flt(giam_don or 0),
			), gio=24, fr=frappe)
	return d


# Bill ca the: Payoo va ShinhanBank deu in "So tham chieu" (12 chu so) va
# "Ma chuan chi" (6 ky tu chu + so, vi du F62221). Bill KHONG co ma vach nen
# sales phai go tay - nhan ca hai dang de sales go cai nao ngan hon cung duoc,
# den luc doi soat thi do ca hai cot (anh Viet gui bill mau 02/08/2026).
MAU_BILL = r"^[A-Z0-9]{4,20}$"
LOI_BILL = (
	"Nhập Số tham chiếu (chỉ chữ số, ví dụ 621416783893) hoặc Mã chuẩn chi "
	"(chữ và số, ví dụ F62221) in trên bill cà thẻ."
)


# ------------------------------------------------ ma tham chieu doi soat
# Moi phuong thuc thanh toan bam vao mot chung tu khac nhau. Bat sales ghi
# dung ma nay NGAY LUC chot don thi doi soat tu dong sau nay khop duoc TUNG
# giao dich thay vi chi so tong ngay (anh Viet chot 02/08/2026).
# bat = 1 nghia la thieu ma thi KHONG cho ghi so.
# Sau danh sach phuong thuc thanh toan cu (PT_THAM_CHIEU, PT_QUAY,
# PT_PANCAKE, PT_CHUA_VE_TIEN, PT_VE_SAU, PTTT_MINVOICE) da gom ve mot noi:
# xem vagabond/pt_thanh_toan.py. Them mot may ca the moi gio la them mot
# dong tren app, khong phai sua sau cho roi deploy.

# Pancake KHONG co cac phuong thuc cua san, an di cho sales khoi chon nham
# (anh Viet 02/08). Don san la don NHAP TAY, moi san chi mot phuong thuc.
# Dau nhan dien dong GHI CHU MON trong description cua dong hoa don. Chon
# ky tu nay vi khong ai go nham duoc, va tach bach voi [tuy chon pha che].
DAU_GC_MON = "\u203b"
# Dau nhan dien dong TEN COMBO tren dong hoa don (anh Viet 11/08/2026). Mon
# ra tu combo nao thi mang ten combo do, de bep va nguoi di lay mon biet gom
# du bo, va de cuoi ngay dem duoc ban bao nhieu bo combo. In len bill va len
# tem dán món kèm mã combo (#261).
DAU_COMBO = "\u25c8"


# Hinh anh va phuong thuc hop le cua tung nguon. Chi la BANG TRA - danh
# sach nguon that thi sinh tu diem ban, nguon nao khong co trong bang nay
# van dung duoc, chi la khong co logo rieng.
NGUON_META = {
	"GrabFood": {"lg": "/files/pt-grab.png", "pt": ["GrabFood"]},
	"BeFood": {"lg": "/files/pt-befood.png", "pt": ["BeFood"]},
	"GreenSM Food": {"lg": "/files/pt-greensm.png", "pt": ["GreenSM Food"]},
	"ShopeeFood": {"lg": "/files/pt-shopee4.png", "pt": ["ShopeeFood"]},
	"Khách sỉ": {"ic": "🏢", "pt": ["Chuyển khoản", "Tiền mặt"]},
}


def _nguon_don():
	"""Danh sach nguon don, sinh tu cau hinh diem ban.

	Truoc day day la mot danh sach cung liet ke ca "Tai cho - Tran Cao Van"
	lan "Mang ve - Nguyen Van Troi". Them chi nhanh moi la phai sua o day
	nua, quen thi nguon moi khong chon duoc tren man tinh tien - dung cai
	ma man Cai dat hua la "khong phai sua phan mem".
	"""
	ra, da_co = [], set()
	# Phuong thuc da tat ben man Cai dat thi khong duoc hien lai o day. Bang
	# NGUON_META goi thang ten phuong thuc nen neu khong loc, tat mot phuong
	# thuc xong no van con nam trong nguon "Khach si": man Cai dat noi mot
	# dang, man tinh tien lam mot dang.
	# Phuong thuc cua san (GrabFood, ShopeeFood...) deu de quay=0 online=0
	# vi khong hien ra cho ai chon tay - nen o day phai lay TAT CA phuong
	# thuc dang dung, khong duoc lay ten_quay() | ten_online().
	con_dung_thu_tu = [p["ten"] for p in pt_thanh_toan.ds(chi_dung=True)]
	con_dung = set(con_dung_thu_tu)
	# Mot nguon co the thuoc nhieu diem ("Tại chỗ" chung cho moi quay), nen
	# phai biet TAT CA diem cua no truoc khi dung dong nguon do.
	chu = {}
	co_quay_cua = {}
	for d in diem_ban.ds(chi_bat=True):
		co_quay_cua[d["ma"]] = 1 if d["quay"] else 0
		for n in d["nguon"]:
			chu.setdefault(n, []).append(d["ma"])
	for d in diem_ban.ds(chi_bat=True):
		for n in d["nguon"]:
			if n in da_co or n == "Pancake":
				continue
			da_co.add(n)
			m = dict(NGUON_META.get(n) or {})
			# Nguon cua san moi nguon di dung mot phuong thuc cung ten. Tat
			# phuong thuc do thi de danh sach RONG cho thu ngan thay ngay,
			# chu khong duoc roi ve danh sach chung: don GrabFood ma hien nut
			# "Tien mat" la sai tien that.
			co_pt_rieng = bool(m.get("pt"))
			if co_pt_rieng:
				m["pt"] = [p for p in m["pt"] if p in con_dung]
			if not m.get("lg") and not m.get("ic"):
				# Doan bieu tuong theo cach goi quen thuoc cua quay.
				thap = n.lower()
				m["ic"] = "🏬" if thap.startswith("tại chỗ") else (
					"🥡" if thap.startswith("mang về") else "🧾"
				)
			if not co_pt_rieng:
				# Mot nguon co the thuoc CA quay LAN diem online ("Tại chỗ"
				# ban tai quay, va Sales cung nhan don tai cho cho khach ky
				# hop dong). Lay HOP hai danh sach chu khong lay theo diem
				# dau tien tim thay: xep SALES len dau danh sach diem la
				# nguon "Tại chỗ" mat sach phuong thuc cua quay, thu ngan
				# dung tai quay khong bam duoc tien mat.
				ds_ma = chu.get(n) or [d["ma"]]
				nhan = set()
				if any(co_quay_cua.get(x) for x in ds_ma):
					nhan |= set(pt_thanh_toan.ten_quay())
				if any(not co_quay_cua.get(x) for x in ds_ma):
					nhan |= set(pt_thanh_toan.ten_online())
				# Giu dung thu tu da khai o man Cai dat phuong thuc.
				m["pt"] = [t for t in con_dung_thu_tu if t in nhan]
			# Nguon co danh sach phuong thuc RIENG cua no (GrabFood,
			# ShopeeFood...) thi may tu chon duoc khi danh sach con dung mot
			# cai. Nguon dung danh sach chung cua quay thi khong, du danh
			# sach chung co rut xuong con mot vi ai do tat bot o Cai dat.
			m["rieng"] = 1 if co_pt_rieng else 0
			m["v"] = n
			# Ma diem ban cua nguon nay. App can de dat noi dung chuyen khoan
			# (ma diem + so phieu) o nhung man khong biet minh dang o quay nao,
			# vi du man Chi tiet don ben Sales.
			#
			# Nguon dung chung nhieu diem thi KHONG doan bua mot ma: man nao
			# can biet diem thi phai hoi nguoi dung (man Nhap don tay co o
			# chon Diem ban), con man tinh tien quay thi tu biet minh o quay
			# nao roi.
			ds_diem = chu.get(n) or [d["ma"]]
			m["diem"] = ds_diem[0] if len(ds_diem) == 1 else ""
			m["diem_ds"] = list(ds_diem)
			ra.append(m)
	return ra

# Hai quay ban truc tiep, cho man Tinh tien quay tren app /bep (08/08/2026).
# Ten hien thi do anh Viet chot: D1 = THE VAGABOND DISTRICT 1 (9 Tran Cao Van),
# NVHTN = Nha Van Hoa Thanh Nien (nguon he thong dat theo dia chi Nguyen Van Troi).
def _quay():
	"""Cac quay ban tai cho, sinh tu cau hinh diem ban."""
	ra = []
	for d in diem_ban.ds(chi_bat=True):
		if not d["quay"]:
			continue
		ra.append({
			"ma": d["quay"],
			"ten": d["ten"],
			"phu": d["phu"] or d["dia_chi"], "dia_chi": d["dia_chi"],
			"anh": d["anh"] or ("/assets/vagabond/images/quay-%s.jpg" % d["ma"].lower()),
			"tai_cho": d["tai_cho"],
			"mang_ve": d["mang_ve"],
		})
	return ra

# Tai khoan nhan chuyen khoan khong con hardcode o day nua: gio khai o man
# Cai dat va tach duoc theo tung nguon don - xem tai_khoan.py. Noi dung
# chuyen khoan van la ma diem ban + so phieu, de doi soat SePay.


# Thu tu nhom mon o man chon mon, xep theo tan suat ban thuc te tai quay
# (anh Viet 10/08/2026) - banh o sinh nhat de cuoi vi quay ban rat it, chu
# yeu ben Sales ban. Nhom khong co trong danh sach nay rot xuong duoi va
# xep theo bang chu cai.
THU_TU_NHOM = [
	"Khuyến mãi dạng Combo",
	"Bánh mì",
	"Bánh nướng",
	"Bánh lạnh",
	"Bánh khô",
	"BÁNH NHẸ / CONFECTIONERY",
	"Cà phê",
	"Trà",
	"Matcha",
	"Cacao",
	"Ice Cream - Kem",
	"Topping cho món nước",
	"Topping cho món bánh",
	"Phụ kiện cho bánh",
	"Hộp bánh theo mùa",
	"Bánh ổ sinh nhật",
]

# Ten nguon cu tren cac hoa don da nhap truoc 02/08, giu de doc lai duoc.
# Tu 12/08/2026 gom them nguon quay: truoc day moi diem ban mot cap ten
# rieng ("Tại chỗ - Trần Cao Vân"), nay chi con "Tại chỗ" va "Mang về" dung
# chung, diem ban doc tu vgb_quay. Giu bang tra de hoa don cu va man hinh
# cu goi ten cach nao cung ra dung nguon.
NGUON_CU = {
	"Grab": "GrabFood",
	"Grab Online": "GrabFood",
	"Be": "BeFood",
	"GreenSM": "GreenSM Food",
	"Tại chỗ - Trần Cao Vân": "Tại chỗ",
	"Mang về - Trần Cao Vân": "Mang về",
	"Tại chỗ - Nguyễn Văn Trỗi": "Tại chỗ",
	"Mang về - Nguyễn Văn Trỗi": "Mang về",
	"Tại chỗ - Sales Online": "Tại chỗ",
	"Mang về - Sales Online": "Mang về",
	# v638: phiếu tạm tính lập từ đơn gọi món tại bàn mang nguồn riêng để báo
	# cáo tách được, còn phương thức thanh toán thì đi đúng như "Tại chỗ".
	"QR tại bàn": "Tại chỗ",
	# v662: phiếu tạm tính lập từ đơn giao của quầy (WEBORDER, khách đặt qua tab
	# Tại quầy trên trang chủ, đã trả trước): nguồn riêng cho báo cáo, thanh toán như "Mang về".
	"Web giao": "Mang về",
	# v670 (anh Việt 17/11/2026): từ nay phiếu của kênh này mang đúng chữ WEBORDER.
	"WEBORDER": "Mang về",
}


def _gia_combo_may_chu(r, ma):
	"""Dòng giỏ có mã combo: kiểm món thuộc combo, rồi đặt giá thành phần theo
	cấu hình combo trên máy chủ (diem_ban.dat_gia_dong_combo). Trả 1 nếu giá máy
	khách gửi lệch. Dòng không có mã combo trả 0."""
	if not r.get("combo_ma"):
		return 0
	cb = frappe.get_doc("Vagabond Combo", r["combo_ma"])
	if ma not in [x.item_code for x in cb.dong]:
		frappe.throw("Món %s không thuộc combo %s." % (ma, cb.name))
	return diem_ban.dat_gia_dong_combo(r, [x.as_dict() for x in cb.dong])


def _quay_cua_nguon(nguon, quay):
	"""Ma quay cho mot don nhap tay, suy tu nguon don.

	Nguon gio dung chung giua cac quay nen ten nguon khong con noi duoc don
	nay cua diem nao. Man Nhap don tay phai gui kem ma quay; ba hoa don
	"Tại chỗ - Trần Cao Vân" nhap truoc 12/08 deu de trong vgb_quay, tuc ca
	he dang doc chung la don Sales Online - dung cai bay phai bit.
	"""
	q = str(quay or "").strip().upper()
	ds_diem = diem_ban.diem_cua_nguon(nguon)
	if q:
		d = diem_ban.theo_ma(q)
		if not d:
			frappe.throw("Mã điểm bán %s không có trong danh sách điểm bán." % q)
		# Diem nhan don online khong co ma quay. Truoc day cho nay chan
		# thang, nen chon "Sales Online" cho don "Tại chỗ" la bao loi. Nay
		# nhan: tra ve chuoi rong, tuc vgb_quay de trong, dung cach ca he
		# nhan ra don cua diem online (anh Viet 15/08/2026).
		if not d["quay"]:
			if ds_diem and d["ma"] not in ds_diem:
				frappe.throw(
					"Điểm bán %s không nhận đơn nguồn \"%s\". Các điểm đang "
					"nhận nguồn này: %s." % (d["ma"], nguon, ", ".join(ds_diem) or "(chưa khai)")
				)
			return ""
		if ds_diem and d["ma"] not in ds_diem:
			frappe.throw(
				"Điểm bán %s không nhận đơn nguồn \"%s\". Các điểm đang nhận "
				"nguồn này: %s." % (d["ma"], nguon, ", ".join(ds_diem) or "(chưa khai)")
			)
		return d["quay"]
	if len(ds_diem) == 1:
		d = diem_ban.theo_ma(ds_diem[0])
		return d["quay"] if d else ""
	if len(ds_diem) > 1:
		frappe.throw(
			"Nguồn \"%s\" đang dùng chung cho %s nên phải chọn điểm bán trước "
			"khi lưu đơn." % (nguon, ", ".join(ds_diem))
		)
	return ""


def _pt_cho_nguon(nguon):
	"""Danh sach phuong thuc thanh toan hop le cua mot nguon don."""
	return _pt_cho_nguon_kem_co(nguon)[0]


def _pt_cho_nguon_kem_co(nguon):
	"""Nhu tren, kem co bao nguon nay co danh sach phuong thuc RIENG khong.

	Tra (danh_sach, co_pt_rieng). Cai co do la thu quyet dinh may co duoc
	tu chon phuong thuc hay khong - xem `luat_thanh_toan.pt_theo_nguon`.
	"""
	nguon = NGUON_CU.get((nguon or "").strip(), (nguon or "").strip())
	if not nguon or nguon == "Pancake":
		return (pt_thanh_toan.ten_online(), False)
	for n in _nguon_don():
		if n["v"] == nguon:
			return (list(n["pt"]), bool(n.get("rieng")))
	return (pt_thanh_toan.ten_quay(), False)


def _ma_dung_dang(pt, ma):
	"""Mã tham chiếu đã hợp với phương thức chưa: đúng khuôn, hoặc trống mà phương thức không đòi. MỘT nguồn cho cửa ghi
	sổ và lượt nhắc bổ sung (soat_tu_don), để mã sai dạng không bị coi là đã bổ sung (Codex #1489)."""
	q = pt_thanh_toan.theo_ten(pt) or {}
	ma = luat_thanh_toan.chuan_ma(pt, ma)
	if not ma:
		return not q.get("bat")
	return bool(not q.get("mau") or re.match(q["mau"], ma))


def _chuan_ma_tham_chieu(pt, ma, bat_buoc=True):
	"""Chuan hoa va kiem ma tham chieu theo phuong thuc thanh toan.

	Sales go "689" cho GrabFood hay "#3621" cho ShopeeFood deu duoc, may tu
	them tien to va bo dau #. Sai dang thi bao ngay tai cho chu khong de
	den luc doi soat moi phat hien.
	"""
	q = pt_thanh_toan.theo_ten(pt) or {}
	ma = luat_thanh_toan.chuan_ma(pt, ma)
	if not ma:
		if q.get("bat") and bat_buoc:
			frappe.throw(
				"Phương thức %s bắt buộc phải có: %s%s"
				% (pt, q.get("nhan") or "mã tham chiếu", (" (ví dụ %s)" % q["vd"]) if q.get("vd") else "")
			)
		return ""
	if not _ma_dung_dang(pt, ma):
		frappe.throw(q.get("loi") or ("Mã tham chiếu %s không đúng dạng." % ma))
	return ma


@frappe.whitelist()
def soi_nham(pt=None, ma=None, nguon=None, bill=None, name=None, an_ma=0, chi_ma=0, ngay=None, dong=None,
		tien=None, mon=None, quay=None):
	"""Thu ngân có đang chọn nhầm phương thức, nguồn đơn không (v1307, anh Việt 31/12/2026).

	CHỈ ĐỌC, CHỈ NHẮC. Mọi màn tính tiền gọi trước khi lưu; màn quầy gọi thêm lúc vừa gõ mã
	(chi_ma=1, không đọc sao kê). Trả {"nhac": [{loai, cau, doi: [{pt, nguon}]}]}.
	dong: JSON [{pt, so_tien}] khi màn đang chia nhiều cách trả mà chưa lưu.
	tien, mon, quay: số phải thu, giỏ món và điểm bán của bill MỚI, để dò bill đã có của cùng khách.
	Bill đã lưu mà phương thức và mã giữ nguyên thì không soi mã lại: đã nhắc lúc lưu rồi.
	"""
	_kiem_quyen_ban()
	from vagabond import thanh_toan_nhieu

	pt = (pt or "").strip()
	giu_nguyen = 0
	dong = frappe.parse_json(dong) if dong else []
	if name:
		si = frappe.get_doc("Sales Invoice", name)
		nguon, bill, ngay = si.custom_nguon, si.custom_pancake_display_id, si.posting_date
		giu_nguyen = pt == (si.vgb_pt_thanh_toan or "").strip() and (not (ma or "").strip()
			or luat_thanh_toan.chuan_ma(pt, ma) == luat_thanh_toan.gon_ma(si.vgb_ma_tham_chieu))
		dong = dong or thanh_toan_nhieu.dong_cua(si.name)
	nguon = NGUON_CU.get((nguon or "").strip(), (nguon or "").strip())
	nhac = []
	if ma and not giu_nguyen:
		x = luat_thanh_toan.nghi_nham(pt, ma, nguon, pt_thanh_toan.ds(chi_dung=True), _nguon_don(),
			ma_bill=bill, an_ma=cint(an_ma), pt_ck=pt_ck.DS_CK)
		if x:
			nhac.append(x)
	x = None if cint(chi_ma) else _nham_tien_da_ve(pt, bill, dong)
	if x:
		nhac.append(x)
	if not nhac and ma and not giu_nguyen:
		x = _nham_ma_da_dung(pt, ma, name, ngay, tien)
		if x:
			nhac.append(x)
	if not nhac and mon and not name and not cint(chi_ma):
		x = _nham_bill_cho(quay, tien, frappe.parse_json(mon), ngay)
		if x:
			nhac.append(x)
	return {"nhac": nhac}


def _nham_bill_cho(quay, tien, mon, ngay=None):
	"""Bill tạm tính chưa thu ở đúng điểm bán, cùng giỏ món, cùng số tiền với bill đang lập.

	Khách quét QR tại bàn hoặc đã in tạm tính, thu ngân lại bấm bill mới: hai bill cho một khách."""
	tien = flt(tien)
	if not quay or tien <= 0:
		return None
	cho = frappe.get_all("Sales Invoice", filters={"posting_date": str(getdate(ngay or nowdate())), "docstatus": 0,
		"vgb_tam_tinh": 1, "vgb_huy": 0, "vgb_quay": quay, "grand_total": ["between", [tien - 0.5, tien + 0.5]]},
		fields=["name", "custom_pancake_display_id", "vgb_so_ban", "grand_total", "creation"],
		order_by="creation desc", limit_page_length=0)
	if not cho:
		return None
	gio = {}
	for d in frappe.get_all("Sales Invoice Item", filters={"parent": ["in", [r.name for r in cho]]},
			fields=["parent", "item_code", "qty"], limit_page_length=0):
		gio.setdefault(d.parent, []).append(d)
	for r in cho:
		if luat_thanh_toan.cung_gio_mon(mon, gio.get(r.name)):
			return {"loai": "bill_cho", "doi": [], "cau": "Đang có bill tạm tính %s%s lúc %s, cùng món và cùng %s đ, chưa thu tiền. "
				"Nếu là của khách này thì mở bill đó để thu, đừng lập bill mới."
				% (r.custom_pancake_display_id or r.name, ", bàn " + r.vgb_so_ban if r.vgb_so_ban else "",
				str(r.creation)[11:16], _tien(r.grand_total))}
	return None


def _nham_tien_da_ve(pt, bill, dong=None):
	"""Tiền SePay đã nhận ghi đúng mã bill này có hợp với cách trả đang chọn không.

	Hai nhầm: chọn cách khác chuyển khoản dù tiền đã về ngân hàng, và chọn chuyển khoản của
	ngân hàng khác (cùng phép với cửa ghi sổ `_kiem_tk_ck`, để biết ngay chứ không đợi ghi sổ)."""
	bill = str(bill or "").strip().upper()
	if not pt or not ma_bill.RE_MA.fullmatch(bill):
		return None
	tach = {}
	for d in dong or []:
		p = str(d.get("pt") or "").strip()
		tach[p] = tach.get(p, 0) + flt(d.get("so_tien"))
	if len(tach) < 2:
		tach = {}
		if pt == "Số dư trả trước":
			return None
	ck = [p for p in (tach or {pt: 0}) if pt_ck.la_ck(p)]
	nhan, gd_ro = chiem_sao_ke.phan_ro(_sepay_bill(bill))[:2]
	if nhan <= 0:
		return None
	if not ck:
		return {"loai": "tien_da_ve", "doi": [] if tach else [{"pt": pt_ck.TEN_CK, "nguon": ""}],
			"cau": "Ngân hàng đã nhận %s đ ghi đúng mã bill %s, nhưng đang chọn %s."
			% (_tien(nhan), bill, ", ".join(tach) or pt)}
	loai, ct = pt_ck.soat_tk_ck(ck[0], chiem_sao_ke.tien_theo_tk(gd_ro), pt_thanh_toan.ba_shinhan(), tach)
	if loai == "doi":
		return {"loai": "sai_ngan_hang", "doi": [] if tach else [{"pt": ct, "nguon": ""}],
			"cau": "Tiền của bill %s về tài khoản của %s, nhưng đang chọn %s." % (bill, ct, ck[0])}
	return None


def _nham_ma_da_dung(pt, ma, name=None, ngay=None, tien=None):
	"""Mã bắt buộc (thẻ, sàn) đã nằm ở một bill khác cùng ngày. Cùng cả số tiền thì gần như chắc là lưu trùng."""
	if not (pt_thanh_toan.theo_ten(pt) or {}).get("bat"):
		return None
	loc = {"vgb_ma_tham_chieu": luat_thanh_toan.chuan_ma(pt, ma), "posting_date": str(getdate(ngay or nowdate())),
		"docstatus": ["<", 2], "vgb_huy": 0}
	if name:
		loc["name"] = ["!=", name]
	ds = frappe.get_all("Sales Invoice", filters=loc, limit_page_length=0, order_by="creation desc",
		fields=["name", "custom_pancake_display_id", "vgb_pt_thanh_toan", "grand_total", "creation"])
	if not ds:
		return None
	cung = [r for r in ds if tien and abs(flt(r.grand_total) - flt(tien)) < 1]
	r = (cung or ds)[0]
	return {"loai": "ma_da_dung", "doi": [], "cau": "Mã %s đã nhập ở bill %s lúc %s, %s đ, %s.%s" % (
		loc["vgb_ma_tham_chieu"], r.custom_pancake_display_id or r.name, str(r.creation)[11:16],
		_tien(r.grand_total), r.vgb_pt_thanh_toan or "chưa chọn cách trả",
		" Cùng mã, cùng số tiền: nhiều khả năng đơn này đã được lưu rồi." if cung else "")}


def _kiem_trung_ma(pt, ma, bo_qua=None):
	"""KHONG con chan nua (anh Viet 10/08/2026).

	Cac san giao do quay vong ma don: GrabFood dung lai ma GF-572 cho don
	moi sau vai ngay, ma cu 07/08 van con trong so. Chan cung thi nhan vien
	khong nhap duoc don that, mat doanh thu - hai hon nhieu so voi cai loi
	bam trung thinh thoang moi co.

	Doi lai, cac man danh sach danh dau nhung don trung ma TRONG CUNG MOT
	NGAY (xem _ma_trung_trong_ngay) - do moi la dau hieu bam nham that.
	"""
	return


def _ma_trung_trong_ngay(ngay, ds_ma):
	"""Tap ma tham chieu bi dung cho tu hai hoa don tro len trong mot ngay."""
	ds_ma = [str(m).strip() for m in (ds_ma or []) if str(m or "").strip()]
	if not ds_ma:
		return set()
	dem = {}
	for m in ds_ma:
		k = m.upper()
		dem[k] = dem.get(k, 0) + 1
	return set(k for k, v in dem.items() if v > 1)


def _kiem_pt(pt, nguon):
	"""Phuong thuc thanh toan hop le cua mot don. MOI man tinh tien deu qua day.

	Cua duy nhat: man Sales, quay D1, quay NVHTN va moi quay mo sau nay deu
	goi ham nay, nen luat tu chon theo nguon don chi phai viet mot lan o day
	chu khong phai chep sang tung man (anh Viet chot 26/08/2026).
	"""
	hop_le, rieng = _pt_cho_nguon_kem_co(nguon)
	pt = luat_thanh_toan.pt_theo_nguon(pt, hop_le, rieng)
	if not pt:
		return ""
	if not pt_thanh_toan.theo_ten(pt):
		frappe.throw("Không có phương thức thanh toán %s." % pt)
	if pt not in hop_le:
		frappe.throw(
			"Đơn nguồn %s không dùng phương thức %s. Chọn trong: %s."
			% (nguon or "Pancake", pt, ", ".join(hop_le))
		)
	if not frappe.db.exists("Mode of Payment", pt):
		frappe.throw("Chưa khai phương thức thanh toán %s bên Next." % pt)
	return pt


def _chan_tang_thieu(si):
	"""Chặn mọi cửa lưu phương thức đặt Hàng tặng khi đơn chưa có lý do (v607).

	Ca #95631: nút "Lưu phương thức thanh toán" đi qua `pos_chot`, chỉ lưu
	phương thức, lý do người lập đã gõ mất trắng. Nay đơn Hàng tặng chỉ lưu
	qua `hang_tang.luu_tang` (lưu phương thức và lý do cùng lúc); các cửa
	khác gặp đơn Hàng tặng thiếu lý do thì dừng và chỉ đúng nút cần bấm.

	KHÔNG đặt ở hook validate: nhịp đồng bộ Pancake lưu lại đơn mỗi 30 phút,
	chặn ở đó là làm hỏng cả nhịp vì một đơn cũ thiếu lý do.
	"""
	from vagabond import hang_tang

	if hang_tang.thieu_khi_dat_tang(si):
		frappe.throw(hang_tang.CHAN_THIEU, title="Chưa lưu đơn tặng")


def _nan_pt_theo_nguon(si):
	"""Nan phuong thuc ve dung nguon don, va GHI LAI viec da nan.

	Nan am tham thi ke toan cuoi thang thay con so la ma khong biet vi sao,
	nen moi lan nan deu de lai mot dong trong ghi chu doi soat.
	"""
	cu = (si.get("vgb_pt_thanh_toan") or "").strip()
	pt = _kiem_pt(cu, si.custom_nguon)
	if luat_thanh_toan.may_da_nan(cu, pt):
		dong = "Nguồn %s chỉ đi phương thức %s, máy đổi từ %s." % (
			si.custom_nguon or "Pancake", pt, cu)
		co = (si.get("vgb_ghi_chu_doi_soat") or "").strip()
		if dong not in co:
			si.vgb_ghi_chu_doi_soat = (co + " | " + dong) if co else dong
	return pt


def _nan_pt_tai_cho(si):
	"""Nan phuong thuc ve dung nguon don NGAY LUC SUA, khong doi den ghi so.

	BEN DE 01/09/2026: *"cac food app no khong co nut chon phuong thuc, khi
	luu hoa don no de la thanh toan chuyen khoan, cho tien ve"*.

	Da soi hai hoa don that (ShopeeFood ma o phuong thuc ghi "Chuyen khoan",
	31/08/2026). Phep nan `_nan_pt_theo_nguon` von da co, nhung truoc day chi
	chay luc GHI SO. Bill nam o trang thai nhap ca ngay thi cac ban nhin thay
	chip "Chuyen khoan - Cho tien ve" va tuong he thong hong, trong khi den
	23h may van ghi so dung.

	Nay nan ngay o cua sua, nen cai cac ban nhin thay chinh la cai se ghi so.

	KHONG dung cho bill TAM TINH: bill do co y de trong phuong thuc, nan vao
	la dat ho khach mot cach tra tien ma khach chua chon.
	"""
	if cint(si.get("vgb_tam_tinh")):
		return
	cu = (si.get("vgb_pt_thanh_toan") or "").strip()
	if not cu:
		return
	try:
		moi = _nan_pt_theo_nguon(si)
	except Exception:
		# Nan hong thi de nguyen, dung chan nguoi ta sua bill vi mot phep phu.
		frappe.log_error(frappe.get_traceback(), "ban_hang: nan phuong thuc tai cho")
		return
	if moi and moi != cu:
		si.vgb_pt_thanh_toan = moi


# Anh thumbnail cua tung quay: luu bang default toan he thong nen doi anh
# khong phai sua ma, khong phai migrate. Anh Viet tu tai anh len trong app
# la ca hai quay va man Sales doi theo (10/08/2026).
KHOA_ANH_QUAY = "vgb_anh_quay_"


def _anh_quay_da_luu(ma):
	try:
		return frappe.db.get_default(KHOA_ANH_QUAY + str(ma or "")) or ""
	except Exception:
		return ""


@frappe.whitelist()
def pos_anh_quay_luu(ma=None, url=None):
	"""Doi anh thumbnail cua mot quay. Chi sales va ke toan duoc doi."""
	_kiem_quyen_ban()
	ma = (ma or "").strip()
	url = (url or "").strip()
	if not ma:
		frappe.throw("Thiếu mã quầy.")
	# Chi nhan duong dan tep tren chinh site nay - khong cho tro ra ngoai
	# de khoi bi nhet link la vao man hinh nhan vien.
	if url and not url.startswith("/"):
		frappe.throw("Đường dẫn ảnh phải là tệp đã tải lên hệ thống.")
	frappe.db.set_default(KHOA_ANH_QUAY + ma, url)
	frappe.db.commit()
	return {"ma": ma, "url": url}


def _goi_mon_ban():
	from vagabond import goi_mon_ban

	return goi_mon_ban


@frappe.whitelist()
def cau_hinh_ban_hang():
	"""Nguon don, phuong thuc thanh toan, quy tac ma tham chieu cho app /bep.

	App KHONG hardcode danh sach nua - sua o day la ca app doi theo.
	"""
	_kiem_quyen_doc_luu_don()
	pt = []
	for ten, q in pt_thanh_toan.bang_tham_chieu().items():
		pt.append(
			{
				"v": ten,
				"lg": q.get("lg") or "",
				"ic": q.get("ic") or "",
				"bat": 1 if q.get("bat") else 0,
				"quay": 1 if q.get("quay") else 0,
				"nhan": q.get("nhan") or "Mã tham chiếu",
				"vd": q.get("vd") or "",
			}
		)
	quay = []
	for q in _quay():
		q2 = dict(q)
		q2["anh"] = _anh_quay_da_luu(q["ma"]) or q.get("anh") or ""
		quay.append(q2)
	nguon = _nguon_don()
	# Toan bo diem ban dang bat, KE CA diem nhan don online. "quay" ben duoi
	# chi co diem co quay nen man Nhap don tay khong tra duoc ten cua Sales;
	# tu 15/08/2026 "Tại chỗ" va "Mang về" gan duoc cho Sales nen phai co
	# danh sach day du (anh Viet).
	diem_ds = [
		{
			"ma": d["ma"],
			"ten": d["ten"],
			"ten_ngan": d["ten_ngan"],
			"phu": d["phu"] or d["dia_chi"], "dia_chi": d["dia_chi"],
			"co_quay": d["co_quay"],
			"anh": _anh_quay_da_luu(d["ma"]) or d["anh"] or "",
			# Ba truong nay truoc day chi co trong danh sach "quay". Man tinh
			# tien nay dung chung cho MOI diem ban ke ca diem khong co quay
			# tien mat, nen no phai doc duoc nguon don va hai nhan Tai cho /
			# Mang ve tu chinh danh sach nay (anh Viet 24/08/2026).
			"quay": d["quay"],
			"tai_cho": d["tai_cho"],
			"mang_ve": d["mang_ve"],
			"nguon": d["nguon"],
			# v631: bảng giá riêng của điểm (món -> giá) để màn tính tiền hiện
			# đúng giá; máy chủ vẫn tự tính lại khi lưu bill.
			"gia_rieng": diem_ban.gia_rieng(d["ma"]) if d.get("bang_gia") and d["quay"] else {},
			"co_bang_gia": 1 if d.get("bang_gia") and d["quay"] else 0,
			# v647: chip Số bàn chia theo khu, cùng sơ đồ màn In QR tại bàn.
			"nhom_ban": so_do_ban.nhom_ban(d.get("so_do_ban")),
		}
		for d in diem_ban.ds(chi_bat=True)
	]
	return {
		# v631: các điểm tài khoản này được khai đứng. Một điểm thì mở Tính
		# tiền là vào thẳng điểm đó; nhiều điểm thì chỉ chọn trong số đó.
		# v1372: thu ngân, quản lý mới thấy điểm có quầy ở màn Tính tiền.
		"tinh_tien": 1 if cua_tinh_tien.la_nguoi_tinh_tien() else 0,
		"diem_cua_toi": diem_ban.diem_cua_nguoi(diem_ban.ds(chi_bat=True), frappe.session.user),
		"pt": pt,
		"nguon": nguon,
		"pt_pancake": pt_thanh_toan.ten_online(),
		"quay": quay,
		"diem": diem_ds,
		# Anh chi nhanh Sales Online (307/1 Nguyen Van Troi) anh Viet gui
		# 11/08/2026. Doi anh trong app thi lay anh moi, chua doi thi dung
		# anh nay.
		"anh_sales": _anh_quay_da_luu("SALES") or "/assets/vagabond/images/quay-sales.jpg",
		# Bang tien to ma bill, MOT NOI GIU (`ma_bill.py`). Man hinh sinh ma
		# doc bang nay chu khong chep lai: chep lai la den luc them diem ban
		# thu ba, may chu doc duoc tien to moi ma man hinh van sinh VGB.
		"ma_tien_to": dict(ma_bill.TIEN_TO_DIEM),
		"ma_tien_to_cu": ma_bill.TIEN_TO_CU,
		"ma_chu_sinh": ma_bill.CHU_SINH,
		"ma_dai_duoi": ma_bill.DAI_DUOI,
		"qr_quay": tai_khoan.tk_cho(),
		# Tai khoan ao rieng cua tung nguon don, de man tinh tien sinh QR
		# vao dung tai khoan cua nguon do.
		"qr_nguon": tai_khoan.bang_theo_nguon(nguon),
		# v678: các phương thức chuyển khoản đối soát SePay (pt_ck.DS_CK) và
		# tài khoản QR riêng của phương thức (Chuyển khoản - Shinhan). Màn tính
		# tiền đọc hai khoá này, không so chữ "Chuyển khoản" nữa.
		"pt_ck": list(pt_ck.DS_CK),
		"qr_pt": pt_thanh_toan.qr_pt(),
		"thu_tu_nhom": THU_TU_NHOM,
		# v638: nhóm món nước MỘT nguồn (goi_mon_ban.NHOM_NUOC); màn quầy đọc lại
		# để in phiếu pha chế. Nguồn của phiếu lập từ QR tại bàn và phương thức
		# của nó (như Tại chỗ) để màn bill không rơi về danh sách online.
		"nhom_nuoc": list(_goi_mon_ban().NHOM_NUOC),
		"nguon_qr": _goi_mon_ban().NGUON_QR,
		"pt_quay": [t for t in _pt_cho_nguon(_goi_mon_ban().NGUON_QR)],
		# Kho giay tung loai phieu, de app khong go cung 80mm nua. Doi may
		# in khac kho thi khai o man Cai dat, khong phai sua ma roi deploy.
		"kho_in": may_in.kho_theo_vai_tro(),
		# Kho giay RIENG cua tung diem ban. Hai diem co the dung hai kho tem
		# khac nhau, va truoc day bang chung o tren lay may dau tien trong ca
		# danh sach nen mot diem in tem theo kho cua diem kia (anh Viet
		# 24/08/2026). `kho_in` o tren giu lai lam luoi do cho man nao chua
		# biet minh dang o diem nao.
		"kho_in_diem": {d["ma"]: may_in.kho_theo_vai_tro(d["ma"]) for d in diem_ban.ds(chi_bat=True)},
		# Mau in tai quay: tren to giay do in nhung gi. Cung mot kieu chia
		# theo diem ban nhu kho giay o tren - hai quay khong bat buoc in
		# giong nhau (anh Viet 26/08/2026). `mau_in` la ban chung, dung cho
		# man nao chua biet minh dang o diem nao.
		"mau_in": mau_in_quay.theo_diem(),
		"mau_in_diem": {
			d["ma"]: mau_in_quay.theo_diem(d["ma"]) for d in diem_ban.ds(chi_bat=True)
		},
		"pt_chua_ve_tien": pt_thanh_toan.chua_ve_tien(),
		"pt_ve_sau": pt_thanh_toan.ve_sau(),
		# Nhom thu tu: tien KHONG BAO GIO ve (hang tang). Tra ve cung cho voi
		# hai nhom kia de man nao can cung doc duoc mot chuong.
		"pt_khong_thu": pt_thanh_toan.khong_thu(),
		# De app biet luc nao phai hoi ma OTP. May chu van kiem lai het, day
		# chi la de khoi bat thu ngan go ma cho mot viec ho duoc phep lam.
		"quyen_bo_mon": quyen_quay.muc(),
		"nguon_app": [n["v"] for n in nguon if n.get("lg")],
	}


# Cac o tien cu tren don Pancake. GIU LAI lam duong lui cho don cu: don
# truoc thang 8/2026 khong co payment_purchase_histories nen van phai doc o
# nay. Don moi thi doc lich su giao dich, chinh xac hon nhieu.
#
# Luu y da do tren du lieu that ngay 15/08/2026 (340 don, 7 ngay):
# charged_by_onepay va payment_purchase_method KHONG TON TAI trong du lieu
# Pancake tra ve - khong phai bang 0 ma la khong co truong do. Nen dong
# OnePay ben duoi tu truoc toi nay chua bao gio chay.
PT_KENH = (
	("cash", "Tiền mặt", "tiền mặt"),
	("transfer_money", "Chuyển khoản", "chuyển khoản"),
	("charged_by_onepay", "OnePay", "OnePay"),
	("charged_by_card", "", "cà thẻ (chọn máy Payoo/Shinhan)"),
	("charged_by_momo", "", "Momo"),
	("charged_by_vnpay", "", "VNPay"),
	("charged_by_qrpay", "", "QR Pay"),
)

# Phep doc giao dich thanh cong nam o gia_pancake (v1010): the Thu tai quay cung dung.
MA_THANH_CONG = gia_pancake.MA_THANH_CONG


def _lich_su_thanh_toan(o):
	"""Giao dịch thành công của đơn. Đơn trong sổ đơn ERP: lịch sử chỉ có dòng sao kê, tiền thẻ OnePay nằm ở ô riêng; khách trả cả
	hai kênh thì thêm dòng thẻ, không thì hoá đơn ghi cả đơn là Chuyển khoản."""
	ls = gia_pancake.lich_su_thanh_toan(o)
	the = float((o or {}).get("charged_by_onepay") or 0)
	if ls and (o or {}).get("so_don_erp") and the > 0:
		ls.append({"kieu": "onepay", "tien": the, "luc": ""})
	return ls


def _giam_tu_diem(si):
	"""Phan giam gia den tu diem thanh vien tren mot to. Mac dinh 0.

	MOT CUA DUY NHAT de doc con so nay trong ban_hang.py. Bon cho dat lai
	discount_amount deu phai cong no vao, khong thi luot tru diem cua khach
	bi xoa am tham - xem ghi chu dai o _upsert_hoa_don.

	Doc bang .get() va roi ve 0 de con chay duoc TRUOC khi Migrate dung cot
	vgb_giam_diem: bai hoc v177, after_migrate KHONG chay sau moi lan deploy.
	"""
	try:
		return flt((si or {}).get("vgb_giam_diem") or 0)
	except Exception:
		return 0.0


def _giam_rieng(si):
	"""Phần giảm của hoá đơn KHÔNG do thu ngân gõ tay: giảm từ điểm thành viên
	cộng ưu đãi khách tự chọn trên trang gọi món tại bàn (v643, uu_dai_ban).

	MỘT CỬA cho bốn chỗ dựng lại discount_amount trong ban_hang.py. Thêm loại
	giảm riêng mới thì cộng ở đây, ca kiểm thu_uu_dai_ban_643 chốt không còn
	chỗ nào tự cộng _giam_tu_diem."""
	from vagabond.uu_dai_ban import giam_ud

	return _giam_tu_diem(si) + giam_ud(si)


# Truong tu them do ma nguon khai, dung lai moi lan deploy - xem
# vagabond/truong_tu_them.py.
TRUONG_MOI = {
	"Sales Invoice": [
		{
			"fieldname": "vgb_thieu_khi_ghi",
			"label": "Còn thiếu lúc máy xuất hoá đơn",
			# v1414: Small Text, KHÔNG Data. Bảng Sales Invoice đã chạm trần 65.535 byte
			# mỗi dòng của MariaDB (113 cột varchar(140)); thêm một varchar nữa làm
			# migrate 02/01/2027 hỏng. Ô chữ dài nằm ngoài dòng nên không tính trần.
			"fieldtype": "Small Text",
			"insert_after": "vgb_pt_thanh_toan",
			"read_only": 1,
			"no_copy": 1,
			"description": "Máy ghi. Hết ngày đơn nào cũng xuất hoá đơn, thiếu gì thì nhắc Kế toán, Sales bổ sung sau (xuat_khong_chan.py).",
		},
		{
			"fieldname": "vgb_pt_do_may",
			"label": "Phương thức do máy đoán",
			"fieldtype": "Check",
			"insert_after": "vgb_thieu_khi_ghi",
			"read_only": 1,
			"description": (
				"Máy đặt cờ này khi tự điền phương thức thanh toán từ sổ đơn. "
				"Người sửa tay thì cờ tắt, và từ đó máy không đè lên nữa."
			),
		},
		{
			"fieldname": "vgb_so_tren_don",
			"label": "Số trên đơn là của ai",
			"fieldtype": "Select",
			"options": "\nNgười đặt\nNgười nhận quà\nChưa rõ",
			"insert_after": "vgb_gd_sepay",
			"read_only": 1,
			"no_copy": 1,
			"description": (
				"Máy ghi ở nhịp đồng bộ đơn. Người nhận quà: người đặt và "
				"người nhận cùng số mà khác tên, khách chỉ cho số người được tặng. "
				"Tin Zalo cảm ơn báo điểm của đơn giao chỉ gửi khi ô này là Người đặt."
			),
		},
		{
			"fieldname": "vgb_nghi_cong_no",
			"label": "Nghi công nợ",
			"fieldtype": "Check",
			"insert_after": "vgb_pt_do_may",
			"read_only": 1,
			"description": (
				"Đơn đã giao xong mà sổ đơn không ghi nhận khoản thanh toán "
				"nào. Máy chỉ gắn cờ để sales rà lại, KHÔNG tự ghi là công nợ."
			),
		},
		{
			"fieldname": "vgb_lech_pancake",
			"label": "Lệch so với tổng đơn",
			"fieldtype": "Currency",
			"insert_after": "vgb_nghi_cong_no",
			"read_only": 1,
			"description": (
				"Bằng 0 là bản tính của hệ thống khớp tổng đơn trong sổ đơn. "
				"Khác 0 là có một loại giá hoặc giảm giá chưa đọc đúng, cần "
				"báo bộ phận kỹ thuật trước khi ghi sổ."
			),
		},
		{
			"fieldname": "custom_hddt_sai_sot",
			"label": "Hoá đơn bị sai sót, cần thay thế",
			"fieldtype": "Check",
			"insert_after": "custom_hddt_so",
			"description": (
				"Kế toán bật cờ này khi hoá đơn điện tử đã phát hành bị sai "
				"thông tin. Bật xong thì điền số hoá đơn thay thế và đính "
				"biên bản thay thế vào ngay bên dưới."
			),
		},
		{
			"fieldname": "vgb_gd_sepay",
			"label": "Dòng sao kê đã gạch cho bill này",
			"fieldtype": "Small Text",
			"insert_after": "vgb_lech_pancake",
			"read_only": 1,
			"description": (
				"Mã các dòng sao kê ngân hàng đã được tính là tiền của bill này, "
				"mỗi mã một dòng. Một dòng sao kê chỉ được gạch cho một chứng từ."
			),
		},
		{
			"fieldname": "custom_hddt_ly_do_thay_the",
			"label": "Lý do phải thay thế",
			"fieldtype": "Small Text",
			"insert_after": "custom_hddt_sai_sot",
			"description": (
				"Ghi rõ sai ở chỗ nào, ví dụ tên người mua bị thiếu. Đây là "
				"phần giải trình khi cơ quan thuế hỏi lại."
			),
		},
	]
}


def nghi_cong_no(o):
	"""Don da giao xong ma Pancake khong ghi nhan dong nao.

	CHI la co de sales ra lai. Anh Viet chot 15/08/2026: tuyet doi khong cho
	may tu gan Cong no. Do tren du lieu that: suy kieu nay ra 16 don trong 7
	ngay trong khi sales chi danh dau 3 don la cong no, chenh hon nam lan -
	khong the lay lam quy tac ghi so.
	"""
	if str((o or {}).get("status_name") or "").strip().lower() != "delivered":
		return 0
	if _lich_su_thanh_toan(o):
		return 0
	for truong in ("prepaid", "transfer_money", "cash", "cod", "charged_by_card"):
		try:
			if float((o or {}).get(truong) or 0) > 0:
				return 0
		except (TypeError, ValueError):
			continue
	return 1


def _vnd(so):
	return "{:,.0f}".format(so).replace(",", ".")


def _dien_dong_thanh_toan(si, o):
	"""Dien bang cac dong thanh toan tu don Pancake, KHONG de len tay nguoi.

	Bang chi duoc dien khi no dang trong, hoac moi dong dang co deu mang co
	`do_may`. Sales sua tay mot dong la ca bang thanh cua nguoi, va tu do
	nhip dong bo 30 phut mot lan khong dung vao nua.

	Tong cac dong phai KHOP tong don thi moi ghi. Lech thi bo qua ca bang -
	de trong con hon de mot bang sai roi chan luon duong ghi so cua sales.
	"""
	from vagabond import thanh_toan_nhieu as ttn

	if (si.get("vgb_pt_thanh_toan") or "").strip() == "Hàng tặng":
		return
	moi = dong_thanh_toan_pancake(o)
	if not moi:
		return
	dang_co = list(si.get(ttn.BANG) or [])
	if dang_co and not all(cint(d.get("do_may")) for d in dang_co):
		return
	if not ttn.khop_tong(moi, flt(si.get("grand_total"))):
		return
	cu = [{"pt": d.get("pt"), "so_tien": d.get("so_tien")} for d in dang_co]
	if cu == [{"pt": d["pt"], "so_tien": d["so_tien"]} for d in moi]:
		return
	si.set(ttn.BANG, [])
	for d in moi:
		si.append(ttn.BANG, {"pt": d["pt"], "so_tien": d["so_tien"],
			"ma_tham_chieu": d.get("ma_tham_chieu") or "", "do_may": 1})


def _bu_dong_thanh_toan(si, o):
	"""Hoá đơn vừa tạo: tổng tiền chỉ có sau lần lưu đầu, nên bảng dòng thanh toán (chỉ ghi khi khớp tổng) điền ở đây, không
	đợi nhịp đồng bộ sau. Đơn trả một kênh không có bảng thì không lưu lần hai."""
	from vagabond import thanh_toan_nhieu as ttn

	if si.get(ttn.BANG):
		return
	_dien_dong_thanh_toan(si, o)
	if si.get(ttn.BANG):
		si.save()


def _dien_the_pancake(si, o, pt_tt):
	"""v1010: đơn cà thẻ có mã chuẩn chi trong ghi chú Pancake thì điền luôn phương thức và mã.

	Mã đã nằm trên hoá đơn khác trong 30 ngày thì không điền: một lần cà thẻ không trả được hai đơn, để
	người xem lại. Luật còn lại ở the_pancake.chot."""
	ma = the_pancake.ma_chuan_chi(o)
	if ma and (
		the_pancake.PT_THE not in _pt_cho_nguon("Pancake")
		or not frappe.db.exists("Mode of Payment", the_pancake.PT_THE)
		or frappe.db.exists("Sales Invoice", {
			"vgb_ma_tham_chieu": ma, "vgb_pt_thanh_toan": the_pancake.PT_THE, "docstatus": ["<", 2],
			"name": ["!=", si.name or ""], "posting_date": [">=", add_days(nowdate(), -30)]})
	):
		ma = ""
	r = the_pancake.chot(si.get("vgb_pt_thanh_toan"), si.get("vgb_ma_tham_chieu"),
		cint(si.get("vgb_pt_do_may")), pt_tt, ma)
	if r:
		si.vgb_pt_thanh_toan, si.vgb_ma_tham_chieu, si.vgb_pt_do_may = r


def dong_thanh_toan_pancake(o):
	"""Cac dong thanh toan doc tu lich su giao dich Pancake. THUAN doi voi o.

	Anh Viet 01/09/2026: khach tra mot don bang hai duong (chuyen khoan
	truoc mot phan, toi cua hang dua not tien mat) thi phai nhap cho dung
	ban chat. Don 92857 ngay 31/08 la vi du that.

	CHI dung tu lich su giao dich, khong dung tu cac o tien. Cac o tien cua
	Pancake chong cheo nhau - `cod` gom ca tien hang lan phi ship tuy cach
	khai - nen cong chung lai thi ra so khong khop tong don, ma bang nay
	bat buoc phai khop tong don moi ghi so duoc.

	Tra list rong khi khong doc duoc du HAI kenh ro rang: mot kenh thi
	duong cu da lo, khong can bang.
	"""
	ls = _lich_su_thanh_toan(o)
	if not ls:
		return []
	dong = []
	for g in ls:
		ten_pt = pt_thanh_toan.theo_khoa_pancake(g["kieu"])
		if not ten_pt:
			# Mot kenh khong doan ra ten thi BO CA BANG: ghi thieu mot dong
			# la tong khong khop, ma tu bia mot ten phuong thuc con te hon.
			return []
		try:
			so = float(g["tien"] or 0)
		except (TypeError, ValueError):
			so = 0
		if so > 0:
			dong.append({"pt": ten_pt, "so_tien": so, "do_may": 1})
	from vagabond import thanh_toan_nhieu as ttn

	dong = ttn.gom_dong(dong)
	return dong if len(dong) >= 2 else []


def _doan_thanh_toan(o):
	"""Doan phuong thuc thanh toan tu cac o tien cua don Pancake.

	Tra (pt, ghi_chu). pt rong = chua ro, sales chon tay o man doanh thu
	truoc khi ghi so. Ca the (charged_by_card) khong phan biet duoc may
	Payoo hay ShinhanBank nen khong tu dien - so tien van vao ghi chu de
	ke toan doi soat (anh Viet chot 02/08).
	"""
	# DUONG CHINH: doc lich su giao dich. Chinh xac hon han cac o tien vi no
	# noi ro KENH nao, SO TIEN bao nhieu, LUC MAY GIO, va giao dich do co
	# thanh cong hay khong.
	ls = _lich_su_thanh_toan(o)
	if ls:
		thay, pt_ro = [], []
		for g in ls:
			ten_pt = pt_thanh_toan.theo_khoa_pancake(g["kieu"])
			nhan = ten_pt or g["kieu"]
			thay.append("%s %s%s" % (nhan, _vnd(g["tien"]), (" lúc " + g["luc"][11:16]) if len(g["luc"]) >= 16 else ""))
			if ten_pt and ten_pt not in pt_ro:
				pt_ro.append(ten_pt)
		# Nhieu kenh khac nhau tren mot don thi o `vgb_pt_thanh_toan` van
		# chi mang duoc mot ten, nen van de trong cho sales quyet. NHUNG tu
		# 01/09/2026 may dung them BANG CAC DONG: moi kenh mot dong kem so
		# tien, va o cu se mang dong lon nhat. Xem thanh_toan_nhieu.py.
		pt = pt_ro[0] if len(pt_ro) == 1 else ""
		return pt, "Pancake: " + " + ".join(thay)

	# DUONG LUI: don cu chua co lich su giao dich thi van doc cac o tien.
	thay = []
	pt_ro = []
	mo_ho = 0
	for truong, ten_pt, nhan in PT_KENH:
		try:
			so = float(o.get(truong) or 0)
		except (TypeError, ValueError):
			so = 0
		if so <= 0:
			continue
		thay.append("%s %s" % (nhan, _vnd(so)))
		if ten_pt:
			if ten_pt not in pt_ro:
				pt_ro.append(ten_pt)
		else:
			mo_ho += 1
	try:
		tra_truoc = float(o.get("prepaid") or 0)
	except (TypeError, ValueError):
		tra_truoc = 0
	if tra_truoc > 0 and not thay:
		thay.append("trả trước %s (chưa rõ kênh)" % _vnd(tra_truoc))
	pt = pt_ro[0] if (len(pt_ro) == 1 and not mo_ho) else ""
	ghi = ("Pancake: " + " + ".join(thay)) if thay else ""
	return pt, ghi


# ------------------------------------------- nguoi mua tren hoa don VAT
# Mac dinh khi khach khong yeu cau xuat cho phap nhan.
XHD_MAC_DINH = "Bán cho người tiêu dùng"

# So 10 chu so cua VN vua co the la ma so thue vua co the la SO DIEN THOAI
# (ca hai deu bat dau bang 0). Chi nhan la MST khi dung sau mot tu khoa hoa
# don, VA tra cong thong tin thue ra dung mot doanh nghiep.
RE_MOC_MST = re.compile(
	r"(?:mst|ma so thue|tax code|xuat hoa don|xuat hd|xhd|hoa don vat|hoa don do|vat)"
	r"[^0-9]{0,40}(\d{10}(?:[-\s]?\d{3})?)"
)
# Luoi an toan: khi don DA nhac chuyen hoa don ma so khong dung ngay sau tu
# khoa, quet moi so 10/13 chu so va chi nhan so nao tra cong thong tin thue
# ra dung mot doanh nghiep. So dien thoai khong tra ra doanh nghiep nen rot.
RE_MOI_SO = re.compile(r"(?<!\d)(\d{10}(?:[-\s]?\d{3})?)(?!\d)")
# So sanh tren text DA BO DAU (_bo_dau) nen chi can ban khong dau.
TU_KHOA_XHD = ("xuat hoa don", "xuat hd", "xhd", "ma so thue", "mst", "hoa don vat", "hoa don do")

# Email nhan hoa don dien tu. Tra cong thong tin thue KHONG bao gio tra ra
# email, nen cho nao khach tu ghi email trong ghi chu don thi phai nhat lay -
# khong thi ke toan lai go tay tung don (don 91145 ngay 02/08).
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
# Email cua chinh minh: khach dan lai mail cua shop trong ghi chu thi bo qua,
# gui hoa don ve chinh minh la vo nghia.
MIEN_CUA_MINH = ("thevagabondpatisserie.com",)


def _text_don(o):
	"""Gom moi cho khach co the ghi yeu cau xuat hoa don trong don Pancake."""
	phan = [o.get("note") or "", o.get("note_print") or ""]
	for t in o.get("tags") or []:
		phan.append((t.get("name") or "") if isinstance(t, dict) else str(t))
	for k in ("bill_full_name", "customer_note", "extra_note"):
		if o.get(k):
			phan.append(str(o.get(k)))
	return "\n".join(p for p in phan if p)


def _bo_dau(t):
	"""Bo dau tieng Viet va ha thuong. Giu nguyen do dai tung ky tu."""
	t = unicodedata.normalize("NFD", t or "")
	t = "".join(c for c in t if unicodedata.category(c) != "Mn")
	return t.replace("\u0111", "d").replace("\u0110", "d").lower()


def _chuan_mst(s):
	"""Chuan hoa ma so thue ve DUNG dinh dang cua Tong cuc Thue.

	- Doanh nghiep: 10 chu so.
	- Don vi phu thuoc (chi nhanh, van phong dai dien): 13 chu so, viet
	  CO DAU GACH NGANG dang 10 so - 3 so. Thong tu 86/2024/TT-BTC hieu luc
	  06/02/2025 quy dinh cau truc N1..N10-N11N12N13. Khong co dang 4 so
	  sau gach ngang.
	- Ho kinh doanh va ca nhan: 12 chu so, chinh la SO DINH DANH CA NHAN
	  (can cuoc cong dan) cua chu ho, giu nguyen khong gach.

	Ve 12 so: Dieu 5 Thong tu 86/2024/TT-BTC quy dinh tu 01/07/2025 so dinh
	danh ca nhan THAY CHO ma so thue 10 so cu cua ho kinh doanh va ca nhan;
	co quan thue tu chuyen doi neu du lieu khop Co so du lieu quoc gia ve
	dan cu. Loan Anh bi chan ngay 14/08/2026 khi nhap 079094025262 cua HO
	KINH DOANH RAVIE - luc do ham nay moi nhan 10 va 13 so nen tra rong.

	Truoc day may bo sach ky tu khong phai so nen "0311638525-027" bi luu
	thanh "0311638525027". Hai he thong ben ngoai deu tu choi dang do:
	  - VietQR tra code 52 "Ma so thue khong chinh xac" nen dong bo ve khong
	    ra duoc ten va dia chi cong ty;
	  - m-invoice tra code 296 "Create invoice fail" nen khong ghi so duoc.
	Bat duoc 12/08/2026 tren don HDB-2026-01520, chi nhanh ACV Long Thanh.

	Tra chuoi rong neu khong phai 10, 12 hoac 13 so.

	v727: than ham nam o hoa_don_vat.chuan_mst (phep thuan), dung chung voi don giao
	cua quay tren web.
	"""
	return hoa_don_vat.chuan_mst(s)


def _so_hop_le(m):
	return _chuan_mst(m)


def _tach_mst(txt):
	"""Tim ma so thue trong text.

	Tra DANH SACH so dung sau tu khoa hoa don (MST, ma so thue, xuat hoa
	don...), theo thu tu xuat hien. Khong quet bua moi so 10 chu so vi so dien
	thoai khach cung 10 chu so va cung bat dau bang 0 - tung bat nham
	0989937939 cua don 91060 (02/08). Nguoi goi con phai tra cong thong tin
	thue de chac chan la doanh nghiep.
	"""
	ra = []
	for m in RE_MOC_MST.finditer(_bo_dau(txt)):
		so = _so_hop_le(m.group(1))
		if so and so not in ra:
			ra.append(so)
	return ra


def _tach_email(txt):
	"""Email dau tien khach ghi trong don. Bo email cua chinh shop.

	Khach thuong go kem kieu "xuat hoa don cong ty ..., mail nhan hoa don
	ketoan@abc.vn". Chuoi email hay dinh dau cau nen phai got dau cuoi.
	"""
	for m in RE_EMAIL.finditer(txt or ""):
		e = m.group(0).strip(" .,;:)]}>").lower()
		if not e:
			continue
		if any(e.endswith("@" + d) or e.endswith("." + d) for d in MIEN_CUA_MINH):
			continue
		return e
	return ""


def _yeu_cau_xhd_dung_don(ma_don):
	"""#227: mã rỗng/trùng không được lấy người mua của một bản bất kỳ."""
	ma_don = str(ma_don or "").strip()
	if not ma_don:
		return None
	ds = frappe.get_all("Vagabond Hoa Don", filters={"ma_don": ma_don},
		fields=["name", "ma_so_thue", "ten_cong_ty", "dia_chi", "email"], limit_page_length=2)
	if len(ds) > 1:
		frappe.throw("Đơn %s có nhiều yêu cầu xuất hoá đơn. Kế toán xác nhận đúng bản trước khi xuất." % ma_don)
	return ds[0] if ds else None


def _thong_tin_xhd(o, did):
	"""Bon truong nguoi mua cho mot don.

	Uu tien 1: ban ghi Vagabond Hoa Don (khach da dien tren portal dat hang).
	Uu tien 2: MST doc duoc trong ghi chu / the cua don Pancake, tra cong
	           thong tin thue de tu dien ten cong ty va dia chi.
	Neu khach co nhac xuat hoa don ma khong ghi MST thi de TRONG de sales
	buoc phai dien tay, khong am tham ghi "nguoi tieu dung".
	"""
	txt = _text_don(o)
	mail = _tach_email(txt)

	hd = _yeu_cau_xhd_dung_don(did)
	if hd and (hd.ten_cong_ty or hd.ma_so_thue):
		return {
			"vgb_xhd_ten": hd.ten_cong_ty or "",
			"vgb_xhd_mst": _chuan_mst(hd.ma_so_thue),
			"vgb_xhd_dia_chi": hoa_don_vat.sach_dia_chi_xhd(hd.dia_chi),
			"vgb_xhd_email": hd.email or mail,
		}

	# v1121: khối Xuất hoá đơn VAT trên thẻ Tạo đơn (và của khách đặt web) nằm ngay trong đơn. Trước đây
	# không ai đọc khối này, ghi chú chỉ có chữ "lấy hoá đơn VAT" nên tờ ra tên rỗng rồi thành người tiêu dùng.
	mst_don, ten_don, dc_don, mail_don = hoa_don_vat.nguoi_mua_cua_don(o)
	if ten_don and not hoa_don_vat.thieu_ten_rieng(ten_don):
		return {"vgb_xhd_ten": ten_don, "vgb_xhd_mst": mst_don, "vgb_xhd_dia_chi": dc_don, "vgb_xhd_email": mail_don or mail}
	mail = mail_don or mail

	low = _bo_dau(txt)
	co_nhac = any(t in low for t in TU_KHOA_XHD)
	ung_vien = ([mst_don] if mst_don else []) + [m for m in _tach_mst(txt) if m != mst_don]
	if co_nhac:
		# Luoi an toan: so khong dung ngay sau tu khoa van xet, nhung phai qua
		# duoc cua tra cong thong tin thue moi duoc nhan.
		for m in RE_MOI_SO.finditer(low):
			so = _so_hop_le(m.group(1))
			if so and so not in ung_vien:
				ung_vien.append(so)

	for mst in ung_vien:
		tt = {}
		try:
			from vagabond.api import tra_mst

			tt = tra_mst(mst) or {}
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: tra MST %s" % mst)
		if tt.get("ok") and tt.get("ten"):
			# Ten chi co loai hinh phap ly ma khong co ten rieng thi COI NHU
			# KHONG TRA RA. Bo trong de sales buoc phai dien tay, con hon dien
			# san mot cai ten cut roi cuoi ngay may tu xuat hoa don mang cai
			# ten do. Day dung la duong da di cua don 92409 ngay 22/08/2026:
			# to 10901 ra doi voi ten nguoi mua la "CÔNG TY CỔ PHẦN".
			if hoa_don_vat.thieu_ten_rieng(tt.get("ten")):
				frappe.log_error(
					"MST %s tra ve ten cut: %r. Da bo trong de sales dien tay."
					% (mst, tt.get("ten")),
					"ban_hang: ten phap nhan cut",
				)
				continue
			return {
				"vgb_xhd_ten": tt.get("ten"),
				"vgb_xhd_mst": mst,
				"vgb_xhd_dia_chi": hoa_don_vat.sach_dia_chi_xhd(tt.get("dia_chi")),
				"vgb_xhd_email": mail,
			}

	if ung_vien or co_nhac:
		# Khach co nhac hoa don nhung khong ra duoc doanh nghiep nao (hay gap
		# nhat: so do la so dien thoai). De TRONG de sales buoc phai dien tay,
		# nhung email nhat duoc thi van dien san cho do mat cong.
		return {"vgb_xhd_ten": "", "vgb_xhd_mst": "", "vgb_xhd_dia_chi": "", "vgb_xhd_email": mail}

	return {"vgb_xhd_ten": XHD_MAC_DINH, "vgb_xhd_mst": "", "vgb_xhd_dia_chi": "", "vgb_xhd_email": ""}


TRUONG_XHD = ("vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email")


def nguoi_mua_con_trong(cu):
	"""Ten nguoi mua tren to con trong hoac dang la cau mac dinh. Ham THUAN."""
	ten = str((cu or {}).get("vgb_xhd_ten") or "").strip()
	return not ten or ten == XHD_MAC_DINH


def gop_nguoi_mua_dong_bo(cu, moi=None, mail=""):
	"""Nhip dong bo Pancake duoc ghi gi vao bon o nguoi mua. Ham THUAN.

	`cu`: bon o dang co tren to. `moi`: ket qua `_thong_tin_xhd` (chi can khi
	ten con trong). `mail`: email nhat tu ghi chu don. Tra dict cac o can ghi.

	Luat (v595, sau to HDB-26-10-02615 cua Loan Anh):
	- Ten con trong hoac la cau mac dinh: ghi het ket qua doc lai, ke ca ten
	  rong (de sales buoc phai dien tay khi khach co nhac hoa don). Rieng email
	  dang co thi khong xoa trang.
	- Ten that da co, du CO hay KHONG co ma so thue: may KHONG dung vao ten,
	  ma so thue, dia chi. Ten that ma khong ma so thue nay la lua chon co chu y
	  cua sales (nut "Khong co MST Viet Nam" hoac ca nhan); ke ca ghi chu sau do
	  co mot ma so thue, do co the la MST cong ty me cua cong doan, may khong
	  duoc doi nguoi mua. Chi bu email khi o email dang trong.
	"""
	cu = cu or {}
	if nguoi_mua_con_trong(cu):
		doi = {}
		for truong, gt in (moi or {}).items():
			if (truong == "vgb_xhd_email" and not str(gt or "").strip()
					and str(cu.get(truong) or "").strip()):
				continue
			doi[truong] = gt
		return doi
	if not str(cu.get("vgb_xhd_email") or "").strip() and str(mail or "").strip():
		return {"vgb_xhd_email": str(mail).strip()}
	return {}


def giu_khach_cua_don(cu, khach_dang_co, la_gop):
	"""Nhip dong bo co GIU khach dang nam tren don khong. Ham THUAN.

	Giu khi: don da co tu truoc VA dang mang mot khach that (khong rong,
	khong phai gio chung). Con lai (don moi, hay don dang mang gio chung)
	thi di tim khach theo so dien thoai nhu cu.

	`la_gop` truyen vao chu khong import, de kiem thu duoc khong can site.
	"""
	k = str(khach_dang_co or "").strip()
	return bool(cu) and bool(k) and not la_gop(k)


def giu_ten_dong(rows, ten_cu):
	"""Gắn tên dòng món cũ cho dòng món mới cùng vị trí. Phép thuần.

	v619 (anh Việt chọn 28/10/2026). Nhịp đồng bộ Pancake 30 phút một lần dựng
	lại bảng món của hoá đơn nháp. Dòng dựng lại mang tên mới, nên lịch sử sửa
	của ERPNext coi là xoá hết dòng cũ rồi thêm dòng mới và chụp lại TOÀN BỘ cả
	hai bên, dù món y hệt: đo trên site 111 trên 111 lần dựng lại có nội dung
	món không đổi, lịch sử hoá đơn bán phình hơn 1 GB dữ liệu thô.

	Giữ tên dòng cũ theo vị trí thì ERPNext cập nhật đúng dòng đó: món không đổi
	thì lịch sử không ghi gì, món đổi thì chỉ ghi trường đổi. Nội dung hoá đơn
	sau khi lưu y hệt cách cũ, vì dòng được ghi lại toàn bộ từ dữ liệu mới. Dòng
	thừa của bản mới thì lấy tên mới; dòng thừa của bản cũ thì ERPNext xoá như
	trước. Dòng đã mang sẵn tên thì để nguyên.
	"""
	ten_cu = [t for t in (ten_cu or []) if t]
	ra = []
	for i, r in enumerate(rows or []):
		if i < len(ten_cu) and isinstance(r, dict) and not r.get("name"):
			r = dict(r, name=ten_cu[i])
		ra.append(r)
	return ra


def to_nhap_da_huy_cua_don(pid, ngay):
	"""Tờ nháp người đã bấm Huỷ của đúng đơn này, đúng ngày này. Không có thì None.

	Huỷ tờ nháp phải nhả mã đơn ra (khoá duy nhất, xem chung_tu.danh_dau_huy),
	nên phép tìm theo mã đơn không thấy tờ đó. Trước 01/01/2027 nhịp đồng bộ vì
	vậy lập ngay một tờ nháp mới cho đơn vừa huỷ, tờ mới lại ghi sổ và xuất hoá
	đơn cuối ngày. Huỷ là quyết định của người, máy không lập lại.

	Chỉ tính tờ CÙNG NGÀY: đơn dời sang ngày giao khác thì ngày mới vẫn lập hoá
	đơn như thường. Huỷ nhầm thì kế toán bấm Gỡ dấu huỷ, tờ cũ nhận lại mã đơn.

	"Cùng ngày" xét cả ngày hoá đơn lẫn ngày bán gốc (vgb_ngay_ban): kế toán đổi
	ngày hoá đơn rồi mới huỷ thì ngày giao của đơn nằm ở ô ngày bán gốc (Codex
	#1399). Không chỉ xét ngày gốc: đơn dời ngày sau đó thì nhịp đồng bộ chỉ
	đẩy ngày hoá đơn, ngày gốc vẫn là ngày cũ.
	"""
	if not pid:
		return None
	from vagabond.ngay_ban import TRUONG

	for o in ("posting_date", TRUONG):
		ten = frappe.db.get_value("Sales Invoice",
			{"vgb_ma_pancake_huy": pid, "vgb_huy": 1, "docstatus": 0, o: ngay}, "name")
		if ten:
			return ten
	return None


def _upsert_hoa_don(o, ngay, cong_ty, khach):
	"""Mot don Pancake = mot Sales Invoice nhap. Tra (trang_thai, ghi_chu)."""
	from vagabond import so_don_erp_thuan

	pid = str(o.get("id") or "")
	did = str(o.get("display_id") or o.get("id") or "")
	# To DA HUY GHI SO that (docstatus 2) thi dung lai o day, du no co mang
	# danh dau huy mem hay khong.
	#
	# Vi sao phai xet rieng: doan tim ben duoi co dieu kien vgb_huy 0, nen
	# mot to vua bi huy ghi so hang loat la coi nhu khong ton tai, va nhip
	# dong bo sau se dung LAI mot to moi cho cung ma don. To moi do lai ghi
	# so cuoi ngay va XUAT HOA DON DIEN TU lan nua. Ngay 13/08/2026 huy 135
	# to (103 trieu) vi chung da xuat hoa don ben Fabi, anh Viet phai vao
	# m-invoice huy tay tung to; de ho cua nay la lam lai dung viec do.
	#
	# Huy ghi so la quyet dinh co chu y cua nguoi, may khong duoc lang le
	# dung lai.
	da_huy = frappe.db.get_value(
		"Sales Invoice",
		{"custom_pancake_id": pid, "docstatus": 2},
		["name"],
	)
	if da_huy:
		return "da_huy_si", da_huy

	# vgb_huy: 0 la bat buoc. Danh dau huy da nha ma Pancake ra roi nen bo
	# loc nay gan nhu khong bao gio dinh, nhung neu co mot to nao con giu ma
	# (danh dau tay, du lieu cu) thi lan dong bo sau se lay chinh no ra dung
	# lai - don thanh ra khong bao gio vao doanh thu ma khong ai bao loi.
	cu = frappe.db.get_value(
		"Sales Invoice",
		{"custom_pancake_id": pid, "vgb_huy": 0},
		["name", "docstatus"],
		as_dict=True,
	)
	if cu and cu.docstatus == 1:
		return "da_chot", cu.name
	if cu and cu.docstatus == 2:
		return "da_huy_si", cu.name
	if not cu:
		da_huy = to_nhap_da_huy_cua_don(pid, ngay)
		if da_huy:
			return "da_huy_si", da_huy

	rows, thieu = _dong_hang(o)
	if thieu:
		return "thieu_ma", "Đơn %s thiếu mã: %s" % (did, ", ".join(sorted(set(thieu))))
	if not rows:
		return "rong", did

	from vagabond.zalo_kich_ban import so_tren_don_pancake

	ten_khach = (o.get("bill_full_name") or "").strip()
	sdt = (o.get("bill_phone_number") or "").strip()
	giam_don = flt(o.get("total_discount") or o.get("discount") or 0)
	lech_pk = _lech_pancake(o, rows, giam_don)

	ten_dong_cu = []
	if cu:
		si = frappe.get_doc("Sales Invoice", cu.name)
		# Nhớ tên dòng món cũ để dòng dựng lại dùng lại (xem giu_ten_dong).
		ten_dong_cu = [d.name for d in (si.get("items") or [])]
		si.items = []
		# Phai xoa lich thanh toan cu truoc khi doi ngay. Bang payment_schedule
		# van giu han thanh toan cua ngay dong bo truoc; khach doi ngay giao
		# trong Pancake thi lan dong bo sau day posting_date sang ngay moi, con
		# lich cu o lai ngay cu, ERPNext so hai ngay roi nem "Due Date cannot be
		# before posting date" va CHAN LUON - don do im lang khong bao gio ve.
		# Bat duoc 11/08/2026: cu 15 phut mot ban ghi Error Log "ban_hang: don
		# None" tu 10h32, la don doi ngay giao tu 10/08 sang 11/08.
		si.payment_schedule = []
	else:
		si = frappe.new_doc("Sales Invoice")

	# Gan dung nguoi mua thay vi do het vao gio chung (anh Viet 12/08/2026).
	#
	# Truoc day moi don Pancake deu mang khach "Khach le Online", ten va so
	# dien thoai that chi nam trong o ghi chu. Khach mua ca nam khong tich
	# duoc diem nao, con nhan vien muon gan dung nguoi thi phai go tay lai.
	#
	# KHONG de len khach sales da sua tay: chi dien khi hoa don con dang
	# mang gio chung. Va khong bao gio de chuoi dong bo dung lai vi mot so
	# dien thoai la lung - khach_cho_don nuot loi va tra rong.
	khach_don = khach
	from vagabond.khach_hang import la_khach_gop

	# DON DA MANG KHACH THAT THI GIU NGUYEN, KHONG GAN LAI, KHONG DAT VE GIO.
	#
	# Loi cu (13/08 den 03/09/2026): khoi `if` duoi day chi chay khi don MOI
	# hoac dang mang gio chung. Don da co khach that (may gan tu nhip truoc,
	# hay sales chon tay) thi khoi nay bi bo qua, `khach_don` van la gio
	# chung mac dinh, va `si.update` ben duoi DAT LAI customer thanh "Khach
	# le Online". Nghia la: nhip dau gan dung nguoi, nhip sau 30 phut xoa
	# di. Bat duoc tu don 92862 ngay 01/09: 18:32 gan KL028403 dung so dien
	# thoai, 19:00 nhip dong bo doi ve Khach le Online, 23:32 vet cuoi ngay
	# chan "ban cong no phai chon khach", Loan Anh phai chon tay lai dung
	# nguoi may da tim ra.
	if giu_khach_cua_don(cu, si.get("customer"), la_khach_gop):
		khach_don = si.get("customer")
	else:
		try:
			from vagabond import nhap_khach

			m = nhap_khach.khach_cho_don(sdt, ten_khach, "Pancake")
			if m:
				khach_don = m
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: gan khach cho don Pancake")

	# DOI KHACH THI PHAI XOA LIEN HE VA DIA CHI CUA KHACH CU.
	#
	# ERPNext kiem "Contact Person does not belong to the {party}" moi lan
	# luu. Hoa don cu mang lien he cua "Khach le Online"; doi customer sang
	# khach that ma giu nguyen o lien he thi ERPNext chan, va vi chan o buoc
	# save nen CA DON DO KHONG DONG BO DUOC NUA.
	#
	# Bat duoc 13/08/2026 luc nghiem thu: nhip dong bo bao "tao_moi 0,
	# cap_nhat 0" va Error Log day 400 dong tu trua. Loi nay den tu chinh
	# viec gan dung nguoi mua lam hom 12/08, khong phai tu ban vua deploy.
	#
	# Xoa trong bon o de ERPNext tu lay lai theo khach moi. Khong tu dien
	# lien he moi o day: khach_cho_don da tao Contact roi, ERPNext se keo
	# lien he chinh cua khach do khi luu.
	if (si.get("customer") or "") != khach_don:
		# KHONG dat ten bien vong lap la "o": "o" chinh la don hang Pancake,
		# tham so cua ham nay. Dat trung ten thi sau vong lap "o" thanh mot
		# chuoi, va loi chi bung ra o cho khac han - _doan_thanh_toan(o) nem
		# "'str' object has no attribute 'get'" (bat duoc 13/08/2026 ngay
		# trong lan nghiem thu ban va).
		for truong_xoa in (
			"contact_person", "contact_display", "contact_mobile", "contact_email",
			# Dia chi cung bi kiem cung mot cho (validate_party_address_and_contact),
			# nen xoa luon. Dia chi giao cua don online nam trong ghi chu va
			# ben Van Don chu khong nam o o nay, khong mat gi.
			"customer_address", "address_display",
		):
			si.set(truong_xoa, None)

	si.update(
		{
			"company": cong_ty,
			"customer": khach_don,
			"posting_date": str(ngay),
			"set_posting_time": 1,
			"due_date": str(ngay),
			"update_stock": 0,
			"custom_pancake_id": pid,
			"custom_pancake_display_id": did,
			"custom_nguon": "Pancake",
			"apply_discount_on": "Grand Total",
			# GIU LAI phan giam gia den tu diem thanh vien.
			#
			# Dong nay truoc day ghi de discount_amount VO DIEU KIEN, va nhip
			# dong bo dong vao MOI hoa don con nhap, khoang 30 phut mot lan.
			# Nghia la: thu ngan tru diem cho khach xong, khach ve, 30 phut sau
			# may keo don tu Pancake roi dat lai discount_amount bang con so
			# Pancake bao. Giam gia tu diem bien mat, nhung but tru diem trong
			# so `Vagabond So Diem` thi van con - khach mat diem ma khong duoc
			# giam dong nao, va KHONG CO THONG BAO LOI NAO CA.
			#
			# Cung mot luat voi phuong thuc thanh toan va ban dich Gemini:
			# may khong de len chu nguoi that (anh Viet chot 15/08/2026).
			"discount_amount": giam_don + _giam_rieng(si),
			# Chenh lech giua ban tinh cua minh va tong don ben Pancake. Bang
			# 0 la khop. Khac 0 la co mot loai gia hoac giam gia ma minh chua
			# hieu - man Doanh so ve dai bang do de ke toan dung ghi so.
			"vgb_lech_pancake": lech_pk,
			"remarks": "%s #%s - %s%s" % ("Đơn" if so_don_erp_thuan.la_ma(did) else "Pancake", did, ten_khach or "Khách lẻ", " - " + sdt if sdt else ""),
			# v803: khách chỉ cho số người được tặng (anh Việt 13/12/2026) thì
			# tin cảm ơn báo điểm không gửi số này (zalo_kich_ban._gia_tri_sau_mua).
			"vgb_so_tren_don": so_tren_don_pancake(o),
		}
	)
	# MAY KHONG DE LEN CHU NGUOI THAT (anh Viet chot 15/08/2026).
	#
	# Truoc day dong nay ghi de vo dieu kien moi nhip dong bo. It hai vi may
	# gan nhu luon doan ra rong. Nay may doc duoc lich su giao dich nen doan
	# ra that, va cu 30 phut mot lan se de len lua chon tay cua sales neu
	# khong chan. Cung mot luat voi ban dich Gemini khong de len chu nguoi go.
	pt_tt, ghi_tt = _doan_thanh_toan(o)
	# v638: đơn đặt bánh trên web khách đã trả ĐỦ online (chuyển khoản SePay
	# khớp, hoặc thẻ OnePay của tiệm): phương thức lấy từ bản ghi đơn web. Thẻ
	# OnePay của tiệm không có trong payment_purchase_histories của Pancake nên
	# không đoán được từ đơn.
	# v645 (anh Việt 08/11/2026, HDB-26-11-01090, HDB-26-11-01108): bản ghi đơn
	# web là nguồn gốc của tiền (IPN OnePay, sao kê SePay) nên đi TRƯỚC phép
	# đoán từ ô tiền Pancake. Trước đây chỉ hỏi bản ghi khi phép đoán rỗng; nhưng
	# Pancake đã tự xếp khoản thẻ vào ô cash nên phép đoán ra "Tiền mặt" và hoá
	# đơn thẻ ghi sổ thành tiền mặt.
	pt_web, ma_web = _pt_don_web(pid, did, flt(o.get("total_price_after_sub_discount")))
	if pt_web:
		if pt_web != pt_tt and ghi_tt:
			ghi_tt = "Web đã thu online qua %s. %s" % (pt_web, ghi_tt)
		pt_tt = pt_web
	_dien_the_pancake(si, o, pt_tt)
	if pt_tt and frappe.db.exists("Mode of Payment", pt_tt):
		cu = (si.get("vgb_pt_thanh_toan") or "").strip()
		do_may = cint(si.get("vgb_pt_do_may") or 0)
		if cu != "Hàng tặng" and (not cu or do_may):
			si.vgb_pt_thanh_toan = pt_tt
			si.vgb_pt_do_may = 1
			if ma_web and not (si.get("vgb_ma_tham_chieu") or "").strip():
				si.vgb_ma_tham_chieu = ma_web
	elif not (si.get("vgb_pt_thanh_toan") or "").strip():
		si.vgb_pt_do_may = 0
	from vagabond import hang_tang, hang_tang_don
	from vagabond import thanh_toan_nhieu as ttn

	tang = hang_tang_don.cho_hoa_don(o, si.get("vgb_pt_thanh_toan"), cint(si.get("vgb_pt_do_may")), bool(si.get(ttn.BANG)))
	if tang:
		# v1297: Sales đã đánh dấu Hàng tặng lúc lên đơn. Chỉ điền phương thức và lý do; giá, Chờ duyệt do hang_tang lo khi lưu.
		si.update(dict(tang, vgb_pt_thanh_toan=hang_tang.PT_TANG, vgb_pt_do_may=0))
	# Bang cac dong thanh toan cho don tra bang nhieu duong. Chi dien khi
	# bang dang TRONG hoac cac dong hien co deu do may dien: nguoi da go tay
	# thi may khong dung vao, cung mot luat voi o phuong thuc o tren.
	try:
		_dien_dong_thanh_toan(si, o)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: dien dong thanh toan")
	# Co "nghi cong no" chi de sales ra lai, khong bao gio tu ghi phuong thuc.
	si.vgb_nghi_cong_no = nghi_cong_no(o)
	if ghi_tt:
		si.vgb_ghi_chu_doi_soat = ghi_tt
	# Nguoi mua tren hoa don VAT. Dong bo chay lai KHONG duoc de len thong tin
	# sales da sua tay: chi dien khi o ten dang trong hoac dang la gia tri mac
	# dinh.
	#
	# Cai ve khong co ma so thue la bai hoc cua don 91476 (12/08/2026): luc
	# don ve thi ghi chu "De in" ben Pancake chua co gi, sales dien thong tin
	# xuat hoa don SAU do. Truoc day may chi doc ghi chu dung mot lan luc tao
	# phieu nen thong tin dien sau khong bao gio ve, hoa don thieu ma so thue
	# va dia chi. Nay lan dong bo nao cung doc lai chung nao ten con trong
	# hoac con la cau mac dinh (don 91476 dung la ca nay).
	#
	# v595 (Loan Anh bao 15/10/2026, to HDB-26-10-02615): dieu kien cu "hoac
	# CHUA CO MA SO THUE" da de len nguoi mua "Khong co MST Viet Nam" (cong
	# doan, cong ty nuoc ngoai). Sales luu ten COCO INVESTMENTS PTE. LTD
	# khong ma so thue; 22:32 nhip dong bo doc lai ghi chu khong ra gi, tra
	# ve cau mac dinh va DE LEN ten; 23:00 ten da la mac dinh nen xoa not dia
	# chi va email; 23:07 hoa don xuat "Ban cho nguoi tieu dung". Nay luat
	# gom vao MOT ham thuan `gop_nguoi_mua_dong_bo`: ten that da co thi may
	# khong dung vao ten, ma so thue, dia chi, chi bu o email con trong.
	cu_xhd = {k: si.get(k) for k in TRUONG_XHD}
	if nguoi_mua_con_trong(cu_xhd):
		doi = gop_nguoi_mua_dong_bo(cu_xhd, moi=_thong_tin_xhd(o, did))
	elif not (cu_xhd.get("vgb_xhd_email") or "").strip():
		doi = gop_nguoi_mua_dong_bo(cu_xhd, mail=_tach_email(_text_don(o)))
	else:
		doi = {}
	for truong, gt in doi.items():
		si.set(truong, gt)
	for r in giu_ten_dong(rows, ten_dong_cu):
		si.append("items", r)
	si.flags.ignore_permissions = True
	si.save()
	if not cu:
		_bu_dong_thanh_toan(si, o)
	return ("tao_moi" if not cu else "cap_nhat"), si.name


@frappe.whitelist()
def dong_bo_doanh_so(ngay=None):
	"""Keo don Pancake giao thanh cong cua mot ngay ve thanh SI nhap."""
	_kiem_quyen_ban()
	return _dong_bo_doanh_so(ngay)


def _loi_pancake_nguoi_doc(e):
	"""Doi mot ngoai le cua thu vien mang thanh mot cau Sales doc duoc.

	Va GIAU KHOA. Thong diep goc cua thu vien mang cong nguyen ca duong dan,
	trong do co khoa API - ngay 26/08/2026 Sales chup duoc mot man hinh co
	khoa cua tiem hien chu to o giua.
	"""
	chuoi = giau_khoa(e)
	if "403" in chuoi or "Forbidden" in chuoi:
		return (
			"Sổ đơn đang từ chối lượt gọi (mã 403). Thường là do gọi quá dày, "
			"đợi vài phút là hết. Nếu vài tiếng vẫn vậy thì báo quản trị hệ thống."
		)
	if "401" in chuoi or "Unauthorized" in chuoi:
		return "Sổ đơn cũ không nhận khoá. Báo quản trị hệ thống."
	if "429" in chuoi:
		return "Sổ đơn chặn vì gọi quá dày (mã 429). Đợi vài phút rồi thử lại."
	for m in ("500", "502", "503", "504"):
		if m in chuoi:
			return "Máy chủ sổ đơn cũ đang trục trặc (mã %s). Lát nữa thử lại." % m
	return "Chưa kéo được đơn từ sổ đơn: %s" % chuoi[:120]


def _dong_bo_doanh_so(ngay=None, im_lang=False, don_san=None):
	"""Than that cua viec dong bo. KHONG whitelist va khong nhan co tu ngoai.

	Truoc day co "im lang" duoc dat thang lam tham so cua ham whitelist.
	Frappe anh xa moi khoa trong form_dict trung ten tham so vao ham, ke ca
	ten bat dau bang gach duoi - nghia la bat ky ai co quyen ban hang cung
	mo duoc URL kem co do de TAT KHOA. Hai tab nhu vay chay song song la
	quay lai dung vu 07/08: don 91475 sinh hai hoa don. Nen co dieu khien
	phai nam o ham noi bo, ngoai tam voi cua URL.

	don_san: [(đơn, ngày giao)] do soat_tu_don chọn đích danh (v1401). Khi đó không kéo cả ngày, chỉ lập đúng các
	đơn đó, cùng khoá và cùng luật không trùng, không dựng lại tờ đã huỷ.
	"""
	ngay = getdate(ngay or nowdate())
	c = cfg()
	k = key(c, "pancake_api_key")
	if not k and don_san is None:
		frappe.throw("Chưa đọc được sổ đơn cũ vì thiếu khoá trong Cài đặt. Báo quản trị hệ thống.")

	khoa = _khoa_dong_bo(im_lang=im_lang)
	if khoa is None:
		return {"bo_qua": "Đang có việc khác chạm vào hoá đơn, để nhịp sau."}
	# Co cho hook kiem_truoc_khi_luu biet day la MAY dong bo chu khong phai
	# nguoi bam. Don Pancake ve truoc khi biet khach tra kieu gi, chan phuong
	# thuc o day la ca nhip dong bo nem loi va khong con don nao ve he.
	# Dat tren frappe.local chu khong phai frappe.flags: local tu sach sau
	# moi request, con flags thi nguoi ta hay quen tra ve.
	frappe.local.vgb_dong_bo = True
	try:
		dons = []
		if don_san is None:
			dau, cuoi = _khoang_unix(ngay)
			dons = _keo_don(c, k, "estimate_delivery_date", dau, cuoi)
			dons = [o for o in dons if o.get("status") in TT_DOANH_SO]

		# Pancake tra ve trung mot don thi cung khong duoc tao hai hoa don.
		da_thay, sach = set(), []
		for o in dons:
			ma = str(o.get("id") or o.get("display_id") or "")
			if ma and ma in da_thay:
				continue
			da_thay.add(ma)
			sach.append(o)
		dons = [(o, ngay) for o in sach]
		if don_san is not None:
			dons = list(don_san)
		elif str(ngay) == nowdate():
			dons += _don_giao_tre(ngay)

		cong_ty = _cong_ty()
		khach = _khach_le()
		# da_huy dem rieng chu khong im lang bo qua: don bien mat khoi doanh
		# thu ma khong ai biet vi sao chinh la kieu loi da lam 149 don nam
		# nhap nua thang hoi dau thang 8. Dem duoc thi man hinh con noi ra.
		kq = {"tao_moi": 0, "cap_nhat": 0, "da_chot": 0, "da_huy": 0, "loi": []}
		for o, ngay_don in dons:
			try:
				tt, ghi_chu = _upsert_hoa_don(o, ngay_don, cong_ty, khach)
				if tt in ("tao_moi", "cap_nhat", "da_chot"):
					kq[tt] += 1
				elif tt == "da_huy_si":
					kq["da_huy"] += 1
				elif tt == "thieu_ma":
					kq["loi"].append(ghi_chu)
				# Ghi that sau tung don: lan chay sau (hay lan chay song song)
				# nhin thay ngay hoa don vua tao, khoi tao trung.
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				ma_don = o.get("display_id") or o.get("id")
				vet = frappe.get_traceback()
				frappe.log_error(vet, "ban_hang: don %s" % ma_don)
				kq["loi"].append("Đơn %s chưa lập được hoá đơn: %s" % (ma_don, _cau_loi_cuoi(vet) or "báo quản trị hệ thống"))
		frappe.db.commit()
	finally:
		_mo_khoa_dong_bo(khoa)
		# Tra co ve NGAY trong finally: de sot thi phan con lai cua request
		# nay van duoc mien kiem, ma request do co the la nguoi that dang
		# bam nut Dong bo roi sua don ngay sau do.
		frappe.local.vgb_dong_bo = False
	if don_san is not None:
		return kq
	cache_set("bh_loi_%s" % ngay, json.dumps(kq["loi"]), 6 * 3600)
	cache_set("bh_luc_%s" % ngay, str(now_datetime())[:16], 6 * 3600)
	kq["so_don_pancake"] = len(dons)
	return kq


# Đơn số cũ giao trước ngày này mà chưa có hoá đơn: anh Việt quyết từng đơn, máy không tự lập.
NGAY_TU_LAP_DON_CU = "2027-01-01"
SO_NGAY_GIAO_TRE = 60


def _don_giao_tre(ngay, chi=None):
	"""[(đơn, ngày giao)] đơn trong sổ đơn ERP đã giao TRƯỚC hôm nay mà chưa từng có hoá đơn (v1350).

	Nhịp đồng bộ chỉ đọc đơn giao đúng hôm nay và đã bấm Đã giao. Sales bấm trễ sang hôm sau là đơn không bao giờ thành hoá đơn:
	quý 4/2026 sót 28 đơn khách đã trả tiền. Hoá đơn nháp mang ngày giao, rồi đi đường tự ghi sổ đơn hôm trước có sẵn
	(tu_keo_don_hom_truoc, anh Việt chọn 28/12/2026), không mở đường ghi sổ mới.

	Tờ người đã huỷ thì máy không dựng lại, cùng luật với nhịp đồng bộ (to_nhap_da_huy_cua_don).
	chi: danh sách mã đơn của ca kiểm."""
	from vagabond import cua_don

	if chi is None and getattr(frappe.flags, "vagabond_kiem_that", False):
		return []
	dk, gt = "", {"tt": tuple(TT_DOANH_SO), "den": str(ngay), "tu": str(add_days(ngay, -SO_NGAY_GIAO_TRE)), "cu": NGAY_TU_LAP_DON_CU}
	if chi is not None:
		dk, gt["chi"] = " and d.name in %(chi)s", tuple(chi) or ("",)
	# Đang chép đơn cũ thì bản chép chưa phải bản đúng, để sau bàn giao.
	so_cu = "0=1" if cua_don.doc_pancake() else "d.giao_luc >= %(cu)s"
	ten = frappe.db.sql("""select d.name, date(d.giao_luc) from `tabVagabond So Don` d
		where d.trang_thai in %(tt)s and d.giao_luc >= %(tu)s and d.giao_luc < %(den)s and (d.name like 'VGB%%' or """ + so_cu + """)""" + dk + """
		and not exists (select 1 from `tabSales Invoice` i where i.custom_pancake_id = d.name)
		and not exists (select 1 from `tabSales Invoice` i where i.custom_pancake_display_id = d.name and not (ifnull(i.vgb_huy, 0) = 1 and i.docstatus = 0))
		order by d.giao_luc""", gt)
	return [(cua_don.doc(m), getdate(n)) for m, n in ten if not to_nhap_da_huy_cua_don(m, getdate(n))]


def _sepay_theo_don(shop_id, ma_dons, cong_ty=None, nem=False):
	"""Tien SePay da nhan cho tung don, doc mot lan cho ca bang doanh so.

	Noi dung chuyen khoan do Pancake sinh ra co doan S<shop>O<so don>T, day
	la mach de rang buoc mot giao dich vao dung mot don. Man chi tiet don da
	doi soat kieu nay tu truoc (Server Script "VGB - Giao dich SePay cua
	don"), nhung danh sach thi khong, nen chi "SePay" ngoai danh sach chi
	sang khi ai do go tay ma tham chieu - ma voi Chuyen khoan thi truong do
	von de trong. Ket qua: don da nhan du tien van trong nhu chua nhan
	(chi Dung bao ngay 07/08/2026 voi don 91480).

	Gom mot cau truy van cho ca ngay thay vi hoi tung don, vi mot ngay co
	sau muoi may don.
	"""
	# Truoc 13/08/2026 cho nay loc "chi nhan ma TOAN CHU SO", nen moi don tu
	# website mang ma WOOxxxx bi loai thang tu dau va KHONG BAO GIO tu khop
	# duoc, du tien da ve. Bat duoc tu don WOO2749 (1.635.000 d): giao dich
	# ACC-BTN-2026-01971 co that, noi dung
	#   "... S67355O91498T1212515039 WOO2749 0707337039 ..."
	# Mach S<shop>O<so>T mang ID NOI BO 91498, con ma hien thi WOO2749 nam
	# rieng mot tu phia sau. Nay do CA HAI duong.
	ma_dons = [str(m).strip() for m in (ma_dons or []) if str(m or "").strip()]
	shop_id = str(shop_id or "").strip()
	if not (shop_id and ma_dons):
		return {}
	so = sorted({m for m in ma_dons if m.isdigit()})
	khac = sorted({m.upper() for m in ma_dons if not m.isdigit()})
	ve = []
	if so:
		ve.append("S%sO(%s)T" % (shop_id, "|".join(so)))
	for m in khac:
		# Chan hai dau bang ky tu khong phai chu so, de "WOO274" khong an
		# nham giao dich cua "WOO2749".
		# v965: mã đứng đầu hoặc cuối nội dung cũng là của đơn (mã QR chỉ ghi đúng mã đơn).
		ve.append("(^|[^0-9A-Za-z])%s([^0-9A-Za-z]|$)" % re.escape(m))
	mau = "(%s)" % "|".join(ve)
	# v1128: khoản không mang mã mà máy đã nối vào đơn ERP theo số tiền (noi_tien_don) cũng là tiền của đơn.
	from vagabond import cua_don, noi_tien_don

	don_erp = [m for m in so + khac if cua_don.la_ma(m)]
	try:
		gds = frappe.db.sql(
			"""select name, description, deposit, withdrawal, reference_number
			from `tabBank Transaction`
			where docstatus < 2 and description regexp %s""" +
			(" and bank_account in (select name from `tabBank Account` where company=%s)" if cong_ty is not None else ""),
			(mau, cong_ty) if cong_ty is not None else mau,
			as_dict=True,
		)
		if don_erp and noi_tien_don.co_o():
			gds = list(gds) + list(frappe.db.sql(
				"""select name, description, deposit, withdrawal, reference_number, vgb_don_noi
				from `tabBank Transaction` where docstatus < 2 and vgb_don_noi in %(ds)s""" +
				(" and bank_account in (select name from `tabBank Account` where company=%(ct)s)" if cong_ty is not None else ""),
				{"ds": tuple(don_erp), **({"ct": cong_ty} if cong_ty is not None else {})}, as_dict=True))
	except Exception:
		if nem:
			raise  # v1183: nơi gọi phải phân biệt "chưa đọc được" với "không có tiền"
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc giao dich SePay")
		return {}
	re_don = re.compile(r"S%sO(\d+)T" % re.escape(shop_id), re.IGNORECASE)
	re_khac = {
		m: re.compile(r"(?<![0-9A-Za-z])%s(?![0-9A-Za-z])" % re.escape(m), re.IGNORECASE)
		for m in khac
	}
	ra = {}

	def _cong(khoa, g):
		# `gd` la TEN dong sao ke. Thieu no thi khong cho nao trong he biet
		# dong nao da gach cho don nao, va phep chan mot giao dich tra hai
		# chung tu khong co gi de dua vao. Ben ma bill VGB da giu tu 24/08,
		# ben Pancake thi chua, nen mot lan chuyen khoan Pancake van co the
		# duoc tinh cho hai bill khac nhau.
		o = ra.setdefault(khoa, {"nhan": 0.0, "ma": "", "so_gd": 0, "gd": []})
		o["nhan"] += flt(g.get("deposit")) - flt(g.get("withdrawal"))
		o["so_gd"] += 1
		if g.get("name"):
			o["gd"].append(g["name"])
		if not o["ma"]:
			o["ma"] = (g.get("reference_number") or "").strip()

	for g in gds:
		if g.get("vgb_don_noi"):
			_cong(g["vgb_don_noi"], g)
			continue
		mo_ta = g.get("description") or ""
		# Mot giao dich chi duoc cong cho MOT don. Uu tien ma hien thi khong
		# phai so: don WOO co ca hai dau trong noi dung, cong ca hai la mot
		# giao dich duoc tinh hai lan.
		xong = False
		for m, rx in re_khac.items():
			if rx.search(mo_ta):
				_cong(m, g)
				xong = True
				break
		if xong:
			continue
		k = re_don.search(mo_ta)
		# Chi cong cho don DUOC HOI. Don WOO co mach S<shop>O<id noi bo>T
		# mang mot so KHAC ma hien thi, khong chan thi may de ra mot khoa
		# la lung khong ai tra cuu toi.
		if k and k.group(1) in set(so):
			_cong(k.group(1), g)
	return ra


# Ten khoa dung chung cho MOI viec cham vao hoa don Sales: dong bo Pancake
# (ca nut bam tay lan nhip 30 phut) va buoc ghi so cua chuoi cuoi ngay.
KHOA_DON_SALES = "vgb_don_sales"


def _khoa_dong_bo(cho=3, im_lang=False):
	"""Chi cho MOT viec cham vao hoa don Sales tai mot thoi diem.

	Ngay 07/08/2026 nut Dong bo bi bam hai lan cach nhau 2,3 giay. Hai yeu
	cau chay song song, chua ben nao commit nen ben nay khong nhin thay hoa
	don ben kia vua tao, the la don 91475 co hai hoa don HDB-2026-00893 va
	HDB-2026-00894. Kiem "da co hoa don chua" trong ma khong the chan duoc
	chuyen nay, phai chan tu ngoai.

	Dem 11/08/2026 lai dinh mot kieu khac: nhip dong bo 30 phut va chuoi
	cuoi ngay cung go cua luc 23:00, chuoi ghi so mot don trong khi dong bo
	dang giu ban cu cua chinh don do - ERPNext nem "has been modified after
	you have opened it" va bo qua don.

	Truoc day khoa bang bo nho dem. Nay doi sang khoa TEP cua he dieu hanh:
	tien trinh chet thi he dieu hanh tu tha khoa, con khoa bo nho dem chet
	giua chung se de lai chia khoa mo coi song 5 phut, chan sach moi duong
	dong bo trong 5 phut do ma khong ai hieu vi sao.

	Khoa tep KHONG tai nhap duoc: cung mot tien trinh xin hai lan la doi
	nhau den het gio. Nen tuyet doi khong duoc long hai khoi khoa vao nhau.

	Luu y: chinh filelock cua Frappe tu ghi mot dong Error Log truoc khi nem
	LockTimeoutError, tang tren khong ngan duoc. Nen "im_lang" chi la khong
	nem loi ra cho nguoi dung, chu Error Log van co mot dong.
	Tra ve mot ExitStack, dua thang cho _mo_khoa_dong_bo.
	"""
	pila = ExitStack()
	try:
		pila.enter_context(filelock(KHOA_DON_SALES, timeout=cho))
	except LockTimeoutError:
		pila.close()
		if im_lang:
			return None
		frappe.throw(
			"Máy đang đồng bộ dở đơn của ngày này. Anh chị chờ khoảng nửa phút "
			"rồi mở lại màn hình, đừng bấm thêm lần nữa."
		)
	except Exception:
		# Khong khoa duoc thi thoi, khong duoc vi the ma chan ca nghiep vu.
		frappe.log_error(frappe.get_traceback(), "ban_hang: khong lay duoc khoa don")
	return pila


def _mo_khoa_dong_bo(pila):
	if pila is None:
		return
	try:
		pila.close()
	except Exception:
		pass


@frappe.whitelist()
def bang_doanh_so(ngay=None):
	"""Du lieu cho man 'Doanh so ngay' cua app /bep.

	KHONG lay hoa don quay: cua hang nao thi cua hang do tu quan trong man
	Doanh thu Cua hang, khong gop chung dung (anh Viet nhac 10/08/2026).
	"""
	_kiem_quyen_doc_luu_don()
	ngay = getdate(ngay or nowdate())
	sis = frappe.db.get_all(
		"Sales Invoice",
		filters={
			"posting_date": ngay,
			"custom_pancake_id": ["!=", ""],
			"vgb_quay": ["in", ["", None]],
			# To DA HUY GHI SO khong con la bill cua ngay nua: no khong phai
			# doanh thu, khong phai viec phai lam, va bay ra chi lam Sales roi
			# mat (anh Viet 13/08/2026, sau lo 135 don keo nham). Van tra cuu
			# duoc tren Desk va trong bao cao Sua va huy hoa don.
			"docstatus": ["<", 2],
			"vgb_huy": 0,
		},
		fields=[
			"name",
			"docstatus",
			"grand_total",
			"remarks",
			# Ba o khach cho man danh sach va man chi tiet don Sales. Ten
			# that cua khach le nam trong remarks, con customer chi la giu
			# cho, nen phai co ca hai moi hien dung (anh Viet 01/09/2026).
			"customer",
			"customer_name",
			"vgb_khach_no",
			"custom_pancake_id",
			"custom_pancake_display_id",
			"custom_hddt_trang_thai",
			"custom_hddt_so",
			# #266: chip "Hoá đơn chờ xuất cho ngày ..." và "cần đối chiếu".
			"vgb_hddt_ngay_xuat",
			"vgb_hddt_cho_doi_chieu",
			"custom_nguon",
			"vgb_pt_thanh_toan",
			# Hai co do may dat: mot de biet phuong thuc la may doan hay
			# nguoi go, mot de day chip "Nghi cong no" cho sales ra lai.
			"vgb_pt_do_may",
			"vgb_nghi_cong_no",
			"vgb_ma_tham_chieu",
			"vgb_ghi_chu_doi_soat",
			"vgb_xhd_ten",
			"vgb_xhd_mst",
			"vgb_xhd_dia_chi",
			"vgb_xhd_email",
			# Con so ERPNext tu tinh khi dong hang mang gia goc khac gia ban.
			# Danh sach doc no de gan chip "Don co giam gia", khoi phai mo
			# tung don ra moi biet (anh Viet 24/08/2026).
			"vgb_lech_pancake",
			# v550: chip và chip lọc trạng thái kho (Đã trừ kho, Chưa trừ kho,
			# Đã trừ một phần, Đã trừ bù). Máy chủ tính khoá tt_kho, xem
			# tru_kho_bu.trang_thai_kho; màn hình không tự suy.
			"update_stock", "vgb_tru_kho_ban", "vgb_chua_tru_kho", "vgb_tru_bu",
		],
		order_by="custom_pancake_display_id",
	)
	loi = json.loads(cache_get("bh_loi_%s" % ngay) or "[]")
	hd_cty = {
		r.ma_don: r
		for r in frappe.db.get_all(
			"Vagabond Hoa Don",
			fields=["ma_don", "ten_cong_ty", "tinh_trang"],
			filters={"ma_don": ["in", [s.custom_pancake_display_id for s in sis] or [""]]},
		)
	}
	# Doi soat SePay ngay tren danh sach: don nao da vao tien thi thay lien,
	# khong phai mo tung don ra xem.
	tien_sepay = _sepay_theo_don(cfg().pancake_shop_id, [s.custom_pancake_display_id for s in sis])

	# Dem don trung: mot don Pancake ma co hai hoa don la co chuyen.
	dem = {}
	for s in sis:
		dem[s.custom_pancake_id] = dem.get(s.custom_pancake_id, 0) + 1
	# Ma tham chieu trung trong cung mot ngay: khong chan luc nhap nua nhung
	# van chi ra de ke toan soat lai.
	ma_trung = _ma_trung_trong_ngay(ngay, [s.vgb_ma_tham_chieu for s in sis])

	_gan_can_ck(sis)
	for s in sis:
		s["can_hddt"] = 1 if s.custom_pancake_display_id in hd_cty else 0
		s["trung"] = 1 if dem.get(s.custom_pancake_id, 0) > 1 else 0
		g = tien_sepay.get(str(s.custom_pancake_display_id or ""))
		s["sepay_nhan"] = int(g["nhan"]) if g else 0
		s["sepay_ma"] = (g or {}).get("ma") or ""
		s["sepay_du"] = 1 if g and g["nhan"] >= _can_ck(s) - 1 else 0
	# Tong phan giam TREN DONG HANG cua tung don. Doc mot luot cho ca ngay
	# thay vi mo tung don: mot cau truy van thay vi vai chuc.
	gan_khach_vao_dong(sis)
	_gan_giam_dong(sis)
	# Cung mot phep voi man tinh tien cua cac diem ban: chip "Khong ghi so
	# duoc" phai noi CUNG MOT CAU o moi man (anh Viet 27/08/2026).
	_gan_ly_do_treo(sis)
	from vagabond.tru_kho_bu import gan_trang_thai
	gan_trang_thai(sis)

	return {
		"ngay": str(ngay),
		"dong_bo_luc": cache_get("bh_luc_%s" % ngay) or "",
		"rows": sis,
		"loi": loi,
		"tong_nhap": sum(s.grand_total for s in sis if s.docstatus == 0),
		"tong_chot": sum(s.grand_total for s in sis if s.docstatus == 1),
		"so_don_trung": len([1 for v in dem.values() if v > 1]),
		"ly_do_treo": dict(ghi_so_dieu_kien.LY_DO),
	}


def _gan_giam_dong(sis):
	"""Gan `giam_dong` cho tung hoa don: tong tien giam tren cac dong hang.

	Anh Viet 24/08/2026 muon NHIN RA don nao la don giam gia cho khach ngay
	tren danh sach. Con so nay la chenh lech giua gia goc va gia ban, cong
	het cac dong, chu KHONG phai `discount_amount` cap don (do la khoan giam
	cho ca hoa don, mot thu khac).
	"""
	for s in sis:
		s["giam_dong"] = 0
	ten = [s.name for s in sis]
	if not ten:
		return
	try:
		dong = frappe.db.get_all(
			"Sales Invoice Item",
			filters={"parent": ["in", ten]},
			fields=["parent", "qty", "rate", "price_list_rate"],
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc giam gia tren dong")
		return
	gom = {}
	for d in dong:
		goc, ban = flt(d.get("price_list_rate")), flt(d.get("rate"))
		if goc > ban:
			gom[d["parent"]] = gom.get(d["parent"], 0.0) + (goc - ban) * flt(d.get("qty"))
	for s in sis:
		s["giam_dong"] = int(gom.get(s.name, 0))


@frappe.whitelist()
def chot_doanh_so(ngay=None):
	"""Submit ca loat SI nhap cua ngay. Loan Anh bam sau khi ra soat."""
	_kiem_quyen_ghi_so()
	ngay = getdate(ngay or nowdate())
	c = cfg()
	quay_bat = [q.strip().upper() for q in str(c.get("tu_ghi_so_quay") or "").replace(",", "\n").splitlines() if q.strip()]
	loc = {"posting_date": ngay, "docstatus": 0, "vgb_huy": 0, "vgb_tam_tinh": 0, "is_return": 0}
	ds = frappe.db.get_all("Sales Invoice", filters=dict(loc,
		custom_pancake_id=["!=", ""], vgb_quay=["in", ["", None]]), pluck="name")
	if quay_bat:
		ds += frappe.db.get_all("Sales Invoice", filters=dict(loc,
			vgb_quay=["in", quay_bat]), pluck="name")
	ds = list(dict.fromkeys(ds))
	sepay = _sepay_theo_don(
		cfg().pancake_shop_id,
		frappe.db.get_all(
			"Sales Invoice",
			filters={"name": ["in", ds or [""]]},
			pluck="custom_pancake_display_id",
		),
	)
	xong, hddt, loi = 0, 0, []
	for ten in ds:
		si = frappe.get_doc("Sales Invoice", ten)
		if ghi_so_dieu_kien.ly_do(si) in ("tang_cho_duyet", "tang_tu_choi"):
			continue
		nhan = si.custom_pancake_display_id or si.name
		_bo_chan_khi_het_ngay(si)
		try:
			_chuan_bi_ghi_so(si, sepay)
		except Exception as e:
			frappe.db.rollback()
			# Thieu phuong thuc hay ma tham chieu: bao ro don nao, khong ghi so.
			frappe.local.message_log = []
			loi.append("Đơn %s: %s" % (nhan, str(e)))
			continue
		try:
			si.flags.ignore_permissions = True
			si.submit()
			frappe.db.commit()
			xong += 1
		except Exception as e:
			frappe.db.rollback()
			frappe.local.message_log = []
			frappe.log_error(frappe.get_traceback(), "ban_hang chot: %s" % ten)
			loi.append("Đơn %s chưa ghi sổ: %s" % (nhan, giau_khoa(str(e))[:500]))
			continue
		da_xuat, bao = _tu_xuat_hddt(si.name)
		if da_xuat:
			hddt += 1
		elif bao:
			loi.append("Đơn %s ghi sổ xong nhưng chưa xuất được hoá đơn điện tử: %s" % (nhan, bao))
	frappe.db.commit()
	return {"da_chot": xong, "da_xuat_hddt": hddt, "loi": loi}


@frappe.whitelist()
def ds_don_trung(ngay=None):
	"""Tim don Pancake bi tao thanh hai hoa don tro len trong mot ngay.

	Cach chon phieu giu lai, theo thu tu:
	  1. Phieu da ghi so (docstatus 1) - so da vao so sach, khong dong den.
	  2. Phieu da co so hoa don dien tu - da phat hanh ra ngoai.
	  3. Phieu tao truoc (ma nho hon).
	Nhung phieu con lai chi go duoc khi con la nhap VA chua co hoa don dien
	tu. Neu ca hai phieu deu da ghi so thi may KHONG tu go, phai ke toan
	huy dung nghiep vu.
	"""
	_kiem_quyen_ban()
	ngay = getdate(ngay or nowdate())
	sis = frappe.db.get_all(
		"Sales Invoice",
		filters={
			"posting_date": ngay,
			"custom_pancake_id": ["!=", ""],
			"vgb_quay": ["in", ["", None]],
		},
		fields=[
			"name",
			"docstatus",
			"grand_total",
			"custom_pancake_id",
			"custom_pancake_display_id",
			"custom_hddt_so",
			"creation",
		],
		order_by="name",
	)
	nhom = {}
	for s in sis:
		nhom.setdefault(s.custom_pancake_id, []).append(s)

	ra = []
	for pid, ds in nhom.items():
		if len(ds) < 2:
			continue
		ds = sorted(ds, key=lambda x: (0 if x.docstatus == 1 else 1, 0 if x.custom_hddt_so else 1, x.name))
		giu = ds[0]
		go, ket = [], []
		for x in ds[1:]:
			if x.docstatus == 1:
				ket.append("%s đã ghi sổ rồi, phải nhờ kế toán huỷ đúng nghiệp vụ." % x.name)
			elif x.custom_hddt_so:
				ket.append("%s đã có hoá đơn điện tử số %s, không gỡ tự động được." % (x.name, x.custom_hddt_so))
			else:
				go.append(x.name)
		ra.append(
			{
				"don": ds[0].custom_pancake_display_id,
				"so_tien": ds[0].grand_total,
				"giu": giu.name,
				"go": go,
				"ket": ket,
			}
		)
	return {"ngay": str(ngay), "nhom": ra, "so_nhom": len(ra)}


@frappe.whitelist()
def go_don_trung(ngay=None):
	"""Go cac hoa don thua do dong bo tao trung.

	Truoc day ham nay xoa han phieu thua. Tu 11/08/2026 khong xoa nua ma
	danh dau da huy: phieu trung cung la chung tu, va chinh cai thoi quen
	"cai nay thua thi xoa cho gon" da lam mat 37 hoa don quay Tran Cao Van.
	Phieu thua nam lai thi cung khong hai ai - no bi loc khoi moi so lieu.
	"""
	_kiem_quyen_ban()
	kq = ds_don_trung(ngay)
	da_go, ket = [], []
	for n in kq["nhom"]:
		ket.extend(n["ket"])
		for ten in n["go"]:
			try:
				si = frappe.get_doc("Sales Invoice", ten)
				if cint(si.get("vgb_huy") or 0):
					continue
				chung_tu.danh_dau_huy(
					si, "Đơn trùng do đồng bộ, giữ phiếu %s" % n["giu"]
				)
				da_go.append(ten)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "ban_hang: go don trung %s" % ten)
				ket.append("%s không gỡ được, xem Error Log." % ten)
	frappe.db.commit()
	return {"da_go": da_go, "ket": ket}


def _nhom_trung(sis):
	"""Gom hoa don theo ma don Pancake, tra ve cac nhom co tu hai phieu."""
	nhom = {}
	for s in sis:
		nhom.setdefault(s.custom_pancake_id, []).append(s)
	ra = []
	for ds in nhom.values():
		if len(ds) < 2:
			continue
		ds = sorted(ds, key=lambda x: (0 if x.docstatus == 1 else 1, 0 if x.custom_hddt_so else 1, x.name))
		go, ket = [], []
		for x in ds[1:]:
			if x.docstatus == 1:
				ket.append("%s đã ghi sổ rồi, phải nhờ kế toán huỷ đúng nghiệp vụ." % x.name)
			elif x.custom_hddt_so:
				ket.append("%s đã có hoá đơn điện tử số %s, không gỡ tự động được." % (x.name, x.custom_hddt_so))
			else:
				go.append(x.name)
		ra.append(
			{
				"don": ds[0].custom_pancake_display_id,
				"ngay": str(ds[0].get("posting_date") or ""),
				"so_tien": ds[0].grand_total,
				"giu": ds[0].name,
				"go": go,
				"ket": ket,
			}
		)
	return ra


TRUONG_TRUNG = [
	"name",
	"docstatus",
	"posting_date",
	"grand_total",
	"custom_pancake_id",
	"custom_pancake_display_id",
	"custom_hddt_so",
]


@frappe.whitelist()
def ra_trung_toan_bo():
	"""Ra ca lich su, khong bo ngay nao. Chay truoc khi dat khoa duy nhat."""
	_kiem_quyen_ban()
	sis = frappe.db.get_all(
		"Sales Invoice",
		filters={"custom_pancake_id": ["!=", ""], "docstatus": ["<", 2]},
		fields=TRUONG_TRUNG,
		order_by="name",
		limit_page_length=0,
	)
	nhom = _nhom_trung(sis)
	return {"xet": len(sis), "nhom": nhom, "so_nhom": len(nhom)}


def ra_trung_hang_dem():
	"""2h sang: ra don trung ca lich su, co thi bao nhom Zalo.

	Khoa duy nhat duoi co so du lieu da chan tu goc roi, cai nay la luoi thu
	hai - de neu khoa bi go hay co duong nao lot thi van co nguoi biet.

	v604: anh Việt 18/10/2026 bỏ email, báo Zalo (tin "Đơn có hoá đơn trùng").
	Không nhóm nào nhận thì bao_hoac_ghi_loi để lại Error Log như thư cũ khi
	chưa khai email.
	"""
	try:
		frappe.set_user("Administrator")
		sis = frappe.db.get_all(
			"Sales Invoice",
			filters={"custom_pancake_id": ["!=", ""], "docstatus": ["<", 2]},
			fields=TRUONG_TRUNG,
			order_by="name",
			limit_page_length=0,
		)
		nhom = _nhom_trung(sis)
		if not nhom:
			return
		from vagabond import kenh_zalo

		dong = [
			"Đơn %s ngày %s (%s đ): giữ %s%s%s" % (
				n["don"], n["ngay"], _tien(n["so_tien"]), n["giu"],
				(", gỡ được " + ", ".join(n["go"])) if n["go"] else "",
				(" (" + "; ".join(n["ket"]) + ")") if n["ket"] else "",
			)
			for n in nhom
		]
		kenh_zalo.bao_hoac_ghi_loi(
			"canh_bao", "hoa_don",
			"%d đơn đang có hoá đơn trùng, doanh thu bị tính đôi" % len(nhom),
			kenh_zalo.cat_dong(dong) + [
				"Mở link bên dưới, chọn đúng ngày rồi bấm Rà và gỡ phiếu trùng."],
			link=frappe.utils.get_url("/doanh-so"),
			khoa="hd-trung:%s:%s" % (nowdate(), len(nhom)), ma_tin="hd_trung",
		)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang cron ra trung")


def kiem_truoc_khi_luu(doc, method=None):
	"""Hook validate Sales Invoice: chan sai NGAY LUC LUU, khong doi cuoi ngay.

	Anh Viet 13/08/2026: "em cai dat khong cho phep luu hoa don neu thieu
	phuong thuc thanh toan, thieu nguon don, va tao canh bao khi ma phuong
	thuc thanh toan khong khop voi nguon don de cac ban thao tac lai ngay
	luc ay, tranh canh sai sot".

	MOT NGOAI LE BAT BUOC: nhip dong bo Pancake tao hoa don TRUOC khi biet
	khach tra kieu gi - Pancake chua ghi nhan tien thi khong co phuong thuc
	nao de dien. Chan o day ma khong tru hao thi ca nhip dong bo nem loi,
	ket qua la KHONG CON DON NAO ve he, nang hon nhieu so voi cai loi dang
	muon chan. Nen nhip dong bo bat co vgb_dong_bo va di qua.

	Con lai deu bi chan: nhap tay, quay, va moi duong sua tren Desk.
	"""
	if getattr(frappe.local, "vgb_dong_bo", False):
		return
	if cint(doc.get("vgb_huy")):
		return
	# Hoa don khong phai doanh thu ban hang cua he (hoa don cu nhap tu Fabi,
	# hoa don ke toan lap tay) thi khong ep - chung khong co nguon don.
	la_don_he = bool(
		(doc.get("custom_pancake_id") or "").strip() or (doc.get("vgb_quay") or "").strip()
	)
	if not la_don_he:
		return

	nguon = (doc.get("custom_nguon") or "").strip()
	if xuat_khong_chan.ds_thieu(doc) is not None:
		# v1401: đang ghi sổ theo đường không chặn. Phương thức đã xét ở _chuan_bi_ghi_so.
		if not nguon:
			xuat_khong_chan.them(doc, "thieu_nguon")
		return
	if not nguon:
		frappe.throw(
			"Hoá đơn chưa chọn <b>nguồn đơn</b>. Vui lòng chọn nguồn rồi lưu lại, không thì cuối ngày máy không biết đối soát với sàn nào.",
			title="Thiếu nguồn đơn",
		)

	pt = (doc.get("vgb_pt_thanh_toan") or "").strip()
	from vagabond.dat_banh import la_hoa_don_tra_truoc

	if pt and la_hoa_don_tra_truoc(pt, [d.get("sales_order") for d in (doc.get("items") or [])]):
		# v630: hoá đơn ngày giao của phiếu đặt (dat_banh, thiết kế riêng)
		# mang "Trả trước" do MÁY đặt; phương thức này cố ý không hiện ở nguồn
		# nào (quay: 0, online: 0) nên phép so nguồn luôn chặn nhầm nó.
		return
	if pt in ("Công nợ", "Trả trước") and str(doc.get("custom_pancake_id") or "").startswith("BSI-"):
		from vagabond.banh_si import mien_so_nguon

		if mien_so_nguon(doc):
			# v630 bánh sỉ: hoá đơn ngày giao của đơn sỉ web (Công nợ hoặc Trả
			# trước, nguồn "Khách sỉ") do MÁY lập từ phiếu giao của đúng phiếu
			# đặt mang mã BSI; nguồn "Khách sỉ" ở quầy chỉ có Chuyển khoản, Tiền mặt.
			return
	if pt:
		try:
			hop_le = _pt_cho_nguon(nguon)
		except Exception:
			hop_le = []
		if hop_le and pt not in hop_le:
			frappe.throw(
				"Đơn nguồn <b>%s</b> không dùng phương thức <b>%s</b>. "
				"Chọn lại trong: %s." % (nguon, pt, ", ".join(hop_le)),
				title="Phương thức không khớp nguồn đơn",
			)
	elif not cint(doc.get("vgb_tam_tinh")):
		# Phieu TAM TINH la phieu giu mon, khach chua tra nen chua co phuong
		# thuc - do la dung. Con lai thieu phuong thuc la chan.
		frappe.throw(
			"Hoá đơn chưa chọn <b>phương thức thanh toán</b>. Vui lòng chọn rồi lưu lại, không thì cuối ngày đơn này không ghi sổ được.",
			title="Thiếu phương thức thanh toán",
		)


def chan_trung_ma_pancake(doc, method=None):
	"""Hook truoc khi luu Sales Invoice: mot ma don chi duoc mot hoa don.

	Khoa duy nhat duoi co so du lieu da chan tu goc, nhung khoa do nem loi
	SQL kho hieu. Cho nay chan som hon de nguoi dung doc duoc cau tieng Viet,
	va con chuan hoa o rong ve NULL cho khoa duy nhat khong dinh cac hoa don
	binh thuong (mot ngan hoa don deu de trong o nay thi chung khong duoc coi
	la trung nhau).
	"""
	ma = (doc.get("custom_pancake_id") or "").strip()
	if not ma:
		doc.custom_pancake_id = None
		return
	cu = frappe.db.get_value(
		"Sales Invoice",
		{"custom_pancake_id": ma, "name": ["!=", doc.name or ""], "docstatus": ["<", 2]},
		["name", "custom_pancake_display_id"],
		as_dict=True,
	)
	if cu:
		frappe.throw(
			"Đơn %s đã có hoá đơn %s rồi, không lập thêm hoá đơn thứ hai cho cùng một đơn."
			% (cu.custom_pancake_display_id or ma, cu.name),
			title="Trùng đơn",
		)


def dong_bo_doanh_so_tu_dong():
	"""Cron: tu keo doanh so hom nay, sales chi viec ra soat cuoi ngay.

	im_lang: chuoi cuoi ngay dang giu khoa thi bo qua nhip nay, khong ghi
	Error Log - do khong phai loi, 30 phut nua keo lai cung chua muon.
	"""
	try:
		frappe.set_user("Administrator")
		# Ca he dang nghi vi Pancake vua tu choi thi bo qua nhip nay. Goi vao
		# dung cai cua dang dong chi lam no dong lau hon.
		if pancake_nhip.con_nghi():
			return
		_dong_bo_doanh_so(nowdate(), im_lang=True)
		pancake_nhip.ghi_ok()
	except Exception as e:
		# KHONG NUOT NUA. Truoc 27/08/2026 cho nay chi ghi nhat ky, va suot
		# hai ngay 26-27/08 khong man hinh nao noi mot cau nao trong khi don
		# Pancake khong ve: 45 don ngay 25, 12 don ngay 26, 1 don ngay 27.
		# Anh Viet tuong du lieu bi mat. Nay ghi vao mot cho ma MOI MAN deu
		# doc duoc, xem vagabond/pancake_nhip.py.
		pancake_nhip.ghi_hong(_loi_pancake_nguoi_doc(e))
		frappe.log_error(giau_khoa(frappe.get_traceback()), "ban_hang cron")


@frappe.whitelist()
def luu_thanh_toan(si_name, pt=None, ma_tham_chieu=None, doi_pt=None):
	"""Sales luu phuong thuc thanh toan + ma tham chieu, chua ghi so."""
	_kiem_quyen_doc_luu_don()
	si = frappe.db.get_value(
		"Sales Invoice", si_name,
		["name", "custom_nguon", "docstatus", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu"],
		as_dict=True,
	)
	if not si:
		frappe.throw("Không có hoá đơn %s." % si_name)
	pt = _kiem_pt(pt, si.custom_nguon)
	# Man hinh khong gui ma thi GIU ma cu, khong xoa trang - xem
	# luat_thanh_toan.ma_can_ghi.
	ma_tham_chieu = luat_thanh_toan.ma_can_ghi(
		ma_tham_chieu, si.vgb_ma_tham_chieu, pt, si.vgb_pt_thanh_toan)
	# Luu nhap thi chua bat buoc, den luc ghi so moi bat.
	ma = _chuan_ma_tham_chieu(pt, ma_tham_chieu, bat_buoc=False)
	if pt == "Hàng tặng":
		# Document._save chạy validate trước khi cập nhật parent/child.
		# Không set_value bỏ qua chốt dòng tiền tay rồi để nhịp sau bị kẹt.
		doc = frappe.get_doc("Sales Invoice", si_name)
		if doc.docstatus != 0:
			frappe.throw("Hoá đơn đã ghi sổ, không chuyển sang Hàng tặng được.")
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		chon_pt_ca_don(doc, pt, doi_pt=cint(doi_pt))
		doc.vgb_ma_tham_chieu = ma
		_chan_tang_thieu(doc)
		doc.save(ignore_permissions=True)
	elif _la_so_du(pt) or (cint(doi_pt) and _co_dong_so_du(si_name)):
		# v607 Codex #493 vòng 4, 5: người dùng VỪA bấm chip phương thức trên
		# đơn đang tách số dư thì đi đường Document để hook bỏ bảng tách;
		# set_value bỏ qua validate, bảng cũ còn nguyên và lần lưu sau dựng
		# lại phép tách. Màn chỉ gửi kèm phương thức đang hiện thì giữ bảng.
		# Vòng 6: chọn "Số dư trả trước" cũng đi đường này để hook
		# `tra_truoc_khach.kiem_khi_luu` kiểm khách và số dư; set_value thì
		# đơn thành trả trước cả tờ, giữ chỗ cả tổng mà không ai kiểm. Dấu
		# chọn cả đơn vẫn chỉ theo `doi_pt`: đơn tách mà số dư là dòng lớn
		# nhất thì màn gửi kèm "Số dư trả trước" ở mỗi lần Lưu, không được
		# coi đó là chọn lại cho cả đơn.
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		doc = frappe.get_doc("Sales Invoice", si_name)
		if doc.docstatus != 0:
			frappe.throw("Hoá đơn đã ghi sổ, không đổi phương thức được nữa.")
		chon_pt_ca_don(doc, pt, doi_pt=cint(doi_pt))
		doc.vgb_ma_tham_chieu = ma
		doc.save(ignore_permissions=True)
	else:
		frappe.db.set_value(
			"Sales Invoice", si_name, {"vgb_pt_thanh_toan": pt, "vgb_ma_tham_chieu": ma, "vgb_pt_do_may": 0}
		)
		# set_value không chạy hook on_update: đơn Hàng tặng đổi sang cách trả khác thì đơn, link đổi theo ngay ở đây (Codex #1349).
		from vagabond import hang_tang

		hang_tang.khi_doi_cach_tra(frappe.get_doc("Sales Invoice", si_name))
	frappe.db.commit()
	return {"ok": 1, "pt": pt, "ma_tham_chieu": ma}


def _la_so_du(pt):
	"""Phương thức là "Số dư trả trước" (v607)."""
	from vagabond.tra_truoc_khach import PT_SO_DU

	return (pt or "").strip() == PT_SO_DU


def _co_dong_so_du(si_name):
	"""Đơn có dòng thanh toán "Số dư trả trước" trong bảng tách không (v607)."""
	from vagabond.tra_truoc_khach import PT_SO_DU, DT_DONG

	return bool(frappe.db.exists(DT_DONG, {"parent": si_name, "parenttype": "Sales Invoice", "pt": PT_SO_DU}))


def _tien(n):
	"""1234567 -> 1.234.567, cho cau bao loi doc duoc."""
	return "{:,.0f}".format(flt(n)).replace(",", ".")


def _pt_don_web(pid, did, tong_nay=0):
	"""v638: (phương thức, mã tham chiếu) của đơn web đã trả đủ online. Hỏng
	thì rỗng: phép phụ không được làm hỏng nhịp đồng bộ."""
	try:
		from vagabond import thanh_toan_web

		return thanh_toan_web.pt_hoa_don(pid, did, tong_nay)
	except Exception:
		return "", ""


def _ck_don_web(si):
	"""v638: tiền chuyển khoản đã khớp cho đơn web của hoá đơn này, kể cả khi
	khách chuyển theo nội dung mã Don Web (đơn chưa có mã Pancake lúc đặt) mà
	`_sepay_theo_don` dò theo mã Pancake không thấy."""
	try:
		from vagabond import thanh_toan_web

		return thanh_toan_web.ck_hoa_don(si.get("custom_pancake_id"), si.get("custom_pancake_display_id"))
	except Exception:
		return {}


def _gan_can_ck(ds):
	"""Gắn `can_ck` (số ngân hàng phải nhận) cho cả danh sách bằng MỘT lượt
	đọc bảng dòng thanh toán. Xem _can_ck."""
	from vagabond import thanh_toan_nhieu as ttn

	ten = [r.get("name") for r in ds or [] if r.get("name")]
	bang = ttn.bang_dong_cua(ten) if ten else {}
	for r in ds or []:
		r["can_ck"] = ttn.so_can_ck(bang.get(r.get("name")), r.get("grand_total"))


def _can_ck(r):
	"""Số tiền ngân hàng phải nhận để tờ Chuyển khoản được coi là đủ tiền.

	MỘT nguồn cho cửa ghi sổ (_soat_sepay) và mọi màn (danh sách Đơn bán,
	màn tính tiền, Đơn còn treo, chuông ghi sổ, khớp theo số tiền): tờ có
	nhiều dòng thanh toán thì chỉ đòi phần Chuyển khoản (Loan Anh 14/11/2026,
	đơn 97492). Ca thu_can_ck_dong_chia chốt không còn chỗ nào tự so với
	grand_total. Danh sách gọi _gan_can_ck trước để khỏi hỏi từng tờ.
	"""
	from vagabond import thanh_toan_nhieu as ttn

	if r is None:
		return 0.0
	if r.get("can_ck") is not None:
		return flt(r.get("can_ck"))
	if hasattr(r, "get") and isinstance(r.get(ttn.BANG), list):
		# Tài liệu đang mở (cửa ghi sổ): đọc bảng trong bộ nhớ, kể cả dòng vừa sửa.
		dong = [{"pt": d.get("pt"), "so_tien": d.get("so_tien")} for d in r.get(ttn.BANG) or []]
	else:
		dong = ttn.dong_cua(r.get("name"))
	return ttn.so_can_ck(dong, r.get("grand_total"))


def _soat_sepay(si, sepay=None):
	"""Don Chuyen khoan: ngan hang phai nhan du tien moi cho ghi so.

	Anh Viet chot 07/08/2026 la chan han chu khong chi canh bao. Ghi so nghia
	la so tien do vao doanh thu chinh thuc, ma tien chua ve thi chua phai
	doanh thu.

	Van co loi ra cho truong hop that: khach chuyen roi nhung go sai noi dung
	nen SePay khong khop duoc theo ma don. Luc ay ke toan tim giao dich trong
	sao ke, go ma vao o Ma tham chieu, ghi so se qua. Nguoc lai, don nao SePay
	khop san thi may tu dien ma giao dich vao, khoi go tay.
	"""
	if not pt_ck.la_ck(si.vgb_pt_thanh_toan):
		return
	if sepay is None:
		sepay = _sepay_theo_don(cfg().pancake_shop_id, [si.custom_pancake_display_id])
	g = (sepay or {}).get(str(si.custom_pancake_display_id or "")) or {}
	nhan = flt(g.get("nhan"))
	can = _can_ck(si)
	if nhan < can - 1:
		# v638: đơn web trả chuyển khoản ngay trên web. Lấy số LỚN hơn, không
		# cộng: hai đường có thể cùng thấy một dòng sao kê.
		w = _ck_don_web(si) or {}
		if flt(w.get("nhan")) > nhan:
			g, nhan = w, flt(w.get("nhan"))
	if nhan >= can - 1:
		if not (si.vgb_ma_tham_chieu or "").strip() and g.get("ma"):
			si.vgb_ma_tham_chieu = g["ma"]
		return
	if (si.vgb_ma_tham_chieu or "").strip():
		return
	frappe.throw(
		"Đơn %s ghi Chuyển khoản nhưng ngân hàng mới nhận %s đ trên %s đ phải chuyển khoản, "
		"chưa đủ tiền nên chưa ghi sổ được. Nếu khách đã chuyển mà ghi sai nội "
		"dung khiến SePay không khớp được, anh chị tìm giao dịch trong sao kê "
		"rồi gõ mã giao dịch vào ô Mã tham chiếu, ghi sổ sẽ qua."
		% (si.custom_pancake_display_id or si.name, _tien(nhan), _tien(can))
	)


def _soat_ck_quay(si, pt):
	"""Bill quầy trả chuyển khoản: tiền đã về đủ, đúng ngân hàng, chưa chứng từ nào nhận; rồi ghi nhận khoản đó cho bill."""
	g, da_gan = _bo_khoan_gan_noi_khac(si, _sepay_cho_bill(si))
	nhan = flt(g.get("nhan"))
	can = _can_ck(si)
	if nhan < can - 1:
		frappe.throw("Bill %s: ngân hàng mới nhận %s đ trên %s đ phải chuyển khoản. %s"
			% (si.name, _tien(nhan), _tien(can), ("%s Kiểm lại hai bill có lập trùng không." % da_gan) if da_gan
				else "Chờ tiền về hoặc kiểm lại mã tham chiếu."))
	gd = g.get("gd") or []
	_kiem_tk_ck(si, pt, gd)
	if gd and si.flags.get("vgb_may_ghi"):
		# Kế toán được chốt tay bill có khoản ghi hai mã. Máy thì không nhận khoản nào khi dính BẤT KỲ dòng chưa rõ: nhận
		# là gạch mọi dòng cho bill này, bill kia mất phần (Codex #1256). Hoá đơn vẫn xuất, tiền để người đối chiếu.
		dong = [(d.description, d.reference_number) for d in frappe.get_all("Bank Transaction", filters={"name": ["in", gd]},
			fields=["description", "reference_number"], limit_page_length=0)]
		if chiem_sao_ke.co_dong_chua_ro(dong, si.vgb_ma_tham_chieu):
			frappe.throw("Khách ghi nhiều mã trong một lần chuyển nên chưa rõ tiền của bill nào.")
	_chiem_gd_bill(si, gd)


def _chuan_bi_ghi_so(si, sepay=None, cho_cho_duyet=False, chi_soat=False):
	"""Một cửa cho lưu đơn, kế toán và nhịp tự động (#296). chi_soat: chỉ hỏi có qua được không, không lưu đơn (v1229).

	Lưu đơn tặng được chờ duyệt; submit vẫn phải qua hook duyệt của Document.
	Core sales_invoice.py:on_submit ghi SLE rồi GL, nên mọi kiểm tra ở trước submit.
	"""
	if si.get("vgb_huy") or si.get("vgb_tam_tinh"):
		frappe.throw("Đơn đã huỷ hoặc còn tạm tính. Kiểm lại trạng thái trước khi lưu đơn hoặc ghi sổ.")
	# v1401: tờ mang danh sách flags.vgb_thieu thì các phép kiểm dưới chỉ ghi lại điều thiếu, không chặn (xuat_khong_chan).
	qua, chap_nhan = xuat_khong_chan.qua, xuat_khong_chan.them
	pt = qua(si, "pt_sai_nguon", _nan_pt_theo_nguon, si)
	if pt is None:
		pt = (si.get("vgb_pt_thanh_toan") or "").strip()
	if not pt and (not flt(si.get("grand_total")) or not chap_nhan(si, "chua_pt")):
		frappe.throw(
			"Đơn %s chưa chọn phương thức thanh toán."
			% (si.custom_pancake_display_id or si.name)
		)
	si.vgb_pt_thanh_toan = pt
	if pt_ck.la_ck(pt) and si.get("vgb_quay"):
		qua(si, "chua_ve_tien", _soat_ck_quay, si, pt)
	else:
		qua(si, "chua_ve_tien", _soat_sepay, si, sepay)
	ma = qua(si, "thieu_ma", _chuan_ma_tham_chieu, pt, si.vgb_ma_tham_chieu)
	if ma is not None:
		si.vgb_ma_tham_chieu = ma
	_kiem_trung_ma(pt, si.vgb_ma_tham_chieu, bo_qua=si.name)
	# Ban cong no ma khong biet no cua AI thi cuoi thang khong doi duoc.
	# Bat buoc khai khach cho rieng phuong thuc Cong no; cac phuong thuc
	# khac van de trong, vi nhieu khach khong muon de lai thong tin
	# (anh Viet 12/08/2026 - bat duoc tu don 91513 cua OSHIMA).
	if pt == "Công nợ" and (not si.customer or si.customer == KHACH_LE) and not chap_nhan(si, "thieu_khach_no"):
		frappe.throw(
			"Đơn %s bán công nợ nên phải chọn khách công nợ trước khi ghi sổ, "
			"không thì cuối tháng không biết đòi ai."
			% (si.custom_pancake_display_id or si.name)
		)
	if not (si.vgb_xhd_ten or "").strip():
		si.vgb_xhd_ten = XHD_MAC_DINH
	if xuat_khong_chan.ds_thieu(si) is not None:
		from vagabond.minvoice_an_toan import nguoi_mua

		qua(si, "nguoi_mua", nguoi_mua, si)
		if xuat_khong_chan.mst_sai_so_kiem(si.get("vgb_xhd_mst")):
			chap_nhan(si, "nguoi_mua")
	if pt == "Hàng tặng":
		from vagabond import hang_tang
		thieu = hang_tang.thieu_gi(si, so_anh=len(hang_tang._anh_cua_to(si.name)))
		if thieu:
			frappe.throw("<br>".join(hang_tang.THIEU[m] for m in thieu))
		if cho_cho_duyet:
			if si.get("vgb_tang_duyet") not in (hang_tang.TT_CHO, hang_tang.TT_DUYET):
				frappe.throw("Trong khối Hàng tặng, bấm Lưu và gửi giám đốc duyệt trước khi lưu đơn.")
		else:
			hang_tang.truoc_khi_ghi_so(si)

	# Core Document._submit đặt docstatus=1 TRƯỚC before_validate.
	# Combo còn mã gốc phải qua lưu nháp để rã, không bỏ hook bảo vệ tờ đã chốt.
	if not chi_soat and any(str(d.item_code or '').upper().startswith('KMCB') for d in si.items):
		si.flags.ignore_permissions = True
		si.save()


@frappe.whitelist()
def luu_khach_no(si_name, khach=None):
	"""Gan khach cong no cho mot don Sales.

	Don con nhap thi doi thang customer - do moi la chu no that trong so
	cai. Don da ghi so thi KHONG duoc doi customer (bút toán đã lên sổ,
	đổi party là sai sổ), chi ghi vao truong phu vgb_khach_no de man Cong
	no phai thu va phieu de nghi thanh toan goi dung ten nguoi phai tra.
	"""
	_kiem_quyen_doc_luu_don()
	si = frappe.get_doc("Sales Invoice", si_name)
	ma = (khach or "").strip()
	if ma and not frappe.db.exists("Customer", ma):
		frappe.throw("Không có khách hàng %s trong danh mục." % ma)
	if si.docstatus == 0:
		# Codex #596 vòng 2: bill đang dùng ưu đãi khách chọn tại bàn thì khách mới
		# phải là chủ ưu đãi (cùng cửa với tich_diem_ban.gan_quay).
		from vagabond import tich_diem_ban

		if ma and si.get("vgb_ud_ban"):
			tich_diem_ban.kiem_cung_chu(si, ma)
		tich_diem_ban.doi_khach_tren_don(si, ma or _khach_le())
		si.vgb_khach_no = ma
		si.flags.ignore_permissions = True
		si.save()
	else:
		frappe.db.set_value("Sales Invoice", si.name, "vgb_khach_no", ma)
		_ghi_vet(si.name, "Gắn khách công nợ %s cho đơn đã ghi sổ" % (ma or "(bỏ trống)"), "")
	frappe.db.commit()
	ten = frappe.db.get_value("Customer", ma, "customer_name") if ma else ""
	return {"ok": 1, "khach": ma, "ten": ten or ma}


@frappe.whitelist()
def chot_mot_don(si_name, pt=None, ma_tham_chieu=None, khach=None, doi_pt=None):
	"""Submit mot don le, sales ra soat xong don nao chot don do."""
	_kiem_quyen_ghi_so()
	si = frappe.get_doc("Sales Invoice", si_name)
	if not si.custom_pancake_id:
		frappe.throw("Phiếu này không phải doanh thu sales.")
	if si.docstatus != 0:
		frappe.throw("Đơn này đã chốt rồi.")
	if ma_tham_chieu is not None:
		si.vgb_ma_tham_chieu = luat_thanh_toan.ma_can_ghi(
			ma_tham_chieu, si.vgb_ma_tham_chieu, pt, si.vgb_pt_thanh_toan)
	if pt:
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		chon_pt_ca_don(si, pt, ha_co_may=False, doi_pt=cint(doi_pt))
	ma_kh = (khach or "").strip()
	if ma_kh:
		if not frappe.db.exists("Customer", ma_kh):
			frappe.throw("Không có khách hàng %s trong danh mục." % ma_kh)
		from vagabond import tich_diem_ban

		tich_diem_ban.doi_khach_tren_don(si, ma_kh)
		si.vgb_khach_no = ma_kh
	si.flags.vgb_thieu = []
	_chuan_bi_ghi_so(si)
	si.flags.ignore_permissions = True
	si.submit()
	frappe.db.commit()
	# Ghi so xong day luon hoa don dien tu. Loi thi cron moi gio bu lai.
	da_xuat, _ = _tu_xuat_hddt(si.name)
	return {"ok": 1, "name": si.name, "da_xuat_hddt": 1 if da_xuat else 0, "thieu": xuat_khong_chan.cau(si.flags.vgb_thieu)}


def _chan_doi_xhd_da_phat_hanh(si, moi):
	"""CỬA THỨ TƯ. Tờ đã xuất hoá đơn điện tử thì bốn ô thông tin người mua
	đóng băng lại.

	Vì sao cần (Codex nêu trên PR #194, 05/09/2026): màn Bill quay luôn gửi
	kèm bốn ô đó trong mỗi lần "Lưu thay đổi", và nó CỐ Ý bỏ trống cả ba ô
	khi tên đang là câu mặc định. Nên chỉ cần mở một tờ cũ ra sửa ghi chú
	rồi lưu là `pos_sua_don` xoá trắng địa chỉ của tờ đó, kể cả tờ đã có
	`custom_hddt_so`, tức là đã gửi cơ quan thuế. Luật anh Việt chốt
	13/08/2026: không đụng vào dữ liệu quá khứ đã xuất chứng từ.

	Hai cửa người gõ (`luu_xhd`, `xhd_khach_luu`) đã khoá sẵn từ trước. Cửa
	này thiếu, đây là chỗ vá.

	Trả về True nếu được phép ghi bốn ô đó xuống, False nếu phải bỏ qua.
	Người thật sự gõ một nội dung mới vào thì NÉM LỖI để họ biết; máy tự bỏ
	trống thì lặng lẽ bỏ qua, không thì chặn luôn cả việc sửa ghi chú.
	"""
	from vagabond.minvoice_an_toan import da_gui
	so_hd = si.get("custom_hddt_so") or "(đang gửi/chờ đối chiếu)"
	if not da_gui(si):
		return True
	cu = dict((o, si.get(o)) for o in hoa_don_vat.O_XHD)
	_, ghi_de = hoa_don_vat.doi_o_xhd(cu, moi, XHD_MAC_DINH)
	if ghi_de:
		frappe.throw(
			"Hoá đơn này đã xuất hoá đơn điện tử số %s nên không đổi được %s "
			"nữa. Tờ đã gửi cơ quan thuế thì phải xử lý bằng hoá đơn điều "
			"chỉnh hoặc thay thế, không sửa ngầm trong hệ thống."
			% (so_hd, ", ".join(hoa_don_vat.NHAN_O_XHD[o] for o in ghi_de)),
			title="Hoá đơn điện tử đã phát hành",
		)
	return False


def _chan_dia_chi_lan(dia_chi):
	"""v839: ô địa chỉ không được là nguyên dòng ghi chú "[HOÁ ĐƠN] MST ... · mail"."""
	if hoa_don_vat.dia_chi_lan_ghi_chu(dia_chi):
		frappe.throw(hoa_don_vat.LOI_DIA_CHI_LAN, title="Địa chỉ hoá đơn lẫn ghi chú")


def _chan_dia_chi_khong_chu(ten, so_mst, dia_chi):
	"""Chan to hoa don co DIA CHI ma khong co chu cua no.

	Quyet dinh nam o phep THUAN `hoa_don_vat.dia_chi_khong_chu`, o day chi
	nem ra man. Tach nhu vay de kiem thu duoc HANH VI cua luat, khong phai
	do chuoi trong ma nguon.

	v839: cùng cửa này chặn luôn ô địa chỉ là nguyên dòng ghi chú hoá đơn
	(hoa_don_vat.dia_chi_lan_ghi_chu), vì cả hai cửa người gõ đều đi qua đây.
	"""
	_chan_dia_chi_lan(dia_chi)
	if not hoa_don_vat.dia_chi_khong_chu(ten, so_mst, dia_chi, XHD_MAC_DINH):
		return
	frappe.throw(
		"Tờ này chưa có tên người mua, vẫn đang để câu mặc định %r, mà ô địa "
		"chỉ lại có nội dung. Một tờ như vậy không biết bán cho ai nhưng lại "
		"mang địa chỉ cụ thể của người khác. Vui lòng điền tên người mua (và "
		"mã số thuế nếu có), hoặc xoá địa chỉ. Khách cá nhân có tên thật mà "
		"không có mã số thuế thì vẫn điền địa chỉ bình thường."
		% XHD_MAC_DINH,
		title="Địa chỉ không có chủ",
	)


@frappe.whitelist()
def luu_xhd(si_name, ten=None, mst=None, dia_chi=None, email=None):
	"""Sales sua thong tin nguoi mua tren hoa don VAT.

	Sua duoc ca khi don da ghi so, mien la CHUA day sang m-invoice - vi
	moi don la mot hoa don rieng, sai thong tin nguoi mua thi phai sua trong
	don do chu khong the gop sang don khac.
	"""
	_kiem_quyen_doc_luu_don()
	from vagabond.minvoice_an_toan import da_gui
	si = frappe.get_doc("Sales Invoice", si_name, for_update=True)
	if not si:
		frappe.throw("Không có hoá đơn %s." % si_name)
	if da_gui(si):
		frappe.throw(
			"Đơn này đã xuất hoá đơn điện tử số %s nên không sửa được nữa." % (si.custom_hddt_so or "(đang gửi/chờ đối chiếu)")
		)
	so_mst, loi_mst = hoa_don_vat.doc_mst(mst)
	if loi_mst:
		frappe.throw(loi_mst)
	ten = (ten or "").strip()
	if so_mst and not ten:
		frappe.throw("Có mã số thuế thì phải có tên pháp nhân.")
	if so_mst and hoa_don_vat.thieu_ten_rieng(ten):
		frappe.throw(hoa_don_vat.LOI_TEN_CUT)
	loi_mail = hoa_don_vat.loi_email_hd(email)
	if loi_mail:
		frappe.throw(loi_mail)
	dia_chi = hoa_don_vat.sach_dia_chi_xhd(dia_chi)
	_chan_dia_chi_khong_chu(ten or XHD_MAC_DINH, so_mst, dia_chi)
	gt = {
		"vgb_xhd_ten": ten or XHD_MAC_DINH,
		"vgb_xhd_mst": so_mst,
		"vgb_xhd_dia_chi": dia_chi,
		"vgb_xhd_email": (email or "").strip(),
	}
	frappe.db.set_value("Sales Invoice", si_name, gt)
	frappe.db.commit()
	gt["ok"] = 1
	return gt


QUYEN_SUA_NGAY = {"System Manager", "Accounts Manager", "Accounts User", "Sales Manager"}


@frappe.whitelist()
def doi_ngay_hoa_don(si_name, ngay=None, otp=None, ly_do=""):
	"""Đổi ngày nháp theo quyết định kế toán, có OTP và dấu vết.

	Không suy từ việc nhà cung cấp nhận ngày cũ thành kết luận về hạn pháp lý.
	"""
	_kiem_quyen_doc_luu_don()
	if not QUYEN_SUA_NGAY & set(frappe.get_roles()):
		frappe.throw(
			"Chỉ quản lý hoặc kế toán mới được đổi ngày hoá đơn. "
			"Cần đổi thì báo Kế toán."
		)
	si = frappe.get_doc("Sales Invoice", si_name)
	moi = _kiem_ngay_ban_nhap(si, ngay or nowdate())
	if getdate(si.posting_date) == moi:
		return {"ok": 1, "ngay": str(moi), "doi": 0}
	cach = _otp_kiem(otp, "đổi ngày hoá đơn")
	ket = _doi_ngay_ban_nhap(si, str(moi), ly_do, cach)
	frappe.db.commit()
	return ket


def _kiem_ngay_ban_nhap(si, ngay):
	"""Kiểm trước khi tiêu OTP, cũng dùng ở cửa nội bộ Giám đốc duyệt."""
	from vagabond.minvoice_an_toan import da_gui
	if si.docstatus != 0:
		frappe.throw("Hoá đơn %s đã ghi sổ hoặc huỷ, không đổi ngày được." % si.name)
	if da_gui(si):
		frappe.throw("Hoá đơn %s đã gửi hoặc đang chờ đối chiếu HĐĐT, không đổi ngày được." % si.name)
	moi = getdate(ngay)
	if moi > getdate(nowdate()):
		frappe.throw("Không đẩy hoá đơn sang ngày tương lai được.")
	return moi


def _doi_ngay_ban_nhap(si, ngay, ly_do, cach):
	"""Dùng chung cho OTP kế toán và Giám đốc duyệt quà, không phải API.

	ERPNext accounts_controller.py:validate_payment_schedule_dates so hạn với
	posting_date. Bỏ lịch cũ để core dựng lại khi save, không bỏ validation.
	"""
	moi = _kiem_ngay_ban_nhap(si, ngay)
	cu = si.posting_date
	if getdate(cu) == moi:
		return {"ok": 1, "ngay": str(moi), "doi": 0}
	# v573: giữ ngày bán gốc trước khi đổi, để bảng Kiểm kho, Kiểm bánh không
	# đếm cái bánh đã rời quầy hôm trước thêm một lần vào ngày ghi sổ.
	from vagabond import ngay_ban
	ngay_ban.ghi_khi_doi(si)
	si.set_posting_time = 1
	si.posting_date = str(moi)
	si.payment_schedule = []
	si.due_date = str(moi)
	si.flags.ignore_permissions = True
	si.save()
	_ghi_vet(si.name, "Đổi ngày hoá đơn %s sang %s%s" % (cu, moi, (" - " + ly_do) if ly_do else ""), cach)
	return {"ok": 1, "ngay": str(moi), "ngay_cu": str(cu), "doi": 1}


# ------------------------------------------------- tu ghi so cuoi ngay 23h30

def _ghi_so_mot_don(si, sepay=None, cho_xuat=True):
	"""Ghi sổ rồi phát hành nếu cho_xuat; khi hoãn vẫn commit sổ. Trả (xong, hddt, lỗi)."""
	nhan = si.get("custom_pancake_display_id") or si.name
	try:
		_chuan_bi_ghi_so(si, sepay)
	except Exception as e:
		frappe.db.rollback()
		frappe.local.message_log = []
		return 0, 0, "Đơn %s: %s" % (nhan, str(e)[:220])
	try:
		si.flags.ignore_permissions = True
		# After Submit chạy ngay trong submit, trước cửa _tu_xuat_hddt bên dưới.
		co_cu = si.flags.get('vgb_hoan_phat_hanh')
		si.flags.vgb_hoan_phat_hanh = not cho_xuat
		try:
			si.submit()
		finally:
			si.flags.vgb_hoan_phat_hanh = co_cu
		frappe.db.commit()
	except Exception as e:
		frappe.db.rollback()
		frappe.local.message_log = []
		# v988: nhịp vét thử lại mỗi 5 phút, một đơn kẹt để 20 dòng một đêm. Giãn theo TỪNG đơn.
		loi_gian.ghi("ban_hang tu ghi so: %s" % si.name, frappe.get_traceback(), fr=frappe)
		# v611: m-invoice chê thông tin người mua thì báo Zalo nhóm Sales, không
		# chỉ nằm im trong Error Log (bill 95914 nằm nháp ba ngày vì email sai).
		try:
			from vagabond import tin_ban_hang

			tin_ban_hang.bao_thong_tin_hd_sai(si, str(e))
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
		return 0, 0, "Đơn %s chưa ghi sổ: %s" % (nhan, giau_khoa(str(e))[:500])
	if not cho_xuat:
		return 1, 0, ""  # Cửa chuỗi ghi cảnh báo hoãn phát hành riêng.
	da_xuat, bao = _tu_xuat_hddt(si.name)
	if da_xuat:
		return 1, 1, ""
	return 1, 0, ("Đơn %s ghi sổ xong nhưng chưa xuất được hoá đơn điện tử: %s" % (nhan, bao)) if bao else ""



# ------------------------------------------------- ghi sổ TỪNG ĐƠN (v602)
# Xem đầu khối "ghi sổ TỪNG ĐƠN" trong hddt_bu: đêm 17/10/2026 một lượt chạy
# làm lần lượt 90 đơn dưới một khoá, đứng ở đơn thứ năm gần một giờ rồi bị cắt.
# Từ đây MỌI đường ghi sổ tự động đi qua _xep_ghi_so, mỗi đơn một lượt chạy.


def _ly_do_xep(r, khach_le=""):
	"""Mã lý do bỏ qua khi xếp. Bill quầy đi đúng phép thuần như xuất rải.
	Đơn Sales chỉ bỏ đơn tặng chờ hoặc bị từ chối duyệt: phương thức của đơn
	Sales suy ra theo nguồn lúc ghi sổ (_nan_pt_theo_nguon), đọc thô ở đây sẽ
	bỏ nhầm đơn GrabFood, ShopeeFood chưa ghi phương thức."""
	ma = ghi_so_dieu_kien.ly_do(r, khach_le=khach_le)
	if (r.get("vgb_quay") or "").strip():
		return ma
	# Codex #488 vòng 3: giữ cả tam_tinh. Đơn Sales tạm tính mà lọt vào hàng
	# đợi thì lượt riêng từ chối, lượt chờ đếm là "cần xem lại", nhịp vét xếp
	# lại mỗi 5 phút; vòng cũ bỏ thẳng đơn tạm tính.
	return ma if ma in ("tang_cho_duyet", "tang_tu_choi", "tam_tinh") else ""


def _bo_chan_khi_het_ngay(si):
	"""Đơn ngày trước, hoặc đã tới giờ chuỗi cuối ngày: thiếu gì cũng ghi sổ và xuất (v1401). Trong ngày thì còn chờ bổ sung."""
	from vagabond import ngay_ban

	if xuat_khong_chan.den_luc(now_datetime().strftime("%H:%M"), _gio_hop_le(cfg().get("tu_ghi_so_gio")), ngay_ban.ngay_dem(si), nowdate()):
		si.flags.vgb_thieu = []
		si.flags.vgb_may_ghi = 1


def _xep_ghi_so(ds, ngay, cho_xuat=True, nguon=""):
	"""Xếp MỖI đơn trong ds thành một lượt chạy ghi sổ riêng. Trả số đơn đã xếp.

	Mã lượt cố định theo tên đơn và chống trùng: đơn đang chờ hay đang chạy
	thì nhịp sau không xếp thêm. Không xếp được (Redis hỏng) thì làm ngay tại
	chỗ từng đơn, còn hơn bỏ."""
	so = 0
	for ten in ds or []:
		try:
			frappe.enqueue(
				"vagabond.ban_hang.ghi_so_mot_don_nen",
				queue="default",
				timeout=hddt_bu.GIAY_MOI_DON,
				job_id=hddt_bu.job_ghi_so(ten),
				deduplicate=True,
				ten=ten,
				ngay=str(ngay),
				cho_xuat=bool(cho_xuat),
				nguon=nguon,
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: khong xep duoc ghi so %s" % ten)
			with giu_phien():
				ghi_so_mot_don_nen(ten, str(ngay), cho_xuat=cho_xuat, nguon=nguon)
		so += 1
	return so


def ghi_so_mot_don_nen(ten, ngay, cho_xuat=True, nguon=""):
	"""Lượt chạy riêng ghi sổ MỘT đơn (v602). Trả (xong, hddt, lỗi).

	Ba lớp để một đơn kẹt không kéo cả lô: hàng đợi cắt lượt này ở
	hddt_bu.GIAY_MOI_DON giây; khoá dòng trong cơ sở dữ liệu chỉ chờ
	hddt_bu.GIAY_CHO_KHOA_DONG giây; khoá đơn Sales chỉ giữ trong lúc làm
	đúng đơn này. Bị cắt hay lỗi thì đơn còn nháp, nhịp vét 5 phút xếp lại."""
	frappe.set_user("Administrator")
	try:
		frappe.db.sql("SET SESSION innodb_lock_wait_timeout = %s" % int(hddt_bu.GIAY_CHO_KHOA_DONG))
	except Exception:
		pass
	khoa = _khoa_dong_bo(cho=60, im_lang=True)
	if khoa is None:
		return 0, 0, ""
	try:
		try:
			si = frappe.get_doc("Sales Invoice", ten)
		except Exception:
			return 0, 0, ""
		if not hddt_bu.con_duoc_ghi_so(si, ngay):
			return 0, 0, ""
		if _ly_do_xep(si) in ("tang_cho_duyet", "tang_tu_choi"):
			return 0, 0, ""
		# Quyền phát hành tính lại lúc lượt này chạy THẬT (Codex #488 vòng 6):
		# lượt xếp trước nửa đêm mà tới sau 0h thì chỉ ghi sổ, không phát hành
		# tờ của hôm trước ở đây.
		cho_xuat = hddt_bu.con_phat_hanh(cho_xuat, ngay, nowdate())
		_bo_chan_khi_het_ngay(si)
		sepay = None
		if not (si.get("vgb_quay") or "").strip():
			try:
				sepay = _sepay_theo_don(cfg().pancake_shop_id, [si.get("custom_pancake_display_id")])
			except Exception:
				frappe.log_error(frappe.get_traceback(), "ban_hang ghi so tung don: doc SePay")
		return _ghi_so_mot_don(si, sepay, cho_xuat=cho_xuat)
	finally:
		_mo_khoa_dong_bo(khoa)


def _loc_nhap(ngay, quay_bat):
	"""THUẦN: các bộ lọc đơn nháp thuộc chuỗi ghi sổ: Sales (có mã Pancake), rồi quầy đang bật.

	MỘT nguồn cho chuỗi 23h, màn Đơn còn treo, ô Trang chủ và mọi tin báo (v1183). `ngay` là một ngày hoặc
	điều kiện ["between", [từ, đến]]."""
	chung = {"posting_date": ngay, "docstatus": 0, "vgb_tam_tinh": 0, "vgb_huy": 0}
	ra = [{**chung, "custom_pancake_id": ["!=", ""], "vgb_quay": ["in", ["", None]]}]
	if quay_bat:
		ra.append({**chung, "vgb_quay": ["in", sorted(quay_bat)]})
	return ra


def _con_nhap(ngay, quay_bat):
	"""Các dòng đơn nháp của ngày: Sales (có mã Pancake) và quầy đang bật."""
	truong = ["name", "docstatus", "vgb_huy", "vgb_tam_tinh", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu",
		"customer", "vgb_tang_duyet", "custom_nguon", "vgb_quay", "grand_total", "custom_pancake_display_id"]
	ds = []
	for loc in _loc_nhap(ngay, quay_bat):
		ds += frappe.db.get_all("Sales Invoice", filters=loc, fields=truong, order_by="creation asc",
			limit_page_length=0)
	return ds


def _quay_bat_cfg(c):
	return [q.strip().upper() for q in str(c.get("tu_ghi_so_quay") or "").replace(",", "\n").splitlines()
		if q.strip()]

def _bao_hoan_phat_hanh(ngay, da_ghi, loi, noi_goi):
	"""Báo nợ phát hành riêng; không xóa kết quả ghi sổ của lượt trước."""
	nhan_ngay = "HOÃN PHÁT HÀNH %s (%s):" % (ngay, noi_goi)
	loi_ghi = len(loi)
	import hashlib
	cau = ("%s lượt này ghi sổ %d đơn, %d lỗi. Còn nợ ngày cũ hoặc chưa xác minh được hàng rào. "
		"Xem Cài đặt > Hóa đơn ngày cũ; không gửi lại tờ chưa rõ.") % (nhan_ngay, da_ghi, loi_ghi)
	cu = str(cfg().get("tu_ghi_so_nhat_ky") or "")
	if nhan_ngay not in cu or da_ghi or loi_ghi:
		# Giữ cảnh báo mới đủ chữ và phần nhật ký cũ còn chỗ; lượt 0/0 không ghi đè.
		con_lai = "\n".join(d for d in cu.splitlines() if not d.startswith(nhan_ngay))
		moi = cau + ("\n" + con_lai if con_lai else "")
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_nhat_ky", moi[:500])
		frappe.db.commit()

	def doc_moc(ten):
		try:
			return frappe.cache().get_value(ten)
		except Exception:
			return None

	def ghi_moc(ten):
		try:
			frappe.cache().set_value(ten, 1, expires_in_sec=172800)
		except Exception:
			pass  # Redis mất thì lần sau có thể báo lặp, không bỏ thư.

	van_loi = hashlib.sha256("\n".join(sorted(set(loi))).encode()).hexdigest()[:16]
	moc = "vgb-hoan-phat-hanh-%s-%s-%s" % (ngay, noi_goi, van_loi)
	# Lỗi ghi sổ cần giữ nội dung riêng, kể cả đã báo hoãn trước đó.
	if not doc_moc(moc + "-log"):
		try:
			frappe.log_error(title="Vagabond: hoãn phát hành " + str(ngay),
				message=cau + ("\n" + giau_khoa("\n".join(loi)) if loi else ""))
			frappe.db.commit()
			ghi_moc(moc + "-log")
		except Exception:
			pass  # Hỏng bước log không được chặn tin báo Zalo.
	# v604: anh Việt 18/10/2026 bỏ email, báo Zalo (tin "Hoá đơn ngày cũ bị giữ lại").
	# Khoá tin theo cùng mốc nên Redis mất mốc thì sổ tin Zalo vẫn chặn gửi trùng.
	if doc_moc(moc + "-zalo"):
		return
	try:
		from vagabond import kenh_zalo
		ten = kenh_zalo.bao_hoac_ghi_loi(
			"canh_bao", "hoa_don", "Đang giữ hoá đơn ngày %s, chưa phát hành" % ngay,
			["Lượt %s ghi sổ %d đơn, %d lỗi." % (noi_goi, da_ghi, loi_ghi),
				"Còn nợ ngày cũ hoặc chưa xác minh được hàng rào hoá đơn.",
				"Mở Cài đặt, mục Cuối ngày, phần Hoá đơn ngày cũ để đối soát; không gửi lại tờ chưa rõ."],
			link=frappe.utils.get_url("/cai-dat-cuoi-ngay"), khoa="hoan-phat-hanh:" + moc,
			ma_tin="hd_giu_ngay_cu")
		frappe.db.commit()
		if ten:
			ghi_moc(moc + "-zalo")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: báo Zalo hoãn phát hành lỗi")


def _diem_ban_hddt():
	"""Diem ban doc tu Cai dat. Truoc day la mot danh sach cung o day, mot
	danh sach nua ben khuyen_mai va mot nua ben bao_cao - sua mot cho quen
	hai cho la ba noi noi khac nhau. Xem vagabond/diem_ban.py."""
	# CA diem, ke ca diem da tat. Man Cuoi ngay ghi de tu danh sach nay:
	# neu chi lay diem dang bat thi tat mot chi nhanh roi vao do sua gio la
	# tu ghi so va xuat hoa don cua chi nhanh do bien mat khoi cau hinh, ma
	# man tinh tien van ban duoc - bill nam nhap vinh vien khong ai biet.
	return diem_ban.ds()


def _gio_hop_le(g, mac_dinh="23:00"):
	"""Chuan hoa gio dang HH:MM. Sai dinh dang thi tra ve mac dinh chu khong
	nem loi - day la job chay dem, hong gio la ca ngay khong ai xuat hoa don."""
	g = str(g or "").strip()
	m = re.match(r"^(\d{1,2}):(\d{2})$", g)
	if not m:
		return mac_dinh
	gi, ph = int(m.group(1)), int(m.group(2))
	if gi > 23 or ph > 59:
		return mac_dinh
	return "%02d:%02d" % (gi, ph)


def _goi_server_script(ten, tham_so):
	"""Goi mot Server Script kieu API cua site.

	Bo phat hanh va ky hoa don m-invoice nam trong Server Script tren site
	chu khong nam trong repo. Truoc day moi cai co lich rieng, chay le nhau
	nen thu tu de sai. Nay chuoi cuoi ngay goi thang chung theo dung thu tu.
	"""
	cu = dict(frappe.form_dict)
	try:
		for k, v in tham_so.items():
			frappe.form_dict[k] = v
		frappe.get_doc("Server Script", ten).execute_method()
		return frappe.response.get("message")
	finally:
		frappe.local.form_dict = frappe._dict(cu)


def chuoi_cuoi_ngay_nen(bo_qua_gio=False, chay_tay=False):
	"""Luot CHINH cua chuoi cuoi ngay, chay tren hang doi dai (mot gio).

	Nhip 5 phut chi dung de canh gio; toi gio thi day ca chuoi sang day.
	Hang doi mac dinh cat o 300 giay, ma rieng buoc keo Pancake da an 3
	phut (anh Viet duyet tach 03/09/2026).
	"""
	frappe.set_user("Administrator")
	tu_ghi_so_cuoi_ngay(bo_qua_gio=bo_qua_gio, chay_tay=chay_tay, tren_hang_doi=True)


def tu_ghi_so_cuoi_ngay(bo_qua_gio=False, chay_tay=False, tren_hang_doi=False):
	"""Chuoi cuoi ngay: ghi so, phat hanh hoa don dien tu, roi ky.

	Ham nay chay 5 phut mot lan nhung MOI NGAY CHI LAM MOT LAN, vao dung
	gio khai trong Vagabond Settings (mac dinh 23:00). Lam vay de sep doi
	duoc gio ngay tren app ma khong phai sua code va deploy lai.

	Anh Viet chot 12/08/2026: gom ca ba buoc vao mot chuoi chay lien nhau,
	xong truoc 23h30. Chi Dung so xuat hoa don sat 24h, lo nghen mang mot
	cai la to hoa don lot sang ngay hom sau - sai luat ke toan.

	Hoa don TAM TINH khong dung vao: do la phieu giu mon, khach chua tra
	tien, chua phai doanh thu. Don nao thieu dieu kien (chua chon phuong
	thuc, chuyen khoan chua ve du tien) thi BO QUA chu khong ep ghi so - de
	sang hom sau nguoi that xu ly, va co the keo sang ngay moi bang nut
	Chuyen don sang hom nay.
	"""
	c = cfg()
	if not cint(c.get("tu_ghi_so_bat") if c.get("tu_ghi_so_bat") is not None else 1):
		return
	gio = _gio_hop_le(c.get("tu_ghi_so_gio"))
	bay_gio = now_datetime().strftime("%H:%M")
	if not bo_qua_gio and bay_gio < gio:
		return
	ngay = nowdate()

	# Truoc 13/08/2026 cho nay la "da chay hom nay thi thoi": chuoi lam dung
	# MOT lan roi nghi. Don nao luc 23h00 chua du dieu kien - tien chuyen
	# khoan ve luc 23h10, sales chon phuong thuc luc 23h20 - thi nam nhap
	# VINH VIEN, vi hom sau chuoi chi quet don cua hom sau, khong ai quay lai
	# nhat. Bat duoc 13/08/2026: 149 don tu 01-04/08, tong 114 trieu, SePay
	# bao nhan du tien tu lau ma van con nhap, khong ai hay.
	#
	# Nay cac nhip 5 phut con lai trong ngay VET tiep, chi bo hai buoc phat
	# hanh va ky hang loat vi da lam roi (moi don ghi so deu tu xuat hoa don
	# rieng ngay sau do). Nhip vet bat dau bang mot cau dem: khong con don
	# nao thi thoat luon, khong ton gi.
	da_du_chuoi = str(c.get("tu_ghi_so_lan_cuoi") or "") == ngay

	# LUOT CHINH DI HANG DOI DAI. Keo Pancake 3 phut + ghi so 1 phut + phat
	# hanh da nam sat mep 300 giay cua hang doi mac dinh (vu 01-02/09/2026).
	# Nhip 5 phut o day chi canh gio roi day ca chuoi sang hang doi dai voi
	# mot gio. Chong day trung bang ma viec theo ngay: chuoi dang chay ma
	# nhip sau toi thi bo qua, khong xep them mot ban nua.
	#
	# Nhip VET (da_du_chuoi) van lam tai cho: chi ghi so vai don le, khong
	# keo Pancake, khong phat hanh hang loat.
	if (not da_du_chuoi or chay_tay) and not tren_hang_doi:
		try:
			frappe.enqueue(
				"vagabond.ban_hang.chuoi_cuoi_ngay_nen",
				queue="long",
				timeout=3600,
				job_id="vgb-chuoi-cuoi-ngay-%s" % ngay,
				deduplicate=True,
				bo_qua_gio=bool(bo_qua_gio),
				chay_tay=bool(chay_tay),
			)
			if chay_tay:
				frappe.db.set_single_value(
					"Vagabond Settings",
					"tu_ghi_so_nhat_ky",
					"%s lúc %s: đang chạy chuỗi cuối ngày ở lượt chạy nền, mở lại màn này sau vài phút."
					% (ngay, bay_gio),
				)
				frappe.db.commit()
			return
		except Exception:
			# Khong day duoc sang hang doi thi lam ngay tai cho nhu truoc,
			# con hon la khong lam.
			frappe.log_error(frappe.get_traceback(), "ban_hang cuoi ngay: khong day duoc chuoi sang hang doi")

	quay_bat = [
		q.strip().upper()
		for q in str(c.get("tu_ghi_so_quay") or "").replace(",", "\n").splitlines()
		if q.strip()
	]
	loc_sales = {
		"posting_date": ngay,
		"custom_pancake_id": ["!=", ""],
		"docstatus": 0,
		"vgb_quay": ["in", ["", None]],
		"vgb_huy": 0,
	}
	loc_quay = {
		"posting_date": ngay,
		"docstatus": 0,
		"vgb_quay": ["in", quay_bat or [""]],
		"vgb_tam_tinh": 0,
		"vgb_huy": 0,
	}
	if da_du_chuoi and not chay_tay:
		con = frappe.db.count("Sales Invoice", loc_sales)
		if not con and quay_bat:
			con = frappe.db.count("Sales Invoice", loc_quay)
		if not con:
			return

	# Chong chay chong bang KHOA chu khong bang co "da chay hom nay" ghi
	# truoc. Ghi co truoc nghe thi chac, nhung neu job chet giua chung -
	# RQ cat o 300 giay chang han - thi co da bat, moi nhip 5 phut con lai
	# trong dem deu quay dau, ket qua la ca dem khong ghi so to nao ma
	# khong ai biet. Nay lay khoa: khong lay duoc thi nhip sau lam tiep,
	# ma ghi so von lam lai duoc (chi bat don con nhap nen khong ghi hai
	# lan). Co chi dat khi buoc ghi so da xong.
	# Keo not don Pancake truoc khi ghi so: don ve luc 22h55 ma nhip dong bo
	# sau con cach 25 phut thi lot sang ngay mai. Goi TRUOC khi lay khoa ghi
	# so - ham nay tu lay khoa rieng, long hai khoi khoa vao nhau la treo.
	#
	# Nhip VET khong keo lai don: nhip dong bo rieng 30 phut mot lan da lo
	# viec do, keo them moi 5 phut chi lam nang Pancake khong duoc gi.
	# Hàng rào quyết định PHÁT HÀNH, không bỏ đồng bộ/ghi sổ hôm nay.
	# Cửa kiem_goi vẫn gác mọi đường HTTP; không mở rộng tập tự gửi ngày cũ.
	cho_xuat = hddt_cho_xuat.xuat_ngay_cu_truoc()

	if not da_du_chuoi or chay_tay:
		try:
			_dong_bo_doanh_so(ngay)
			pancake_nhip.ghi_ok()
		except Exception as e_kd:
			# Pancake hong hay thieu khoa API thi van ghi so nhung don da ve.
			# Nhung PHAI GHI LAI la da hong, khong duoc lang le chay tiep: mot
			# cai hong khong noi ra thi khong ai chua (bai hoc 26-27/08/2026).
			frappe.db.rollback()
			frappe.local.message_log = []
			pancake_nhip.ghi_hong(_loi_pancake_nguoi_doc(e_kd))
			frappe.log_error(
				giau_khoa(frappe.get_traceback()), "ban_hang cuoi ngay: keo don lan cuoi"
			)

	# v602: KHÔNG còn vòng ghi sổ lần lượt dưới MỘT khoá trong lượt này.
	# Đêm 17/10/2026 vòng đó ghi xong 4 đơn lúc 23:03 rồi đứng gần một giờ,
	# giữ khoá đơn Sales tới lúc hàng đợi cắt ở 3600 giây: 62 đơn Sales và 28
	# bill quầy đủ điều kiện nằm nháp sang hôm sau. Nay mỗi đơn một lượt chạy
	# riêng có trần thời gian riêng (_xep_ghi_so); lượt này chỉ đọc danh sách,
	# xếp, đánh dấu, rồi giao lượt chờ (cho_ghi_so_roi_phat_hanh) đợi các lượt
	# riêng xong mới phát hành. Đơn nào kẹt thì chỉ kẹt chính
	# nó, nhịp vét 5 phút xếp lại đơn còn nháp, 23:20 còn thì báo Zalo.
	try:
		khach_le = _khach_le()
	except Exception:
		khach_le = ""
	rows = _con_nhap(ngay, quay_bat)
	# Bấm Chạy ngay giữa ngày thì đơn thiếu còn chờ bổ sung; từ giờ chuỗi trở đi thì đi hết.
	ds = hddt_bu.chon_de_xep(rows, lambda r: _ly_do_xep(r, khach_le), het_ngay=bay_gio >= gio)
	# Bam tay thi phai bao ro khi khong co gi de lam, truoc day im lang tra
	# ve, nguoi bam nhin man hinh khong doi gi ma tuong da chay xong.
	xong = _xep_ghi_so(ds, ngay, cho_xuat=cho_xuat, nguon="vet" if (da_du_chuoi and not chay_tay) else "cuoi-ngay")
	frappe.db.commit()

	# Dat co ngay sau khi XEP xong: tu day nhip vet 5 phut lo phan con lai
	# (xep lai don con nhap), nhip bu va nhip truoc nua dem lo phat hanh, ky.
	# Bam tay GIUA NGAY thi KHONG dat co: dat vao la 23h chuoi thay co trung
	# ngay roi quay dau, don ve tu luc bam den 23h khong ai xep.
	if not (da_du_chuoi and not chay_tay) and not (chay_tay and now_datetime().strftime("%H:%M") < gio):
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_lan_cuoi", ngay)
		frappe.db.commit()

	# Nhip VET chi xep lai don con nhap: khong phat hanh, ky hang loat (moi
	# don ghi so xong tu day hoa don rieng qua hook sau ghi so). Dang hoan
	# phat hanh thi giu nguyen cau HOAN trong nhat ky, khong de len.
	if da_du_chuoi and not chay_tay:
		# Khong lam gi thi IM. Truoc 03/09/2026 nhip vet ghi de nhat ky moi 5
		# phut, ke ca khi khong lam gi, nen cau "ghi so them 0 don, xuat hoa
		# don 0" de mat cau cua chuoi chinh, va man Cai dat nhin nhu moi thu
		# on trong khi 49 to chua co hoa don dien tu.
		if not cho_xuat or not hddt_bu.vet_co_gi_de_ghi(xong, 0, 0):
			return
		nhat_ky = "%s vét lúc %s: xếp lại %d đơn còn nháp để ghi sổ." % (
			ngay,
			now_datetime().strftime("%H:%M"),
			xong,
		)
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_nhat_ky", nhat_ky[:500])
		frappe.db.commit()
		return

	# v602 vòng 2 (Codex #488): xếp xong KHÔNG có nghĩa là đã ghi sổ. Phát
	# hành và ký phải đợi các lượt ghi sổ riêng chạy xong, không thì lượt
	# phát hành chỉ thấy một phần đơn, đơn chậm ra hoá đơn sau lượt ký, và
	# nhật ký báo "ghi sổ N đơn" theo số đã XẾP. Nay một lượt chờ riêng trên
	# hàng đợi dài đợi đủ (có trần, chừa giờ trước nửa đêm), đếm lại số đơn
	# ĐÃ ghi sổ thật trong cơ sở dữ liệu, rồi mới phát hành, ký và ghi nhật ký.
	# Đang hoãn phát hành thì không ghi câu "rồi mới phát hành": lượt chờ ghi
	# câu HOÃN với số đã ghi sổ thật, giữ các dòng cảnh báo cũ.
	if cho_xuat:
		nhat_ky = "%s lúc %s: đã xếp %d đơn ghi sổ, mỗi đơn một lượt riêng. Đang chờ các lượt đó ghi sổ xong rồi mới phát hành và ký hoá đơn điện tử, xem lại sau vài phút." % (
			ngay,
			now_datetime().strftime("%H:%M"),
			xong,
		)
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_nhat_ky", nhat_ky[:500])
		frappe.db.commit()
	if tren_hang_doi:
		# Da o tren hang doi dai voi mot gio: lam tiep ngay, khong xep them.
		cho_ghi_so_roi_phat_hanh(str(ngay), ds, cho_xuat=cho_xuat)
		return
	_giao_luot_cho(ngay, ds, cho_xuat, "cuoi-ngay", "vgb-phat-hanh-cuoi-ngay-%s" % ngay)


def _giao_luot_cho(ngay, ds, cho_xuat, noi_goi, job_id):
	"""Xếp lượt chờ (cho_ghi_so_roi_phat_hanh) lên hàng đợi dài. MỘT cửa cho
	mọi đường đã xếp lượt ghi sổ riêng mà sau đó còn phát hành hay báo số."""
	try:
		frappe.enqueue(
			"vagabond.ban_hang.cho_ghi_so_roi_phat_hanh",
			queue="long",
			timeout=3600,
			job_id=job_id,
			deduplicate=True,
			ngay=str(ngay),
			ds=list(ds),
			cho_xuat=bool(cho_xuat),
			noi_goi=noi_goi,
		)
	except Exception:
		# Khong day duoc viec sang hang doi thi lam ngay tai cho, con hon la
		# khong lam. Bi cat thi nhip bu moi gio con do.
		frappe.log_error(frappe.get_traceback(), "ban_hang %s: khong day duoc luot cho" % noi_goi)
		with giu_phien():
			cho_ghi_so_roi_phat_hanh(str(ngay), ds, cho_xuat=cho_xuat, noi_goi=noi_goi)


def _job_dang_chay(ten):
	"""Lượt ghi sổ riêng của đơn này còn chờ hoặc đang chạy không.
	True/False; None khi không hỏi được hàng đợi (khi đó coi đơn còn nháp là
	còn chờ, tới trần thời gian thì thôi)."""
	try:
		from frappe.utils.background_jobs import is_job_enqueued
	except Exception:
		return None
	try:
		return bool(is_job_enqueued(hddt_bu.job_ghi_so(ten)))
	except Exception:
		return None


def _trang_thai_lo(ds):
	"""Tên đơn -> docstatus hiện tại trong cơ sở dữ liệu."""
	if not ds:
		return {}
	return {r.name: cint(r.docstatus) for r in frappe.db.get_all(
		"Sales Invoice", filters={"name": ["in", list(ds)]}, fields=["name", "docstatus"],
		limit_page_length=0)}


def cho_ghi_so_roi_phat_hanh(ngay, ds, cho_xuat=True, so_loi=0, noi_goi="cuoi-ngay"):
	"""Đợi các lượt ghi sổ riêng của lô ds xong, rồi mới phát hành và ký (v602).

	Trần chờ do hddt_bu.giay_cho_toi_da quyết: tối đa GIAY_CHO_LO và luôn
	chừa giờ phát hành trước MOC_CUOI_CHO. Hết trần mà còn đơn chưa xong thì
	vẫn phát hành phần đã ghi sổ, đơn còn lại tính là "cần xem lại" và nhịp
	vét, nhịp bù, báo động 23:20 lo tiếp."""
	frappe.set_user("Administrator")
	ds = [str(t) for t in (ds or []) if t]
	het = time.monotonic() + _giay_cho(ngay)
	while True:
		# Hỏi hàng đợi TRƯỚC, đọc sổ SAU (Codex #488 vòng 5). Lượt riêng commit
		# rồi mới rời hàng đợi, nên đơn hàng đợi báo đã xong thì lần đọc sổ
		# ngay sau chắc chắn thấy kết quả của nó. Đọc sổ trước rồi mới hỏi thì
		# đơn xong đúng giữa hai lần bị tính là nháp mà không còn chạy: lọt
		# khỏi cả danh sách ký lẫn lượt tiếp.
		chay = {t: _job_dang_chay(t) for t in ds}
		# Lượt dài đọc trong MỘT giao dịch thì MariaDB trả mãi ảnh chụp cũ
		# (REPEATABLE READ): đơn lượt riêng vừa ghi sổ vẫn hiện là nháp, lượt
		# chờ đợi tới trần rồi báo sai. Đóng giao dịch trước MỖI lần đọc.
		frappe.db.commit()
		tt = _trang_thai_lo(ds)
		if not hddt_bu.con_cho(ds, tt, chay.get) or time.monotonic() >= het:
			break
		time.sleep(hddt_bu.GIAY_NGHI_CHO)
	da_ghi, con = hddt_bu.ket_qua_lo(ds, tt)
	# Lô của hôm trước mà lượt chờ chạy sau nửa đêm: không phát hành, ký ở
	# đây, báo hoãn như mọi tờ ngày cũ (Codex #488 vòng 6, cùng phép với lượt riêng).
	cho_xuat = hddt_bu.con_phat_hanh(cho_xuat, ngay, nowdate())
	if not cho_xuat:
		_bao_hoan_phat_hanh(ngay, da_ghi, con, noi_goi)
		return
	# Hết trần mà hàng đợi xác nhận còn lượt riêng đang chờ, đang chạy: sau
	# lượt phát hành, ký này các đơn đó vẫn ra tờ Chờ ký. Giao một lượt chờ
	# TIẾP cho riêng chúng (Codex #488 vòng 4), đọc trước khi phát hành.
	tiep = hddt_bu.con_cho(ds, tt, chay.get, chi_chac=True)
	if noi_goi == "cuoi-ngay":
		phat_hanh_cuoi_ngay(str(ngay), da_ghi, cint(so_loi) + len(con))
	else:
		phat_hanh_sau_rai(str(ngay), [t for t in ds if cint(tt.get(t)) == 1], con)
	if tiep:
		_giao_tiep(ngay, tiep)


def _giay_cho(ngay):
	"""Số giây lượt chờ còn được đợi cho ngày `ngay`, tính từ bây giờ. Qua nửa
	đêm (ngày của lô khác hôm nay) thì 0, không để giờ trong ngày quay vòng
	về 00:xx mà mở lại cửa chờ (Codex #488 vòng 5)."""
	bay_gio = now_datetime()
	return hddt_bu.giay_cho_toi_da(bay_gio.hour * 3600 + bay_gio.minute * 60 + bay_gio.second,
		cung_ngay=str(ngay)[:10] == bay_gio.strftime("%Y-%m-%d"))


def _giao_tiep(ngay, tiep):
	"""Lượt chờ tiếp cho các đơn còn đang chạy sau trần: chờ, phát hành bù,
	ký riêng chúng (đi đường phát hành sau rải, không ghi đè nhật ký chuỗi).
	Hết giờ trong ngày thì chỉ ghi dấu; nhịp bù và báo động sáng lo tiếp."""
	bay_gio = now_datetime()
	if _giay_cho(ngay) <= 0:
		frappe.log_error("Còn %d đơn đang ghi sổ sau mốc cuối ngày: %s" % (len(tiep), ", ".join(tiep)[:3800]),
			"Vagabond: lượt chờ %s hết giờ" % ngay)
		return
	_giao_luot_cho(ngay, tiep, True, "tiep", "vgb-cho-tiep-%s" % bay_gio.strftime("%Y%m%d%H%M%S"))


def phat_hanh_sau_rai(ngay, xong, con=None):
	"""Sau khi các lượt ghi sổ riêng của một nhịp xuất rải đã xong (v602).

	Giữ đúng phần đuôi của xuất rải trước v602: phát hành bù từng phiếu đã ghi
	sổ qua kịch bản m-invoice (phiếu đã có hoá đơn thì kịch bản bỏ qua), rồi
	KÝ theo lô của ngày. Hook sau ghi sổ chỉ tạo tờ Chờ ký, mà nhịp bù mỗi giờ
	bỏ qua hôm nay tới khi chuỗi 23h đặt cờ ngày; không ký ở đây thì tờ xuất
	rải trong ngày nằm Chờ ký tới tối (Codex #488 vòng 3).

	Ký khi có phiếu đã ghi sổ, không đợi kịch bản báo tạo mới: phiếu thường đã
	được hook phát hành trước, kịch bản báo 0 tờ mới nhưng tờ vẫn chờ ký."""
	loi = []
	if not xong:
		if con:
			frappe.log_error("Còn nháp sau lượt chờ: %s" % ", ".join(con)[:4000], "Nhật ký: xuất rải %s" % ngay)
		return
	bat_ph, bat_ky = _cong_tac_minvoice()
	tao = 0
	if bat_ph:
		khoa2 = _khoa_hddt(cho=5)
		if khoa2 is None:
			return
		try:
			for ten in xong:
				if not _con_trong_ngay(ngay):
					loi.append(QUA_NUA_DEM % ngay)
					break
				try:
					r = _goi_server_script(
						"MInvoice - Phat hanh HD Sales (API)",
						{"che_do": "day", "ngay": ngay, "so_luong": 0, "phieu": ten, "khong_commit": 0},
					)
					tao += cint((r or {}).get("tao_ok"))
					for x in (r or {}).get("loi") or []:
						loi.append(str(x))
				except Exception:
					frappe.log_error(frappe.get_traceback(), "ban_hang: xuat rai %s" % ten)
					loi.append("%s: phát hành lỗi, xem Error Log." % ten)
			if bat_ky and _con_trong_ngay(ngay):
				ky = _ky_theo_lo(ngay, trong_ngay=ngay)
				loi += ky.get("loi") or []
		finally:
			_mo_khoa_dong_bo(khoa2)
	if loi or con:
		frappe.log_error(
			"Ghi sổ %d, phát hành %d, còn nháp %d.\n%s" % (len(xong), tao, len(con or []),
				"\n".join(str(x) for x in loi + ["còn nháp: " + ", ".join(con or [])])[:4000]),
			# v1061: còn nháp là tin tiến độ (nhịp sau làm tiếp, 23:20 và 07:30 có chuông riêng), không phải
			# lỗi. Màn Hôm nay của giám đốc bỏ qua tiêu đề "Nhật ký:" (suc_khoe_thuan.BO_QUA_DAU).
			("Vagabond: phát hành trong ngày %s" if loi else "Nhật ký: xuất rải %s") % ngay,
		)


# ---------------------------------------------------- phat hanh va ky theo lo

KHOA_HDDT = "vgb_phat_hanh_hddt"
MOI_LO_HDDT = 20
TOI_DA_LO_HDDT = 40


def _khoa_hddt(cho=5):
	"""Chi cho MOT viec goi m-invoice phat hanh tai mot thoi diem.

	Luot chay nen cua chuoi cuoi ngay va nhip bu moi gio co the cham nhau
	(23h04 va 23h15). Kich ban m-invoice loc "chua co ma m-invoice" luc bat
	dau, hai luot cung doc mot danh sach roi cung day thi mot bill ra hai to
	hoa don. Khoa tep nhu ben don Sales: tien trinh chet thi he dieu hanh
	tu tha. Khong lay duoc thi tra None, noi goi bo qua luot nay.
	"""
	pila = ExitStack()
	try:
		pila.enter_context(filelock(KHOA_HDDT, timeout=cho))
	except LockTimeoutError:
		pila.close()
		return None
	except Exception:
		pila.close()
		frappe.log_error(frappe.get_traceback(), "ban_hang: khong lay duoc khoa phat hanh HDDT")
		return None
	return pila


def _cong_tac_minvoice():
	"""(phat hanh, ky) doc tu cai dat m-invoice. MOT cong tac cho ca chuoi
	cuoi ngay lan nhip bu; cong tac cu tu_xuat_hddt ben Vagabond Settings
	chi con gac duong Python ma may khong dung nua."""
	try:
		stg = frappe.get_doc("MInvoice Phat Hanh Settings")
		bat_ph = cint(stg.get("enabled"))
		return bat_ph, (bat_ph and cint(stg.get("tu_ky_hang_loat")))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc cai dat m-invoice")
		return 0, 0


QUA_NUA_DEM = "Đã qua nửa đêm: dừng phát hành, ký tờ của ngày %s; tờ còn lại đi đường hoá đơn ngày cũ."


def _con_trong_ngay(ngay):
	"""Bây giờ vẫn còn là ngày `ngay` không (v602, Codex #488 vòng 7)."""
	return hddt_bu.con_phat_hanh(True, ngay, nowdate())


def _phat_hanh_theo_lo(ngay, moi_lo=MOI_LO_HDDT, toi_da_lo=TOI_DA_LO_HDDT, trong_ngay=None):
	"""Goi kich ban phat hanh m-invoice theo tung lo nho cho mot ngay.

	Kich ban tu commit cuoi moi lan goi, nen moi lo la mot moc da luu: bi
	cat giua chung thi mat toi da mot lo chu khong mat ca ngay. Tra ve dict
	da gop (tim_thay, tao_ok, loi).

	trong_ngay: lượt cuối ngày truyền ngày của lô; trước MỖI lô kiểm lại còn
	trong ngày đó không, qua nửa đêm thì dừng (Codex #488 vòng 7). Đường hoá
	đơn ngày cũ gọi không có tham số này vì nó cố ý làm ngày cũ.
	"""
	ds = []
	hddt_cho_xuat.bo_sung_nguon(ngay)
	while True:
		if trong_ngay and not _con_trong_ngay(trong_ngay):
			ds.append({"tim_thay": 0, "tao_ok": 0, "loi": [QUA_NUA_DEM % trong_ngay]})
			break
		try:
			r = _goi_server_script(
				"MInvoice - Phat hanh HD Sales (API)",
				{"che_do": "day", "ngay": str(ngay), "so_luong": moi_lo, "phieu": None, "khong_commit": 0},
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: phat hanh HDDT lo %d" % (len(ds) + 1))
			ds.append({"tim_thay": 0, "tao_ok": 0, "loi": ["Phát hành hoá đơn điện tử lỗi, xem Error Log."]})
			break
		ds.append(r if isinstance(r, dict) else {})
		if not hddt_bu.con_goi_lo_tiep(ds[-1], len(ds), toi_da_lo):
			break
	return hddt_bu.gom_lo(ds)


def _ky_theo_lo(ngay, moi_lo=MOI_LO_HDDT, toi_da_lo=TOI_DA_LO_HDDT, trong_ngay=None):
	"""Ky hang loat theo lo cho mot ngay (chi to cua dung ngay do).
	trong_ngay: như _phat_hanh_theo_lo, kiểm lại trước MỖI lô ký."""
	ds = []
	while True:
		if trong_ngay and not _con_trong_ngay(trong_ngay):
			ds.append({"can_ky": 0, "da_ky": 0, "loi": [QUA_NUA_DEM % trong_ngay]})
			break
		try:
			r = _goi_server_script(
				"MInvoice - Ky hang loat hoa don",
				{"ngay": str(ngay), "phieu": None, "so_luong": moi_lo, "lui": 0},
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: ky HDDT lo %d" % (len(ds) + 1))
			ds.append({"can_ky": 0, "da_ky": 0, "loi": ["Ký hoá đơn hàng loạt lỗi, xem Error Log."]})
			break
		ds.append(r if isinstance(r, dict) else {})
		if not hddt_bu.con_ky_lo_tiep(ds[-1], len(ds), toi_da_lo):
			break
	return hddt_bu.gom_ky(ds)


def _gop_cho_xuat(ph, them):
	"""Cộng kết quả phát hành tờ chờ xuất (#266) vào kết quả lô của ngày.
	Lỗi của phần chờ xuất để riêng ở loi_cho_xuat để nơi gọi cộng một lần."""
	ra = dict(ph or {})
	ra["tim_thay"] = int(ra.get("tim_thay") or 0) + int(them.get("tim_thay") or 0)
	ra["tao_ok"] = int(ra.get("tao_ok") or 0) + int(them.get("tao_ok") or 0)
	ra["loi"] = list(ra.get("loi") or []) + list(them.get("loi") or [])
	ra["loi_cho_xuat"] = list(them.get("loi") or [])
	return ra


def phat_hanh_cuoi_ngay(ngay, xong=0, so_loi=0):
	"""Buoc hai va ba cua chuoi cuoi ngay, chay tren hang doi dai.

	Ghi so xong moi phat hanh, phat hanh xong moi ky. Hai kich ban m-invoice
	KHONG tu kiem cong tac goc nen kiem o day, mot cua cho ca chuoi lan nhip
	bu (vu 37 hoa don hom 10/08 la do hai cong tac noi khac nhau).
	"""
	frappe.set_user("Administrator")
	# v527: tờ CỦA CHÍNH NGÀY NÀY đang giữ cờ "chưa rõ kết quả gửi" (lượt
	# xuất rải bị cắt 300 giây giữa lúc chờ m-invoice, ca 22/09 và 24/09)
	# phải được đối chiếu TRƯỚC nửa đêm. Để qua đêm thì nó thành món nợ ngày
	# cũ và hàng rào chặn cả ngày hôm sau. Gọi ngoài khoá: chay_nen tự lấy.
	hddt_cho_xuat.tu_doi_chieu_co(chi_ngay=[ngay])
	khoa = _khoa_hddt(cho=30)
	if khoa is None:
		frappe.log_error(
			"Lượt phát hành cuối ngày %s bỏ qua vì đang có lượt khác giữ khoá." % ngay,
			"ban_hang cuoi ngay: phat hanh bi trung",
		)
		return
	loi = []
	try:
		bat_ph, bat_ky = _cong_tac_minvoice()
		if bat_ph:
			ph = _phat_hanh_theo_lo(ngay, trong_ngay=ngay)
			loi += ph.get("loi") or []
			# #266: tờ ngày cũ đã ghi sổ được kéo ngày lập sang hôm nay
			# (hddt_cho_xuat) đi cùng lượt, cùng kịch bản, cùng khoá. Qua nửa
			# đêm thì "hôm nay" của lượt này đã sai, không làm (Codex #488 vòng 7).
			if _con_trong_ngay(ngay):
				ph = _gop_cho_xuat(ph, hddt_cho_xuat.phat_hanh(ngay, _goi_server_script, trong_ngay=ngay))
				loi += ph.get("loi_cho_xuat") or []
		else:
			ph = "bỏ qua (tắt ở m-invoice)"
		if bat_ky:
			ky = _ky_theo_lo(ngay, trong_ngay=ngay)
			loi += ky.get("loi") or []
			ky_them = (hddt_cho_xuat.ky(ngay, _goi_server_script, trong_ngay=ngay) if _con_trong_ngay(ngay)
				else {"can_ky": 0, "da_ky": 0, "loi": []})
			ky = {"can_ky": ky.get("can_ky", 0) + ky_them["can_ky"], "da_ky": ky.get("da_ky", 0) + ky_them["da_ky"],
				"loi": (ky.get("loi") or []) + ky_them["loi"]}
			loi += ky_them["loi"]
		else:
			ky = "bỏ qua (tắt ở m-invoice)"
	finally:
		_mo_khoa_dong_bo(khoa)

	nhat_ky = hddt_bu.dong_nhat_ky(
		ngay, now_datetime().strftime("%H:%M"), xong, ph, ky, cint(so_loi) + len(loi)
	)
	frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_nhat_ky", nhat_ky[:500])
	frappe.db.commit()
	# v527: 24/09 lượt này chạy mà 15 bill quầy vẫn nằm lại tới 00:16, và
	# không để lại dấu gì vì chỉ ghi log khi có lỗi. Còn tờ chưa ra thì
	# cũng phải để lại dấu, nhịp bù trước nửa đêm sẽ làm tiếp.
	if not loi and hddt_bu.con_to_chua_ra(ph, ky):
		frappe.log_error(title="Vagabond: phát hành cuối ngày %s còn tờ chưa ra" % ngay, message=nhat_ky)
	if loi:
		frappe.log_error(
			title="Vagabond: phát hành cuối ngày %s" % ngay,
			message=nhat_ky + "\n\n" + "\n".join(str(x) for x in loi)[:4000],
		)


def _ngay_so_hddt_moi_nhat():
	"""NGAY LAP cua to hoa don dien tu mang SO lon nhat. m-invoice danh so
	tang theo ngay lap: ngay nao nho hon ngay nay thi khong phat hanh them
	duoc nua (ma loi 296, bat duoc sang 03/09/2026).

	#266 vong 2, Codex bat dung: to duoc keo di voi ngay lap khac ngay so
	(vgb_hddt_ngay_xuat), nen doc posting_date tran la doc sai. To keo ngay
	lap 10/09 nhung so 09/09 se lam ham nay bao 09/09 trong khi m-invoice da
	sang 10/09, va man hinh lai de nghi giu_ngay cho mot cua da dong.
	Cot moi chi co sau migrate nen co duong lui ve posting_date.

	#266 vong 5, Codex va claude bat dung: ban truoc bat loi roi goi
	frappe.db.rollback() de thu cau du phong. Ham nay duoc goi tu
	minvoice_an_toan.kiem_goi, ma kiem_goi dang GIU khoa dong
	(get_doc for_update=True) va phai giu toi khi luu xong dau cho.
	rollback o day NHA MAT KHOA ay va vut ca phan viec chua commit cua
	chinh lan ghi so dang chay. Nang hon: trong khoang tu luc deploy toi
	luc migrate xong, cot vgb_hddt_ngay_xuat chua ton tai nen cau dau
	HONG MOI LAN GOI, tuc rollback no moi lan xuat hoa don.
	Nay hoi truoc bang has_column, khong bat loi de rollback nua."""
	# Chỉ thiếu cột thật mới dùng posting_date. Lỗi metadata phải thoát ra,
	# nếu không có thể bỏ qua ngày lập đã kéo và mở nhầm cửa kỹ thuật.
	co_cot = bool(frappe.db.has_column("Sales Invoice", "vgb_hddt_ngay_xuat"))
	cau_so = ("""select coalesce(vgb_hddt_ngay_xuat, posting_date) from `tabSales Invoice`
			where docstatus = 1 and ifnull(custom_hddt_so, '') != ''
			order by cast(custom_hddt_so as unsigned) desc limit 1""" if co_cot else
		"""select posting_date from `tabSales Invoice`
			where docstatus = 1 and ifnull(custom_hddt_so, '') != ''
			order by cast(custom_hddt_so as unsigned) desc limit 1""")
	# M-Invoice có thể trả ID thành công nhưng chưa trả số. Khi GetInfoInvoice
	# sau đó lỗi, tờ đã tồn tại thật nhưng custom_hddt_so còn rỗng. Bỏ nó khỏi
	# mốc sẽ cho phép gửi lùi ngày và bị mã 296. Lấy thêm ngày lớn nhất của mọi
	# tờ có custom_minvoice_id, rồi chọn mốc muộn hơn làm biên bảo thủ.
	cau_id = ("""select max(coalesce(vgb_hddt_ngay_xuat, posting_date)) from `tabSales Invoice`
			where docstatus = 1 and ifnull(custom_minvoice_id, '') != ''""" if co_cot else
		"""select max(posting_date) from `tabSales Invoice`
			where docstatus = 1 and ifnull(custom_minvoice_id, '') != ''""")
	try:
		r_so = frappe.db.sql(cau_so)
		r_id = frappe.db.sql(cau_id)
		ngay_so = r_so[0][0] if r_so and r_so[0] else None
		ngay_id = r_id[0][0] if r_id and r_id[0] else None
		return hddt_cho_xuat.ngay_hddt_moi_nhat(ngay_so, ngay_id)
	except Exception:
		# Giữ khóa và báo lỗi cho caller dừng. None chỉ có nghĩa truy vấn
		# thành công nhưng chưa có hóa đơn, không được dùng cho lỗi đọc.
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc so HDDT moi nhat")
		raise


def _dem_hddt_sot(ngay):
	"""Đếm nợ đã ghi sổ bằng dữ liệu ERP, không đăng nhập/nạp/gửi qua API.

	Dùng cùng bộ lọc nguồn/quầy với màn xử lý ngày cũ. Tờ chưa rõ kết quả
	vẫn là nợ cần đối soát, không phải một lệnh cho phép gửi lại.
	"""
	try:
		hddt_cho_xuat.bo_sung_nguon(ngay)
		_stg, nguon, quay = hddt_cho_xuat._cai_dat_minvoice()
		ds = frappe.db.get_all(
			"Sales Invoice",
			filters={"posting_date": getdate(ngay), "docstatus": 1,
				"grand_total": [">", 0], "vgb_huy": ["!=", 1], "vgb_tam_tinh": ["!=", 1]},
			fields=["name", "custom_nguon", "vgb_quay", "custom_minvoice_id", "custom_hddt_id", "custom_hddt_so"],
			limit_page_length=0,
		)
		ten = [d.name for d in ds if hddt_cho_xuat.thuoc_diem_dang_xuat(d, nguon, quay)
			and not hddt_cho_xuat.da_co_hddt(d)]
		so = len(ten)
	except Exception:
		frappe.log_error(giau_khoa(frappe.get_traceback()), "ban_hang: dem HDDT sot")
		raise
	if not so:
		return 0, 0
	tien = 0
	try:
		ds = frappe.db.get_all("Sales Invoice", filters={"name": ["in", ten]},
			fields=["grand_total"], limit_page_length=0)
		if len(ds) != so:
			raise ValueError("Số tờ đổi trong khi đọc tổng tiền")
		tien = sum(flt(d.grand_total) for d in ds)
	except Exception:
		frappe.log_error(giau_khoa(frappe.get_traceback()), "ban_hang: dem tien HDDT sot")
		tien = None
	return so, tien


def canh_bao_hddt_sot():
	"""23h55 moi ngay: to nao da ghi so ma chua co hoa don dien tu thi keu.

	Lop con thieu cua vu 01-02/09/2026: chuoi bi cat giua chung, 95 to nam
	lai hai ngay ma khong ai biet vi khong lop nao co viec keu. Nhu chuong
	don treo: co thi bao nhom Zalo (v604, truoc la thu ke toan) va ghi vao
	nhat ky de man Cai dat hien do, khong co thi im.
	"""
	try:
		frappe.set_user("Administrator")
		ngay = nowdate()
		try:
			so, tien = _dem_hddt_sot(ngay)
		except Exception as e:
			so = None
			cau = ("CẢNH BÁO %s: không đếm được số hóa đơn còn sót (%s). "
				"Chưa thể kết luận đã xuất đủ; cần kiểm tra Nhật ký lỗi.") % (ngay, type(e).__name__)
		else:
			if not so:
				return
			cau = hddt_bu.cau_canh_bao_sot(ngay, so, tien)
		cu = str(cfg().get("tu_ghi_so_nhat_ky") or "")
		if cau not in cu:
			frappe.db.set_single_value(
				"Vagabond Settings", "tu_ghi_so_nhat_ky", (cau + "\n" + cu)[:500]
			)
			frappe.db.commit()
		# Đường thành công ghi đè nhật ký, nên HOÃN của lượt trước đã được gỡ.
		buoc_tiep = (
			"Anh chị mở Cài đặt và Nhật ký lỗi để xác minh phép đếm. Chưa thể kết luận đã xuất đủ."
			if so is None else
			"Anh chị mở Cài đặt > Hóa đơn ngày cũ để đối soát nợ ngày cũ trước, "
			"vì hàng rào đang chặn phát hành. Xử lý xong mới mở Cài đặt > Cuối ngày > Chạy ngay. "
			"Nhịp bù mỗi giờ không thay việc kiểm tra này."
			if ("HOÃN PHÁT HÀNH %s (" % ngay) in cu else
			"Anh chị xử lý ngay trong ca: mở Cài đặt > Cuối ngày > Chạy ngay. "
			"Nếu còn nợ ngày cũ, mở mục Hóa đơn ngày cũ để đối soát trước. "
			"Nhịp bù mỗi giờ không thay việc kiểm tra này."
		)
		# v604: anh Việt 18/10/2026 bỏ email, báo Zalo (tin "Đã ghi sổ mà chưa xuất hoá đơn điện tử").
		from vagabond import kenh_zalo
		kenh_zalo.bao_hoac_ghi_loi(
			"canh_bao", "hoa_don",
			("Chưa đếm được hoá đơn còn sót ngày %s" % ngay if so is None else
				"Còn %d hoá đơn chưa xuất hoá đơn điện tử ngày %s" % (so, ngay)),
			[cau, buoc_tiep, "Không tự đổi ngày hoặc gửi lại tờ chưa rõ kết quả."],
			link=frappe.utils.get_url("/cai-dat-cuoi-ngay"),
			khoa="hddt-sot:%s:%s" % (ngay, "?" if so is None else so), ma_tin="hd_hddt_sot",
		)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: canh bao HDDT sot")


def xuat_rai_trong_ngay():
	"""Nhip 30 phut: bill quay da chot va nam yen du 4 gio thi ghi so va xuat
	hoa don dien tu luon, khong doi 23h.

	Anh Viet 03/09/2026: "nang len 4 tieng, nhung don cuoi ngay thi don lai
	xuat 1 lan luc 23h". Truoc do bill quay nam nhap ca ngay de khach quet
	QR dien cong ty, roi 23h hon 140 to dan vao mot luot va bi cat.

	Chi lam bill cua diem dang bat tu ghi so. Bill thieu dieu kien can
	nguoi xu (thieu phuong thuc, cho duyet tang...) thi bo qua im lang, chuoi
	23h va chuong don treo se noi. Bill chuyen khoan chua ve tien thi de lai,
	luot sau hoi SePay lai.

	Dung CUNG duong voi chuoi cuoi ngay: cung ham ghi so, cung kich ban
	m-invoice, cung hai khoa. Khong co duong rieng nao de sau nay lech.
	"""
	try:
		frappe.set_user("Administrator")
		c = cfg()
		if not cint(c.get("tu_ghi_so_bat") if c.get("tu_ghi_so_bat") is not None else 1):
			return
		cho_xuat = hddt_cho_xuat.xuat_ngay_cu_truoc()
		ngay = nowdate()
		gio = _gio_hop_le(c.get("tu_ghi_so_gio"))
		if not hddt_bu.duoc_rai(
			now_datetime().strftime("%H:%M"), gio, str(c.get("tu_ghi_so_lan_cuoi") or "") == ngay
		):
			return
		quay_bat = sorted(_quay_tu_ghi_so())
		moc = hddt_bu.moc_bill_du_gio(now_datetime())
		truong = [
			"name", "docstatus", "vgb_huy", "vgb_tam_tinh", "vgb_pt_thanh_toan",
			"vgb_ma_tham_chieu", "customer", "vgb_tang_duyet", "custom_nguon", "vgb_quay",
		]
		ds = []
		if quay_bat:
			ds = frappe.db.get_all(
				"Sales Invoice",
				filters={
					"posting_date": ngay,
					"docstatus": 0,
					"vgb_quay": ["in", quay_bat],
					"vgb_tam_tinh": 0,
					"vgb_huy": 0,
					"modified": ["<=", moc],
				},
				fields=truong,
				order_by="modified asc",
				limit_page_length=80,
			)
		# v602: đơn Sales ĐÃ GIAO xong hddt_bu.GIO_CHO_SALES_DA_GIAO giờ cũng xuất
		# rải như bill quầy (anh Việt 18/10/2026), để 23h chỉ còn phần đuôi.
		# Chưa giao thì chưa xuất: khách còn sửa đơn bên Pancake tới lúc nhận.
		ds += _sales_da_giao_du_gio(ngay, truong)
		if not ds:
			return
		try:
			khach_le = _khach_le()
		except Exception:
			khach_le = ""
		# v602: cùng một đường với chuỗi 23h, mỗi bill một lượt chạy riêng.
		# Trước đây vòng này ghi sổ lần lượt 80 bill dưới một khoá rồi phát hành
		# lại từng phiếu: một bill kẹt là cả lượt kẹt (đêm 17/10/2026). Hook sau
		# ghi sổ tự đẩy hoá đơn điện tử; tờ nào hụt thì nhịp bù mỗi giờ làm nốt.
		chon = hddt_bu.chon_de_xep(ds, lambda r: _ly_do_xep(r, khach_le))
		if not chon:
			return
		_xep_ghi_so(chon, ngay, cho_xuat=cho_xuat, nguon="xuat-rai")
		# Codex #488 vòng 2 và 3: số đã XẾP không phải số đã ghi sổ, và sau khi
		# các lượt riêng xong vẫn phải phát hành bù rồi KÝ như vòng cũ (hook sau
		# ghi sổ chỉ tạo tờ Chờ ký). Cả hai việc đi qua lượt chờ, đếm lại từ sổ.
		# Mã lượt theo phút: mỗi nhịp xuất rải một lượt chờ.
		_giao_luot_cho(ngay, chon, cho_xuat, "xuat-rai",
			"vgb-cho-xuat-rai-%s" % now_datetime().strftime("%Y%m%d%H%M"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: xuat rai trong ngay")


def _sales_da_giao_du_gio(ngay, truong):
	"""Đơn Sales nháp của ngày mà vận đơn đã giao xong đủ giờ (v602)."""
	moc = now_datetime() - timedelta(hours=float(hddt_bu.GIO_CHO_SALES_DA_GIAO))
	try:
		hd = frappe.db.get_all("Van Don", filters={
			"trang_thai": hddt_bu.VAN_DON_DA_GIAO, "giao_luc": ["<=", moc], "ngay_giao": ngay,
			"hoa_don": ["is", "set"]}, pluck="hoa_don", limit_page_length=0)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: xuat rai doc van don")
		return []
	if not hd:
		return []
	return frappe.db.get_all("Sales Invoice", filters={
		"name": ["in", sorted(set(hd))], "posting_date": ngay, "docstatus": 0,
		"custom_pancake_id": ["!=", ""], "vgb_quay": ["in", ["", None]], "vgb_tam_tinh": 0, "vgb_huy": 0},
		fields=truong, order_by="creation asc", limit_page_length=80)

# ------------------------------------------------------------ don con treo
#
# Anh Viet 13/08/2026: "tai sao lai khong ghi so va xuat hoa don cho cac don
# ay o nguon sales, toan bo hoa don cuoi ngay phai tu ghi so va tu xuat ma?"
#
# Chuoi cuoi ngay VAN chan dung: don chua chon phuong thuc, don chuyen khoan
# ma ngan hang chua nhan tien thi khong duoc ghi so - ghi so la ghi doanh
# thu, ma tien chua ve thi chua phai doanh thu.
#
# Cai sai KHONG nam o cho chan. Cai sai nam o cho CHAN XONG ROI IM LANG:
# loi chi rot vao Error Log ma khong ai mo Error Log bao gio, nen 149 don
# tu 01-04/08 nam nhap ca nua thang, tong 114 trieu, khong ai hay.
#
# Ba viec o day: don_treo() liet ke ra kem LY DO tung don; canh_bao_don_treo()
# gui thu moi dem khi con don treo; keo_va_ghi_so() xu ly ca loat.

# Cau chu lay tu `ghi_so_dieu_kien` chu KHONG chep lai o day: man "Don con
# treo" va chip "Khong ghi so duoc" tren cac man tinh tien phai noi y het
# nhau ve cung mot don. Hai bang chu song song thi mot ngay nao do sua mot
# ben quen ben kia, va hai man noi hai cau khac nhau (anh Viet 27/08/2026).
LY_DO_TREO = dict(ghi_so_dieu_kien.LY_DO)
LY_DO_TREO["san_sang"] = "Đã đủ điều kiện, chỉ chờ ghi sổ"
# v1122 (anh Việt 27/12/2026): ô cách trả của đơn Sales do MÁY điền khi thấy tiền về, nên còn trống nghĩa là
# máy chưa nhận ra tiền (khách xoá mã đơn trong nội dung chuyển khoản), không phải nhân viên quên chọn. Bill quầy vẫn dùng chua_pt vì thu ngân tự chọn.
LY_DO_TREO["chua_thay_tien"] = "Máy chưa nhận ra tiền khách trả cho đơn này"
# v1229: đơn 0 đồng thì không có tiền nào để máy nhận ra, báo "chưa nhận ra tiền" là chỉ sai việc.
LY_DO_TREO["don_0_dong"] = "Đơn 0 đồng: tặng khách thì chọn Hàng tặng, thiếu giá thì sửa giá"
LY_DO_TREO["tang_chua_khai"] = "Đơn tặng chưa khai xong lý do, ảnh hoặc quản lý duyệt"


def _ly_do_treo(r, sepay):
	"""Vi sao mot don con nam nhap. Tra ma ly do trong LY_DO_TREO."""
	pt = (r.get("vgb_pt_thanh_toan") or "").strip()
	if not pt:
		return "don_0_dong" if r.get("grand_total") is not None and not float(r.get("grand_total")) else "chua_thay_tien"
	if pt == ghi_so_dieu_kien.HANG_TANG:
		tt = (r.get("vgb_tang_duyet") or "").strip()
		if tt == ghi_so_dieu_kien.TANG_TU_CHOI:
			return "tang_tu_choi"
		return "san_sang" if tt == ghi_so_dieu_kien.TANG_DA_DUYET else "tang_cho_duyet"
	try:
		if pt not in _pt_cho_nguon(r.get("custom_nguon")):
			return "pt_sai_nguon"
	except Exception:
		pass
	if not pt_ck.la_ck(pt):
		return "san_sang"
	if (r.get("vgb_ma_tham_chieu") or "").strip():
		return "san_sang"
	g = (sepay or {}).get(str(r.get("custom_pancake_display_id") or "")) or {}
	if flt(g.get("nhan")) >= _can_ck(r) - 1:
		return "san_sang"
	return "chua_ve_tien"


def _loc_don_treo(so_ngay=14, hom_nay=None, ca_hom_nay=0, quay_bat=()):
	"""Bo loc DUY NHAT cua 'Don con treo': man danh sach, con so tren o Trang chu
	va tin 23:55 cung doc o day (Codex kiem v685, UI15: o dem tu ngay 14 ngay
	truoc toi het hom nay theo gio UTC cua trinh duyet, man lai dung ngay
	site tu 14 ngay truoc toi hom qua, nen o hien 11 ma man chi co 3).

	Ngay lay theo ngay cua site (nowdate), tu so_ngay ngay truoc toi HOM QUA:
	don hom nay xem o man ban hang cua diem ban. ca_hom_nay=1 (v1183): tính cả hôm nay, đúng phạm vi tin 23:55.
	Trả DANH SÁCH bộ lọc (Sales, rồi quầy đang bật tự ghi sổ).
	"""
	hom_nay = hom_nay or nowdate()
	tu = add_days(hom_nay, -int(so_ngay or 14))
	return _loc_nhap(["between", [tu, hom_nay if cint(ca_hom_nay) else add_days(hom_nay, -1)]], quay_bat)


@frappe.whitelist()
def dem_don_treo(so_ngay=14):
	"""So tren o 'Don con treo' o Trang chu: dem dung bo loc cua man danh
	sach (_loc_don_treo), khong tu dung bo loc rieng o trinh duyet."""
	_kiem_quyen_doc_luu_don()
	return {"so": sum(frappe.db.count("Sales Invoice", loc) for loc in _loc_don_treo(so_ngay, quay_bat=_quay_tu_ghi_so())),
		"so_ngay": int(so_ngay or 14)}


def _quet_don_treo(so_ngay=14, chi_don=None, ca_hom_nay=0):
	"""Cac don con nhap trong so_ngay ngay gan day, kem ly do: đơn Sales và bill quầy đang bật tự ghi sổ.

	KHONG lay hoa don tam tinh (phieu giu mon, khach chua tra tien) va
	khong lay don da huy mem. Bo loc o _loc_don_treo, dung chung voi
	dem_don_treo. Đơn Sales đọc lý do có hỏi SePay, bill quầy đọc như màn tính tiền; đơn tặng gắn thêm
	chặng (hang_tang.gan_chua_khai) để biết đang chờ ai.

	chi_don: chỉ đọc các đơn có tên này, lọc ngay trong truy vấn (ca kiểm không đọc đơn thật, #592).
	"""
	ds = []
	for loc in _loc_don_treo(so_ngay, ca_hom_nay=ca_hom_nay, quay_bat=_quay_tu_ghi_so()):
		ds += frappe.db.get_all(
			"Sales Invoice",
			filters=loc | ({} if chi_don is None else {"name": ["in", list(chi_don) or [""]]}),
			fields=[
				"name", "docstatus", "posting_date", "grand_total", "customer", "owner",
				"custom_nguon", "custom_pancake_display_id", "vgb_quay",
				"vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "remarks",
				"vgb_tang_duyet", "vgb_tang_loai", "vgb_tang_ly_do", "vgb_tang_y_kien",
				"vgb_tang_ql_tt", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin", "vgb_ngay_ban",
			],
			order_by="posting_date asc, name asc",
			limit_page_length=0,
		)
	ds.sort(key=lambda r: str(r.posting_date))
	sales = [r for r in ds if not (r.get("vgb_quay") or "").strip()]
	sepay = {}
	if sales:
		try:
			sepay = _sepay_theo_don(
				cfg().pancake_shop_id, [r.custom_pancake_display_id for r in sales]
			)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang don treo: doc SePay")
	khach_le = ""
	if len(sales) < len(ds):
		try:
			khach_le = _khach_le()
		except Exception:
			khach_le = ""
	tang = [r for r in ds if (r.get("vgb_pt_thanh_toan") or "").strip() == ghi_so_dieu_kien.HANG_TANG]
	if tang:
		from vagabond import hang_tang

		hang_tang.gan_chua_khai(tang)
	hom_nay = str(getdate(nowdate()))
	_gan_can_ck(ds)  # cả danh sách, một lượt: vòng dưới đi qua mọi tờ (Codex #567)
	for r in ds:
		if (r.get("vgb_quay") or "").strip():
			r["ly_do"] = ghi_so_dieu_kien.ly_do(r, khach_le=khach_le) or "san_sang"
		else:
			r["ly_do"] = _ly_do_treo(r, sepay)
		if r.get("chua_khai"):
			r["ly_do"] = "tang_chua_khai"
		r["ly_do_chu"] = LY_DO_TREO.get(r["ly_do"], r["ly_do"])
		r["hom_nay"] = 1 if str(r.posting_date) == hom_nay else 0
		g = sepay.get(str(r.custom_pancake_display_id or "")) or {}
		r["sepay_nhan"] = int(flt(g.get("nhan")))
	return ds


@frappe.whitelist()
def don_treo(so_ngay=14, ca_hom_nay=0):
	"""Man 'Đơn còn treo' tren app: don nao chua ghi so duoc, va vi sao.

	ca_hom_nay=1: mở từ tin 23:55, đúng phạm vi tin đã đếm."""
	_kiem_quyen_doc_luu_don()
	ds = _quet_don_treo(so_ngay, ca_hom_nay=ca_hom_nay)
	dem, tien = {}, {}
	for r in ds:
		dem[r["ly_do"]] = dem.get(r["ly_do"], 0) + 1
		tien[r["ly_do"]] = tien.get(r["ly_do"], 0) + flt(r.grand_total)
	return {
		"so_ngay": int(so_ngay or 14),
		"rows": ds,
		"tong": len(ds),
		"tong_tien": sum(flt(r.grand_total) for r in ds),
		"dem": dem,
		"tien": tien,
		"ly_do": LY_DO_TREO,
	}


@frappe.whitelist()
def keo_va_ghi_so(ds=None, so_ngay=14, chay_thu=1):
	"""Keo don treo sang ngay hom nay roi ghi so va xuat hoa don.

	Anh Viet chot 13/08/2026 cho lo 149 don ton tu 01-04/08: keo sang ngay
	dang thao tac roi ghi so, de hoa don dien tu mang dung ngay xuat - luat
	bat xuat hoa don trong ngay ban, khong xuat lui ngay duoc.

	Danh doi: bao cao doanh thu theo NGAY cua nhung ngay cu se thieu phan
	nay, nhung doanh thu thang van du va hoa don dien tu khong pham luat.
	Ngay ban that van con trong o ghi chu cua tung don.

	chay_thu=1 chi liet ke, khong ghi gi. Luon chay thu mot lan truoc.
	"""
	_kiem_quyen_ghi_so()
	if not QUYEN_SUA_NGAY & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới kéo được ngày hoá đơn.")
	chay_thu = cint(chay_thu)
	if isinstance(ds, str):
		ds = json.loads(ds) if ds.strip().startswith("[") else [x for x in ds.split(",") if x.strip()]

	treo = _quet_don_treo(so_ngay)
	nhan = set(ds or [])
	if nhan:
		# Chon tay tren app: lam dung nhung don duoc tick.
		cho = [r for r in treo if r.name in nhan]
		# v602: bill QUẦY cũ cũng kéo được khi gọi đích danh (đêm 17/10/2026
		# chuỗi kẹt bỏ lại 28 bill quầy); màn Đơn còn treo vẫn chỉ bày đơn Sales.
		thieu = sorted(nhan - {r.name for r in cho})
		if thieu:
			cho += _bill_quay_nhap_cu(thieu, so_ngay)
	else:
		# Ca loat: chi dung toi don DA DU DIEU KIEN cua NGAY CU. Don hom nay
		# de chuoi cuoi ngay lo, khong keo ngay cua chinh no lam gi; don chua
		# du dieu kien thi keo sang hom nay cung van khong ghi so duoc.
		cho = [r for r in treo if r["ly_do"] == "san_sang" and not r["hom_nay"]]

	kq = {
		"chay_thu": chay_thu,
		"chon": len(cho),
		"keo": 0,
		"da_xep": 0,
		"tien": sum(flt(r.grand_total) for r in cho),
		"loi": [],
		"vi_du": [
			{"don": r.name, "ngay_cu": str(r.posting_date), "ma": r.custom_pancake_display_id,
			 "tien": flt(r.grand_total)}
			for r in cho[:20]
		],
	}
	if chay_thu:
		return kq

	ket = _keo_va_xep([r.name for r in cho], "kéo hoá đơn treo hàng loạt", "hàng loạt", "keo",
		{r.name: r.custom_pancake_display_id for r in cho})
	kq["keo"], kq["da_xep"], kq["loi"] = len(ket["keo"]), ket["da_xep"], [x[1] for x in ket["loi"][:50]]
	return kq


def _keo_va_xep(ds, ly_do, cach, nguon, nhan=None, toi_da=None):
	"""Chuyển các đơn nháp trong ds sang hôm nay rồi xếp ghi sổ từng đơn. MỘT nguồn cho nút của kế toán
	(keo_va_ghi_so) và máy (tu_keo_don_hom_truoc). Không kiểm quyền: nơi gọi tự kiểm.

	toi_da: dừng sau chừng đó đơn chuyển ĐƯỢC; đơn lỗi không tính, nên đơn cũ kẹt không chặn đơn sau.
	Trả {"keo": [tên đã đổi ngày], "da_xep": số, "loi": [(tên, câu)]}."""
	# v602: kéo ngày đi CÙNG cửa với nút Chuyển đơn sang hôm nay
	# (_doi_ngay_ban_nhap): giữ ngày bán gốc cho Kiểm kho, Kiểm bánh (v573) và
	# ghi vết. Rồi xếp mỗi đơn một lượt ghi sổ riêng như chuỗi 23h, không ghi
	# sổ lần lượt trong một yêu cầu web: 62 đơn nhân vài giây là quá giờ chờ
	# của trang, và một đơn kẹt sẽ kéo cả loạt (đêm 17/10/2026).
	moi = nowdate()
	cho_xuat = hddt_cho_xuat.xuat_ngay_cu_truoc()
	xep, keo, loi = [], [], []
	for ten in ds:
		if toi_da and len(xep) >= toi_da:
			break
		try:
			si = frappe.get_doc("Sales Invoice", ten)
			if si.docstatus != 0 or cint(si.get("vgb_huy")) or cint(si.get("vgb_tam_tinh")) or si.get("custom_hddt_so"):
				continue
			if str(si.posting_date) != moi:
				# v1401: đổi ngày là lưu lại, cũng gặp phép kiểm lúc lưu; tờ thiếu thông tin không được kẹt ở đây.
				si.flags.vgb_thieu = []
				_doi_ngay_ban_nhap(si, moi, ly_do, cach)
				keo.append(ten)
			frappe.db.commit()
			xep.append(ten)
		except Exception as e:
			frappe.db.rollback()
			frappe.local.message_log = []
			loi.append((ten, "Đơn %s: %s" % ((nhan or {}).get(ten) or ten, str(e)[:200])))
	da_xep = _xep_ghi_so(xep, moi, cho_xuat=cho_xuat, nguon=nguon)
	frappe.db.commit()
	return {"keo": keo, "da_xep": da_xep, "loi": loi}


# Trần mỗi lượt để không dồn hàng đợi ghi sổ; ba lượt một ngày.
TRAN_KEO_HOM_TRUOC = 40
SO_NGAY_KEO = 14


def _duoc_tu_keo(r, hom_nay):
	"""THUẦN: máy có tự chuyển đơn còn treo này sang hôm nay không.

	Mọi đơn bán của ngày trước, kể cả còn thiếu thông tin (v1401, anh Việt 02/01/2027: không phép kiểm nào được chặn
	xuất hoá đơn). Chỉ trừ phiếu tạm tính, đơn tặng chưa duyệt, đơn 0 đồng chưa có giá. Tính theo ngày bán gốc
	(vgb_ngay_ban): đơn ghi sổ hỏng hoài thì quá SO_NGAY_KEO ngày là thôi, để người xem ở mục Đơn sót hoá đơn. Đơn bán
	năm 2026 cũng chuyển, thuế 10% theo ngày xuất (kế toán trưởng trả lời, anh Việt đồng ý 02/01/2027)."""
	from vagabond import ngay_ban

	nay = getdate(hom_nay)
	if r.get("ly_do") in xuat_khong_chan.KHONG_GHI or getdate(r.get("posting_date")) >= nay:
		return False
	goc = getdate(ngay_ban.ngay_dem(r))
	return (nay - goc).days <= SO_NGAY_KEO


def tu_keo_don_hom_truoc(chi_don=None):
	"""Cron 07:35, 13:35, 21:35: đơn Sales và bill quầy hôm trước nay đã đủ điều kiện thì máy chuyển sang
	hôm nay, ghi sổ, xuất hoá đơn (anh Việt chọn "Máy tự làm" 28/12/2026, thêm bill quầy 30/12/2026 sau
	một bill đủ điều kiện nằm nháp 9 ngày). Chuỗi 23h chỉ quét đơn của chính ngày
	đó, nên tiền về sau nửa đêm là đơn nằm nháp chờ người bấm.

	Đi đúng công tắc "tự ghi sổ" của chuỗi cuối ngày. Báo kế toán số đơn trong bản tin 22:00, không việc
	phải làm. Lượt 21:35 kéo thêm đơn sót hoá đơn máy tự xử được (soat_tu_don.tu_xu). chi_don: danh sách tên của ca kiểm, để không chạm đơn thật (#592)."""
	try:
		c = cfg()
		if not cint(c.get("tu_ghi_so_bat") if c.get("tu_ghi_so_bat") is not None else 1):
			return None
		hom_nay = nowdate()
		treo = _quet_don_treo(SO_NGAY_KEO, chi_don)
		cho = {r.name: r for r in treo if _duoc_tu_keo(r, hom_nay)}
		if chi_don is None and now_datetime().hour >= 21:
			# v1401 (anh Việt 02/01/2027 "Cho luồng automation vào đây"): mỗi tối thêm đơn sót đã giao, không cửa sổ ngày.
			from vagabond import soat_tu_don

			cho.update({t: r for t, r in soat_tu_don.tu_xu(TRAN_KEO_HOM_TRUOC).items() if t not in cho})
		if not cho:
			return None
		ket = _keo_va_xep(list(cho), "đơn hôm trước đã đủ điều kiện", "máy tự chuyển", "keo-tu-dong",
			{t: r.custom_pancake_display_id for t, r in cho.items()}, toi_da=TRAN_KEO_HOM_TRUOC)
		for ten, cau in ket["loi"]:
			loi_gian.ghi("ban_hang tu ghi so, chuyen ngay: %s" % ten, giau_khoa(cau), fr=frappe)
		if ket["keo"]:
			from vagabond import kenh_zalo

			kenh_zalo.bao_hoac_ghi_loi("thong_bao", "hoa_don",
				"Máy đã chuyển %d đơn hôm trước sang hôm nay để ghi sổ và xuất hoá đơn, %s đ. Không cần làm gì" % (
					len(ket["keo"]), _tien(sum(flt(cho[t].grand_total) for t in ket["keo"]))),
				link=frappe.utils.get_url("/don-con-treo"),
				khoa="don-hom-truoc:%s" % now_datetime().strftime("%Y-%m-%d %H:%M"), ma_tin="kt_don_hom_truoc")
		frappe.db.commit()
		return ket
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "ban_hang: tu chuyen don hom truoc")
		return None


def _bill_quay_nhap_cu(ten, so_ngay=14):
	"""Bill quầy còn nháp của NGÀY CŨ (trước hôm nay), đúng tên được gọi, chỉ
	điểm đang bật tự ghi sổ. Không lấy tạm tính, không lấy đơn huỷ."""
	quay = sorted(_quay_tu_ghi_so())
	if not ten or not quay:
		return []
	tu = add_days(nowdate(), -int(so_ngay or 14))
	return frappe.db.get_all("Sales Invoice", filters={
		"name": ["in", list(ten)], "docstatus": 0, "vgb_quay": ["in", quay], "vgb_huy": 0, "vgb_tam_tinh": 0,
		"posting_date": ["between", [tu, add_days(nowdate(), -1)]]},
		fields=["name", "posting_date", "grand_total", "custom_pancake_display_id"], limit_page_length=0)

def _cau_loi_cuoi(vet):
	"""Dòng cuối của traceback là "lớp lỗi: câu". Chỉ giữ câu cho người đọc, bỏ thẻ HTML."""
	dong = [x.strip() for x in str(vet or "").splitlines() if x.strip()]
	if not dong:
		return ""
	cau = re.sub(r"<[^>]+>", " ", re.sub(r"^[\w.]+(Error|Exception|Exists|Link)?: ", "", dong[-1]))
	return giau_khoa(" ".join(cau.split()))[:160]


def _loi_ghi_so_gan_nhat(ten):
	"""{tên đơn: câu lỗi} lần máy ghi sổ hỏng trong 24 giờ qua, để Kế toán biết vì sao đơn đủ điều kiện vẫn nằm nháp.

	Chỉ 24 giờ: tin tối 29/12/2026 chép lại lỗi của đêm 21/12 (hết đợt bánh mùa) trong khi luật chặn đó đã bỏ từ
	23/12, làm mọi người đi thêm đợt hàng vô ích. Đơn còn hỏng thật thì mỗi ngày máy thử lại và ghi lỗi mới
	(loi_gian giãn 6 giờ), nên 24 giờ không bỏ sót."""
	tu = add_to_date(now_datetime(), hours=-24)
	ra = {}
	for t in ten:
		try:
			ds = frappe.get_all("Error Log", filters={"method": loi_gian.cat_tieu_de("ban_hang tu ghi so: %s" % t), "creation": [">=", tu]},
				fields=["error"], order_by="creation desc", limit_page_length=1)
			cau = _cau_loi_cuoi(ds[0].get("error")) if ds else ""
			if cau:
				ra[t] = cau
		except Exception:
			continue
	return ra


def _nhap_qua_lau(chi_don=None):
	"""(số đơn, tiền) còn nháp từ 15 tới 90 ngày trước: máy thôi tự ghi, tin mỗi tối cũng không đếm tới.

	Cùng bộ lọc với màn Đơn còn treo, nên bằng phần chênh khi chọn 90 ngày thay vì 14 ngày."""
	nay = nowdate()
	ds = []
	for loc in _loc_nhap(["between", [add_days(nay, -90), add_days(nay, -SO_NGAY_KEO - 1)]], _quay_tu_ghi_so()):
		ds += frappe.db.get_all("Sales Invoice", filters=loc | ({} if chi_don is None else {"name": ["in", list(chi_don) or [""]]}),
			fields=["grand_total"], limit_page_length=0)
	return len(ds), sum(flt(r.grand_total) for r in ds)


def canh_bao_don_treo(chi_don=None):
	"""23h55 moi ngay: con don nao chua ghi so duoc thi bao ngay.

	Chay SAU chuoi cuoi ngay va sau cac nhip vet, nen con lai la nhung don
	that su can nguoi xu. Khong con don nao thi khong gui gi - khong ai
	muon moi dem nhan mot cai tin "khong co gi".

	v1183 (anh Việt chọn 29/12/2026): MỘT tin cho Sales và Kế toán, đếm cả hôm nay lẫn ngày trước, Sales lẫn
	quầy, link mở đúng tập đã đếm. Đơn tặng nhắc riêng người đang giữ việc. Xem don_chua_ghi.py.
	"""
	try:
		from vagabond import don_chua_ghi as dcg

		ds = _quet_don_treo(14, chi_don, ca_hom_nay=1)
		# Thứ Hai nhắc thêm đơn nháp đã quá 14 ngày (v1229), để không đơn nào lặng lẽ rơi khỏi mọi tin.
		cu = _nhap_qua_lau(chi_don) if getdate(nowdate()).weekday() == 0 else (0, 0)
		# Đơn đã giao mà lập hoá đơn hỏng thì không có nháp nào để đếm, trước đây chỉ nằm trong Error Log (v1350).
		chua_lap = json.loads(cache_get("bh_loi_%s" % nowdate()) or "[]") if chi_don is None else []
		# v1401: soát từ ĐƠN và từ TIỀN, không cửa sổ ngày: đơn chưa từng có tờ hoá đơn nào cũng phải lộ ra.
		from vagabond import soat_tu_don

		sot = soat_tu_don.dong_tin() if chi_don is None else []
		if not ds and not cu[0] and not chua_lap and not sot:
			return
		nhom = dcg.chia(ds, {r.name for r in ds if r["ly_do"] == "san_sang" and r["hom_nay"] and _job_dang_chay(r.name)})
		tin = dcg.soan_tin_toi(nhom, LY_DO_TREO, _loi_ghi_so_gan_nhat([r.name for r in nhom["may_ket"][:8]]), cu=cu, chua_lap=chua_lap, sot=sot)
		if tin:
			from vagabond import kenh_zalo

			kenh_zalo.bao_hoac_ghi_loi("canh_bao", "hoa_don", tin[0], tin[1],
				link=frappe.utils.get_url("/don-con-treo?mo=ca-hom-nay" if ds or cu[0] else "/don-con-treo?mo=don-sot" if sot and not chua_lap else "/doanh-so"),
				khoa="don-treo:%s" % nowdate(), ma_tin="hd_don_chua_ghi_so")
		_nhac_don_tang(nhom)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: canh bao don treo")


def _nhac_don_tang(nhom):
	"""Đơn tặng chưa ghi sổ: nhắc đúng người giữ việc, mỗi người một tin một ngày, không vào nhóm Zalo.

	Chưa khai xong, bị từ chối: người lập; đơn của ngày trước thì thêm quản lý cửa hàng. Chờ quản lý: đúng quản
	lý được chọn. Chờ Giám đốc: Giám đốc. Không tìm ra người lập thì về quản lý cửa hàng, không để rơi."""
	from vagabond import don_chua_ghi as dcg
	from vagabond import hang_tang, kenh_zalo, ten_nguoi

	hom_nay = nowdate()
	quan_ly = [r["u"] for r in hang_tang.ds_quan_ly() if not r["gd"]] if nhom["tang_khai"] else []

	def tin(tay, nguoi, ds, link, ten_lap=None):
		tieu, dong = dcg.soan_tin_tang(tay, ds, ten_lap)
		return (tieu, dong), {"link": frappe.utils.get_url(link), "nguoi_giu": nguoi, "vao_nhom": 0, "chi_giu": 1,
			"khoa": "don-tang:%s:%s:%s" % (tay, "|".join(nguoi) or "chung", hom_nay)}

	for r in nhom["tang_khai"]:
		r["nguoi_lap"] = (r.get("vgb_tang_ql_nguoi_xin") or "").strip() or hang_tang.nguoi_lap(r.name, r.get("owner"))
	for u, ds in dcg.gom_theo_nguoi(nhom["tang_khai"], "nguoi_lap").items():
		if u:
			a, kw = tin("tang_khai", [u], ds, "/don-con-treo?mo=" + (ds[0].name if len(ds) == 1 else "ca-hom-nay"))
			kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", *a, ma_tin="bh_tang_can_khai", **kw)
	cho_ql = [r for r in nhom["tang_khai"] if not r["nguoi_lap"] or dcg.qua_mot_ngay(r, hom_nay)]
	if cho_ql:
		a, kw = tin("tang_khai", quan_ly, cho_ql, "/duyet-tang-tai-quay",
			{r.name: ten_nguoi.ten(r["nguoi_lap"]) if r["nguoi_lap"] else "chưa rõ" for r in cho_ql})
		kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", *a, ma_tin="bh_tang_can_khai", **kw)
	for u, ds in dcg.gom_theo_nguoi(nhom["tang_ql"], "vgb_tang_ql").items():
		a, kw = tin("tang_ql", [u], ds, "/duyet-tang-tai-quay")
		kenh_zalo.bao_hoac_ghi_loi("viec", "ban_hang", *a, ma_tin="bh_tang_cho_ql", **kw)
	if nhom["tang_gd"]:
		a, kw = tin("tang_gd", [], nhom["tang_gd"], "/duyet-don-hang-tang")
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", *a, ma_tin="bgd_tang_cho_duyet", **kw)


def bao_dong_ghi_so_toi():
	"""Cron 5 phút (v602): còn đơn của HÔM NAY mà MÁY chưa ghi sổ xong thì báo Zalo.

	Đêm 17/10/2026 chuỗi kẹt từ 23:03 mà lớp kêu đầu tiên là thư 23:56, lúc
	không ai còn mở máy. Báo sớm khi còn nửa tiếng để bấm Chạy ngay. Chỉ báo ở
	mốc 20 và 45 phút sau giờ chuỗi đã khai (hddt_bu.moc_bao_dong): khai chuỗi
	23:30 thì không báo lúc 23:20 khi chuỗi chưa chạy (Codex #488 vòng 6)."""
	gio = _gio_hop_le(cfg().get("tu_ghi_so_gio"))
	if not hddt_bu.den_luc_bao_dong(now_datetime().strftime("%H:%M"), gio):
		return
	bao_dong_ghi_so(nowdate())


def bao_dong_ghi_so_sang():
	"""Cron 07:30 (v602): HÔM QUA còn đơn máy chưa ghi sổ xong thì báo Zalo ngay đầu ca."""
	bao_dong_ghi_so(add_days(nowdate(), -1))


def bao_dong_ghi_so(ngay, chi_don=None):
	"""Chuông MÁY KẸT: đơn của một ngày đã đủ điều kiện mà vẫn nháp.

	v1183: đơn chờ NGƯỜI (chưa về tiền, chờ duyệt tặng) không kêu ở đây nữa, đã có tin 23:55
	(canh_bao_don_treo). Cùng một nguồn đọc với màn Đơn còn treo (_quet_don_treo).
	Không ném lỗi ra ngoài: đây là chuông, hỏng chuông không được làm hỏng việc khác."""
	try:
		frappe.set_user("Administrator")
		c = cfg()
		if not cint(c.get("tu_ghi_so_bat") if c.get("tu_ghi_so_bat") is not None else 1):
			return None
		rows = [r for r in _quet_don_treo(1, chi_don, ca_hom_nay=1)
			if str(r.posting_date) == str(ngay) and r["ly_do"] not in xuat_khong_chan.KHONG_GHI]
		gio = now_datetime().strftime("%H:%M")
		tin = hddt_bu.soan_bao_dong(str(ngay), gio, len(rows), sum(flt(r.get("grand_total")) for r in rows))
		if not tin:
			return None
		from vagabond import kenh_zalo
		ten = kenh_zalo.bao_hoac_ghi_loi("canh_bao", "hoa_don", tin[0], tin[1],
			link=frappe.utils.get_url("/don-con-treo?mo=ca-hom-nay"),
			khoa="ghi-so-ket:%s:%s" % (ngay, gio), ma_tin="hd_ket_ghi_so")
		frappe.db.commit()
		return ten
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: bao dong ghi so")
		return None

# Khoa bat/tat xuat hoa don dien tu theo DIEM BAN, khong con theo ten nguon.
#
# Truoc 12/08/2026 moi diem mot bo ten nguon rieng ("Tại chỗ - Trần Cao Vân")
# nen danh sach nguon cung dong vai khoa diem ban. Nay hai quay dung chung
# "Tại chỗ" va "Mang về", bat cho quay nay la bat luon quay kia - khong con
# tat rieng duoc mot chi nhanh khi no chua du dieu kien xuat hoa don.
#
# Cat rieng mot danh sach ma quay. Diem nhan don online khong co ma quay
# nen ghi dau @; Server Script doc @ thanh "vgb_quay de trong".
TRUONG_HDDT_QUAY = "vgb_hddt_quay"
HDDT_QUAY_ONLINE = "@"


def _hddt_diem_dang_bat():
	"""Ma cac diem ban dang bat xuat hoa don dien tu.

	Tra None khi chua ai luu theo khoa nay bao gio - de noi goi con biet
	duong doc lai theo kieu cu thay vi hieu nham la tat het.
	"""
	tho = str(cfg_o(TRUONG_HDDT_QUAY) or "").strip()
	if not tho:
		return None
	nhan = {
		x.strip().upper()
		for x in tho.replace(",", "\n").splitlines()
		if x.strip()
	}
	ra = set()
	for d in _diem_ban_hddt():
		khoa = d["quay"].upper() if d["quay"] else HDDT_QUAY_ONLINE
		if khoa in nhan:
			ra.add(d["ma"])
	return ra


@frappe.whitelist()
def cai_dat_cuoi_ngay():
	"""Man Cai dat tren app doc cau hinh chuoi cuoi ngay theo tung diem ban."""
	_kiem_quyen_ban()
	c = cfg()
	quay_bat = [
		q.strip().upper()
		for q in str(c.get("tu_ghi_so_quay") or "").replace(",", "\n").splitlines()
		if q.strip()
	]
	try:
		stg = frappe.get_doc("MInvoice Phat Hanh Settings")
		dang_bat = [
			x.strip()
			for x in str(stg.get("nguon") or "").replace(",", "\n").splitlines()
			if x.strip()
		]
		bat_chung = cint(stg.get("enabled"))
		bat_ky_chung = bat_chung and cint(stg.get("tu_ky_hang_loat"))
	except Exception:
		dang_bat, bat_chung, bat_ky_chung = [], 0, 0
	hddt_diem = _hddt_diem_dang_bat()
	diem = []
	for d in _diem_ban_hddt():
		if hddt_diem is None:
			# Chua ai luu theo khoa diem bao gio: doc lai theo kieu cu, tuc
			# suy tu danh sach nguon. d["nguon"] rong thi all(...) tra True -
			# se bao la dang xuat hoa don trong khi thuc te khong loc ra to
			# nao. Phai kiem rong.
			bat_hddt = 1 if (d["nguon"] and all(n in dang_bat for n in d["nguon"])) else 0
		else:
			bat_hddt = 1 if d["ma"] in hddt_diem else 0
		diem.append(
			{
				"ma": d["ma"],
				"ten": d["ten"],
				# Sales luon tu ghi so; hai quay bat rieng bang danh sach quay.
				"ghi_so": 1 if (d["ma"] == "SALES" or d["quay"] in quay_bat) else 0,
				"hddt": bat_hddt,
				"nguon": d["nguon"],
			}
		)
	return {
		"bat": cint(c.get("tu_ghi_so_bat") if c.get("tu_ghi_so_bat") is not None else 1),
		"gio": _gio_hop_le(c.get("tu_ghi_so_gio")),
		"bat_hddt_chung": bat_chung,
		"bat_ky_chung": cint(bat_ky_chung),
		"diem": diem,
		"lan_cuoi": c.get("tu_ghi_so_lan_cuoi") or "",
		"nhat_ky": c.get("tu_ghi_so_nhat_ky") or "",
		"thue": thue_ban_ra.tom_tat_cai_dat(),
	}


@frappe.whitelist()
def kiem_ky_hieu_hddt():
	"""Hỏi m-invoice dải hoá đơn của năm nay và năm sau đã mở chưa. Chỉ đọc."""
	return thue_ban_ra._kiem_ky_hieu()


@frappe.whitelist()
def luu_cai_dat_cuoi_ngay(bat=None, gio=None, ghi_so=None, hddt=None, thue_8_den=None):
	"""Luu cau hinh chuoi cuoi ngay tu app.

	ghi_so va hddt la danh sach ma diem ban (SALES, TCV, NVHTN). Doi voi
	hoa don dien tu, ma diem ban duoc dich sang danh sach NGUON DON ma bo
	Server Script m-invoice dung de loc.
	"""
	_kiem_quyen_ban()
	if not QUYEN_SUA_NGAY & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới được đổi cấu hình cuối ngày.")
	if isinstance(ghi_so, str):
		ghi_so = frappe.parse_json(ghi_so or "[]")
	if isinstance(hddt, str):
		hddt = frappe.parse_json(hddt or "[]")
	ghi_so = [str(x).strip().upper() for x in (ghi_so or [])]
	hddt = [str(x).strip().upper() for x in (hddt or [])]

	if bat is not None:
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_bat", cint(bat))
	if gio is not None:
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_gio", _gio_hop_le(gio))
	# Sales khong nam trong danh sach quay: don Sales khong mang ma quay.
	quay = [d["quay"] for d in _diem_ban_hddt() if d["quay"] and d["ma"] in ghi_so]
	frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_quay", "\n".join(quay))

	nguon, khoa_quay = [], []
	for d in _diem_ban_hddt():
		if d["ma"] in hddt:
			nguon += d["nguon"]
			khoa_quay.append(d["quay"].upper() if d["quay"] else HDDT_QUAY_ONLINE)
	# Danh sach nguon van phai luu: Server Script loc BANG CA HAI dieu kien,
	# nguon de chan cac hoa don ke toan tu tao tren Desk (khong mang nguon
	# nao) khoi bi xuat hoa don dien tu ngoai y muon.
	frappe.db.set_single_value(
		"Vagabond Settings", TRUONG_HDDT_QUAY, "\n".join(dict.fromkeys(khoa_quay))
	)
	try:
		frappe.db.set_value(
			"MInvoice Phat Hanh Settings",
			"MInvoice Phat Hanh Settings",
			"nguon",
			# Luôn đủ nguồn máy ghi (QR tại bàn, đơn web): lưu màn này không được làm rơi (QT-34).
			"\n".join(hddt_cho_xuat.du_nguon(nguon)),
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: luu nguon xuat HDDT")
	if thue_8_den is not None:
		thue_ban_ra.luu_han_8(thue_8_den)
	frappe.db.commit()
	_ghi_vet_cai_dat(
		"Cấu hình cuối ngày: %s giờ %s, tự ghi sổ [%s], xuất hoá đơn [%s]"
		% ("bật" if cint(bat) else "tắt", _gio_hop_le(gio), ", ".join(ghi_so), ", ".join(hddt))
	)
	return cai_dat_cuoi_ngay()


def _ghi_vet_cai_dat(viec):
	"""Doi mot cau hinh anh huong tien bac thi phai biet ai doi, luc nao."""
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Vagabond Settings",
				"reference_name": "Vagabond Settings",
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass


@frappe.whitelist()
def chay_cuoi_ngay_ngay_bay_gio():
	"""Nut chay tay tren app: lam ngay chuoi cuoi ngay, khong doi toi gio."""
	_kiem_quyen_ban()
	if not QUYEN_SUA_NGAY & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới được chạy tay.")
	# Xoa co "da chay hom nay" de chuoi chiu chay lai, roi goi thang voi
	# bo_qua_gio. KHONG duoc meo bang cach doi tu_ghi_so_gio sang 00:00 nhu
	# truoc: yeu cau web chet giua chung la gio ket vinh vien o 00:00, hom
	# sau chuoi no ngay dau ngay - luc chua co don nao - roi dat co da chay,
	# ca ngay do khong ghi so to nao ma khong ai hieu vi sao.
	frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_lan_cuoi", "")
	frappe.db.commit()
	frappe.clear_cache(doctype="Vagabond Settings")
	tu_ghi_so_cuoi_ngay(bo_qua_gio=True, chay_tay=True)
	return cai_dat_cuoi_ngay()
@frappe.whitelist()
def bu_email_xhd(ngay=None):
	"""Bu email nhan hoa don cho cac don DA dong bo ve ma con trong email.

	Dot dong bo dau (truoc 02/08/2026) khong nhat email trong ghi chu don nen
	nhung don kieu 91145 ve day du ten - MST - dia chi ma trong moi o email.
	Ham nay keo lai don Pancake cua ngay do va chi ghi DUNG o email, khong
	dung den ba truong con lai de khong de len thong tin sales sua tay.

	Chay lai bao nhieu lan cung duoc: don nao co email roi thi bo qua.
	"""
	_kiem_quyen_ban()
	ngay = getdate(ngay or nowdate())
	ds = frappe.get_all(
		"Sales Invoice",
		filters={
			"posting_date": str(ngay),
			"custom_nguon": "Pancake",
			"docstatus": ["<", 2],
			"vgb_xhd_email": ["in", ["", None]],
		},
		fields=["name", "custom_pancake_id", "custom_hddt_so", "custom_minvoice_id", "custom_hddt_id", "vgb_hddt_cho_doi_chieu", "vgb_xhd_ten"],
	)
	if not ds:
		return {"xet": 0, "bu": 0, "ngay": str(ngay)}

	c = cfg()
	k = key(c, "pancake_api_key")
	dau, cuoi = _khoang_unix(str(ngay))
	theo_id = {}
	for o in _keo_don(c, k, "estimate_delivery_date", dau, cuoi):
		theo_id[str(o.get("id"))] = o

	bu = 0
	danh_sach = []
	from vagabond.minvoice_an_toan import ten_mac_dinh, da_gui
	for si in ds:
		if da_gui(si) or ten_mac_dinh(si.get("vgb_xhd_ten")):
			continue  # Đã gửi hoặc chưa xác nhận người mua thì không bù email.
		o = theo_id.get(str(si.custom_pancake_id or ""))
		if not o:
			continue
		mail = _tach_email(_text_don(o))
		if not mail:
			continue
		cuoi = frappe.get_doc("Sales Invoice", si.name, for_update=True)
		if da_gui(cuoi) or ten_mac_dinh(cuoi.get("vgb_xhd_ten")) or cuoi.get("vgb_xhd_email"):
			continue
		frappe.db.set_value("Sales Invoice", si.name, "vgb_xhd_email", mail)
		bu += 1
		danh_sach.append(si.name)
	frappe.db.commit()
	return {"xet": len(ds), "bu": bu, "ngay": str(ngay), "don": danh_sach}


def _khach_cong_no(khach_no, pt):
	"""Kiem khach cho hoa don cong no. Ban cong no BAT BUOC co khach."""
	khach_no = (khach_no or "").strip()
	if (pt or "").strip() != "Công nợ":
		return ""
	if not khach_no:
		frappe.throw("Bán công nợ phải chọn khách hàng để còn theo dõi và thu sau.")
	if not frappe.db.exists("Customer", khach_no):
		frappe.throw("Không có khách hàng %s trong danh mục." % khach_no)
	return khach_no


def _khach_chon(khach_ma):
	"""Khach thu ngan chon tay tren man tinh tien. Sai ma thi bo qua chu
	KHONG chan: tien da thu cua khach roi, khong duoc de mot ma khach hong
	lam ket ca hoa don."""
	ma = (khach_ma or "").strip()
	if not ma:
		return ""
	if not frappe.db.exists("Customer", ma):
		return ""
	return ma


def _khach_moi_tai_quay(nguon, dien_thoai, ten, khach_no="", khach_ma=""):
	"""v989 (quầy TCV 23/12/2026: "khách tạo hôm qua, hôm nay nhập số không ra").

	Thu ngân gõ tên và số của khách mới rồi lưu hoá đơn thì trước đây số chỉ nằm
	trong ghi chú, không ai có hồ sơ. Nay dựng hồ sơ và hoá đơn đứng tên khách đó.
	Chỉ gắn để biết khách và tích điểm, KHÔNG đưa vào phép tính khuyến mãi: số
	tiền phải đúng con số thu ngân đang thấy. Đơn web xác nhận tại quầy mượn
	nguồn Mang về (cờ vgb_nguon_luat) thì không đi đường này."""
	if (khach_no or "").strip() or not (dien_thoai or "").strip():
		return ""
	if nguon not in NGUON_TAO_KHACH or frappe.flags.get("vgb_nguon_luat"):
		return ""
	from vagabond import thanh_vien

	if (khach_ma or "").strip():
		# Màn đã tự gắn hồ sơ theo số: thu ngân gõ tên thật thì đổi tên tạm.
		thanh_vien.dat_ten_that(khach_ma.strip(), dien_thoai, ten)
		return ""
	return thanh_vien.ghi_danh(dien_thoai, ten)[0]


def mo_ta_dong(ten_mon, cbo="", tc="", gcm=""):
	"""Mô tả dòng hoá đơn: tên món, rồi dòng combo (◈), tuỳ chọn pha chế trong
	ngoặc vuông, ghi chú riêng của món (※). Màn bill quầy đọc ngược đúng ba dấu
	này (10-bill-quay.js monTuDoc). Rỗng khi không có gì thêm. THUẦN."""
	cbo, tc, gcm = (cbo or "").strip(), (tc or "").strip(), (gcm or "").strip()
	if not (tc or gcm or cbo):
		return ""
	ra = ten_mon
	if cbo:
		ra += "\n%s %s" % (DAU_COMBO, cbo[:120])
	if tc:
		ra += "\n[%s]" % tc[:200]
	if gcm:
		ra += "\n%s %s" % (DAU_GC_MON, gcm[:200])
	return ra


def _dung_dong_mon(r):
	"""Một dòng giỏ (item_code, qty, rate, tuy_chon, ghi_chu, combo, combo_ma)
	-> một dòng hoá đơn. MỘT chỗ dựng dòng cho màn Tính tiền (tao_don_tay), màn
	sửa bill (pos_sua_don) và cửa nhận đơn gọi món tại bàn (goi_mon_ban), v638.

	Tuy chon pha che kieu Fabi (it duong, it da, da rieng...) - chi la ghi chu
	0 dong tren dong mon, khong doi tien (anh Viet 09/08/2026). Ghi chu RIENG
	cua tung mon (anh Viet 10/08/2026): voi don food app day chinh la cho mang
	ma don, in len tem dan mon de shipper doc ma nhan dung tui."""
	ma = (r.get("item_code") or "").strip()
	d = {"item_code": ma, "qty": flt(r.get("qty") or 0), "rate": flt(r.get("rate") or 0)}
	cbo = (r.get("combo") or "").strip()
	if r.get("combo_ma"):
		cb = frappe.get_doc("Vagabond Combo", r["combo_ma"])
		if ma not in [x.item_code for x in cb.dong]:
			frappe.throw("Món %s không thuộc combo %s." % (ma, cb.name))
		cbo = "%s - %s" % (cb.get("ma_hang") or cb.name, cb.ten)
	tc, gcm = r.get("tuy_chon") or "", r.get("ghi_chu") or ""
	if (tc or "").strip() or (gcm or "").strip() or cbo:
		d["description"] = mo_ta_dong(frappe.db.get_value("Item", ma, "item_name") or ma, cbo, tc, gcm)
	return d


@frappe.whitelist()
def tao_don_tay(
	ngay=None,
	nguon="GrabFood",
	ma_don="",
	ten_khach="",
	dien_thoai="",
	items=None,
	giam_gia=0,
	phi_ship=0,
	pt=None,
	ma_tham_chieu=None,
	quay=None,
	ghi_chu="",
	tam_tinh=0,
	so_ban="",
	xhd_ten="",
	xhd_mst="",
	xhd_dia_chi="",
	xhd_email="",
	khach_no="",
	ctkm_ap=None,
	ma_voucher="",
	combo_ap=None,
	otp_km="",
	khach_ma="",
	ve_diem="",
	gia_theo_diem=0,
):
	"""Nhap tay doanh thu tu kenh khong co API.

	Nguon don: 4 san (GrabFood, BeFood, GreenSM Food, ShopeeFood), Khach si,
	Tai cho tung chi nhanh. San co Giam gia (chiet khau san) nen nhan
	giam_gia rieng, tru vao Grand Total giong giam gia don Pancake.

	Don san: ma don ben app CHINH LA ma tham chieu doi soat, chi nhap mot lan.
	Don quay: sales chon phuong thuc rieng roi nhap so tham chieu bill.

	Khuyen mai (11/08/2026): may khach chi gui LEN ma chuong trinh, ma voucher
	va combo da bam. So tien giam do MAY CHU tu tinh lai tu gio hang - tuyet
	doi khong nhan so tien giam tu may khach, khong thi ai mo Devtools cung
	tu ha bill cua minh ve 0.
	"""
	_kiem_quyen_ban()
	ngay = getdate(ngay or nowdate())
	if isinstance(items, str):
		items = json.loads(items or "[]")
	rows = []
	doi_combo = 0
	for r in items or []:
		ma = (r.get("item_code") or "").strip()
		if not ma or not frappe.db.exists("Item", ma):
			frappe.throw("Không có mã hàng %s trong hệ thống." % (ma or "(trống)"))
		sl = flt(r.get("qty") or 0)
		if sl <= 0:
			frappe.throw("Số lượng của %s phải lớn hơn 0." % ma)
		# Codex PR #532 vòng 7: dòng combo lấy giá thành phần từ cấu hình combo
		# trên máy chủ, không theo giá máy khách gửi.
		doi_combo += _gia_combo_may_chu(r, ma)
		rows.append(_dung_dong_mon(r))
	if not rows:
		frappe.throw("Đơn chưa có món nào.")

	# Chot nguon va diem ban TRUOC khi tinh khuyen mai: chuong trinh co the
	# gioi han theo quay, ma neu doan quay sau khi da tinh thi hoa don mang
	# mot quay con khuyen mai lai xet mot quay khac.
	nguon = NGUON_CU.get((nguon or "").strip(), (nguon or "").strip())
	if nguon not in [n["v"] for n in _nguon_don()]:
		frappe.throw("Nguồn đơn %s không có trong danh mục." % (nguon or "(trống)"))
	quay = _quay_cua_nguon(nguon, quay)
	# v1372: đơn khách trả trước trên web (cờ chỉ máy chủ đặt) do Sales hoặc quầy xác
	# nhận, tiền đã thu, nên không qua cửa tính tiền.
	if not frappe.flags.vgb_gia_chot:
		cua_tinh_tien.kiem(quay, ngay)
	khach_sdt = _khach_moi_tai_quay(nguon, dien_thoai, ten_khach, khach_no, khach_ma)
	# v631 (anh Việt 02/11/2026): điểm có bảng giá riêng (NVH) thì máy chủ đặt
	# lại giá các món có giá ở điểm đó, TRƯỚC khi tính khuyến mãi, để không ai
	# sửa tay giá trên máy khách. Món chưa khai giá riêng giữ giá chung.
	# Codex PR #532: chỉ dòng combo máy chủ đã xác nhận (có mã combo, vừa kiểm
	# thành phần ở vòng trên) mới giữ giá; nhãn combo tự gửi không được miễn.
	# Màn quầy mới gửi gia_theo_diem=1: giá trên máy lệch giá điểm (quản lý vừa
	# đổi bảng giá) thì CHẶN để thu ngân không thu theo tổng cũ; màn cũ chưa tải
	# lại vẫn được máy chủ tự sửa giá như trước.
	gia_diem_tao = diem_ban.gia_rieng_cua_quay(quay)
	mien_tao = diem_ban.dong_combo_tao(items)
	doi_gia = doi_combo + diem_ban.ap_gia_diem(items, rows, gia_diem_tao, mien_tao)
	if cint(gia_theo_diem):
		# Codex PR #532 vòng 3: màn quầy mới tính giá bằng đúng hai nguồn (giá
		# điểm, không có thì giá chung danh mục), nên máy chủ đối chiếu cả giá
		# chung: món vừa bị bỏ giá riêng mà giỏ còn giá cũ thì cũng chặn.
		# Màn nhập đơn tay (08) không gửi cờ, giữ giá gõ tay như trước.
		gia_chung = diem_ban.doc_gia_chung(items, gia_diem_tao)
		from vagabond import phi_giao as _pg0

		doi_gia += diem_ban.ap_gia_chung(items, rows, gia_diem_tao, mien_tao, gia_chung, (_pg0.MA_PHI_GIAO,))
	if doi_gia and cint(gia_theo_diem):
		frappe.throw(diem_ban.cau_gia_vua_doi(doi_gia), title="Giá vừa đổi")

	# --- Khuyen mai: may chu tu tinh lai, khong tin so tu may khach ---
	# Tinh trên gio hang GOC (chua co phi giao) - khong ai duoc giam gia
	# tren phi ship.
	km_kq, km_giam = None, 0.0
	# v607 (anh Việt 21/10/2026): khách chọn qua số điện thoại (khach_ma) có
	# hạng giảm giá thì cũng phải tính, kể cả khi không chọn chương trình nào.
	# Trước đây chỉ truyền khach_no nên cả ưu đãi hạng lẫn chương trình "Theo
	# hạng khách" không bao giờ thấy khách vừa nhập số điện thoại.
	# Codex PR #503: mã gắn người nhận (quà chào mừng, voucher tin Zalo) mà
	# thu ngân chưa chọn khách thì hoá đơn thuộc người nhận, để tích điểm và
	# chăm sóc đúng người. Đã chọn khách thì khuyen_mai.tinh tự kiểm có khớp.
	if (ma_voucher or "").strip() and not (khach_no or "").strip() and not (khach_ma or "").strip():
		from vagabond import khuyen_mai as _km0

		khach_ma = _km0.khach_cua_ma(ma_voucher) or khach_ma
	khach_km = khach_no or khach_ma or None
	# v1183: đơn Hàng tặng xuất đủ giá, không tính ưu đãi, không trừ lượt, mã hay điểm của khách.
	tang = not cint(tam_tinh) and (pt or "").strip() == ghi_so_dieu_kien.HANG_TANG
	if tang:
		giam_gia, ctkm_ap, combo_ap, ma_voucher, khach_km, ve_diem = 0, None, None, "", None, ""
	if ctkm_ap or combo_ap or (ma_voucher or "").strip() or khach_km:
		from vagabond import khuyen_mai as _km

		# Codex #460: cùng giao thức giữ lượt với đơn web (khoá chương trình,
		# tính lại trên ảnh chụp mới). Khoá giữ tới lúc ghi lượt và commit
		# ngay sau khi lưu hoá đơn bên dưới.
		km_kq = _km.tinh_co_khoa(
			items,
			ctkm=ctkm_ap,
			ma=ma_voucher,
			combo=combo_ap,
			quay=quay,
			nguon=nguon,
			khach=khach_km,
			sdt=dien_thoai,
			ngay=ngay,
		)
		km_giam = flt(km_kq.get("tong_giam"))
		if km_kq.get("can_otp"):
			_otp_kiem(otp_km, "áp khuyến mãi")
		if km_kq.get("bo"):
			# Chuong trinh bi loai o buoc chot ma tren man hinh van hien:
			# bao ro cho thu ngan biet, khong im lang thu it tien hon roi
			# de khach cai nhau o quay.
			frappe.msgprint(
				"Không áp được: "
				+ "; ".join(
					"%s (%s)" % (b.get("ten"), b.get("ly_do")) for b in km_kq["bo"]
				),
				indicator="orange",
			)

	# Phi giao: gom ve MOT dong qty 1 (Loan Anh 18/09/2026, xem phi_giao.py).
	# Thu ngan lo chon mon "Phi Dich Vu Van Chuyen" tu danh muc roi bam cong
	# so luong thi vao so van la mot dong dung so tien, khong phai 4 x 1.000.
	from vagabond import phi_giao as _pg

	rows = _pg.gom(rows, phi_ship)
	if rows and _pg.la_phi_giao(rows[-1].get("item_code")):
		_item_phi_giao()  # bao dam item ton tai
	hop_le = _pt_cho_nguon(nguon)
	tam_tinh = frappe.utils.cint(tam_tinh)
	if tam_tinh:
		# Bill TAM TINH (y Felix 09/08/2026): khach chua thanh toan, chi in
		# phieu tam tinh giu mon - ban dat thanh toan chung cuoi buoi, hoac
		# don sale in kem QR cho khach xac nhan. Chua biet khach tra kieu gi
		# nen chua co phuong thuc; cashier chot sau bang pos_chot.
		pt = ""
		ma_don = (ma_don or "").strip()
		ma_tc = ""
	else:
		# San chi mot phuong thuc, may tu chon cho sales khoi bam thua.
		pt = _kiem_pt(pt or (hop_le[0] if len(hop_le) == 1 else ""), nguon)
		if not pt:
			frappe.throw("Chưa chọn phương thức thanh toán cho đơn %s." % nguon)
		ma_don = (ma_don or "").strip()
		if len(hop_le) == 1:
			# Don san: ma don ben app chinh la ma tham chieu.
			ma_tc = _chuan_ma_tham_chieu(pt, ma_tham_chieu or ma_don)
			ma_don = ma_tc
		else:
			ma_tc = _chuan_ma_tham_chieu(pt, ma_tham_chieu)
		_kiem_trung_ma(pt, ma_tc)
	ma_nguon = re.sub(r"[^A-Z0-9]", "", _bo_dau(nguon).upper())[:14] or "KHAC"
	# Ma noi bo mang theo NGAY: cac san quay vong ma don (GrabFood dung lai
	# GF-572 sau vai ngay) nen neu chi lay <nguon>-<ma don> thi don moi dung
	# ma cu se vuong khoa duy nhat, nhan vien khong nhap duoc don that.
	pid = "%s-%s-%s" % (
		ma_nguon,
		str(ngay).replace("-", ""),
		ma_don or ma_tc or frappe.generate_hash(length=8),
	)
	# Trung ngay trung ma van cho luu (may tu them hau to) - khong chan tay
	# nhan vien nua; danh sach se hien chip "Trùng mã" de ke toan soat lai.
	goc, lan = pid, 1
	while frappe.db.exists("Sales Invoice", {"custom_pancake_id": pid}):
		lan += 1
		pid = "%s-%d" % (goc, lan)
	si = frappe.new_doc("Sales Invoice")
	si.update(
		{
			"company": _cong_ty(),
			# Ban cong no thi hoa don phai mang ten khach that, khong duoc
			# de "khach le" - khong thi cuoi thang khong biet doi ai (anh
			# Viet 11/08/2026). Cac truong hop con lai van la khach le.
			# Thu ngan chon duoc khach ngay tren man tinh tien (anh Viet
			# 11/08/2026): chon roi thi hoa don mang ten khach do, khong don
			# vao "Khach le Online" nua - co vay moi cham soc theo hang va
			# chuc mung sinh nhat duoc.
			"customer": _khach_cong_no(khach_no, pt) or _khach_chon(khach_ma) or _khach_chon(khach_sdt) or _khach_le(),
			"posting_date": str(ngay),
			"set_posting_time": 1,
			"due_date": str(ngay),
			"update_stock": 0,
			"custom_pancake_id": pid,
			"custom_pancake_display_id": ma_don,
			"custom_nguon": nguon,
			"vgb_pt_thanh_toan": pt,
			"vgb_ma_tham_chieu": ma_tc,
			"vgb_quay": (quay or "").strip(),
			"vgb_so_ban": str(so_ban or "").strip(),
			"vgb_tam_tinh": tam_tinh,
			"vgb_ghi_chu": (ghi_chu or "").strip(),
			"vgb_xhd_ten": XHD_MAC_DINH,
			"apply_discount_on": "Grand Total",
			# Cong phan giam rieng vao - xem _giam_rieng.
			"discount_amount": flt(giam_gia) + km_giam + _giam_rieng(si),
			"remarks": "%s #%s - %s%s%s"
			% (
				nguon,
				ma_don or "?",
				(ten_khach or "Khách lẻ").strip(),
				" - " + dien_thoai.strip() if (dien_thoai or "").strip() else "",
				" - Quầy " + (quay or "").strip() if (quay or "").strip() else "",
			),
		}
	)
	for r in rows:
		si.append("items", r)
	# Khach can hoa don cong ty va doc thong tin ngay tai quay thi dien luon.
	so_mst, loi_mst = hoa_don_vat.doc_mst(xhd_mst)
	if loi_mst:
		frappe.throw(loi_mst)
	# v1121: cơ quan nhà nước, trường, hội, khách nước ngoài không có mã số thuế thì chỉ cần tên.
	if so_mst or not nguoi_mua_con_trong({"vgb_xhd_ten": xhd_ten}):
		if not (xhd_ten or "").strip():
			frappe.throw("Có mã số thuế thì phải có tên pháp nhân.")
		if hoa_don_vat.thieu_ten_rieng(xhd_ten):
			frappe.throw(hoa_don_vat.LOI_TEN_CUT)
		si.vgb_xhd_ten = (xhd_ten or "").strip()
		si.vgb_xhd_mst = so_mst
		_chan_dia_chi_lan(xhd_dia_chi)
		si.vgb_xhd_dia_chi = hoa_don_vat.sach_dia_chi_xhd(xhd_dia_chi)
		si.vgb_xhd_email = (xhd_email or "").strip()
	# Luu vet cac chuong trinh da ap ngay tren hoa don de bill in ra co dong
	# "Khuyen mai" va ke toan mo hoa don len la thay ngay, khoi phai doi
	# chieu sang bang ghi vet.
	if km_kq and km_kq.get("ap"):
		try:
			si.vgb_km = json.dumps(km_kq["ap"], ensure_ascii=False)[:2000]
		except Exception:
			pass
	si.flags.ignore_permissions = True
	si.save()
	# Codex #460: ghi lượt khuyến mãi TRƯỚC commit hoá đơn, trong cùng giao
	# dịch còn giữ khoá chương trình (tinh_co_khoa), để đơn web hay quầy khác
	# đang chờ khoá thấy đúng số lượt khi được chạy.
	if km_kq and km_kq.get("ap"):
		try:
			from vagabond import khuyen_mai as _km

			_km.ghi_su_dung(
				km_kq,
				si_name=si.name,
				quay=quay,
				nguon=nguon,
				khach=khach_no or ten_khach,
				sdt=dien_thoai,
				ngay=ngay,
				cach_duyet=("OTP" if km_kq.get("can_otp") else ""),
			)
		except Exception:
			frappe.log_error(
				title="Vagabond: ghi vet khuyen mai sau don tay",
				message=frappe.get_traceback(),
			)
	frappe.db.commit()

	# Tru diem cua khach, neu thu ngan da xin ma va khach da xac nhan ngay
	# tren man tinh tien (anh Viet chot luong nay 19/08/2026).
	#
	# Dat SAU si.save() chu khong truoc: so diem duoc kiem lai lan cuoi tren
	# grand_total THAT cua to hoa don vua luu, chu khong tren con so may
	# khach gui len - QT-19. Xem diem_otp.dung_ve.
	#
	# KHONG boc trong try. Tru diem hong ma van tra ve "da chot bill" thi
	# khach ra ve tuong da duoc giam, con bill thi thu du tien. Loi phai noi
	# ra tai quay, luc con sua duoc.
	diem_da_tru = None
	if (ve_diem or "").strip():
		from vagabond import diem_otp as _diem

		diem_da_tru = _diem.dung_ve(ve_diem.strip(), si.name)
		frappe.db.commit()
		si.reload()

	# Don kenh khac co banh o thi tru ngay tren bang kiem banh, khong doi
	# lich 5 phut (y Loan Anh 08/08/2026 - truoc day phai tao them mot don
	# Pancake gia chi de tru so, thanh ra mot khach hai bill).
	try:
		from vagabond.kiem_banh import cap_nhat_don_khac

		if any(str(r["item_code"]).upper().startswith(("BAWC", "BAWS")) for r in rows):
			cap_nhat_don_khac(ngay)
	except Exception:
		frappe.log_error(title="Vagabond: tru kiem banh sau don tay", message=frappe.get_traceback())

	return {
		"name": si.name,
		"grand_total": si.grand_total,
		"tru_diem": diem_da_tru,
		# v989: hoá đơn vừa gắn khách theo số điện thoại (hồ sơ mới hoặc có sẵn).
		"khach_sdt": khach_sdt if si.customer == khach_sdt else "",
		# Khoi diem de IN LEN BILL (anh Viet 13/08/2026). Tinh o day chu
		# khong doi hook on_submit: luc in bill hoa don thuong con la ban
		# nhap chua ghi so, diem thuc su chi cong khi ghi so - nhung khach
		# dang dung o quay va can biet ngay minh duoc bao nhieu diem.
		"diem": _khoi_diem_bill(si),
	}


def _khoi_diem_bill(si):
	"""So diem khach duoc tich cua rieng hoa don nay, kem so du hien co.

	Dung DUNG cong thuc cua khach_hang.cong_diem_hoa_don de con so in tren
	bill khong bao gio lech voi so thuc cong vao so diem."""
	try:
		from vagabond import khach_hang as _kh

		kh = _kh._khach_that(si)
		if not kh:
			return None
		hang = _kh._hang_cua(kh)
		if not hang:
			return None
		ty_le = flt(hang.get("tich_diem"))
		ten = frappe.db.get_value("Customer", kh, "customer_name") or kh
		du = flt(frappe.db.get_value("Customer", kh, "vgb_diem"))
		tich = round(flt(si.grand_total) * ty_le / 100.0) if ty_le > 0 else 0

		# Hoa don DA ghi so thi diem da vao so du roi. Bill in lai phai lay
		# dung so da cong va KHONG cong them lan nua, khong thi to bill in
		# lai bao khach co gap doi diem thuc te (thay khi chay that
		# 13/08/2026 tren HDB-2026-01604).
		da = frappe.db.sql(
			"select sum(diem) from `tab%s` where hoa_don = %%s and loai = %%s"
			% _kh.SO_DIEM,
			(si.name, "Tich tu hoa don"),
		)
		da_cong = flt((da or [[0]])[0][0])

		# Diem khach DA TRU vao chinh don nay (tinh nang tru diem co tu
		# v181). Khong doc con so nay thi bill in ra noi khach "duoc cong
		# 17.900 diem" ma khong he nhac toi 30.000 diem ho vua tieu, va so
		# du in ra cung khong khop voi so ho tu nham trong dau.
		dung = 0.0
		try:
			from vagabond import diem_otp as _dot

			dung = flt(
				(
					frappe.db.sql(
						"select sum(diem) from `tab%s` where hoa_don = %%s and loai in (%%s, %%s)"
						% _kh.SO_DIEM,
						# Gom ca but hoan: bo dung diem roi thi bill khong in "da dung".
						(si.name, _dot.LOAI_TRU, _dot.LOAI_HOAN),
					)
					or [[0]]
				)[0][0]
			)
		except Exception:
			dung = 0.0
		dung = abs(dung)

		chung = {
			"khach": kh,
			"ten": ten,
			"hang": hang.get("name") or "",
			"ty_le": ty_le,
			"dung": dung,
			"giam_diem": flt(si.get("vgb_giam_diem")),
		}
		if da_cong:
			# du la o tong hop, DA gom ca but tich lan but tru cua don nay.
			# Muon ra so du truoc don thi phai go CA HAI ra, khong thi con
			# so "truoc don" van con dinh phan khach vua tieu.
			chung.update({"tich": da_cong, "du_truoc": du - da_cong + dung, "du_sau": du})
			return chung
		chung.update({"tich": tich, "du_truoc": du + dung, "du_sau": du + tich})
		return chung
	except Exception:
		# In bill KHONG duoc hong vi khoi diem. Thieu thi bill van ra, chi
		# la khong co dong diem.
		frappe.log_error(frappe.get_traceback(), "ban_hang: khoi diem bill loi")
		return None


@frappe.whitelist()
def pos_bill_them(name=None):
	"""Phan in them cua mot bill da luu: diem thanh vien va ten thu ngan.

	Duong IN LAI khong di qua tao_don_tay nen khong co san hai thong tin
	nay. Quan trong nhat la THU NGAN: ban in lai phai ghi ten nguoi da bam
	bill, khong phai ten nguoi dang cam may in - neu khong thi in lai mot
	bill cua ca truoc se doi sang ten nguoi ca sau."""
	_kiem_quyen_ban()
	name = (name or "").strip()
	if not name or not frappe.db.exists("Sales Invoice", name):
		return {"diem": None, "thu_ngan": ""}
	si = frappe.get_doc("Sales Invoice", name)
	from vagabond import ten_nguoi as _tn

	return {
		"diem": _khoi_diem_bill(si),
		"thu_ngan": _tn.ten(si.owner or ""),
		# Nguoi ban di kem BAN IN. Anh Viet chot 02/09/2026: to hoa don in
		# ra phai co ten nguoi ban, khong chi ten thu ngan. Hai vai thuong
		# la mot nguoi tai quay, nhung don online thi khac han nhau.
		"nguoi_ban": _tn.ten((si.get("vgb_nguoi_ban") or "").strip() or si.owner or ""),
	}


@frappe.whitelist()
def ai_lam_gi(name=None):
	"""Ai đã làm gì trên một hoá đơn: bán, sửa, huỷ, cấp mã dùng điểm.

	Anh Việt chốt 02/09/2026: *"Tên người huỷ, sửa, người cấp OTP cũng cần
	hiển thị trong hoá đơn trên app để quy trách nhiệm."*

	MỘT cửa duy nhất cho cả hai màn hoá đơn và cho bản in, thay vì mỗi màn
	tự đi tra một kiểu. Trả về TÊN người, không trả địa chỉ thư.

	Chỉ ĐỌC. Không sửa gì trên hoá đơn, nên gọi lúc nào cũng an toàn.
	"""
	_kiem_quyen_ban()
	name = (name or "").strip()
	if not name:
		return {}
	si = frappe.db.get_value(
		"Sales Invoice", name,
		["name", "owner", "creation", "modified_by", "modified",
		 "vgb_huy", "vgb_huy_boi", "vgb_huy_luc", "vgb_huy_ly_do",
		 "vgb_lan_sua", "docstatus", "vgb_nguoi_ban"],
		as_dict=True,
	)
	if not si:
		return {}
	from vagabond import ten_nguoi as _tn

	ra = {
		"ma": si.name,
		# O nguoi ban dung TRUOC nguoi lap: nguoi lap chi la nguoi bam nut,
		# co the la tai khoan may. Xem vagabond/nguoi_ban.py.
		"nguoi_ban": _tn.ten((si.get("vgb_nguoi_ban") or "").strip() or si.owner),
		"nguoi_ban_ma": (si.get("vgb_nguoi_ban") or "").strip(),
		"nguoi_lap": _tn.ten(si.owner),
		"ban_luc": str(si.creation or "")[:16],
		"lan_sua": cint(si.get("vgb_lan_sua")),
		"nguoi_sua": "",
		"sua_luc": "",
		"nguoi_huy": "",
		"huy_luc": "",
		"huy_ly_do": (si.get("vgb_huy_ly_do") or "").strip(),
		"nguoi_cap_ma_diem": "",
		"cap_ma_luc": "",
		"diem_da_dung": 0,
	}

	# Người sửa gần nhất. Chỉ hiện khi KHÁC người bán: hoá đơn nào cũng có
	# `modified_by`, mà bằng chính người lập thì đó không phải một lần sửa
	# đáng kể ai, chỉ là tiếng ồn.
	# Hai co cho NUT GAN NGUOI BAN tren man hoa don (anh Viet 02/09/2026,
	# viec 4). `chua_gan` la to nay dang nam trong ro "chua gan nguoi ban"
	# cua phan he KPI; `gan_duoc` la nguoi DANG XEM co quyen gan hay khong.
	# Tach lam hai co chu khong gop: thu ngan van can THAY to nay chua co
	# nguoi ban, chi la khong duoc tu gan.
	from vagabond import nguoi_ban as _nb

	ra["chua_gan"] = 1 if _nb.chua_gan(si.get("vgb_nguoi_ban"), si.owner) else 0
	ra["gan_duoc"] = 1 if _nb.duoc_gan(frappe.get_roles()) else 0

	if si.modified_by and si.modified_by != si.owner:
		ra["nguoi_sua"] = _tn.ten(si.modified_by)
		ra["sua_luc"] = str(si.modified or "")[:16]

	if cint(si.get("vgb_huy")):
		ra["nguoi_huy"] = _tn.ten(si.get("vgb_huy_boi") or si.modified_by)
		ra["huy_luc"] = str(si.get("vgb_huy_luc") or "")[:16]

	# Người cấp mã dùng điểm. Bút trừ điểm nằm ở sổ điểm, người bấm xác
	# nhận mã chính là chủ của bút đó.
	try:
		bt = frappe.get_all(
			"Vagabond So Diem",
			filters={"hoa_don": name, "loai": "Dung diem tru vao don"},
			fields=["owner", "creation", "diem"],
			order_by="creation desc", limit_page_length=1,
			ignore_permissions=True,
		)
		from vagabond import diem_otp as _dot

		if bt and _dot._diem_da_tru(name) > 0:
			ra["nguoi_cap_ma_diem"] = _tn.ten(bt[0].get("owner"))
			ra["cap_ma_luc"] = str(bt[0].get("creation") or "")[:16]
			ra["diem_da_dung"] = cint(_dot._diem_da_tru(name))
	except Exception:
		# Sổ điểm hỏng KHÔNG được chặn màn hoá đơn: thiếu một dòng còn hơn
		# không mở được tờ hoá đơn.
		pass
	return ra


# ---------------------------------------------------------------- m-invoice

def _minvoice_login(c):
	host = (c.minvoice_host or "").strip().rstrip("/")
	if not host:
		frappe.throw("Chưa điền host m-invoice trong Vagabond Settings.")
	if not host.startswith("http"):
		host = "https://" + host
	mk = key(c, "minvoice_password")
	r = requests.post(
		host + "/api/Account/Login",
		json={
			"username": (c.minvoice_username or "").strip(),
			"password": mk,
			"ma_dvcs": (c.minvoice_ma_dvcs or "VP").strip(),
		},
		timeout=TIMEOUT,
	)
	r.raise_for_status()
	j = r.json() or {}
	if not j.get("ok"):
		frappe.throw("m-invoice từ chối đăng nhập: %s" % j.get("message"))
	return host, j.get("token")


# Ma phuong thuc thanh toan m-invoice chap nhan. Cac kenh khac (the, vi, san)
# deu la tien ve tai khoan nen ghi CK.


def _tach_thue(gross, ts):
	"""Gia Pancake da gom VAT. Tach nguoc: (chua_thue, tien_thue)."""
	chua = round(gross / (1 + ts / 100.0))
	return chua, round(gross - chua)


@frappe.whitelist()
def xuat_hoa_don_dien_tu(si_name):
	"""Day mot SI sang m-invoice o trang thai CHO KY. Khong ky tu dong."""
	_kiem_quyen_doc_luu_don()
	si = frappe.get_doc("Sales Invoice", si_name)
	if si.docstatus != 1:
		frappe.throw("Hoá đơn %s chưa chốt, chốt doanh số trước rồi mới xuất HĐĐT." % si_name)
	from vagabond import minvoice_an_toan
	if minvoice_an_toan.da_gui(si):
		frappe.throw("Hoá đơn %s đã gửi sang M-Invoice. Kiểm tra bản đã gửi trước khi làm tiếp." % si_name)
	# Don noi bo hang OWNER: tuyet doi khong xuat hoa don dien tu.
	#
	# Chan o BACKEND chu khong chi an nut tren giao dien: nut an chan duoc
	# nguoi bam nut, con duong tu dong tu_xuat_hddt va duong goi ham thang
	# tu Desk thi khong. Hoa don da gui sang co quan thue rat kho go lai.
	noi_bo.chan_hoa_don_dien_tu(si)

	try:
		hd = _yeu_cau_xhd_dung_don(si.get("custom_pancake_display_id"))
	except frappe.ValidationError:
		# Đơn có hai yêu cầu xuất hoá đơn: người mua vẫn lấy từ chính tờ này, chỉ không đánh dấu yêu cầu nào là đã xuất.
		# Không vì vậy mà giữ tờ lại (QT-34).
		frappe.clear_last_message()
		hd = None
	# Nguoi mua lay tu chinh hoa don nay. Mot don = mot hoa don VAT, khong gop.
	ten_mua = (si.vgb_xhd_ten or "").strip()
	# m-invoice nhan MST chi nhanh CO gach ngang, khong co thi tra loi 296.
	mst_mua = _chuan_mst(si.vgb_xhd_mst)
	dc_mua = (si.vgb_xhd_dia_chi or "").strip()
	em_mua = (si.vgb_xhd_email or "").strip()
	if "nguoi_mua" in (si.get("vgb_thieu_khi_ghi") or "").split(","):
		# v1401: tờ máy ghi sổ khi người mua sai: các phép kiểm dưới phải đọc ĐÚNG bản đã bỏ phần sai mà gói gửi đi dùng,
		# không thì tờ vẫn kẹt ở đây mãi (Codex #1489).
		nm = minvoice_an_toan.nguoi_mua(si)
		ten_mua = nm["inv_buyerLegalName"] or nm["inv_buyerDisplayName"]
		mst_mua, dc_mua, em_mua = nm["inv_buyerTaxCode"], nm["inv_buyerAddressLine"] or "", nm["inv_buyerEmail"]
	if not ten_mua:
		frappe.throw(
			"Đơn %s chưa có tên khách xuất hoá đơn. Mở đơn ở màn Doanh số, "
			"điền khối Hoá đơn điện tử rồi xuất lại." % si_name
		)
	la_phap_nhan = bool(mst_mua)
	# CUA CUOI CUNG TRUOC KHI TO HOA DON RA KHOI HE THONG.
	#
	# Ba cua tren (dong bo Pancake, luu_xhd, xhd_khach_luu) deu da chan, cua
	# nay chan lan nua vi duong tu dong `tu_xuat_hddt` chay luc 23h30 khong
	# di qua ba cua kia: no doc thang truong da luu tu truoc. Don 92409 vao
	# he ngay 22/08 luc 19h32, den 23h01 moi ky - neu chi chan luc nhap thi
	# nhung to da nam san trong co so du lieu van ra duoc.
	#
	# Hoa don da gui co quan thue rat kho go lai, nen tha dung lai o day va
	# bat nguoi sua ten, con hon de mot to sai bay sang co quan thue.
	if la_phap_nhan and hoa_don_vat.thieu_ten_rieng(ten_mua):
		frappe.throw(
			"Đơn %s có mã số thuế %s nhưng tên người mua đang là %r, chuỗi này "
			"chỉ có loại hình doanh nghiệp chứ không có tên riêng. %s"
			% (si_name, mst_mua, ten_mua, hoa_don_vat.LOI_TEN_CUT)
		)
	# v839: ô địa chỉ là nguyên dòng ghi chú "[HOÁ ĐƠN] MST ... · mail" (tờ 30908, 16/12/2026).
	if hoa_don_vat.dia_chi_lan_ghi_chu(dc_mua):
		frappe.throw("Đơn %s: %s" % (si_name, hoa_don_vat.LOI_DIA_CHI_LAN))

	c = cfg()
	# Mức trong Cài đặt; minvoice_an_toan.chuan_goi đổi theo đúng mức chứng từ đã ghi
	# (v1020, Codex PR 998). Không suy lại từ ngày ở đây: tờ điều chỉnh theo thuế tờ gốc.
	ts = flt(c.minvoice_ma_thue or 8)
	host, token = _minvoice_login(c)

	# DIEN GIAI BAT BUOC TREN TO THAY THE (Khoi 3, anh Viet 24/08/2026).
	#
	# Nghi dinh 123/2020 buoc to thay the phai ghi ro no thay cho to nao.
	# Hom nay ke toan van xuat to thay the bang tay ben M-Invoice, va duong
	# nay dung lai truoc do vi `chan_hoa_don_dien_tu` khong cho xuat lai mot
	# don da co so hoa don. Nhung khi nao noi API xuat thay the thang tu ERP
	# thi cau nay phai co san, khong phai nho ra vao dung hom do.
	#
	# Khong can them truong nao: to thay the xuat tu CHINH don nay, nen to cu
	# la so hoa don dang nam tren don, va co `custom_hddt_sai_sot` la dau
	# hieu ke toan da xac nhan to cu sai.
	cau_thay_the = ""
	if cint(si.get("custom_hddt_sai_sot") or 0):
		_mau_cu, _kh_cu = hoa_don_vat.mau_va_ky_hieu(si.get("custom_hddt_ky_hieu"))
		cau_thay_the = hoa_don_vat.dien_giai_thay_the(
			si.get("custom_hddt_so"), _kh_cu, si.posting_date, _mau_cu
		)

	# #266 vong 5, Codex bat dung: duong xuat TAY nay phai loc dong y het
	# duong kich ban, khong thi thue_vnd.chuan_tien nem "Payload khong cung
	# so dong co tien cua SI" ngay truoc khi goi HTTP. Dung chung ham
	# thue_vnd.dong_duoc_gui de khong co phep loc thu hai (dieu 18).
	from vagabond import thue_vnd as _tv
	dong, t_chua, t_thue = [], 0, 0
	i = 0
	for r in si.items:
		if not _tv.dong_duoc_gui(r):
			continue
		i += 1
		gross = flt(r.amount)
		chua, thue = _tach_thue(gross, ts)
		t_chua += chua
		t_thue += thue
		dong.append(
			{
				"tchat": 1,
				"stt_rec0": i,
				"inv_itemCode": r.item_code,
				"inv_itemName": (
					hoa_don_vat.chen_dien_giai(r.item_name, si.get("custom_hddt_so"),
						_kh_cu, si.posting_date, _mau_cu)
					if (cau_thay_the and i == 1) else r.item_name
				),
				"inv_unitCode": r.uom or "Cái",
				"inv_quantity": flt(r.qty),
				"inv_unitPrice": round(chua / flt(r.qty)) if r.qty else chua,
				"inv_discountPercentage": 0,
				"inv_discountAmount": 0,
				"inv_TotalAmountWithoutVat": chua,
				"ma_thue": ts,
				"inv_vatAmount": thue,
				"inv_TotalAmount": chua + thue,
			}
		)

	than = {
		"editmode": 1,
		"data": [
			{
				"inv_invoiceSeries": (c.minvoice_series or "").strip(),
				"inv_invoiceIssuedDate": str(si.posting_date),
				"inv_currencyCode": "VND",
				"inv_exchangeRate": 1,
				"inv_buyerDisplayName": ""
				if la_phap_nhan
				else ten_mua,
				"inv_buyerLegalName": ten_mua if la_phap_nhan else "",
				"inv_buyerTaxCode": mst_mua,
				"inv_buyerAddressLine": dc_mua,
				"inv_buyerEmail": em_mua,
				"inv_paymentMethodName": pt_thanh_toan.ma_minvoice(si.vgb_pt_thanh_toan),
				"inv_discountAmount": 0,
				"inv_TotalAmountWithoutVat": t_chua,
				"inv_vatAmount": t_thue,
				"inv_TotalAmount": t_chua + t_thue,
				"key_api": si.custom_pancake_display_id or si.name,
				"details": [{"data": dong}],
			}
		],
	}
	try:
		than = minvoice_an_toan.kiem_goi(si.name, than, giu_cho=1)
	except ValueError as loi:
		frappe.throw(str(loi))
	# #227: cờ chờ đối chiếu đã được commit ở kiem_goi TRƯỚC khi gọi HTTP.
	# Kết quả sau HTTP phân loại bằng đúng một quy tắc dùng chung với Server
	# Script (minvoice_an_toan.phan_loai_phan_hoi_thuan):
	#   tao      -> ghi ID, gỡ cờ
	#   tu_choi  -> gỡ cờ và COMMIT rồi mới throw, để kế toán sửa gửi lại
	#   khong_ro -> giữ cờ (timeout, mã lạ, trùng, thiếu dữ liệu), throw
	loi_http = None
	j = None
	try:
		r = requests.post(
			host + "/api/InvoiceApi78/Save",
			json=than,
			headers={"Authorization": "Bear " + token},
			timeout=30,
		)
		r.raise_for_status()
		j = r.json() or {}
	except Exception as e:
		loi_http = e
	kq = minvoice_an_toan.phan_loai_phan_hoi_thuan(j, loi_http)
	if kq["loai"] == "tu_choi":
		minvoice_an_toan.go_co_sau_tu_choi(si.name, kq["cau"])
		frappe.throw("m-invoice từ chối đơn %s, đã mở lại để sửa và gửi lại: %s" % (si.name, kq["cau"]))
	if kq["loai"] != "tao":
		frappe.throw(
			"Đơn %s: %s. Phiếu giữ cờ chờ đối chiếu, kế toán kiểm M-Invoice theo mã phiếu trước khi gửi lại."
			% (si.name, kq["cau"])
		)
	d = j.get("data") or {}
	frappe.db.set_value(
		"Sales Invoice",
		si.name,
		{
			"custom_hddt_trang_thai": d.get("tthai") or "Chờ ký",
			"custom_hddt_so": str(d.get("inv_invoiceNumber") or ""),
			"custom_hddt_id": d.get("inv_invoiceAuth_id") or "",
			"custom_hddt_sobaomat": d.get("sobaomat") or "",
			"custom_hddt_ky_hieu": than["data"][0].get("inv_invoiceSeries") or "",
			"vgb_hddt_cho_doi_chieu": 0,
		},
	)
	if hd:
		frappe.db.set_value(
			"Vagabond Hoa Don", hd.name, "tinh_trang", "Đã xuất"
		)
	frappe.db.commit()
	return d


def _tu_xuat_hddt(si_name):
	"""Day mot hoa don da ghi so sang m-invoice. Tra (thanh_cong, ghi_chu).

	KHONG duoc lam hong viec ghi so: hoa don da submit va commit roi, m-invoice
	loi thi chi ghi log de con bu sau, tuyet doi khong nem loi ra ngoai.

	Anh Viet chot 07/08/2026: MOI hoa don ban ra deu xuat, khong rieng don co
	yeu cau hoa don cong ty. Don khong khai nguoi mua thi mang ten mac dinh
	"Ban cho nguoi tieu dung".
	"""
	c = cfg()
	# O cai dat con de trong (chua ai vao tick) thi coi nhu bat, de lan deploy
	# dau tien da chay dung ngay.
	if c.get("tu_xuat_hddt") is not None and not int(c.get("tu_xuat_hddt") or 0):
		return False, ""
	if not (c.get("minvoice_host") or "").strip():
		return False, ""
	try:
		xuat_hoa_don_dien_tu(si_name)
		return True, ""
	except Exception as e:
		frappe.db.rollback()
		frappe.local.message_log = []
		frappe.log_error(frappe.get_traceback(), "ban_hang: tu xuat HDDT %s" % si_name)
		return False, "%s: %s" % (si_name, str(e)[:200])


@frappe.whitelist()
def xuat_hddt_con_thieu(ngay=None, so_ngay=7):
	"""Bu hoa don dien tu cho nhung don da ghi so ma chua xuat.

	Dung cho ba viec: don ghi so truoc khi co co che tu xuat; don ma
	m-invoice tu choi luc do (mat mang, het so); va cron chay lai moi gio.
	"""
	_kiem_quyen_doc_luu_don()
	return _xuat_hddt_con_thieu(ngay, so_ngay)


def _xuat_hddt_con_thieu(ngay=None, so_ngay=7):
	loc = {"docstatus": 1, "custom_pancake_id": ["!=", ""]}
	if ngay:
		loc["posting_date"] = getdate(ngay)
	else:
		loc["posting_date"] = [">=", add_days(nowdate(), -int(so_ngay or 7))]
	# Loc "chua co so hoa don" bang Python chu khong bang bo loc cua Frappe:
	# ["in", ["", None]] dich ra SQL la IN ('', NULL), ma trong SQL khong gia
	# tri nao "bang" NULL - dong nao de trong that su se bi bo sot.
	ds = [
		r.name
		for r in frappe.db.get_all(
			"Sales Invoice", filters=loc, fields=["name", "custom_hddt_so"], order_by="name"
		)
		if not (r.custom_hddt_so or "").strip()
	]
	xong, loi = [], []
	for ten in ds:
		ok, bao = _tu_xuat_hddt(ten)
		if ok:
			xong.append(ten)
		elif bao:
			loi.append(bao)
	return {"xet": len(ds), "da_xuat": xong, "loi": loi}


def _day_hang_doi_dai(ham, job_id, timeout, **kw):
	"""Đẩy một nhịp chạm m-invoice sang hàng đợi dài (v527).

	Hàng đợi mặc định cắt lượt chạy ở 300 giây. Nhịp xuất rải gọi m-invoice
	từng bill, 80 bill mỗi lượt, mỗi lần gọi chờ tới 30 giây: 16:17 ngày
	22/09 và 21:45 ngày 24/09 lượt đó bị cắt ĐÚNG lúc đang chờ m-invoice trả
	lời, tờ đang gửi nằm lại với cờ "chưa rõ kết quả", và cờ đó chặn cả
	ngày hôm sau. Bài học 300 giây ngày 03/09 mới áp cho chuỗi cuối ngày.
	job_id cố định + deduplicate: nhịp sau tới mà lượt trước còn chạy thì
	không chồng lượt. Không đẩy được thì chạy ngay tại chỗ, còn hơn bỏ.
	"""
	try:
		frappe.enqueue(ham, queue="long", timeout=timeout, job_id=job_id, deduplicate=True, **kw)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: khong day duoc %s sang hang doi dai" % ham)
		frappe.get_attr(ham)(**kw)


def xuat_rai_trong_ngay_tu_dong():
	"""Cron 10,40: xuất rải chạy trên hàng đợi dài, xem _day_hang_doi_dai."""
	_day_hang_doi_dai("vagabond.ban_hang.xuat_rai_trong_ngay", "vgb-xuat-rai-trong-ngay", 1500)


def bu_hddt_tu_dong():
	"""Cron phút 15 mỗi giờ: nhịp bù chạy trên hàng đợi dài."""
	_day_hang_doi_dai("vagabond.ban_hang.xuat_hddt_con_thieu_tu_dong", "vgb-bu-hddt", 1800)


def bu_truoc_nua_dem():
	"""Cron 23:25, 23:40, 23:52 (v527): vét hoá đơn của HÔM NAY trước 0h.

	Nhịp bù mỗi giờ lấy khoá chỉ đợi 5 giây. 23:15 ngày 24/09 nó trượt khoá
	vì lượt cuối ngày còn đang ký (Filelock 23:17), bỏ đi lặng lẽ, và nhịp
	kế tiếp là 00:15: 15 tờ ngày 24/09 ra sau nửa đêm, ký 25/09. Ba nhịp
	này đợi khoá lâu hơn và cùng một đường với nhịp bù.
	"""
	_day_hang_doi_dai("vagabond.ban_hang.xuat_hddt_con_thieu_tu_dong", "vgb-bu-hddt-truoc-0h", 1500,
		cho_khoa=120)


def xuat_hddt_con_thieu_tu_dong(cho_khoa=5):
	"""Cron moi gio: luoi do cho hoa don dien tu.

	Truoc 03/09/2026 nhip nay di duong Python rieng, bi cong tac "tu xuat hoa
	don" ben Vagabond Settings tat tu 11/08 (tat de nhuong cho kich ban m-invoice)
	nen chay moi gio ma khong lam gi, trong khi 95 to cua 01-02/09 nam lai.
	Hai duong phat hanh, hai cong tac, la dung cai bay da gay vu 37 hoa don
	hom 10/08.

	Nay di CUNG duong voi chuoi cuoi ngay: cung kich ban m-invoice, cung
	cong tac, cung khoa. Ngay cu chi duoc thu lai khi con trong han ky/gui
	bao thu cua hddt_cho_xuat; ngay qua han duoc bao ro va khong gui lui ngay.
	Hom nay chi chay sau khi chuoi cuoi ngay da chay, vi bill quay theo thiet
	ke nam nhap ca ngay cho khach quet QR dien cong ty.
	"""
	try:
		frappe.set_user("Administrator")
		bat_ph, bat_ky = _cong_tac_minvoice()
		if not bat_ph:
			return
		hom_nay = getdate(nowdate())
		da_chay = str(cfg().get("tu_ghi_so_lan_cuoi") or "") == str(hom_nay)
		ds_ngay = hddt_bu.ngay_duoc_bu(hom_nay, _ngay_so_hddt_moi_nhat(), da_chay)
		ngay_hen = hddt_cho_xuat.ngay_cho_xuat_can_thu_lai(hom_nay)
		if not ds_ngay and not ngay_hen["con_han"] and not ngay_hen["qua_han"]:
			return
		# v527: tờ giữ cờ trong các ngày được bù (hôm nay sau chuỗi, hôm
		# qua còn hạn) được đối chiếu trước, ngoài khoá.
		hddt_cho_xuat.tu_doi_chieu_co(chi_ngay=ds_ngay)
		khoa = _khoa_hddt(cho=cint(cho_khoa) or 5)
		if khoa is None:
			# Luot phat hanh cuoi ngay dang chay, gio sau quay lai.
			return
		da_thu_hen = set()
		try:
			for d in ds_ngay:
				# v602 (Codex #488 vòng 8): lượt của HÔM NAY (nhịp 23:52) kiểm lại
				# ngày trước mỗi lô, mỗi tờ; ngày cũ thì cố ý làm, không kiểm.
				tn = str(d) if d == hom_nay else None
				ph = _phat_hanh_theo_lo(str(d), trong_ngay=tn)
				ky = _ky_theo_lo(str(d), trong_ngay=tn) if bat_ky else {"can_ky": 0, "da_ky": 0, "loi": []}
				# #266: tờ chờ xuất cho hôm nay đi cùng lưới đỡ, cùng khoá.
				if d == hom_nay:
					ph = _gop_cho_xuat(ph, hddt_cho_xuat.phat_hanh(str(d), _goi_server_script, trong_ngay=tn))
					da_thu_hen.add(d)
					if bat_ky:
						k2 = hddt_cho_xuat.ky(str(d), _goi_server_script, trong_ngay=tn)
						ky = {"can_ky": ky.get("can_ky", 0) + k2["can_ky"], "da_ky": ky.get("da_ky", 0) + k2["da_ky"],
							"loi": (ky.get("loi") or []) + k2["loi"]}
				loi = (ph.get("loi") or []) + (ky.get("loi") or [])
				if ph.get("tao_ok") or ky.get("da_ky") or loi:
					frappe.log_error(
						title=("Vagabond: bù HĐĐT %s" if loi else "Nhật ký: bù HĐĐT %s") % d,
						message="Tìm %d, phát hành %d, ký %d/%d.\n%s" % (
							ph.get("tim_thay") or 0, ph.get("tao_ok") or 0,
							ky.get("da_ky") or 0, ky.get("can_ky") or 0,
							"\n".join(str(x) for x in loi)[:4000],
						),
					)
			# Tờ đã hẹn ngày hôm qua mà lỗi trước nửa đêm phải còn đường thử
			# lại hôm nay. Không giới hạn nhịp này bằng `d == hom_nay` nữa.
			for d in ngay_hen["con_han"]:
				if d in da_thu_hen:
					continue
				ph = hddt_cho_xuat.phat_hanh(str(d), _goi_server_script)
				ky = hddt_cho_xuat.ky(str(d), _goi_server_script) if bat_ky else {
					"can_ky": 0, "da_ky": 0, "loi": []}
				loi = (ph.get("loi") or []) + (ky.get("loi") or [])
				if ph.get("tao_ok") or ky.get("da_ky") or loi:
					frappe.log_error(
						title="Vagabond: thử lại HĐĐT hẹn ngày %s" % d,
						message="Tìm %d, phát hành %d, ký %d/%d.\n%s" % (
							ph.get("tim_thay") or 0, ph.get("tao_ok") or 0,
							ky.get("da_ky") or 0, ky.get("can_ky") or 0,
							"\n".join(str(x) for x in loi)[:4000],
						),
					)
			if ngay_hen["qua_han"]:
				frappe.log_error(
					title="Vagabond: HĐĐT hẹn ngày đã quá hạn ký/gửi",
					message=("Các ngày %s đã quá hạn bảo thủ theo Nghị định 70/2025/NĐ-CP. "
						"Máy không gửi lùi ngày; vào Cài đặt, xem trước và xác nhận kéo sang hôm nay."
						% ", ".join(str(d) for d in ngay_hen["qua_han"])),
				)
		finally:
			_mo_khoa_dong_bo(khoa)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang cron HDDT")


# ---------------------------------------------------------------- quay (POS)
# Vong doi bill quay, thay the Fabi tinh tien (anh Viet 09/08/2026).
# Moi quay tu quan bill cua minh: tu xem, tu sua, tu xoa, tu ghi so tai cho -
# hai quay o hai dia diem, khong di vong qua man Doanh thu Sales cua ai ca.

import hashlib

# Tien to ma bill KHONG con mot minh VGB nua (anh Viet 31/08/2026): bill moi
# o Tran Cao Van mang TCV, NVHTN mang NVH, Sales Online mang SOL. Bang tien to
# va bang chu sinh ma nam ben `ma_bill.py` - THUAN, kiem thu duoc khong can
# site - va CA man hinh lan may chu deu doc tu do, khong noi nao chep lai.
#
# VGB o lai trong bang doc vinh vien: hon hai nghin bill cu mang tien to do,
# bo ra la sao ke cu mat duong doi soat.
#
# Mau moi CHAT hon mau cu `VGB[A-Z0-9]{5}`: no chi nhan dung bang chu sinh ma,
# thieu B I O Z 0 1 2. Nho vay mot chuoi rac trong sao ke nhu "TCVB1OZ0" khong
# con khop bua. Da quet 2.914 giao dich thang 8: VGB khop 11 lan, deu la ma
# that; TCV, NVH, SOL khong khop nham lan nao.
RE_MA_BILL = ma_bill.RE_MA


def _sepay_theo_ma_bill(ds_ma, so_ngay=45):
	"""Tien SePay da nhan theo MA BILL QUAY (VGBxxxxx trong noi dung CK).

	Khac voi don Pancake khop mach S<shop>O<don>T, bill quay in ma VGB len
	ma QR nen ngan hang tra description chua nguyen ma do.

	Ba cho da sua ngay 24/08/2026, xem `chiem_sao_ke.py` cho ly do day du:

	  - GOM TRUNG mot ma xuat hien nhieu lan trong cung mot dong. Truoc day
	    `findall` khong gom nen ngan hang de ma o ca noi dung lan o tham
	    chieu la so tien duoc cong hai lan cho chinh bill do.
	  - BO QUA dong mang HAI ma bill khac nhau. Khach tra hai bill trong mot
	    lan chuyen thi may khong biet chia cho ai; cong du cho ca hai la nhan
	    doi tien. Nhung dong do tra ve trong `bo_qua` de man hinh chi ra cho
	    nguoi khop tay, chu khong im lang nuot mat.
	  - GIU LAI MA DONG SAO KE (`gd`). Truoc day cau SQL khong lay cot `name`
	    nen khong noi nao trong he biet dong nao da bi gach cho bill nao, va
	    khong the co bat ky phep chan trung nao.

	Them cua so ngay: mot ma bill sinh ngau nhien 5 ky tu se den luc lap lai.
	Khong gioi han ngay thi mot lan chuyen tu thang truoc van khop mai mai.

	Tra ve (theo_ma, bo_qua).
	"""
	ds_ma = [str(m).strip().upper() for m in (ds_ma or []) if RE_MA_BILL.fullmatch(str(m or "").strip().upper())]
	if not ds_ma:
		return {}, []
	from frappe.utils import add_days

	n = max(1, min(cint(so_ngay) or 45, 180))
	mau = "(%s)" % "|".join(sorted(set(ds_ma)))
	try:
		gds = frappe.db.sql(
			"""select name, description, deposit, withdrawal, reference_number
			from `tabBank Transaction`
			where docstatus < 2 and date >= %s
			and (description regexp %s or reference_number regexp %s)""",
			(add_days(nowdate(), -n), mau, mau), as_dict=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc SePay theo ma bill")
		return {}, []
	dong = []
	for g in gds:
		dong.append({
			"ten": g.get("name"),
			# Ghep ca hai o: ngan hang doi khi day ma sang o tham chieu.
			"mo_ta": "%s %s" % (g.get("description") or "", g.get("reference_number") or ""),
			"tien": flt(g.get("deposit")) - flt(g.get("withdrawal")),
			"tham_chieu": (g.get("reference_number") or "").strip(),
		})
	theo_ma, bo_qua = chiem_sao_ke.cong_tien(dong, ds_ma, RE_MA_BILL)
	chiem_sao_ke.danh_dau_nhieu_ma(theo_ma, bo_qua, dong)
	tc = {d["ten"]: d["tham_chieu"] for d in dong}
	for m, o in theo_ma.items():
		o["ma"] = next((tc.get(x) for x in o["gd"] if tc.get(x)), "")
	return theo_ma, bo_qua


def _sepay_bill(ma):
	"""Bang ket qua cua MOT ma bill. Duong tat cho cac cho chi can mot ma."""
	theo_ma, _bo = _sepay_theo_ma_bill([ma])
	return theo_ma.get(str(ma or "").strip().upper()) or {}


# ==================================================== KHOP THEO SO TIEN VA GIO
#
# ANH VIET 31/08/2026, 23h:
#
#   "Quá trời hoá đơn chuyển khoản bên điểm bán Quận 1 hôm nay sao cứ bị chờ
#    tiền về thế này? Hoá đơn chuyển khoản thì ngay lập tức đã có SePay đồng
#    bộ về để khớp trong vòng có mấy giây thôi mà."
#
# SePay khong hong. Hom do ve du 90 giao dich, dung gio dung so. Cai hong la
# PHEP KHOP: may chi biet tim ma bill ben trong noi dung chuyen khoan, ma quet
# ca thang 8 thi trong 2.914 giao dich chi 11 giao dich mang ma bill. Noi dung
# ngan hang tra ve co dang:
#
#   Q00033k5p6  VAGABOND1 1  QR   25622 5MQJ9- Ma GD ACSP/ XR703682
#
# Do la chuoi ngan hang tu sinh cho ma QR cua DIEM BAN, khong phai noi dung
# minh dat trong ma QR cua app. Nghia la duong khop theo ma gan nhu chua bao
# gio chay cho bill quay, khong phai hong rieng hom do.
#
# VI SAO KHONG GHI GI XUONG CO SO DU LIEU
# ---------------------------------------
# Phep nay chay luc DOC man hinh, khong luu ket qua. Gach nham mot giao dich
# vao sai bill la sai doanh thu cua CA HAI bill, ma sai doanh thu thi kho lan
# ra hon nhieu so voi de trong. Tinh lai moi lan mo man thi re, luon dung theo
# du lieu moi nhat, va sai thi tu het khi du lieu ve du.
#
# NO KHONG MO CONG GHI SO
# -----------------------
# `ghi_so_dieu_kien` giu nguyen: khop theo so tien chi lam SANG man hinh, chu
# khong bien mot bill dang treo thanh bill ghi so duoc. Mot noi tinh mot noi
# kiem (QT-19), va noi kiem van la `ghi_so_dieu_kien`.


def _phut_trong_ngay(moc):
	"""So phut ke tu dau ngay cua mot moc thoi gian. None neu khong doc duoc."""
	if not moc:
		return None
	try:
		d = get_datetime(moc)
	except Exception:
		return None
	return d.hour * 60 + d.minute + d.second / 60.0


def _gd_ngay(ngay):
	"""Moi khoan TIEN VE trong mot ngay, kem gio. [{ten, tien, phut, mo_ta}].

	Lay gio theo `creation` chu khong theo o `date`: `date` chi la ngay, con
	SePay day giao dich ve trong vai giay nen `creation` sat gio khach chuyen.
	Dong nao `creation` roi sang ngay khac (day bu, dong bo lai) thi bo ra chu
	khong doan gio, vi doan gio la gach nham.
	"""
	try:
		gds = frappe.db.sql(
			"""select name, description, reference_number, deposit, creation, date,
				bank_account, unallocated_amount
			from `tabBank Transaction`
			where docstatus < 2 and date = %s and deposit > 0""",
			(str(getdate(ngay)),), as_dict=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc sao ke trong ngay")
		return []
	ra = []
	for g in gds:
		if str(getdate(g.get("creation"))) != str(getdate(ngay)):
			continue
		p = _phut_trong_ngay(g.get("creation"))
		if p is None:
			continue
		ra.append({
			"ten": g.get("name"),
			"tien": flt(g.get("deposit")),
			"ngay": str(getdate(ngay)),
			"phut": p,
			"mo_ta": "%s %s" % (g.get("description") or "", g.get("reference_number") or ""),
			"tham_chieu": (g.get("reference_number") or "").strip(),
			# v610: hai o duoi cho nut Do tien. `da_phan_bo` > 0 nghia la dong
			# nay da khop mot chung tu trong Doi chieu ngan hang cua ERPNext.
			"tai_khoan": g.get("bank_account") or "",
			"da_phan_bo": max(0.0, flt(g.get("deposit")) - flt(g.get("unallocated_amount")))
				if g.get("unallocated_amount") is not None else 0.0,
		})
	return ra


def _khop_theo_tien(ds, ngay, theo_ma=None):
	"""Duong khop thu hai cho cac bill chuyen khoan CHUA khop duoc theo ma.

	Gan len tung dong cua `ds`:
	  sepay_duong     'ma' | 'so_tien' | 'phan_van' | ''
	  sepay_nhan      so tien coi nhu da nhan (chi tang khi khop chac chan)
	  sepay_gd        ten dong sao ke da gach, de nguoi con lan ra duoc
	  sepay_phan_van  so duong dang phan van, khi co tu hai

	Tra ve nhung giao dich KHONG bill nao nhan la cua minh.
	"""
	con_gd = _gd_ngay(ngay)
	if not con_gd:
		return []
	# Dong nao da bi mot bill gach theo MA thi tien do co chu roi.
	da_gach = set()
	for o in (theo_ma or {}).values():
		for t in ((o or {}).get("gd") or []):
			da_gach.add(t)
	# Va dong nao mang bat ky ma bill nao cung khong con tu do, ke ca ma cua
	# bill ngoai danh sach dang xem (ngay khac, quay khac).
	con_gd = [
		g for g in con_gd
		if g["ten"] not in da_gach and not RE_MA_BILL.search((g["mo_ta"] or "").upper())
	]
	if not con_gd:
		return []
	bills = []
	for r in ds or []:
		if not pt_ck.la_ck(r.get("vgb_pt_thanh_toan")):
			continue
		if r.get("vgb_huy") or r.get("sepay_du"):
			continue
		if _can_ck(r) <= 0:
			continue
		p = _phut_trong_ngay(r.get("creation"))
		if p is None:
			continue
		bills.append({"ma": r.get("name"), "tien": _can_ck(r), "phut": p})
	if not bills:
		return con_gd
	kq = khop_tien.de_xuat(bills, con_gd)
	chac, phan_van = kq.get("chac") or {}, kq.get("phan_van") or {}
	for r in ds or []:
		g = chac.get(r.get("name"))
		if g:
			r["sepay_nhan"] = flt(g.get("tien"))
			r["sepay_du"] = 1 if flt(g.get("tien")) >= _can_ck(r) - 1 else 0
			r["sepay_duong"] = "so_tien"
			r["sepay_gd"] = g.get("ten")
		elif phan_van.get(r.get("name")):
			r["sepay_duong"] = "phan_van"
			r["sepay_phan_van"] = len(phan_van[r.get("name")])
	# Dong nao da co bill nhan, du la chac hay phan van, deu khong con tu do.
	het = set()
	for g in chac.values():
		het.add(g.get("ten"))
	for ds_g in phan_van.values():
		for g in ds_g:
			het.add(g.get("ten"))
	return [g for g in con_gd if g["ten"] not in het]


def _gd_chua_ai_nhan(ngay=None):
	"""Cac khoan tien ve trong ngay ma KHONG bill nao da luu nhan la cua minh.

	Man tinh tien hoi lien tuc trong luc cho khach chuyen, nen ket qua giu
	tam 8 giay: du de man hinh sang gan nhu tuc thi, va du ngan de khong bao
	tien ve muon.
	"""
	ngay = str(getdate(ngay or nowdate()))
	kh = "vgb:gd_chua_ai_nhan:%s" % ngay
	cu = cache_get(kh)
	if cu is not None:
		return cu
	ds = frappe.get_all(
		"Sales Invoice",
		filters={"posting_date": ngay, "docstatus": ["<", 2], "vgb_pt_thanh_toan": ["in", list(pt_ck.DS_CK)]},
		fields=["name", "creation", "grand_total", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "vgb_huy"],
		limit_page_length=0,
	)
	theo_ma, _bo = _sepay_theo_ma_bill([r.vgb_ma_tham_chieu for r in ds])
	_gan_can_ck(ds)
	for r in ds:
		g = theo_ma.get(str(r.vgb_ma_tham_chieu or "").upper()) or {}
		r["sepay_du"] = 1 if flt(g.get("nhan")) >= _can_ck(r) - 1 else 0
	con = _khop_theo_tien(ds, ngay, theo_ma)
	cache_set(kh, con, 8)
	return con


# =========================================================== BA DUONG KHOP TIEN
#
# Anh Viet 27/08/2026, bill HDB-26-08-03877 cua don Pancake 92564:
#
#   "Bill HDB-26-08-03877 ghi Chuyen khoan nhung ngan hang moi nhan 0 d
#    tren tong 945.000 d."
#
# Tien ve THAT, tu 25/08 luc 14:47. Dong sao ke ACC-BTN-2026-03358, 945.000 d,
# noi dung "Qalmio7806 PANCAKE2278 4 S67355O92564T2506240563 92564 0776996585".
# Mach S67355O92564T nam ro rang trong do.
#
# VI SAO MAN QUAY DOC RA 0
# ========================
# `pos_ghi_so` hoi tien qua `_sepay_bill(ma_tham_chieu)`, ma duong do chi biet
# MOT kieu ma: ma bill quay dang VGBxxxxx in tren ma QR cua tiem. O ma tham
# chieu cua bill nay dang giu "VQRQALMIO7806" - so TAI KHOAN AO do Pancake xin
# MB cap rieng cho don. No khong khop `RE_MA_BILL`, nen danh sach ma rong,
# truy van khong chay, ket qua ve 0. KHONG PHAI ngan hang chua nhan, ma la man
# hinh hoi sai cau hoi.
#
# Don Pancake xua nay khop bang mach S<shop>O<don>T qua `_sepay_theo_don`, va
# duong do van chay dung o man Sales. Nhung man bill quay khong bao gio goi
# toi no, ke ca khi bill mang san `custom_pancake_display_id`.
#
# CAU BAO LOI CON CHI MOT DUONG THOAT KHONG TON TAI
# ================================================
# No bao "tim ma giao dich trong sao ke go vao o Ma tham chieu". Go
# "FT26237024746528" vao do cung ra 0 not, vi van chinh duong `_sepay_bill`
# ay soi bang `RE_MA_BILL`. Ben Sales co loi ra that (`_soat_sepay` cho qua
# khi da co ma tham chieu), ben quay thi khong. Bay mot canh cua roi khoa lai
# con te hon la khong bay.
#
# NAY HOI DU BA DUONG
# ===================
#   1. Ma bill quay VGBxxxxx, cho bill ban tai quay.
#   2. Mach S<shop>O<don>T theo so don Pancake, cho bill tu Pancake.
#   3. So tham chieu ngan hang go tay, cho truong hop khach chuyen sai noi
#      dung - dung cai canh cua ma cau bao loi da hua.
#
# Duong nao ra nhieu tien nhat thi lay, va LUON mang theo ten dong sao ke de
# `_chiem_gd_bill` van chan duoc mot giao dich tra hai bill.


RE_MA_NGAN_HANG = re.compile(r"[A-Z0-9]{6,40}")


def _sepay_theo_tham_chieu(ma, so_ngay=45, cong_ty=None):
	"""Tien theo SO THAM CHIEU ngan hang go tay vao o Ma tham chieu.

	Khop DUNG BANG o `reference_number`, khong dung regexp long: so tham
	chieu la ma dinh danh mot giao dich, gan dung khong phai la dung.
	"""
	ma = re.sub(r"\s+", "", str(ma or "")).upper()
	if not RE_MA_NGAN_HANG.fullmatch(ma):
		return {}
	from frappe.utils import add_days

	n = max(1, min(cint(so_ngay) or 45, 180))
	try:
		gds = frappe.db.sql(
			"""select name, deposit, withdrawal, reference_number
			from `tabBank Transaction`
			where docstatus < 2 and date >= %s and upper(trim(reference_number)) = %s""" +
			(" and bank_account in (select name from `tabBank Account` where company=%s)" if cong_ty is not None else ""),
			(add_days(nowdate(), -n), ma) + ((cong_ty,) if cong_ty is not None else ()), as_dict=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc SePay theo tham chieu")
		return {}
	if not gds:
		return {}
	return {
		"nhan": sum(flt(g.get("deposit")) - flt(g.get("withdrawal")) for g in gds),
		"ma": ma,
		"so_gd": len(gds),
		"gd": [g["name"] for g in gds if g.get("name")],
	}


def _so_ngay_do_tien(si, hom_nay):
	"""THUẦN: dò số tham chiếu lùi bao nhiêu ngày. 45 ngày tính từ NGÀY BÁN, không phải từ hôm nay (v1229).

	50 bill tháng 10 và 11/2026 kế toán đã gắn đúng số tham chiếu mà cứ nằm nháp: tới lúc ghi sổ thì khoản
	tiền đã quá 45 ngày nên máy đọc ra "chưa thấy tiền". Số tham chiếu khớp đúng bằng, dò xa không nhận nhầm."""
	from vagabond import ngay_ban

	ngay = ngay_ban.ngay_dem(si)
	return 45 + (max(0, (getdate(hom_nay) - getdate(ngay)).days) if ngay else 0)


def _sepay_cho_bill(si):
	"""Tien ngan hang da nhan cho MOT bill, hoi du ba duong.

	Tra ve ket qua kem khoa `duong` de man hinh va nhat ky noi duoc no khop
	bang duong nao.
	"""
	ma = str(si.get("vgb_ma_tham_chieu") or "").strip().upper()
	don = str(si.get("custom_pancake_display_id") or "").strip()
	cac = [("ma_bill", _sepay_bill(ma) if ma else {})]
	if don:
		try:
			theo_don = _sepay_theo_don(cfg().pancake_shop_id, [don]) or {}
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: doc SePay theo don cho bill")
			theo_don = {}
		cac.append(("so_don_pancake", theo_don.get(don) or {}))
	if ma and not RE_MA_BILL.fullmatch(ma):
		cac.append(("tham_chieu_ngan_hang", _sepay_theo_tham_chieu(ma, so_ngay=_so_ngay_do_tien(si, nowdate()))))
	ten, kq = chiem_sao_ke.chon_duong_khop(cac, flt(si.get("grand_total")))
	kq = dict(kq or {})
	kq["duong"] = ten
	return kq


@frappe.whitelist()
def pos_kiem_sepay(noi_dung=None, tien=0):
	"""Man tinh tien goi vai giay mot lan khi dang chia QR chuyen khoan:
	khach chuyen den noi la cashier thay ngay tren man hinh, khoi mo app
	ngan hang hay cho Lark."""
	_kiem_quyen_ban()
	g = _sepay_bill(noi_dung)
	nhan, _gd, nhieu_ma = chiem_sao_ke.phan_ro(g)
	if nhan >= flt(tien) - 1:
		return {"nhan": nhan, "du": 1, "ma": g.get("ma") or "", "duong": "ma"}
	if nhieu_ma:
		# v1197: một lần chuyển ghi hai mã, không biết phần nào của bill này nên không báo đủ,
		# để thu ngân đối soát tay. `nhan_chung` là số tiền của các lần chuyển đó.
		return {"nhan": nhan, "du": 0, "ma": g.get("ma") or "", "duong": "", "goi_y": 0,
			"nhieu_ma": 1, "nhan_chung": max(0.0, flt(g.get("nhan")) - nhan)}
	# DUONG HAI, them 31/08/2026. Noi dung chuyen khoan cua khach hau nhu
	# khong bao gio mang ma bill (11 tren 2.914 giao dich ca thang 8), nen
	# neu chi biet mot duong thi o QR nay gan nhu khong bao gio sang xanh va
	# thu ngan van phai ngoi nhin tin nhan bao chuyen khoan.
	#
	# Duong hai chi DEM xem co bao nhieu khoan tien dung bang so phai thu vua
	# ve trong khoang ba muoi phut va chua bill nao nhan. Dem xong thi man
	# hinh moi thu ngan bam nut do tien de tu nhin va tu chon.
	#
	# Truoc day cho nay tu bao xanh khi dung mot khoan. Anh Viet 01/09/2026
	# bo: khach A tra 85.000 luc 14h00 khong ai gach, khach B goi 85.000 luc
	# 14h20 la may xanh nham ngay, thu ngan tra banh ma tien chua ve.
	try:
		con = _gd_chua_ai_nhan(nowdate())
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc sao ke chua ai nhan")
		con = []
	bay_gio = _phut_trong_ngay(now_datetime())
	hop = [
		c for c in con
		if khop_tien.cung_tien(c.get("tien"), tien)
		and khop_tien.trong_cua_so(bay_gio, c.get("phut"), 30, 2)
	] if (bay_gio is not None and flt(tien) > 0) else []
	# CHI DEM, KHONG TU NHAN. Man hinh dung con so nay de moi thu ngan bam
	# nut "Do tien chuyen khoan" chu may khong tu gach.
	return {
		"nhan": nhan, "du": 0, "ma": g.get("ma") or "",
		"duong": "", "goi_y": len(hop),
	}


# ============================================== NUT "DO TIEN CHUYEN KHOAN"
#
# ANH VIET 01/09/2026:
#
#   "Em cho them giup anh nut 'Do tien chuyen khoan' o man bam bill de thu
#    ngan co the nhan roi do thu cong."
#
# Day la ban thay cho phep doan tu dong da bo. Khac nhau o dung mot chuyen:
# MAY DE XUAT, NGUOI QUYET DINH. May liet ke cac khoan tien dung bang so
# phai thu ma chua bill nao nhan; thu ngan nhin gio, nhin so, doi chieu voi
# dien thoai khach roi chon. Chon xong may ghi SO THAM CHIEU NGAN HANG vao
# o Ma tham chieu cua bill, tu do tro di duong doi soat co san
# (`_sepay_theo_tham_chieu`) tu tim ra, khong can nho lai lan chon nay.
#
# Vi sao ghi so tham chieu chu khong ghi mot o rieng: so tham chieu la thu
# ke toan tra cuu duoc tren sao ke ngan hang. Mot o rieng chi co app doc
# duoc thi den luc doi soat cuoi thang lai phai mo app ra tra.


# Sai so tien cho nut do tay, tinh bang dong. Mot dong la de nuot sai so
# lam tron, khong phai de noi long phep so sanh.
SAI_SO_DO_TIEN = 1.0


# v610: hai ham `_dau_tk` va `_gd_cua_diem` da bo. Loc sao ke theo tai khoan
# nay nam MOT cho la doi_soat_ck (dau_tk, thuoc_tk, loc_theo_nguon), dung
# chung cho nut Do tien, cua gan tien va man Doi soat chuyen khoan.


def _gd_da_co_chu(gds, ghi_chu=None):
	"""Dong sao ke nao da duoc gan cho mot hoa don. Tra {ten_gd: ten_hoa_don}.

	ghi_chu  (v628) truyen dict vao thi bill da huy mem NHA tien ra: dong cua
	         no khong con chu, cau giai thich ghi vao ghi_chu. Khong truyen thi
	         giu luat cu (cac cua tin bao, quy tien mat khong doi hanh vi).

	Gan tay xong may ghi SO THAM CHIEU ngan hang vao o Ma tham chieu cua hoa
	don, nen chi can hoi nguoc lai theo so tham chieu la biet dong nao da co
	chu. Khong co bang phu nao de lech nhau.
	"""
	tc = {}
	for g in gds or []:
		t = re.sub(r"\s+", "", str((g or {}).get("tham_chieu") or "")).upper()
		if t:
			tc.setdefault(t, []).append(g.get("ten"))
	if not tc:
		return {}
	try:
		ds = frappe.get_all(
			"Sales Invoice",
			filters={"vgb_ma_tham_chieu": ["in", list(tc.keys())], "docstatus": ["<", 2]},
			fields=["name", "vgb_ma_tham_chieu"], limit_page_length=0)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc hoa don da gan sao ke")
		return {}
	ra = {}
	for r in ds:
		for ten in tc.get(str(r.vgb_ma_tham_chieu or "").upper(), []):
			ra[ten] = r.name
	if ghi_chu is not None and ra:
		nha = _bill_nha(set(ra.values()))
		for ten in [t for t, v in ra.items() if v in nha]:
			ghi_chu[ten] = dict(nha[ra.pop(ten)])
	return ra


def _bill_nha(ten_ds):
	"""{ten bill: {"cau", "bill"}} cua cac bill da huy mem va nha tien ra.

	v628 (De bao 02/11/2026, ca TH3): bill SOL3D4A9 bam nham diem ban, nhan
	1.130.000 roi bi huy. Bill lap lai TCVURLV8 khong gan duoc vi bill da huy
	van giu khoan tien. Luat THUAN o doi_soat_ck.bill_huy_nha: nhap da huy
	mem va chua co phieu hoan tien thi nha tien."""
	from vagabond import doi_soat_ck as dsck

	ten_ds = sorted({str(t) for t in (ten_ds or ()) if t})
	if not ten_ds:
		return {}
	try:
		rows = frappe.get_all(
			"Sales Invoice", filters={"name": ["in", ten_ds]},
			fields=["name", "docstatus", "vgb_huy", "vgb_huy_luc", "vgb_huy_ly_do",
				"custom_pancake_display_id"], limit_page_length=0)
		hoan = {r.hoa_don for r in frappe.get_all(
			"Vagabond Hoan Tien", filters={"hoa_don": ["in", ten_ds], "trang_thai": ["!=", "Da huy"]},
			fields=["hoa_don"], limit_page_length=0)}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc bill da huy nha tien")
		return {}
	nha = dsck.bill_huy_nha(rows, hoan)
	return {
		r.name: {"cau": dsck.cau_bill_nha(r.custom_pancake_display_id, r.name, r.vgb_huy_luc, r.vgb_huy_ly_do),
			"bill": r.name}
		for r in rows if r.name in nha
	}


def _gd_qua_han(gds):
	"""Ten cac dong ve da qua PHUT_MO_COI phut (v628). Dong thieu ngay hay gio
	thi khong tinh la qua han."""
	from vagabond import doi_soat_ck as dsck

	hom_nay = nowdate()
	bay_gio = _phut_trong_ngay(now_datetime())
	return {
		g.get("ten") for g in (gds or [])
		if g.get("ten") and dsck.qua_han_mo_coi(g.get("ngay"), g.get("phut"), hom_nay, bay_gio)
	}


def _gd_thay_duoc(tien, ngay=None, sai_so=None):
	"""Cac khoan tien dung bang `tien` trong ngay ma chua bill nao nhan.

	Khong loc theo gio: nguoi dang nhin man hinh biet ro khach vua tra luc
	nao, chinh xac hon moi khung gio may tu dat. May chi lo phan may lam
	tot hon nguoi: doc het sao ke va loai nhung khoan da co chu.
	"""
	t = flt(tien)
	if t <= 0:
		return []
	con = _gd_chua_ai_nhan(ngay)
	sai = SAI_SO_DO_TIEN if sai_so is None else flt(sai_so)
	return [g for g in con if khop_tien.cung_tien(g.get("tien"), t, sai)]


@frappe.whitelist()
def pos_do_tien(tien=0, ngay=None, name=None, quay=None, nguon=""):
	"""Sao ke tien ve trong ngay, loc theo chip tai khoan. KHONG ghi gi.

	Tra ve CA HAI thu, vi anh Viet 01/09/2026 muon ca hai:

	  - Khoan nao DUNG BANG so phai thu va chua hoa don nao nhan: danh dau
	    `khop` de man hinh day len dau, do la de xuat cua may.
	  - VA toan bo giao dich trong ngay cua chip dang chon, ke ca da co chu
	    hay lech so tien, de nguoi tu nhin va tu chon.

	v610 (anh Viet 24/10/2026, bill TCVEHQHG): them chip `nguon`.
	  diem    tien vao tai khoan ao cua diem nay, nhu truoc
	  cty     tien vao THANG tai khoan chinh (khach xin so tai khoan roi
	          chuyen tay), truoc day khong bao gio hien ra
	  tat_ca  moi khoan tien ve trong ngay
	Bo trong thi may tu chon: diem khong co khoan dung so tien ma tai khoan
	chinh co thi mo thang chip tai khoan chinh.

	Goi duoc ca khi bill CHUA luu (man bam bill, truyen `tien` va `quay`)
	lan khi bill da luu (truyen `name`, may tu biet diem va so tien).
	"""
	_kiem_quyen_ban()
	from vagabond import doi_soat_ck as dsck

	t = flt(tien)
	diem = str(quay or "").strip().upper()
	ma_bill_nay = ()
	if name:
		si = frappe.db.get_value(
			"Sales Invoice", str(name),
			["grand_total", "vgb_quay", "custom_nguon", "posting_date", "vgb_ma_tham_chieu",
				"custom_pancake_display_id"],
			as_dict=True) or {}
		if not t:
			t = flt(si.get("grand_total"))
		if not diem:
			diem = _diem_cua_bill(si) or ""
		if not ngay and si.get("posting_date"):
			ngay = si.get("posting_date")
		ma_bill_nay = _ma_cua_bill(si)
	ngay = str(getdate(ngay or nowdate()))
	try:
		tk = tai_khoan.tk_cho("", diem)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc tai khoan cua diem")
		tk = {}
	rieng = 1 if cint((tk or {}).get("rieng")) else 0
	khoa_diem = (tai_khoan.CN_DIEM + diem) if diem else ""
	gds = _gd_ngay(ngay)
	for g in gds:
		g["gio"] = _gio_hhmm(g.get("phut"))
	ghi_chu = {}
	co_chu = _gd_co_chu_toan_he(gds, name, ma_bill_nay, ghi_chu)
	kq = dsck.dung_bang_do_tien(
		gds, dsck.bang_dau_he(), khoa_diem, rieng, t,
		co_chu, frappe.get_roles(), nguon,
		lambda a, b: khop_tien.cung_tien(a, b, SAI_SO_DO_TIEN), ghi_chu)
	kq.update({
		"tien": t,
		"ngay": ngay,
		"diem": diem,
		"tk_rieng": rieng,
		"tk_stk": str((tk or {}).get("stk") or ""),
	})
	return kq


def _ma_cua_bill(si):
	"""Moi ma ma bill nay tung mang: o Ma tham chieu (doi thanh so ngan hang
	sau khi gan tay) va ma bill goc in tren QR (nam yen o custom_pancake_display_id).
	Codex #497 v1 (4366436291): chi so voi o Ma tham chieu thi sau lan gan dau
	ma bill goc trong noi dung bi tuong la cua bill khac."""
	lay = si.get if hasattr(si, "get") else (lambda k: getattr(si, k, None))
	return tuple(sorted({
		str(lay(k) or "").strip().upper()
		for k in ("vgb_ma_tham_chieu", "custom_pancake_display_id")
		if str(lay(k) or "").strip()
	}))


def _chu_ma_bill(gds, ten_bill=None, tu_do=None):
	"""Ma bill nao trong noi dung sao ke dang thuoc hoa don nao (tru bill dang xem).

	Hoi ca hai o: Ma tham chieu va ma bill goc. Tra {ma: ten hoa don}.

	tu_do  (v628) truyen dict vao thi bill da huy mem nha tien KHONG con giu
	       ma: ma chi con bill nha giu thi vao tu_do {ma: {"cau", "bill"}}."""
	ma = set()
	for g in gds or []:
		for m in RE_MA_BILL.findall(str(g.get("mo_ta") or "").upper()):
			ma.add(m)
	if not ma:
		return {}
	ra = {}
	moi = {}
	try:
		for o in ("custom_pancake_display_id", "vgb_ma_tham_chieu"):
			for r in frappe.get_all(
					"Sales Invoice",
					filters={o: ["in", sorted(ma)], "docstatus": ["<", 2]},
					fields=["name", o], limit_page_length=0):
				m = str(r.get(o) or "").strip().upper()
				if m and r.name != ten_bill:
					ra.setdefault(m, r.name)
					moi.setdefault(m, [])
					if r.name not in moi[m]:
						moi[m].append(r.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: hoi chu ma bill trong sao ke")
	if tu_do is None or not moi:
		return ra
	nha = _bill_nha({t for ds in moi.values() for t in ds})
	ra = {}
	for m, ds in moi.items():
		song = [t for t in ds if t not in nha]
		if song:
			ra[m] = song[0]
		else:
			tu_do[m] = dict(nha[ds[0]])
	return ra


def _gd_co_chu_toan_he(gds, ten_bill=None, ma_cua_bill=(), ghi_chu=None):
	"""Dong sao ke nao da co chu, hoi TOAN HE chu khong rieng bill quay.

	Truoc v610 nut Do tien chi hoi o Ma tham chieu cua hoa don ban. Du the
	cung du, vi no chi soi tai khoan ao cua diem. Nay mo ra tai khoan chinh,
	noi con nhan tien khach si tra no, nha cung cap hoan tien, nen phai hoi
	du bon cho:
	  1. hoa don ban KHAC dang mang so tham chieu do (cach cu)
	  2. moi luong doi soat khac va o vgb_gd_sepay (doi_soat_sepay.chu_cua_giao_dich)
	  3. dong mang ma bill cua MOT BILL KHAC trong noi dung
	  4. dong da khop chung tu trong Doi chieu ngan hang cua ERPNext
	Tra {ten_gd: cau noi ai dang giu}.

	ghi_chu  (v628) chi nut Do tien va cua gan tien truyen vao. Khi do bill
	         da huy nha tien, va ma cua bill mat truoc khi luu da qua 15 phut,
	         khong con giu dong nao; cau giai thich vao ghi_chu.

	Codex #497 v1 (4366436285): bill dang xem phai bi loai NGAY o nguon 1,
	truoc khi gop. Ban d6777aa gop truoc roi moi xoa muc cua bill dang xem, nen
	dong vua thuoc bill nay vua thuoc phieu cong no bi xoa sach chu.
	"""
	ra = {k: v for k, v in (_gd_da_co_chu(gds, ghi_chu) or {}).items() if not ten_bill or v != ten_bill}
	try:
		from vagabond import doi_soat_sepay as dss

		# Codex #497 v2 (4367048767): phieu cu co the luu SO THAM CHIEU ngan
		# hang thay vi ten dong, nen hoi ca hai khoa roi quy ve ten dong.
		ve_ten = {}
		for g in gds or []:
			ten = str(g.get("ten") or "").strip()
			for k in (ten, str(g.get("tham_chieu") or "").strip()):
				if ten and k:
					ve_ten.setdefault(k, ten)
		for ma, chu in (dss.chu_cua_giao_dich(sorted(ve_ten), bo_qua_hoa_don=ten_bill) or {}).items():
			if ma in ve_ten:
				ra.setdefault(ve_ten[ma], chu)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: hoi chu toan he cho nut Do tien")
	from vagabond import doi_soat_ck as dsck

	tu_do = {} if ghi_chu is not None else None
	chu_ma = _chu_ma_bill(gds, ten_bill, tu_do)
	for ten, chu in dsck.chu_theo_noi_dung(
			gds, ma_cua_bill, RE_MA_BILL, chu_ma, tu_do,
			_gd_qua_han(gds) if ghi_chu is not None else None, ghi_chu).items():
		ra.setdefault(ten, chu)
	return ra


def _gio_hhmm(phut):
	"""Doi so phut ke tu dau ngay thanh chu '14:32'. THUAN."""
	try:
		p = int(round(float(phut)))
	except (TypeError, ValueError):
		return ""
	return "%02d:%02d" % ((p // 60) % 24, p % 60)


@frappe.whitelist()
def pos_gan_tien(name=None, gd=None):
	"""Thu ngan chon mot khoan tien la cua bill nay.

	Ghi so tham chieu ngan hang vao o Ma tham chieu, va de lai mot dong
	trong ghi chu doi soat. Gan tay ma khong ghi lai thi cuoi thang ke toan
	thay con so la khong biet ai gan, gan luc nao.
	"""
	_kiem_quyen_ban()
	return _gan_tien_vao(name, gd)


def _gan_tien_vao(name=None, gd=None, tu_bill=None):
	"""Than cua pos_gan_tien. `tu_bill` (v628): khoan dang thuoc bill da huy
	`tu_bill` va dang duoc chuyen sang bill lap lai ngay sau khi huy (huy
	bill da nhan tien, chon "lap lai o quay khac"). Luc do nguon goc khoan
	tien da ro (bill cu da khop no), nen khong doi vai quan ly cho khoan
	ngoai tai khoan cua diem moi; OTP huy bill da la chot kiem soat."""
	ten = str(name or "").strip()
	ma_gd = str(gd or "").strip()
	if not ten or not ma_gd:
		frappe.throw("Thiếu hoá đơn hoặc dòng sao kê cần gắn.")
	si = frappe.get_doc("Sales Invoice", ten)
	cua_tinh_tien.kiem_bill(si, doi_soat=True)
	if si.docstatus == 2:
		frappe.throw("Hoá đơn %s đã huỷ, không gắn tiền được." % ten)
	if cint(si.get("vgb_huy") or 0):
		frappe.throw("Hoá đơn %s đã huỷ, không gắn tiền được." % ten)
	g = frappe.db.get_value(
		"Bank Transaction", ma_gd,
		["name", "deposit", "reference_number", "date", "docstatus", "description",
			"unallocated_amount", "creation"], as_dict=True)
	if not g or cint(g.docstatus) == 2:
		frappe.throw("Không tìm thấy dòng sao kê %s." % ma_gd)
	# v1128: máy nối khoản không mã vào đơn ERP cũng khoá dòng sao kê này trước khi ghi.
	# Khoá rồi đọc hiện tại, để hai bên không cùng nhận một khoản.
	from vagabond import noi_tien_don

	chu_don = noi_tien_don.chu_cua([g.name], bo_qua_hoa_don=ten, khoa=True).get(g.name)
	if chu_don:
		frappe.throw("Khoản này đã thuộc %s. Nếu không phải tiền của đơn đó thì mở đơn, bấm Gỡ ở khối Thanh toán rồi gắn lại." % chu_don)
	# v610: khoan KHONG vao tai khoan ao cua diem (vao thang tai khoan chinh,
	# hoac tai khoan ao cua diem khac, cua khach si) thi chi quan ly cua hang
	# va ke toan duoc gan (anh Viet 24/10/2026). Kiem o CUA GHI, man hinh an
	# nut chi la cho de nhin.
	from vagabond import doi_soat_ck as dsck

	diem = _diem_cua_bill(si) or ""
	try:
		rieng = cint((tai_khoan.tk_cho("", diem) or {}).get("rieng"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc tai khoan cua diem khi gan tien")
		rieng = 1
	khoa_diem = (tai_khoan.CN_DIEM + diem) if diem else ""
	mo_ta = "%s %s" % (g.description or "", g.reference_number or "")
	khoa_gd, nhan_tk = dsck.thuoc_tk(mo_ta, dsck.bang_dau_he())
	ngoai = not (not rieng or (khoa_gd and khoa_gd == khoa_diem))
	# Dong da co chu o BAT KY luong nao (cong no, hoan tien, bo sao ke, hoa
	# don da ghi so) thi khong gan duoc. Tai khoan chinh nhan ca tien khach si
	# tra no, gan nham la mot lan tien tinh hai cho.
	#
	# v628: hoi kem ghi_chu, nen bill da huy chua hoan tien va bill mat truoc
	# khi luu (qua 15 phut) nha tien ra; cau giai thich di vao ghi chu doi soat.
	ghi_chu = {}
	co_chu = _gd_co_chu_toan_he(
		[{"ten": g.name, "mo_ta": mo_ta,
			"tham_chieu": (g.reference_number or "").strip(),
			"ngay": str(getdate(g.creation)) if g.creation else str(g.date or ""),
			"phut": _phut_trong_ngay(g.creation) if g.creation else None,
			"da_phan_bo": max(0.0, flt(g.deposit) - flt(g.unallocated_amount))
				if g.unallocated_amount is not None else 0.0}],
		ten, _ma_cua_bill(si), ghi_chu)
	if co_chu.get(g.name):
		frappe.throw("Khoản này đã thuộc về %s. Một khoản tiền chỉ thuộc về một chứng từ." % co_chu[g.name])
	nha = ghi_chu.get(g.name) or {}
	chuyen_tu = tu_bill and nha.get("bill") == tu_bill
	if tu_bill and not chuyen_tu:
		frappe.throw("Khoản %s không thuộc bill đã huỷ %s nên không chuyển tự động được. Dùng nút Dò tiền." % (ma_gd, tu_bill))
	if not chuyen_tu and not dsck.duoc_gan(khoa_gd, khoa_diem, rieng, frappe.get_roles()):
		frappe.throw(
			"Khoản này %s, không phải tài khoản của điểm %s. Chỉ Quản lý cửa hàng "
			"hoặc Kế toán được gắn khoản này cho bill. Nhờ quản lý mở màn Đối soát "
			"chuyển khoản để gắn." % (nhan_tk.lower() if nhan_tk == dsck.NHAN_CTY else "vào " + nhan_tk, diem or "này"))
	tc = re.sub(r"\s+", "", str(g.reference_number or "")).upper()
	if not RE_MA_NGAN_HANG.fullmatch(tc):
		frappe.throw(
			"Dòng sao kê này không có số tham chiếu ngân hàng nên máy không "
			"gắn được. Báo quản trị hệ thống kiểm lại dòng %s." % ma_gd
		)
	# Khong de hai bill cung om mot so tham chieu.
	trung = frappe.get_all(
		"Sales Invoice",
		filters={"vgb_ma_tham_chieu": tc, "docstatus": ["<", 2], "name": ["!=", ten]},
		fields=["name"], limit_page_length=0)
	# v628: bill da huy nha tien khong con om so tham chieu.
	if trung:
		bo = _bill_nha({r["name"] for r in trung})
		trung = [r for r in trung if r["name"] not in bo]
	if trung:
		frappe.throw(
			"Khoản này đã gắn cho hoá đơn %s rồi. Một khoản tiền chỉ thuộc về "
			"một hoá đơn." % trung[0]["name"])
	# Lech so tien thi KHONG chan, nhung phai ghi ro ca hai con so.
	#
	# Chan la sai: khach tra du 65.000 bang mot lan chuyen 65.000 thi khop,
	# nhung khach tra gop hai bill, hay tra chan 70.000 cho tien le, la may
	# chan mat duong doi soat duy nhat con lai. Nguoi dung day nhin thay ca
	# hai con so, ho quyet dinh duoc. Viec cua may la ghi lai that ro de ke
	# toan cuoi thang doc ra hieu ngay.
	lech = flt(g.deposit) - flt(si.grand_total)
	ai = frappe.utils.get_fullname(frappe.session.user) or frappe.session.user
	dong = ("Thu ngân dò tay: gắn khoản %s đ ngày %s, số tham chiếu %s.%s" if not ngoai else
		("Quản lý dò tay (" + ai + ", " + nhan_tk.lower() + "): gắn khoản %s đ ngày %s, số tham chiếu %s.%s")) % (
		fmt_money(flt(g.deposit)), g.date, tc,
		("" if abs(lech) <= SAI_SO_DO_TIEN else
		 " Lệch %s đ so với hoá đơn %s đ." % (fmt_money(lech), fmt_money(flt(si.grand_total)))))
	if nha.get("cau"):
		dong += " " + nha["cau"]
	co = (si.get("vgb_ghi_chu_doi_soat") or "").strip()
	if si.docstatus == 0:
		si.vgb_ma_tham_chieu = tc
		if dong not in co:
			si.vgb_ghi_chu_doi_soat = (co + " | " + dong) if co else dong
		si.flags.ignore_permissions = True
		si.save()
	else:
		# Bill da ghi so thi khong mo ra sua ca chung tu, chi vet hai o.
		frappe.db.set_value("Sales Invoice", ten, {
			"vgb_ma_tham_chieu": tc,
			"vgb_ghi_chu_doi_soat": (co + " | " + dong) if co and dong not in co else (co or dong),
		}, update_modified=False)
	if nha.get("bill"):
		# Vet tren ca bill cu: khoan tien da di dau, ai chuyen, luc nao.
		cu = (frappe.db.get_value("Sales Invoice", nha["bill"], "vgb_ghi_chu_doi_soat") or "").strip()
		vet = "Khoản %s đ (số tham chiếu %s) đã chuyển sang bill %s (%s) lúc %s, người gắn %s." % (
			fmt_money(flt(g.deposit)), tc, si.get("custom_pancake_display_id") or ten, ten,
			str(now_datetime())[:16], ai)
		frappe.db.set_value("Sales Invoice", nha["bill"], "vgb_ghi_chu_doi_soat",
			(cu + " | " + vet) if cu else vet, update_modified=False)
	frappe.db.commit()
	return {"ma_tham_chieu": tc, "nhan": flt(g.deposit), "lech": lech, "tu_bill": nha.get("bill") or ""}


def tien_da_sang_bill_khac(ten_bill, ds_gd):
	"""Trong cac dong `ds_gd` cua bill `ten_bill`, dong nao da gan cho MOT BILL
	KHAC dang song (so tham chieu nam o o Ma tham chieu cua bill kia).
	Tra (tong tien, [ten bill kia]). Dung cho phieu hoan tien (v628)."""
	ds_gd = [str(x) for x in (ds_gd or []) if x]
	if not ds_gd:
		return 0.0, []
	rows = frappe.get_all("Bank Transaction", filters={"name": ["in", ds_gd]},
		fields=["name", "deposit", "reference_number"], limit_page_length=0)
	tc = {re.sub(r"\s+", "", str(r.reference_number or "")).upper(): flt(r.deposit) for r in rows
		if str(r.reference_number or "").strip()}
	if not tc:
		return 0.0, []
	giu = frappe.get_all("Sales Invoice",
		filters={"vgb_ma_tham_chieu": ["in", sorted(tc)], "docstatus": ["<", 2], "vgb_huy": 0,
			"name": ["!=", str(ten_bill or "")]},
		fields=["name", "vgb_ma_tham_chieu"], limit_page_length=0)
	tong, ds = 0.0, []
	da = set()
	for r in giu:
		k = str(r.vgb_ma_tham_chieu or "").upper()
		if k in tc and k not in da:
			da.add(k)
			tong += tc[k]
			ds.append(r.name)
	return tong, ds


def _gd_cua_bill(si):
	"""Cac dong sao ke da khop cho mot bill (theo ma bill va theo so tham chieu)."""
	try:
		kq = _sepay_cho_bill(si) or {}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc tien cua bill")
		kq = {}
	return flt(kq.get("nhan")), list(kq.get("gd") or []), chiem_sao_ke.phan_ro(kq)[2]


@frappe.whitelist()
def pos_tien_bill(name=None):
	"""Bill nay da nhan bao nhieu tien chuyen khoan (v628). CHI DOC.

	Man Huy bill hoi truoc khi huy: bill da nhan tien thi phai chon cach xu
	ly tien (lap lai o quay khac, huy va hoan tien, huy lap lai sau). Man bill
	da ghi so hoi de biet khach tra thua bao nhieu."""
	_kiem_quyen_ban()
	ten = str(name or "").strip()
	if not ten or not frappe.db.exists("Sales Invoice", ten):
		frappe.throw("Không tìm thấy hoá đơn %s." % ten)
	si = frappe.get_doc("Sales Invoice", ten)
	nhan, gd, nhieu_ma = _gd_cua_bill(si)
	# Ô tham chiếu có thể đã đổi thành số ngân hàng; mã bill gốc nằm ở ô số đơn.
	nhieu_ma = nhieu_ma or chiem_sao_ke.phan_ro(_sepay_bill(si.get("custom_pancake_display_id")))[2]
	tong = flt(si.grand_total)
	hoan = frappe.db.get_value(
		"Vagabond Hoan Tien", {"hoa_don": ten, "trang_thai": ["!=", "Da huy"]},
		["name", "trang_thai", "loai_hoan", "so_tien"], as_dict=True)
	return {
		"name": ten,
		"nhan": nhan,
		"tong": tong,
		# v1197: lần chuyển ghi hai mã thì phần dư có thể là tiền của bill kia, không báo thừa.
		"thua": max(0.0, round(nhan - tong)) if nhan > tong + SAI_SO_DO_TIEN and not nhieu_ma else 0.0,
		"nhieu_ma": nhieu_ma,
		"so_gd": len(gd),
		"da_huy": cint(si.get("vgb_huy") or 0),
		"ghi_so": cint(si.docstatus),
		"phieu_hoan": hoan or None,
	}


@frappe.whitelist()
def pos_chuyen_tien(tu=None, den=None):
	"""Chuyen khoan tien cua bill da huy `tu` sang bill lap lai `den` (v628).

	De bao 02/11/2026 (TH3): thu ngan chon nham diem ban, bill da nhan tien
	bi huy roi lap lai o quay dung, tien van dinh vao bill cu. Nay buoc "Chon
	nham quay: lap lai o quay khac" tu goi ham nay ngay khi bill moi luu xong.
	Chi chuyen duoc khi bill cu da huy, chua co phieu hoan tien, va dung mot
	khoan tien (nhieu khoan thi nguoi do tay bang nut Do tien)."""
	_kiem_quyen_ban()
	tu = str(tu or "").strip()
	den = str(den or "").strip()
	if not tu or not den or tu == den:
		frappe.throw("Thiếu bill cũ hoặc bill mới để chuyển tiền.")
	if tu not in _bill_nha([tu]):
		frappe.throw(
			"Bill %s chưa huỷ, hoặc đã có phiếu hoàn tiền, nên tiền của nó không chuyển sang bill khác được." % tu)
	_nhan, gd, _nhieu = _gd_cua_bill(frappe.get_doc("Sales Invoice", tu))
	if not gd:
		return {"chuyen": 0, "ly_do": "Bill %s chưa nhận khoản tiền nào." % tu}
	if len(gd) > 1:
		return {"chuyen": 0, "ly_do": "Bill %s có %d khoản tiền, mở bill mới bấm Dò tiền để gắn từng khoản." % (tu, len(gd))}
	kq = _gan_tien_vao(den, gd[0], tu_bill=tu)
	kq["chuyen"] = 1
	return kq


TAM_CU_NGAY = 14


def _tam_tinh_ngay_truoc(loc, ngay):
	"""Bill Tạm tính các ngày trước còn treo của điểm bán. Danh sách hoá đơn chỉ
	đọc một ngày, nên bill quên chốt qua nửa đêm là không màn nào nhắc nữa."""
	ds = frappe.get_all(
		"Sales Invoice",
		filters=dict(loc, posting_date=["between", [str(add_days(ngay, -TAM_CU_NGAY)), str(add_days(ngay, -1))]],
			docstatus=0, vgb_tam_tinh=1, vgb_huy=0),
		fields=["name", "creation", "posting_date", "grand_total", "custom_nguon", "custom_pancake_display_id", "remarks",
			"vgb_so_ban", "customer", "customer_name", "vgb_khach_no"],
		order_by="creation asc", limit_page_length=0,
	)
	return gan_khach_vao_dong(ds) or []


def _bill_cua_ngay(loc, ngay, truong):
	"""Bill của một điểm bán trong MỘT ngày, mới trước. MỘT nguồn cho màn Hoá đơn hôm nay và Chốt ca.

	Quầy đếm theo NGÀY BÁN (anh Việt 31/12/2026: sáng mở ca thấy 40 bill tháng 10, 11 vừa ghi sổ bù trong
	Hôm nay). Bill cũ ghi sổ bù mang posting_date hôm nay nhưng nằm ở danh sách của ngày bán, không vào số
	đếm, tổng, Chốt ca hôm nay. Điểm không quầy (Sales Online) theo ngày hoá đơn, như ca_quay và nop_quy."""
	from vagabond import ngay_ban

	ngay = str(ngay)[:10]
	loc = dict(loc, docstatus=["<", 2])
	if not isinstance(loc.get("vgb_quay"), str):
		return frappe.get_all("Sales Invoice", filters=dict(loc, posting_date=ngay), fields=list(truong) + ["posting_date", ngay_ban.TRUONG],
			order_by="creation desc", limit_page_length=0)
	return ngay_ban.bill_quay(loc, ngay, ngay, truong)


@frappe.whitelist()
def pos_ds_bill(quay=None, ngay=None):
	"""Danh sach bill trong ngay cua MOT quay, kem tinh trang SePay va HDDT."""
	_kiem_quyen_ban()
	quay = (quay or "").strip()
	if not quay:
		frappe.throw("Thiếu mã điểm bán.")
	cua_tinh_tien.kiem(cua_tinh_tien.ma_quay(quay), doi_soat=True)
	# Loc theo DIEM BAN chu khong theo ma quay: diem khong co quay tien mat
	# van co bill cua no, chi khac cho `vgb_quay` de trong.
	loc = _loc_diem_ban(quay)
	if loc is None:
		frappe.throw("Mã điểm bán %s không có trong danh sách điểm bán." % quay)
	ngay = getdate(ngay or nowdate())
	ds = _bill_cua_ngay(
		loc, ngay,
		[
			"name", "creation", "docstatus", "grand_total", "discount_amount", "total_qty",
			"custom_nguon", "custom_pancake_display_id", "remarks", "owner",
			"vgb_tam_tinh", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "vgb_ghi_chu",
			"vgb_xhd_ten", "vgb_xhd_mst", "vgb_so_ban",
			"vgb_huy", "vgb_huy_ly_do", "vgb_huy_boi", "vgb_lan_sua",
			"custom_hddt_so", "custom_hddt_trang_thai",
			# #266: chip "Hoá đơn chờ xuất cho ngày ..." và "cần đối chiếu".
			"vgb_hddt_ngay_xuat", "vgb_hddt_cho_doi_chieu",
			# Ba o duoi day chi phuc vu phep "ghi so duoc chua" ben duoi.
			"customer", "custom_pancake_id", "vgb_quay",
			# Thong tin khach cho man xem lai bill (anh Viet 01/09/2026).
			# Doc cung mot luot chu dung hoi tung don, mot ngay cao diem co
			# ca tram bill thi hoi tung don la ca tram luot.
			"customer_name", "vgb_khach_no",
			# Don hang tang: trang thai duyet quyet dinh don co ghi so duoc
			# khong, nen phai doc ve cung mot luot. Thieu o nay thi chip
			# "Khong ghi so duoc" im lang bo qua ca nhom don tang.
			"vgb_tang_duyet", "vgb_tang_loai", "vgb_tang_ly_do",
			# v550: chip và chip lọc trạng thái kho (Đã trừ kho, Chưa trừ kho,
			# Đã trừ một phần, Đã trừ bù). Máy chủ tính khoá tt_kho, xem
			# tru_kho_bu.trang_thai_kho; màn hình không tự suy.
			"update_stock", "vgb_tru_kho_ban", "vgb_chua_tru_kho", "vgb_tru_bu",
		],
	)
	sepay, _bo_qua = _sepay_theo_ma_bill(
		[r.vgb_ma_tham_chieu for r in ds if pt_ck.la_ck(r.vgb_pt_thanh_toan)]
	)
	# Don Pancake khop bang mach S<shop>O<don>T chu khong bang ma bill VGB.
	# Doc mot lan cho ca ngay, dung hoi tung dong.
	don_ck = [
		str(r.custom_pancake_display_id or "").strip() for r in ds
		if pt_ck.la_ck(r.vgb_pt_thanh_toan)
		and str(r.custom_pancake_display_id or "").strip()
	]
	theo_don = {}
	if don_ck:
		try:
			theo_don = _sepay_theo_don(cfg().pancake_shop_id, don_ck) or {}
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ban_hang: doc SePay theo don cho danh sach bill")
	ma_trung = _ma_trung_trong_ngay(ngay, [r.vgb_ma_tham_chieu for r in ds])
	_gan_can_ck(ds)  # cả danh sách, một lượt: vòng dưới đi qua mọi tờ (Codex #567)
	for r in ds:
		# Chip "Cho tien ve" tung sang do suot tren bill Pancake da tra du
		# tien, vi no chi ngo mot duong. Nay lay duong nao ra nhieu nhat.
		g = sepay.get(str(r.vgb_ma_tham_chieu or "").upper()) or {}
		ro, _gd, nhieu_ma = chiem_sao_ke.phan_ro(g)
		gd = chiem_sao_ke.tien_so_don(theo_don, r, nhieu_ma)
		r["sepay_nhan"] = max(ro, flt(gd.get("nhan")))
		r["sepay_du"] = 1 if r["sepay_nhan"] >= _can_ck(r) - 1 else 0
		r["sepay_nhieu_ma"] = 1 if nhieu_ma and not r["sepay_du"] else 0
		r["sepay_duong"] = "ma" if r["sepay_du"] else ""
		r["trung_ma"] = 1 if str(r.vgb_ma_tham_chieu or "").upper() in ma_trung else 0
	gan_khach_vao_dong(ds)
	tam_cu = _tam_tinh_ngay_truoc(loc, ngay) if ngay == getdate(nowdate()) else []
	# ANH VIET 01/09/2026: MAY KHONG DUOC TU DOAN.
	#
	#   "May cung khong can phai doan qua khung gio vi rat rui ro doan nham."
	#
	# Nen o day KHONG goi `_khop_theo_tien` nua. Phep do van con, nhung chi
	# chay khi thu ngan tu bam nut "Do tien chuyen khoan" va tu chon khoan
	# nao la cua bill nay - xem `pos_do_tien` va `pos_gan_tien`. May de xuat,
	# nguoi quyet dinh, va quyet dinh do duoc ghi lai.
	#
	# Duong doi soat that su phai sua nam o CHO KHAC: moi diem ban mot tai
	# khoan ao rieng, de sao ke tu no tach san theo diem. Xem `tai_khoan.py`.
	_gan_ly_do_treo(ds)
	from vagabond.tru_kho_bu import gan_trang_thai
	gan_trang_thai(ds)
	# Tinh trang keo don Pancake. Man hinh dan cau nay len dau bang khi don
	# chua ve, thay vi de Sales nhin danh sach it hon roi tu doan (bai hoc
	# 26-27/08/2026: hai ngay don khong ve ma khong man nao noi mot cau).
	return {
		"ngay": str(ngay),
		"bill": ds,
		"tam_cu": tam_cu,
		"pancake": pancake_nhip.tinh_trang(),
		"ly_do_treo": dict(ghi_so_dieu_kien.LY_DO),
	}


def _quay_tu_ghi_so():
	"""Tap ma quay duoc chuoi cuoi ngay ghi so, doc tu Cai dat.

	Doc y het cach chuoi cuoi ngay doc (xem `tu_ghi_so` phia tren): cung mot
	o cau hinh, cung phep tach dong va viet hoa. Doc khac di mot chut la man
	hinh noi mot dang ma may lam mot dang.
	"""
	try:
		tho = str(cfg().get("tu_ghi_so_quay") or "")
	except Exception:
		return set()
	return set(
		q.strip().upper()
		for q in tho.replace(",", "\n").splitlines()
		if q.strip()
	)


def _gan_ly_do_treo(ds):
	"""Gan `ly_do_treo` va `ly_do_treo_chu` cho tung dong bill.

	Anh Viet 27/08/2026: moi man tinh tien phai co chip loc "Khong ghi so
	duoc" de cac ban dien bo sung TRUOC 23h, thay vi den 23h may lang le bo
	qua roi sang hom sau khong ai biet don do o dau.

	Phep quyet dinh nam ben `ghi_so_dieu_kien`, la phep THUAN nen kiem thu
	duoc khong can site. O day chi lam viec doc du kien: phuong thuc hop le
	cua tung nguon, phuong thuc nao bat buoc co ma, va quay nao nam trong
	chuoi tu ghi so.
	"""
	if not ds:
		return
	try:
		can_ma = set(d["ten"] for d in pt_thanh_toan.ds(chi_dung=True) if d.get("bat"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc phuong thuc bat buoc ma")
		can_ma = set()
	quay_bat = _quay_tu_ghi_so()
	try:
		khach_le = _khach_le()
	except Exception:
		khach_le = ""
	theo_nguon = {}
	for r in ds:
		nguon = str(r.get("custom_nguon") or "")
		if nguon not in theo_nguon:
			try:
				theo_nguon[nguon] = set(_pt_cho_nguon(nguon))
			except Exception:
				# Doc khong duoc thi de None: `ly_do` se BO QUA phep kiem
				# nguon thay vi bao sai la "phuong thuc sai nguon".
				theo_nguon[nguon] = None
		q = str(r.get("vgb_quay") or "").strip().upper()
		if q:
			trong_chuoi = q in quay_bat
		else:
			# Diem khong co quay: chuoi cuoi ngay chi nhat don CO ma Pancake
			# (xem `loc_sales`). Don Sales nhap tay khong co ma do nen may
			# khong bao gio nhat, phai ghi so tay.
			trong_chuoi = bool(str(r.get("custom_pancake_id") or "").strip())
		ma = ghi_so_dieu_kien.ly_do(
			r,
			pt_hop_le=theo_nguon[nguon],
			pt_can_ma=can_ma,
			trong_chuoi=trong_chuoi,
			khach_le=khach_le,
		)
		r["ly_do_treo"] = ma
		r["ly_do_treo_chu"] = ghi_so_dieu_kien.chu(ma)


def _loc_diem_ban(ma):
	"""Bo loc frappe chon dung bill cua MOT diem ban.

	Diem CO quay thi bill mang ma quay do trong `vgb_quay`.

	Diem KHONG co quay (Sales Online) thi bill de trong `vgb_quay` - do la
	quy uoc cu cua he, khong doi duoc vi bao cao va doi soat deu dua vao no.
	Nen nhan dien theo NGUON DON cua diem: mot bill GrabFood, ShopeeFood hay
	BeFood khong mang ma quay thi chi co the la cua diem online.

	Truoc 24/08/2026 khong ham nao lam viec nay, nen diem Sales Online khong
	co man tinh tien: moi cau truy van cua man do deu loc theo `vgb_quay` va
	tra ve rong, con `_pos_lay` thi tu choi thang.
	"""
	d = diem_ban.theo_ma(str(ma or "").strip().upper())
	if not d:
		return None
	if d["quay"]:
		return {"vgb_quay": d["quay"]}
	nguon = [n for n in (d["nguon"] or []) if n]
	if not nguon:
		return None
	return {"vgb_quay": ["in", ["", None]], "custom_nguon": ["in", nguon]}


def _diem_cua_bill(si):
	"""Bill nay thuoc diem ban nao. Rong khi khong xac dinh duoc."""
	lay = si.get if hasattr(si, "get") else (lambda k: getattr(si, k, None))
	q = str(lay("vgb_quay") or "").strip()
	if q:
		return diem_ban.ma_theo_quay(q) or ""
	nguon = str(lay("custom_nguon") or "").strip()
	if not nguon:
		return ""
	for d in diem_ban.ds(chi_bat=True):
		if not d["quay"] and nguon in (d["nguon"] or []):
			return d["ma"]
	return ""


def _pos_lay(name):
	si = frappe.get_doc("Sales Invoice", name)
	if (si.get("vgb_quay") or "").strip():
		return si
	# Bill cua diem KHONG co quay (Sales Online) cung la bill cua man tinh
	# tien, chi khac cho no de trong `vgb_quay` theo quy uoc cu. Truoc day
	# cua nay tu choi thang, nen diem Sales lap duoc bill ma khong bao gio
	# chot, sua hay ghi so duoc tu app.
	if _diem_cua_bill(si):
		return si
	frappe.throw("Phiếu này không phải bill của điểm bán nào.")


def _huy_lay(name):
	"""Phieu de HUY. Nhan ca bill quay LAN don cua diem nhan don online.

	Truoc 15/08/2026 huy don phai di qua _pos_lay, ma ham do doi phieu co
	ma quay - don cua Sales Online de trong vgb_quay nen khong co duong nao
	huy tren app, ke toan phai vao ERP. Nay "Tại chỗ" va "Mang về" gan duoc
	cho ca Sales, tuc Sales nhap nham mot don la ket luon. Nhan het, cac
	chan khac (da ghi so, da co hoa don dien tu, OTP) van nguyen.
	"""
	return frappe.get_doc("Sales Invoice", name)


@frappe.whitelist()
def pos_chot(name, pt=None, ma_tham_chieu=None, giam_gia=None, ghi_chu=None, otp=None, doi_pt=None):
	"""Chot mot bill tam tinh: khach thanh toan xong, cashier chon phuong
	thuc, bill thanh bill thuong cho ghi so. Cung dung de sua pt/ghi chu
	cua bill nhap chua ghi so."""
	_kiem_quyen_ban()
	si = _pos_lay(name)
	cua_tinh_tien.kiem_bill(si)
	if si.docstatus != 0:
		frappe.throw("Hoá đơn này đã ghi sổ rồi, không sửa được nữa.")
	from vagabond import uu_dai_ban

	# Duong nay cung phai qua cua quyen bo mon, khong thi thu ngan chi can
	# in tam tinh xong bam Chot kem giam gia la lach duoc chot chan ben
	# pos_sua_don. Chon phuong thuc thanh toan van tu do - do la nghiep vu
	# binh thuong, khong dinh gi den tien cua bill.
	if quyen_quay.them_giam_gia(si, giam_gia):
		if not otp and not _otp_la_sep():
			frappe.throw(
				"Bill này đã in tạm tính đưa khách rồi, thêm giảm giá thì cần mã "
				"OTP của quản lý ca. Bấm xin mã rồi nhập vào."
			)
		_otp_kiem(otp, "thêm giảm giá khi chốt bill")
	# v643: ưu đãi khách chọn tại bàn tính lại SAU cửa OTP giảm tay, TRƯỚC mọi
	# thay đổi khác, trên giỏ cuối cùng có khoá chương trình và theo giảm tay
	# MỚI thu ngân gửi lên (Codex PR #546 vòng 2). Số đổi mà thu ngân không
	# đổi giảm tay thì uu_dai_ban lưu số mới và dừng chốt để báo khách; lượt
	# dùng ghi sau khi lưu (sau_chot).
	from vagabond import diem_otp

	truoc_diem = diem_otp.tien_truoc_diem(si)
	kq_ud = uu_dai_ban.truoc_chot(si, giam_tay=giam_gia) if cint(si.get("vgb_tam_tinh")) else None
	if pt:
		pt = _kiem_pt(pt, si.custom_nguon)
		ma_tham_chieu = luat_thanh_toan.ma_can_ghi(
			ma_tham_chieu, si.vgb_ma_tham_chieu, pt, si.vgb_pt_thanh_toan)
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		chon_pt_ca_don(si, pt, doi_pt=cint(doi_pt))
		si.vgb_ma_tham_chieu = _chuan_ma_tham_chieu(pt, ma_tham_chieu, bat_buoc=False)
		if si.vgb_ma_tham_chieu:
			_kiem_trung_ma(pt, si.vgb_ma_tham_chieu, bo_qua=si.name)
		_chan_tang_thieu(si)
	_nan_pt_tai_cho(si)
	if ghi_chu is not None:
		si.vgb_ghi_chu = (ghi_chu or "").strip()
	tra_diem = 0
	if giam_gia is not None:
		si.apply_discount_on = "Grand Total"
		# Cong phan giam rieng (diem, uu dai ban) vao - xem _giam_rieng.
		si.discount_amount = flt(giam_gia) + _giam_rieng(si)
		tra_diem = diem_otp.ha_diem_vua_muc(si, truoc_diem)
	si.vgb_tam_tinh = 0
	si.flags.ignore_permissions = True
	si.save()
	uu_dai_ban.sau_chot(si, kq_ud)
	frappe.db.commit()
	return {"ok": 1, "name": si.name, "grand_total": si.grand_total, "tra_diem": tra_diem}


@frappe.whitelist()
def pos_xoa(name, otp=None, ly_do=None):
	"""Huy mot bill quay bam nham. Ten ham giu nguyen cho app cu con goi duoc,
	nhung viec da doi han: KHONG con xoa nua, chi danh dau da huy.

	Anh Viet chot 11/08/2026 sau khi 37 hoa don quay Tran Cao Van bi xoa
	sach: "khong duoc phep xoa vinh vien bat cu hoa don nao o bat cu phan he
	nao". Bill huy van nam nguyen trong danh sach, xem lai duoc bang chip
	"Da huy", va van phai co OTP quan ly vi tien khach da tra roi.

	Tu 15/08/2026 huy duoc CA don cua diem nhan don online, khong chi bill
	quay: Sales gio nhap duoc don "Tại chỗ" va "Mang về" nen cung phai co
	duong huy khi bam nham.
	"""
	_kiem_quyen_ban()
	si = _huy_lay(name)
	cua_tinh_tien.kiem_bill(si)
	if si.docstatus != 0:
		frappe.throw(
			"Hoá đơn đã ghi sổ rồi nên không huỷ ở đây được. Báo kế toán huỷ "
			"đúng nghiệp vụ, phiếu vẫn còn nguyên trong hệ thống."
		)
	if cint(si.get("vgb_huy") or 0):
		return {"ok": 1, "da_huy_tu_truoc": 1}
	# Bill da co so hoa don dien tu thi bat buoc phai ghi ly do: to hoa don
	# thue da nam ben co quan the roi, ke toan can biet vi sao de con lam
	# hoa don thay the cho khop.
	so_hddt = (si.get("custom_hddt_so") or "").strip()
	if (so_hddt or (si.get("custom_minvoice_id") or "").strip()) and not (ly_do or "").strip():
		frappe.throw(
			"Bill %s đã có hoá đơn điện tử số %s nên phải ghi lý do huỷ. "
			"Tờ hoá đơn thuế đã nằm bên cơ quan thuế, kế toán cần biết vì sao "
			"để làm hoá đơn thay thế cho khớp."
			% (si.get("custom_pancake_display_id") or name, so_hddt or "(chưa rõ)")
		)
	cach = _otp_kiem(otp, "huỷ bill")
	_ghi_vet(
		name,
		"Huỷ bill %s (%s đ). Lý do: %s"
		% (
			si.get("custom_pancake_display_id") or name,
			_tien(si.grand_total),
			(ly_do or "").strip() or "không ghi",
		),
		cach,
	)
	chung_tu.danh_dau_huy(si, ly_do, ghi_vet=False)
	return {"ok": 1, "da_huy": 1, "name": name}


@frappe.whitelist()
def pos_sua_don(
	name,
	otp=None,
	items=None,
	giam_gia=None,
	pt=None,
	ma_tham_chieu=None,
	ghi_chu=None,
	so_ban=None,
	xhd_ten=None,
	xhd_mst=None,
	xhd_dia_chi=None,
	xhd_email=None,
	doi_pt=None,
	gia_theo_diem=0,
):
	"""Sua lai hoa don da tinh tien cho khach - phai co ma OTP quan ly.

	Hoa don con nhap thi sua duoc het (mon, giam gia, phuong thuc, so ban,
	thong tin xuat hoa don). Hoa don DA GHI SO thi so tien da vao so sach,
	chi cho sua ghi chu - so ban - thong tin xuat hoa don; muon doi tien
	phai huy hoa don ben ke toan."""
	_kiem_quyen_ban()
	si = _pos_lay(name)
	cua_tinh_tien.kiem_bill(si)
	if cint(si.get("vgb_huy")):
		frappe.throw(
			"Bill này đã huỷ nên không sửa được. Muốn dùng lại thì báo kế toán "
			"gỡ dấu huỷ, hoặc lập bill mới."
		)
	if items is not None and isinstance(items, str):
		items = json.loads(items or "[]")
	gia_diem_sua = {}
	if items:
		# v631 (Codex PR #532 vòng 5): dòng đã lưu trên bill giữ giá đã chốt với
		# khách lúc lập bill; chỉ món THÊM MỚI theo giá điểm hiện hành. Làm trước
		# khi xét OTP. Màn sửa bill mới gửi gia_theo_diem=1: món thêm mới mang
		# giá cũ (bảng giá vừa đổi) thì CHẶN để thu ngân xem tổng mới trước.
		dong_cu = {x.name: x.as_dict() for x in si.items}
		gia_diem_sua = diem_ban.gia_rieng_cua_quay(si.get("vgb_quay"))
		doi_sua = sum(_gia_combo_may_chu(r, (r.get("item_code") or "").strip()) for r in items)
		diem_ban.gia_dong_tach(items, dong_cu)
		mien_sua = diem_ban.dong_giu_gia_sua(items, dong_cu)
		doi_sua += diem_ban.ap_gia_diem(items, None, gia_diem_sua, mien_sua)
		if cint(gia_theo_diem):
			from vagabond import phi_giao as _pg1

			moi = [r for i, r in enumerate(items) if i not in mien_sua]
			doi_sua += diem_ban.ap_gia_chung(
				items, None, gia_diem_sua, mien_sua, diem_ban.doc_gia_chung(moi, gia_diem_sua), (_pg1.MA_PHI_GIAO,)
			)
			if doi_sua:
				frappe.throw(diem_ban.cau_gia_vua_doi(doi_sua), title="Giá vừa đổi")
	da_ghi = si.docstatus == 1
	# Hoa don DA GHI SO thi luon phai co OTP, khong xet muc quyen: luc do
	# tien da nam trong so sach, khong con la chuyen cua quay nua.
	if da_ghi:
		can_otp, vi_sao = True, "hoá đơn đã ghi sổ"
	else:
		can_otp, vi_sao = quyen_quay.can_otp(si, items, giam_gia)
	if can_otp:
		if not otp and not _otp_la_sep():
			frappe.throw(
				"Thao tác này cần mã OTP của quản lý ca vì %s. Bấm xin mã rồi nhập vào."
				% (vi_sao or "quy định tại quầy")
			)
		cach = _otp_kiem(otp, "sửa hoá đơn")
	else:
		cach = "thu ngân " + (frappe.session.user or "")
	doi = []
	from vagabond import diem_otp

	truoc_diem = diem_otp.tien_truoc_diem(si)
	if da_ghi and (items is not None or giam_gia is not None or pt):
		frappe.throw(
			"Hoá đơn %s đã ghi sổ nên không sửa được món, giảm giá hay phương thức "
			"thanh toán. Cần đổi thì báo kế toán huỷ hoá đơn rồi bấm lại."
			% (si.get("custom_pancake_display_id") or name)
		)
	if items is not None:
		from vagabond import phieu_mon

		rows = []
		da_dung_dong = set()
		for r in items or []:
			if r.get("dong_goc"):
				if r["dong_goc"] in da_dung_dong:
					frappe.throw("Một dòng bill bị gửi hai lần. Tải lại bill rồi sửa tiếp.")
				da_dung_dong.add(r["dong_goc"])
			ma = (r.get("item_code") or "").strip()
			if not ma or not frappe.db.exists("Item", ma):
				frappe.throw("Không có mã hàng %s trong hệ thống." % (ma or "(trống)"))
			sl = flt(r.get("qty") or 0)
			if sl <= 0:
				frappe.throw("Số lượng của %s phải lớn hơn 0." % ma)
			d = _dung_dong_mon(r)
			from vagabond.combo_mon import giu_dong_sua
			# Món lẻ thêm mới trùng thành phần combo: giá hợp lệ là giá ĐIỂM nếu
			# điểm có giá riêng cho món đó (Codex PR #532), không thì giá danh mục.
			rows.append(giu_dong_sua(si, r, d, gia_diem_sua))
		# Phi giao gom ve mot dong qty 1 (xem phi_giao.py).
		from vagabond import phi_giao as _pg

		# v1272: dòng nào giữ lại từ dòng nào, để phần đã ra phiếu làm món đi theo đúng ly.
		dong_goc = {id(d): r.get("dong_goc") or r.get("tach_tu") for r, d in zip(items or [], rows)}
		rows = _pg.gom(rows, 0)
		if not rows:
			frappe.throw("Hoá đơn phải còn ít nhất một món.")
		phieu_mon.neo_luot_cu(si.name)
		si.set("items", [])
		giu_lai = []
		for d in rows:
			x = si.append("items", d)
			if dong_goc.get(id(d)):
				giu_lai.append((dong_goc[id(d)], x))
		doi.append("món")
	if giam_gia is not None:
		si.apply_discount_on = "Grand Total"
		# Cong phan giam rieng (diem, uu dai ban) vao - xem _giam_rieng.
		si.discount_amount = flt(giam_gia) + _giam_rieng(si)
		doi.append("giảm giá")
	if items and si.docstatus == 0:
		# v643: giỏ đổi thì ưu đãi khách chọn tại bàn tính lại trên giỏ mới.
		from vagabond import uu_dai_ban

		uu_dai_ban.tinh_lai(si)
	tra_diem = 0 if da_ghi else diem_otp.ha_diem_vua_muc(si, truoc_diem)
	if tra_diem:
		doi.append("trả lại %s điểm vượt mức" % tra_diem)
	if pt:
		pt = _kiem_pt(pt, si.custom_nguon)
		ma_tham_chieu = luat_thanh_toan.ma_can_ghi(
			ma_tham_chieu, si.vgb_ma_tham_chieu, pt, si.vgb_pt_thanh_toan)
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		chon_pt_ca_don(si, pt, doi_pt=cint(doi_pt))
		si.vgb_ma_tham_chieu = _chuan_ma_tham_chieu(pt, ma_tham_chieu, bat_buoc=False)
		if si.vgb_ma_tham_chieu:
			_kiem_trung_ma(pt, si.vgb_ma_tham_chieu, bo_qua=si.name)
		_chan_tang_thieu(si)
		doi.append("phương thức thanh toán")
	_nan_pt_tai_cho(si)
	if ghi_chu is not None:
		si.vgb_ghi_chu = (ghi_chu or "").strip()
		doi.append("ghi chú")
	if so_ban is not None:
		si.vgb_so_ban = str(so_ban or "").strip()
		doi.append("số bàn")
	if xhd_mst is not None or xhd_ten is not None:
		so_mst, loi_mst = hoa_don_vat.doc_mst(xhd_mst)
		ten_moi = (xhd_ten or "").strip() or XHD_MAC_DINH
		dc_moi = (
			hoa_don_vat.sach_dia_chi_xhd(xhd_dia_chi)
			if xhd_dia_chi is not None else si.vgb_xhd_dia_chi
		)
		mail_moi = (
			(xhd_email or "").strip()
			if xhd_email is not None else si.vgb_xhd_email
		)
		duoc_ghi = _chan_doi_xhd_da_phat_hanh(si, {
			"vgb_xhd_ten": ten_moi,
			"vgb_xhd_mst": so_mst,
			"vgb_xhd_dia_chi": dc_moi,
			"vgb_xhd_email": mail_moi,
		})
	else:
		duoc_ghi = False
	if duoc_ghi:
		if loi_mst:
			frappe.throw(loi_mst)
		if so_mst and hoa_don_vat.thieu_ten_rieng(xhd_ten):
			frappe.throw(hoa_don_vat.LOI_TEN_CUT)
		si.vgb_xhd_mst = so_mst
		si.vgb_xhd_ten = ten_moi
		if xhd_dia_chi is not None:
			# CUA THU BA, va la cua da de lot to HDB-26-09-00514.
			#
			# Man Bill quay (`10-bill-quay.js`) khi mo phieu sua co CO Y bo
			# trong o ten neu ten dang la cau mac dinh, nhung van giu nguyen o
			# dia chi. Luu lai la may nhan duoc (ten rong, ma so thue rong,
			# dia chi con) va ghi thang xuong - dung to hop bi cam.
			#
			# O day KHONG nem loi nhu hai cua nguoi go, vi day la man sua ca
			# to hoa don chu khong phai man dien thong tin thue: nem loi thi
			# chan luon viec sua mon, sua tien cua nhung to cu da lo mang to
			# hop do. Thay vao do BO QUA lan ghi dia chi. To cu giu nguyen
			# nhu no dang co, khong to moi nao nhiem them.
			_moi = dc_moi
			# v839: người gõ chủ động đưa vào nguyên dòng ghi chú thì báo, như hai cửa kia.
			_chan_dia_chi_lan(_moi)
			if not hoa_don_vat.dia_chi_khong_chu(
					si.vgb_xhd_ten, si.vgb_xhd_mst, _moi, XHD_MAC_DINH):
				si.vgb_xhd_dia_chi = _moi
		if xhd_email is not None:
			si.vgb_xhd_email = mail_moi
		doi.append("thông tin xuất hoá đơn")
	si.flags.ignore_permissions = True
	if da_ghi:
		si.save(ignore_version=True)
	else:
		si.save()
	if items is not None:
		phieu_mon.ghi_sua(si.name, phieu_mon.cap_sua([(cu, x.name, flt(x.qty)) for cu, x in giu_lai]))
	frappe.db.commit()
	_ghi_vet(name, "Sửa hoá đơn: %s" % (", ".join(doi) or "không đổi gì"), cach)
	# Dem so lan sua de chip "Da sua" co cai ma loc: ban nhap sua tai cho
	# thi khong de lai dau vet nao o muc docstatus.
	if doi:
		chung_tu.ghi_nhan_sua("Sales Invoice", si.name)
	frappe.db.commit()
	return {"ok": 1, "name": si.name, "grand_total": si.grand_total, "tra_diem": tra_diem}


def _kiem_tk_ck(si, pt, ds_gd):
	"""v678: tiền về tài khoản của phương thức chuyển khoản khác thì chặn ghi sổ.

	Bill ghi "Chuyển khoản" (hạch toán 11211 MB) mà khách chuyển vào Shinhan
	(11212), hay ngược lại, thì sổ cái ghi tiền nằm sai ngân hàng và cuối
	tháng hai tài khoản cùng lệch. Thu ngân đổi phương thức là xong, nên chặn
	kèm câu chỉ đúng nút. Codex #597 vòng 1: tiền về CẢ hai ngân hàng thì dòng
	thanh toán phải chia đúng số từng ngân hàng, không thì chặn. Không biết tài
	khoản (dòng thiếu Bank Account) thì không chặn (pt_ck.soat_tk_ck)."""
	gd = chiem_sao_ke.tien_theo_tk(ds_gd)
	if not gd:
		return
	from vagabond import thanh_toan_nhieu

	tach = thanh_toan_nhieu.tach_theo_pt(thanh_toan_nhieu.dong_cua(si.name), flt(si.get("grand_total")))
	loai, ct = pt_ck.soat_tk_ck(pt, gd, pt_thanh_toan.ba_shinhan(), tach)
	ma = si.get("custom_pancake_display_id") or si.name
	if loai == "doi":
		frappe.throw(
			"Bill %s ghi %s nhưng tiền về tài khoản của %s. Mở bill, đổi phương thức "
			"thanh toán sang %s rồi lưu lại để sổ ghi đúng ngân hàng." % (ma, pt, ct, ct))
	if loai == "nhieu":
		frappe.throw(
			"Bill %s nhận chuyển khoản vào hai ngân hàng: %s. Mở bill, chia thanh toán thành "
			"từng dòng đúng số đó rồi ghi sổ." % (ma, ", ".join(
				"%s %s đ" % (p, "{:,.0f}".format(t).replace(",", ".")) for p, t in sorted(ct.items()))))


def _tc_gon(v):
	return re.sub(r"\s+", "", str(v or "")).upper()


def _bo_khoan_gan_noi_khac(si, g):
	"""Bỏ khỏi tiền của bill này những khoản NGƯỜI đã gắn tay cho bill khác. Trả (g, câu nói khoản ở đâu).

	v1271 (anh Việt 31/12/2026): khách sau quét mã QR của bill trước, nên tiền hai bill cùng mang một mã.
	Quản lý đã gắn khoản thứ hai cho đúng bill, mà máy vẫn gạch cả hai theo mã. Người gắn thì máy theo."""
	gd = [x for x in (g or {}).get("gd") or [] if x]
	if not gd:
		return g, ""
	cua_minh = _tc_gon(si.get("vgb_ma_tham_chieu"))
	dong = frappe.get_all("Bank Transaction", filters={"name": ["in", gd], "docstatus": ["<", 2]},
		fields=["name", "deposit", "withdrawal", "reference_number"], limit_page_length=0)
	tc = {_tc_gon(d.reference_number): d for d in dong}
	tim = sorted(k for k in tc if k and k != cua_minh and RE_MA_NGAN_HANG.fullmatch(k))
	khac = frappe.get_all("Sales Invoice", filters={"vgb_ma_tham_chieu": ["in", tim], "docstatus": ["<", 2],
		"vgb_huy": 0, "name": ["!=", si.name]}, fields=["name", "vgb_ma_tham_chieu"], order_by="name asc",
		limit_page_length=0) if tim else []
	giu = {tc[_tc_gon(r.vgb_ma_tham_chieu)].name: r.name for r in khac if _tc_gon(r.vgb_ma_tham_chieu) in tc}
	if not giu:
		return g, ""
	con = [d for d in dong if d.name not in giu]
	cau = " ".join("Khoản %s đ đã gắn cho bill %s." % (_tien(d.deposit), giu[d.name]) for d in dong if d.name in giu)
	return dict(g, gd=[d.name for d in con], so_gd=len(con),
		nhan=sum(flt(d.deposit) - flt(d.withdrawal) for d in con)), cau


def _nha_khoan_du(ma_gd, si):
	"""Khoản `ma_gd` người đã gắn cho bill `si` mà một bill khác đang giữ DƯ thì chuyển sang `si` (v1271).

	Chỉ khi: mã tham chiếu của `si` đúng là khoản này; ngoài một bill đó không chứng từ nào giữ; bỏ khoản này
	bill đó vẫn đủ tiền và chưa có phiếu hoàn tiền. Chỉ đổi ô đối soát, không đụng bút toán hay số tiền."""
	g = frappe.db.get_value("Bank Transaction", ma_gd, ["reference_number", "allocated_amount", "docstatus"], as_dict=True)
	if not g or cint(g.docstatus) == 2 or not _tc_gon(g.reference_number) or _tc_gon(g.reference_number) != _tc_gon(si.get("vgb_ma_tham_chieu")) \
			or flt(g.allocated_amount):
		return False
	ds = [r.name for r in frappe.get_all("Sales Invoice", filters={"vgb_gd_sepay": ["like", "%" + ma_gd + "%"],
		"docstatus": ["<", 2], "name": ["!=", si.name]}, fields=["name", "vgb_gd_sepay", "docstatus", "vgb_huy"],
		limit_page_length=0) if ma_gd in chiem_sao_ke.tach_gd(r.vgb_gd_sepay) and not (cint(r.vgb_huy) and not cint(r.docstatus))]
	if len(ds) != 1:
		return False
	from vagabond import doi_soat_sepay as dss

	if dss.chu_cua_giao_dich([ma_gd], bo_qua_hoa_don=ds[0]) or frappe.db.exists(
			"Vagabond Hoan Tien", {"hoa_don": ds[0], "trang_thai": ["!=", "Da huy"]}):
		return False
	# Khoá rồi đọc lại: hai bill cùng đòi một khoản thì người sau thấy số đã đổi.
	cu = frappe.db.get_value("Sales Invoice", ds[0], ["name", "grand_total", "vgb_gd_sepay"], as_dict=True, for_update=True)
	giu = chiem_sao_ke.tach_gd(cu.vgb_gd_sepay)
	# Khoản đã huỷ không có trong `tien`, nên nha_duoc từ chối (Codex #1321).
	tien = {d.name: flt(d.deposit) - flt(d.withdrawal) for d in frappe.get_all("Bank Transaction",
		filters={"name": ["in", giu], "docstatus": ["<", 2]}, fields=["name", "deposit", "withdrawal"], limit_page_length=0)}
	if not chiem_sao_ke.nha_duoc(giu, tien, ma_gd, _can_ck(cu)):
		return False
	vet = "Khoản %s đ (số tham chiếu %s) giữ dư đã chuyển sang bill %s lúc %s." % (
		_tien(tien.get(ma_gd)), _tc_gon(g.reference_number), si.name, str(now_datetime())[:16])
	frappe.db.set_value("Sales Invoice", cu.name, {"vgb_gd_sepay": chiem_sao_ke.gom_gd([x for x in giu if x != ma_gd])},
		update_modified=False)
	_ghi_vet(cu.name, vet, "nhả khoản giữ dư")
	return True


def _chiem_gd_bill(si, ds_gd):
	"""Ghi nhan cac dong sao ke ma bill nay dang gach, sau khi chac chan
	khong dong nao da co chu.

	Nem loi neu co dong da thuoc ve chung tu khac. Nguoi doc phai biet CHINH
	XAC dong nao va ai dang giu, khong phai mot cau "co gi do khong on".
	"""
	ds_gd = chiem_sao_ke.tach_gd("\n".join(str(x or "") for x in (ds_gd or [])))
	if not ds_gd:
		return
	from vagabond import doi_soat_sepay as dss

	chu = dss.chu_cua_giao_dich(ds_gd, bo_qua_hoa_don=si.name)
	dung_hai = [x for x in chiem_sao_ke.gd_dung_hai_lan(ds_gd, chu) if not _nha_khoan_du(x[0], si)]
	if dung_hai:
		frappe.throw(
			"Không ghi sổ được bill %s: %s. Một lần chuyển khoản chỉ được tính "
			"cho một chứng từ. Vui lòng kiểm lại mã tham chiếu, hoặc báo bộ phận "
			"kế toán đối soát tay."
			% (si.name, "; ".join("giao dịch %s đã gạch cho %s" % (m, c) for m, c in dung_hai))
		)
	si.vgb_gd_sepay = chiem_sao_ke.gom_gd(ds_gd)


def _kiem_quyen_ghi_so():
	# Kế toán độc lập không cần mang thêm vai bán hàng (#298 review3998728970).
	if not {"Accounts Manager", "Accounts User", "System Manager"} & set(frappe.get_roles()):
		frappe.throw("Chỉ kế toán được ghi sổ thủ công. Tại quầy, bấm Lưu đơn để máy xử lý theo lịch.")


@frappe.whitelist()
def pos_luu_don(name, pt=None, ma_tham_chieu=None, ghi_chu=None, doi_pt=None):
	"""Lưu nháp đã đủ điều kiện, không submit và không phát hành (#296)."""
	_kiem_quyen_ban()
	si = _pos_lay(name)
	cua_tinh_tien.kiem_bill(si)
	if si.docstatus != 0:
		frappe.throw("Đơn đã ghi sổ hoặc đã huỷ, không lưu nháp được nữa.")
	if pt:
		pt = _kiem_pt(pt, si.custom_nguon)
		ma_tham_chieu = luat_thanh_toan.ma_can_ghi(
			ma_tham_chieu, si.vgb_ma_tham_chieu, pt, si.vgb_pt_thanh_toan)
		from vagabond.tra_truoc_khach import chon_pt_ca_don

		chon_pt_ca_don(si, pt, doi_pt=cint(doi_pt))
		_chan_tang_thieu(si)
	if ma_tham_chieu is not None:
		si.vgb_ma_tham_chieu = ma_tham_chieu
	if ghi_chu is not None:
		si.vgb_ghi_chu = (ghi_chu or "").strip()
	_chuan_bi_ghi_so(si, cho_cho_duyet=True)
	si.flags.ignore_permissions = True
	si.save()
	frappe.db.commit()
	return {"ok": 1, "name": si.name, "docstatus": si.docstatus}


@frappe.whitelist()
def pos_ghi_so(name):
	"""Cửa tương thích cho kế toán; nhân viên quầy chỉ được lưu đơn."""
	_kiem_quyen_ghi_so()
	si = _pos_lay(name)
	if si.docstatus != 0:
		frappe.throw("Bill này đã ghi sổ hoặc đã huỷ rồi.")
	si.flags.vgb_thieu = []
	_chuan_bi_ghi_so(si)
	si.flags.ignore_permissions = True
	si.submit()
	frappe.db.commit()
	return {"ok": 1, "name": si.name, "thieu": xuat_khong_chan.cau(si.flags.vgb_thieu)}


# ------------------------------------------ khach tu nhap thong tin xuat HD

@frappe.whitelist()
def pos_ds_tuy_chon(quay=None):
	"""Danh muc tuy chon pha che (it duong, it da...) kieu customization Fabi.

	v640: lay tu menu dang chay cua diem (Ban hang > Bien tap menu), MOT nguon
	voi trang goi mon tai ban. Moi nhom tuy chon chon MOT muc, muc mac dinh
	("Binh thuong") khong ghi len bill. Tra hai cach tra:
	- "mon": {ma mon: [nhom]} cho mon da xep trong menu;
	- "tc": [nhom kem nhom_mon (nhom mon goc)] cho mon chua xep, va cho may
	  quay ban cu chua biet doc "mon".
	Khong truyen quay (ban app cu) thi tra nhu truoc v640.
	"""
	_kiem_quyen_ban()
	quay = str(quay or "").strip()
	if not quay:
		return {"tc": doc_tuy_chon()}
	from vagabond import bien_tap_menu

	return bien_tap_menu.tc_theo_quay(quay)


def doc_tuy_chon():
	"""Danh mục tuỳ chọn pha chế đang bật, không kiểm quyền: MỘT nguồn cho màn
	Tính tiền và trang khách gọi món tại bàn (v638). Lỗi đọc thì rỗng."""
	try:
		ds = frappe.get_all(
			"Vagabond Tuy Chon Mon",
			filters={"bat": 1},
			fields=["nhom", "lua_chon", "nhom_mon"],
			limit_page_length=0,
			ignore_permissions=True,
		)
	except Exception:
		return []
	ra = []
	for r in ds:
		ra.append(
			{
				"nhom": r.nhom,
				"lua_chon": [x.strip() for x in str(r.lua_chon or "").splitlines() if x.strip()],
				"nhom_mon": [x.strip() for x in str(r.nhom_mon or "").splitlines() if x.strip()],
			}
		)
	return ra


@frappe.whitelist()
def pos_ds_khuyen_mai(quay=None):
	"""Danh muc chuong trinh khuyen mai cho man tinh tien (kieu Fabi).

	Cau hinh trong doctype "Vagabond Khuyen Mai" tren Desk: ten, loai
	(Phan tram / So tien), gia tri, quay ap dung (trong = moi quay), bat.
	Cashier chon voucher la may tu tinh o giam gia, ten voucher di vao
	ghi chu bill de doi soat.
	"""
	_kiem_quyen_ban()
	quay = (quay or "").strip()
	try:
		ds = frappe.get_all(
			"Vagabond Khuyen Mai",
			filters={"bat": 1},
			fields=["name", "ten", "loai", "gia_tri", "quay"],
			order_by="ten asc",
			limit_page_length=0,
		)
	except Exception:
		return {"km": []}
	ra = []
	for r in ds:
		ap = (r.quay or "").strip()
		if ap and quay and ap != quay:
			continue
		ra.append({"ten": r.ten, "loai": r.loai, "gia_tri": flt(r.gia_tri)})
	return {"km": ra}


XHD_HAN_GIO = 2


def _xhd_kiem_han(creation):
	"""Ma QR tren bill ghi ro hieu luc 2 tieng - may phai giu dung loi hua.

	Qua han van con duong: khach lien he tiem, sales dien ho trong man
	Doanh thu Cua hang truoc 23h30 la hoa don van kip phat hanh trong dem.
	"""
	if not creation:
		return
	tuoi = (now_datetime() - creation).total_seconds()
	if tuoi > XHD_HAN_GIO * 3600:
		frappe.throw(
			"Mã QR này đã quá hiệu lực %s tiếng kể từ lúc in bill. "
			"Quý khách vui lòng liên hệ The Vagabond (nhắn fanpage hoặc gọi quầy) để nhân viên "
			"điền thông tin xuất hoá đơn giúp mình trước 22h hôm nay."
			% XHD_HAN_GIO
		)


@frappe.whitelist()
def pos_chot_ca(quay=None, ngay=None):
	"""Bang tong ket cuoi ca cua MOT quay: tien mat phai co trong ket,
	chuyen khoan doi voi SePay da ve, the theo tung may - lech la thay ngay
	truoc khi giao ca, khoi cai nhau hom sau (anh Viet 09/08/2026)."""
	_kiem_quyen_ban()
	quay = (quay or "").strip()
	if not quay:
		frappe.throw("Thiếu mã điểm bán.")
	cua_tinh_tien.kiem(cua_tinh_tien.ma_quay(quay), doi_soat=True)
	# Loc theo DIEM BAN chu khong theo ma quay: diem khong co quay tien mat
	# van co bill cua no, chi khac cho `vgb_quay` de trong.
	loc = _loc_diem_ban(quay)
	if loc is None:
		frappe.throw("Mã điểm bán %s không có trong danh sách điểm bán." % quay)
	ngay = getdate(ngay or nowdate())
	ds = _bill_cua_ngay(
		loc, ngay,
		[
			"name", "grand_total", "docstatus", "custom_nguon", "custom_pancake_display_id",
			"vgb_tam_tinh", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "vgb_huy",
		],
	)
	# Bill da huy khong phai doanh thu, phai bo ra TRUOC khi cong. Bo o day
	# chu khong bo trong vong lap phia duoi de tong_bill va tong_tien cuoi
	# ham cung khong dinh phai no.
	ds = [r for r in ds if not frappe.utils.cint(r.get("vgb_huy"))]
	sepay, _bo_qua = _sepay_theo_ma_bill(
		[r.vgb_ma_tham_chieu for r in ds if pt_ck.la_ck(r.vgb_pt_thanh_toan)]
	)
	# #290 D2: Sales khớp theo mã đơn Pancake, cùng nguồn với cửa ghi sổ.
	ma_don = sorted({str(r.get("custom_pancake_display_id")) for r in ds
		if r.get("custom_pancake_display_id") and pt_ck.la_ck(r.vgb_pt_thanh_toan)
		and not frappe.utils.cint(r.vgb_tam_tinh)})
	theo_don = _sepay_theo_don(cfg().pancake_shop_id, ma_don) if ma_don else {}
	pt_tong = {}
	tam_tinh = {"so": 0, "tien": 0.0}
	ck_ve = 0.0
	ck_thieu = []
	da_ghi = 0
	chua_ghi = 0
	_gan_can_ck(ds)  # cả danh sách, một lượt: vòng dưới đi qua mọi tờ (Codex #567)
	for r in ds:
		if frappe.utils.cint(r.vgb_tam_tinh):
			tam_tinh["so"] += 1
			tam_tinh["tien"] += flt(r.grand_total)
			continue
		if r.docstatus == 1:
			da_ghi += 1
		else:
			chua_ghi += 1
		pt = (r.vgb_pt_thanh_toan or "").strip() or (r.custom_nguon or "Chưa rõ")
		o = pt_tong.setdefault(pt, {"so": 0, "tien": 0.0})
		o["so"] += 1
		o["tien"] += flt(r.grand_total)
		if pt_ck.la_ck(r.vgb_pt_thanh_toan):
			# Một giao dịch xuất hiện ở hai cách khớp không được cộng hai lần.
			ro, gd_ro, nhieu_ma = chiem_sao_ke.phan_ro(sepay.get(str(r.vgb_ma_tham_chieu or "").upper()))
			_duong, g = chiem_sao_ke.chon_duong_khop([
				("ma_bill", {"nhan": ro, "gd": gd_ro}),
				("so_don_pancake", chiem_sao_ke.tien_so_don(theo_don, r, nhieu_ma)),
			], _can_ck(r))
			nhan = flt(g.get("nhan"))
			ck_ve += min(nhan, _can_ck(r))
			if nhan < _can_ck(r) - 1:
				ck_thieu.append(
					{"bill": r.vgb_ma_tham_chieu or r.name, "thieu": _can_ck(r) - nhan, "nhieu_ma": nhieu_ma}
				)
	# Tien chua nam trong ket luc chot ca: Grab Dine-Out Grab giu den T+1,
	# Cong no khach si con thieu. Tach ra de thu ngan doi chieu tien mat
	# khong bi lech, va quan ly biet con bao nhieu phai di doi.
	# Doc bang phuong thuc MOT LAN roi dung lai, khong goi trong vong lap.
	cho_ve = set(pt_thanh_toan.chua_ve_tien()) | set(pt_thanh_toan.ve_sau())
	# Hang tang KHONG nam trong "cho ve": tien do khong bao gio ve. Gop chung
	# thi man Chot ca hien mot con so "con phai di doi" trong do co ca so
	# tiem da cho di, va thu ngan lai di doi mot mon qua.
	khong_thu_pt = set(pt_thanh_toan.khong_thu())
	chua_ve = {"so": 0, "tien": 0.0, "dong": []}
	khong_thu = {"so": 0, "tien": 0.0, "dong": []}
	for k, v in pt_tong.items():
		if k in khong_thu_pt:
			khong_thu["so"] += v["so"]
			khong_thu["tien"] += v["tien"]
			khong_thu["dong"].append({"pt": k, "so": v["so"], "tien": v["tien"]})
		elif k in cho_ve:
			chua_ve["so"] += v["so"]
			chua_ve["tien"] += v["tien"]
			chua_ve["dong"].append({"pt": k, "so": v["so"], "tien": v["tien"]})
	chua_ve["dong"].sort(key=lambda x: -x["tien"])
	khong_thu["dong"].sort(key=lambda x: -x["tien"])
	return {
		"quay": quay,
		"ngay": str(ngay),
		"chua_ve": chua_ve,
		"khong_thu": khong_thu,
		"pt": [
			{"pt": k, "so": v["so"], "tien": v["tien"]}
			for k, v in sorted(pt_tong.items(), key=lambda x: -x[1]["tien"])
		],
		"ck_ve": ck_ve,
		"ck_thieu": ck_thieu,
		"tam_tinh": tam_tinh,
		"da_ghi": da_ghi,
		"chua_ghi": chua_ghi,
		"tong_bill": len(ds) - tam_tinh["so"],
		"tong_tien": sum(flt(r.grand_total) for r in ds if not frappe.utils.cint(r.vgb_tam_tinh)),
	}


def _xhd_token(name):
	"""Token in trong ma QR tren bill giay - khach chi sua duoc DUNG bill
	cua minh, khong doan duoc bill nguoi khac."""
	muoi = frappe.local.conf.get("encryption_key") or frappe.local.site
	return hashlib.sha1(("vgbxhd|%s|%s" % (name, muoi)).encode()).hexdigest()[:12]


def _kiem_link_xhd(name, t, e=None):
	from vagabond.link_xhd import link_hop_le

	if not name:
		frappe.throw("Đường dẫn không hợp lệ.")
	if e:
		bi_mat = frappe.local.conf.get("encryption_key")
		if not bi_mat or not link_hop_le(name, e, t, bi_mat, now_datetime().timestamp()):
			frappe.throw("Link không hợp lệ hoặc đã hết hạn. Quý khách vui lòng liên hệ The Vagabond để nhận link mới.")
	elif not str(t or "").isascii() or not hmac.compare_digest(str(t or ""), _xhd_token(name)):
		frappe.throw("Đường dẫn không hợp lệ.")


def _chan_phieu_xhd(si):
	if cint(si.get("docstatus")) == 2 or cint(si.get("vgb_huy")) or cint(si.get("is_return")):
		frappe.throw("Bill này đã huỷ hoặc là phiếu trả hàng. Quý khách vui lòng liên hệ The Vagabond để kiểm lại bill.")


@frappe.whitelist()
def pos_link_xhd(name, tao_moi=0):
	"""QR cũ không đổi; link gửi khách ký cả tên phiếu và hạn riêng.

	Không ghi chứng từ khi tạo link. Quyền đọc phiếu được kiểm ngoài quyền
	vai trò, tránh tạo đường vào bill mà nhân viên không được phép xem.
	"""
	from vagabond.ten_mien import link_khach
	from vagabond.link_xhd import ky_link
	from vagabond.minvoice_an_toan import da_gui
	from urllib.parse import urlencode

	_kiem_quyen_ban()
	si = frappe.get_doc("Sales Invoice", name)
	si.check_permission("read")
	_chan_phieu_xhd(si)
	if not cint(tao_moi):
		duong = "/xhd?" + urlencode({"d": name, "t": _xhd_token(name)})
		from vagabond import qua_qr

		# v1218: bill đủ điều kiện thì in kèm mã QR quà. In lại ra đúng mã cũ.
		return {"url": link_khach(duong), "duong": duong, "qua": qua_qr.cho_khach(name, cap_moi=True)}
	if da_gui(si):
		frappe.throw("Hoá đơn đã gửi hoặc đang chờ đối chiếu M-Invoice. Kế toán kiểm kết quả trước khi sửa thông tin.")
	bay_gio = now_datetime()
	# Link không sống qua lịch xuất cuối ngày; lần bấm mới không đổi hạn QR cũ.
	gio_chot = bay_gio.replace(hour=23, minute=30, second=0, microsecond=0)
	if getdate(si.posting_date) != getdate(bay_gio) or bay_gio >= gio_chot:
		frappe.throw("Đã qua thời gian khách tự điền cho bill này. Anh chị nhờ kế toán kiểm và điền giúp.")
	bi_mat = frappe.local.conf.get("encryption_key")
	if not bi_mat:
		frappe.throw("Chưa tạo được link bảo mật. Anh chị báo quản trị kiểm cấu hình site.")
	han = int(min(bay_gio.timestamp() + 7200, gio_chot.timestamp()))
	duong = "/xhd?" + urlencode({"d": name, "t": ky_link(name, han, bi_mat), "e": han})
	return {"url": link_khach(duong), "duong": duong,
		"han": (bay_gio + timedelta(seconds=han - int(bay_gio.timestamp()))).strftime("%H:%M ngày %d/%m/%Y")}


@frappe.whitelist(allow_guest=True)
def xhd_khach_xem(d=None, t=None, e=None):
	"""Khach quet QR: xem bill cua minh truoc khi dien thong tin."""
	name = (d or "").strip()
	_kiem_link_xhd(name, t, e)
	si = frappe.db.get_value(
		"Sales Invoice", name,
		["name", "posting_date", "grand_total", "custom_hddt_so", "creation",
		 "vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email",
		 "docstatus", "vgb_huy", "is_return", "custom_minvoice_id", "custom_hddt_id", "custom_hddt_trang_thai", "vgb_hddt_cho_doi_chieu"],
		as_dict=True,
	)
	if not si:
		frappe.throw("Không tìm thấy bill này.")
	_chan_phieu_xhd(si)
	if not e:
		_xhd_kiem_han(si.creation)
	si.pop("creation", None)
	from vagabond.minvoice_an_toan import da_gui
	si["da_xuat"] = 1 if da_gui(si) else 0
	for o in ("custom_minvoice_id", "custom_hddt_id", "custom_hddt_trang_thai", "vgb_hddt_cho_doi_chieu"):
		si.pop(o, None)
	si["custom_hddt_so"] = ""  # so hoa don khong phai viec cua trang khach
	if si.vgb_xhd_ten == XHD_MAC_DINH:
		si["vgb_xhd_ten"] = ""
	return si


@frappe.whitelist(allow_guest=True)
def xhd_khach_luu(d=None, t=None, ten=None, mst=None, dia_chi=None, email=None, e=None):
	"""Khach dien MST - ten - dia chi - email; ERP tu map vao don ban hang.
	Cuoi ngay lich 23h30 tu tao hoa don cho ky ben m-invoice nhu moi don."""
	name = (d or "").strip()
	_kiem_link_xhd(name, t, e)
	from vagabond.minvoice_an_toan import da_gui
	si = frappe.get_doc("Sales Invoice", name, for_update=True)
	if not si:
		frappe.throw("Không tìm thấy bill này.")
	# Có thể đã đợi khoá qua thời hạn trong lúc lượt xuất cuối ngày chạy.
	_kiem_link_xhd(name, t, e)
	_chan_phieu_xhd(si)
	if not e:
		_xhd_kiem_han(si.creation)
	if da_gui(si):
		frappe.throw("Bill này đã xuất hoá đơn điện tử rồi, không sửa được nữa. Nếu cần điều chỉnh, Quý khách vui lòng liên hệ The Vagabond.")
	so_mst, loi_mst = hoa_don_vat.doc_mst(mst)
	if loi_mst:
		frappe.throw("Mã số thuế phải có 10, 12 hoặc 13 chữ số. Đơn vị không có mã số thuế vui lòng để trống ô này.")
	ten = (ten or "").strip()
	if not ten:
		frappe.throw("Quý khách vui lòng điền tên đơn vị trên hoá đơn.")
	if not so_mst and not (dia_chi or "").strip():
		frappe.throw("Đơn vị không có mã số thuế vui lòng điền địa chỉ trên hoá đơn.")
	if hoa_don_vat.thieu_ten_rieng(ten):
		frappe.throw(hoa_don_vat.LOI_TEN_CUT)
	# Hoa don dien tu gui qua email, khong co email thi khach khong nhan
	# duoc gi ca -> bat buoc dien (anh Viet 09/08/2026).
	email = (email or "").strip()
	if not email or "@" not in email or "." not in email.split("@")[-1]:
		frappe.throw("Vui lòng nhập email để nhận hoá đơn điện tử.")
	if hoa_don_vat.loi_email_hd(email):
		frappe.throw(hoa_don_vat.loi_email_hd(email))
	dia_chi = hoa_don_vat.sach_dia_chi_xhd(dia_chi)
	_chan_dia_chi_khong_chu(ten, so_mst, dia_chi)
	frappe.db.set_value(
		"Sales Invoice", name,
		{
			"vgb_xhd_ten": ten,
			"vgb_xhd_mst": so_mst,
			"vgb_xhd_dia_chi": dia_chi,
			"vgb_xhd_email": (email or "").strip(),
		},
	)
	si.add_comment("Comment", "Khách tự điền thông tin xuất hoá đơn qua link/QR của bill này.")
	frappe.db.commit()
	# Gui mail bao da tiep nhan - khach dien xong co ngay mot dong hoi am,
	# khoi thap thom khong biet may co nhan duoc khong (anh Viet 09/08/2026).
	# Loi gui mail khong duoc lam hong viec luu.
	try:
		_xhd_mail_tiep_nhan(name, email, ten, so_mst)
		# Trang /xhd goi API bang GET (tranh CSRF cho khach vang lai), ma
		# Frappe ROLLBACK cuoi moi request GET. Ban ghi Email Queue sinh ra
		# sau frappe.db.commit() o tren nam trong transaction moi nen bi xoa
		# sach - thu khong bao gio gui. Commit lan nua la giu duoc.
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: mail tiep nhan XHD")
		frappe.db.commit()
	return {"ok": 1}


def _xhd_mail_tiep_nhan(name, email, ten, so_mst):
	"""Thu bao tiep nhan thong tin xuat hoa don, gui tu erp@thevagabondpatisserie.com."""
	si = frappe.db.get_value(
		"Sales Invoice", name, ["posting_date", "grand_total", "custom_pancake_display_id"], as_dict=True
	) or {}
	ngay = str(si.get("posting_date") or "")
	ngay = "/".join(reversed(ngay.split("-"))) if ngay else ""
	ma = si.get("custom_pancake_display_id") or name
	from vagabond import thu_khung as _tk

	_e = _tk.h
	than = (
		_tk.doan("Kính chào Quý khách,")
		+ _tk.doan(
			"%s đã nhận đủ thông tin xuất hoá đơn cho bill <b>%s</b> ngày %s, "
			"tổng tiền <b>%s đ</b>:" % (_tk.TEN_TIEM, _e(ma), _e(ngay), _tk.tien(si.get("grand_total") or 0))
		)
		+ _tk.o_kem(
			"Tên pháp nhân: <b>%s</b><br>Mã số thuế: <b>%s</b>" % (_e(ten), _e(so_mst or "Không có")),
			goc_anh=_tk.goc_anh(),
		)
		+ _tk.doan(
			"Hoá đơn điện tử sẽ được phát hành và gửi về đúng địa chỉ email này "
			"<b>trong ngày</b>. Quá 24 giờ chưa thấy, xin Quý khách kiểm mục thư rác, "
			"hoặc nhắn lại cho The Vagabond qua fanpage."
		)
		+ _tk.o_canh_bao(
			"Thông tin có sai sót, xin Quý khách báo lại <b>trước 22h hôm nay</b> để The Vagabond "
			"kịp sửa trước khi phát hành."
		)
		+ _tk.doan("Trân trọng cảm ơn Quý khách đã ghé The Vagabond.", cach=0)
	)
	noi_dung = _tk.khung("Đã nhận thông tin xuất hoá đơn", than, chan="khach", nhan="Hoá đơn điện tử", banner="hoa_don_dien_tu")
	frappe.sendmail(
		recipients=[email],
		sender="erp@thevagabondpatisserie.com",
		subject="The Vagabond Pâtisserie - Đã nhận thông tin xuất hoá đơn (bill %s)" % ma,
		message=noi_dung,
	)


@frappe.whitelist(allow_guest=True)
def xhd_khach_tra_mst(mst=None):
	"""Trang khach tra MST ra ten + dia chi, dung chung nguon VietQR."""
	from vagabond.api import tra_mst
	return tra_mst(mst)


# ------------------------------------------------- Hoa don thay the (v296)
#
# Vi sao co khoi nay
# ------------------
# Ngay 22/08/2026 to hoa don so 10901 cua don 92409 ra doi voi ten nguoi mua
# la "CÔNG TY CỔ PHẦN", thieu han phan ten rieng. To da ky, da gui co quan
# thue. Ke toan phai lap Bien ban thoa thuan huy bo hoa don va xuat to thay
# the ben M-Invoice. Xong roi thi khong co cho nao trong ERP de ghi lai
# viec do: don hang van hien "Đã xuất HĐĐT số 10901", nhin vao khong biet
# to do da bi thay.
#
# Da co san mot luong ghi nhan hoa don thay the, nhung no bam vao PHIEU HOAN
# TIEN (`hoan_tien.ghi_hddt_thay_the`). Ca nay khong hoan tien dong nao, chi
# sai ten, nen khong lap phieu hoan tien duoc. Khoi nay dua dung luong do ve
# thang DON HANG, dung chung ba truong `custom_hddt_thay_the*` da co.
#
# Ba nguyen tac giu nguyen tu luong cu:
#   - Ke toan go tay so hoa don moi. He thong chua doc nguoc duoc thay doi
#     lam thang tren cong M-Invoice, nen doan bua la sai.
#   - QT-20: khong xoa gi. Go ra thi o trong lai nhung nhat ky tren don van
#     giu ca so cu lan ly do go.
#   - Khong dung vao du lieu qua khu cua to hoa don cu. To 10901 van la to
#     10901, chi ghi them ben canh no la da co to thay the.

QUYEN_HDDT_THAY_THE = {"System Manager", "Accounts Manager", "Accounts User"}

# Tien to ten tep cua bien ban thay the. Moi tep dinh vao don hang deu nam
# chung mot cho, nen phai co dau de biet to nao la bien ban thay the. Duong
# ghi la duong duy nhat trong ma nguon dat ten tep nay, nen dau nay chac.
DAU_BBTT = "BBTT-"


def _quyen_hddt_thay_the():
	return bool(QUYEN_HDDT_THAY_THE & set(frappe.get_roles()))


def _chan_khong_phai_ke_toan():
	_kiem_quyen_ban()
	if not _quyen_hddt_thay_the():
		frappe.throw(
			"Chỉ kế toán hoặc quản trị mới ghi nhận được hoá đơn thay thế. "
			"Vui lòng nhờ bộ phận kế toán ghi giúp."
		)


def _don_da_xuat(si_name):
	"""Doc mot don DA co hoa don dien tu. Chua xuat thi khong co gi de thay."""
	d = frappe.db.get_value(
		"Sales Invoice", si_name,
		["name", "custom_hddt_so", "custom_hddt_ky_hieu", "posting_date",
		 "custom_hddt_thay_the", "custom_hddt_sai_sot"],
		as_dict=True,
	)
	if not d:
		frappe.throw("Không có đơn %s." % si_name)
	if not (d.custom_hddt_so or "").strip():
		frappe.throw(
			"Đơn %s chưa xuất hoá đơn điện tử nên chưa có tờ nào để thay thế. "
			"Sai thông tin thì sửa thẳng trong đơn rồi xuất, không cần biên bản."
			% si_name
		)
	return d


@frappe.whitelist()
def ghi_hoa_don_thay_the(si_name=None, so=None, ky_hieu=None, ly_do=None):
	"""Ghi nhan to hoa don thay the ma ke toan da xuat ben M-Invoice."""
	_chan_khong_phai_ke_toan()
	d = _don_da_xuat(si_name)
	so_moi = str(so or "").strip()
	if not so_moi:
		frappe.throw(
			"Chưa nhập số hoá đơn thay thế. Mở tờ hoá đơn mới bên M-Invoice, "
			"chép số hoá đơn rồi dán vào ô này."
		)
	if len(so_moi) > 30:
		frappe.throw(
			"Số hoá đơn dài bất thường (%d ký tự). Kiểm lại xem có dán nhầm cả "
			"dòng không." % len(so_moi)
		)
	cu = (d.custom_hddt_so or "").strip()
	if so_moi == cu:
		frappe.throw(
			"Số vừa nhập trùng đúng số hoá đơn cũ (%s). Tờ thay thế phải mang "
			"số khác. Kiểm lại bên M-Invoice xem đã chép đúng tờ mới chưa." % cu
		)
	kh = str(ky_hieu or "").strip()
	ly = str(ly_do or "").strip()
	if not ly:
		frappe.throw(
			"Phải ghi lý do phải thay thế. Đây là phần giải trình khi cơ quan "
			"thuế hỏi lại, để trống thì người sau không hiểu vì sao có hai tờ."
		)

	luc = now_datetime()
	frappe.db.set_value("Sales Invoice", d.name, {
		"custom_hddt_sai_sot": 1,
		"custom_hddt_ly_do_thay_the": ly,
		"custom_hddt_thay_the": ("%s %s" % (kh, so_moi)).strip(),
		"custom_hddt_thay_the_luc": luc,
	}, update_modified=False)
	_vet_don(d.name, (
		"Ghi nhận hoá đơn thay thế %s%s cho tờ cũ %s. Lý do: %s"
		% (so_moi, (" (ký hiệu %s)" % kh) if kh else "", cu, ly)
	))
	frappe.db.commit()
	return {
		"ok": 1, "so": so_moi, "ky_hieu": kh, "so_cu": cu,
		"loi_nhan": "Đã ghi nhận tờ thay thế %s cho đơn %s." % (so_moi, d.name),
	}


@frappe.whitelist()
def go_hoa_don_thay_the(si_name=None, ly_do=None):
	"""Go so hoa don thay the ghi nham. Bat buoc ghi ly do, khong xoa nhat ky."""
	_chan_khong_phai_ke_toan()
	d = _don_da_xuat(si_name)
	ly = str(ly_do or "").strip()
	if not ly:
		frappe.throw("Phải ghi lý do gỡ thì người sau mới hiểu vì sao ô này trống lại.")
	cu = (d.custom_hddt_thay_the or "").strip()
	if not cu:
		frappe.throw("Đơn này chưa ghi hoá đơn thay thế nào, không có gì để gỡ.")
	frappe.db.set_value("Sales Invoice", d.name, {
		"custom_hddt_thay_the": "",
	}, update_modified=False)
	_vet_don(d.name, "Gỡ hoá đơn thay thế %s. Lý do: %s" % (cu, ly))
	frappe.db.commit()
	return {"ok": 1, "loi_nhan": "Đã gỡ %s. Nhật ký trên đơn vẫn giữ lại vết." % cu}


def _vet_don(si_name, noi_dung):
	"""Mot dong nhat ky tren don hang. Hong cho nay khong duoc keo do viec chinh."""
	try:
		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": "Sales Invoice", "reference_name": si_name,
			"content": noi_dung,
		}).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: ghi vet hoa don thay the")


def _ds_bbtt(si_name):
	"""Cac to bien ban thay the dang dinh tren mot don."""
	ra = []
	for f in frappe.get_all(
		"File",
		filters={"attached_to_doctype": "Sales Invoice", "attached_to_name": si_name},
		fields=["name", "file_name", "file_url", "creation"],
		order_by="creation asc",
	):
		ten = str(f.file_name or "")
		if not ten.startswith(DAU_BBTT):
			continue
		thap = ten.lower()
		ra.append({
			"tep": f.name,
			"ten": ten[len(DAU_BBTT):] or ten,
			"anh": 1 if thap.endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic")) else 0,
			"luc": str(f.creation or "")[:16],
		})
	return ra


@frappe.whitelist()
def bien_ban_thay_the(si_name=None):
	"""Khoi hoa don thay the cua mot don, cho man Chi tiet don ve lai."""
	_kiem_quyen_ban()
	d = frappe.db.get_value(
		"Sales Invoice", si_name,
		["name", "custom_hddt_so", "custom_hddt_ky_hieu", "posting_date",
		 "custom_hddt_sai_sot", "custom_hddt_ly_do_thay_the",
		 "custom_hddt_thay_the", "custom_hddt_thay_the_luc"],
		as_dict=True,
	)
	if not d:
		frappe.throw("Không có đơn %s." % si_name)
	so_cu = (d.custom_hddt_so or "").strip()
	mau, kh = hoa_don_vat.mau_va_ky_hieu(d.custom_hddt_ky_hieu)
	return {
		"da_xuat": 1 if so_cu else 0,
		"so_cu": so_cu,
		"mau_cu": mau,
		"ky_hieu_cu": kh,
		"ngay_cu": str(d.posting_date or ""),
		"sai_sot": cint(d.custom_hddt_sai_sot or 0),
		"ly_do": (d.custom_hddt_ly_do_thay_the or "").strip(),
		"thay_the": (d.custom_hddt_thay_the or "").strip(),
		"thay_the_luc": str(d.custom_hddt_thay_the_luc or "")[:16],
		"sua_duoc": 1 if _quyen_hddt_thay_the() else 0,
		"tep": _ds_bbtt(si_name),
		# Cau bat buoc phai nam tren to thay the theo Nghi dinh 123/2020.
		# Hien san tren man de ke toan chep sang M-Invoice, khoi go tay.
		"dien_giai": hoa_don_vat.dien_giai_thay_the(so_cu, kh, d.posting_date, mau),
	}


@frappe.whitelist()
def dinh_bien_ban_thay_the(si_name=None, ten=None, noi_dung=None):
	"""Dinh to bien ban thay the vao don hang. Khong nen, khong doi dinh dang."""
	_chan_khong_phai_ke_toan()
	d = _don_da_xuat(si_name)
	ten = str(ten or "").strip() or "bien-ban-thay-the.pdf"
	noi = str(noi_dung or "").strip()
	if not noi:
		frappe.throw("Chưa chọn tệp biên bản. Vui lòng bấm Chọn tệp rồi thử lại.")
	if "," in noi and noi[:5].lower() == "data:":
		noi = noi.split(",", 1)[1]
	try:
		so_byte = len(base64.b64decode(noi))
	except Exception:
		frappe.throw(
			"Tệp gửi lên bị hỏng giữa đường nên máy không đọc được. Vui lòng "
			"chọn lại tệp và thử lần nữa."
		)
	if so_byte <= 0:
		frappe.throw("Tệp biên bản rỗng. Vui lòng kiểm lại tệp trên máy.")
	if so_byte > 12 * 1024 * 1024:
		frappe.throw(
			"Tệp biên bản nặng %s MB, quá 12 MB nên máy không nhận. Vui lòng "
			"xuất lại bản PDF hoặc chụp nhỏ hơn."
			% ("{:.1f}".format(so_byte / 1024.0 / 1024.0))
		)
	f = frappe.get_doc({
		"doctype": "File",
		"file_name": DAU_BBTT + ten,
		"attached_to_doctype": "Sales Invoice",
		"attached_to_name": d.name,
		"content": noi,
		"decode": True,
		"is_private": 1,
	})
	f.flags.ignore_permissions = True
	f.insert()
	frappe.db.set_value("Sales Invoice", d.name, {"custom_hddt_sai_sot": 1},
		update_modified=False)
	_vet_don(d.name, "Đính biên bản thay thế: %s" % ten)
	frappe.db.commit()
	return {"ok": 1, "tep": f.name, "ghi_chu": "Đã đính biên bản %s." % ten}


@frappe.whitelist()
def go_bien_ban_thay_the(si_name=None, tep=None):
	"""Go mot to bien ban dinh nham. CHI BO LIEN KET, khong xoa tep.

	Chan theo trang thai: don DA GHI SO va DA co so hoa don thay the nghia
	la ho so thay the da khep lai, to bien ban trong do la can cu giai trinh
	voi co quan thue. Go ra la lam thung ho so (QT-20).
	"""
	_chan_khong_phai_ke_toan()
	d = frappe.db.get_value(
		"Sales Invoice", si_name,
		["name", "docstatus", "custom_hddt_thay_the"], as_dict=True,
	)
	if not d:
		frappe.throw("Không có đơn %s." % si_name)
	if (d.custom_hddt_thay_the or "").strip():
		frappe.throw(
			"Đơn %s đã ghi nhận tờ thay thế %s nên hồ sơ đã khép lại, không gỡ "
			"biên bản ra được nữa. Đính nhầm thì đính thêm tờ đúng vào, và báo "
			"bộ phận kỹ thuật." % (d.name, (d.custom_hddt_thay_the or "").strip())
		)
	f = frappe.db.get_value(
		"File",
		{"name": tep, "attached_to_doctype": "Sales Invoice", "attached_to_name": d.name},
		["name", "file_name"], as_dict=True,
	)
	if not f or not str(f.file_name or "").startswith(DAU_BBTT):
		frappe.throw(
			"Tệp này không phải biên bản thay thế của đơn %s. Vui lòng tải lại "
			"trang rồi bấm lại." % d.name
		)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	_vet_don(d.name, "Gỡ biên bản thay thế: %s" % str(f.file_name)[len(DAU_BBTT):])
	frappe.db.commit()
	return {"ok": 1, "loi_nhan": "Đã gỡ biên bản khỏi đơn %s." % d.name}


@frappe.whitelist()
def tai_bien_ban_thay_the(si_name=None, tep=None, co="lon"):
	"""Ruot mot to bien ban, tra base64 de man hinh ve hinh thu nho va tai ve.

	Chong doc chui: tep phai dang dinh vao DUNG don nay va phai mang dau
	BBTT-. Dua ma File cua don khac la bi tu choi, du ma do co that.
	"""
	_kiem_quyen_ban()
	f = frappe.db.get_value(
		"File",
		{"name": tep, "attached_to_doctype": "Sales Invoice", "attached_to_name": si_name},
		["name", "file_name", "file_url"], as_dict=True,
	)
	if not f or not str(f.file_name or "").startswith(DAU_BBTT):
		frappe.throw(
			"Tệp này không phải biên bản thay thế của đơn %s. Vui lòng tải lại "
			"trang rồi bấm lại." % si_name
		)
	doc_tep = frappe.get_doc("File", f.name)
	try:
		ruot = doc_tep.get_content()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ban_hang: doc bien ban thay the")
		frappe.throw(
			"Tệp %s có trong sổ nhưng máy đọc không ra nội dung. Có thể tệp đã "
			"bị gỡ trên Desk; vui lòng đính lại." % (f.file_name or tep)
		)
	if isinstance(ruot, str):
		ruot = ruot.encode("utf-8")
	thap = str(f.file_name or f.file_url or "").lower()
	mime = "application/octet-stream"
	if thap.endswith((".jpg", ".jpeg")):
		mime = "image/jpeg"
	elif thap.endswith((".png", ".webp", ".gif")):
		mime = "image/" + thap.rsplit(".", 1)[-1]
	elif thap.endswith(".pdf"):
		mime = "application/pdf"

	if (co or "") == "nho" and mime.startswith("image/"):
		try:
			from io import BytesIO

			from PIL import Image

			im = Image.open(BytesIO(ruot))
			im.thumbnail((360, 360))
			if im.mode not in ("RGB", "L"):
				im = im.convert("RGB")
			ra = BytesIO()
			im.save(ra, format="JPEG", quality=80)
			ruot = ra.getvalue()
			mime = "image/jpeg"
		except Exception:
			pass
	return {
		"ok": 1,
		"ten": str(f.file_name or "bien-ban-thay-the")[len(DAU_BBTT):] or "bien-ban-thay-the",
		"mime": mime,
		"b64": base64.b64encode(ruot).decode("ascii"),
	}


# ---------------------------------------------------------- tim mot don
#
# Anh Viet 18/08/2026: *"em viet script de co them o Tim kiem... cho tat ca
# cac man tinh tien o moi diem ban luon. Nhap bat cu thong tin gi thi cung
# se co the tim ra duoc don ay nhanh, hien tai anh dang phai do bang tay neu
# muon kiem lai 1 don nao do"*.
#
# Man Doanh thu Sales va man Bill quay deu xem theo NGAY. Muon tim lai mot
# don cu ma khong nho ngay thi phai lat tung ngay mot, do dung la do tay.
# Nen phep tim nay co y KHONG gioi han ngay.
#
# Tim tren nhung o nguoi ta thuc su nho: ma don Pancake, ma don ERP, so
# dien thoai, ten khach, dia chi, ma tham chieu chuyen khoan, so hoa don
# dien tu. O remarks la cho chua nhieu nhat vi khuon cua no la
# "<nguon> #<ma don> - <ten khach> - <so dien thoai>", nen mot cau LIKE tren
# do bat duoc ca ten lan so dien thoai.


def chuan_tim(s):
	"""Chuan hoa tu khoa tim. THUAN.

	Bo khoang trang thua va cac dau cau hay dinh vao khi chep dan: dau
	ngoac, dau cham cuoi cau, dau thang o dau ma don Pancake.
	"""
	t = str(s or "").strip()
	t = re.sub(r"^[#\s]+", "", t)
	t = re.sub(r"[\s]+", " ", t)
	return t.strip(" .,;:()[]")


def la_so_dien_thoai(s):
	"""Tu khoa nay trong nhu mot so dien thoai khong. THUAN.

	Dung de biet co nen do them ban BO SO 0 O DAU hay khong: nguoi ta luu
	"0933751352" nhung go tim "933751352" la chuyen thuong.
	"""
	t = re.sub(r"[^0-9]", "", str(s or ""))
	return len(t) >= 8 and len(t) <= 11


@frappe.whitelist()
def tim_don(tu_khoa="", so_dong=40):
	"""Tim hoa don ban hang theo bat ky manh thong tin nao. KHONG theo ngay.

	Tra ve danh sach gon de man hinh bay ra, moi dong du de nhan ra don va
	bam vao mo chi tiet.
	"""
	_kiem_quyen_doc_luu_don()
	tu = chuan_tim(tu_khoa)
	if len(tu) < 3:
		return {"ds": [], "vi_sao": "Vui lòng gõ ít nhất 3 ký tự rồi tìm."}

	# v583: cum go chinh di qua tim_kiem ben duoi. O day chi con cac ban so
	# dien thoai: do them ban bo so 0 o dau va ban chi con chu so, vi nguoi
	# ta hay go thieu so 0 hoac go kem dau cach.
	mau = []
	if la_so_dien_thoai(tu):
		chi_so = re.sub(r"[^0-9]", "", tu)
		mau.append("%%%s%%" % chi_so)
		if chi_so.startswith("0"):
			mau.append("%%%s%%" % chi_so[1:])
		else:
			mau.append("%%0%s%%" % chi_so)
	mau = list(dict.fromkeys(mau))

	o_tim = (
		"name", "custom_pancake_display_id", "custom_pancake_id",
		"vgb_ma_tham_chieu", "custom_hddt_so", "customer_name", "remarks",
		"vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi",
	)
	# v583: cum go chinh tim theo tung tu, bo dau, bo dau cau (tim_kiem.py);
	# cac ban so dien thoai do them giu kieu cu (khop nguyen chuoi so).
	from vagabond import tim_kiem

	d_tim, gia_tri = tim_kiem.sql(tu, ["`tabSales Invoice`.`%s`" % o for o in o_tim])
	dieu = [d_tim] if d_tim else []
	for i, m in enumerate(mau):
		gia_tri["sdt%d" % i] = m
		for o in o_tim:
			dieu.append("`tabSales Invoice`.`%s` like %%(sdt%d)s" % (o, i))
	if not dieu:
		return {"ds": [], "tu_khoa": tu, "vi_sao": "Vui lòng gõ chữ hoặc số để tìm."}

	ds = frappe.db.sql(
		"""select name, posting_date, docstatus, grand_total, customer_name,
		       remarks, custom_pancake_display_id, custom_nguon,
		       vgb_pt_thanh_toan, custom_hddt_so, vgb_huy, vgb_quay
		from `tabSales Invoice`
		where (%s)
		order by posting_date desc, creation desc
		limit %d""" % (" or ".join(dieu), max(1, min(200, cint(so_dong) or 40))),
		gia_tri,
		as_dict=True,
	)
	gan_khach_vao_dong(ds)
	for d in ds:
		d["ngay"] = str(d.get("posting_date") or "")
	return {"ds": ds, "tu_khoa": tu, "vi_sao": "" if ds else (
		'Không thấy đơn nào khớp "%s". Thử gõ mã đơn, số điện thoại khách, hoặc một phần tên khách.' % tu
	)}
