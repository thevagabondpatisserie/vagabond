"""Phiếu onboard nhân viên mới (v699). Mọi thao tác đi qua vagabond/onboard.py."""
import frappe
from frappe.model.document import Document


class VagabondOnboard(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua các hàm của
		# onboard.py để giữ đúng bước duyệt và quyền xem lương.
		if not self.flags.get("vgb_onboard"):
			frappe.throw("Phiếu onboard chỉ sửa trên app: Nhân sự, Tuyển dụng, mở hồ sơ ứng viên.")
