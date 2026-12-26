# -*- coding: utf-8 -*-
"""v1069 chạy THẬT: phiếu máy xin chuyển chỉ còn món Kho tổng có, món hết thành yêu cầu mua ở Gom.

Kế hoạch, công thức, tồn kho, mã chung, mã theo hãng đều là chứng từ thật của ca, ở kho riêng của ca.
Khẳng định: đúng mã kho đang giữ, đúng số, không ghi dòng sổ kho hay sổ cái nào.
"""

import uuid
from unittest import mock as um

import frappe
from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as nhap
from frappe.utils import flt, today

from vagabond import gom_mua, hang_duoc_mua
from vagabond import ke_hoach_sx as khsx
from vagabond import kho_san_xuat as ksx
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond import ton_toi_thieu as tt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _uom
from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1026 import _kho_cua_ca
from vagabond.khung.kiem_that.thu_tu_lam_cap_duoi_648 import _bom, _mon, _the_gioi


def _nhap(w, ma, kho, sl):
	d = nhap(item_code=ma, qty=sl, company=w.cty, to_warehouse=kho, rate=1000, do_not_save=True)
	d.insert()
	nen._DA_TAO.append(("Stock Entry", d.name))
	d.submit()


def _dung():
	"""Bánh cần 100 BO (kho tổng chỉ còn dưới mã hãng BOH), 50 SUA (kho tổng còn 20), 7 NHUY (hết)."""
	w = _the_gioi(nvl_tong=5000)
	tag = uuid.uuid4().hex[:10]
	w.bo, w.boh, w.sua, w.nhuy, w.tp2 = (_mon(tag, x) for x in ("BO", "BOH", "SUA", "NHUY", "TP2"))
	cha = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
	nh = frappe.get_doc({"doctype": "Item Group", "item_group_name": "KT1063 " + tag, "parent_item_group": cha, "is_group": 0})
	nh.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Group", nh.name))
	w.nhom = nh.name
	for m in (w.bo, w.boh, w.sua, w.nhuy):
		frappe.db.set_value("Item", m, {"item_group": w.nhom, "allow_alternative_item": 1, "is_purchase_item": 1})
	frappe.db.set_value("Item", w.boh, hang_duoc_mua.O_CHUNG, w.bo)
	frappe.clear_cache(doctype="Item")
	for m in (w.bo, w.boh, w.sua, w.nhuy, w.tp2):
		frappe.clear_document_cache("Item", m)
	alt = frappe.get_doc({"doctype": "Item Alternative", "item_code": w.bo, "alternative_item_code": w.boh, "two_way": 1})
	alt.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Alternative", alt.name))
	_nhap(w, w.boh, w.tong, 400)
	_nhap(w, w.sua, w.tong, 20)
	w.cha2 = _bom(w.tp2, w.cty, [{"item_code": m, "qty": q, "uom": _uom(), "rate": 1000} for m, q in ((w.bo, 100), (w.sua, 50), (w.nhuy, 7))])
	pp = frappe.get_doc({"doctype": "Production Plan", "company": w.cty, "posting_date": today(), "po_items": [
		{"item_code": w.tp2, "bom_no": w.cha2.name, "planned_qty": 1, "warehouse": w.kho_tp, "stock_uom": _uom(), "planned_start_date": today()}]})
	pp.flags.ignore_permissions = True
	pp.insert()
	nen._DA_TAO.append(("Production Plan", pp.name))
	w.pp = pp
	return w


@ca("v1069 thật CỔNG CHẶN: phiếu chuyển chỉ có hàng Kho tổng đang giữ, đúng mã theo hãng; bấm lại không xin thêm; không ghi sổ nào")
def _phieu():
	w = _dung()
	truoc = (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	with _kho_cua_ca(w):
		kq = khsx.xin_chuyen_nvl(w.pp.name, may=1)
		la("một phiếu", len(kq["phieu"]), 1)
		mr = frappe.get_doc("Material Request", kq["phieu"][0])
		nen._DA_TAO.append(("Material Request", mr.name))
		la("đúng mã kho giữ, đúng số", sorted((d.item_code, flt(d.stock_qty), d.from_warehouse) for d in mr.items),
			sorted([(w.boh, 100.0, w.tong), (w.sua, 20.0, w.tong)]))
		dung("nêu món hết", bool(kq["het"]) and kq["het"] in kq["ghi_chu"])
		lai = khsx.xin_chuyen_nvl(w.pp.name, may=1)
		la("bấm lại", lai["phieu"], [])
		can = [{"ma": w.bo, "kho": mr.items[0].warehouse, "can": 100}]
		la("kho còn bơ theo hãng", ksx.thieu_ca_kho_tong([dict(d) for d in can]), {})
		frappe.db.set_value("Item", w.boh, "end_of_life", today())
		frappe.clear_document_cache("Item", w.boh)
		la("mã hãng hết hạn dùng: hàng đó không chuyển được, phải mua", ksx.thieu_ca_kho_tong([dict(d) for d in can]), {w.bo: 100.0})
	la("không thêm dòng sổ cái, sổ kho nào", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), truoc)


@ca("v1069 thật: kho giao đúng phiếu thì phiếu xong, bếp hết thiếu món đó; phần Kho tổng hết vào Gom yêu cầu mua một lần, không ghi sổ cái")
def _sang_thu_mua():
	from erpnext.stock.doctype.material_request.material_request import make_stock_entry as tu_phieu

	w = _dung()
	with _kho_cua_ca(w):
		mr = khsx.xin_chuyen_nvl(w.pp.name, may=1)["phieu"][0]
		nen._DA_TAO.append(("Material Request", mr))
		se = tu_phieu(mr)
		se.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Stock Entry", se.name))
		se.submit()
		la("phiếu xin đã giao đủ", frappe.db.get_value("Material Request", mr, "status"), "Transferred")
		thieu = ksx.thieu_ca_kho_tong(nlk.tinh(w.pp)[0])
	la("bếp nhận 100 bơ theo hãng, 20 sữa; còn thiếu", thieu, {w.sua: 30.0, w.nhuy: 7.0})
	truoc = frappe.db.count("GL Entry")

	def tinh():
		with um.patch.object(tt, "_nhom", lambda: [w.nhom]):
			return tt.tinh(3, 7, 1, kho=w.tong, thieu=thieu)
	k = tinh()
	la("hai món phải mua, vượt trần vẫn mua vì kho đã hết", (sorted((m["ma"], m["sl"] * m["he_so"], m["ke_hoach"]) for m in k["mua"]), k["hoan"]),
		(sorted([(w.sua, 30.0, 1), (w.nhuy, 7.0, 1)]), []))
	frappe.db.set_value("Item", w.nhuy, "end_of_life", today())
	la("mã hết hạn dùng không vào phiếu mua", [m["ma"] for m in tinh()["mua"]], [w.sua])
	frappe.db.set_value("Item", w.nhuy, "end_of_life", "2099-12-31")
	ten = tt.lap_phieu(k["mua"], kho=w.tong, bo_phan=tt.BO_PHAN_KE_HOACH)
	nen._DA_TAO.append(("Material Request", ten))
	la("vào Gom yêu cầu mua", sorted((d["ma"], flt(d["xin"]), d["may"]) for d in gom_mua.dong_cho_gom([w.sua, w.nhuy])),
		sorted([(w.sua, 30.0, 1), (w.nhuy, 7.0, 1)]))
	la("đang chờ mua thì không soạn thêm", tinh()["mua"], [])
	la("không ghi sổ cái", frappe.db.count("GL Entry"), truoc)
