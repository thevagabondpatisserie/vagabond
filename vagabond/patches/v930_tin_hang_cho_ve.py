"""v930: tin Zalo hàng đã đặt chưa về (don_mua_cho.py, anh Việt họp Kho 21/12/2026) tới nhóm đang
nhận tin cùng bộ phận: Thu mua theo "Yêu cầu mua hàng mới", Bếp theo "Yêu cầu sản xuất mới", cửa
hàng theo tin đơn giao của quầy. Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã đổi sang mã
gom thì tích mã gom (V14). Nhóm để trống Tin nhận đang nhận mọi tin, không đổi. Chạy lại không đổi
gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

TIN_MOI = ("tm_bo_phan_hoi_hang", "bep_hang_cho_ve", "bh_hang_cho_ve")


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v930 tích tin hàng đã đặt chưa về")
		return 0
