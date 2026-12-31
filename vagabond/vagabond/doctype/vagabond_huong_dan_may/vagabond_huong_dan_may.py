"""Vagabond Huong Dan May (v1319): bộ bài hướng dẫn Kho đã sửa, dùng chung cho máy cùng hãng, model và loại. Ghi qua bao_tri.luu_huong_dan."""
import frappe
from frappe.model.document import Document


class VagabondHuongDanMay(Document):
	def validate(self):
		# Mỗi khoá một bản (tên bản ghi tính từ khoá). Ghi tay trên Desk bỏ qua kiểm bài, kiểm ảnh, kiểm bản đang có.
		if not self.flags.get("vgb_bao_tri"):
			frappe.throw("Hướng dẫn máy chỉ sửa trên app, màn Thiết bị và bảo trì.")
