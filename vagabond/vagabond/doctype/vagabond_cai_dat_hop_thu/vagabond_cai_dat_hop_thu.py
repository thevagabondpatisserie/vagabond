"""Cài đặt Chat tư vấn khách: kênh nhận và gửi tin, khoá Meta, chế độ trợ lý trả lời khách (v729)."""
from frappe.model.document import Document

from vagabond import chat_rieng


class VagabondCaiDatHopThu(Document):
	def validate(self):
		chat_rieng.giu_cai_dat(self)
