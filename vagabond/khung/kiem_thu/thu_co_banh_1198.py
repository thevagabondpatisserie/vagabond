# -*- coding: utf-8 -*-
"""v1198 In cờ bánh: đọc lời chúc trên đơn ra từng lá cờ, chọn màu theo bánh, quyền và nhớ màu.

Các dạng ghi chú dưới đây dựng theo đúng cách web và Sales đang ghi, mọi tên và số đều giả.
Vẽ cờ, xếp trang A4, bấm trên màn: hanh_vi/co_banh_1198.js. Chạy trên ERPNext thật: kiem_that/thu_co_banh_1198.
"""
import json
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()
import frappe  # noqa: E402

from vagabond import co_banh as h  # noqa: E402
from vagabond import co_banh_thuan as t  # noqa: E402

EPI = {"ma": "BAWC1", "ten": "Bánh Ổ Epi, size 12cm", "sl": 1, "anh": "/e.jpg"}
CHERRY = {"ma": "BAWC2", "ten": "Very Cherry 2.0, size 18cm", "sl": 1, "anh": "/c.jpg"}
CANDLE = {"ma": "BAWC3", "ten": "Bánh Ổ CANDLE, size 12cm", "sl": 1}
OURS = {"ma": "BASS1", "ten": "Bánh Ours Buche", "sl": 1}
PANE = {"ma": "BASS2", "ten": "Bánh Mini Saigonettone, 250 gr/bánh", "sl": 1}


def _c(ghi, *banh, **k):
	return [(x["ten"], x["co"], x["chu"], x["so"]) for x in t.tach(ghi, list(banh), **k)]


@ca("v1198 đơn web: mỗi chiếc một lá cờ đúng chữ, không cắm cờ thì bỏ, thiệp và ghi chú khác không lên cờ")
def _():
	la("hai chiếc", _c("18h\r\nBÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN\r\n1. Very Cherry 2.0 Ø18cm | lời chúc: Happy birthday Sếp Mẫu | thiệp nhỏ: Chúc vui\r\n"
		"2. Epi Ø12cm | lời chúc: Bắp | Sữa | kèm: Nến số 2\r\nMIỄN PHÍ GIAO: đơn web", CHERRY, EPI),
		[("Very Cherry 2.0", "18cm", "Happy birthday Sếp Mẫu", 1), ("Epi", "12cm", "Bắp | Sữa", 1)])
	la("không cắm cờ", _c("1. Epi Ø12cm | không cắm cờ | thiệp nhỏ: Chúc mẹ", EPI), [])
	la("cắm cờ mà bỏ trống chữ", _c("1. Epi Ø12cm | lời chúc: ", EPI), [("Epi", "12cm", "", 0)])
	la("bánh khúc cây không có cỡ", _c("1. Bánh Ours Buche | lời chúc: Merry Christmas", OURS), [("Ours Buche", "", "Merry Christmas", 1)])
	la("dòng kiểu cũ x2", _c("1. Epi Ø12cm x2 | lời chúc: A", EPI), [("Epi", "12cm", "A", 2)])
	la("Panettone không có cờ", _c("1. Saigonettone Bánh Mini 250gr\n2. Classic Panettone Bánh Lớn 680gr | thiệp Giáng sinh: A", PANE), [])


