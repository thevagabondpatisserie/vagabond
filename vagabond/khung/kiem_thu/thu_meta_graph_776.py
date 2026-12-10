# -*- coding: utf-8 -*-
"""v776: một nguồn phiên bản Graph API của Meta (vagabond/meta_graph.py).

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

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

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


@ca("v776 chọn phiên bản Graph: ô trống, sai dạng, bản cũ thì dùng mặc định; bản mới hơn thì theo ô")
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


@ca("v776 đăng bài, WhatsApp, Chat tư vấn khách, đơn thật, chi phí quảng cáo cùng một phiên bản")
def _cung_nguon():
	from vagabond import mxh, whatsapp, quang_cao_meta as Q

	la("mxh.GRAPH (đăng bài, Chat tư vấn khách)", mxh.GRAPH, G.URL)
	la("whatsapp.GRAPH", whatsapp.GRAPH, G.URL)
	with um.patch.object(Q, "_o", lambda k: "v21.0" if k == "meta_graph_phien_ban" else None):
		la("chi phí quảng cáo bỏ ô cũ", Q._phien_ban(), G.PHIEN_BAN)
	with um.patch.object(Q, "_o", lambda k: "v26.0" if k == "meta_graph_phien_ban" else None):
		la("chi phí quảng cáo theo ô mới", Q._phien_ban(), "v26.0")
	for ten in ("don_web.py", "meta_don_that.py"):
		nguon = open(os.path.join(GOC, ten), encoding="utf-8").read()
		dung(ten + " đọc ô qua meta_graph.chon", 'meta_graph.chon(cfg_o("meta_graph_phien_ban"))' in nguon)
		dung(ten + " không còn or mặc định", '"meta_graph_phien_ban") or "").strip() or' not in nguon)


@ca("v776 quét cả app: không còn chỗ tự ghi số phiên bản Graph ngoài meta_graph.py")
def _quet():
	la("chỗ tự ghi", _cho_tu_ghi(), [])
	# bộ quét phải bắt được chỗ sai thật
	import tempfile
	with tempfile.TemporaryDirectory() as d:
		open(os.path.join(d, "x.py"), "w").write('A = "https://graph.facebook.com/v21.0"\nB = "v23.0"\nC = "v2 thường"\n')
		la("bộ quét bắt 2 chỗ", len(_cho_tu_ghi(d)), 2)
