"""v1182: tin Zalo hoá đơn mua hết hiệu lực mà máy không tự huỷ được (hd_thay_the.py) tới nhóm
đang nhận tin cùng loại. Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Chạy lại không đổi gì."""
import frappe

TIN_MOI = ("kt_hd_mua_thay_the",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1182 tích tin hoá đơn mua hết hiệu lực")
		return 0
