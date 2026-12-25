# -*- coding: utf-8 -*-
"""v1021 chạy THẬT: phiếu nhập mang mã chung, hoá đơn nhà cung cấp còn mang mã theo hãng.

Đối chiếu từ phiếu nhập tới sổ cái: hoá đơn nháp đổi về đúng mã phiếu, ghi sổ được, đúng tiền,
đúng Nợ/Có, kho không đổi thêm. Kèm: ô Đã gom vào mã, bộ lọc của màn xin mua, nhà cung cấp và
tên hàng của mã chung lấy từ mã theo hãng. Dữ liệu dựng riêng cho ca, tự lùi về điểm lưu.
"""

import frappe
from frappe.utils import flt, today

from vagabond import doi_chieu_mua, gom_mua, hang_duoc_mua, ten_hang_ncc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _ghi_so, _luu, _nguon, _phieu
from vagabond.khung.kiem_that.thu_ten_hang_ncc_991 import X, _the_gioi


def _chung(w):
	"""Mã chung cho món theo hãng của thế giới 991, cùng đơn vị kho."""
	m = _luu(frappe.get_doc({"doctype": "Item", "item_code": w.mon + "-C", "item_name": "Kem béo dùng chung 1017 " + nen.chu_thu(),
		"item_group": _nhom_hang(), "stock_uom": w.nho, "is_stock_item": 1, "is_purchase_item": 1, "has_batch_no": 0,
		"valuation_method": "Moving Average", "uoms": [{"uom": w.nho, "conversion_factor": 1}, {"uom": w.h1, "conversion_factor": 1000}]})).name
	d = frappe.get_doc("Item", w.mon)
	d.set(hang_duoc_mua.O_CHUNG, m)
	d.save(ignore_permissions=True)
	return m


@ca("v1021 thật: gom mã rồi thì màn xin mua chỉ còn mã chung; mã chung có nhà cung cấp, tên hàng của mã cũ; ô gom không trỏ sai được")
def _an_ma():
	w = _the_gioi(True)
	m = _chung(w)
	loc = {"disabled": 0, "has_variants": 0, "is_purchase_item": 1, "name": ["in", [m, w.mon]], hang_duoc_mua.O_CHUNG: ["is", "not set"]}
	la("màn xin mua", frappe.get_list("Item", filters=loc, pluck="name"), [m])
	la("tên hàng của mã chung", sorted(o["ten"] for o in ten_hang_ncc.lua_chon([m])[m]), sorted(o["ten"] for o in ten_hang_ncc.lua_chon([w.mon])[w.mon]))
	don = frappe.get_doc({"doctype": "Purchase Order", "company": w.ct, "supplier": w.b, "currency": "VND", "conversion_rate": 1,
		"transaction_date": today(), "schedule_date": today(), "ignore_pricing_rule": 1,
		"items": [{"item_code": w.mon, "qty": 1, "uom": w.h1, "conversion_factor": 1000, "rate": 1000, "warehouse": w.kho, "schedule_date": today()}]})
	_luu(don)
	don.submit()
	la("mã theo hãng vẫn lên đơn được, mã chung theo nhà đó", gom_mua._ncc_cua([m])[0][m], w.b)

	def _dat(ma, o, v):
		d = frappe.get_doc("Item", ma)
		d.set(o, v)
		return _loi(lambda: d.save(ignore_permissions=True))
	dung("ngừng mã chung", "mã chung" in _dat(m, "disabled", 1))
	dung("trỏ vòng", _dat(m, hang_duoc_mua.O_CHUNG, w.mon) != "")
	dung("trỏ chính nó", _dat(w.mon, hang_duoc_mua.O_CHUNG, w.mon) != "")


