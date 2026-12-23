"""v956 Quán đang chào bánh sỉ. Mọi việc lưu đi qua vagabond/tim_khach_si.py (màn Tìm khách sỉ trên app);
form Desk chỉ để xem."""

import frappe
from frappe.model.document import Document


class VagabondTimKhachSi(Document):
	def validate(self):
		if not self.flags.get("vgb_tim_khach_si"):
			frappe.throw("Chỉ sửa trên màn Tìm khách sỉ của app. Form này chỉ để xem.", frappe.PermissionError)
