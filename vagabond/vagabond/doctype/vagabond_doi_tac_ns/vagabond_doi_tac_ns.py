"""Người bên Phòng Nhân sự được Kế toán cấp tài khoản xem trang nhân sự (v944, trang_doi_tac_ns.py)."""
import frappe
from frappe.model.document import Document


class VagabondDoiTacNS(Document):
	def validate(self):
		# Có thông tin cá nhân: chỉ mã của app ghi, không sửa tay trên Desk hay nhập hàng loạt.
		if not self.flags.get("vgb_doi_tac"):
			frappe.throw("Tài khoản xem trang nhân sự chỉ cấp từ app: Bảng chấm công, thẻ Trang nhân sự cho Phòng Nhân sự.")
