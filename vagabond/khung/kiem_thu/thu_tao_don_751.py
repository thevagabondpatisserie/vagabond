# -*- coding: utf-8 -*-
"""v751: góp ý thẻ Tạo đơn của Chat tư vấn khách (anh Việt 08/12/2026).

  - "cần phải khoanh đỏ những ô mà thiếu thông tin": máy chủ trả mã ô thiếu cùng thứ tự với
    câu thiếu, MỘT nguồn (hop_thu_thuan.o_thieu);
  - "Sổ địa chỉ khi nối thông tin khách thì sẽ tự đồng bộ luôn": nối khách là gom địa chỉ cũ
    (Vận đơn, Pancake) vào sổ, không trùng, không quá 20 dòng một lần;
  - "xuất hết danh sách sổ địa chỉ của khách trên Pancake để import": nhập một lần, CHỈ cho
    khách đã có hồ sơ (anh chọn), số trùng nhiều khách thì bỏ, khách gộp (khách lẻ) bỏ;
  - "tách ô phường ra": phường, tỉnh đọc từ Goong (compound) hoặc từ chữ địa chỉ.

Mọi số điện thoại, địa chỉ, tên trong ca là dữ liệu giả.
"""

import json
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import so_dia_chi as sdc  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402


@ca("v751 chip Của tôi đứng thứ hai, ngay sau Tất cả; người trả lời đầu tiên tự thành Sales phụ trách")
def _cua_toi():
	la("thứ tự chip", list(t.LOC_TT[:3]), ["", "cua_toi", t.TT_CHUA_TRA_LOI])
	la("người trả lời đầu tiên thành Sales phụ trách", t.cap_sau_gui(None, {"sales": ""}, "Dạ", "2026-12-08 10:00:00", "sales@vd").get("sales"), "sales@vd")
	dung("đã có Sales thì không đổi", "sales" not in t.cap_sau_gui(None, {"sales": "a@vd"}, "Dạ", "2026-12-08 10:00:00", "sales@vd"))


@ca("v751 ô thiếu: mã ô và câu thiếu cùng một nguồn, cùng thứ tự; nhận tại quầy không đòi địa chỉ; đủ thì rỗng")
def _o_thieu():
	p = {"ten": "", "sdt": "12", "mon": [], "cua_hang": "", "tai_quay": 0, "dia_chi": "", "nguoi_nhan_la_nguoi_dat": 0,
		"ten_nhan": "", "sdt_nhan": "", "ngay": "", "khung_gio": "", "thanh_toan": "", "giam": 5000, "ly_do_giam": "", "sales": ""}
	o = t.o_thieu(p)
	la("mã ô đúng thứ tự", [k for k, _c in o],
		["ten", "sdt", "mon", "cua_hang", "dia_chi", "ten_nhan", "sdt_nhan", "ngay", "khung_gio", "thanh_toan", "ly_do_giam", "sales"])
	la("câu thiếu lấy đúng từ o_thieu (một nguồn)", t.thieu_de_len_don(p), [c for _k, c in o])
	q = dict(p, tai_quay=1)
	dung("nhận tại quầy: không đòi địa chỉ, người nhận", not {"dia_chi", "ten_nhan", "sdt_nhan"} & {k for k, _c in t.o_thieu(q)})
	du = {"ten": "Chị Thử", "sdt": "0900000001", "mon": [{"ma": "M1", "sl": 1}], "cua_hang": "D1", "tai_quay": 0,
		"dia_chi": "1 Đường Thử, Phường Thử", "nguoi_nhan_la_nguoi_dat": 1, "ngay": "2026-12-24", "khung_gio": "9-11",
		"thanh_toan": "chuyen_khoan", "giam": 0, "sales": "sales@vd"}
	la("đơn đủ: không thiếu ô nào", t.o_thieu(du), [])
	la("giảm 0 không đòi lý do (0 là giá trị đã chọn)", [k for k, _c in t.o_thieu(dict(du, giam=0, ly_do_giam=""))], [])


