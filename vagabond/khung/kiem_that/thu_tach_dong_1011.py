# -*- coding: utf-8 -*-
"""v1011 chạy THẬT: một dòng hoá đơn gộp ba mã của phiếu nhập; dòng phí giả.

Dữ liệu giả cùng dạng ca nến sinh nhật: hoá đơn ghi một dòng 200, phiếu nhập
nhận ba mã 100 + 50 + 50. Đi đúng đường của máy trên ERPNext thật: gợi ý, tách,
nối, lưu lặp, ghi sổ, rồi đối chiếu sổ cái với hoá đơn nguồn tới từng đồng.

Mọi chứng từ và mã hàng do ca tự dựng trong điểm lưu, ca xong là mất.
"""

import frappe
from frappe.utils import flt

from vagabond import doi_chieu_mua as dc, mua_dich_vu as dv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _ghi_so, _luu, _nguon, _phieu

TEN = "Nến chữ số thử gộp chung một dòng"
GIA = 4321.55
TIEN = 864310
THUE = 69145


def _mon():
	m = frappe.copy_doc(frappe.get_doc("Item", nen.mot_mon_theo_ton(nen.cong_ty())))
	m.item_code = "KIEMTACH-" + nen.chu_thu(10)
	m.item_name = "Nến thử " + nen.chu_thu()
	return _luu(m)


def _phieu_nhap():
	p = frappe.new_doc("Purchase Receipt")
	p.company = nen.cong_ty()
	p.supplier = nen.mot_nha_cung_cap()
	p.posting_date = frappe.utils.today()
	for sl, gia in ((100, 4321), (50, 4600), (50, 4321)):
		p.append("items", {"item_code": _mon().name, "qty": sl, "rate": gia, "warehouse": nen.mot_kho(p.company)})
	_luu(p)
	p.submit()
	return p


def _hoa_don(p):
	d = p.items[0]
	g = _nguon([{"ten": TEN, "sluong": 200, "dgia": GIA, "thtien": TIEN, "dvtinh": "Cái"}], THUE, TIEN + THUE)
	hd = _phieu([(TEN, 200, GIA)], d.item_code, p.supplier)
	hd.items[0].update({"uom": d.uom, "conversion_factor": d.conversion_factor, "warehouse": d.warehouse,
		"description": TEN + " (Cái)", "vgb_dvt_ncc": "Cái"})
	hd.custom_minvoice_id = g.name
	_luu(hd)
	hd.reload()
	return hd


@ca("v1011: tách 200 thành 100 + 50 + 50 theo phiếu nhập, lưu lặp, ghi sổ, sổ cái đúng hoá đơn")
def _tach_ghi_so():
	p = _phieu_nhap()
	hd = _hoa_don(p)
	ss = dc.so_sanh(hd.name, [p.name])
	gy = ss["dong"][0].get("goi_y_tach") or []
	la("gợi ý đủ ba dòng phiếu", [x["pr"] for x in gy], [d.name for d in p.items])
	kq = dc.noi_phieu(hd.name, [p.name], 0, tach=[{"idx": hd.items[0].idx, "pr": [x["pr"] for x in gy]}])
	la("nối ba dòng, không còn dòng treo", (kq["so_dong_da_noi"], kq["con_lai"]), (3, []))
	for lan in range(3):
		hd = frappe.get_doc("Purchase Invoice", hd.name)
		la("lần %d: đúng mã, lượng, dòng phiếu" % lan, [(d.item_code, flt(d.qty), d.pr_detail) for d in hd.items],
			[(d.item_code, flt(d.qty), d.name) for d in p.items])
		la("lần %d: tiền hàng đúng hoá đơn" % lan, flt(hd.net_total), TIEN)
		la("lần %d: không dòng phí" % lan, [d.item_name for d in hd.items if not d.item_code], [])
		hd.save(ignore_permissions=True)
	hd.flags.ignore_permissions = True
	_ghi_so(hd, TIEN + THUE, THUE)
	gl = nen.so_cai_cua(hd)
	la("Có phải trả người bán đúng tổng", round(sum(flt(x.credit) - flt(x.debit) for x in gl if x.account == hd.credit_to), 2),
		TIEN + THUE)
	cho = frappe.db.get_value("Company", hd.company, "stock_received_but_not_billed")
	la("ba dòng cùng tài khoản hàng về chưa có hoá đơn", {d.expense_account for d in hd.items}, {cho})
	no = round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account == cho), 2)
	dung("Nợ hàng về chưa có hoá đơn %s đúng tiền hàng %s" % (no, TIEN), abs(no - TIEN) <= 1)
	p.reload()
	dung("cả ba dòng phiếu nhận tiền hoá đơn", all(flt(d.billed_amt) > 0 for d in p.items))


