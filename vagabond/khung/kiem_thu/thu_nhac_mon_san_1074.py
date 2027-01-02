# -*- coding: utf-8 -*-
"""v1074 (anh Việt 26/12/2026): khách đặt Grab, ShopeeFood trúng bánh đã hết vì không ai tắt món. Kiểm bánh nhắc
Sales trong ca tắt, mở món theo từng sàn, từng cửa hàng. Dữ liệu trong ca là dữ liệu giả."""
import datetime
import os
import re
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import nhac_mon_san as g  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))


def _g(gio, phut=0):
	return datetime.datetime(2026, 12, 26, gio, phut)


@ca("v1074 việc cần làm: còn 1, hết, âm thì cần tắt; còn 2 không nhắc; món không bán qua Grab không nhắc; đã tắt mà có bánh lại thì mở")
def _viec():
	con = {"A": 1, "B": 0, "C": -2, "D": 2, "KHONG_GRAB": 0, "E": 5, "F": 1}
	la("ba nhóm", g.can_lam(con, {"A", "B", "C", "D", "E", "F"}, {"E": 1, "F": 1, "NGOAI_BANG": 1}),
		(["A", "B", "C"], ["E"], ["F", "NGOAI_BANG"]))
	la("bảng chưa khai thì không nhắc gì", g.can_lam({}, {"A"}, {}), ([], [], []))


@ca("v1074 món của cửa hàng: có hoá đơn Grab riêng thì chỉ lấy của cửa hàng đó, chưa có thì lấy của mọi cửa hàng")
def _mon():
	d = {"TCV": ["A"], "SALES": ["B", "C"]}
	la("riêng", g.mon_cua_diem(d, "TCV"), {"A"})
	la("chung", g.mon_cua_diem(d, "NVHTN"), {"A", "B", "C"})


@ca("v1074 chuông: chỉ rung khi có món mới, cách nhau 15 phút, ngoài 8 tới 21 giờ thì để dành; món xong rồi hết lại thì báo lại")
def _rung():
	la("lần đầu", g.nen_rung(["t:A"], [], None, _g(10)), (True, {"t:A"}))
	la("món cũ không rung lại", g.nen_rung(["t:A"], ["t:A"], _g(9), _g(10)), (False, {"t:A"}))
	la("món mới sau 14 phút: chưa rung, chưa nhớ", g.nen_rung(["t:A", "t:B"], ["t:A"], _g(9, 46), _g(10)), (False, {"t:A"}))
	la("đủ 15 phút", g.nen_rung(["t:A", "t:B"], ["t:A"], _g(9, 45), _g(10)), (True, {"t:A", "t:B"}))
	la("7:59 để dành", g.nen_rung(["t:A"], [], None, _g(7, 59)), (False, set()))
	la("21:00 để dành", g.nen_rung(["t:A"], [], None, _g(21)), (False, set()))
	la("xong thì quên", g.nen_rung([], ["t:A"], _g(9), _g(10)), (False, set()))
	la("cần mở là việc khác cần tắt", g.nen_rung(["m:A"], ["t:A"], _g(9), _g(10)), (True, {"m:A"}))


