# -*- coding: utf-8 -*-
"""v1226 thẻ xem trước của link gửi ra ngoài (anh Việt 30/12/2026): "dare to know là khẩu hiệu cho nhân viên nội bộ thôi,
ai lại đi quảng cáo ra ngoài". Dựng trang bằng hàm thật rồi đọc thẻ như Zalo, Messenger đọc."""

import os
import sys
import types
from html.parser import HTMLParser

from vagabond import xem_truoc_link as X
from vagabond.khung.kiem_thu.nen import ca, dung, la

# Frappe giả không có rate_limiter, cong_ncc nạp ở đầu tệp: đặt bản rỗng để chạy riêng ca này cũng được.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MAU = os.path.join(GOC, "vagabond", "templates")


class _Doc(HTMLParser):
	"""Gom thẻ meta nằm TRONG <head>."""

	def __init__(self):
		super().__init__()
		self.trong, self.the = False, {}

	def handle_starttag(self, tag, attrs):
		a = dict(attrs)
		if tag in ("head", "body"):
			self.trong = tag == "head"
		elif tag == "meta" and self.trong and (a.get("property") or a.get("name")):
			self.the.setdefault(a.get("property") or a.get("name"), []).append(a.get("content"))

	def handle_endtag(self, tag):
		if tag == "head":
			self.trong = False


def _doc(h):
	d = _Doc()
	d.feed(h)
	return d.the


def _cac_trang():
	import unittest.mock as um

	from vagabond import cong_ncc, theo_doi_giao, trang_doi_tac_ns, trang_nha_in_thuan
	with open(os.path.join(MAU, "theo_doi_giao.html"), encoding="utf-8") as f:
		mau = f.read()
	with um.patch.object(theo_doi_giao, "_doc_mau", lambda: mau):
		giao = theo_doi_giao.dung_html({}, "x")
	return {"ncc": cong_ncc.dung_html(), "nhan_su": trang_doi_tac_ns.dung_html(), "giao_hang": giao,
		"bao_gia_in": trang_nha_in_thuan.dung_html(None)}


@ca("v1226 bốn trang gửi người ngoài: đúng một ảnh, một tiêu đề, một mô tả của riêng loại link đó, không còn khẩu hiệu nội bộ")
def _trang():
	for loai, h in _cac_trang().items():
		t, (anh, tua, mt) = _doc(h), X.LOAI[loai]
		la(loai + " ảnh", t.get("og:image"), [X.GOC_ANH + anh])
		la(loai + " tiêu đề", t.get("og:title"), ["%s · %s" % (tua, X.TIEM)])
		la(loai + " mô tả", (t.get("og:description"), t.get("description")), ([mt], [mt]))
		dung(loai + " không sót chỗ thay", X.DAU not in h)
		dung(loai + " không lộ khẩu hiệu nội bộ", "dare to know" not in h.lower() and "og-vagabond-app" not in h)


@ca("v1226 mọi mẫu trang tự dựng trong templates đều có chỗ đặt thẻ xem trước: thêm trang gửi ngoài mà quên là đỏ")
def _mau():
	ds = sorted(x for x in os.listdir(MAU) if x.endswith(".html"))
	dung("có mẫu để quét", len(ds) >= 4)
	for x in ds:
		with open(os.path.join(MAU, x), encoding="utf-8") as f:
			la(x, f.read().split("</head>")[0].count(X.DAU), 1)


@ca("v1226 ảnh có thật, đúng 1200x630, dưới 300 KB; câu chữ mỗi loại khác nhau, không anh chị, không shipper")
def _anh():
	for loai, (anh, tua, mt) in X.LOAI.items():
		with open(os.path.join(GOC, "vagabond", "public", "images", "xem_truoc", anh), "rb") as f:
			b = f.read()
		dung(loai + " nhẹ", len(b) < 300 * 1024)
		la(loai + " khổ", _kho_jpeg(b), (1200, 630))
		c = (tua + " " + mt).lower()
		dung(loai + " chữ", not any(x in c for x in ("anh/chị", "anh chị", "shipper", "nội bộ", "dare to know")))
	la("không loại nào trùng ảnh, tiêu đề", [len({v[i] for v in X.LOAI.values()}) for i in (0, 1, 2)], [len(X.LOAI)] * 3)


def _kho_jpeg(b):
	"""Khổ ảnh đọc từ khối SOF của JPEG (máy CI không có PIL)."""
	i = 2
	while i < len(b):
		m, dai = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
		if m in (0xC0, 0xC1, 0xC2):
			return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
		i += 2 + dai
	return None


def _hook(host, duong, tags=None):
	"""Chạy hai hook thật theo đúng thứ tự trong hooks.py."""
	import unittest.mock as um

	import frappe

	from vagabond import lib
	ctx = {"metatags": dict(tags or {})}
	loc = types.SimpleNamespace(request=types.SimpleNamespace(host=host, path=duong))
	with um.patch.object(frappe, "local", loc), um.patch.object(lib.frappe, "local", loc):
		return X.ngu_canh(lib.og_theo_ten_mien(ctx))["metatags"]


@ca("v1226 trang đơn của khách thay ảnh logo trắng bằng thẻ riêng ở mọi đường; trang khác của tên miền khách giữ nguyên")
def _don():
	cu = {"og:image": "logo.png", "og:title": "Thông tin thanh toán đơn hàng", "og:type": "website"}
	for d in ("/don-hang/ABC-1", "/thanh-toan-don/ABC", "/tt"):
		t = _hook("thevagabondpatisserie.com", d, cu)
		la(d, (t["og:image"], t["og:title"], t["twitter:image"]), (X.GOC_ANH + "don-hang.jpg", "Đơn hàng của quý khách · " + X.TIEM, X.GOC_ANH + "don-hang.jpg"))
	for d in ("/", "/xhd", "/tt-khac", "/don-hangx"):
		la("giữ nguyên " + d, _hook("thevagabondpatisserie.com", d, cu), cu)


@ca("v1226 link app nội bộ giữ ảnh Dare to Know, tiêu đề là đúng tên màn, đường lạ thì tên tiệm")
def _app():
	for d, tua in (("/cong-no-phai-tra", "Công nợ phải trả"), ("/bep/cong-no-phai-tra", "Công nợ phải trả"), ("/bep", X.TIEM), ("/duong-la", X.TIEM)):
		t = _hook("app.thevagabondpatisserie.com", d)
		la(d, (t["og:title"], t["twitter:title"]), (tua, tua))
		dung(d + " ảnh nội bộ", t["og:image"].endswith("/files/og-vagabond-app.jpg"))
	import io
	with io.open(os.path.join(GOC, "vagabond", "hooks.py"), encoding="utf-8") as f:
		s = f.read()
	dung("hook đăng ký sau hook tên miền", 0 < s.index('"vagabond.lib.og_theo_ten_mien"') < s.index('"vagabond.xem_truoc_link.ngu_canh"'))
