"""v727: nhóm Zalo đang nhận tin "Đơn giao của quầy đã trả tiền, chờ xác nhận"
(bh_weborder_moi) được tích thêm tin "Tài xế GreenSM huỷ đơn giao của quầy"
(bh_weborder_tx_huy). Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm để trống
Tin nhận đang nhận mọi tin, không đổi. Chạy lại không đổi gì. Không commit giữa
lượt cập nhật site (luật bản vá)."""
import frappe

TIN_MOI = ("bh_weborder_tx_huy",)


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v727 tích tin tài xế GreenSM huỷ")
		return 0
