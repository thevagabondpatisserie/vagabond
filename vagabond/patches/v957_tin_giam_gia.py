"""v957: tin giảm giá Food App (giam_gia_app.py) tới nhóm đang nhận tin bài đăng, phiếu chi chờ duyệt.
Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã tích mã gom v21_mkt, v17_bgd hay để trống
Tin nhận thì đã nhận. Chạy lại không đổi gì."""
import frappe

TIN_MOI = ("mkt_giam_gia_app", "bgd_giam_gia_app")


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v957 tích tin giảm giá Food App")
		return 0
