"""v1389 Đề xuất tháng trên thẻ Gợi ý của màn Quảng cáo Meta, mỗi tháng một bản.
Do vagabond/quang_cao_meta_gio.py ghi; không sửa, không xoá tay."""

import frappe
from frappe.model.document import Document


class VagabondDeXuatThangQC(Document):
	def validate(self):
		if not self.flags.get("vgb_qc"):
			frappe.throw("Đề xuất tháng chỉ sửa được trên màn Quảng cáo Meta, thẻ Gợi ý.", frappe.PermissionError)

	def on_trash(self):
		frappe.throw("Không xoá được đề xuất tháng. Mở màn Quảng cáo Meta, thẻ Gợi ý để sửa danh sách.", frappe.PermissionError)
