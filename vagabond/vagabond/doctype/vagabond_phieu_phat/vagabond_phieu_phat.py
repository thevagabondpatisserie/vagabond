"""Phiếu phạt nhân sự (v1273): chỉ ghi lỗi, không có ô tiền, không trừ phép. Mọi thao tác đi qua
vagabond/phieu_phat_ns.py. Chuyện riêng của từng người nên chỉ quản trị hệ thống đọc được trên Desk."""
import frappe
from frappe.model.document import Document


class VagabondPhieuPhat(Document):
	def validate(self):
		# Desk, nhập hàng loạt, API chung cũng phải đi qua phieu_phat_ns.py để giữ quyền và bước duyệt.
		if not self.flags.get("vgb_phieu_phat"):
			frappe.throw("Phiếu phạt chỉ sửa trên app: Nhân sự, Biến động nhân sự.")
