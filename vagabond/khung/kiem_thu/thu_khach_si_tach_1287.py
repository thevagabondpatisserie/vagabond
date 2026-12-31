"""v1287 (anh Việt 31/12/2026): khách sỉ tách hẳn khỏi điểm, hạng, quà của khách lẻ; mã khách sỉ mới mang KS.

Chạy hàm THẬT trên Frappe giả hai hồ sơ: một quán nhóm sỉ, một khách lẻ có giá hợp đồng (phải giữ nguyên quyền lợi).
Hook cộng điểm qua hoá đơn thật ở kiem_that/thu_khach_si_tach_1287.py. Dữ liệu giả.
"""

import json
import re
import sys
import types
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import diem_don, diem_otp, diem_web, gia_si_don, ho_chieu, noi_dung_web, qua_qr, thanh_vien, tich_diem_ban  # noqa: E402
from vagabond import khuyen_mai as km  # noqa: E402
from vagabond import zalo_kich_ban as zk  # noqa: E402

_so = types.ModuleType("frappe.model.naming")
_so.getseries = None
with mock.patch.dict(sys.modules, {"frappe.model": sys.modules.get("frappe.model") or types.ModuleType("frappe.model"), "frappe.model.naming": _so}):
	from vagabond import ma_khach  # noqa: E402

SI, LE = "KS900001", "KL900001"
KH = {SI: {"customer_group": "Khách sỉ B2B", "vgb_hang": "HANG10", "customer_name": "Quán Mẫu"},
	LE: {"customer_group": "Khách lẻ", "vgb_hang": "HANG10", "customer_name": "Khách Mẫu"}}


class D(dict):
	__getattr__ = dict.get


def _gv(dt, ten, truong=None, as_dict=False, **k):
	if dt == "Customer":
		r = KH.get(ten) or {}
		return D(r) if as_dict else r.get(truong)
	if dt == "Vagabond Hang Khach":
		h = D(name="HANG10", ten_hang="HANG10", giam_gia=10, tich_diem=5, bat=1)
		return h if as_dict else h.get(truong)
	return None


def _nem(m, *a, **k):
	raise ValueError(m)


def _fr(**k):
	db = NS(get_value=_gv, exists=lambda *a, **k: True, sql=lambda *a, **k: [[0]], commit=lambda: None, set_value=lambda *a, **k: None)
	return NS(**dict(dict(db=db, throw=_nem, get_all=lambda *a, **k: [], log_error=lambda *a, **k: None, get_roles=lambda *a: ["System Manager"],
		parse_json=lambda x: x), **k))


class _Va:
	"""Thay frappe của các mô đun trong lượt ca, trả lại nguyên khi xong."""

	def __init__(self, *mo_dun, **k):
		self.fr = _fr(**k)
		self.vas = [mock.patch.object(m, "frappe", self.fr) for m in (gia_si_don,) + mo_dun]

	def __enter__(self):
		for v in self.vas:
			v.start()
		return self.fr

	def __exit__(self, *a):
		for v in reversed(self.vas):
			v.stop()


def _khach_hang():
	"""khach_hang thật với ban_hang giả (ban_hang nạp requests, CI không có)."""
	import importlib

	gia = types.ModuleType("vagabond.ban_hang")
	gia._kiem_quyen_ban = lambda: None
	gia.KHACH_LE = "Khách lẻ Online"
	import vagabond

	with mock.patch.dict(sys.modules, {"vagabond.ban_hang": gia}), mock.patch.object(vagabond, "ban_hang", gia, create=True):
		cu, cu_ct = sys.modules.pop("vagabond.khach_hang", None), getattr(vagabond, "khach_hang", None)
		try:
			return importlib.import_module("vagabond.khach_hang"), gia
		finally:
			sys.modules.pop("vagabond.khach_hang", None)
			if cu is not None:
				sys.modules["vagabond.khach_hang"] = cu
			if cu_ct is not None:
				vagabond.khach_hang = cu_ct


