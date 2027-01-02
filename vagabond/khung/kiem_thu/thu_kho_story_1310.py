# -*- coding: utf-8 -*-
"""v1311 Kho story, Dùng lại, Đăng tay để gắn sticker (anh Việt chọn 31/12/2026).

Ca chốt:
  - hạn dùng lại: đúng ngày cuối còn dùng, hôm sau là hết; ngày hỏng coi như chưa kiểm;
  - cùng một hình đăng nhiều lần về MỘT dòng, lấy lần gần nhất, đếm số lần;
  - Story chọn đăng tay KHÔNG BAO GIỜ tự đăng, ở cả bốn đường: duyệt ngay, duyệt hẹn giờ,
    lượt đăng tới giờ (kể cả kênh đã ghi tự đăng từ trước), bấm Thử lại;
  - bài thường mang dấu đăng tay (đổi kiểu sau khi bật) vẫn tự đăng;
  - tin tới giờ có link cần gắn và mở thẳng đúng bài.
"""

import ast
import datetime as dt
import io
import os
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la, nem

gia_lap()

from vagabond import bai_dang as x  # noqa: E402
from vagabond import kho_story as s  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_664 as t4  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


@ca("v1311 hạn dùng lại: đúng ngày cuối còn dùng, hôm sau hết hạn, quanh năm luôn còn, chưa khai hay ngày hỏng là chưa kiểm")
def _han():
	la("ngày cuối", s.tinh_han(s.HAN_TOI, "2027-02-06", "2027-02-06")["k"], "con")
	la("hôm sau", s.tinh_han(s.HAN_TOI, dt.date(2027, 2, 6), "2027-02-07"), {"kieu": s.HAN_TOI, "ngay": "2027-02-06", "k": "het", "chu": "Hết hạn 06/02/2027"})
	la("qua năm", s.tinh_han(s.HAN_TOI, "2026-12-31", "2027-01-01")["k"], "het")
	la("quanh năm", s.tinh_han(s.HAN_QUANH, "2020-01-01", "2027-01-01")["k"], "con")
	la("chưa khai", [s.tinh_han(k, n, "2027-01-01")["k"] for k, n in ((None, None), (s.HAN_CHUA, ""), (s.HAN_TOI, None), (s.HAN_TOI, "2027-02-30"))], ["chua"] * 4)
	la("ghi", [s.chuan_han(s.HAN_TOI, "2028-02-29"), s.chuan_han(s.HAN_TOI, "2027-02-29"), s.chuan_han(s.HAN_TOI, ""), s.chuan_han(s.HAN_QUANH, "2027-01-01"), s.chuan_han("lạ", "")],
		[(s.HAN_TOI, "2028-02-29"), None, None, (s.HAN_QUANH, None), None])


@ca("v1311 bảng Kiểm nhắc khi ngày hẹn vượt hạn dùng, không chặn duyệt; đúng ngày cuối thì không nhắc; bài không phải Story thì không nhắc")
def _nhac():
	b = {"kieu": x.KIEU_STORY, "kenh": ["ig"], "anh": [{"rong": 1080, "cao": 1920}], "ban": {}, "han": s.tinh_han(s.HAN_TOI, "2026-11-18", "2026-11-16")}

	def nhac(hen, **k):
		return [r for r in x.kiem_bai(dict(b, hen_luc=hen, **k), dt.datetime(2026, 11, 16, 19, 30)) if "chỉ dùng tới" in r["chu"]]
	la("ngày cuối", nhac("2026-11-18 20:00:00"), [])
	la("vượt hạn: nhắc, có nút", [(r["muc"], r["nut"][0]) for r in nhac("2026-11-19 07:30:00")], [("nhac", "han")])
	la("đăng ngay hôm nay", nhac(""), [])
	la("bài thường", nhac("2026-11-19 07:30:00", kieu=x.KIEU_BAI), [])


@ca("v1311 cùng một hình đăng nhiều lần về một dòng: bản gần nhất, đếm số lần, mới nhất trước")
def _ho():
	ra = s.gom_ho([{"name": "A", "nguon": None, "luc": "2026-01-01"}, {"name": "B", "nguon": "A", "luc": "2026-03-01"},
		{"name": "C", "nguon": "A", "luc": "2026-02-01"}, {"name": "D", "nguon": "", "luc": "2026-02-15"}, {"name": "E", "nguon": None, "luc": None}])
	la("gom", [(d["name"], d["so_lan"]) for d in ra], [("B", 3), ("D", 1), ("E", 1)])


def _story(**k):
	doc = t4._Bai(**dict({"kieu": x.KIEU_STORY, "kenh_chon": "fb,ig", "dang_tay": 1, "link_gan": "https://vi-du.test/banh", "mon": [], "nguon_story": None}, **k))
	doc.kenh = []
	return doc


