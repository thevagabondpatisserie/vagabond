"""Từng tin nhắn của một hội thoại trong Chat tư vấn khách: tin khách gửi, tin tiệm trả lời, câu trợ lý soạn, ghi chú nội bộ của Sales (v729)."""
from frappe.model.document import Document

from vagabond import chat_rieng


class VagabondTinNhan(Document):
	def before_insert(self):
		chat_rieng.dong_tin(self)

	def validate(self):
		chat_rieng.giu_tin(self)
