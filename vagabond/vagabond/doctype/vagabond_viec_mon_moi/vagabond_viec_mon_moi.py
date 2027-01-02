"""Việc mở bán món mới, app tự ghi từ vagabond/mon_moi.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondViecMonMoi(Document):
	def validate(self):
		if not self.flags.get("vgb_mon_moi"):
			frappe.throw("Phần này app tự ghi từ thẻ Món mới trên Bảng thông báo.", frappe.PermissionError)
