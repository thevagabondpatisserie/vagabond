# -*- coding: utf-8 -*-
"""v1142 chạy THẬT: một nhà cung cấp, hàng về hai kho, chốt ở Gom ra hai đơn mua, mỗi đơn một kho.

Kiểm trên ERPNext thật: đơn ghi sổ được, phiếu xin ghi đã đặt đủ, phiếu nhập từng đơn vào đúng kho,
bản in đơn nhiều kho ghi kho dưới từng món. Dữ liệu dựng riêng cho ca, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import gom_mua, in_don_mua, mua_hang
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu
from vagabond.bo_phan_nguoi import ten_ngan_kho


def _dung():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	w = frappe._dict(ct=cong_ty())
	w.k1, w.k2 = _kho_rieng(w.ct, "1142-A")[0], _kho_rieng(w.ct, "1142-B")[0]
	w.ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1142 NCC giả " + nen.chu_thu(),
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), "supplier_type": "Company"})).name
	w.a, w.b = _mon_thu("KT1142-A-" + nen.chu_thu()), _mon_thu("KT1142-B-" + nen.chu_thu())
	bang = frappe.db.get_single_value("Buying Settings", "buying_price_list")
	for m in (w.a, w.b):
		_luu(frappe.get_doc({"doctype": "Item Price", "item_code": m, "price_list": bang, "price_list_rate": 1000}))
	w.mr = _luu(frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct,
		"transaction_date": today(), "schedule_date": add_days(today(), 1),
		"items": [{"item_code": m, "qty": s, "warehouse": k, "schedule_date": add_days(today(), 1)}
			for m, s, k in ((w.a, 6, w.k1), (w.b, 4, w.k2), (w.b, 3, w.k1))]}))
	w.mr.submit()
	return w


@ca("v1142 thật: hàng về hai kho, chốt một lần ra hai đơn, mỗi đơn một kho; phiếu nhập vào đúng kho; bản in ghi kho khi đơn có nhiều kho")
def _hai_kho():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _dung()
	r = gom_mua.chot("", json.dumps([{"ma": w.a, "sl": 6}, {"ma": w.b, "sl": 7}]), w.ncc,
		cho={d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.a, w.b])})
	don = [frappe.get_doc("Purchase Order", t) for t in r["cac_don"]]
	nen._DA_TAO.extend(("Purchase Order", d.name) for d in don)
	la("hai đơn đã xác nhận (%s)" % r["ghi_chu"], [(d.docstatus, d.supplier) for d in don], [(1, w.ncc)] * 2)
	la("mỗi đơn một kho, đủ món", sorted((d.warehouse, d.item_code, flt(d.qty)) for p in don for d in p.items),
		sorted([(w.k1, w.a, 6.0), (w.k1, w.b, 3.0), (w.k2, w.b, 4.0)]))
	la("không đơn nào lẫn kho", [len({d.warehouse for d in p.items}) for p in don], [1, 1])
	w.mr.reload()
	la("phiếu xin đã đặt đủ", [flt(d.ordered_qty) for d in w.mr.items], [6, 4, 3])
	la("Gom hết món", gom_mua.dong_cho_gom([w.a, w.b]), [])
	la("danh sách đơn đọc ra kho", mua_hang.kho_cua_don([p.name for p in don]),
		{p.name: [ten_ngan_kho(p.items[0].warehouse)] for p in don})
	for p in don:
		pn = make_purchase_receipt(p.name)
		la("phiếu nhập về đúng kho", {d.warehouse for d in pn.items}, {p.items[0].warehouse})

	# Đơn lập tay trên Desk gộp hai kho: bản in thật phải ghi kho dưới từng món.
	html = in_don_mua.chen_kho_giao("{% for row in doc.items %}<td>{{ row.item_name }}</td>{% endfor %}")
	tay = frappe.get_doc({"doctype": "Purchase Order", "items": [{"item_name": "A", "warehouse": w.k1}, {"item_name": "B", "warehouse": w.k2}]})
	ra = frappe.render_template(html, {"doc": tay})
	dung("đơn hai kho in cả hai: " + ra[:200], all("<b>Giao: %s</b>" % ten_ngan_kho(k) in ra for k in (w.k1, w.k2)))
	dung("đơn một kho không ghi thêm", "Giao:" not in frappe.render_template(html, {"doc": don[0]}))