@ca("v1287 mã khách sỉ mới mang KS, mã SI cũ vẫn đúng khuôn; số đã có người dùng thì nhảy tiếp, không trùng quán cũ vừa đổi mã")
def _ma():
	la("tiền tố", [ma_khach.tien_to(n) for n in ("Khách sỉ B2B", "Khách lẻ", "Doanh nghiệp")], ["KS", "KL", "DN"])
	dung("mã cũ, mã mới đều đúng khuôn", ma_khach.MAU_MA.match("SI000003") and ma_khach.MAU_MA.match("KS000003") and not ma_khach.MAU_MA.match("KS03"))
	so = iter(["000001", "000002", "000003"])
	fr = NS(db=NS(exists=lambda dt, ma: ma in ("KS000001", "KS000002")))
	with mock.patch.object(ma_khach, "frappe", fr), mock.patch.object(ma_khach, "getseries", lambda tt, n: next(so)):
		la("bỏ qua số đã có chủ", ma_khach.ma_moi("Khách sỉ B2B"), "KS000003")
		doc = NS(doctype="Customer", name="SI000003", get=lambda k: "Khách sỉ B2B")
		ma_khach.dat_ma(doc)
		la("nhập lại hồ sơ mã SI: giữ nguyên", doc.name, "SI000003")


@ca("v1287 ai là khách sỉ: xét nhóm khách; khách lẻ có giá hợp đồng vẫn là khách lẻ; không khách thì không")
def _ai():
	with _Va():
		la("nhóm sỉ, khách lẻ, rỗng", [gia_si_don.khach_si(k) for k in (SI, LE, "", None)], [True, False, False, False])


@ca("v1287 hạng: khách sỉ không có hạng để tích hay giảm, thẻ trên đơn không hiện, không gán tay được; khách lẻ giữ nguyên")
def _hang():
	kh, _g = _khach_hang()
	with _Va(kh, km), mock.patch.object(kh, "la_khach_gop", lambda k: False), mock.patch.object(kh, "_ghi_vet_hang", lambda v: None):
		la("hạng dùng để tích điểm", [(kh._hang_cua(k) or {}).get("tich_diem") for k in (SI, LE)], [None, 5])
		la("thẻ trên đơn của khách sỉ", kh.the_tren_don(SI, 100000), {"co": 0})
		la("giảm theo hạng", [bool(km._uu_dai_hang(k, "Tại chỗ")) for k in (SI, LE)], [False, True])
		ct = {"name": "X", "doi_tuong": "Theo hang khach", "hang_khach": "HANG10"}
		la("chương trình theo hạng", [km._hop_doi_tuong(ct, k, None)[0] for k in (SI, LE)], [False, True])
		la("chương trình cho mọi khách thì vẫn áp", km._hop_doi_tuong({"doi_tuong": "Moi khach"}, SI, None)[0], True)
		nem("gán hạng cho khách sỉ", lambda: kh.dat_hang(SI, "HANG10"), ValueError)
		la("gỡ hạng thì được", kh.dat_hang(SI, "")["hang"], "")
		la("gán nhiều khách: bỏ qua khách sỉ", kh.dat_hang_nhieu([SI, LE], "HANG10")["bo_qua"], [SI])


@ca("v1287 hook cộng điểm: hoá đơn của khách sỉ không sinh bút điểm nào, khách lẻ vẫn cộng đủ")
def _cong():
	kh, _g = _khach_hang()
	but = []
	dw = types.SimpleNamespace(diem_hoa_don=lambda d, t: (d["grand_total"] * t / 100, 1, ""))
	with _Va(kh), mock.patch.object(kh, "_ghi_so_diem", lambda *a: but.append(a[:2])), mock.patch.object(kh, "_da_tich", lambda *a: None), \
			mock.patch.object(kh, "la_khach_gop", lambda k: False), mock.patch.object(diem_web, "diem_hoa_don", dw.diem_hoa_don):
		for k in (SI, LE):
			kh.cong_diem_hoa_don(D(name="HD-" + k, customer=k, grand_total=1000000))
	la("chỉ khách lẻ có điểm", but, [(LE, 50000)])


@ca("v1287 xét lại hạng mỗi đêm: khách sỉ mua nhiều không lên hạng, hạng máy từng xếp thì gỡ, hạng gán tay để nguyên")
def _xet():
	kh, _g = _khach_hang()
	ds = [D(name=SI, customer_name="Quán", vgb_hang="THAP", customer_group="Khách sỉ B2B"), D(name="KS900002", vgb_hang="", customer_group="Khách sỉ B2B"),
		D(name="KS900003", vgb_hang="TAY", customer_group="Khách sỉ B2B"), D(name=LE, vgb_hang="THAP", customer_group="Khách lẻ")]
	ghi = []
	with _Va(kh, get_all=lambda dt, **k: ds) as fr, mock.patch.object(kh, "_bang_theo_chi_tieu", lambda: [D(name="THAP", chi_tieu_tu=0), D(name="CAO", chi_tieu_tu=100)]), \
			mock.patch.object(kh, "_gan_tay", lambda: {"TAY"}), mock.patch.object(kh, "_chi_tieu", lambda k, t: {x: {"tien": 500} for x in k}), \
			mock.patch.object(kh, "la_khach_gop", lambda k: False), mock.patch.object(kh, "_ghi_vet_hang", lambda v: None):
		fr.db.set_value = lambda dt, ma, o, v: ghi.append((ma, v))
		r = kh.xet_lai(ap=1)
	la("đổi đúng hai hồ sơ", ghi, [(SI, None), (LE, "CAO")])
	la("đếm", (r["so_len"], r["so_xuong"]), (1, 1))


