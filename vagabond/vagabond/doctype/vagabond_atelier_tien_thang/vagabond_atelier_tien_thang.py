"""Vagabond Atelier Tien Thang (v917, #825 đợt 2): một dòng mỗi tháng làm khoá chung khi giữ tiền App AI. Chỉ vagabond/atelier_ai.py ghi."""
import frappe
from frappe.model.document import Document


class VagabondAtelierTienThang(Document):
	def validate(self):
		if not self.flags.get("vgb_atelier"):
			frappe.throw("Bản ghi App AI do hệ thống ghi, không ghi tay.")
