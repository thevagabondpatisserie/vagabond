# -*- coding: utf-8 -*-
"""v1372 khách sót đơn 30/12/2026: khách vừa gửi đủ thông tin đặt bánh thì Facebook tự bật thẻ xin địa chỉ, hệ thống tưởng tiệm đã
trả lời nên đưa khách ra khỏi Chưa trả lời. Dữ liệu giả. Bảng thật, bản vá: kiem_that/thu_tin_tu_bat_1372.py."""

import datetime as dt

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi

from vagabond import goi_y_sales_thuan as G
from vagabond import hop_thu_thuan as t

GIO = BAY_GIO - dt.timedelta(minutes=30)


def _tin(ma, chieu, giay, chu="", loai="Chữ", tep="", kenh="facebook"):
	return t._tin(kenh, "PAGE1", "U1", ma, chieu, int((GIO - dt.timedelta(hours=7)).replace(tzinfo=dt.timezone.utc).timestamp() * 1000) + giay * 1000, chu, loai, tep)


def _chay(ds):
	"""Nhận lần lượt các tin trên kho giả, trả (hội thoại, các tin)."""
	kho = Kho(CD_BAT)
	with Moi(kho) as hk:
		for x in ds:
			dung("lưu tin %s" % x["ma_tin"], hk.ghi_tin(x))
	return list(kho.bang["Vagabond Hoi Thoai"].values())[0], {x["ma_tin"].split(":")[-1]: x for x in kho.bang["Vagabond Tin Nhan"].values()}


@ca("v1372 nhận ra tin tự động: thẻ rỗng, báo đã thanh toán, câu chào mặc định, Facebook đáp trong 5 giây; người trả lời thì không")
def _nhan():
	f = t.la_tu_bat
	la("tự động", [f("facebook", "Chữ", "", "", 6), f("facebook", "Chữ", None, None, None), f("facebook", "Thẻ món", "[Thẻ món] Payment confirmed", "", 90),
		f("zalo", "Chữ", "Chào Khách Giả, chúng tôi có thể giúp gì cho bạn.", "", 40),
		f("facebook", "Chữ", "Xin chào Giả! Bạn có thắc mắc nào cần trao đổi thêm với chúng tôi không?", "", 40),
		f("facebook", "Ảnh", "[Ảnh]", "x", 3), f("instagram", "Khác", "[Tin khác]", "", 5)], [True] * 7)
	la("người trả lời", [f("facebook", "Chữ", "Dạ còn bánh ạ", "", 6), f("facebook", "Ảnh", "[Ảnh]", "x", 30), f("zalo_cn", "Chữ", "Dạ vâng ạ", "", 1),
		f("facebook", "Chữ", "Dạ em chào chị, em giúp gì được cho chị ạ", "", 20), f("facebook", "Thẻ món", "[Thẻ món] Pancake Payment", "", 20),
		f("facebook", "Chữ", "Dạ còn", "", None), f("facebook", "Chữ", "Dạ còn", "", -3)], [False] * 7)


@ca("v1372 đúng ca 30/12: khách gửi form, 6 giây sau thẻ rỗng của Facebook: khách VẪN chờ trả lời, dòng xem trước vẫn là tin khách")
def _the_rong():
	h, tin = _chay([_tin("m1", "Vào", 0, "Ngày nhận bánh: 1/1"), _tin("m2", "Ra", 6)])
	la("vẫn chờ", (h["cho_tra_loi"], h["so_chua_doc"], h["tin_cuoi_chieu"], h["tin_cuoi"]), (1, 1, "Vào", "Ngày nhận bánh: 1/1"))
	la("dòng tin ghi rõ là tự động", (tin["m2"]["nguon"], tin["m2"]["nguoi_gui"], tin["m2"]["noi_dung"]), ("Hệ thống", t.TU_BAT, t.CHU_TU_BAT))
	h, _ = _chay([_tin("m1", "Vào", 0, "Ngày nhận bánh: 1/1"), _tin("m2", "Ra", 6), _tin("m3", "Ra", 300, "Dạ em lên đơn ạ")])
	la("nhân viên trả lời trên trang thì hết chờ", (h["cho_tra_loi"], h["tin_cuoi_chieu"]), (0, "Ra"))
	h, _ = _chay([_tin("m1", "Vào", 0, "Còn bánh không"), _tin("m2", "Ra", 60, "Dạ còn ạ"), _tin("m3", "Ra", 66)])
	la("đã trả lời rồi thì thẻ tới sau không bật lại", h["cho_tra_loi"], 0)


