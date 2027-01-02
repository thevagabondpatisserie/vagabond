"""Tầng đối soát SePay dùng chung cho MỌI màn.

Anh Việt chốt 24/08/2026: *"Tất cả các phần đối chiếu SePay này phải làm ở
cấp độ backend cho mọi màn cần đối soát SePay, gồm đối soát tự động và nút
đối soát thủ công ở kế bên."*


VÌ SAO PHẢI CÓ TỆP NÀY
======================

Trước v294, mười đường đối soát rải khắp bảy mô đun, và BẢY phép "một dòng
sao kê có khớp phiếu này không" được viết lại độc lập, mỗi phép sai một kiểu:

    hoan_tien.tim_ma_hoa_don      không gọt, chặn chữ số CẢ HAI đầu
    hoan_tien.khop_giao_dich      có gọt,    chặn chữ số CHỈ PHÍA SAU
    de_nghi_chi.khop_noi_dung     có gọt,    KHÔNG chặn đầu nào
    cong_no._sepay_theo_ma_cn     có gọt,    dựa vào độ dài regex
    ho_so_tt._sepay_theo_ma_app   có gọt,    dựa vào độ dài regex
    ban_hang._sepay_theo_don      không gọt, chặn cả hai đầu
    ban_hang._sepay_theo_ma_bill  không gọt, KHÔNG chặn gì

Bốn hàm gọt chuỗi làm y hệt một việc, mang bốn cái tên khác nhau: `_got`,
`_chuan_ma`, `_tran`, và một lambda `sach` viết chen giữa hàm.

Chính `hoan_tien.chon_ma_khop` ra đời ngày 16/08/2026 vì hai đường trong CÙNG
một mô đun đã lệch nhau, và chú thích của nó viết "Mot phep, mot cho". Bài học
đó chưa được mang sang sáu mô đun còn lại. Tệp này mang nó sang.


BA DÒNG SAO KÊ THẬT ĐÃ QUYẾT ĐỊNH THIẾT KẾ
==========================================

Ngày 24/08/2026, ba phiếu hoàn tiền của đơn Pancake đã huỷ:

    "MBCT THE VAGABOND HOAN TIEN DH 92156 D2HLVNHF/428417"
    "THE VAGABOND HOAN TIEN DH 92252"
    "MBCT VAGABOND HOAN TIEN DON HANG 92245 D237BVMB/870581"

App bảo kế toán gõ "THE VAGABOND HOAN TIEN 92245". Chị Dung gõ "VAGABOND HOAN
TIEN DON HANG 92245": bỏ chữ THE, thêm hai chữ DON HANG. Ngân hàng chèn thêm
"MBCT" ở đầu và mã tham chiếu ở cuối.

Kết luận rút ra, và nó là gốc của cả tệp này:

  1. Kế toán KHÔNG gõ y nguyên chuỗi app đưa, và sẽ không bao giờ gõ y nguyên.
     Dò theo CẢ CÂU là dò theo một thứ không ổn định.
  2. Thứ DUY NHẤT ổn định trong cả ba dòng là con số mã đơn.
  3. Nên phải dò theo MÃ TRẦN. Mà dò mã trần chỉ an toàn khi chặn chữ số CẢ
     HAI ĐẦU, nếu không "92252" sẽ dính vào một dòng chứa "192252".

Phiếu 92245 chính vì phép cũ dò cả câu nên máy trượt, và chị Dung phải bấm
nút Khớp SePay thủ công lúc 14:31 cùng ngày.


SỐ TIỀN KHÔNG BAO GIỜ ĐỦ ĐỂ MÁY TỰ QUYẾT
========================================

Trước v294 có ba ngưỡng so tiền khác nhau, và `sepay.tim_gd_vao` còn dò THUẦN
theo số tiền với dung sai 2 phần trăm - đơn 700.000 đ chấp nhận lệch 14.000 đ.

Ở đây số tiền chỉ làm hai việc: XÁC NHẬN sau khi mã đã khớp, và XẾP THỨ TỰ ứng
viên cho người nhìn. Không có mã thì máy trả về "không", không đoán.
"""

import importlib
import re

import frappe
from frappe.utils import cint, flt


def nhan_gon_ngan_hang(ten, so):
	"""Nhãn thao tác ngắn, luôn giữ riêng bốn số cuối để phân biệt tài khoản."""
	ten = str(ten or "Ngân hàng chưa khai").strip()
	gon = ten.split(" - ", 1)[0].strip()
	if len(gon) > 14:
		gon = gon[:13] + "…"
	duoi = re.sub(r"[^0-9]", "", str(so or ""))[-4:]
	return gon + (" · " + duoi if duoi else " · chưa có số")


BT = "Bank Transaction"

# Ba ket qua cua mot phep xet. Chuoi chu khong phai so, de doc log ra la hieu.
KHOP = "khop"
XEM_LAI = "xem_lai"
KHONG = "khong"