@ca("v1011: màn cũ gửi thiếu dòng phiếu thì không lưu gì, tờ còn nguyên một dòng 200")
def _man_cu():
	p = _phieu_nhap()
	hd = _hoa_don(p)
	bi = ""
	try:
		dc.noi_phieu(hd.name, [p.name], 0, tach=[{"idx": hd.items[0].idx, "pr": [p.items[0].name]}])
	except frappe.ValidationError as e:
		bi = str(e)
	frappe.clear_messages()
	dung("bị chặn (%s)" % bi[:80], "vừa thay đổi" in bi)
	hd.reload()
	la("còn nguyên", [(flt(d.qty), d.pr_detail or "") for d in hd.items], [(200, "")])


@ca("v1011: giá bị đè lệch 6 đồng không sinh dòng phí; tờ đang dính dòng phí thì lưu là tự gỡ, ghi sổ đúng")
def _phi_gia():
	dai = "Ly giấy thử in hoa văn mẫu nhiều màu " * 5
	g = _nguon([{"ten": dai, "sluong": 200, "dgia": 15000.9, "thtien": 3000180, "dvtinh": "Cái"},
		{"ten": "Nắp ly thử", "sluong": 200, "dgia": 10001.1, "thtien": 2000220, "dvtinh": "Cái"}], 0, 5000400)
	hd = _phieu([(dai[:140], 200, 15000.88), ("Nắp ly thử", 200, 10001.09)])
	mon = hd.items[0].item_code
	hd.custom_minvoice_id = g.name
	_luu(hd)
	hd.reload()
	# "Cái" chưa khai quy đổi trên món: tiền vẫn phải về đúng hoá đơn.
	la("không bịa dòng phí", (len(hd.items), flt(hd.net_total)), (2, 5000400))
	hd.db_set("custom_minvoice_id", "", update_modified=False)
	g = _nguon([{"ten": dai, "sluong": 200, "dgia": 15000.9, "thtien": 3000180},
		{"ten": "Nắp ly thử", "sluong": 200, "dgia": 10001.1, "thtien": 2000220}], 0, 5000400)
	# Dựng trạng thái tờ nháp cũ: giá lệch và dòng phí 6 đồng do bản trước thêm.
	cu = _phieu([(dai[:140], 200, 15000.88), ("Nắp ly thử", 200, 10001.09)], mon)
	cu.append("items", dv.dong_phi("227", 6, hd.items[0].get("expense_account"), cu.cost_center))
	_luu(cu)
	la("tờ cũ có ba dòng", len(cu.items), 3)
	cu.db_set("custom_minvoice_id", g.name, update_modified=False)
	for _ in range(2):
		cu.reload()
		cu.save(ignore_permissions=True)
		la("hết dòng phí, giữ mã, đúng tiền", ([d.item_code for d in cu.items], flt(cu.net_total)), ([mon, mon], 5000400))
	_ghi_so(cu, 5000400, 0)
	la("Có phải trả đúng tổng", round(sum(flt(x.credit) - flt(x.debit) for x in nen.so_cai_cua(cu)
		if x.account == cu.credit_to), 2), 5000400)
