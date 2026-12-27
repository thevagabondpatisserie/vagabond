"""v1102: tắt đoạn máy tự sinh vận đơn mỗi khi phiếu điều chuyển kho ghi sổ.

Anh Việt chọn 27/12/2026 "Bỏ hẳn khỏi Sales": phiếu điều chuyển đi thẳng từ kho giao sang kho
nhận. Đọc trên site cùng ngày: Server Script "SE - Tu sinh van don noi bo" (Stock Entry, After
Submit) đã sinh hơn một nghìn vận đơn, hầu hết còn Chờ giao và chưa từng có người giao.

Chỉ ĐỔI CỜ disabled, giữ nguyên nội dung script và mọi vận đơn cũ: muốn bật lại thì bỏ tích
Disabled trên Desk. Chạy lại không đổi gì thêm. Site không có script này thì bỏ qua.
"""

TEN = "SE - Tu sinh van don noi bo"


def execute():
	import frappe

	if not frappe.db.exists("Server Script", {"name": TEN, "disabled": 0}):
		return
	frappe.db.set_value("Server Script", TEN, "disabled", 1)
	# Bảng tra script theo sự kiện nằm trong bộ nhớ đệm, không xoá thì script vẫn chạy.
	frappe.cache.delete_value("server_script_map")
	if getattr(frappe, "client_cache", None):
		frappe.client_cache.delete_value("server_script_map")
