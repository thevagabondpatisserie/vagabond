# -*- coding: utf-8 -*-
"""v754: nút "Điền từ chat" trên thẻ Tạo đơn của Chat tư vấn khách (anh Việt 08/12/2026).

Trợ lý đọc hội thoại, điền sẵn các ô còn trống; ô trợ lý điền viền vàng "AI điền, kiểm lại" tới khi
Sales sửa hoặc bấm Đã kiểm. Trợ lý KHÔNG tự lên đơn. Ca chốt:
  - phần thuần đọc câu trả lời của mô hình: giá trị sai dạng thì bỏ, không điền sai vào nháp
    (số điện thoại, ngày đã qua, khung giờ ngoài khung, mã món lạ, số tài khoản trong ghi chú);
  - cửa máy chủ: chưa có khoá thì báo, hết lượt trong ngày thì báo, hội thoại trống thì báo, mô hình
    lỗi thì báo câu dễ hiểu và ghi Error Log, không lưu nháp, không lên đơn;
  - màn hình chạy thật trong node (hanh_vi/tao_don_754.js).

Mọi tên, số điện thoại, địa chỉ, mã món trong ca là dữ liệu giả.
"""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import hop_thu_thuan as t  # noqa: E402

KHUNG = ("9h - 11h", "11h - 13h", "13h - 15h", "15h - 17h", "17h - 19h", "19h - 21h")


def _json(**k):
	d = {"ten": "", "sdt": "", "tai_quay": None, "dia_chi": "", "nguoi_nhan_khac": False, "ten_nhan": "", "sdt_nhan": "",
		"ngay": "", "gio": "", "mon": [], "loi_chuc": "", "ghi_chu": ""}
	d.update(k)
	return "Đây là kết quả:\n" + json.dumps(d, ensure_ascii=False)


@ca("v754 khung giờ của giờ khách nói: đầu khung tính vào khung, ngoài giờ giao thì rỗng")
def _khung():
	la("14:30", t.khung_cua_gio("14:30", KHUNG), "13h - 15h")
	la("15h đúng đầu khung", t.khung_cua_gio("15h", KHUNG), "15h - 17h")
	la("9h30", t.khung_cua_gio("9h30", KHUNG), "9h - 11h")
	la("7:00 ngoài giờ giao", t.khung_cua_gio("7:00", KHUNG), "")
	la("21:00 hết giờ", t.khung_cua_gio("21:00", KHUNG), "")
	la("chữ lạ", t.khung_cua_gio("chiều", KHUNG), "")
	la("giờ sai", t.khung_cua_gio("25:00", KHUNG), "")


