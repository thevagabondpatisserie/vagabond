"""v823 (anh Việt 15/12/2026): Ca phát sinh tự chấm không cần duyệt nữa. Đơn Ca phát sinh còn chờ
duyệt từ trước thì ghi nhận luôn (yeu_cau_ns.tu_duyet_phat_sinh_dang_cho): bỏ qua tháng đã khoá kỳ và
dòng lịch đã huỷ. Chạy lại không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond import yeu_cau_ns

		return yeu_cau_ns.tu_duyet_phat_sinh_dang_cho()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v823 tự ghi nhận Ca phát sinh đang chờ duyệt")
		return 0
