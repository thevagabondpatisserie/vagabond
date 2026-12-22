"""Lịch sử sửa hồ sơ nhân sự (v944, lich_su_ns.py): từng mục đổi từ gì sang gì, ai đổi, lúc nào."""
import frappe
from frappe.model.document import Document


class VagabondLichSuNS(Document):
	def validate(self):
		# Có thông tin cá nhân: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_lich_su"):
			frappe.throw("Lịch sử hồ sơ nhân sự chỉ ghi từ app, không sửa tay.")

	def on_trash(self):
		if not self.flags.get("vgb_lich_su"):
			frappe.throw("Lịch sử hồ sơ nhân sự không xoá được.")
