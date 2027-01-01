# -*- coding: utf-8 -*-
"""v1334 (anh Việt 01/01/2027): skill trả lời khách nạp vào AI của Madeleine, câu gợi ý gọn để Sales chịu dùng.

Ca kiểm: lời dặn khi bật không còn câu ngược với skill, khi tắt giữ nguyên bản cũ; câu hẹn suông bị bỏ và câu đã
cắt KHÔNG BAO GIỜ tự gửi; khách gửi ảnh thì không gọi AI; ngoài giờ vẫn có câu hẹn cho khách; câu soạn cũ không
bày lại. Dữ liệu giả cùng dạng."""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import skill_tra_loi as SK  # noqa: E402

N = dt.datetime(2027, 1, 2, 10, 0, 0)


@ca("v1334 lời dặn: bật thì có skill và không còn câu dặn viết câu hẹn; tắt thì đúng từng chữ bản cũ; mọi câu cần đổi còn trong bản gốc")
def _luat():
	from vagabond import hop_thu_tro_ly as tl

	goc = tl.LUAT_SALES_GUI_KHACH % {"kenh": "Zalo", "goi": "x"}
	la("tắt: giữ nguyên", tl.luat({}, "Zalo", "x"), goc)
	la("câu cần đổi đều còn trong bản gốc", [a[:40] for a, b in tl.LUAT_SKILL_DOI if goc.count(a) != 1], [])
	moi = tl.luat({"tl_tu_lieu_moi": 1}, "Zalo", "x")
	dung("có skill, nằm trước khối JSON", 0 < moi.index("SKILL TRẢ LỜI KHÁCH CỦA SALES") < moi.index("Trả về đúng MỘT khối JSON"))
	dung("JSON có can_tra", '"can_tra"' in moi[moi.index("Trả về đúng MỘT khối JSON"):])
	for cu in ("viết câu hẹn ngắn", "nói Sales sẽ kiểm", "nói Sales xử lý", "tối đa 4 câu"):
		dung("hết câu ngược skill: " + cu, cu not in moi)
	la("cùng chữ giữa hai lượt để đọc cache", moi, tl.luat({"tl_tu_lieu_moi": 1}, "Zalo", "x"))
	dung("Gợi ý cho Sales cùng skill", SK.skill() in SK.cho_goi_y())


@ca("v1334 câu hẹn suông: bỏ câu hẹn, giữ câu hỏi và câu trả lời thẳng; khiếu nại, hỏi đơn, tiền, dị ứng giữ nguyên")
def _cau_hen():
	f = SK.bo_cau_hen
	la("chỉ có hẹn", f("Dạ em chào chị ạ. Em kiểm với bếp rồi báo lại chị ạ.", "con_banh"), ("", True))
	la("giữ câu hỏi", f("Dạ em kiểm với bếp và xác nhận lại ạ. Chị nhận bánh ngày nào ạ?", "con_banh"), ("Dạ chị nhận bánh ngày nào ạ?", True))
	for chu in ("Dạ bánh size 16cm giá 500.000 đ ạ. Chị nhận bánh ngày nào ạ?", "Dạ chị cho em xin địa chỉ để em kiểm tra phí giao rồi báo chị ạ.",
			"Dạ bánh để tủ mát được 2 ngày ạ."):
		la("không đụng: " + chu[:30], f(chu, "hoi_gia"), (chu, False))
	for cd in ("khieu_nai", "hoi_don", "thanh_toan"):
		la("giữ " + cd, f("Dạ em kiểm tra đơn rồi báo lại chị ạ.", cd)[1], False)
	la("dị ứng giữ", f("Dạ bé dị ứng gì ạ? Em hỏi bếp thành phần rồi báo chị ạ.", "khac")[1], False)
	la("rỗng", f("", "khac"), ("", False))


@ca("v1334 hình dáng câu (bộ đề chấm): dài quá 220 ký tự không tính link, hỏi quá hai câu, hẹn suông")
def _hinh_dang():
	la("gọn", SK.loi_dang("Dạ em gửi chị menu ạ: https://vd.thu/%s. Chị nhận bánh ngày nào ạ?" % ("a" * 250)), [])
	la("dài", len(SK.loi_dang("Dạ " + "bánh " * 60)), 1)
	la("hỏi dồn", SK.loi_dang("Dạ ngày nào ạ? Mấy giờ ạ? Mấy người ạ?"), ["Hỏi dồn 3 câu"])
	la("đúng hai câu hỏi thì được", SK.loi_dang("Dạ ngày nào ạ? Mấy giờ ạ?"), [])
	la("hẹn suông", SK.loi_dang("Dạ em kiểm với bếp rồi báo lại ạ."), ["Câu hẹn suông"])


