"""v1251 Giấy bếp lấy từ nhóm Zalo: mọi thao tác ở vagabond/giay_bep_zalo.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondGiayBep(Document):
	def validate(self):
		if not self.flags.get("vgb_giay_bep"):
			frappe.throw("Giấy bếp do hệ thống lấy từ nhóm Zalo. Xem và ghi số ở màn Kiểm bánh.", frappe.PermissionError)
