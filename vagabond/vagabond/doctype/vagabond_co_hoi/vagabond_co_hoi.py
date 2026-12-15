"""v818 #760 Cơ hội bán hàng máy tự tìm (màn Hôm nay). Do vagabond/co_hoi.py ghi; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondCoHoi(Document):
	def validate(self):
		if not self.flags.get("vgb_co_hoi"):
			frappe.throw("Cơ hội bán hàng do hệ thống ghi, đổi trạng thái ở màn Hôm nay trong app.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_co_hoi"):
			frappe.throw("Không xoá được cơ hội bán hàng, bấm Bỏ qua ở màn Hôm nay.", frappe.PermissionError)
