"""v1390 (anh Việt 02/01/2027): áp chuẩn chung bảo quản, hạn dùng, dị ứng cho mọi bánh đang bán chưa ai khai.
Một nguồn: chuan_bao_quan.ap. Món người đã tự chọn giữ nguyên; chạy lại không đổi gì. Không commit giữa lượt cập nhật site."""
import frappe


def execute(ma=None):
	try:
		from vagabond import chuan_bao_quan

		return chuan_bao_quan.ap(ma)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1390 chuẩn bảo quản")
		return 0
