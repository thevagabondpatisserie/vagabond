"""v822 Một lần máy gọi AI: việc gì, mô hình nào, bao nhiêu token, bao nhiêu USD.

Do vagabond/chi_phi_ai.py ghi sau mỗi lần gọi; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondChiPhiAI(Document):
	def validate(self):
		if not self.flags.get("vgb_chi_phi_ai"):
			frappe.throw("Chi phí AI do hệ thống ghi sau mỗi lần gọi AI, không sửa tay.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_chi_phi_ai"):
			frappe.throw("Không xoá được dòng chi phí AI.", frappe.PermissionError)
