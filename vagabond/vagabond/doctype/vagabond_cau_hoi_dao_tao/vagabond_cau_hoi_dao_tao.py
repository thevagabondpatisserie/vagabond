"""Câu hỏi Pâtisserie University (v888). Kiểm một nơi: vagabond/dao_tao.py kiem_cau."""
import frappe
from frappe.model.document import Document


class VagabondCauHoiDaoTao(Document):
	def validate(self):
		from vagabond import dao_tao
		loi = dao_tao.kiem_cau(self.as_dict())
		if loi:
			frappe.throw(loi)
		self.dap_an = str(self.dap_an).strip().lower()
