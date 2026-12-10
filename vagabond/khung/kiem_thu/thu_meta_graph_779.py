# -*- coding: utf-8 -*-
"""v779: một nguồn phiên bản Graph API của Meta (vagabond/meta_graph.py).

Sự cố phòng trước (anh Việt chốt 10/12/2026): đăng bài và WhatsApp gọi Meta bản
v21.0, Meta tắt bản này ngày 21/01/2027. Đơn thật, chi phí quảng cáo dùng v23.0
(hết hạn 08/10/2027) và còn cho ô Cài đặt ghi đè bằng bản cũ.

Ca chốt:
  - chon(): ô trống, sai dạng, bản cũ hơn mặc định thì dùng mặc định; bản mới hơn thì theo ô;
  - mxh, whatsapp, Chat tư vấn khách (qua mxh.GRAPH), đơn thật, chi phí quảng cáo cùng một bản;
  - quét AST cả app: không còn chuỗi tự ghi "graph.facebook.com/vNN" hay "vNN.0" ngoài meta_graph.py.
Dữ liệu trong ca là dữ liệu giả.
"""

import ast
import os
import re
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import meta_graph as G  # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RE_SO = re.compile(r"graph\.facebook\.com/v\d|^v\d{1,3}\.\d{1,2}$")


def _cho_tu_ghi(goc=GOC):
	sai = []
	for thu_muc, con, tep in os.walk(goc):
		if "kiem_thu" in thu_muc.split(os.sep) or "kiem_that" in thu_muc.split(os.sep) or "node_modules" in thu_muc:
			continue
		for t in tep:
			if not t.endswith(".py") or t == "meta_graph.py":
				continue
			p = os.path.join(thu_muc, t)
			try:
				cay = ast.parse(open(p, encoding="utf-8").read())
			except SyntaxError:
				continue
			for n in ast.walk(cay):
				if isinstance(n, ast.Constant) and isinstance(n.value, str) and RE_SO.search(n.value.strip()):
					sai.append("%s:%s %s" % (os.path.relpath(p, goc), n.lineno, n.value[:60]))
	return sai


@ca("v779 chọn phiên bản Graph: ô trống, sai dạng, bản cũ thì dùng mặc định; bản mới hơn thì theo ô")
def _chon():
	la("mặc định là v25.0", G.PHIEN_BAN, "v25.0")
	la("URL", G.URL, "https://graph.facebook.com/v25.0")
	la("ô trống", G.chon(""), "v25.0")
	la("ô None", G.chon(None), "v25.0")
	la("chỉ khoảng trắng", G.chon("   "), "v25.0")
	la("v21.0 hết hạn 01/2027", G.chon("v21.0"), "v25.0")
	la("v23.0 cũ hơn mặc định", G.chon("v23.0"), "v25.0")
	la("v24.9 cũ hơn mặc định", G.chon("v24.9"), "v25.0")
	la("đúng mặc định", G.chon("v25.0"), "v25.0")
	la("bản mới hơn theo ô", G.chon("v26.0"), "v26.0")
	la("bỏ khoảng trắng hai đầu", G.chon(" v26.0 "), "v26.0")
	la("so số chứ không so chữ", G.chon("v100.0"), "v100.0")
	la("thiếu chữ v", G.chon("26.0"), "v25.0")
	la("có đường dẫn lạ", G.chon("v26.0/../x"), "v25.0")
	la("số kiểu số", G.chon(26), "v25.0")


@ca("v779 đăng bài, WhatsApp, Chat tư vấn khách, đơn thật, chi phí quảng cáo cùng một phiên bản")
def _cung_nguon():
	from vagabond import mxh, whatsapp, quang_cao_meta as Q

	la("mxh.GRAPH (đăng bài, Chat tư vấn khách)", mxh.GRAPH, G.URL)
	la("whatsapp.GRAPH", whatsapp.GRAPH, G.URL)
	with um.patch.object(Q, "_o", lambda k: "v21.0" if k == "meta_graph_phien_ban" else None):
		la("chi phí quảng cáo bỏ ô cũ", Q._phien_ban(), G.PHIEN_BAN)
	with um.patch.object(Q, "_o", lambda k: "v26.0" if k == "meta_graph_phien_ban" else None):
		la("chi phí quảng cáo theo ô mới", Q._phien_ban(), "v26.0")


