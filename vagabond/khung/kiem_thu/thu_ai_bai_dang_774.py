# -*- coding: utf-8 -*-
"""v774 AI soạn chữ bài đăng viết hay hơn, sửa được (Marketing chê "viết chán, không đổi được";
anh Việt chọn gói A + B + C ngày 10/12/2026).

Ca chốt:
  - A dữ kiện (rà #715, Ours/Greenwood): KHÔNG nạp bài cũ làm dữ kiện, vì bài không gắn
    mã món, mùa; dữ kiện chỉ từ Ý CHÍNH, bài mẫu chỉ để học giọng, lời dặn cấm lấy tên
    bánh, vị, nguyên liệu từ bài mẫu.
  - A bài mẫu theo bậc: gắn sao trước, đã duyệt hoặc đã đăng sau, bản thảo chỉ khi thiếu.
  - A lời dặn: không còn mâu thuẫn "dạy kể dữ kiện nhưng cấm mọi dữ kiện"; mức suy nghĩ
    medium cho viết bài, việc khác giữ low.
  - B sửa theo góp ý: chỉ sửa đúng một kênh, đọc chữ từ bài đã lưu; không góp ý thì không
    gọi AI; kênh chưa có chữ thì không gọi; bài vừa sửa ở máy khác thì không ghi (H8
    loại 8); câu mở bài chỉ trả lựa chọn, không ghi; chọn câu mở thì thay đúng đoạn đầu.
  - C giọng văn: Marketing lưu thì AI dùng bản lưu ĐÚNG thương hiệu; về mặc định là None;
    ô trống là mặc định (giá trị rỗng không phải lựa chọn hợp lệ cho giọng văn, H8 loại 14
    đã cân nhắc); chỉ người duyệt bài lưu được.
"""

import json
import random
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import bai_dang as x  # noqa: E402
from vagabond import mo_hinh_ai as mh  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_664 as t4  # noqa: E402

OURS = ("Ours Bûche: mousse Tiramisu, mứt cam Valencia, lớp mascarpone. " * 6).strip()
GREEN = "Greenwood Bûche, khúc gỗ hạt dẻ cười, Noel 2026."


@ca("v777 dữ kiện (rà #715): câu hỏi gửi AI không có khối bài cũ làm dữ kiện; lời dặn chỉ cho lấy dữ kiện từ Ý CHÍNH, cấm lấy từ bài mẫu")
def _khong_kien_thuc():
	q = x.cau_hoi_ai(GREEN, ["fb", "ig"], bai_mau=[OURS])
	dung("không có thẻ kien_thuc", "<kien_thuc" not in q)
	dung("bài Ours chỉ nằm trong thẻ bai_mau", q.count("mứt cam Valencia") == 6 and q.index("<bai_mau") < q.index("mứt cam") < q.index("</bai_mau>"))
	dung("câu hỏi nhắc bài mẫu không chép thông tin", "không chép thông tin sang bài mới" in q)
	for q2 in (x.cau_hoi_sua(GREEN, "ig", "Chữ ig", "Ngắn lại"), x.cau_hoi_mo_bai(GREEN, "ig", "Chữ ig")):
		dung("sửa, câu mở: không có thẻ kien_thuc", "<kien_thuc" not in q2 and "KIẾN THỨC" not in q2)
	v = x.loi_dan_ai("TỆP GIỌNG", x.HIEU_VGB)
	dung("lời dặn: dữ kiện chỉ từ Ý CHÍNH, không từ bài mẫu", "chỉ lấy từ Ý\n  CHÍNH" in v and "không lấy từ bài mẫu" in v)
	dung("lời dặn không còn khối KIẾN THỨC", "<kien_thuc>" not in v and "KIẾN THỨC\n" not in v)
	dung("bài mẫu cấm chép tên bánh, nguyên liệu", "Không chép câu, tên bánh, giá, ngày, nguyên liệu" in v)
	dung("không còn hàm chọn kiến thức", not hasattr(x, "chon_kien_thuc") and not hasattr(x, "_nguon_ai"))


