# -*- coding: utf-8 -*-
"""v951 trợ lý sổ tay: AI chọn mục, câu AI gợi ý có nhãn, gom câu sổ tay còn thiếu (anh Việt chọn 22/12/2026).

Phần thuần chạy thẳng tro_ly_ai_thuan. Đường hoi() nạp THẬT tro_ly.py với requests giả. Màn nạp nguyên
app_bep.js vào node. Lưu nhật ký và quyền thật kiểm ở khung/kiem_that/thu_tro_ly_951.py. Dữ liệu giả.
"""
import json
import os
import subprocess
import types

from vagabond import tro_ly_ai_thuan as A
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la
from vagabond.khung.kiem_thu.thu_tro_ly_cho_556 import _HetGio, _MatMang, _nap

ST = [
	{"loai": "so_tay", "ten": "Đổi ca", "mo_ta": "Từ khoá: đổi ca, xin nghỉ", "duong": "",
		"chi_tiet": "| Ai dùng | Màn hình | Nút chính |\n|---|---|---|\n| Mọi người | Lịch làm việc (/lich-lam-viec) | [[Gửi yêu cầu]], [[Đổi ca]] |\n"
			"Xem thêm Sao kê (/sao-ke), bấm [[Nút Màn Khác]]."},
	{"loai": "so_tay", "ten": "Sao kê", "mo_ta": "Từ khoá: tiền về", "duong": "", "chi_tiet": "| Kế toán | Sao kê (/sao-ke) | [[Duyệt]] |\n| Kế toán | Sao kê (/sao-ke), Lịch (/lich-lam-viec) | [[Nút Hai Màn]] |"},
	{"loai": "man", "ten": "Lịch làm việc", "mo_ta": "Xem ca của tôi", "duong": "/lich-lam-viec", "chi_tiet": ""},
	{"loai": "man", "ten": "Sao kê", "mo_ta": "Tiền vào ra", "duong": "/sao-ke", "chi_tiet": ""},
	{"loai": "ma", "ten": "doan ma nguon", "mo_ta": "khong duoc vao muc luc", "duong": "", "chi_tiet": ""},
]
LICH, SAO_KE = ST[2], ST[3]


@ca("v951 trợ lý: mục lục gồm mục sổ tay và màn, bỏ đoạn mã nguồn; quá trần thì bỏ từ khoá chứ không mất mục")
def _muc_luc():
	chu, bang = A.muc_luc(ST)
	la("mã", sorted(bang), ["M1", "M2", "S1", "S2"])
	dung("có từ khoá", "S1 | Đổi ca | đổi ca, xin nghỉ" in chu)
	dung("có địa chỉ màn", "M1 | Lịch làm việc | /lich-lam-viec" in chu)
	dung("không có mã nguồn", "ma nguon" not in chu)
	# Số mục tính theo trần để chắc chắn vượt trần dù DAI_TU_KHOA hay TRAN_MUC_LUC đổi.
	n = A.TRAN_MUC_LUC // (A.DAI_TU_KHOA + 10) + 200
	nhieu = [{"loai": "so_tay", "ten": "Mục %d" % i, "mo_ta": "x" * A.DAI_TU_KHOA, "chi_tiet": ""} for i in range(n)]
	du = "\n".join("S%d | Mục %d | %s" % (i + 1, i, "x" * A.DAI_TU_KHOA) for i in range(n))
	dung("dữ liệu thật sự vượt trần", len(du) > A.TRAN_MUC_LUC)
	chu, bang = A.muc_luc(nhieu)
	dung("dưới trần", len(chu) <= A.TRAN_MUC_LUC)
	dung("quá trần thì bỏ từ khoá", "xxxx" not in chu)
	la("đủ mọi mục, còn mã cuối", (chu.count("\n") + 1, ("S%d | Mục %d" % (n, n - 1)) in chu, len(bang)), (n, True, n))
	it = nhieu[:50] + [{"loai": "man", "ten": "Màn %d" % i, "duong": "/m%d" % i, "mo_ta": "y" * A.DAI_TU_KHOA, "chi_tiet": ""} for i in range(5)]
	chu, _b = A.muc_luc(it)
	dung("dưới trần giữ từ khoá cả mục sổ tay lẫn màn", "xxxx" in chu and "M5 | Màn 4 | /m4 | yyyy" in chu)


