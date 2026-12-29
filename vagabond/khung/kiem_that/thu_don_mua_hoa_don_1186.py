"""v1186, trên ERPNext thật: đơn mua, phiếu nhập, hoá đơn nối qua phiếu nhập. Mọi chứng từ do ca tự dựng."""

import frappe
from frappe.utils import flt, today

from vagabond import doi_chieu_mua as dc, don_mua_hoa_don as dh, mua_hang
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _phieu
from vagabond.khung.kiem_that.thu_tach_dong_1012 import _mon


def _don_va_phieu():
	ct = nen.cong_ty()
	kho = nen.mot_kho(ct)
	mon = [_mon().name, _mon().name]
	po = frappe.get_doc({"doctype": "Purchase Order", "supplier": nen.mot_nha_cung_cap(), "company": ct, "transaction_date": today(),
		"schedule_date": today(), "currency": "VND", "conversion_rate": 1, "ignore_pricing_rule": 1,
		"items": [{"item_code": m, "qty": sl, "rate": gia, "warehouse": kho, "schedule_date": today()} for m, sl, gia in zip(mon, (10, 5), (1000, 2000))]})
	po.flags.ignore_permissions = True
	_luu(po)
	po.submit()
	pr = frappe.new_doc("Purchase Receipt")
	pr.update({"company": ct, "supplier": po.supplier, "posting_date": today()})
	for d in po.items:
		pr.append("items", {"item_code": d.item_code, "qty": d.qty, "rate": d.rate, "warehouse": kho, "purchase_order": po.name, "purchase_order_item": d.name})
	_luu(pr)
	pr.submit()
	return po, pr


def _hoa_don(pr, dong):
	"""Hoá đơn nháp cho các dòng phiếu nhập, nối bằng đúng nút Nối phiếu của màn Đối chiếu mua. Giá rẻ hơn giá đặt."""
	hd = _phieu([(d.item_name, d.qty, flt(d.rate) - 100) for d in dong], dong[0].item_code, pr.supplier)
	for r, d in zip(hd.items, dong):
		r.update({"item_code": d.item_code, "uom": d.uom, "conversion_factor": d.conversion_factor, "warehouse": d.warehouse})
	_luu(hd)
	dc.noi_phieu(hd.name, [pr.name], 0)
	hd.reload()
	la("nối xong vẫn là nháp", hd.docstatus, 0)
	la("nối đúng dòng phiếu nhập", [r.pr_detail for r in hd.items], [d.name for d in dong])
	la("dòng hoá đơn không mang mã đơn mua", [r.purchase_order or "" for r in hd.items], [""] * len(dong))
	return hd


def _ghi(hd):
	hd.flags.ignore_permissions = True
	hd.submit()


@ca("v1186 thật: hoá đơn nối qua phiếu nhập thì đơn mua thấy hoá đơn, đủ hai tờ thì Xong; huỷ tờ thì quay lại chờ hoá đơn; đơn mua không bị sửa")
def _mot_vong():
	po, pr = _don_va_phieu()
	truoc = frappe.db.get_value("Purchase Order", po.name, ["modified", "per_billed", "status"])
	x = mua_hang.xem_po(po.name)
	la("chưa có hoá đơn", (x["nhom"], x["hoa_don"], x["hoa_don_nhap"], x["da_hoa_don"]), ("cho_hoa_don", [], [], 0.0))
	mot = _hoa_don(pr, [pr.items[0]])
	x = mua_hang.xem_po(po.name)
	la("nháp", (x["nhom"], x["hoa_don"], x["hoa_don_nhap"], x["da_hoa_don"]), ("cho_hoa_don", [], [mot.name], 0.0))
	_ghi(mot)
	x = mua_hang.xem_po(po.name)
	la("một nửa tiền", (x["nhom"], x["hoa_don"], x["hoa_don_nhap"], x["da_hoa_don"]), ("cho_hoa_don", [mot.name], [], 50.0))
	hai = _hoa_don(pr, [pr.items[1]])
	_ghi(hai)
	x = mua_hang.xem_po(po.name)
	la("đủ hai tờ, giá rẻ hơn vẫn là đủ", (x["nhom"], x["hoa_don"], x["da_hoa_don"]), ("xong", sorted([mot.name, hai.name]), 100.0))
	la("danh sách cùng nhóm", [d["nhom"] for d in mua_hang.ds_po(60, po.name)["don"]], ["xong"])
	la("đơn mua đứng yên", frappe.db.get_value("Purchase Order", po.name, ["modified", "per_billed", "status"]), truoc)
	dung("sổ cái hoá đơn cân", abs(sum(flt(g.debit) - flt(g.credit) for g in nen.so_cai_cua(hai))) < 0.01)
	hai.reload()
	hai.flags.ignore_permissions = True
	hai.cancel()
	x = mua_hang.xem_po(po.name)
	la("huỷ một tờ", (x["nhom"], x["hoa_don"], x["da_hoa_don"]), ("cho_hoa_don", [mot.name], 50.0))


