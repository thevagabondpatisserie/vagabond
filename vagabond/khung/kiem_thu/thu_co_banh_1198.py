# -*- coding: utf-8 -*-
"""v1198 In cờ bánh: đọc lời chúc trên đơn ra từng lá cờ, chọn màu theo bánh, quyền và nhớ màu.

Các dạng ghi chú dưới đây dựng theo đúng cách web và Sales đang ghi, mọi tên và số đều giả.
Vẽ cờ, xếp trang A4, bấm trên màn: hanh_vi/co_banh_1198.js. Chạy trên ERPNext thật: kiem_that/thu_co_banh_1198.
"""
import json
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
		# lay hỏi hai lần: cửa của ô Đơn hàng khi bảng quyền chưa áp dụng, rồi quyền thao tác cũ.
		la("mọi cửa đều kiểm quyền", len(quyen), 3)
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
		nem("tao_nhanh chặn người ngoài", lambda: h.tao_nhanh("A"))
		nem("nho_mau chặn người ngoài", lambda: h.nho_mau("Epi", "do"))


@ca("v1198 nạp cả màn: bấm In cờ, sửa chữ, đổi màu, trang A4 đủ cờ không đè nhau (hanh_vi/co_banh_1198.js)")
def _():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "co_banh_1198.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
	dung("đã chạy tới cuối", "co_banh_1198: đạt" in r.stdout)
