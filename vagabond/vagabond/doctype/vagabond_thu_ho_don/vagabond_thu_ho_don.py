"""Khoản quầy thu hộ cho đơn Pancake hoặc sổ đơn ERP không có đơn web (v1010). Mọi đường ghi đi qua vagabond/thu_ho_pancake.py."""
import frappe
from frappe.model.document import Document


class VagabondThuHoDon(Document):
	def validate(self):
		if not self.flags.qua_man_thu:
			frappe.throw("Ghi khoản thu ở màn Đơn giao của quầy, thẻ Thu tại quầy. Sửa thẳng ở đây thì số tiền không khớp với ca quầy.")

	def on_trash(self):
		if not self.flags.qua_man_thu:
			frappe.throw("Không xoá khoản thu hộ. Gỡ ở màn Đơn giao của quầy, thẻ Thu tại quầy để giữ dấu vết.")
