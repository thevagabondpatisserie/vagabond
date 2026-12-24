# -*- coding: utf-8 -*-
"""v1010: quầy thu hộ đơn Sales lên tay trên Pancake, từ màn quầy tới sổ cái, trên ERPNext thật.

Đơn Pancake là dữ liệu giả của ca (không gọi mạng), quầy giả KT1004-... có ca mở thật. Ca chỉ đọc bản ghi
của quầy giả và mã đơn giả, không đụng khoản thu hay hoá đơn thật."""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, now_datetime, nowdate

from vagabond import ban_hang, ca_quay
from vagabond import thu_ho_pancake as P
from vagabond import thu_ho_quay as thq
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_dong_bo_237 import dong_bo
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl, _hoa_don
from vagabond.khung.kiem_that.thu_the_pancake_1004 import _dong_bo

PT_GIA = [{"ten": "Tiền mặt", "quay": 1, "online": 1, "tien_ve": "ngay"}]


def _chan(ten, ham, chu):
	try:
		ham()
	except frappe.ValidationError as e:
		dung("%s: %s" % (ten, e), chu in str(e))
	else:
		dung(ten + " phải bị chặn", False)


@ca("v1010 site: đơn Zalo trả tiền mặt tại quầy: ghi một lần, vào ca quầy, Vận đơn hết thu, hoá đơn Sales mang Tiền mặt và ghi sổ đúng")
def _():
	hd = _hoa_don(False)
	pid = "KT" + frappe.generate_hash(length=10).upper()
	quay = "KT1004-" + frappe.generate_hash(length=6).upper()
	hd.custom_pancake_id = hd.custom_pancake_display_id = pid
	hd.custom_nguon = "Pancake"
	with patch.object(frappe.local, "vgb_dong_bo", True, create=True):
		hd.save(ignore_permissions=True)
	hd.reload()
	tien = 990000
	don = {"id": pid, "status": 1, "note": "", "bill_full_name": "Khách kiểm 1004", "order_sources_name": "Zalo",
		"items": [{"quantity": 1, "variation_info": {"display_id": hd.items[0].item_code, "retail_price": tien}}],
		"total_price": tien, "total_price_after_sub_discount": tien, "prepaid": 0, "cod": tien, "payment_purchase_histories": []}
	_DA_TAO.append((thq.DT_PC, pid))
	with patch.object(thq, "_cac_diem", return_value=[{"ma": quay, "ten": "Quầy kiểm 1004"}]), \
		patch.object(thq, "_ds_pt", return_value=PT_GIA), patch.object(P, "_doc_don", return_value=don), \
		patch.object(ban_hang, "_loc_diem_ban", side_effect=lambda q: {"name": ["in", ["khong-co"]]}), \
		patch.object(ca_quay, "_co_quay", return_value=True):
		mo = ca_quay.mo_ca(quay, tien_le_dau_ca=0)
		_DA_TAO.append((ca_quay.CA, mo["ma"]))
		mo_luc = frappe.db.get_value(ca_quay.CA, mo["ma"], "mo_luc")
		_chan("số trên màn đã cũ", lambda: thq.thu("PC-" + pid, quay, "Tiền mặt", tien - 1000), "đã cũ")
		kq = khong_nem("quầy thu", lambda: thq.thu("PC-" + pid, quay, "Tiền mặt", tien))
		la("trả đúng số đã thu", (kq or {}).get("so"), float(tien))
		_chan("bấm lần hai", lambda: thq.thu("PC-" + pid, quay, "Tiền mặt", tien), "lần hai")
		la("một bản ghi, đúng số", [flt(x) for x in frappe.get_all(thq.DT_PC, filters={"pancake_id": pid}, pluck=thq.O_SO)], [float(tien)])

		def _ca():
			x = ca_quay._doanh_thu_he_thong(quay, mo_luc, now_datetime())
			return flt((x[0] if isinstance(x, tuple) else x or {}).get("Tiền mặt"))
		la("ca quầy cộng đúng một lần", _ca(), float(tien))
		khong_nem("gỡ khoản bấm nhầm", lambda: thq.huy("PC-" + pid, "bấm nhầm đơn"))
		la("gỡ xong ca quầy về 0", _ca(), 0.0)
		la("gỡ xong đơn về chưa thu", P.cho_hoa_don(pid, pid), None)
		khong_nem("thu lại", lambda: thq.thu("PC-" + pid, quay, "Tiền mặt", tien))
		la("thu lại chỉ còn một khoản", _ca(), float(tien))
	# Nhịp Vận đơn thật: đơn mới, rồi đơn đã có khi khách đặt thêm bánh sau lúc quầy thu.
	giao = dict(don, display_id=pid, estimate_delivery_date=str(add_days(nowdate(), 3650)) + "T08:00:00+07:00")
	vd = frappe._dict(pancake_id=pid, ngay_giao=add_days(nowdate(), 3650))
	la("nhịp tạo vận đơn không lỗi", dong_bo(vd, giao, [giao])["loi"], [])
	ten_vd = frappe.db.get_value("Van Don", {"pancake_id": pid}, "name")
	_DA_TAO.append(("Van Don", ten_vd))
	la("đơn mới: quầy thu đủ, nhân viên giao hàng không thu", flt(frappe.db.get_value("Van Don", ten_vd, "tien_thu_ho")), 0.0)
	giao.update(total_price=tien + 100000, total_price_after_sub_discount=tien + 100000, cod=tien + 100000)
	la("nhịp cập nhật không lỗi", dong_bo(vd, giao, [giao])["loi"], [])
	la("đơn tăng tiền: thu đúng phần thêm", flt(frappe.db.get_value("Van Don", ten_vd, "tien_thu_ho")), 100000.0)
	# Cọc tiền mặt Sales ghi tay từ trước: không bị coi là ghi lại khoản quầy thu.
	frappe.db.set_value(thq.DT_PC, pid, {thq.O_SO: tien - 200000, "tay_truoc": 200000})
	giao.update(total_price=tien, total_price_after_sub_discount=tien, prepaid=200000, cash=200000, cod=tien - 200000)
	la("nhịp có cọc không lỗi", dong_bo(vd, giao, [giao])["loi"], [])
	la("cọc ghi tay cộng khoản quầy thu là đủ", flt(frappe.db.get_value("Van Don", ten_vd, "tien_thu_ho")), 0.0)
	frappe.db.set_value(thq.DT_PC, pid, {thq.O_SO: tien, "tay_truoc": 0})
	la("đơn tăng tiền: hoá đơn không gán một cách trả cho cả tổng", P.cho_hoa_don(pid, pid, tien + 100000), ("", ""))
	d = frappe.get_doc(thq.DT_PC, pid)
	d.set(thq.O_SO, 1)
	_chan("sửa thẳng trên Desk", lambda: d.save(ignore_permissions=True), "Thu tại quầy")

	_dong_bo(hd, don)
	la("hoá đơn Sales mang cách quầy thu", (hd.vgb_pt_thanh_toan, hd.vgb_pt_do_may), ("Tiền mặt", 1))
	la("ca Sales nhận ra khoản quầy đã cầm", thq.cua_hoa_don([{"name": hd.name, "custom_pancake_id": pid}]), {hd.name: ("Tiền mặt", float(tien))})
	ban_hang._chuan_bi_ghi_so(hd)
	hd.flags.ignore_permissions = True
	cac_don = {"a": {"pancake_id": pid}, "b": {"pancake_id": "KHONG-CO"}}
	la("hoá đơn còn nháp: quầy vẫn thu được", thq._don_da_ghi_so(cac_don), set())
	hd.submit()
	la("hoá đơn đã ghi sổ: màn thu nhận ra theo mã Pancake", thq._don_da_ghi_so(cac_don), {"a"})
	gl = [r for r in _gl(hd) if not r.is_cancelled]
	la("Nợ bằng Có", round(sum(flt(r.debit) for r in gl), 2), round(sum(flt(r.credit) for r in gl), 2))
	la("Nợ phải thu khách đúng số quầy thu", sum(flt(r.debit) for r in gl if r.account == hd.debit_to and r.party == hd.customer), float(tien))
	with patch.object(thq, "_cac_diem", return_value=[{"ma": quay, "ten": "Quầy kiểm 1004"}]):
		_chan("đã ghi sổ thì không gỡ", lambda: thq.huy("PC-" + pid, "bấm nhầm đơn"), "kế toán")
	# Quầy thu một phần, phần còn lại kế toán ghi thu trong ERP mà Pancake chưa biết: theo số còn nợ trên sổ.
	frappe.db.set_value(thq.DT_PC, pid, {thq.O_SO: tien - 200000, "tong": tien - 200000, "tay_truoc": 0})
	giao.update(total_price=tien, total_price_after_sub_discount=tien, prepaid=0, cash=0, cod=tien)
	la("hoá đơn đúng tổng đơn", flt(hd.grand_total), float(tien))
	for no in (200000, 0):
		frappe.db.set_value("Sales Invoice", hd.name, "outstanding_amount", no)
		la("nhịp sau ghi sổ không lỗi", dong_bo(vd, giao, [giao])["loi"], [])
		la("sổ còn nợ %d" % no, flt(frappe.db.get_value("Van Don", ten_vd, "tien_thu_ho")), float(no))