@ca("v754 đọc trích đơn của trợ lý: làm sạch từng ô, bỏ giá trị sai dạng, món lạ ra danh sách chưa khớp")
def _doc():
	ma = {"M1", "M2"}
	d, chua = t.doc_ai_dien(_json(ten="Chị Thử", sdt="+84 900 000 001", dia_chi="5 Đường Thử, Phường Thử", ngay="2026-12-24",
		gio="14:00", mon=[{"ma": "M1", "sl": 2}, {"ma": "M1", "sl": "1"}, {"ma": "", "ten": "Bánh Lạ", "sl": 1}, {"ma": "M9", "sl": 1}],
		loi_chuc="Mừng Giáng sinh", ghi_chu="Ít ngọt"), ma, KHUNG, "2026-12-09")
	la("các ô đọc được", d, {"ten": "Chị Thử", "sdt": "0900000001", "dia_chi": "5 Đường Thử, Phường Thử", "ngay": "2026-12-24",
		"khung_gio": "13h - 15h", "mon": [{"ma": "M1", "sl": 3}], "loi_chuc": "Mừng Giáng sinh", "ghi_chu": "Ít ngọt"})
	la("món chưa khớp mã (tên khách nói, mã lạ)", chua, ["Bánh Lạ", "M9"])
	d, _ = t.doc_ai_dien(_json(sdt="12345", ngay="2026-12-01", gio="7:00", ten="A"), ma, KHUNG, "2026-12-09")
	la("số sai dạng, ngày đã qua, giờ ngoài khung, tên một chữ: bỏ hết", d, {})
	d, _ = t.doc_ai_dien(_json(ngay="2027-12-24"), ma, KHUNG, "2026-12-09")
	la("ngày quá xa (hơn 180 ngày): bỏ", d, {})
	d, _ = t.doc_ai_dien(_json(ngay="2026-12-09"), ma, KHUNG, "2026-12-09")
	la("ngày hôm nay: nhận", d, {"ngay": "2026-12-09"})
	d, _ = t.doc_ai_dien(_json(tai_quay=True, dia_chi="5 Đường Thử, Phường Thử"), ma, KHUNG, "2026-12-09")
	la("khách tự lấy: không điền địa chỉ", d, {"tai_quay": 1})
	d, _ = t.doc_ai_dien(_json(tai_quay="có"), ma, KHUNG, "2026-12-09")
	la("tai_quay không phải đúng/sai: bỏ", d, {})
	d, _ = t.doc_ai_dien(_json(ten_nhan="Anh Nhận", sdt_nhan="0900000003"), ma, KHUNG, "2026-12-09")
	la("người nhận chỉ lấy khi trợ lý nói người nhận khác", d, {})
	d, _ = t.doc_ai_dien(_json(nguoi_nhan_khac=True, ten_nhan="Anh Nhận", sdt_nhan="0900000003"), ma, KHUNG, "2026-12-09")
	la("người nhận khác", d, {"ten_nhan": "Anh Nhận", "sdt_nhan": "0900000003"})
	d, _ = t.doc_ai_dien(_json(ghi_chu="Chuyển khoản vào 1234567890123 giúp em"), ma, KHUNG, "2026-12-09")
	la("ghi chú có dãy giống số tài khoản: bỏ", d, {})
	d, _ = t.doc_ai_dien(_json(mon=[{"ma": "M2", "sl": 500}, {"ma": "M1", "sl": "x"}]), ma, KHUNG, "2026-12-09")
	la("số lượng chặn 1..99, chữ lạ thành 1", d, {"mon": [{"ma": "M2", "sl": 99}, {"ma": "M1", "sl": 1}]})
	la("không phải JSON", t.doc_ai_dien("Xin lỗi, em chưa đọc được.", ma, KHUNG, "2026-12-09"), ({}, []))
	la("JSON hỏng", t.doc_ai_dien("{ten: ", ma, KHUNG, "2026-12-09"), ({}, []))
	la("ngày rác", t.doc_ai_dien(_json(ngay="24/12"), ma, KHUNG, "2026-12-09"), ({}, []))
	la("đầu số không phải di động: bỏ (một bảng đầu số với kiểm ô thiếu)", t.sdt_viet_nam("0100000001"), "")


@ca("v754 nháp giữ danh sách ô trợ lý điền, chỉ mã ô đã biết; thiếu hay sai kiểu thì rỗng")
def _nhap():
	s, _ = t.chuan_nhap({"ai_dien": ["ten", "mon", "la", 5]}, {"M1"}, {"sales@vd"})
	la("chỉ mã ô đã biết, theo thứ tự O_AI", s["ai_dien"], ["ten", "mon"])
	la("không có", t.chuan_nhap({}, {"M1"}, {"sales@vd"})[0]["ai_dien"], [])
	la("sai kiểu", t.chuan_nhap({"ai_dien": "ten"}, {"M1"}, {"sales@vd"})[0]["ai_dien"], [])
	# Codex #691: lựa chọn Sales đã bấm (Giao tận nơi, người nhận) lưu theo nháp, chỉ mã đã biết.
	s, _ = t.chuan_nhap({"sales_chon": ["nguoi_nhan_la_nguoi_dat", "ten", "tai_quay"]}, {"M1"}, {"sales@vd"})
	la("lựa chọn Sales: chỉ mã đã biết", s["sales_chon"], ["tai_quay", "nguoi_nhan_la_nguoi_dat"])
	la("lựa chọn Sales: thiếu thì rỗng", t.chuan_nhap({}, {"M1"}, {"sales@vd"})[0]["sales_chon"], [])
	la("lựa chọn Sales: sai kiểu thì rỗng", t.chuan_nhap({"sales_chon": "tai_quay"}, {"M1"}, {"sales@vd"})[0]["sales_chon"], [])


