"""Ưu đãi khách tự chọn trên trang gọi món tại bàn (v643).

Anh Việt 06/11/2026 xin "đồng bộ ưu đãi lên trang O2O cho khách tự áp, có OTP
Zalo"; 07/11/2026 duyệt mẫu và chốt: khách chọn là MÁY TỰ TRỪ NGAY vào hoá đơn
tạm tính của bàn, quầy không phải bấm. Combo không đi đường này (đã có chip
Combo trên trang bàn). Chương trình cần OTP quản lý không hiện cho khách.

Xác minh khách: dùng lại đúng phiên đăng nhập Thành viên (mã Zalo, cookie
vgb_thanh_vien, sống 30 ngày). Khách chưa đăng nhập thì trang bàn mở bước gửi
mã và xác thực của thanh_vien, không có cửa OTP thứ hai.

Tiền: phần giảm của ưu đãi nằm RIÊNG ở vgb_giam_ud, giống vgb_giam_diem của
điểm thành viên. discount_amount luôn dựng lại bằng phần của người khác CỘNG
phần riêng (ban_hang._giam_rieng), nên nhịp đồng bộ, sửa hoá đơn, chốt bill
không xoá mất phần ưu đãi, và quyen_quay không coi nó là giảm tay cần OTP.

Lượt dùng: chỉ ghi (tiêu mã voucher, đếm lượt chương trình) LÚC CHỐT bill
(ban_hang.pos_chot gọi truoc_chot rồi sau_chot), tính lại trên giỏ cuối cùng
có khoá chương trình như quầy. Khách đổi hay bỏ ưu đãi trước đó thì không
phải trả lượt nào.
"""

import json
import re

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

SI = "Sales Invoice"
DT_CTKM = "Vagabond CTKM"
CACH_DUYET = "Khách xác minh Zalo tại bàn"
LOAI = ("ma", "ctkm")
CAU_CAN_OTP = "ưu đãi này cần quản lý duyệt, quý khách nhờ thu ngân áp tại quầy"

TRUONG_MOI = {
	"Sales Invoice": [
		{
			"fieldname": "vgb_giam_ud",
			"label": "Giảm giá ưu đãi khách chọn tại bàn (đ)",
			"fieldtype": "Currency",
			"insert_after": "vgb_noi_bo",
			"read_only": 1,
			"description": (
				"Phần giảm giá của ưu đãi khách tự chọn trên trang gọi món tại bàn. "
				"Tách riêng khỏi discount_amount như giảm từ điểm, để dựng lại "
				"discount_amount không xoá mất phần này."
			),
		},
		{
			"fieldname": "vgb_ud_ban",
			"ignore_xss_filter": 1,
			"label": "Ưu đãi khách chọn tại bàn",
			"fieldtype": "Small Text",
			"insert_after": "vgb_giam_ud",
			"read_only": 1,
			"hidden": 1,
		},
	]
}


# ------------------------------------------------------------------ THUẦN

def doc_ud(s):
	"""THUẦN: ưu đãi đã chọn lưu trên hoá đơn (JSON), {} khi chưa có hay hỏng."""
	if isinstance(s, dict):
		return s
	try:
		x = json.loads(s or "{}")
	except (TypeError, ValueError):
		return {}
	return x if isinstance(x, dict) and x.get("ma") and x.get("loai") in LOAI else {}


def chuan_chon(loai, ma):
	"""THUẦN: (loại, mã) khách gửi lên đã chuẩn, hoặc (None, None)."""
	loai = str(loai or "").strip()
	ma = str(ma or "").strip()
	if loai == "ma":
		ma = ma.upper()
		return (loai, ma) if re.fullmatch(r"[A-Z0-9-]{3,40}", ma) else (None, None)
	if loai == "ctkm":
		return (loai, ma) if re.fullmatch(r"[A-Za-z0-9 _.\-]{2,140}", ma) else (None, None)
	return None, None


def che_sdt(so):
	"""THUẦN: 0909123412 -> "0909 *** 412"."""
	s = re.sub(r"\D", "", str(so or ""))
	if s.startswith("84") and len(s) >= 11:
		s = "0" + s[2:]
	return (s[:4] + " *** " + s[-3:]) if len(s) >= 9 else ""


def giam_tu_kq(kq, cho_otp=False):
	"""THUẦN: (số giảm, lý do không áp) từ kết quả khuyen_mai.tinh của MỘT ưu đãi.
	cho_otp: quầy đã nhập OTP quản lý lúc áp (v678), chương trình cần OTP vẫn trừ.
	Ưu đãi chính không áp được (nằm ở bo, không ở ap) thì giảm 0 kèm lý do,
	kể cả khi ưu đãi hạng thành viên vẫn áp (không tính hạng thành ưu đãi
	khách chọn)."""
	kq = kq or {}
	ap = [a for a in kq.get("ap") or [] if a.get("loai") != "hang"]
	if not ap:
		bo = [b for b in kq.get("bo") or [] if not str(b.get("ten") or "").startswith("Ưu đãi hạng")]
		return 0, (bo[0].get("ly_do") if bo else "không đủ điều kiện")
	if sum(flt(a.get("giam")) for a in ap) <= 0 and kq.get("them_mon"):
		# v698: chương trình Tặng món đủ điều kiện nhưng món tặng chưa có trong
		# hoá đơn (quầy áp thì máy tự thêm, xem dong_tang).
		return 0, "món tặng chưa có trong hoá đơn"
	# Codex PR #546 vòng 1: khuyen_mai.tinh chỉ BÁO cờ can_otp, không chặn. Mã
	# trong Ví quà của chương trình cần OTP quản lý đi qua đây được, nên mọi
	# đường (danh sách, chọn, gọi thêm, chốt) đều về 0 ở đúng một chỗ này.
	if not cho_otp and any(cint(a.get("can_otp")) for a in ap):
		return 0, CAU_CAN_OTP
	giam = sum(flt(a.get("giam")) for a in ap)
	if kq.get("tong_hd") is not None:
		giam = min(giam, flt(kq.get("tong_hd")))
	return max(0.0, giam), ""


