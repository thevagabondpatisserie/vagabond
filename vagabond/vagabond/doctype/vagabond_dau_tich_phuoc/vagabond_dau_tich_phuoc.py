"""Đậu tích phước (v874): lời cảm ơn riêng giữa đồng nghiệp. Mọi thao tác đi qua vagabond/dau_tich_phuoc.py."""
import frappe
from frappe.model.document import Document


class VagabondDauTichPhuoc(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua dau_tich_phuoc.py để giữ đúng
		# người tặng là người đang đăng nhập, người nhận đang làm và lời cảm ơn riêng tư.
		if not self.flags.get("vgb_dau"):
			frappe.throw("Đậu tích phước chỉ tặng trên app: Nhân sự, Chấm công.")