@ca("v1198 đơn Sales gõ tay: bỏ giờ nhận, COD, việc cần làm, thông tin hoá đơn; giữ nguyên lời chúc")
def _():
	for ghi, mong in (
		("HAPPY BIRTHDAY", "HAPPY BIRTHDAY"), ("trước 11g \r\nHappy Birthday Bé Mẫu", "Happy Birthday Bé Mẫu"),
		("17h, HAPPY BIRTHDAY MẸ", "HAPPY BIRTHDAY MẸ"), ("Trễ nhất 9h40, chúc mừng sinh nhật a Mẫu,", "chúc mừng sinh nhật a Mẫu"),
		("10h-11h / cod\r\nGiáng sinh vui vẻ", "Giáng sinh vui vẻ"), ("Happy Birthday, Mẫu! 31-12\r\n9h nhận", "Happy Birthday, Mẫu! 31-12"),
		("nhận 15g30 \r\n“ Merry Christmas to all \r\nMẫu JSC”", "Merry Christmas to all\nMẫu JSC"),
		("9h-11h\nTụi con chúc Mẹ vui vẻ ❤️\n\nxuất VAT\nCông ty Mẫu\nMST: 0100000000", "Tụi con chúc Mẹ vui vẻ ❤️"),
		("Nội dung là Chúc mừng sinh nhật vợ", "Chúc mừng sinh nhật vợ"), ("Lời chúc: Mừng thọ bà", "Mừng thọ bà"),
		("Ghi cờ: \"HPBD em\" MST 0100000000", "HPBD em"), ("Chúc mừng chị Mẫu /-heart", "Chúc mừng chị Mẫu ❤️"),
		("THÙNG XỐP + ĐÁ GEL\nMừng thầy", "Mừng thầy"), ("19h\nChúc mừng sinh nhật 19+ của bé", "Chúc mừng sinh nhật 19+ của bé"),
		("11h30 COD 40K \nkhông decor hạt\nMừng anh Mẫu", "Mừng anh Mẫu"), ("Con cám ơn Mẹ", "Con cám ơn Mẹ"),
		("Cờ đỏ sao vàng", "Cờ đỏ sao vàng"), ("cờ nha", "cờ nha"), ("2 cờ Merry Christmas\nThiệp:\nHộp bánh ghi: Bé", "Merry Christmas"),
	):
		if mong:
			la(repr(ghi[:40]), _c(ghi, EPI), [("Epi", "12cm", mong, 1)])
	for ghi in ("", "18h", "COD", "sau 10h ghé lấy", "không cần", "Thông tin xuất hoá đơn điện tử:\nTên đơn vị: CÔNG TY MẪU\nMã số thuế: 0100000000", "CÔNG TY MẪU"):
		la("không có lời chúc: " + repr(ghi[:20]), _c(ghi, EPI), [("Epi", "12cm", "", 0)])
	la("Sales ghi không cờ", _c("9h-9h30 không trễ hơn\r\nKO CỜ", EPI), [])
	la("chữ đi với bánh đầu, bánh sau để trống cho Sales", _c("Mừng mẹ", CHERRY, EPI), [("Very Cherry 2.0", "18cm", "Mừng mẹ", 1), ("Epi", "12cm", "", 0)])
	la("một câu cho cả hai bánh", _c("cờ 2 bánh \"Happy Birthday Mẫu\"", CANDLE, EPI), [("Candle", "12cm", "Happy Birthday Mẫu", 1), ("Epi", "12cm", "Happy Birthday Mẫu", 1)])
	la("mỗi bánh một dòng đánh số", _c("1. Mừng bé\n2. Mừng mẹ", CHERRY, EPI), [("Very Cherry 2.0", "18cm", "Mừng bé", 1), ("Epi", "12cm", "Mừng mẹ", 1)])
	la("đơn chỉ có Panettone", _c("Quà tặng", PANE), [])
	la("không nhận ra bánh nào: không giấu lời chúc, cũng không tự in", _c("Mừng bé"), [("Bánh", "", "Mừng bé", 0)])


