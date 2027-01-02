# -*- coding: utf-8 -*-
"""v1164 chạy THẬT: tên hàng nối nhầm món không kéo tên, giá sang món này; sửa giá trên đơn mua đã xác nhận.

Thu mua báo 28/12/2026. Đối chiếu trên chứng từ thật: ánh xạ sai thua hoá đơn ghi sau; sửa giá thì tiền
hàng, thuế, tổng, lịch trả, giá mua lần cuối đổi đúng; đã có phiếu nhập thì không sửa được; phiếu nhập và
sổ cái theo đúng giá mới. Mọi bản ghi dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu."""

import json
import uuid

import frappe
from frappe.utils import add_days, flt, today

from vagabond import gom_mua, sua_don_mua, ten_hang_ncc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _phieu

F, M = "Bột trà thử 1164 F50", "Bột trà thử 1164 MOK4"


def _the_gioi():
	"""Hai món hạng F50 và MK4 của một nhà cung cấp; ánh xạ máy dò nối nhầm tên MOK4 vào món F50."""
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	tag = uuid.uuid4().hex[:8]
	w = frappe._dict(ct=cong_ty())
	w.kho = _kho_rieng(w.ct, "1164-KHO")[0]
	w.nho, w.kg = [_luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1164 %s %s" % (t, tag), "must_be_whole_number": 0})).name for t in ("g", "Kg")]
	w.f, w.m = [_luu(frappe.get_doc({"doctype": "Item", "item_code": "KT1164%s-%s" % (hang, tag), "item_name": "Bột trà thử %s" % hang,
		"item_group": _nhom_hang(), "stock_uom": w.nho, "is_stock_item": 1, "is_purchase_item": 1, "has_batch_no": 0,
		"valuation_method": "Moving Average", "uoms": [{"uom": w.nho, "conversion_factor": 1}, {"uom": w.kg, "conversion_factor": 1000}]})).name
		for hang in ("F50", "MK4")]
	w.ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1164 nhà giả " + tag, "supplier_type": "Company", "tax_id": "0000001164",
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")})).name
	ax = frappe.get_doc({"doctype": "MInvoice NCC Map", "supplier_mst": "0000001164", "ten_ncc": M, "item_code": w.f})
	ax.flags.ignore_mandatory = ax.flags.ignore_permissions = True
	w.ax = _luu(ax).name
	frappe.db.set_value("MInvoice NCC Map", w.ax, "modified", add_days(today(), -90), update_modified=False)
	for mon, ten, gia in ((w.f, F, 190000), (w.m, M, 300000)):
		hd = _phieu([(ten, 1, gia)], mon, w.ncc)
		hd.items[0].update({"uom": w.kg, "conversion_factor": 1000, "warehouse": w.kho})
		_luu(hd)
		hd.submit()
	return w


def _don(w, gia, ten, **them):
	po = frappe.get_doc({**them, "doctype": "Purchase Order", "company": w.ct, "supplier": w.ncc, "currency": "VND", "conversion_rate": 1,
		"transaction_date": today(), "schedule_date": add_days(today(), 1), "ignore_pricing_rule": 1,
		"items": [{"item_code": w.f, "qty": 2, "uom": w.kg, "conversion_factor": 1000, "rate": gia, "warehouse": w.kho,
			"schedule_date": add_days(today(), 1), ten_hang_ncc.O_HANG: ten}]})
	po.flags.ignore_permissions = True
	_luu(po)
	po.submit()
	po.reload()
	return po


@ca("v1164 thật: ánh xạ nối nhầm mà hoá đơn sau đã chọn món khác thì tên và giá không chạy sang; sửa ánh xạ sau thì theo ánh xạ")
def _lua_chon():
	w = _the_gioi()
	lc = ten_hang_ncc.lua_chon([w.f, w.m])
	la("món F50 chỉ có tên của nó", [(o["ten"], o["gia"], o["khac_hang"]) for o in lc[w.f]], [(F, 190.0, 0)])
	la("món MK4 giữ tên của nó", [(o["ten"], o["gia"], o["khac_hang"]) for o in lc[w.m]], [(M, 300.0, 0)])
	yc = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct, "transaction_date": today(),
		"schedule_date": add_days(today(), 2), "items": [{"item_code": w.f, "qty": 2000, "uom": w.nho, "conversion_factor": 1,
			"warehouse": w.kho, "schedule_date": add_days(today(), 2)}]})
	yc.flags.ignore_permissions = True
	_luu(yc)
	yc.submit()
	cho = {d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.f])}
	r = gom_mua.chot("", json.dumps([{"ma": w.f, "sl": 2000, "ten": F, "ncc": w.ncc, "gia": 185}]), w.ncc, cho=cho)
	don = frappe.get_doc("Purchase Order", r["don"])
	nen._DA_TAO.append(("Purchase Order", don.name))
	la("chốt với giá sửa tay (%s)" % r["ghi_chu"], [(d.qty, flt(d.rate), d.get(ten_hang_ncc.O_HANG)) for d in don.items], [(2, 185000, F)])
	frappe.db.set_value("MInvoice NCC Map", w.ax, "modified", add_days(today(), 1), update_modified=False)
	sau = {o["ten"]: o["khac_hang"] for o in ten_hang_ncc.lua_chon([w.f])[w.f]}
	la("người sửa ánh xạ sau cùng: tên về món F50, có nhắc khác hạng", sau, {F: 0, M: 1})


