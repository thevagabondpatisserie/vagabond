# -*- coding: utf-8 -*-
"""v884 (#825): một nguồn giá mua và một danh sách người làm thu mua.

Ca chốt, toàn dữ liệu GIẢ:
  - chọn giá đang áp dụng: dòng mới nhất thắng dù phải đổi đơn vị (bản cũ lấy
    dòng cũ đúng đơn vị kho); dòng giá 0 không phải là giá;
  - giá một mã: bảng giá mua mặc định trước, giá mua lần cuối sau, không có thì
    None chứ không phải 0;
  - Bảng giá mua, Kế hoạch mua hàng, Gom yêu cầu mua cùng đọc gia_mua.gia_kho;
    không mô đun nào còn tự đọc "Standard Buying" hay last_purchase_rate;
  - khai giá trên màn Bảng giá mua ghi vào ĐÚNG bảng mà đơn mua đọc;
  - Việc cần làm: Bộ phận đặt hàng không còn thấy việc duyệt chi, hồ sơ thanh
    toán, yêu cầu mua, đơn mua; người giữ kho có vai đó chỉ thấy kho mình; vai
    Thu mua thấy đủ việc mua.
"""

import os
import re

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import gia_mua as G  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOM = "2026-12-16"


def _doc(ten):
	with open(os.path.join(GOC, ten), encoding="utf-8") as f:
		return f.read()


def _chuoi_trong_ma(nguon):
	"""Mọi hằng chuỗi mà MÃ dùng (bỏ docstring, chú thích): đọc bằng ast."""
	import ast

	cay = ast.parse(nguon)
	doc = set()
	for n in ast.walk(cay):
		if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr):
			doc.add(id(n.body[0].value))
	return {n.value for n in ast.walk(cay) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc}


class _D(dict):
	__getattr__ = dict.get


def _p(gia, **kw):
	return dict({"price_list_rate": gia, "uom": "Gram", "valid_from": None, "valid_upto": None}, **kw)


@ca("v884 #825: dòng Kg mới nhất thắng dòng Gram cũ (244 món trên site đang lấy giá cũ)")
def _moi_nhat_thang():
	C = G.chon_gia_ap_dung
	la("Kg tuần này thắng Gram lần nhập đầu",
		C([_p(25, valid_from="2026-07-01"), _p(30000, uom="Kg", valid_from="2026-12-10")], "Gram", HOM, {"Kg": 1000}), 30.0)
	la("cùng ngày thì đúng đơn vị kho thắng dòng phải đổi",
		C([_p(25, valid_from="2026-12-10"), _p(30000, uom="Kg", valid_from="2026-12-10")], "Gram", HOM, {"Kg": 1000}), 25.0)
	la("dòng không ghi đơn vị xếp sau mọi dòng có đơn vị, dù mới hơn",
		C([_p(7, uom=None, valid_from="2026-12-15"), _p(6, valid_from="2026-01-01")], "Gram", HOM), 6.0)
	la("dòng giá 0 không phải là giá", C([_p(0, valid_from="2026-12-15"), _p(9, valid_from="2026-01-01")], "Gram", HOM), 9.0)
	la("chỉ có dòng giá 0 thì chưa có giá", C([_p(0)], "Gram", HOM), None)
	la("dòng Kg mới mà thiếu hệ số thì bỏ, lấy dòng Gram", C([_p(25), _p(30000, uom="Kg", valid_from="2026-12-10")], "Gram", HOM, {}), 25.0)
	la("dòng tương lai không áp", C([_p(25, valid_from="2026-07-01"), _p(40, valid_from="2026-12-17")], "Gram", HOM), 25.0)
	la("dòng hết hạn hôm qua không áp", C([_p(25, valid_from="2026-07-01"), _p(40, valid_from="2026-12-01", valid_upto="2026-12-15")], "Gram", HOM), 25.0)
	la("giá riêng nhà cung cấp không phải giá chung", C([_p(25), _p(10, supplier="NCC-GIA", valid_from="2026-12-10")], "Gram", HOM), 25.0)


