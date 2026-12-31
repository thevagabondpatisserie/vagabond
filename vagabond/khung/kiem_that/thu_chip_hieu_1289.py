# -*- coding: utf-8 -*-
"""Bench v1306: số trên chip Vagabond, Sonneto bằng đúng số dòng khi lọc, chạy THẬT trên MariaDB. Khách, chat đều giả, tìm
theo số ngẫu nhiên của ca nên không trả chat thật; không gửi tin, không ghi sổ."""

from vagabond import gop_kenh, hop_thu_khach as H, kenh_sonneto as SO
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _quyen, _so

import frappe


@ca("1289 chip hiệu: khách nhắn cả hai hiệu tính ở cả hai chip, số chip bằng số dòng khi lọc")
def _():
	so = _so()
	k = _khach(so)
	fb = _ht("facebook", so, 5, khach=k)
	with _quyen():
		frappe.cache.delete_value("vgb_gop_kenh:" + so)
		la("chưa có chat Sonneto", H.danh_sach(tim=so)["dem_hieu"], {"vgb": 1, "so": 0})
		fs, igs = _ht(SO.FB, so, 3), _ht(SO.IG, so, 1)
		gop_kenh.gop(fs, k)
		r = H.danh_sach(tim=so)
		dong = {m: [x["name"] for x in H.danh_sach(tim=so, kenh=v)["ds"]] for m, v in SO.LOC_HIEU.items()}
		la("chip bằng số dòng khi lọc", r["dem_hieu"], {m: len(x) for m, x in dong.items()})
		la("Vagabond chỉ có Facebook", dong["vgb"], [fb])
		la("Sonneto không lẫn chat Vagabond", (fb in dong["so"], igs in dong["so"]), (False, True))
		la("đang lọc một hiệu thì số hai chip giữ nguyên", H.danh_sach(tim=so, kenh=SO.LOC_HIEU["so"])["dem_hieu"], r["dem_hieu"])
