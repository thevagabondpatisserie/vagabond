# -*- coding: utf-8 -*-
"""v797 (chị Dung báo, anh Việt chuyển 12/12/2026): Đối soát nhà cung cấp.

1. Bốn đối tác tháng (Thẻ tín dụng Shinhan, Grab for Business, Xanh SM doanh
   nghiệp, Be for Business) chưa từng gửi thẳng tới hộp thư đối soát. Kế toán
   tải tay, giám đốc đã duyệt, mà tin Zalo vẫn báo "Còn 4 thư đối soát chưa
   về" mỗi ngày vì doi_soat_thu.thu_thieu chỉ tính thư qua hộp thư. Nay tải tay
   giám đốc đã duyệt tính là đã có; tải tay còn chờ duyệt thì tin nói rõ đang
   chờ Giám đốc, không phải chờ kế toán.
2. Nguồn Chuyến đi tải đầu tháng chưa có hoá đơn mua của kỳ nên kẹt "0/454 dòng
   đã nối" mãi: lượt mỗi giờ chỉ đối chiếu lại Tiền bán. Nay đối chiếu lại cả
   Chuyến đi (60 ngày), và chỉ ghi dòng có đổi.
3. Hoá đơn mua tự lên từ hoá đơn đầu vào giữ số ở bill_no: chuyến Grab tìm
   theo ô đó; Be tách hoá đơn cả kỳ thành vài hoá đơn cùng ngày; chuyến giao
   hàng đã có hoá đơn mua thì thiếu vận đơn chỉ ghi chú (anh Việt chọn 12/12).
4. Sao kê thẻ Shinhan nằm trong thân thư HTML: hộp thư đối soát đọc thân thư.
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


@ca("v797 thư tháng: tải tay giám đốc đã duyệt tính là đã có; tải tay chờ duyệt còn trong danh sách, ghi chờ duyệt")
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


@ca("v797 thư ngày: tải tay đã duyệt phủ ngày hôm qua thì không báo; chờ duyệt thì báo kèm chờ duyệt")
def _():
	hn = date(2026, 11, 11)
	la("đã duyệt", T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10", dv="Đã duyệt")],
		"2026-11-01"), [])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10")], "2026-11-01")
	la("chờ duyệt", [(x["ngay"], x["cho_duyet"]) for x in ra], [("2026-11-10", 1)])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-08", "2026-11-09")], "2026-11-01")
	la("chờ duyệt của ngày khác không tính cho hôm qua", [x["cho_duyet"] for x in ra], [0])


@ca("v797 tin Zalo: chỉ còn tệp chờ duyệt thì không báo 'chưa về', nói rõ chờ Giám đốc; lẫn thì đếm đúng số thật thiếu")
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


@ca("v797 Codex #745: tin nhắc, khối Hộp thư, thẻ Chưa về và điều kiện gửi tin chạy thật cùng ra một kết quả với tải tay đã duyệt và chờ duyệt")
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


@ca("v797 lượt mỗi giờ: Chuyến đi trong 60 ngày được đối chiếu lại; Tiền bán giữ 30 ngày; v839 thẻ tín dụng 400 ngày; nhóm khác không")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_onepay_655 import KhoNoiLai, _n
	k = KhoNoiLai([_n("DSN-XANH", "2026-11-25", 454, nhom="Chuyến đi"), _n("DSN-GRAB-CU", "2026-09-10", 3, nhom="Chuyến đi"),
		_n("DSN-BAN-CU", "2026-10-10", 2), _n("DSN-BAN", "2026-11-12", 2), _n("DSN-THE", "2026-11-30", 14, nhom="Thẻ tín dụng")])
	k.chay()
	# v839: sao kê thẻ cũng đối chiếu lại (dòng thẻ nối theo bút toán Chi phí Meta ghi sổ sau kỳ).
	la("đối chiếu đúng nguồn", sorted(x[1] for x in k.nhat if x[0] == "doi_chieu"), ["DSN-BAN", "DSN-THE", "DSN-XANH"])
	from vagabond import doi_soat_vendor as V
	la("cửa sổ theo nhóm", [V.con_trong_cua_so(dict(nhom=n, den_ngay=d), "2026-11-13") for n, d in (
		("Chuyến đi", "2026-09-14"), ("Chuyến đi", "2026-09-13"), ("Tiền bán", "2026-10-14"), ("Tiền bán", "2026-10-13"),
		("Thẻ tín dụng", "2026-11-12"), ("Chuyến đi", ""), ("Thẻ tín dụng", "2025-10-09"), ("Hoá đơn", "2026-11-12"))],
		[True, False, True, False, True, False, True, False])
	la("bản vá một lần dùng một mốc cho mọi nhóm", V.con_trong_cua_so(dict(nhom="Tiền bán", den_ngay="2026-10-01"),
		"2026-11-13", "2026-10-01"), True)


@ca("v797 nối chuyến chạy lại: dòng không đổi thì không ghi; hoá đơn mua kỳ mới có thì dòng thành Đã nối")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_khop_579 import _noi_chuyen_that
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="B1", ma_don="", giao_hang=0, hoa_don_nguon="",
		van_don=None, purchase_invoice=None, trang_thai_khop="Không thấy chứng từ", ghi_chu_khop="thiếu hoá đơn mua cả kỳ.")]
	bat = _noi_chuyen_that(["NCC-XANH"], [], dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("chưa có hoá đơn kỳ, dòng không đổi: không ghi", bat["ghi"], {})
	pi = [dict(name="PI-XANH-11", supplier="NCC-XANH", grand_total=1000)]
	bat = _noi_chuyen_that(["NCC-XANH"], pi, dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("hoá đơn kỳ về sau: ghi Đã nối", bat["ghi"]["R1"]["trang_thai_khop"], "Đã nối")


def _noi_chuyen_bill_no(pi_ds, dong_ds, co_o=(), mau="grab_business", thuc_nhan=0, den_ngay="2026-11-30"):
	"""_noi_chuyen thật với bản giả lọc hoá đơn mua ĐÚNG theo ô số hoá đơn
	(site: Hoá đơn mua không có custom_hddt_so, số nằm ở bill_no)."""
	from types import SimpleNamespace as NS
	from unittest.mock import patch
	from vagabond import doi_soat_vendor as V
	bat = {"pi": [], "ghi": {}, "them": {}}

	class Hang(dict):
		__getattr__ = dict.get

	def get_all(dt, filters=None, **k):
		if dt == "Supplier":
			return ["NCC-1"]
		if dt != "Purchase Invoice":
			return []
		bat["pi"].append(dict(filters))
		ra = []
		for p in pi_ds:
			if p["supplier"] not in filters["supplier"][1]:
				continue
			ok = True
			for o in ("bill_no", "custom_hddt_so"):
				if o in filters and str(p.get(o) or "") not in filters[o][1]:
					ok = False
			ra.append(Hang(p)) if ok else None
		return ra
	with patch.object(V.frappe, "get_all", get_all, create=True), \
			patch.object(V.frappe.db, "table_exists", lambda dt: False, create=True), \
			patch.object(V.frappe, "get_meta", lambda dt: NS(has_field=lambda f: f in co_o), create=True), \
			patch.object(V.frappe.utils, "add_days", lambda d, n: d, create=True), \
			patch.object(V, "_ghi_them", lambda name, **k: bat["them"].update(k)), \
			patch.object(V.frappe.db, "set_value", lambda dt, n, v, **k: bat["ghi"].__setitem__(n, v), create=True):
		V._noi_chuyen(NS(mau=mau, company="CT", den_ngay=den_ngay, thuc_nhan=thuc_nhan, tu_ngay="2026-11-01", name="N1"),
			[Hang(d) for d in dong_ds])
	return bat


@ca("v797 Grab for Business: hoá đơn mua tìm theo Số hoá đơn nhà cung cấp (bill_no) khi site không có custom_hddt_so")
def _():
	from vagabond import doi_soat_khop as K
	la("ô số hoá đơn", (K.o_so_hoa_don_mua(False), K.o_so_hoa_don_mua(True)), ("bill_no", "custom_hddt_so"))
	la("biến thể số", K.so_hoa_don_bien_the("0001234"), ["0001234", "1234", "00001234"])
	la("biến thể số đã đủ 8", K.so_hoa_don_bien_the("12345678"), ["12345678"])
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="G1", ma_don="", giao_hang=0, hoa_don_nguon="1C26TAA#1234"),
		dict(name="R2", loai="chuyen", ma_su_kien="G2", ma_don="", giao_hang=1, hoa_don_nguon="1C26TAA#5678")]
	pi = [dict(name="PI-1", supplier="NCC-1", grand_total=1, bill_no="00001234", posting_date="2026-11-03"),
		dict(name="PI-2", supplier="NCC-1", grand_total=1, bill_no="5678", posting_date="2026-11-04")]
	bat = _noi_chuyen_bill_no(pi, dong)
	la("lọc theo bill_no", "bill_no" in bat["pi"][0] and "custom_hddt_so" not in bat["pi"][0], True)
	la("nối đúng hoá đơn từng chuyến", [bat["ghi"][r]["purchase_invoice"] for r in ("R1", "R2")], ["PI-1", "PI-2"])
	la("cả hai Đã nối (chuyến giao hàng thiếu vận đơn chỉ ghi chú)",
		[bat["ghi"][r]["trang_thai_khop"] for r in ("R1", "R2")], ["Đã nối", "Đã nối"])
	dung("ghi chú chuyến giao hàng nói chưa có vận đơn", "chưa có vận đơn" in bat["ghi"]["R2"]["ghi_chu_khop"])
	bat = _noi_chuyen_bill_no(pi, dong, co_o=("custom_hddt_so",))
	la("site có custom_hddt_so thì vẫn dùng ô đó", "custom_hddt_so" in bat["pi"][0], True)


@ca("v797 Grab for Business: cùng số hoá đơn năm khác thì giữ hoá đơn đúng năm của ký hiệu")
def _():
	from vagabond import doi_soat_khop as K
	ung = [dict(name="PI-25", posting_date="2025-03-01"), dict(name="PI-26", posting_date="2026-11-02")]
	la("ký hiệu 1C26 giữ hoá đơn 2026", [u["name"] for u in K.loc_nam_ky_hieu(ung, "1C26TAA")], ["PI-26"])
	la("chỉ một hoá đơn khác năm: vẫn loại", K.loc_nam_ky_hieu(ung[:1], "1C26TAA"), [])
	la("hoá đơn không có ngày ghi sổ: giữ", K.loc_nam_ky_hieu([dict(name="PI-X")], "1C26TAA"), [dict(name="PI-X")])
	la("ký hiệu lạ thì không lọc", K.loc_nam_ky_hieu(ung, "ABC"), ung)
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="G1", ma_don="", giao_hang=0, hoa_don_nguon="1C26TAA#1234")]
	pi = [dict(name="PI-25", supplier="NCC-1", grand_total=1, bill_no="1234", posting_date="2025-03-01"),
		dict(name="PI-26", supplier="NCC-1", grand_total=1, bill_no="1234", posting_date="2026-11-02")]
	la("_noi_chuyen thật nối hoá đơn 2026", _noi_chuyen_bill_no(pi, dong)["ghi"]["R1"]["purchase_invoice"], "PI-26")
	bat = _noi_chuyen_bill_no(pi[:1], dong)
	la("hoá đơn 2026 chưa về, chỉ có hoá đơn 2025 cùng số: không nối nhầm",
		(bat["ghi"]["R1"]["purchase_invoice"], bat["ghi"]["R1"]["trang_thai_khop"]), (None, "Không thấy chứng từ"))


@ca("v797 Be: hoá đơn cả kỳ tách nhiều hoá đơn cùng ngày cộng đúng tổng thì vẫn nối")
def _():
	from vagabond import doi_soat_khop as K
	pi = [dict(name="PI-A", grand_total=300, posting_date="2026-11-30"), dict(name="PI-B", grand_total=200, posting_date="2026-11-30"),
		dict(name="PI-C", grand_total=500, posting_date="2026-11-15"), dict(name="PI-D", grand_total=50, posting_date="2026-11-15")]
	la("một hoá đơn đúng tổng được ưu tiên", K.chon_hoa_don_ky(pi, 500), (["PI-C"], False))
	la("không có hoá đơn đúng tổng: gộp hoá đơn cùng ngày", K.chon_hoa_don_ky(pi[:2] + pi[3:], 500), (["PI-A", "PI-B"], True))
	la("không ngày nào cộng đúng", K.chon_hoa_don_ky(pi, 999), ([], False))
	hai = pi[:2] + [dict(name="PI-E", grand_total=400, posting_date="2026-12-01"), dict(name="PI-F", grand_total=100, posting_date="2026-12-01")]
	la("hai ngày cùng cộng đúng: không đoán", K.chon_hoa_don_ky(hai, 500), ([], False))
	la("tổng 0: không chọn", K.chon_hoa_don_ky(pi, 0), ([], False))
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="B1", ma_don="", giao_hang=0, hoa_don_nguon=""),
		dict(name="R2", loai="chuyen", ma_su_kien="B2", ma_don="", giao_hang=1, hoa_don_nguon="")]
	pi_be = [dict(p, supplier="NCC-1") for p in pi[:2] + pi[3:]]
	bat = _noi_chuyen_bill_no(pi_be, dong, mau="be", thuc_nhan=500)
	la("_noi_chuyen thật: mọi chuyến Đã nối", [bat["ghi"][r]["trang_thai_khop"] for r in ("R1", "R2")], ["Đã nối", "Đã nối"])
	dung("ghi chú nêu đủ các hoá đơn", "PI-A, PI-B" in bat["ghi"]["R1"]["ghi_chu_khop"])
	dung("màn chi tiết nguồn ghi cộng đúng tổng", "PI-A + PI-B" in bat["them"]["hoa_don_ky_ghi_chu"])
	bat = _noi_chuyen_bill_no(pi_be, dong, mau="be", thuc_nhan=999)
	la("_noi_chuyen thật: không cộng đúng thì thiếu chứng từ", bat["ghi"]["R1"]["trang_thai_khop"], "Không thấy chứng từ")


def _html_the(dong=None, spend="3,500,000", billing="3,500,000", tong="3,500,000", tre="0"):
	"""Thư sao kê thẻ doanh nghiệp giả, cùng bố cục bảng lồng của thư ngân hàng."""
	dong = dong if dong is not None else [
		("29-10-2026", "30-10-2026", "FACEBK *AAAA1111", "IE/fb.me/ad", "VND 1,000,000.00", "1,000,000"),
		("31-10-2026", "02-11-2026", "FRAPPE CLOUD", "IN/MUMBA", "USD 50.00", "1,300,000"),
		("05-11-2026", "09-11-2026", "FACEBK* BBBB2222", "IE/DUBLI", "VND 1,200,000.00", "1,200,000")]
	gd = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % x for x in d) for d in dong)
	return ("""<html><body><table><tr><td> Hello. This is a card bank.
