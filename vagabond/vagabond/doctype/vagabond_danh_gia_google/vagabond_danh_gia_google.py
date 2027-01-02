"""v1127 Đánh giá của khách trên Google. Do vagabond/danh_gia_google.py ghi; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondDanhGiaGoogle(Document):
	def validate(self):
		if not self.flags.get("vgb_danh_gia"):
			frappe.throw("Đánh giá Google do hệ thống đọc về, trả lời ở màn Đánh giá Google trong app.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_danh_gia"):
			frappe.throw("Không xoá được đánh giá Google ở đây.", frappe.PermissionError)