@ca("v1287 dùng điểm: quầy, bill bàn, web, link đơn đều chặn khách sỉ và nói lý do; điểm cũ không bị đụng; khách lẻ dùng như trước")
def _tieu():
	cd = {"quy_doi": 1.0, "tran_pt": 50.0, "otp_giay": 180, "bill_toi_thieu": 0.0, "gia_lap": 1}
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_quyen_ban = lambda: None
	import vagabond

	with _Va(diem_otp, tich_diem_ban, diem_don), mock.patch.dict(sys.modules, {"vagabond.ban_hang": bh}), \
			mock.patch.object(vagabond, "ban_hang", bh, create=True), mock.patch.object(diem_otp, "_cd", lambda: cd), \
			mock.patch.object(diem_otp, "_so_du", lambda k, khoa=False: 9000), mock.patch.object(diem_otp, "_dang_bi_khoa", lambda k: 0), \
			mock.patch.object(diem_otp, "_diem_da_tru", lambda *a, **k: 0), mock.patch.object(diem_otp, "_sdt_khach", lambda k: "0900000000"), \
			mock.patch.object(diem_otp, "_khach_cua_don", lambda si: si["kh"]):
		nem("xin mã", lambda: diem_otp._kiem_khach_tieu_duoc(SI), ValueError)
		diem_otp._kiem_khach_tieu_duoc(LE)
		q = [diem_otp.tinh_trang_quay(k, 100000) for k in (SI, LE)]
		la("màn tính tiền", [(x["dung_duoc"], x["vi_sao"]) for x in q], [(0, gia_si_don.LY_SI), (1, "")])
		with mock.patch.object(diem_otp, "_hoa_don", lambda n: {"name": n, "kh": n, "docstatus": 0, "grand_total": 100000}):
			la("chi tiết đơn", [diem_otp.tinh_trang(k)["dung_duoc"] for k in (SI, LE)], [0, 1])
		the = [tich_diem_ban._xet_diem({"name": "B", "grand_total": 100000}, k)[0] for k in (SI, LE)]
		la("bill bàn", [(x["toi_da"], x["ly_do"], x["so_du"]) for x in the], [(0, gia_si_don.LY_SI, 9000), (9000, "", 9000)])
		for ma, mong in ((SI, ("khach_si", 0, 0)), (LE, ("dung_duoc", 9000, 9000))):
			with mock.patch.object(diem_web, "khach_cua_sdt", lambda s, m=ma: D(name=m)), mock.patch.object(diem_web, "phien_dung_so", lambda s: True), \
					mock.patch.object(diem_web, "_cd", lambda: cd), mock.patch.object(thanh_vien, "_tien_do", lambda k: None), \
					mock.patch.object(gia_si_don, "khach_si_cho_don", lambda k, s: None):
				r = diem_web.thong_tin("0900000000", 100000, True)
				la("web " + ma, (r["trang_thai"], r["toi_da"], r["dung"]), mong)
				la("link đơn " + ma, bool(diem_don._khach_duoc("0900000000")), ma == LE)


@ca("v1287 quà: Ví quà, quà theo đơn, hộ chiếu, tin Zalo đều bỏ qua khách sỉ; chương trình cài đích danh nhóm sỉ và mã đền bù vẫn tới")
def _qua():
	with _Va(thanh_vien, km, qua_qr, ho_chieu):
		ct = D(name="VI1", bat=1, vi_phat=1, doi_tuong="Moi khach", vi_dip="Moi luc", cach_ma="Ma dung mot lan")
		hn = __import__("datetime").date(2026, 12, 31)
		with mock.patch.object(thanh_vien, "ky_vi", lambda *a: (True, "", None)), mock.patch.object(thanh_vien, "han_ma_vi", lambda *a: hn):
			la("Ví quà", [bool(thanh_vien.xet_vi(ct, k, None, "", hn, False)[0]) for k in (SI, LE)], [False, True])
			rieng = D(ct, doi_tuong="Theo nhom khach", nhom_khach="Khách sỉ B2B")
			dung("cài cho đúng nhóm khách sỉ thì vẫn nhận", thanh_vien.xet_vi(rieng, SI, None, "", hn, False)[0])
		with mock.patch.object(ho_chieu, "_cac_ct", lambda: ["HC"]), mock.patch.object(km, "_doc_ctkm", lambda t: nem_("đã đi tiếp")):
			la("hộ chiếu khách sỉ dừng ngay", ho_chieu.cho_trang(SI), None)
		dem = []
		with mock.patch.object(ho_chieu, "_cac_ct", lambda: ["HC"]), mock.patch.object(thanh_vien, "sdt_chuan", lambda s: dem.append(1) or ""):
			la("hộ chiếu không xét khách sỉ, có xét khách lẻ", (ho_chieu.xet(SI), len(dem), ho_chieu.xet(LE), len(dem)), ([], 0, [], 1))