def kep_giam(giam, truoc_giam, goc):
	"""THUẦN: phần ưu đãi không được kéo hoá đơn xuống dưới 0 (cộng phần giảm khác)."""
	return max(0.0, min(flt(giam), flt(truoc_giam) - flt(goc)))


def tong_dong(items):
	"""THUẦN: tổng tiền các dòng món trước giảm cấp hoá đơn."""
	return sum(flt(d.get("vgb_combo_tien")) if flt(d.get("vgb_combo_luong")) else flt(d.get("qty")) * flt(d.get("rate"))
		for d in items or [])


def the_ud(ud):
	"""THUẦN: phần trang khách được thấy của ưu đãi trên hoá đơn bàn."""
	ud = doc_ud(ud)
	if not ud:
		return None
	return {"ten": ud.get("ten") or "", "giam": int(round(flt(ud.get("giam")))),
		"ly_do": ud.get("ly_do") or "", "sdt": che_sdt(ud.get("sdt"))}


# --------------------------------------------------------------- CHẠM HỆ

def giam_ud(si):
	"""Phần giảm của ưu đãi khách chọn trên một hoá đơn. Mặc định 0 (đọc được
	cả trước khi migrate dựng cột, bài học v177)."""
	try:
		return flt((si or {}).get("vgb_giam_ud") or 0)
	except Exception:
		return 0.0


def _items(si):
	return [{"item_code": d.get("item_code"), "qty": flt(d.get("qty")), "rate": flt(d.get("rate"))}
		for d in (si.get("items") or []) if d.get("item_code")]


# v698 (Dễ báo 27/11/2026: bill gọi món qua QR không chọn được chương trình nào).
# Phiếu gọi QR tại bàn là khách ngồi tại chỗ (ban_hang.NGUON_CU cũng tính thanh
# toán như "Tại chỗ"), mà màn cấu hình khuyến mãi không có chip "QR tại bàn",
# nên chương trình mở cho kênh Tại chỗ (voucher Grab Dine Out) bị chặn ở bill
# QR. Khi QUẦY áp (ud có "cach"), xét kênh như bill Tại chỗ. Khách tự chọn trên
# trang bàn vẫn xét theo nguồn gốc (_ds_ctkm, chon): khách không tự lấy được
# voucher Grab.
KENH_TAI_CHO = "Tại chỗ"


def nguon_km(nguon, quay_ap):
	"""THUẦN: nguồn đơn đem xét luật kênh khuyến mãi của hoá đơn bàn."""
	from vagabond import goi_mon_ban

	n = (nguon or "").strip()
	return KENH_TAI_CHO if (quay_ap and n == goi_mon_ban.NGUON_QR) else n


def _tinh(si, ud, co_khoa=False, them=()):
	"""them: dòng món tặng sẽ thêm vào bill (dong_tang), tính như đã có trong giỏ."""
	from vagabond import khuyen_mai

	f = khuyen_mai.tinh_co_khoa if co_khoa else khuyen_mai.tinh
	return f(_items(si) + [dict(x) for x in them or ()], ctkm=[ud["ma"]] if ud["loai"] == "ctkm" else [],
		ma=ud["ma"] if ud["loai"] == "ma" else None,
		quay=si.get("vgb_quay"), nguon=nguon_km(si.get("custom_nguon"), bool(ud.get("cach"))),
		khach=ud.get("khach") or None, sdt=ud.get("sdt") or None, ngay=str(getdate(nowdate())))


def dong_tang_thuan(them_mon, gia_diem, gia_bill=None):
	"""THUẦN: dòng món tặng thêm vào bill cho chương trình Tặng món khi món chưa
	có (hay chưa đủ số) trong bill, để bill in "món 25.000" và dòng khuyến mãi trừ
	lại đúng số đó. Giá theo thứ tự:
	- món đã có trên bill: giá dòng đầu của món đó (gia_bill). khuyen_mai._tinh_mot
	  tính tiền tặng theo giá dòng đầu cho MỌI cái, nên dòng thêm phải cùng giá,
	  không thì bill lệch (Codex #630). Màn Tính tiền cũng cộng vào dòng đã có;
	- không thì giá riêng của điểm, không có nữa thì giá khuyen_mai gợi ý, cùng
	  cách nút "+ Thêm món tặng vào đơn" của màn Tính tiền (posGiaTang)."""
	ra = []
	for t in them_mon or []:
		ma = str(t.get("item_code") or "").strip()
		sl = flt(t.get("qty"))
		if ma and sl > 0:
			g = (gia_bill or {}).get(ma)
			if g is None:
				g = (gia_diem or {}).get(ma)
			ra.append({"item_code": ma, "qty": sl, "rate": flt(g) if g is not None else flt(t.get("rate"))})
	return ra


