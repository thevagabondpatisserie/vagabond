"""v1020: kịch bản phát hành ghi ký hiệu của đúng tờ đã gửi (1C26... hay 1C27...).

Khác các bản vá trước: kịch bản trên site lạ thì GHI NHẬT KÝ rồi đi tiếp, không
làm ngã cả lượt cập nhật. Thuế và ký hiệu gửi đi đã do minvoice_an_toan.chuan_goi
quyết ở mã Python; kịch bản cũ chỉ ghi nhầm năm vào ô ký hiệu trên đơn.
"""
import frappe


def execute():
	from vagabond.minvoice_kich_ban import dong_bo

	frappe.db.savepoint("minvoice_v1020")
	try:
		dong_bo()
	except Exception:
		loi = frappe.get_traceback()
		frappe.db.rollback(save_point="minvoice_v1020")
		frappe.clear_messages()
		frappe.log_error(loi, "minvoice_v1020: chua cap nhat duoc kich ban phat hanh")
