"""Nhà cung cấp trả lời một đơn mua trên Cổng nhà cung cấp (v1060). Đơn mua không đổi tới khi Thu mua đồng ý."""
import frappe
from frappe.model.document import Document


class VagabondTraLoiDonMua(Document):
	def validate(self):
		if not self.flags.get("vgb_cong_ncc"):
			frappe.throw("Câu trả lời của nhà cung cấp chỉ do app ghi, ở màn Đơn mua hàng.")
