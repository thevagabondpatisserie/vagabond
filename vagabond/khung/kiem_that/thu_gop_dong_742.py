# -*- coding: utf-8 -*-
"""v742 chạy THẬT: hoá đơn tách một mã hàng thành hai dòng, phiếu nhập một dòng.

Ca tầng khung `kiem_thu/thu_gop_dong_742` chạy `_noi` với bộ giả. Ca này đi
đúng đường của máy trên ERPNext thật:

1. Chốt hành vi lõi: hai dòng hoá đơn trỏ cùng một dòng Purchase Receipt thì
   ERPNext chặn khi lưu (TransactionBase.validate_with_previous_doc,
   "Duplicate row {0} with same {1}"). Đây là cái làm Thu mua kẹt.
2. `doi_chieu_mua._noi` gộp hai dòng cùng mã, cùng giá thành một dòng, lưu
   lặp, ghi sổ, rồi đối chiếu sổ cái tới từng đồng: phải trả người bán đúng
   tổng hai dòng gốc, Nợ hàng mua chưa có hoá đơn đúng phần tiền hàng, phiếu
   nhập ghi nhận đủ tiền hoá đơn.

Dữ liệu giả, mọi chứng từ dựng trong điểm lưu và tự huỷ khi ca xong; ca không
đọc hay sửa chứng từ thật nào ngoài danh mục (món, kho, nhà cung cấp).

SỐ LIỆU (giả cùng dạng ca thật): 3 + 7 đơn vị x 504.761,91. Máy ghi 1.514.286
+ 3.533.333 = 5.047.619. Phiếu nhập 10 đơn vị x 504.762.
"""

import frappe
from frappe.utils import flt

from vagabond import doi_chieu_mua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _ghi_so, _luu, _nguon, _phieu

GIA = 504761.91
TONG = 1514286 + 3533333


def _hoa_don_hai_dong(p):
	d = p.items[0]
	g = _nguon([
		{"ten": "Cà phê thử 742 loại A", "sluong": 3, "dgia": GIA, "thtien": 1514286, "dvtinh": d.uom},
		{"ten": "Cà phê thử 742 loại B", "sluong": 7, "dgia": GIA, "thtien": 3533333, "dvtinh": d.uom},
	], 0, TONG)
	hd = _phieu([("Cà phê thử 742 loại A", 3, GIA), ("Cà phê thử 742 loại B", 7, GIA)],
		d.item_code, p.supplier)
	for x in hd.items:
		x.uom = d.uom
		x.conversion_factor = d.conversion_factor
		x.warehouse = d.warehouse
	hd.custom_minvoice_id = g.name
	_luu(hd)
	hd.reload()
	return hd


@ca("v742: ERPNext thật chặn hai dòng hoá đơn cùng một dòng phiếu nhập")
def _loi_cot():
	p = nen.phieu_nhap_ao(10, 504762)
	hd = _hoa_don_hai_dong(p)
	la("trước khi nối: hai dòng", len(hd.items), 2)
	for x in hd.items:
		x.purchase_receipt = p.name
		x.pr_detail = p.items[0].name
	bi_chan = ""
	try:
		hd.save(ignore_permissions=True)
	except frappe.ValidationError as e:
		bi_chan = str(e)
	frappe.clear_messages()
	dung("lõi chặn đúng câu Purchase Receipt Item (%s)" % bi_chan[:120],
		doi_chieu_mua.la_loi_trung_dong(bi_chan))


@ca("v742: gộp 3 + 7 cùng giá thành một dòng 10, lưu lặp, ghi sổ, sổ cái đúng tổng")
def _gop_va_ghi_so():
	p = nen.phieu_nhap_ao(10, 504762)
	hd = _hoa_don_hai_dong(p)
	la("trước khi nối: tổng hai dòng", sum(flt(x.amount) for x in hd.items), TONG)
	kq = doi_chieu_mua._noi(hd, [p.name], True)
	la("nối một dòng", kq["da_noi"], 1)
	la("không lỗi", kq["loi"], [])
	la("báo đã gộp", len(kq["da_gop"]), 1)
	for lan in range(2):
		hd.save(ignore_permissions=True)
		hd.reload()
		la("lần lưu %d: một dòng 10" % (lan + 1), [flt(x.qty) for x in hd.items], [10])
		la("lần lưu %d: nối đúng dòng phiếu" % (lan + 1), [x.pr_detail for x in hd.items], [p.items[0].name])
		la("lần lưu %d: tiền hàng đúng tổng hai dòng gốc" % (lan + 1), flt(hd.net_total), TONG)
	dung("diễn giải giữ hai tên hàng", "loại A" in (hd.items[0].description or "")
		and "loại B" in (hd.items[0].description or ""))
	hd.flags.ignore_permissions = True
	_ghi_so(hd, TONG, 0)
	la("ghi sổ giữ tổng tuyệt đối", flt(hd.grand_total), TONG)
	gl = nen.so_cai_cua(hd)
	la("Có phải trả người bán đúng tổng", round(sum(flt(x.credit) - flt(x.debit)
		for x in gl if x.account == hd.credit_to), 2), TONG)
	# Dòng nối phiếu nhập Nợ tài khoản hàng mua chưa có hoá đơn của dòng.
	# Phiếu nhập ghi 504.762/đơn vị, hoá đơn 504.761,91: ERPNext có thể đẩy
	# phần lệch một đồng sang tài khoản chênh lệch, nên chốt trong một đồng.
	tk_hang = hd.items[0].expense_account
	no_hang = round(sum(flt(x.debit) - flt(x.credit) for x in gl if x.account == tk_hang), 2)
	dung("Nợ %s %s, cách tiền hàng %s không quá một đồng" % (tk_hang, no_hang, TONG),
		abs(no_hang - TONG) <= 1)
	p.reload()
	dung("phiếu nhập ghi nhận tiền hoá đơn", flt(p.items[0].billed_amt) > 0)
	la("không nhập kho lần hai", frappe.db.count("Stock Ledger Entry",
		{"voucher_type": hd.doctype, "voucher_no": hd.name}), 0)
