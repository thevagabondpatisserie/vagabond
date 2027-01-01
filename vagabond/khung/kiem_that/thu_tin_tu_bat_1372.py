# -*- coding: utf-8 -*-
"""Bench v1372: thẻ tự động của trang không làm khách rời Chưa trả lời; chuông, hàng chờ, bản vá chạy THẬT trên MariaDB. Dữ liệu giả, chỉ xét hội thoại của ca."""

import frappe
from frappe.utils import add_to_date, get_datetime, now_datetime

from vagabond import chuong_chat, hop_thu_khach as H, khach_cho
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _luu, _so
from vagabond.patches import v1372_khach_bi_the_tu_dong_an as V

t = H.t


def _ra(ht, giay, chu="", nguon="Trang hoặc Pancake", ten=""):
	"""Tin tiệm gửi sau tin khách cuối của hội thoại giay giây."""
	luc = add_to_date(get_datetime(frappe.db.get_value(H.DT_HT, ht, "khach_nhan_cuoi")), seconds=giay)
	_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": "Ra", "loai": "Chữ", "noi_dung": chu, "luc": luc, "nguon": nguon, "nguoi_gui": ten,
		"trang_thai": "Đã gửi", "ma_tin": "kt1372-" + frappe.generate_hash(length=12)}))
	return luc


def _bi_an(ht):
	frappe.db.set_value(H.DT_HT, ht, {"cho_tra_loi": 0, "so_chua_doc": 0, "tin_cuoi": "Bạn: [Tin khác]", "tin_cuoi_chieu": "Ra"}, update_modified=False)


@ca("1372 bản vá: khách bị thẻ tự động che thì về lại Chưa trả lời; khách đã được đáp, đáp ở kênh khác, đã lưu trữ, quá 7 ngày thì giữ nguyên")
def _va():
	che, dap, luu, cu, chao = (_ht("facebook", _so(), p, cho=0) for p in (60, 50, 40, 60 * 24 * 9, 30))
	so = _so()
	k = _khach(so)
	fb, ig = _ht("facebook", so, 20, khach=k, cho=0), _ht("instagram", "", 25, khach=k, cho=0)
	for x in (che, dap, luu, cu, fb):
		_ra(x, 6)
	_ra(dap, 90, "Đã lên đơn", "Sales")
	_ra(chao, 30, "Chào Khách Giả, chúng tôi có thể giúp gì cho bạn.")
	_ra(ig, 600, "Đã trả lời bên này", "Sales")
	ds = [che, dap, luu, cu, chao, fb, ig]
	for x in ds:
		_bi_an(x)
	frappe.db.set_value(H.DT_HT, luu, "luu_tru", 1, update_modified=False)
	la("đưa lại đúng hai khách", sorted(V.execute(ds)), sorted([che, chao]))
	h = frappe.db.get_value(H.DT_HT, che, ["cho_tra_loi", "so_chua_doc", "tin_cuoi", "tin_cuoi_chieu"], as_dict=True)
	la("khách bị che", (h.cho_tra_loi, h.so_chua_doc, h.tin_cuoi, h.tin_cuoi_chieu), (1, 1, "Tin facebook", "Vào"))
	la("thẻ rỗng mọi lúc đều ghi lại", frappe.db.count(H.DT_TIN, {"hoi_thoai": ["in", ds], "nguoi_gui": t.TU_BAT, "nguon": "Hệ thống"}), 6)
	la("chạy lần hai không đổi gì", V.execute(ds), [])


