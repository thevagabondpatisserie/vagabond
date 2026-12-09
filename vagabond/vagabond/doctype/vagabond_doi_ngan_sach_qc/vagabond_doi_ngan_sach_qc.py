"""v762 Nhật ký nút Áp dụng, Đã chỉnh, Bỏ qua trên thẻ Gợi ý của màn Quảng cáo Meta.
Do vagabond/quang_cao_meta_gio.py ghi; không sửa, không xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondDoiNganSachQC(Document):
	def validate(self):
		if not self.flags.get("vgb_qc"):
			frappe.throw("Nhật ký đổi ngân sách quảng cáo do hệ thống ghi, không sửa tay được.", frappe.PermissionError)

	def on_trash(self):
		frappe.throw("Không xoá được nhật ký đổi ngân sách quảng cáo.", frappe.PermissionError)
