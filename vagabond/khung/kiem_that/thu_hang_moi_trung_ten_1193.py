# -*- coding: utf-8 -*-
"""v1193 chạy THẬT: hàng mới chưa có hoá đơn, hai nhãn hiệu trùng một tên, quy cách bao bì (anh Việt 29/12/2026).

Đối chiếu: số lượng, giá, tổng đơn, phần từng phiếu xin, sổ cái hoá đơn không đổi vì ba ô; ghi sổ hoá đơn thì nhãn hiệu
sang tên thật, huỷ lập lại không sinh thêm. Mọi bản ghi dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu."""

import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import dac_diem_hang as dd
from vagabond import gom_mua, sua_don_mua
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_dac_diem_hang_1183 import MOC, _ax
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _phieu
from vagabond.khung.kiem_that.thu_sai_hang_1164 import F, _don, _the_gioi

A = {dd.HIEU: "Hiệu Một", dd.XU: "Ý", dd.CACH: "Túi 1 kg"}
B = {dd.HIEU: "Hiệu Hai", dd.XU: "Mỹ", dd.CACH: "Bao thử 1 kg"}


def _chu(bo):
	return dd.viet(list(bo.items()))


def _xin(w, sl):
	yc = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct, "transaction_date": today(),
		"schedule_date": add_days(today(), 2), "items": [{"item_code": w.f, "qty": sl, "uom": w.nho, "conversion_factor": 1,
			"warehouse": w.kho, "schedule_date": add_days(today(), 2)}]})
	yc.flags.ignore_permissions = True
	_luu(yc)
	yc.submit()
	return yc


def _chot(w, dong):
	cho = {d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([w.f])}
	r = gom_mua.chot("", json.dumps([dict({"ma": w.f, "ncc": w.ncc}, **d) for d in dong]), w.ncc, cho=cho)
	nen._DA_TAO.append(("Purchase Order", r["don"]))
	return frappe.get_doc("Purchase Order", r["don"])


@ca("v1193 thật: đặt hàng mới, đổi đơn vị, mở lại thì ba ô còn nguyên; đơn sau chọn lại được; hoá đơn ghi sổ thì nhớ theo tên thật, sổ cái không đổi")
def _hang_moi():
	w = _the_gioi()
	_xin(w, 2000)
	don = _chot(w, [{"sl": 2000, "moi": A, "gia": 180}])
	d = don.items[0]
	la("dòng đơn", (len(don.items), d.get(dd.O), d.get(th.O_HANG) or "", flt(d.stock_qty), flt(don.net_total)), (1, _chu(A), "", 2000, 360000))
	if don.docstatus == 0:
		d.uom, d.conversion_factor = w.nho, 1
		d.qty, d.rate = 2000, 180
		don.flags.ignore_permissions = True
		don.save()
		don.reload()
		la("nháp đổi đơn vị, mở lại", (don.items[0].uom, don.items[0].get(dd.O), don.items[0].get(th.O_HANG) or "", flt(don.net_total)), (w.nho, _chu(A), "", 360000))
	po = _don(w, 180000, "")
	po2 = frappe.copy_doc(po)
	po2.items[0].update({th.O_HANG: "", dd.O: _chu(A)})
	po2.flags.ignore_permissions = True
	_luu(po2)
	po2.items[0].update({"uom": w.nho, "conversion_factor": 1, "qty": 2000, "rate": 180})
	po2.save()
	po2.reload()
	la("đơn nháp trên Desk đổi đơn vị", (po2.items[0].uom, po2.items[0].get(dd.O), po2.items[0].get(th.O_HANG) or ""), (w.nho, _chu(A), ""))
	po2.submit()
	moi = [x for x in th.lua_chon([w.f])[w.f] if x.get("moi")]
	la("đơn sau chọn lại được", [(x["ten"], x["hieu"], x["dd"], round(x["gia"], 2)) for x in moi], [("", A[dd.HIEU], _chu(A), 180.0)])
	x = sua_don_mua.xem(po2.name, po2.items[0].name)
	la("màn sửa đơn thấy đủ ba ô", (x["dd"], [h["hieu"] for h in x["hang"] if h.get("moi")]), (_chu(A), [A[dd.HIEU]]))

	# Phiếu nhập, hoá đơn mang tên thật: ghi sổ thì nhớ.
	ten = "Bột trà thử 1193 F50 nhà giả"
	ax = _ax(w, ten)
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	pn = make_purchase_receipt(po2.name)
	pn.flags.ignore_permissions = True
	_luu(pn)
	pn.submit()
	la("phiếu nhập mang ba ô", pn.items[0].get(dd.O), _chu(A))

	def hoa_don():
		hd = _phieu([(ten, 2000, 180)], w.f, w.ncc)
		hd.items[0].update({"uom": w.nho, "conversion_factor": 1, "warehouse": w.kho, "purchase_receipt": pn.name, "pr_detail": pn.items[0].name})
		_luu(hd)
		hd.submit()
		return hd

	hd = hoa_don()
	la("nhớ theo tên thật, giữ mốc ánh xạ", [str(v) for v in frappe.db.get_value(dd.LOAI, ax, [dd.O, "modified"])], [_chu(A), MOC])
	gl = nen.so_cai_cua(hd)
	la("sổ cái: Nợ bằng Có bằng tiền hàng", [round(sum(flt(x.get(o)) for x in gl)) for o in ("debit", "credit")], [360000, 360000])
	la("Có phải trả nhà cung cấp", round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == hd.credit_to)), 360000)
	hd.cancel()
	hoa_don()
	la("huỷ, lập lại không sinh thêm", frappe.db.get_value(dd.LOAI, ax, dd.O), _chu(A))
	lc = th.lua_chon([w.f])[w.f]
	la("có tên thật rồi thì thôi hiện hàng chưa có hoá đơn", ([x for x in lc if x.get("moi")], [x["ten"] for x in lc if x["ten"] == ten]), ([], [ten]))
	la("đơn sau chọn tên thật thì tự có ba ô", dd.luu(w.f, w.ncc, ten, "")["dd"], _chu(A))


