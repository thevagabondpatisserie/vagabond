"""v916 Ký hiệu viết tắt của Bếp (anh Việt 19/12/2026). Mọi việc lưu đi qua
vagabond/ky_hieu_bep.py (màn Ký hiệu viết tắt trong Đề xuất công thức); form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondKyHieuBep(Document):
	def validate(self):
		if not self.flags.get("vgb_ky_hieu"):
			frappe.throw("Chỉ sửa trên màn Ký hiệu viết tắt của app. Form này chỉ để xem.", frappe.PermissionError)

	def on_trash(self):
		frappe.throw("Ký hiệu không xoá; bấm Tắt trên màn Ký hiệu viết tắt.", frappe.PermissionError)