# Lech bao nhieu dong thi van coi la dung so tien. Mot dong, khong phai phan
# tram: ngan hang khong lam tron tien Viet.
DUNG_SAI = 1.0


# --------------------------------------------------------- lớp 1 và 2: THUẦN
#
# Nằm ở `vagabond/khop_sao_ke.py`, không chạm Frappe. Nhập lại vào đây để mọi
# chỗ gọi cũ chỉ cần biết một cái tên.

from vagabond.khop_sao_ke import (  # noqa: E402,F401
	DUNG_SAI,
	KHONG,
	KHOP,
	XEM_LAI,
	co_ma,
	got,
	khop_tu_khoa,
	tien_vn,
	tim_ma,
	xep_ung_vien,
	xet,
)


# ----------------------------------------------------------- lớp 3: sổ đăng ký
#
# Mỗi mô đun nghiệp vụ khai một BẢN MÔ TẢ rồi cả hệ dùng chung ba cửa ngõ ở
# dưới. Thêm màn mới sau này là thêm một bản mô tả, không viết lại phép khớp
# lần thứ tám.

# Chieu tien.
RA = "ra"
VAO = "vao"

_SO = {}

# Co chan de quy: mot mo dun nghiep vu nhap nguoc tep nay ngay luc no dang
# duoc nap, roi goi nap_so, roi nap_so nhap lai chinh no. Co nay chan vong do.
# KHONG duoc thay bang phep do "_SO co rong khong": xem ghi chu o nap_so.
_DANG_NAP = False

# Cac mo dun nghiep vu tu khai luong cua minh ngay luc duoc nap.
# v630: "thiet_ke_rieng" giữ dòng sao kê trên phiếu thu cọc bánh thiết kế riêng.
MO_DUN_KHAI = ("cong_no", "de_nghi_chi", "hoan_tien", "thiet_ke_rieng")


class LoiSauKhop(Exception):
	"""Lỗi của bước SAU khi khớp mà luồng nghiệp vụ đã tự nói rõ việc tiếp theo.

	Tầng chung mặc định bảo người dùng "bấm lại nút Khớp SePay". Với luồng đã
	commit dấu khớp rồi (hoàn tiền), bấm lại là không làm được, màn còn giấu
	luôn nút đó. Luồng nào ném lỗi này thì câu của nó được bày NGUYÊN, không
	nối thêm hướng dẫn thứ hai trái ngược (v523, Codex #363 vòng 7)."""


def cau_loi_sau_khop(e, vet=""):
	"""Câu bày cho người bấm khi bước sau khớp hỏng. THUẦN."""
	if isinstance(e, LoiSauKhop):
		return "Tiền đã khớp nhưng chưa xong bước sau: %s" % str(e).strip()
	dong = (str(vet or "").strip().splitlines() or [str(e)])[-1]
	return ("Tiền đã khớp nhưng hệ thống chưa chạy xong bước sau: %s. Vui "
		"lòng bấm lại nút Khớp SePay, nếu vẫn hỏng thì báo bộ phận kỹ thuật."
		% dong[:200])


def khai(loai, doctype, chieu, ma_do, so_tien, dang_cho, khi_khop=None,
		ten_man="", truong_gd="ma_gd", loc_chiem=None,
		truong_nguoi="", truong_luc="", loi_giao_dich=None, loi_phieu=None,
		quyen_doc=None, quyen_ghi=None, quyen_phieu=None):
	"""Khai một luồng đối soát vào sổ chung.

	  loai       khoa ngan, man hinh goi cua ngo bang khoa nay
	  doctype    doctype cua phieu
	  chieu      RA hoac VAO
	  ma_do      ham nhan doc phieu, tra ve MA de do tren sao ke, rong la bo qua
	  so_tien    ham nhan doc phieu, tra ve so tien phai khop
	  dang_cho   dict loc frappe: phieu nao con dang cho doi soat
	  khi_khop   ham nhan (doc, ma_gd) chay khi khop duoc. Bo trong thi tang
	             nay chi danh dau `truong_gd` chu khong lam gi them.
	  truong_gd  truong luu ma giao dich ngan hang tren phieu
	  quyen_doc  ham kiem quyen xem ung vien (khong ghi gi), bo trong la cong chung
	  quyen_ghi  ham kiem quyen khop tay, tu dong khop; bo trong la cong chung
	  quyen_phieu ham nhan MA phieu, nem loi khi nguoi goi khong duoc xem dung phieu do

	Codex #400 v5: cua ngo chung nhan `loai` tu nguoi goi, nen quyen PHAI di
	theo luong da khai. Kiem bang cong chung thi vai "Bo phan dat hang" goi
	thang khop_tay("hoan_tien") hay ("cong_no") duoc, vuot qua cua rieng cua
	luong do.
	"""
	_SO[loai] = {
		"doctype": doctype, "chieu": chieu, "ma_do": ma_do, "so_tien": so_tien,
		"dang_cho": dang_cho, "khi_khop": khi_khop, "ten_man": ten_man or loai,
		"truong_gd": truong_gd, "loc_chiem": loc_chiem or {},
		"truong_nguoi": truong_nguoi, "truong_luc": truong_luc,
		"loi_giao_dich": loi_giao_dich, "loi_phieu": loi_phieu,
		"quyen_doc": quyen_doc, "quyen_ghi": quyen_ghi, "quyen_phieu": quyen_phieu,
	}


