"""v1047: chỉ mục cho ô mã đơn Pancake trên hoá đơn bán.

Lượt kéo đơn 5 phút tra hoá đơn theo mã Pancake một tới hai lần cho MỖI đơn. Ô này không có chỉ mục nên
mỗi lần tra quét cả bảng hoá đơn (hơn 71.000 tờ, đo 25/12/2026 khoảng 57 ms một lần).

Đặt search_index trên Custom Field trước rồi mới tạo chỉ mục: chỉ tạo ở cơ sở dữ liệu thì lần Frappe đồng bộ
lại bảng kế tiếp thấy ô không khai chỉ mục và gỡ đi. Chạy lại không tạo thêm.

Không bọc try: lỗi phải làm hỏng migrate chứ không im lặng.
"""

import frappe

DT, O = "Sales Invoice", "custom_pancake_id"


def execute():
	lap(O)


def lap(o):
	ten = frappe.db.get_value("Custom Field", {"dt": DT, "fieldname": o}, "name")
	if not ten:
		return
	frappe.db.set_value("Custom Field", ten, "search_index", 1)
	frappe.clear_cache(doctype=DT)
	frappe.db.add_index(DT, [o])
