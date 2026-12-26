"""v1071 (anh Việt chọn 26/12/2026 "Rút 6 loại, giữ đơn web"): nhóm Zalo nội bộ thôi nhận tin bàn
đã chuyển khoản, đặt bàn đã xác nhận, đã huỷ; kẹt ghi sổ và đơn chưa ghi sổ chỉ nhóm Kế toán nhận.
Một nguồn: kenh_zalo.rut_tin_khoi_nhom, tin_gop.RUT_KHOI_NHOM, CHI_KE_TOAN. Nhóm để trống Tin nhận
không đổi. Chạy lại không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.rut_tin_khoi_nhom()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1071 rút tin khỏi nhóm Zalo")
		return 0
