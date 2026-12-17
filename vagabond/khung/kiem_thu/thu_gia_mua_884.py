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


# ------------------------------------------------ Codex #838: lưu rồi đọc lại


class _BangGiaGia:
	"""Bảng Item Price GIẢ trong bộ nhớ: get_all có lọc bằng, "in", "is not set",
	sắp theo valid_from/modified, limit; set_value; get_doc(tên).save(); insert.
	Mỗi lần ghi tăng `modified` như Frappe."""

	def __init__(self, dong, quy_doi):
		self.dong = [dict(r, name=r.get("name") or "IP-%d" % i, modified=r.get("modified") or "2026-12-01 00:00:%02d" % i)
			for i, r in enumerate(dong)]
		self.quy_doi = quy_doi
		self.dem = 0

	def _moc(self):
		self.dem += 1
		return "2026-12-16 10:00:%02d" % self.dem

	@staticmethod
	def _khop(r, f):
		for k, v in (f or {}).items():
			x = r.get(k)
			if isinstance(v, list) and v[0] == "in":
				if x not in v[1]:
					return False
			elif isinstance(v, list) and v[0] == "is":
				if (v[1] == "set") != bool(x):
					return False
			elif isinstance(v, list) and v[0] == "!=":
				if x == v[1]:
					return False
			elif isinstance(v, list) and v[0] == ">":
				if not str(x or "") > str(v[1] or ""):
					return False
			elif x != v:
				return False
		return True

	def get_all(self, dt, filters=None, fields=None, limit_page_length=None, order_by=None):
		if dt == "Item":
			ma = set((filters or {}).get("name", ["in", []])[1])
			return [_D(name=m, stock_uom="Gram", last_purchase_rate=0) for m in ma]
		if dt == "UOM Conversion Detail":
			ma = set(filters["parent"][1])
			return [_D(r) for r in self.quy_doi if r["parent"] in ma]
		ra = [r for r in self.dong if self._khop(r, filters)]
		if order_by:
			ra.sort(key=lambda r: (str(r.get("valid_from") or ""), str(r.get("modified") or "")), reverse=True)
		ra = ra[:limit_page_length] if limit_page_length else ra
		# Như Frappe: chỉ trả đúng các cột được hỏi.
		return [_D({k: r.get(k) for k in fields}) if fields else _D(r) for r in ra]

	def set_value(self, dt, ten, doi, *a, **k):
		r = next(r for r in self.dong if r["name"] == ten)
		r.update(doi)
		r["modified"] = self._moc()

	def get_doc(self, x, *a, **k):
		bang = self

		class _Doc(dict):
			__getattr__ = dict.get

			def __setattr__(s, k, v):
				s[k] = v

			def save(s, **kw):
				r = next(r for r in bang.dong if r["name"] == s["name"])
				r.update({k: v for k, v in s.items() if k != "flags"})
				r["modified"] = bang._moc()

			def insert(s, **kw):
				s["name"] = "IP-MOI-%d" % len(bang.dong)
				s["modified"] = bang._moc()
				bang.dong.append({k: v for k, v in s.items() if k != "flags"})
				return s

			def add_comment(s, *a):
				pass

		if isinstance(x, dict):
			d = _Doc(x)
		else:
			d = _Doc(next(r for r in self.dong if r["name"] == a[0]))
		dict.__setitem__(d, "flags", _D())
		return d


def _luu_roi_doc(dong, ghi, quy_doi=(("BOT", "Kg", 1000),)):
	"""Chạy các lần ghi_gia(ma, dvt, gia, ngay) trên bảng giả rồi đọc lại bằng
	gia_kho như màn Bảng giá, Gom yêu cầu mua, Kế hoạch mua hàng."""
	b = _BangGiaGia([dict(r, item_code="BOT", price_list="Bảng giá nhập") for r in dong],
		[{"parent": p, "uom": u, "conversion_factor": c} for p, u, c in quy_doi])
	cu = {k: getattr(frappe, k) for k in ("get_all", "get_doc", "db")}

	class _DB:
		@staticmethod
		def get_single_value(dt, field):
			return "Bảng giá nhập"

		set_value = staticmethod(b.set_value)

	frappe.get_all, frappe.get_doc, frappe.db = b.get_all, b.get_doc, _DB()
	cu_nd = G.nowdate
	G.nowdate = lambda: HOM  # hôm nay của các ca là HOM (giá tương lai tính từ đây)
	try:
		kq = [G.ghi_gia("BOT", dvt, gia, ngay, "sửa %(cu)s %(moi)s %(dvt)s", "thêm %(moi)s %(dvt)s") for dvt, gia, ngay in ghi]
		return kq, G.gia_kho(["BOT"], hom_nay=HOM)["BOT"]["gia"], b.dong
	finally:
		G.nowdate = cu_nd
		for k, v in cu.items():
			setattr(frappe, k, v)


