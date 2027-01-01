"""v1054 chạy THẬT: đơn mua, phiếu nhập kho đổi thuế 8% thành 10% theo ngày cần hàng, ngày nhập.

Món, kho, nhà cung cấp dựng riêng cho ca, giá giả, tự lùi về điểm lưu. Mẫu thuế món giữ 8%
suốt ca. ERPNext không cho nhập kho ngày tương lai, nên phiếu nhập dùng hạn 8% giả là hôm qua.
"""
import datetime

import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _mon, _the_gioi
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu
from vagabond.khung.kiem_that.thu_thue_ky_hieu_1020 import _han, _nam_tai_chinh


def _tk(w):
	vao = frappe.db.get_value("Account", {"company": w.ct, "is_group": 0, "disabled": 0, "name": ["like", "1331 -%"]}, "name")
	dung("cần tài khoản 1331", bool(vao))
	return vao


def _mau(w, muc):
	return _luu(frappe.get_doc({"doctype": "Item Tax Template", "title": "Thử 1054 %s %s" % (muc, chu_thu()), "company": w.ct,
		"taxes": [{"tax_type": _tk(w), "tax_rate": muc}]})).name


def _dung(w, *muc):
	"""Mỗi mức một món, muc None là món không khai mẫu thuế."""
	return [_mon(w, "Món thử thuế %s %s" % (m, chu_thu()), **({"taxes": [{"item_tax_template": _mau(w, m)}]} if m is not None else {})) for m in muc]


def _po(w, mon, can, dau_phieu=8, dat=None):
	can = str(can)
	po = frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": dat or min(can, today(), "2026-12-31"),
		"schedule_date": can, "currency": "VND", "conversion_rate": 1, "ignore_pricing_rule": 1,
		"items": [{"item_code": m, "qty": 1, "uom": w.dvt, "conversion_factor": 1, "rate": 100000, "warehouse": w.kho, "schedule_date": can} for m in mon],
		"taxes": [{"charge_type": "On Net Total", "account_head": _tk(w), "rate": dau_phieu, "description": "VAT %d%%" % dau_phieu,
			"category": "Total", "add_deduct_tax": "Add"}]})
	po.flags.ignore_permissions = True
	return _luu(po)


def _so(d):
	d.reload()
	return round(flt(d.net_total)), round(flt(d.total_taxes_and_charges)), round(flt(d.grand_total)), d.vgb_thue_10


def _doi_can(po, ngay):
	po.schedule_date = ngay
	for d in po.items:
		d.schedule_date = ngay
	po.save(ignore_permissions=True)
	return _so(po)


@ca("v1054 thật: đơn mua cần hàng 31/12 thuế 8%, cần hàng 01/01 thuế 10%; dời ngày qua lại đều đúng; đơn đã xác nhận đứng yên")
def _don_mua():
	w = _the_gioi()
	_nam_tai_chinh()
	mon = _dung(w, 8)
	with _han():
		cu = _po(w, mon, "2026-12-31")
		la("cần 31/12", _so(cu), (100000, 8000, 108000, 0))
		po = _po(w, mon, "2027-01-01")
		la("cần 01/01, giá mua giữ nguyên, thuế cộng 10%", _so(po), (100000, 10000, 110000, 1))
		la("chữ dòng thuế", (po.taxes[0].description, po.taxes[0].rate), ("VAT 10%", 10))
		la("mẫu thuế món không bị đổi", frappe.db.get_value("Item Tax Template Detail", {"parent": po.items[0].item_tax_template}, "tax_rate"), 8)
		la("dời về 31/12", _doi_can(po, "2026-12-31"), (100000, 8000, 108000, 0))
		la("chữ về 8%", (po.taxes[0].description, po.taxes[0].rate), ("VAT 8%", 8))
		la("dời sang 05/01", _doi_can(po, "2027-01-05"), (100000, 10000, 110000, 1))
		po.submit()
		la("xác nhận", _so(po), (100000, 10000, 110000, 1))
		cu.submit()
	with _han(datetime.date(2027, 6, 30)):
		lai = frappe.get_doc("Purchase Order", po.name)
		lai.calculate_taxes_and_totals()
		la("có gia hạn, đơn đã xác nhận không đổi", (round(lai.total_taxes_and_charges), lai.vgb_thue_10), (10000, 1))
		la("đơn mới trong thời gian gia hạn", _so(_po(w, mon, "2027-01-05")), (100000, 8000, 108000, 0))


