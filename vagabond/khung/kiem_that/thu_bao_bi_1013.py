# -*- coding: utf-8 -*-
"""v1013 chạy THẬT: bao bì hai mùa, từ mã hàng, đơn mua, bản in, phiếu nhập tới lần đặt sau.

Bản giả không trả lời được: ô mới có thật trên doctype không, ERPNext có chép lời dặn từ đơn
mua sang phiếu nhập không, "Đặt ít nhất" có chặn đơn không, báo vướng có làm lệch sổ không.
Món, kho, nhà cung cấp, bộ phận dựng riêng cho ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import bao_bi as bb
from vagabond import danh_muc, gom_mua, nhan_hang
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi, _nhom
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu

RIENG, LONG = bb.CAU_DONG[bb.THUNG_RIENG], bb.CAU_DONG[bb.LONG_BO]


def _the_gioi():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	w = frappe._dict(ct=cong_ty(), chu=chu_thu(), nhom=_nhom(bb.NHOM))
	w.kho = _kho_rieng(w.ct, "1013-KHO")[0]
	w.dvt = _luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1013 " + w.chu, "must_be_whole_number": 0})).name
	w.bp = [_luu(frappe.get_doc({"doctype": "Department", "department_name": "KT1013 %s %s" % (t, w.chu), "company": w.ct})).name for t in ("Bep", "Sales")]
	w.ncc = _luu(frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT1013 nhà giả " + w.chu, "supplier_type": "Company",
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")})).name
	return w


def _mon(w, ten, **o):
	d = frappe.get_doc(dict({"doctype": "Item", "item_code": "KT1013-" + chu_thu(), "item_name": ten, "item_group": w.nhom,
		"stock_uom": w.dvt, "is_stock_item": 1, "is_purchase_item": 1, "has_batch_no": 0, "valuation_method": "Moving Average"}, **o))
	d.append("item_defaults", {"company": w.ct, "default_supplier": w.ncc, "default_warehouse": w.kho})
	return _luu(d).name


def _xin(w, dong):
	yc = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct,
		"transaction_date": today(), "schedule_date": add_days(today(), 2),
		"items": [{"item_code": m, "qty": sl, "uom": w.dvt, "conversion_factor": 1, "warehouse": w.kho, "schedule_date": add_days(today(), 2)} for m, sl in dong]})
	yc.flags.ignore_permissions = True
	_luu(yc)
	yc.submit()


def _don(w, ten_don=None):
	ra = [frappe.get_doc("Purchase Order", t) for t in ten_don]
	nen._DA_TAO.extend(("Purchase Order", d.name) for d in ra)
	return ra


def _dat_tay(w, dong):
	"""Đơn mua lập thẳng trên Desk, không qua Gom yêu cầu mua."""
	po = frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(), "schedule_date": today(),
		"items": [{"item_code": m, "qty": sl, "uom": w.dvt, "conversion_factor": 1, "rate": 1000, "warehouse": w.kho, "schedule_date": today()} for m, sl in dong]})
	po.flags.ignore_permissions = True
	_luu(po)
	po.submit()
	return po


def _dan(doc):
	return {d.item_code: (d.get(bb.O_DAN) or "", d.get(bb.O_GIAO) or "") for d in doc.items}


@ca("v1013 thật: mở mã mùa mới chép thông tin mua của mùa trước, sửa mã cũ chỉ đụng ô thông tin mua, người không có quyền bị chặn")
def _ma():
	w = _the_gioi()
	cu = _mon(w, "Hộp con %s Tết 2090" % w.chu, **{bb.O_PHAN: "Hộp con", bb.O_BO: "Bộ %s 2090" % w.chu, bb.O_SO: 4, bb.O_GIU: w.bp[0],
		bb.O_DONG: bb.THUNG_RIENG, "lead_time_days": 25, bb.O_IT: 500})
	ten = "Hộp con %s Tết 2091" % w.chu
	g = danh_muc.xem_truoc(nhom=w.nhom, loai="nvl", ten=ten)["bao_bi"]
	la("chép", g, {"phan": "Hộp con", "bo": "Bộ %s 2091" % w.chu, "so": 4.0, "giu": w.bp[0], "dong": bb.THUNG_RIENG, "ngay": 25, "it_nhat": 500.0, "banh": "",
		"tu": "Hộp con %s Tết 2090" % w.chu})
	la("nhóm khác không hỏi", danh_muc.xem_truoc(nhom=_nhom("Văn phòng phẩm"), loai="nvl", ten=ten)["bao_bi"], None)
	r = danh_muc.mo_ma(nhom=w.nhom, loai="nvl", ten=ten, dvt=w.dvt, tien_to="KQB" if not danh_muc.tien_to_nhom(w.nhom) else None, ly_do="Loại hàng khác hẳn",
		bao_bi=json.dumps(dict(g, ngay=30, tu="")))
	nen._DA_TAO.append(("Item", r["ma"]))
	la("lưu lên mã", bb._ra_man(bb._doc_ma([r["ma"]])[r["ma"]]), {"phan": "Hộp con", "bo": "Bộ %s 2091" % w.chu, "so": 4.0, "giu": w.bp[0],
		"dong": bb.THUNG_RIENG, "ngay": 30, "it_nhat": 500.0, "banh": ""})
	dung("bộ phận lạ bị chặn, không mở mã", "Bộ phận" in _loi(lambda: danh_muc.mo_ma(nhom=w.nhom, loai="nvl", ten="Túi %s Tết 2091" % w.chu, dvt=w.dvt, bao_bi='{"giu": "KT1013 không có"}')))

	truoc = frappe.db.get_value("Item", cu, ["item_name", "stock_uom", bb.O_BO], as_dict=True)
	bb.luu(cu, json.dumps({"giu": w.bp[1], "it_nhat": 0}))
	sau = frappe.db.get_value("Item", cu, ["item_name", "stock_uom", bb.O_BO, bb.O_GIU, bb.O_IT], as_dict=True)
	la("đúng hai ô", (sau[bb.O_GIU], flt(sau[bb.O_IT])), (w.bp[1], 0))
	la("ô khác giữ nguyên", {k: sau[k] for k in truoc}, dict(truoc))
	dung("có vết", frappe.db.exists("Comment", {"reference_doctype": "Item", "reference_name": cu, "content": ["like", "%thông tin mua%"]}))
	# Xoá hết rồi lưu là ý của người khai: mở lại không được chép mùa trước đè lên.
	trong = {"phan": "", "bo": "", "so": 0, "giu": "", "dong": "", "ngay": 0, "it_nhat": 0, "banh": ""}
	chua = _mon(w, "Hộp con %s Tết 2092" % w.chu)
	la("mã chưa khai thì gợi ý, chưa lưu gì", (bb.xem(chua)["tu"], bb.xem(chua)["v"]["ngay"], frappe.db.get_value("Item", chua, bb.O_DA_KHAI)), (ten, 30, 0))
	bb.luu(chua, json.dumps(trong))
	la("chưa khai, lưu trống", (bb.xem(chua)["v"], bb.xem(chua)["tu"]), (trong, ""))
	bb.luu(r["ma"], json.dumps(trong))
	la("đã khai, xoá hết", (bb.xem(r["ma"])["v"], bb.xem(r["ma"])["tu"]), (trong, ""))
	m3 = danh_muc.mo_ma(nhom=w.nhom, loai="nvl", ten="Hộp con %s Tết 2093" % w.chu, dvt=w.dvt, tien_to="KQB" if not danh_muc.tien_to_nhom(w.nhom) else None,
		ly_do="Loại hàng khác hẳn", bao_bi=json.dumps(trong))["ma"]
	nen._DA_TAO.append(("Item", m3))
	la("mở mã mà bỏ hết gợi ý", (bb.xem(m3)["v"], bb.xem(m3)["tu"]), (trong, ""))
	thuong = _luu(frappe.get_doc({"doctype": "Item", "item_code": "KT1013-" + chu_thu(), "item_name": "Bút " + chu_thu(), "item_group": _nhom("Văn phòng phẩm"), "stock_uom": w.dvt})).name
	dung("nhóm khác không sửa được", "Bao bì" in _loi(lambda: bb.luu(thuong, "{}")))
	frappe.set_user("Guest")
	try:
		for ham in (lambda: bb.xem(cu), lambda: bb.luu(cu, "{}"), lambda: bb.tong_ket("x")):
			dung("khách lạ bị chặn", _loi(ham))
	finally:
		frappe.set_user("Administrator")


@ca("v1013 thật: gom, dặn, in, nhập kho báo vướng; mùa sau mã khác vẫn nhớ câu dặn; đặt dưới mức chỉ nhắc; sổ kho và sổ cái không đổi")
def _mot_vong():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi()
	lon = _mon(w, "Hộp lớn %s Tết 2090" % w.chu, **{bb.O_PHAN: "Hộp lớn", bb.O_BO: "Bộ " + w.chu, bb.O_SO: 1, bb.O_GIU: w.bp[1], bb.O_DONG: bb.THUNG_RIENG, bb.O_IT: 5000, "lead_time_days": 25})
	de = _mon(w, "Đế hộp %s Tết 2090" % w.chu, **{bb.O_PHAN: "Đế, khay", bb.O_BO: "Bộ " + w.chu, bb.O_SO: 4, bb.O_GIU: w.bp[0]})
	tui = _mon(w, "Túi %s Tết 2090" % w.chu, **{bb.O_PHAN: "Túi", bb.O_BO: "Bộ " + w.chu, bb.O_DONG: bb.LONG_BO})
	_xin(w, [(lon, 10), (de, 40)])
	d = gom_mua.ds()
	mon = {m["ma"]: m for g in d["nhom"] for m in g["mon"] if g["ncc"] == w.ncc}
	la("màn điền sẵn", [(mon[m]["dan"], mon[m]["giao"], mon[m]["lam_ngay"], mon[m]["it_nhat"]) for m in (lon, de)], [(RIENG, w.bp[1], 25, 5000.0), ("", w.bp[0], 0, 0.0)])
	la("phần của bộ chưa ai xin cũng có trong bộ", {x["ma"] for x in d["bao_bi"]["bo"]["Bộ " + w.chu]}, {lon, de, tui})
	cho = {p["dong"]: p["xin"] for m in (lon, de) for p in mon[m]["phieu"]}
	dung("bộ phận lạ bị chặn", "Bộ phận" in _loi(lambda: gom_mua.chot(w.ncc, json.dumps([{"ma": de, "sl": 40, "dan": "", "giao": "KT1013 không có"}]), cho=cho)))
	r = gom_mua.chot(w.ncc, json.dumps([{"ma": lon, "sl": 10, "dan": "", "giao": ""}, {"ma": de, "sl": 40, "dan": "Để đế thùng khác", "giao": w.bp[0]}]), cho=cho)
	po = _don(w, r["cac_don"])[0]
	la("đúng ý Thu mua, cả câu đã xoá", _dan(po), {lon: ("", ""), de: ("Để đế thùng khác", w.bp[0])})
	mau = _luu(frappe.get_doc({"doctype": "Print Format", "name": "KT1013 " + w.chu, "doc_type": "Purchase Order", "standard": "No", "custom_format": 1,
		"print_format_type": "Jinja", "html": "{% for row in doc.items %}<table><tr><td>{{ row.item_name }}</td></tr></table>{% endfor %}"}))
	la("chèn mẫu in, lần hai không đổi", (bb.them_vao_mau_in(mau.name), bb.them_vao_mau_in(mau.name)), (1, 0))
	html = frappe.render_template(frappe.db.get_value("Print Format", mau.name, "html"), {"doc": po})
	dung("bản in: " + html, "Để đế thùng khác" in html and "Ghi ngoài thùng: giao KT1013 Bep %s</i>" % w.chu in html)

	# Đơn có thể còn nháp nếu thiếu giá: đơn lập tay có giá để đi tiếp tới kho.
	p2 = _dat_tay(w, [(lon, 10), (de, 40), (tui, 5)])
	la("đơn lập tay cũng điền, câu tự viết được nhớ, dưới mức 5.000 vẫn ghi sổ", (p2.docstatus, _dan(p2)),
		(1, {lon: (RIENG, w.bp[1]), de: ("Để đế thùng khác" if po.docstatus == 1 else "", w.bp[0]), tui: (LONG, "")}))
	mon2 = {m["ma"]: (m["dan"], m["giao"]) for m in nhan_hang.chi_tiet(p2.name)["mon"]}
	la("Kho thấy tên ngắn của bộ phận", mon2[lon], (RIENG, "KT1013 Sales " + w.chu))
	pn = make_purchase_receipt(p2.name)
	pn.flags.ignore_permissions = True
	_luu(pn)
	la("phiếu nhập mang theo lời dặn", _dan(pn), _dan(p2))
	goi = {"doctype": "Purchase Receipt", "name": pn.name, "modified": str(pn.modified)}
	dong = [{"dong": x.name, "sl": x.qty, "hsd": ""} for x in pn.items]
	dung("loại vướng lạ bị chặn", "Loại vấn đề" in _loi(lambda: nhan_hang.ghi_nhieu_phieu([{"doc": dict(goi), "dong": dong}], vuong="Lạ")))
	nhan_hang.ghi_nhieu_phieu([{"doc": dict(goi), "dong": dong}], vuong=bb.PHAI_TACH + ";Thiếu", vuong_ghi="hộp và đế")
	pn.reload()
	la("vướng trên phiếu đã ghi sổ", (pn.docstatus, pn.get(bb.O_VUONG), pn.get(bb.O_VUONG_GHI)), (1, "Thiếu; " + bb.PHAI_TACH, "hộp và đế"))
	kho = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": pn.name, "is_cancelled": 0}, fields=["actual_qty", "stock_value_difference"])
	la("sổ kho", (sum(flt(k.actual_qty) for k in kho), sum(flt(k.stock_value_difference) for k in kho)), (55, 55000))
	gl = frappe.get_all("GL Entry", filters={"voucher_no": pn.name, "is_cancelled": 0}, fields=["account", "debit", "credit"])
	no, co = [x for x in gl if flt(x.debit)], [x for x in gl if flt(x.credit)]
	la("sổ cái Nợ kho, Có hàng về chưa hoá đơn", (sum(flt(x.debit) for x in no), sum(flt(x.credit) for x in co)), (55000, 55000))
	la("tài khoản", ({frappe.db.get_value("Account", x.account, "account_type") for x in no}, {frappe.db.get_value("Account", x.account, "account_type") for x in co}),
		({"Stock"}, {"Stock Received But Not Billed"}))

	# Mùa sau: mã mới, chưa khai cách đóng thùng.
	moi, de2 = _mon(w, "Hộp con %s Tết 2091" % w.chu, **{bb.O_PHAN: "Hộp con"}), _mon(w, "Đế hộp %s Tết 2091" % w.chu, **{bb.O_PHAN: "Đế, khay"})
	tay = _dat_tay(w, [(de, 1)])
	frappe.db.set_value("Purchase Order Item", tay.items[0].name, bb.O_DAN, "Đế xếp chồng 50 cái")
	dan = bb.dan_dien_san([(w.ncc, moi), (w.ncc, de2)])
	la("từng phải tách thì dặn thùng riêng; cùng phần thì nhớ câu tự viết", (dan[(w.ncc, moi)][0], dan[(w.ncc, de2)][0]), (RIENG, "Đế xếp chồng 50 cái"))
	v = bb.vuong_cua_ncc([w.ncc])[w.ncc]
	la("Thu mua thấy vướng", sorted((x["loai"], x["lan"]) for x in v), sorted([(bb.PHAI_TACH, 1), ("Thiếu", 1)]))
	tra = frappe.db.set_value("Purchase Receipt", pn.name, "is_return", 1, update_modified=False)
	la("phiếu trả hàng không tính", (tra, bb.vuong_cua_ncc([w.ncc])), (None, {}))


@ca("v1013 thật: tổng kết mùa đọc đúng bao bì của mùa: vướng, về trễ, còn dư")
def _tong_ket():
	w = _the_gioi()
	h = _mon(w, "Hộp con %s Tết 2090" % w.chu, **{bb.O_PHAN: "Hộp con"})
	khac = _mon(w, "Hộp con %s Noel 2090" % w.chu, **{bb.O_PHAN: "Hộp con"})
	mv = _luu(frappe.get_doc({"doctype": "Vagabond Mua Vu", "ten_mua": "Tết 2090 thử " + w.chu, "tu_ngay": add_days(today(), -1), "den_ngay": today()}))
	for m, sl, vuong in ((h, 20, bb.PHAI_TACH), (khac, 7, "Thiếu")):
		po = _dat_tay(w, [(m, sl)])
		frappe.db.set_value("Purchase Order", po.name, "transaction_date", add_days(today(), -20))
		frappe.db.set_value("Purchase Order Item", po.items[0].name, "schedule_date", add_days(today(), -5))
		r = nhan_hang.tao_phieu(po.name, json.dumps([{"dong": po.items[0].name, "sl": sl, "hsd": ""}]), vuong=vuong)
		nen._DA_TAO.append(("Purchase Receipt", r["phieu"]))
	k = bb.tong_ket(mv.name)
	la("chỉ bao bì của mùa", (k["so_bao_bi"] >= 1, getdate(k["den"])), (True, getdate(today())))
	cua_ca = [(x["tua"], x["xong"]) for x in k["dong"] if w.chu in x["tua"]]
	ten = "Hộp con %s Tết 2090" % w.chu
	la("dòng của ca", cua_ca, [("KT1013 nhà giả %s: đóng chung, phải tách" % w.chu, 1), (ten + " về trễ 5 ngày", 1),
		("Còn dư 20 %s %s" % (w.dvt.lower(), ten), 0)])


@ca("v1013 thật: một chuyến hai phiếu nhập, vấn đề ghi đúng một phiếu là phiếu có bao bì")
def _mot_chuyen():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	w = _the_gioi()
	but = _mon(w, "Bút thử " + w.chu, item_group=_nhom("Văn phòng phẩm"))
	hop = _mon(w, "Hộp con %s Tết 2090" % w.chu, **{bb.O_PHAN: "Hộp con"})
	goi = []
	for m in (but, hop):
		pn = make_purchase_receipt(_dat_tay(w, [(m, 3)]).name)
		pn.flags.ignore_permissions = True
		_luu(pn)
		goi.append({"doc": {"doctype": "Purchase Receipt", "name": pn.name, "modified": str(pn.modified)},
			"dong": [{"dong": x.name, "sl": x.qty, "hsd": ""} for x in pn.items]})
	nhan_hang.ghi_nhieu_phieu(goi, vuong=bb.PHAI_TACH)
	doc = [frappe.get_doc("Purchase Receipt", g["doc"]["name"]) for g in goi]
	la("bút không mang, hộp mang; cả hai đã ghi sổ", [(d.docstatus, d.get(bb.O_VUONG) or "") for d in doc], [(1, ""), (1, bb.PHAI_TACH)])