@ca("v754 hội thoại gửi trợ lý: mỗi tin mang thứ, ngày, giờ gửi; bỏ tin rỗng; luật quy ngày theo tin nói ngày đó")
def _thoi_diem():
	import datetime

	la("thứ ngày giờ", t.nhan_ngay("2026-12-08 21:30:00"), "Thứ Ba 08/12/2026 21:30")
	la("không giờ", t.nhan_ngay("2026-12-09", co_gio=False), "Thứ Tư 09/12/2026")
	la("kiểu datetime", t.nhan_ngay(datetime.datetime(2026, 12, 13, 8, 5)), "Chủ nhật 13/12/2026 08:05")
	la("cuối tháng hai", t.nhan_ngay("2027-02-28 23:59:00"), "Chủ nhật 28/02/2027 23:59")
	la("không đọc được", t.nhan_ngay("x"), "")
	la("hội thoại", t.dong_hoi_thoai([Doi(chieu="Vào", noi_dung="Mai giao giúp em", luc="2026-12-08 21:30:00"),
		Doi(chieu="Ra", noi_dung="  ", luc="2026-12-08 21:31:00"), Doi(chieu="Ra", noi_dung="Dạ", luc="2026-12-09 08:00:00"),
		Doi(chieu="Vào", noi_dung="Ok", luc=None)]),
		"[Thứ Ba 08/12/2026 21:30] Khách: Mai giao giúp em\n[Thứ Tư 09/12/2026 08:00] Tiệm: Dạ\nKhách: Ok")
	la("cắt tin dài", len(t.dong_hoi_thoai([Doi(chieu="Vào", noi_dung="a" * 900, luc="")])), len("Khách: ") + 800)
	dung("luật: quy ngày theo thời điểm của tin", "thời điểm của CHÍNH tin" in t.LUAT_DIEN_DON)


class _Bo:
	def __init__(self):
		self.d = {}

	def get_value(self, k):
		return self.d.get(k)

	def set_value(self, k, v, expires_in_sec=None):
		self.d[k] = v


def _nem(msg, exc=None, *a, **k):
	raise (exc or frappe.ValidationError)(msg)


def _chay(tin=None, co_khoa=True, tra=None, loi=None, bo=None, co_ht=True):
	"""Gọi hop_thu_don.dien_tu_chat với các nguồn giả. Trả (kết quả hoặc câu lỗi, các lần gọi)."""
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_tro_ly, lib
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import loc_hoac

	ghi = {"goi": [], "log": [], "kiem": 0, "luu": 0}
	tin = tin if tin is not None else [Doi(chieu="Vào", noi_dung="Cho em 2 bánh M1 giao 24/12 lúc 2 giờ chiều", luc="2026-12-09 10:00:00"),
		Doi(chieu="Ra", noi_dung="Dạ tiệm ghi nhận ạ", luc="2026-12-09 10:01:00")]

	def goi(c, he, hoi, dai, **k):
		from vagabond import mo_hinh_ai

		# v874: lời gửi là HaiPhan (phần đầu đọc cache); ghép lại để đọc như chữ cũ.
		ghi["goi"].append((he, mo_hinh_ai.chuoi_nguoi(hoi), dai))
		if loi:
			raise loi
		return tra if tra is not None else _json(mon=[{"ma": "M1", "sl": 2}], ngay="2026-12-24", gio="14:00")

	bo = bo or _Bo()
	va = [um.patch.object(hd.hop_thu, "_kiem", lambda *a, **k: ghi.__setitem__("kiem", ghi["kiem"] + 1)),
		um.patch.object(frappe.db, "exists", lambda *a, **k: co_ht, create=True),
		um.patch.object(frappe, "get_all", lambda *a, **k: loc_hoac(list(reversed(tin)), k.get("or_filters"))[:k.get("limit_page_length") or None]),
		um.patch.object(frappe, "throw", _nem), um.patch.object(frappe, "cache", lambda: bo, create=True),
		um.patch.object(frappe, "log_error", lambda *a, **k: ghi["log"].append(k.get("title") or a), create=True),
		um.patch.object(frappe, "get_traceback", lambda *a, **k: "tb", create=True),
		um.patch.object(frappe.utils, "nowdate", lambda: "2026-12-09", create=True),
		um.patch.object(lib, "cfg", lambda: Doi()), um.patch.object(lib, "key", lambda c, f: "khoa-gia" if co_khoa else ""),
		um.patch.object(hop_thu_tro_ly, "_goi", goi),
		um.patch.object(hd, "_mon_cho_ai", lambda: [Doi(ma="M1", ten="Bánh Thử Một", gia=100000), Doi(ma="M2", ten="Bánh Thử Hai", gia=50000)]),
		um.patch.object(hd, "_gia_mon", lambda ds: {m: {"ten": "Tên " + m, "gia": 100000 if m == "M1" else 0, "anh": ""} for m in ds}),
		um.patch.object(hd, "luu_nhap", lambda *a, **k: ghi.__setitem__("luu", 1)),
		um.patch.object(hd, "len_don", lambda *a, **k: ghi.__setitem__("luu", 1))]
	for v in va:
		v.start()
	try:
		try:
			kq = hd.dien_tu_chat("HT-1")
		except Exception as e:
			kq = "LỖI: " + str(e)
	finally:
		for v in reversed(va):
			v.stop()
	return kq, ghi


