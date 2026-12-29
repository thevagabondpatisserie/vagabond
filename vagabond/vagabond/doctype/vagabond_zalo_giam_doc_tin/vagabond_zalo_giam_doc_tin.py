"""v1191 Zalo của giám đốc: luật khoá và mọi thao tác ở vagabond/zalo_gd.py. Không sửa tay."""

import frappe
from frappe.model.document import Document


class VagabondZaloGiamDocTin(Document):
	def validate(self):
		if not self.flags.get("vgb_zalo_gd"):
			frappe.throw("Phần Zalo của giám đốc chỉ sửa ở màn Hôm nay của giám đốc.", frappe.PermissionError)
