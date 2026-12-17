"""Vagabond Ban Giao Tai San (v889): mỗi lần giao một máy cho một nhân viên một dòng. Mọi đường ghi
đi qua vagabond/tai_san_ban_giao.py (khoá dòng máy, kiểm người nhận, lập biên bản)."""
import frappe
from frappe.model.document import Document


class VagabondBanGiaoTaiSan(Document):
	def validate(self):
		# Người đang giữ tính từ các dòng này; sửa tay trên Desk dễ bỏ qua khoá dòng máy và bước
		# người nhận tự bấm Nhận (chữ ký điện tử). Chỉ ghi qua app.
		if not self.flags.get("vgb_ban_giao"):
			frappe.throw("Bàn giao tài sản chỉ ghi trên app, màn Thiết bị và bảo trì.")

	def on_trash(self):
		# Codex #846: xoá dòng trên Desk làm tài sản biến khỏi hồ sơ nhân sự và mất biên bản đã ký.
		# Không có đường xoá nào trên app; giao nhầm thì Huỷ lần giao (giữ dòng).
		if not self.flags.get("vgb_ban_giao"):
			frappe.throw("Không xoá được dòng bàn giao tài sản. Giao nhầm thì bấm Huỷ lần giao trên app.")
