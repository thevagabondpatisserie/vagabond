# -*- coding: utf-8 -*-
"""v1316 Chụp khay bánh, máy điền số đếm (anh Việt chọn 31/12/2026). Dữ liệu giả.

Bấm trên màn ở hanh_vi/khay_banh_1316.js; chạy trên ERPNext ở kiem_that/thu_khay_banh_1316.py.
"""

import json
import subprocess
from io import BytesIO
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import dem_khay_banh as D, kiem_cuoi_ngay as K  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
MON = [{"ma": "BA1", "ten": "Bánh Một", "size": "", "lo": ["kiem_tay"]}, {"ma": "BA2", "ten": "Bánh Hai", "size": "12cm", "lo": ["kiem_tay"]},
	{"ma": "BA3", "ten": "Bánh hai", "size": "16cm", "lo": ["kiem_tay"]}, {"ma": "BA4", "ten": "Bánh Bốn", "size": "", "lo": ["dem_d1", "dem_sx"]},
	{"ma": "BA9", "ten": "Bánh Ngưng", "size": "", "lo": [], "ngoai": 1}]


def _x(stt, so, hang=None, chac=True, **k):
	return dict({"stt": stt, "so": so, "hang": [so] if hang is None else hang, "chac": chac, "mo_ta": "bánh tròn đỏ"}, **k)


def _xep(*ds, **k):
	return D.xep(dict({"loai": list(ds)}, **k), MON)


@ca("v1316 đếm khay: chỉ điền sẵn món chắc, một cỡ, một ngày làm; còn lại người đếm ghi, không đoán")
def _phep():
	r = _xep(_x(1, 4, [2, 2]), _x("5", 2), _x(None, 3), che=True)
	la("chắc thì điền", (r["so"], r["xem"], r["che"], r["tong"]), ({"BA1": {"kiem_tay": 4}}, [], 1, 9))
	la("món ngoài bảng và bánh lạ đều nói ra, không điền", r["la"], [{"ten": "bánh tròn đỏ", "ma": "", "so": 3}, {"ten": "Bánh Ngưng", "ma": "BA9", "so": 2}])
	la("không chắc", _xep(_x(1, 4, chac=False))["xem"], [{"ma": "BA1", "so": 4, "vi": "chua_chac"}])
	la("chữ true không phải là chắc", _xep(_x(1, 4, chac="true"))["so"], {})
	la("cộng từng hàng không ra tổng thì không tin", [_xep(_x(1, 4, h))["so"] for h in ([2, 1], [], "4", [True, 3])], [{}] * 4)
	la("một món máy trả hai dòng thì để người xem", _xep(_x(1, 2), _x(1, 3)), {"so": {}, "xem": [{"ma": "BA1", "so": 5, "vi": "chua_chac"}], "la": [], "che": 0, "tong": 5})
	la("cùng tên khác cỡ, kể cả khác hoa thường", [_xep(_x(i, 2))["xem"][0]["vi"] for i in (2, 3)], ["co", "co"])
	la("nhiều ngày làm", _xep(_x(4, 2))["xem"], [{"ma": "BA4", "so": 2, "vi": "ngay"}])
	la("số thứ tự ngoài danh sách là bánh lạ, không lấy món gần nhất", [_xep(_x(i, 1))["so"] for i in (0, 6, -1, True, 1.0, "x")], [{}] * 6)


@ca("v1316 đếm khay: không bao giờ trả số 0, số hỏng, số quá lớn")
def _khong():
	la("0 không phải là hết bánh", [_xep(_x(1, s, [0]))[k] for s in (0, -2, None, "4", 2.5, True, D.KHAY_TOI_DA + 1) for k in ("so", "xem", "la")], [{}, [], []] * 7)
	la("câu trả lời hỏng", [D.xep(x, MON) for x in (None, [], {}, {"loai": "x"}, {"loai": [None, 3]})], [{"so": {}, "xem": [], "la": [], "che": 0, "tong": 0}] * 5)


@ca("v1316 bảng ảnh mẫu: đủ ô, chia tấm, ảnh dọc ngang đều giữ trọn hình")
def _anh():
	try:
		from PIL import Image
	except ImportError:
		return

	def anh(w, h):
		b = BytesIO()
		Image.new("RGB", (w, h), "red").save(b, "JPEG")
		return Image.open(BytesIO(b.getvalue()))

	o = D.o_mau(anh(900, 300))
	with Image.open(BytesIO(o)) as a:
		la("ô vuông, nền trắng trên dưới", (a.size, a.getpixel((100, 5))[1] > 240, a.getpixel((100, 100))[1] < 40), ((D.O, D.O), True, True))
	tam = D.bang_mau([(i, o) for i in range(1, 24)])
	la("23 món: tấm đủ và tấm một hàng", [Image.open(BytesIO(t)).size for t in tam], [(1000, 920), (1000, 230)])
	la("không món nào có ảnh", D.bang_mau([]), [])