@ca("v1198 màu cờ: vàng cho bánh bắp, đỏ cho bánh cherry; màu nhớ riêng và màu bánh khách chọn thắng quy luật")
def _():
	mau = {"Bánh Ổ Epi, size 12cm": "vang", "Very Cherry 2.0, size 12cm": "do", "Bánh Ổ Roman De La Rose, size 16cm": "do", "Bánh Ổ MONSOON, size 12cm": "vang",
		"Bánh Ổ Tira-Missing-U 3.0, size 12cm": "cam", "Bánh Ổ Mille Crepe Tiramisu, size 18cm": "cam", "Bánh Ours Buche": "cam", "Bánh Greenwood Buche": "xanh_la",
		"Bánh Ổ CANDLE, size 12cm": "xanh_duong"}
	la("theo loại bánh", {k: t.mau(k) for k in mau}, {k: (v, "quy_luat") for k, v in mau.items()})
	la("chưa có màu riêng", t.mau("Bánh Ổ Hannari, size 18cm"), (t.MAU_MAC_DINH, "chua"))
	la("đã nhớ, mọi cỡ", t.mau("Bánh Ổ Epi, size 16cm", {"epi": "tim"}), ("tim", "nho"))
	la("nhớ hỏng thì về quy luật", t.mau("Epi", {"epi": "den"}), ("vang", "quy_luat"))
	la("màu bánh khách chọn", [t.mau("Candle", {"candle": "tim"}, x)[0] for x in ("Xanh lá", "Xanh Dương", "Đỏ", "Hồng", "Màu gốc")],
		["xanh_la", "xanh_duong", "do", "hong", "tim"])
	ghi = t.tach("1. CANDLE Ø12cm | màu bánh: Xanh lá | lời chúc: A", [CANDLE])
	la("khách xin màu trong ngoặc, thắng mọi quy luật", [(x["chu"], t.mau(x["ten"], {"epi": "tim"}, "", x["xin"])) for g in
		("1. Epi Ø12cm | lời chúc: Mừng bé ( cho em cờ màu xanh dương )", "Mừng bé (cờ hồng nha)", "Mừng bé (lớp lá)") for x in t.tach(g, [EPI])],
		[("Mừng bé", ("xanh_duong", "khach")), ("Mừng bé", ("hong", "khach")), ("Mừng bé (lớp lá)", ("tim", "nho"))])
	la("web ghi màu bánh", ghi[0]["mau_banh"], "Xanh lá")
	la("Sales chọn bằng món màu", [x["mau_banh"] for x in t.tach("A", [EPI, CANDLE], [t.mau_chon("Chọn bánh màu Xanh Dương, Size 12 cm")])], ["", "Xanh Dương"])
	hai = dict(CANDLE, sl=2)
	la("lời chúc đánh số vẫn giữ màu đúng chiếc", [(x["ten"], x["chu"], x["mau_banh"]) for x in t.tach("1. Mừng bé\n2. Mừng mẹ\n3. Mừng bà", [hai, EPI], ["Xanh lá", "Hồng"])],
		[("Candle", "Mừng bé", "Xanh lá"), ("Candle", "Mừng mẹ", "Hồng"), ("Epi", "Mừng bà", "")])
	la("hai dòng Candle, dòng đầu hai chiếc", [x["mau_banh"] for x in t.tach("A", [hai, CANDLE], ["Xanh lá", "Xanh lá", "Hồng"])], ["Xanh lá", "Hồng"])
	la("món khác không phải màu", t.mau_chon("Nến số 2"), "")
	la("mọi màu trong bảng có thật", {m for m, _c2 in t.QUY_LUAT} | {m for _c2, m in t.THEO_MAU_BANH} | {t.MAU_MAC_DINH} <= set(t.MA_MAU), True)


