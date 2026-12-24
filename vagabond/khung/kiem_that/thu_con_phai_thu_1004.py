# -*- coding: utf-8 -*-
"""v1010: khách cọc trước thì nhân viên giao hàng thu đúng phần còn lại, trên ERPNext thật.

Đơn Pancake là dữ liệu giả của ca (không gọi mạng), ngày giao mười năm sau nên không đụng vận đơn thật."""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import van_don
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la
from vagabond.khung.kiem_that.thu_dong_bo_237 import dong_bo
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don
from vagabond.khung.kiem_that.thu_the_pancake_1004 import _dong_bo


@ca("v1010 site: khách cọc chuyển khoản, Vận đơn và Đối soát COD ghi đúng phần còn lại trước và sau khi có hoá đơn")
def _():
	# Bench mới dựng chưa chắc có danh mục này; thiếu thì máy không biết đây không phải tiền mặt.
	if not frappe.db.exists("Mode of Payment", "Chuyển khoản"):
		mp = frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": "Chuyển khoản", "type": "Bank"})
		mp.insert(ignore_permissions=True)
		_DA_TAO.append((mp.doctype, mp.name))
	la("loại phương thức", van_don._pt_thu_tien_mat("Chuyển khoản"), False)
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

	# Khách trả online đủ trên đơn web mà lần ghi sang Pancake hỏng: Pancake vẫn mang khoản cọc cũ.
	dw = frappe.new_doc("Vagabond Don Web")
	dw.update({"trang_thai": "Dang gui", "pancake_id": pid, "pancake_display_id": pid})
	dw.flags.ignore_permissions = dw.flags.ignore_mandatory = True
	dw.insert(ignore_permissions=True)
	_DA_TAO.append((dw.doctype, dw.name))
	frappe.db.set_value(dw.doctype, dw.name, {"vgb_tt_da_thu": tong, "vgb_tt_trang_thai": "Da thu", "vgb_tt_pancake": "loi"})
	frappe.db.set_value("Van Don", ten, "trang_thai", "Chờ giao")
	la("nhịp có khoản online không lỗi", dong_bo(v, don, [don])["loi"], [])
	la("khách đã trả online đủ: không thu lần hai", thu(), 0.0)
	frappe.db.set_value(dw.doctype, dw.name, "trang_thai", "Da huy")
	la("nhịp sau khi huỷ đơn web không lỗi", dong_bo(v, don, [don])["loi"], [])
	la("đơn web đã huỷ không tính", thu(), float(tong - coc))
