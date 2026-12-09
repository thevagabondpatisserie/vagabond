# -*- coding: utf-8 -*-
"""v764: ô Bếp làm trên màn Kiểm bánh chỉ bên Sales sửa.

Loan Anh (Sales) báo 09/12/2026: bếp nhập lộn ô Bếp làm. Đọc vai thật trên
site cùng ngày: MỌI nhân viên đều mang vai "Bộ phận đặt hàng", vai này có
quyền ghi doctype Kiem Banh Ngay, nên quyền doctype không phân biệt được bếp
với Sales. Luật đặt theo vai bán hàng ở `vagabond.quyen_kiem_banh`.

Các ca chạy THẬT `luu_o`, `bang` và `validate` của doctype qua bàn giả của
thu_cot_huy_kiem_banh, không dò chuỗi. Bộ vai trong ca là bộ vai cùng dạng
trên site (bếp: Bếp phó, Manufacturing User, Bộ phận đặt hàng), không có tên
người thật.
"""

import copy

import frappe

from vagabond import kiem_banh, quyen_kiem_banh
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_cot_huy_kiem_banh import BangGia, CuaGia, _tao_dong

VAI_BEP = ["Bếp phó", "Manufacturing User", "Bộ phận đặt hàng"]
VAI_KHO = ["Stock User", "Bộ phận đặt hàng"]
VAI_SALES = ["Sales User", "Sales Manager", "Bộ phận đặt hàng"]
VAI_QLCH = ["VGB - Quản lý cửa hàng", "Sales Manager", "Bộ phận đặt hàng"]


class LoiQuyen(Exception):
	pass


class Vai(object):
	"""Đặt vai của phiên trong đúng một ca rồi trả lại. frappe.throw kèm
	PermissionError ném đúng lớp lỗi quyền để ca phân biệt với lỗi khác."""

	def __init__(self, vai):
		self.vai = list(vai)

	def __enter__(self):
		self.cu = (frappe.get_roles, getattr(frappe, "PermissionError", None), frappe.throw)
		frappe.get_roles = lambda *a, **k: list(self.vai)
		frappe.PermissionError = LoiQuyen
		cu_throw = self.cu[2]

		def nem_loi(msg, loai=None, *a, **k):
			if loai is LoiQuyen:
				raise LoiQuyen(msg)
			return cu_throw(msg, *a, **k)

		frappe.throw = nem_loi
		return self

	def __exit__(self, *a):
		frappe.get_roles, pe, frappe.throw = self.cu
		if pe is None:
			del frappe.PermissionError
		else:
			frappe.PermissionError = pe
		return False


class BangCoTruoc(BangGia):
	"""Bảng giả có bản đang nằm trong CSDL, như Frappe thật lúc save."""

	def chup(self):
		self._truoc = copy.deepcopy(self)
		return self

	def get_doc_before_save(self):
		return getattr(self, "_truoc", None)

	def save(self, *a, **k):
		BangGia.save(self)
		self.chup()


def _bang(**kw):
	return BangCoTruoc(dong=[_tao_dong(ma_hang="BAWC00001", ton_d1=2, **kw)]).chup()


# ------------------------------------------------------------- phép thuần


@ca("v764 vai được sửa ô Bếp làm: Sales, quản lý cửa hàng, quản trị; bếp và kho thì không")
def _():
	d = quyen_kiem_banh.duoc_sua_bep_lam
	dung("Sales User", d(VAI_SALES))
	dung("chỉ Sales User", d(["Sales User"]))
	dung("chỉ Sales Manager", d(["Sales Manager"]))
	dung("Quản lý cửa hàng", d(VAI_QLCH))
	dung("System Manager", d(["System Manager"]))
	dung("Giám đốc", d(["Giám đốc"]))
	la("bếp (Bếp phó, Manufacturing User, Bộ phận đặt hàng)", d(VAI_BEP), False)
	la("kho (Stock User)", d(VAI_KHO), False)
	la("chỉ Bộ phận đặt hàng", d(["Bộ phận đặt hàng"]), False)
	la("không vai", d([]), False)
	la("None", d(None), False)


# --------------------------------------------------------- cửa luu_o


