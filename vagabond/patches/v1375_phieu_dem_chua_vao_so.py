"""v1375: phiếu đếm ghi "Đã ghi sổ" trong khi phiếu điều chỉnh còn nháp (việc nộp chạy nền bị hỏng) thì trả về Chờ duyệt.
Không đụng phiếu điều chỉnh đã nộp. Chạy lại không đổi gì thêm."""


def execute(chi_phieu=None):
	import frappe

	from vagabond import kiem_ke

	if frappe.db.exists("DocType", "Phieu Kiem Ke"):
		kiem_ke.tra_phieu_chua_vao_so(chi_phieu)
