"""v1083 gộp mã bánh sỉ về mã bánh lẻ: ca tích hợp trên ERPNext thật.

Mã sỉ, mã lẻ, quán đều do ca tạo (tên giả). ap_gop chạy với gop và ds_khach của ca nên không đọc
hay ghi bản ghi thật. Chốt:
  - dòng Anh Xa Ma Si trỏ đúng mã lẻ và đang áp dụng;
  - giá quán trả gần nhất thành giá hợp đồng đã duyệt trên mã lẻ, quán trả giá đó (gia_cua_khach);
  - chạy lại không thêm dòng giá, không thêm phiếu hợp đồng;
  - mã sỉ còn đơn bán nháp không bị tắt, mã còn lại bị tắt;
  - câu SQL đọc hoá đơn, đơn mở chạy được trên bảng thật;
  - execute() của bản vá chạy thật không ngã, kể cả hai lần.
Savepoint của nen.py, không commit, không gửi tin (cờ vagabond_kiem_that).
"""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import banh_si as bs
from vagabond import gia_si as gs
from vagabond import gia_si_don as gsd
from vagabond import gop_ma_si as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _khach
from vagabond.patches import v1083_gop_ma_si as va


def _mon(tien_to):
	ma = "%s%s" % (tien_to, chu_thu(6).upper())
	nhom = frappe.db.get_value("Item Group", {"is_group": 0}, "name")
	it = frappe.get_doc({"doctype": "Item", "item_code": ma, "item_name": "Bánh thử " + ma, "item_group": nhom,
		"stock_uom": "Nos", "is_stock_item": 0, "is_sales_item": 1, "standard_rate": 45000})
	it.insert(ignore_permissions=True)
	_DA_TAO.append((it.doctype, it.name))
	return ma


@ca("v1083 bench: gộp mã sỉ của ca về mã lẻ, giá cũ thành giá hợp đồng đã duyệt, chạy lại không thêm, mã còn đơn nháp không tắt")
def _():
	si1, si2, le = _mon("BAWSZ"), _mon("BAWSZ"), _mon("BANUZ")
	gop = {si1: le, si2: le}
	kh = _khach("Quán sỉ kiểm 1083", 0).name
	# Đơn bán nháp còn mã si2: chưa được tắt.
	so = frappe.get_doc({"doctype": "Sales Order", "company": cong_ty(), "customer": kh, "transaction_date": today(),
		"delivery_date": add_days(today(), 2), "items": [{"item_code": si2, "qty": 1, "rate": 30000,
		"delivery_date": add_days(today(), 2)}]})
	so.insert(ignore_permissions=True)
	_DA_TAO.append((so.doctype, so.name))
	ls = [frappe._dict(khach=kh, item_code=si1, rate=31000, ngay=add_days(today(), -3), hoa_don="HD-THU-2"),
		frappe._dict(khach=kh, item_code=si2, rate=30000, ngay=add_days(today(), -9), hoa_don="HD-THU-1"),
		frappe._dict(khach="Khách lẻ Online", item_code=si1, rate=20000, ngay=today(), hoa_don="HD-THU-3")]
	so_hd_that = frappe.db.count(gs.DT_HD, {"khach": ["!=", kh]})
	with patch.object(g, "_lich_su", lambda ma, ds=None: ls):
		kq = g.ap_gop(gop, [kh])
		la("hai dòng ánh xạ", kq["anh_xa"], 2)
		la("ánh xạ đang áp dụng", sorted(frappe.get_all("Anh Xa Ma Si", filters={"ma_si": ["in", [si1, si2]]},
			fields=["ma_goc", "hoat_dong"], as_list=True)), [(le, 1), (le, 1)])
		la("một giá hợp đồng", kq["hop_dong"], 1)
		la("quán trả giá cũ mới nhất trên mã lẻ", (bs.gia_cua_khach(kh).get(le) or {}).get("gia"), 31000)
		la("phiếu hợp đồng đã duyệt", frappe.get_all(gs.DT_HD, filters={"khach": kh, "mon": le}, pluck="trang_thai"), [gs.TT_DUYET])
		la("mã còn đơn nháp không tắt", (frappe.db.get_value("Item", si1, "disabled"), frappe.db.get_value("Item", si2, "disabled")), (1, 0))
		la("báo mã còn mở", kq["con_mo"], [si2])
		dung("quán là khách sỉ khi lên đơn hộ", gsd.la_khach_si(kh))
		kq2 = g.ap_gop(gop, [kh])
		la("chạy lại không thêm", (kq2["anh_xa"], kq2["hop_dong"]), (0, 0))
		la("một dòng giá riêng", frappe.db.count("Item Price", {"price_list": bs.BANG_GIA, "customer": kh, "item_code": le}), 1)
	la("phiếu hợp đồng của quán khác giữ nguyên", frappe.db.count(gs.DT_HD, {"khach": ["!=", kh]}), so_hd_that)
	# Câu SQL thật của _lich_su và _dang_mo chạy được trên bảng thật, giới hạn vào khách và mã của ca.
	la("đọc hoá đơn của ca", g._lich_su(gop, [kh]), [])
	la("đơn mở của ca", g._dang_mo(gop), {si2})


@ca("v1083 bench: execute() của bản vá chạy thật không ngã, kể cả khi chạy hai lần")
def _():
	goc = g.ap_gop
	with patch.object(g, "ap_gop", lambda gop=None, ds_khach=None: goc({}, [])):
		la("execute lần 1", va.execute(), {"anh_xa": 0, "hop_dong": 0, "tat": [], "con_mo": []})
		la("execute lần 2", va.execute(), {"anh_xa": 0, "hop_dong": 0, "tat": [], "con_mo": []})