def _cong_chung():
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()


def kiem_quyen_luong(loai, ghi, ma_phieu=None):
	"""Kiem quyen THEO LUONG da khai, roi theo DUNG PHIEU. Goi truoc moi lan doc phieu.

	v1418: phieu luong, thuong cung nam trong luong ttnb nen cong vao luong la chua du.

	Luong khong khai quyen rieng (ttnb) giu nguyen cong chung nhu truoc.
	"""
	nap_so()
	b = _ban(loai)
	ham = b.get("quyen_ghi" if ghi else "quyen_doc") or _cong_chung
	ham()
	if ma_phieu and b.get("quyen_phieu"):
		b["quyen_phieu"](ma_phieu)
	return b


def _loi_giao_dich(b, g):
	"""Trả lý do một luồng không được dùng dòng sao kê này."""
	ham = b.get("loi_giao_dich")
	return str(ham(g) or "") if ham else ""


def _ban(loai):
	b = _SO.get(str(loai or "").strip())
	if not b:
		frappe.throw("Chưa khai luồng đối soát '%s' trong sổ chung." % loai)
	return b


def nap_so():
	"""Nạp mọi bản mô tả. Gọi lười, vì mỗi mô đun lại nhập ngược tệp này.

	KHÔNG được thoát sớm vì `_SO` đã có phần tử. Bản v295 làm đúng như vậy và
	nó im lặng bỏ sót luồng: một mô đun nghiệp vụ bất kỳ được Frappe nạp trước
	(qua hooks) là tự khai luồng của nó, `_SO` thành khác rỗng, rồi mọi lần
	gọi `nap_so` sau đó đều thoát ngay ở dòng đầu và HAI luồng còn lại không
	bao giờ được nhập.

	Hậu quả đúng vào chỗ đau nhất: `chu_cua_giao_dich` duyệt `_SO` để hỏi một
	dòng sao kê đã có chủ chưa. Sổ thiếu luồng nghĩa là phép hỏi mù một phần,
	và một lần khách chuyển tiền có thể được gạch cho hai chứng từ ở hai luồng
	khác nhau mà không ai chặn. Đọc được trên site thật ngày 25/08/2026: sổ chỉ
	có `hoan_tien`, thiếu cả `de_nghi_chi` lẫn `cong_no`.

	Nay lần nào cũng nhập đủ ba. Nhập lại một mô đun đã nạp là việc rẻ, Python
	giữ sẵn trong bộ nhớ. Chỉ chặn ĐÚNG cái cần chặn là vòng đệ quy, bằng cờ
	riêng chứ không bằng phép đo `_SO`.
	"""
	global _DANG_NAP
	if _DANG_NAP:
		return
	_DANG_NAP = True
	try:
		for ten in MO_DUN_KHAI:
			try:
				importlib.import_module("vagabond." + ten)
			except Exception:
				# Nhap RIENG tung mo dun. Gom ca ba vao mot khoi thi mot mo
				# dun hong keo sap ca so va cac luong con lai bien mat lang
				# le, dung cai kieu hong ma cong kiem tang khung khong thay
				# vi no chay tren mot moi truong day du hon may CI.
				frappe.log_error(frappe.get_traceback(),
					"doi_soat_sepay: khong nap duoc luong %s" % ten)
	finally:
		_DANG_NAP = False

	if not _SO:
		frappe.throw("Sổ đối soát SePay rỗng: chưa mô đun nào khai luồng của mình.")


def da_chiem(loai, tru_phieu=None):
	"""Mã giao dịch nào đã được một phiếu KHÁC của cùng luồng chiếm.

	Một dòng sao kê là MỘT lần tiền rời hoặc vào tài khoản. Cho hai phiếu
	cùng trỏ vào nó là khai hai lần cho một lần chuyển.

	Cho phép một phiếu giữ lại chính giao dịch của nó (tham số `tru_phieu`),
	để kế toán bấm lại nút Đối soát thì không bị chính mình chặn.
	"""
	b = _ban(loai)
	loc = {b["truong_gd"]: ["!=", ""]}
	# Phieu da huy hay bi tra lai thi NHA giao dich ra, vi tien do hoac chua
	# ra, hoac da duoc thu lai bang mot phieu khac. Moi luong khai bo loc
	# rieng cua no vi moi doctype goi trang thai do mot ten khac.
	loc.update(b.get("loc_chiem") or {})
	if tru_phieu:
		loc["name"] = ["!=", tru_phieu]
	ra = {}
	for r in frappe.get_all(b["doctype"], filters=loc,
			fields=["name", b["truong_gd"]], limit_page_length=0):
		ma = str(r.get(b["truong_gd"]) or "").strip()
		if ma:
			ra.setdefault(ma, r["name"])
	return ra


