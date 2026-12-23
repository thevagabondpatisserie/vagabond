"""v954 Ý tưởng bài viết Marketing tự lưu. Lưu, bỏ đi qua vagabond/y_tuong_marketing.py; form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondYTuongMKT(Document):
	def validate(self):
		if not self.flags.get("vgb_y_tuong"):
			frappe.throw("Chỉ sửa trên màn Kế hoạch marketing, mục Ý tưởng của app. Form này chỉ để xem.", frappe.PermissionError)