@ca("v1198 tạo cờ nhanh: mỗi dòng một cờ, tên bánh đứng trước ra màu, dán ghi chú đơn web cũng được, dòng thừa thì đếm để báo")
def _():
	def n(chu):
		co, bo = t.tach_nhanh(chu)
		return [(x["ten"], x["co"], x["chu"], x["so"]) for x in co], bo

	la("gõ tay", n("Very Cherry: Happy Birthday Mẫu\r\n\nBánh bắp size 16cm: Chúc mừng bé\n3. Mừng thọ bà\nHappy Birthday: Mẫu\n17:30 mừng em\n18h"),
		([("Very Cherry", "", "Happy Birthday Mẫu", 1), ("bắp", "16cm", "Chúc mừng bé", 1), ("", "", "Mừng thọ bà", 1), ("", "", "Happy Birthday: Mẫu", 1),
			("", "", "17:30 mừng em", 1)], 1))
	la("màu theo tên bánh", [t.mau(x["ten"])[0] for x in t.tach_nhanh("bánh bắp: A\nVery Cherry: B\nC")[0]], ["vang", "do", "cam"])
	la("dán ghi chú web", n("1. Very Cherry 2.0 Ø12cm | lời chúc: Mừng Mẫu | thiệp nhỏ: x\nEpi | lời chúc: Mừng bé\n4. Epi Ø12cm | không cắm cờ\nGiao trước 18h"),
		([("Very Cherry 2.0", "12cm", "Mừng Mẫu", 1), ("Epi", "", "Mừng bé", 1)], 1))
	la("trống", n(" \n"), ([], 0))


@ca("v1198 cửa máy chủ: kiểm quyền trước, đọc chữ mới trong sổ đơn ERP, giữ thứ tự, nhớ màu không làm mất màu bánh khác")
def _():
	from vagabond import don_ve_erp, so_don

	bang = {
		"Van Don": [Doi(name="V1", ma_don="M1", khach="Khách Giả", ngay_giao="2026-12-30", gio_giao="", tag_gio="9h - 11h", ghi_chu_in="Mừng bé", pancake_id="101"),
			Doi(name="V2", ma_don="M2", khach="Khách Giả", ngay_giao="2026-12-30", gio_giao="10:00", tag_gio="", ghi_chu_in="chữ cũ", pancake_id="VGB2612E0001")],
		"Van Don Mon": [Doi(parent="V1", ma_hang="PHI", ten="Phí giao", so_luong=1), Doi(parent="V1", ma_hang="BAWC1", ten="Bánh Ổ Epi, size 12cm", so_luong=1),
			Doi(parent="V2", ma_hang="BAWC2", ten="Very Cherry 2.0, size 18cm", so_luong=1)],
		"Vagabond So Don": [Doi(name="VGB2612E0001", du_lieu=json.dumps({"note_print": "chữ mới"}))],
	}
	kho, quyen = {"v": json.dumps({"epi": "tim"})}, []
	with patch.object(so_don, "_kiem_quyen", lambda: quyen.append(1)), patch.object(frappe, "get_all", lambda dt, **k: bang[dt]), \
			patch.object(don_ve_erp, "mon_bep_lam", lambda ds: {m: Doi(item_name=m, image="/a.jpg") for m in ds if m.startswith("BA")}), \
			patch.object(frappe, "db", SimpleNamespace(sql=lambda q, *a: [[kho["v"]]] if kho["v"] else [], set_single_value=lambda dt, o, v: kho.update(v=v, o=o))):
		kq = h.lay(json.dumps(["V2", "V1", "V2", "KHONG-CO"]))
		la("thứ tự gửi lên, không lặp", [d["vd"] for d in kq["don"]], ["V2", "V1"])
		la("chữ mới trong sổ đơn", kq["don"][0]["co"][0]["chu"], "chữ mới")
		la("màu đã nhớ", [(c["ten"], c["mau"], c["tu"]) for c in kq["don"][1]["co"]], [("Epi", "tim", "nho")])
		la("giờ", [d["gio"] for d in kq["don"]], ["10:00", "9h - 11h"])
		h.nho_mau("Bánh Ổ OBON, size 10cm", "xanh_la")
		la("giữ màu bánh khác", json.loads(kho["v"]), {"epi": "tim", "obon": "xanh_la"})
		la("mọi cửa đều kiểm quyền", len(quyen), 2)
		la("tạo nhanh dùng màu đã nhớ", [(c["chu"], c["mau"]) for c in h.tao_nhanh("Obon: Mừng bé")["co"]], [("Mừng bé", "xanh_la")])
		quyen.pop()
		nem("màu lạ", lambda: h.nho_mau("Epi", "den"))
		nem("bánh trống", lambda: h.nho_mau(" ", "do"))
		nem("không đơn", lambda: h.lay("[]"))
		nem("quá nhiều đơn", lambda: h.lay([str(i) for i in range(h.SO_DON_TOI_DA + 1)]))
		kho["v"] = "hong{"
		la("ô nhớ hỏng vẫn chạy", h._doc_nho(), {})

	def cam():
		raise frappe.PermissionError("cấm")

	with patch.object(so_don, "_kiem_quyen", cam):
		nem("lay chặn người ngoài", lambda: h.lay('["V1"]'))
		nem("chon_banh chặn người ngoài", h.chon_banh)
		nem("tao_nhanh chặn người ngoài", lambda: h.tao_nhanh("A"))
		nem("nho_mau chặn người ngoài", lambda: h.nho_mau("Epi", "do"))


