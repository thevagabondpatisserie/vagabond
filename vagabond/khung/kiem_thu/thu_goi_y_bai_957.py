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
		he = json.dumps(n["he"][0], ensure_ascii=False)
		la("Codex #944: lời dặn riêng, không đòi JSON theo kênh", (g.LOI_DAN.split("\n")[0] in he, "TRẢ LỜI" in he, '"fb' in he or 'fb\\"' in he), (True, False, False))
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


# ------------------------------------------------------------ Điền giúp cả bài

CTA = ["🛒 Đặt bánh online ở trang tiệm", "📩 Gửi hồ sơ qua email tuyển dụng"]


def _dien(doc, tra, quen=(), khac=(), the_cu=("giangsinh", "banhkem"), cta=None, luu=None):
	"""Chạy dien_giup với AI giả. cta: {mã chủ đề: [câu]}; quen: kênh các bài cũ cùng chủ đề."""
	t7._co_tuyen_dung_ai()
	bang = cta if cta is not None else {"CD-8": [CTA[0]], "CD-11": [CTA[1]]}
	hoi = []

	def _khac(*a, **k):
		hoi.append(k)
		return list(khac)
	with um.patch.object(x, "_chu_de_gon", lambda: CDS), um.patch.object(x, "_the_da_dung", lambda: list(the_cu)), \
			um.patch.object(x, "_kenh_bai_chu_de", lambda ma, cd: [list(b) for b in quen]), um.patch.object(x, "_bai_khac", _khac), \
			um.patch.object(x, "hieu_chu_de", lambda ma: x.HIEU_VGB), um.patch.object(x, "luu", luu or x.luu), \
			um.patch.object(x.frappe, "get_all", lambda dt, **k: [t4._Dong(name=c["ma"], cta="\n".join(bang.get(c["ma"], []))) for c in CDS], create=True):
		ra, n = t7._ai(doc, json.dumps(tra) if isinstance(tra, dict) else tra, ham=x.dien_giup, ma=doc.name, ban_luu=doc.ban_luu)
	n["hoi_gio"] = hoi
	return ra, n


def _trong(**k):
	return t4._Bai(**dict({"y_chinh": "Bánh khúc cây Giáng sinh", "tieu_de": "Bánh khúc cây Giáng sinh", "tieu_de_tay": 0, "kenh": [],
		"kenh_chon": "fb,ig,th,zl", "chu_de": None, "the_bai": "", "chan_bai": "", "anh": []}, **k))


TRA = {"tieu_de": ["Khúc cây đêm lễ", "Hai", "Ba"], "chu_de": [8], "the": ["#GiangSinh", "Khúc Cây", "mot", "hai", "ba"], "chan_bai": 1}


@ca("v957 Điền giúp cả bài: điền đủ ô trống trong một lần ghi, một lượt AI, không duyệt, không đăng; chữ kênh để lượt sau")
def _dien_du():
	doc = _trong()
	ra, n = _dien(doc, TRA, quen=[["fb", "ig"], ["fb", "ig", "gg"], ["fb"]])
	la("ô đã điền", ra["da_dien"], [["Tiêu đề", "Khúc cây đêm lễ"], ["Chủ đề", "Seasonal Item"], ["Thẻ", "#giangsinh #khuccay #mot"],
		["Lúc đăng", "07:30 ngày 17/11"], ["Chân bài", CTA[0]]])
	la("trên bài", (doc.tieu_de, doc.tieu_de_tay, doc.chu_de, doc.the_bai, doc.kenh_chon, str(doc.hen_luc)[:16], doc.chan_bai),
		("Khúc cây đêm lễ", 1, "CD-8", "#giangsinh #khuccay #mot", "fb,ig,th,zl", "2026-11-17 07:30", CTA[0]))
	la("một lần ghi, một lượt AI", (len(n["luu"]), n["luot"], doc.ban_luu), (1, 1, 4))
	la("vẫn là nháp, không gọi kênh nào", (doc.trang_thai, n["goi"], n["xep"]), (x.TT_NHAP, [], []))
	la("kênh chỉ có chân bài vẫn là chưa có chữ", ra["bai"]["kenh_trong"], ["fb", "ig", "th", "zl"])
	la("tiêu đề còn lại để đổi", ra["goi_y"], {"y_chinh": doc.y_chinh, "tieu_de": ["Hai", "Ba"]})
	dung("giờ tính cả bài nháp khác", x.TT_NHAP in n["hoi_gio"][0]["trang_thai"])


