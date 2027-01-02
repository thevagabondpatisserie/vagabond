"""v1122: kịch bản nạp thông tin xuất hoá đơn thôi hỏi Pancake về đơn mã VGB.

Từ 27/12/2026 đơn mới nằm trong ERP. Kịch bản cũ tìm mã VGB trên Pancake, không thấy thì
báo lỗi, nên hoá đơn không ghi sổ và không phát hành được. Bản vá chỉ đổi kịch bản, không
sửa hoá đơn nào. Kịch bản trên site lạ thì ghi nhật ký rồi đi tiếp, không làm ngã lượt cập nhật.
"""
import frappe


def execute():
	from vagabond.minvoice_kich_ban import dong_bo

	frappe.db.savepoint("minvoice_v1122")
	try:
		dong_bo()
	except Exception:
		loi = frappe.get_traceback()
		frappe.db.rollback(save_point="minvoice_v1122")
		frappe.clear_messages()
		frappe.log_error(loi, "minvoice_v1122: chua cap nhat duoc kich ban nap")