# Hoa don ban giu NHIEU dong sao ke tren mot o van ban, khong phai mot ma
# duy nhat nhu cac luong khac, nen no khong vao duoc so dang ky o tren. Khai
# rieng o day de phep hoi "dong nay da co chu chua" van phu duoc no.
HD_BAN = {"doctype": "Sales Invoice", "truong": "vgb_gd_sepay", "ten_man": "hoá đơn bán"}


def _doc_bang_chu(dt, loc, fields, khoa=True):
	"""Đọc một bảng chủ HIỆN TẠI có khoá (for update), không đọc ảnh chụp. Chỉ bộ khớp gọi."""
	if khoa:
		return frappe.db.get_values(dt, loc, fields, as_dict=True, for_update=True, order_by="name") or []
	return frappe.get_all(dt, filters=loc, fields=fields, limit_page_length=0)


def _chu_trong_khoa(muon, ra):
	"""Nguồn chủ chỉ bộ khớp ung_truoc_don đọc, sau khi đã khoá các dòng sao kê.

	Phần đã đối chiếu (Bank Transaction Payments, chỉ mục theo dòng sao kê) và
	hồ sơ thanh toán APP (ô `ma_giao_dich` có chỉ mục, cùng điều kiện với
	`doi_chieu_app._chu_khac`). Cửa cũ không gọi phần này để không đổi hành vi
	của chúng (Codex #531 vòng 10)."""
	from vagabond import bo_sao_ke_db as bs

	ds = sorted(muon)
	for ma in ds:
		for r in bs._loi(ma):
			ra.setdefault(ma, "chứng từ đã đối chiếu %s %s" % (r.get("doctype") or "", r.get("name") or ""))
	for r in frappe.db.sql("""select name, ma_giao_dich from `tabVagabond Ho So TT`
		where ma_giao_dich in %(ds)s and trang_thai != 'Tu choi' order by name for update""",
			{"ds": tuple(ds)}, as_dict=True):
		ra.setdefault(r["ma_giao_dich"], "hồ sơ thanh toán " + r["name"])
	for r in frappe.db.sql("""select d.parent, d.ma_giao_dich from `tabVagabond Ho So TT Dong` d
		join `tabVagabond Ho So TT` p on p.name = d.parent
		where d.ma_giao_dich in %(ds)s and p.trang_thai != 'Tu choi' order by d.parent for update""",
			{"ds": tuple(ds)}, as_dict=True):
		ra.setdefault(r["ma_giao_dich"], "hồ sơ thanh toán " + r["parent"])