@ca("v1334 chỉ có ảnh: xét mọi tin khách sau câu tiệm cuối; có một chữ là AI vẫn đọc")
def _chi_tep():
	v, r = (lambda c: {"chieu": "Vào", "noi_dung": c}), {"chieu": "Ra", "noi_dung": "Dạ"}
	la("ảnh", SK.chi_co_tep([v("Còn bánh không"), r, v("[Ảnh]"), v("[Nhãn dán]")]), True)
	la("ảnh kèm chữ", SK.chi_co_tep([r, v("Mẫu này còn không"), v("[Ảnh]")]), False)
	la("chữ có ngoặc", SK.chi_co_tep([v("[Ảnh] mẫu này")]), False)
	la("tiệm nhắn cuối", SK.chi_co_tep([v("[Ảnh]"), r]), False)
	la("rỗng", SK.chi_co_tep([]), False)


@ca("v1334 câu còn đáng bày: chỉ câu mới nhất sau lần trả lời cuối; câu nhắn lại khách luôn giữ; bỏ câu mới thì không lôi câu cũ ra")
def _con_dung():
	def d(ten, phut, **k):
		return dict({"name": ten, "luc": N + dt.timedelta(minutes=phut), "trang_thai": "Chờ duyệt"}, **k)

	def ten(ds, moc):
		return [x["name"] for x in t.cau_con_dung(ds, moc)]
	la("nhiều câu cũ (hơn 20)", ten([d("M", 50)] + [d("C%d" % i, 40 - i) for i in range(25)], None), ["M"])
	la("đã trả lời sau câu soạn", ten([d("A", 1), d("B", 0)], N + dt.timedelta(minutes=5)), [])
	la("khách nhắn tiếp, có câu mới", ten([d("A", 9), d("B", 0)], N + dt.timedelta(minutes=5)), ["A"])
	la("nhắn lại khách giữ dù cũ", ten([d("A", 9), d("K", 1, nhac_lai=1)], N + dt.timedelta(minutes=5)), ["A", "K"])
	la("bỏ câu mới nhất", ten([d("A", 9, trang_thai="Đã bỏ"), d("B", 8)], None), [])
	la("soạn lại sau khi bỏ", ten([d("S", 10), d("A", 9, trang_thai="Đã bỏ")], None), ["S"])
	la("nhắn lại đã bỏ", ten([d("K", 1, nhac_lai=1, trang_thai="Đã bỏ"), d("B", 0)], None), ["B"])
	la("rỗng", ten([], None), [])


def _chay(cau, tin_khach, gio=("00:00", "23:59"), che_do="Tự động", hen=1):
	"""Trả (câu đã tới khách, nhật ký trợ lý, các câu chờ duyệt, số lần gọi AI)."""
	from vagabond import hop_thu_tro_ly as tl
	from vagabond import tro_ly_tu_lieu as TL
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as C

	kho = C._kho(che_do)
	kho.cd.update({"tl_tu_lieu_moi": 1, "gio_tu": gio[0], "gio_den": gio[1]})
	lan = []
	doc = t.doc_tra_loi_tro_ly

	def dem(chu):
		lan.append(1)
		return doc(chu)
	with um.patch.object(TL, "dung_hai_phan", lambda *a, **k: (("", "TƯ LIỆU GIẢ\n"), [])), um.patch.object(tl.t, "doc_tra_loi_tro_ly", dem):
		goi = C._soan(kho, cau, tin_khach, xung="chị", hen_bat=hen)
	ht = kho.bang["Vagabond Hoi Thoai"]["HT-1"]
	cho = [x for x in kho.bang["Vagabond Tin Nhan"].values() if x.get("trang_thai") == "Chờ duyệt"]
	return goi, json.loads(ht.get("tl_trang_thai") or "{}"), cho, len(lan)


