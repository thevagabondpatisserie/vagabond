# -*- coding: utf-8 -*-
"""Bench v1198: In cờ bánh đọc vận đơn thật trên MariaDB, nhớ màu trong Cài đặt riêng của ca, người ngoài
Bán hàng bị chặn, và không đụng gì tới vận đơn. Dữ liệu giả, không đường ghi sổ."""

import json

import frappe
from frappe.utils import nowdate

from vagabond import co_banh as h
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _la_nguoi, _nguoi


def _loi(ham):
	try:
		ham()
	except Exception as e:
		return e
	return None


@ca("1198 thật: In cờ đọc đúng lời chúc, giờ, bánh của vận đơn; nhớ màu giữ màu bánh khác; vai ngoài Bán hàng bị chặn; vận đơn giữ nguyên")
def _():
	ma = "KT1198X" + nen.ma_chu()

	def mon_that(dau, ten):
		return _luu(frappe.get_doc({"doctype": "Item", "item_code": "%s-%s" % (dau, ma), "item_name": ten, "is_stock_item": 1,
			"item_group": nen._mot("Item Group", {"is_group": 0}), "stock_uom": nen._mot("UOM", {})})).name

	cherry, epi, nen_so = mon_that("BAWC1", "Very Cherry, size 18cm"), mon_that("BAWC2", "Bánh Ổ Epi, size 12cm"), mon_that("KTNEN", "Nến số 2")

	def vd(so, ghi, mon):
		return _luu(frappe.get_doc({"doctype": "Van Don", "ngay_giao": nowdate(), "tag_gio": "9h - 11h", "ma_don": ma + so, "khach": "Khách giả", "sdt": "0900001198",
			"dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "trang_thai": "Chờ giao", "ghi_chu_in": ghi,
			"mon": [{"ma_hang": m, "ten": frappe.db.get_value("Item", m, "item_name"), "so_luong": 1, "gia": 1000} for m in mon]})).name

	v1 = vd("A", "18h\n1. Epi Ø12cm | lời chúc: Mừng bé Mẫu\n2. Very Cherry Ø18cm | không cắm cờ", [epi, cherry])
	v2 = vd("B", "trước 11g\nHappy Birthday", [nen_so, cherry])
	truoc = frappe.db.get_all("Van Don", {"name": ["in", [v1, v2]]}, ["name", "modified", "ghi_chu_in"], order_by="name")
	sales, ngoai = _nguoi("Sales User"), _nguoi("HR User")
	with nen.singles_rieng("Vagabond Settings"):
		kq = _la_nguoi(sales, lambda: h.lay(json.dumps([v2, v1])))
		la("đúng đơn, đúng thứ tự, đúng giờ", [(d["vd"], d["gio"]) for d in kq["don"]], [(v2, "9h - 11h"), (v1, "9h - 11h")])
		la("bỏ giờ nhận, nến không có cờ", [(c["ten"], c["chu"], c["mau"], c["so"]) for c in kq["don"][0]["co"]], [("Very Cherry", "Happy Birthday", "do", 1)])
		la("không cắm cờ thì không có lá nào", [(c["ten"], c["chu"], c["mau"], c["tu"]) for c in kq["don"][1]["co"]], [("Epi", "Mừng bé Mẫu", "vang", "quy_luat")])
		_la_nguoi(sales, lambda: h.nho_mau("Bánh Ổ Epi, size 16cm", "hong"))
		_la_nguoi(sales, lambda: h.nho_mau("Obon", "tim"))
		la("nhớ hai bánh, mọi cỡ", h._doc_nho(), {"epi": "hong", "obon": "tim"})
		la("lần sau tự ra màu đã nhớ", h.lay(json.dumps([v1]))["don"][0]["co"][0]["mau"], "hong")
		la("tạo cờ nhanh dùng màu đã nhớ", [(c["ten"], c["chu"], c["mau"]) for c in _la_nguoi(sales, lambda: h.tao_nhanh("Obon: Mừng bé Mẫu"))["co"]], [("Obon", "Mừng bé Mẫu", "tim")])
		dung("người ngoài không đọc được", isinstance(_loi(lambda: _la_nguoi(ngoai, lambda: h.lay(json.dumps([v1])))), frappe.PermissionError))
		dung("người ngoài không đổi được màu", isinstance(_loi(lambda: _la_nguoi(ngoai, lambda: h.nho_mau("Epi", "do"))), frappe.PermissionError))
		la("màu giữ nguyên sau khi bị chặn", h._doc_nho()["epi"], "hong")
	la("vận đơn giữ nguyên", frappe.db.get_all("Van Don", {"name": ["in", [v1, v2]]}, ["name", "modified", "ghi_chu_in"], order_by="name"), truoc)
