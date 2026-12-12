# -*- coding: utf-8 -*-
"""v795 (chị Dung báo, anh Việt chuyển 12/12/2026): Đối soát nhà cung cấp.

1. Bốn đối tác tháng (Thẻ tín dụng Shinhan, Grab for Business, Xanh SM doanh
   nghiệp, Be for Business) chưa từng gửi thẳng tới hộp thư đối soát. Kế toán
   tải tay, giám đốc đã duyệt, mà tin Zalo vẫn báo "Còn 4 thư đối soát chưa
   về" mỗi ngày vì doi_soat_thu.thu_thieu chỉ tính thư qua hộp thư. Nay tải tay
   giám đốc đã duyệt tính là đã có; tải tay còn chờ duyệt thì tin nói rõ đang
   chờ Giám đốc, không phải chờ kế toán.
2. Nguồn Chuyến đi tải đầu tháng chưa có hoá đơn mua của kỳ nên kẹt "0/454 dòng
   đã nối" mãi: lượt mỗi giờ chỉ đối chiếu lại Tiền bán. Nay đối chiếu lại cả
   Chuyến đi (60 ngày), và chỉ ghi dòng có đổi.
Dữ liệu trong ca là dữ liệu giả.
"""
from datetime import date

from vagabond import doi_soat_thu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

LICH_THANG = [dict(vendor=v, tan_suat="Hằng tháng", han_ngay=5) for v in
	("Thẻ tín dụng Shinhan", "Grab for Business", "Xanh SM doanh nghiệp", "Be for Business")]
LICH_NGAY = [dict(vendor="GrabFood", tan_suat="Hằng ngày", han_gio=12, ngay_lam_viec=0)]
HOM = date(2026, 12, 11)


def _src(vendor, tu, den, kenh="Tải tay", dv="Chờ duyệt", tk=""):
	return dict(vendor=vendor, tai_khoan=tk, tu_ngay=tu, den_ngay=den, kenh_nhan=kenh, duong_vao=dv)


def _thang():
	# Đúng bốn nguồn như ảnh chị Dung chụp (số liệu giả): ba đã duyệt, Grab chờ duyệt.
	return [_src("Thẻ tín dụng Shinhan", "2026-10-30", "2026-11-30", dv="Đã duyệt"),
		_src("Grab for Business", "2026-11-01", "2026-11-30", dv="Chờ duyệt"),
		_src("Xanh SM doanh nghiệp", "2026-10-26", "2026-11-25", dv="Đã duyệt"),
		_src("Be for Business", "2026-10-26", "2026-11-25", dv="Đã duyệt")]


@ca("v795 thư tháng: tải tay giám đốc đã duyệt tính là đã có; tải tay chờ duyệt còn trong danh sách, ghi chờ duyệt")
def _():
	ra = T.thu_thieu(LICH_THANG, HOM, 9, _thang(), "2026-11-01")
	la("chỉ còn Grab, đánh dấu chờ duyệt", [(x["vendor"], x["ngay"], x["cho_duyet"]) for x in ra],
		[("Grab for Business", "2026-11", 1)])
	ra = T.thu_thieu(LICH_THANG, HOM, 9, [], "2026-11-01")
	la("chưa tải gì: đủ bốn, không chờ duyệt", [(x["vendor"], x["cho_duyet"]) for x in ra],
		[(l["vendor"], 0) for l in LICH_THANG])
	cu = [_src("Be for Business", "2026-10-26", "2026-11-25", dv=None)]
	la("tải tay trước khi có duyệt (đường vào trống) vẫn chưa tính", [x["vendor"] for x in
		T.thu_thieu(LICH_THANG[3:], HOM, 9, cu, "2026-11-01")], ["Be for Business"])
	thu = [_src("Be for Business", "2026-10-26", "2026-11-25", kenh=T.KENH, dv="Từ thư")]
	la("thư qua hộp thư vẫn tính như cũ", T.thu_thieu(LICH_THANG[3:], HOM, 9, thu, "2026-11-01"), [])


@ca("v795 thư ngày: tải tay đã duyệt phủ ngày hôm qua thì không báo; chờ duyệt thì báo kèm chờ duyệt")
def _():
	hn = date(2026, 11, 11)
	la("đã duyệt", T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10", dv="Đã duyệt")],
		"2026-11-01"), [])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10")], "2026-11-01")
	la("chờ duyệt", [(x["ngay"], x["cho_duyet"]) for x in ra], [("2026-11-10", 1)])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-08", "2026-11-09")], "2026-11-01")
	la("chờ duyệt của ngày khác không tính cho hôm qua", [x["cho_duyet"] for x in ra], [0])