def chu_cua_giao_dich(ds_gd, bo_qua_loai=None, bo_qua_phieu=None, bo_qua_hoa_don=None, cho_bo=False, khoa=False):
	"""Mỗi mã giao dịch trong `ds_gd` hiện đang thuộc về chứng từ nào.

	Trả về {mã giao dịch: "tên màn PHIEU-XXX"}. Không có chủ thì không có
	khoá.

	`khoa=True` CHỈ khi người gọi đã khoá các dòng sao kê `ds_gd` (bộ khớp
	ung_truoc_don, Codex #531 vòng 10). Khi đó mọi nguồn chủ ghi theo giao thức
	"khoá dòng sao kê rồi mới ghi" được đọc HIỆN TẠI (for update): bộ sao kê
	trên chính dòng sao kê, các luồng trong sổ, phiếu nộp tiền mặt, phần đã đối
	chiếu, hồ sơ thanh toán APP. Lỗi đọc thì ném, không nuốt: nuốt là bỏ sót
	chủ và lập phiếu đôi. Hoá đơn bán vẫn đọc ảnh chụp: cửa ghi của nó không
	khoá dòng sao kê nên đọc có khoá không đóng được cuộc đua, mà lại khoá cả
	bảng hoá đơn (ô văn bản không có chỉ mục) và chặn quầy.

	Vì sao phải hỏi TOÀN HỆ chứ không chỉ trong luồng của mình
	----------------------------------------------------------
	`da_chiem` chỉ soi trong CÙNG một luồng: phiếu hoàn tiền không nhìn thấy
	phiếu thanh toán nội bộ, và không luồng nào nhìn thấy bill quầy. Một dòng
	sao kê là một lần tiền chuyển thật, nên nó chỉ được gạch một lần cho toàn
	hệ, không phải một lần cho mỗi màn hình.
	"""
	muon = {str(m or "").strip() for m in (ds_gd or []) if str(m or "").strip()}
	if not muon:
		return {}
	ra = {}
	# Các cửa một dòng cũ phải thấy cả BT thứ hai/thứ ba trong bộ đang
	# giữ. Không suy quyền dùng từ mã đầu tiên còn lưu để tương thích.
	from vagabond import bo_sao_ke_db as bs
	for ma in ([] if cho_bo else sorted(muon)):
		# Cửa cũ gọi đúng như trước; chỉ bộ khớp (khoa) đọc có khoá.
		for bo in (bs._cac_bo(ma, khoa=True) if khoa else bs._cac_bo(ma)):
			dt, ten = bo["chu"].split("/", 1)
			if ten != bo_qua_phieu:
				ra.setdefault(ma, "bộ sao kê " + ten)
	try:
		nap_so()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_soat_sepay: nap so de hoi chu")
		if cho_bo or khoa:raise
	for loai, b in _SO.items():
		if bo_qua_loai and loai == bo_qua_loai:
			continue
		# Phieu cong no ghi CONG DON nhieu ma vao mot o (cong_no: gom_gd), nen
		# loc "in" nguyen o bo sot dong nam giua danh sach. Codex #497 v2
		# (4367048767): truoc v610 chi cua bo sao ke (cho_bo) moi tach, cac cua
		# khac (nut Do tien, ghi so bill quay) mu voi phieu cong no cu nhieu ma.
		# Nay moi cua deu doc o roi tach, mot nguon duy nhat.
		loc = {b["truong_gd"]: (["is", "set"] if loai == "cong_no" else ["in", sorted(muon)])}
		loc.update(b.get("loc_chiem") or {})
		if bo_qua_phieu:
			loc["name"] = ["!=", bo_qua_phieu]
		try:
			cot = ["name", b["truong_gd"]] + ([bs.O_BO] if cho_bo and b["doctype"] in bs.PHIEU else [])
			ds = _doc_bang_chu(b["doctype"], loc, cot, True) if khoa else frappe.get_all(
				b["doctype"], filters=loc, fields=cot, limit_page_length=0)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "doi_soat_sepay: hoi chu luong %s" % loai)
			if cho_bo or khoa:raise
			continue
		for r in ds:
			if cho_bo and r.get(bs.O_BO):continue
			if loai == "cong_no":
				from vagabond.chiem_sao_ke import tach_gd
				for ma in tach_gd(r.get(b['truong_gd'])):
					if ma in muon:ra.setdefault(ma,b['ten_man']+' '+r['name'])
				continue
			ma = str(r.get(b["truong_gd"]) or "").strip()
			if ma and ma not in ra:
				ra[ma] = "%s %s" % (b["ten_man"], r["name"])
	# Hoa don ban: o van ban nhieu dong nen phai doc roi tach, khong loc
	# thang bang "in" duoc.
	try:
		from vagabond import chiem_sao_ke

		loc_hd = [[HD_BAN["truong"], "!=", ""], ["docstatus", "<", 2]]
		if bo_qua_hoa_don:
			loc_hd.append(["name", "!=", bo_qua_hoa_don])
		for r in frappe.get_all(HD_BAN["doctype"], filters=loc_hd,
				fields=["name", "docstatus", "vgb_huy", HD_BAN["truong"]], limit_page_length=0):
			# Nháp đã huỷ mềm không giữ tiền; tờ đã ghi sổ vẫn phải đối soát.
			if cint(r.get("docstatus")) == 0 and cint(r.get("vgb_huy")):
				continue
			for ma in chiem_sao_ke.tach_gd(r.get(HD_BAN["truong"])):
				if ma in muon and ma not in ra:
					ra[ma] = "%s %s" % (HD_BAN["ten_man"], r["name"])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_soat_sepay: hoi chu hoa don ban")
		if cho_bo or khoa:raise
	# v628 Quỹ tiền mặt: tiền mặt công ty mang đi nộp vào ngân hàng. Dòng sao kê tiền
	# về đã ghép thì thuộc phiếu nộp, không để bill hay tin "tiền chưa gắn" nhận nhầm.
	try:
		loc_q = [["gd_sepay", "in", sorted(muon)], ["trang_thai", "!=", "Đã huỷ"]]
		for r in (_doc_bang_chu("Vagabond Phieu Quy", loc_q, ["name", "gd_sepay"], True) if khoa else
				frappe.get_all("Vagabond Phieu Quy", filters=loc_q, fields=["name", "gd_sepay"], limit_page_length=0)):
			ma = str(r.get("gd_sepay") or "").strip()
			if ma in muon and ma not in ra:
				ra[ma] = "phiếu nộp tiền mặt vào ngân hàng %s" % r["name"]
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_soat_sepay: hoi chu phieu quy")
		if cho_bo or khoa:raise
	# v1128: khoản không mang mã đã nối vào đơn ERP (noi_tien_don) là của đơn đó.
	try:
		from vagabond import noi_tien_don

		for ma, chu in noi_tien_don.chu_cua(muon, bo_qua_hoa_don, khoa).items():
			ra.setdefault(ma, chu)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_soat_sepay: hoi chu don ERP")
		if cho_bo or khoa:raise
	if khoa:
		_chu_trong_khoa(muon, ra)
	return ra


