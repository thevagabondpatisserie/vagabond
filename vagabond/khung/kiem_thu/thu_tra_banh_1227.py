# -*- coding: utf-8 -*-
"""v1227: khách hỏi "hôm nay bánh nào có sẵn" thì máy tra Kiểm bánh, Sales gửi nhanh bằng Gửi món; màn Đơn hàng có
nút Bánh có sẵn (anh Việt 30/12/2026). Mọi tên, mã, câu khách trong ca là dữ liệu giả.
"""

import datetime as dt
import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import goi_y_sales_thuan as G  # noqa: E402
from vagabond import tra_banh as B  # noqa: E402

BAY = dt.datetime(2026, 11, 20, 9, 30)


@ca("v1227 nhận ra câu hỏi bánh có sẵn hôm nay, không nhận nhầm")
def _hoi():
	for s in ("em ơi hôm nay bánh nào có sẵn", "Hôm nay có bánh gì sẵn?", "shop con banh kem nao hom nay", "Mẫu nào có sẵn cho chị xem",
			"nay còn bánh sinh nhật ko em", "có bánh sẵn ship liền không ạ", "Chiều nay còn sẵn các mẫu bánh nào", "Tiệm có sẵn bánh gì",
			"xin các bánh kem đang có hôm nay", "bánh có sẵn hôm nay ko ạ", "What cakes are available today?"):
		dung("nhận: " + s, G.hoi_co_san(s))
	for s in ("Còn bánh này không em", "Cho hỏi mai có những bánh gì", "ngày mai có bánh nào sẵn không", "24/12 còn bánh nào có sẵn không",
			"bánh giao tới đâu rồi", "bánh hôm nay chị nhận bị móp", "bánh A với bánh B bánh nào ít ngọt hơn", "có loại bánh nào vị bơ không",
			"hôm nay giao chưa em", "cho hỏi bánh này có sẵn không", "", None):
		dung("không nhận: %s" % s, not G.hoi_co_san(s))
	dung("hỏi hôm nay, có nhắc cả ngày mai thì vẫn nhận", G.hoi_co_san("hôm nay còn bánh nào sẵn, không thì mai cũng được"))
	dung("câu ngắt thành ba tin", G.co_hoi_co_san(["Em ơi", "hôm nay", "có bánh gì sẵn"]))
	dung("tin sau nói ngày khác thì thôi", not G.co_hoi_co_san(["có bánh nào sẵn không em", "chị cần ngày 24/12"]))
	la("cỡ khách nhắc", (G.co_hoi("size 16 có không"), G.co_hoi("12-14cm"), G.co_hoi("giao 10h quận 10 cho 12 người")), ({16}, {12, 13, 14}, set()))


def _t(chieu, phut, chu, nguon="Khách", giay=0):
	return {"chieu": chieu, "nguon": nguon, "noi_dung": chu, "luc": BAY + dt.timedelta(minutes=phut, seconds=giay)}


@ca("v1227 chỉ xét tin khách mà Sales chưa trả lời")
def _chua_tra():
	h = _t("Vào", 0, "hôm nay có bánh nào sẵn")
	la("Sales trả lời rồi thì thôi", G.chua_tra_loi([h, _t("Ra", 2, "Dạ có ạ", "Sales")]), [])
	la("nhân viên trả lời trên Pancake cũng tính", G.chua_tra_loi([h, _t("Ra", 2, "Dạ có ạ", "Trang hoặc Pancake")]), [])
	la("câu chào tự động của trang thì chưa tính", G.chua_tra_loi([h, _t("Ra", 0, "Chào bạn", "Trang hoặc Pancake", 4)]), [h["noi_dung"]])
	la("trợ lý, hệ thống gửi thì chưa tính", G.chua_tra_loi([h, _t("Ra", 1, "Dạ", "Trợ lý"), _t("Ra", 1, "x", "Hệ thống")]), [h["noi_dung"]])
	la("khách nhắn tiếp sau khi Sales trả lời", G.chua_tra_loi([h, _t("Ra", 2, "Dạ", "Sales"), _t("Vào", 3, "còn gì nữa")]), ["còn gì nữa"])


