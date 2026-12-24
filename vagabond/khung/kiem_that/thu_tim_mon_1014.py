# -*- coding: utf-8 -*-
"""v1014 chạy THẬT: ô chọn mã hàng tìm theo từng chữ qua đúng đường Desk gọi.

Câu tầng khung không trả lời được: sau khi before_request thay hàm (gan_vao_erpnext),
ô chọn gọi search_widget với đường dẫn hàm ERPNext có chạy hàm Vagabond không, bộ lọc
của bảng nguyên liệu công thức có còn áp không, và hàm gốc ERPNext thật có nhận
cách gọi của gop không.

Mã trong ca dựng riêng, tên mang một chữ lạ ngẫu nhiên để không đụng mã thật,
dữ liệu giả, tự lùi về điểm lưu.
"""

import random

import frappe

from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu

BOM_Q = "erpnext.manufacturing.doctype.bom.bom.item_query"
CHUNG_Q = "erpnext.controllers.queries.item_query"


def _ma():
	for _ in range(50):
		ma = "TMTH%05d" % random.randint(10000, 99999)
		if not frappe.db.exists("Item", ma):
			return ma
	raise AssertionError("không tìm được mã trống cho ca")


def _mon(ten, **k):
	d = {"doctype": "Item", "item_code": _ma(), "item_name": ten, "item_group": _nhom_hang(),
		"stock_uom": "Nos", "is_stock_item": 1, "include_item_in_manufacturing": 1,
		# Ba mã của ca giống tên nhau: khai lý do để cổng chặn mã trùng (v992) không chặn.
		"vgb_ly_do_ma_rieng": "Loại hàng khác hẳn"}
	d.update(k)
	return _luu(frappe.get_doc(d))


def _tim(txt, query, filters=None):
	from frappe.desk.search import search_widget
	ra = search_widget("Item", txt, query=query, filters=filters or {}, page_length=20)
	return sorted(r["name"] if isinstance(r, dict) else r[0] for r in ra or [])


@ca("v1014 ô chọn mã hàng thật: gõ nhiều chữ không liền nhau ra đúng mã, bộ lọc công thức vẫn áp, chính tả quen sai vẫn ra")
def _tim_mon_1014():
	la("Frappe đổi hàm công thức", frappe.override_whitelisted_method(BOM_Q), "vagabond.tim_mon.tim_mon_bom")
	la("Frappe đổi hàm chung", frappe.override_whitelisted_method(CHUNG_Q), "vagabond.tim_mon.tim_mon")
	la_ = "zqv%05d" % random.randint(10000, 99999)
	a = _mon("Pistachio sponge %s, bông lan" % la_, description="Pitaschio Biscuit Sponge %s" % la_)
	b = _mon("Pistachio paste %s" % la_)
	c = _mon("Pistachio sponge %s cuộn" % la_, include_item_in_manufacturing=0)
	loc = {"include_item_in_manufacturing": 1, "is_fixed_asset": 0}
	# Ô chọn trên site đi qua before_request; bench gọi thẳng search_widget nên gắn tay.
	from vagabond import tim_mon as T
	T.gan_vao_erpnext()
	T.gan_vao_erpnext()
	from erpnext.manufacturing.doctype.bom import bom
	la("đã thay hàm công thức, giữ hàm gốc", (bom.item_query is T.tim_mon_bom, T._goc_bom() is not T.tim_mon_bom), (True, True))
	la("công thức: chữ cách nhau", _tim("%s spo" % la_, BOM_Q, loc), [a.name])
	la("công thức: chính tả cũ + chữ sau", _tim("pitaschio %s s" % la_, BOM_Q, loc), [a.name])
	la("công thức: bộ lọc loại mã không dùng trong sản xuất", c.name in _tim("sponge %s" % la_, BOM_Q, loc), False)
	# Chữ cách nhau, không liền như trong tên: hàm gốc ERPNext không ra.
	la("chung: ngược thứ tự", _tim("%s pis" % la_, CHUNG_Q), sorted([a.name, b.name, c.name]))
	la("chung: hai chữ cách nhau", _tim("paste %s" % la_, CHUNG_Q), [b.name])
	la("chung: chữ đầu không liền", _tim("pis %s pas" % la_, CHUNG_Q), [b.name])
	la("chung: một chữ như cũ", _tim(la_, CHUNG_Q), sorted([a.name, b.name, c.name]))
