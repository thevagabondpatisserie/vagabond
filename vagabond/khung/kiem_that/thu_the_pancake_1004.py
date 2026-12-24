# -*- coding: utf-8 -*-
"""v1007: đơn Pancake cà thẻ có mã chuẩn chi, miễn phí giao, đi trọn từ nhịp đồng bộ tới sổ cái.

Chạy ĐÚNG hàm đồng bộ và cửa ghi sổ trên một hoá đơn thử; đơn Pancake là dữ liệu giả của ca."""

from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import ban_hang, the_pancake
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl, _hoa_don


def _dong_bo(hd, don):
	with patch.object(frappe.local, "vgb_dong_bo", True, create=True):
		kq = ban_hang._upsert_hoa_don(don, hd.posting_date, hd.company, hd.customer)
	# Chỉ chốt tên tờ: nhãn "tao_moi" hay "cap_nhat" có sẵn trên main trả sai khi tờ chưa có phương thức.
	la("cập nhật đúng tờ", kq[1], hd.name)
	hd.reload()


@ca("v1007 site: đơn Pancake cà thẻ có mcc tự đủ phương thức, miễn phí giao không cộng phí, sổ cái đúng số")
def _():
	hd = _hoa_don(False)
	ma = "Z" + frappe.generate_hash(length=4).upper() + "7"
	hd.custom_pancake_id = "THU1004-" + frappe.generate_hash(length=10)
	hd.custom_pancake_display_id = "THU1004"
	hd.custom_nguon = "Pancake"
	with patch.object(frappe.local, "vgb_dong_bo", True, create=True):
		hd.save(ignore_permissions=True)
	hd.reload()
	if not frappe.db.exists("Mode of Payment", the_pancake.PT_THE):
		frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": the_pancake.PT_THE, "type": "Bank"}).insert(ignore_permissions=True)
	don = {"id": hd.custom_pancake_id, "display_id": "THU1004", "note": "khách tự lấy, mcc %s" % ma,
		"items": [{"quantity": 1, "variation_info": {"display_id": hd.items[0].item_code, "retail_price": 990000}}],
		"total_price": 990000, "total_discount": 99000, "total_price_after_sub_discount": 891000,
		"shipping_fee": 60000, "is_free_shipping": True, "charged_by_card": 891000, "cod": 0,
		"payment_purchase_histories": []}

	_dong_bo(hd, dict(don, note="khách tự lấy"))
	dung("chưa có mã thì vẫn chờ người chọn", not hd.vgb_pt_thanh_toan)
	la("tổng bằng số khách trả bên Pancake", flt(hd.grand_total), 891000.0)

	_dong_bo(hd, don)
	la("phương thức, mã, máy điền", (hd.vgb_pt_thanh_toan, hd.vgb_ma_tham_chieu, hd.vgb_pt_do_may), (the_pancake.PT_THE, ma, 1))

	_dong_bo(hd, dict(don, charged_by_card=0, transfer_money=891000))
	la("đổi sang chuyển khoản thì không còn mã thẻ", (hd.vgb_pt_thanh_toan, hd.vgb_ma_tham_chieu or ""), ("Chuyển khoản", ""))

	_dong_bo(hd, don)
	ban_hang._chuan_bi_ghi_so(hd)
	hd.flags.ignore_permissions = True
	hd.submit()
	gl = [r for r in _gl(hd) if not r.is_cancelled]
	la("Nợ phải thu khách đúng số khách trả", sum(flt(r.debit) for r in gl if r.account == hd.debit_to and r.party == hd.customer), 891000.0)
	la("Nợ bằng Có", round(sum(flt(r.debit) for r in gl), 2), round(sum(flt(r.credit) for r in gl), 2))
	thue = {t.account_head for t in hd.taxes}
	dt = sum(flt(r.credit) - flt(r.debit) for r in gl if r.account in {i.income_account for i in hd.items})
	vat = sum(flt(r.credit) - flt(r.debit) for r in gl if r.account in thue)
	la("doanh thu cộng thuế bằng số khách trả", round(dt + vat), 891000)
