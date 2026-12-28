# -*- coding: utf-8 -*-
"""v1143 chạy THẬT: đơn vị mua gợi ý đọc từ đơn mua thật, đơn lập từ Gom ghi theo đơn vị mua.

Đối chiếu số lượng kho, tiền và phần đã đặt của phiếu xin. Dữ liệu dựng riêng cho ca, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import don_vi_mua, gom_mua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


@ca("v1143 thật: món chưa khai đơn vị mua, từng mua theo quy cách; Gom nhắc phiếu xin số quá nhỏ, chốt số chẵn thì đơn ghi theo quy cách, đúng tiền và phiếu xin đặt đủ")
def _don_vi():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	ct, chu = cong_ty(), nen.chu_thu()
	kho = _kho_rieng(ct, "1143")[0]
	chai = _luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1143 chai " + chu})).name
	ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1143 NCC giả " + chu,
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), "supplier_type": "Company"})).name
	ma = _mon_thu("KT1143-" + chu)
	mon = frappe.get_doc("Item", ma)
	goc = mon.stock_uom
	mon.append("uoms", {"uom": chai, "conversion_factor": 900})
	mon.purchase_uom = None
	_luu(mon)
	_luu(frappe.get_doc({"doctype": "Item Price", "item_code": ma, "uom": goc, "price_list_rate": 100,
		"price_list": frappe.db.get_single_value("Buying Settings", "buying_price_list")}))
	mai = add_days(today(), 1)
	cu = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": ncc, "company": ct, "transaction_date": today(), "schedule_date": mai,
		"items": [{"item_code": ma, "qty": 1, "uom": chai, "conversion_factor": 900, "rate": 90000, "warehouse": kho, "schedule_date": mai}]}))
	cu.submit()
	la("gợi ý theo đơn đã mua", don_vi_mua.goi_y(json.dumps([ma]))["mon"], {ma: {"dvt": chai, "he_so": 900.0}})

	mr = _luu(frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": ct,
		"transaction_date": today(), "schedule_date": mai,
		"items": [{"item_code": ma, "qty": 3, "uom": goc, "conversion_factor": 1, "warehouse": kho, "schedule_date": mai}]}))
	mr.submit()
	m = [x for g in gom_mua.ds()["nhom"] for x in g["mon"] if x["ma"] == ma][0]
	la("Gom nhắc và tính lại", (m["don_vi_nho"]["dvt"], m["don_vi_nho"]["nen"], [p["phieu"] for p in m["don_vi_nho"]["phieu"]]), (chai, 2700.0, [mr.name]))

	r = gom_mua.chot("", json.dumps([{"ma": ma, "sl": 2700}]), ncc, cho={d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([ma])})
	po = frappe.get_doc("Purchase Order", r["don"])
	nen._DA_TAO.append(("Purchase Order", po.name))
	la("đơn ghi 3 theo quy cách", [(d.uom, flt(d.qty), flt(d.stock_qty)) for d in po.items], [(chai, 3.0, 2700.0)])
	la("tiền hàng bằng số kho nhân giá", flt(po.items[0].amount), flt(flt(po.items[0].stock_uom_rate) * 2700, 2))
	la("món hết chờ gom", gom_mua.dong_cho_gom([ma]), [])
