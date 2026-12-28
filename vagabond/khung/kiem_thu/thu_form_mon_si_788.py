# -*- coding: utf-8 -*-
"""v788 (kiểm thử Sales 11/12/2026): form đặt bánh không bỏ im lặng món, món sỉ không vào danh mục
bán lẻ của Chat tư vấn khách.

BL-15: Sales gửi form có Croissant Mini (không bán qua trang đặt bánh) hay Panettone (hàng mùa vụ):
khách mở form thấy giỏ trống. Ca chốt: máy chủ báo Sales TRƯỚC khi gửi, liệt kê đủ tên món; Panettone
còn hàng thì nhận; danh mục chưa biết thì không chặn; trang khách kèm tên món để báo phần thiếu
(phần trang chạy thật ở hanh_vi/form_mon_788.mjs, nút Quay lại ở cong_cu/kiem_web_vue_dom.cjs F88).

BL-02: tìm croissant trong Gửi món ra dòng bánh sỉ (mã BAWS, tên đối tác, giá riêng). Ca chốt: MỘT
bộ lọc bán lẻ cho ô Thêm món, gợi ý món, sheet Gửi món; cửa gửi kiểm lại mã; nháp, lên đơn không
nhận mã sỉ.

Mọi tên, mã, số trong ca là dữ liệu giả.
"""

import json
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import form_khach_thuan as F  # noqa: E402

KB = {"chi_hien": 1, "nhom": [{"sizes": [{"ma": "WEB-HN"}]}], "dat_truoc": {"nhom": [{"sizes": [{"ma": "WEB-DT-1"}, {"ma": "WEB-DT-2"}]}]},
	"dac_biet": [{"sizes": [{"ma": "WEB-DB"}]}]}
MV = {"co": 1, "mon": [{"ma": "MUA-PAN", "het": 0}, {"ma": "MUA-HET", "het": 1}]}


# ================================================================ phép thuần

@ca("v788 BL-15 mã trong nhóm bánh trang đặt bánh: đủ mọi cỡ, bỏ dòng hỏng")
def _ma_nhom():
	la("đủ", F.ma_trong_nhom(KB["dat_truoc"]["nhom"] + [None, {"sizes": [{}, "x"]}]), {"WEB-DT-1", "WEB-DT-2"})
	la("rỗng", F.ma_trong_nhom(None), set())


@ca("v788 BL-15 món ngoài danh mục: liệt kê đủ theo thứ tự, không trùng; danh mục chưa biết thì không chặn")
def _ngoai():
	mon = [{"ma": "WEB-DT-1"}, {"ma": "MINI"}, {"ma": "PAN-LA"}, {"ma": "MINI"}, "rac", {}]
	la("đủ món thiếu", F.mon_ngoai_danh_muc(mon, {"WEB-DT-1"}), ["MINI", "PAN-LA"])
	la("chưa biết danh mục", F.mon_ngoai_danh_muc(mon, None), [])
	dung("câu báo có đủ tên và cách gỡ", all(x in F.chu_mon_ngoai(["Croissant Mini", "Panettone Lạ"])
		for x in ("Croissant Mini, Panettone Lạ", "Bỏ món đó khỏi thẻ Tạo đơn", "gửi QR")))


@ca("v788 BL-15 gói mở form kèm tên từng món để trang báo phần thiếu")
def _goi():
	g = F.goi_mo(F.doc_cau_hinh(""), {"mon": [{"ma": "MINI", "sl": 1, "ten": "Croissant Mini"}, {"ma": "X", "sl": 2}]}, [], "")
	la("món", g["mon"], [{"id": "MINI", "qty": 1, "ten": "Croissant Mini"}, {"id": "X", "qty": 2, "ten": "X"}])


# ================================================================ máy chủ trước khi gửi form

class _QuaKiem(Exception):
	pass