@ca("v1074 lịch quét: mỗi cửa hàng một chuông, link mở đúng tab, chỉ Sales trong ca; không ai trong ca thì chờ người vào ca; một cửa hàng lỗi không chặn cửa hàng sau")
def _quet():
	from vagabond import chuong_chat, thong_bao

	kho, goi, loi, lam = {}, [], [], [set()]

	class Cache:
		def get_value(self, k):
			return kho.get(k)

		def set_value(self, k, v, **o):
			kho[k] = v

	def tinh(d, ds_kenh, ngay):
		if d["ma"] == "HONG":
			raise ValueError("lỗi giả")
		return {}, [(k, {}, ((["A", "B"], ["C"], []) if k == "grab" else (["A"], [], [])) if d["ma"] == "TCV" else ([], [], [])) for k in ds_kenh]

	diem = [({"ma": m, "ten_ngan": t}, ["grab", "shopee"]) for m, t in (("HONG", "Hỏng"), ("SALES", "Sales Online"), ("TCV", "District 1"))]
	with patch.object(frappe, "cache", Cache(), create=True), patch.object(frappe, "log_error", lambda *a, **k: loi.append(a[-1])), \
			patch.object(g, "now_datetime", lambda: _g(10)), patch.object(g, "nowdate", lambda: "2026-12-26"), \
			patch.object(g, "get_datetime", lambda x: datetime.datetime.fromisoformat(str(x))), \
			patch.object(g, "cua_hang", lambda: diem), patch.object(g, "_tinh", tinh), \
			patch.object(chuong_chat, "_sales", lambda: ["a@vi-du.test", "b@vi-du.test"]), patch.object(g, "_dang_lam", lambda: lam[0]), \
			patch.object(thong_bao, "gui", lambda *a: goi.append(a) or {"gui": 1}):
		la("chưa ai vào ca", (g.quet(), goi), (0, []))
		lam[0] = {"b@vi-du.test"}
		la("vào ca thì báo", g.quet(), 1)
		la("nội dung", goi, [("b@vi-du.test", "Món trên sàn",
			"District 1: Grab 2 món cần tắt, 1 món mở lại được; ShopeeFood 1 món cần tắt.", "/kiem-banh?diem=TCV", "mon-san-TCV")])
		la("nhịp sau không lặp", (g.quet(), len(goi)), (0, 1))
	la("ghi lỗi cửa hàng hỏng", set(loi), {"nhac_mon_san: quet HONG"})


@ca("v1074 cửa hàng: mỗi điểm chỉ có sàn đã khai trong đối soát hoặc nhận nguồn đơn; điểm không lên sàn nào thì bỏ; sàn khác không ghi được")
def _cua_hang():
	from vagabond import diem_ban, doi_soat_mau

	ds = [{"ma": m, "quay": q} for m, q in (("SALES", ""), ("Q1", "Q1"), ("Q2", "Q2"), ("Q3", "Q3"))]
	with patch.object(diem_ban, "ds", lambda chi_bat=False: ds), patch.object(doi_soat_mau, "GRAB_DIEM", {"g1": "Q1", "g2": "Q2"}), \
			patch.object(doi_soat_mau, "SHOPEE_DIEM", {"s1": "Q1"}), \
			patch.object(diem_ban, "diem_cua_nguon", lambda n: ["SALES"]), patch.object(g, "_duoc", lambda: True), \
			patch.object(frappe, "throw", side_effect=ValueError("chan")), patch.object(g, "_ghi", side_effect=AssertionError("không được ghi")):
		la("sàn từng điểm", [(d["ma"], k) for d, k in g.cua_hang()], [("SALES", ["grab", "shopee"]), ("Q1", ["grab", "shopee"]), ("Q2", ["grab"])])
		la("tab Kiểm bánh ngày", g._diem("")[0]["ma"], "SALES")
		try:
			g.danh_dau("Q2", "shopee", '["A"]', 1)
			dung("phải chặn", False)
		except ValueError:
			pass


@ca("v1074 quyền: người ngoài bên bán hàng không thấy khối, không ghi được")
def _quyen():
	d = {"ma": "TCV", "quay": "TCV", "ten_ngan": "District 1"}
	with patch.object(frappe, "get_roles", lambda *a: ["Bộ phận đặt hàng"], create=True), patch.object(g, "_diem", lambda x: (d, ["grab"])), \
			patch.object(frappe, "throw", side_effect=PermissionError("chan")), patch.object(frappe, "PermissionError", PermissionError, create=True), \
			patch.object(g, "_ghi", side_effect=AssertionError("không được ghi")):
		la("bảng", g.bang("TCV"), {"hien": 0})
		try:
			g.danh_dau("TCV", "grab", '["A"]', 1)
			dung("phải chặn", False)
		except PermissionError:
			pass


@ca("v1074 màn /kiem-banh chạy thật trong node: khối Món trên sàn, chọn sàn, bấm Đã tắt, tắt cả danh sách, đổi tab, trả lời muộn, lỗi mạng, link từ chuông")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "nhac_mon_san_1074.js")], capture_output=True, text=True, timeout=60)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	m = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", m and int(m.group(1)) >= 10)
