"""v1257 (anh Việt chọn 30/12/2026 "40% giá trước thuế"): đặt sẵn mức giá vốn tối đa trên giá sỉ
để màn Giá hợp đồng sỉ ghi được Nên duyệt ngay sau khi cập nhật.

Chỉ đặt khi ô chưa có số; giám đốc đã tự đặt số khác thì giữ. Đọc tabSingles bằng SQL, không
commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

SETTINGS = "Vagabond Settings"


def execute():
	try:
		from vagabond.gia_si import NGUONG_DAT_SAN, TRUONG_NGUONG

		r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (SETTINGS, TRUONG_NGUONG))
		if r and float(r[0][0] or 0):
			return 0
		frappe.db.set_single_value(SETTINGS, TRUONG_NGUONG, NGUONG_DAT_SAN)
		return 1
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v1257 đặt mức giá vốn tối đa trên giá sỉ")
		return 0
