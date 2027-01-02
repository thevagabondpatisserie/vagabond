# -*- coding: utf-8 -*-
"""v1045 chạy THẬT: huỷ phần chưa giao của đơn mua rồi chọn mua lại phần thiếu.

Trước đây huỷ xong thì phần thiếu biến mất: ERPNext vẫn đếm đơn đã đóng vào số đã đặt của phiếu xin,
nên món không hiện lại ở Gom, và đơn thay thế nối về phiếu cũ bị chặn vì vượt số xin. Mọi dữ liệu dựng
riêng cho ca và tự lùi về điểm lưu.
"""

import frappe
from frappe.utils import add_days, flt, now_datetime, today

from vagabond import don_mua_cho, gom_mua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_dat_trung_930 import _nguoi_thu_mua
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _xin(w, so):
	mr = _luu(frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct,
		"transaction_date": add_days(today(), -6), "schedule_date": add_days(today(), -5),
		"items": [{"item_code": m, "qty": s, "warehouse": w.kho, "schedule_date": add_days(today(), -5)} for m, s in so]}))
	if mr.meta.has_field("bo_phan_yeu_cau"):
		mr.db_set("bo_phan_yeu_cau", "Bếp giả 1045", update_modified=False)
	mr.submit()
	return mr


def _don(w, mr, cach=5, noi=True):
	# Thu mua chốt đủ số xin ở Gom trước, không thì cửa duyệt chặn đơn (duyet_ycmh.chan_don_mua_trai_duyet).
	for d in mr.items:
		frappe.db.set_value("Material Request Item", d.name, {"nguoi_duyet_dong": "Administrator", "sl_duyet": d.qty,
			"duyet_luc": now_datetime()}, update_modified=False)
	po = _luu(frappe.get_doc({"doctype": "Purchase Order", "company": w.ct, "supplier": w.ncc, "currency": "VND", "conversion_rate": 1,
		"transaction_date": add_days(today(), -cach), "schedule_date": add_days(today(), 1),
		"items": [{"item_code": d.item_code, "qty": d.qty, "uom": d.uom, "conversion_factor": d.conversion_factor, "rate": 1000,
			"warehouse": w.kho, "schedule_date": add_days(today(), 1), **({"material_request": mr.name, "material_request_item": d.name} if noi else {})}
			for d in mr.items]}))
	po.submit()
	return po


def _dung(noi=True):
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	w = frappe._dict(ct=cong_ty())
	w.kho = _kho_rieng(w.ct, "1045")[0]
	w.ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1045 NCC giả " + nen.chu_thu(),
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), "supplier_type": "Company"})).name
	w.a, w.b = _mon_thu("KT1045-A-" + nen.chu_thu()), _mon_thu("KT1045-B-" + nen.chu_thu())
	w.mr = _xin(w, [(w.a, 10), (w.b, 5)])
	w.po = _don(w, w.mr, noi=noi)
	return w


def _nhan(w, a=4):
	"""Phiếu nhập kho nháp: chỉ nhận `a` của món A."""
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	pn = make_purchase_receipt(w.po.name)
	pn.items = [d for d in pn.items if d.item_code == w.a]
	pn.items[0].qty = pn.items[0].received_qty = a
	pn.insert(ignore_permissions=True)
	return pn


def _phieu_moi(w):
	return frappe.get_all("Material Request Item", filters={"item_code": ["in", [w.a, w.b]], "parent": ["!=", w.mr.name]},
		fields=["parent", "item_code", "qty", "warehouse", "docstatus"], order_by="idx asc")


def _cho(w):
	return sorted((d["ma"], flt(d["xin"])) for d in gom_mua.dong_cho_gom([w.a, w.b]))