@ca("v751 nháp đơn giữ phường, tỉnh, địa chỉ cũ (cắt độ dài), rỗng vẫn là rỗng")
def _chuan_nhap():
	s, _loi = t.chuan_nhap({"phuong": "  Phường Thử Một ", "tinh": "Thành phố Thử", "dia_chi_cu": "x" * 600}, {"M1"}, {"sales@vd"})
	la("phường, tỉnh", (s["phuong"], s["tinh"]), ("Phường Thử Một", "Thành phố Thử"))
	la("địa chỉ cũ cắt 500 ký tự", len(s["dia_chi_cu"]), 500)
	s2, _ = t.chuan_nhap({}, {"M1"}, {"sales@vd"})
	la("không gửi thì rỗng", (s2["phuong"], s2["tinh"], s2["dia_chi_cu"]), ("", "", ""))


@ca("v751 phép thuần sổ địa chỉ: so trùng bỏ dấu, chín số cuối, tách phường tỉnh, đọc địa chỉ Pancake")
def _thuan():
	la("so trùng bỏ dấu và dấu câu", sdc.khoa_dia_chi("12 Đường Thử, P. Thạnh Mỹ"), sdc.khoa_dia_chi("12 duong thu p thanh my"))
	dung("địa chỉ khác số nhà là khác", sdc.khoa_dia_chi("12 Đường Thử") != sdc.khoa_dia_chi("13 Đường Thử"))
	dung("Codex #689: 1/23 và 12/3 là hai nhà", sdc.khoa_dia_chi("1/23 Đường Thử, Phường Thử") != sdc.khoa_dia_chi("12/3 Đường Thử, Phường Thử"))
	dung("1 23 và 12 3 là hai nhà", sdc.khoa_dia_chi("1 23 Đường Thử") != sdc.khoa_dia_chi("12 3 Đường Thử"))
	la("khoảng trắng quanh / không tính", sdc.khoa_dia_chi("1 / 23 Đường Thử"), sdc.khoa_dia_chi("1/23 đường thử"))
	la("Codex #689: can_them giữ cả hai nhà", len(sdc.can_them([], [{"dia_chi": "1/23 Đường Thử, Phường Thử"}, {"dia_chi": "12/3 Đường Thử, Phường Thử"}])), 2)
	la("Codex #689: gom Vận đơn không gộp hai nhà", len(sdc.gom_van_don([{"dia_chi": "1/23 Đường Thử, Phường Thử"}, {"dia_chi": "12/3 Đường Thử, Phường Thử"}])), 2)
	la("chín số cuối", (sdc.chin_so("+84 900-000-001"), sdc.chin_so("0900000001"), sdc.chin_so("12345")), ("900000001", "900000001", ""))
	la("tách phường, tỉnh (địa chỉ mới)", sdc.tach_phuong("12 Đường Thử, Phường Thử Một, Thành phố Hồ Chí Minh"),
		("Phường Thử Một", "Thành phố Hồ Chí Minh"))
	la("P. viết tắt thành Phường", sdc.tach_phuong("5 Hẻm Thử, P. Bến Thử, Quận 1, TP. Hồ Chí Minh")[0], "Phường Bến Thử")
	la("xã", sdc.tach_phuong("Ấp Thử, Xã Thử Hai, Tỉnh Thử")[0], "Xã Thử Hai")
	la("không có phường thì rỗng", sdc.tach_phuong("12 Đường Thử"), ("", ""))
	la("tên đường có chữ Phường giữa câu không bị nhận", sdc.tach_phuong("12 Đường Phường Thử")[0], "")
	kh = {"phone_numbers": ["0900000001", {"phone_number": "+84 900 000 002"}, "12"],
		"shop_customer_addresses": [
			{"full_address": "12 Đường Thử, Phường Thử", "full_name": "Anh Nhận", "phone_number": "0900-000-003"},
			{"full_address": "12 duong thu phuong thu"},          # trùng sau khi bỏ dấu
			{"address": "ngắn"},                                   # quá ngắn
			{"full_address": "", "address": "40 Đường Khác, Xã Thử"}]}
	la("địa chỉ Pancake: bỏ trùng, bỏ ngắn, lấy address khi thiếu full_address",
		sdc.dia_chi_pancake(kh), [
			{"dia_chi": "12 Đường Thử, Phường Thử", "nguoi_nhan": "Anh Nhận", "sdt_nhan": "0900000003"},
			{"dia_chi": "40 Đường Khác, Xã Thử", "nguoi_nhan": "", "sdt_nhan": ""}])
	la("số của khách Pancake (cả dạng chữ và dạng đối tượng)", sdc.sdt_cua_pancake(kh), {"900000001", "900000002"})
	la("can_them giữ thứ tự, bỏ đã có và trùng trong lô",
		[x["dia_chi"] for x in sdc.can_them(["12 Đường Thử"], [{"dia_chi": "12 duong thu"}, {"dia_chi": "9 Đường Mới"}, {"dia_chi": "9 duong moi"}, {"dia_chi": ""}])],
		["9 Đường Mới"])