@ca("v1021 thật: phiếu xin mua nháp mang mã theo hãng, gửi đi thì về mã chung, lượng theo đơn vị kho giữ nguyên, giữ ghi chú; phiếu đã gửi, chuyển kho không bị đổi")
def _xin_ve_chung():
	w = _the_gioi(True)

	def _xin(loai):
		x = frappe.get_doc({"doctype": "Material Request", "material_request_type": loai, "company": w.ct, "transaction_date": today(),
			"schedule_date": today(), "set_warehouse": w.kho, "items": [{"item_code": w.mon, "qty": sl, "uom": dvt, "conversion_factor": cf,
				"warehouse": w.kho, "schedule_date": today(), "description": frappe.db.get_value("Item", w.mon, "item_name") + " - gấp"}
				for sl, dvt, cf in ((2, w.h1, 1000), (3, w.h5, 500))]})
		x.flags.ignore_permissions = True
		return _luu(x)
	p, ck = _xin("Purchase"), _xin("Material Issue")
	m = _chung(w)
	for x in (p, ck):
		x.reload()
		x.flags.ignore_permissions = True
		x.submit()
		x.reload()
	la("về mã chung", [(d.item_code, flt(d.qty), d.uom, flt(d.stock_qty)) for d in p.items], [(m, 2.0, w.h1, 2000.0), (m, 1500.0, w.nho, 1500.0)])
	dung("tên mới, ghi chú còn", all(d.item_name in d.description and d.description.endswith(" - gấp") for d in p.items))
	la("phiếu không phải mua giữ mã đang tồn", {d.item_code for d in ck.items}, {w.mon})
	la("phiếu đã gửi trước đó giữ nguyên", {d.item_code for d in frappe.get_doc("Material Request", w.yc.name).items}, {w.mon})


@ca("v1021 thật CỔNG KẾ TOÁN: phiếu nhập mã chung, hoá đơn điện tử mang mã theo hãng: nối đúng, ghi sổ đúng tiền, đúng tài khoản, kho không đổi")
def _so_cai():
	w = _the_gioi(False)
	m = _chung(w)
	pn = frappe.get_doc({"doctype": "Purchase Receipt", "company": w.ct, "supplier": w.a, "currency": "VND", "conversion_rate": 1,
		"posting_date": today(), "ignore_pricing_rule": 1, "items": [{"item_code": m, "qty": 4, "uom": w.h1, "conversion_factor": 1000,
			"rate": 100000, "warehouse": w.kho, ten_hang_ncc.O_HANG: X}]})
	pn.flags.ignore_permissions = True
	_luu(pn)
	pn.submit()
	ton = lambda ma: flt(frappe.db.get_value("Bin", {"item_code": ma, "warehouse": w.kho}, "actual_qty"))
	truoc = (ton(m), ton(w.mon))
	la("nhập 4.000 vào mã chung", truoc[0], 4000)
	g = _nguon([{"ten": X, "sluong": 4, "dgia": 100000, "thtien": 400000, "dvtinh": w.h1}], 0, 400000)
	hd = _phieu([(X, 4, 100000)], w.mon, w.a)
	hd.items[0].update({"uom": w.h1, "conversion_factor": 1000, "warehouse": w.kho})
	hd.custom_minvoice_id = g.name
	_luu(hd)
	hd.reload()
	la("tờ nháp mang mã theo hãng", hd.items[0].item_code, w.mon)
	la("gợi ý đúng phiếu", [p["name"] for p in doi_chieu_mua._goi_y(hd, doi_chieu_mua._dong_hd(hd.name))[0] if p["name"] == pn.name], [pn.name])
	ss = doi_chieu_mua.so_sanh(hd.name, [pn.name])
	la("màn so sánh thấy phiếu, không lệch lượng", [(r["item_code"], r["co_phieu"], r["lech_sl"]) for r in ss["dong"]], [(m, 1, 0.0)])
	la("xem so sánh không sửa tờ", frappe.db.get_value("Purchase Invoice Item", hd.items[0].name, "item_code"), w.mon)
	kq = doi_chieu_mua._noi(hd, [pn.name], True)
	la("nối không lỗi", kq["loi"], [])
	hd.save(ignore_permissions=True)
	hd.reload()
	d = hd.items[0]
	la("dòng mang mã phiếu nhập, giữ tên trên hoá đơn, giữ số", (d.item_code, d.ten_hang_ncc, flt(d.qty), flt(d.rate), flt(d.amount), d.pr_detail),
		(m, X, 4.0, 100000.0, 400000.0, pn.items[0].name))
	hd.flags.ignore_permissions = True
	_ghi_so(hd, 400000, 0)
	gl = nen.so_cai_cua(hd)
	la("Có phải trả người bán", round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == hd.credit_to), 2), 400000)
	treo = {x.account for x in nen.so_cai_cua(pn) if flt(x.credit) > 0}
	la("Nợ đúng tài khoản hàng về chưa có hoá đơn", round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account in treo), 2), 400000)
	la("kho không đổi thêm", (ton(m), ton(w.mon)), truoc)
	la("phiếu nhập đã đủ hoá đơn", flt(frappe.db.get_value("Purchase Receipt", pn.name, "per_billed")), 100.0)
