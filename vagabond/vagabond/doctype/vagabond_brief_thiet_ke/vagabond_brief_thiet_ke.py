"""v949 Brief thiết kế (anh Việt 22/12/2026). Mọi việc lưu đi qua vagabond/brief_thiet_ke.py
(màn Brief thiết kế trên app); form Desk chỉ để xem. Designer không mang vai nào ở đây:
được chia sẻ quyền đọc đúng brief giao cho mình."""

import frappe
from frappe.model.document import Document


class VagabondBriefThietKe(Document):
	def validate(self):
		if not self.flags.get("vgb_brief"):
			frappe.throw("Chỉ sửa trên màn Brief thiết kế của app. Form này chỉ để xem.", frappe.PermissionError)

	def on_trash(self):
		if not frappe.flags.get("vgb_xoa_brief"):
			frappe.throw("Brief không xoá được; bấm Huỷ brief trên app.", frappe.PermissionError)
