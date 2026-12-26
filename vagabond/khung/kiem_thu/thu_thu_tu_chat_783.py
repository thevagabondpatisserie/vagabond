# -*- coding: utf-8 -*-
"""v783: chat khách mới nhắn bị xếp xuống cuối danh sách Chat tư vấn khách (anh Việt 11/12/2026).

Anh nhắn Zalo OA, tin đã ghi vào hội thoại nhưng không thấy trên màn. Nguyên nhân: v777 xếp
"Khiếu nại đang chờ trả lời lên đầu" bằng (h.loai_chat = 'Khiếu nại' and h.cho_tra_loi = 1) desc.
Hội thoại trợ lý chưa xếp loại có loai_chat NULL, biểu thức ra NULL, ORDER BY desc xếp NULL
xuống CUỐI, nên đúng những chat đang chờ trả lời lại nằm cuối (có khi sang trang sau).

Ca chốt chạy CÂU ORDER BY THẬT mà danh_sach gửi đi (bắt từ frappe.db.sql) trên SQLite trong bộ
nhớ: SQLite cũng coi NULL nhỏ nhất, desc xếp NULL cuối, giống MariaDB. Ca bench
kiem_that/thu_thu_tu_chat_783 chạy lại trên MariaDB thật.

v1003 (anh Việt 24/12/2026): tin mới nhất luôn trên cùng, khiếu nại không còn đứng đầu.

Mọi tên, mã trong ca là dữ liệu giả.
"""

import re
import sqlite3
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import hop_thu_khach as hk  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402

# (name, loai_chat, cho_tra_loi, tin_cuoi_luc)
DONG = [
	("HT-A", None, 1, "2026-12-11 08:30:00"),         # khách mới nhắn, trợ lý chưa xếp loại
	("HT-B", None, 1, "2026-12-11 08:28:00"),
	("HT-C", "", 1, "2026-12-11 08:25:00"),           # loại rỗng (Sales trả về trợ lý)
	("HT-D", "Hỏi mua", 0, "2026-12-11 08:10:00"),
	("HT-E", None, 0, "2026-12-11 07:49:00"),         # đã trả lời, chưa xếp loại
	("HT-F", "Khiếu nại", 1, "2026-12-10 20:00:00"),  # khiếu nại chờ trả lời từ hôm trước: theo giờ, nằm cuối
	("HT-G", "Khiếu nại", 0, "2026-12-11 08:29:00"),  # khiếu nại đã trả lời: theo giờ
	("HT-H", "Khác", None, "2026-12-11 08:27:00"),    # cho_tra_loi NULL (bản ghi cũ)
]
MONG = ["HT-A", "HT-G", "HT-B", "HT-H", "HT-C", "HT-D", "HT-E", "HT-F"]


def _xep(order_by):
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, loai_chat text, cho_tra_loi int, tin_cuoi_luc text)")
	db.executemany("insert into h values (?, ?, ?, ?)", DONG)
	q = "select h.name from h h order by " + order_by
	return [r[0] for r in db.execute(q)]


def _cau_danh_sach(**k):
	"""Câu SELECT chính mà danh_sach gửi xuống cơ sở dữ liệu."""
	cau = []

	def sql(q, *a, **kw):
		q = str(q)
		if "count(" in q:
			return [] if "group by" in q else [[0]]
		cau.append(q)
		return []

	# khach_hang nạp ban_hang (cần requests, CI không có): thay cả mô đun.
	gia = types.ModuleType("vagabond.khach_hang")
	gia.ds_khach_gop, gia.la_khach_gop = lambda: ["Khách lẻ Online"], lambda ma: not ma
	va = [um.patch.dict(sys.modules, {"vagabond.khach_hang": gia}), um.patch.object(frappe.db, "sql", sql, create=True), um.patch.object(hk, "_kiem", lambda *a, **k: None),
		um.patch.object(hk, "cd", lambda: Doi()), um.patch.object(hk, "_ten_nguoi", lambda ds: {})]
	for v in va:
		v.start()
	try:
		hk.danh_sach(**k)
	finally:
		for v in reversed(va):
			v.stop()
	la("bắt được đúng một câu danh sách", len(cau), 1)
	return cau[0]


@ca("v1003 danh sách Chat tư vấn khách: tin mới nhất luôn trên cùng, Khiếu nại cũ không che tin mới (câu SQL thật của danh_sach)")
def _thu_tu_that():
	for k in ({}, {"kenh": "zalo"}, {"tt": "chua_tra_loi"}, {"tim": "Test", "so_ngay": 7}):
		q = _cau_danh_sach(**k)
		m = re.search(r"order by (.+?) limit ", q, re.S)
		la("có ORDER BY trước LIMIT %s" % k, bool(m), True)
		la("thứ tự đúng %s" % k, _xep(m.group(1)), MONG)


@ca("v783 câu thứ tự cũ của v777 làm chat chưa xếp loại chìm xuống cuối (đối chứng, giữ để không ai viết lại)")
def _doi_chung():
	cu = "(h.loai_chat = 'Khiếu nại' and h.cho_tra_loi = 1) desc, h.tin_cuoi_luc desc, h.name desc"
	ra = _xep(cu)
	la("câu cũ: HT-A (mới nhất, chờ trả lời) nằm cuối", ra[-1] in ("HT-A", "HT-B"), True)
	la("câu một nguồn khác câu cũ", _xep(t.THU_TU_DS) != ra, True)


@ca("v783 một nguồn thứ tự: hop_thu_khach không còn tự viết ORDER BY theo loai_chat")
def _mot_nguon():
	import os

	tep = os.path.join(os.path.dirname(hk.__file__), "hop_thu_khach.py")
	with open(tep, encoding="utf-8") as f:
		ma = f.read()
	la("không còn so loai_chat trong order by", re.findall(r"order by \(h\.loai_chat", ma), [])