@ca("v957 Điền giúp cả bài: ô người soạn đã điền giữ nguyên từng ô; đủ hết thì không gọi AI, không ghi")
def _giu_tay():
	doc = _trong(tieu_de="Tên tôi đặt", tieu_de_tay=1, chu_de="CD-3", the_bai="#cuatoi", hen_luc="2026-11-20 09:00:00", kenh_chon="fb,gg")
	ra, n = _dien(doc, TRA, quen=[["ig"]] * 5, cta={"CD-3": []})
	la("không đụng", (doc.tieu_de, doc.chu_de, doc.the_bai, doc.hen_luc, doc.kenh_chon, ra["da_dien"]), ("Tên tôi đặt", "CD-3", "#cuatoi", "2026-11-20 09:00:00", "fb,gg", []))
	la("không AI, không ghi", (n["luot"], n["luu"]), (0, []))
	mot = _trong(tieu_de="Tên tôi đặt", tieu_de_tay=1, the_bai="#cuatoi")
	ra, n = _dien(mot, TRA)
	la("chỉ thiếu chủ đề: vẫn hỏi AI nhưng không đè tiêu đề, thẻ", (n["luot"], mot.tieu_de, mot.the_bai, mot.chu_de, ra["goi_y"]["tieu_de"]), (1, "Tên tôi đặt", "#cuatoi", "CD-8", []))
	co = _trong(kenh=[t4._Dong(ma_kenh="fb", chu="Chữ tôi viết", trang_thai=x.K_CHUA)])
	ra, n = _dien(co, TRA, quen=[["ig"]] * 5)
	la("đã viết chữ: không đổi kênh, không chèn chân bài", (co.kenh_chon, co.chan_bai, co.dong("fb").chu), ("fb,ig,th,zl", "", "Chữ tôi viết"))
	la("kênh còn trống", ra["bai"]["kenh_trong"], ["ig", "th", "zl"])
	dung("không xin chân bài", "<chan_bai>" not in n["noi"][0][0]["text"])


@ca("v957 Điền giúp cả bài: máy khác vừa sửa thì không gọi AI, không ghi; sửa trong lúc AI đọc cũng không ghi đè; nội dung trống, AI hỏng")
def _dien_xung_dot():
	doc = _trong()
	t7._co_tuyen_dung_ai()
	ra, n = t7._ai(doc, "{}", ham=x.dien_giup, ma=doc.name, ban_luu=1)
	la("bản cũ", (ra["xung_dot"], n["luot"], n["luu"]), (1, 0, []))
	that = x.luu

	def _luu_sau_khi_nguoi_khac_sua(**k):
		doc.ban_luu += 1
		return that(**k)
	ra, n = _dien(doc, TRA, luu=_luu_sau_khi_nguoi_khac_sua)
	la("sửa trong lúc AI đọc", (ra["xung_dot"], n["luu"], doc.chu_de), (1, [], None))
	nem("trống", lambda: _dien(_trong(y_chinh=" "), TRA))
	nem("Story", lambda: _dien(_trong(kieu=x.KIEU_STORY), TRA))
	hong = _trong()
	ra, n = _dien(hong, "xin lỗi")
	la("hỏng cả hai lượt: báo cho màn biết", (n["luot"], ra["ai_hong"]), (2, 1))
	la("AI trả hỏng: chủ đề lấy theo chữ, giờ vẫn có, tiêu đề về dòng đầu", ([d[0] for d in ra["da_dien"]], hong.chu_de, hong.tieu_de_tay), (["Chủ đề", "Lúc đăng"], "CD-8", 0))


@ca("v978 (thử trên site 23/12): AI trả lời hỏng một lần thì tự hỏi lại, điền đủ ô, không báo hỏng; Gợi ý tiêu đề cũng vậy")
def _hoi_lai():
	for ham, goi in ((x.dien_giup, _dien), (x.goi_y_ai, None)):
		doc, dem = _trong(), []

		def tra_loi(*a, **k):
			dem.append(k.get("he"))
			return "xin lỗi" if len(dem) == 1 else json.dumps(TRA)
		with um.patch.object(x, "_goi_ai", tra_loi):
			if goi:
				ra, _ = goi(doc, TRA)
				la("đủ ô", ([d[0] for d in ra["da_dien"]], ra["ai_hong"]), (["Tiêu đề", "Chủ đề", "Thẻ", "Lúc đăng", "Chân bài"], 0))
			else:
				with um.patch.object(x, "_chu_de_gon", lambda: CDS):
					la("tiêu đề", t7._ai(doc, "", ham=ham, ma=doc.name)[0]["tieu_de"], TRA["tieu_de"])
		la("đúng hai lượt, cùng lời dặn", dem, [g.LOI_DAN] * 2)


@ca("v978 Điền giúp cả bài: kênh chủ đề hay đăng thì tích thêm, kênh đang tích không bị bỏ")
def _them_kenh():
	doc = _trong()
	ra, _ = _dien(doc, TRA, quen=[["ig", "gg"]] * 3)
	la("thêm Google, giữ Facebook", doc.kenh_chon, "fb,ig,th,zl,gg")
	la("bảng chỉ ghi kênh thêm", [d for d in ra["da_dien"] if d[0].startswith("Kênh")], [["Kênh thêm", x.KENH["gg"]["ten"]]])
	it = _trong()
	ra, _ = _dien(it, TRA, quen=[["ig"]] * 5)
	la("chủ đề ít dùng Facebook: vẫn giữ", (it.kenh_chon, any(d[0].startswith("Kênh") for d in ra["da_dien"])), ("fb,ig,th,zl", False))


