# -*- coding: utf-8 -*-
"""v1004: khách cọc trước thì nhân viên giao hàng thu đúng phần còn lại, trên ERPNext thật.

Đơn Pancake là dữ liệu giả của ca (không gọi mạng), ngày giao mười năm sau nên không đụng vận đơn thật."""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import van_don
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la
from vagabond.khung.kiem_that.thu_dong_bo_237 import dong_bo
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don
from vagabond.khung.kiem_that.thu_the_pancake_1004 import _dong_bo


@ca("v1004 site: khách cọc chuyển khoản, Vận đơn và Đối soát COD ghi đúng phần còn lại trước và sau khi có hoá đơn")
def _():
	hd = _hoa_don(False)
	pid = "KC" + frappe.generate_hash(length=10).upper()
	ngay, tong, coc = add_days(nowdate(), 3650), 990000, 300000
	don = {"id": pid, "display_id": pid, "status": 1, "note": "", "bill_full_name": "Khách kiểm 1004",
		"estimate_delivery_date": str(ngay) + "T08:00:00+07:00",
		"items": [{"quantity": 1, "variation_info": {"display_id": hd.items[0].item_code, "retail_price": tong}}],
		"total_price": tong, "total_price_after_sub_discount": tong, "prepaid": coc, "transfer_money": coc, "cod": tong - coc,
		"payment_purchase_histories": []}
	v = frappe._dict(pancake_id=pid, ngay_giao=ngay)
	la("tạo vận đơn", dong_bo(v, don, [don])["loi"], [])
	ten = frappe.db.get_value("Van Don", {"pancake_id": pid}, "name")
	_DA_TAO.append(("Van Don", ten))

	def thu():
		return flt(frappe.db.get_value("Van Don", ten, "tien_thu_ho"))
	la("chưa có hoá đơn", thu(), float(tong - coc))

	hd.custom_pancake_id = hd.custom_pancake_display_id = pid
	hd.custom_nguon = "Pancake"
	with patch.object(frappe.local, "vgb_dong_bo", True, create=True):
		hd.save(ignore_permissions=True)
	_dong_bo(hd, don)
	la("máy điền phương thức theo khoản cọc", (hd.vgb_pt_thanh_toan, hd.vgb_pt_do_may), ("Chuyển khoản", 1))
	frappe.db.set_value("Van Don", ten, "tien_thu_ho", 1)
	la("đồng bộ lại", dong_bo(v, don, [don])["loi"], [])
	la("có hoá đơn nháp", thu(), float(tong - coc))

	frappe.db.set_value("Van Don", ten, "trang_thai", "Đã giao")
	with patch.object(van_don, "_la_sales", lambda: True):
		d = [x for g in van_don.doi_soat_cod(ngay) for x in g["don"] if x["name"] == ten]
	la("Đối soát COD", [(x["cod"], x["coc"]) for x in d], [(float(tong - coc), 1)])
