# -*- coding: utf-8 -*-
"""v757: Chat tư vấn khách, tiền của đơn đã lên và xem lại đơn (góp ý quầy 09/12/2026).

Khách đã chuyển khoản mà thẻ Tạo đơn vẫn "đã gửi mã QR", chip hội thoại vẫn Thanh toán: tiền đã về
sao kê nhưng Pancake không đánh dấu đơn đã trả, và hệ thống không có bước nào đổi trạng thái. Ca chốt:
  - phần thuần: chip tiền, khớp dòng sao kê theo nội dung chuyển khoản của mã QR, hội thoại đã trả hết,
    bảng xem lại đơn;
  - đọc tiền các đơn: đơn Pancake theo yêu cầu QR đã trả hoặc dòng sao kê khớp, đơn ERP theo phiếu thu;
  - nhịp 5 phút: mọi đơn trả online đã trả thì hội thoại sang Đã nhận, một dòng nội bộ; yêu cầu QR
    khớp sao kê thành Đã thanh toán; Sales vừa đổi giai đoạn tay thì không đè;
  - màn hình chạy thật trong node (hanh_vi/xem_don_757.js).

Mọi tên, số điện thoại, địa chỉ, mã đơn, nội dung chuyển khoản trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import re
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import hop_thu_thuan as t  # noqa: E402

ND = "ABCD1234EFGH5678"


@ca("v757 chip tiền của đơn đã lên: đã trả, chờ khách trả, chưa gửi mã, trả khi nhận, huỷ")
def _chip():
	la("đã trả", t.tt_tien("chuyen_khoan", True, True), {"ma": "da_tra", "chu": "Đã trả tiền", "mau": "xa"})
	la("chờ trả", t.tt_tien("chuyen_khoan", False, True)["ma"], "cho_tra")
	la("chưa gửi mã", t.tt_tien("chuyen_khoan", False, False)["ma"], "chua_gui")
	la("tiền mặt", t.tt_tien("tien_mat", False, False)["chu"], "Trả khi nhận")
	la("huỷ thắng mọi thứ", t.tt_tien("chuyen_khoan", True, True, huy=True)["ma"], "da_huy")
	dung("mỗi chip có chữ có dấu và màu", all(c and m for c, m in t.TIEN.values()))


@ca("v757 khớp dòng sao kê theo nội dung chuyển khoản của mã QR: bỏ dấu cách, gạch, hoa thường; tiền đủ; nội dung ngắn không khớp")
def _khop():
	dong = {"deposit": 870000, "description": "QR - abcd 1234-efgh 5678 FT0000 chuyen tien", "reference_number": ""}
	dung("mô tả có nội dung (cách, gạch, chữ thường)", t.khop_sao_ke(ND, 870000, dong))
	dung("nội dung của mã có cách, gạch", t.khop_sao_ke("abcd-1234 efgh5678", 870000, dong))
	dung("số tham chiếu có nội dung", t.khop_sao_ke(ND, 870000, {"deposit": 900000, "description": "", "reference_number": ND}))
	dung("tiền thiếu: không", not t.khop_sao_ke(ND, 870000, dict(dong, deposit=869000)))
	dung("nội dung khác: không", not t.khop_sao_ke("ZZZZ9999YYYY8888", 870000, dong))
	dung("nội dung rỗng: không", not t.khop_sao_ke("", 870000, dong))
	dung("nội dung ngắn dưới 8 ký tự: không", not t.khop_sao_ke("AB12", 870000, {"deposit": 870000, "description": "AB12"}))
	dung("số của mã bằng 0: không", not t.khop_sao_ke(ND, 0, dong))


@ca("v757 hội thoại đã trả hết: mọi đơn trả online đều đã trả; đơn huỷ, trả khi nhận không tính; không có đơn online thì không")
def _tra_het():
	m = lambda *ds: [{"ma": x} for x in ds]  # noqa: E731
	dung("hai đơn đều trả", t.ht_da_tra_het(m("da_tra", "da_tra")))
	dung("một đơn còn chờ", not t.ht_da_tra_het(m("da_tra", "cho_tra")))
	dung("đơn chưa gửi mã cũng giữ lại", not t.ht_da_tra_het(m("da_tra", "chua_gui")))
	dung("huỷ, trả khi nhận không tính", t.ht_da_tra_het(m("da_tra", "da_huy", "khi_nhan")))
	dung("chỉ có đơn tiền mặt: không", not t.ht_da_tra_het(m("khi_nhan")))
	dung("rỗng: không", not t.ht_da_tra_het([]))


@ca("v757 bảng xem lại đơn: đủ món, ngày, giờ, cách nhận, người nhận khác, lời chúc, cách trả; nhận tại quầy thì không có địa chỉ, phí giao")
def _ve_don():
	d = Doi(name="DHT-1", ma_don="90001", tong=870000, gui_luc=datetime.datetime(2026, 12, 9, 12, 3), phieu_dat="", link_tt="/tt")
	p = {"ten": "Chị Thử", "sdt": "0900000001", "ngay": "2026-12-24", "khung_gio": "13h - 15h", "tai_quay": 0, "cua_hang": "d1",
		"dia_chi": "5 Đường Thử", "nguoi_nhan_la_nguoi_dat": 0, "ten_nhan": "Anh Nhận", "sdt_nhan": "0900000003",
		"mon": [{"ma": "M1", "sl": 2, "ten": "Bánh Thử", "gia": 425000, "anh": "/a.jpg"}], "phi_giao": 20000,
		"loi_chuc": "Mừng Giáng sinh", "thanh_toan": "chuyen_khoan"}
	v = t.ve_don(d, p, t.tt_tien("chuyen_khoan", True, True), {"D1": "9TCV"})
	la("đầu đơn", [v["ma_don"], v["tong"], v["noi_len"], v["gui_luc"]], ["90001", 870000, "Pancake", "2026-12-09 12:03:00"])
	la("nhận bánh", [v["ngay"], v["khung_gio"], v["cua_hang"], v["dia_chi"], v["nguoi_nhan"]],
		["2026-12-24", "13h - 15h", "Làm và giao từ 9TCV", "5 Đường Thử", "Anh Nhận · 0900000003"])
	la("món", v["mon"], [{"ten": "Bánh Thử", "sl": 2, "gia": 425000, "anh": "/a.jpg"}])
	la("tiền, lời chúc, cách trả", [v["phi_giao"], v["loi_chuc"], v["thanh_toan"], v["tien"]["ma"]],
		[20000, "Mừng Giáng sinh", "Chuyển khoản QR", "da_tra"])
	q = dict(p, tai_quay=1)
	v = t.ve_don(dict(d, phieu_dat="SO-1"), q, t.tt_tien("tien_mat", False), {"D1": "9TCV"})
	la("tại quầy", [v["cua_hang"], v["dia_chi"], v["nguoi_nhan"], v["phi_giao"], v["noi_len"]],
		["Khách nhận tại 9TCV", "", "", 0, "ERP"])
	# Codex #693: miễn phí giao và giảm giá theo MỘT nơi tính tinh_tong, khớp tổng đơn đã lưu.
	v = t.ve_don(d, dict(p, mon=[{"ma": "M1", "sl": 1, "gia": 100000}], phi_giao=30000, mien_phi=1, giam=10000),
		t.tt_tien("chuyen_khoan", False))
	la("miễn phí giao, giảm giá", [v["phi_giao"], v["mien_phi"], v["giam"]], [0, 1, 10000])
	v = t.ve_don(d, dict(p, phi_giao=30000, mien_phi=0, giam=0), t.tt_tien("chuyen_khoan", False))
	la("phí giao thường, không giảm", [v["phi_giao"], v["mien_phi"], v["giam"]], [30000, 0, 0])
	v = t.ve_don(d, {}, t.tt_tien("", False))
	la("dữ liệu rỗng không lỗi", [v["ngay"], v["mon"], v["cua_hang"], v["thanh_toan"]], ["", [], "", ""])


# ------------------------------------------------------------------ chạm Frappe (bản giả)

def _chieu(x, cot):
	"""Chỉ trả các cột câu đọc xin, như MariaDB (Codex #1062: bản giả trả đủ cột nên không thấy cột bị quên)."""
	return Doi({k: x.get(k) for k in cot})


class _Kho:
	"""Bảng giả: hội thoại, đơn chat, yêu cầu QR, sao kê. Ghi lại mọi lần ghi."""

	def __init__(self, ht, don, yc, sao_ke, gd_khi_khoa=None, yc_khi_khoa=None, don_khi_khoa=None):
		self.ht = ht
		self.don_khi_khoa = don_khi_khoa or []
		self.don = don
		self.yc = yc
		self.sao_ke = sao_ke
		self.gd_khi_khoa = gd_khi_khoa
		self.yc_khi_khoa = yc_khi_khoa or {}
		self.ghi = []
		self.tin = []
		self.loi = []

	def get_all(self, dt, filters=None, fields=None, pluck=None, **k):
		f = filters or {}
		if dt == "Vagabond Hoi Thoai":
			ds = [h for h in self.ht if h["giai_doan"] == f.get("giai_doan")]
			if "name" in f:
				ds = [h for h in ds if h["name"] in f["name"][1]]
			return [h["name"] for h in ds] if pluck else ds
		if dt == "Vagabond Don Hop Thu":
			ds = [Doi(x) for x in self.don if x["hoi_thoai"] == f.get("hoi_thoai") and x["trang_thai"] == "Đã lên đơn"]
			if "gui_luc" in f:
				ds = [x for x in ds if x["gui_luc"] >= f["gui_luc"][1]]
			return [_chieu(x, fields) for x in ds]
		if dt == "Vagabond Yeu Cau TT":
			return [Doi(y) for y in self.yc if y["ma_don"] in f["ma_don"][1] and y["tinh_trang"] != "Da huy"]
		raise AssertionError("bảng lạ " + dt)

	def sql(self, q, a=None, as_dict=False, **k):
		if "`tabBank Transaction`" in q:
			assert "docstatus = 1" in q and "creation >=" in q
			# LIKE thật: % khớp chuỗi bất kỳ, so không phân biệt hoa thường.
			m = re.compile("^" + ".*".join(re.escape(p) for p in a["m"].split("%")) + "$", re.S | re.I)
			return [Doi(g) for g in self.sao_ke if g["creation"] >= a["tu"] and g["deposit"] >= a["tien"]
				and (m.match(g["description"].upper()) or m.match(g["reference_number"].upper()))]
		if "vgb_thq_so > 0" in q:
			# v1010: khoản quầy thu hộ theo mã đơn.
			return [Doi(pancake_id=m, vgb_thq_so=1) for m in getattr(self, "quay_thu", []) if m in a["ma"] and "Thu Ho Don" in q]
		if "Vagabond Yeu Cau TT" in q and "for update" in q:
			for y in self.yc:
				if y["name"] in self.yc_khi_khoa:
					y["tinh_trang"] = self.yc_khi_khoa[y["name"]]
			if "ma_don in" in q:
				return [Doi(y) for y in self.yc if y["ma_don"] in a["ma"] and y["tinh_trang"] != "Da huy"]
			return [(y["tinh_trang"],) for y in self.yc if y["name"] == a[0]]
		if "Vagabond Don Hop Thu" in q and "for update" in q:
			self.don.extend(self.don_khi_khoa)
			self.don_khi_khoa = []
			cot = [c.strip() for c in q.split("select", 1)[1].split("from", 1)[0].split(",")]
			return [_chieu(x, cot) for x in self.don if x["hoi_thoai"] == a["ht"] and x["trang_thai"] == "Đã lên đơn"
				and x["gui_luc"] >= a["moc"]]
		if "Vagabond Hoi Thoai" in q and "for update" in q:
			if self.gd_khi_khoa is not None:
				return [(self.gd_khi_khoa,)]
			return [(h["giai_doan"],) for h in self.ht if h["name"] == a[0]]
		raise AssertionError("câu lạ " + q)

	def set_value(self, dt, name, k, v=None, **kw):
		self.ghi.append((dt, name, k if isinstance(k, dict) else {k: v}))
		bang = {"Vagabond Yeu Cau TT": self.yc, "Vagabond Hoi Thoai": self.ht}.get(dt, [])
		for r in bang:
			if r["name"] == name:
				r.update(k if isinstance(k, dict) else {k: v})


def _chay(kho, ham, *a, tom_tat=None):
	from vagabond import don_chat_erp, hop_thu_don as hd

	class _Tin:
		def __init__(self, d):
			self.d = d

		def insert(self, **k):
			kho.tin.append(self.d)

	va = [um.patch.object(frappe, "get_all", kho.get_all), um.patch.object(frappe.db, "sql", kho.sql, create=True),
		um.patch.object(frappe.db, "set_value", kho.set_value, create=True),
		um.patch.object(frappe.db, "commit", lambda: None, create=True), um.patch.object(frappe.db, "rollback", lambda: None, create=True),
		um.patch.object(frappe, "get_doc", _Tin),
		um.patch.object(frappe, "log_error", lambda *x, **k: kho.loi.append(k.get("title")), create=True),
		um.patch.object(frappe, "get_traceback", lambda *x, **k: "tb", create=True),
		um.patch.object(hd, "_gia_mon", lambda ds: {m: {"ten": "Tên " + m, "gia": 1000, "anh": ""} for m in ds}),
		um.patch.object(hd, "now_datetime", lambda: datetime.datetime(2026, 12, 9, 13, 0)),
		um.patch.object(frappe.utils, "add_days", lambda d, n: d + datetime.timedelta(days=n), create=True),
		um.patch.object(don_chat_erp, "tom_tat", tom_tat or (lambda so, khoa=False: None))]
	for v in va:
		v.start()
	try:
		return ham(*a)
	finally:
		for v in reversed(va):
			v.stop()


def _don(name, ma, ht="HT-1", pt="chuyen_khoan", phieu="", link="/tt", luc=datetime.datetime(2026, 12, 9, 12, 3)):
	return {"name": name, "ma_don": ma, "tong": 870000, "gui_luc": luc, "link_tt": link, "phieu_dat": phieu, "hoi_thoai": ht,
		"trang_thai": "Đã lên đơn", "du_lieu": json.dumps({"thanh_toan": pt, "mon": [{"ma": "M1", "sl": 1}]})}


def _yc(name, ma, nd=ND, tt="Cho thanh toan", luc=datetime.datetime(2026, 12, 9, 12, 3, 30)):
	return {"name": name, "ma_don": ma, "so_tien": 870000, "noi_dung_ck": nd, "tinh_trang": tt, "creation": luc}


def _sk(name, nd=ND, tien=870000, luc=datetime.datetime(2026, 12, 9, 12, 5, 11)):
	return {"name": name, "deposit": tien, "description": "CK " + nd + " FT0001", "reference_number": "", "creation": luc}


@ca("v757 tiền các đơn: Pancake theo yêu cầu QR đã trả hoặc dòng sao kê khớp (về sau lúc tạo mã), ERP theo phiếu thu, tiền mặt trả khi nhận")
def _tien():
	from vagabond import hop_thu_don as hd

	don = [_don("D1", "90001"), _don("D2", "90002"), _don("D3", "90003"), _don("D4", "90004", pt="tien_mat"),
		_don("D5", "CHT2612D0001", phieu="SO-5"), _don("D6", "CHT2612D0002", phieu="SO-6")]
	kho = _Kho([], don, [_yc("Y1", "90001", tt="Da thanh toan"), _yc("Y2", "90002"), _yc("Y3", "90003", nd="ZZZZ9999YYYY8888")],
		[_sk("BT-1"), _sk("BT-0", nd="ZZZZ9999YYYY8888", luc=datetime.datetime(2026, 12, 9, 11, 0))])

	def tt(so, khoa=False):
		return {"SO-5": {"da_chuyen": 870000, "con_lai": 0, "huy": 0}, "SO-6": {"da_chuyen": 0, "con_lai": 870000, "huy": 0}}[so]

	ds = [Doi(x, _p=json.loads(x["du_lieu"])) for x in don]
	kq = _chay(kho, hd.tien_cac_don, ds, tom_tat=tt)
	la("chip từng đơn", {k: v["ma"] for k, v in kq.items()},
		{"D1": "da_tra", "D2": "da_tra", "D3": "cho_tra", "D4": "khi_nhan", "D5": "da_tra", "D6": "cho_tra"})
	la("đơn khớp sao kê ghi cặp yêu cầu, dòng", kq["D2"]["yc_khop"], [("Y2", "BT-1")])
	la("dòng sao kê có trước lúc tạo mã không khớp", kq["D3"]["yc_khop"], [])
	# Codex #693: ngân hàng chèn dấu cách, gạch vào giữa mã: bước lọc SQL vẫn giữ dòng đó.
	kho = _Kho([], [], [], [dict(_sk("BT-7"), description="MBVCB.123 ABCD 1234-EFGH 5678 chuyen tien"),
		dict(_sk("BT-8"), description="ABCD 1234-EFGH 5679")])
	la("lọc SQL giữ dòng có dấu phân cách, khớp đúng một dòng", _chay(kho, hd._sao_ke_khop, Doi(_yc("Y7", "90007"))), "BT-7")
	la("mẫu lọc đặt % giữa từng ký tự", t.mau_loc_ck("ab-12 cd34"), "%A%B%1%2%C%D%3%4%")
	# Codex #693: đơn đã lên giữ giá, tên đã lưu lúc lên đơn (giá danh mục đổi, món ngừng bán);
	# chỉ ô còn thiếu mới lấy từ danh mục; giá 0 đã lưu vẫn là 0.
	x = {"du_lieu": json.dumps({"mon": [{"ma": "M1", "sl": 1, "ten": "Bánh cũ", "gia": 900000, "anh": "/a.jpg"},
		{"ma": "M2", "sl": 2, "gia": 0}, {"ma": "M3", "sl": 1}]})}
	p = _chay(kho, hd._du_lieu, x)
	la("giữ giá đã lưu, bổ sung ô thiếu", [(m["ten"], m["gia"], m["anh"]) for m in p["mon"]],
		[("Bánh cũ", 900000, "/a.jpg"), ("Tên M2", 0, ""), ("Tên M3", 1000, "")])
	la("chỉ đọc: không ghi gì", kho.ghi, [])


@ca("v757 nhịp 5 phút: mọi đơn online đã trả thì hội thoại sang Đã nhận kèm một dòng nội bộ; yêu cầu QR khớp sao kê thành Đã thanh toán; còn đơn chờ thì giữ")
def _quet():
	from vagabond import hop_thu_don as hd

	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}, {"name": "HT-2", "giai_doan": "Thanh toán"},
		{"name": "HT-3", "giai_doan": "Tư vấn"}]
	don = [_don("D1", "90001"), _don("D2", "90002", ht="HT-2"), _don("D3", "90003", ht="HT-2"), _don("D4", "90004", ht="HT-3")]
	kho = _Kho(ht, don, [_yc("Y1", "90001"), _yc("Y2", "90002"), _yc("Y3", "90003", nd="ZZZZ9999YYYY8888"), _yc("Y4", "90004")],
		[_sk("BT-1"), _sk("BT-4", nd=ND)])
	so = _chay(kho, hd.quet_tien_chat, ["HT-1", "HT-2", "HT-3"])
	la("một hội thoại chuyển", so, 1)
	la("giai đoạn", {h["name"]: h["giai_doan"] for h in ht}, {"HT-1": "Đã nhận", "HT-2": "Thanh toán", "HT-3": "Tư vấn"})
	la("yêu cầu QR khớp sao kê thành Đã thanh toán (cả đơn hội thoại còn chờ)", {y["name"]: y["tinh_trang"] for y in kho.yc},
		{"Y1": "Da thanh toan", "Y2": "Da thanh toan", "Y3": "Cho thanh toan", "Y4": "Cho thanh toan"})
	la("một dòng nội bộ cho hội thoại chuyển", [(x["hoi_thoai"], x["chieu"], x["nguon"]) for x in kho.tin], [("HT-1", "Nội bộ", "Hệ thống")])
	dung("dòng nội bộ có mã đơn", "90001" in kho.tin[0]["noi_dung"])
	# Chạy lại: không ghi thêm dòng nội bộ, không đổi gì.
	so = _chay(kho, hd.quet_tien_chat, ["HT-1", "HT-2", "HT-3"])
	la("chạy lại: không chuyển thêm, không thêm dòng", [so, len(kho.tin)], [0, 1])


