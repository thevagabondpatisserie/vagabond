# -*- coding: utf-8 -*-
"""v930 chạy THẬT: món Hàng cân (trái cây theo thùng nặng khác nhau) chỉ theo kí.

Trên ERPNext thật, với một món giả kho Gram, khai Kg = 1000, Thùng = 18000:
1. Tích Hàng cân thì đơn vị mua mặc định đang là Thùng tự về Kg (kiem_mon).
2. Đơn mua ghi Thùng: ERPNext lưu không được, câu báo "Hàng cân phải ghi theo kí".
   Ghi Kg: lưu được.
3. Phiếu nhập ghi Thùng: không lưu được. Ghi 16,4 Kg: ghi sổ, sổ kho tăng đúng
   16.400 Gram (không phải 18.000 như một thùng khai sẵn).
4. Hoá đơn mua ghi Thùng: lưu nháp được (máy đọc hoá đơn điện tử vẫn đổ về được),
   ghi sổ thì bị chặn.
5. Phiếu trả hàng không bị soi (giữ đơn vị chứng từ gốc).

Dữ liệu giả, mọi chứng từ dựng trong điểm lưu và tự huỷ khi ca xong; ca không đọc
hay sửa chứng từ thật nào ngoài danh mục nền (nhà cung cấp, kho, nhóm món).
"""

import frappe
from frappe.utils import flt, today

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

MA = "NVLT-KIEM-930"


def _dvt(ten):
	if not frappe.db.exists("UOM", ten):
		frappe.get_doc({"doctype": "UOM", "uom_name": ten, "must_be_whole_number": 0}).insert(ignore_permissions=True)
	return ten


def _mon():
	for t in ("Gram", "Kg", "Thùng"):
		_dvt(t)
	d = frappe.get_doc({
		"doctype": "Item", "item_code": MA, "item_name": "Trái cây thử 930",
		"item_group": nen._mot("Item Group", {"is_group": 0}), "stock_uom": "Gram",
		"is_stock_item": 1, "is_purchase_item": 1, "purchase_uom": "Thùng",
		"uoms": [{"uom": "Gram", "conversion_factor": 1}, {"uom": "Kg", "conversion_factor": 1000},
			{"uom": "Thùng", "conversion_factor": 18000}],
		"vgb_hang_can": 1,
	})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _dong(dvt, sl, cf, kho, gia):
	return {"item_code": MA, "qty": sl, "uom": dvt, "stock_uom": "Gram", "conversion_factor": cf,
		"rate": gia, "warehouse": kho, "schedule_date": today()}


def _chung_tu(dt, dvt, sl, cf, gia, **kw):
	cty = nen.cong_ty()
	d = frappe.new_doc(dt)
	d.company = cty
	d.supplier = nen.mot_nha_cung_cap()
	if dt == "Purchase Order":
		d.transaction_date = today()
		d.schedule_date = today()
	else:
		d.posting_date = today()
	for k, v in kw.items():
		d.set(k, v)
	d.append("items", _dong(dvt, sl, cf, nen.mot_kho(cty), gia))
	return d


def _bi_chan(ham):
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.clear_messages()
		return nen.cau_loi(e)
	return ""


@ca("v930 hàng cân: tích dấu thì đơn vị mua về Kg; đơn mua, phiếu nhập Thùng bị chặn, Kg đi qua và sổ kho đúng số kí cân")
def _don_phieu():
	m = _mon()
	la("đơn vị mua mặc định tự về Kg", frappe.db.get_value("Item", MA, "purchase_uom"), "Kg")
	dung("có ô Hàng cân trên Món", m.get("vgb_hang_can") == 1)

	po = _chung_tu("Purchase Order", "Thùng", 1, 18000, 450000)
	c = _bi_chan(lambda: po.insert(ignore_permissions=True))
	dung("đơn mua Thùng bị chặn đúng câu (%s)" % c[:120], "hàng cân" in c.lower() and "Dòng 1" in c)

	po = _chung_tu("Purchase Order", "Kg", 18, 1000, 25000)
	po.insert(ignore_permissions=True)
	_DA_TAO.append((po.doctype, po.name))
	la("đơn mua Kg lưu được", po.items[0].uom, "Kg")

	pr = _chung_tu("Purchase Receipt", "Thùng", 1, 18000, 450000)
	c = _bi_chan(lambda: pr.insert(ignore_permissions=True))
	dung("phiếu nhập Thùng bị chặn (%s)" % c[:120], "hàng cân" in c.lower() and "Cân hàng" in c)

	pr = _chung_tu("Purchase Receipt", "Kg", 16.4, 1000, 25000)
	pr.insert(ignore_permissions=True)
	_DA_TAO.append((pr.doctype, pr.name))
	pr.submit()
	sle = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": pr.name, "is_cancelled": 0},
		fields=["actual_qty", "item_code"])
	la("sổ kho tăng đúng 16.400 Gram đã cân", [(x.item_code, flt(x.actual_qty)) for x in sle], [(MA, 16400.0)])


@ca("v930 hàng cân: hoá đơn mua ghi Thùng lưu nháp được, ghi sổ bị chặn; phiếu trả hàng không bị soi")
def _hoa_don():
	_mon()
	pi = _chung_tu("Purchase Invoice", "Thùng", 1, 18000, 450000, update_stock=0)
	pi.insert(ignore_permissions=True)
	_DA_TAO.append((pi.doctype, pi.name))
	dung("hoá đơn Thùng lưu nháp được", bool(pi.name))
	c = _bi_chan(lambda: pi.submit())
	dung("ghi sổ hoá đơn Thùng bị chặn, nhắc xuất lại theo kí (%s)" % c[:160], "hàng cân" in c.lower() and "theo kí" in c)
	la("hoá đơn vẫn nháp", frappe.db.get_value("Purchase Invoice", pi.name, "docstatus"), 0)

	from vagabond import hang_can

	tra = _chung_tu("Purchase Receipt", "Thùng", -1, 18000, 450000, is_return=1)
	la("phiếu trả hàng Thùng không bị hàng cân soi", _bi_chan(lambda: hang_can.kiem(tra)), "")
