"""v1053 (anh Việt chọn trên thẻ 25/12/2026: "Trọn cụm, Thu mua duyệt phần dư") chạy THẬT
qua insert() và submit() của ERPNext.

1. Giao dư quá mức: phiếu nhập chỉ lấy phần đặt, kho và sổ cái chỉ tăng phần đặt; phần dư
   là đơn mua nháp. Thu mua bấm duyệt thì phần dư vào kho đúng một lần, bấm lại hay người
   thứ hai bấm cũng không nhập thêm. Bấm trả thì không có gì vào sổ.
2. Máy tự nối hoá đơn với hai đợt giao trong 30 ngày (v1356): đúng dòng phiếu, KHÔNG ghi sổ;
   Kế toán ghi sổ sau đó thì tài khoản hàng về chưa có hoá đơn tất toán đúng tiền.
3. Hai chuyến giống hệt, hoá đơn nháp khác đang giữ phiếu, lệch tiền: máy không nối.
4. Báo lệch đúng món, mỗi hoá đơn một lần. Bản vá tích tin chạy thật execute().

Nhà cung cấp, kho, mã hàng, hoá đơn đều do ca tự dựng (tên KT1053), không đọc hay sửa bản
ghi thật; hàm lịch nhận danh sách hoá đơn của ca. Khung nen.py lùi hết sau mỗi ca.
"""

import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import chon_phieu_nhap as cp, kho_cai_dat, lech_phieu_giao as lg, nhan_du, nhan_hang, tin_kho
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_kho_nhan_chuyen_838 import _goi, _pr_nhap
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _phieu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu, _ton


