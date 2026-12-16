"""v838: tin Zalo của sổ Thiết bị và bảo trì (bao_tri.py) tới nhóm đang nhận tin cùng kiểu của
bộ phận đó: tin sáng Kho theo "Tồn âm trên máy", máy hỏng của Kho theo "Nhận hàng không được vì
kho xuất chưa đủ hàng", của cửa hàng theo tin đơn giao, của bếp theo yêu cầu sản xuất mới, Ban
giám đốc theo kiểm kê chờ duyệt quá lâu. Một nguồn: kenh_zalo.TIN_MOC, tich_theo_moc. Nhóm đã
đổi sang mã gom thì tích mã gom (C7, V11 đã có thì thôi). Nhóm để trống Tin nhận đang nhận mọi
tin, không đổi. Chạy lại không đổi gì. Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

TIN_MOI = ("kho_bao_tri_sang", "kho_bao_tri", "bh_bao_tri", "bep_bao_tri", "bgd_bao_tri_qua_han")


def execute():
	try:
		from vagabond import kenh_zalo

		return kenh_zalo.tich_theo_moc(TIN_MOI)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v838 tích tin bảo trì thiết bị")
		return 0