@ca("v1193 thật CỔNG CHẶN: hai nhãn hiệu cùng tên, cùng giá từ hai phiếu xin ra đúng hai dòng, phần từng phiếu không đổi")
def _hai_nhan_hieu():
	w = _the_gioi()
	ax = _ax(w, F, _chu(A))
	kq = dd.luu(w.f, w.ncc, F, json.dumps({n: ["", v] for n, v in B.items()}), them=1)
	la("máy chủ trả nhãn hiệu mới", (kq.get("hieu"), kq.get("hieu_cu")), (B[dd.HIEU], A[dd.HIEU]))
	cac = dd.cac_bo(frappe.db.get_value(dd.LOAI, ax, dd.O))
	la("nhớ hai bộ, giữ mốc", ([_chu(o) for o in cac], str(frappe.db.get_value(dd.LOAI, ax, "modified"))), ([_chu(A), _chu(B)], MOC))
	la("danh sách tách hai dòng", sorted(o["hieu"] for o in th.lua_chon([w.f])[w.f] if o["ten"] == F), sorted([A[dd.HIEU], B[dd.HIEU]]))
	y1, y2 = _xin(w, 3000), _xin(w, 2000)
	don = _chot(w, [{"sl": 4000, "ten": F, "hieu": A[dd.HIEU], "gia": 190}, {"sl": 1000, "ten": F, "hieu": B[dd.HIEU], "gia": 190}])
	la("đúng hai dòng, cùng tên để khớp hoá đơn", sorted((dict(dd.doc(d.get(dd.O)))[dd.HIEU], flt(d.stock_qty), d.get(th.O_HANG)) for d in don.items),
		[(B[dd.HIEU], 1000, F), (A[dd.HIEU], 4000, F)])
	la("tổng tiền", flt(don.net_total), 950000)
	don.reload()
	if don.docstatus == 0:
		don.flags.ignore_permissions = True
		don.submit()
	for y, sl in ((y1, 3000), (y2, 2000)):
		la("đã đặt cho phiếu " + str(sl), flt(frappe.db.get_value("Material Request Item", {"parent": y.name}, "ordered_qty")), sl)


@ca("v1193 thật: sửa trên đơn đã xác nhận sang hàng mới; quy cách bao bì lưu vào mã hàng; tiền không đổi")
def _sua():
	from vagabond.khung.kiem_that import thu_bao_bi_1013 as t

	w = _the_gioi()
	ax = _ax(w, F)
	po = _don(w, 190000, F)
	truoc, cu = flt(po.grand_total), frappe.db.get_value(dd.LOAI, ax, dd.O)
	sua_don_mua.sua(po.name, po.items[0].name, 190000, "", gia_cu=190000, ten_cu=F, dac_diem=json.dumps({n: ["", v] for n, v in B.items()}), hieu="", moi=1)
	po.reload()
	la("dòng thành hàng mới", (po.items[0].get(th.O_HANG) or "", po.items[0].get(dd.O), flt(po.grand_total)), ("", _chu(B), truoc))
	b2 = dict(B, **{dd.CACH: "Bao thử 2 kg"})
	sua_don_mua.sua(po.name, po.items[0].name, 190000, "", gia_cu=190000, ten_cu="", dac_diem=json.dumps({n: ["", v] for n, v in b2.items()}), hieu=B[dd.HIEU], moi=1)
	po.reload()
	la("đổi sang hàng mới cùng nhãn hiệu, khác quy cách", po.items[0].get(dd.O), _chu(b2))
	la("ánh xạ của tên cũ không bị đụng", frappe.db.get_value(dd.LOAI, ax, dd.O), cu)

	b = t._the_gioi()
	ma = t._mon(b, "Hộp thử 1193", custom_quy_cach="150x150 mm")
	don = t._dat_tay(b, [(ma, 5)])
	x = sua_don_mua.xem(don.name, don.items[0].name)
	la("màn đưa quy cách, không cho ghi nhãn hiệu", (x["qc"], x["dd_sua"]), ("150x150 mm", 0))
	sua_don_mua.sua(don.name, don.items[0].name, 1000, "", gia_cu=1000, ten_cu="", quy_cach=json.dumps(["150x150 mm", "160x160 mm, Ivory 350gsm"]))
	don.reload()
	la("mã hàng và đơn đổi theo", (frappe.db.get_value("Item", ma, "custom_quy_cach"), don.items[0].get(dd.O), flt(don.net_total)),
		("160x160 mm, Ivory 350gsm", "Quy cách: 160x160 mm\nChất liệu: Ivory 350gsm", 5000))
	la("đường của màn Gom", dd.luu_quy_cach(ma, "160x160 mm, Ivory 350gsm", "170x170 mm")["qc"], "170x170 mm")
	loi = ""
	try:
		dd.luu_quy_cach(ma, "150x150 mm", "180x180 mm")
	except frappe.ValidationError as e:
		loi = str(e)
	frappe.clear_messages()
	dung("người khác vừa sửa thì báo: " + loi, loi and frappe.db.get_value("Item", ma, "custom_quy_cach") == "170x170 mm")
