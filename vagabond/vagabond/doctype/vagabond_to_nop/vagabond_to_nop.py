"""Mọi thao tác đi qua app. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondToNop(Document):
	def validate(self):
		if not self.flags.get("vgb_to_nop"):
			frappe.throw("Tờ giấy bếp phải nộp do hệ thống ghi. Xem ở Bảng thông báo trên app.", frappe.PermissionError)
