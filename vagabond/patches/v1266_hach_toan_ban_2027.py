"""Anh Việt chọn "Cố cả hai trước 1/1" (30/12/2026): từ 01/01/2027 tách doanh thu 5112, 5113 và ghi phải thu theo kênh.

Chỉ điền ô ngày còn trống: kế toán đã đặt ngày khác thì giữ nguyên. Hoá đơn trước ngày
đó không đổi. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

SETTINGS = "Vagabond Settings"
TU_NGAY = "2027-01-01"


def execute():
	try:
		from vagabond.hach_toan_ban import O_DT_TU, O_PT_TU

		co = dict(frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in (%s, %s)",
			(SETTINGS, O_DT_TU, O_PT_TU)))
		dat = [o for o in (O_DT_TU, O_PT_TU) if not co.get(o)]
		for o in dat:
			frappe.db.set_single_value(SETTINGS, o, TU_NGAY)
		return len(dat)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1266 hạch toán bán hàng 2027")
		return 0