@ca("v1287 mã quà cấp cho khách sỉ TRƯỚC bản này: quầy và web từ chối, ví không bày; khuyến mãi chung, mã đền bù, chương trình cài riêng vẫn dùng; khách lẻ như cũ")
def _ma_cu():
	hn = __import__("datetime").date(2026, 12, 31)
	CT = {"QUA-CHAO-MUNG": {}, "VI": {"vi_phat": 1}, "QR": {"qr_tu_luc": "2026-12-01 00:00:00"}, "HC": {"hc_tu_ngay": "2026-12-01"},
		"CHUNG": {}, "RIENG": {"vi_phat": 1, "doi_tuong": "Theo nhom khach", "nhom_khach": "Khách sỉ B2B"}}
	CT = {k: D(dict({"name": k, "ten": k, "doi_tuong": "Moi khach"}, **v)) for k, v in CT.items()}

	def gv(dt, ten, truong=None, as_dict=False, **k):
		return CT[ten] if dt == "Vagabond CTKM" else _gv(dt, ten, truong, as_dict)

	def ds(dt, filters=None, **k):
		if filters["trang_thai"] == "Chua dung":
			return [D(ma="M-" + c, ctkm=c, gui_cho="", chi_nguoi_nhan=0, ten_ctkm=c, trang_thai="Chua dung", han_dung=None, ngay_dung=None, chon_dung=0, mon_hua="") for c in CT]
		return [D(ma="CU", ctkm="VI", ten_ctkm="VI", trang_thai="Da dung", han_dung=None, ngay_dung=None, chon_dung=0, mon_hua="")]
	with _Va(thanh_vien, km, get_all=ds) as fr, mock.patch.object(zk, "mo_ta_uu_dai", lambda *a: ("Quà", "")), mock.patch.object(qua_qr, "chon_duoc", lambda c: False):
		fr.db.get_value = gv
		la("cửa tiêu mã, khách sỉ", [c for c in CT if km._hop_doi_tuong(CT[c], SI, None)[0]], ["CHUNG", "RIENG"])
		la("cửa tiêu mã, khách lẻ", [c for c in CT if km._hop_doi_tuong(CT[c], LE, None)[0]], ["QUA-CHAO-MUNG", "VI", "QR", "HC", "CHUNG"])
		la("ví khách sỉ còn đúng mã dùng được, lịch sử giữ nguyên", sorted(v["ma"] for v in thanh_vien._vi(SI, hn)), ["CU", "M-CHUNG", "M-RIENG"])
		la("ví khách lẻ đủ", len(thanh_vien._vi(LE, hn)), 7)


