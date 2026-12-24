# -*- coding: utf-8 -*-
"""v1015 chạy THẬT: bao bì của công thức thành phẩm trừ ở kho nhận bánh.

Câu tầng khung không trả lời được: hook before_validate đổi kho dòng bao bì có được
ERPNext giữ tới lúc ghi sổ kho không, sổ kho có trừ đúng kho nhận bánh và KHÔNG trừ kho
bếp không, và nguyên liệu thường vẫn trừ kho bếp.

Mọi mã, kho dựng riêng trong ca, dữ liệu giả, tự lùi về điểm lưu. Kho bếp dùng kho lá
Pastry của ca thu_kho_dich_512 (site trắng thì dựng tạm).
"""

import frappe
from frappe.utils import flt, nowdate, nowtime

from vagabond import kho_san_xuat as ksx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, cong_ty, la
from vagabond.khung.kiem_that.thu_kho_dich_512 import _kho_bep, _nhap, _sle_kho
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang, _uom


def _luu(doc):
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((doc.doctype, doc.name))
	return doc


def _nhom_bao_bi():
	if not frappe.db.exists("Item Group", "Bao bì"):
		goc = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
		_luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Bao bì", "parent_item_group": goc, "is_group": 1}))
	return _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Bao bì thử " + chu_thu(),
		"parent_item_group": "Bao bì", "is_group": 0})).name


def _mon(ten, nhom):
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": "KTBB" + chu_thu(6).upper(), "item_name": ten,
		"item_group": nhom, "stock_uom": _uom(), "is_stock_item": 1,
		"vgb_ly_do_ma_rieng": "Loại hàng khác hẳn"})).name


@ca("v1015 phiếu hoàn tất bánh nhập kho Sales: hộp trừ ở kho Sales, nguyên liệu trừ kho bếp, kho bếp không mất hộp")
def _bao_bi_1015():
	cty = cong_ty()
	bep = _kho_bep(cty, "pastry", ksx.NGUYEN_LIEU)
	sales = _luu(frappe.get_doc({"doctype": "Warehouse", "warehouse_name": "Kho Sales thử " + chu_thu(), "company": cty})).name
	nhom_nl = _nhom_hang()
	nvl = _mon("Bột thử " + chu_thu(), nhom_nl)
	hop = _mon("Hộp bánh thử " + chu_thu(), _nhom_bao_bi())
	tp = _mon("Bánh thử " + chu_thu(), nhom_nl)
	_nhap(nvl, bep, 10, cty)
	_nhap(hop, sales, 5, cty)
	_nhap(hop, bep, 5, cty)

	se = frappe.new_doc("Stock Entry")
	se.company, se.purpose, se.stock_entry_type = cty, "Manufacture", "Manufacture"
	se.set_posting_time, se.posting_date, se.posting_time = 1, nowdate(), nowtime()
	se.append("items", {"item_code": nvl, "qty": 2, "s_warehouse": bep})
	se.append("items", {"item_code": hop, "qty": 1, "s_warehouse": bep})
	se.append("items", {"item_code": tp, "qty": 1, "t_warehouse": sales, "is_finished_item": 1, "basic_rate": 5000})
	_luu(se)
	se.submit()

	la("hộp trừ ở kho Sales", _sle_kho(se.name, hop), [(sales, -1.0)])
	la("nguyên liệu trừ kho bếp", _sle_kho(se.name, nvl), [(bep, -2.0)])
	la("kho bếp còn đủ 5 hộp", flt(frappe.db.get_value("Bin", {"item_code": hop, "warehouse": bep}, "actual_qty")), 5.0)
