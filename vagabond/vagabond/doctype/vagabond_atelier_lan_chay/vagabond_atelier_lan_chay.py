"""Vagabond Atelier Lan Chay (v917, #825 đợt 2): mỗi lần chạy một App AI, tiền giữ và tiền thật, kết quả nháp. Chỉ vagabond/atelier_ai.py ghi."""
import frappe
from frappe.model.document import Document


class VagabondAtelierLanChay(Document):
	def validate(self):
		if not self.flags.get("vgb_atelier"):
			frappe.throw("Bản ghi App AI do hệ thống ghi, không ghi tay.")
