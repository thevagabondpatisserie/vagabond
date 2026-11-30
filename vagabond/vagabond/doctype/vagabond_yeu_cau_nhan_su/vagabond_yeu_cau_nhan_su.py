"""Yêu cầu của nhân viên (nghỉ, đi muộn, về sớm, đổi ca, làm thay, bổ sung công) và các mục chờ duyệt chấm công."""
import frappe
from frappe.model.document import Document


class VagabondYeuCauNhanSu(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua mã của app để giữ đúng
		# quyền, khoá và cách tính công.
		if not self.flags.get("vgb_yc"):
			frappe.throw("Chấm công, lịch làm việc và yêu cầu nhân sự chỉ sửa trên app, mục Nhân sự.")
