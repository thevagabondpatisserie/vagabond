# -*- coding: utf-8 -*-
"""Ai được sửa ô Bếp làm trên màn Kiểm bánh (v763).

Loan Anh (Sales) báo 09/12/2026: bếp nhập lộn ô Bếp làm. Anh Việt duyệt cho
riêng bên Sales nhập ô này. Đọc vai thật trên site 09/12: mọi nhân viên đều
mang vai "Bộ phận đặt hàng" (có quyền ghi doctype Kiem Banh Ngay), nên chặn
theo quyền doctype không đủ, phải chặn theo vai bán hàng ngay tại doctype.

Một nguồn cho cả ba chỗ: cửa luu_o, lớp doctype (mọi đường ghi: màn, Desk,
API) và cờ `sua_sx` trên bảng để màn ẩn bút chì. Phần thuần, không chạm
Frappe ngoài lúc đọc vai của phiên.
"""

from vagabond.vai_cua_hang import VAI_QLCH

# Vai được sửa ô Bếp làm: bán hàng, quản lý cửa hàng, quản trị.
VAI_SUA_BEP_LAM = frozenset({
	"Sales User",
	"Sales Manager",
	VAI_QLCH,
	"Giám đốc",
	"System Manager",
})

CAU_CHAN_BEP_LAM = (
	"Ô Bếp làm do bên Sales nhập. Cần đổi số thì báo bạn Sales đang ca."
)


def duoc_sua_bep_lam(cac_vai):
	"""THUẦN: danh sách vai có được sửa ô Bếp làm không."""
	return bool(VAI_SUA_BEP_LAM & set(cac_vai or ()))


def phien_sua_bep_lam():
	"""Người đang đăng nhập có được sửa ô Bếp làm không."""
	import frappe

	return duoc_sua_bep_lam(frappe.get_roles())


def chan_neu_khong_duoc():
	"""Ném PermissionError với câu dễ hiểu khi người đang đăng nhập không có
	vai được sửa ô Bếp làm."""
	import frappe

	if not phien_sua_bep_lam():
		frappe.throw(CAU_CHAN_BEP_LAM, frappe.PermissionError)
