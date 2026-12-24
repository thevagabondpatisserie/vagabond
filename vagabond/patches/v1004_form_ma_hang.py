"""v1004: tắt đoạn Client Script cũ trên form Item, phần thay thế là public/js/ma_hang.js.

Đoạn cũ nằm trong cơ sở dữ liệu, tự nối Quy cách và Thương hiệu vào tên mã rồi tự đếm số
mã, nên tên mã hàng mua vào cứ bẩn lại (anh Việt chê 23/12/2026). Chỉ TẮT, không xoá: cần
xem lại thì vẫn còn trên hệ. Các đoạn khác của form Item (Pancake, quét mã vạch) giữ nguyên.
Lặp lại được."""

import frappe

DOAN_CU = "Item - Tự ghép tên & sinh mã"


def execute():
	if frappe.db.get_value("Client Script", DOAN_CU, "enabled"):
		frappe.db.set_value("Client Script", DOAN_CU, "enabled", 0)
		frappe.clear_cache(doctype="Item")
