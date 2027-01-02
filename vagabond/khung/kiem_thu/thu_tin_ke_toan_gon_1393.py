# -*- coding: utf-8 -*-
"""v1397 (anh Việt 02/01/2027, ảnh tin 09:00 của Kế toán: "rối như canh hẹ, lùng ca lùng cùng chẳng hiểu gì cả").

Tin buổi sáng: mỗi việc một tin ngắn, không nối nhiều việc một dòng; thứ Bảy, Chủ nhật, lễ không gửi mà dồn
sang ngày làm việc kế; khoản đã nhắc không nhắc y nguyên mỗi ngày. Mọi dữ liệu trong ca là giả."""

import json
from datetime import date, datetime as DT
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_gom_tin_zalo_817 as g817
from vagabond.khung.kiem_thu import thu_kenh_zalo_562 as t562

from vagabond import doi_soat_thu as D
from vagabond import kenh_zalo as kz
from vagabond import nhip_nhac as N
from vagabond import tien_chua_chung_tu as T
from vagabond import tin_gop

LE = {"2027-01-01"}
KY = "\nFinancier Kiểm Kế"


def _nghi(d):
	return D.nghi(d, lambda x: str(x) in LE)


def _tin(ma, tieu, loai="viec", dong=("chi tiết riêng",)):
	return {"ma_tin": ma, "noi_dung": kz.soan_tin(loai, tieu, list(dong), "https://app/%s" % ma), "anh": ""}


@ca("v1397 tin Kế toán: bốn việc thì bốn tin nguyên văn, cảnh báo đi trước, không còn dòng nối bằng dấu chấm phẩy")
def _():
	con = [_tin("kt_tien_chua_gan", "A"), _tin("kt_tien_ra_chua_gan", "B"), _tin("kt_ds_lech_tien", "C"), _tin("hd_dau_vao", "D", "canh_bao")]
	ra = kz.soan_lo_gom(con, "04/01")
	la("thứ tự", [x[1] for x in ra], [[3], [0], [1], [2]])
	la("nguyên văn", [x[0] for x in ra], [con[i]["noi_dung"] + KY for i in (3, 0, 1, 2)])


@ca("v1397 tin Kế toán: nhiều việc thì ba tin riêng và một tin chung chỉ ghi tên việc, không việc nào bị mất; tin ảnh vẫn đi riêng")
def _():
	ma = [m for m, l in tin_gop.LOAI_CUA_MA.items() if l == "v15"]
	con = [_tin(m, "Việc %s" % m) for m in ma]
	ra = kz.soan_lo_gom(con, "04/01")
	la("bốn lần gửi", len(ra), 4)
	la("đủ mọi việc", sorted(i for x in ra for i in x[1]), list(range(len(ma))))
	dung("tin chung có tên việc và đường mở, không kèm chi tiết", "- Việc %s | Mở: https://app/%s" % (ma[-1], ma[-1]) in ra[-1][0] and "chi tiết riêng" not in ra[-1][0])
	dai = [_tin("kt_hd_mua_thay_the", "Hoá đơn mua hết hiệu lực: Nhà cung cấp kiểm thử số %02d" % i) for i in range(60)]
	ra = kz.soan_lo_gom(dai, "04/01")
	la("60 việc: không mất việc nào", sorted(i for x in ra for i in x[1]), list(range(60)))
	dung("không tin nào quá dài", all(len(x[0]) <= kz.TOI_DA_KY_TU for x in ra))
	con = [_tin("kho_ton_am", "Kho A"), _tin("kho_ton_duoi_muc", "Kho B")]
	la("loại khác vẫn gom một tin như cũ", [x[1] for x in kz.soan_lo_gom(con, "04/01")], [[0, 1]])


@ca("v1397 ngày nghỉ: việc kế toán tạo thứ Sáu chiều, thứ Bảy, Chủ nhật, lễ chỉ đi lúc 09:00 ngày làm việc kế; việc kho như cũ")
def _():
	luot = lambda ma, tao, gio: tin_gop.den_luot_gom(ma, tao, gio, _nghi)  # noqa: E731
	ma = "kt_hd_mua_thay_the"
	t7 = DT(2027, 1, 2, 8, 40)
	la("thứ Bảy 09:00, Chủ nhật, thứ Hai 00:05, thứ Hai 09:00", [luot(ma, t7, x) for x in (DT(2027, 1, 2, 9, 0), DT(2027, 1, 3, 9, 0),
		DT(2027, 1, 4, 0, 5), DT(2027, 1, 4, 9, 0))], [False, False, False, True])
	la("chiều 31/12 (trước lễ 01/01, thứ Bảy, Chủ nhật)", [luot(ma, DT(2026, 12, 31, 15), x) for x in (DT(2027, 1, 1, 9), DT(2027, 1, 4, 8, 55), DT(2027, 1, 4, 9))],
		[False, False, True])
	la("lỡ lượt 09:00 ngày 31/12 thì cũng không gửi vào ngày lễ", [luot(ma, DT(2026, 12, 31, 8), x) for x in (DT(2026, 12, 31, 9), DT(2027, 1, 1, 9), DT(2027, 1, 4, 9))], [True, False, True])
	la("ngày thường như cũ", luot(ma, DT(2027, 1, 5, 8, 40), DT(2027, 1, 5, 9)), True)
	la("việc kho thứ Bảy vẫn đi", luot("kho_ton_am", DT(2027, 1, 2, 5, 40), DT(2027, 1, 2, 6)), True)