def gia_dong_dau(items):
	"""THUẦN: {mã: giá dòng đầu tiên của mã đó trên bill}."""
	ra = {}
	for d in items or []:
		if d.get("item_code") and d["item_code"] not in ra:
			ra[d["item_code"]] = flt(d.get("rate"))
	return ra


def dong_tang(si, them_mon):
	if not them_mon:
		return []
	from vagabond import diem_ban

	return dong_tang_thuan(them_mon, diem_ban.gia_rieng_cua_quay(si.get("vgb_quay")), gia_dong_dau(_items(si)))


def _tinh_quay(si, ud):
	"""Quầy áp: tính, chương trình Tặng món mà món tặng chưa có thì tính lại như
	đã thêm. Trả (kết quả, dòng món tặng sẽ thêm)."""
	kq = _tinh(si, ud)
	them = dong_tang(si, kq.get("them_mon"))
	if them:
		kq = _tinh(si, ud, them=them)
	return kq, them


def mo_ta_tang(them, ten=None):
	"""THUẦN: "1 Croissant Cherry, 2 Plain Croissant"."""
	return ", ".join("%g %s" % (flt(x["qty"]), (ten or {}).get(x["item_code"]) or x["item_code"]) for x in them or [])


def _ten_tang(them):
	from vagabond import khuyen_mai

	return {x["item_code"]: khuyen_mai._ten_mon(x["item_code"]) for x in them or []}


def giam_hieu_luc(si, giam):
	"""Số ưu đãi THẬT sẽ trừ trên hoá đơn này sau khi kẹp (không đổi hoá đơn).
	Trả (số thật, phần giảm khác). Một cửa cho dat_giam và truoc_chot (Codex PR
	#546 vòng 1: truoc_chot so số chưa kẹp với số đã kẹp nên chốt dừng mãi).
	Khuyến mãi áp trước, điểm áp sau: phần điểm KHÔNG làm khuyến mãi bị kẹp nhỏ
	lại. Vì vậy bên gọi dat_giam trên bill có thể đang dùng điểm phải gọi
	diem_otp.ha_diem_vua_muc trước khi lưu (Codex PR #1096)."""
	goc = max(0.0, flt(si.get("discount_amount")) - giam_ud(si))
	# Tổng trước giảm tính lại từ dòng món (grand_total còn là số cũ khi vừa
	# thêm hay sửa món mà chưa lưu).
	return kep_giam(giam, tong_dong(si.get("items")), goc - flt(si.get("vgb_giam_diem"))), goc


def kq_theo_so_that(kq, so_that):
	"""THUẦN: kết quả tinh với tiền giảm các dòng ưu đãi chính chỉnh về số thật
	đã trừ (bị kẹp thì chia theo tỉ lệ), để lượt dùng ghi đúng số khách nhận."""
	ap = [dict(a) for a in (kq or {}).get("ap") or [] if a.get("loai") != "hang"]
	tong = sum(flt(a.get("giam")) for a in ap)
	if tong > 0 and so_that < tong - 0.5:
		con = int(round(so_that))
		for i, a in enumerate(ap):
			g = con if i == len(ap) - 1 else int(round(flt(a.get("giam")) * so_that / tong))
			a["giam"] = g
			con -= g
	return dict(kq or {}, ap=ap, tong_giam=sum(flt(a.get("giam")) for a in ap))


def dat_giam(si, giam):
	"""Đặt lại phần ưu đãi trên hoá đơn đang mở (KHÔNG lưu, bên gọi lưu).
	Phần giảm khác (giảm tay, điểm, Pancake) giữ nguyên, không cộng dồn khi
	gọi nhiều lần."""
	moi, goc = giam_hieu_luc(si, giam)
	si.vgb_giam_ud = moi
	si.apply_discount_on = "Grand Total"
	si.discount_amount = goc + moi
	return moi


def tinh_lai(si):
	"""Giỏ của bàn đổi (gọi thêm, quầy sửa món): tính lại phần ưu đãi trên
	giỏ mới, không lưu. Ưu đãi chưa đủ điều kiện (ví dụ đơn tối thiểu) thì
	giữ lựa chọn, giảm 0 kèm lý do, đủ thì tự áp lại."""
	ud = doc_ud(si.get("vgb_ud_ban"))
	if not ud or ud.get("da_ghi"):
		return
	try:
		giam, ly_do = giam_tu_kq(_tinh(si, ud), cho_otp=cint(ud.get("otp")))
	except Exception as e:
		giam, ly_do = 0, str(e)[:140]
	ud.update(giam=int(round(dat_giam(si, giam))), ly_do=ly_do)
	si.vgb_ud_ban = json.dumps(ud, ensure_ascii=False)