@ca("v884 #825: giá một mã lấy bảng giá trước, giá mua lần cuối sau; không có là None, không phải 0")
def _gia_mot_ma():
	la("có bảng giá", G.gia_mot_ma([_p(20)], "Gram", HOM, None, 99), (20.0, G.NGUON_BANG))
	la("không có bảng giá thì lần cuối", G.gia_mot_ma([], "Gram", HOM, None, 99), (99.0, G.NGUON_LAN_CUOI))
	la("không có gì", G.gia_mot_ma([], "Gram", HOM, None, 0), (None, ""))
	la("đổi sang đơn vị mua", G.theo_don_vi(20.0, 1000), 20000.0)
	la("None giữ None", G.theo_don_vi(None, 1000), None)
	la("hệ số rỗng coi là 1", G.theo_don_vi(20.0, None), 20.0)


def _frappe_gia(item, gia, quy_doi=None, bang="Bảng giá nhập"):
	"""Frappe giả cho gia_kho: Item, Item Price theo bảng, UOM Conversion Detail."""
	cu = {"get_all": frappe.get_all, "db": frappe.db}
	doc = []

	def get_all(dt, filters=None, fields=None, limit_page_length=None, order_by=None):
		f = filters or {}
		doc.append((dt, dict(f)))
		ma = set((f.get("name") or f.get("item_code") or f.get("parent") or ["in", []])[1])
		if dt == "Item":
			return [_D(r) for r in item if r["name"] in ma]
		if dt == "Item Price":
			return [_D(r) for r in gia if r["item_code"] in ma and r.get("price_list") == f.get("price_list")]
		if dt == "UOM Conversion Detail":
			return [_D(r) for r in (quy_doi or []) if r["parent"] in ma]
		return []

	class _DB:
		@staticmethod
		def get_single_value(dt, field):
			return bang if dt == "Buying Settings" and field == "buying_price_list" else None

	frappe.get_all = get_all
	frappe.db = _DB()
	return cu, doc


def _tra(cu):
	frappe.get_all = cu["get_all"]
	frappe.db = cu["db"]


MON = [
	{"name": "BOT", "item_name": "Bột giả", "stock_uom": "Gram", "purchase_uom": "Kg", "last_purchase_rate": 18, "image": ""},
	{"name": "BO", "item_name": "Bơ giả", "stock_uom": "Gram", "purchase_uom": "", "last_purchase_rate": 300, "image": ""},
	{"name": "MOI", "item_name": "Món mới giả", "stock_uom": "Cái", "purchase_uom": "", "last_purchase_rate": 0, "image": ""},
]
GIA = [
	{"item_code": "BOT", "price_list": "Bảng giá nhập", "price_list_rate": 22000, "uom": "Kg", "valid_from": "2026-08-01"},
	# Giá tháng 7 ở bảng không ai đọc: không được lọt vào bất kỳ màn nào.
	{"item_code": "BOT", "price_list": "Standard Buying", "price_list_rate": 15000, "uom": "Kg", "valid_from": "2026-07-01"},
	{"item_code": "BO", "price_list": "Standard Buying", "price_list_rate": 100, "uom": "Gram", "valid_from": "2026-07-01"},
]
QD = [{"parent": "BOT", "uom": "Kg", "conversion_factor": 1000}]