@ca("v751 gom Vận đơn: mỗi địa chỉ giữ nguyên cặp toạ độ của MỘT vận đơn, đếm số lần, không cắt số địa chỉ (Codex #689)")
def _gom_van_don():
	ds = [{"dia_chi": "1 Đường Thử, Phường Thử", "lat": None, "lng": None, "ngay_giao": "2026-11-30", "nguoi_nhan": "Mới"},
		{"dia_chi": "1 duong thu phuong thu", "lat": 10.8, "lng": 106.6, "ngay_giao": "2026-11-20", "nguoi_nhan": "Giữa"},
		{"dia_chi": "1 Đường Thử, Phường Thử", "lat": 10.7, "lng": 106.8, "ngay_giao": "2026-11-10", "nguoi_nhan": "Cũ"},
		{"dia_chi": "2 Đường Khác, Phường Thử", "lat": 10.9, "lng": None, "ngay_giao": "2026-11-25"}]
	g = sdc.gom_van_don(ds)
	la("cặp toạ độ của cùng một dòng (mới nhất có toạ độ), không ghép hai dòng", (g[0]["lat"], g[0]["lng"], g[0]["nguoi_nhan"]), (10.8, 106.6, "Giữa"))
	la("đếm số lần, lần cuối là dòng mới nhất", (g[0]["so_lan"], g[0]["lan_cuoi"]), (3, "2026-11-30"))
	la("thiếu một nửa toạ độ thì không lấy", (g[1]["lat"], g[1]["lng"]), (None, None))
	la("không cắt số địa chỉ", len(sdc.gom_van_don([{"dia_chi": "%d Đường Thử Số" % i} for i in range(30)])), 30)


