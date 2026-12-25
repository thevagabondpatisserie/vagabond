"""v1053: tin Zalo nhà cung cấp giao dư và hoá đơn lệch hàng đã nhận (nhan_du.py,
lech_phieu_giao.py, anh Việt chọn 25/12/2026) tới nhóm đang nhận tin cùng bộ phận. Một nguồn:
kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm để trống Tin nhận đang nhận mọi tin, không đổi. Chạy lại
không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

TIN_MOI = ("tm_hang_giao_du", "tm_lech_phieu_giao", "kho_tra_hang_du")


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1053 tích tin hàng giao dư")
		return 0
