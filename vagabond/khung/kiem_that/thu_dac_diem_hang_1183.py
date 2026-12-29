# -*- coding: utf-8 -*-
"""v1183 chạy THẬT: Nhãn hiệu, Xuất xứ, Quy cách trên đơn mua, bản in, phiếu nhập (anh Việt 29/12/2026).

Đối chiếu: số lượng, giá, thuế, tổng, tên hàng để khớp hoá đơn không đổi khi ghi ba dòng; mốc sửa của ánh xạ giữ
nguyên. Mọi bản ghi dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu."""

import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import dac_diem_hang as dd
from vagabond import in_don_mua, sua_don_mua, ten_hang_ncc
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_sai_hang_1164 import F, _don, _the_gioi

MOC = "2026-01-05 08:00:00"
GUI = {dd.HIEU: "Hiệu Thử", dd.XU: "Nhật Bản", dd.CACH: "Túi 1 kg"}


def _ax(w, ten, chu=""):
	a = frappe.get_doc({"doctype": dd.LOAI, "supplier_mst": "0000001164", "ten_ncc": ten, "item_code": w.f})
	a.flags.ignore_mandatory = a.flags.ignore_permissions = True
	_luu(a)
	frappe.db.set_value(dd.LOAI, a.name, {"modified": MOC, dd.O: chu}, update_modified=False)
	return a.name


@ca("v1183 thật: sửa ba ô trên đơn đã xác nhận thì in ra, nhớ cho đơn sau, tiền không đổi, phiếu nhập mang theo, mốc ánh xạ giữ nguyên")
def _sua_va_nho():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi()
	ax = _ax(w, F)
	po = _don(w, 190000, F)
	r0 = po.items[0]
	truoc = [flt(po.get(o)) for o in ("net_total", "total_taxes_and_charges", "grand_total")]
	la("đơn mới: chưa khai hãng nên tên gốc còn, nếu tên gốc có chữ riêng", dict(dd.doc(r0.get(dd.O))).get(dd.HIEU), None)
	x = sua_don_mua.xem(po.name, r0.name)
	la("màn cho sửa ba ô", (x["dd_sua"], [h["ten"] for h in x["hang"]]), (1, [F]))
	mo = dict(dd.doc(x["dd"]))
	kq = sua_don_mua.sua(po.name, r0.name, 190000, F, gia_cu=190000, ten_cu=F, dac_diem=json.dumps({n: [mo.get(n, ""), v] for n, v in GUI.items()}))
	la("báo đã nhớ", kq["nho"], 1)
	po.reload()
	la("ba dòng trên đơn", po.items[0].get(dd.O), dd.viet(list(GUI.items())))
	la("tiền không đổi", [flt(po.get(o)) for o in ("net_total", "total_taxes_and_charges", "grand_total")], truoc)
	la("tên để khớp hoá đơn giữ nguyên", po.items[0].get(ten_hang_ncc.O_HANG), F)
	la("ánh xạ nhớ, giữ mốc sửa", [str(v) for v in frappe.db.get_value(dd.LOAI, ax, [dd.O, "modified"])], [dd.viet(list(GUI.items())), MOC])
	# Hộp thứ hai mở từ trước, chỉ sửa quy cách: xuất xứ người thứ nhất vừa ghi còn nguyên; sửa đúng ô đó thì bị báo.
	try:
		sua_don_mua.sua(po.name, r0.name, 190000, F, gia_cu=190000, ten_cu=F, dac_diem=json.dumps({dd.XU: ["", "Pháp"]}))
		dung("phải báo có người vừa sửa", False)
	except frappe.ValidationError as e:
		dung(str(e), "vừa có người sửa" in str(e))
	sua_don_mua.sua(po.name, r0.name, 190000, F, gia_cu=190000, ten_cu=F, dac_diem=json.dumps({dd.CACH: [GUI[dd.CACH], "Bao 1 kg"]}))
	moi = dict(GUI, **{dd.CACH: "Bao 1 kg"})
	la("ánh xạ giữ xuất xứ người trước", frappe.db.get_value(dd.LOAI, ax, dd.O), dd.viet(list(moi.items())))
	sau = _don(w, 190000, F)
	la("đơn sau tự điền", sau.items[0].get(dd.O), dd.viet(list(moi.items())))
	pn = make_purchase_receipt(sau.name)
	la("phiếu nhập mang theo", (pn.items[0].get(dd.O), pn.items[0].get(ten_hang_ncc.O_HANG)), (dd.viet(list(moi.items())), F))
	html = in_don_mua.sua_so(ten_hang_ncc.chen_vao_mau_in('{% for row in doc.items %}<td>{{ row.item_name }}</td><td>{{ "{:,.0f}".format(row.rate) }}</td>{% endfor %}'))
	in_ra = frappe.render_template(html, {"doc": sau})
	dung("bản in có ba dòng, giá dấu chấm, không có tên gốc: " + in_ra,
		"Xuất xứ:</span> Nhật Bản" in in_ra and "190.000" in in_ra and F not in in_ra)