@ca("v752 không đưa địa chỉ cửa hàng vào sổ: bỏ Vận đơn khách tự lấy, bỏ địa chỉ trùng cửa hàng ở mọi nguồn (Codex #689)")
def _bo_cua_hang():
	ds = [{"dia_chi": "9 Đường Cửa Hàng Thử, Phường Thử", "kenh": "Khách tự lấy", "ngay_giao": "2026-11-30"},
		{"dia_chi": "5 Đường Nhà Khách, Phường Thử", "kenh": "Shipper nội bộ", "ngay_giao": "2026-11-01"}]
	la("gom Vận đơn bỏ dòng khách tự lấy", [x["dia_chi"] for x in sdc.gom_van_don(ds)], ["5 Đường Nhà Khách, Phường Thử"])
	ch = CUA_HANG_GIA
	dung("khớp cả địa chỉ", sdc.la_dia_chi_cua_hang("9 duong cua hang thu, phuong thu, thanh pho thu", ch))
	dung("khớp số nhà và tên đường, phần sau viết khác", sdc.la_dia_chi_cua_hang("9 Đường Cửa Hàng Thử, P. Thử, TP Thử", ch))
	dung("số nhà khác là nhà khác", not sdc.la_dia_chi_cua_hang("19 Đường Cửa Hàng Thử, Phường Thử", ch))
	dung("đoạn đầu ngắn như Tầng 1 không khớp bừa", not sdc.la_dia_chi_cua_hang("Tầng 1, 5 Đường Khác", ["Tầng 1, 9 Đường Cửa Hàng Thử"]))
	la("lọc sổ bỏ địa chỉ cửa hàng", [x["dia_chi"] for x in sdc.can_them([], [{"dia_chi": "9 Đường Cửa Hàng Thử, Phường Thử"},
		{"dia_chi": "5 Đường Nhà Khách, Phường Thử"}], ch)], ["5 Đường Nhà Khách, Phường Thử"])
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}})
	kho.van_don = [{"sdt": "0900000001", "dia_chi": "9 Đường Cửa Hàng Thử, Phường Thử, Thành phố Thử", "kenh": "Khách tự lấy",
			"ngay_giao": "2026-11-%02d" % (i + 1)} for i in range(5)] + [
		{"sdt": "0900000001", "dia_chi": "5 Đường Nhà Khách, Phường Thử", "kenh": "Shipper nội bộ", "ngay_giao": "2026-10-01"}]
	pc = {"khach": [_kh_pancake("0900000001", "9 Đường Cửa Hàng Thử, P. Thử, TP Thử", "7 Đường Nhà Mới, Phường Thử")]}
	with Moi(kho, pc):
		la("chỉ thêm địa chỉ giao thật", sdc.gom_cho_khach("KH-1"), 2)
	la("sổ không có địa chỉ cửa hàng; mặc định là nhà khách", [(r["dia_chi"], r["mac_dinh"]) for r in kho.so],
		[("5 Đường Nhà Khách, Phường Thử", 1), ("7 Đường Nhà Mới, Phường Thử", 0)])
	# Khách hay tự lấy: hơn 2000 Vận đơn tự lấy mới hơn không được chiếm chỗ của LIMIT.
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}})
	kho.van_don = [{"sdt": "0900000001", "dia_chi": "9 Đường Cửa Hàng Thử, Phường Thử", "kenh": "Khách tự lấy",
		"ngay_giao": "2026-11-%02d" % (i % 28 + 1)} for i in range(2100)] + [
		{"sdt": "0900000001", "dia_chi": "5 Đường Nhà Khách, Phường Thử", "kenh": "Shipper nội bộ", "ngay_giao": "2026-01-01"}]
	with Moi(kho, {"khach": []}):
		la("2100 đơn tự lấy mới hơn: vẫn lấy được địa chỉ giao cũ", sdc.gom_cho_khach("KH-1"), 1)


@ca("v751 phường từ Goong: ưu tiên ô compound, thiếu thì đọc chữ địa chỉ")
def _phuong_goong():
	la("compound", sdc.phuong_tinh({"compound": {"commune": "Phường Thử", "province": "Hồ Chí Minh"}, "formatted_address": "x"}),
		{"phuong": "Phường Thử", "tinh": "Hồ Chí Minh"})
	la("không compound", sdc.phuong_tinh({"formatted_address": "1 Đường Thử, Phường Thử Hai, Thành phố Hồ Chí Minh"}),
		{"phuong": "Phường Thử Hai", "tinh": "Thành phố Hồ Chí Minh"})
	la("kết quả rỗng", sdc.phuong_tinh(None), {"phuong": "", "tinh": ""})


# ---------------------------------------------------------------- kho giả cho phần chạm hệ

