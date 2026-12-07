"""v732 Phiếu Đề xuất món mới (anh Việt 07/12/2026). Mọi việc lưu đi qua
vagabond/de_xuat_mon.py (màn Đề xuất món mới trên app); form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondDeXuatMon(Document):
	def validate(self):
		# Sửa thẳng trên Desk hay qua API là đi vòng qua kiểm vai, kiểm nhóm món
		# và kiểm trạng thái của màn. Chỉ de_xuat_mon.py được lưu.
		if not self.flags.get("vgb_de_xuat_mon"):
			frappe.throw("Chỉ sửa trên màn Đề xuất món mới của app. Form này chỉ để xem.", frappe.PermissionError)

	def on_trash(self):
		if not frappe.flags.get("vgb_xoa_de_xuat_mon"):
			frappe.throw("Phiếu đề xuất không xoá được; bấm Huỷ đề xuất trên app.", frappe.PermissionError)