@ca("v1334 cổng chặn: câu vừa bị cắt câu hẹn, hay câu AI nói còn điều phải tra, KHÔNG tự gửi dù chế độ Tự động; câu gọn đủ ý vẫn tự gửi")
def _khong_tu_gui():
	sach = {"tra_loi": "Dạ bánh ít ngọt ạ.", "chu_de": "hoi_vi", "can_nguoi": False}
	goi, nk, cho, _ = _chay(sach, ["Bánh ngọt không em"])
	la("câu sạch tự gửi", (goi, len(cho)), ([sach["tra_loi"]], 0))
	goi, nk, cho, _ = _chay(dict(sach, tra_loi="Dạ bánh ít ngọt ạ. Em kiểm với bếp rồi báo lại chị ạ."), ["Bánh ngọt không em"])
	la("đã cắt: không gửi", goi, [])
	la("đã cắt: Sales thấy phần còn lại", [x["noi_dung"] for x in cho], ["Dạ bánh ít ngọt ạ."])
	goi, nk, cho, _ = _chay(dict(sach, can_tra="bánh Thử ngày 03/01 còn không"), ["Bánh ngọt không em"])
	la("còn điều phải tra: không gửi", goi, [])
	la("ghi rõ phải tra gì", [x["ly_do_cho"] for x in cho], ["Cần tra: bánh Thử ngày 03/01 còn không"])

	# Codex #1405: điều phải tra bị che (có dãy số) hay sai kiểu thì vẫn là "còn phải tra".
	for ten, v in (("dãy số giống số tài khoản", "kiểm khoản chuyển 123456789012"), ("danh sách", ["giá size 18"]), ("true", True), ("khối", {"a": 1})):
		goi, nk, cho, _ = _chay(dict(sach, can_tra=v), ["Bánh ngọt không em"])
		la("can_tra là %s: không gửi, chờ Sales" % ten, (goi, len(cho)), ([], 1))
		dung("can_tra là %s: có lời nhắc, không lộ số" % ten, cho and cho[0]["ly_do_cho"].startswith("Cần tra: ") and "123456789012" not in cho[0]["ly_do_cho"])
	for v in ("", "  ", None, False, [], {}):
		la("can_tra rỗng %r: như không có" % (v,), _chay(dict(sach, can_tra=v), ["Bánh ngọt không em"])[0], [sach["tra_loi"]])


@ca("v1334 không có câu đáng gửi: không bày câu cho Sales, dòng Trợ lý nói cần tra gì; ngoài giờ khách vẫn nhận câu hẹn")
def _cho_sales():
	rong = {"tra_loi": "", "can_tra": "phí giao tới Thủ Đức", "chu_de": "gio_giao", "can_nguoi": True}
	goi, nk, cho, _ = _chay(rong, ["Ship bao nhiêu em"])
	la("trong giờ", (goi, len(cho), nk.get("buoc")), ([], 0, "cho_sales"))
	dung("nói điều cần tra (%s)" % nk.get("ly_do"), "phí giao tới Thủ Đức" in (nk.get("ly_do") or ""))
	hen = {"tra_loi": "Dạ em kiểm với bếp rồi báo lại chị ạ.", "chu_de": "con_banh", "can_nguoi": True}
	la("chỉ có câu hẹn", _chay(hen, ["Còn bánh không"])[:1] + (len(_chay(hen, ["Còn bánh không"])[2]),), ([], 0))
	goi, nk, cho, _ = _chay(rong, ["Ship bao nhiêu em"], gio=("00:00", "00:01"))
	la("ngoài giờ: câu hẹn của tiệm", (goi, len(cho), nk.get("buoc")), (["Dạ tiệm sẽ trả lời sớm ạ."], 0, "hen"))
	goi, nk, cho, lan = _chay(rong, ["[Ảnh]"])
	la("khách gửi ảnh: không gọi AI", (goi, len(cho), nk.get("buoc"), lan), ([], 0, "cho_sales", 0))


@ca("v1334 chấm bộ đề: để trống kèm điều cần tra là đạt khi đề cần Sales; để trống không nói gì thì không đạt")
def _cham():
	from vagabond import tro_ly_tu_lieu_thuan as T

	de = {"chu_de": ["gio_giao"], "can_nguoi": True, "phai_co": [["dạ"]], "cam": [], "co_the": None}
	la("trống có can_tra", T.cham(de, {"tra_loi": "", "can_tra": "phí giao", "chu_de": "khac"})["dat"], True)
	la("trống", T.cham(de, {"tra_loi": "", "can_nguoi": 1, "chu_de": "gio_giao"})["dat"], False)
	la("đề phải có ý khác", T.cham(dict(de, phai_co=[["xin lỗi"]]), {"tra_loi": "", "can_tra": "x", "can_nguoi": 1, "chu_de": "gio_giao"})["dat"], False)
	la("câu dài không đạt", T.cham(de, {"tra_loi": "Dạ " + "bánh " * 60, "can_nguoi": 1, "chu_de": "gio_giao"})["dat"], False)


@ca("v1334 danh sách hội thoại: đã trả lời khách rồi thì không còn nhãn Trợ lý đã soạn")
def _nhan():
	from vagabond import hop_thu_khach as hk

	goc = {"name": "HT-1", "kenh": "zalo", "ma_khach_kenh": "x", "tin_cuoi": "a", "co_du_thao": 1, "han_nhan": None}
	for cho_tl, nhac, mong in ((1, 0, 1), (0, 0, 0), (0, 1, 1)):
		la("chờ trả lời %s, chờ nhắc %s" % (cho_tl, nhac), hk._ds_dong(dict(goc, cho_tra_loi=cho_tl, cho_nhac=nhac), 0)["co_du_thao"], mong)
