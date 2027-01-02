"""Quà đăng nhập Cổng nhà cung cấp lần đầu (v1060). Mỗi mã số thuế một mã, khoá duy nhất theo chương trình và mã số thuế."""
import frappe
from frappe.model.document import Document


class VagabondQuaNCC(Document):
	def validate(self):
		if not self.flags.get("vgb_cong_ncc"):
			frappe.throw("Quà của nhà cung cấp chỉ do app phát.")
