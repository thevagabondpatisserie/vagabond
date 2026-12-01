"""Phiếu đánh giá thử việc (nhân sự đợt 1c). Mọi thao tác đi qua vagabond/thu_viec.py.
Có lương nên chỉ quản trị hệ thống đọc được trên Desk."""
import frappe
from frappe.model.document import Document


class VagabondDanhGiaThuViec(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua thu_viec.py để giữ đúng
		# bước chấm, duyệt, gửi Phòng Nhân sự và quyền xem lương.
		if not self.flags.get("vgb_thu_viec"):
			frappe.throw("Đánh giá thử việc chỉ sửa trên app: Việc cần làm hoặc Nhân sự, Nhân viên.")
