# -*- coding: utf-8 -*-
"""v991 chạy THẬT: một mã hàng, hai hãng, từ yêu cầu mua tới sổ cái.

Yêu cầu mua -> Gom yêu cầu mua chốt hai hãng -> đơn mua -> phiếu nhập -> hoá đơn nhà
cung cấp. Đối chiếu: lượng nhập kho theo đúng cỡ từng hãng, giá vốn bình quân, hoá đơn
nối đúng dòng phiếu của từng hãng dù thứ tự ngược, sổ cái đúng tiền, đúng Nợ/Có.

Món, đơn vị, kho, nhà cung cấp đều dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import json
import uuid

import frappe
from frappe.utils import add_days, flt, today

from vagabond import dac_diem_hang, doi_chieu_mua, gom_mua, gop_dong_mua, ten_hang_ncc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _ghi_so, _luu, _nguon, _phieu

X, Y = "Kem thử 991 hãng X 1L", "Kem thử 991 hãng Y 500ml"


def _the_gioi(hai_nha):
	"""Một món tính kho theo đơn vị nhỏ, hai quy cách 1000 và 500, đã từng mua mỗi hãng một lần."""
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	tag = uuid.uuid4().hex[:8]
	w = frappe._dict(ct=cong_ty())
	w.kho = _kho_rieng(w.ct, "991-KHO")[0]
	w.nho, w.h1, w.h5 = [_luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT991 %s %s" % (t, tag),
		"must_be_whole_number": 0})).name for t in ("ml", "Hộp", "Hộp 500")]
	w.mon = _luu(frappe.get_doc({"doctype": "Item", "item_code": "KT991-" + tag, "item_name": "Kem sữa thử 991",
		"item_group": _nhom_hang(), "stock_uom": w.nho, "is_stock_item": 1, "is_purchase_item": 1, "has_batch_no": 0,
		"valuation_method": "Moving Average", "uoms": [{"uom": w.nho, "conversion_factor": 1},
			{"uom": w.h1, "conversion_factor": 1000}, {"uom": w.h5, "conversion_factor": 500}]})).name

	def ncc(chu):
		return _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT991 nhà %s giả %s" % (chu, tag),
			"supplier_type": "Company", "supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")})).name

	w.a = ncc("A")
	w.b = ncc("B") if hai_nha else w.a
	for nha, ten, dvt, cf, gia in ((w.a, X, w.h1, 1000, 100000), (w.b, Y, w.h5, 500, 60000)):
		hd = _phieu([(ten, 1, gia)], w.mon, nha)
		hd.items[0].update({"uom": dvt, "conversion_factor": cf, "warehouse": w.kho})
		_luu(hd)
		hd.submit()
	yc = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct,
		"transaction_date": today(), "schedule_date": add_days(today(), 2),
		"items": [{"item_code": w.mon, "qty": sl, "uom": w.nho, "conversion_factor": 1, "warehouse": w.kho,
			"schedule_date": add_days(today(), n)} for sl, n in ((5000, 2), (1000, 3))]})
	yc.flags.ignore_permissions = True
	_luu(yc)
	yc.submit()
	w.yc = yc
	return w


def _chot(w):
	# Món chưa có đơn mua nào nên màn xếp vào nhóm "Chưa có nhà cung cấp" (ncc rỗng).
	r = gom_mua.chot("", json.dumps([{"ma": w.mon, "sl": 4000, "ten": X, "ncc": w.a},
		{"ma": w.mon, "sl": 2000, "ten": Y, "ncc": w.b}]), w.a, cho={d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.mon])})
	don = [frappe.get_doc("Purchase Order", t) for t in r["cac_don"]]
	nen._DA_TAO.extend(("Purchase Order", d.name) for d in don)
	la("các đơn đã xác nhận (%s)" % r["ghi_chu"], [d.docstatus for d in don], [1] * len(don))
	return don


def _dong(doc):
	return [(d.get(ten_hang_ncc.O_HANG), flt(d.qty), flt(d.conversion_factor), flt(d.rate)) for d in doc.items]


@ca("v991 thật: hai hãng của hai nhà, chốt một lần ra hai đơn đúng hộp, đúng giá; yêu cầu mua được ghi đã đặt đủ")
def _hai_nha():
	w = _the_gioi(True)
	lc = ten_hang_ncc.lua_chon([w.mon])[w.mon]
	la("đọc được hai tên từ hoá đơn đã ghi sổ", sorted((o["ten"], o["ncc"], o["he_so"], o["gia"]) for o in lc),
		sorted([(X, w.a, 1000.0, 100.0), (Y, w.b, 500.0, 120.0)]))
	don = _chot(w)
	la("nhà của nhóm trước", [d.supplier for d in don], [w.a, w.b])
	la("đơn A", _dong(don[0]), [(X, 4, 1000, 100000)])
	# v1148: cùng món, hãng, giá, kho thì một dòng, phần của từng dòng yêu cầu nằm trong ô gộp.
	la("đơn B một dòng cho hai dòng yêu cầu", _dong(don[1]), [(Y, 4, 500, 60000)])
	la("phần từng dòng yêu cầu", sorted((t, sl) for t, _p, sl in gop_dong_mua.doc_o(don[1].items[0].get(gop_dong_mua.O_GOP))),
		sorted([(w.yc.items[0].name, 1000.0), (w.yc.items[1].name, 1000.0)]))
	dung("mô tả gửi nhà cung cấp có tên hàng", X in (don[0].items[0].description or ""))
	mau = _luu(frappe.get_doc({"doctype": "Print Format", "name": "KT991 " + uuid.uuid4().hex[:8], "doc_type": "Purchase Order",
		"standard": "No", "custom_format": 1, "print_format_type": "Jinja",
		"html": "{% for row in doc.items %}<table><tr><td>{{ row.item_name }}</td></tr></table>{% endfor %}"}))
	la("chèn vào mẫu in, lần hai không đổi", (ten_hang_ncc.them_vao_mau_in(mau.name), ten_hang_ncc.them_vao_mau_in(mau.name)), (1, 0))
	html = frappe.db.get_value("Print Format", mau.name, "html")
	# v1183: bản in ghi từng dòng Nhãn hiệu, Xuất xứ, Quy cách thay cho tên dài.
	in_ra, dong_in = frappe.render_template(html, {"doc": don[0]}), dac_diem_hang.doc(don[0].items[0].get(dac_diem_hang.O))
	dung("bản in thật có đủ dòng dưới tên món: " + in_ra, bool(dong_in) and all("%s:</span> %s" % x in in_ra for x in dong_in))
	w.yc.reload()
	la("yêu cầu mua đã đặt đủ", [flt(d.ordered_qty) for d in w.yc.items], [5000, 1000])
	la("không còn chờ gom", gom_mua.dong_cho_gom([w.mon]), [])
	# Nguồn thứ hai: ánh xạ hoá đơn điện tử, tên chưa từng mua vẫn hiện để chọn, chưa có giá.
	mst = "0000000991"
	frappe.db.set_value("Supplier", w.a, "tax_id", mst)
	ax = frappe.get_doc({"doctype": "MInvoice NCC Map", "supplier_mst": mst, "ten_ncc": "Kem thử 991 hãng Z", "item_code": w.mon})
	ax.flags.ignore_mandatory = ax.flags.ignore_permissions = True
	_luu(ax)
	la("tên trong ánh xạ thành lựa chọn", [(o["ncc"] == w.a, o["gia"]) for o in ten_hang_ncc.lua_chon([w.mon])[w.mon]
		if o["ten"] == "Kem thử 991 hãng Z"], [(True, 0.0)])


@ca("v991 thật: một nhà bán hai hãng, đơn hai dòng, phiếu nhập mang tên hàng, hoá đơn thứ tự ngược nối đúng dòng, sổ kho và sổ cái đúng")
def _toi_so_cai():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi(False)
	don = _chot(w)
	la("một đơn", len(don), 1)
	tong = 4 * 100000 + 4 * 60000
	la("tiền hàng", sum(flt(d.amount) for d in don[0].items), tong)
	pn = make_purchase_receipt(don[0].name)
	pn.flags.ignore_permissions = True
	_luu(pn)
	la("phiếu nhập mang đúng tên từng dòng", _dong(pn), _dong(don[0]))
	pn.submit()
	kho = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": pn.name, "is_cancelled": 0}, fields=["actual_qty", "stock_value_difference"])
	la("nhập kho 6.000 đơn vị nhỏ", sum(flt(k.actual_qty) for k in kho), 6000)
	lech = sum(flt(k.stock_value_difference) for k in kho) - tong
	dung("giá trị kho bằng tiền đặt, lệch %s không quá một đồng" % lech, abs(lech) <= 1)
	von = flt(frappe.db.get_value("Bin", {"item_code": w.mon, "warehouse": w.kho}, "valuation_rate"))
	dung("giá vốn bình quân hai hãng: %s" % von, abs(von - tong / 6000) < 0.01)

	# Hoá đơn nhà cung cấp: hãng Y đứng trước, nhà cung cấp ghi mỗi hãng một dòng.
	la_y = [d for d in pn.items if d.get(ten_hang_ncc.O_HANG) == Y]
	g = _nguon([{"ten": Y, "sluong": flt(la_y[0].qty), "dgia": 60000, "thtien": 60000 * flt(la_y[0].qty), "dvtinh": w.h5},
		{"ten": X, "sluong": 4, "dgia": 100000, "thtien": 400000, "dvtinh": w.h1}], 0, 400000 + 60000 * flt(la_y[0].qty))
	hd = _phieu([(Y, flt(la_y[0].qty), 60000), (X, 4, 100000)], w.mon, w.a)
	for d, (dvt, cf) in zip(hd.items, ((w.h5, 500), (w.h1, 1000))):
		d.update({"uom": dvt, "conversion_factor": cf, "warehouse": w.kho})
	hd.custom_minvoice_id = g.name
	_luu(hd)
	hd.reload()
	kq = doi_chieu_mua._noi(hd, [pn.name], True)
	la("nối không lỗi", kq["loi"], [])
	hd.save(ignore_permissions=True)
	ten_pn = {d.name: d.get(ten_hang_ncc.O_HANG) for d in pn.items}
	la("mỗi dòng hoá đơn vào đúng dòng phiếu cùng hãng", [(d.ten_hang_ncc, ten_pn.get(d.pr_detail)) for d in hd.items], [(Y, Y), (X, X)])
	hd.flags.ignore_permissions = True
	tien = 400000 + 60000 * flt(la_y[0].qty)
	_ghi_so(hd, tien, 0)
	gl = nen.so_cai_cua(hd)
	la("Có phải trả người bán", round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == hd.credit_to), 2), tien)
	tk_treo = {x.account for x in nen.so_cai_cua(pn) if flt(x.credit) > 0}
	la("Nợ đúng tài khoản hàng về chưa có hoá đơn mà phiếu nhập đã Có", round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account in tk_treo), 2), tien)


@ca("v991 thật: số duyệt chặn trên tổng các dòng tách; đơn mua mới gõ tay được điền tên hàng của đúng nhà cung cấp")
def _hang_rao():
	w = _the_gioi(True)
	d = w.yc.items[0]
	frappe.db.set_value("Material Request Item", d.name, {"sl_duyet": 5000, "nguoi_duyet_dong": "Administrator"}, update_modified=False)
	po = frappe.get_doc({"doctype": "Purchase Order", "company": w.ct, "supplier": w.b, "currency": "VND", "conversion_rate": 1,
		"transaction_date": today(), "schedule_date": add_days(today(), 2), "ignore_pricing_rule": 1,
		"items": [{"item_code": w.mon, "qty": sl, "uom": dvt, "conversion_factor": cf, "rate": 1000, "warehouse": w.kho,
			"schedule_date": add_days(today(), 2), "material_request": w.yc.name, "material_request_item": d.name}
			for sl, dvt, cf in ((3, w.h1, 1000), (8, w.h5, 500))]})
	_luu(po)
	la("hạ dòng sau cho tổng đúng 5.000", [(flt(x.qty), flt(x.conversion_factor)) for x in po.items], [(3, 1000), (4, 500)])
	la("điền tên hàng của nhà B, chỉ cho dòng đúng cỡ", [x.get(ten_hang_ncc.O_HANG) or "" for x in po.items], ["", Y])
	khong_hs = _luu(frappe.get_doc({"doctype": "Purchase Order", "company": w.ct, "supplier": w.b, "currency": "VND",
		"conversion_rate": 1, "transaction_date": today(), "schedule_date": add_days(today(), 2), "ignore_pricing_rule": 1,
		"items": [{"item_code": w.mon, "qty": 3, "uom": dvt, "rate": 1000, "warehouse": w.kho, "schedule_date": add_days(today(), 2)}
			for dvt in (w.h1, w.h5)]}))
	la("đơn gõ tay không ghi hệ số: ERPNext điền hệ số trước, rồi mới so cỡ",
		[(flt(x.conversion_factor), x.get(ten_hang_ncc.O_HANG) or "") for x in khong_hs.items], [(1000, ""), (500, Y)])
	po.items[1].qty = 8
	loi = ""
	try:
		po.save(ignore_permissions=True)
	except Exception as e:
		loi = str(e)
	frappe.clear_messages()
	po.reload()
	dung("sửa vượt tổng số duyệt thì không lưu được vượt (%s)" % loi[:80],
		sum(flt(x.qty) * flt(x.conversion_factor) for x in po.items) <= 5000)
