"""v1020: ghi sổ thật quanh giao năm, đối chiếu tiền, chiều Nợ/Có và tài khoản.

Tờ mới trong điểm lưu, không gửi M-Invoice, không đụng tờ cũ. Mẫu thuế món
giữ 8% suốt ca: đúng tình trạng danh mục trên site lúc sang năm.
"""
import datetime
from unittest.mock import patch

import frappe

from vagabond import thue_ban_ra as tb
from vagabond.hang_tang_so_cai import tai_khoan
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl, _hoa_don
from vagabond.khung.kiem_that.thu_thue_vnd_225 import _mau
from vagabond.thue_vnd import doc_dong

HAN = datetime.date(2026, 12, 31)


def _han(d=HAN):
	return patch.object(tb, "han_8", lambda: d)


def _nam_tai_chinh():
	for nam in (2026, 2027):
		if not frappe.db.sql("select name from `tabFiscal Year` where year_start_date <= %s and year_end_date >= %s", ("%d-12-31" % nam, "%d-12-31" % nam)):
			fy = frappe.get_doc({"doctype": "Fiscal Year", "year": "KIEM-%d" % nam, "year_start_date": "%d-01-01" % nam, "year_end_date": "%d-12-31" % nam})
			fy.insert(ignore_permissions=True)
			nen._DA_TAO.append((fy.doctype, fy.name))


def _tk_so(cong_ty, so):
	ten = frappe.db.get_value("Account", {"company": cong_ty, "account_number": so, "is_group": 0, "disabled": 0}, "name")
	dung("công ty thử có tài khoản " + so, bool(ten))
	return ten


def _so_hieu(ds):
	"""Số hiệu tài khoản đọc từ danh mục, không suy từ tên hay từ dòng hàng."""
	return {frappe.db.get_value("Account", d.account, "account_number") for d in ds}


def _ban(ngay, gia=(110000,), muc=(8,), gom=1, tang=False):
	_nam_tai_chinh()
	hd = _hoa_don(tang)
	tk = tai_khoan(hd.company, "33311", "Liability")
	mon = {k: v for k, v in hd.items[0].as_dict().items() if k not in ("name", "parent", "parenttype", "parentfield", "idx")}
	hd.debit_to = _tk_so(hd.company, "131")
	mon["income_account"] = _tk_so(hd.company, "5111")
	hd.set("items", [])
	for g, m in zip(gia, muc):
		hd.append("items", dict(mon, rate=g, price_list_rate=g, qty=1, item_tax_template=_mau(tk, m) if m is not None else None))
	hd.taxes[0].description = "VAT %d%%" % hd.taxes[0].rate  # tờ gốc lập hôm nay: sau 31/12/2026 dòng thuế đã là 10%
	hd.taxes[0].included_in_print_rate = gom
	_doi_ngay(hd, ngay)
	return hd, tk


def _doi_ngay(hd, ngay):
	hd.set_posting_time = 1
	hd.posting_date = hd.due_date = ngay
	hd.payment_schedule = []
	hd.flags.ignore_permissions = True
	hd.save(ignore_permissions=True)
	hd.reload()


def _ghi(hd):
	hd.flags.ignore_permissions = True
	hd.submit()
	hd.reload()
	return hd


def _so(hd, tk):
	"""(Nợ 131, Có 5111, Có 33311) đọc từ sổ cái, tiền nằm sai tài khoản là đỏ."""
	ds = [d for d in _gl(hd) if not d.is_cancelled]
	la("sổ cân", round(sum(d.debit - d.credit for d in ds), 6), 0)
	phai_thu = [d for d in ds if d.party_type == "Customer"]
	doanh_thu = [d for d in ds if d.account in {i.income_account for i in hd.items}]
	thue_ra = [d for d in ds if d.account == tk]
	la("số hiệu phải thu, doanh thu, thuế trên sổ", [_so_hieu(x) for x in (phai_thu, doanh_thu, thue_ra)], [{"131"}, {"5111"}, {"33311"}])
	pt = sum(d.debit - d.credit for d in phai_thu)
	thue = sum(d.credit - d.debit for d in thue_ra)
	dt = sum(d.credit - d.debit for d in doanh_thu)
	return pt, dt, thue


@ca("v1020 sổ cái: bán 31/12 thuế 8%, bán 01/01 thuế 10%, khách trả cùng một số")
def _giao_nam():
	with _han():
		cu, tk = _ban("2026-12-31")
		la("131, 5111, 33311 ngày 31/12", _so(_ghi(cu), tk), (110000, 101852, 8148))
		moi, tk = _ban("2027-01-01")
		la("mẫu món không bị đổi", frappe.db.get_value("Item Tax Template Detail", {"parent": moi.items[0].item_tax_template}, "tax_rate"), 8)
		la("131, 5111, 33311 ngày 01/01", _so(_ghi(moi), tk), (110000, 100000, 10000))
		la("mức từng dòng", [d["rate"] for d in doc_dong(moi)], [10])
		la("chữ dòng thuế", moi.taxes[0].description, "VAT 10%")