@ca("v1287 Marketing đã tắt Phát vào Ví quà: mã cấp từ trước vẫn nhận ra ở quầy, ví, tin nhắc hạn, mã đã chọn cho đơn; mã đền bù và mã khuyến mãi chung vẫn dùng (Codex PR 1329)")
def _ngung_phat():
	# Chương trình không còn dấu nào, chỉ dấu ghi trên mã lúc phát. VI: chương trình còn phát nhưng mã là đền bù.
	KMS = {c: D(name=c, ten=c, doi_tuong=dt, nhom_khach="Khách sỉ B2B", bat=1, cach_ma="Ma dung mot lan", vi_phat=vp)
		for c, dt, vp in (("TAT", "Moi khach", 0), ("RIENG", "Theo nhom khach", 0), ("VI", "Moi khach", 1))}
	MA = {"QUA": ("TAT", 1, "Ví quà thành viên"), "DENBU": ("TAT", 1, "Đền bù mức Nhẹ"), "DENBU-VI": ("VI", 1, "Đền bù mức Nặng"),
		"CHUNG": ("TAT", 0, ""), "RIENG": ("RIENG", 1, "Ví quà thành viên")}
	HET = {"ngay_dung": None, "hoa_don": None, "sdt": "", "chon_dung": "2026-12-31 10:00:00", "mon_hua": "", "trang_thai": "Chua dung", "han_dung": None}

	def dong(ma, fields, khach=SI):
		c, chi, gui = MA[ma]
		day = dict(HET, ma=ma, name=ma, ctkm=c, ten_ctkm=c, danh_cho=khach, chi_nguoi_nhan=chi, gui_cho=gui)
		return D({f: day[f] for f in fields})

	def gv(dt, ten, truong=None, as_dict=False, **k):
		if dt == "Vagabond Voucher":
			return dong(ten, truong)
		if dt == "Vagabond CTKM":
			return None if isinstance(ten, dict) else D({f: KMS[ten].get(f) for f in truong})
		return _gv(dt, ten, truong, as_dict)
	mong_si = ["DENBU", "DENBU-VI", "CHUNG", "RIENG"]

	def tinh(ma, khach):
		r = km.tinh([], ma=ma, khach=khach)
		return "ctkm" in [x["loai"] for x in r["ap"]]
	with _Va(km, zk, thanh_vien, qua_qr) as fr:
		fr.db.get_value, fr.db.exists = gv, lambda dt, *a, **k: dt.startswith("Vagabond C") or dt == "Vagabond Voucher"
		with mock.patch.object(km, "_doc_ctkm", lambda c: KMS[c]), mock.patch.object(km, "_hop_thoi_gian", lambda k: (True, "")), \
				mock.patch.object(km, "_hop_kenh", lambda *a: (True, "")), mock.patch.object(km, "_hop_han_muc", lambda *a, **k: (True, "")), \
				mock.patch.object(km, "kiem_nguoi_nhan", lambda tt, k, s: (k, "")), mock.patch.object(km, "_gio_hang", lambda i: [{"item_code": "A", "qty": 1, "nhom": "", "tien": 100.0}]), \
				mock.patch.object(km, "doc_ctkm_cua_ma", lambda c, v=None: D(KMS[c])), mock.patch.object(km, "qua_con", lambda k: None), mock.patch.object(km, "bo_con", lambda *a: None), \
				mock.patch.object(km, "_tinh_mot", lambda *a: {"giam": 10.0, "dien_giai": ""}), \
				mock.patch.object(qua_qr, "goc_con_dat", lambda m: True):
			la("cửa tính tiền, khách sỉ", [m for m in MA if tinh(m, SI)], mong_si)
			la("cửa tính tiền, khách lẻ", [m for m in MA if tinh(m, LE)], ["QUA", "DENBU", "DENBU-VI", "CHUNG"])

			def chon(m, k):
				fr.db.sql = lambda q, a=(), as_dict=False: [dong(m, [x.strip() for x in q[7:q.index(" from ")].split(",")], k)]
				return bool(qua_qr.ma_da_chon(k))
			with mock.patch.object(qua_qr, "add_to_date", lambda *a, **k: "", create=True), mock.patch.object(qua_qr, "now_datetime", lambda: "", create=True), \
					mock.patch.object(qua_qr, "nowdate", lambda: "", create=True):
				la("mã đã chọn cho đơn kế, khách sỉ", [m for m in MA if chon(m, SI)], mong_si)
				la("mã đã chọn cho đơn kế, khách lẻ", [m for m in MA if chon(m, LE)], list(MA))
		fr.get_all = lambda dt, filters=None, fields=None, **k: [dong(m, fields) for m in MA] if filters["trang_thai"] == "Chua dung" else []
		with mock.patch.object(zk, "mo_ta_uu_dai", lambda *a: ("Quà", "")), mock.patch.object(qua_qr, "chon_duoc", lambda c: False):
			hn = __import__("datetime").date(2026, 12, 31)
			la("ví, khách sỉ", [x["ma"] for x in thanh_vien._vi(SI, hn)], mong_si)
			la("ví, khách lẻ", [x["ma"] for x in thanh_vien._vi(LE, hn)], list(MA))

		def nhac(m, si):
			bo = []

			def _di(*a):
				raise StopIteration
			with mock.patch.object(zk, "_ho_so", lambda k: {"sdt84": "84900000000", "dong_y": 1, "ten": "A", "si": si}), \
					mock.patch.object(zk, "_xong", lambda *a, **k: bo.append(a[1])), mock.patch.object(zk, "ly_do_khong_gui_lai", lambda *a: ""), \
					mock.patch.object(zk, "_la_doi_chung", _di), mock.patch.object(zk, "_da_nhan_km_tuan", lambda k: False):
				try:
					zk._gui_mot({"ma": "nhac_han", "ma_mau": "1"}, D(name="T", khach=SI if si else LE, khoa="a:b", voucher=m))
				except StopIteration:
					return True
			return False
		la("tin nhắc hạn, khách sỉ", [m for m in MA if nhac(m, 1)], mong_si)
		la("tin nhắc hạn, khách lẻ", [m for m in MA if nhac(m, 0)], ["QUA", "DENBU", "DENBU-VI", "CHUNG"])