@ca("v1372 thẻ tự động về trước tin khách: khách vẫn vào Chưa trả lời; nhưng tin khách về muộn hơn câu Sales đã đáp thì không")
def _nguoc():
	h, _ = _chay([_tin("m2", "Ra", 4, "Xin chào Giả! Bạn có thắc mắc nào cần trao đổi thêm với chúng tôi không?"), _tin("m1", "Vào", 0, "Giá bao nhiêu")])
	la("chờ", h["cho_tra_loi"], 1)
	# Codex #1449: câu tự động do tiệm tự đặt, chỉ nhận ra được nhờ tới trong 5 giây, mà lại tới trước tin khách.
	for truoc in ([], [_tin("m0", "Vào", -900, "Chào shop"), _tin("mr", "Ra", -600, "Dạ chào quý khách")]):
		h, tin = _chay(truoc + [_tin("m2", "Ra", 3, "Cảm ơn bạn đã liên hệ với tiệm"), _tin("m1", "Vào", 0, "Giá bao nhiêu")])
		la("câu tự đặt, có %d tin trước" % len(truoc), (h["cho_tra_loi"], h["tin_cuoi"], tin["m2"]["nguoi_gui"]), (1, "Giá bao nhiêu", t.TU_BAT))
	h, _ = _chay([_tin("m2", "Ra", 60, "Dạ 300.000đ ạ"), _tin("m1", "Vào", 0, "Giá bao nhiêu")])
	la("đã đáp", h.get("cho_tra_loi") or 0, 0)


@ca("v1372 bản vá tách tin tự động khỏi câu trả lời thật, xét theo tin khách ngay trước nó; tin Hệ thống tự báo không phải câu trả lời")
def _tach():
	from vagabond.patches import v1372_khach_bi_the_tu_dong_an as V

	chao = "Chào Khách Giả, chúng tôi có thể giúp gì cho bạn."
	x = lambda ten, chieu, giay, chu, nguon="Trang hoặc Pancake": {"name": ten, "chieu": chieu, "luc": GIO + dt.timedelta(seconds=giay), "noi_dung": chu,
		"loai": "Chữ", "nguon": nguon}
	ten = lambda c: ([a["name"] for a in c[0]], [a["name"] for a in c[1]])
	from unittest.mock import patch

	with patch.object(V, "get_datetime", lambda v: v):
		la("kênh kia chỉ có câu chào", ten(V.tach("instagram", [x("a", "Ra", 40, chao)], None)), (["a"], []))
		la("trong 5 giây sau tin khách của chính kênh đó", ten(V.tach("facebook", [x("k", "Vào", 100, "alo", "Khách"), x("a", "Ra", 103, "Dạ"), x("b", "Ra", 160, "Dạ")], None)),
			(["a"], ["b"]))
		la("không rõ khách nhắn lúc nào thì coi là người trả lời", ten(V.tach("facebook", [x("a", "Ra", 3, "Dạ")], None)), ([], ["a"]))
		la("ngoài giờ tự báo", ten(V.tach("facebook", [x("a", "Ra", 6, ""), x("b", "Ra", 9, "Hiện ngoài giờ", "Hệ thống")], GIO)), (["a"], []))


