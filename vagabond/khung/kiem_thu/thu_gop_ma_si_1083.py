# -*- coding: utf-8 -*-
"""v1083: gộp mã bánh sỉ BAWS về mã bánh lẻ (anh Việt 27/12/2026).

Chốt:
  1. bảng gộp chỉ trỏ mã sỉ về mã lẻ, không mã nào vừa gộp vừa giữ riêng;
  2. giá hợp đồng lấy dòng hoá đơn MỚI NHẤT mỗi (quán, mã lẻ), bỏ giá 0 và cặp đã có giá;
  3. mã còn đơn mở không bị tắt;
  4. Tạo đơn của Chat: quán sỉ trả giá sỉ theo số cái, khách lẻ giữ giá niêm yết, món không
     có giá sỉ giữ giá niêm yết; cửa sổ đơn ERP chỉ tính giá sỉ khi thẻ Tạo đơn đặt cờ quán;
  5. khách gộp (Khách lẻ Online) không bao giờ là quán sỉ.
Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402
from vagabond import gia_si_don as gsd  # noqa: E402
from vagabond import gop_ma_si as g  # noqa: E402


@ca("v1083 bảng gộp: mã sỉ BAWS trỏ về mã lẻ, không trỏ về mã sỉ khác, không trùng danh sách giữ riêng")
def _():
	dung("mọi khoá là mã sỉ", all(k.startswith("BAWS") for k in g.GOP))
	dung("không mã lẻ nào là mã sỉ", not any(v.startswith("BAWS") for v in g.GOP.values()))
	la("gộp và giữ riêng không chồng nhau", set(g.GOP) & set(g.GIU_RIENG), set())
	dung("giữ riêng có lý do", all(g.GIU_RIENG.values()))


def _r(kh, ma, gia, ngay, hd):
	return {"khach": kh, "item_code": ma, "rate": gia, "ngay": ngay, "hoa_don": hd}


@ca("v1083 giá hợp đồng từ lịch sử: dòng mới nhất mỗi (quán, mã lẻ), bỏ giá 0, mã không gộp, cặp đã có giá")
def _():
	gop = {"BAWS1": "BANU1", "BAWS2": "BANU1", "BAWS3": "BANU2"}
	ls = [_r("Q1", "BAWS1", 30000, "2026-12-01", "HD-1"), _r("Q1", "BAWS1", 31000, "2026-12-10", "HD-2"),
		_r("Q1", "BAWS2", 29000, "2026-12-05", "HD-3"), _r("Q2", "BAWS1", 32000, "2026-12-10", "HD-4"),
		_r("Q2", "BAWS3", 0, "2026-12-11", "HD-5"), _r("Q3", "BANU9", 10000, "2026-12-11", "HD-6"),
		_r("Q3", "BAWS3", 50000, "2026-12-11", "HD-7"), _r("", "BAWS3", 50000, "2026-12-11", "HD-8")]
	kq = g.gia_hop_dong_tu_lich_su(ls, gop, {("Q3", "BANU2")})
	la("cặp và giá", {k: v["gia"] for k, v in kq.items()}, {("Q1", "BANU1"): 31000, ("Q2", "BANU1"): 32000})
	la("ghi mã sỉ nguồn", kq[("Q1", "BANU1")]["tu_ma"], "BAWS1")
	# Cùng ngày thì số hoá đơn sau thắng; giá lẻ đồng làm tròn.
	ls = [_r("Q1", "BAWS1", 30000.4, "2026-12-10", "HD-9"), _r("Q1", "BAWS2", 33000, "2026-12-10", "HD-10")]
	la("cùng ngày lấy hoá đơn sau", g.gia_hop_dong_tu_lich_su(ls, gop, set())[("Q1", "BANU1")]["gia"], 30000)
	la("rỗng", g.gia_hop_dong_tu_lich_su([], gop, set()), {})


@ca("v1083 tắt mã sỉ: mã còn đơn mở hay chứng từ nháp không tắt")
def _():
	la("chừa mã đang mở", g.tat_duoc({"BAWS1": "A", "BAWS2": "A", "BAWS3": "B"}, {"BAWS2", "BAWS9"}), ["BAWS1", "BAWS3"])
	la("không đơn mở", g.tat_duoc({"BAWS1": "A"}, set()), ["BAWS1"])


@ca("v1083 khách sỉ: khách gộp không bao giờ là quán sỉ; có giá hợp đồng là quán sỉ; dò theo số chỉ nhận đúng một quán")
def _():
	with mock.patch.object(_fr.db, "exists", lambda *a, **k: True), \
			mock.patch.object(bs, "_dong_gia", lambda kh: [_fr._dict(item_code="BANU1")] if kh == "KH-GIA-1" else []), \
			mock.patch("vagabond.gia_si.bac_cua_khach", lambda kh: None), \
			mock.patch.object(_fr.db, "get_value", lambda *a, **k: 0):
		dung("Khách lẻ Online không phải quán sỉ", not gsd.la_khach_si("Khách lẻ Online"))
		dung("có giá hợp đồng", gsd.la_khach_si("KH-GIA-1"))
		dung("không hợp đồng, không bảng, chưa mở web", not gsd.la_khach_si("KH-LE-1"))
	si = {"KH-SI-1", "KH-SI-2"}
	with mock.patch.object(gsd, "la_khach_si", lambda k: k in si), \
			mock.patch("vagabond.hop_thu_khach.khach_trung_sdt", lambda so, gioi_han=3: [_fr._dict(name=n) for n in {
				"0900000001": ["KH-SI-1", "KH-LE-1"], "0900000002": ["KH-SI-1", "KH-SI-2"], "0900000003": ["KH-LE-1"]}[so]]):
		la("hồ sơ đã nối là quán sỉ", gsd.khach_si_cho_don("KH-SI-2", "0900000003"), "KH-SI-2")
		la("hồ sơ lẻ, số trùng đúng một quán", gsd.khach_si_cho_don("KH-LE-1", "0900000001"), "KH-SI-1")
		la("số trùng hai quán không đoán", gsd.khach_si_cho_don(None, "0900000002"), None)
		la("số khách lẻ", gsd.khach_si_cho_don(None, "0900000003"), None)
		la("không hồ sơ không số", gsd.khach_si_cho_don(None, ""), None)


@ca("v1083 danh sách khách gộp của gia_si_don trùng nguồn gốc khach_hang.KHACH_GOP")
def _():
	import os
	import re

	goc = os.path.join(os.path.dirname(os.path.abspath(bs.__file__)), "khach_hang.py")
	m = re.search(r"^KHACH_GOP = (\{[^\n]*\})", open(goc, encoding="utf-8").read(), re.M)
	la("khách gộp", set(gsd.KHACH_GOP), eval(m.group(1)))


def _bang(kh):
	return {"BANU1": {"gia": 30000, "muc": [[1, 30000], [50, 27000]]}, "BANU2": {"gia": 50000, "muc": [[1, 50000]]}} if kh else {}


@ca("v1083 giá sỉ theo số cái: mức số lượng của quán, món quán không có giá thì không có trong kết quả")
def _():
	with mock.patch.object(bs, "gia_cua_khach", _bang):
		la("dưới mức", gsd.gia_si_theo_sl("KH-SI-1", {"BANU1": 10, "BANU3": 5}), {"BANU1": 30000})
		la("đủ mức", gsd.gia_si_theo_sl("KH-SI-1", {"BANU1": 60, "BANU2": 1}), {"BANU1": 27000, "BANU2": 50000})
		la("không phải quán sỉ", gsd.gia_si_theo_sl(None, {"BANU1": 60}), {})


def _hop_thu_don():
	from vagabond import hop_thu_don as hd

	return hd


@ca("v1083 Tạo đơn: quán sỉ trả giá sỉ, món không có giá sỉ giữ giá niêm yết, khách lẻ giữ giá niêm yết")
def _():
	hd = _hop_thu_don()
	le = {"BANU1": {"ten": "Croissant", "gia": 45000, "anh": ""}, "BANU3": {"ten": "Tart", "gia": 60000, "anh": ""}}
	with mock.patch.object(hd, "_gia_mon", lambda ma: {m: le[m] for m in ma if m in le}), \
			mock.patch.object(bs, "gia_cua_khach", _bang), \
			mock.patch.object(gsd, "khach_si_cho_don", lambda kh, sdt: "KH-SI-1" if (kh == "KH-SI-1" or sdt == "0900000001") else None):
		p = hd._them_gia({"sdt": "0900000001", "mon": [{"ma": "BANU1", "sl": 60}, {"ma": "BANU3", "sl": 2}]})
		la("quán sỉ theo số", [(x["ma"], x["gia"], x.get("gia_si", 0)) for x in p["mon"]], [("BANU1", 27000, 1), ("BANU3", 60000, 0)])
		p = hd._them_gia({"sdt": "", "mon": [{"ma": "BANU1", "sl": 2}]}, "KH-SI-1")
		la("hồ sơ đã nối", [(x["gia"], x.get("gia_si", 0)) for x in p["mon"]], [(30000, 1)])
		p = hd._them_gia({"sdt": "0900000009", "mon": [{"ma": "BANU1", "sl": 60}]})
		la("khách lẻ", [(x["gia"], x.get("gia_si", 0)) for x in p["mon"]], [(45000, 0)])
		p = hd._them_gia({"sdt": "0900000001", "mon": [{"ma": "BAWS1", "sl": 1}]})
		la("món không bán giữ giá 0, không giá sỉ", [(x["gia"], x.get("gia_si", 0)) for x in p["mon"]], [(0, 0)])


@ca("v1083 sổ đơn ERP: chỉ tính giá sỉ khi thẻ Tạo đơn đặt cờ quán sỉ; đơn web (không cờ) luôn giá niêm yết")
def _():
	from vagabond import cua_don

	def get_all(dt, filters=None, **k):
		return [_fr._dict(name=m, item_name="Bánh " + m, standard_rate=45000, image="") for m in filters["name"][1]]
	items = [{"variation_id": "BANU1", "quantity": 60}, {"variation_id": "BANU3", "quantity": 1}]
	with mock.patch.object(_fr, "get_all", get_all), mock.patch.object(bs, "gia_cua_khach", _bang):
		_fr.flags.vgb_khach_si_don = None
		la("đơn web", {m: x["gia"] for m, x in cua_don._san_pham(items).items()}, {"BANU1": 45000, "BANU3": 45000})
		_fr.flags.vgb_khach_si_don = "KH-SI-1"
		try:
			la("đơn quán sỉ", {m: x["gia"] for m, x in cua_don._san_pham(items).items()}, {"BANU1": 27000, "BANU3": 45000})
		finally:
			_fr.flags.vgb_khach_si_don = None


@ca("v1083 thẻ Tạo đơn (chạy thật 97-hop-thu.js trong node): giá máy chủ trả chép vào dòng món, dòng ghi Giá sỉ của quán; quà tặng và món máy chủ không trả giữ nguyên")
def _():
	import json
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "gia_si_tao_don_1083.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("giá từng dòng", k.get("gia"), [["A", 27000, 1], ["B", 60000, 0], ["C", 0, 0], ["D", 10000, 0]])
	la("chữ dòng món", k.get("chu"), ["27.000 đ · Giá sỉ của quán", None, None, "10.000 đ · đã giảm 1.000 đ"])
	la("máy chủ không trả món nào thì không lỗi", k.get("rong"), 1)
	la("sổ đơn ERP không trả giá: giữ giá dòng", k.get("erp"), [30000, 1, None])


@ca("v1083 Codex #1067: dò quán sỉ theo số đọc ĐỦ hồ sơ trùng số, khách lẻ chiếm chỗ trong giới hạn 3 không làm hai quán thành một")
def _():
	trung = ["KH-LE-1", "KH-LE-2", "KH-SI-1", "KH-SI-2"]

	def tim(so, gioi_han=3):
		return [_fr._dict(name=n) for n in trung[:int(gioi_han)]]
	with mock.patch.object(gsd, "la_khach_si", lambda k: k.startswith("KH-SI")), \
			mock.patch("vagabond.hop_thu_khach.khach_trung_sdt", tim):
		la("hai quán cùng số sau hai khách lẻ: không đoán", gsd.khach_si_cho_don(None, "0900000004"), None)
		trung[:] = ["KH-LE-1", "KH-LE-2", "KH-LE-3", "KH-SI-1"]
		la("một quán đứng sau ba khách lẻ vẫn nhận ra", gsd.khach_si_cho_don(None, "0900000004"), "KH-SI-1")
		trung[:] = ["KH-SI-1"] + ["KH-LE-%d" % i for i in range(gsd.TRAN_TRUNG_SO)]
		la("chạm trần số hồ sơ trùng: không đoán", gsd.khach_si_cho_don(None, "0900000004"), None)


@ca("v1083 Codex #1067: xem tổng của thẻ Tạo đơn và Sửa đơn tính giá theo CÙNG hồ sơ khách với lúc lưu, lúc lên đơn")
def _():
	hd = _hop_thu_don()
	from vagabond import hop_thu_khach, sua_don

	goi = []

	def sach(du_lieu, khach=None):
		goi.append(khach)
		return {"mon": [], "phi_giao": 0, "mien_phi": 0, "giam": 0}, []
	with mock.patch.object(hop_thu_khach, "_kiem", lambda *a, **k: None), mock.patch.object(hd, "_sach", sach), \
			mock.patch.object(hd, "_thieu_nhap", lambda *a, **k: []), \
			mock.patch.object(hd, "_ht", lambda ht, cot: _fr._dict(khach="KH-SI-1") if ht == "HT-1" else _fr._dict()), \
			mock.patch.object(sua_don, "_doc", lambda ma, khoa=False: (_fr._dict(khach="KH-SI-2"), {})), \
			mock.patch.object(sua_don, "_p_cu", lambda p: {"mon": []}):
		hd.xem_tong("{}", None, "HT-1")
		hd.xem_tong("{}", None, "")
		sua_don.p_sua("DON-1", "{}")
	la("hồ sơ khách theo từng lần gọi", goi, ["KH-SI-1", None, "KH-SI-2"])


@ca("v1083 Codex #1067: ghi bản sửa đơn (PUT sổ đơn ERP) mang cờ quán sỉ như lúc lên đơn; đơn không có dòng giá sỉ thì cờ rỗng; ra khỏi lượt ghi cờ luôn xoá")
def _():
	import json

	from vagabond import cua_don, lib, pickup, sua_don, tang_qua_don

	co = []

	def put(url, params=None, json=None, timeout=None):
		co.append(getattr(_fr.flags, "vgb_khach_si_don", None))
		return types.SimpleNamespace(status_code=200)
	mods = {"vagabond.don_hang": types.SimpleNamespace(_uuid_tu_ma=lambda c, k, ma, don=None: "u-" + ma,
		_ngay_pancake=lambda m: "2026-12-24T06:00", _gan_giam_pancake=lambda *a: [])}
	d = _fr._dict(name="DHT-1", khach="KH-SI-1", hoi_thoai="", don_pancake="VGB2612E0001", ma_don="VGB2612E0001")

	def p(gia_si):
		return {"mon": [{"ma": "BANU1", "ten": "Croissant", "sl": 2, "gia": 30000, "gia_si": gia_si}], "phi_giao": 0, "mien_phi": 0,
			"giam": 0, "sales": "sales@vi-du.test", "sdt": "0900000001", "cua_hang": "D1", "ngay": "2026-12-28", "khung_gio": "9h - 11h"}
	with mock.patch.dict(sys.modules, dict(mods, requests=types.SimpleNamespace(put=put))), \
			mock.patch.object(lib, "cfg", lambda: _fr._dict(pancake_shop_id="1001")), mock.patch.object(lib, "key", lambda c, k: "k"), \
			mock.patch.object(sua_don, "_pancake", lambda: (_fr._dict(pancake_shop_id="1001"), "k")), \
			mock.patch.object(pickup, "ds", lambda: [{"ma": "D1"}]), \
			mock.patch.object(sua_don.t, "than_don_pancake", lambda *a, **k: {"items": []}), \
			mock.patch.object(sua_don.S, "than_sua_pancake", lambda b: b), \
			mock.patch.object(sua_don.S, "lech_pancake", lambda *a: []), \
			mock.patch.object(sua_don.D, "_ht", lambda ht, cot: _fr._dict()), \
			mock.patch.object(sua_don.D, "nguon_chu", lambda h: ""), mock.patch.object(sua_don.D, "_hoa_don", lambda p, so_erp=False: []), \
			mock.patch.object(cua_don, "qua", lambda r: r), mock.patch.object(cua_don, "la_ma", lambda m: True), \
			mock.patch.object(tang_qua_don, "_doc_don_pancake", lambda *a: {"items": []}), \
			mock.patch.object(_fr.db, "get_value", lambda *a, **k: "Sales"), \
			mock.patch.object(gsd, "khach_si_cho_don", lambda kh, sdt: kh):
		for gs in (1, 0):
			try:
				sua_don._cap_nhat_pancake(d, json.loads(json.dumps(p(gs))), {})
			except Exception:
				pass
	la("cờ lúc PUT", co, ["KH-SI-1", None])
	la("ra khỏi lượt ghi cờ đã xoá", getattr(_fr.flags, "vgb_khach_si_don", None), None)
