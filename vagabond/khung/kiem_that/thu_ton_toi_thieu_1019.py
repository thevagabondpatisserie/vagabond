# -*- coding: utf-8 -*-
"""v1035 chạy THẬT: tồn tối thiểu của Kho tổng tới đơn mua, trần tiền, từ chối, xin chuyển kho.

Đi từ phiếu kho thật: nhập kho, chuyển cho bếp, tính tồn tối thiểu, phiếu Máy soạn, Thu mua chốt
thành đơn mua. Khẳng định: không lần nào ghi sổ cái hay sổ kho ngoài phiếu kho dựng cho ca. Mọi
dữ liệu dựng riêng trong nhóm hàng và kho của ca, tự lùi về điểm lưu; không đọc phiếu máy soạn thật.
"""

import json
from unittest import mock as um

import frappe
from frappe.utils import add_days, flt, today

from vagabond import duyet_ycmh, gom_mua, ton_toi_thieu as tt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_ten_hang_ncc_991 import _the_gioi


def _phieu_kho(w, loai, ma, sl, ngay, gia=None):
	d = {"item_code": ma, "qty": sl, "uom": w.nho, "stock_uom": w.nho, "conversion_factor": 1}
	d.update({"t_warehouse": w.kho, "basic_rate": gia} if loai == "Material Receipt" else {"s_warehouse": w.kho, "t_warehouse": w.bep})
	x = frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": loai, "purpose": loai, "company": w.ct, "set_posting_time": 1,
		"posting_date": add_days(today(), -ngay), "posting_time": "08:00:00", "items": [d]})
	x.flags.ignore_permissions = True
	_luu(x)
	x.submit()


def _dung(nhap=1000, moi_lan=200):
	"""Kho riêng: nhập một lần, chuyển cho bếp 4 ngày trong tuần. Dùng 800/7 một ngày."""
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	w = _the_gioi(False)
	w.bep = _kho_rieng(w.ct, "1035-BEP")[0]
	cha = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
	w.nhom = _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "KT1035 " + nen.chu_thu(), "parent_item_group": cha, "is_group": 0})).name
	frappe.db.set_value("Item", w.mon, "item_group", w.nhom)
	# Yêu cầu và đơn mua có sẵn của thế giới 991 làm lệch số: đóng phiếu xin để ca chỉ còn việc của nó.
	frappe.get_doc("Material Request", w.yc.name).cancel()
	_phieu_kho(w, "Material Receipt", w.mon, nhap, 10, 100)
	# Từ ngày cũ tới ngày mới: phiếu lùi ngày thì ERPNext tính lại giá trị tồn ở hàng đợi nền.
	for n in (5, 4, 3, 2):
		_phieu_kho(w, "Material Transfer", w.mon, moi_lan, n)
	return w


def _tinh(w, **k):
	with um.patch.object(tt, "_nhom", lambda: [w.nhom]):
		return tt.tinh(3, 7, k.pop("tran", 0), kho=w.kho)


def _cho(ma, dong=None):
	"""Số chờ mua từng dòng như app đọc lúc mở màn."""
	return {d["ten"]: d["xin"] for d in gom_mua.dong_cho_gom([ma]) if not dong or d["ten"] == dong}


def _so_sach():
	return frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")


