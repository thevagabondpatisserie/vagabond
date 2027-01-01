# -*- coding: utf-8 -*-
"""Bench v1372: khách đã đọc mà chưa ai trả lời về lại Chưa trả lời; đọc lại tin từ kênh ghi bù đúng trên MariaDB. Dữ liệu giả, chỉ xét hội thoại
của ca, không gọi kênh nào."""

from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, get_datetime, now_datetime

from vagabond import doi_chieu_tin as D, hop_thu_khach as H, khach_bo_quen as Q
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _luu, _quyen, _so
from vagabond.khung.kiem_that.thu_tin_tu_bat_1372 import _ra


def _doc_roi(ht, phut, **k):
	"""Hội thoại đã được mở đọc phut phút trước, còn giờ nhắn."""
	frappe.db.set_value(H.DT_HT, ht, dict({"so_chua_doc": 0, "doc_luc": add_to_date(now_datetime(), minutes=-phut), "han_nhan": add_to_date(now_datetime(), hours=5)}, **k),
		update_modified=False)
	return ht


def _cho(ht):
	return frappe.db.get_value(H.DT_HT, ht, "so_chua_doc")


@ca("1372 khách đọc 30 phút chưa ai đáp thì về Chưa trả lời, tối đa hai lần; mới đọc, đã lưu trữ, hết giờ nhắn, đã đáp, đáp ở kênh khác, chỉ cảm ơn, đã lên đơn thì không")
def _quay_lai():
	quen, moi, luu, het, dap, cam, don = (_doc_roi(_ht("facebook", _so(), 60), 31) for _i in range(7))
	so = _so()
	k = _khach(so)
	fb, ig = _doc_roi(_ht("facebook", so, 60, khach=k), 31), _ht("instagram", "", 70, khach=k, cho=0)
	_ra(ig, 900, "Đã trả lời bên này", "Sales")
	_doc_roi(moi, 10)
	_doc_roi(luu, 31, luu_tru=1)
	_doc_roi(het, 31, han_nhan=add_to_date(now_datetime(), hours=-1))
	_ra(dap, 90, "Dạ còn ạ", "Sales")
	frappe.db.set_value(H.DT_TIN, {"hoi_thoai": cam, "chieu": "Vào"}, "noi_dung", "Dạ cảm ơn shop ạ", update_modified=False)
	_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": don, "trang_thai": "Đã lên đơn", "gui_luc": now_datetime()}))
	ds = [quen, moi, luu, het, dap, cam, don, fb, ig]
	la("chỉ khách bị quên", Q.quet(ds), [quen])
	la("vào Chưa trả lời", (_cho(quen), _cho(moi)), (1, 0))
	la("chưa ai đọc lại thì không đếm thêm", Q.quet(ds), [])
	_doc_roi(quen, 31)
	la("lần hai", Q.quet(ds), [quen])
	_doc_roi(quen, 31)
	la("đã nhắc đủ hai lần", Q.quet(ds), [])
	_doc_roi(moi, 31, doc_luc=None)
	la("đọc từ trước khi có bản này", Q.quet(ds), [moi])


@ca("1372 mở đọc thì ghi lúc đọc; khách nhắn tiếp hay bấm Đánh dấu chưa đọc thì đếm lại từ đầu")
def _moc_doc():
	ht = _ht("facebook", _so(), 5)
	frappe.db.set_value(H.DT_HT, ht, "quay_lai", 2)
	with _quyen():
		H.mo(ht)
		h = frappe.db.get_value(H.DT_HT, ht, ["so_chua_doc", "doc_luc"], as_dict=True)
		la("đã đọc", (h.so_chua_doc, bool(h.doc_luc)), (0, True))
		H.danh_dau_chua_doc(ht)
	la("đếm lại", frappe.db.get_value(H.DT_HT, ht, ["so_chua_doc", "doc_luc", "quay_lai"]), (1, None, 0))


@ca("1372 đọc lại tin từ kênh: tin thiếu vào đúng cuộc chat, đúng giờ, khách về Chưa trả lời; tin đã có không ghi hai lần")
def _ghi_bu():
	ht = _ht("facebook", _so(), 50)
	ma, trang = "kt1372" + frappe.generate_hash(length=10), "KT1372BU"
	frappe.get_doc(H.DT_HT, ht).db_set({"khoa": "facebook:%s:%s" % (trang, ma), "ma_kenh": trang, "ma_khach_kenh": ma, "cho_tra_loi": 0, "so_chua_doc": 0}, update_modified=False)
	_ra(ht, 60, "Dạ còn ạ", "Sales")
	luc = add_to_date(now_datetime(), minutes=-10).replace(microsecond=0)
	tin = H.t._tin("facebook", trang, ma, ma + "-1", "Vào", D._ms_site(H, luc), "Giao giúp 5 giờ chiều")
	cu = H.t._tin("facebook", trang, ma, ma + "-0", "Vào", D._ms_site(H, frappe.db.get_value(H.DT_HT, ht, "khach_nhan_cuoi")), "Tin facebook")
	cap = [(D.cac_khoa("facebook", x["ma_tin"]), [x]) for x in (cu, tin)]
	with patch.object(H, "nhan_bat", lambda c, k: k == "facebook"), patch.object(H, "cd", lambda: frappe._dict(bat=1)), patch.object(H.P, "qua_pancake", lambda *a: False):
		la("bù một tin", D.ghi_bu("facebook", trang, cap, []), 1)
		la("lần hai", D.ghi_bu("facebook", trang, cap, []), 0)
	h = frappe.db.get_value(H.DT_HT, ht, ["cho_tra_loi", "so_chua_doc", "khach_nhan_cuoi"], as_dict=True)
	la("khách chờ từ lúc khách nhắn", (h.cho_tra_loi, h.so_chua_doc, get_datetime(h.khach_nhan_cuoi)), (1, 1, luc))
	la("đúng hai tin khách", frappe.db.count(H.DT_TIN, {"hoi_thoai": ht, "chieu": "Vào"}), 2)
