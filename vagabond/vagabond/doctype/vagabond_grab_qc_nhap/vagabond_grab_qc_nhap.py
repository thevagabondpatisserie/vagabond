"""v830 #760 M06b: bản nháp phương án quảng cáo GrabFood. Do vagabond/grab_qc.py ghi; không sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondGrabQCNhap(Document):
	def validate(self):
		if not self.flags.get("vgb_grab_qc"):
			frappe.throw("Phương án quảng cáo GrabFood lập ở màn Lãi và quảng cáo Food App, không sửa tay. Muốn đổi thì lập bản mới.",
				frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_grab_qc"):
			frappe.throw("Không xoá phương án quảng cáo GrabFood: giữ đủ các bản để đối chiếu.", frappe.PermissionError)