@ca("v1311 CHẶN: Story đăng tay không bao giờ gọi Meta, ở mọi đường: duyệt ngay, hẹn giờ, tới giờ, Thử lại")
def _khong_tu_dang():
	la("phép thuần", (x.kenh_tu_dong({"fb", "ig"}, x.KIEU_STORY, 1), x.kenh_tu_dong({"fb"}, x.KIEU_STORY, 0), x.kenh_tu_dong({"fb"}, x.KIEU_BAI, 1)), (set(), {"fb"}, {"fb"}))
	doc = _story()
	_, n = t4._chay(doc, x.duyet, noi={"fb", "ig"}, ma=doc.name, ban_luu=3, da_doc_nhac=1)
	la("duyệt ngay", (doc.trang_thai, [(r.trang_thai, r.tu_dong) for r in doc.kenh], n["xep"], n["goi"]), (x.TT_TAY, [(x.K_TAY, 0)] * 2, [], []))
	nem("Thử lại bị từ chối", lambda: t4._chay(doc, x.thu_lai, noi={"fb", "ig"}, ma=doc.name, kenh="fb"))
	la("sau Thử lại vẫn đăng tay", [r.trang_thai for r in doc.kenh], [x.K_TAY] * 2)

	doc = _story(hen_luc="2026-11-17 07:30:00")
	_, n = t4._chay(doc, x.duyet, noi={"fb", "ig"}, ma=doc.name, ban_luu=3, da_doc_nhac=1)
	la("hẹn giờ", (doc.trang_thai, [r.tu_dong for r in doc.kenh], n["xep"]), (x.TT_HEN, [0, 0], []))
	for r in doc.kenh:
		r.tu_dong = 1  # như thể cờ kênh bị ghi sai: cổng vẫn phải chặn
	_, n = t4._chay(doc, x.dang_bai, noi={"fb", "ig"}, bay_gio=dt.datetime(2026, 11, 17, 7, 30), ma=doc.name)
	la("tới giờ: không gọi Meta, chuyển đăng tay, nhắn Marketing", (n["goi"], [r.trang_thai for r in doc.kenh], len(n["bao_tay"])), ([], [x.K_TAY] * 2, 1))


@ca("v1311 tắt Đăng tay thì Story tự đăng như cũ")
def _tu_dang():
	doc = _story(dang_tay=0)
	_, n = t4._chay(doc, x.duyet, noi={"fb", "ig"}, ma=doc.name, ban_luu=3, da_doc_nhac=1)
	la("tự đăng", ([r.tu_dong for r in doc.kenh], n["xep"]), ([1, 1], [doc.name]))


@ca("v1311 mọi nơi hỏi kênh nào tự đăng đều truyền lựa chọn đăng tay (không có chỗ quên)")
def _moi_noi():
	thieu = []
	for goc, _, tep in os.walk(os.path.join(GOC, "vagabond")):
		if "kiem_t" in goc or "node_modules" in goc:
			continue
		for t in tep:
			if not t.endswith(".py"):
				continue
			ma = io.open(os.path.join(goc, t), encoding="utf-8").read()
			if "kenh_tu_dong(" not in ma:
				continue
			for n in ast.walk(ast.parse(ma)):
				if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "kenh_tu_dong" and len(n.args) + len(n.keywords) < 3:
					thieu.append("%s:%d" % (t, n.lineno))
	la("chỗ quên", thieu, [])


@ca("v1311 tin tới giờ: Story đăng tay có link cần gắn, link mở thẳng đúng bài; bài thường không có dòng link")
def _tin():
	import sys
	import types
	import vagabond
	gui = []
	kz = types.SimpleNamespace(bao=lambda *a, **k: gui.append((a, k)))
	ng = types.SimpleNamespace(nhom_marketing=lambda: ["m@x"])

	def chay(doc):
		with um.patch.object(x, "_link_man", lambda: "https://app.test/bep/bai-dang-mang-xa-hoi"), \
				um.patch.object(vagabond, "kenh_zalo", kz, create=True), um.patch.object(vagabond, "nguoi_giu", ng, create=True), \
				um.patch.dict(sys.modules, {"vagabond.kenh_zalo": kz, "vagabond.nguoi_giu": ng}):
			x._bao_den_gio(doc, ["Instagram"])
	chay(_story(hen_luc="2026-11-17 07:30:00"))
	chay(_story(hen_luc="2026-11-17 07:30:00", dang_tay=0))
	la("mở đúng bài", gui[0][1]["link"], "https://app.test/bep/bai-dang-mang-xa-hoi?mo=" + _story().name)
	la("có link gắn", [any("https://vi-du.test/banh" in d for d in g[0][3]) for g in gui], [True, False])


@ca("v1311 lưu: bật đăng tay khi ô link trống thì điền link trang món; link sai dạng bị từ chối; link đã có không bị ghi đè")
def _luu():
	doc = _story(dang_tay=0, link_gan="", mon=[type("D", (), {"mon": "BANH-GIA"})()])

	def luu(**t):
		with um.patch.object(s, "link_mon", lambda ds: "https://vi-du.test/" + ds[0]), um.patch.object(x.frappe, "get_doc", lambda *a, **k: doc, create=True), \
				um.patch.object(x, "_cho_man", lambda d: {"bai": {}}), um.patch.object(x, "_xung_dot", lambda *a: False):
			t4._chay(doc, x.luu, ma=doc.name, ban_luu=3, thay=t)
	luu(dang_tay=1)
	la("điền sẵn", (doc.dang_tay, doc.link_gan), (1, "https://vi-du.test/BANH-GIA"))
	luu(link_gan="https://vi-du.test/khac")
	luu(dang_tay=0)
	luu(dang_tay=1)
	la("không ghi đè", doc.link_gan, "https://vi-du.test/khac")
	nem("link hỏng", lambda: luu(link_gan="javascript:alert(1)"))
	luu(link_gan="")
	la("xoá link được", doc.link_gan, "")