@ca("v1035 thật: Kho tổng xuống dưới tồn tối thiểu thì vào thẳng Gom yêu cầu mua, chốt ra đơn mua đúng số, không ghi sổ cái, không ghi kho")
def _tu_dau_toi_don():
	w = _dung()
	truoc = _so_sach()
	k = _tinh(w)
	la("một món cần mua", [m["ma"] for m in k["mua"]], [w.mon])
	m = k["mua"][0]
	cho = m["cho"]
	la("lượng dùng một ngày theo 7 ngày gần nhất", m["dung"], round(800 / 7, 3))
	la("tồn 200 của Kho tổng, không cộng hàng đang ở bếp", (m["ton"], k["gia_tri"]), (200.0, 20000))
	la("tồn tối thiểu", m["toi_thieu"], round(800 / 7 * (cho + 3), 3))
	la("số mua làm tròn lên", m["sl"] * m["he_so"], float(tt.chan_goi(800 / 7 * 7 - max(200 - 800 / 7 * cho, 0), m["he_so"])) * m["he_so"])
	ten = tt.lap_phieu(k["mua"], kho=w.kho)
	nen._DA_TAO.append(("Material Request", ten))
	p = frappe.get_doc("Material Request", ten)
	la("phiếu đã gửi, mang dấu Máy soạn", (p.docstatus, p.material_request_type, p.vgb_may_soan, p.items[0].warehouse), (1, "Purchase", 1, w.kho))
	d = gom_mua.dong_cho_gom([w.mon])
	la("hiện ở Gom yêu cầu mua", [(x["phieu"], x["may"], flt(x["xin"])) for x in d], [(ten, 1, m["sl"] * m["he_so"])])
	la("đang chờ thì không xin trùng", _tinh(w)["mua"], [])
	r = gom_mua.chot("", json.dumps([{"ma": w.mon, "sl": d[0]["xin"], "ncc": w.a}]), w.a, cho=_cho(w.mon))
	nen._DA_TAO.extend(("Purchase Order", x) for x in r["cac_don"])
	po = frappe.get_doc("Purchase Order", r["cac_don"][0])
	la("đơn nối về phiếu, đủ số", (po.items[0].material_request, flt(po.items[0].stock_qty)), (ten, flt(d[0]["xin"])))
	la("chốt rồi thì hết chờ gom", gom_mua.dong_cho_gom([w.mon]), [])
	if po.docstatus == 1:
		la("đơn đang về tính vào tồn", _tinh(w)["mua"], [])
	la("không thêm dòng sổ cái, sổ kho nào", _so_sach(), truoc)


@ca("v1035 thật CỔNG CHẶN: phiếu cũ đã duyệt không nối đơn không che món sắp hết; bếp đang xin chuyển thì tính thêm; hàng mau hỏng mua ít lại")
def _so_lieu():
	w = _dung()
	goc = _tinh(w)["mua"][0]
	cu = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct, "transaction_date": today(),
		"schedule_date": today(), "items": [{"item_code": w.mon, "qty": 90000, "uom": w.nho, "conversion_factor": 1, "warehouse": w.kho, "schedule_date": today()}]})
	cu.flags.ignore_permissions = True
	_luu(cu)
	cu.submit()
	la("phiếu đang chờ gom: đủ rồi", _tinh(w)["mua"], [])
	frappe.db.set_value("Material Request Item", cu.items[0].name, {"nguoi_duyet_dong": "Administrator", "sl_duyet": 90000,
		"duyet_luc": add_days(today(), -gom_mua.SO_NGAY_DA_DUYET - 2)}, update_modified=False)
	la("duyệt từ lâu, không có đơn: không coi là đang về", _tinh(w)["mua"][0]["sl"], goc["sl"])
	frappe.db.set_value("Material Request Item", cu.items[0].name, "duyet_luc", add_days(today(), -1), update_modified=False)
	la("duyệt hôm qua, chưa có đơn: hiện lại ở Gom", [x["phieu"] for x in gom_mua.dong_cho_gom([w.mon])], [cu.name])
	gom_mua.tu_choi(w.mon, "Trùng với phiếu khác", cho=_cho(w.mon))
	la("từ chối phiếu bộ phận xin: món vẫn được giữ tồn", _tinh(w)["mua"][0]["sl"], goc["sl"])
	xin = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Material Transfer", "company": w.ct, "transaction_date": today(),
		"schedule_date": today(), "set_from_warehouse": w.kho, "set_warehouse": w.bep, "items": [{"item_code": w.mon, "qty": 3000, "uom": w.nho,
			"conversion_factor": 1, "from_warehouse": w.kho, "warehouse": w.bep, "schedule_date": today()}]})
	xin.flags.ignore_permissions = True
	_luu(xin)
	xin.submit()
	m = _tinh(w)["mua"][0]
	la("cộng phần bếp đang xin", m["sl"] * m["he_so"], float(tt.chan_goi(800 / 7 * 7 + 2800, m["he_so"])) * m["he_so"])
	frappe.db.set_value("Item", w.mon, "shelf_life_in_days", 4)
	la("hạn 4 ngày: tồn tối thiểu dự phòng 1 ngày", _tinh(w)["mua"][0]["toi_thieu"], round(800 / 7 * (m["cho"] + 1), 3))
	frappe.db.set_value("Item", w.mon, "is_purchase_item", 0)
	la("món không cho mua thì không soạn", _tinh(w)["mua"], [])