@ca("v1287 cấp mã đền bù cho khách sỉ: chương trình đang phát vào Ví quà vẫn cấp được, mã mang dấu đền bù để quầy nhận; chương trình riêng nhóm khác vẫn bị từ chối")
def _cap_den_bu():
	from vagabond import den_bu

	def cap(ct):
		ghi = []
		with _Va(den_bu, km, zk) as fr:
			fr.db.sql, fr.session = lambda *a, **k: [], NS(user="ql@mau.vn")
			fr.get_doc = lambda d: NS(insert=lambda **k: ghi.append(d))
			with mock.patch.object(km, "_kiem_quyen_sua", lambda: None), mock.patch.object(den_bu, "chuan_ly_do", lambda *a: ("Bánh hỏng", "")), \
					mock.patch.object(zk, "_dam_bao", lambda: None), mock.patch.object(den_bu, "_hoa_don", lambda q: D(name="HD1", customer=SI)), \
					mock.patch.object(zk, "_la_khach_gop", lambda k: False), mock.patch.object(den_bu, "_ma_da_cap", lambda h: None), \
					mock.patch.object(zk, "_cau_hinh", lambda m: {"ctkm": "X"}), mock.patch.object(zk, "_doc_ctkm", lambda c: ct), \
					mock.patch.object(zk, "ctkm_phat_duoc", lambda *a: ("2027-01-31", "")), mock.patch.object(zk, "_sinh_ma", lambda: "M1"), \
					mock.patch.object(zk, "_ho_so", lambda k: {"ten": "Quán Mẫu", "sdt84": "", "dong_y": 0}), mock.patch.object(zk, "mau_san_sang", lambda c: (True, "")), \
					mock.patch.object(zk, "_ghi_cho", lambda *a, **k: 1), mock.patch.object(zk, "mo_ta_uu_dai", lambda *a: ("Giảm", "")), mock.patch.object(zk, "ngay_vn", lambda x: "31/01/2027"):
				try:
					den_bu.cap_ma("HD1", den_bu.MUC[0][0], "x")
				except Exception as e:
					return "từ chối" if "không áp cho khách này" in str(e) else repr(e)
		return ghi[0]
	ct = D(name="X", ten="X", doi_tuong="Moi khach", vi_phat=1)
	v = cap(ct)
	dung("cấp được: %s" % v, isinstance(v, dict))
	dung("quầy nhận mã vừa cấp", km._hop_doi_tuong(ct, SI, None, v)[0])
	la("không đúng nhóm của chương trình", cap(D(name="X", ten="X", doi_tuong="Theo nhom khach", nhom_khach="Nhóm khác")), "từ chối")


