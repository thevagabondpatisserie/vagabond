# -*- coding: utf-8 -*-
"""v1384 chạy THẬT: nối công thức hai tầng với đơn mua đã xác nhận ra hãng chocolate của bánh (anh Việt 02/01/2027).
Chỉ đọc. Mọi bản ghi dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu."""

import frappe

from vagabond import nguyen_lieu_mon as N
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_sai_hang_1164 import _don, _the_gioi


def _mon(w, duoi):
	g = frappe.db.get_value("Item", w.f, "item_group")
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": w.f + duoi, "item_name": "Món thử " + duoi, "item_group": g,
		"stock_uom": w.nho, "is_stock_item": 1, "uoms": [{"uom": w.nho, "conversion_factor": 1}]})).name


def _bom(w, mon, con):
	b = frappe.get_doc({"doctype": "BOM", "item": mon, "company": w.ct, "quantity": 1, "uom": w.nho, "is_active": 1, "is_default": 1,
		"currency": "VND", "conversion_rate": 1, "items": [{"item_code": con, "qty": 1, "uom": w.nho, "stock_uom": w.nho, "conversion_factor": 1, "rate": 1}]})
	b.flags.ignore_permissions = True
	_luu(b)
	b.submit()


@ca("v1384 thật: bánh > bán thành phẩm > chocolate, đơn mua ghi hãng thì nói; chưa mua, chưa có công thức, mua thêm hãng khác thì không nói")
def _noi():
	w = _the_gioi()
	frappe.db.set_value("Item", w.f, "item_name", "Chocolate thử, Dark chocolate")
	btp, banh, khong = _mon(w, "-P"), _mon(w, "-B"), _mon(w, "-K")
	_bom(w, btp, w.f)
	_bom(w, banh, btp)
	la("chưa có đơn mua", N.cho_mon([banh, khong]), {})
	_don(w, 190000, "Callebaut Socola Thử 2.5kg")
	la("đã mua", N.cho_mon([banh, khong]), {banh: "chocolate thử của hãng Callebaut, Bỉ"})
	frappe.db.set_value("Item", w.m, "vgb_ma_chung", w.f, update_modified=False)
	_don(frappe._dict(w, f=w.m), 190000, "Puratos Socola Thử 1kg")
	la("mã gom về cùng nguyên liệu mua hãng khác", N.cho_mon([banh, khong]), {})