@ca("v774 bài mẫu theo bậc: gắn sao trước, đã duyệt hoặc đã đăng sau, bản thảo chỉ khi thiếu")
def _bac():
	sao = ("Bài gắn sao. " * 30).strip()
	dang = [("Bài đã đăng số %d. " % i * 25).strip() for i in range(3)]
	nhap = [("Bản thảo số %d. " % i * 25).strip() for i in range(5)]
	dong = [{"chu": c, "sao": 0, "trang_thai": x.TT_NHAP} for c in nhap] + [{"chu": c, "sao": 0, "trang_thai": x.TT_XONG} for c in dang] + \
		[{"chu": sao, "sao": 1, "trang_thai": x.TT_NHAP}]
	for i in range(20):
		ra = x.chon_bai_mau_bac(dong, rng=random.Random(i))
		la("lượt %d: bài sao luôn có, bài còn lại là bài đã đăng" % i, (ra[0], ra[1] in dang, len(ra)), (sao, True, 2))
	la("bậc", [x.bac_mau(1, x.TT_NHAP), x.bac_mau(0, x.TT_HEN), x.bac_mau(0, x.TT_TAY), x.bac_mau(0, x.TT_XONG), x.bac_mau(0, x.TT_CHO)], [0, 1, 1, 1, 2])
	ra = x.chon_bai_mau_bac([{"chu": c, "sao": 0, "trang_thai": x.TT_NHAP} for c in nhap[:1]] + [{"chu": dang[0], "sao": 0, "trang_thai": x.TT_TAY}])
	la("thiếu thì xuống bản thảo, bài đã duyệt đứng trước", ra, [dang[0], nhap[0]])
	la("không có gì", x.chon_bai_mau_bac([]), [])


@ca("v774 lời dặn và mức suy nghĩ: viết bài dùng medium, việc khác giữ low; đời cũ không gửi effort")
def _muc():
	t = mh.than_yeu_cau("claude-sonnet-5-5", "he", "noi", 100, 0.7, x.MUC_AI_VIET)
	la("viết bài medium", t["output_config"], {"effort": "medium"})
	la("mặc định low", mh.than_yeu_cau("claude-sonnet-5-5", "he", "noi", 100)["output_config"], {"effort": "low"})
	la("giá trị lạ về low", mh.than_yeu_cau("claude-sonnet-5-5", "he", "noi", 100, None, "xxx")["output_config"], {"effort": "low"})
	cu = mh.than_yeu_cau("claude-sonnet-4-6", "he", "noi", 100, 0.7, "medium")
	la("đời cũ: temperature, không effort", ("output_config" in cu, cu.get("temperature")), (False, 0.7))
	v = x.LOI_DAN_AI
	dung("dặn đào sâu điều có thật khi thiếu dữ kiện", "Thiếu dữ kiện không có nghĩa là viết nhạt" in v)
	dung("ý chính đã là bài hoàn chỉnh thì giữ giọng người viết", "giữ giọng và\n  những câu hay" in v)


@ca("v774 góp ý, câu mở bài: ghép chip và chữ gõ tay; đọc ba câu mở, bỏ trùng, bỏ gạch dài; thay đúng đoạn đầu")
def _gop_y():
	la("chip và chữ", x.chuan_gop_y(["ngan", "la", "it_icon"], " mở bằng quế "), x.GOP_Y_NHANH["ngan"] + "\n" + x.GOP_Y_NHANH["it_icon"] + "\nmở bằng quế")
	la("rỗng", x.chuan_gop_y([], "  "), "")
	la("chữ quá dài bị cắt", len(x.chuan_gop_y(None, "a" * 2000)), x.TRAN_GOP_Y)
	q = x.cau_hoi_sua("Ý CHÍNH", "th", "CHỮ ĐANG CÓ", "NGẮN LẠI")
	dung("câu sửa có chữ hiện tại, góp ý, ý chính cuối", q.index("<chu_hien>\nCHỮ ĐANG CÓ") < q.index("<muon_ai_viet>\nNGẮN LẠI") < q.index("<y_chinh>\nÝ CHÍNH"))
	dung("chỉ kênh th", "chỉ kênh th" in q)
	dung("Zalo gửi kèm tiêu đề", "<tieu_de_hien>\nTD" in x.cau_hoi_sua("Y", "zl", "C", "G", tieu_de="TD"))
	m = x.cau_hoi_mo_bai("Ý", "fb", "CHỮ")
	dung("câu mở: xin ba cách, trả JSON mo", '{"mo": [' in m and "Viết 3 cách mở bài" in m)
	la("đọc câu mở", x.doc_mo_bai('Đây: {"mo": ["Một \u2014 hai", "Một - hai", "", "Ba", "Bốn", "Năm"]}'), ["Một - hai", "Ba", "Bốn"])
	la("trả lời hỏng", [x.doc_mo_bai("không JSON"), x.doc_mo_bai('{"mo": "chuỗi"}'), x.doc_mo_bai("{hỏng}")], [[], [], []])
	la("thay đoạn đầu", x.thay_mo_bai("Mở cũ.\nDòng hai.\n\nThân bài.\n\nChân bài", "Mở mới."), "Mở mới.\n\nThân bài.\n\nChân bài")
	la("một đoạn: thay dòng đầu", x.thay_mo_bai("Mở cũ.\nDòng hai.", "Mở mới."), "Mở mới.\nDòng hai.")
	la("một dòng", x.thay_mo_bai("Mở cũ.", "Mở mới."), "Mở mới.")
	la("chữ rỗng", x.thay_mo_bai("", "Mở mới."), "Mở mới.")
	la("câu mở rỗng giữ nguyên", x.thay_mo_bai("Cũ", "  "), "Cũ")


