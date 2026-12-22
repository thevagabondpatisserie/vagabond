"""v957 Đợt giảm giá Food App. Mọi việc lưu đi qua vagabond/giam_gia_app.py (màn Giảm giá Food App);
form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondGiamGiaApp(Document):
	def validate(self):
		if not self.flags.get("vgb_giam_gia_app"):
			frappe.throw("Chỉ sửa trên màn Giảm giá Food App của app. Form này chỉ để xem.", frappe.PermissionError)
