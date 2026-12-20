"""v923 (anh Việt 20/12/2026 "đã bao nhiêu lần sửa rồi mà vẫn nuốt hết tiền"): bật Trần chi AI mỗi
ngày ở mức mặc định chi_phi_ai_thuan.TRAN_MAC_DINH USD trên site chưa từng đặt trần. 19-20/12 trần
vẫn tắt từ lúc có (v822) nên 20 USD nạp hết trong khoảng 30 giờ.

Chỉ bật khi trần đang tắt VÀ ô số chưa từng điền (chi_phi_ai_thuan.can_bat_mac_dinh); giám đốc đã
đặt số rồi tự tắt thì giữ. Chạy lại không đổi gì. Đọc tabSingles bằng SQL, không commit giữa lượt
cập nhật site (luật bản vá)."""
import frappe

SETTINGS = "Vagabond Settings"


def _o(ten):
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (SETTINGS, ten))
	return r[0][0] if r else None


def execute():
	try:
		from vagabond import chi_phi_ai_thuan as T

		if not T.can_bat_mac_dinh(_o("ai_tran_bat"), _o("ai_tran_usd_ngay")):
			return 0
		frappe.db.set_single_value(SETTINGS, "ai_tran_usd_ngay", T.TRAN_MAC_DINH)
		frappe.db.set_single_value(SETTINGS, "ai_tran_bat", 1)
		return 1
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v923 bật trần chi AI mặc định")
		return 0
