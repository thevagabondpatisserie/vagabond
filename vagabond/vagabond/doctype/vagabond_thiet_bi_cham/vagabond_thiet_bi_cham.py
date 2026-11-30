"""Thiết bị chấm công đã đăng ký của một nhân viên."""
import frappe
from frappe.model.document import Document


class VagabondThietBiCham(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua mã của app để giữ đúng
		# quyền, khoá và cách tính công.
		if not self.flags.get("vgb_cc_tb"):
			frappe.throw("Chấm công, lịch làm việc và yêu cầu nhân sự chỉ sửa trên app, mục Nhân sự.")
