"""Một lần đối chiếu công nợ với một nhà cung cấp trong một kỳ (v977)."""
import frappe
from frappe.model.document import Document


class VagabondDoiChieuNCC(Document):
	def validate(self):
		# Số nợ và lời xác nhận của nhà cung cấp: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_doi_chieu"):
			frappe.throw("Biên bản đối chiếu chỉ do app ghi, ở màn Công nợ phải trả.")
