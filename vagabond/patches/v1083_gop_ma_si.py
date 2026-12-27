"""v1083: gộp mã bánh sỉ BAWS về mã bánh lẻ (anh Việt 27/12/2026). Việc làm ở gop_ma_si.ap_gop:
bật Anh Xa Ma Si, giá quán trả gần nhất thành giá hợp đồng đã duyệt trên mã lẻ, tắt mã sỉ không
còn đơn mở. Chạy lại không thêm gì. Không commit giữa lượt cập nhật site, không sửa chứng từ cũ."""
import frappe


def execute():
	try:
		from vagabond import gop_ma_si

		return gop_ma_si.ap_gop()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1083 gộp mã bánh sỉ")
		return None
