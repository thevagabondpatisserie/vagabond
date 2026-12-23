"""Đơn đặt bánh lên thẳng ERP, thay đơn trên Pancake POS (v965). Mọi đường ghi đi qua vagabond/cua_don.py."""
import frappe
from frappe.model.document import Document


class VagabondSoDon(Document):
	def validate(self):
		if not self.flags.qua_cua_don:
			frappe.throw("Sửa đơn ở màn Quản lý đơn hàng đặt trước. Sửa thẳng ở đây thì các ô tổng không khớp với nội dung đơn.")

	def on_trash(self):
		if not self.flags.qua_cua_don:
			frappe.throw("Không xoá đơn. Huỷ đơn ở màn Quản lý đơn hàng đặt trước để giữ dấu vết.")
