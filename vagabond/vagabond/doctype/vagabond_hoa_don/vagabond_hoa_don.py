"""Yeu cau xuat hoa don doanh nghiep di kem mot don hang.

Pancake khong co cho ghi ma so thue va email nhan hoa don, nen giu ben nay.
"""

import frappe
from frappe.model.document import Document


class VagabondHoaDon(Document):
	def validate(self):
		self.ma_so_thue = "".join(ch for ch in (self.ma_so_thue or "") if ch.isdigit())
		if not self.ma_so_thue and (self.ten_cong_ty or "").strip():
			# v1121: cơ quan nhà nước, trường, hội, khách nước ngoài không có mã số thuế.
			return
		if len(self.ma_so_thue) not in (10, 12, 13):
			# 12 số: hộ kinh doanh, cá nhân dùng số định danh (Thông tư 86/2024/TT-BTC).
			frappe.throw("Mã số thuế phải 10, 12 hoặc 13 số. Khách không có mã số thuế thì để trống và điền tên.")