@ca("v754 cửa Điền từ chat: kiểm quyền, gửi hội thoại và danh sách món cho trợ lý, trả ô đã làm sạch kèm tên giá món; không lưu nháp, không lên đơn")
def _cua():
	kq, g = _chay()
	la("đã kiểm quyền", g["kiem"], 1)
	la("ô trả về", kq, {"dien": {"mon": [{"ma": "M1", "sl": 2, "ten": "Tên M1", "gia": 100000, "anh": ""}], "ngay": "2026-12-24",
		"khung_gio": "13h - 15h"}, "chua_khop": [], "goi_y_mon": [], "lap_lai": 0})
	he, hoi, dai = g["goi"][0]
	la("luật trích đơn một nguồn", he, t.LUAT_DIEN_DON)
	dung("hội thoại cũ trước, mới sau", hoi.index("Khách: Cho em") < hoi.index("Tiệm: Dạ tiệm"))
	dung("mỗi tin mang thời điểm gửi", "[Thứ Tư 09/12/2026 10:00] Khách: Cho em" in hoi and "[Thứ Tư 09/12/2026 10:01] Tiệm: Dạ tiệm" in hoi)
	dung("có danh sách món kèm mã", "M1 | Bánh Thử Một | 100000" in hoi)
	dung("có hôm nay và khung giờ", "Hôm nay: Thứ Tư 09/12/2026." in hoi and "13h - 15h" in hoi)
	la("không lưu nháp, không lên đơn", g["luu"], 0)
	kq, _ = _chay(tra=_json(mon=[{"ma": "M2", "sl": 1}]))
	la("món giá 0 (ngừng bán): bỏ khỏi ô điền", kq["dien"], {})


@ca("v754 cửa Điền từ chat: chưa có khoá, hội thoại trống, hết lượt trong ngày, mô hình lỗi đều báo câu dễ hiểu")
def _cua_loi():
	kq, g = _chay(co_khoa=False)
	dung("chưa có khoá", str(kq).startswith("LỖI: Trợ lý chưa có khoá API") and not g["goi"])
	kq, g = _chay(tin=[])
	dung("hội thoại trống", "chưa có tin nhắn" in str(kq) and not g["goi"])
	kq, g = _chay(tin=[Doi(chieu="Vào", noi_dung="   ", luc="x")])
	dung("chỉ có tin rỗng (ảnh, sticker)", "chưa có tin nhắn" in str(kq) and not g["goi"])
	kq, g = _chay(co_ht=False)
	dung("hội thoại không có", "Không tìm thấy hội thoại" in str(kq))
	kq, g = _chay(loi=RuntimeError("Mô hình trả lỗi 529"))
	dung("mô hình lỗi: câu dễ hiểu, không lộ lỗi máy", str(kq).startswith("LỖI: Trợ lý chưa đọc được") and "529" not in str(kq))
	la("mô hình lỗi: ghi Error Log", len(g["log"]), 1)
	bo = _Bo()
	from vagabond import hop_thu_don as hd
	bo.d[hd.KHOA_DEM_DIEN + "2026-12-09"] = hd.TRAN_DIEN_NGAY
	kq, g = _chay(bo=bo)
	dung("hết lượt trong ngày: không gọi trợ lý", "hết %d lượt" % hd.TRAN_DIEN_NGAY in str(kq) and not g["goi"])
	bo.d[hd.KHOA_DEM_DIEN + "2026-12-09"] = hd.TRAN_DIEN_NGAY - 1
	kq, g = _chay(bo=bo)
	dung("lượt cuối trong ngày vẫn chạy", isinstance(kq, dict) and len(g["goi"]) == 1)