def _ncc():
	return _luu(frappe.get_doc(dict(doctype="Supplier", supplier_name="KT1053 NCC giả " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company"))).name


def _mon():
	return _mon_thu("KT1053-" + uuid.uuid4().hex[:8])


def _dung_sai(ty_le=10):
	goc = kho_cai_dat.doc()
	return patch.object(kho_cai_dat, "doc", lambda *a, **k: dict(goc, dung_sai_thua=ty_le))


def _nem(nhan, ham, chua):
	try:
		ham()
	except frappe.ValidationError as e:
		dung("%s, câu báo: %s" % (nhan, str(e)[:140]), chua in str(e))
	else:
		raise AssertionError(nhan + ": phải bị dừng mà lại qua")


def _gl(phieu, tk):
	return round(sum(flt(x.debit) - flt(x.credit) for x in frappe.get_all("GL Entry",
		filters={"voucher_type": "Purchase Receipt", "voucher_no": phieu, "is_cancelled": 0, "account": tk}, fields=["debit", "credit"])), 2)


def _so_sle(ma):
	return frappe.db.count("Stock Ledger Entry", {"item_code": ma, "is_cancelled": 0})


def _nhan_du_qua_phieu(so_dat=10, so_nhan=15):
	ct = cong_ty()
	kho, tk = _kho_rieng(ct, "1053")
	ncc, ma = _ncc(), _mon()
	pr = _pr_nhap(ct, ncc, ma, kho, so_dat)
	g = _goi(pr, so_nhan)
	g["dong"][0]["pg"] = so_nhan
	with _dung_sai():
		ra = nhan_hang.ghi_phieu_nhap(json.dumps(g["doc"]), json.dumps(g["dong"]))
	return ct, kho, tk, ma, pr, ra


@ca("v1053 thật: đặt 10 giao 15, kho và sổ cái chỉ tăng 10; Thu mua duyệt thì thêm đúng 5, bấm lại không nhập lần hai")
def _duyet():
	ct, kho, tk, ma, pr, ra = _nhan_du_qua_phieu()
	cho = frappe.db.get_value("Company", ct, "stock_received_but_not_billed")
	la("một đơn phần dư", (len(ra["don_du"]), [(x["sl"], x["dvt"]) for x in ra["mon_du"]]), (1, [(5.0, pr.items[0].uom)]))
	nen._DA_TAO.append(("Purchase Order", ra["don_du"][0]))
	la("kho mới có phần đặt", _ton(ma, kho), 10.0)
	la("sổ cái phiếu gốc: Nợ kho 10.000", _gl(pr.name, tk), 10000.0)
	la("giữ số trên phiếu giao", flt(frappe.db.get_value("Purchase Receipt Item", pr.items[0].name, lg.O_SL_GIAO)), 15.0)
	du = frappe.get_doc("Purchase Order", ra["don_du"][0])
	la("đơn phần dư: nháp, đúng món, số, giá, không mang phiếu xin mua",
		(du.docstatus, [(d.item_code, flt(d.qty), flt(d.rate), d.material_request or "") for d in du.items]), (0, [(ma, 5.0, 1000.0, "")]))
	goc = pr.items[0].purchase_order
	la("đơn gốc giữ số đặt, nhận đủ", frappe.db.get_value("Purchase Order Item", pr.items[0].purchase_order_item, ["qty", "received_qty"]), (10.0, 10.0))
	la("nối về đơn gốc và phiếu gốc", (du.get(nhan_du.O_TU_DON), du.get(nhan_du.O_TU_PHIEU)), (goc, pr.name))
	la("hiện ở danh sách chờ duyệt", [x["name"] for x in nhan_du.cho_duyet(du.supplier)], [du.name])
	# Gửi lại sau khi mất phản hồi: không soạn đơn thứ hai.
	g = _goi(pr, 15)
	lai = nhan_hang.ghi_phieu_nhap(json.dumps(g["doc"]), json.dumps(g["dong"]))
	la("gửi lại trả đúng đơn cũ", (lai["phieu"], lai.get("don_du"), len(nhan_du.don_du_cua_phieu(pr.name))), (pr.name, [du.name], 1))
	with patch("vagabond.quyen_phan_he.duoc_thu_mua", lambda *a: False):
		_nem("không phải Thu mua", lambda: nhan_du.duyet(du.name), "không có quyền")
	la("chưa ai duyệt thì kho không đổi", _ton(ma, kho), 10.0)
	r = khong_nem("Thu mua duyệt", lambda: nhan_du.duyet(du.name))
	if not r:
		return
	nen._DA_TAO.append(("Purchase Receipt", r["phieu"]))
	la("kho đủ 15", _ton(ma, kho), 15.0)
	la("sổ cái phiếu phần dư: Nợ kho 5.000, Có hàng về chưa có hoá đơn 5.000", (_gl(r["phieu"], tk), _gl(r["phieu"], cho)), (5000.0, -5000.0))
	n = _so_sle(ma)
	la("bấm lần hai trả đúng phiếu cũ", nhan_du.duyet(du.name)["phieu"], r["phieu"])
	la("không ghi sổ kho lần hai", (_so_sle(ma), _ton(ma, kho)), (n, 15.0))
	_nem("đã nhập kho thì không trả ở đây", lambda: nhan_du.tra_ncc(du.name, "Giao nhầm"), "đã nhập kho")
	_nem("đơn thường không duyệt được", lambda: nhan_du.duyet(goc), "đơn mua thường")


@ca("v1053 thật: nhận từ đơn mua, giao dư thì tách; trả nhà cung cấp thì không gì vào sổ, trả rồi không duyệt lại được")
def _tra():
	ct = cong_ty()
	kho, tk = _kho_rieng(ct, "1053T")
	ncc, ma = _ncc(), _mon()
	po = _luu(frappe.get_doc(dict(doctype="Purchase Order", company=ct, supplier=ncc, currency="VND", conversion_rate=1,
		transaction_date=today(), schedule_date=today(), items=[dict(item_code=ma, qty=10, rate=1000, warehouse=kho, schedule_date=today())])))
	po.submit()
	with _dung_sai():
		r = khong_nem("nhận 30 trên 10", lambda: nhan_hang.tao_phieu(po.name, json.dumps([{"dong": po.items[0].name, "sl": 30, "pg": 30}])))
	if not r:
		return
	nen._DA_TAO += [("Purchase Receipt", r["phieu"])] + [("Purchase Order", x) for x in r["don_du"]]
	la("kho 10, phần dư 20 chờ duyệt", (_ton(ma, kho), [x["sl"] for x in r["mon_du"]], len(r["don_du"])), (10.0, [20.0], 1))
	du, n = r["don_du"][0], _so_sle(ma)
	_nem("trả phải có lý do", lambda: nhan_du.tra_ncc(du, "  "), "lý do")
	nhan_du.tra_ncc(du, "Nhà cung cấp giao nhầm")
	la("đơn bị đánh dấu huỷ, vẫn nháp", frappe.db.get_value("Purchase Order", du, ["vgb_huy", "docstatus"]), (1, 0))
	la("bấm trả lần hai", nhan_du.tra_ncc(du, "Nhà cung cấp giao nhầm").get("da_tra"), 1)
	_nem("trả rồi thì không duyệt", lambda: nhan_du.duyet(du), "Trả nhà cung cấp")
	la("không gì vào sổ", (_so_sle(ma), _ton(ma, kho), _gl(r["phieu"], tk)), (n, 10.0, 10000.0))
	la("hết chờ duyệt", nhan_du.cho_duyet(ncc), [])


@ca("v1053 thật: phiếu nhập gốc đã huỷ thì không duyệt được phần dư")
def _goc_huy():
	_ct, kho, _tk, ma, pr, ra = _nhan_du_qua_phieu()
	nen._DA_TAO.append(("Purchase Order", ra["don_du"][0]))
	khong_nem("huỷ phiếu gốc không bị đơn phần dư cản", lambda: frappe.get_doc("Purchase Receipt", pr.name).cancel())
	_nem("duyệt phần dư của phiếu đã huỷ", lambda: nhan_du.duyet(ra["don_du"][0]), "đã huỷ")
	la("kho về 0", _ton(ma, kho), 0.0)


def _pn(ct, ncc, kho, dong, ngay):
	p = frappe.new_doc("Purchase Receipt")
	p.update(dict(company=ct, supplier=ncc, set_posting_time=1, posting_date=ngay, posting_time="09:00:00"))
	for ma, so, gia in dong:
		p.append("items", {"item_code": ma, "qty": so, "rate": gia, "warehouse": kho})
	_luu(p)
	p.submit()
	return p


def _hd(ncc, dong, ngay=None):
	"""Hoá đơn mua nháp; dong: [(mã, số lượng, giá)]."""
	hd = _phieu([("Món giả", so, gia) for _m, so, gia in dong], dong[0][0], ncc)
	hd.set("taxes", [])
	for d, (ma, _s, _g) in zip(hd.items, dong):
		it = frappe.db.get_value("Item", ma, ["item_name", "stock_uom"], as_dict=True)
		d.update({"item_code": ma, "item_name": it.item_name, "uom": it.stock_uom, "conversion_factor": 1})
	if ngay:
		hd.set_posting_time = 1
		hd.posting_date = hd.bill_date = ngay
	_luu(hd)
	hd.reload()
	return hd


def _noi_vao(hd):
	return sorted({d.purchase_receipt or "" for d in frappe.get_doc("Purchase Invoice", hd.name).items})


@ca("v1053 thật: hoá đơn gộp hai đợt giao cách 28 và 15 ngày được máy nối đúng dòng, không ghi sổ; Kế toán ghi sổ thì sổ cái tất toán đúng")
def _tu_noi():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1053N")
	ncc, a, b = _ncc(), _mon(), _mon()
	ngay = add_days(today(), -5)
	p1 = _pn(ct, ncc, kho, [(a, 300, 1000)], add_days(ngay, -28))
	p2 = _pn(ct, ncc, kho, [(a, 200, 1000), (b, 50, 2000)], add_days(ngay, -15))
	hd = _hd(ncc, [(a, 500, 1000), (b, 50, 2000)], ngay)
	kq = cp.tu_noi([hd.name])
	la("nối cả hai phiếu", [(x["hd"], sorted(x["phieu"])) for x in kq], [(hd.name, sorted([p1.name, p2.name]))])
	hd.reload()
	la("vẫn là nháp, không có dòng sổ cái", (hd.docstatus, len(nen.so_cai_cua(hd)), hd.get(cp.O_MAY_NOI)), (0, 0, 1))
	la("từng dòng đúng phiếu, đúng dòng phiếu", sorted((d.item_code, flt(d.qty), d.pr_detail) for d in hd.items),
		sorted([(a, 300.0, p1.items[0].name), (a, 200.0, p2.items[0].name), (b, 50.0, p2.items[1].name)]))
	la("tiền hoá đơn không đổi", flt(hd.total), 600000.0)
	la("chạy lại không làm gì", cp.tu_noi([hd.name]), [])
	hd.flags.ignore_permissions = True
	khong_nem("Kế toán ghi sổ", hd.submit)
	cho = frappe.db.get_value("Company", ct, "stock_received_but_not_billed")
	gl = nen.so_cai_cua(hd)
	la("Nợ hàng về chưa có hoá đơn, Có phải trả người bán", (
		round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account == cho), 2),
		round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == hd.credit_to), 2)), (600000.0, 600000.0))


