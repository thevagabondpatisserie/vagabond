"""v930: tin Zalo đơn event cho bếp (don_event.py) tới nhóm đang nhận tin đơn thiết kế riêng đã cọc.
Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã tích mã gom v4_bep thì đã nhận (mã gom gồm
cả tin mới). Nhóm để trống Tin nhận đang nhận mọi tin, không đổi. Chạy lại không đổi gì."""
import frappe

TIN_MOI = ("bep_event",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v930 tích tin đơn event")
		return 0