<table><tr><td>Member Name (Tên chủ thẻ)</td></tr><tr><td>CONG TY GIA</td></tr></table>
<table><tr><td>Bank Account No. (Số tài khoản ngân hàng)</td><td>Ngan hang 700******000</td></tr></table>
<table><tr><td>Statement Date (Ngày lập bảng)</td><td>01-12-2026</td></tr>
<tr><td>Payment Due Date (Ngày đến hạn thanh toán)</td><td>15-12-2026</td></tr>
<tr><th>Statement Period (Chu kỳ sao kê)</th><td>30-10-2026 ~ 30-11-2026</td></tr></table>
<table><tr><td>Section (Mục)</td><td>Fixed Payment</td></tr>
<tr><td>Late Payment Amount (Số tiền thanh toán trễ)</td><td>%s VND</td></tr>
<tr><td>Late Payment Interest (Lãi phạt thanh toán trễ)</td><td>0 VND</td></tr>
<tr><td>Current Month Payment Amount (Số tiền thanh toán tháng hiện tại)</td><td>%s VND</td></tr>
<tr><td>Total Billing Amount (Tổng cộng)</td><td>%s VND</td></tr></table>
<table><tr><td>Transaction Date (Ngày giao dịch)</td><td>Acquiring Date (Ngày bút toán)</td>
<td>Descriptions of Transaction (Mô tả giao dịch)</td><td>Country/City (Quốc gia/ Thành phố)</td>
<td>Original Amount (Số tiền gốc)</td><td>Transaction Amount (Số tiền giao dịch)</td></tr>
<tr><td colspan="6"><b>* Card Number 1111-22XX-XXXX-9876 NGUOI GIA*</b></td></tr>
%s
<tr><td colspan="5">Your Spend For This Month</td><td>%s</td></tr>
<tr><td colspan="5">Billing Amount of the Current Month</td><td>%s</td></tr></table>
</td></tr></table></body></html>""" % (tre, billing, tong, gd, spend, billing)).encode("utf-8")


@ca("v797 thẻ Shinhan: sao kê trong thân thư HTML đọc đủ kỳ, đến hạn, giao dịch, tổng và tự kiểm khớp")
def _():
	from vagabond import doi_soat_doc as D
	from vagabond import doi_soat_mau as M
	la("nhận loại html", D.loai_tep("than-thu.html", _html_the()), "html")
	la("html không đuôi cũng nhận", D.loai_tep("x", _html_the()), "html")
	la("csv vẫn là csv", D.loai_tep("a.csv", b"a,b\n1,2\n"), "csv")
	tep = D.doc_tep("than-thu.html", _html_the())[0]
	la("nhận mẫu thân thư", M.nhan_dien(tep), "the_shinhan_thu")
	o = tep["trang"][0]["o"]
	la("ô chứa bảng lồng không lặp lại chữ của bảng con", sum(1 for h in o for x in h if "Statement Period" in x), 1)
	la("chữ riêng của ô ngoài vẫn giữ", sum(1 for h in o for x in h if x.startswith("Hello")), 1)
	kq = M.doc(tep)
	la("kỳ, đến hạn", (kq["tu_ngay"], kq["den_ngay"], kq["them"]["ngay_den_han"], kq["them"]["ngay_sao_ke"]),
		("2026-10-30", "2026-11-30", "2026-12-15", "2026-12-01"))
	la("không lỗi", (kq["loi"], kq["dong_loi"]), ([], []))
	la("tài khoản theo bốn số cuối thẻ", kq["tai_khoan"], "SHB-THE:9876")
	la("ba giao dịch, tiền", [(d["ngay"], d["thuc_nhan"], d["loai"]) for d in kq["dong"]],
		[("2026-10-30", 1000000, "phat_sinh"), ("2026-11-02", 1300000, "phat_sinh"), ("2026-11-09", 1200000, "phat_sinh")])
	la("ngoại tệ gốc", (kq["dong"][1]["them"]["tien_te"], kq["dong"][1]["them"]["tien_goc"]), ("USD", "50.00"))
	la("tổng", {k: kq["tong"][k] for k in ("spend", "billing", "den_han", "den_han_thang", "chua_tra_truoc", "phi_cham")},
		dict(spend=3500000, billing=3500000, den_han=3500000, den_han_thang=3500000, chua_tra_truoc=0, phi_cham=0))
	dung("không chép tên chủ thẻ vào dòng", all("NGUOI GIA" not in d["mo_ta"] for d in kq["dong"]))
	la("cùng khoá dòng với bảng gõ tay (không nhận trùng khi đã tải tay)", kq["dong"][0]["ma_su_kien"],
		"9876:2026-10-29:2026-10-30:FACEBK *AAAA1111:1000000:1")
	sai = M.doc(D.doc_tep("t.html", _html_the(spend="3,400,000"))[0])
	dung("lệch Your Spend thì báo lỗi", any("Your Spend" in x for x in sai["loi"]))
	sai = M.doc(D.doc_tep("t.html", _html_the(tre="100"))[0])
	dung("bốn ô đầu không cộng đúng thì báo lỗi", any("Tổng cộng" in x for x in sai["loi"]))


@ca("v797 hộp thư đối soát: thư Shinhan không đính kèm thì lấy thân thư làm tệp; thư thường không")
def _():
	from email.message import EmailMessage
	m = EmailMessage()
	m["From"], m["To"], m["Subject"] = "Ngan hang <admin@example.com>", "doisoat@example.com", "Monthly Statement"
	m.set_content("ban chu")
	m.add_alternative(_html_the().decode("utf-8"), subtype="html")
	t = T.doc_thu(m.as_bytes())
	la("thư không có tệp", t["tep"], [])
	tep = T.tep_tu_than(t)
	la("thân thư thành một tệp html", [x[0] for x in tep], ["than-thu.html"])
	m2 = EmailMessage()
	m2["From"], m2["Subject"] = "Doi tac <a@example.com>", "Doi soat phi"
	m2.set_content("x")
	m2.add_alternative("<html><body><table><tr><td>Bang khac</td><td>1</td></tr></table></body></html>", subtype="html")
	la("thư html không phải mẫu thân thư: không thành tệp", T.tep_tu_than(T.doc_thu(m2.as_bytes())), [])
	la("thư có tệp đính kèm: không lấy thân thư", T.tep_tu_than(dict(t, tep=[("a.pdf", b"%PDF")])), [])


@ca("v797 chi phí Meta: sao kê thân thư có chu kỳ thật như PDF")
def _():
	from unittest.mock import patch
	from vagabond import chi_phi_meta as C
	la("mẫu có chu kỳ", C.MAU_CO_CHU_KY, ("the_shinhan", "the_shinhan_thu"))

	class Hang(dict):
		__getattr__ = dict.get
	kho = [Hang(mau="the_shinhan", tu_ngay="2026-09-30", den_ngay="2026-10-29", company="CT"),
		Hang(mau="the_shinhan_thu", tu_ngay="2026-10-30", den_ngay="2026-11-30", company="CT"),
		Hang(mau="the_shinhan_bang", tu_ngay="2026-11-01", den_ngay="2026-11-30", company="CT"),
		Hang(mau="the_shinhan_thu", tu_ngay="2026-10-30", den_ngay="2026-11-30", company="CT-KHAC")]
	bat = {}

	def sql(q, tham, as_dict=False):
		bat["tham"] = tham
		cty, mau = tham
		return [r for r in kho if r.company == cty and r.mau in mau]
	with patch.object(C.frappe.db, "sql", sql, create=True), patch.object(C, "getdate", lambda d: d):
		ky = C._chu_ky("CT")
	la("_chu_ky thật: chu kỳ PDF và thân thư, không lấy bảng gõ tay, đúng công ty", ky,
		[("2026-09-30", "2026-10-29"), ("2026-10-30", "2026-11-30")])
	la("_chu_ky truyền đủ hai mẫu vào truy vấn", bat["tham"], ("CT", ("the_shinhan", "the_shinhan_thu")))
