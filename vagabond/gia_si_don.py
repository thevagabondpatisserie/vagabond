"""Giá sỉ khi Sales lên đơn hộ quán sỉ (v1083, anh Việt 27/12/2026: gộp mã sỉ về mã lẻ).

Thẻ Tạo đơn của Chat và sổ đơn ERP gọi đây. Tách khỏi banh_si cho nhẹ: chỉ nạp banh_si khi đã
có hồ sơ khách. Giá đọc qua MỘT nguồn banh_si.gia_cua_khach."""
from contextlib import contextmanager

import frappe

# Khách gộp (giỏ dùng chung): trùng khach_hang.KHACH_GOP và ban_hang.KHACH_LE, ca kiểm chốt.
KHACH_GOP = frozenset({"Khách lẻ Online", "Khách bán lẻ"})
# Số hồ sơ trùng một số điện thoại đọc để dò quán sỉ. Vượt trần thì không đoán (xem khach_si_cho_don).
TRAN_TRUNG_SO = 200


# Nhom khach ben ERPNext nao duoc coi la khach SI. Nhan dien theo TEN nhom
# chu khong liet ke cung, vi ke toan hay them nhom moi (hien co "Khach si
# B2B", truoc do la "Khach si"). Con lai la khach le.
def la_nhom_si(nhom):
	n = str(nhom or "").strip().lower()
	return ("sỉ" in n) or ("si b2b" in n) or ("wholesale" in n) or ("b2b" in n)


# v1287 (anh Việt 31/12/2026, chọn "Không, tách hẳn khách sỉ"): khách sỉ đã có giá sỉ nên
# không tích điểm, không xét hạng, không dùng điểm, không nhận quà hay voucher thành viên.
LY_SI = "Khách sỉ hưởng giá sỉ riêng nên không áp điểm, hạng, quà của khách lẻ."


def khach_si(khach):
	"""MỘT nguồn: khách này đứng ngoài ưu đãi của khách lẻ không. Xét theo NHÓM khách: khách
	lẻ có vài giá hợp đồng (la_khach_si ở dưới) vẫn là khách lẻ, giữ điểm và hạng."""
	khach = (khach or "").strip()
	return bool(khach) and la_nhom_si(frappe.db.get_value("Customer", khach, "customer_group"))


def la_khach_si(khach):
	"""Khách được tính giá sỉ khi Sales lên đơn hộ (v1083): có giá hợp đồng, được gán bảng giá
	sỉ, hoặc đã mở đặt sỉ web. Khách gộp (Khách lẻ Online...) không bao giờ là khách sỉ."""
	if not khach or khach in KHACH_GOP or not frappe.db.exists("Customer", khach):
		return False
	from vagabond import banh_si, gia_si

	# Bảng giá riêng chỉ đọc qua banh_si._dong_gia (ca v630 chốt một nguồn).
	if banh_si._dong_gia(khach):
		return True

	return bool(gia_si.bac_cua_khach(khach) or frappe.db.get_value("Customer", khach, "vgb_si_web"))


def khach_si_cho_don(khach=None, sdt=None):
	"""Khách sỉ của một đơn Sales lên hộ: hồ sơ đã nối ở hội thoại; chưa nối thì đúng MỘT hồ
	sơ khách sỉ trùng số điện thoại (hai hồ sơ trở lên thì không đoán). Không phải khách sỉ: None.
	Hồ sơ đã nối không phải khách sỉ thì vẫn dò theo số, để màn xem tổng (chỉ có số) và lúc lưu,
	lúc tạo đơn (có hồ sơ) ra cùng một giá."""
	if khach and la_khach_si(khach):
		return khach
	if not sdt:
		return None
	from vagabond.hop_thu_khach import khach_trung_sdt

	# Codex #1067: đọc ĐỦ hồ sơ trùng số rồi mới lọc khách sỉ (mặc định khach_trung_sdt chỉ trả 3),
	# để hai quán cùng số không lọt thành "một quán" khi khách lẻ chiếm chỗ trong giới hạn.
	trung = khach_trung_sdt(sdt, gioi_han=TRAN_TRUNG_SO)
	if len(trung) >= TRAN_TRUNG_SO:
		return None
	ds = [x.name for x in trung if la_khach_si(x.name)]
	return ds[0] if len(ds) == 1 else None


def gia_si_theo_sl(khach, sl_theo_ma):
	"""{mã: giá một cái} quán sỉ trả khi đặt `sl` cái món đó (một nguồn gia_cua_khach, mức số
	lượng gia_si.gia_theo_sl). Món quán không có giá sỉ thì không có trong kết quả: lên đơn
	dùng giá niêm yết như khách lẻ."""
	if not khach or not sl_theo_ma:
		return {}
	from vagabond import gia_si
	from vagabond.banh_si import gia_cua_khach, tron

	bang = gia_cua_khach(khach)
	return {ma: tron(gia_si.gia_theo_sl(bang[ma]["muc"], sl)) for ma, sl in sl_theo_ma.items() if ma in bang}


@contextmanager
def co_khach_si(khach, p):
	"""MỘT nơi đặt cờ quán sỉ cho sổ đơn ERP (cua_don._san_pham đọc lại giá ở máy chủ) quanh mọi lần
	ghi đơn từ thẻ: lên đơn (hop_thu_don.len_don) và ghi bản sửa (sua_don._cap_nhat_pancake).
	Codex #1067: chỉ đặt ở lên đơn thì món thêm lúc sửa đơn hiện giá sỉ mà sổ ghi giá lẻ.
	Đơn không có dòng nào tính giá sỉ thì cờ rỗng; luôn xoá cờ khi ra."""
	frappe.flags.vgb_khach_si_don = khach_si_cho_don(khach, (p or {}).get("sdt")) \
		if any(x.get("gia_si") for x in (p or {}).get("mon") or []) else None
	try:
		yield
	finally:
		frappe.flags.vgb_khach_si_don = None
