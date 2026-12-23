"""Link riêng của từng nhà cung cấp vào trang đối chiếu công nợ (v977). Không lưu link, chỉ lưu số lần đổi link."""
import frappe
from frappe.model.document import Document


class VagabondCongNCC(Document):
	def validate(self):
		# Số nợ và lời xác nhận của nhà cung cấp: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_doi_chieu"):
			frappe.throw("Link của nhà cung cấp chỉ do app ghi, ở màn Công nợ phải trả.")