@ca("v754 thẻ Tạo đơn chạy thật trong node: Điền từ chat chỉ điền ô trống, không đè chữ Sales gõ khi đang chờ, viền vàng, sửa thì tắt, Đã kiểm, lời trả muộn bỏ, không khoá không có nút")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tao_don_754.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-800:]}
	la("không lỗi", kq.get("loi"), None)
	la("có khoá trợ lý: có nút", kq.get("co_nut"), 1)
	la("bấm hai lần khi đang chờ: một lượt hỏi", kq.get("so_luot_hoi"), 1)
	la("không đè chữ Sales (tên gõ trước, số gõ trong lúc chờ)", kq.get("giu_chu_sales"), {"ten": "Chị Có Sẵn", "sdt": "0900000009"})
	la("ô trống được điền", kq.get("da_dien"), {"ngay": "2026-12-24", "loi_chuc": "Mừng Giáng sinh", "khung": "14:00 - 16:00", "so_mon": 1})
	la("viền vàng đúng các ô trợ lý điền", kq.get("vang"), ["dia_chi", "khung_gio", "loi_chuc", "mon", "ngay"])
	la("chữ trên ô vàng", kq.get("chu_vang"), "AI điền, kiểm lại")
	dung("báo số ô và món chưa khớp", "đã điền 5 ô" in kq.get("thong_bao", "") and "Bánh Lạ" in kq.get("thong_bao", ""))
	dung("v759 báo món chưa rõ loại", "chọn ở mục Món" in kq.get("thong_bao", ""))
	la("v759 gợi ý món trong mục Món", kq.get("goi_y"), {"so_dong": 2, "chu": ["Panettone Nhỏ", "Panettone Lớn"],
		"nhan": 'Khách nhắc "Panettone" x2: chọn đúng món'})
	la("v759 bấm gợi ý: thêm đúng món, đúng số lượng, gợi ý biến mất", kq.get("goi_y_sau"), {"con": 0, "mon": ["M2x2", "M8x2"]})
	la("Codex #696: Điền từ chat lần hai không đưa lại gợi ý đã chọn", kq.get("goi_y_lan2"), {"con": 0, "mon": ["M2x2", "M8x2"]})
	la("nháp lưu danh sách ô trợ lý điền", kq.get("nhap_luu"), ["dia_chi", "khung_gio", "loi_chuc", "mon", "ngay"])
	la("Sales sửa ô ngày: viền ô đó tắt", kq.get("sua_mot_o"), ["dia_chi", "khung_gio", "loi_chuc", "mon"])
	la("bấm Đã kiểm: hết viền vàng, nháp rỗng, nút ẩn", kq.get("da_kiem"), {"vang": [], "nhap": [], "nut": 0})
	la("lời trả tới sau khi rời thẻ: không đụng nháp, không báo", kq.get("tra_muon"), {"nhap_doi": 0, "ten": "", "bao": 0})
	la("chưa có khoá: không có nút", kq.get("khong_khoa"), 0)
	la("ghép: nhận tại quầy chỉ khi chưa có địa chỉ; không thay món đã chọn", kq.get("ghep", {}).get("quay"), [["tai_quay"], 1, "", 1])
	la("ghép: người nhận khác khi hai ô trống; địa chỉ có sẵn thì không đổi sang tại quầy", kq.get("ghep", {}).get("nhan"),
		[["ten_nhan", "sdt_nhan"], 0, 0, "Anh Nhận"])
	# Codex #691: giá trị 0 Sales đã bấm là lựa chọn, không phải ô trống.
	la("Sales bấm Giao tận nơi, bật lại người nhận khi trợ lý đang đọc: trợ lý không đổi", kq.get("sales_chon"),
		{"tai_quay": 0, "nguoi_dat": 1, "ten_nhan": "", "chon": ["nguoi_nhan_la_nguoi_dat", "tai_quay"]})
	la("ghép: đã chọn Giao tận nơi thì không sang tại quầy, vẫn điền địa chỉ", kq.get("ghep", {}).get("chon_giao"),
		[["dia_chi"], 0, "5 Đường Thử, Phường Thử"])
	la("ghép: công tắc người nhận còn mặc định thì trợ lý được điền người nhận khác", kq.get("ghep", {}).get("mac_dinh"),
		[["ten_nhan", "sdt_nhan"], 0])
	la("ghép: Sales đã bật người nhận là người đặt thì không đổi", kq.get("ghep", {}).get("chon_nhan"), [[], 1, ""])
	# Codex #691: cờ đang hỏi nằm trên lượt mở thẻ, không mất khi thẻ vẽ lại nút.
	la("chọn khung giờ khi đang chờ rồi bấm lại: một lượt hỏi, nút vẫn báo đang đọc; lỗi thì bấm lại được", kq.get("ve_lai"),
		{"chu_khi_ve_lai": "Trợ lý đang đọc hội thoại...", "so_luot": 1, "chu_sau_loi": 1, "so_luot_sau_loi": 3})
