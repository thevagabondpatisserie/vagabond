# -*- coding: utf-8 -*-
"""v1255: hệ thống soát giá vốn rồi đề xuất cho giá hợp đồng sỉ chờ duyệt.

Chốt: giá xin đã gồm VAT nên phải bỏ thuế trước khi so; công thức thiếu giá thì
KHÔNG ra số non; chưa đặt mức thì không bao giờ nói Nên duyệt; câu gửi Sales và
tin nhóm không lộ giá vốn; Sales không gọi được; tin vẫn đi khi soát hỏng.
Số trong ca là số giả.
"""

import sys
from contextlib import nullcontext
from datetime import date
from unittest import mock

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

from vagabond.khung.kiem_thu import thu_gia_si_890  # noqa: E402,F401  (dựng frappe giả cho gia_si)
from vagabond import gia_si as gs  # noqa: E402
from vagabond import gia_von_tam as gv  # noqa: E402

_fr = sys.modules["frappe"]


@ca("v1255 đề xuất giá sỉ: bỏ thuế trước khi so giá vốn; đúng bằng mức là đạt, hơn một chút là Cần xem kèm giá từ đâu thì đạt")
def _bo_thue():
	d = gs.danh_gia(33000, 10, 10500, "", 35)
	la("trước thuế, tỉ lệ, còn lại", (d["gia_net"], d["ty_le"], d["lai"]), (30000, 35.0, 19500))
	la("đúng mức là Nên duyệt", (d["muc"], d["chu"]), (gs.DX_DUYET, "Nên duyệt"))
	d = gs.danh_gia(33000, 10, 10600, "", 35)
	la("quên bỏ thuế thì ca này ra Nên duyệt", d["muc"], gs.DX_XEM)
	la("giá để đạt, làm tròn lên 500", d["gia_dat"], 33500)
	la("giá đó đạt thật", gs.danh_gia(d["gia_dat"], 10, 10600, "", 35)["muc"], gs.DX_DUYET)


@ca("v1255 đề xuất giá sỉ: không đủ bù nguyên liệu thì Nên trả lại dù chưa đặt mức; giá vốn thấp khác thường không được khen")
def _cac_muc():
	la("lỗ, chưa đặt mức", gs.danh_gia(11000, 10, 10000, "", None)["muc"], gs.DX_TRA)
	la("lỗ, có mức", gs.danh_gia(11000, 10, 12000, "", 35)["muc"], gs.DX_TRA)
	for n in (None, 0):
		d = gs.danh_gia(110000, 10, 20000, "", n)
		la("chưa đặt mức thì chỉ nêu số", (d["muc"], d["ty_le"], d["gia_dat"]), (gs.DX_XEM, 20.0, None))
	d = gs.danh_gia(110000, 10, 5000, "", 35)
	la("5 phần trăm", d["muc"], gs.DX_XEM)
	dung("nói xem lại công thức", "công thức" in d["ly_do"])
	d = gs.danh_gia(110000, 10, 20000, "", 35, gia_le=90000)
	la("sỉ cao hơn lẻ thì không Nên duyệt", d["muc"], gs.DX_XEM)


@ca("v1255 đề xuất giá sỉ: công thức thiếu giá hay không có công thức thì Chưa đủ số, không ra giá vốn, tỉ lệ")
def _thieu():
	for von, thieu in ((9000, "Công thức thiếu giá: Bơ"), (None, "Món chưa có công thức"), (0, ""), (None, "")):
		d = gs.danh_gia(33000, 10, von, thieu, 35, gia_le=60000, quan_khac=[34000, 0, 31000])
		la("mức", d["muc"], gs.DX_THIEU)
		la("không có số non", (d["gia_von"], d["ty_le"], d["lai"], d["gia_dat"]), (None, None, None, None))
		la("vẫn có giá lẻ, quán khác", (d["gia_le"], d["giam_le"], d["quan_khac"], d["so_quan"]), (60000, 45.0, [31000, 34000], 2))


@ca("v1255 giá vốn từng mã: thiếu giá, vòng, ra lỗi, nhiều công thức đều nêu lý do; nước máy được bỏ qua")
def _von_tung_ma():
	ket = {"B1": {"gia": 9000.0, "thieu": {"NUOC"}}, "B2": {"gia": 5000.0, "thieu": {"BO", "NUOC"}}, "B3": {"gia": 1.0, "vong": 1},
		"B4": {"gia": 1.0, "so_ra_loi": 1}, "B5": {"gia": 0}}
	r = gv.von_tung_ma(["M1", "M2", "M3", "M4", "M5", "M6", "M7"], {"M%d" % i: "B%d" % i for i in range(1, 6)}, ket, {"BO": "Bơ lạt"}, {"M6": ["x", "y"]}, ("NUOC",))
	la("đủ giá", r["M1"], {"gia_von": 9000.0, "thieu": ""})
	la("thiếu giá bơ", r["M2"], {"gia_von": None, "thieu": "Công thức thiếu giá: Bơ lạt"})
	dung("các mã còn lại đều không có số và có lý do", all(r[m]["gia_von"] is None and r[m]["thieu"] for m in ("M3", "M4", "M5", "M6", "M7")))
	dung("nhiều công thức khác chưa có", r["M6"]["thieu"] != r["M7"]["thieu"])


