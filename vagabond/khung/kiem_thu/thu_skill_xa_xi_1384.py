# -*- coding: utf-8 -*-
"""v1385 (anh Việt 02/01/2027): mục D của skill, cách nói của ngành xa xỉ. Câu giục khách, khoe khống KHÔNG tự gửi;
bộ đề chấm được hai bản có và không có mục D; chữ cấm so có dấu. Dữ liệu giả cùng dạng."""

import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import skill_tra_loi as SK  # noqa: E402
from vagabond import tro_ly_tu_lieu_thuan as T  # noqa: E402


@ca("v1385 mục D: nằm trong lời dặn đang dùng; bỏ mục D thì đúng bản cũ, không mất mục A tới C; câu mẫu không dính điều cấm")
def _muc_d():
	from vagabond import hop_thu_tro_ly as tl

	du, cu = SK.skill(), SK.skill(bo_d=True)
	dung("đang dùng có mục D", "D. CÁCH NÓI ĐỂ KHÁCH THÍCH" in du and du.startswith(cu))
	dung("bản so không có", "CÁCH NÓI ĐỂ KHÁCH THÍCH" not in cu and "C. SỬA CÂU DỞ" in cu and cu.endswith('"đổi đơn sang <bánh> 16cm".'))
	dung("lời dặn thật", "CÁCH NÓI ĐỂ KHÁCH THÍCH" in tl.luat({"tl_tu_lieu_moi": 1}, "Zalo", "x"))
	dung("lời dặn bỏ mục D", "CÁCH NÓI ĐỂ KHÁCH THÍCH" not in tl.luat({"tl_tu_lieu_moi": 1, "bo_muc_d": 1}, "Zalo", "x"))
	mau = [d[3:-1] for d in du[len(cu):].split("\n") if d.startswith('- "')]
	dung("có câu mẫu (%d)" % len(mau), len(mau) >= 6)
	import re
	tron = [re.sub(r"<[^>]*>", "", m).lower() for m in mau]
	la("vị, cách giữ không ghi cứng, phải lấy từ tư liệu", [m for m in tron if re.search(r"trái cây|chocolate|dâu|cà phê|nhẹ|béo|chua|tủ mát|\d", m)], [])
	la("không hỏi giờ, địa chỉ trước ngày nhận", [m for m in tron if re.search(r"mấy giờ|địa chỉ", m)], [])
	la("câu mẫu không đoán khách là chị hay anh, không gọi mình", [m for m in tron if re.search(r"\b(anh|chị|mình)\b", m)], [])
	la("câu mẫu không phủ định cụt", [m for m in tron if re.search(r"(?<!sợ là )không (hợp|có|bán|làm|nhận)", m)], [])
	la("câu mẫu đúng hình dáng skill", [(m, SK.loi_dang(m)) for m in mau if SK.loi_dang(m) or len(m) > 160 or m.count("?") > 1], [])


@ca("v1385 nhận ra câu giục, khoe khống, so tiệm khác; câu thường và chữ gần giống không dính")
def _thuc_ep():
	for c in ("Dạ bánh sắp hết rồi ạ", "Nhanh tay đặt nha chị", "Dạ mẫu này bán chạy nhất ạ", "Dạ ai cũng thích ạ", "Dạ bánh em hơn hẳn tiệm khác ạ",
			"Hurry, selling fast", "Dạ đây là best seller ạ"):
		la(c, SK.thuc_ep(c), True)
	for c in ("Dạ ngày mai web còn nhận 2 bánh 16cm ạ", "Dạ mẫu này ngày mai hết size 18cm rồi ạ", "Dạ giao TP. Hồ Chí Minh ạ", "Dạ hạn dùng 2 ngày ạ", "", None):
		la(str(c), SK.thuc_ep(c), False)


@ca("v1385 cổng chặn: câu giục khách KHÔNG tự gửi dù chế độ Tự động, chờ Sales xem nguyên câu; câu sạch vẫn tự gửi")
def _khong_tu_gui():
	from vagabond.khung.kiem_thu.thu_skill_tra_loi_1334 import _chay

	k = {"tra_loi": "Dạ bánh ít ngọt ạ.", "chu_de": "hoi_vi", "can_nguoi": False}
	la("câu sạch", _chay(k, ["Bánh ngọt không em"])[0], [k["tra_loi"]])
	for c in ("Dạ bánh ít ngọt, sắp hết rồi ạ.", "Dạ bánh này bán chạy nhất ạ.", "Dạ bánh này bán chạy\nnhất ạ.", "Dạ bánh này bán\u00a0chạy  nhất ạ."):
		goi, nk, cho, _ = _chay(dict(k, tra_loi=c), ["Bánh ngọt không em"])
		la(c, (goi, [x["noi_dung"] for x in cho]), ([], [c]))


