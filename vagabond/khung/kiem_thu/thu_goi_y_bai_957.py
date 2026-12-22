# -*- coding: utf-8 -*-
"""v957 Bài đăng: tiêu đề riêng của bài và hệ thống đoán chủ đề (anh Việt 22/12/2026).

Ca chốt:
  - đoán chủ đề: bài Giáng sinh ra Seasonal Item; "không ưu đãi" không thành khuyến mãi;
    "trả" không thành "trà"; chân bài, chữ chung chung không đoán bừa; chủ đề Marketing tự
    tạo khớp theo tên; đủ mười hai chủ đề gieo sẵn đều có bộ chữ;
  - tiêu đề người đặt không bị dòng đầu nội dung đè ở MỌI đường ghi (tự lưu, Chép xuống,
    AI ghi chữ, đổi câu mở); xoá trắng thì về dòng đầu; bài cũ nhập từ tệp giữ tên tệp;
  - AI gợi ý: chỉ trả lựa chọn, không ghi bài; số chủ đề ngoài danh sách bị bỏ.
"""

import json
import unicodedata
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import bai_dang as x  # noqa: E402
from vagabond import goi_y_bai as g  # noqa: E402
from vagabond.khung.kiem_thu import thu_ai_bai_dang_774 as t7  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_664 as t4  # noqa: E402

CDS = [{"ma": "CD-%d" % i, "ten": ten, "bt": bt, "hieu": "vagabond"} for i, (bt, ten) in enumerate(x.CHU_DE_GIEO, 1)]


def _ten(y, **k):
	return [d["ten"] for d in g.doan_chu_de(y, k.pop("cds", CDS), **k)]


@ca("v957 đoán chủ đề: đúng loại bài đứng đầu, kèm lý do; mọi chủ đề gieo sẵn đều có bộ chữ nhận biết")
def _doan():
	la("mười hai chủ đề có bộ chữ", sorted(g.TU_CHU_DE), sorted(x.bo_dau(t) for _, t in x.CHU_DE_GIEO))
	noel = "Cành thông và cam sấy trải dọc bàn tiệc. Không gian ấm cúng trong mùa Giáng sinh, thực khách nếm bánh khúc cây ngày Giáng sinh và năm mới."
	la("bài tiệc Giáng sinh (dạng bài anh gửi)", sorted(_ten(noel)), ["Không gian - Địa điểm", "Seasonal Item"])
	dung("có lý do", "giáng sinh" in [d for d in g.doan_chu_de(noel, CDS) if d["ten"] == "Seasonal Item"][0]["vi"])
	for y, mong in (("Croissant bơ Pháp ra lò mỗi sáng", "Giới thiệu bánh nướng"), ("Tuyển dụng thợ bánh ca sáng", "Tin tuyển dụng"),
			("Mille crepe dâu cho sinh nhật", "Giới thiệu bánh ổ"), ("Entremet đào, lớp mousse nhẹ", "Giới thiệu entremet"),
			("Matcha latte đá, món nước tuần này", "Giới thiệu món nước mới"), ("Set bánh cuối tuần cho hai người", "Weekend Set"),
			("Giảm giá 20% bánh sáng", "Chương trình khuyến mãi"), ("Nguồn gốc của bánh sừng bò", "Sharing - Kiến thức"), ("Lớp học Sonneto tháng tới", "Sonneto Social")):
		la(y, _ten(y)[:1], [mong])


@ca("v957 đoán chủ đề, bẫy: không ưu đãi, trả và trà, dấu tách rời, chữ không căn cứ, Story, chủ đề tự tạo, tối đa ba")
def _bay():
	la("không ưu đãi không phải khuyến mãi", _ten("Croissant mới, không ưu đãi, không có giảm giá"), ["Giới thiệu bánh nướng"])
	la("trả khác trà", _ten("Quý khách trả bánh, uống thử"), [])
	la("bún tét khác Tết", _ten("bánh bị tét"), [])
	la("dấu tách rời từ điện thoại vẫn nhận", _ten(unicodedata.normalize("NFD", "Mùa Giáng sinh")), ["Seasonal Item"])
	la("kiểu dấu cũ, mới như nhau", g.chuan_chu("khóa học Hòa"), g.chuan_chu("khoá học Hoà"))
	la("không căn cứ thì không đoán", [_ten(y) for y in ("", None, "Bánh mới hôm nay", "Đặt bánh online, nhắn tin 9 Trần Cao Vân")], [[], [], [], []])
	la("nằm trong từ khác thì không tính", _ten("historyboard"), [])
	la("Story chưa có chữ", _ten("", story=True), ["Content cho Story"])
	la("tiêu đề cũng được đọc", _ten("Món mới", tieu_de="Halloween ở tiệm"), ["Seasonal Item"])
	tu_tao = CDS + [{"ma": "CD-99", "ten": "Hậu trường xưởng", "bt": "🎬", "hieu": "vagabond"}]
	la("chủ đề tự tạo khớp tên", _ten("Hậu trường xưởng buổi sáng", cds=tu_tao), ["Hậu trường xưởng"])
	la("không quá ba", len(_ten("Croissant, entremet, latte, giáng sinh, tuyển dụng, cuối tuần")), 3)
	la("không có chủ đề nào", g.doan_chu_de("Giáng sinh", []), [])


