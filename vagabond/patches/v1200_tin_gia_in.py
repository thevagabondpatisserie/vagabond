"""v1200: tin báo giá in chờ duyệt (dat_in.py) tới nhóm đang nhận tin yêu cầu mua hàng.
Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã tích mã gom v14_tm hay để trống
Tin nhận thì đã nhận. Chạy lại không đổi gì."""
import frappe

TIN_MOI = ("tm_gia_in",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1200 tích tin báo giá in")
		return 0