@ca("v1372 bản vá, hai kênh cùng hồ sơ: máy của kênh kia đáp tin khách nhắn NGAY TRƯỚC mốc của kênh này thì vẫn là tin tự động (Codex #1449); Sales đáp thật thì thôi")
def _va_hai_kenh():
	from unittest.mock import patch

	from vagabond import gop_kenh
	from vagabond.patches import v1372_khach_bi_the_tu_dong_an as V

	def chay(them=(), don=None):
		kho = Kho(CD_BAT)
		ht, tin = kho.bang["Vagabond Hoi Thoai"], kho.bang["Vagabond Tin Nhan"]
		for ten, kenh, giay, luu in (("FB", "facebook", 2, 0), ("IG", "instagram", 0, 1)):
			ht[ten] = {"name": ten, "kenh": kenh, "khach": "K1", "khach_nhan_cuoi": GIO + dt.timedelta(seconds=giay), "cho_tra_loi": 0, "so_chua_doc": 0, "luu_tru": luu}
		for i, (ten, chieu, giay, chu, nguon) in enumerate([("IG", "Vào", 0, "alo", "Khách"), ("FB", "Vào", 2, "Giá bao nhiêu", "Khách"),
				("IG", "Ra", 3, "Dạ", "Trang hoặc Pancake"), ("FB", "Ra", 8, "", "Trang hoặc Pancake")] + list(them)):
			tin["T%d" % i] = {"name": "T%d" % i, "hoi_thoai": ten, "chieu": chieu, "luc": GIO + dt.timedelta(seconds=giay), "noi_dung": chu, "loai": "Chữ",
				"tep": "", "nguon": nguon, "nguoi_gui": "", "trang_thai": "Đã nhận" if chieu == "Vào" else "Đã gửi"}
		if don:
			kho.bang["Vagabond Don Hop Thu"]["D1"] = dict({"name": "D1", "trang_thai": "Đã lên đơn"}, hoi_thoai=don[0], gui_luc=GIO + dt.timedelta(seconds=don[1]))
		with Moi(kho), patch.object(V, "get_datetime", lambda v: v), patch.object(gop_kenh, "nhom", lambda a, k: [a] + [x for x in ht if x != a]):
			doi = V._tra_lai("FB", {"nguon": "Hệ thống", "nguoi_gui": t.TU_BAT})
		return doi, ht["FB"]["cho_tra_loi"], ht["FB"].get("tin_cuoi"), ht["IG"]["cho_tra_loi"], ht["IG"]["luu_tru"]

	la("Facebook về lại, Instagram giữ nguyên", chay(), (1, 1, "Giá bao nhiêu", 0, 1))
	la("Sales đáp bên Instagram", chay([("IG", "Ra", 60, "Giá 300.000đ", "Sales")])[:2], (0, 0))
	la("Sales đã lên đơn sau tin khách, chỉ có tin Hệ thống xác nhận: việc đã xong, không mở lại",
		[chay([("FB", "Ra", 900, "Xác nhận đơn hàng", "Hệ thống")], (o, 900))[:2] for o in ("FB", "IG")], [(0, 0), (0, 0)])
	la("đơn cũ lên từ trước thì không tính", chay((), ("FB", -900))[:2], (1, 1))
	la("nhân viên đáp bên Instagram từ Pancake", chay([("IG", "Ra", 60, "Giá 300.000đ", "Trang hoặc Pancake")])[:2], (0, 0))


@ca("v1372 gợi ý bánh và mốc chờ cũng bỏ qua tin tự động; chuông và danh sách dùng chung một điều kiện")
def _noi_khac():
	luc = lambda g: GIO + dt.timedelta(seconds=g)
	la("còn tin chưa đáp", G.chua_tra_loi([{"chieu": "Vào", "nguon": "Khách", "noi_dung": "còn bánh không", "luc": luc(0)},
		{"chieu": "Ra", "nguon": "Hệ thống", "noi_dung": t.CHU_TU_BAT, "luc": luc(40)}]), ["còn bánh không"])
	import inspect

	from vagabond import chuong_chat
	dung("một điều kiện", t.DK_TIEM_DAP in t.CHO_TU and "DK_TIEM_DAP" in inspect.getsource(chuong_chat._cho_tu))