@ca("v957 tiêu đề thuần: có cờ là người đặt; bài cũ tên khác dòng đầu (tên tệp) là người đặt; tên bằng dòng đầu là tự lấy")
def _thuan():
	la("cờ", x.la_ten_tay(1, "Cheesecake", "Cheesecake", {}), True)
	la("tự lấy", x.la_ten_tay(0, "Cheesecake", "Cheesecake\nngon", {}), False)
	la("bài cũ tên tệp", x.la_ten_tay(None, "Giang sinh", "Bánh khúc cây", {}), True)
	la("chưa có nội dung, chưa có tên", [x.la_ten_tay(0, "", "Bánh", {}), x.la_ten_tay(0, "Cũ", "", {})], [False, False])
	la("chuẩn tiêu đề", g.chuan_tieu_de("  A \n B \u2014 C  "), "A B - C")
	la("cắt trần", len(g.chuan_tieu_de("a" * 300)), g.TRAN_TIEU_DE)


def _luu(doc, thay):
	return t4._chay(doc, x.luu, ma=doc.name, ban_luu=doc.ban_luu, thay=json.dumps(thay))[0]["bai"]


@ca("v957 tự lưu: đặt tiêu đề rồi sửa nội dung thì tiêu đề giữ; xoá trắng thì về dòng đầu và theo nội dung tiếp; bài cũ nhập tệp giữ tên")
def _tu_luu():
	doc = t4._Bai()
	b = _luu(doc, {"y_chinh": "Panettone mặn"})
	la("chưa đặt: theo dòng đầu", (b["tieu_de"], b["ten_tay"]), ("Panettone mặn", 0))
	b = _luu(doc, {"tieu_de": " Tiệc  Giáng sinh "})
	la("đặt", (b["tieu_de"], b["ten_tay"], doc.y_chinh), ("Tiệc Giáng sinh", 1, "Panettone mặn"))
	b = _luu(doc, {"y_chinh": "Dòng đầu khác hẳn"})
	la("sửa nội dung: giữ", (b["tieu_de"], b["ten_tay"]), ("Tiệc Giáng sinh", 1))
	b = _luu(doc, {"tieu_de": "  "})
	la("xoá trắng", (b["tieu_de"], b["ten_tay"]), ("Dòng đầu khác hẳn", 0))
	b = _luu(doc, {"y_chinh": "Lại đổi"})
	la("theo nội dung tiếp", b["tieu_de"], "Lại đổi")
	trong = t4._Bai(y_chinh="", kenh=[], tieu_de="Cũ")
	la("xoá trắng khi chưa có nội dung: không giữ tên cũ", _luu(trong, {"tieu_de": ""})["tieu_de"], "")
	cu = t4._Bai(tieu_de="Tên tệp Word", y_chinh="Bánh khúc cây")
	la("bài cũ nhập tệp", (_luu(cu, {"y_chinh": "Bánh khúc cây, bản hai"})["tieu_de"], cu.tieu_de_tay), ("Tên tệp Word", 1))


