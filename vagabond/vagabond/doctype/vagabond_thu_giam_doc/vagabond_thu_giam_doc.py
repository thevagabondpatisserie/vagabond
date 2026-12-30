"""v1213 Thư của giám đốc: luật khoá và mọi thao tác ở vagabond/thu_gd.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondThuGiamDoc(Document):
	def validate(self):
		if not self.flags.get("vgb_thu_gd"):
			frappe.throw("Phần Thư của giám đốc chỉ sửa ở màn Hôm nay của giám đốc.", frappe.PermissionError)