def _phien():
	"""(sdt nội địa, khách) của phiên Thành viên đang đăng nhập, hoặc (None, None)."""
	from vagabond import thanh_vien

	so = thanh_vien._so_phien()
	if not so:
		return None, None
	nd = thanh_vien._dn()._sdt_noi_dia(so)
	kh, ly = thanh_vien._khach_cua_so(nd)
	return nd, (kh or {}).get("name") if not ly else None


def _hoa_don_ban(d, ban, khoa=False):
	from vagabond import goi_mon_ban

	ten = goi_mon_ban._phieu_tam_cua_ban(d["ma"], ban, getdate())
	if not ten:
		return None
	si = frappe.get_doc(SI, ten, for_update=khoa) if khoa else frappe.get_doc(SI, ten)
	if si.docstatus != 0 or not cint(si.get("vgb_tam_tinh")) or cint(si.get("vgb_huy")):
		return None
	return si


def loc_ctkm(ds, nguon, quay, hop_kenh, cach_giam):
	"""THUẦN: chương trình khách tự chọn được tại bàn. Bỏ chương trình cần mã
	(mã đi qua Ví quà), cần OTP quản lý, tặng món (khách không tự thêm món
	được), và chương trình không mở cho nguồn hay quầy của bàn. Chương trình
	lệch khung giờ, hết lượt vẫn giữ để trang hiện mờ kèm lý do."""
	ra = []
	for x in ds or []:
		if (x.get("cach_ma") or "Khong can ma") != "Khong can ma" or cint(x.get("can_otp")):
			continue
		if x.get("cach_thuc") not in cach_giam:
			continue
		if not hop_kenh(x, nguon, quay)[0]:
			continue
		ra.append(x)
	return ra


def _ds_ctkm(d, si):
	from vagabond import goi_mon_ban, khuyen_mai

	ds = frappe.get_all(DT_CTKM, filters={"bat": 1, "can_otp": 0},
		fields=["name", "ten", "cach_ma", "cach_thuc", "can_otp", "kenh", "quay", "web_mo_ta"],
		order_by="uu_tien asc, ten asc", limit_page_length=100)
	nguon = (si.get("custom_nguon") if si else None) or goi_mon_ban.NGUON_QR
	quay = (si.get("vgb_quay") if si else None) or d.get("quay") or d.get("ma")
	return loc_ctkm(ds, nguon, quay, khuyen_mai._hop_kenh, khuyen_mai.CACH_THUC_WEB)


def _vi(khach):
	from vagabond import thanh_vien

	if not khach:
		return []
	return [v for v in thanh_vien._vi(khach, thanh_vien._hom_nay()) if v.get("trang_thai") == "dung_duoc"]


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=600)
def ds(diem=None, ban=None, k=None):
	"""Danh sách ưu đãi khách dùng được cho hoá đơn của bàn, kèm số giảm dự kiến."""
	from vagabond import goi_mon_ban

	try:
		frappe.local.response_headers["Cache-Control"] = "private, no-store"
	except Exception:
		pass  # ngoài một lượt gọi web (bench, lịch) không có response_headers
	d, n = goi_mon_ban._kiem_link(diem, ban, k)
	if not d:
		return {"ok": 0, "cau": "Link bàn không đúng, quý khách quét lại mã QR trên bàn."}
	nd, khach = _phien()
	if not nd:
		return {"ok": 1, "dang_nhap": 0}
	si = _hoa_don_ban(d, n)
	chon = the_ud(si.get("vgb_ud_ban")) if si else None
	ra = []
	for v in _vi(khach):
		ra.append({"loai": "ma", "ma": v["ma"], "nhom": "vi", "ten": v.get("uu_dai") or v.get("ten") or "",
			"phu": " · ".join(x for x in ("Mã " + v["ma"], ("hạn " + v["han"]) if v.get("han") else "",
				v.get("dieu_kien") or "") if x)})
	for c in _ds_ctkm(d, si):
		ra.append({"loai": "ctkm", "ma": c["name"], "nhom": "ctkm", "ten": c.get("ten") or c["name"],
			"phu": (c.get("web_mo_ta") or "")[:140]})
	for x in ra:
		x["giam"], x["ly_do"] = None, ""
		if si:
			try:
				giam, ly = giam_tu_kq(_tinh(si, {"loai": x["loai"], "ma": x["ma"], "sdt": nd, "khach": khach}))
			except Exception as e:
				giam, ly = 0, str(getattr(e, "message", "") or e)[:140]
			x["giam"], x["ly_do"] = int(round(giam)), ly
		x["dung_duoc"] = 1 if (x["giam"] or 0) > 0 else 0
	ra.sort(key=lambda x: (0 if x["nhom"] == "vi" else 1, -x["dung_duoc"], -(x["giam"] or 0)))
	# v677: trạng thái tích điểm của hoá đơn bàn (tich_diem_ban), để trang khách
	# hiện Đã gắn, hay tự gắn khi hoá đơn còn đứng tên khách chung.
	from vagabond import tich_diem_ban

	return {"ok": 1, "dang_nhap": 1, "sdt": che_sdt(nd), "co_hoa_don": 1 if si else 0, "chon": chon, "ds": ra,
		"tv": tich_diem_ban.tv_cho_ds(si, nd, khach), "diem": tich_diem_ban.diem_cho_khach(si, khach)}


