"""v956: tin quán sỉ tới hẹn (tim_khach_si.py) tới nhóm đang nhận tin bài đăng.
Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã tích mã gom v21_mkt hay để trống
Tin nhận thì đã nhận. Chạy lại không đổi gì."""
import frappe

TIN_MOI = ("mkt_khach_si_hen",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v956 tích tin khách sỉ tới hẹn")
		return 0
