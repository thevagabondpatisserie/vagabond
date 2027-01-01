# -*- coding: utf-8 -*-
"""Bench v1345: tìm chữ trong một cuộc chat, tìm cuộc chat theo mã đơn, chạy THẬT trên MariaDB (tên bảng, tên cột, SQL).

Khách, hội thoại, tin, đơn đều giả; mã đơn mang chuỗi ngẫu nhiên riêng của ca nên không khớp đơn thật. Không gửi tin ra ngoài.
"""

import random

import frappe

from vagabond import gop_kenh, hop_thu_khach as H, tim_tin
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _luu, _quyen, _so


def _ma():
	return "KT%sE%s" % ("".join(random.choice("QXZJW") for _ in range(6)), "".join(random.choice("0123456789") for _ in range(6)))


@ca("1345 tìm trong Madeleine: gõ mã đơn ra đúng cuộc chat; tìm chữ không dấu thấy tin ở mọi kênh của khách, không thấy câu chờ duyệt")
def _():
	so, ma = _so(), _ma()
	k = _khach(so)
	fb, ig, la_khac = _ht("facebook", so, 60 * 50, khach=k, cho=0), _ht("instagram", "", 5, khach=k), _ht("facebook", _so(), 3)
	_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": fb, "khach": k, "trang_thai": "Đã lên đơn", "ma_don": ma}))
	with _quyen():
		la("theo mã đơn", sorted(tim_tin.ht_theo_don(ma)), sorted([fb, ig]))
		la("vài ký tự cuối", sorted(tim_tin.ht_theo_don(ma[2:])), sorted([fb, ig]))
		r = H.danh_sach(tim=ma, so_ngay=0)
		la("danh sách: một dòng của đúng khách", [x["name"] for x in r["ds"]], [ig])
		la("số đếm theo cùng bộ lọc", (r["dem_tt"][""], r["dem_kenh"][""]), (1, 1))
		for ht, chu, tt in ((fb, "Giao tới Đường Giả số 9", "Đã nhận"), (ig, "Đường giả còn bánh ạ", "Chờ duyệt"), (la_khac, "đường giả", "Đã nhận")):
			_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": "Vào" if tt == "Đã nhận" else "Ra", "loai": "Chữ", "noi_dung": chu,
				"luc": frappe.utils.now_datetime(), "trang_thai": tt, "nguon": "Khách" if tt == "Đã nhận" else "Trợ lý", "ma_tin": "kt1345-" + frappe.generate_hash(length=12)}))
		la("đang mở Instagram vẫn thấy tin Facebook của cùng khách, không lẫn khách khác",
			["".join(c for c, _ in x["khuc"]) for x in tim_tin.trong_chat(ig, "duong gia")["ds"]], ["Giao tới Đường Giả số 9"])
		la("nhóm kênh", sorted(gop_kenh.nhom_cua(ig)), sorted([fb, ig]))


@ca("1345 đơn lên ngoài Madeleine: mã đơn ra cuộc chat có số điện thoại của người đặt")
def _so_dt():
	so = _so()
	ht = _ht("zalo", so, 4)
	def don(dt, ten, **o):
		"""Ghi thẳng dòng đơn mang mã giả: ca chỉ thử phép tìm, không đi qua cửa lên đơn, không dùng số của dãy mã thật."""
		d = frappe.get_doc(dict({"doctype": dt}, **o))
		d.name = ten
		d.db_insert()
		_DA_TAO.append((dt, ten))

	ma, web = _ma(), "DW-99%02d-%05d" % (random.randint(0, 99), random.randint(0, 99999))
	don("Vagabond So Don", ma, trang_thai=1, ten_khach="Khách Giả", sdt=so, giao_luc="2099-01-01 10:00:00", du_lieu="{}")
	la("theo số người đặt", list(tim_tin.ht_theo_don(ma)), [ht])
	don("Vagabond Don Web", web, trang_thai="Da nhan", ho_ten="Khách Giả", dien_thoai=so, ngay_nhan="2099-01-01 10:00:00", snapshot="{}")
	la("đơn đặt trên web: cả mã, chữ thường, bỏ phần DW", [list(tim_tin.ht_theo_don(x)) for x in (web, web.lower(), web[3:])], [[ht]] * 3)