@ca("1372 bản vá: hai kênh cùng hồ sơ đều chỉ có câu chào tự động thì cả hai về lại Chưa trả lời, không che lẫn nhau")
def _va_hai_kenh():
	so = _so()
	k = _khach(so)
	ds = [_ht("facebook", so, 20, khach=k, cho=0), _ht("instagram", "", 25, khach=k, cho=0)]
	for x in ds:
		_ra(x, 400, "Chào Khách Giả, chúng tôi có thể giúp gì cho bạn.")
		_bi_an(x)
	_ra(ds[0], 420, "Hiện ngoài giờ làm việc.", "Hệ thống")
	la("cả hai", sorted(V.execute(ds)), sorted(ds))
	# Codex #1449: máy của Instagram đáp tin khách nhắn 2 giây trước mốc của Facebook. Instagram đã lưu trữ nên chỉ xét Facebook.
	for dap in (0, 1):
		so = _so()
		k = _khach(so)
		fb, ig = _ht("facebook", so, 20, khach=k, cho=0), _ht("instagram", "", 20, khach=k, cho=0)
		moc = get_datetime(frappe.db.get_value(H.DT_HT, ig, "khach_nhan_cuoi"))
		frappe.db.set_value(H.DT_HT, fb, "khach_nhan_cuoi", add_to_date(moc, seconds=2), update_modified=False)
		frappe.db.set_value(H.DT_TIN, {"hoi_thoai": fb, "chieu": "Vào"}, "luc", add_to_date(moc, seconds=2), update_modified=False)
		_ra(ig, 3, "Dạ")
		_ra(fb, 6)
		if dap:
			_ra(ig, 60, "Giá 300.000đ", "Sales")
		_bi_an(fb)
		_bi_an(ig)
		frappe.db.set_value(H.DT_HT, ig, "luu_tru", 1, update_modified=False)
		la("Sales đáp thật: %s" % dap, V.execute([fb, ig]), [] if dap else [fb])
		la("Instagram vẫn lưu trữ", frappe.db.get_value(H.DT_HT, ig, ["luu_tru", "cho_tra_loi"]), (1, 0))


@ca("1372 cửa nhận tin thật, chuông và hàng chờ: thẻ rỗng tới sau tin khách thì khách vẫn chờ tính từ lúc khách nhắn; Sales đáp thì thôi")
def _song():
	from unittest.mock import patch

	ht = _ht("facebook", _so(), 10)
	h = frappe.get_doc(H.DT_HT, ht)
	h.db_set({"khoa": "facebook:KT1372:" + ht, "ma_kenh": "KT1372", "ma_khach_kenh": ht, "han_nhan": add_to_date(now_datetime(), hours=5)}, update_modified=False)
	khach = get_datetime(h.khach_nhan_cuoi)
	tin = t._tin("facebook", "KT1372", ht, "kt1372-" + frappe.generate_hash(length=12), "Ra", 0)
	with patch.object(H, "nhan_bat", lambda c, k: k == "facebook"), patch.object(H, "gui_bat", lambda c, k: k == "facebook"), \
			patch.object(H, "cd", lambda: frappe._dict(bat=1)), patch.object(H.P, "qua_pancake", lambda *a: False), \
			patch.object(H, "_luc", lambda ms: add_to_date(khach, seconds=6)):
		ten = H.ghi_tin(tin)
		la("lưu là tin tự động", frappe.db.get_value(H.DT_TIN, ten, ["nguon", "nguoi_gui"]), ("Hệ thống", t.TU_BAT))
		la("vẫn chờ", frappe.db.get_value(H.DT_HT, ht, ["cho_tra_loi", "tin_cuoi"]), (1, "Tin facebook"))
		la("chuông vẫn đếm", len(chuong_chat._cho_tu(now_datetime(), [ht])), 1)
		la("hàng chờ tính từ lúc khách nhắn", [get_datetime(x["tu"]) for x in khach_cho._ds(H.cd(), now_datetime(), [ht])], [khach])
		_ra(ht, 60, "Đã trả lời", "Sales")
		la("Sales đáp thì chuông thôi", chuong_chat._cho_tu(now_datetime(), [ht]), [])


@ca("1372 bản vá: Sales đã lên đơn sau tin khách, khách chỉ nhận tin xác nhận của Hệ thống thì không mở lại")
def _va_da_len_don():
	ht, cu = _ht("facebook", _so(), 60, cho=0), _ht("facebook", _so(), 60, cho=0)
	for x, phut in ((ht, 30), (cu, 120)):
		_ra(x, 6)
		_ra(x, 1800, "Xác nhận đơn hàng", "Hệ thống")
		_bi_an(x)
		_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": x, "trang_thai": "Đã lên đơn", "gui_luc": add_to_date(now_datetime(), minutes=-phut)}))
	la("chỉ khách có đơn cũ từ trước là về lại", V.execute([ht, cu]), [cu])