class _luu_bang_quyen_he_thong(object):
	"""Bench #546 (07/11/2026): khách là Guest. Lưu hoá đơn tạm tính (dù có
	ignore_permissions) vẫn chạy set_missing_values của ERPNext, mà
	get_party_account kiểm quyền đọc Tài khoản của NGƯỜI ĐANG ĐĂNG NHẬP nên
	Guest nhận PermissionError "User don't have permissions to select/read
	this account". Chỉ bước lưu chạy bằng quyền hệ thống, sau khi đã kiểm
	link bàn ký, phiên Zalo và khoá hoá đơn; xong trả lại đúng người gọi
	(cùng cách thu_tien.nang_quyen_lap_phieu). Trả lại hỏng thì ném lỗi, không
	chạy tiếp bằng quyền Administrator."""

	def __enter__(self):
		self.goc = frappe.session.user
		if self.goc != "Administrator":
			frappe.set_user("Administrator")
		return self.goc

	def __exit__(self, *loi):
		if frappe.session.user != self.goc:
			frappe.set_user(self.goc)
		if frappe.session.user != self.goc:
			raise frappe.PermissionError("Không trả lại được người dùng sau khi lưu ưu đãi.")
		return False


def _luu_cho_khach(si):
	si.flags.ignore_permissions = True
	with _luu_bang_quyen_he_thong():
		si.save(ignore_permissions=True)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def chon(diem=None, ban=None, k=None, loai=None, ma=None):
	"""Khách chọn một ưu đãi: máy tự trừ ngay vào hoá đơn tạm tính của bàn."""
	from vagabond import goi_mon_ban

	d, n = goi_mon_ban._kiem_link(diem, ban, k)
	if not d:
		return {"ok": 0, "cau": "Link bàn không đúng, quý khách quét lại mã QR trên bàn."}
	nd, khach = _phien()
	if not nd:
		return {"ok": 0, "cau": "Quý khách đăng nhập bằng mã Zalo trước khi chọn ưu đãi.", "dang_nhap": 0}
	loai, ma = chuan_chon(loai, ma)
	if not loai:
		return {"ok": 0, "cau": "Ưu đãi không đúng, quý khách chọn lại."}
	si = _hoa_don_ban(d, n, khoa=True)
	if not si:
		return {"ok": 0, "cau": "Bàn chưa có hoá đơn. Quý khách gọi món và chờ quầy nhận rồi chọn ưu đãi."}
	cu = doc_ud(si.get("vgb_ud_ban"))
	if cu and cu.get("cach"):
		return {"ok": 0, "cau": "Quầy đã áp khuyến mãi %s cho hoá đơn này. Mỗi hoá đơn một ưu đãi." % (cu.get("ten") or cu.get("ma"))}
	if cu and re.sub(r"\D", "", str(cu.get("sdt"))) != re.sub(r"\D", "", nd):
		return {"ok": 0, "cau": "Bàn đã dùng ưu đãi của số %s. Mỗi hoá đơn một ưu đãi." % che_sdt(cu.get("sdt"))}
	# Codex #596 vòng 2: hoá đơn đã tích điểm cho một khách thật khác thì không
	# chọn ưu đãi của số này, để điểm và ưu đãi không thuộc hai người.
	from vagabond import tich_diem_ban

	kh_bill = (si.get("customer") or "").strip()
	if not tich_diem_ban._la_gop(kh_bill) and kh_bill != (khach or ""):
		return {"ok": 0, "cau": "Hoá đơn bàn đang tích điểm cho một số khác. Cần dùng ưu đãi của số này thì báo nhân viên đổi khách trước."}
	if loai == "ctkm" and not any(c["name"] == ma for c in _ds_ctkm(d, si)):
		return {"ok": 0, "cau": "Chương trình này không dùng được tại bàn."}
	if loai == "ma" and not any(v["ma"] == ma for v in _vi(khach)):
		return {"ok": 0, "cau": "Mã này không có trong Ví quà của quý khách."}
	ud = {"loai": loai, "ma": ma, "sdt": nd, "khach": khach or "", "luc": str(now_datetime())}
	try:
		kq = _tinh(si, ud)
	except Exception as e:
		return {"ok": 0, "cau": str(getattr(e, "message", "") or e)[:200] or "Chưa áp được ưu đãi này."}
	giam, ly = giam_tu_kq(kq)
	if giam <= 0:
		return {"ok": 0, "cau": "Ưu đãi chưa dùng được cho hoá đơn này: %s." % ly}
	ten = next((a.get("ten") for a in kq.get("ap") or [] if a.get("loai") != "hang"), "") or ma
	ud.update(ten=ten, ly_do="")
	from vagabond import diem_otp

	truoc_diem = diem_otp.tien_truoc_diem(si)
	ud["giam"] = int(round(dat_giam(si, giam)))
	with _luu_bang_quyen_he_thong():
		tra_diem = diem_otp.ha_diem_vua_muc(si, truoc_diem)
	si.vgb_ud_ban = json.dumps(ud, ensure_ascii=False)
	_luu_cho_khach(si)
	frappe.db.commit()
	return {"ok": 1, "chon": the_ud(ud), "tong": int(round(flt(si.grand_total))), "tra_diem": tra_diem,
		"diem": tich_diem_ban.diem_cho_khach(si, khach)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def bo(diem=None, ban=None, k=None):
	"""Khách bỏ ưu đãi đã chọn (chỉ chính số đã chọn)."""
	from vagabond import goi_mon_ban

	d, n = goi_mon_ban._kiem_link(diem, ban, k)
	if not d:
		return {"ok": 0, "cau": "Link bàn không đúng, quý khách quét lại mã QR trên bàn."}
	nd, _kh = _phien()
	si = _hoa_don_ban(d, n, khoa=True) if nd else None
	cu = doc_ud(si.get("vgb_ud_ban")) if si else {}
	if not cu:
		return {"ok": 1}
	if cu.get("cach"):
		return {"ok": 0, "cau": "Khuyến mãi này do quầy áp, nhờ thu ngân bỏ giúp."}
	if re.sub(r"\D", "", str(cu.get("sdt"))) != re.sub(r"\D", "", nd or ""):
		return {"ok": 0, "cau": "Chỉ số đã chọn ưu đãi mới bỏ được."}
	_go(si)
	_luu_cho_khach(si)
	frappe.db.commit()
	return {"ok": 1, "tong": int(round(flt(si.grand_total)))}


def _go(si):
	dat_giam(si, 0)
	si.vgb_ud_ban = ""


@frappe.whitelist()
def bo_quay(name=None, ly_do=""):
	"""Thu ngân bỏ ưu đãi khách chọn trên bill tạm tính (khách đổi ý, nhầm bàn)."""
	from vagabond import ban_hang

	ban_hang._kiem_quyen_ban()
	si = frappe.get_doc(SI, name, for_update=True)
	if si.docstatus != 0:
		frappe.throw("Hoá đơn đã ghi sổ rồi, không bỏ ưu đãi ở đây được.")
	# Codex PR #597 vòng 3 (cùng loại với ap_quay): bill đã chốt thì số phải thu
	# đã chốt với khách, bỏ ưu đãi lúc này là đổi số sau khi khách trả.
	if not cint(si.get("vgb_tam_tinh")):
		frappe.throw("Hoá đơn đã chốt, không bỏ ưu đãi được nữa. Tải lại màn bill.")
	cu = doc_ud(si.get("vgb_ud_ban"))
	if not cu:
		return {"ok": 1}
	if cu.get("da_ghi"):
		frappe.throw("Ưu đãi đã ghi lượt dùng lúc chốt bill, không bỏ ở đây được.")
	_go(si)
	si.add_comment("Comment", "Bỏ ưu đãi khách chọn tại bàn (%s). Lý do: %s" % (cu.get("ten") or cu.get("ma"), (ly_do or "").strip() or "không ghi"))
	si.flags.ignore_permissions = True
	si.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "grand_total": flt(si.grand_total)}


