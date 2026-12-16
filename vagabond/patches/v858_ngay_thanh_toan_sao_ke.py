"""v858 (anh Việt chọn 16/12/2026): hồ sơ APP Đã thanh toán trước bản này mang ngày bấm ghi nhận
thay vì ngày tiền ra trên sao kê. Bản vá đưa ô Ngày thanh toán của hồ sơ về ngày dòng sao kê đã nối
(tu_ghi_nhan_app.sua_ngay_thanh_toan_cu). Không đụng phiếu chi, bút toán, sổ cái. Chạy lại không đổi
gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe


def execute():
	try:
		from vagabond import tu_ghi_nhan_app

		return len(tu_ghi_nhan_app.sua_ngay_thanh_toan_cu())
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v858 sửa ngày thanh toán hồ sơ APP theo sao kê")
		return 0
