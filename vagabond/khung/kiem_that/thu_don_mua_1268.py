# -*- coding: utf-8 -*-
"""v1268 trên ERPNext thật: ô don_mua có thật trên Kiem Banh Ngay, sống qua lần lưu, đọc ra màn đúng; đọc phiếu đặt và
danh mục Hàng hoá đúng cột; không thêm dòng bảng, không sinh bút toán. Bảng ngày riêng của ca, món riêng. Dữ liệu giả."""

import json
import unittest.mock as um

import frappe

from vagabond import dat_banh, kiem_banh
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, chu_thu, la
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi


@ca("v1268 đơn bánh mùa: ghi lên bảng ngày, lưu, đọc lại đúng; không thêm dòng, không sinh dòng sổ nào")
def _luu_doc():
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	truoc = so()
	b, ma = _bang_moi()
	b.append("dong", {"ma_hang": ma, "sx": 2})
	b.insert(ignore_permissions=True)
	_DA_TAO.append((b.doctype, b.name))
	ma_mua = "BASS9" + chu_thu(6).upper()
	don = [{"id": "THU-1", "status": 0, "items": [{"variation_info": {"display_id": ma_mua, "name": "Bánh mùa thử"}, "quantity": 2}]}]
	# Nguồn phiếu đặt chỉ còn dòng giả của ca, không đọc Sales Order nào của site (#592).
	phieu = [{"name": "THU-D", "parent": "THU-SO", "item_code": ma_mua, "qty": 3, "delivered_qty": 0}]
	with um.patch.object(dat_banh, "dong_phieu_dat", lambda ngay=None: [dict(d) for d in phieu]):
		la("có đổi", kiem_banh._ghi_don_mua(b, b.ngay, don), True)
	b.save(ignore_permissions=True)
	b.reload()
	la("lưu thật: 2 cái chờ chốt, 3 cái phiếu đặt", [(x["ma"], x["so"], x["cho"]) for x in json.loads(b.don_mua)], [(ma_mua, 5, 2)])
	with um.patch.object(dat_banh, "dong_phieu_dat", lambda ngay=None: [dict(d) for d in phieu]):
		la("chạy lại cùng đơn thì không đổi", kiem_banh._ghi_don_mua(b, b.ngay, don), False)
	m = kiem_banh.bang(b.ngay)
	la("màn nhận", [(x["ma"], x["ten"], x["so"], x["co_dong"]) for x in m["don_mua"]], [(ma_mua, "Bánh mùa thử", 5, 0)])
	la("bảng vẫn một dòng, Bán được giữ nguyên", [(d["ma_hang"], d["co_the_ban"]) for d in m["dong"]], [(ma, 2)])
	la("không sinh bút toán", so(), truoc)