@ca("v774 giọng văn: bản lưu thắng mặc định; None, rỗng, toàn dấu cách là mặc định")
def _giong_dung():
	la("bản lưu", x.giong_dung("GIỌNG RIÊNG", "MẶC ĐỊNH"), "GIỌNG RIÊNG")
	for v in (None, "", "   \n"):
		la("về mặc định: %r" % v, x.giong_dung(v, "MẶC ĐỊNH"), "MẶC ĐỊNH")
	la("không có mặc định (Sonneto)", x.giong_dung(None, ""), "")


class _R(object):
	def __init__(self, chu, ma=200):
		self.status_code = ma
		self._chu = chu

	def json(self):
		return {"content": [{"type": "text", "text": self._chu}]}


def _ai(doc, tra, goi_ai=None, giong=None, luu_giong=None, goc_doi=None, **k):
	"""Chạy một hàm AI của bai_dang với mô hình giả trả `tra`; ghi lại câu gửi đi.
	goc_doi: nội dung gốc người duyệt sửa trong lúc AI đang viết."""
	nhat = {"he": [], "noi": [], "luot": 0, "than": []}

	def _goi(req, khoa, mo_hinh, lam, tg, *a, **k):
		than = lam("claude-sonnet-5-5")
		if goc_doi is not None:
			nhat["goc_gui"] = doc.y_chinh
			doc.y_chinh = goc_doi
		nhat["than"].append(than)
		nhat["he"].append(than["system"])
		nhat["noi"].append(than["messages"][0]["content"])
		return _R(tra), mo_hinh

	def _luot(ma):
		nhat["luot"] += 1
		return True
	ham = k.pop("ham")
	with um.patch.object(x.frappe, "get_doc", lambda *a, **kk: doc, create=True), \
			um.patch.object(x.frappe.db, "exists", lambda *a, **kk: True, create=True), \
			um.patch.object(x, "_giu_luot_ai", _luot), um.patch.object(x, "requests", object()), \
			um.patch.object(x, "_bai_mau", lambda d, h: ["MẪU"]), \
			um.patch.object(x, "_chu_de_mot", lambda ma: {"ten": "Giới thiệu bánh nướng"}), \
			um.patch.object(x, "_giong_luu", luu_giong or (lambda h: None)), \
			um.patch.object(mh, "goi", _goi), \
			um.patch("vagabond.tuyen_dung_ai._khoa_mo_hinh", lambda: ("k", "claude-sonnet-5-5"), create=True):
		ra, n2 = t4._chay(doc, ham, **k)
	nhat.update(n2)
	return ra, nhat


def _co_tuyen_dung_ai():
	import sys
	import types
	if "vagabond.tuyen_dung_ai" not in sys.modules:
		md = types.ModuleType("vagabond.tuyen_dung_ai")
		md._khoa_mo_hinh = lambda: ("k", "claude-sonnet-5-5")
		sys.modules["vagabond.tuyen_dung_ai"] = md


