"""Vagabond Atelier App (#825): cấu hình app cá nhân. Mọi đường ghi đi qua vagabond/atelier.py."""
import frappe
from frappe.model.document import Document


class VagabondAtelierApp(Document):
	def validate(self):
		# Cấu hình phải qua atelier_core.kiem_cau_hinh và kiểm quyền chủ app; ghi tay trên Desk bỏ qua cả hai.
		if not self.flags.get("vgb_atelier"):
			frappe.throw("App cá nhân chỉ tạo và sửa trên app, phân hệ Thu mua, nhóm Vagabond Atelier.")