@ca("v1020 sổ cái: tờ nháp dời ngày qua lại giao năm, tính lại đúng cả hai chiều")
def _doi_ngay_nhap():
	with _han():
		hd, tk = _ban("2027-01-01")
		la("01/01", (hd.net_total, hd.total_taxes_and_charges), (100000, 10000))
		_doi_ngay(hd, "2026-12-31")
		la("về 31/12", (hd.net_total, hd.total_taxes_and_charges, hd.taxes[0].rate, hd.taxes[0].description), (101852, 8148, 8, "VAT 8%"))
		_doi_ngay(hd, "2027-01-02")
		la("sang 02/01", _so(_ghi(hd), tk), (110000, 100000, 10000))


@ca("v1020 sổ cái: món 0%, 5% giữ mức; món không gắn mẫu theo dòng thuế đầu phiếu")
def _nhieu_muc():
	with _han():
		hd, tk = _ban("2027-01-01", (110000, 105000, 50000, 220000), (8, 5, 0, None))
		_ghi(hd)
		la("mức", [d["rate"] for d in doc_dong(hd)], [10, 5, 0, 10])
		la("thuế trên sổ", _so(hd, tk)[2], 10000 + 5000 + 0 + 20000)


@ca("v1020 sổ cái: được gia hạn thì tờ nháp 2027 trở lại 8%, tờ đã ghi 10% đứng yên")
def _gia_han():
	with _han():
		da_ghi, tk = _ban("2027-01-02")
		_ghi(da_ghi)
		nhap, tk = _ban("2027-01-02")
	with _han(datetime.date(2027, 6, 30)):
		la("nháp về 8%", _so(_ghi(nhap), tk), (110000, 101852, 8148))
		# Mở lại như mọi lượt sau: đối tượng vừa ghi sổ còn mang dấu đang ghi (_action).
		da_ghi = frappe.get_doc("Sales Invoice", da_ghi.name)
		da_ghi.calculate_taxes_and_totals()
		la("tờ đã ghi không đổi", (da_ghi.net_total, da_ghi.total_taxes_and_charges), (100000, 10000))


@ca("v1020 sổ cái: khách trả hàng trong 2027 đảo đúng thuế của tờ gốc")
def _tra_hang():
	from erpnext.controllers.sales_and_purchase_return import make_return_doc
	with _han():
		for ngay, mong in (("2026-12-31", (-110000, -101852, -8148)), ("2027-01-01", (-110000, -100000, -10000))):
			goc, tk = _ban(ngay)
			_ghi(goc)
			tra = make_return_doc("Sales Invoice", goc.name)
			tra.set_posting_time = 1
			tra.posting_date = tra.due_date = "2027-01-05"
			tra.flags.ignore_permissions = True
			tra.insert(ignore_permissions=True)
			nen._DA_TAO.append((tra.doctype, tra.name))
			kq = _so(_ghi(tra), tk)
			dung("trả hàng của tờ %s: %s" % (ngay, kq), all(abs(a - b) <= 1 for a, b in zip(kq, mong)))


@ca("v1020 sổ cái: hợp đồng giá chưa thuế, từ 01/01 cộng 10%")
def _chua_thue():
	with _han():
		hd, tk = _ban("2027-01-01", (1000000,), (8,), gom=0)
		la("131, 5111, 33311", _so(_ghi(hd), tk), (1100000, 1000000, 100000))


@ca("v1020 sổ cái: hàng tặng từ 01/01 ghi thuế 10% đúng hai tài khoản")
def _tang():
	from vagabond import hang_tang
	with _han():
		hd, tk = _ban("2027-01-01", (110000,), (8,), tang=True)
		hang_tang._ghi_duyet(hd, "Ca kiểm thuế 10% trong điểm lưu")
		hd.reload()
		_ghi(hd)
		la("Nợ chi phí, Có thuế", (sum(d.debit - d.credit for d in _gl(hd) if d.account == hd.vgb_tang_tk_vat),
			sum(d.credit - d.debit for d in _gl(hd) if d.account == tk)), (10000, 10000))


@ca("v1020 phiếu đặt: thuế theo ngày giao, tổng giữ nguyên; hoá đơn lập từ phiếu theo ngày bán")
def _phieu_dat():
	from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice
	with _han():
		mau, tk = _ban("2026-12-31")
		def dat(giao):
			so = frappe.new_doc("Sales Order")
			so.update({"company": mau.company, "customer": mau.customer, "order_type": "Sales", "transaction_date": "2026-12-20",
				"delivery_date": giao, "currency": "VND", "conversion_rate": 1, "ignore_pricing_rule": 1})
			i = mau.items[0]
			so.append("items", {"item_code": i.item_code, "qty": 1, "rate": 110000, "price_list_rate": 110000,
				"delivery_date": giao, "warehouse": i.warehouse, "item_tax_template": i.item_tax_template})
			so.append("taxes", {"charge_type": "On Net Total", "account_head": tk, "rate": 8, "description": "VAT 8%", "included_in_print_rate": 1})
			so.flags.ignore_permissions = True
			so.insert(ignore_permissions=True)
			nen._DA_TAO.append((so.doctype, so.name))
			so.submit()
			return so
		la("giao 31/12", [dat("2026-12-31").get(k) for k in ("grand_total", "vgb_thue_10")], [110000, 0])
		so = dat("2027-01-02")
		la("giao 02/01", (so.grand_total, so.vgb_thue_10, round(so.total_taxes_and_charges)), (110000, 1, 10000))
		for ngay, mong in (("2027-01-02", 10000), ("2026-12-31", 8148)):
			si = make_sales_invoice(so.name, ignore_permissions=True)
			si.update_stock = 0
			_doi_ngay_moi(si, ngay)
			la("hoá đơn ngày %s" % ngay, (si.grand_total, si.total_taxes_and_charges), (110000, mong))


