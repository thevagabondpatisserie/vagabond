"""v838 (anh Việt 16/12/2026): hàng tặng phải được quản lý duyệt tại quầy trước khi giao. Đơn tặng
nháp lập trước bản này đã giao hàng từ trước nên đánh dấu Không cần quản lý
(hang_tang.danh_dau_don_cu); giám đốc vẫn duyệt khi ghi sổ. Chỉ đụng nháp, chạy lại không đổi gì.
Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond import hang_tang

		return hang_tang.danh_dau_don_cu()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v838 đánh dấu đơn tặng cũ không cần quản lý")
		return 0