@ca("v951 trợ lý: mục lục sổ tay thật nằm dưới trần, còn đủ từ khoá")
def _muc_luc_that():
	gia_lap()
	from vagabond import tro_ly_so_tay as T

	goc = os.path.join(os.path.dirname(T.__file__), "so_tay")
	muc = []
	for f in sorted(os.listdir(goc)):
		if not f.endswith(".md") or f.startswith("_"):
			continue
		with open(os.path.join(goc, f), encoding="utf-8") as fh:
			for m in T.chuong_cho_man(fh.read(), f[:-3])["muc"]:
				muc.append({"loai": "so_tay", "ten": m["ten"], "mo_ta": "Từ khoá: " + "x" * A.DAI_TU_KHOA, "chi_tiet": ""})
	dung("đọc được sổ tay", len(muc) > 400)
	chu, _b = A.muc_luc(muc)
	dung("không bị cắt từ khoá", "xxxx" in chu)


@ca("v951 trợ lý: đọc lựa chọn của mô hình, bỏ mã bịa, JSON hỏng thì None")
def _doc_chon():
	_chu, bang = A.muc_luc(ST)
	r = A.doc_chon('Đây: {"muc": ["s1", "S99", "M1", "S1"], "man": ["M2", "S1"], "trong_app": true, "linh_vuc": "tien"}', bang)
	la("chỉ mã có thật, đúng loại, không trùng", (r["muc"], r["man"], r["linh_vuc"]), ([ST[0]], [SAO_KE], "tien"))
	r = A.doc_chon('{"muc": [], "man": [], "trong_app": false, "linh_vuc": "la"}', bang)
	la("ngoài phạm vi, lĩnh vực lạ bỏ", (r["muc"], r["trong_app"], r["linh_vuc"]), ([], False, ""))
	la("hỏng", [A.doc_chon(x, bang) for x in ("", "không biết", "{hỏng}", "[]", '{"muc": "S1"}')], [None] * 5)


@ca("v951 trợ lý: nhận việc tiền, kho, phân quyền, chính sách theo chữ có dấu, câu thường thì không")
def _linh_vuc():
	co = [("làm sao hoàn tiền cho khách", "tien"), ("ghi sổ công nợ ở đâu", "tien"), ("tồn âm thì sửa sao", "kho"),
		("Quên mật khẩu thì sao", "quyen"), ("em có được phép về sớm không", "chinh_sach")]
	la("nhận đúng", [(c, A.linh_vuc_theo_chu(c)) for c, _ in co], co)
	khong = ["em muốn đổi ca với bạn khác", "bình thường in tem ở đâu", "không thấy bánh trên màn", "đặt bàn cho khách"]
	la("câu thường", [A.linh_vuc_theo_chu(c) for c in khong], [""] * 4)