def nhan_tai_khoan(cong_ty=None, chi_doc=False):
	"""Một lượt đọc nhãn; chip chỉ lấy tài khoản có trong bản đồ SePay."""
	from vagabond.sepay import _ban_do
	mapped = set((_ban_do() or {}).values())
	nhan, chip = {}, []
	for r in frappe.get_all("Bank Account", **({"filters": {"company": cong_ty}} if cong_ty is not None else {}),
		fields=(["name", "bank", "disabled"] if chi_doc else ["name", "bank", "bank_account_no", "disabled"]), limit_page_length=0):
		duoi = re.sub(r"[^0-9]", "", r.get("bank_account_no") or "")[-4:]
		chu = (r.get("bank") or "Ngân hàng chưa khai") + (" · " + duoi if duoi else " · chưa có số tài khoản")
		# Giữ nhãn cho sao kê lịch sử; chỉ mapping quyết định tài khoản được chọn.
		nhan[r["name"]] = (r.get("bank") or "Ngân hàng") if chi_doc else chu
		if r["name"] in mapped and not r.get("disabled"):
			chip.append({"ma": r["name"], "nhan": (r.get("bank") or "Ngân hàng") if chi_doc else nhan_gon_ngan_hang(r.get("bank"), r.get("bank_account_no")), "ten_day_du": r.get("bank") or "Ngân hàng chưa khai"})
	return nhan, chip, []



def tai_khoan_duoc_khop():
	"""Tập tài khoản được phép gắn tiền. Đọc lại cấu hình mỗi lần gọi."""
	_, chip, _ = nhan_tai_khoan()
	return {t["ma"] for t in chip}


def ly_do_tai_khoan_sepay(tai_khoan, cho_phep=None):
	"""MỘT nguồn duy nhất cho MỌI đường ghi, không riêng hai cửa đầu.

	Mọi chỗ sắp gắn một dòng sao kê vào phiếu đều phải hỏi hàm này trước khi
	`set_value`: `khop_tay`, `tu_dong`, và cả ba đường ghi tự động cũ là
	`de_nghi_chi.doi_soat`, `de_nghi_chi.khi_co_giao_dich`,
	`hoan_tien.doi_soat`, `hoan_tien.sepay_tien_ra`. Một luật viết lại ở nhiều nơi thì sớm muộn có một
	nơi quên, và lúc đó cùng một giao dịch cho hai kết quả trái ngược tuỳ
	người bấm nút nào. Điều 18 AGENTS.md.

	`cho_phep` để vòng lặp đọc cấu hình MỘT lần rồi truyền xuống, tránh mỗi
	dòng một lượt truy vấn Bank Account.
	"""
	if cho_phep is None:
		cho_phep = tai_khoan_duoc_khop()
	if tai_khoan not in cho_phep:
		return "Chưa xác nhận được tài khoản SePay đang hoạt động. Vui lòng kiểm tra Cài đặt SePay và thử lại."
	return ""


def dong_sao_ke(chieu, so_ngay=45, tu_ngay=None, tai_khoan=None, nhan=None, gioi_han=500):
	"""Các dòng sao kê đúng chiều tiền trong khoảng ngày. Chạm hệ.

	KHÔNG nhận thêm bộ lọc phạm vi tài khoản. Tầng chung không giấu dòng sao kê:
	dòng chưa dùng được vẫn trả về, mang `dung_duoc = 0` và lý do, rồi xếp xuống
	cuối bảng. Giấu ở cửa NHÌN chính là lỗi đã làm mất buổi 14/09/2026 với phiếu
	TTNB-26-09-02113. Chặn nằm ở cửa GHI: `ly_do_tai_khoan_sepay` trong `khop_tay`
	và `tu_dong`. Thêm lại một bộ lọc ở đây là đi ngược điều 17 mục 2b AGENTS.md."""
	from frappe.utils import add_days, nowdate

	n = max(1, min(cint(so_ngay) or 45, 3650))
	moc = str(tu_ngay or "")[:10] or nowdate()
	cot = "withdrawal" if chieu == RA else "deposit"
	ds = frappe.get_all(
		BT,
		filters=[
			["date", "between", [add_days(moc, -n), add_days(moc, 1)]],
			[cot, ">", 0],
			["docstatus", "<", 2],
		] + ([["bank_account", "=", tai_khoan]] if tai_khoan else []),
		fields=["name", "date", "deposit", "withdrawal", "description",
			"reference_number", "bank_account", "docstatus", "currency", "creation"],
		order_by="date desc, creation desc, name desc", limit_page_length=gioi_han,
	)
	if nhan is None:
		nhan, _, _ = nhan_tai_khoan()
	for g in ds:
		g["nhan_ngan_hang"] = nhan.get(g.get("bank_account"), "Chưa xác định tài khoản")
		# Ghep ca hai o lai lam mot chuoi de do: ngan hang doi khi day ma
		# tham chieu sang o rieng chu khong de trong noi dung.
		g["mo_ta"] = "%s %s" % (g.get("description") or "", g.get("reference_number") or "")
		g["tien"] = flt(g.get(cot))
	return ds