class _Tra:
	status_code = 200

	def json(self):
		return {}


def _goi_that(ham, o_cai_dat):
	"""Gọi thật hàm gửi Meta với ô Cài đặt giả, bắt URL mà requests.post nhận."""
	import sys
	import types
	url = []

	def post(u, params=None, json=None, timeout=None):
		url.append(u)
		return _Tra()
	cfg = lambda t: o_cai_dat if t == "meta_graph_phien_ban" else ""  # noqa: E731
	cu = sys.modules.get("requests")
	sys.modules["requests"] = types.SimpleNamespace(post=post)
	try:
		with um.patch("vagabond.lib.cfg_o", cfg), um.patch("time.sleep", lambda s: None):
			ham(cfg)
	finally:
		if cu is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu
	return url


def _don_that(cfg):
	from vagabond import meta_don_that as X
	with um.patch.object(X.M, "pixel_id", lambda: "999"), um.patch.object(X, "_token", lambda: "tk"):
		X.gui_su_kien([{"a": 1}])


def _don_web(cfg):
	from vagabond import don_web as W
	from vagabond.khung.kiem_thu.nen import Doi
	d = Doi(name="DW-1", snapshot='{"nguoi_dat": {"dien_thoai": "0900000779"}, "mon": [{"ma": "BAWC00001"}]}',
		event_id_gui_don="ev1", creation="2026-12-10 10:00:00", tien_banh=450000,
		fbp="", fbc="", trinh_duyet="", dien_thoai="0900000779")
	d.get = lambda k, mac=None: dict.get(d, k, mac)
	with um.patch.object(W, "pixel_id", lambda: "999"), um.patch.object(W, "key", lambda c, f: "tk"), \
			um.patch.object(W, "cfg", lambda: {}), um.patch.object(W, "cfg_o", cfg), \
			um.patch.object(W.frappe, "get_doc", lambda *a, **k: d), \
			um.patch.object(W, "_unix", lambda x: 1765000000), \
			um.patch.object(W, "_so_khach_cung_may", lambda *a, **k: 0):
		W.gui_capi("DW-1", "GuiDon", ip="10.0.0.1", ua="Mozilla/5.0 may")


@ca("v779 đơn thật và đơn web gọi Meta thật: ô Cài đặt cũ thì URL dùng mặc định, ô mới hơn thì theo ô")
def _goi_capi():
	for ten, ham in (("đơn thật (meta_don_that.gui_su_kien)", _don_that), ("đơn web (don_web.gui_capi)", _don_web)):
		for o, mong in (("v21.0", G.PHIEN_BAN), ("", G.PHIEN_BAN), ("v26.0", "v26.0")):
			url = _goi_that(ham, o)
			la("%s, ô %r: số lần gọi" % (ten, o), len(url), 1)
			la("%s, ô %r: URL" % (ten, o), url[0] if url else None, "https://graph.facebook.com/%s/999/events" % mong)


@ca("v779 quét cả app: không còn chỗ tự ghi số phiên bản Graph ngoài meta_graph.py")
def _quet():
	la("chỗ tự ghi", _cho_tu_ghi(), [])
	# bộ quét phải bắt được chỗ sai thật
	import tempfile
	with tempfile.TemporaryDirectory() as d:
		open(os.path.join(d, "x.py"), "w").write('A = "https://graph.facebook.com/v21.0"\nB = "v23.0"\nC = "v2 thường"\n')
		la("bộ quét bắt 2 chỗ", len(_cho_tu_ghi(d)), 2)
