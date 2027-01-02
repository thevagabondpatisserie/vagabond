# -*- coding: utf-8 -*-
"""v1145 chạy THẬT: nhớ link sản phẩm theo nhà cung cấp và khối đặt hàng trong chi tiết đơn mua.

Nhà cung cấp, món, kho, người dùng đều do ca tự tạo; bản ghi thật không đụng.
"""
import frappe
from frappe.utils import add_days, today

from vagabond import dat_san as ds, mua_hang
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_gom_theo_kho_1142 import _dung
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu

SP = "https://shopee.vn/Bot-mau-i.111.222"


def _po(w):
	han = add_days(today(), 1)
	po = _luu(frappe.get_doc({"doctype": "Purchase Order", "supplier": w.ncc, "company": w.ct, "transaction_date": today(), "schedule_date": han,
		"items": [{"item_code": m, "qty": s, "rate": 1000, "warehouse": k, "schedule_date": han} for m, s, k in ((w.a, 1, w.k1), (w.a, 1, w.k1), (w.b, 3, w.k2))]}))
	po.submit()
	return po


def _nem(viec):
	try:
		viec()
	except Exception as e:
		return str(e)
	return ""


@ca("v1145 thật: dán link rồi mở đơn thấy link, chia đúng kho, gộp dòng trùng; sửa link không ra bản ghi thứ hai; nhà khác không thấy")
def _khoi():
	w = _dung()
	po = _po(w)
	la("nhà thường, chưa có link: không hiện khối", mua_hang.xem_po(po.name)["dat_san"], None)
	ds.luu_link(w.ncc, w.a, SP + "?x=1", "gói 1 kg")
	r = mua_hang.xem_po(po.name)["dat_san"]
	nen._DA_TAO.extend((ds.DT, t) for t in frappe.get_all(ds.DT, filters={"ncc": w.ncc}, pluck="name"))
	la("hai kho, số và link", sorted((m["ma"], m["sl"], m["so_dong"], m["link"], m["loai"]) for n in r["nhom"] for m in n["mon"]),
		sorted([(w.a, 2.0, 2, SP, "gói 1 kg"), (w.b, 3.0, 1, "", "")]))
	la("hai nhóm kho", len(r["nhom"]), 2)
	la("tên công ty trên hoá đơn", r["hoa_don"]["ten"], frappe.db.get_value("Company", w.ct, "company_name"))
	ds.luu_link(w.ncc, w.a, "https://vn.shp.ee/AbC", "")
	la("một bản ghi, giữ link mới", frappe.get_all(ds.DT, filters={"ncc": w.ncc, "mon": w.a}, fields=["link", "loai"]), [{"link": "https://vn.shp.ee/AbC", "loai": ""}])
	ds.luu_link(w.ncc, w.a, "", "")
	la("bỏ link thì khối ẩn lại", mua_hang.xem_po(po.name)["dat_san"], None)
	if frappe.db.has_column("Supplier", "kenh_dat_hang_mac_dinh"):
		frappe.db.set_value("Supplier", w.ncc, "kenh_dat_hang_mac_dinh", ds.KENH_APP)
		dung("nhà đặt qua ứng dụng: hiện dù chưa có link", mua_hang.xem_po(po.name)["dat_san"])
	la("không đổi nhà mặc định ở Gom", frappe.db.count("Item Supplier", {"parent": ["in", [w.a, w.b]]}), 0)
	po.reload()
	po.update_status("Closed")
	la("đơn đã đóng không hiện", mua_hang.xem_po(po.name)["dat_san"], None)


@ca("v1145 thật: người không thuộc Thu mua không lưu được link; mã món không có thật bị từ chối; không ghi gì")
def _quyen():
	w = _dung()
	u = _luu(frappe.get_doc({"doctype": "User", "email": "kt1145-%s@example.com" % frappe.generate_hash(length=8), "first_name": "KT1145", "send_welcome_email": 0,
		"roles": [{"role": "Sales User"}]})).name
	frappe.set_user(u)
	try:
		loi = _nem(lambda: ds.luu_link(w.ncc, w.a, SP))
	finally:
		frappe.set_user("Administrator")
	dung("chặn vì quyền: " + loi, "không có quyền" in loi)
	dung("mã món ma", "Không tìm thấy" in _nem(lambda: ds.luu_link(w.ncc, "KT1145-KHONG-CO", SP)))
	dung("link hỏng", _nem(lambda: ds.luu_link(w.ncc, w.a, "javascript:alert(1)")))
	la("không ghi gì", frappe.db.count(ds.DT, {"ncc": w.ncc}), 0)