class Kho:
	def __init__(self, khach=None):
		self.khach = dict(khach or {})       # {mã: {"mobile_no":..., "disabled": 0}}
		self.so = []                         # dòng sổ địa chỉ
		self.van_don = []
		self.khoa = []
		self.commit = 0
		self.cache = {}

	def exists(self, dtp, loc=None):
		if dtp == "Customer":
			return loc if loc in self.khach else None
		if dtp == sdc.DT_DC:
			return any(r["khach"] == loc.get("khach") for r in self.so) or None
		return None

	def get_value(self, dtp, ten, cot="name", **k):
		return (self.khach.get(ten) or {}).get(cot) if dtp == "Customer" else None

	def sql(self, q, a=None, as_dict=False):
		if "for update" in q:
			self.khoa.append(a)
			return []
		if "tabVan Don" in q:
			# Như SQL thật: từng dòng cùng số, mới nhất trước, có LIMIT.
			duoi = a[0].lstrip("%")
			ds = [Doi(v) for v in self.van_don if v["sdt"].endswith(duoi) and v.get("dia_chi")
				and ("ifnull(kenh" not in q or (v.get("kenh") or "") != a[1])]
			ds.sort(key=lambda v: str(v.get("ngay_giao") or ""), reverse=True)
			return ds[:int(q.split("limit")[-1])]
		if "tabCustomer" in q:
			return [Doi(name=m, mobile_no=x["mobile_no"]) for m, x in self.khach.items() if not x.get("disabled") and x.get("mobile_no")]
		return []

	def get_all(self, dtp, filters=None, pluck=None, **k):
		ds = [r for r in self.so if r["khach"] == filters["khach"]]
		return [r[pluck] for r in ds] if pluck else ds

	def get_doc(self, d):
		kho = self

		class B(Doi):
			def insert(self, **k):
				kho.so.append(dict(self))
				return self
		return B(d)

	def vao(self, vai=("System Manager",)):
		db = types.SimpleNamespace(exists=self.exists, get_value=self.get_value, sql=self.sql,
			commit=lambda *a, **k: setattr(self, "commit", self.commit + 1), rollback=lambda *a, **k: None)
		kho = self
		bo_nho = types.SimpleNamespace(get_value=lambda k: kho.cache.get(k),
			set_value=lambda k, v, expires_in_sec=None: kho.cache.__setitem__(k, json.loads(json.dumps(v))))
		return [um.patch.object(frappe, "db", db), um.patch.object(frappe, "get_all", self.get_all),
			um.patch.object(frappe, "get_doc", self.get_doc), um.patch.object(frappe, "get_roles", lambda *a, **k: list(vai)),
			um.patch.object(frappe, "cache", lambda: bo_nho),
			um.patch.object(frappe, "PermissionError", LoiQuyen, create=True), um.patch.object(frappe, "throw", _nem)]


class LoiQuyen(Exception):
	pass


def _nem(msg, exc=None, *a, **k):
	"""Như Frappe thật: frappe.throw(câu, lớp lỗi) ném đúng lớp lỗi đó."""
	raise (exc or frappe.ValidationError)(msg)


CUA_HANG_GIA = ["9 Đường Cửa Hàng Thử, Phường Thử, Thành phố Thử"]


