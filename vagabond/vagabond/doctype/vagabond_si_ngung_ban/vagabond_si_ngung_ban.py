"""Món ngừng bán cho một khách sỉ (v899, anh Việt góp ý PR 851 ngày 18/12/2026).

Tách khỏi "Bỏ giá hợp đồng": bỏ giá hợp đồng thì quán trả giá bảng, còn ngừng
bán thì món biến khỏi trang Bánh sỉ của quán dù bảng giá chung có giá. Mã chạy
ở vagabond/banh_si.py (ngung_ban, ban_lai, gia_cua_khach)."""

from frappe.model.document import Document


class VagabondSiNgungBan(Document):
	pass
