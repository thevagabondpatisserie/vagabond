# -*- coding: utf-8 -*-
"""v1148 chạy THẬT: hai phiếu xin cùng món cùng kho lên một dòng đơn mua.

Đối chiếu từ phiếu xin tới đơn mua, phiếu nhập: số đã đặt, đã nhận, trạng thái của TỪNG phiếu, số đang xin
ở kho, tồn kho và tiền; rồi huỷ ngược. Dữ liệu dựng riêng cho ca, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import gom_mua, gop_dong_mua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _dung():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	w = frappe._dict(ct=cong_ty())
	w.kho = _kho_rieng(w.ct, "1148")[0]
	w.ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1148 NCC giả " + nen.chu_thu(),
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), "supplier_type": "Company"})).name
	w.ma = _mon_thu("KT1148-" + nen.chu_thu())
	_luu(frappe.get_doc({"doctype": "Item Price", "item_code": w.ma, "price_list_rate": 1000,
		"price_list": frappe.db.get_single_value("Buying Settings", "buying_price_list")}))
	w.mr = []
	for _i in range(2):
		d = _luu(frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct,
			"transaction_date": today(), "schedule_date": add_days(today(), 1),
			"items": [{"item_code": w.ma, "qty": 48, "warehouse": w.kho, "schedule_date": add_days(today(), 1)}]}))
		d.submit()
		w.mr.append(d)
	return w


def _xem(w):
	"""[(đã đặt, đã nhận, % đặt, % nhận)] của từng phiếu theo thứ tự được chia, và số đang xin ở kho."""
	ra = []
	for d in w.mr:
		d.reload()
		ra.append((flt(d.items[0].ordered_qty), flt(d.items[0].received_qty), flt(d.per_ordered), flt(d.per_received)))
	return ra, flt(frappe.db.get_value("Bin", {"item_code": w.ma, "warehouse": w.kho}, "indented_qty"))


def _chot(w, sl):
	r = gom_mua.chot("", json.dumps([{"ma": w.ma, "sl": sl}]), w.ncc, cho={d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.ma])})
	don = [frappe.get_doc("Purchase Order", t) for t in r["cac_don"]]
	nen._DA_TAO.extend(("Purchase Order", d.name) for d in don)
	la("một đơn đã xác nhận (%s)" % r["ghi_chu"], [d.docstatus for d in don], [1])
	return don[0]


@ca("v1148 thật: hai phiếu 48 cùng kho ra một dòng 96, một dòng nhập kho; hai phiếu đều đã đặt đủ, đã nhận đủ; huỷ thì trả lại chờ mua")
def _mot_dong():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _dung()
	w.mr.sort(key=lambda d: d.name)
	la("trước khi chốt", _xem(w), ([(0, 0, 0, 0)] * 2, 96.0))
	po = _chot(w, 96)
	la("một dòng 96, đúng tiền", [(flt(d.qty), flt(d.amount), d.material_request_item) for d in po.items], [(96.0, 96000.0, None)])
	la("hai phiếu đặt đủ, kho hết treo số xin", _xem(w), ([(48, 0, 100, 0)] * 2, 0.0))
	la("trạng thái", [d.status for d in w.mr], ["Ordered"] * 2)
	la("Gom hết món", gom_mua.dong_cho_gom([w.ma]), [])
	la("tìm ra đơn từ phiếu xin", [gop_dong_mua.con_don(d.name) for d in w.mr], [po.name] * 2)

	loi = nen_loi(lambda: frappe.get_doc("Material Request", w.mr[0].name).cancel())
	dung("huỷ phiếu xin khi còn đơn thì chặn: " + loi, po.name in loi)

	pn = make_purchase_receipt(po.name)
	la("phiếu nhập một dòng 96", [(flt(d.qty), d.warehouse) for d in pn.items], [(96.0, w.kho)])
	pn.items[0].qty = pn.items[0].received_qty = 60
	_luu(pn)
	pn.submit()
	la("về 60: phiếu trước đủ, phiếu sau 12", _xem(w)[0], [(48, 48, 100, 100), (48, 12, 100, 25)])
	la("tồn kho và giá trị", tuple(flt(x) for x in frappe.db.get_value("Bin", {"item_code": w.ma, "warehouse": w.kho}, ["actual_qty", "stock_value"])), (60.0, 60000.0))
	p2 = _luu(make_purchase_receipt(po.name))
	la("phiếu nhập sau còn 36", [flt(d.qty) for d in p2.items], [36.0])
	p2.submit()
	la("về đủ", (_xem(w)[0], [d.status for d in w.mr]), ([(48, 48, 100, 100)] * 2, ["Received"] * 2))
	p2.reload()
	p2.cancel()
	pn.reload()
	pn.cancel()
	la("huỷ hai phiếu nhập", _xem(w)[0], [(48, 0, 100, 0)] * 2)
	po.reload()
	po.cancel()
	la("huỷ đơn: về lại chờ mua", _xem(w), ([(0, 0, 0, 0)] * 2, 96.0))
	la("Gom hiện lại đủ hai phiếu", sorted(d["xin"] for d in gom_mua.dong_cho_gom([w.ma])), [48.0, 48.0])


@ca("v1148 thật: đơn gộp mua thiếu, đợt sau đơn nối thẳng cộng đúng với phần gộp, không vượt số xin")
def _hai_dot():
	w = _dung()
	w.mr.sort(key=lambda d: d.name)
	_chot(w, 60)
	la("đợt một: 48 và 12", [x[0] for x in _xem(w)[0]], [48, 12])
	la("phần Thu mua chưa duyệt vẫn là số đang xin ở kho", _xem(w)[1], 36.0)
	xin = w.mr[1].items[0]
	tay = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(),
		"schedule_date": add_days(today(), 1), "items": [{"item_code": w.ma, "qty": 5, "rate": 1000, "warehouse": w.kho,
			"schedule_date": add_days(today(), 1), "material_request": w.mr[1].name, "material_request_item": xin.name}]}))
	loi = nen_loi(tay.submit)
	dung("phiếu sau chỉ duyệt 12 thì đơn tay 5 nữa bị chặn: " + loi, "cộng lại" in loi)
	la("chặn xong số còn nguyên", [x[0] for x in _xem(w)[0]], [48, 12])
	frappe.db.set_value("Material Request Item", xin.name, "sl_duyet", 17, update_modified=False)
	tay = frappe.get_doc("Purchase Order", tay.name)
	tay.submit()
	la("phiếu sau 12 gộp + 5 nối thẳng", ([x[0] for x in _xem(w)[0]], _xem(w)[1]), ([48, 17], 31.0))
	tay.reload()
	tay.cancel()
	la("huỷ đơn nối thẳng thì phần gộp còn nguyên", ([x[0] for x in _xem(w)[0]], _xem(w)[1]), ([48, 12], 36.0))


def _nhap_gop(w, dong):
	"""Đơn nháp lập như trên Desk. dong: [(số, phần gộp [(phiếu thứ mấy, số)] hoặc phiếu thứ mấy)]."""
	muc = []
	for sl, p in dong:
		d = {"item_code": w.ma, "qty": sl, "rate": 1000, "warehouse": w.kho, "schedule_date": add_days(today(), 1)}
		if isinstance(p, int):
			d.update(material_request=w.mr[p].name, material_request_item=w.mr[p].items[0].name)
		else:
			d[gop_dong_mua.O_GOP] = json.dumps([[w.mr[i].items[0].name, w.mr[i].name, s] for i, s in p])
		muc.append(d)
	return _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(),
		"schedule_date": add_days(today(), 1), "items": muc}))


@ca("v1148 thật: đơn gộp nháp, phiếu xin huỷ mất thì không xác nhận được; hai dòng cùng phiếu không vượt số duyệt (Codex PR 1147)")
def _nhap_roi_huy():
	w = _dung()
	for d in w.mr:
		frappe.db.set_value("Material Request Item", d.items[0].name, {"sl_duyet": 48, "nguoi_duyet_dong": frappe.session.user}, update_modified=False)
	po = _nhap_gop(w, [(96, [(0, 48), (1, 12)]), (36, 1)])
	la("gộp hạ về 60, cả đơn đúng 96", [flt(r.qty) for r in po.items], [60.0, 36.0])
	la("phần từng phiếu", [x[2] for x in gop_dong_mua.doc_o(po.items[0].get(gop_dong_mua.O_GOP))], [48.0, 12.0])
	po.submit()
	la("mỗi phiếu đúng 48", _xem(w), ([(48, 0, 100, 0)] * 2, 0.0))
	po.reload()
	po.cancel()
	la("huỷ đơn trả lại hết", [x[0] for x in _xem(w)[0]], [0, 0])

	po = _nhap_gop(w, [(96, [(0, 48), (1, 48)])])
	w.mr[0].reload()
	w.mr[0].cancel()
	loi = nen_loi(po.submit)
	dung("phiếu xin đã huỷ thì chặn: " + loi, w.mr[0].name in loi)
	la("đơn còn nháp, phiếu kia chưa ghi đã đặt", (frappe.db.get_value("Purchase Order", po.name, "docstatus"), _xem(w)[0][1][0]), (0, 0))


@ca("v1148 thật: món xin hai lần, Lấy phiếu mới nhất thì phiếu cũ ghi từ chối kèm lý do, phiếu mới còn nguyên trong Gom")
def _lay_moi():
	w = _dung()
	m = [x for g in gom_mua.ds()["nhom"] for x in g["mon"] if x["ma"] == w.ma][0]
	la("máy nhắc, số mua không tự bớt", ([[p["phieu"] for p in m["phieu"] if p["dong"] in n] for n in m["trung"]], m["mua"]), ([sorted(d.name for d in w.mr)], 96.0))
	frappe.db.set_value("Material Request", w.mr[1].name, "creation", add_days(frappe.utils.now_datetime(), 1), update_modified=False)
	r = gom_mua.lay_phieu_moi(w.ma, json.dumps({d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.ma])}))
	la("giữ phiếu sau", (r["giu"], r["bo"]), (w.mr[1].name, [w.mr[0].name]))
	w.mr[0].reload()
	la("phiếu cũ", (flt(w.mr[0].items[0].qty), flt(w.mr[0].items[0].sl_duyet), w.mr[0].items[0].ly_do_duyet), (48.0, 0.0, "Trùng với phiếu %s xin sau" % w.mr[1].name))
	la("Gom còn đúng phiếu mới", [(d["phieu"], d["xin"]) for d in gom_mua.dong_cho_gom([w.ma])], [(w.mr[1].name, 48.0)])


def nen_loi(viec):
	frappe.db.savepoint("kt1148")
	try:
		viec()
	except Exception as e:
		frappe.db.rollback(save_point="kt1148")
		return str(e)
	return ""