class Moi:
	def __init__(self, kho, pancake=None, vai=("System Manager",), hang_doi=None):
		self.va = kho.vao(vai) + [um.patch.object(sdc, "_dia_chi_cua_hang", lambda: list(CUA_HANG_GIA), create=True)]
		self.pancake = pancake if pancake is not None else {}
		self.hang_doi = hang_doi if hang_doi is not None else []
		self.goi = []

	def _get(self, url, params=None, timeout=None):
		self.goi.append(dict(params or {}))
		if "hong" in self.pancake and self.pancake["hong"] == (params or {}).get("page_number"):
			raise RuntimeError("Pancake hỏng")
		if "search" in (params or {}):
			data = [kh for kh in self.pancake.get("khach", []) if any(params["search"][-9:] in str(x) for x in kh.get("phone_numbers", []))]
			j = {"data": data}
		else:
			n, tr = params["page_size"], params["page_number"]
			ds = self.pancake.get("khach", [])
			j = {"data": ds[(tr - 1) * n: tr * n], "total_pages": (len(ds) + n - 1) // n}
		return types.SimpleNamespace(raise_for_status=lambda: None, json=lambda: j)

	def __enter__(self):
		req = types.ModuleType("requests")
		req.get = self._get
		from vagabond import lib
		self.va2 = self.va + [
			um.patch.dict(sys.modules, {"requests": req}),
			um.patch.object(lib, "cfg", lambda: Doi(pancake_shop_id="SHOP1")),
			um.patch.object(lib, "key", lambda c, f: "khoa-gia"),
			um.patch.object(frappe, "enqueue", lambda *a, **k: self.hang_doi.append((a, k)), create=True),
		]
		for v in self.va2:
			v.start()
		return self

	def __exit__(self, *a):
		for v in reversed(self.va2):
			v.stop()


def _kh_pancake(so, *dc):
	return {"phone_numbers": [so], "shop_customer_addresses": [{"full_address": x, "full_name": "Người Thử"} for x in dc]}


@ca("v751 gom khi nối khách: Vận đơn trước, Pancake sau, không trùng, khoá hồ sơ khách trước khi đọc sổ; sổ đã có thì không gom lại khi mở sổ")
def _gom():
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}, "KH-2": {"mobile_no": ""}})
	kho.van_don = [{"sdt": "84900000001", "dia_chi": "12 Đường Thử, Phường Thử", "phuong": "Phường Thử", "lat": 10.7, "lng": 106.7, "ngay_giao": "2026-11-01"},
		{"sdt": "0900000001", "dia_chi": "12 Đường Thử, Phường Thử", "ngay_giao": "2026-11-20"},
		{"sdt": "0911111111", "dia_chi": "99 Đường Người Khác, Phường Khác"}]
	pc = {"khach": [_kh_pancake("0900000001", "12 duong thu, phuong thu", "7 Đường Mới, Xã Thử Ba")]}
	with Moi(kho, pc):
		la("thêm 2 dòng (một Vận đơn, một Pancake mới)", sdc.gom_cho_khach("KH-1"), 2)
		la("nguồn từng dòng", [(r["dia_chi"], r["nguon"]) for r in kho.so],
			[("12 Đường Thử, Phường Thử", "Vận đơn"), ("7 Đường Mới, Xã Thử Ba", "Pancake")])
		la("dòng Vận đơn mang số lần, toạ độ, phường", (kho.so[0]["so_lan"], kho.so[0]["lat"], kho.so[0]["phuong"]), (2, 10.7, "Phường Thử"))
		la("phường của dòng Pancake tách từ chữ", kho.so[1]["phuong"], "Xã Thử Ba")
		la("chỉ dòng đầu là mặc định", [r["mac_dinh"] for r in kho.so], [1, 0])
		dung("đã khoá hồ sơ khách trước khi đọc sổ", kho.khoa and kho.khoa[0] == "KH-1")
		dung("không lấy Vận đơn của số khác", all("Người Khác" not in r["dia_chi"] for r in kho.so))
		la("chạy lại: không thêm trùng", sdc.gom_cho_khach("KH-1"), 0)
		la("mở sổ khi sổ đã có: không gom lại", sdc.gom_cho_khach("KH-1", chi_khi_trong=True), 0)
		la("khách không có số: không gom", sdc.gom_cho_khach("KH-2"), 0)
		la("khách không có: không gom", sdc.gom_cho_khach("KH-LA"), 0)


@ca("v751 gom tối đa 20 dòng một lượt; nối khách xếp việc nền sau commit, khoá việc theo khách")
def _tran_va_noi():
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}})
	pc = {"khach": [_kh_pancake("0900000001", *["%d Đường Thử Số, Phường Thử" % i for i in range(1, 31)])]}
	with Moi(kho, pc):
		la("thêm tối đa 20", sdc.gom_cho_khach("KH-1"), 20)
		la("lượt sau thêm phần còn lại", sdc.gom_cho_khach("KH-1"), 10)
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}})
	kho.van_don = [{"sdt": "0900000001", "dia_chi": "%d Đường Vận Đơn, Phường Thử" % i, "ngay_giao": "2026-11-%02d" % (i % 28 + 1)} for i in range(30)]
	with Moi(kho, {"khach": []}):
		la("Vận đơn 30 địa chỉ: lượt đầu 20 (Codex #689)", sdc.gom_cho_khach("KH-1"), 20)
		la("Vận đơn: lượt sau lấy 10 địa chỉ còn lại", sdc.gom_cho_khach("KH-1"), 10)
	hd = []
	kho2 = Kho()
	from vagabond import hop_thu_khach as hk
	with Moi(kho2, hang_doi=hd):
		with um.patch.object(frappe.db, "set_value", lambda *a, **k: None, create=True), \
				um.patch.object(frappe.db, "get_value", lambda *a, **k: "Chị Thử"), \
				um.patch.object(frappe.db, "exists", lambda *a, **k: True):
			hk._gan_khach("HT-1", "KH-9", "0900000009")
	la("xếp đúng một việc gom", [a[0] for a, _k in hd], ["vagabond.so_dia_chi.gom_nen"])
	k = hd[0][1]
	la("sau commit, theo khách, không trùng việc", (k.get("khach"), k.get("enqueue_after_commit"), k.get("job_id"), k.get("deduplicate")),
		("KH-9", True, "gom_dc_KH-9", True))