@ca("v1397 xa_tin_gom chạy thật: thứ Bảy giữ việc kế toán, thứ Hai 09:00 gửi; loại khác thì không đọc lịch lễ")
def _():
	so = t562._SoGia([g817._dong(1, "kt_hd_mua_thay_the", DT(2027, 1, 2, 8, 0)), g817._dong(2, "kho_ton_am", DT(2027, 1, 2, 5, 40))])
	with patch.object(N, "ham_nghi", lambda: _nghi):
		gui = g817._xa_gom(so, DT(2027, 1, 2, 9, 5))
		la("thứ Bảy chỉ gửi việc kho", [("kho_ton_am" in t, "kt_hd" in t) for _c, t in gui], [(True, False)])
		gui = g817._xa_gom(so, DT(2027, 1, 4, 9, 0))
	la("thứ Hai gửi việc kế toán", [t for _c, t in gui], [so.dong[0]["noi_dung"] + KY])
	so = t562._SoGia([g817._dong(2, "kho_ton_am", DT(2027, 1, 2, 5, 40))])
	with patch.object(N, "ham_nghi", lambda: 1 / 0):
		la("không đọc lịch lễ", len(g817._xa_gom(so, DT(2027, 1, 2, 9, 5))), 1)


@ca("v1397 nhịp nhắc: khoản mới thì gửi, khoản cũ chỉ nhắc lại ngày làm việc đầu tuần, kể cả khi thứ Hai là lễ")
def _():
	la("chưa nhắc lần nào", N.can_nhac(["a", "b"], [], False), (True, 2))
	la("y nguyên hôm qua", N.can_nhac(["a", "b"], ["a", "b", "x"], False), (False, 0))
	la("có một khoản mới", N.can_nhac(["a", "b", "c"], ["a", "b"], False), (True, 1))
	la("đầu tuần nhắc lại", N.can_nhac(["a"], ["a"], True), (True, 0))
	la("hết khoản thì không gửi", N.can_nhac([], ["a"], True), (False, 0))
	la("đầu tuần", [N.dau_tuan(date(2027, 1, x), _nghi) for x in (4, 5, 8, 11)], [True, False, False, True])
	LE.add("2027-01-11")
	try:
		la("thứ Hai 11/01 là lễ thì thứ Ba 12/01 là đầu tuần", [N.dau_tuan(date(2027, 1, x), _nghi) for x in (12, 13)], [True, False])
	finally:
		LE.discard("2027-01-11")
	la("ngày làm liền trước thứ Hai 04/01", str(N.ngay_lam_truoc(date(2027, 1, 4), _nghi)), "2026-12-31")
	la("lịch khai nghỉ hết: không chạy mãi", str(N.ngay_lam_truoc(date(2027, 1, 4), lambda d: True)), "2027-01-03")


@ca("v1397 nhịp nhắc chạm hệ: chỉ nhớ khi tin thật sự nằm trong sổ; dấu nhớ hỏng thì coi như chưa nhắc")
def _():
	import sys

	import vagabond
	fr = sys.modules["frappe"]
	nho, so = {}, set()
	gm = NS(ghi=lambda k, v, cha=None: nho.__setitem__(k, v), MAC_DINH="__default")
	db = NS(get_default=lambda k: nho.get(k), exists=lambda dt, loc: loc["dau"] in so)
	with patch.object(fr, "db", db, create=True), patch.object(fr.utils, "getdate", lambda *a: date(2027, 1, 5), create=True), \
			patch.object(N, "ham_nghi", lambda: _nghi), patch.dict(sys.modules, {"vagabond.ghi_moc": gm}), \
			patch.object(vagabond, "ghi_moc", gm, create=True):
		gui, moi, dau = N.xet("vao", ["b", "a"])
		la("lần đầu", (gui, moi), (True, 2))
		N.nho("vao", ["b", "a"], "kt_tien_chua_gan", dau)
		la("ghi tin hỏng: chưa nhớ", nho, {})
		so.add(dau)
		N.nho("vao", ["b", "a"], "kt_tien_chua_gan", dau)
		la("đã nhớ", json.loads(nho[N.KHOA + "vao"]), ["a", "b"])
		la("sáng sau không lặp", N.xet("vao", ["a", "b"])[:2], (False, 0))
		la("tiền ra nhớ riêng", N.xet("ra", ["a"])[:2], (True, 1))
		nho[N.KHOA + "vao"] = "hỏng"
		la("dấu hỏng", N.xet("vao", ["a"])[:2], (True, 1))