def _xin(w, sl, kho=None, duyet=None):
	x = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": w.ct, "transaction_date": today(),
		"schedule_date": today(), "items": [{"item_code": w.mon, "qty": sl, "uom": w.nho, "conversion_factor": 1, "warehouse": kho or w.kho, "schedule_date": today()}]})
	x.flags.ignore_permissions = True
	_luu(x)
	x.submit()
	if duyet is not None:
		frappe.db.set_value("Material Request Item", x.items[0].name, {"nguoi_duyet_dong": "Administrator", "sl_duyet": sl,
			"duyet_luc": add_days(today(), -duyet)}, update_modified=False)
	return x


def _don(w, sl, kho=None, yc=None, gui=1):
	d = {"item_code": w.mon, "qty": sl, "uom": w.nho, "conversion_factor": 1, "rate": 100, "warehouse": kho or w.kho, "schedule_date": today()}
	if yc:
		d.update({"material_request": yc.name, "material_request_item": yc.items[0].name})
	x = frappe.get_doc({"doctype": "Purchase Order", "supplier": w.a, "company": w.ct, "transaction_date": today(), "schedule_date": today(), "items": [d]})
	x.flags.ignore_permissions = True
	_luu(x)
	if gui:
		x.submit()
	return x


@ca("v1035 thật CỔNG CHẶN: hàng về kho khác không tính cho Kho tổng; đơn mua nháp vẫn tính; phiếu duyệt ở màn cũ không bị đơn của phiếu khác che")
def _cho_ve():
	w = _dung()
	goc = _tinh(w)["mua"][0]
	_xin(w, 90000, kho=w.bep)
	la("phiếu xin mua thẳng cho bếp", _tinh(w)["mua"][0]["sl"], goc["sl"])
	_don(w, 90000, kho=w.bep)
	_don(w, 90000, kho=w.bep, gui=0)
	la("đơn mua giao thẳng cho bếp, xác nhận hay nháp", (_tinh(w)["mua"][0]["sl"], _tinh(w)["mua"][0]["cho_ve"]), (goc["sl"], 0.0))
	a, b = _xin(w, 300, duyet=1), _xin(w, 400, duyet=1)
	_don(w, 300, yc=a)
	la("đơn của phiếu a không che phiếu b", [x["phieu"] for x in gom_mua.dong_cho_gom([w.mon]) if x["kho"] == w.kho], [b.name])
	la("đơn 300 đang về, phiếu 400 đang chờ", _tinh(w)["mua"][0]["cho_ve"], 700.0)
	_don(w, 399, kho=w.kho)
	la("đơn tay thiếu lượng chưa che", [x["phieu"] for x in gom_mua.dong_cho_gom([w.mon]) if x["kho"] == w.kho], [b.name])
	_don(w, 1)
	la("đơn tay đủ lượng thì thôi", [x for x in gom_mua.dong_cho_gom([w.mon]) if x["kho"] == w.kho], [])


