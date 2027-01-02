# -*- coding: utf-8 -*-
"""Bench v1415: cột may_dap, mục lọc Máy đã trả lời và lúc nhân viên mở khách ra xem, chạy THẬT trên MariaDB. Dữ liệu giả, kênh gửi thay bằng hàm giả."""

from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import hop_thu_khach as H
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _quyen, _so


@ca("1415 trợ lý tự trả lời: khách vào lọc Máy đã trả lời, máy tự tải lại không làm mất dấu, nhân viên mở xem hoặc khách nhắn tiếp thì rời lọc")
def _():
	c = frappe.get_doc(H.DT_CD)
	c.bat, c.fb_gui = 1, 1
	so = _so()
	k = _khach(so)
	a, b = _ht("facebook", so, 20, khach=k), _ht("instagram", "", 25, khach=k, cho=0)
	ten = "Khách Kiểm Máy " + frappe.generate_hash(length=8)
	for x in (a, b):
		frappe.db.set_value(H.DT_HT, x, {"ten_hien": ten, "han_nhan": add_to_date(now_datetime(), hours=20), "so_chua_doc": int(x == a)}, update_modified=False)

	def dau():
		return frappe.db.get_value(H.DT_HT, a, "may_dap")

	def loc():
		r = H.danh_sach(so_ngay=0, tim=ten, tt=H.t.TT_MAY)
		return [(x["tt_chu"], x["tin_cuoi"]) for x in r["ds"]], r["dem_tt"][H.t.TT_MAY]

	with _quyen(), patch.object(H, "cd", lambda: c), patch.object(H, "gui_bat", lambda *x: 1), \
			patch.object(H, "_gui_kenh", lambda *x: "kiem-" + frappe.generate_hash(length=10)):
		la("chưa ai trả lời", loc(), ([], 0))
		la("trợ lý gửi", H.gui_trong_khoa(a, "Dạ em chào", "Trợ lý", None, "k1415a")["ok"], 1)
		la("vào lọc, đếm bằng danh sách", loc(), ([("Máy đã trả lời", "Madeleine: Dạ em chào")], 1))
		la("máy tự tải lại: còn dấu, báo app còn tin chưa xem", (H.mo(ht=a, xem=0)["chua_doc"], dau()), (1, 1))
		H.mo(ht=b)
		la("nhân viên mở từ kênh kia của khách: hết dấu", (dau(), loc()), (0, ([], 0)))
		H.gui_trong_khoa(a, "Dạ em chào lần hai", "Trợ lý", None, "k1415b")
		frappe.db.set_value(H.DT_HT, a, {"cho_tra_loi": 1, "so_chua_doc": 1})
		la("khách nhắn tiếp: về Chưa trả lời", loc(), ([], 0))
		H.gui_trong_khoa(a, "Dạ còn ạ", "Sales", "Administrator", "k1415c")
		la("Sales trả lời: hết dấu", (dau(), loc()), (0, ([], 0)))