def _doi_ngay_moi(si, ngay):
	si.set_posting_time = 1
	si.posting_date = si.due_date = ngay
	si.payment_schedule = []
	si.flags.ignore_permissions = True
	si.insert(ignore_permissions=True)
	nen._DA_TAO.append((si.doctype, si.name))


@ca("v1020 gói gửi m-invoice từ tờ thật: tiền, mức thuế và ký hiệu khớp chứng từ")
def _goi():
	from vagabond.minvoice_an_toan import chuan_goi
	def goi(hd):
		g = {"data": [{"inv_invoiceSeries": "1C26MPV", "inv_invoiceIssuedDate": str(hd.posting_date),
			"details": [{"data": [{"inv_itemCode": d.item_code, "inv_quantity": d.qty} for d in hd.items]}]}]}
		d = chuan_goi(hd, g)["data"][0]
		return d["inv_invoiceSeries"], d["details"][0]["data"][0]["ma_thue"], d["inv_vatAmount"], d["inv_TotalAmount"]
	with _han():
		cu = _ghi(_ban("2026-12-31")[0])
		la("tờ 31/12", goi(cu), ("1C26MPV", 8, 8148, 110000))
		cu.vgb_hddt_ngay_xuat = "2027-01-01"
		la("tờ 31/12 kéo ngày lập sang 01/01", goi(cu), ("1C27MPV", 8, 8148, 110000))
		la("tờ 01/01", goi(_ghi(_ban("2027-01-01")[0])), ("1C27MPV", 10, 10000, 110000))


@ca("v1020 Cài đặt: lưu hạn mới có vết, không lùi trước 31/12/2026")
def _cai_dat():
	with nen.singles_rieng("Vagabond Settings"), patch.object(tb, "han_8", nen.HAN_8_THAT):
		tb.luu_han_8("2027-06-30")
		la("đọc lại", nen_han(), datetime.date(2027, 6, 30))
		for hong in ("2026-11-30", ""):
			try:
				tb.luu_han_8(hong)
			except frappe.ValidationError:
				continue
			dung("phải chặn ngày %r" % hong, False)
		la("vẫn giữ hạn cũ", nen_han(), datetime.date(2027, 6, 30))


def nen_han():
	return nen.HAN_8_THAT()


@ca("v1020 bản vá: kịch bản phát hành lạ không bị ghi đè và không làm ngã lượt cập nhật")
def _ban_va():
	from vagabond import minvoice_kich_ban as kb
	from vagabond.patches import minvoice_v1020
	ten = kb.TEN_PHAT_HANH
	co = {t: frappe.db.get_value("Server Script", t, "script") for t in (kb.TEN_NAP, kb.TEN_PHAT_HANH)}
	dung("bench có đủ hai kịch bản", all(co.values()))
	chu_la = "# kich ban la\npass"
	frappe.db.set_value("Server Script", ten, "script", chu_la)
	frappe.clear_document_cache("Server Script", ten)
	minvoice_v1020.execute()
	dung("giữ nguyên bản lạ", frappe.db.get_value("Server Script", ten, "script") == chu_la)


@ca("v1122 bản vá: kịch bản nạp đang chạy trên site được thay bằng bản không hỏi Pancake về đơn VGB; chạy lại không đổi; kịch bản lạ giữ nguyên; không đụng hoá đơn")
def _ban_va_nap():
	from vagabond import minvoice_kich_ban as kb
	from vagabond.khung.kiem_thu.thu_minvoice_227 import ban_nap_v454
	from vagabond.patches import minvoice_v1122

	def doc():
		return frappe.db.get_value("Server Script", kb.TEN_NAP, "script")

	def dat(ma):
		frappe.db.set_value("Server Script", kb.TEN_NAP, "script", ma)
		frappe.clear_document_cache("Server Script", kb.TEN_NAP)
	truoc = frappe.db.sql("select count(*), max(modified) from `tabSales Invoice`")
	dat(ban_nap_v454())
	for lan in (1, 2):
		minvoice_v1122.execute()
		dung("lượt %d ra bản mới" % lan, doc() == kb.ban_moi("nap"))
	dat("# kich ban la\npass")
	minvoice_v1122.execute()
	la("giữ nguyên bản lạ", doc(), "# kich ban la\npass")
	la("không đụng hoá đơn", frappe.db.sql("select count(*), max(modified) from `tabSales Invoice`"), truoc)
