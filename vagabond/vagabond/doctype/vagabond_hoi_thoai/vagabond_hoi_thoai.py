"""Hội thoại của khách trên Facebook, Instagram, Zalo OA, WhatsApp (Chat tư vấn khách) (v729)."""
from frappe.model.document import Document

from vagabond import chat_rieng


class VagabondHoiThoai(Document):
	def validate(self):
		chat_rieng.giu_hoi_thoai(self)