def _tao_form(mon, kb=KB, mv=MV):
	"""Chạy form_khach.tao_form tới ngay sau bước kiểm món (lượt huỷ form cũ ném _QuaKiem)."""
	import vagabond as goi
	from vagabond import form_khach as fk
	from vagabond import hop_thu_don, hop_thu_khach

	kb_mod = types.SimpleNamespace(co_the_ban_hom_nay=lambda: kb)
	mv_mod = types.SimpleNamespace(hang_theo_mua=lambda: mv)
	vb = types.SimpleNamespace(cong_tac_bat=lambda: True)
	ten = {"MINI": "Croissant Mini Thử", "PAN-LA": "Panettone Lạ", "MUA-HET": "Panettone Hết", "WEB-DT-1": "Bánh Web"}

	def get_all(dt, filters=None, fields=None, pluck=None, **k):
		if dt == hop_thu_don.DT:
			return [Doi(name="DHT-1", du_lieu=json.dumps({"ten": "Khách Giả", "sdt": "0900000111",
				"mon": [{"ma": m, "sl": 1} for m in mon]}))]
		if dt == "Item":
			return [Doi(name=m, item_name=ten.get(m, m)) for m in filters["name"][1]]
		if dt == fk.DT:
			raise _QuaKiem()
		if dt == hop_thu_khach.DT_TIN:
			return []  # v1082: đọc cách gọi khách để bỏ Anh, Chị khỏi tên trên form
		raise AssertionError("bảng lạ " + dt)

	va = [um.patch.object(hop_thu_khach, "_kiem", lambda *a, **k: None),
		um.patch.object(frappe.db, "get_value", lambda *a, **k: Doi(name="HT-1", khach="", sdt="0900000111", ten_hien="Khách")),
		um.patch.object(frappe.db, "exists", lambda *a, **k: None), um.patch.object(frappe.db, "sql", lambda *a, **k: []),
		um.patch.object(frappe, "get_all", get_all), um.patch.object(fk, "cau_hinh", lambda c=None: F.doc_cau_hinh("")),
		um.patch.object(frappe, "generate_hash", lambda **k: "k" * 12, create=True),
		um.patch.dict("sys.modules", {"vagabond.kiem_banh": kb_mod, "vagabond.mua_vu": mv_mod, "vagabond.trang_banh_vue": vb}),
		um.patch.object(goi, "kiem_banh", kb_mod, create=True), um.patch.object(goi, "mua_vu", mv_mod, create=True),
		um.patch.object(goi, "trang_banh_vue", vb, create=True)]
	for v in va:
		v.start()
	try:
		fk.tao_form("HT-1")
	except _QuaKiem:
		return "qua"
	except frappe.ValidationError as e:
		return str(e)
	finally:
		for v in reversed(va):
			v.stop()
	return "khong_toi"


@ca("v788 BL-15 Gửi form: món không bán qua trang đặt bánh bị chặn TRƯỚC khi tạo link, câu báo đủ tên món")
def _chan():
	kq = _tao_form(["WEB-DT-1", "MINI", "PAN-LA"])
	dung("chặn, có cả hai tên: " + kq, "Croissant Mini Thử, Panettone Lạ" in kq and "Form chưa đặt được" in kq)
	dung("món có trên web không bị kể", "Bánh Web" not in kq)


@ca("v788 BL-15 Gửi form: Panettone mùa còn hàng, bánh có sẵn hôm nay, đặt trước, đặc biệt tuần đều qua; hàng mùa đã hết bị chặn")
def _qua():
	la("qua", _tao_form(["WEB-DT-1", "WEB-HN", "WEB-DB", "MUA-PAN"]), "qua")
	dung("mùa hết", "Panettone Hết" in _tao_form(["MUA-HET"]))
	dung("mùa đã tắt", "MUA-PAN" in _tao_form(["MUA-PAN"], mv={"co": 0, "mon": MV["mon"]}))


@ca("v788 BL-15 Gửi form: trang còn dùng danh mục tĩnh (chưa bật bảng Bánh trên web) thì không chặn, như trước")
def _chua_biet():
	la("không chặn", _tao_form(["MINI"], kb=dict(KB, chi_hien=0)), "qua")


@ca("v788 BL-15 trang khách chạy thật trong node: Panettone vào giỏ, món thiếu báo tên, không báo nhầm lúc đang tải")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "form_mon_788.mjs")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	dung("node: " + (r.stdout[-1500:] + r.stderr[-1500:]).strip(), r.returncode == 0)


# ================================================================ BL-02 món sỉ

@ca("v788 BL-02 mã sỉ: BAWS (hoa thường, khoảng trắng) là sỉ; mã lẻ không")
def _la_si():
	from vagabond import hop_thu_don as hd

	dung("BAWS", hd.la_ma_si("BAWS00123") and hd.la_ma_si(" baws9 "))
	dung("lẻ", not hd.la_ma_si("BAWC00139") and not hd.la_ma_si(None))


