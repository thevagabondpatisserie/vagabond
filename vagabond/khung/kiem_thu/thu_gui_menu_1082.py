# -*- coding: utf-8 -*-
"""v1082: nút Gửi menu của Chat tư vấn khách (anh Việt 26/12/2026 23:42: khách hỏi bánh thì có nút gửi
được luôn menu bánh đang có, lấy từ Kiểm bánh, không gửi thủ công từng món).

Mọi tên bánh, giá, mã trong ca là dữ liệu giả.
"""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import hop_thu_thuan as t  # noqa: E402

LINK = "https://vd.thu/banh-co-san-hom-nay"


def _bo(ma, cm, gia, con=2):
	return {"ma": ma, "cm": cm, "gia": gia, "con": con}


@ca("v1082 menu: tin gồm tên, cỡ, giá, link")
def _chu():
	nhom = [{"ten": "Thử  Một", "sizes": [_bo("A1", 12, 600000), _bo("A2", 16, 1250000)]},
		{"ten": "Thử Hai", "sizes": [_bo("B1", 0, 90000)]},
		{"ten": "Hết", "sizes": [_bo("C1", 12, 500000, 0)]}, {"ten": "Chưa giá", "sizes": [_bo("D1", 12, 0)]}]
	chu = t.chu_menu_banh(nhom, LINK, "zalo")
	la("một loại một dòng, các cỡ chung dòng", chu.split("\n")[1:3],
		["- Thử Một: 12cm 600.000 đ, 16cm 1.250.000 đ", "- Thử Hai: 90.000 đ"])
	dung("hết bánh, chưa có giá thì không vào tin", "Hết" not in chu and "Chưa giá" not in chu)
	dung("có link xem ảnh ở cuối", chu.endswith(LINK))
	dung("không báo khách số còn lại", "còn" not in chu)
	la("cửa gửi không nhầm giá thành số tài khoản", t.so_tai_khoan_trong(chu), "")
	la("không có bánh thì rỗng", (t.chu_menu_banh([], LINK), t.chu_menu_banh(nhom[2:], LINK)), ("", ""))


@ca("v1082 menu: nhiều bánh thì cắt vừa trần từng kênh")
def _dai():
	nhom = [{"ten": "Bánh thử số %d có tên khá dài" % i, "sizes": [_bo("M%d" % i, 12, 600000), _bo("N%d" % i, 16, 800000)]}
		for i in range(60)]
	for kenh, do, tran in (("instagram", lambda s: len(s.encode("utf-8")), 1000), ("facebook", len, 2000), ("zalo_cn", len, 2000)):
		chu = t.chu_menu_banh(nhom, LINK, kenh)
		so = chu.count("- Bánh thử")
		dung("%s: vừa trần" % kenh, 0 < do(chu) <= tran and chu.endswith(LINK))
		dung("%s: nói còn mấy loại" % kenh, "- Và %d loại khác" % (60 - so) in chu and so > 5)
		la("%s: cửa gửi nhận" % kenh, t.so_tai_khoan_trong(chu), "")


@ca("v1082 menu: máy chủ lấy từ Kiểm bánh")
def _may_chu():
	from vagabond import hop_thu_don as hd
	from vagabond import kiem_banh, ten_mien

	dc = {"mon": [{"ma": "A1", "con": 2}], "nhom": [{"ten": "Thử Một", "sizes": [_bo("A1", 12, 600000)]}]}
	bang = {"dong": [{"ma_hang": "A1", "ten_banh": "Bánh Thử Một", "co_the_ban": 2}, {"ma_hang": "X9", "ten_banh": "Bánh Chưa Bày", "co_the_ban": 1},
		{"ma_hang": "BAWS01", "ten_banh": "Bánh Sỉ", "co_the_ban": 9}, {"ma_hang": "H1", "ten_banh": "Bánh Hết", "co_the_ban": 0}]}
	quyen = []
	with um.patch.object(hd.hop_thu, "_kiem", lambda *a, **k: quyen.append(1)), um.patch.object(frappe.db, "get_value", lambda *a, **k: "facebook", create=True), \
			um.patch.object(kiem_banh, "co_the_ban_hom_nay", lambda: dc), um.patch.object(kiem_banh, "bang_du", lambda *a: bang), \
			um.patch.object(ten_mien, "link_gui_khach", lambda d: "https://vd.thu" + d):
		r = hd.menu_dang_co("HT-1")
	la("menu: có kiểm quyền", quyen, [1])
	dung("menu: đủ bánh và link trang Bánh có sẵn", "- Thử Một: 12cm 600.000 đ" in r["chu"] and r["chu"].endswith(LINK) and r["so"] == 1)
	la("menu: báo Sales bánh chưa bày, bỏ bánh sỉ và bánh hết", r["ngoai"], ["Bánh Chưa Bày"])

	the = [{"ma": "A1", "ten": "Bánh Thử Một"}]
	with um.patch.object(hd.hop_thu, "_kiem", lambda *a, **k: None), um.patch.object(hd, "_banh_dang_co", lambda: dc), \
			um.patch.object(hd, "_loc_ban_le", lambda tim: {}), um.patch("vagabond.dem_nhom.dem_theo", lambda *a: {"Bánh ổ": 8}), \
			um.patch.object(hd, "the_mon_cua", lambda ma: [x for x in the if x["ma"] in ma]):
		g = hd.mon_de_gui("", hd.CO_SAN)
	la("chip Đang có: đúng bánh, kèm số còn cho Sales", (g["ds"], g["co_san"], g["nhom"][0]["ma"]), ([dict(the[0], con=2)], 1, "Bánh ổ"))


@ca("v1082 menu: màn Gửi menu")
def _man():
	tep = os.path.join(os.path.dirname(__file__), "hanh_vi", "gui_menu_1082.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + (r.stderr or "")[-300:], r.returncode == 0)
	for k, v in (json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {}).items():
		la("màn: " + k, v, True)
