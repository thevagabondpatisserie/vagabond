"""#793 Một sự cố của Sức khoẻ hệ thống, gộp theo nguồn, phạm vi, nguyên nhân.

Do vagabond/suc_khoe.py ghi trong lượt quét 15 phút; không tạo, sửa, xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondSuCoHeThong(Document):
	def validate(self):
		if not self.flags.get("vgb_suc_khoe"):
			frappe.throw("Sự cố hệ thống do máy kiểm nền ghi, không sửa tay.", frappe.PermissionError)

	def on_trash(self):
		if not self.flags.get("vgb_suc_khoe"):
			frappe.throw("Không xoá được sự cố hệ thống: lịch sử phải giữ.", frappe.PermissionError)