@ca("v1186 thật: hoá đơn mang thẳng mã đơn mua chỉ đếm một lần; tờ đã bỏ không đếm")
def _duong_thang():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_invoice

	po, _pr = _don_va_phieu()
	hd = make_purchase_invoice(po.name)
	hd.update({"bill_no": "KT1186-" + nen.chu_thu(8), "bill_date": today(), "posting_date": today()})
	hd.flags.ignore_permissions = True
	_luu(hd)
	la("nháp đi đường thẳng", dh.doc([po.name])[po.name], {"phan_tram": 0.0, "hoa_don": [], "hoa_don_nhap": [hd.name]})
	frappe.db.set_value("Purchase Invoice", hd.name, "vgb_huy", 1, update_modified=False)
	la("tờ đã bỏ", dh.doc([po.name])[po.name], {"phan_tram": 0.0, "hoa_don": [], "hoa_don_nhap": []})


@ca("v1186 thật: trả trước theo đơn mua: hoá đơn nháp và hoá đơn một phần vẫn lập được, đủ hoá đơn ghi sổ thì chặn, huỷ hoá đơn thì mở lại")
def _chan_tra_truoc():
	from vagabond import tra_truoc as tr

	po, pr = _don_va_phieu()

	def xem():
		mot = tr.chi_tiet_don(po.name)
		so = frappe.db.count("Payment Entry")
		loi = ""
		try:
			tr.tao_phieu(po.name, 1000, "", "")
		except frappe.ValidationError as e:
			loi = nen.cau_loi(e)
		la("không sinh phiếu chi nào", frappe.db.count("Payment Entry"), so)
		return mot["lap_duoc"], bool(mot["nhac_hd"]), "toàn bộ giá trị" in loi, "nguồn tiền" in loi
	MO, MO_NHAC, KHOA = (1, False, False, True), (1, True, False, True), (0, False, True, False)
	la("chưa có hoá đơn", xem(), MO)
	mot = _hoa_don(pr, [pr.items[0]])
	la("hoá đơn nháp", xem(), MO_NHAC)
	_ghi(mot)
	la("mới một phần", xem(), MO_NHAC)
	hai = _hoa_don(pr, [pr.items[1]])
	_ghi(hai)
	la("đủ hoá đơn", xem(), KHOA)
	hai.reload()
	hai.flags.ignore_permissions = True
	hai.cancel()
	la("huỷ một tờ", xem(), MO_NHAC)


@ca("v1186 thật: phiếu nhập đã xác nhận lại quy cách 500 thành 1.000: hoá đơn 9 trên 18 hộp là 50% và vẫn trả trước được, đủ 18 hộp mới chặn")
def _quy_cach_da_sua():
	from vagabond import tra_truoc as tr
	from vagabond.khung.kiem_that import quy_cach_252 as qc

	pr, sr = qc._nen(co_don=True)
	don = pr.items[0].purchase_order
	qc._xac_nhan(pr, sr)
	xem = lambda: (dh.doc([don])[don]["phan_tram"], tr.chi_tiet_don(don)["lap_duoc"])
	mot = qc._pi(pr, qty=9)
	mot.submit()
	la("hoá đơn mang hệ số mới", mot.items[0].stock_qty, 9000)
	la("mới một nửa", xem(), (50.0, 1))
	qc._pi(pr, qty=9).submit()
	la("đủ 18 hộp", xem(), (100.0, 0))


# Ca quy cách bật theo dõi lô trong Stock Settings: mọi ca của tệp dùng Cài đặt riêng, khung so dòng thật ngay sau từng ca.
nen.cai_dat_rieng_cho_tep(__name__, "Stock Settings")
