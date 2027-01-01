"""Tin Zalo nhà cung cấp: luật khoá và mọi thao tác ở vagabond/zalo_tm.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondZaloThuMuaChat(Document):
	def validate(self):
		if not self.flags.get("vgb_zalo_tm"):
			frappe.throw("Phần Zalo thu mua chỉ sửa ở màn Đơn mua hàng.", frappe.PermissionError)
