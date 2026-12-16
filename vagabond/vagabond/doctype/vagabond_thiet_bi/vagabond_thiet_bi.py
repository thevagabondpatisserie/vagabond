"""Vagabond Thiet Bi (v838): mỗi tủ đông, tủ mát, máy lạnh một dòng. Mọi đường ghi đi qua vagabond/bao_tri.py."""
import frappe
from frappe.model.document import Document


class VagabondThietBi(Document):
	def validate(self):
		# Hạn vệ sinh và trạng thái máy tính từ nhật ký (bao_tri.trang_thai_may); ghi tay trên Desk
		# dễ bỏ qua kiểm ảnh, kiểm quyền, khoá dòng. Chỉ ghi qua app, màn Thiết bị và bảo trì.
		if not self.flags.get("vgb_bao_tri"):
			frappe.throw("Sổ thiết bị chỉ ghi trên app, màn Thiết bị và bảo trì.")