@ca("v788 BL-02 một bộ lọc bán lẻ: không chữ thì loại BAWS%; có chữ thì bỏ mã sỉ khỏi kết quả tìm; ô Thêm món và Gửi món cùng dùng")
def _loc():
	from vagabond import dem_nhom, hop_thu_don as hd, hop_thu_khach as hk, tim_kiem

	la("không chữ", hd._loc_ban_le("")["name"], ["not like", "BAWS%"])
	with um.patch.object(tim_kiem, "ten_khop", lambda *a: ["BAWS001", "BAWC001", "BAWS002"]):
		la("có chữ", hd._loc_ban_le("croissant")["name"], ["in", ["BAWC001"]])
	with um.patch.object(tim_kiem, "ten_khop", lambda *a: ["BAWS001"]):
		la("chỉ ra mã sỉ thì rỗng", hd._loc_ban_le("đối tác")["name"], ["in", ["__khong__"]])
	hoi = []
	with um.patch.object(hk, "_kiem", lambda *a, **k: None), um.patch.object(dem_nhom, "dem_theo", lambda dt, c, loc: hoi.append(loc) or {}), \
			um.patch.object(frappe, "get_all", lambda dt, filters=None, **k: hoi.append(filters) or []), \
			um.patch.object(hd, "_the_tu_item", lambda rows: []):
		hd.mon_de_gui()
		hd.tim_mon()
	dung("Gửi món (đếm chip, danh sách) và Thêm món đều loại mã sỉ", len(hoi) == 3 and all(x["name"] == ["not like", "BAWS%"] for x in hoi))


@ca("v1018 ô Thêm món ra dĩa, nĩa tặng và màu bánh 0 đ khi có chữ tìm; món 0 đ khác, mã có giá thì không")
def _khong_tien():
	from vagabond import hop_thu_don as hd, tim_kiem
	from vagabond.bien_nhan_web import MA_DIA as dia, MA_NIA as nia

	mon = {dia: ("Dĩa giả", 0), nia: ("Nĩa giả", 0), "MAU1": ("Chọn bánh màu Xanh Giả, Size 12 cm", 0), "MAU2": ("Chọn bánh màu Đỏ, Size 12 cm", 50000),
		"BAEV1": ("Bánh thiết kế riêng", 0), "BANH": ("Bánh giả", 100000)}
	doc = lambda ds: {m: {"ten": mon[m][0], "gia": mon[m][1], "anh": ""} for m in ds if m in mon}  # noqa: E731
	with um.patch.object(hd, "_gia_mon", doc), um.patch.object(tim_kiem, "ten_khop", lambda *a: list(mon)):
		la("có chữ", [x["ma"] for x in hd._mon_khong_tien("a")], [dia, nia, "MAU1"])
		la("chưa gõ gì", (hd._mon_khong_tien(""), hd._mon_khong_tien(None)), ([], []))
		la("chip trên thẻ", [x["ma"] for x in hd._dia_nia()], [dia, nia])
		mon[nia] = ("Nĩa giả", 2000)
		la("mã đã có giá không còn là đồ tặng", [x["ma"] for x in hd._dia_nia()], [dia])


@ca("v788 BL-02 cửa gửi món: mã sỉ bị chặn có tên mã, không gửi tin nào; thẻ không dựng cho mã sỉ")
def _gui():
	from vagabond import hop_thu_don as hd, hop_thu_khach as hk

	gui = []
	with um.patch.object(hk, "_kiem", lambda *a, **k: None), um.patch.object(hk, "gui_trong_khoa", lambda *a, **k: gui.append(a)), \
			um.patch.object(hd, "the_mon_cua", lambda ds: (_ for _ in ()).throw(AssertionError("không được dựng thẻ"))):
		e = None
		try:
			hk.gui_mon("HT-1", json.dumps(["BAWC001", "BAWS00123"]))
		except frappe.ValidationError as x:
			e = x
	dung("câu báo có mã: " + str(e), "BAWS00123" in str(e) and "bánh sỉ" in str(e))
	la("không gửi", gui, [])
	hoi = []
	with um.patch.object(frappe, "get_all", lambda dt, filters=None, **k: hoi.append(filters["name"][1]) or []), \
			um.patch.object(hd, "_the_tu_item", lambda rows: []):
		hd.the_mon_cua(["BAWC001", "BAWS9"])
	la("thẻ chỉ hỏi mã lẻ", hoi, [["BAWC001"]])


@ca("v788 BL-02 nháp, lên đơn Chat: mã sỉ không có giá bán lẻ nên không qua kiểm món")
def _nhap():
	from vagabond import hop_thu_don as hd

	hoi = []
	with um.patch.object(frappe, "get_all", lambda dt, filters=None, **k: hoi.append(filters["name"][1]) or
			[Doi(name=m, item_name=m, standard_rate=1000, image="") for m in filters["name"][1]]):
		la("chỉ mã lẻ", sorted(hd._gia_mon(["BAWC001", "BAWS9"])), ["BAWC001"])
		la("chỉ mã sỉ thì không hỏi", hd._gia_mon(["BAWS9"]), {})
	la("một lần hỏi", hoi, [["BAWC001"]])