@ca("v1053 thật: hai chuyến giống hệt, hoá đơn nháp khác đang giữ phiếu, lệch tiền, đã gỡ dấu nối: máy để người xem")
def _khong_noi():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1053K")
	ngay = add_days(today(), -4)
	ncc, a = _ncc(), _mon()
	_pn(ct, ncc, kho, [(a, 10, 1000)], ngay)
	_pn(ct, ncc, kho, [(a, 10, 1000)], ngay)
	h1 = _hd(ncc, [(a, 10, 1000)], ngay)
	la("hai chuyến giống hệt cùng ngày", (cp.tu_noi([h1.name]), _noi_vao(h1)), ([], [""]))
	ncc, a = _ncc(), _mon()
	p = _pn(ct, ncc, kho, [(a, 10, 100000)], ngay)
	h2 = _hd(ncc, [(a, 10, 90000)], ngay)
	la("lệch tiền", (cp.tu_noi([h2.name]), _noi_vao(h2)), ([], [""]))
	h3 = _hd(ncc, [(a, 10, 100000)], ngay)
	la("khớp thì nối", [x["phieu"] for x in cp.tu_noi([h3.name])], [[p.name]])
	h4 = _hd(ncc, [(a, 10, 100000)], ngay)
	la("tờ trùng: phiếu đang được hoá đơn nháp kia giữ", (cp.tu_noi([h4.name]), _noi_vao(h4)), ([], [""]))
	h3.reload()
	for d in h3.items:
		d.purchase_receipt = d.pr_detail = None
	h3.save(ignore_permissions=True)
	la("người đã gỡ thì máy không nối lại", (cp.tu_noi([h3.name]), _noi_vao(h3)), ([], [""]))


