"""v1053: chỉ mục cho hai ô hoá đơn bán hay tra lúc tính tiền và khớp tiền: mã đơn hiển thị của Pancake và mã
tham chiếu. Đo 25/12/2026 trên 71.366 tờ: mỗi lần tra quét cả bảng, thêm khoảng 53 ms.

Dùng đúng phép của bản v1047 (khai search_index trước, tạo chỉ mục sau; chạy lại không thêm)."""

from vagabond.patches import v1047_chi_muc_ma_pancake as goc

CAC_O = ("custom_pancake_display_id", "vgb_ma_tham_chieu")


def execute():
	for o in CAC_O:
		goc.lap(o)
