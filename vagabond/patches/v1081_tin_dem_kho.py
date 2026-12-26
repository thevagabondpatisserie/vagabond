"""v1081: tin kiểm kê sáng của Kho tổng 307 (anh Việt 26/12/2026) tới nhóm đang nhận tin việc
kho đầu ngày. Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm để trống Tin nhận đang nhận mọi
tin, không đổi. Chạy lại không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

TIN_MOI = ("kho_kiem_ke_sang",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1081 tích tin kiểm kê Kho tổng")
		return 0