@ca("v1255 câu trả lại soạn sẵn: có giá nên thương lượng, không nêu giá vốn; Nên duyệt, Chưa đủ số thì để trống")
def _ly_do_tra():
	d = dict(gs.danh_gia(33000, 10, 15000, "", 35), gia=33000)
	cau = gs.ly_do_tra(d)
	dung("có giá đề nghị", gs.vnd(d["gia_dat"]) in cau)
	dung("không lộ giá vốn", "vốn" not in cau and gs.vnd(15000) not in cau and "%" not in cau)
	for d in (gs.danh_gia(33000, 10, 9000, "", 35), gs.danh_gia(33000, 10, 0, "", 35), gs.danh_gia(33000, 10, 15000, "", None), None):
		la("để trống", gs.ly_do_tra(d and dict(d, gia=33000)), "")


@ca("v1255 tin nhóm Kế toán: thêm một dòng đề xuất, không có giá vốn, tỉ lệ; không có đề xuất thì tin như cũ")
def _tin():
	d = gs.danh_gia(33000, 10, 15000, "", 35)
	t = gs.tin_hd_cho("Quán Mẫu", "Bánh Mẫu", 33000, None, "", "Sales Mẫu", d)
	dung("có đề xuất", "Hệ thống đề xuất: Cần xem" in t)
	dung("không lộ", gs.vnd(15000) not in t and "%" not in t)
	dung("không dg", "đề xuất" not in gs.tin_hd_cho("Quán Mẫu", "Bánh Mẫu", 33000, None, "", "Sales Mẫu"))


def _phieu(**kw):
	return Doi(dict({"name": "GHD-T1", "khach": "K1", "mon": "M1", "gia": 33000, "gia_san": 0, "so_hd": "", "tu_ngay": "2026-12-20",
		"den_ngay": None, "trang_thai": gs.TT_CHO, "nguoi_gui": "a@b.c"}, **kw))


@ca("v1255 thuế khi soát: hợp đồng áp từ cuối tháng 12 xét theo thuế 10% của năm sau; hợp đồng hết hạn trong tháng 12 xét 8%")
def _thue():
	with mock.patch.object(gs, "_hom_nay", lambda: date(2026, 12, 20)), mock.patch.object(gs, "_gia_quan_khac", lambda m, h: {"M1": {"K1": 1000, "K2": 30000}}), \
			mock.patch.object(gs, "_nguong_von", lambda: 35.0), \
			mock.patch.object(gv, "von_va_gia_le", lambda ds: {"M1": {"gia_von": 10000.0, "thieu": "", "gia_le": 60000}}):
		r = gs._danh_gia_phieu([_phieu(), _phieu(name="GHD-T2", den_ngay="2026-12-31"), _phieu(name="GHD-T3", den_ngay="2027-06-30")])
	la("thuế", [r[k]["thue"] for k in ("GHD-T1", "GHD-T2", "GHD-T3")], [10, 8, 10])
	la("không tính giá của chính quán đang xin", (r["GHD-T1"]["quan_khac"], r["GHD-T1"]["so_quan"]), ([30000, 30000], 1))


@ca("v1255 quyền: Sales không gọi được đề xuất kể cả khi màn mở theo bộ phận; Kế toán, giám đốc gọi được")
def _quyen():
	from vagabond import quyen_vao
	goi = []
	class Cam(Exception):
		pass

	with (nullcontext() if isinstance(getattr(_fr, "PermissionError", None), type) else mock.patch.object(_fr, "PermissionError", Cam, create=True)), \
			mock.patch.object(quyen_vao, "kiem_doc_o", lambda *a, **k: None), mock.patch.object(_fr, "get_all", lambda *a, **k: goi.append(1) or []), \
			mock.patch.object(gs, "_nguong_von", lambda: None):
		with mock.patch.object(gs, "_vai", lambda: {"Sales User", "Sales Manager"}):
			nem("Sales", gs.danh_gia_cho)
		la("chưa đọc phiếu nào", goi, [])
		for v in ("Accounts User", "Giám đốc"):
			with mock.patch.object(gs, "_vai", lambda: {v}):
				la(v, gs.danh_gia_cho(), {"dong": {}, "nguong": None})


@ca("v1255 việc nền báo Kế toán: soát giá vốn hỏng thì tin vẫn đi, thiếu dòng đề xuất; phiếu đã xử thì không gửi")
def _nen():
	bao, r = [], [_phieu()]

	def hong(rows):
		raise ValueError("hỏng")
	with mock.patch.object(_fr.db, "get_value", lambda dt, *a, **k: r[0] if dt == gs.DT_HD else "Tên Mẫu"), \
			mock.patch.object(gs, "_bao_hd_cho", lambda nd, n: bao.append((n, nd))), mock.patch.object(gs, "_ten", lambda u: "Sales Mẫu"), \
			mock.patch.object(_fr, "log_error", lambda *a, **k: None), mock.patch.object(_fr, "get_traceback", lambda *a, **k: "", create=True):
		with mock.patch.object(gs, "_danh_gia_phieu", hong):
			gs.bao_hd_cho_nen("GHD-T1")
		la("một tin", [n for n, _ in bao], ["GHD-T1"])
		dung("không có dòng đề xuất", "đề xuất" not in bao[0][1])
		with mock.patch.object(gs, "_danh_gia_phieu", lambda rows: {"GHD-T1": gs.danh_gia(33000, 10, 9000, "", 35)}):
			gs.bao_hd_cho_nen("GHD-T1")
		dung("có dòng đề xuất", "Nên duyệt" in bao[1][1])
		r[0] = _phieu(trang_thai=gs.TT_DUYET)
		gs.bao_hd_cho_nen("GHD-T1")
		r[0] = None
		gs.bao_hd_cho_nen("GHD-T1")
	la("không gửi thêm", len(bao), 2)
