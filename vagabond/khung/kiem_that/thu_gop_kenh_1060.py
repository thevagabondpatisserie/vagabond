# -*- coding: utf-8 -*-
"""Bench v1060: khách nhắn nhiều kênh chung một khung chat, chạy THẬT trên MariaDB.

Khách, hội thoại, tin đều giả, số điện thoại ngẫu nhiên riêng của ca. danh_sach lọc theo đúng số của ca nên không trả
hội thoại thật. Không gửi tin ra ngoài.
"""

import random
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import gop_kenh, hop_thu_don, hop_thu_khach as H
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _so():
	return "0398" + "".join(random.choice("0123456789") for _ in range(6))


def _khach(so):
	k = _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "KT1060 " + frappe.generate_hash(length=8), "customer_type": "Individual",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name
	frappe.db.set_value("Customer", k, "mobile_no", so, update_modified=False)
	return k


def _ht(kenh, so, phut, khach=None, cho=1):
	luc = add_to_date(now_datetime(), minutes=-phut)
	d = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": kenh, "khoa": "kt1060-" + frappe.generate_hash(length=10), "sdt": so, "ten_hien": "Khách Kiểm",
		"giai_doan": "Tư vấn", "khach": khach, "tin_cuoi": "Tin " + kenh, "tin_cuoi_chieu": "Vào", "tin_cuoi_luc": luc, "khach_nhan_cuoi": luc,
		"cho_tra_loi": cho, "so_chua_doc": 1}))
	_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": d.name, "chieu": "Vào", "loai": "Chữ", "noi_dung": "Tin " + kenh, "luc": luc,
		"trang_thai": "Đã nhận", "nguon": "Khách", "ma_tin": "kt1060-" + frappe.generate_hash(length=12)}))
	return d.name


def _quyen():
	return patch.object(H, "_kiem", lambda *a, **k: None)


@ca("1060 gộp kênh: trùng số thì gợi ý, bấm Gộp ra một dòng, một khung đủ tin; bỏ nối thì tách; trả lời xong hết nhãn ở kênh kia")
def _():
	so = _so()
	k = _khach(so)
	fb, ig = _ht("facebook", so, 5, khach=k), _ht("instagram", so, 2)
	with _quyen():
		frappe.cache.delete_value("vgb_gop_kenh:" + so)
		m = H.mo(ig)
		la("gợi ý đúng hồ sơ", [x["khach"] for x in m["goi_y_gop"]["ho_so"]], [k])
		la("chưa gộp: hai dòng", len(H.danh_sach(tim=so)["ds"]), 2)
		gop_kenh.gop(ig, k)
		r = H.danh_sach(tim=so)
		la("một dòng, là chat mới nhất", [x["name"] for x in r["ds"]], [ig])
		la("dòng có kênh kia và đủ tin mới", (r["ds"][0]["kenh_khac"], sorted(r["ds"][0]["nhom"]), r["ds"][0]["so_chua_doc"]), (["facebook"], sorted([fb, ig]), 1))
		la("số đếm bằng số dòng", (r["dem_tt"][""], r["dem_kenh"][""], r["dem_kenh"]["facebook"], r["dem_kenh"]["instagram"]), (1, 1, 1, 1))
		la("lọc kênh Facebook vẫn thấy khách", [x["name"] for x in H.danh_sach(tim=so, kenh="facebook")["ds"]], [fb])
		m = H.mo(fb, tu_chon=1)
		la("một khung đủ tin hai kênh, theo giờ", [x["hoi_thoai"] for x in m["tin"]], [fb, ig])
		la("hai kênh để chọn, hết gợi ý", (sorted(x["ht"] for x in m["kenh_ds"]), m["goi_y_gop"]), (sorted([fb, ig]), None))
		la("mở là đã đọc cả hai", [frappe.db.get_value(H.DT_HT, x, "so_chua_doc") for x in (fb, ig)], [0, 0])
		# Khách nhắn lại Facebook sau lúc Sales bấm gửi ở Instagram: nhãn Chưa trả lời của Facebook phải còn.
		luc = add_to_date(now_datetime(), minutes=-10)
		gop_kenh.da_tra_loi(ig, luc)
		la("khách nhắn sau: còn chờ", frappe.db.get_value(H.DT_HT, fb, "cho_tra_loi"), 1)
		gop_kenh.da_tra_loi(ig, now_datetime())
		la("trả lời ở Instagram: Facebook hết chờ", frappe.db.get_value(H.DT_HT, fb, "cho_tra_loi"), 0)
		H.bo_noi_khach(ig)
		la("tách ra: hai dòng", len(H.danh_sach(tim=so)["ds"]), 2)
		m = H.mo(ig)
		la("tách rồi: không trộn, không gợi ý lại", ([x["hoi_thoai"] for x in m["tin"]], m["goi_y_gop"]), ([ig], None))