@ca("v764 bếp gõ ô Bếp làm qua luu_o: bị chặn bằng lỗi quyền, số không đổi, không lưu")
def _():
	b = _bang(sx=1)
	with CuaGia(**{"KB-2026-08-15": b}), Vai(VAI_BEP):
		nem("bếp sửa Bếp làm", lambda: kiem_banh.luu_o("2026-08-15", "BAWC00001", "sx", 5), LoiQuyen)
	la("số Bếp làm giữ nguyên", b.dong[0].sx, 1)
	la("không lưu lần nào", b.so_lan_luu, 0)


@ca("v764 kho (Stock User) gõ ô Bếp làm qua luu_o cũng bị chặn")
def _():
	b = _bang(sx=0)
	with CuaGia(**{"KB-2026-08-15": b}), Vai(VAI_KHO):
		nem("kho sửa Bếp làm", lambda: kiem_banh.luu_o("2026-08-15", "BAWC00001", "sx", 3), LoiQuyen)
	la("số Bếp làm giữ nguyên", b.dong[0].sx, 0)


@ca("v764 Sales và quản lý cửa hàng gõ ô Bếp làm: lưu được, Bán được tính lại")
def _():
	for vai in (VAI_SALES, VAI_QLCH):
		b = _bang(sx=1)
		with CuaGia(**{"KB-2026-08-15": b}), Vai(vai):
			kq = kiem_banh.luu_o("2026-08-15", "BAWC00001", "sx", 4)
		la("lưu được (%s)" % vai[0], kq.get("ok"), 1)
		la("Bếp làm thành 4 (%s)" % vai[0], b.dong[0].sx, 4)
		la("Bán được = tồn 2 + Bếp làm 4 (%s)" % vai[0], b.dong[0].co_the_ban, 6)


@ca("v764 bếp vẫn sửa được Huỷ và Tồn như cũ (chỉ khoá ô Bếp làm)")
def _():
	b = _bang(sx=1)
	with CuaGia(**{"KB-2026-08-15": b}), Vai(VAI_BEP):
		kiem_banh.luu_o("2026-08-15", "BAWC00001", "huy", 1)
		kiem_banh.luu_o("2026-08-15", "BAWC00001", "ton_d1", 3)
	la("Huỷ đã lưu", b.dong[0].huy, 1)
	la("Tồn đã lưu", b.dong[0].ton_d1, 3)
	la("Bếp làm không bị đụng", b.dong[0].sx, 1)


# ---------------------------------------- lớp doctype: Desk, API document


@ca("v764 bếp sửa Bếp làm thẳng trên bản ghi (Desk, API) cũng bị chặn ở validate")
def _():
	b = _bang(sx=1)
	b.dong[0].sx = 7
	with Vai(VAI_BEP):
		nem("validate chặn", b.validate, LoiQuyen)
	# Dòng mới thêm có sẵn Bếp làm khác 0 cũng là sửa Bếp làm.
	b2 = _bang(sx=0)
	b2.dong.append(_tao_dong(ma_hang="BAWC00002", name="dong-moi", sx=2))
	with Vai(VAI_BEP):
		nem("dòng mới có Bếp làm cũng chặn", b2.validate, LoiQuyen)


@ca("v764 lưu của máy hay của bếp không đổi Bếp làm thì không bị chặn")
def _():
	b = _bang(sx=3)
	b.dong[0].da_dat = 2  # đồng bộ Pancake đổi cột máy đếm
	b.dong[0].huy = 1
	with Vai(VAI_BEP):
		b.validate()
	la("Bán được vẫn tính", b.dong[0].co_the_ban, 2 + 3 - 1 - 2)
	# Bản ghi mới tinh (chưa có bản trước), dòng Bếp làm 0: không chặn.
	moi = BangGia(dong=[_tao_dong(ma_hang="BAWC00003", sx=0)])
	with Vai(VAI_BEP):
		moi.validate()


# ------------------------------------------------- cờ sua_sx cho màn


@ca("v764 bảng trả cờ sua_sx theo vai người đang mở")
def _():
	for vai, mong in ((VAI_BEP, 0), (VAI_KHO, 0), (VAI_SALES, 1), (VAI_QLCH, 1), (["System Manager"], 1)):
		b = _bang(sx=1)
		cu_ten = kiem_banh._ten_nguoi_sx
		kiem_banh._ten_nguoi_sx = lambda ds: {}
		try:
			with CuaGia(**{"KB-2026-08-15": b}), Vai(vai):
				kq = kiem_banh.bang("2026-08-15")
		finally:
			kiem_banh._ten_nguoi_sx = cu_ten
		la("sua_sx cho %s" % vai[0], kq.get("sua_sx"), mong)
