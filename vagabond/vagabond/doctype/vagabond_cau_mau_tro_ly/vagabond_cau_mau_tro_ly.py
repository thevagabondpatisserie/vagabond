"""Câu mẫu Sales cho Trợ lý trả lời khách học giọng văn: quản lý Sales hoặc Giám đốc duyệt mới dùng. Chữ đã che số điện thoại, email. (v811).

Codex #778: mọi đường ghi (màn app, Desk, API tài nguyên) đều qua validate: chữ luôn được che, và chỉ
quản lý Sales, Giám đốc, quản trị mới tạo câu Đã duyệt, chuyển sang Đã duyệt hay sửa câu đã duyệt."""
from frappe.model.document import Document


class VagabondCauMauTroLy(Document):
	def validate(self):
		from vagabond import tro_ly_hoc

		tro_ly_hoc.kiem_ban_ghi(self)
