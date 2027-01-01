# -*- coding: utf-8 -*-
"""v1323 nút Chụp ở màn Tính tiền: đọc ảnh đơn app, bill cà thẻ (anh Việt chọn 31/12/2026).

Bẫy: điền sai mà trông như đúng. Thứ gì chưa chắc phải rơi về cho thu ngân chọn, không đoán. Mã, tên trong ca đều
bịa. Màn hình chạy thật trong node: hanh_vi/chup_quay_1311.cjs."""
import base64
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

import vagabond
from vagabond import chi_phi_ai_thuan, doc_anh_quay as q, doc_so_cong_thuc as dsc, mo_hinh_ai, pt_thanh_toan
from vagabond.khung.kiem_thu.nen import ca, dung, la

BANG = {p["ten"]: p for p in pt_thanh_toan.MAC_DINH}
MON = [{"ma": "M1", "ten": "Croissant mẫu, Mini size"}, {"ma": "M2", "ten": "Croissant mẫu, Full size"}, {"ma": "M3", "ten": "Trà mẫu, Size M, Đá"}]


def _app(dong, **k):
	return q.ghep_app(MON, dict({"loai": "don_app", "san": "GrabFood", "ma": "GF-689", "dong": dong}, **k), BANG)


@ca("v1323 đơn app: món chắc thì vào giỏ, chưa chắc món hay số lượng thì để thu ngân chọn")
def _don_app():
	r = _app([{"ten": "Croissant Mini", "sl": 2, "stt": 1}, {"ten": "Trà", "sl": "1", "stt": "3", "ghi_chu": "ít đường"},
		{"ten": "Trà", "sl": 1, "stt": 3}, {"ten": "Croissant Mini", "sl": 1, "stt": 1},
		{"ten": "Croissant", "sl": 3, "stt": None, "gan": [1, 2, 2, 99, "x"]}, {"ten": "Trà", "sl": None, "stt": 3}], tong_mon=8)
	la("nguồn, mã, tổng", (r["san"], r["ma"], r["tong"]), ("GrabFood", "GF-689", 8))
	la("cùng món cùng lời dặn thì cộng, khác lời dặn để riêng", [(m["item_code"], m["qty"], m["gc"]) for m in r["mon"]], [("M1", 3, ""), ("M3", 1, "ít đường"), ("M3", 1, "")])
	la("chưa rõ cỡ, chưa rõ số thì để chọn", [(x["ten"], x["qty"], [g["item_code"] for g in x["gan"]]) for x in r["la"]], [("Croissant", 3, ["M1", "M2"]), ("Trà", None, ["M3"])])
	for nhan, d in (("số 0", {"sl": 0}), ("số lẻ", {"sl": 1.5}), ("số âm", {"sl": -1}), ("quá lớn", {"sl": 5000}), ("chữ", {"sl": "hai"}), ("đúng sai", {"sl": True}), ("không phải số", {"sl": float("nan")}), ("vô cực", {"sl": float("inf")}), ("số thứ tự vô cực", {"sl": 1, "stt": float("inf")}), ("món ngoài danh sách", {"sl": 1, "stt": 4}), ("món số 0", {"sl": 1, "stt": 0})):
		r = _app([dict({"ten": "A", "stt": 1}, **d)])
		la(nhan + " thì không tự vào giỏ", (r["mon"], len(r["la"])), ([], 1))
	r = _app([{"sl": 1}, "hỏng"] + [{"ten": "Trà", "sl": 1, "stt": 3}] * 45)
	la("dòng không đọc được, dòng quá trần không mất âm thầm", ([x["ten"] for x in r["la"]], r["mon"][0]["qty"]), (["Dòng chưa đọc được tên"] * 2 + ["Các món từ dòng 41 của đơn"], 38))


@ca("v1323 mã đơn app: gõ tắt thì thêm đầu mã, sai dạng thì bỏ trống chứ không điền sai")
def _ma_app():
	for san, ma, mong in (("GrabFood", "689", "GF-689"), ("GrabFood", "gf-689", "GF-689"), ("GrabFood", "A-6XYZ", ""), ("ShopeeFood", "#3621", "3621"), ("ShopeeFood", "12345-3621", ""),
			("BeFood", "76481763", "76481763"), ("GreenSM Food", "3621", "XSM-3621"), ("App lạ", "689", ""), (None, "689", ""), ("GrabFood", None, "")):
		la("%s %s" % (san, ma), _app([], san=san, ma=ma)["ma"], mong)
	la("app lạ thì để trống nguồn", _app([], san="App lạ")["san"], "")
	la("ảnh sai loại", [q.ghep_app(MON, {"loai": x}, BANG) for x in ("bill_the", "khac", None)] + [q.ghep_app(MON, [], BANG)], [{"loai": "bill_the"}] + [{"loai": "khac"}] * 3)