def _s(ma, cm, con, gia=500000):
	return {"ma": ma, "cm": cm, "con": con, "gia": gia}


NHOM = [{"ten": "Thử Một", "sizes": [_s("A12", 12, 1), _s("A16", 16, 3)]}, {"ten": "Thử Hai", "sizes": [_s("B16", 16, 9)]},
	{"ten": "Hết", "sizes": [_s("C12", 12, 0)]}, {"ten": "Chưa giá", "sizes": [_s("D12", 12, 5, 0)]}]


@ca("v1227 chọn sẵn bánh để gửi: mỗi loại một cỡ trước, đúng cỡ khách hỏi, vừa trần")
def _chon():
	la("còn nhiều trước, mỗi loại một cỡ trước; hết hay chưa giá thì bỏ", B.chon_gui(NHOM), ["B16", "A12", "A16"])
	la("khách hỏi 16cm", B.chon_gui(NHOM, {16}), ["B16", "A16"])
	la("không có cỡ khách hỏi thì đưa mọi cỡ", B.chon_gui(NHOM, {20}), ["B16", "A12", "A16"])
	la("vừa trần mỗi lần gửi", len(B.chon_gui([{"ten": str(i), "sizes": [_s("M%d" % i, 12, 1)]} for i in range(30)], (), 10)), 10)
	v = B.viec_gui(NHOM, "có size 16 không")
	la("nút nói rõ mấy bánh", (v["ma"], v["chu"], v["mon"], v["may"]), ("co_san", "Gửi 2 bánh có sẵn", ["B16", "A16"], 1))
	v = B.viec_gui([], "")
	dung("hết bánh: mời đặt trước, không tick gì", v["mon"] == [] and "không còn bánh" in v["phu"])


@ca("v1227 ghép vào Gợi ý: kèm số còn, bỏ nút trùng")
def _ghep():
	ten = {"A12": "Thử Một 12", "C12": "Bánh Hết", "CF": "Cà phê"}
	gm = lambda *m: {"ma": "gui_mon", "mon": list(m), "chu": "Gửi món"}  # noqa: E731
	la("món còn, món hết; món ngoài Kiểm bánh thì không nói", B.chu_con(["A12", "C12", "CF"], {"A12": 2, "C12": 0}, ten),
		"Kiểm bánh hôm nay: Thử Một 12 còn 2, Bánh Hết hết.")
	la("chỉ có món ngoài Kiểm bánh", B.chu_con(["CF"], {"A12": 2}, ten), "")
	san = [B.viec_gui(NHOM, "")]
	la("việc gửi món nằm trọn trong bánh có sẵn thì bỏ", [v["ma"] for v in B.ghep_viec([gm("A12"), {"ma": "gui_form"}], san, {"A12": 1}, ten)], ["co_san", "gui_form"])
	la("món khác thì giữ, ghi hết", [v.get("phu") for v in B.ghep_viec([gm("C12")], [], {"C12": 0}, ten)], ["Kiểm bánh hôm nay: Bánh Hết hết."])
	dung("trợ lý không tự thêm được việc này", "co_san" in G.VIEC_MAY and not G.doc_goi_y('{"viec":[{"ma":"co_san"}]}')["viec"])


