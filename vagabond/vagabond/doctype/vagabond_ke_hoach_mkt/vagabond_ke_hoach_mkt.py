"""v954 Kế hoạch marketing (anh Việt 22/12/2026). Mọi việc lưu đi qua vagabond/ke_hoach_marketing.py
(màn Kế hoạch marketing trên app); form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondKeHoachMKT(Document):
	def validate(self):
		if not self.flags.get("vgb_ke_hoach"):
			frappe.throw("Chỉ sửa trên màn Kế hoạch marketing của app. Form này chỉ để xem.", frappe.PermissionError)

	def on_trash(self):
		if not frappe.flags.get("vgb_xoa_ke_hoach"):
			frappe.throw("Kế hoạch không xoá được; bấm Huỷ kế hoạch trên app.", frappe.PermissionError)