@ca("v951 trợ lý: máy chủ chốt nhãn, chặn nút và màn bịa, chặn gợi ý ở việc nhạy cảm")
def _chot():
	nut = A.nut_theo_man(ST, [LICH])
	la("nút lấy từ sổ tay của đúng màn", nut, {"/lich-lam-viec": ["Gửi yêu cầu", "Đổi ca"]})
	gy = "NGUON: GOI_Y\nMở Lịch làm việc (/lich-lam-viec), bấm [[Đổi ca]]."
	la("sổ tay", A.chot_tra_loi("NGUON: SO_TAY\nBấm [[Đổi ca]].", True, "", [LICH], nut), (A.SO_TAY, "Bấm [[Đổi ca]]."))
	la("gợi ý sạch", A.chot_tra_loi(gy, True, "", [LICH], nut), (A.GOI_Y, "Nên mở thử:\n- Lịch làm việc (/lich-lam-viec): Xem ca của tôi. Nút liên quan: [[Đổi ca]]."))
	la("khai sổ tay mà không có mục thì thành gợi ý", A.chot_tra_loi("NGUON: SO_TAY\n(/lich-lam-viec)", False, "", [LICH], nut)[0], A.GOI_Y)
	la("quên khai nguồn thì thành gợi ý", A.chot_tra_loi("(/lich-lam-viec)", True, "", [LICH], nut)[0], A.GOI_Y)
	la("nút bịa", A.chot_tra_loi(gy + " Rồi [[Nút Bịa]].", True, "", [LICH], nut)[0], A.THIEU)
	la("màn bịa", A.chot_tra_loi(gy + " Hoặc (/man-bia).", True, "", [LICH], nut)[0], A.THIEU)
	nut2 = A.nut_theo_man(ST, [LICH, SAO_KE])
	la("nút chỉ gán theo dòng ghi đúng một màn (Codex #936)", nut2, {"/lich-lam-viec": ["Gửi yêu cầu", "Đổi ca"], "/sao-ke": ["Duyệt"]})

	def xet(than):
		return A.chot_tra_loi("NGUON: GOI_Y\n" + than, True, "", [LICH, SAO_KE], nut2)[0]

	la("nút đúng màn, hai màn trong một câu", xet("Mở Lịch làm việc (/lich-lam-viec), bấm [[Đổi ca]]. Hoặc Sao kê (/sao-ke), bấm nút [[Duyệt]]."), A.GOI_Y)
	la("nút của màn khác", xet("Mở Sao kê (/sao-ke), bấm [[Đổi ca]]."), A.THIEU)
	la("nút đứng trước địa chỉ vẫn phải đúng màn", xet("Bấm [[Duyệt]] ở Lịch làm việc (/lich-lam-viec)."), A.THIEU)
	for x in ("bấm Đổi ca", "chọn Xoá toàn bộ lịch", "ấn Xoá", "vào mục Xoá lịch"):
		la("lời văn của mô hình không ra màn: " + x, A.chot_tra_loi("NGUON: GOI_Y\nMở Lịch làm việc (/lich-lam-viec), %s." % x, True, "", [LICH], nut2),
			(A.GOI_Y, "Nên mở thử:\n- Lịch làm việc (/lich-lam-viec): Xem ca của tôi."))
	la("không nêu màn nào", xet("Mở màn Lịch, bấm [[Đổi ca]]."), A.THIEU)
	for x in ("(/app/doi-ca)", "/app/doi-ca", "https://vi-du.invalid/x", "vi-du.invalid/lich-lam-viec", "(/Lich-La)", "/lich-lam-viec/an", "/lich_la"):
		la("địa chỉ ngoài danh sách: " + x, xet("Mở Lịch làm việc (/lich-lam-viec) rồi " + x + "."), A.THIEU)
	la("dấu gạch chéo thường không phải địa chỉ", xet("Xem ca sáng/chiều 22/12 ở Lịch làm việc (/lich-lam-viec)."), A.GOI_Y)
	loai, chu = A.chot_tra_loi(gy, True, "tien", [LICH], nut)
	la("việc tiền không gợi ý, chỉ hỏi Kế toán", (loai, "Kế toán" in chu, "[[Đổi ca]]" in chu), (A.THIEU, True, False))
	la("mô hình nói không đủ căn cứ", A.chot_tra_loi("NGUON: KHONG", True, "", [LICH], nut), (A.THIEU, A.cau_thieu("", [LICH])))
	dung("câu thiếu chỉ màn liên quan", "- Lịch làm việc (/lich-lam-viec)" in A.cau_thieu("", [LICH]))


def _d(name, cau, luc, **k):
	return dict({"name": name, "cau_hoi": cau, "creation": luc, "tra_loi": "x", "loai_tra_loi": "Sổ tay thiếu", "bao_loi": 0, "da_bo_sung": 0}, **k)


@ca("v951 trợ lý: gom câu còn thiếu, gộp câu giống nhau, hỏi lại sau khi đánh dấu thì quay về cần bổ sung")
def _gom():
	gia_lap()
	r = A.gom_cau([
		_d("1", "Gộp bàn thế nào?", "2026-12-20 08:00:00", da_bo_sung=1),
		_d("2", "gop ban the nao", "2026-12-21 09:30:00"),
		_d("3", "In tem ở đâu", "2026-12-22 10:00:00", loai_tra_loi="Theo sổ tay"),
		_d("4", "Đổi mực in", "2026-12-19 10:00:00", loai_tra_loi="Theo sổ tay", bao_loi=1),
		_d("5", "Xem lịch", "2026-12-18 10:00:00", loai_tra_loi="AI gợi ý", da_bo_sung=1),
		_d("6", "Câu cũ", "2026-12-17 10:00:00", loai_tra_loi="", tra_loi="Hệ thống chưa có tài liệu cho câu hỏi này."),
		_d("7", "Câu cũ có trả lời", "2026-12-17 10:00:00", loai_tra_loi=""),
		_d("8", "Thời tiết", "2026-12-17 11:00:00", loai_tra_loi="Ngoài phạm vi"),
	])
	la("đủ câu, mới nhất trước", [(x["cau"], x["loai"], x["lan"], x["da"], x["ten"]) for x in r], [
		("gop ban the nao", "Sổ tay thiếu", 2, 0, ["2", "1"]), ("Đổi mực in", "Bị báo sai", 1, 0, ["4"]),
		("Xem lịch", "AI gợi ý", 1, 1, ["5"]), ("Câu cũ", "Sổ tay thiếu", 1, 0, ["6"])])