@ca("v757 nhịp 5 phút: Sales vừa đổi giai đoạn tay (đọc lại sau khoá) thì không đè; đơn quá 30 ngày không giữ; lỗi một hội thoại ghi Error Log, hội thoại khác vẫn chạy")
def _quet_bien():
	from vagabond import hop_thu_don as hd

	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}]
	kho = _Kho(ht, [_don("D1", "90001")], [_yc("Y1", "90001")], [_sk("BT-1")], gd_khi_khoa="Tư vấn")
	la("Sales đổi tay giữa chừng: không đè", [_chay(kho, hd.quet_tien_chat, ["HT-1"]), ht[0]["giai_doan"], len(kho.tin)], [0, "Thanh toán", 0])
	# Yêu cầu QR vừa bị lượt khác huỷ (mã mới) giữa lúc đọc và lúc khoá: không ghi đè thành Đã thanh toán.
	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}]
	kho = _Kho(ht, [_don("D1", "90001")], [_yc("Y1", "90001")], [_sk("BT-1")], yc_khi_khoa={"Y1": "Da huy"})
	so = _chay(kho, hd.quet_tien_chat, ["HT-1"])
	# Codex #693: yêu cầu huỷ giữa chừng thì đơn không còn tính là đã trả, hội thoại giữ Thanh toán.
	la("yêu cầu huỷ giữa chừng: không ghi đè, hội thoại giữ, không dòng nội bộ",
		[kho.yc[0]["tinh_trang"], so, ht[0]["giai_doan"], len(kho.tin)], ["Da huy", 0, "Thanh toán", 0])
	# Sales lên thêm một đơn chưa trả giữa lúc đọc nhanh và lúc khoá: đọc lại đơn sau khoá.
	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}]
	kho = _Kho(ht, [_don("D1", "90001")], [_yc("Y1", "90001"), _yc("Y9", "90009", nd="ZZZZ9999YYYY8888")], [_sk("BT-1")],
		don_khi_khoa=[_don("D9", "90009")])
	la("đơn mới lên giữa chừng: hội thoại giữ Thanh toán", [_chay(kho, hd.quet_tien_chat, ["HT-1"]), ht[0]["giai_doan"]],
		[0, "Thanh toán"])
	# Đơn ERP: phiếu đặt đọc có khoá trong nhịp; phiếu vừa huỷ ở lượt khác thì không chuyển.
	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}]
	kho = _Kho(ht, [_don("D5", "CHT2612D0001", phieu="SO-5")], [], [])

	def tt(so, khoa=False):
		return {"da_chuyen": 0 if khoa else 870000, "con_lai": 870000 if khoa else 0, "huy": 0}

	la("đơn ERP đọc lại phiếu đặt sau khoá", [_chay(kho, hd.quet_tien_chat, ["HT-1"], tom_tat=tt), ht[0]["giai_doan"]],
		[0, "Thanh toán"])
	kho = _Kho(ht, [_don("D5", "CHT2612D0001", phieu="SO-5")], [], [])
	la("đơn ERP đã trả đủ: chuyển", [_chay(kho, hd.quet_tien_chat, ["HT-1"],
		tom_tat=lambda so, khoa=False: {"da_chuyen": 870000, "con_lai": 0, "huy": 0}), ht[0]["giai_doan"]], [1, "Đã nhận"])
	cu = datetime.datetime(2026, 11, 1, 9, 0)
	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}]
	kho = _Kho(ht, [_don("D1", "90001"), _don("D0", "80000", luc=cu)], [_yc("Y1", "90001"), _yc("Y0", "80000", nd="ZZZZ9999YYYY8888")],
		[_sk("BT-1")])
	la("đơn cũ quá 30 ngày chưa trả không giữ hội thoại", [_chay(kho, hd.quet_tien_chat, ["HT-1"]), ht[0]["giai_doan"]], [1, "Đã nhận"])
	ht = [{"name": "HT-1", "giai_doan": "Thanh toán"}, {"name": "HT-2", "giai_doan": "Thanh toán"}]
	don = [_don("D1", "90001"), _don("D2", "90002", ht="HT-2")]
	don[0]["du_lieu"] = "{hỏng"
	kho = _Kho(ht, don, [_yc("Y1", "90001", nd="ZZZZ9999YYYY8888"), _yc("Y2", "90002")], [_sk("BT-2")])
	goc = hd._du_lieu
	with um.patch.object(hd, "_du_lieu", lambda x: (_ for _ in ()).throw(RuntimeError("hỏng")) if x["name"] == "D1" else goc(x)):
		so = _chay(kho, hd.quet_tien_chat, ["HT-1", "HT-2"])
	la("lỗi một hội thoại: ghi Error Log, hội thoại sau vẫn chuyển", [so, len(kho.loi), ht[1]["giai_doan"]], [1, 1, "Đã nhận"])


