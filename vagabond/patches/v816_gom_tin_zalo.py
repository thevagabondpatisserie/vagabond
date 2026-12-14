"""v816: đổi ô Tin nhận của các nhóm Zalo từ 138 mã tin cũ sang 34 loại tin gom
(kenh_zalo.TIN_GOP, anh Việt duyệt kế hoạch 14/12/2026). Nhóm đang nhận tin nào vẫn
nhận tin đó, dưới tên loại gom. Nhóm để trống Tin nhận đang nhận mọi tin, không đổi.
Chạy lại không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.doi_sang_tin_gop()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v816 đổi Tin nhận sang loại tin gom")
		return 0
