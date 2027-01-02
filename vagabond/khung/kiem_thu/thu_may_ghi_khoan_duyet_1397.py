# -*- coding: utf-8 -*-
"""v1398 (anh Việt chọn 02/01/2027 "Chỉ khoản anh đã duyệt chi"): lượt 07:50 tự ghi sổ hồ sơ, lô chi giám đốc đã
duyệt khi sao kê về. Ca thuần; Nợ/Có trên ERPNext thật ở kiem_that/thu_may_ghi_khoan_duyet_1397. Dữ liệu giả."""

import importlib
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import may_ghi_khoan_duyet as M  # noqa: E402
from vagabond import tu_ghi_nhan_app as tg  # noqa: E402

A, B, C = ("APP-270101-00000%d" % i for i in (1, 2, 3))


@ca("v1398 chỉ hồ sơ có chữ ký giám đốc, chưa từng bị huỷ bút toán; tiền ra từ 01/01/2027")
def _():
	la("lọc", M.duoc_xet([{"name": A, "gd_boi": "gd@example.com"}, {"name": B, "gd_boi": ""}, {"name": "X", "gd_boi": None},
		{"name": C, "gd_boi": "gd@example.com"}], {C}), [A])
	la("mốc", [M.du_moc(x) for x in ("2026-12-31", "2027-01-01", "2027-01-01 23:59:00", None, "", "2027")], [False, True, True, False, False, False])


@ca("v1398 cùng một lý do chỉ lên dòng thời gian một lần, kể cả khi bản lưu bọc thẻ HTML; lý do khác thì ghi")
def _():
	cau = "Chưa tự ghi nhận đã thanh toán ở lượt buổi sáng: Kỳ đã <b>khoá</b> & chờ"
	la("so", [tg.vet_con_moi(cau, x) for x in ([], None, ["<div>Chưa tự ghi nhận đã thanh toán ở lượt buổi sáng: Kỳ đã khoá &amp; chờ</div>"],
		["Chưa tự ghi nhận đã thanh toán khi duyệt: Kỳ đã khoá & chờ"])], [True, True, False, True])


@ca("v1398 lượt chạy: khoản hỏng lùi riêng, khoản sau vẫn ghi; lô chỉ nhận mã đã ký; không có khoản nào thì không đọc lô")
def _():
	nhat, lo = [], []

	def mot(ten, phieu):
		nhat.append((ten, phieu))
		if ten == A:
			raise RuntimeError("khoá chết")
		return 1

	with patch.object(M, "_ho_so", lambda t=None: [A, B]), patch.object(M, "_phieu", lambda t=None: [C]), patch.object(M, "_mot", mot), \
			patch.object(M, "_lo", lambda t=None: ["LO-1", "LO-2"]), patch.object(M, "_mot_lo", lambda ma, d: lo.append((ma, d)) or 2), \
			patch.object(fr.db, "commit", lambda: nhat.append("lưu"), create=True), patch.object(fr.db, "rollback", lambda **k: nhat.append("lùi"), create=True), \
			patch.object(fr, "get_traceback", lambda: "", create=True), patch.object(fr, "log_error", lambda *a, **k: None, create=True):
		la("kết quả", M.chay(), {"rieng": 2, "lo": 4})
		la("thứ tự", nhat, [(A, False), "lùi", (B, False), "lưu", (C, True), "lưu", "lưu", "lưu"])
		la("lô nhận đúng mã", lo, [("LO-1", {A, B, C}), ("LO-2", {A, B, C})])
		with patch.object(M, "_ho_so", lambda t=None: []), patch.object(M, "_phieu", lambda t=None: []), patch.object(M, "_lo", lambda t=None: 1 / 0):
			la("trống", M.chay(), {"rieng": 0, "lo": 0})


@ca("v1398 lịch 07:50 mỗi ngày: sau lượt nối sao kê 07:40, trước tin sáng của Kế toán; không mở cửa cho người gọi từ ngoài")
def _():
	h = importlib.import_module("vagabond.hooks").scheduler_events["cron"]
	dung("có lịch", "vagabond.may_ghi_khoan_duyet.chay" in h.get("50 7 * * *", []))
	dung("nối sao kê chạy trước", "vagabond.duyet_chi.noi_sao_ke_con_thieu" in h.get("40 7 * * *", []))
	dung("không whitelist", not getattr(M.chay, "whitelisted", False) and "whitelist" not in open(M.__file__, encoding="utf-8").read())


@ca("v1398 đầu màn Việc cần làm (node): thẻ Financier Kiểm Kế chỉ hiện với người có việc Kế toán, kể cả khi đang lọc; có hình thật trong kho tệp")
def _():
	import os
	import subprocess

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	ma = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	dau = ma.index("function vclFinancier(")
	than = ma[dau:ma.index("\n}\n", dau) + 3]
	js = "var APPVER='1';" + than + (
		"var co=[[{k:'kt_sao_ke'}],[{k:'nhap_kho'},{k:'kt_hoa_don'}],[{k:'nhap_kho'}],[],null].map(function(c){return vclFinancier({chip_loai:c})});"
		"console.log(JSON.stringify(co.map(function(x){return x?1:0}))+(vclFinancier(null)===''?'ok':'')+co[0])")
	ra = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60).stdout
	dung("hiện đúng người", ra.startswith("[1,1,0,0,0]ok"))
	dung("tên và hình", "Financier Kiểm Kế" in ra and "/assets/vagabond/images/nhan_vien_ao/financier.webp" in ra)
	dung("hình có thật", os.path.getsize(os.path.join(goc, "public/images/nhan_vien_ao/financier.webp")) > 1000)
	dung("màn gọi thẻ", "body += vclFinancier(kq);" in ma)