# ------------------------------------------------- QUẦY ÁP TRÊN BILL TẠM TÍNH
# v678, Dễ báo 20/11/2026: bill gọi qua QR (và bill Tạm tính nói chung) không
# có mục Chương trình, Nhập mã như màn Tính tiền, nên khách đưa voucher lúc
# thanh toán thì quầy không áp được. Quầy áp đi CHUNG đường với ưu đãi khách
# chọn tại bàn (vgb_ud_ban, vgb_giam_ud, ghi lượt lúc chốt bằng truoc_chot và
# sau_chot), nên vẫn đúng luật một ưu đãi mỗi hoá đơn và gọi thêm món thì
# tính lại. Khác ở chỗ: ud có "cach" (thu ngân áp), và chương trình cần OTP
# thì quầy nhập OTP quản lý một lần lúc áp (ud "otp" = 1).

CACH_QUAY = "Thu ngân áp tại quầy"


def chan_ap_quay(si):
	"""THUẦN: lý do quầy chưa áp khuyến mãi được trên hoá đơn này, "" khi được."""
	if cint(si.get("docstatus")) != 0:
		return "Hoá đơn đã ghi sổ, không áp khuyến mãi ở đây được."
	if cint(si.get("vgb_huy")):
		return "Hoá đơn đã huỷ."
	# Codex PR #597 vòng 3: bill đã chốt ở máy khác hay tự chốt khi tiền về
	# (hết tạm tính, vẫn nháp chờ ghi sổ) thì số phải thu đã chốt với khách.
	if not cint(si.get("vgb_tam_tinh")):
		return "Hoá đơn đã chốt, không áp khuyến mãi được nữa. Tải lại màn bill."
	if (si.get("vgb_km") or "").strip() not in ("", "[]"):
		return "Hoá đơn đã có khuyến mãi áp lúc tạo đơn. Mỗi hoá đơn một ưu đãi."
	cu = doc_ud(si.get("vgb_ud_ban"))
	if cu:
		return "Hoá đơn đã có ưu đãi %s. Bỏ ưu đãi đó trước rồi áp cái khác." % (cu.get("ten") or cu.get("ma"))
	return ""