# ------------------------------------------------------------- ba cửa ngõ chung


@frappe.whitelist()
def tu_dong(loai, ma_phieu=None, so_ngay=45):
	"""Quét sao kê và khớp, cho một phiếu hoặc cho cả mẻ đang chờ.

	Trả về `da_khop`, `xem_lai`, `so_phieu_quet`. Danh sách `xem_lai` là thứ
	người phải nhìn: mã khớp mà tiền lệch, hoặc dòng đã có chủ. Im lặng bỏ
	qua chúng là để phiếu nằm mãi ở trạng thái chờ mà không ai biết vì sao.

	GHI XUỐNG NGAY, TRƯỚC KHI LÀM VIỆC SAU. Bài học của phiếu HT-2026-00899
	ngày 19/08/2026: gộp "đánh dấu đã đối soát" và "sinh chứng từ" vào một
	giao dịch cơ sở dữ liệu thì một lỗi ở bước sau sẽ rollback xoá luôn cái
	dấu vừa ghi, và phiếu nằm mãi ở "Chờ chi" dù tiền đã rời tài khoản. Hai
	sự thật khác hẳn nhau, không được gộp làm một.
	"""
	b = kiem_quyen_luong(loai, ghi=True, ma_phieu=ma_phieu)

	loc = dict(b["dang_cho"])
	if ma_phieu:
		loc = {"name": ma_phieu}
	phieu = frappe.get_all(b["doctype"], filters=loc, fields=["name"],
		limit_page_length=0)
	cho = []
	for p in phieu:
		doc = frappe.get_doc(b["doctype"], p["name"])
		if b.get("loi_phieu") and b["loi_phieu"](doc):
			continue
		ma = str(b["ma_do"](doc) or "").strip()
		if not ma:
			continue
		cho.append({"doc": doc, "ma": ma, "tien": flt(b["so_tien"](doc))})
	if not cho:
		return {"da_khop": 0, "xem_lai": [], "so_phieu_quet": 0,
			"ghi_chu": "Không có phiếu nào dò được trên sao kê."}

	gds = dong_sao_ke(b["chieu"], so_ngay)
	chiem = da_chiem(loai, tru_phieu=ma_phieu)

	da, xem, da_khop_rows = 0, [], []
	for c in cho:
		if loai == 'cong_no':
			from vagabond.bo_sao_ke_thu import tu_dong as tu_dong_thu
			bo = tu_dong_thu(c['doc'], [g['name'] for g in gds if co_ma(g.get('mo_ta'),c['ma'])])
		else:
			from vagabond.bo_sao_ke_luong import tu_dong_mot
			bo = tu_dong_mot(loai,c['doc'].name,gds)
		if not bo or bo.get('da_lam_roi'):
			continue
		if bo.get('ok'):
			da += 1
			da_khop_rows.append({'phieu':c['doc'].name,'giao_dich':bo.get('gd')})
		else:
			xem.append(bo)

	frappe.db.commit()
	if loai == "ttnb":
		# Cả mẻ vẫn khớp đủ, kể cả phiếu lương; chỉ không kể phiếu mà người bấm không được xem.
		from vagabond import luong_kin
		da_khop_rows, xem = luong_kin.bo_ket_qua_khop(da_khop_rows, xem)
	return {"da_khop": da, "da_khop_rows": da_khop_rows[:5], "xem_lai": xem[:50], "so_phieu_quet": len(cho)}