@ca("v1397 ngày nghỉ: nhac_sang thứ Bảy im; lịch lễ đọc hỏng thì vẫn biết thứ Bảy, Chủ nhật")
def _():
	import sys

	fr = sys.modules["frappe"]
	goi, loi = [], []
	gia = NS(utils=NS(nowdate=lambda: "2027-01-02"))
	with patch.object(N, "ham_nghi", lambda: _nghi), patch.object(D, "_frappe", lambda: gia), \
			patch.object(D, "_nhac", lambda *a: goi.append(a)), patch.object(D, "bao_bill_lech", lambda *a: goi.append(a)):
		D.nhac_sang()
	la("thứ Bảy không mục nào chạy", goi, [])
	with patch.object(D, "la_le", lambda: 1 / 0), patch.object(fr.utils, "getdate", lambda *a: date(2027, 1, 2), create=True), \
			patch.object(fr, "log_error", lambda *a, **k: loi.append(a), create=True):
		f = N.ham_nghi()
		la("thứ Bảy nghỉ, thứ Hai làm", (f(date(2027, 1, 2)), f("2027-01-04"), N.hom_nay_nghi()), (True, False, True))
	dung("có ghi lại lỗi", len(loi) >= 1)


@ca("v1397 sáng thứ Hai đọc bù: 300 giao dịch chưa có đơn của ba ngày đều được đếm, không cắt ở 200 (Codex #1486)")
def _():
	from datetime import timedelta

	kho = [NS(vendor="Đối tác thử", ngay="2027-01-%02d" % n, gio="10:%02d" % (i % 60), tien_hang=1000) for n in (8, 9, 10) for i in range(100)]
	tin = []

	def get_all(dt, filters=None, limit_page_length=20, **k):
		tu, den = filters["ngay"][1]
		ds = [x for x in kho if str(tu) <= x.ngay <= str(den)]
		return ds[:limit_page_length] if limit_page_length else ds

	gia = NS(get_all=get_all, log_error=lambda *a, **k: tin.append(("lỗi", a, k)), utils=NS(nowdate=lambda: "2027-01-11",
		add_days=lambda d, n: str(date.fromisoformat(str(d)) + timedelta(days=n))))
	with patch.object(N, "ham_nghi", lambda: _nghi), patch.object(D, "_frappe", lambda: gia), patch.object(D, "_nhac", lambda *a: None), \
			patch.object(D, "bao_bill_lech", lambda *a: None), patch.object(D, "_link", lambda *a: ""), \
			patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(a)):
		D.nhac_sang()
	la("một tin, đủ 300", [x[2] for x in tin], ["Đối tác đã thu tiền, app chưa có đơn: 300 giao dịch"])
	la("dòng còn lại đếm đủ", tin[0][3][5], "và 295 giao dịch nữa")


@ca("v1397 chữ tin: báo cáo thiếu gom theo đối tác, nội dung sao kê bỏ mã và số tài khoản")
def _():
	ds = [dict(khoa="thu|2026-12-%02d|Shinhan POS" % i, vendor="Shinhan POS", viec="tiền về ngày %02d/12 mà chưa có báo cáo" % i) for i in range(4, 14)]
	t, d = D.tin_thieu_thu(ds + [dict(khoa="thu|2026-12-30|GrabFood", vendor="GrabFood", viec="chưa có báo cáo ngày 30/12")])
	la("mỗi đối tác một dòng", (t, d[:-1]), ("Còn thiếu 11 báo cáo của đối tác", ["Shinhan POS: 10 báo cáo, từ 04/12 tới 13/12",
		"GrabFood: chưa có báo cáo ngày 30/12"]))
	la("nội dung sao kê", [T.gon_noi_dung(x) for x in ("MBVCB.10000000001.100001.ck.CT tu 0000000001 NGUYEN VAN A toi 00000001",
		"BankAPINotify 0000000001", "S0000001 - Ma giao dich/ Trace 000001", "", "TT HD 9999 CONG TY KIEM THU", None)],
		["NGUYEN VAN A", "ngân hàng không ghi nội dung", "ngân hàng không ghi nội dung", "ngân hàng không ghi nội dung", "TT HD 9999 CONG TY KIEM THU",
		"ngân hàng không ghi nội dung"])
	dung("không lộ số tài khoản", not any("0000000001" in T.gon_noi_dung(x) for x in ("CHUYEN 0000000001 TIEN", "A0000000001B C D")))
