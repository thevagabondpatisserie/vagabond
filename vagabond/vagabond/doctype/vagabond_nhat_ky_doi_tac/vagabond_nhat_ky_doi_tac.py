"""Nhật ký xem và tải của tài khoản Phòng Nhân sự trên trang nhân sự (v944)."""
import frappe
from frappe.model.document import Document


class VagabondNhatKyDoiTac(Document):
	def validate(self):
		# Có thông tin cá nhân: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_doi_tac"):
			frappe.throw("Nhật ký chỉ do máy ghi.")

	def on_trash(self):
		if not self.flags.get("vgb_doi_tac"):
			frappe.throw("Nhật ký xem trang nhân sự không xoá được.")