@ca("v1183 thật: tên khác cùng món, cùng nhãn hiệu tự theo xuất xứ; khác nhãn hiệu thì không; đơn nháp đổi đơn vị thì quy cách đổi")
def _theo_hang():
	w = _the_gioi()
	frappe.db.set_value("Item", w.f, "custom_thuong_hieu", "Hiệu Thử; Hiệu Khác")
	_ax(w, F, dd.viet(list(GUI.items())))
	moi, khac = "Bột trà Hiệu Thử 500g F50", "Bột trà Hiệu Khác 500g F50"
	d = {"ma": w.f, "ten_mon": "Bột trà thử F50", "ncc": w.ncc, "dvt": w.kg, "he_so": 500, "dvt_kho": "Gram"}
	a, b = [dict(dd.doc(c)) for c in dd.tinh([dict(d, hang=moi), dict(d, hang=khac)])]
	la("cùng nhãn hiệu", (a.get(dd.HIEU), a.get(dd.XU), a.get(dd.CACH)), ("Hiệu Thử", "Nhật Bản", w.kg + " 500 g"))
	la("khác nhãn hiệu", (b.get(dd.HIEU), b.get(dd.XU)), ("Hiệu Khác", None))
	po = frappe.get_doc({"doctype": "Purchase Order", "company": w.ct, "supplier": w.ncc, "currency": "VND", "conversion_rate": 1, "transaction_date": today(),
		"schedule_date": add_days(today(), 1), "ignore_pricing_rule": 1, "items": [{"item_code": w.f, "qty": 1, "uom": w.kg, "conversion_factor": 1000,
			"rate": 100, "warehouse": w.kho, "schedule_date": add_days(today(), 1), ten_hang_ncc.O_HANG: F}]})
	po.flags.ignore_permissions = True
	_luu(po)
	la("đơn nháp theo ánh xạ", dict(dd.doc(po.items[0].get(dd.O))).get(dd.XU), "Nhật Bản")
	po.items[0].set(ten_hang_ncc.O_HANG, moi)
	po.save()
	la("đổi tên hàng thì tính lại", dict(dd.doc(po.items[0].get(dd.O))).get(dd.HIEU), "Hiệu Thử")
	dung("không còn quy cách của tên cũ", "Túi 1 kg" not in po.items[0].get(dd.O))
	po.items[0].set(dd.O, "Nhãn hiệu: Tay")
	po.save()
	la("người sửa trên Desk thì giữ", po.items[0].get(dd.O), "Nhãn hiệu: Tay")


@ca("v1183 thật: bao bì in theo ô Quy cách của Món, chưa có tên hàng nhà cung cấp cũng in")
def _bao_bi():
	from vagabond.khung.kiem_that import thu_bao_bi_1013 as t

	w = t._the_gioi()
	ma = t._mon(w, "Hộp thử 1183", custom_quy_cach="150x150 mm, Ivory 350gsm, in 2 màu")
	la("ba dòng", dd.tinh([{"ma": ma, "ten_mon": "Hộp thử 1183", "ncc": w.ncc, "hang": "", "dvt": w.dvt, "he_so": 1, "dvt_kho": w.dvt}]),
		["Quy cách: 150x150 mm\nChất liệu: Ivory 350gsm\nIn ấn: In 2 màu"])
	la("màn không cho ghi riêng", list(dd.bao_bi_cua([ma])), [ma])
