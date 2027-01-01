"""Lần cân bán thành phẩm: mọi thao tác ở vagabond/can_ba_lan.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondLanCan(Document):
	def validate(self):
		if not self.flags.get("vgb_lan_can"):
			frappe.throw("Lần cân do hệ thống ghi. Xem ở In giấy cho bếp, Tiến độ cân 3 lần.", frappe.PermissionError)