@ca("1060 chưa có hồ sơ: hai kênh cùng số thì Gộp lập đúng một hồ sơ; Không phải thì thôi gợi ý, không gom chat khác số")
def _():
	so, la_so = _so(), _so()
	a, b, c = _ht("facebook", so, 5), _ht("zalo", so, 3), _ht("instagram", la_so, 1)
	with _quyen():
		frappe.cache.delete_value("vgb_gop_kenh:" + so)
		m = H.mo(a)
		la("gợi ý theo kênh kia", (m["goi_y_gop"]["ho_so"], m["goi_y_gop"]["kenh"]), ([], [H.t.TEN_KENH["zalo"]]))
		kq = gop_kenh.gop(a)
		_DA_TAO.append(("Customer", kq["khach"]))
		la("hai chat một hồ sơ", [frappe.db.get_value(H.DT_HT, x, "khach") for x in (a, b, c)], [kq["khach"], kq["khach"], None])
		gop_kenh.gop(b)
		la("Sales kia bấm Gộp muộn: vẫn một hồ sơ", len(H.khach_trung_sdt(so)), 1)
		d, e = _ht("facebook", la_so, 4), c
		gop_kenh.khong_gop(e)
		la("Không phải: hai bên đều thôi gợi ý", (H.mo(e)["goi_y_gop"], H.mo(d)["goi_y_gop"]), (None, None))


@ca("1060 lên đơn: nháp soạn dở theo kênh đang trả lời, máy mở sẵn vẫn lưu được; đơn đúng số thì tự gộp; Sales đã bỏ nối thì không")
def _():
	so = _so()
	k = _khach(so)
	fb, ig, la_ht = _ht("facebook", so, 5, khach=k), _ht("instagram", so, 2, khach=k), _ht("zalo", _so(), 1)
	with _quyen(), patch.object(hop_thu_don.hop_thu, "_kiem", lambda *a, **x: None):
		n = _luu(frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": fb, "trang_thai": "Nháp", "du_lieu": "{}"})).name
		hop_thu_don._dem_nhap_sang(ig, [ig, fb])
		la("nháp sang kênh đang trả lời", frappe.db.get_value(hop_thu_don.DT, n, "hoi_thoai"), ig)
		n2 = _luu(frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": fb, "trang_thai": "Đang gửi", "du_lieu": "{}"})).name
		hop_thu_don._dem_nhap_sang(ig, [ig, fb])
		la("đơn đang gửi đứng yên", frappe.db.get_value(hop_thu_don.DT, n2, "hoi_thoai"), fb)
		dung("máy còn mở kênh cũ lưu được", hop_thu_don.luu_nhap(ht=fb, ma=n, du_lieu='{"ten": "Khách Kiểm"}').get("ma") == n)
		loi = None
		try:
			hop_thu_don.luu_nhap(ht=la_ht, ma=n, du_lieu="{}")
		except frappe.ValidationError as e:
			loi = str(e)
		dung("khách khác không lưu được vào nháp này", loi and "không thuộc" in loi)
	so2 = _so()
	k2 = _khach(so2)
	x = _ht("facebook", _so(), 1)
	la("số người đặt đúng một hồ sơ: nối", H.tu_noi_theo_sdt(x, so2), k2)
	frappe.db.set_value(H.DT_HT, x, {"khach": None, "khong_tu_noi": 1})
	la("Sales đã bấm Không phải: không nối", H.tu_noi_theo_sdt(x, so2), "")
