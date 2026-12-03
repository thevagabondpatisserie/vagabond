"""Mỗi lần bấm chấm công: ảnh, vị trí, địa chỉ mạng, thiết bị (để xem lại khi có khiếu nại)."""
import frappe
from frappe.model.document import Document


class VagabondLuotCham(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua mã của app để giữ đúng
		# quyền, khoá và cách tính công.
		if not self.flags.get("vgb_cc_luot"):
			frappe.throw("Chấm công, lịch làm việc và yêu cầu nhân sự chỉ sửa trên app, mục Nhân sự.")
