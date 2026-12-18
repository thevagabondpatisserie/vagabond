"""Vagabond Atelier Nhat Ky (#825): nhật ký xem trước, lưu, mở, cảnh báo, từ chối. Chỉ vagabond/atelier.py ghi."""
import frappe
from frappe.model.document import Document


class VagabondAtelierNhatKy(Document):
	def validate(self):
		if not self.flags.get("vgb_atelier"):
			frappe.throw("Nhật ký Atelier do hệ thống ghi, không ghi tay.")
