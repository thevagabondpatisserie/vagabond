"""Lượt gửi tệp tính lương cho Phòng Nhân sự (v794). Mọi thao tác đi qua vagabond/luong_ky.py."""
import frappe
from frappe.model.document import Document


class VagabondGuiLuong(Document):
	def validate(self):
		# Tệp có lương: chỉ mã của app ghi (khoá kỳ, gửi lại), không sửa tay trên Desk.
		if not self.flags.get("vgb_luong_ky"):
			frappe.throw("Lượt gửi tệp tính lương chỉ ghi từ app, mục Nhân sự, Bảng chấm công.")