@ca("v795 tin Zalo: chỉ còn tệp chờ duyệt thì không báo 'chưa về', nói rõ chờ Giám đốc; lẫn thì đếm đúng số thật thiếu")
def _():
	ra = T.thu_thieu(LICH_THANG, HOM, 9, _thang(), "2026-11-01")
	t, d = T.tin_thieu_thu(ra, 2)
	la("tiêu đề", t, "1 tệp đối soát tải tay chờ Giám đốc duyệt")
	dung("dòng nói rõ chờ duyệt", "Grab for Business, tháng 11/2026: đã tải tay, chờ Giám đốc duyệt" in d)
	dung("không bảo kế toán tải tay lại", not any("hỏi đối tác" in x for x in d))
	ng = _thang()[:2]
	t, d = T.tin_thieu_thu(T.thu_thieu(LICH_THANG, HOM, 9, ng, "2026-11-01"), 2)
	la("hai thiếu thật, một chờ duyệt", t, "Còn 2 thư đối soát chưa về")


class KhoNguon:
	"""Frappe giả cho các đường Hộp thư thật (_thieu_hien, nhac_thieu_thu,
	hop_thu_tom_tat, ds_thu, con_thieu_thu): đọc nguồn qua get_all áp đúng bộ
	lọc mà mã gửi (Codex #745: chạy luồng, không dò chuỗi mã nguồn)."""

	def __init__(self, nguon, gio=18):
		import datetime
		from types import SimpleNamespace as NS
		self.nguon = [dict(n, company=n.get("company", "CT-MAU")) for n in nguon]
		self.tin = []
		bay = datetime.datetime(2026, 12, 11, gio, 30)
		self.fr = NS(
			get_all=self.get_all,
			utils=NS(now_datetime=lambda: bay, nowdate=lambda: "2026-12-11",
				add_days=lambda d, n: str(datetime.date.fromisoformat(str(d)[:10]) + datetime.timedelta(days=n))),
			db=NS(count=self.count),
			log_error=self.loi)

	def loi(self, *a, **k):
		raise AssertionError("đường Hộp thư ghi Error Log: %s" % (k or a,))

	@staticmethod
	def _khop(n, loc):
		for k, v in (loc or {}).items():
			gt = n.get(k)
			if isinstance(v, (list, tuple)):
				op, x = v[0], v[1]
				if op == "!=" and (gt or "") == x:
					return False
				if op == ">=" and str(gt or "") < str(x):
					return False
				if op == "in" and gt not in x:
					return False
			elif gt != v:
				return False
		return True

	def get_all(self, dt, filters=None, fields=None, **k):
		if dt != T.DT_NGUON:
			return []
		return [_Hang({f: n.get(f) for f in fields}) for n in self.nguon if self._khop(n, filters)]

	def count(self, dt, filters=None):
		return len([n for n in self.nguon if self._khop(n, filters)]) if dt == T.DT_NGUON else 0

	def chay(self, ham, *a):
		import sys
		from contextlib import ExitStack
		from types import ModuleType
		from unittest.mock import patch
		import vagabond
		kz = ModuleType("vagabond.kenh_zalo")
		kz.bao_hoac_ghi_loi = lambda *x, **k: self.tin.append((x, k))
		ch = dict(bat=1, dia_chi="doisoat@vi-du.vn", lich=LICH_THANG)
		with ExitStack() as st:
			st.enter_context(patch.object(T, "_frappe", lambda: self.fr))
			st.enter_context(patch.object(T, "cau_hinh", lambda: ch))
			st.enter_context(patch.object(T, "trang_thai", lambda: {"ngay_bat": "2026-11-01", "doc_luc": "2026-12-11 18:15:00"}))
			st.enter_context(patch.object(T, "_vai", lambda: {"Accounts User"}))
			st.enter_context(patch.object(T, "la_giam_doc", lambda: False))
			st.enter_context(patch.dict(sys.modules, {"vagabond.kenh_zalo": kz}))
			st.enter_context(patch.object(vagabond, "kenh_zalo", kz, create=True))
			return getattr(T, ham)(*a)


class _Hang(dict):
	__getattr__ = dict.get


