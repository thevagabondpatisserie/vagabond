"""Lượt trả lời Pâtisserie University (v896). Mọi thao tác đi qua vagabond/dao_tao.py."""
import frappe
from frappe.model.document import Document


class VagabondDaoTaoLuot(Document):
	def validate(self):
		# Ghi thẳng trên Desk hay nhập hàng loạt sẽ làm sai chuỗi ngày: chỉ app được ghi.
		if not self.flags.get("vgb_dt"):
			frappe.throw("Lượt trả lời chỉ ghi trên app: Nhân sự, Chấm công, Pâtisserie University.")