@ca("v957 mọi đường ghi khác giữ tiêu đề người đặt: Chép xuống, AI ghi chữ, đổi câu mở bài")
def _moi_duong():
	t7._co_tuyen_dung_ai()
	d1 = t4._Bai(tieu_de="Tên riêng", tieu_de_tay=1)
	d1.dong("fb").goc_bam = x.bam_goc("gốc cũ")
	t4._chay(d1, x.dong_bo_goc, ma=d1.name, ban_luu=3, cach="chep")
	la("Chép xuống", (d1.tieu_de, d1.dong("fb").chu), ("Tên riêng", "Cheesecake"))
	d2 = t4._Bai(tieu_de="Tên riêng", tieu_de_tay=1)
	t7._ai(d2, json.dumps({"fb": {"chu": "Chữ AI"}}), ham=x.viet_lai_ai, ma=d2.name, ban_luu=3, kenh="fb", nhanh='["ngan"]', gop_y="")
	la("AI ghi", (d2.tieu_de, d2.dong("fb").chu), ("Tên riêng", "Chữ AI"))
	for tay, ten, mong in ((1, "Tên riêng", "Tên riêng"), (0, "Bánh fb", "Mở mới")):
		d3 = t4._Bai(tieu_de=ten, tieu_de_tay=tay, y_chinh="")
		t4._chay(d3, x.dung_mo_bai, ma=d3.name, ban_luu=3, kenh="fb", mo="Mở mới")
		la("đổi câu mở, cờ %d" % tay, (d3.tieu_de, d3.tieu_de_tay), (mong, tay))
	tep = t4._Tep("Giang_sinh.docx", t4._docx("<w:r><w:t>Bánh khúc cây</w:t></w:r>"))
	la("nhập tệp ghi cờ", t4._nhap(tep)[1][0].tieu_de_tay, 1)


@ca("v957 AI gợi ý: đọc ba tiêu đề và số chủ đề, bỏ số lạ, trùng, sai dạng; chỉ trả lựa chọn, không ghi; nội dung trống thì không gọi")
def _ai():
	t7._co_tuyen_dung_ai()
	r = g.doc_goi_y('Đây: {"tieu_de": ["\\"Tiệc \u2014 đông\\".", "Hai", "Hai", 5, "Ba", "Bốn"], "chu_de": [8, 8, 99, 0, true, "7", 1]}', CDS)
	la("tiêu đề", r["tieu_de"], ["Tiệc - đông", "Hai", "Ba"])
	la("chủ đề", [(c["ma"], c["vi"]) for c in r["chu_de"]], [("CD-8", "AI đọc bài và chọn"), ("CD-7", "AI đọc bài và chọn")])
	for hong in ("không JSON", "{hỏng}", '{"tieu_de": "chuỗi", "chu_de": null}', ""):
		la("trả lời hỏng %r" % hong, g.doc_goi_y(hong, CDS), {"tieu_de": [], "chu_de": []})
	doc = t4._Bai(y_chinh="Tiệc Giáng sinh")
	with um.patch.object(x, "_chu_de_gon", lambda: CDS):
		ra, n = t7._ai(doc, '{"tieu_de": ["Một", "Hai"], "chu_de": [8]}', ham=x.goi_y_ai, ma=doc.name)
		la("trả lựa chọn", (ra["tieu_de"], [c["ma"] for c in ra["chu_de"]], ra["y_chinh"]), (["Một", "Hai"], ["CD-8"], "Tiệc Giáng sinh"))
		la("không ghi, một lượt AI", (n["luu"], n["luot"], doc.tieu_de), ([], 1, "Cheesecake"))
		cau = n["noi"][0][0]["text"]
		dung("câu hỏi có số chủ đề, nội dung bọc thẻ ở cuối", "8. Seasonal Item" in cau and cau.endswith("<y_chinh>\nTiệc Giáng sinh\n</y_chinh>"))
		nem("nội dung trống", lambda: t7._ai(t4._Bai(y_chinh=" "), "{}", ham=x.goi_y_ai, ma="BD-26-11-0007"))
		nem("AI trả hỏng", lambda: t7._ai(t4._Bai(), "xin lỗi", ham=x.goi_y_ai, ma="BD-26-11-0007"))


@ca("v957 máy chủ trả gợi ý chủ đề cùng bài đang soạn; bài đã duyệt thì không")
def _cho_man():
	with um.patch.object(x, "_chu_de_gon", lambda: CDS):
		b = _luu(t4._Bai(), {"y_chinh": "Mùa Giáng sinh"})
		la("gợi ý theo chữ vừa lưu", [c["ma"] for c in b["goi_y_cd"]], ["CD-8"])
		doc = t4._Bai(trang_thai=x.TT_XONG, y_chinh="Giáng sinh")
		la("bài khoá", t4._chay(doc, lambda: x._cho_man(doc))[0]["bai"]["goi_y_cd"], [])