@ca("v957 phép thuần của Điền giúp: giờ vàng kịp duyệt và không trùng, thói quen kênh từ ba bài, thẻ cũ trước thẻ mới, chân bài đúng chủ đề")
def _dien_thuan():
	import datetime as dt
	bg = dt.datetime(2026, 12, 31, 18, 45)
	v = ["19:30", "07:30", "11:30"]
	la("còn 45 phút là không kịp, sang năm mới", x.gio_de_xuat(v, ["fb"], [], bg), "2027-01-01 07:30")
	la("đúng một tiếng thì kịp", x.gio_de_xuat(v, ["fb"], [], bg.replace(minute=30)), "2026-12-31 19:30")
	b = [{"name": "A", "luc": "2027-01-01 08:00:00", "kenh": ["fb"]}]
	la("trùng cùng kênh", (x.gio_de_xuat(v, ["fb"], b, bg), x.gio_de_xuat(v, ["ig"], b, bg)), ("2027-01-01 11:30", "2027-01-01 07:30"))
	kin = [{"name": "K", "luc": (bg.replace(hour=0, minute=0) + dt.timedelta(hours=i)).strftime("%Y-%m-%d %H:%M:%S"), "kenh": ["fb"]} for i in range(24 * 16)]
	la("kín hai tuần", x.gio_de_xuat(v, ["fb"], kin, bg), "")
	la("chưa khai giờ vàng", x.gio_de_xuat([], ["fb"], [], bg), "")
	la("hai bài chưa là thói quen", g.kenh_thoi_quen([["fb"], ["fb"]], ("fb", "ig")), [])
	la("đúng nửa số bài thì tính", g.kenh_thoi_quen([["fb"], ["fb", "ig"], ["fb", "ig"], ["fb"]], ("fb", "ig", "th")), ["fb", "ig"])
	t = lambda ds: g.doc_the(json.dumps({"the": ds}), ["banhkem", "noel"])  # noqa: E731
	la("cũ trước, mới tối đa hai, bỏ ký tự lạ", t(["#moi1", "moi-2", "moi3", "#Noel", "bánhkem", "12", 5]), ["noel", "banhkem", "moi1", "moi2"])
	la("sai dạng", [t("noel"), g.doc_the("hỏng", []), g.doc_the("{}", [])], [[], [], []])
	la("chân bài", [g.doc_chan_bai(json.dumps({"chan_bai": s}), CTA) for s in (1, "2", 0, 3, None, True, "x")], [CTA[0], CTA[1], "", "", "", "", ""])
	la("chân bài của chủ đề khác thì bỏ", _dien(_trong(), dict(TRA, chan_bai=2))[1] and _dien_cta_khac(), "")
	la("kênh chưa chữ", x.kenh_chua_chu({"fb": {"chu": "\n" + CTA[0]}, "ig": {"chu": "Có chữ"}}, ["fb", "ig", "zl"], CTA[0]), ["fb", "zl"])


def _dien_cta_khac():
	doc = _trong()
	_dien(doc, dict(TRA, chan_bai=2))
	return doc.chan_bai


@ca("v957 soan_ai chi_trong: chỉ viết kênh chưa có chữ, giữ chữ và tiêu đề Zalo người soạn; đủ chữ thì không gọi AI; bấm AI soạn chữ thường vẫn viết lại")
def _chi_trong():
	t7._co_tuyen_dung_ai()
	tra = json.dumps({"fb": {"chu": "AI fb"}, "zl": {"tieu_de": "AI đặt", "chu": "AI zl"}})

	def bai():
		return _trong(kenh_chon="fb,zl", kenh=[t4._Dong(ma_kenh="fb", chu="Chữ tôi", trang_thai=x.K_CHUA), t4._Dong(ma_kenh="zl", chu="", tieu_de="Tên Zalo tôi", trang_thai=x.K_CHUA)])
	d = bai()
	with um.patch.object(x, "hieu_chu_de", lambda ma: x.HIEU_VGB):
		_, n = t7._ai(d, tra, ham=x.soan_ai, ma=d.name, ban_luu=3, chi_trong=1)
		la("chỉ kênh trống", (d.dong("fb").chu, d.dong("zl").chu, d.dong("zl").tieu_de), ("Chữ tôi", "AI zl", "Tên Zalo tôi"))
		_, n = t7._ai(d, tra, ham=x.soan_ai, ma=d.name, ban_luu=4, chi_trong="1")
		la("đủ chữ: không gọi AI", (n["luot"], n["luu"]), (0, []))
		d2 = bai()
		ra, n = t7._ai(d2, tra, ham=x.soan_ai, ma=d2.name, ban_luu=1, chi_trong=1)
		la("bản cũ: không gọi AI", (ra["xung_dot"], n["luot"]), (1, 0))
		t7._ai(d2, tra, ham=x.soan_ai, ma=d2.name, ban_luu=3)
		la("nút soạn chữ thường", (d2.dong("fb").chu, d2.dong("zl").tieu_de), ("AI fb", "AI đặt"))
