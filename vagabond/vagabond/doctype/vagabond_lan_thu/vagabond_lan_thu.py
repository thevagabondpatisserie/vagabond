"""v1334 Một lần thử món của R&D: mọi thao tác ở vagabond/thu_mon.py, không sửa trên Desk."""

import frappe
from frappe.model.document import Document


class VagabondLanThu(Document):
	def on_trash(self):
		frappe.throw("Không xoá lần thử. Bấm Bỏ tờ này trên app: tờ ẩn khỏi danh sách, vẫn giữ để tra lại.")