class _Kq:
	def __init__(self, chu, ma=200):
		self.status_code, self.text, self.chu = ma, chu, chu

	def json(self):
		return {"content": [{"type": "text", "text": self.chu}], "usage": {}}


def _hoi(cau, chon, tra="", ma_chon=200, lau=0, rieng=0):
	"""Gọi thật hoi() với mô hình giả. Trả (kết quả hoặc câu lỗi, các mô hình đã gọi, dòng nhật ký)."""
	goi, nk, gio = [], [], [100.0]

	def post(url, headers=None, data=None, timeout=None, **k):
		than = json.loads(data)
		goi.append((than["model"], timeout, str(than)))
		if "haiku" in than["model"]:
			gio[0] += lau
			if chon == "het_gio":
				raise _HetGio("qua gio")
			return _Kq(chon, ma_chon)
		return _Kq(tra)

	m, _fr = _nap(post)
	m.time = types.SimpleNamespace(monotonic=lambda: gio[0])
	m._quyen = m._soat_han_muc = lambda *a: None
	m.cfg = lambda: {"tro_ly_bat": 1}
	cu = m.tro_ly_so_tay.so_tay
	m.tro_ly_so_tay.so_tay = lambda: ST
	m._ghi_nhat_ky = lambda *a: nk.append(a) or "NK-1"
	try:
		r = m.tra_cuu(cau, "Trang chủ", kenh="Zalo", rieng=1) if rieng else m.hoi(cau, "Trang chủ")
	except Exception as e:
		r = str(e)
	finally:
		m.tro_ly_so_tay.so_tay = cu
	return r, goi, nk


@ca("v951 trợ lý: hoi() gọi mô hình rẻ chọn mục rồi mô hình chính trả lời theo đúng mục, nhật ký ghi loại và nguồn")
def _hoi_so_tay():
	r, goi, nk = _hoi("em muốn đổi ca", '{"muc":["S1"],"man":["M1"],"trong_app":true,"linh_vuc":""}', "NGUON: SO_TAY\nBấm [[Đổi ca]].")
	la("kết quả", r, {"tra_loi": "Bấm [[Đổi ca]].", "nhat_ky": "NK-1", "nguon": ["Đổi ca"], "loai": "so_tay"})
	la("hai lượt gọi, mô hình rẻ trước", ["haiku" in g[0] for g in goi], [True, False])
	dung("lượt hai chờ ít nhất 30 giây khi lượt một nhanh", goi[1][1] >= 30)
	dung("mô hình chính nhận thân mục và màn có thật", "Gửi yêu cầu" in goi[1][2] and "MÀN CÓ THẬT" in goi[1][2])
	la("nhật ký", (nk[0][3], nk[0][5]), (["Đổi ca"], "so_tay"))


@ca("v1222 Codex #1243: câu từ Zalo riêng vẫn tính lượt nhưng nhật ký dùng chung không có câu hỏi, câu trả lời, tên mục; không thành thẻ câu thiếu")
def _hoi_rieng():
	for chon, tra, loai in (('{"muc":["S1"],"man":[],"trong_app":true}', "NGUON: SO_TAY\nBấm [[Đổi ca]].", "so_tay"), ('{"muc":[],"man":[],"trong_app":true}', "", "thieu"), ('{"muc":[],"man":[],"trong_app":false}', "", "ngoai")):
		r, _goi, nk = _hoi("câu riêng muốn đổi ca", chon, tra, rieng=1)
		la("vẫn trả lời " + loai, (r["loai"], bool(r["tra_loi"])), (loai, True))
		la("một dòng, không nội dung", [(d[0], d[1], d[2], list(d[3]), d[5], d[6]) for d in nk], [("", "", "", [], loai, "Zalo")])
	la("danh sách câu thiếu bỏ qua", A.gom_cau([{"name": "a", "creation": "2026-12-30", "cau_hoi": "", "loai_tra_loi": A.TEN_LOAI[A.THIEU]}]), [])


