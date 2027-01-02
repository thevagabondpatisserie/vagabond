# -*- coding: utf-8 -*-
"""Anh Việt 02/01/2027: "Sau này chỉ việc thêm vào thôi". Thêm câu mẫu ngay trên app, trợ lý dùng từ tin sau. Dữ liệu giả.
Lưu thật, quyền thật, bản vá nạp sẵn: kiem_that/thu_them_cau_mau_1422.py."""

from unittest import mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond import tro_ly_tu_lieu as TL
from vagabond import tro_ly_tu_lieu_thuan as T


@ca("v1422 ô thêm câu mẫu: mỗi dòng một câu, bỏ số thứ tự và câu lặp, ngoặc nhọn thành ngoặc vuông, câu quá ngắn báo lại")
def _tach():
	la("dán danh sách", T.tach_cau_them("1. Dạ tiệc mấy người ạ?\n\n- Dạ nhận <ngày> nha chị.\n12) Dạ tiệc  mấy người ạ?\n  • Dạ em gửi [giá] ạ."),
		(["Dạ tiệc mấy người ạ?", "Dạ nhận [ngày] nha chị.", "Dạ em gửi [giá] ạ."], []))
	la("số ở đầu câu không phải số thứ tự thì giữ", T.tach_cau_them("16cm là vừa 6 người ạ.")[0], ["16cm là vừa 6 người ạ."])
	la("ngắn, dài", [len(x) for x in T.tach_cau_them("Dạ\n" + "a" * 501)], [0, 2])
	la("rỗng", (T.tach_cau_them(None), T.tach_cau_them(" \n ")), (([], []), ([], [])))


@ca("v1422 câu tự thêm vào phần không đổi của lời dặn, đủ câu, kèm lúc nào dùng; không có câu thì lời dặn y như cũ")
def _khoi():
	ds = [{"chu_de": "hoi_gia", "khi_nao": "Khách chê giá", "cau": "Dạ em hiểu ạ."}, {"chu_de": "", "khi_nao": None, "cau": "Dạ em cảm ơn chị."}]
	k = T.khoi_tu_them(ds)
	dung("hai dòng", "- [Hỏi giá] (Khách chê giá) Dạ em hiểu ạ.\n- [Chung] Dạ em cảm ơn chị.\n" in k)
	la("không có", T.khoi_tu_them([]), "")
	nhieu = [{"chu_de": "", "khi_nao": "", "cau": "Câu số %d ạ" % i} for i in range(42)]
	la("đủ 42 câu, không chỉ 8", T.khoi_tu_them(nhieu).count("Câu số"), 42)
	with um.patch.object(TL.frappe, "get_all", lambda *a, **b: [{"cau": "mới"}, {"cau": "cũ"}], create=True):
		la("xếp theo lúc thêm", [x["cau"] for x in TL.cau_tu_them()], ["cũ", "mới"])


@ca("v1422 câu soạn còn chỗ chưa điền thì không được tự gửi; câu thường không bị giữ nhầm")
def _cho_trong():
	la("còn chỗ trống", [T.con_cho_trong(x) for x in ("Dạ giá [giá đang bán] ạ", "Em chào chị [tên]", "[ngày] hết rồi ạ")], [True] * 3)
	la("câu thường", [T.con_cho_trong(x) for x in ("Dạ ổ 16cm 620.000 đ ạ", "", None, "Dạ [ ạ", "[]")], [False] * 5)

	# Chạy thật lượt soạn ở chế độ Tự động: còn chỗ trống thì nằm chờ Sales.
	from vagabond.khung.kiem_thu.thu_skill_tra_loi_1334 import _chay

	kq = {"tra_loi": "Dạ em chào chị.", "chu_de": "hoi_vi", "can_nguoi": False}
	goi, _, cho, _ = _chay(kq, ["Bánh ngọt không em"])
	la("câu đủ chữ: tự gửi", (goi, len(cho)), (["Dạ em chào chị."], 0))
	goi, _, cho, _ = _chay(dict(kq, tra_loi="Dạ em chào chị [tên]."), ["Bánh ngọt không em"])
	la("còn [tên]: không gửi, chờ Sales", (goi, [x["noi_dung"] for x in cho]), ([], ["Dạ em chào chị [tên]."]))


@ca("v1422 42 câu nạp sẵn: đúng luật chữ trong chat, không tên khách, đọc lại từ ô thêm vẫn y nguyên")
def _nap_san():
	from vagabond.patches.v1422_cau_mau_da_duyet import CAU_GIAM_DOC_DUYET as CAU

	la("số câu, dùng khi nào không trùng", (len(CAU), len({x[1] for x in CAU}), len({x[2] for x in CAU})), (42, 42, 42))
	la("chủ đề có thật", [x[0] for x in CAU if x[0] not in T.t.TEN_CHU_DE], [])
	la("qua ô thêm không đổi chữ", T.tach_cau_them("\n".join(x[2] for x in CAU)), ([x[2] for x in CAU], []))
	la("không bị che nhầm", [x[2] for x in CAU if T.che(x[2]) != x[2]], [])
	la("dùng khi nào vừa ô", [x[1] for x in CAU if len(x[1]) > 120], [])
	cam = ("quý khách", "chiếc", "câu chuyện", "kính chào", "chị hà", "chị lan", "thu hà", "\u2014", "\u2013")
	la("chữ không dùng", [x[2] for x in CAU if any(c in x[2].lower() for c in cam)], [])