@ca("v751 nhập sổ từ Pancake: chỉ khách có hồ sơ, số trùng hai hồ sơ bỏ, khách lẻ bỏ, đọc hết mọi trang, ghi tiến độ; chỉ quản trị hệ thống")
def _nhap():
	try:
		from vagabond.ban_hang import KHACH_LE
	except ImportError:
		# Máy CI không có requests: ban_hang kéo nó ở đầu tệp. Nạp với bản rỗng, chỉ cần hằng số.
		with um.patch.dict(sys.modules, {"requests": types.ModuleType("requests")}):
			from vagabond.ban_hang import KHACH_LE
	kho = Kho({"KH-1": {"mobile_no": "0900000001"}, "KH-2": {"mobile_no": "0900000002"}, "KH-3": {"mobile_no": "+84900000002"},
		KHACH_LE: {"mobile_no": "0900000004"}, "KH-5": {"mobile_no": "0900000005", "disabled": 1}})
	ds = [_kh_pancake("0900000099", "1 Đường Lạ, Phường Lạ") for _ in range(150)]
	ds[3] = _kh_pancake("0900000001", "1 Đường Một, Phường Thử", "2 Đường Hai, Phường Thử")
	ds[120] = _kh_pancake("0900000002", "3 Đường Trùng, Phường Thử")
	ds[121] = _kh_pancake("0900000004", "4 Đường Khách Lẻ, Phường Thử")
	ds[149] = _kh_pancake("0900000005", "5 Đường Đã Tắt, Phường Thử")
	with Moi(kho, {"khach": ds}) as m:
		sdc._nhap_nen()
		la("đọc đủ 2 trang", [g["page_number"] for g in m.goi], [1, 2])
		la("chỉ khách có hồ sơ được thêm", sorted({r["khach"] for r in kho.so}), ["KH-1"])
		la("số trùng hai hồ sơ, khách lẻ, khách đã tắt: bỏ", len(kho.so), 2)
		td = sdc.tien_do()
		la("tiến độ", {k: td.get(k) for k in ("dang_chay", "xong", "trang", "tong_trang", "khach", "them")},
			{"dang_chay": 0, "xong": 1, "trang": 2, "tong_trang": 2, "khach": 1, "them": 2})
		sdc._nhap_nen()
		la("nhập lại: không thêm trùng", len(kho.so), 2)
	kho2 = Kho({"KH-1": {"mobile_no": "0900000001"}})
	with Moi(kho2, {"khach": [_kh_pancake("0900000001", "1 Đường Một, Phường Thử")] * 150, "hong": 2}):
		sdc._nhap_nen()
		td = sdc.tien_do()
		dung("Pancake hỏng giữa chừng: dừng, có câu lỗi, giữ phần đã ghi", td.get("dang_chay") == 0 and "trang 2" in (td.get("loi") or "") and len(kho2.so) == 1)
	hd = []
	kho3 = Kho()
	with Moi(kho3, hang_doi=hd, vai=("Sales User",)):
		nem("Sales không bấm được nhập", sdc.nhap_tu_pancake, frappe.PermissionError)
		la("Sales không đọc được tiến độ", sdc.tien_do(), {})
		la("không xếp việc", hd, [])
	with Moi(kho3, hang_doi=hd):
		la("quản trị: xếp việc", sdc.nhap_tu_pancake()["ok"], 1)
		la("đang chạy: bấm lại không xếp thêm", sdc.nhap_tu_pancake()["ok"], 0)
		la("một việc, hàng dài, khoá job", [(a[0], k.get("queue"), k.get("job_id")) for a, k in hd],
			[("vagabond.so_dia_chi._nhap_nen", "long", "nhap_dc_pancake")])
	dung("hai hàm gọi từ màn có trong cửa ngõ", getattr(sdc.nhap_tu_pancake, "__vgb_methods__", None) == ["POST"])


