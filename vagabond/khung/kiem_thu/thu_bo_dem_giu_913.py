# -*- coding: utf-8 -*-
"""v913 (đo site sau deploy v912, 19/12/2026 07:31-07:40).

Nhật ký lời gọi trên Frappe Cloud sau deploy v912: tab In store (con_tren_quay_web) vẫn có
lượt tính 10-11 giây ngay trong request khách khi trang mở thưa hơn 5 phút (bản cũ hết
hạn Redis 300 giây), và hai request sát nhau cùng tính (request sau chỉ chờ 2 giây).

Ca chạy hàm thật của bo_dem_web với Redis giả của ca v693:
- hàm có việc nền: Redis giữ bản cũ GIAY_GIU_NEN (3 giờ), cả lượt tính trong request lẫn
  việc nền; khoá tính lần đầu cũng có hạn GIAY_KHOA_NEN;
- hàm khác giữ nguyên 300 giây và khoá 15 giây như v693;
- 10 phút sau lượt tính, request nhận bản cũ ngay và xếp việc nền, không tính trong request;
- chưa có bản, request khác đang tính 8 giây: request sau chờ và nhận bản đó, không tính chồng;
- không ai ghi: chờ tối đa CHO_LANH_NEN rồi tự tính; hàm khác vẫn chỉ chờ CHO_LANH."""

import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_bo_dem_nen_912 import NGAY, _Frappe, _dem, _goi
from vagabond.khung.kiem_thu.thu_bo_dem_web_693 import _Moc, _Redis


@ca("v913 bộ đệm: In store giữ bản cũ 3 giờ, hàm khác giữ 5 phút như cũ")
def _giu_lau():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	fr = _Frappe(r)
	d, tinh = _dem()
	k = bd.khoa_dem("con_tren_quay_web", NGAY)
	la("đầu ngày tính trong request", _goi(bd, fr, m, tinh), {"lan": 1})
	la("hạn bản In store", r.han[k], bd.GIAY_GIU_NEN)
	la("hạn khoá tính lần đầu", r.han_khoa[r.make_key(k + ":dang_tinh")], bd.GIAY_KHOA_NEN)
	dung("giữ ít nhất 1 giờ", bd.GIAY_GIU_NEN >= 3600)
	la("co_the_ban_hom_nay cũng giữ lâu", bd.giay_giu("co_the_ban_hom_nay"), bd.GIAY_GIU_NEN)
	r2, m2 = _Redis(), _Moc()
	d2, tinh2 = _dem()
	k2 = bd.khoa_dem("x", NGAY)
	la("hàm khác tính", _goi(bd, _Frappe(r2), m2, tinh2, ten="x"), {"lan": 1})
	la("hàm khác giữ 300 giây", r2.han[k2], bd.GIAY_GIU)
	la("hàm khác khoá 15 giây", r2.han_khoa[r2.make_key(k2 + ":dang_tinh")], bd.GIAY_KHOA)


@ca("v913 bộ đệm: 10 phút không ai mở rồi mở lại: trả bản cũ ngay, việc nền tính và ghi hạn 3 giờ")
def _mo_lai_sau_10_phut():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	d, tinh = _dem()
	k = bd.khoa_dem("con_tren_quay_web", NGAY)
	_goi(bd, _Frappe(r), m, tinh)
	m.t += 600
	fr = _Frappe(r, ham={bd.NEN["con_tren_quay_web"]: lambda: {"lan": "nen"}})
	la("trả bản cũ ngay", _goi(bd, fr, m, tinh), {"lan": 1})
	la("không tính trong request", len(d), 1)
	la("xếp một việc nền", len(fr.xep), 1)
	with um.patch.object(bd, "frappe", fr):
		bd.tinh_nen(fr.xep[0][1]["ten"], fr.xep[0][1]["khoa"], bay=m.bay)
	la("việc nền ghi bản mới", r.kho[k]["gt"], {"lan": "nen"})
	la("việc nền ghi hạn 3 giờ", r.han[k], bd.GIAY_GIU_NEN)


@ca("v913 bộ đệm: chưa có bản, request khác đang tính 8 giây: chờ nhận bản đó, không tính chồng")
def _cho_khong_tinh_chong():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	k = bd.khoa_dem("con_tren_quay_web", NGAY)
	r.khoa_giu.add(r.make_key(k + ":dang_tinh"))
	d, tinh = _dem()
	goc = m.ngu

	def ngu(s):
		goc(s)
		if m.ngu_tong >= 8.0 and k not in r.kho:
			r.kho[k] = {"luc": m.t, "gt": {"tu": "request dang tinh"}}
	m.ngu = ngu
	la("nhận bản request kia vừa tính", _goi(bd, _Frappe(r), m, tinh), {"tu": "request dang tinh"})
	la("không tự tính", len(d), 0)
	r2, m2 = _Redis(), _Moc()
	r2.khoa_giu.add(r2.make_key(k + ":dang_tinh"))
	d2, tinh2 = _dem()
	la("không ai ghi: tự tính", _goi(bd, _Frappe(r2), m2, tinh2), {"lan": 1})
	dung("chờ đúng trần In store", abs(m2.ngu_tong - bd.CHO_LANH_NEN) < 1e-6)
	r3, m3 = _Redis(), _Moc()
	k3 = bd.khoa_dem("x", NGAY)
	r3.khoa_giu.add(r3.make_key(k3 + ":dang_tinh"))
	d3, tinh3 = _dem()
	_goi(bd, _Frappe(r3), m3, tinh3, ten="x")
	dung("hàm khác vẫn chờ CHO_LANH", abs(m3.ngu_tong - bd.CHO_LANH) < 1e-6)
