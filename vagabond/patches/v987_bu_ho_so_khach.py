"""v987: tạo bù hồ sơ khách cho các số đã để lại mà chưa có hồ sơ.

Đo trên site 23/12/2026: 48 số đã xác minh trên trang thành viên và 429 số trên
hoá đơn quầy (Tại chỗ, Mang về) không có hồ sơ, nên quầy nhập số không ra khách.
Anh Việt chọn tạo bù cả hai nhóm (23/12/2026).

Chỉ tạo hồ sơ khách mới. Không sửa hoá đơn cũ, không cộng điểm lùi. Chạy trong
hàng đợi nền sau khi migrate xong để migrate không chờ."""


def execute():
	import frappe

	if not frappe.db.table_exists("Vagabond Phien Khach"):
		return
	frappe.enqueue("vagabond.thanh_vien.bu_ho_so", queue="long", timeout=3000,
		job_id="vgb_bu_ho_so_v987", deduplicate=True, enqueue_after_commit=True)
