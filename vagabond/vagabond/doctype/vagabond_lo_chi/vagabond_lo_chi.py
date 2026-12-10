"""Lô chi công nợ nhà cung cấp trên MB (v780).

Mọi việc đổi trạng thái đi qua vagabond/lo_chi.py; form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondLoChi(Document):
	def validate(self):
		# Bản lô, lần duyệt và tệp đã xuất gắn với nhau: sửa thẳng trên Desk
		# hay qua API là đi vòng qua phép kiểm và bản. Chỉ lo_chi.py được lưu.
		if not self.flags.get("vgb_lo_chi"):
			frappe.throw(
				"Lô chi chỉ sửa trên màn Lô chi MB (kiểm lại, duyệt, xuất tệp). Form này chỉ để xem.",
				frappe.PermissionError,
			)
