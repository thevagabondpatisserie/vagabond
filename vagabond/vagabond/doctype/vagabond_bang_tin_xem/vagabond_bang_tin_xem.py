"""App tự ghi khi nhân viên đọc, làm xong hay hỏi lại. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondBangTinXem(Document):
	def validate(self):
		if not self.flags.get("vgb_bang_tin"):
			frappe.throw("Phần này app tự ghi từ Bảng thông báo.", frappe.PermissionError)