@ca("v1053 thật: hoá đơn lệch chỉ kể món lệch kèm số phiếu giao, mỗi hoá đơn báo một lần; gửi hỏng thì mai báo lại")
def _bao_lech():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1053L")
	ncc, a, b = _ncc(), _mon(), _mon()
	p = _pn(ct, ncc, kho, [(a, 100, 1000), (b, 5, 1000)], add_days(today(), -1))
	for d, so in zip(p.items, (120, 5)):
		frappe.db.set_value("Purchase Receipt Item", d.name, lg.O_SL_GIAO, so, update_modified=False)
	hd = _hd(ncc, [(a, 120, 1000), (b, 5, 1000)])
	la("đúng một món, ba số", [(x["ma"], x["hd"], x["nhan"], x["giao"]) for o in lg.tim([hd.name]) for x in o["mon"]], [(a, 120.0, 100.0, 120.0)])
	gui = []
	with patch.object(tin_kho, "bao_lech_phieu_giao", lambda ds: gui.append(ds) and False):
		lg.bao([hd.name])
	la("gửi hỏng thì chưa đánh dấu", len(lg.tim([hd.name])), 1)
	with patch.object(tin_kho, "bao_lech_phieu_giao", lambda ds: gui.append(ds) or True):
		lg.bao([hd.name])
		lg.bao([hd.name])
	la("đã báo thì thôi", (lg.tim([hd.name]), len(gui)), ([], 2))