@ca("v1035 thật CỔNG CHẶN: duyệt 1000 mới đặt một phần thì phần còn lại vẫn ở Gom, đơn nháp cũng trừ, hàng về một phần không làm mất; chốt nốt đúng số, đơn vị mua khác đơn vị kho")
def _nhieu_dot():
	w = _dung()
	goc = _so_sach()
	yc = _xin(w, 1000, duyet=1)

	def gom():
		return [flt(x["xin"]) for x in gom_mua.dong_cho_gom([w.mon])]
	_don(w, 300, yc=yc, gui=0)
	la("đơn nháp 300", gom(), [700.0])
	la("trữ hàng đếm nháp 300 và chờ gom 700 một lần", _tinh(w)["mua"], [])
	man_cu = _cho(w.mon)
	b = _don(w, 100, yc=yc)
	dung("người khác vừa đặt 100: màn mở từ trước không chốt được số cũ",
		"Tải lại màn" in _loi(lambda: gom_mua.chot(w.a, json.dumps([{"ma": w.mon, "sl": 700, "ncc": w.a}]), w.a, cho=man_cu)))
	la("thêm đơn xác nhận 100", (gom(), flt(frappe.db.get_value("Material Request Item", yc.items[0].name, "ordered_qty"))), ([600.0], 100.0))
	# Hàng của đơn b về đủ, phiếu xin chuyển trạng thái nhận một phần.
	frappe.db.set_value("Material Request", yc.name, "status", "Partially Received", update_modified=False)
	la("hàng về một phần vẫn còn chờ gom", gom(), [600.0])
	# Đơn vừa xác nhận làm món về nhóm của nhà cung cấp đó, không còn ở nhóm chưa có nhà cung cấp.
	r = gom_mua.chot(w.a, json.dumps([{"ma": w.mon, "sl": 600, "ncc": w.a}]), w.a, cho=_cho(w.mon))
	nen._DA_TAO.extend(("Purchase Order", x) for x in r["cac_don"])
	la("chốt nốt: đơn 600, số duyệt vẫn 1000", (flt(frappe.db.get_value("Purchase Order Item", {"parent": r["don"]}, "stock_qty")),
		flt(frappe.db.get_value("Material Request Item", yc.items[0].name, "sl_duyet"))), (600.0, 1000.0))
	la("hết chờ gom", gom(), [])
	# Dòng xin theo đơn vị lớn: ordered_qty của ERPNext theo đơn vị kho, số xin theo đơn vị lớn.
	frappe.db.sql("update `tabMaterial Request Item` set qty = 1, conversion_factor = 1000, sl_duyet = 1 where name = %s", yc.items[0].name)
	frappe.db.set_value("Purchase Order", r["don"], "vgb_huy", 1, update_modified=False)
	frappe.db.set_value("Material Request Item", yc.items[0].name, "ordered_qty", 100, update_modified=False)
	la("1 đơn vị lớn = 1000, đã đặt 400", (gom(), b.docstatus), ([600.0], 1))
	la("không ghi sổ cái, sổ kho", _so_sach(), goc)


@ca("v1035 thật CỔNG CHẶN: chốt mà đơn mua chưa xác nhận được, còn nháp, thì sáng sau không soạn trùng; bỏ đơn nháp thì phiếu hiện lại ở Gom")
def _nhap():
	w = _dung()
	mua = _tinh(w)["mua"]
	ten = tt.lap_phieu(mua, kho=w.kho)
	nen._DA_TAO.append(("Material Request", ten))
	po = frappe.get_doc({"doctype": "Purchase Order"}).__class__
	with um.patch.object(po, "submit", side_effect=frappe.ValidationError("thiếu giá")):
		r = gom_mua.chot("", json.dumps([{"ma": w.mon, "sl": mua[0]["sl"] * mua[0]["he_so"], "ncc": w.a}]), w.a, cho=_cho(w.mon))
	nen._DA_TAO.extend(("Purchase Order", x) for x in r["cac_don"])
	la("đơn còn nháp, dòng đã rời Gom", (frappe.db.get_value("Purchase Order", r["don"], "docstatus"), gom_mua.dong_cho_gom([w.mon])), (0, []))
	la("không soạn trùng", _tinh(w)["mua"], [])
	frappe.db.set_value("Purchase Order", r["don"], "vgb_huy", 1, update_modified=False)
	la("đơn nháp bị bỏ: phiếu hiện lại, chỉ đếm một lần", (len(gom_mua.dong_cho_gom([w.mon])), _tinh(w)["mua"]), (1, []))


