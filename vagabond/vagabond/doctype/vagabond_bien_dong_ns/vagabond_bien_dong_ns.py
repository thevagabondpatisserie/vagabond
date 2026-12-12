"""Phiếu biến động nhân sự (v794): báo nghỉ việc, đổi lương, chức vụ. Mọi thao tác đi qua
vagabond/bien_dong_ns.py. Có lương nên chỉ quản trị hệ thống đọc được trên Desk."""
import frappe
from frappe.model.document import Document


class VagabondBienDongNS(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua bien_dong_ns.py để giữ đúng
		# quyền đề xuất, bước duyệt của Kế toán hoặc giám đốc và lúc áp vào hồ sơ.
		if not self.flags.get("vgb_bien_dong"):
			frappe.throw("Phiếu biến động nhân sự chỉ sửa trên app: Nhân sự, Biến động nhân sự.")
