"""Phần THUẦN của Hộ chiếu bánh, Le Passeport Vagabond (v1219, #760 mục 2). Không chạm Frappe.

Luật chơi anh Việt chốt 30/12/2026: cứ mỗi số tiền (100.000 đ) một dấu, phần lẻ cộng dồn sang đơn sau; đủ dấu (10) thì đổi một phần quà
rồi đi vòng mới. Phiếu khai từ hai món quà trở lên thì khách tự chọn MỘT món; khai một món thì quà tự vào ví.
Dấu KHÔNG lưu riêng: mỗi lần đều đếm lại từ hoá đơn thật của khách, nên sự kiện tới trễ, tới hai lần hay sai thứ tự đều ra cùng một
số dấu. Chỉ phần thưởng là được ghi, mỗi khách mỗi chương trình mỗi vòng đúng một dòng."""

from vagabond import qua_qr_thuan as T

DAU_KHOA = "HC:"  # khoá "đơn gốc" của phần thưởng hộ chiếu trong sổ Vagabond Qua QR
MOC_TOI_DA = 30
MON_TOI_DA = 6  # số món quà để khách chọn trong một chương trình
VONG_TOI_DA = 20  # số vòng cấp trong một lượt xét, còn nữa thì lượt sau cấp tiếp


def dang_mo(km):
	return (km or {}).get("hc_che_do") in ("Mo phong", "Tu chay")


def loi_khai(km):
	"""Câu lỗi khi bật Hộ chiếu bánh mà khai chưa chạy được, rỗng là được."""
	if not dang_mo(km):
		return ""
	if km.get("cach_thuc") != "Tang mon":
		return "Hộ chiếu bánh chỉ dùng cho cách thức Tặng món."
	if km.get("cach_ma") != "Ma dung mot lan":
		return "Hộ chiếu bánh cần chọn cách phát mã là Mã dùng một lần."
	if T.dang_mo(km):
		return "Một chương trình chỉ chọn một trong hai: Quà trên mã QR hoặc Hộ chiếu bánh."
	if T.so(km.get("vi_phat")) or T.so(km.get("tu_them")):
		return "Hộ chiếu bánh không đi cùng Ví quà tự phát hay Máy tự thêm vào đơn đặt. Tắt mục kia trước."
	if T.so(km.get("can_otp")):
		return "Quà hộ chiếu tự vào đơn nên không bắt OTP quản lý. Tắt OTP hoặc tắt Hộ chiếu bánh."
	if (km.get("doi_tuong") or "Moi khach") != "Moi khach":
		return "Hộ chiếu bánh tính theo hồ sơ khách, chọn Đối tượng là Mọi khách."
	if any(m.get("vai_tro") == "Dieu kien" for m in km.get("dong_mon") or []):
		return "Hộ chiếu bánh không dùng món Điều kiện. Dấu tính theo tiền bánh khách đã trả."
	ma = [m.get("item_code") for m in km.get("dong_mon") or []]
	if len(ma) > MON_TOI_DA:
		return "Hộ chiếu bánh để khách chọn tối đa %d món quà." % MON_TOI_DA
	if len(set(ma)) < len(ma):
		return "Món quà của Hộ chiếu bánh đang khai trùng. Mỗi món chỉ một dòng."
	if not 1 <= int(T.so(km.get("hc_moc"))) <= MOC_TOI_DA:
		return "Điền Đủ bao nhiêu hành tinh thì đổi quà, từ 1 tới %d." % MOC_TOI_DA
	if T.so(km.get("hc_moi_dau")) < 1000:
		return "Điền Một hành tinh ứng với bao nhiêu tiền hoá đơn."
	if T.so(km.get("qr_ngan_sach")) <= 0:
		return "Điền Ngân sách quà theo giá vốn. Đủ ngân sách thì hệ thống ngừng cấp."
	if not 0 <= T.so(km.get("qr_doi_chung")) <= T.DOI_CHUNG_TOI_DA:
		return "Nhóm đối chứng từ 0 tới %d phần trăm." % T.DOI_CHUNG_TOI_DA
	return ""


def khoa(ctkm, khach, vong=1):
	return "%s%s:%d:%s" % (DAU_KHOA, ctkm, vong, khach)


def la_khoa(don):
	return str(don or "").startswith(DAU_KHOA)


def tach_khoa(don):
	"""(chương trình, khách, vòng). Tên khách có thể có dấu hai chấm, tên chương trình thì không."""
	ctkm, _, sau = str(don or "")[len(DAU_KHOA):].partition(":")
	vong, _, khach = sau.partition(":")
	return ctkm, khach, int(vong) if vong.isdigit() else 0


def cac_dau(hoa_don, moi_dau):
	"""Ngày của từng dấu, cũ trước. hoa_don: [{hd, ngay, tien}] với tien là tiền bánh khách còn trả sau khi bù phần đã hoàn.
	Cộng dồn qua các đơn: dấu mang ngày của đơn làm tròn đủ số tiền. Trả hàng thì tổng giảm, dấu giảm theo."""
	moi, tich, ra = T.so(moi_dau), 0.0, []
	if moi <= 0:
		return ra
	for h in sorted(hoa_don or [], key=lambda h: (str(h.get("ngay")), str(h.get("hd")))):
		tich += max(0.0, T.so(h.get("tien")))
		ra += [h.get("ngay")] * (int((tich + 0.5) // moi) - len(ra))
	return ra


def so_cho(da_ghi, cho_ghi, moi_dau, can, xong):
	"""Số dấu đang chờ xác nhận ở vòng khách đang đi (v1409): bill quầy đã thu tiền mà chưa ghi sổ thêm được bấy nhiêu dấu.
	Chỉ để hiện mờ trên trang, KHÔNG dùng để cấp quà. Dấu tràn sang vòng sau thì chưa hiện."""
	tong = len(cac_dau(list(da_ghi or []) + list(cho_ghi or []), moi_dau))
	return max(0, min(can, tong - can * xong)) - con_duong(cac_dau(da_ghi, moi_dau), can, xong)[0]


def con_duong(ngay, can, xong):
	"""Vòng khách đang đi: (số dấu của vòng này, ngày từng dấu). xong là số phần quà đã nhận, mỗi phần tốn một vòng dấu."""
	con = ngay[can * xong:][:can]
	return len(con), con


def tu_chon(mon):
	"""Từ hai món quà thì khách tự chọn một."""
	return len(mon or []) > 1


def nen_cap(cu, chay):
	"""Có dòng cũ của vòng này rồi thì có xét cấp nữa không. Đã phát ra ví, đã dùng, hết hạn hay thuộc nhóm đối chứng: không bao giờ
	cấp lại. Mô phỏng thì lên thật khi chương trình chuyển Tự chạy. Bị thu hồi vì trả bánh, nay lại đủ dấu: cấp lại trên chính dòng đó."""
	if not cu:
		return True
	return cu == T.THU_HOI or (cu == T.MO_PHONG and chay)