@ca("v884 Codex #838: cùng ngày đã có giá Gram, khai giá Kg thì đọc lại ra giá Kg vừa khai")
def _cung_ngay_hai_don_vi():
	kq, gia, _ = _luu_roi_doc([{"uom": "Gram", "price_list_rate": 25, "valid_from": HOM}], [("Kg", 30000, HOM)])
	la("thêm dòng Kg", kq, ["them"])
	la("đọc lại: 30 đ mỗi Gram (30.000 đ/Kg)", gia, 30.0)
	kq, gia, _ = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 30000, "valid_from": HOM}], [("Gram", 25, HOM)])
	la("chiều ngược lại: khai Gram sau thì Gram thắng", gia, 25.0)


@ca("v884 Codex #838: xác nhận lại giá Kg cũ khi dòng Gram mới hơn đang lấn thì giá Kg vào lại hiệu lực")
def _xac_nhan_gia_cu():
	kq, gia, dong = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 30000, "valid_from": "2026-12-01"},
		{"uom": "Gram", "price_list_rate": 25, "valid_from": "2026-12-15"}], [("Kg", 30000, HOM)])
	la("trả xác nhận", kq, ["xac_nhan"])
	la("đọc lại ra giá Kg", gia, 30.0)
	la("giá dòng Kg không đổi", [r["price_list_rate"] for r in dong if r["uom"] == "Kg"], [30000])
	kq, _, _ = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 30000, "valid_from": HOM}], [("Kg", 30000, HOM)])
	la("đã hiệu lực từ hôm nay, giá như cũ: không ghi gì", kq, [""])
	kq, _, dong = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 30000, "valid_from": HOM}], [("Kg", 30000, "2026-12-10")])
	la("hoá đơn cũ hơn cùng giá: không lùi ngày áp dụng", (kq, dong[0]["valid_from"]), ([""], HOM))


@ca("v884 Codex #838: dòng riêng nhà cung cấp, khách, lô không bị sửa thay dòng giá chung")
def _khong_sua_dong_rieng():
	for k in ("supplier", "customer", "batch_no"):
		kq, gia, dong = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 28000, "valid_from": "2026-12-01", k: "RIENG-GIA"}],
			[("Kg", 30000, HOM)])
		la("%s: tạo dòng chung mới" % k, kq, ["them"])
		la("%s: dòng riêng giữ giá cũ" % k, [r["price_list_rate"] for r in dong if r.get(k)], [28000])
		la("%s: đọc lại ra giá vừa khai" % k, gia, 30.0)


@ca("v884 Codex #838: khai lại giá cho dòng đã hết hạn thì bỏ hạn kết thúc, đọc lại ra giá mới")
def _dong_het_han():
	kq, gia, dong = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 28000, "valid_from": "2026-11-01", "valid_upto": "2026-12-15"}],
		[("Kg", 30000, HOM)])
	la("sửa dòng", kq, ["sua"])
	la("bỏ hạn kết thúc", dong[0].get("valid_upto"), None)
	la("đọc lại ra giá mới", gia, 30.0)
	kq, gia, dong = _luu_roi_doc([{"uom": "Kg", "price_list_rate": 30000, "valid_from": "2026-11-01", "valid_upto": "2026-12-15"}],
		[("Kg", 30000, HOM)])
	la("cùng giá mà hết hạn: đưa lại vào hiệu lực", (kq, dong[0].get("valid_upto"), gia), (["xac_nhan"], None, 30.0))


