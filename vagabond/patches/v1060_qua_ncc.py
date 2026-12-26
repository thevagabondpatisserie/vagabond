"""v1060 (anh Việt chọn 25/12/2026): dựng chương trình Quà nhà cung cấp đăng nhập lần đầu, để TẮT. Kế toán chốt cách
xuất hoá đơn rồi bật ở màn Khuyến mãi. Có sẵn thì không đụng. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond.cong_ncc_muc import dam_bao_ctkm

		return dam_bao_ctkm()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1060 dựng chương trình quà nhà cung cấp")
		return False
