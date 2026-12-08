"""Một việc của ca (Công việc, v751): việc cấu hình Giao việc tự động dựng cho một dòng lịch hoặc
một nhóm cùng ca, cùng điểm. Nhân viên đánh dấu Đã xong (kèm ảnh, video) hay Không làm được."""
import frappe
from frappe.model.document import Document


class VagabondViecCa(Document):
	def validate(self):
		# Mọi đường ghi phải đi qua cong_viec.py để giữ đúng khoá, quyền và cách tính điểm.
		if not self.flags.get("vgb_cv"):
			frappe.throw("Công việc của ca chỉ sửa trên app, mục Nhân sự > Công việc.")