@ca("v884 #825: gia_kho đọc đúng bảng giá mua của Cài đặt mua hàng, lùi về giá mua lần cuối, món chưa mua là None")
def _gia_kho():
	cu, doc = _frappe_gia(MON, GIA, QD)
	try:
		g = G.gia_kho(["BOT", "BO", "MOI", "BOT", ""])
	finally:
		_tra(cu)
	la("BOT theo Bảng giá nhập, đổi về Gram", g["BOT"], {"gia": 22.0, "nguon": G.NGUON_BANG})
	la("BO không có trong bảng mua thì giá mua lần cuối", g["BO"], {"gia": 300.0, "nguon": G.NGUON_LAN_CUOI})
	la("MOI chưa có giá", g["MOI"], {"gia": None, "nguon": ""})
	dung("chỉ đọc bảng của Cài đặt mua hàng",
		all(f.get("price_list") == "Bảng giá nhập" for dt, f in doc if dt == "Item Price"))
	cu, doc = _frappe_gia(MON, GIA, QD, bang=None)
	try:
		la("Cài đặt để trống thì lấy bảng mặc định", G.bang_gia_mua(), G.BANG_GIA_MAC_DINH)
	finally:
		_tra(cu)


@ca("v884 #825: Kế hoạch mua hàng và Gom yêu cầu mua ra cùng một giá với gia_kho (không còn giá tháng 7)")
def _cung_gia():
	from vagabond import gom_mua, ke_hoach_mua

	cu, _doc_ = _frappe_gia(MON, GIA, QD)
	try:
		dv = ke_hoach_mua._don_vi(["BOT", "BO", "MOI"])
		gia, _anh = gom_mua._gia_anh(["BOT", "BO", "MOI"])
	finally:
		_tra(cu)
	la("Kế hoạch: giá một Kg bột theo Bảng giá nhập", dv["BOT"]["gia_mua"], 22000.0)
	la("Kế hoạch: nguồn giá", dv["BOT"]["nguon_gia"], G.NGUON_BANG)
	la("Kế hoạch: bơ lấy giá mua lần cuối", dv["BO"]["gia_mua"], 300.0)
	la("Kế hoạch: món chưa có giá để trống", dv["MOI"]["gia_mua"], None)
	la("Gom: giá một Gram bột (đơn mua nhân hệ số dòng)", gia["BOT"], 22.0)
	la("Gom: bơ", gia["BO"], 300.0)
	la("Gom: món chưa có giá là 0 (đơn mua để ERPNext tự điền)", gia["MOI"], 0.0)


@ca("v884 #825: không mô đun nào còn tự đọc giá mua ngoài gia_mua.py")
def _mot_nguon():
	for t in ("ke_hoach_mua.py", "gom_mua.py", "bang_gia.py"):
		s = _doc(t)
		dung("%s gọi gia_mua.gia_kho" % t, "gia_mua.gia_kho(" in s)
		dung("%s không đọc last_purchase_rate" % t, "last_purchase_rate" not in _chuoi_trong_ma(s))
		dung("%s không tự đọc Item Price" % t, not re.search(r'get_all\(\s*"Item Price"', s))
	dung("bang_gia ghi qua gia_mua.ghi_gia", "gia_mua.ghi_gia(" in _doc("bang_gia.py"))
	dung("bang_gia_nhap ghi qua gia_mua.ghi_gia", "gia_mua.ghi_gia(" in _doc("bang_gia_nhap.py"))
	dung("gia_von_tam dùng phép chọn giá chung", "chon_gia_ap_dung = gia_mua.chon_gia_ap_dung" in _doc("gia_von_tam.py"))
	thua = []
	for goc, _d, tep in os.walk(GOC):
		if "/khung/" in goc + "/" or "/public/" in goc + "/" or "/patches" in goc:
			continue
		for t in tep:
			if t.endswith(".py") and "Standard Buying" in _chuoi_trong_ma(open(os.path.join(goc, t), encoding="utf-8").read()):
				thua.append(t)
	la("không tệp nào còn gõ tên bảng Standard Buying", thua, [])