@ca("v1164 thật: sửa giá, tên hàng trên đơn đã xác nhận, số tiền và phiếu nhập đi theo; có phiếu nhập rồi thì chặn")
def _sua():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi()
	po = _don(w, 300000, M)
	r0, thue_cu = po.items[0], flt(po.total_taxes_and_charges)
	la("trước khi sửa", (flt(po.net_total), r0.get(ten_hang_ncc.O_HANG)), (600000, M))
	la("màn chỉ đưa tên của đúng món", [(x["ten"], x["gia"]) for x in sua_don_mua.xem(po.name, r0.name)["hang"]], [(F, 190000.0)])
	loi = ""
	try:
		sua_don_mua.sua(po.name, r0.name, 190000, F, gia_cu=1, ten_cu=M)
	except Exception as e:
		loi = str(e)
	frappe.clear_messages()
	dung("số đang nhìn đã cũ thì từ chối: " + loi, "vừa có người sửa" in loi and flt(frappe.db.get_value("Purchase Order", po.name, "net_total")) == 600000)
	sua_don_mua.sua(po.name, r0.name, 190000, F, gia_cu=300000, ten_cu=M)
	po.reload()
	d = po.items[0]
	la("vẫn là đơn đã xác nhận", po.docstatus, 1)
	la("dòng hàng", (flt(d.rate), flt(d.amount), flt(d.margin_rate_or_amount), d.get(ten_hang_ncc.O_HANG), d.name), (190000, 380000, 0, F, r0.name))
	dung("mô tả gửi nhà cung cấp đổi theo", F in (d.description or "") and M not in (d.description or ""))
	la("tiền hàng", flt(po.net_total), 380000)
	la("thuế theo tiền hàng mới", round(flt(po.total_taxes_and_charges)), round(thue_cu * 380000 / 600000))
	la("tổng bằng tiền hàng cộng thuế", flt(po.grand_total), 380000 + flt(po.total_taxes_and_charges))
	la("lịch trả bằng tổng đơn", round(sum(flt(x.payment_amount) for x in po.payment_schedule)), round(flt(po.rounded_total) or flt(po.grand_total)))
	la("giá mua lần cuối của món", flt(frappe.db.get_value("Item", w.f, "last_purchase_rate")), 190)
	dung("có ghi chú trên đơn", frappe.db.exists("Comment", {"reference_name": po.name, "comment_type": "Info", "content": ["like", "%Sửa dòng 1%"]}))
	pn = make_purchase_receipt(po.name)
	pn.flags.ignore_permissions = True
	_luu(pn)
	loi = ""
	try:
		sua_don_mua.sua(po.name, d.name, 1000, F, gia_cu=190000, ten_cu=F)
	except Exception as e:
		loi = str(e)
	frappe.clear_messages()
	dung("có phiếu nhập nháp thì không sửa: " + loi, "phiếu nhập" in loi)
	la("đơn giữ nguyên", flt(frappe.db.get_value("Purchase Order Item", d.name, "rate")), 190000)
	pn.submit()
	kho = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": pn.name, "is_cancelled": 0}, fields=["actual_qty", "stock_value_difference"])
	la("nhập kho đúng lượng, đúng giá trị mới", (sum(flt(k.actual_qty) for k in kho), sum(flt(k.stock_value_difference) for k in kho)), (2000, 380000))
	gl = nen.so_cai_cua(pn)
	tk_kho = frappe.db.get_value("Warehouse", w.kho, "account") or frappe.db.get_value("Company", w.ct, "default_inventory_account")
	la("sổ cái Nợ đúng tài khoản kho", round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account == tk_kho)), 380000)
	la("Nợ bằng Có", round(sum(flt(x.debit) for x in gl)), round(sum(flt(x.credit) for x in gl)))