@ca("v951 trợ lý: hai lượt gọi cộng lại xong trước lúc app tự huỷ, kể cả lượt một chờ hết hạn (Codex #936)")
def _han_gio():
	import re

	with open(os.path.join(os.path.dirname(A.__file__), "public", "js", "bep", "00-nen.js"), encoding="utf-8") as f:
		han = int(re.search(r"var API_HAN_GIO = (\d+);", f.read()).group(1)) / 1000.0
	for lau in (0, 12, 15):
		_r, goi, _nk = _hoi("đổi ca", '{"muc":["S1"],"man":[]}', "NGUON: SO_TAY\nx", lau=lau)
		dung("lượt một mất %d giây: tổng %.1f dưới %d, lượt hai còn %.1f" % (lau, lau + goi[1][1], han, goi[1][1]),
			goi[0][1] <= 15 and lau + goi[1][1] <= han - 5 and goi[1][1] >= 30)


@ca("v951 trợ lý: mô hình bị ngừng phải đổi giữa chừng, hay hết sạch giờ, thì báo quá lâu, không đưa timeout âm (Codex #952)")
def _het_gio():
	r, goi, nk = _hoi("đổi ca", '{"muc":["S1"],"man":[]}', "NGUON: SO_TAY\nx", lau=55)
	la("bước chọn mất 55 giây: không gọi lượt hai, báo quá lâu, không ghi nhật ký", ("quá lâu" in str(r), len(goi), nk), (True, 1, []))
	r, goi, nk = _hoi("zzz qqq", "het_gio", lau=55)
	la("hết giờ mà không chọn được mục: báo đang bận", ("đang bận" in str(r), nk), (True, []))

	from vagabond import mo_hinh_ai as M

	gio, goi = [0.0], []

	class Loi404:
		status_code, text = 404, ""

		def json(self):
			return {"type": "error", "error": {"type": "not_found_error", "message": "model: ten-cu"}}

	class DanhSach:
		status_code, text = 200, ""

		def json(self):
			return {"data": [], "has_more": False}

	def mang(ma, lau):
		def f(*a, **k):
			goi.append((ma, k["timeout"]))
			gio[0] += lau
			return Loi404() if ma == "post" else DanhSach()
		return f

	def thu(lau_ds):
		gio[0] = 0.0
		del goi[:]
		rq = M.CoHan(types.SimpleNamespace(post=mang("post", 4), get=mang("get", lau_ds), Timeout=_HetGio), 15, lambda: gio[0])
		try:
			M._goi_that(rq, "khoa-gia", "claude-haiku-5-5", lambda m: {"model": m}, 15, "api")
			return "xong"
		except _HetGio:
			return "het_gio"

	la("còn giờ: mỗi lời gọi chỉ chờ phần còn lại", (thu(5), goi), ("xong", [("post", 15), ("get", 11.0), ("post", 6.0)]))
	la("đọc danh sách hết giờ: không gọi lại", (thu(11), goi), ("het_gio", [("post", 15), ("get", 11.0)]))


@ca("v951 trợ lý: phản hồi về nhỏ giọt vẫn dừng đúng hạn tổng, lỗi mạng và kết quả đi qua nguyên vẹn (Codex #950)")
def _nho_giot():
	import time

	from vagabond import mo_hinh_ai as M

	def cham(*a, **k):
		# requests thật: từng quãng chờ đều ngắn hơn timeout nên không bao giờ tự dừng.
		for _i in range(25):
			time.sleep(0.1)
		return "ve muon"

	def dut(*a, **k):
		raise _MatMang("dut")

	def co_han(post):
		return M.CoHan(types.SimpleNamespace(post=post, get=post, Timeout=_HetGio), time.monotonic() + 1.2, time.monotonic)

	dau = time.monotonic()
	try:
		r = co_han(cham).post("api", timeout=15)
	except _HetGio:
		r = "het_gio"
	lau = time.monotonic() - dau
	dung("dừng ở hạn 1,2 giây, được %s sau %.2f giây" % (r, lau), r == "het_gio" and lau < 1.8)
	la("kết quả đi qua", co_han(lambda *a, **k: (a, k["timeout"] <= 1.2)).get("x", timeout=15), (("x",), True))
	try:
		r = co_han(dut).post("api")
	except _MatMang as e:
		r = str(e)
	la("lỗi mạng giữ nguyên loại", r, "dut")