@ca("v1054 thật: món 0%, 5%, 10% giữ mức; món không khai mẫu theo dòng thuế đầu đơn; dòng 0% đầu đơn không bị cộng thuế")
def _nhieu_muc():
	w = _the_gioi()
	_nam_tai_chinh()
	with _han():
		po = _po(w, _dung(w, 8, 5, 0, 10, None), "2027-01-02")
		la("8 thành 10, còn lại giữ", _so(po), (500000, 10000 + 5000 + 0 + 10000 + 10000, 535000, 1))
		# v1056: món không khai mẫu lấy mức của dòng đầu đơn, dời ngày qua lại phải đổi theo ngay lần lưu đó.
		tron = _po(w, _dung(w, None), "2027-01-02")
		la("món không khai mẫu, cần 02/01", _so(tron), (100000, 10000, 110000, 1))
		la("dời về 31/12", _doi_can(tron, "2026-12-31"), (100000, 8000, 108000, 0))
		la("dời lại 02/01", _doi_can(tron, "2027-01-02"), (100000, 10000, 110000, 1))
		la("đơn không thuế", _so(_po(w, _dung(w, None), "2027-01-02", dau_phieu=0))[:3], (100000, 0, 100000))


@ca("v1054 thật: bản in Đơn đặt hàng ghi thuế từng món đúng mức đơn đã tính, tổng các dòng bằng tổng đơn")
def _ban_in():
	from vagabond import in_don_mua
	from vagabond.khung.kiem_thu.thu_thue_mua_1054 import MAU_CU

	w = _the_gioi()
	_nam_tai_chinh()
	mau = _luu(frappe.get_doc({"doctype": "Print Format", "name": "KT1054 " + chu_thu(), "doc_type": "Purchase Order", "standard": "No",
		"custom_format": 1, "print_format_type": "Jinja", "html": MAU_CU}))
	with _han():
		po = _po(w, _dung(w, 8, 5, 0, None), "2027-01-05")
		in_ra = lambda: frappe.render_template(frappe.db.get_value("Print Format", mau.name, "html"), {"doc": po})  # noqa: E731
		la("sửa mẫu, lần hai không đổi", (in_don_mua.sua_mau_in_tren_site(mau.name), in_don_mua.sua_mau_in_tren_site(mau.name)), (1, 0))
		la("in từng món", in_ra(), "[10%|10.000|110.000][5%|5.000|105.000][0%|0|100.000][10%|10.000|110.000]")
		la("tổng các dòng bằng tổng đơn", round(sum(in_don_mua.vgb_thue_in(po, d)["tien"] for d in po.items)), _so(po)[2])
		_doi_can(po, "2026-12-31")
		dung("cần hàng trong tháng 12 in 8%", in_ra().startswith("[8%|8.000|108.000]"))


@ca("v1054 thật: đơn mua tháng 12 nhập kho sau hạn thì phiếu nhập tính 10%, nhập trong hạn giữ 8%; sổ kho và sổ cái như cũ; trả hàng theo tờ gốc")
def _phieu_nhap():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
	from erpnext.controllers.sales_and_purchase_return import make_return_doc

	w = _the_gioi()
	mon = _dung(w, 8)
	hom_nay = getdate(today())

	def nhap(han):
		with _han(han):
			pr = make_purchase_receipt(ten)
			pr.items[0].qty = pr.items[0].received_qty = 1
			pr.flags.ignore_permissions = True
			_luu(pr)
			pr.submit()
			return pr, _so(pr)

	def so_cai(pr):
		gl = frappe.get_all("GL Entry", filters={"voucher_no": pr.name, "is_cancelled": 0}, fields=["account", "debit", "credit"])
		loai = lambda a: frappe.db.get_value("Account", a, "account_type")  # noqa: E731
		return ({loai(g.account) for g in gl if flt(g.debit)}, sum(flt(g.debit) for g in gl),
			{loai(g.account) for g in gl if flt(g.credit)}, sum(flt(g.credit) for g in gl))

	with _han(hom_nay):
		po = _po(w, mon, today())
		po.items[0].qty = 2
		po.save(ignore_permissions=True)
		po.submit()
		la("đơn đặt trong hạn", _so(po), (200000, 16000, 216000, 0))
	ten = po.name
	trong, s1 = nhap(hom_nay)
	la("nhập trong hạn", s1, (100000, 8000, 108000, 0))
	sau, s2 = nhap(getdate(add_days(today(), -1)))
	la("nhập sau hạn", s2, (100000, 10000, 110000, 1))
	mong = ({"Stock"}, 100000, {"Stock Received But Not Billed"}, 100000)
	la("sổ cái nhập trong hạn", so_cai(trong), mong)
	la("sổ cái nhập sau hạn, thuế không vào giá kho", so_cai(sau), mong)
	po.reload()
	la("đơn gốc không đổi", _so(po), (200000, 16000, 216000, 0))
	for goc, han, thue in ((trong, getdate(add_days(today(), -1)), -8000), (sau, hom_nay, -10000)):
		with _han(han):
			tra = make_return_doc("Purchase Receipt", goc.name)
			tra.flags.ignore_permissions = True
			_luu(tra)
			tra.submit()
			la("trả hàng theo tờ gốc", _so(tra)[:3], (-100000, thue, -100000 + thue))
