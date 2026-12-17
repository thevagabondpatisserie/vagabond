"""Bảng giá sỉ có tên (v890, anh Việt duyệt 17/12/2026). Mã chạy ở vagabond/gia_si.py."""

from frappe.model.document import Document


class VagabondBangGiaSi(Document):
	def validate(self):
		from vagabond import gia_si

		gia_si.kiem_bang_doc(self)
