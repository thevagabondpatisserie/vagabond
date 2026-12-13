"""Chế độ giờ làm của từng người (Theo lịch hoặc Giờ linh hoạt), mỗi dòng có ngày hiệu lực, chỉ thêm."""
import frappe
from frappe.model.document import Document


class VagabondCheDoGioLam(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua mã của app để giữ đúng
		# quyền, khoá và lịch sử.
		if not self.flags.get("vgb_cdg"):
			frappe.throw("Chế độ giờ làm chỉ đặt trên app, mục Nhân sự.")
