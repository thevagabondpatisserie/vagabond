"""Mọi thao tác đi qua app. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondThuongGiay(Document):
	def validate(self):
		if not self.flags.get("vgb_thuong_giay"):
			frappe.throw("Chỉnh ở nút Thưởng nộp giấy trên Bảng thông báo.", frappe.PermissionError)