def _lo_gia(loai=None, ngay_tao=None, da_lam=False, docstatus=0):
	"""Một lượt máy trên lô giả có một dòng khớp dòng gộp BT-1 (sao kê 01/01/2027). Trả (kết quả, ngày vào sổ, vết lô, số lần ghi phiếu)."""
	from types import SimpleNamespace as NS

	from vagabond import lo_chi as lc

	lo = NS(dong=[NS(ho_so=A, so_tien=500000, get=lambda k: loai)], trang_thai=lc.HS_DA_DUYET)
	goi, vet, phieu = [], [], []
	hs = NS(TT_DA_DUYET=lc.HS_DA_DUYET, _so_phai_chuyen=lambda *a: {"con": 500000}, _do_chinh_xac=lambda: 0, _ghi_vet=lambda *a: None, NHAN={},
		_ghi_nhan_da_tra=lambda ten, ngay=None, **k: goi.append(ngay) or ({"da_lam_roi": 1} if da_lam else {"but_toan": "PE-1"}))
	tt = NS(ghi_nhan=lambda *a, **k: phieu.append(1) or "", vet=lambda *a: None)
	db = NS(savepoint=lambda *a: None, rollback=lambda **k: None, commit=lambda: None,
		get_value=lambda dt, ten, cot, **k: "2027-01-01" if dt == "Bank Transaction" else docstatus)
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_tt", lambda: tt), patch.object(lc, "_kq_mb", lambda l: {"ngay_tao": ngay_tao}), \
			patch.object(lc, "_sepay_lo", lambda *a: ({}, {"ho_so": {A: 500000}, "bt_cua": {A: "BT-1"}, "so_dong": 0})), \
			patch.object(lc, "_tt_ho_so", lambda *a: lc.HS_DA_DUYET), patch.object(lc, "_tk_can_doi", lambda *a: None), patch.object(lc, "_co_bo_giu", lambda d: False), \
			patch.object(lc, "_mo", lambda ma: lo), patch.object(lc, "_con_chua_ghi", lambda ds: [A]), patch.object(lc, "_luu", lambda l: None), patch.object(lc, "_vet", lambda l, c: vet.append(c)), \
			patch.object(lc, "_xet_gop", lambda *a: ""), patch.object(tg, "_xet", lambda ten: "nằm trong dòng gộp"), patch.object(fr, "db", db), patch.object(fr, "get_doc", lambda *a, **k: lo, create=True), \
			patch.object(fr, "clear_messages", lambda: None, create=True), patch.object(fr, "get_traceback", lambda: "", create=True), patch.object(fr, "log_error", lambda *a, **k: None, create=True), \
			patch("vagabond.thu_tra_truoc.tu_gui", lambda t: None):
		kq = lc.may_ghi_khop("LO-1", [A], M.dong_duoc)
	if [x for x in kq if not x["ok"]]:
		raise AssertionError(kq)
	return [x["ok"] for x in kq], goi, len(vet), len(phieu)


@ca("v1398 Codex #1493: lệnh MB tạo 31/12/2026 mà sao kê mang 01/01/2027 thì máy không ghi lùi sổ; lệnh tạo năm nay hay chưa có bảng MB thì ghi")
def _():
	la("lệnh năm trước", _lo_gia(ngay_tao="2026-12-31"), ([], [], 0, 0))
	la("lệnh năm nay", _lo_gia(ngay_tao="2027-01-01"), ([1], ["2027-01-01"], 1, 0))
	la("chưa có bảng", _lo_gia(), ([1], [None], 1, 0))


@ca("v1398 Codex #1493: người vừa ghi xong trong lúc máy chờ khoá thì không đếm và không ghi vết là máy ghi, cả hồ sơ lẫn phiếu trả trước")
def _():
	from vagabond import lo_chi as lc

	la("hồ sơ", _lo_gia(da_lam=True), ([], [None], 0, 0))
	la("phiếu đã vào sổ", _lo_gia(loai=lc.DT_PE, docstatus=1), ([], [], 0, 0))
	la("phiếu chưa vào sổ", _lo_gia(loai=lc.DT_PE), ([1], [], 1, 1))


@ca("v1398 Codex #1493: truyền danh sách mã thì chỉ đọc đúng các mã đó ngay từ truy vấn; danh sách trống thì không đọc gì")
def _():
	doc = []
	with patch.object(fr, "get_all", lambda dt, filters=None, **k: doc.append((dt, filters)) or [], create=True):
		la("trống", (M._ho_so([]), M._phieu([]), M._lo([]), doc), ([], [], [], []))
		M._ho_so([A]), M._phieu([B]), M._lo([C])
		la("lọc ở truy vấn", [f.get("name") for _dt, f in doc], [["in", [A]], ["in", [B]], ["in", [C]]])
		del doc[:]
		M._ho_so(), M._phieu(), M._lo()
		la("lượt thật đọc tất cả", ["name" in f for _dt, f in doc], [False, False, False])
