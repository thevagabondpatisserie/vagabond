"""Số liệu nhân sự và tính lương chụp lại lúc khoá kỳ công (v944, luong_ky.py). Tệp của bản đã khoá luôn đọc từ đây."""
import frappe
from frappe.model.document import Document


class VagabondBanChotNS(Document):
	def validate(self):
		# Có thông tin cá nhân: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_luong_ky"):
			frappe.throw("Bản chốt chỉ ghi khi khoá kỳ công, không sửa tay.")

	def on_trash(self):
		if not self.flags.get("vgb_luong_ky"):
			frappe.throw("Bản chốt của kỳ công không xoá được.")
