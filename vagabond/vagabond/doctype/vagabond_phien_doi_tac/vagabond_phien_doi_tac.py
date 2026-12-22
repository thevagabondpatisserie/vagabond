"""Mã đăng nhập và phiên của trang nhân sự cho Phòng Nhân sự (v944). Chỉ lưu bản băm."""
import frappe
from frappe.model.document import Document


class VagabondPhienDoiTac(Document):
	def validate(self):
		# Có thông tin cá nhân: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_doi_tac"):
			frappe.throw("Phiên đăng nhập chỉ do máy ghi.")