@ca("v774 sửa theo góp ý: chỉ ghi đúng kênh, gửi chữ đang lưu và góp ý; không góp ý, kênh không có chữ, kênh không thuộc bài thì không gọi AI")
def _sua():
	_co_tuyen_dung_ai()
	doc = t4._Bai(ban_luu=3)
	tra = json.dumps({"th": {"chu": "Chữ Threads mới, ngắn hơn"}, "fb": {"chu": "KHÔNG ĐƯỢC GHI"}})
	ra, n = _ai(doc, tra, ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="th", nhanh='["ngan"]', gop_y="mở bằng quế")
	la("chỉ Threads đổi", [(r.ma_kenh, r.chu) for r in doc.kenh], [("fb", "Bánh fb"), ("ig", "Bánh ig"), ("th", "Chữ Threads mới, ngắn hơn")])
	la("ghi một lần, một lượt AI", (len(n["luu"]), n["luot"]), (1, 1))
	cau = n["noi"][0][0]["text"]
	dung("gửi chữ đang lưu của Threads", "<chu_hien>\nBánh th\n</chu_hien>" in cau)
	dung("gửi góp ý chip và gõ tay", x.GOP_Y_NHANH["ngan"] in cau and "mở bằng quế" in cau)
	dung("không gửi bài cũ làm dữ kiện", "<kien_thuc" not in cau and "<bai_mau" not in cau)
	la("mức suy nghĩ medium", n["than"][0]["output_config"], {"effort": "medium"})
	la("ai_soan đánh dấu", doc.dong("th").ai_soan, 1)
	# Rà #715: rút ngắn riêng Instagram, Facebook giữ nguyên dù AI trả cả hai.
	doc7 = t4._Bai(ban_luu=3)
	_ai(doc7, json.dumps({"ig": {"chu": "IG ngắn"}, "fb": {"chu": "KHÔNG ĐƯỢC GHI"}}), ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="ig", nhanh='["ngan"]', gop_y="")
	la("chỉ Instagram đổi, Facebook giữ", (doc7.dong("ig").chu, doc7.dong("fb").chu), ("IG ngắn", "Bánh fb"))
	# v773 + v774: kênh AI vừa sửa mang dấu của nội dung gốc ĐÃ GỬI cho AI; gốc đổi trong
	# lúc AI viết thì kênh vẫn báo lệch với gốc mới.
	doc5 = t4._Bai(ban_luu=3)
	ra, n = _ai(doc5, tra, ham=x.viet_lai_ai, goc_doi="GỐC MỚI SỬA", ma="BD-26-11-0007", ban_luu=3, kenh="th", gop_y="ngắn")
	la("dấu gốc theo bản gửi AI", doc5.dong("th").goc_bam, x.bam_goc(n["goc_gui"]))
	dung("gốc đổi trong lúc viết thì khác dấu gốc mới", doc5.dong("th").goc_bam != x.bam_goc("GỐC MỚI SỬA"))
	for mo, kk in (("không góp ý", dict(nhanh="[]", gop_y="")), ("kênh không thuộc bài", dict(kenh="zl", gop_y="x")),
			("kênh lạ", dict(kenh="xx", gop_y="x"))):
		doc2 = t4._Bai()
		th = dict(ma="BD-26-11-0007", ban_luu=3, kenh="th", nhanh="[]")
		th.update(kk)
		nem(mo, lambda: _ai(doc2, tra, ham=x.viet_lai_ai, **th), x.frappe.ValidationError)
	doc3 = t4._Bai()
	doc3.dong("th").chu = ""
	nem("kênh chưa có chữ", lambda: _ai(doc3, tra, ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="th", gop_y="x"), x.frappe.ValidationError)
	doc4 = t4._Bai()
	nem("Story không sửa chữ", lambda: _ai(t4._Bai(kieu=x.KIEU_STORY), tra, ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", gop_y="x"),
		x.frappe.ValidationError)
	la("không lỗi nào gọi AI", doc4.dong("th").chu, "Bánh th")


@ca("v774 sửa theo góp ý: bài vừa sửa ở máy khác trong lúc AI viết thì không ghi, báo xung đột (H8 loại 8)")
def _xung_dot():
	_co_tuyen_dung_ai()
	doc = t4._Bai(ban_luu=5)
	ra, n = _ai(doc, json.dumps({"th": {"chu": "MỚI"}}), ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=4, kenh="th", gop_y="ngắn")
	la("không ghi, báo xung đột", (doc.dong("th").chu, len(n["luu"]), ra.get("xung_dot")), ("Bánh th", 0, 1))


@ca("v774 câu mở bài: chỉ trả ba lựa chọn, không ghi; chọn một câu thì thay đúng đoạn đầu kênh đó, xung đột thì không ghi")
def _mo_bai():
	_co_tuyen_dung_ai()
	doc = t4._Bai(ban_luu=3)
	doc.dong("fb").chu = "Mở cũ.\n\nThân bài giữ nguyên."
	ra, n = _ai(doc, json.dumps({"mo": ["Câu một.", "Câu hai.", "Câu ba."]}), ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", kieu="mo_bai")
	la("ba lựa chọn, không ghi", (ra, len(n["luu"])), ({"mo": ["Câu một.", "Câu hai.", "Câu ba."], "kenh": "fb"}, 0))
	nem("AI trả sai dạng", lambda: _ai(doc, "không JSON", ham=x.viet_lai_ai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", kieu="mo_bai"), x.frappe.ValidationError)
	ra, n = t4._chay(doc, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", mo="Câu hai.")
	la("thay đoạn đầu, giữ thân bài, bản lưu tăng", (doc.dong("fb").chu, len(n["luu"]), doc.ban_luu), ("Câu hai.\n\nThân bài giữ nguyên.", 1, 4))
	ra, n = t4._chay(doc, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", mo="Câu ba.")
	la("bản cũ: không ghi", (doc.dong("fb").chu, len(n["luu"]), ra.get("xung_dot")), ("Câu hai.\n\nThân bài giữ nguyên.", 0, 1))
	nem("câu mở rỗng", lambda: t4._chay(doc, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=4, kenh="fb", mo=" "), x.frappe.ValidationError)
	nem("kênh không thuộc bài", lambda: t4._chay(doc, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=4, kenh="zl", mo="A"), x.frappe.ValidationError)
	nem("bài đã duyệt không sửa", lambda: t4._chay(t4._Bai(trang_thai=x.TT_HEN, ban_luu=3), x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=3, kenh="fb", mo="A"),
		x.frappe.ValidationError)
	# Codex #715: bài gần trần kênh, câu mở mới dài hơn thì KHÔNG cắt mất cuối bài (chân bài).
	doc6 = t4._Bai(ban_luu=3)
	day = "M.\n\n" + "x" * (x.KENH["ig"]["tong"] - 20) + "\n\nCHÂN BÀI"
	doc6.dong("ig").chu = day
	nem("câu mở làm vượt trần: báo chọn câu ngắn hơn", lambda: t4._chay(doc6, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=3, kenh="ig", mo="C" * 100),
		x.frappe.ValidationError)
	la("vượt trần: chữ giữ nguyên, không ghi", (doc6.dong("ig").chu, doc6.ban_luu), (day, 3))
	t4._chay(doc6, x.dung_mo_bai, ma="BD-26-11-0007", ban_luu=3, kenh="ig", mo="Ngắn.")
	dung("vừa trần: thay câu mở, giữ chân bài", doc6.dong("ig").chu.startswith("Ngắn.\n\n") and doc6.dong("ig").chu.endswith("CHÂN BÀI"))


@ca("v774 soạn chữ: câu hỏi có bài mẫu, không có kiến thức; lời dặn mang giọng văn Marketing đã lưu của ĐÚNG thương hiệu; chưa lưu thì tệp giọng mặc định")
def _soan_giong():
	_co_tuyen_dung_ai()
	tra = json.dumps({"fb": {"chu": "Chữ fb"}, "ig": {"chu": "Chữ ig"}, "th": {"chu": "Chữ th"}})
	ra, n = _ai(t4._Bai(), tra, ham=x.soan_ai, ma="BD-26-11-0007", ban_luu=3, luu_giong=lambda h: {"vagabond": "GIỌNG MKT VGB", "sonneto": "GIỌNG MKT SO"}[h])
	dung("giọng Marketing lưu", "GIỌNG MKT VGB" in n["he"][0] and "GIỌNG MKT SO" not in n["he"][0])
	dung("bài mẫu trong câu hỏi, không có kiến thức", "<bai_mau so=\"1\">\nMẪU" in n["noi"][0][-1]["text"] and "<kien_thuc" not in n["noi"][0][-1]["text"])
	ra, n = _ai(t4._Bai(), tra, ham=x.soan_ai, ma="BD-26-11-0007", ban_luu=3)
	dung("chưa lưu: tệp giọng mặc định", "Chekhov" in n["he"][0])
	ra, n = _ai(t4._Bai(), tra, ham=x.soan_ai, ma="BD-26-11-0007", ban_luu=3, luu_giong=lambda h: "   ")
	dung("lưu toàn dấu cách: tệp giọng mặc định", "Chekhov" in n["he"][0])
	la("Sonneto không lấy tệp giọng The Vagabond", x._giong_mac_dinh(x.HIEU_SO), "")


@ca("v774 lưu giọng văn: chỉ người duyệt bài; về mặc định ghi None; gạch dài đổi gạch thường; quá trần thì chặn")
def _luu_giong():
	ghi = {}

	class _S(object):
		flags = type("F", (), {})()

		def set(self, k, v):
			ghi[k] = v

		def save(self):
			ghi["luu"] = ghi.get("luu", 0) + 1
	s = _S()
	with um.patch.object(x.frappe, "get_doc", lambda *a, **k: s, create=True), um.patch.object(x, "_kiem_duyet", lambda: None), \
			um.patch.object(x, "_kiem_soan", lambda: None), um.patch.object(x, "_la_duyet", lambda: True), \
			um.patch.object(x, "_giong_luu", lambda h: ghi.get(x.O_GIONG[h])):
		ra = x.luu_giong_ai("sonneto", "Giọng Sonneto \u2014 điềm tĩnh")
		la("lưu đúng ô Sonneto, đổi gạch dài", (ghi.get("bai_dang_giong_so"), ra["rieng"], ra["chu"]), ("Giọng Sonneto - điềm tĩnh", 1, "Giọng Sonneto - điềm tĩnh"))
		ra = x.luu_giong_ai("sonneto", "bất kỳ", mac_dinh=1)
		la("về mặc định: None", (ghi.get("bai_dang_giong_so"), ra["rieng"]), (None, 0))
		x.luu_giong_ai("vagabond", "   ")
		la("lưu ô trống cũng là None", ghi.get("bai_dang_giong_vgb"), None)
		nem("quá trần", lambda: x.luu_giong_ai("vagabond", "a" * (x.TRAN_GIONG + 1)), x.frappe.ValidationError)

	class _Cam(Exception):
		pass

	def _cam():
		raise _Cam("cấm")
	ghi.clear()
	with um.patch.object(x, "_kiem_duyet", _cam), um.patch.object(x.frappe, "get_doc", lambda *a, **k: s, create=True):
		nem("không phải người duyệt", lambda: x.luu_giong_ai("vagabond", "x"), _Cam)
	la("không phải người duyệt: không ghi gì", ghi, {})


@ca("v773 + v774: người duyệt sửa kênh bằng AI hoặc chọn câu mở bài thì bài ghi đã sửa đúng kênh đó cho người gửi thấy")
def _sua_duyet_ghi():
	ghi = []
	for ten, goi in (
			("Sửa bằng AI", lambda d: x._ghi_ket_ai("BD-26-11-0007", 3, {"th": {"chu": "Mới"}}, d.y_chinh)),
			("chọn câu mở", lambda d: x.dung_mo_bai("BD-26-11-0007", 3, "th", "Câu mở mới"))):
		doc = t4._Bai(ban_luu=3)
		ghi.clear()
		with um.patch.object(x, "_doc_khoa", lambda ma: doc), um.patch.object(x, "_kiem_sua", lambda d: None), \
				um.patch.object(x, "_kiem_soan", lambda: None), um.patch.object(x, "_xung_dot", lambda d, b: False), \
				um.patch.object(x, "_luu", lambda d: None), um.patch.object(x, "_cho_man", lambda d: {}), \
				um.patch.object(x, "_ghi_sua_duyet", lambda d, phan, goc: ghi.append((list(phan), goc))):
			goi(doc)
		la(ten + ": ghi đã sửa kênh Threads, gốc giữ nguyên", ghi, [(["th"], doc.y_chinh)])