@ca("v757 nhịp kiểm tiền đơn chat có trong lịch 5 phút")
def _lich():
	from vagabond import hooks

	dung("lịch 5 phút", "vagabond.hop_thu_don.quet_tien_chat" in hooks.scheduler_events["cron"]["*/5 * * * *"])


@ca("v757 thẻ Tạo đơn và tab Thông tin chạy thật trong node: chip Đã trả tiền, ẩn Gửi lại QR khi đã trả, đơn của khách ở đầu tab, xổ chi tiết tại chỗ, đơn Tạm, Gửi xác nhận (v1082)")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "xem_don_757.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-800:]}
	la("không lỗi", kq.get("loi"), None)
	gx = "Gửi xác nhận"
	la("thẻ Tạo đơn: chip ngày nhận, chip tiền; đã trả thì không có nút QR", kq.get("tao_don"), [
		{"don": "DHT-A", "chip": ["Nhận 24/12", "Đã trả tiền"], "nut": [gx], "ct": 0},
		{"don": "DHT-B", "chip": ["Nhận 24/12", "Chờ khách trả"], "nut": [gx], "ct": 0}])
	la("bấm đơn: xổ chi tiết tại chỗ đủ thông tin", kq.get("xo"), {"thieu": [], "nut": [gx]})
	la("tab Thông tin: đơn nằm trên phần kênh, ghi chú", kq.get("thong_tin"), {"so_don": 2, "dau": 1})
	la("mỗi lúc xổ một đơn; nhận tại quầy không có Giao tới", kq.get("mot_don"), {"mo": [0, 1], "co_quay": 1, "khong_giao": 1})
	la("bấm lần nữa thì thu lại", kq.get("dong_lai"), [0, 0])
	la("đơn Tạm: chip Tạm, nút Xác nhận đơn, không QR, không Gửi xác nhận", kq.get("tam"),
		[{"don": "DHT-T", "chip": ["Nhận 24/12", "Tạm"], "nut": ["Xác nhận đơn"], "ct": 0}])
	la("đơn Tạm xổ ra: thêm Sửa đơn", kq.get("tam_xo"), ["Xác nhận đơn", "Sửa đơn"])
	la("Xác nhận đơn: gọi đúng đơn, nạp lại", kq.get("chot"), {"goi": [["d.xac_nhan_don", {"ma": "DHT-T"}]], "nap_lai": 1})
	la("Gửi xác nhận bấm lại sau lỗi mạng: cùng một khoá", kq.get("xac_nhan"), {"lan": 2, "mot_khoa": 1})
	la("tin trước chưa rõ: hỏi Sales rồi mới gửi, khoá mới", kq.get("chua_ro"), {"chac": [0, 1], "khoa_moi": 1})
	la("chưa có đơn: không vẽ khối rỗng", kq.get("rong"), 1)
	la("miễn phí giao, giảm giá", kq.get("mien_phi"), {"mien": 1, "giam": 1})
	la("chip ngày nhận: hôm nay, mai qua năm mới, khác năm, sắp tới, đã qua, đã huỷ, chưa có", kq.get("chip"),
		["do|Nhận hôm nay", "va|Nhận mai 01/01", "ai|Nhận 05/01/2027", "ai|Nhận 28/12", "xm|Nhận 25/12", "xm|Nhận 28/12", "xm|Chưa có ngày"])
	la("xếp: gần ngày nhận trước, đã qua và đã huỷ xuống dưới", kq.get("xep"), ["gan", "xa", "cu", "huy"])
	la("hơn ba đơn thì gọn, Xem thêm; đơn đang xổ không bị giấu", kq.get("nhieu"), [3, 5, 5])