@ca("v1214 dòng web Sales đã sửa tay và các dòng việc cần làm: cờ chỉ có lời chúc")
def _():
	r = lambda ghi: [(c["ten"], c["chu"], c["so"]) for c in t.tach(ghi, [EPI])]  # noqa: E731
	for ghi in ("19h30 / Epi Ø12cm | lời chúc: Mừng Mẫu", "19h30\nEpi Ø12cm | lời chúc: Mừng Mẫu", "BÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN 1. Epi Ø12cm | lời chúc: Mừng Mẫu",
			"LÀM HOÀN TIỀN\nlời chúc: Mừng Mẫu | thiệp bûche: Chúc bạn vui"):
		la(ghi, r(ghi), [("Epi", "Mừng Mẫu", 1)])
	for ghi in ("BÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN / ko cờ\n1. Epi Ø12cm", "BÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN\nko cờ\n1. Epi Ø12cm"):
		la(ghi, r(ghi), [])
	la("bánh có cờ vẫn giữ dù có dòng ko cờ", r("ko cờ\n1. Epi Ø12cm | lời chúc: Mừng Mẫu"), [("Epi", "Mừng Mẫu", 1)])
	viec = ("mcc 000000", "Giveaway tháng 12", "give away", "COD 100k", "không thu tiền", "Bánh của chị Mẫu", "Bánh Obon gửi tặng", "In thiệp giúp khách", "Nón cho bé", "- Ghi chú thêm: gọi trước")
	la("dòng việc", [t.bo_viec(x + "\nMừng Mẫu") for x in viec], ["Mừng Mẫu"] * len(viec))
	la("lời chúc thật không bị bỏ", [t.bo_viec(x) for x in ("Mừng bé", "Cô dâu chú rể", "Code là đam mê", "Bánh cho mẹ")], ["Mừng bé", "Cô dâu chú rể", "Code là đam mê", "Bánh cho mẹ"])


@ca("v1214 khách xin cờ to trong ngoặc: ra cỡ cờ, chữ trong ngoặc không lên cờ; giờ ghi bằng chữ đến")
def _():
	r = lambda ghi: [(c["chu"], c["r"], c["xin"]) for c in t.tach(ghi, [EPI])][0]  # noqa: E731
	la("xin cỡ", [r(x) for x in ("Mừng bé (cờ to)", "Mừng bé (cho cờ 18cm)", "Mừng bé (cờ nhỏ)", "Mừng bé (cờ to màu xanh dương)", "Mừng bé (Tôm)", "Mừng bé")],
		[("Mừng bé", 150, ""), ("Mừng bé", 180, ""), ("Mừng bé", 100, ""), ("Mừng bé", 150, "xanh_duong"), ("Mừng bé (Tôm)", 0, ""), ("Mừng bé", 0, "")])
	la("dòng web", [(c["chu"], c["r"]) for c in t.tach("1. Epi Ø12cm | lời chúc: Mừng bé (cờ to)", [EPI])], [("Mừng bé", 150)])
	la("cờ to phải to hơn cỡ thường của bánh", [t.co_khach("Mừng (cờ to)", c)[1] for c in ("12cm", "16cm", "18cm", "20cm", "")], [150, 220, 220, 220, 220])
	la("giờ", r("15h đến 16h\nMừng bé")[0], "Mừng bé")
	js = (Path(__file__).resolve().parents[2] / "public" / "js" / "bep" / "63-don-dat-truoc.js").read_text(encoding="utf-8")
	la("cỡ cờ hai bên trùng nhau", tuple(int(x) for x in re.findall(r"\d+", js[js.index("var CO_CO = ["):].split("\n")[0])), t.CO_CO)