@ca("v1287 tin nhắc hạn và danh sách chương trình ở quầy đọc đủ ô để nhận ra quà thành viên, chỉ trả đúng cột được hỏi như ERPNext thật")
def _du_cot():
	CT = {"VI": {"vi_phat": 1}, "QR": {"qr_tu_luc": "2026-12-01 00:00:00"}, "HC": {"hc_tu_ngay": "2026-12-01"}, "CHUNG": {},
		"RIENG": {"qr_tu_luc": "2026-12-01 00:00:00", "doi_tuong": "Theo nhom khach", "nhom_khach": "Khách sỉ B2B"}}
	CT = {k: dict({"name": k, "ten": k, "doi_tuong": "Moi khach", "bat": 1}, **v) for k, v in CT.items()}

	def cot(c, fields):
		return D({f: CT[c].get(f) for f in fields})

	def gv(dt, ten, truong=None, as_dict=False, **k):
		return cot(ten, truong) if dt == "Vagabond CTKM" else _gv(dt, ten, truong, as_dict)

	def gui(ma, si):
		xong = []

		def _qua_cua(*a):
			raise StopIteration
		with mock.patch.object(zk, "_ho_so", lambda k: {"sdt84": "84900000000", "dong_y": 1, "ten": "A", "si": si}), \
				mock.patch.object(zk, "_xong", lambda *a, **k: xong.append(a[1])), mock.patch.object(zk, "_voucher_con_dung", lambda v: (D(ma="M", ctkm=ma), "")), \
				mock.patch.object(zk, "ly_do_khong_gui_lai", lambda *a: ""), mock.patch.object(zk, "_la_doi_chung", _qua_cua), \
				mock.patch.object(zk, "_da_nhan_km_tuan", lambda k: False):
			try:
				zk._gui_mot({"ma": "nhac_han", "ma_mau": "1"}, D(name="T", khach=SI if si else LE, khoa="a:b", voucher="M"))
			except StopIteration:
				return True
		la("bỏ qua có ghi lý do", xong, [zk.TT_BO])
		return False
	with _Va(zk, km, get_all=lambda dt, fields=None, **k: [cot(c, fields) for c in CT]) as fr:
		fr.db.get_value = gv
		la("nhắc hạn, khách sỉ", [c for c in CT if gui(c, 1)], ["CHUNG", "RIENG"])
		la("nhắc hạn, khách lẻ", [c for c in CT if gui(c, 0)], ["VI", "QR", "HC", "CHUNG"])
		with mock.patch.object(km, "_kiem_quyen", lambda *a: None), mock.patch.object(km, "_hop_thoi_gian", lambda k: (True, "")), \
				mock.patch.object(km, "_hop_han_muc", lambda *a, **k: (True, "")), mock.patch.object(km, "ly_do_khong_web", lambda k: ""):
			la("danh sách ở quầy, khách sỉ", [x["name"] for x in km.ds_ctkm(khach=SI)["km"] if x["dung_duoc"]], ["CHUNG", "RIENG"])
			la("danh sách ở quầy, khách lẻ", [x["name"] for x in km.ds_ctkm(khach=LE)["km"] if x["dung_duoc"]], ["VI", "QR", "HC", "CHUNG"])


@ca("v1287 quà theo đơn và quà chào mừng: đơn của khách sỉ không sinh quyền, khách sỉ quét mã hay bấm nhận đều bị từ chối có lý do")
def _qua_don():
	bh = types.ModuleType("vagabond.ban_hang")
	bh.KHACH_LE = "Khách lẻ Online"
	import vagabond
	from vagabond import crm

	def gv(dt, ten, truong=None, as_dict=False, **k):
		if dt == "Sales Invoice":
			return D(name=ten, docstatus=1, customer=ten[3:], vgb_quay="Q1", vgb_pt_thanh_toan="Tiền mặt")
		if dt == qua_qr.S.DT:
			return D(trang_thai=1, phai_tra=100, da_tra=100, sdt=ten[3:], du_lieu="{}")
		return _gv(dt, ten, truong, as_dict)
	with _Va(qua_qr, thanh_vien, km) as fr, mock.patch.dict(sys.modules, {"vagabond.ban_hang": bh}), mock.patch.object(vagabond, "ban_hang", bh, create=True), \
			mock.patch.object(qua_qr, "_tien_hd", lambda n: 100), mock.patch.object(qua_qr, "_da_tra_lai", lambda n: 0), \
			mock.patch.object(qua_qr, "_tien_banh", lambda o: 100), mock.patch.object(qua_qr, "_khach_cua_sdt", lambda s: s):
		fr.db.get_value, fr.parse_json = gv, lambda s: {}
		with mock.patch.object(qua_qr.S, "la_ma", lambda m: False):
			la("hoá đơn quầy", [qua_qr.nguon("HD-" + k)["xong"] for k in (SI, LE)], [False, True])
		with mock.patch.object(qua_qr.S, "la_ma", lambda m: True):
			la("đơn của hệ thống", [qua_qr.nguon("DH-" + k)["xong"] for k in (SI, LE)], [False, True])
		with mock.patch.object(thanh_vien, "_khong_cache", lambda: None), mock.patch.object(km, "_la_sdt_nhan_vien", lambda s: False), \
				mock.patch.object(qua_qr, "_phien", lambda: ("0900000000", {"name": SI}, "")), \
				mock.patch.object(qua_qr, "_quyen", lambda ma, khoa=False: D(trang_thai="Thu hoi", han_quet="2027-01-01")), \
				mock.patch.object(thanh_vien, "khoa_ho_so", lambda k: nem_("đã đi tiếp")):
			la("quét mã nhận quà", qua_qr.nhan("x")["ly_do"], "khach_si")
		with mock.patch.object(thanh_vien, "_khong_cache", lambda: None), mock.patch.object(km, "_la_sdt_nhan_vien", lambda s: False), \
				mock.patch.object(thanh_vien, "_so_phien", lambda: "84900000000"), mock.patch.object(thanh_vien, "_dn", lambda: NS(_sdt_noi_dia=lambda s: "0900000000")), \
				mock.patch.object(thanh_vien, "_ctkm_qua", lambda: D()), mock.patch.object(zk, "ctkm_phat_duoc", lambda *a: ("2027-01-01", "")), \
				mock.patch.object(thanh_vien, "_khach_cua_so", lambda s: (D(name=SI), "")), mock.patch.object(crm, "_ho_so", lambda *a, **k: nem_("đã đi tiếp"), create=True):
			la("quà chào mừng", thanh_vien.nhan_qua()["ly_do"], "khach_si")


