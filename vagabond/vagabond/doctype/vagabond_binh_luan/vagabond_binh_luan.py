"""v1240 Bình luận mạng xã hội của khách. Do vagabond/binh_luan.py ghi; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondBinhLuan(Document):
	def validate(self):
		if not self.flags.get("vgb_binh_luan"):
			frappe.throw("Bình luận do hệ thống đọc về, trả lời ở màn Bình luận trong Madeleine.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_binh_luan"):
			frappe.throw("Không xoá được bình luận ở đây.", frappe.PermissionError)
