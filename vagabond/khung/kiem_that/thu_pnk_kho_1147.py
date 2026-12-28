# -*- coding: utf-8 -*-
"""v1147 chạy THẬT: bản vá tắt đúng một Client Script tự điền kho; phiếu nhập nháp hàng về hai kho lưu lại vẫn đúng kho.

Dữ liệu dựng riêng cho ca, tự lùi về điểm lưu.
"""

import unittest.mock as um

import frappe
from frappe.utils import add_days, today

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, la
from vagabond.khung.kiem_that.thu_gom_theo_kho_1142 import _dung
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu
from vagabond.patches import v1147_pnk_kho as bv


@ca("v1147 thật: bản vá tắt đúng đoạn tự điền kho, chạy lại không đổi, đoạn khác giữ")
def _ban_va():
	def doan(ten):
		d = frappe.get_doc({"doctype": "Client Script", "name": ten, "dt": "Purchase Receipt", "view": "Form", "enabled": 1, "script": "// thử"})
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Client Script", d.name))
		return d.name
	cu, khac = doan("KT1147 cũ " + chu_thu()), doan("KT1147 khác " + chu_thu())
	with um.patch.object(bv, "DOAN_CU", cu):
		bv.execute()
		bv.execute()
	la("đoạn cũ tắt, đoạn khác giữ", [frappe.db.get_value("Client Script", x, "enabled") for x in (cu, khac)], [0, 1])
	with um.patch.object(bv, "DOAN_CU", "KT1147 không có " + chu_thu()):
		bv.execute()


@ca("v1147 thật: phiếu nhập của đơn hai kho, ô đầu phiếu để trống thì lưu lại vẫn đúng kho từng dòng")
def _luu_lai():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _dung()
	mai = add_days(today(), 1)
	po = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(), "schedule_date": mai,
		"items": [{"item_code": m, "qty": 2, "rate": 1000, "warehouse": k, "schedule_date": mai} for m, k in ((w.a, w.k1), (w.b, w.k2))]}))
	po.submit()
	pn = _luu(make_purchase_receipt(po.name))
	pn.reload()
	pn.save(ignore_permissions=True)
	la("kho từng dòng", [d.warehouse for d in pn.items], [w.k1, w.k2])
	la("ô đầu phiếu trống", pn.set_warehouse or "", "")