@ca("v1227 đưa trợ lý số Kiểm bánh, câu nêu bánh đang có thì Sales duyệt")
def _ai():
	mon = [{"ma": "A12", "ten": "Bánh Ổ Thử Một, size 12cm", "goc": "Thử Một", "con": 2}, {"ma": "C", "ten": "Hết", "goc": "Hết", "con": 0}]
	k = B.khoi_ai(mon)
	dung("có mã, tên, số; bỏ bánh hết", "A12 | Bánh Ổ Thử Một, size 12cm | 2" in k and "C | " not in k)
	dung("hết bánh thì nói hết", "không còn bánh nào" in B.khoi_ai([]))
	ten = ["Thử Một", "Hết"]
	for cau in ("Dạ hiện tiệm đang có thử một ạ", "Dạ tiệm có Thử Một ạ.", "Thử Một bên em còn nha", "Yes, we have Thử Một", "Dạ bánh Hết vẫn còn ạ"):
		dung("chờ duyệt: " + cau, B.khang_dinh_con(cau, ten))
	dung("khách hỏi còn không, đáp trống tên", B.khang_dinh_con("Dạ Thử Một 600.000 đ ạ", ten, ["Thử Một còn không em"]))
	dung("khách hỏi chung bánh có sẵn thì luôn chờ, kể cả chưa đọc được bảng", B.khang_dinh_con("Dạ mời Quý khách xem ạ", [], ["hôm nay bánh nào có sẵn"]))
	for hoi, dap in (("Thử Một còn không em?", "Dạ còn ạ, mình muốn lấy cỡ nào?"), ("bánh này còn không em", "Dạ mình lấy cỡ nào ạ?"),
			("banh nay con ko e", "Dạ mình lấy cỡ nào ạ?"), ("hôm nay có Thử Một không", "Dạ hôm nay bếp có làm ạ"), ("mẫu này được không", "Dạ có ạ"),
			("Mẫu này có sẵn không", "Dạ 600.000 đ ạ"), ("ảnh", "Dạ bên em đang có mẫu này ạ")):
		dung("chờ duyệt, hỏi: %s, đáp: %s" % (hoi, dap), B.khang_dinh_con(dap, ten, [hoi]))
	dung("bánh cho con thì không phải hỏi còn", not B.khang_dinh_con("Dạ bé thích vị gì ạ?", ten, ["bánh sinh nhật cho con chị"]))
	dung("chỉ tả vị, nói cỡ thì vẫn tự gửi được", not B.khang_dinh_con("Dạ Thử Một vị cam, cỡ 16cm ạ", ten, ["Thử Một vị gì"]))
	dung("câu hỏi ngày nhận thì không", not B.khang_dinh_con("Dạ Quý khách cần bánh ngày nào ạ?", ten))


@ca("v1227 bảng tra của màn Đơn hàng Madeleine: gộp cỡ, ba tình trạng, bỏ mã sỉ")
def _gop():
	tach = lambda s: (s.split("|")[0], int(s.split("|")[1]) if "|" in s else 0)  # noqa: E731
	dong = [{"ma_hang": "H", "ten_banh": "Hết hẳn"}, {"ma_hang": "A16", "ten_banh": "Một|16", "cho_chot": 1}, {"ma_hang": "A12", "ten_banh": "Một|12"},
		{"ma_hang": "M", "ten_banh": "Mai có"}, {"ma_hang": "BAWS01", "ten_banh": "Sỉ"}, {"ma_hang": "A12", "ten_banh": "Một|12"}]
	r = B.gop(dong, [0, 2, 1, 0, 9, 1], {"A16": {"ten": "Một|16", "gia": 700000, "anh": "/a.jpg"}}, {"M": 4}, tach)
	la("thứ tự và tình trạng", [(g["ten"], g["loai"], g["con"], g["mai"]) for g in r], [("Một", "co", 4, 0), ("Mai có", "mai", 0, 4), ("Hết hẳn", "het", 0, 0)])
	la("cỡ nhỏ trước, một mã hai dòng thì cộng", [(s["cm"], s["con"], s["giu"], s["gia"]) for s in r[0]["co"]], [(12, 2, 0, 0), (16, 2, 1, 700000)])
	la("ảnh lấy cỡ nào có", r[0]["anh"], "/a.jpg")


@ca("v1227 máy chủ: việc hiện ngay, khiếu nại thì không, Kiểm bánh lỗi thì gợi ý cũ còn nguyên")
def _may_chu():
	from vagabond import hop_thu_don as D

	cu = [{"ma": "gui_mon", "mon": ["C12"], "chu": "Gửi món"}]
	tin = ["hôm nay có bánh nào sẵn em"]
	with um.patch.object(B, "_tin_chua_tra_loi", lambda ht: tin), um.patch.object(D, "_banh_dang_co", lambda: {"nhom": NHOM}), \
			um.patch.object(B, "con_theo_ma", lambda: {"C12": 0}):
		la("đứng đầu", [v["ma"] for v in B.them_viec("HT-1", "Hỏi mua", cu, {"C12": "Hết"})], ["co_san", "gui_mon"])
		la("khiếu nại", B.viec_goi_y("HT-1", "Khiếu nại"), [])
		with um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), um.patch.object(D, "_banh_dang_co", lambda: 1 / 0), \
				um.patch.object(frappe, "get_traceback", lambda: "", create=True):
			la("Kiểm bánh lỗi: giữ gợi ý cũ", B.them_viec("HT-1", "", cu, {}), cu)
			la("Kiểm bánh lỗi: trợ lý vẫn chạy", B.mon_cho_ai(), None)


