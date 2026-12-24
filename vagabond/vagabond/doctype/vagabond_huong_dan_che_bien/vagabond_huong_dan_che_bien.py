# -*- coding: utf-8 -*-
import frappe
from frappe.model.document import Document


class VagabondHuongDanCheBien(Document):
	def validate(self):
		# Chặn ở đây để cả Desk lẫn màn app đều theo: số đọc từ ảnh chưa ai soát thì chưa thành luật của bếp.
		if self.trang_thai == "Đang dùng" and self.get("an_toan_giay"):
			frappe.throw("Hạn dùng, bảo quản nhập từ tờ giấy chưa soát nên chưa chuyển Đang dùng được. Soát rồi lưu trên màn Hướng dẫn chế biến.")