def can_otp_quay(si, muc):
	"""THUẦN: quầy áp khuyến mãi lên bill đã in tạm tính là THÊM giảm giá cho
	bill khách đã cầm, nên theo đúng cửa quyền quầy như pos_chot
	(quyen_quay.them_giam_gia): mức gioi_han và duyet cần OTP quản lý ca,
	tu_do thì không (Codex PR #597 vòng 3)."""
	return bool(cint(si.get("vgb_tam_tinh"))) and muc != "tu_do"


def _khach_bill(si):
	from vagabond import tich_diem_ban

	kh = (si.get("customer") or "").strip()
	if tich_diem_ban._la_gop(kh):
		return "", ""
	return kh, frappe.db.get_value("Customer", kh, "mobile_no") or ""


@frappe.whitelist()
def ds_quay(name=None):
	"""Chương trình quầy áp được cho bill tạm tính, kèm số giảm dự kiến."""
	from vagabond import ban_hang, khuyen_mai

	ban_hang._kiem_quyen_ban()
	si = frappe.get_doc(SI, name)
	chan = chan_ap_quay(si)
	if chan:
		return {"ok": 0, "cau": chan}
	kh, sdt = _khach_bill(si)
	kq = khuyen_mai.ds_ctkm(quay=si.get("vgb_quay"), nguon=nguon_km(si.get("custom_nguon"), True), khach=kh, sdt=sdt)
	ra = []
	for c in (kq or {}).get("km") or []:
		if c.get("cach_ma") == "Ma dung mot lan":
			continue  # chương trình phát mã một lần chỉ áp qua mã
		x = {"ma": c["name"], "ten": c.get("ten") or c["name"], "can_otp": cint(c.get("can_otp")),
			"giam": 0, "ly_do": c.get("ly_do") or "", "tang": ""}
		if cint(c.get("dung_duoc")):
			try:
				kq1, them = _tinh_quay(si, {"loai": "ctkm", "ma": c["name"], "khach": kh, "sdt": sdt, "cach": CACH_QUAY})
				g, ly = giam_tu_kq(kq1, cho_otp=True)
				if them and g > 0:
					x["tang"] = mo_ta_tang(them, _ten_tang(them))
			except Exception as e:
				g, ly = 0, str(getattr(e, "message", "") or e)[:140]
			x["giam"], x["ly_do"] = int(round(g)), ly
		x["dung_duoc"] = 1 if x["giam"] > 0 else 0
		ra.append(x)
	ra.sort(key=lambda x: (-x["dung_duoc"], -x["giam"]))
	return {"ok": 1, "ds": ra}


@frappe.whitelist(methods=["POST"])
def ap_quay(name=None, loai=None, ma=None, otp=None):
	"""Thu ngân áp một chương trình hay một mã ưu đãi lên bill tạm tính."""
	from vagabond import ban_hang, quyen_quay

	ban_hang._kiem_quyen_ban()
	loai, ma = chuan_chon(loai, ma)
	if not loai:
		return {"ok": 0, "cau": "Mã hay chương trình không đúng, chọn lại."}
	si = frappe.get_doc(SI, name, for_update=True)
	chan = chan_ap_quay(si)
	if chan:
		return {"ok": 0, "cau": chan}
	kh, sdt = _khach_bill(si)
	ud = {"loai": loai, "ma": ma, "sdt": sdt, "khach": kh, "luc": str(now_datetime()),
		"cach": CACH_QUAY, "nguoi": frappe.session.user}
	try:
		kq, them = _tinh_quay(si, ud)
	except Exception as e:
		return {"ok": 0, "cau": str(getattr(e, "message", "") or e)[:200] or "Chưa áp được ưu đãi này."}
	ap = [a for a in kq.get("ap") or [] if a.get("loai") != "hang"]
	can_ct = any(cint(a.get("can_otp")) for a in ap)
	can_q = can_otp_quay(si, quyen_quay.muc())
	if can_ct or can_q:
		if not (otp or "").strip() and not ban_hang._otp_la_sep():
			cau = ("Chương trình này cần mã OTP của quản lý." if can_ct else
				"Bill đã in tạm tính, thêm khuyến mãi cần mã OTP của quản lý ca. Bấm xin mã rồi nhập vào.")
			return {"ok": 0, "can_otp": 1, "cau": cau}
		ud["cach"] = CACH_QUAY + " (" + ban_hang._otp_kiem(otp, "áp khuyến mãi") + ")"
		ud["otp"] = 1
	giam, ly = giam_tu_kq(kq, cho_otp=cint(ud.get("otp")))
	if giam <= 0:
		return {"ok": 0, "cau": "Ưu đãi chưa dùng được cho hoá đơn này: %s." % ly}
	from vagabond import diem_otp

	truoc_diem = diem_otp.tien_truoc_diem(si)
	tang = ""
	if them:
		# v698: món tặng chưa có trong bill thì thêm dòng (giá quầy) trước khi
		# đặt phần giảm, một dòng hoá đơn dựng như màn Tính tiền, sửa bill.
		tang = mo_ta_tang(them, _ten_tang(them))
		for r in them:
			si.append("items", ban_hang._dung_dong_mon(r))
	ud["ten"] = next((a.get("ten") for a in ap), "") or ma
	ud["ly_do"] = ""
	ud["giam"] = int(round(dat_giam(si, giam)))
	# Điểm áp SAU khuyến mãi: bill nhỏ đi thì phần điểm có thể vượt mức cho phép.
	tra_diem = diem_otp.ha_diem_vua_muc(si, truoc_diem)
	si.vgb_ud_ban = json.dumps(ud, ensure_ascii=False)
	si.add_comment("Comment", "Quầy áp khuyến mãi %s%s, giảm %s đ (%s)." % (ud["ten"], (", thêm món tặng " + tang) if tang else "",
		"{:,.0f}".format(ud["giam"]).replace(",", "."), ud["cach"]))
	si.flags.ignore_permissions = True
	si.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ten": ud["ten"], "giam": ud["giam"], "tang": tang, "tra_diem": tra_diem, "grand_total": flt(si.grand_total)}


