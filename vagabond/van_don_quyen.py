"""PHÉP THUẦN: nhân viên giao hàng được mở vận đơn nào (anh Việt 03/08, nhắc lại 22/12/2026).

Danh sách Vận đơn chỉ hiện đơn đã phân công cho người đang đăng nhập. Mở thẳng một đơn (link,
mã QR trên phiếu in) thì được thêm đơn nội bộ CHƯA có ai nhận, để bấm Nhận đơn. Đơn của người
khác thì không mở, không bấm được nút nào.
"""

DA_XONG = ("Đã giao", "Huỷ")


def chi_shipper(la_shipper, la_sales):
	"""Chỉ giữ việc giao hàng, không kiêm bán hàng. Một chỗ quyết cho danh sách, bộ lọc, từng đơn."""
	return bool(la_shipper) and not la_sales


def don_duoc_mo(don, toi, kenh_ngoai=()):
	"""Đơn này nhân viên giao hàng `toi` có được mở không."""
	ai = (don.get("shipper") or "").strip()
	if ai:
		return ai == toi
	return (don.get("trang_thai") or "") not in DA_XONG and (don.get("kenh") or "") not in kenh_ngoai