@ca("v1214 bánh cho Tạo cờ nhanh: gom các cỡ một dòng, bánh đặt nhiều đứng trước, màu theo quy luật hoặc đã nhớ, bỏ bánh không cắm cờ")
def _():
	mon = [Doi(name=n, item_name=x, image=a) for n, x, a in (("B1", "Bánh Ổ Epi, size 12cm", ""), ("B2", "Bánh Ổ Epi, size 16cm", "/a.png"), ("B3", "Bánh Ổ OBON, size 12cm", ""),
		("B4", "Classic Panettone 680gr", ""), ("B5", "", ""))]
	ds = t.gom_banh(mon, {"B1": 2, "B2": 1, "B3": 9}, {"obon": "tim"})
	la("gom", [(x["ten"], x["anh"], x["mau"], x["tu"]) for x in ds], [("Obon", "", "tim", "nho"), ("Epi", "/a.png", "vang", "quy_luat")])
	la("không có gì", t.gom_banh(None, None), [])


@ca("v1214 dấu đã in cờ: đổi giờ, đổi màu thì vẫn là đã in; đổi lời chúc, thêm bánh có cờ thì phải in lại")
def _():
	d = lambda ghi, *b: t.dau_in(t.tach(ghi, list(b)))  # noqa: E731
	goc = d("18h\nMừng bé", EPI)
	la("đổi giờ nhận, COD", [d("9h - 11h\nMừng bé", EPI), d("COD\nMừng  bé", EPI)], [goc, goc])
	la("đổi chữ, đổi bánh, đổi cỡ đều khác", len({goc, d("Mừng mẹ", EPI), d("Mừng bé", CHERRY), d("Mừng bé", dict(EPI, ten="Bánh Ổ Epi, size 16cm"))}), 4)
	w = lambda sl: t.dau_in(t.tach("1. Epi Ø12cm%s | lời chúc: Mừng Mẫu" % sl, [EPI]))  # noqa: E731
	la("thêm số cờ thì phải in lại", (w("") == w(" x1"), w(" x1") == w(" x2")), (True, False))
	la("không cần cờ", [d("18h", EPI), d("", EPI), d("Quà tặng", PANE), t.dau_in(None)], [""] * 4)
	la("trạng thái", [t.tinh_trang_in(*x) for x in (("a", None, None), ("", None, None), ("a", "2026", "a"), ("a", "2026", "b"), ("a", "2026", None), ("", "2026", "a"))],
		["chua", "", "roi", "doi", "doi", "roi"])