class UuDaiDoi(frappe.ValidationError):
	pass


def truoc_chot(si, giam_tay=None):
	"""ban_hang.pos_chot gọi trước khi lưu: tính lại ưu đãi trên giỏ cuối cùng
	có khoá chương trình. Trả kết quả tinh (chỉnh theo số thật) để sau_chot
	ghi lượt, hoặc None khi không có gì để ghi.

	giam_tay: giảm tay MỚI thu ngân gửi kèm lúc chốt (Codex PR #546 vòng 2).
	Có thì phần giảm khác tính theo số mới và KHÔNG dừng chốt (thu ngân đang
	tự đổi tổng); không có thì số ưu đãi đổi so với số khách đang thấy là
	lưu số mới rồi DỪNG chốt để thu ngân báo khách.

	Mã Ví quà bị huỷ, hết hạn, dùng nơi khác thì khuyen_mai ném lỗi (Codex PR
	#546 vòng 2): bắt lỗi đó, coi như giảm 0 kèm lý do, để lần chốt sau qua
	được thay vì kẹt."""
	ud = doc_ud(si.get("vgb_ud_ban"))
	if not ud or ud.get("da_ghi"):
		return None
	from vagabond import diem_otp

	truoc_diem = diem_otp.tien_truoc_diem(si)
	if giam_tay is not None:
		si.apply_discount_on = "Grand Total"
		si.discount_amount = flt(giam_tay) + flt(si.get("vgb_giam_diem") or 0) + giam_ud(si)
	try:
		kq = _tinh(si, ud, co_khoa=True)
		giam, ly = giam_tu_kq(kq, cho_otp=cint(ud.get("otp")))
	except frappe.ValidationError as e:
		kq, giam = None, 0
		ly = (str(getattr(e, "message", "") or e) or "ưu đãi không còn dùng được").strip()[:140]
	cu = giam_ud(si)
	that, _goc = giam_hieu_luc(si, giam)
	if abs(that - cu) > 0.5 or (ly or "") != (ud.get("ly_do") or ""):
		moi = dat_giam(si, giam)
		ud.update(giam=int(round(moi)), ly_do=ly)
		si.vgb_ud_ban = json.dumps(ud, ensure_ascii=False)
		if giam_tay is None and abs(moi - cu) > 0.5:
			tra_diem = diem_otp.ha_diem_vua_muc(si, truoc_diem)
			si.flags.ignore_permissions = True
			si.save(ignore_permissions=True)
			frappe.db.commit()
			frappe.throw(
				"Ưu đãi khách chọn (%s) đổi từ %s đ thành %s đ%s.%s Tổng mới %s đ: báo khách rồi bấm Chốt lại."
				% (ud.get("ten") or ud.get("ma"), "{:,.0f}".format(cu).replace(",", "."), "{:,.0f}".format(moi).replace(",", "."),
					(" (" + ly + ")") if ly else "",
					(" Máy đã trả lại %s điểm cho khách." % "{:,.0f}".format(tra_diem).replace(",", ".")) if tra_diem else "", "{:,.0f}".format(flt(si.grand_total)).replace(",", ".")),
				exc=UuDaiDoi, title="Ưu đãi của bàn đã đổi")
	return kq_theo_so_that(kq, that) if (kq and that > 0) else None


def sau_chot(si, kq):
	"""Sau khi bill chốt lưu xong: ghi lượt dùng, tiêu mã voucher, đánh dấu đã ghi."""
	ud = doc_ud(si.get("vgb_ud_ban"))
	if not ud or ud.get("da_ghi") or not kq:
		return
	from vagabond import khuyen_mai

	kq = dict(kq, ap=[a for a in kq.get("ap") or [] if a.get("loai") != "hang"])
	khuyen_mai.ghi_su_dung(kq, si.name, quay=si.get("vgb_quay"), nguon=si.get("custom_nguon"),
		khach=ud.get("khach"), sdt=ud.get("sdt"), cach_duyet=ud.get("cach") or CACH_DUYET,
		ghi_chu=("Bàn %s" % si.get("vgb_so_ban")) if si.get("vgb_so_ban") else "Áp tại quầy")
	ud["da_ghi"] = 1
	frappe.db.set_value(SI, si.name, "vgb_ud_ban", json.dumps(ud, ensure_ascii=False), update_modified=False)
