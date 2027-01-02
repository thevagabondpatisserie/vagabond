"""Cách nói với khách của trợ lý Madeleine: mỗi lần lưu là một bản mới, giữ bản cũ để quay lại; tài liệu tải lên
thành danh sách ý chờ duyệt (v1399). Mọi thao tác đi qua vagabond.cach_noi, trên Desk chỉ xem."""
from frappe.model.document import Document


class VagabondCachNoiKhach(Document):
	pass