def nem_(m):
	raise AssertionError(m)


@ca("v1287 tin Zalo: khách sỉ không nhận tin điểm, sinh nhật; vẫn nhận mã đền bù và báo hoàn điểm đã trừ")
def _tin():
	xong = []

	class Dung(Exception):
		pass

	def _di(*a, **k):
		raise Dung()

	def chay(ma, si, dt="Moi khach"):
		del xong[:]
		doc = []

		def _ct(ten):
			# Lần đầu là câu hỏi "cài riêng cho khách sỉ không", lần sau là đã đi tiếp vào phần phát mã.
			doc.append(ten)
			if si and len(doc) == 1:
				return D(name="X", doi_tuong=dt)
			raise Dung()
		with mock.patch.object(zk, "_ho_so", lambda k: {"sdt84": "84900000000", "dong_y": 1, "ten": "A", "si": si}), \
				mock.patch.object(zk, "_xong", lambda *a, **k: xong.append(a[1])), mock.patch.object(zk, "_doc_ctkm", _ct), \
				mock.patch.object(zk, "_voucher_con_dung", _di), mock.patch.object(zk, "_da_nhan_km_tuan", lambda k: False), \
				mock.patch.object(zk, "qua_sinh_nhat", lambda *a: False), mock.patch.object(zk, "_gia_tri_sau_mua", _di), \
				mock.patch.object(zk, "_gia_tri_bao_diem", _di), mock.patch.object(zk, "_gia_tri_hoan_diem", _di):
			try:
				zk._gui_mot({"ma": ma, "ctkm": "X", "ma_mau": "1"}, D(name="T", khach=SI, khoa="a:b:2026"))
			except Dung:
				return "đi tiếp"
		return "bỏ" if xong == [zk.TT_BO] else str(xong)
	la("khách sỉ", {m: chay(m, 1) for m in ("sau_mua", "bao_diem", "sinh_nhat", "den_bu_nhe", "hoan_diem")},
		{"sau_mua": "bỏ", "bao_diem": "bỏ", "sinh_nhat": "bỏ", "den_bu_nhe": "đi tiếp", "hoan_diem": "đi tiếp"})
	la("chương trình cài riêng cho nhóm sỉ hay đúng tên quán thì tin sinh nhật vẫn đi", [chay("sinh_nhat", 1, x) for x in ("Theo nhom khach", "Khach chi dinh", "Theo hang khach")],
		["đi tiếp", "đi tiếp", "bỏ"])
	la("tin không mang mã thì cài gì cũng không gửi", chay("bao_diem", 1, "Theo nhom khach"), "bỏ")
	la("khách lẻ như cũ", [chay(m, 0) for m in ("sau_mua", "bao_diem", "sinh_nhat")], ["đi tiếp"] * 3)


@ca("v1287 mọi chữ của trang thành viên có trong sổ nhãn, đúng chữ mặc định, trình biên tập nhận sửa câu báo khách sỉ (Codex PR 1329)")
def _nhan_trang():
	goc = Path(__file__).resolve().parents[2]
	so = json.loads((goc / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	js = (goc / "public/web_order/thanh-vien.js").read_text(encoding="utf-8")
	nhan = [(k, a or b) for _, k, a, b in re.findall(r"""\b(?:C|chuWeb)\(\s*(['"])(\w+)\1\s*,\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""", js)]
	dung("đọc được các nhãn của trang", len(nhan) > 200)
	la("khoá thiếu hay lệch chữ", [k for k, md in nhan if (so.get(k) or {}).get("mac_dinh") != md], [])
	noi_dung_web._chuan_hoa_nhan({"tv1287_ly_khach_si": "Câu mới"})  # khoá lạ thì hàm ném lỗi, ca đỏ
