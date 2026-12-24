# -*- coding: utf-8 -*-
"""v1014 chạy THẬT: ô chọn mã hàng tìm theo từng chữ qua đúng đường Desk gọi.

Câu tầng khung không trả lời được: Frappe có đổi hàm tìm của ERPNext sang hàm của
Vagabond (override_whitelisted_methods) khi ô chọn gọi search_widget không, bộ lọc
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
	# Chẩn đoán: hàm gốc ERPNext của bảng công thức thấy mã của ca với một chữ không.
	from erpnext.manufacturing.doctype.bom.bom import item_query as goc_bom
	thay = goc_bom("Item", la_, "name", 0, 20, dict(loc))
	la("gốc công thức thấy mã (chẩn đoán, trường tìm %s)" % frappe.get_meta("Item").get_search_fields(),
		sorted(r[0] for r in thay or []), sorted([a.name, b.name]))
	la("qua ô chọn một chữ", _tim(la_, BOM_Q, loc), sorted([a.name, b.name]))
	from vagabond import tim_mon as T
	ghi = []

	def goi(t, s, n):
		r = goc_bom("Item", t, "name", s, n, dict(loc))
		ghi.append((t, s, n, [list(x) for x in r or []]))
		return r
	kq = T.gop(goi, "%s spo" % la_, 0, 20)
	la("chẩn đoán gop công thức", [list(x)[:1] for x in kq or []], [[a.name]])
	t2 = "%s spo" % la_
	d1 = T.tim_mon_bom("Item", t2, "name", 0, 20, dict(loc))
	la("chẩn đoán gọi thẳng tim_mon_bom", [list(x)[:1] for x in d1 or []], [[a.name]])
	d2 = frappe.call("vagabond.tim_mon.tim_mon_bom", "Item", t2, "name", 0, 20, dict(loc), as_dict=False,
		reference_doctype=None, ignore_user_permissions=False, link_fieldname=None)
	la("chẩn đoán qua frappe.call", [list(x)[:1] for x in d2 or []], [[a.name]])
	ghi2 = []
	cu = T.gop

	def gop_ghi(goi, txt, start, page_len, sua=None):
		def goi2(t, s, n):
			r = goi(t, s, n)
			ghi2.append((t, s, n, [list(x)[:2] for x in r or []]))
			return r
		return cu(goi2, txt, start, page_len, sua)
	T.gop = gop_ghi
	try:
		d3 = _tim(t2, BOM_Q, loc)
	finally:
		T.gop = cu
	la("chẩn đoán qua search_widget", (d3, ghi2), ([a.name], []))
	if not kq:
		la("chẩn đoán các lần gọi gốc", ghi, [])
		la("chẩn đoán khớp", [T.khop_het(T.tach_chu("%s spo" % la_), r) for _, _, _, rr in ghi for r in rr], [])
	la("công thức: chữ cách nhau", _tim("%s spo" % la_, BOM_Q, loc), [a.name])
	la("công thức: chính tả cũ + chữ sau", _tim("pitaschio %s s" % la_, BOM_Q, loc), [a.name])
	la("công thức: bộ lọc loại mã không dùng trong sản xuất", c.name in _tim("sponge %s" % la_, BOM_Q, loc), False)
	la("chung: ngược thứ tự", _tim("paste %s" % la_, CHUNG_Q), [b.name])
	la("chung: một chữ như cũ", _tim(la_, CHUNG_Q), sorted([a.name, b.name, c.name]))
