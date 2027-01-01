# -*- coding: utf-8 -*-
"""v1361 chạy THẬT: mã theo set bị chặn ở hook Item và danh_muc.mo_ma; combo lưu thì tự có mã KMCB.
Tên ngẫu nhiên, mọi bản ghi do ca tạo; lưu combo không commit."""

import json
import unittest.mock as um

import frappe

from vagabond import combo_mon, danh_muc, khuyen_mai, ma_theo_set as ms
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_ma_trung_992 import _loi, _mon, _nhom


@ca("v1361 thật: mã set bị chặn trên máy tính và khi app cấp mã, câu báo ghi mã một cái; mã set cũ sửa được")
def _chan():
	nhom, ten = _nhom("Bánh nướng"), "Bánh mì thử " + chu_thu()
	le = _mon(ten, nhom, is_sales_item=1)
	cau = _loi(lambda: _mon(ten + ", set 10 cái", nhom))
	dung("máy tính: " + cau, le.name in cau and "số lượng 10" in cau)
	dung("app cấp mã", le.name in _loi(lambda: danh_muc.mo_ma(nhom=nhom, loai="thanh_pham", ten=ten, quy_cach="hộp 6 cái", tien_to="KQST")))
	le.item_name = ten + ", set 3 cái"
	dung("đổi tên", "một cái" in _loi(lambda: le.save(ignore_permissions=True)))
	frappe.db.set_value("Item", le.name, "item_name", ten + " set 3 cái", update_modified=False)
	d = frappe.get_doc("Item", le.name)
	d.item_name = ten + ", set 3 cái"
	la("mã set cũ vẫn sửa được", _loi(lambda: d.save(ignore_permissions=True)), "")
	dung("mã KMCB gõ tay", ms.CAU_COMBO in _loi(lambda: _mon("Bữa thử " + chu_thu(), nhom, "KMCB-" + chu_thu())))


@ca("v1361 thật: lưu combo chọn cấp mã thì có mã KMCB đúng tên, đúng giá, rã ra đúng món và tiền")
def _cap():
	nhom, ten = _nhom("Bánh nướng"), "Bánh thử " + chu_thu()
	_nhom(ms.NHOM_COMBO)
	le = _mon(ten, nhom, is_sales_item=1)
	du = {"ten": "Combo 6 " + ten, "bat": 1, "kieu": "Gia tron goi", "gia_combo": 90000, "cap_ma": 1,
		"dong": [{"item_code": le.name, "so_luong": 6, "gia_goc": 20000}]}
	with um.patch.object(frappe.db, "commit", lambda *a, **k: None), um.patch.object(danh_muc, "_dvt_quen", lambda n: "Nos"), \
			um.patch.object(danh_muc, "_tien_to_khai", lambda n: ms.DAU_COMBO):
		cho = dict(du, ten="Combo chọn " + ten, nhom=[{"ten": "Vị", "chon_toi_thieu": 0, "chon_toi_da": 1}],
			dong=[dict(du["dong"][0], nhom="Vị")])
		dung("combo cho khách chọn không cấp mã", "không cần mã hàng" in _loi(lambda: khuyen_mai.luu_combo(json.dumps(cho))))
		kq = khuyen_mai.luu_combo(json.dumps(du))
		nen._DA_TAO += [("Item", kq["ma_hang"]), ("Vagabond Combo", kq["ma"])]
		lai = khuyen_mai.luu_combo(json.dumps(dict(du, ma_hang=kq["ma_hang"])), kq["ma"])
	la("lưu lại không cấp mã thứ hai", lai["ma_hang"], kq["ma_hang"])
	it = frappe.get_doc("Item", kq["ma_hang"])
	la("mã", (it.name[:4], it.item_name, it.item_group, it.is_stock_item, it.is_sales_item), ("KMCB", du["ten"], ms.NHOM_COMBO, 0, 1))
	la("giá mã combo", frappe.db.get_value("Item Price", {"item_code": it.name, "selling": 1}, "price_list_rate"), 90000)
	dong = combo_mon.ra_dong(it.name, 2)
	la("rã hai bộ", (sum(d["qty"] for d in dong), {d["item_code"] for d in dong}), (12, {le.name}))
	la("đủ tiền", round(sum(d["qty"] * d["rate"] for d in dong)), 180000)
