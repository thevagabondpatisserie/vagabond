"""Cài đặt nhân sự (v699). Sửa trên app: Nhân sự, Cài đặt nhân sự (onboard.cai_dat_luu)."""
import frappe
from frappe.model.document import Document


class VagabondCaiDatNhanSu(Document):
	def validate(self):
		if not self.flags.get("vgb_onboard"):
			frappe.throw("Cài đặt nhân sự chỉ sửa trên app: Nhân sự, Cài đặt nhân sự.")