@ca("v795 Codex #745: tin nhắc, khối Hộp thư, thẻ Chưa về và điều kiện gửi tin chạy thật cùng ra một kết quả với tải tay đã duyệt và chờ duyệt")
def _():
	# Thư Grab qua hộp thư mà giám đốc đã từ chối không được tính là đã về.
	k = KhoNguon(_thang() + [_src("Be for Business", "2026-10-26", "2026-11-25", dv="Từ chối"),
		_src("Grab for Business", "2026-11-01", "2026-11-30", kenh=T.KENH, dv="Từ chối")])
	vendor = [(x["vendor"], x["cho_duyet"]) for x in k.chay("_thieu_hien")]
	la("_thieu_hien: chỉ Grab, chờ duyệt", vendor, [("Grab for Business", 1)])
	ds = k.chay("ds_thu", "chua_ve", ["CT-MAU"])["ds"]
	la("thẻ Chưa về cùng danh sách", [(x["vendor"], x["cho_duyet"]) for x in ds], vendor)
	ht = k.chay("hop_thu_tom_tat", ["CT-MAU"])
	la("khối Hộp thư: đếm chưa về, đếm chờ duyệt", (ht["chua_ve"], ht["cho_duyet"]), (1, 1))
	la("thẻ Chờ duyệt có đúng tệp Grab", [x["vendor"] for x in k.chay("ds_thu", "tai_tay", ["CT-MAU"])["ds"]], ["Grab for Business"])
	la("điều kiện gửi tin còn đúng", k.chay("con_thieu_thu"), True)
	k.chay("nhac_thieu_thu")
	la("gửi đúng một tin", len(k.tin), 1)
	a, kw = k.tin[0]
	la("tiêu đề tin thật", a[2], "1 tệp đối soát tải tay chờ Giám đốc duyệt")
	dung("dòng tin thật nói chờ duyệt", "Grab for Business, tháng 11/2026: đã tải tay, chờ Giám đốc duyệt" in a[3])
	k = KhoNguon([dict(n, duong_vao="Đã duyệt") for n in _thang()])
	la("duyệt đủ bốn: không còn thư chưa về", k.chay("_thieu_hien"), [])
	la("điều kiện gửi tin bỏ tin đang giữ", k.chay("con_thieu_thu"), False)
	k.chay("nhac_thieu_thu")
	la("không gửi tin", k.tin, [])
	k = KhoNguon([dict(n, company="CT-KHAC", duong_vao="Đã duyệt") for n in _thang()])
	la("tệp đã duyệt của pháp nhân khác không tính cho pháp nhân đang xem", len(k.chay("ds_thu", "chua_ve", ["CT-MAU"])["ds"]), 4)


@ca("v795 lượt mỗi giờ: Chuyến đi trong 60 ngày được đối chiếu lại; Tiền bán giữ 30 ngày; nhóm khác không")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_onepay_655 import KhoNoiLai, _n
	k = KhoNoiLai([_n("DSN-XANH", "2026-11-25", 454, nhom="Chuyến đi"), _n("DSN-GRAB-CU", "2026-09-10", 3, nhom="Chuyến đi"),
		_n("DSN-BAN-CU", "2026-10-10", 2), _n("DSN-BAN", "2026-11-12", 2), _n("DSN-THE", "2026-11-30", 14, nhom="Thẻ tín dụng")])
	k.chay()
	la("đối chiếu đúng nguồn", sorted(x[1] for x in k.nhat if x[0] == "doi_chieu"), ["DSN-BAN", "DSN-XANH"])
	from vagabond import doi_soat_vendor as V
	la("cửa sổ theo nhóm", [V.con_trong_cua_so(dict(nhom=n, den_ngay=d), "2026-11-13") for n, d in (
		("Chuyến đi", "2026-09-14"), ("Chuyến đi", "2026-09-13"), ("Tiền bán", "2026-10-14"), ("Tiền bán", "2026-10-13"),
		("Thẻ tín dụng", "2026-11-12"), ("Chuyến đi", ""))], [True, False, True, False, False, False])
	la("bản vá một lần dùng một mốc cho mọi nhóm", V.con_trong_cua_so(dict(nhom="Tiền bán", den_ngay="2026-10-01"),
		"2026-11-13", "2026-10-01"), True)


@ca("v795 nối chuyến chạy lại: dòng không đổi thì không ghi; hoá đơn mua kỳ mới có thì dòng thành Đã nối")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_khop_579 import _noi_chuyen_that
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="B1", ma_don="", giao_hang=0, hoa_don_nguon="",
		van_don=None, purchase_invoice=None, trang_thai_khop="Không thấy chứng từ", ghi_chu_khop="thiếu hoá đơn mua cả kỳ.")]
	bat = _noi_chuyen_that(["NCC-XANH"], [], dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("chưa có hoá đơn kỳ, dòng không đổi: không ghi", bat["ghi"], {})
	pi = [dict(name="PI-XANH-11", supplier="NCC-XANH", grand_total=1000)]
	bat = _noi_chuyen_that(["NCC-XANH"], pi, dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("hoá đơn kỳ về sau: ghi Đã nối", bat["ghi"]["R1"]["trang_thai_khop"], "Đã nối")