@ca("v884 #825: khai giá trên màn Bảng giá mua ghi vào đúng bảng mà đơn mua đọc, đúng đơn vị")
def _dat_gia_dung_bang():
	from vagabond import bang_gia

	ghi = []
	cu = {k: getattr(frappe, k) for k in ("db", "get_doc", "get_roles")}

	class _Doc(dict):
		__getattr__ = dict.get

		def __init__(self, d):
			super().__init__(d)
			self.__dict__["flags"] = _D()

		def insert(self, **k):
			ghi.append(("them", dict(self)))
			return self

		def add_comment(self, *a):
			ghi.append(("ghi_chu", a[1]))

	class _DB:
		@staticmethod
		def get_single_value(dt, field):
			return "Bảng giá nhập" if dt == "Buying Settings" else None

		@staticmethod
		def exists(dt, ten=None):
			return True

		@staticmethod
		def get_value(dt, ten, fields=None, as_dict=False):
			if dt == "Item":
				return _D(name="BO", item_name="Bơ giả", stock_uom="Gram")
			return None

	frappe.db = _DB()
	frappe.get_doc = lambda d, *a, **k: _Doc(d) if isinstance(d, dict) else None
	frappe.get_roles = lambda *a, **k: ["Thu mua"]
	try:
		kq = bang_gia.dat_gia("BO", 320, "Gram", None)
	finally:
		for k, v in cu.items():
			setattr(frappe, k, v)
	them = [d for t, d in ghi if t == "them"]
	la("ghi đúng một dòng", len(them), 1)
	la("vào bảng mà đơn mua đọc", them[0].get("price_list"), "Bảng giá nhập")
	la("đúng đơn vị", them[0].get("uom"), "Gram")
	la("giá mỗi đơn vị", them[0].get("price_list_rate"), 320.0)
	dung("có ghi chú người khai", any(t == "ghi_chu" and "Bảng giá mua" in d for t, d in ghi))
	dung("báo lại cho Thu mua", bool(kq.get("ok")))


@ca("v884 #825: Việc cần làm lấy người làm thu mua từ quyen_phan_he; Bộ phận đặt hàng không thấy việc tiền và việc mua")
def _vai_thu_mua():
	from vagabond import quyen_phan_he as Q
	from vagabond import viec_can_lam as V

	la("một tập, thêm AP Officer của luồng chi", V.VAI_THU_MUA, set(Q.VAI_LAM_THU_MUA) | {"AP Officer"})
	dung("người làm thu mua đều vào được phân hệ Thu mua", set(Q.VAI_LAM_THU_MUA) <= Q.QUYEN_THU_MUA)
	dat = {"Bộ phận đặt hàng"}
	for loai in ("ycmh", "don_mua", "de_nghi_chi", "ho_so_tt", "gom_mua", "du_chi", "hoa_don_thu", "nhap_kho", "ycmh_nhap"):
		dung("Bộ phận đặt hàng không thấy %s" % loai, not V.thay_duoc(loai, dat))
	for loai in ("ycmh", "don_mua", "gom_mua", "de_nghi_chi", "ho_so_tt", "du_chi", "hoa_don_thu", "nhap_kho", "ycmh_nhap"):
		dung("vai Thu mua thấy %s" % loai, V.thay_duoc(loai, {"Thu mua"}))
	la("tên vai của người chỉ có Thu mua", V._ten_vai({"Thu mua"}), "Thu mua")
	la("người giữ kho có Bộ phận đặt hàng là Kho và bếp", V._ten_vai({"Stock User", "Bộ phận đặt hàng"}), "Kho và bếp")
	# Người giữ kho mang thêm Bộ phận đặt hàng chỉ thấy kho sai của kho mình
	# (bản cũ coi họ là thu mua nên thấy hết).
	x = {"ma": "M-GIA", "kho": [{"kho": "Kho A - GIA", "sai": 1, "kho_dung": "Kho B - GIA"},
		{"kho": "Kho C - GIA", "sai": 1, "kho_dung": "Kho B - GIA"}]}
	r = V.dong_sai_kho(x, {"Stock User", "Bộ phận đặt hàng"}, ["Kho A - GIA"])
	dung("chỉ kho mình", bool(r) and "Kho A - GIA" in r.get("phu", "") + str(r) and "Kho C - GIA" not in str(r))