@ca("v884 Codex #838 vòng 2: cùng ngày khai Kg, rồi Gram, rồi xác nhận lại Kg: đọc lại ra giá Kg")
def _xac_nhan_cung_ngay():
	kq, gia, _ = _luu_roi_doc([], [("Kg", 30000, HOM), ("Gram", 25, HOM), ("Kg", 30000, HOM)])
	la("lần ba là xác nhận", kq, ["them", "them", "xac_nhan"])
	la("đọc lại ra giá Kg", gia, 30.0)
	kq, gia, _ = _luu_roi_doc([], [("Kg", 30000, HOM), ("Kg", 30000, HOM)])
	la("không dòng nào lấn: xác nhận không ghi gì", (kq, gia), (["them", ""], 30.0))
	kq, gia, _ = _luu_roi_doc([], [("Gram", 25, HOM), ("Kg", 30000, HOM), ("Kg", 30000, HOM)])
	la("dòng Gram cùng ngày ghi TRƯỚC: xác nhận Kg không ghi gì", (kq, gia), (["them", "them", ""], 30.0))
	kq, gia, dong = _luu_roi_doc([], [("Gram", 25, HOM), ("Kg", 30000, HOM), ("Gram", 25, "2026-12-10")])
	la("hoá đơn cũ hơn cùng giá không đè giá mới", (kq[-1], gia), ("", 30.0))


@ca("v884 Codex #838 vòng 2: Giá vốn tạm tính đọc giá mua qua gia_mua.doc_bang, dòng cùng ngày ghi sau thắng")
def _gia_von_tam_cung_ngay():
	from vagabond import gia_von_tam as GVT

	b = _BangGiaGia([dict(item_code="BOT", price_list="Bảng giá nhập", uom="Gram", price_list_rate=25, valid_from="2026-08-01",
			modified="2026-08-01 08:00:00"),
		dict(item_code="BOT", price_list="Bảng giá nhập", uom="Kg", price_list_rate=30000, valid_from="2026-08-01",
			modified="2026-08-01 09:00:00")], [{"parent": "BOT", "uom": "Kg", "conversion_factor": 1000}])
	cu = frappe.get_all
	frappe.get_all = b.get_all
	try:
		g = GVT._gia_ap_dung(["BOT"], "Bảng giá nhập", {"BOT": "Gram"})
	finally:
		frappe.get_all = cu
	la("giá vốn tạm lấy dòng Kg ghi sau", g, {"BOT": 30.0})
	dung("gia_von_tam không tự đọc Item Price cho bộ chọn",
		"gia_mua.doc_bang(" in _doc("gia_von_tam.py") and "chon_gia_ap_dung(dong" not in _doc("gia_von_tam.py"))


@ca("v884 Codex #840: đã có dòng giá tương lai cùng đơn vị, khai hôm nay đúng giá tương lai thì vẫn ghi dòng hôm nay, đọc lại ra giá vừa khai")
def _co_dong_tuong_lai():
	tl = "2027-01-01"
	kq, gia, dong = _luu_roi_doc([{"uom": "Gram", "price_list_rate": 25, "valid_from": "2026-12-01"},
		{"uom": "Gram", "price_list_rate": 40, "valid_from": tl}], [("Gram", 40, HOM)])
	la("sửa dòng đang hiệu lực", kq, ["sua"])
	la("đọc lại ra 40 đ", gia, 40.0)
	la("dòng tương lai giữ nguyên", [(r["price_list_rate"], r["valid_from"]) for r in dong if r["valid_from"] == tl], [(40, tl)])
	kq, gia, dong = _luu_roi_doc([{"uom": "Gram", "price_list_rate": 40, "valid_from": tl}], [("Gram", 40, HOM)])
	la("chỉ có dòng tương lai: thêm dòng hôm nay", (kq, gia, len(dong)), (["them"], 40.0, 2))
	kq, gia, dong = _luu_roi_doc([{"uom": "Gram", "price_list_rate": 25, "valid_from": "2026-12-01"},
		{"uom": "Gram", "price_list_rate": 40, "valid_from": tl}], [("Gram", 30, HOM)])
	la("khai giá khác: không ghi đè giá tương lai", ([(r["price_list_rate"], r["valid_from"]) for r in dong if r["valid_from"] == tl], gia), ([(40, tl)], 30.0))