@ca("v1053 thật: bản vá execute() tích ba tin mới cho nhóm đang nhận tin cùng bộ phận, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va():
	from vagabond.patches import v1053_tin_giao_du as vt

	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("tm_yeu_cau_mua, tm_don_mua_moi", "kho_nhap_cho_kiem", "bh_dat_ban")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 1053 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM1053-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		vt.execute()
		la("chạy lại không đổi", vt.execute(), 0)
	co = [{x.strip() for x in (frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") or "").split(",")} & set(vt.TIN_MOI) for n in ten]
	la("đúng nhóm, đúng tin", co, [{"tm_hang_giao_du", "tm_lech_phieu_giao"}, {"kho_tra_hang_du"}, set()])
	la("nhóm thật giữ nguyên", {r.name: r.tin_nhan for r in goc("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]),
		fields=["name", "tin_nhan"], limit_page_length=0)}, that)


@ca("v1056 thật: đơn cần hàng sau hạn 8% tính 10%, hàng tới sớm trong hạn mà giao dư thì đơn phần dư trở lại 8%; qua hạn mới duyệt thì 10%")
def _thue_phan_du():
	from frappe.utils import getdate

	from vagabond.khung.kiem_that.thu_bao_bi_1013 import _the_gioi
	from vagabond.khung.kiem_that.thu_thue_ky_hieu_1020 import _han
	from vagabond.khung.kiem_that.thu_thue_mua_1054 import _dung as _mon_thue, _po, _so

	w = _the_gioi()
	mon = _mon_thue(w, None)
	with _han(getdate(add_days(today(), 1))), _dung_sai():
		po = _po(w, mon, add_days(today(), 5), dat=today())
		po.submit()
		la("đơn gốc 10%", _so(po), (100000, 10000, 110000, 1))
		r = khong_nem("nhận 3 trên 1", lambda: nhan_hang.tao_phieu(po.name, json.dumps([{"dong": po.items[0].name, "sl": 3, "pg": 3}])))
		if not r:
			return
		nen._DA_TAO += [("Purchase Receipt", r["phieu"])] + [("Purchase Order", x) for x in r["don_du"]]
		la("phiếu nhập trong hạn 8%", _so(frappe.get_doc("Purchase Receipt", r["phieu"])), (100000, 8000, 108000, 0))
		du = frappe.get_doc("Purchase Order", r["don_du"][0])
		la("đơn phần dư trong hạn 8%", _so(du), (200000, 16000, 216000, 0))
		la("chữ dòng thuế", [(t.description, flt(t.rate)) for t in du.taxes], [("VAT 8%", 8.0)])
	with _han(getdate(add_days(today(), -1))), _dung_sai():
		k = khong_nem("Thu mua duyệt sau hạn", lambda: nhan_du.duyet(du.name))
		if not k:
			return
		nen._DA_TAO.append(("Purchase Receipt", k["phieu"]))
		la("phiếu nhập phần dư 10%", _so(frappe.get_doc("Purchase Receipt", k["phieu"])), (200000, 20000, 220000, 1))
