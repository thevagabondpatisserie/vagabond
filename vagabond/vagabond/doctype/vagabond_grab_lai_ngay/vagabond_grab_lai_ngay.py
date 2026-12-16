"""v829 #760 M06a: số GrabFood một cửa hàng một ngày. Do vagabond/grab_lai.py ghi; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondGrabLaiNgay(Document):
	def validate(self):
		if not self.flags.get("vgb_grab_lai"):
			frappe.throw("Số lãi GrabFood do hệ thống tính từ báo cáo Grab, không sửa tay.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_grab_lai"):
			frappe.throw("Không xoá được số lãi GrabFood; máy tự tính lại mỗi giờ.", frappe.PermissionError)