@ca("v751 thẻ Tạo đơn chạy thật trong node: viền đỏ đúng ô thiếu, dòng Còn thiếu nhảy tới ô, gợi ý Goong điền phường; danh sách cập nhật khi khung chat có tin mới; bỏ chữ Pickup ở ô cửa hàng; hàng chip lọc một dòng")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tao_don_751.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-800:]}
	la("không lỗi", kq.get("loi"), None)
	la("viền đỏ đúng ô", kq.get("vien"), ["cua_hang", "dia_chi", "khung_gio", "sdt", "ten"])
	la("chữ Cần điền / Cần chọn", kq.get("chu_can"), {"cua_hang": "Cần chọn", "dia_chi": "Cần chọn", "khung_gio": "Cần chọn", "sdt": "Cần điền", "ten": "Cần điền"})
	la("dòng lỗi đứng đầu không có nút, dòng thiếu có nút tới ô", kq.get("dong_thieu"), ["", "ten", "sdt", "cua_hang", "dia_chi", "khung_gio"])
	la("bấm dòng thiếu: cuộn tới ô tên", kq.get("cuon_toi"), "hk_ten")
	la("điền đủ: hết viền đỏ", kq.get("vien_sau"), [])
	la("gợi ý Goong: lời trả cũ không vẽ đè, chọn gợi ý điền phường, tỉnh, toạ độ", kq.get("goi_y"),
		{"so_dong": 1, "chu": "12 Đường Thử, Phường Thử Một, Thành phố Thử", "phuong": "Phường Thử Một", "tinh": "Thành phố Thử", "lat": 10.5})
	la("gõ sửa sau khi chọn: bỏ toạ độ", kq.get("sua_bo_toa"), None)
	la("dòng vị trí: Đã có khi mở lại, Chưa có ngay khi gõ sửa", kq.get("chu_vi_tri"), [1, 1])
	la("tin mới trong khung chat: tải lại danh sách ngay", kq.get("tin_moi"), 1)
	la("ô cửa hàng không còn chữ Pickup: giao tận nơi là nơi làm và giao", kq.get("ten_cua_hang"),
		{"giao": "Làm và giao từ 9TCV", "tai_quay": "Khách nhận tại 9TCV"})
	la("Codex #689: chi tiết địa chỉ tới sau khi Sales gõ tiếp: không ghi đè chữ, phường, toạ độ", kq.get("chi_tiet_cu", {}).get("go_tiep"),
		{"chu": "15 Đường Mới lầu 2", "phuong": "Phường Cũ", "lat": None})
	la("Codex #689: kết quả mới không có phường, tỉnh: hai ô rỗng, không giữ của địa chỉ trước", kq.get("chi_tiet_cu", {}).get("khong_phuong"),
		{"phuong": "", "tinh": "", "lat": 10.9})
	dk = kq.get("doi_kenh") or {}
	la("đổi kênh trả lời lúc đang soạn: nháp sang kênh đó (Codex #1041)", (dk.get("chua_go"), dk.get("doi")), (["IG"], ["IG"]))
	la("đổi kênh: chữ đang gõ giữ nguyên và đã lưu", dk.get("chu"), ["Chị Thử Hai", "Chị Thử Hai"])
	la("lên đơn ở kênh vừa đổi", dk.get("len_don"), ["IG"])
	la("hàng chip một dòng: lăn chuột lướt ngang, tới mép thì trả cho trang", kq.get("luot_ngang"), [120, 300, 2, 2])
