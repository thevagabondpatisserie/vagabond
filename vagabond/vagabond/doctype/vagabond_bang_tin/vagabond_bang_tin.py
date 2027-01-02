"""Mọi thao tác đi qua app. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondBangTin(Document):
	def validate(self):
		if not self.flags.get("vgb_bang_tin"):
			frappe.throw("Ghim và gỡ tin ở Bảng thông báo trên app.", frappe.PermissionError)