def danh_sach_chon(chieu, ma, tien, so_ngay=45, tu_khoa="", tai_khoan="",
		thu_tu="goi_y", bat_dau=0, ly_do=None, chiem=None, chi_dung=0):
	"""Một cửa đọc cho các màn chọn: lọc trước, xếp rồi phân trang.

	Không cắt 500 dòng trước tìm kiếm: giao dịch cũ khớp mã vẫn phải được
	xét. Giữ nguyên cửa ghi của từng nghiệp vụ, callback chỉ giải thích.
	"""
	from frappe.utils import add_days, nowdate
	n = max(1, min(cint(so_ngay) or 45, 3650))
	nhan, chip, _ = nhan_tai_khoan()
	cho_phep = {t["ma"] for t in chip}
	gds = dong_sao_ke(chieu, n, tai_khoan=tai_khoan, nhan=nhan, gioi_han=0)
	tk = str(tu_khoa or "").strip().lower()
	tho = []
	for g in gds:
		# v528: ô tìm nhận cả số tiền ("1.144.382"), khoản trả tiện ích
		# không có chữ nào của hồ sơ trong nội dung sao kê.
		if tk and not khop_tu_khoa(tk, g):
			continue
		loi = ly_do(g) if ly_do else ""
		chu = (chiem or {}).get(g["name"])
		if chu:
			loi = "Giao dịch đã được %s dùng. Kiểm tra phiếu đang giữ trước khi đổi đối chiếu." % chu
		loi = loi or ly_do_tai_khoan_sepay(g.get("bank_account"), cho_phep)
		x = dict(g)
		x.update(date=str(g.get("date") or ""), mo_ta=(g.get("description") or "").strip(),
			dung_duoc=int(not loi), vi_sao_khong=loi or "")
		if not cint(chi_dung) or x["dung_duoc"]:
			tho.append(x)
	xep = xep_ung_vien(tho, ma, tien, thu_tu=thu_tu)
	bd = max(0, cint(bat_dau))
	return {"rows": xep[bd:bd + 60], "tong": len(xep),
		"con_nua": max(0, len(xep) - bd - 60), "bat_dau": bd,
		"tai_khoan_sepay": chip, "chua_noi_sepay": [], "ma_do": ma, "so_tien": tien,
		"chan_doan": {"so_dong_quet": len(gds), "so_dong_khop_loc": len(xep),
			"so_dong_chua_dung": sum(not r["dung_duoc"] for r in tho),
			"so_ngay": n, "tu_ngay": str(add_days(nowdate(), -n)), "den_ngay": nowdate(),
			"moi_nhat": str(gds[0].get("date") or "") if gds else "", "cham_tran": 0}}


@frappe.whitelist()
def ung_vien(loai, ma_phieu, so_ngay=45, tu_khoa="", tai_khoan="", thu_tu="goi_y", bat_dau=0):
	"""Các dòng để người chọn; dòng chưa dùng được hiện rõ lý do."""
	if loai == "app":
		from vagabond.doi_chieu_app import ung_vien_chung
		return ung_vien_chung(ma_phieu, so_ngay, tu_khoa, tai_khoan, thu_tu, bat_dau)
	b = kiem_quyen_luong(loai, ghi=False, ma_phieu=ma_phieu)
	doc = frappe.get_doc(b["doctype"], ma_phieu)
	ma = str(b["ma_do"](doc) or "").strip()
	tien = flt(b["so_tien"](doc))
	kq = danh_sach_chon(b["chieu"], ma, tien, so_ngay, tu_khoa, tai_khoan, thu_tu, bat_dau,
		ly_do=lambda g: _loi_giao_dich(b, g), chiem={} if loai in ("ttnb","hoan_tien","cong_no") else da_chiem(loai, tru_phieu=ma_phieu))
	if loai in ("ttnb","hoan_tien"):
		from vagabond.bo_sao_ke_luong import ung_vien as ung_vien_bo
		kq = ung_vien_bo(loai,doc,kq)
	if loai == "cong_no":
		from vagabond.bo_sao_ke_thu import ung_vien as ung_vien_thu
		kq = ung_vien_thu(doc,kq)
	kq.update(ten_man=b["ten_man"], ma_gd_dang_gan=doc.get(b["truong_gd"]) or "",
		nhac="" if ma else "Phiếu chưa có mã để dò. Đọc nội dung rồi chọn giao dịch.")
	return kq


@frappe.whitelist()
def khop_tay(loai, ma_phieu, ma_gd):
	"""Cửa cũ một dòng chuẩn hóa thành bộ, cùng kiểm quyền/khóa/phân bổ."""
	b = kiem_quyen_luong(loai, ghi=True, ma_phieu=ma_phieu)
	from vagabond.bo_sao_ke_luong import khop
	if isinstance(ma_gd,list) or (isinstance(ma_gd,str) and ma_gd.lstrip().startswith("[")):
		return khop(loai,ma_phieu,ma_gd)
	doc=frappe.get_doc(b['doctype'],ma_phieu)
	if b.get('loi_phieu'):
		loi=b['loi_phieu'](doc)
		if loi:frappe.throw(loi)
	gd=str(ma_gd or '').strip()
	if not gd:frappe.throw('Chưa chọn dòng sao kê nào.')
	return khop(loai,ma_phieu,[dict(name=gd,phan_bo=flt(b['so_tien'](doc)))])