@ca("v1164 thật: đơn ghi giá đã gồm VAT thì giá của tên hàng quy ra giá có thuế, lưu xong tiền hàng đúng bằng giá trước thuế")
def _gom_vat():
	from vagabond.khung.kiem_that.thu_thue_mua_1054 import _tk

	w = _the_gioi()
	hd = _phieu([(F, 1, 216000)], w.f, w.ncc)
	hd.items[0].update({"uom": w.kg, "conversion_factor": 1000, "warehouse": w.kho})
	hd.set("taxes", [])
	hd.append("taxes", {"charge_type": "On Net Total", "account_head": _tk(w), "rate": 8, "description": "VAT 8%", "category": "Total",
		"add_deduct_tax": "Add", "included_in_print_rate": 1})
	_luu(hd)
	hd.submit()
	la("hoá đơn ghi giá đã gồm VAT: lấy giá trước thuế", [round(o["gia"], 2) for o in ten_hang_ncc.lua_chon([w.f])[w.f]], [200.0])
	po = _don(w, 324000, M, vgb_thue_chon="8%", vgb_thue_gom=1)
	muc = flt(po.taxes[0].rate)
	la("đơn có thuế gồm trong giá", (po.taxes[0].included_in_print_rate, round(flt(po.net_total))), (1, round(648000 / (1 + muc / 100))))
	x = sua_don_mua.xem(po.name, po.items[0].name)
	la("giá điền sẵn đã gồm VAT", (x["gom"], [(o["ten"], o["gia"]) for o in x["hang"]]), (1, [(F, flt(200000 * (1 + muc / 100), 2))]))
	frappe.db.set_value("Purchase Order", po.name, "currency", "USD", update_modified=False)
	la("đơn ngoại tệ thì không điền giá tiền đồng", [(o["ten"], o["gia"]) for o in sua_don_mua.xem(po.name, po.items[0].name)["hang"]], [(F, 0)])
	frappe.db.set_value("Purchase Order", po.name, "currency", "VND", update_modified=False)
	sua_don_mua.sua(po.name, po.items[0].name, x["hang"][0]["gia"], F, gia_cu=324000, ten_cu=M)
	po.reload()
	la("tiền hàng, thuế, tổng", (round(flt(po.net_total)), round(flt(po.total_taxes_and_charges)), round(flt(po.grand_total))),
		(400000, round(4000 * muc), 400000 + round(4000 * muc)))
	la("lịch trả bằng tổng đơn", round(sum(flt(p.payment_amount) for p in po.payment_schedule)), round(flt(po.rounded_total) or flt(po.grand_total)))