@ca("v951 trợ lý: sổ tay thiếu thì gợi ý theo màn có thật; việc tiền và câu ngoài lề không gọi mô hình trả lời")
def _hoi_thieu():
	r, goi, _nk = _hoi("xem ca tuần sau", '{"muc":[],"man":["M1"],"trong_app":true,"linh_vuc":""}', "NGUON: GOI_Y\nMở Lịch làm việc (/lich-lam-viec).")
	la("gợi ý", (r["loai"], r["nguon"], len(goi)), ("goi_y", [], 2))
	r, goi, _nk = _hoi("hoàn tiền sao", '{"muc":[],"man":["M2"],"trong_app":true,"linh_vuc":""}')
	la("việc tiền: chữ trong câu vẫn chặn dù mô hình quên báo", (r["loai"], len(goi), "Kế toán" in r["tra_loi"]), ("thieu", 1, True))
	r, goi, _nk = _hoi("hôm nay mưa không", '{"muc":[],"man":[],"trong_app":false,"linh_vuc":""}')
	la("ngoài lề", (r["loai"], len(goi)), ("ngoai", 1))


@ca("v951 trợ lý: bước chọn mục hỏng thì dùng phép chọn theo chữ, chỉ nhận câu theo sổ tay, không ghi oan là sổ tay thiếu")
def _du_phong():
	for chon, ma in (("het_gio", 200), ("lỗi", 500), ("không phải JSON", 200)):
		r, goi, nk = _hoi("đổi ca", chon, "NGUON: SO_TAY\nBấm [[Đổi ca]].", ma)
		la("vẫn trả lời: %s" % chon, (r["loai"] if isinstance(r, dict) else r, len(nk)), ("so_tay", 1))
	r, _goi, nk = _hoi("đổi ca", "het_gio", "NGUON: KHONG")
	la("không đủ căn cứ thì báo bận, không ghi nhật ký", ("đang bận" in str(r), nk), (True, []))
	r, _goi, nk = _hoi("zzz qqq", "het_gio")
	la("không chọn được mục nào", ("đang bận" in str(r), nk), (True, []))


JS = os.path.join(os.path.dirname(__file__), "hanh_vi", "tro_ly_951.js")


@ca("v951 màn: nhãn AI gợi ý trong khung trợ lý; màn Câu sổ tay còn thiếu lọc, tìm, đánh dấu, rỗng, lỗi, trả lời muộn")
def _man():
	r = subprocess.run(["node", JS], capture_output=True, text=True, timeout=120)
	kq = json.loads((r.stdout.strip().splitlines() or ["{}"])[-1])
	la("node chạy hết", (r.returncode, kq.get("loi"), kq.get("no_nen")), (0, None, []))
	la("câu gợi ý có nhãn, câu sổ tay không", kq["nhan"], [True, False])
	la("mở đầu: chỉ Cần viết", kq["dau"], {"chip": ["Cần viết 2*", "Đã viết 1", "Tất cả 3"], "cau": ["Gộp bàn thế nào", "Đổi mực in"]})
	la("lọc loại, số đếm đổi theo", kq["loai"], {"chip": ["Cần viết 1*", "Đã viết 0", "Tất cả 1"], "cau": ["Đổi mực in"]})
	la("tìm không dấu", kq["tim"], ["Gộp bàn thế nào"])
	la("lọc không ra", kq["loc_rong"], True)
	la("đánh dấu gửi đủ mã của câu gộp, câu rời nhóm", kq["danh_dau"], {"goi": ["[\"N1\",\"N2\"]", 1], "cau": ["Đổi mực in"]})
	la("đổi khoảng ngày thì hỏi lại máy chủ", kq["ngay"], [30, 7])
	la("rỗng, lỗi", (kq["rong"], kq["loi_tai"]), (True, True))
	la("trả lời muộn không đè màn khác", kq["muon"], True)
