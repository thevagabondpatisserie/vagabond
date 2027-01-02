"""v1262 (anh Việt "Làm đi" 30/12/2026): đơn tặng ghi từ 01/01/2027 tự trừ kho, giá mua vào 64181.

Chỉ bật khi cả ô bật lẫn ô ngày còn trống: kế toán đã tự bật hay tự đặt ngày thì giữ nguyên. Đơn ghi trước
ngày đó không đổi. Đọc tabSingles bằng SQL, không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

SETTINGS = "Vagabond Settings"
TU_NGAY = "2027-01-01"


def execute():
	try:
		from vagabond.hang_tang_kho import O_BAT, O_TU

		co = dict(frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in (%s, %s)",
			(SETTINGS, O_BAT, O_TU)))
		if str(co.get(O_BAT) or "0") != "0" or co.get(O_TU):
			return 0
		# Đặt ngày trước, bật sau: không có lúc nào ô bật mở mà ô ngày trống (trống là áp ngay).
		frappe.db.set_single_value(SETTINGS, O_TU, TU_NGAY)
		frappe.db.set_single_value(SETTINGS, O_BAT, 1)
		return 1
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1262 bật hàng tặng tự xuất kho")
		return 0