@ca("v1035 thật: trần tiền hoãn món chưa gấp, món gấp vẫn mua; mã theo hãng cộng về mã chung")
def _tran():
	from vagabond.khung.kiem_that.thu_hang_duoc_mua_1017 import _chung

	w = _dung(nhap=1600)
	k = _tinh(w, tran=1)
	la("tồn, giá trị", (flt(frappe.db.get_value("Bin", {"item_code": w.mon, "warehouse": w.kho}, "actual_qty")), k["gia_tri"]), (800.0, 80000))
	la("còn 7 ngày, chờ hàng 5 ngày: hoãn", ([m["con_ngay"] for m in k["hoan"]], k["mua"]), ([7.0], []))
	frappe.db.set_value("Item", w.mon, "shelf_life_in_days", 0)
	_phieu_kho(w, "Material Transfer", w.mon, 400, 1)
	la("bếp lấy thêm 400: thành gấp, vượt trần vẫn mua", (len(_tinh(w, tran=1)["mua"]), _tinh(w, tran=1)["hoan"]), (1, []))
	la("trần rộng thì mua", len(_tinh(w, tran=10 ** 9)["mua"]), 1)
	c = _chung(w)
	frappe.db.set_value("Item", c, "item_group", w.nhom)
	la("gom mã rồi thì xin theo mã chung, đúng tồn cũ", [(m["ma"], m["ton"]) for m in _tinh(w)["mua"]], [(c, 400.0)])
	dung("mã chung chưa mua lần nào vẫn có giá để so trần", _tinh(w)["mua"][0]["tien"] > 0)


@ca("v1035 thật: phiếu máy soạn hôm trước chưa ai đụng thì thay, đã có người chốt hay từ chối thì giữ; từ chối rồi nghỉ 3 ngày; trả lại được")
def _thay_phieu():
	w = _dung()
	mua = _tinh(w)["mua"]
	a = tt.lap_phieu(mua, kho=w.kho)
	b = tt.lap_phieu(mua, kho=w.kho)
	nen._DA_TAO.extend(("Material Request", x) for x in (a, b))
	r = frappe.get_doc("Material Request", b).items[0]
	dung("thiếu lý do", "lý do" in _loi(lambda: gom_mua.tu_choi(w.mon, " ")))
	gom_mua.tu_choi(w.mon, "Hết mùa", dong=r.name, cho=_cho(w.mon, r.name))
	r.reload()
	la("ghi lên phiếu người xin, giữ số xin", (flt(r.sl_duyet), r.ly_do_duyet, bool(r.nguoi_duyet_dong), flt(r.qty)), (0.0, "Hết mùa", True, flt(mua[0]["sl"])))
	la("phiếu kia còn chờ", [x["phieu"] for x in gom_mua.dong_cho_gom([w.mon])], [a])
	la("chỉ huỷ phiếu chưa ai đụng", tt.don_phieu_cu([a, b]), [a])
	la("trạng thái", [frappe.db.get_value("Material Request", x, "docstatus") for x in (a, b)], [2, 1])
	la("vừa từ chối thì chưa soạn lại", _tinh(w)["mua"], [])
	la("nằm ở danh sách vừa từ chối", [(x["dong"], x["ly_do"]) for x in gom_mua.da_tu_choi() if x["ma"] == w.mon], [(r.name, "Hết mùa")])
	duyet_ycmh.bo_duyet(b, r.name, "trả lại")
	la("trả lại thì hiện lại", [x["phieu"] for x in gom_mua.dong_cho_gom([w.mon])], [b])