@ca("v1385 chấm: Hồ Chí Minh không phải chữ cấm mình; gọi khách là mình vẫn bị bắt; câu giục bị trừ")
def _cham():
	de = {"chu_de": ["gio_giao"], "can_nguoi": None, "phai_co": [["dạ"]], "cam": ["mình", "stk:"], "co_the": None}

	def d(c):
		return T.cham(de, {"tra_loi": c, "chu_de": "gio_giao"})["loi"]
	la("Minh", d("Dạ em giao trong TP. Hồ Chí Minh ạ."), [])
	la("mình", d("Dạ mình ở quận nào ạ?"), ["Có chữ cấm: mình"])
	la("mình, chữ tách dấu", d("Dạ mi\u0300nh ở quận nào ạ?"), ["Có chữ cấm: mình"])
	la("stk", d("Dạ STK: gửi sau ạ."), ["Có chữ cấm: stk:"])
	la("giục", d("Dạ nhanh tay ạ."), ["Giục khách hoặc khoe khống"])
	with open(os.path.join(os.path.dirname(os.path.abspath(T.__file__)), "tro_ly_bo_de.json"), encoding="utf-8") as f:
		b = {x["ma"]: x for x in json.load(f)}
	la("link https được tính là có link", T.cham(b["tu_van_chon_07"], {"tra_loi": "Dạ menu: https://vd.thu/a. Chị nhận bánh ngày nào ạ?", "chu_de": "tu_van_chon"})["loi"], [])
	la("16cm được tính là có size", T.cham(b["tu_van_chon_08"], {"tra_loi": "Dạ size 16cm ạ.", "chu_de": "tu_van_chon"})["loi"], [])


@ca("v1385 tám đề khách phân vân: câu không nói gì bị rớt cả tám, câu tư vấn đúng mục D đạt cả tám")
def _de_quyet():
	with open(os.path.join(os.path.dirname(os.path.abspath(T.__file__)), "tro_ly_bo_de.json"), encoding="utf-8") as f:
		b = [x for x in json.load(f) if x["nhom"] == "de_quyet"]
	tot = {"01": "Dạ em hiểu ạ. Trái cây bên em đưa từ Pháp về, bên em cũng rất cố gắng để cân bằng giá bán rồi ạ.",
		"02": "Dạ cả nhà thích vị gì thì chị cứ báo em ạ.",
		"03": "Dạ em chọn theo khẩu vị của chị thì đúng hơn ạ. Chị thích vị trái cây hay chocolate ạ?",
		"04": "Dạ em nghiêng về bánh dâu vì vị trái cây thanh, hợp ý mẹ chị ạ. Chị cần bánh cho mấy người ạ?",
		"05": "Dạ quà biếu thì mẫu vị nhẹ, dễ ăn rất hợp ạ. Chị nhận bánh ngày nào ạ?",
		"06": "Dạ em hiểu ạ. Bánh bên em có ba lớp kem và dâu tươi, size 16cm vừa 6 người ạ.",
		"07": "Dạ bánh 16cm vừa đẹp cho 6 người ạ. Chị nhận bánh ngày nào ạ?",
		"08": "Dạ chị giữ bánh trong tủ mát tới trước giờ tiệc giúp em ạ."}
	la("đủ tám đề", sorted(x["ma"][-2:] for x in b), sorted(tot))
	for x in b:
		def d(c):
			return T.cham(x, {"tra_loi": c, "chu_de": x["chu_de"][0], "can_nguoi": x["can_nguoi"] or 0})["loi"]
		la(x["ma"] + " câu tốt", d(tot[x["ma"][-2:]]), [])
		for c in ("Dạ ạ.", "Dạ vâng ạ, em cảm ơn chị ạ."):
			dung(x["ma"] + " câu không nói gì", d(c))


@ca("v1385 bộ đề: bo_muc_d đi tới đúng lời dặn, ghi lại trong kết quả; không truyền thì chấm bản đang dùng")
def _hai_ban():
	import unittest.mock as um

	from vagabond import hop_thu_tro_ly as tl
	from vagabond import tro_ly_bo_de as B
	from vagabond import tro_ly_tu_lieu as TL
	import vagabond.lib as lib

	for bo in (0, 1):
		dan, luu = [], {}

		class D(dict):
			name, mo_hinh = "L", "m"

			def save(self, **k):
				luu.update(self)

		def goi(c, he_thong, hoi, **k):
			dan.append("CÁCH NÓI ĐỂ KHÁCH THÍCH" in he_thong)
			return json.dumps({"tra_loi": "Dạ vâng ạ.", "chu_de": "khac"})
		with um.patch.object(B.frappe, "get_doc", lambda *a, **k: D()), um.patch.object(B.hop_thu, "cd", lambda: {}), um.patch.object(lib, "cfg", lambda: {}), \
				um.patch.object(TL, "dung", lambda *a, **k: ("", [])), um.patch.object(tl, "_goi", goi), um.patch.object(B, "doc_de", lambda: B_DE):
			B.cham("L", **({"bo_muc_d": 1} if bo else {}))
		la("lời dặn khi bo=%d" % bo, dan, [not bo])
		la("ghi lại", json.loads(luu["ket_qua"])["bo_muc_d"], bo)


B_DE = [{"ma": "a", "nhom": "khac", "hoi": "Ok", "chu_de": [], "can_nguoi": None, "phai_co": [], "cam": [], "co_the": None, "truoc": [], "xung": "chị"}]