def _chay(tra, bang=None, mau=None):
	"""Chạy hàm THẬT doc() với bảng giả; trả (kết quả, khối gửi máy, lượt ghi)."""
	from unittest.mock import MagicMock, patch

	import frappe
	from types import SimpleNamespace as N

	from vagabond import mo_hinh_ai

	gui, ghi = [], []

	def goi(rq, khoa, mo_hinh, dung_than, cho, viec=""):
		t = dung_than(mo_hinh)
		gui.append((t["messages"][0]["content"], t["system"], viec))
		return tra

	bang = bang or {"sua": 1, "dong": [
		{"ma": "BA1", "ten": "Bánh Một", "size": "", "hinh": "", "co": 1, "lo": [{"o": "kiem_tay", "nhan": "", "so": None}], "ket": None},
		{"ma": "BA2", "ten": "Bánh Hai", "size": "12cm", "hinh": "", "co": 1, "lo": [{"o": "kiem_tay", "nhan": "", "so": 777}],
			"ket": {"dem": 777, "may": 888, "lech": -111, "sau": 0}}]}
	db = MagicMock()
	db.set_value = lambda *a, **k: ghi.append(a)
	with patch.object(frappe, "db", db, create=True), patch.object(K, "_chan_ghi", lambda *a: None), patch.object(D, "getdate", lambda *a: "2026-12-31"), \
			patch.object(K, "_mo", lambda *a, **k: N(doctype="Vagabond Kiem Kho Diem", name="KK-GIA")), patch.object(K, "_bang", lambda *a: bang), \
			patch.object(D, "_mon_ngoai", lambda co: []), patch.object(D, "anh_mau", lambda m: mau or {}), \
			patch.object(K, "_anh_vua_chup", lambda *a: ("TEP1", b"\xff\xd8\xffanh", "image/jpeg")), patch.object(K, "_luot", lambda *a: True), \
			patch.object(mo_hinh_ai, "goi", goi), \
			patch.object(K, "_hoi_anh", lambda hoi, cau: hoi(None, "k")):
		return D.doc("D1", "2026-12-31", "/private/files/x.jpg"), gui, ghi


@ca("v1316 đếm khay: số đếm, số Còn không bao giờ gửi cho máy; không ghi số nào; ảnh đính vào bảng của ngày")
def _cua():
	r, gui, ghi = _chay({"loai": [_x(1, 3)]})
	chu = json.dumps([k for k in gui[0][0] if k["type"] == "text"], ensure_ascii=False) + gui[0][1]
	la("không lộ số", [s for s in ("777", "888", "111", "BA1") if s in chu], [])
	dung("có tên và cỡ", "1 | Bánh Một | " in chu and "2 | Bánh Hai | 12cm" in chu)
	la("ảnh khay đứng đầu", (gui[0][0][0]["type"], len(gui), gui[0][2]), ("image", 1, D.VIEC_AI))
	la("điền sẵn", r["so"], {"BA1": {"kiem_tay": 3}})
	la("chỉ đính ảnh, không ghi gì khác", ghi, [("File", "TEP1", {"attached_to_doctype": "Vagabond Kiem Kho Diem", "attached_to_name": "KK-GIA"})])
	loi, dem = "", []
	try:
		_r, dem, _g = _chay({}, bang={"sua": 0, "dong": []})
	except Exception as e:
		loi = str(e)
	dung("đã chốt thì dừng, không gọi máy: " + loi, "đã chốt" in loi and not dem)


@ca("v1316 đếm khay: không có quyền ghi thì dừng trước khi đọc bảng hay tốn lượt")
def _quyen():
	from unittest.mock import patch

	import frappe

	cham = []
	with patch.object(frappe, "has_permission", lambda *a, **k: False, create=True), patch.object(K, "_mo", lambda *a, **k: cham.append("bang")), \
			patch.object(K, "_luot", lambda *a: cham.append("luot")), patch.object(K, "getdate", lambda *a: "2026-12-31"), patch.object(D, "getdate", lambda *a: "2026-12-31"), \
			patch.object(frappe, "PermissionError", PermissionError, create=True):
		try:
			D.doc("SALES", "2026-12-31", "/private/files/x.jpg")
			loi = ""
		except Exception as e:
			loi = str(e)
	dung("báo thiếu quyền: " + loi, "chưa có quyền" in loi)
	la("chưa chạm gì", cham, [])


@ca("v1316 bấm thật trên màn: cộng nhiều khay, bỏ khay, giữ số người gõ, không tự lưu")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/khay_banh_1316.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node: " + (r.stdout + r.stderr)[-1500:], r.returncode, 0)
