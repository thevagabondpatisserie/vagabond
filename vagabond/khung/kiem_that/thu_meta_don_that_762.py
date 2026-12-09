"""v762 Gửi đơn thật về Meta: câu SQL và ô mới chạy đúng trên MariaDB thật.

Tầng khung đã chốt phép chọn nguồn, gói sự kiện, thử lại, che token với frappe
giả. Ca này chứng minh trên site: ô vgb_meta_mua_luc có thật trên Sales Invoice,
hai công tắc có trong Cài đặt, câu đọc hoá đơn dưới khoá và câu đếm máy đặt hộ
chạy được trên bảng thật. Không gửi gì ra Meta (gui_su_kien bị thay), không đọc
hay sửa hoá đơn thật: tên hoá đơn, cookie là chuỗi riêng của ca.
"""

from unittest.mock import patch

import frappe

from vagabond import don_web, meta_don_that
from vagabond.khung.kiem_that.nen import ca, dung, la


@ca("v762 site: ô giờ đã báo Meta có trên hoá đơn, hai công tắc có trong Cài đặt")
def _():
	dung("cột vgb_meta_mua_luc", frappe.db.has_column("Sales Invoice", "vgb_meta_mua_luc"))
	m = frappe.get_meta("Vagabond Settings")
	dung("công tắc đơn chat", m.has_field("meta_don_that_chat"))
	dung("công tắc đơn quầy", m.has_field("meta_don_that_quay"))


@ca("v762 site: đọc hoá đơn dưới khoá, tìm đơn web, đếm máy đặt hộ chạy trên bảng thật; hoá đơn không có thì không gửi")
def _():
	ten = "KT762-" + frappe.generate_hash(length=10)
	gui = []
	co = frappe.flags.vagabond_kiem_that
	with patch.object(meta_don_that, "gui_su_kien", lambda ev: gui.append(ev) or (True, "")):
		frappe.flags.vagabond_kiem_that = False
		try:
			meta_don_that.gui(ten, "chat")
		finally:
			frappe.flags.vagabond_kiem_that = co
	la("không gửi gì", gui, [])
	doc = frappe._dict(name=ten, custom_pancake_id=ten, custom_pancake_display_id="")
	la("không có đơn web", meta_don_that._co_don_web(doc), False)
	fbp = "fb.1.1765000000000." + str(abs(hash(ten)) % 10 ** 10)
	la("cookie mới chưa đặt cho ai", don_web._so_khach_cung_may(ten, fbp, None, "0900000762"), 0)
	la("khách không có thì rỗng", meta_don_that._sdt_email(ten), ("", ""))


@ca("v762 site: nhật ký đổi ngân sách chỉ hệ thống ghi được; khoá get_lock dùng cho nút Áp dụng chạy trên MariaDB; ô mã sửa có trong Cài đặt")
def _():
	from vagabond import quang_cao_meta_gio as G

	dung("ô mã sửa", frappe.get_meta("Vagabond Settings").has_field("meta_ads_ma_sua"))
	ma = "KT762-" + frappe.generate_hash(length=8)
	try:
		frappe.get_doc(dict(doctype=G.DT_NK, loai="Bỏ qua", ma_goi_y=ma, ket_qua="Đã ghi")).insert(ignore_permissions=True)
		dung("ghi tay bị chặn", False)
	except frappe.PermissionError:
		pass
	ten = G._ghi_nk(loai="Bỏ qua", ma_goi_y=ma, ten_chien_dich="Gợi ý giả của ca", ket_qua="Đã ghi")
	la("ghi được qua hệ thống", frappe.db.get_value(G.DT_NK, ten, ["loai", "nguoi"]), ("Bỏ qua", frappe.session.user))
	la("đọc lại trạng thái gợi ý", (G._trang_thai_goi_y([ma]).get(ma) or {}).get("loai"), "Bỏ qua")
	khoa = "vgb_qc_ns_" + ma
	la("lấy khoá", int(frappe.db.sql("select get_lock(%s, 1)", (khoa,))[0][0]), 1)
	la("nhả khoá", int(frappe.db.sql("select release_lock(%s)", (khoa,))[0][0]), 1)
