"""v1381 (anh Việt 01/01/2027: "Em hãy tắt hết mấy cái tin này đi chứ nó nhiều tin rối quá"): nhóm Zalo
thôi nhận nhật ký kho, kế toán, bếp, thu mua 22:00; tin còn ở chuông app. Một nguồn:
kenh_zalo.rut_nhat_ky_khoi_nhom, tin_gop.NHAT_KY. Chạy lại không đổi gì. Không commit giữa lượt cập nhật site."""
import frappe


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.rut_nhat_ky_khoi_nhom()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1381 tắt nhật ký ở nhóm Zalo")
		return 0, 0