@ca("v1214 cửa ghi đã in cờ: kiểm quyền trước, giữ dấu của lúc đọc đơn, bỏ dấu được, không đổi mốc sửa vận đơn; màn Đơn hàng Madeleine đọc lại đúng")
def _():
	from vagabond import don_ve_erp, so_don

	vd = {n: Doi(name=n, ma_don=n, ghi_chu_in=g, pancake_id="", co_in_luc=None, co_in_boi=None, co_in_dau=None) for n, g in (("V1", "Mừng bé"), ("V2", "Mừng mẹ"), ("V3", "18h"))}
	ghi, quyen = [], []

	def doc(dt, filters=None, pluck=None, **k):
		if dt == "Van Don":
			ds = [vd[n] for n in vd if n in filters["name"][1]]
			return [x.name for x in ds] if pluck else ds
		if dt == "Van Don Mon":
			return [Doi(parent=n, ma_hang="BAWC1", ten="Bánh Ổ Epi, size 12cm", so_luong=1) for n in vd]
		return [Doi(name="sales@vi-du.test", full_name="Người Bán Giả")] if dt == "User" else []

	def dat(dt, ten, o, **k):
		ghi.append((dt, ten, k))
		vd[ten].update(o)

	def dong(n, **k):
		return dict({"nhom": "gan", "nguon": "pancake", "vdo": {"name": n}, "mon": []}, **k)

	with patch.object(so_don, "_kiem_quyen", lambda: quyen.append(1)), patch.object(frappe, "get_all", doc), patch.object(frappe, "session", SimpleNamespace(user="sales@vi-du.test")), \
			patch.object(don_ve_erp, "mon_bep_lam", lambda ds: {m: Doi(item_name=m, image="") for m in ds}), patch.object(frappe, "db", SimpleNamespace(set_value=dat)), \
			patch.object(frappe.utils, "now_datetime", lambda: "2026-12-30 08:05:00", create=True), patch.object(frappe.utils, "cint", lambda x: int(x or 0), create=True):
		def xem(*ds):
			h.gan(list(ds))
			return [r.get("co_in") for r in ds]

		cu = h._doc(["V2"])[0][1]
		la("lúc đầu", xem(dong("V1"), dong("V2"), dong("V3"), dong("V1", nhom="huy"), dong("V1", nguon="si"), dong("V1", nhom="xong")), ["chua", "chua", None, None, None, None])
		la("đơn chưa có vận đơn", xem(dong("", vdo=None, loi_chuc="Mừng bé", mon=[{"ma": "BAWC1", "ten": "Bánh Ổ Epi", "sl": 1}, {"ma": "N", "ten": "Nến", "sl": 1, "kem": 1}]),
			dong("", vdo=None, loi_chuc="")), ["chua", None])
		vd["V2"].ghi_chu_in = "Mừng bà"  # đơn đổi chữ giữa lúc đọc và lúc bấm in
		la("ghi hai đơn thật, bỏ mã lạ", h.da_in(json.dumps([{"vd": "V1"}, {"vd": "V2", "dau": t.dau_in(cu)}, {"vd": "LA"}])), {"so": 2})
		la("không đổi mốc sửa", ghi, [("Van Don", n, {"update_modified": False}) for n in ("V1", "V2")])
		r1 = dong("V1")
		la("đổi chữ giữa chừng thì phải in lại; bánh đã giao thì thôi", xem(r1, dong("V2"), dong("V2", nhom="xong"), dong("V1", nhom="xong")), ["roi", "doi", None, "roi"])
		la("ai in, lúc nào", (r1["co_in_luc"], r1["co_in_ten"]), ("2026-12-30 08:05", "Người Bán Giả"))
		h.da_in([{"vd": "V1"}], bo="1")
		la("bỏ dấu", (xem(dong("V1")), vd["V1"].co_in_luc, vd["V1"].co_in_dau), (["chua"], None, None))
		nem("không đơn nào", lambda: h.da_in("[]"))
		nem("quá nhiều", lambda: h.da_in([{"vd": str(i)} for i in range(h.DANH_DAU_TOI_DA + 1)]))
		la("lần nào cũng kiểm quyền", len(quyen), 4)
		la("không có đơn", h.gan([]), None)

	def cam():
		raise frappe.PermissionError("cấm")

	with patch.object(so_don, "_kiem_quyen", cam):
		nem("da_in chặn người ngoài", lambda: h.da_in('[{"vd": "V1"}]'))


@ca("v1198 nạp cả màn: bấm In cờ, sửa chữ, đổi màu, trang A4 đủ cờ không đè nhau (hanh_vi/co_banh_1198.js)")
def _():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "co_banh_1198.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
	dung("đã chạy tới cuối", "co_banh_1198: đạt" in r.stdout)