@ca("v1045 thật: huỷ phần chưa giao rồi mua lại thì đúng phần thiếu vào Gom, đơn thay thế ghi sổ được, bấm lần hai không xin trùng, không ghi sổ")
def _mua_lai():
	w = _dung()
	la("đặt đủ thì Gom không còn", _cho(w), [])
	pn = _nhan(w)
	# v1420: phiếu nháp chỉ tính là kho đang nhận khi có dấu hiệu hàng về, ở đây là hoá đơn của chuyến 4 món A.
	from vagabond.khung.kiem_that.thu_nhan_du_1053 import _hd

	_hd(w.ncc, [(w.a, 4, 1000)], today())
	loi = _loi(lambda: don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng", 1))
	dung("kho đang nhận dở thì chưa cho mua lại: " + str(loi)[:120], "Kho đang nhận" in str(loi))
	la("bị chặn thì đơn còn mở, chưa có phiếu xin", (frappe.db.get_value("Purchase Order", w.po.name, "status") != "Closed", _phieu_moi(w)), (True, []))
	pn.submit()
	truoc = (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	goc = frappe.session.user
	try:
		nguoi = _nguoi_thu_mua()
		# ERPNext từ 16.30 soát quyền đọc Món khi lưu phiếu xin. Vai Thu mua riêng của app không kèm quyền đó,
		# người làm Thu mua có thêm vai mua hàng chuẩn.
		frappe.get_doc("User", nguoi).add_roles("Purchase User")
		frappe.set_user(nguoi)
		kq = don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng", 1)
		lai = don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng", 1)
	finally:
		frappe.set_user(goc)
	la("đơn cũ đã đóng", frappe.db.get_value("Purchase Order", w.po.name, "status"), "Closed")
	la("một phiếu xin mới đã gửi, đúng phần chưa giao", [(d.parent, d.item_code, flt(d.qty), d.warehouse, d.docstatus) for d in _phieu_moi(w)],
		[(kq["phieu"], w.a, 6.0, w.kho, 1), (kq["phieu"], w.b, 5.0, w.kho, 1)])
	la("bấm lần hai không lập thêm", lai.get("phieu"), None)
	moi = frappe.get_doc("Material Request", kq["phieu"])
	if moi.meta.has_field("bo_phan_yeu_cau"):
		la("giữ bộ phận đã xin", moi.bo_phan_yeu_cau, "Bếp giả 1045")
	la("Gom hiện đúng phần thiếu", _cho(w), sorted([(w.a, 6.0), (w.b, 5.0)]))
	la("không ghi sổ cái, không ghi kho", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), truoc)
	thay = _don(w, moi, cach=0)
	la("đơn thay thế ghi sổ được", frappe.db.get_value("Purchase Order", thay.name, "docstatus"), 1)
	la("đặt xong thì Gom hết", _cho(w), [])


@ca("v1045 thật: huỷ phần chưa giao mà không mua lại thì đơn đóng, không sinh phiếu xin nào")
def _khong_mua_lai():
	w = _dung()
	kq = don_mua_cho.huy_phan_chua_giao(w.po.name, "Dọn đơn cũ giả")
	la("đơn đã đóng", frappe.db.get_value("Purchase Order", w.po.name, "status"), "Closed")
	la("không phiếu xin, Gom không có gì", (kq.get("phieu"), _phieu_moi(w), _cho(w)), (None, [], []))


@ca("v1045 thật: đơn mua lập tay không nối phiếu xin, mua lại phần thiếu thì phiếu cũ không hiện lại cùng phiếu mới")
def _don_tay():
	w = _dung(noi=False)
	la("đơn tay đã lo đủ thì Gom không còn", _cho(w), [])
	_nhan(w).submit()
	kq = don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng", 1)
	la("đơn nhớ phiếu mua lại", frappe.db.get_value("Purchase Order", w.po.name, don_mua_cho.O_MUA_LAI), kq["phieu"])
	la("Gom chỉ hiện phần thiếu, một lần", _cho(w), sorted([(w.a, 6.0), (w.b, 5.0)]))


@ca("v1045 thật: đơn mua lập tay, chọn không mua lại thì phiếu xin cũ không tự hiện lại ở Gom; mở lại rồi kho đóng thì hiện")
def _don_tay_khong():
	from vagabond import nhan_hang

	w = _dung(noi=False)
	don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng")
	doc = lambda: frappe.db.get_value("Purchase Order", w.po.name, don_mua_cho.O_MUA_LAI) or ""
	la("nhớ lựa chọn, Gom không hiện", (doc(), _phieu_moi(w), _cho(w)), (don_mua_cho.KHONG_MUA_LAI, [], []))
	# Mở lại trên Desk: lệnh của ERPNext, không qua hàm của app.
	frappe.get_doc("Purchase Order", w.po.name).update_status("Submitted")
	nhan_hang.dong_phan_con_lai(w.po.name, "Kho giả đóng")
	la("kho đóng thì phiếu xin cũ hiện lại để Thu mua quyết", (doc(), _cho(w)), ("", sorted([(w.a, 10.0), (w.b, 5.0)])))


@ca("v1045 thật: món đã ngừng mua thì báo rõ, đơn giữ nguyên, không sinh phiếu xin")
def _mon_ngung():
	w = _dung()
	frappe.db.set_value("Item", w.b, "disabled", 1, update_modified=False)
	loi = _loi(lambda: don_mua_cho.huy_phan_chua_giao(w.po.name, "NCC giả hết hàng", 1))
	dung("báo món ngừng mua: " + str(loi)[:120], "đã ngừng mua" in str(loi))
	la("đơn còn mở, không phiếu xin", (frappe.db.get_value("Purchase Order", w.po.name, "status") != "Closed", _phieu_moi(w)), (True, []))