@ca("v1227 trợ lý soạn: nhận số Kiểm bánh ở phần đổi theo lượt; nêu bánh đang có thì chờ Sales duyệt")
def _soan():
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as T

	thay = []
	mon = [{"ma": "P1", "ten": "Panettone Thử", "goc": "Panettone Thử", "con": 3}]

	def chay(cau, co, ten=("Panettone Thử",), moi=0, hoi="Panettone vị gì em"):
		kho = T._kho()
		from vagabond import hop_thu_tro_ly as tl
		from vagabond import mo_hinh_ai
		from vagabond import tro_ly_tu_lieu as TL

		that = mo_hinh_ai.HaiPhan
		with um.patch.object(B, "mon_cho_ai", lambda: co), um.patch.object(B, "ten_tren_bang", lambda: list(ten)), \
				um.patch.object(TL, "bat", lambda c: moi), um.patch.object(TL, "dung_hai_phan", lambda *a: [("ổn định", "tư liệu mới")]), \
				um.patch.object(mo_hinh_ai, "HaiPhan", lambda a, b: thay.append((a, b)) or that(a, b)):
			dung("có hàm soạn", bool(tl.soan))
			return [x for x in T._soan(kho, cau, [hoi], xung="anh") if x == cau["tra_loi"]]

	def cau(chu):
		return {"tra_loi": chu, "chu_de": "hoi_vi", "can_nguoi": False}
	co = cau("Dạ hiện tiệm đang có Panettone Thử ạ.")
	la("nêu bánh đang có: không tự gửi", chay(co, mon), [])
	dung("số nằm ở phần đổi theo lượt, không đụng phần cache", "P1 | Panettone Thử | 3" in thay[-1][1] and "BÁNH CÓ SẴN" not in thay[-1][0])
	la("chỉ nói có: không tự gửi", chay(cau("Dạ tiệm có Panettone Thử ạ."), mon), [])
	la("bật tư liệu mới: vẫn không tự gửi", chay(co, mon, moi=1), [])
	la("bánh đã hết mà câu nói còn: không tự gửi", chay(cau("Dạ Panettone Thử vẫn còn ạ."), []), [])
	la("khách hỏi chung bánh có sẵn: không tự gửi", chay(cau("Dạ mời anh xem ạ."), mon, hoi="hôm nay bánh nào có sẵn"), [])
	la("hỏi đích danh, đáp ngắn không nêu tên: không tự gửi", chay(cau("Dạ còn ạ, anh muốn lấy cỡ nào?"), [], hoi="Panettone Thử còn không em?"), [])
	la("câu tả vị vẫn tự gửi, cả hai cách đưa tư liệu", [len(chay(cau("Dạ Panettone Thử mềm thơm bơ ạ."), mon, moi=x)) for x in (0, 1)], [1, 1])
	la("không đọc được Kiểm bánh: câu tả vị vẫn chạy như cũ", len(chay(cau("Dạ Panettone Thử mềm thơm bơ ạ."), None, ())), 1)
	dung("và không đưa khối bánh có sẵn", "BÁNH CÓ SẴN" not in thay[-1][1])


@ca("v1227 màn: nút trong Gợi ý mở Gửi món đã tick sẵn; bảng Bánh có sẵn")
def _man():
	tep = os.path.join(os.path.dirname(__file__), "hanh_vi", "tra_banh_1227.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + (r.stderr or "")[-300:], r.returncode == 0)
	kq = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {"loi": 1}
	dung("đủ phép: %s" % kq.get("loi", ""), len(kq) >= 10)
	for k, v in kq.items():
		la("màn: " + k, v, True)