@ca("v1323 bill thẻ: Shinhan chỉ lấy mã chuẩn chi 6 ký tự, giữ số 0 đầu, không lấy số tham chiếu 12 số")
def _the():
	def t(**k):
		r = q.ghep_the(dict({"loai": "bill_the", "may": "SHINHAN BANK", "thanh_cong": True}, **k), BANG)
		return r["pt"], r["ma"], r["tien"], r["hong"]
	S, P = "Thẻ - ShinhanBank", "Thẻ - Payoo"
	for nhan, k, mong in (
		("giữ số 0 đầu", dict(chuan_chi="046327", tham_chieu="710000000044", tien="145.000 đ"), (S, "046327", 145000, 0)),
		("chữ thường, có khoảng trắng", dict(chuan_chi=" f72 162", tien=90000), (S, "F72162", 90000, 0)),
		("chỉ có số tham chiếu thì để trống", dict(tham_chieu="710000000044"), (S, "", 0, 0)),
		("số tham chiếu cũng 6 ký tự vẫn không lấy thay mã chuẩn chi", dict(tham_chieu="249853"), (S, "", 0, 0)),
		("mã thiếu ký tự thì để trống", dict(chuan_chi="46327"), (S, "", 0, 0)),
		("Payoo lấy được số tham chiếu", dict(may="Payoo", tham_chieu="249853"), (P, "249853", 0, 0)),
		("máy lạ giữ dạng 6 ký tự", dict(may="", chuan_chi="249853"), ("", "249853", 0, 0)),
		("bill huỷ", dict(chuan_chi="046327", thanh_cong=False), (S, "046327", 0, 1)),
	):
		la(nhan, t(**k), mong)
	la("ảnh đơn app", q.ghep_the({"loai": "don_app"}, BANG), {"loai": "don_app"})


JPG = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 40).decode()


@ca("v1323 gọi đọc ảnh: kiểm quyền trước, bill thẻ không gửi danh mục món, không ghi gì, hết lượt hay ảnh sai thì báo nhập tay")
def _goi():
	vet = NS(than=[], quyen=0, viec=[])

	class Loi(Exception):
		pass

	def nem(c):
		raise Loi(c)

	def goi_ai(rq, khoa, mh, dung_than, cho, viec=""):
		vet.than.append(dung_than(mh)); vet.viec.append(viec)
		return NS(status_code=200, json=lambda: {"content": [{"type": "text", "text": vet.tra}]}), mh

	def quyen():
		vet.quyen += 1
	luot = {"n": True}
	bh = NS(_kiem_quyen_ban=quyen)  # ban_hang nạp requests ngay đầu tệp, máy CI không có
	fr = NS(throw=nem)
	rq = NS(exceptions=NS(RequestException=OSError))
	with patch.object(q, "frappe", fr), patch.object(q, "_luot", lambda: luot["n"]), patch.object(q, "_ds_mon_nho", lambda: MON), patch.dict(sys.modules, {"vagabond.ban_hang": bh}), \
			patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(dsc, "_khoa", lambda: "khoa-gia"), patch.object(mo_hinh_ai, "goi", goi_ai), patch.object(pt_thanh_toan, "bang_tham_chieu", lambda: BANG), patch.dict(sys.modules, {"requests": rq}):
		def loi(*a):
			try:
				q.doc(*a)
			except Loi as e:
				return str(e)
			return ""
		vet.tra = '{"loai": "bill_the", "may": "Shinhan", "chuan_chi": "046327", "tien": 145000}'
		la("đọc bill", q.doc(JPG, "the"), {"loai": "bill_the", "pt": "Thẻ - ShinhanBank", "ma": "046327", "tien": 145000, "hong": 0})
		dung("bill thẻ không kèm danh mục món", "Croissant" not in str(vet.than[-1]))
		vet.tra = '{"loai": "don_app", "san": "ShopeeFood", "ma": "3621", "dong": [{"ten": "Trà", "sl": 1, "stt": 3}]}'
		la("đọc đơn", [m["item_code"] for m in q.doc(JPG, "app")["mon"]], ["M3"])
		dung("đơn app kèm danh mục món", "3 | Trà mẫu" in str(vet.than[-1]))
		dung("dặn không chép dữ liệu khách", all("Không chép tên khách, số điện thoại" in str(t) for t in vet.than))
		la("ghi đúng tên việc chi phí AI", (vet.viec, q.VIEC_AI in chi_phi_ai_thuan.TEN_VIEC, vet.quyen), ([q.VIEC_AI] * 2, True, 2))
		so = len(vet.than)
		dung("không có ảnh", "Chưa có ảnh" in loi("", "app"))
		dung("ảnh không phải JPG, PNG", "JPG" in loi(base64.b64encode(b"khong phai anh").decode(), "app"))
		dung("loại lạ", loi(JPG, "khac"))
		luot["n"] = False
		dung("hết lượt thì mời nhập tay", "nhập tay" in loi(JPG, "the"))
		la("các lần đó không tốn lượt gọi", len(vet.than), so)
		luot["n"] = True; vet.tra = "không đọc được"
		dung("AI trả chữ thường", "nhập tay" in loi(JPG, "the"))
		vet.tra = "{}"
		with patch.object(bh, "_kiem_quyen_ban", lambda: nem("chưa được cấp quyền")):
			so = len(vet.than)
			dung("không có quyền bán hàng thì dừng trước khi gọi", "quyền" in loi(JPG, "the") and len(vet.than) == so)


@ca("v1323 bấm Chụp trên màn Tính tiền thật: điền món, mã, nguồn; dòng chưa chắc bấm chọn; chậm thì không điền nhầm bill")
def _man():
	r = subprocess.run(["node", str(Path(__file__).with_name("gia_lap_trang.js")), "--chup-quay"], capture_output=True, text=True, timeout=120)
	dung("ca node: " + (r.stderr or r.stdout)[-1500:], r.returncode == 0)
