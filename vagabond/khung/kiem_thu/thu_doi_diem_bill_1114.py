# -*- coding: utf-8 -*-
"""v1114 (quầy báo 27/12/2026): đổi điểm tích lũy trên bill Tạm tính, kể cả bill gọi
món qua QR, và danh sách bill Tạm tính trên màn Tính tiền.

Chạy HÀM THẬT của diem_otp (xin_ma, xac_nhan, go_luot_tru, hoan_diem_don, tinh_trang),
uu_dai_ban.ap_quay, tich_diem_ban.gan_quay; chỉ thay tầng Frappe bằng một sổ điểm trong
bộ nhớ có ghi lại câu lệnh khoá. Màn hình chạy ở hanh_vi/doi_diem_bill_1114.js. Sổ thật,
hoá đơn thật: kiem_that/thu_doi_diem_bill_1114.py.
"""

import ast
import contextlib
import json
import subprocess
import sys
import types
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import vagabond
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import diem_otp as o  # noqa: E402
from vagabond import goi_mon_ban  # noqa: E402
from vagabond import tich_diem_ban as t  # noqa: E402
from vagabond import uu_dai_ban as u  # noqa: E402
from vagabond.khung.kiem_thu.thu_uu_dai_ban_643 import _ban, _hd  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
KH, KH2, LE = "CUST-0001", "CUST-0002", "Khách lẻ Online"
LUC = datetime(2026, 12, 27, 19, 0, 0)


class _Loi(Exception):
	pass


def _nem(msg, *a, **k):
	raise _Loi(str(msg))


class _So:
	"""Sổ điểm, mã xác nhận và một hoá đơn trong bộ nhớ."""

	def __init__(self, si, du=None):
		self.si, self.otp, self.khoa = si, [], []
		self.but = [(k, d, "So du dau ky", None) for k, d in (du or {KH: 100000, KH2: 100000}).items()]

	def sql(self, cau, ts=None, **k):
		ts = ts if isinstance(ts, tuple) else (ts,)
		if "for update" in cau:
			self.khoa.append("khách" if "tabCustomer" in cau else ("sổ của đơn" if "hoa_don" in cau else "số dư"))
		if "tabCustomer" in cau:
			return [[ts[0]]]
		if "hoa_don" in cau:
			return [(k1, d) for k1, d, loai, hd in self.but if hd == ts[0] and loai in ts[1:]]
		return [[sum(d for k1, d, _l, _h in self.but if k1 == ts[0])]]

	def get_value(self, dt, n, f=None, as_dict=False, for_update=False, **k):
		if dt == o.SI:
			if for_update:
				self.khoa.append("hoá đơn")
			return _fr._dict({x: self.si.get(x) for x in f}) if isinstance(f, (list, tuple)) else self.si.get(f)
		return "" if f == "vgb_hang" else n

	def set_value(self, dt, n, f, v=None, **k):
		if dt == o.DT_OTP:
			next(x for x in self.otp if x["name"] == n)[f] = v

	def get_all(self, dt, filters=None, **k):
		if dt != o.DT_OTP:
			return []
		return [_fr._dict(x) for x in reversed(self.otp) if x["khach"] == filters["khach"] and x["hoa_don"] == filters["hoa_don"] and not x["da_dung"]][:1]

	def new_doc(self, dt):
		so = self

		class D(dict):
			name = ""

			def insert(self, **k):
				self.name = "OTP-%d" % (len(so.otp) + 1)
				so.otp.append(dict(self, name=self.name, da_dung=0, so_lan_sai=0))
		return D()

	def ghi(self, khach, diem, loai, hoa_don=None, ghi_chu=""):
		self.but.append((khach, float(diem), loai, hoa_don))

	def du(self, kh=KH):
		return sum(d for k, d, _l, _h in self.but if k == kh)


@contextlib.contextmanager
def _may(so):
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_quyen_ban = lambda: None
	bh._khach_le = lambda: LE
	bh._otp_la_sep = lambda: True
	bh._otp_kiem = lambda *a: "giám đốc"
	bh._dung_dong_mon = lambda r: dict(r)
	kh = types.ModuleType("vagabond.khach_hang")
	kh._ghi_so_diem = so.ghi
	kh.la_khach_gop = lambda ma: (ma or "").strip() in ("", LE)
	kh._lien_he = lambda k: {"sdt": "0909123412"}
	nk = types.ModuleType("vagabond.nhap_khach")
	va = [
		patch.dict(sys.modules, {"vagabond.ban_hang": bh, "vagabond.khach_hang": kh, "vagabond.nhap_khach": nk}),
		patch.object(vagabond, "ban_hang", bh, create=True), patch.object(vagabond, "khach_hang", kh, create=True),
		patch.object(vagabond, "nhap_khach", nk, create=True),
		patch.object(_fr, "throw", side_effect=_nem), patch.object(_fr, "get_doc", side_effect=lambda dt, *a, **k: so.si),
		patch.object(_fr, "get_all", side_effect=so.get_all), patch.object(_fr, "new_doc", side_effect=so.new_doc, create=True),
		patch.object(_fr, "log_error", lambda *a, **k: None, create=True), patch.object(_fr, "get_traceback", lambda: "", create=True),
		patch.object(_fr, "session", _fr._dict(user="thu.ngan@mau.vn"), create=True),
		patch.object(_fr.db, "sql", side_effect=so.sql, create=True), patch.object(_fr.db, "get_value", side_effect=so.get_value, create=True),
		patch.object(_fr.db, "set_value", side_effect=so.set_value, create=True), patch.object(_fr.db, "commit", lambda: None, create=True),
		patch.object(_fr.db, "count", lambda *a, **k: 0, create=True), patch.object(_fr.db, "exists", lambda *a, **k: True, create=True),
		patch.object(o, "_cd", return_value={"quy_doi": 1.0, "tran_pt": 50.0, "otp_giay": 180, "bill_toi_thieu": 10000.0, "gia_lap": 1}),
		patch.object(o, "now_datetime", return_value=LUC), patch.object(o, "_sinh_ma", return_value="246810"),
		patch.object(o, "_bam", side_effect=lambda x: "bam" + str(x)), patch.object(o, "_gui_zns", return_value=(True, "", True))
	]
	with contextlib.ExitStack() as chong:
		for v in va:
			chong.enter_context(v)
		yield bh


def _bill(**k):
	d = dict(customer=KH, vgb_khach_no="", custom_hddt_so="")
	d.update(k)
	return _hd(**d)


def _tru(so, diem):
	o.xin_ma(so.si.name, diem, tu_bill=1)
	return o.xac_nhan(so.si.name, "246810", tu_bill=1)


@ca("v1114 điểm đang trừ của một đơn: bù phần đã hoàn, tách theo từng khách")
def _thuan():
	la("chưa có bút", o.diem_dang_tru([]), (0.0, ""))
	la("đang trừ", o.diem_dang_tru([(KH, -30000)]), (30000.0, KH))
	la("đã hoàn hết", o.diem_dang_tru([(KH, -30000), (KH, 30000)]), (0.0, ""))
	la("trừ, hoàn, trừ lại số khác", o.diem_dang_tru([(KH, -30000), (KH, 30000), (KH, -20000)]), (20000.0, KH))
	la("đổi khách: chỉ khách đang bị trừ", o.diem_dang_tru([(KH, -30000), (KH, 30000), (KH2, -15000)]), (15000.0, KH2))
	la("trần 50% và mức bill tối thiểu", [o.diem_qua_tran(100000, 50000, 50, 10000), o.diem_qua_tran(100000, 50002, 50, 10000),
		o.diem_qua_tran(15000, 6000, 50, 10000), o.diem_qua_tran(0, 0, 50, 10000)], [False, True, True, False])


@ca("v1114 bill QR Tạm tính: trừ điểm đúng tiền, giữ giảm tay; khoá hoá đơn, khách, sổ theo thứ tự rồi mới đọc")
def _tru_diem():
	so = _So(_bill(discount_amount=5000))
	with _may(so):
		tt = o.tinh_trang(so.si.name)
		la("đọc điểm", (tt["dung_duoc"], tt["so_du"], tt["toi_da"]), (1, 100000.0, 90000))
		o.xin_ma(so.si.name, 40000, tu_bill=1)
		la("xin mã chưa trừ gì", (so.du(), so.si.grand_total), (100000, 180000.0))
		so.khoa.clear()
		kq = o.xac_nhan(so.si.name, "246810", tu_bill=1)
	la("trừ", (kq["so_diem"], kq["so_tien"], so.du(), so.si.vgb_giam_diem, so.si.discount_amount, so.si.grand_total),
		(40000, 40000.0, 60000, 40000.0, 45000.0, 140000.0))
	la("thứ tự khoá", so.khoa[:4], ["hoá đơn", "khách", "số dư", "sổ của đơn"])
	with _may(so):
		nem("không trừ lần hai", lambda: o.xin_ma(so.si.name, 1000, tu_bill=1), _Loi)


@ca("v1114 bỏ dùng điểm: trả đủ, bill về giá cũ, bấm lại không trả lần hai; trừ lại được số khác và huỷ bill thì hoàn đúng lượt sau")
def _go():
	so = _So(_bill())
	with _may(so):
		_tru(so, 40000)
		la("trả lại", o.go_luot_tru(so.si.name, tu_bill=1)["da_hoan"], 40000)
		la("về như cũ", (so.du(), so.si.vgb_giam_diem, so.si.grand_total), (100000, 0.0, 185000.0))
		nem("bấm lần hai", lambda: o.go_luot_tru(so.si.name, tu_bill=1), _Loi)
		la("không trả hai lần", so.du(), 100000)
		la("trừ lại được", o.tinh_trang(so.si.name)["dung_duoc"], 1)
		_tru(so, 25000)
		la("lượt hai", (so.du(), so.si.vgb_giam_diem), (75000, 25000.0))
		la("huỷ bill hoàn đúng 25.000", (o.hoan_diem_don(so.si.name, "huỷ"), so.du()), (25000, 100000))
		la("huỷ lại không hoàn thêm", (o.hoan_diem_don(so.si.name, "huỷ"), so.du()), (0, 100000))


@ca("v1114 bỏ dùng điểm mà bill không gỡ được phần giảm thì báo lỗi, không để vừa trả điểm vừa giảm tiền")
def _go_hong():
	so = _So(_bill())
	with _may(so):
		_tru(so, 40000)
		with patch.object(o, "dat_giam_diem", side_effect=RuntimeError("lưu hỏng")):
			nem("báo lỗi để máy chủ lùi cả lượt", lambda: o.go_luot_tru(so.si.name, tu_bill=1), _Loi)


@ca("v1114 bill đã chốt, đã huỷ, đã ghi sổ: màn bill không xin mã, không trừ, không bỏ được; đơn Sales không qua Tạm tính vẫn trừ được")
def _chot_roi():
	for x in (dict(vgb_tam_tinh=0), dict(vgb_huy=1), dict(docstatus=1)):
		so = _So(_bill(**x))
		with _may(so):
			nem("xin mã %r" % x, lambda: o.xin_ma(so.si.name, 1000, tu_bill=1), _Loi)
		la("không đổi %r" % x, (so.du(), so.si.luu), (100000, 0))
	so = _So(_bill())
	with _may(so):
		o.xin_ma(so.si.name, 40000, tu_bill=1)
		so.si.vgb_tam_tinh = 0
		nem("máy khác chốt giữa chừng", lambda: o.xac_nhan(so.si.name, "246810", tu_bill=1), _Loi)
		la("chưa trừ", (so.du(), so.si.grand_total), (100000, 185000.0))
		so.si.vgb_tam_tinh = 1
		o.xac_nhan(so.si.name, "246810", tu_bill=1)
		so.si.vgb_tam_tinh = 0
		nem("chốt rồi không bỏ được", lambda: o.go_luot_tru(so.si.name, tu_bill=1), _Loi)
		la("giữ nguyên", (so.du(), so.si.grand_total), (60000, 145000.0))
	so = _So(_bill(vgb_tam_tinh=0))
	with _may(so):
		o.xin_ma(so.si.name, 40000)
		la("đơn Sales", o.xac_nhan(so.si.name, "246810")["so_diem"], 40000)


@ca("v1114 đang dùng điểm mà đổi hay gỡ khách: không chặn, máy trả đủ điểm cho khách cũ, bill hết giảm từ điểm, giữ giảm tay; mã sau gửi đúng khách mới")
def _doi_khach():
	so = _So(_bill(vgb_khach_no=KH))
	with _may(so):
		_tru(so, 40000)
		la("gắn lại đúng khách đó", (t.gan_quay(so.si.name, khach=KH)["tra_diem"], so.du()), (0, 60000))
		la("đổi khách", t.gan_quay(so.si.name, khach=KH2)["tra_diem"], 40000)
		la("trả đủ, hết giảm", (so.du(), so.si.customer, so.si.vgb_giam_diem, so.si.grand_total), (100000, KH2, 0.0, 185000.0))
		la("ô khách ăn điểm theo khách mới", o._khach_cua_don(so.si), KH2)
		_tru(so, 10000)
		la("trừ của khách mới", (so.du(KH), so.du(KH2)), (100000, 90000))
		la("gỡ khách", (t.gan_quay(so.si.name)["tra_diem"], so.du(KH2), so.si.grand_total), (10000, 100000, 185000.0))
	so = _So(_bill(vgb_khach_no=KH))
	with _may(so):
		_tru(so, 40000)
		so.si.customer = KH2
		la("gắn về đúng khách đang bị trừ thì không trả", (t.gan_quay(so.si.name, khach=KH)["tra_diem"], so.du(), so.si.vgb_giam_diem), (0, 60000, 40000.0))
	so = _So(_bill(discount_amount=5000))
	with _may(so):
		_tru(so, 40000)
		t.gan_quay(so.si.name, khach=KH2)
		la("giữ giảm tay", (so.si.discount_amount, so.si.vgb_giam_diem), (5000.0, 0.0))
	so = _So(_bill())
	with _may(so):
		_tru(so, 40000)
		with patch.object(sys.modules["vagabond.khach_hang"], "_ghi_so_diem", side_effect=RuntimeError("sổ hỏng")):
			nem("trả điểm hỏng thì lùi cả lượt", lambda: t.gan_quay(so.si.name, khach=KH2), RuntimeError)
		la("bill chưa đổi", (so.si.customer, so.si.vgb_giam_diem, so.du()), (KH, 40000.0, 60000))


@contextlib.contextmanager
def _tai_ban(so, phien=("0909123412", KH), link=True, mo=True):
	"""Trang gọi món của khách: link bàn, phiên đăng nhập, hoá đơn bàn thay bằng bản giả;
	dung_diem, bo_diem, diem_cho_khach chạy thật trên sổ điểm trong bộ nhớ."""
	g = types.ModuleType("vagabond.goi_mon_ban")
	g._kiem_link = lambda d, b, k: ({"ma": "TCV"}, 5) if link else (None, None)
	nguoi = []

	@contextlib.contextmanager
	def quyen():
		nguoi.append("hệ thống")
		yield
	with _may(so), patch.dict(sys.modules, {"vagabond.goi_mon_ban": g}), patch.object(vagabond, "goi_mon_ban", g, create=True), \
			patch.object(u, "_phien", return_value=phien), patch.object(u, "_luu_bang_quyen_he_thong", quyen), \
			patch.object(u, "_hoa_don_ban", side_effect=lambda d, n, khoa=False: (so.khoa.append("hoá đơn") if khoa else None) or (so.si if mo else None)):
		yield nguoi


@ca("v1114 khách tự dùng điểm tại bàn: một lần bấm trừ tối đa 50% hoá đơn, không hỏi mã; bấm lại không trừ thêm; Bỏ trả đủ; khoá hoá đơn, khách rồi mới đọc sổ")
def _khach_tu_dung():
	so = _So(_bill())
	with _tai_ban(so):
		la("xem trước", t.diem_cho_khach(so.si, KH), {"so_du": 100000, "toi_da": 92500, "da_tru": 0, "tien": 92500, "ly_do": ""})
		so.khoa.clear()
		r = t.dung_diem("TCV", 5, "k")
		la("trừ", (r["ok"], r["tong"], so.du(), so.si.vgb_giam_diem, r["diem"]["da_tru"]), (1, 92500, 7500, 92500.0, 92500))
		la("thứ tự khoá", so.khoa[:4], ["hoá đơn", "khách", "số dư", "sổ của đơn"])
		la("bấm lại", (t.dung_diem("TCV", 5, "k")["ok"], so.du()), (0, 7500))
		la("quầy thấy đang dùng, không trừ thêm được", o.tinh_trang(so.si.name)["da_tru"], 92500)
		b = t.bo_diem("TCV", 5, "k")
		la("bỏ", (b["ok"], b["tong"], so.du(), so.si.vgb_giam_diem), (1, 185000, 100000, 0.0))
		t.bo_diem("TCV", 5, "k")
		la("bỏ lần hai không trả thêm", so.du(), 100000)
		la("dùng lại được", (t.dung_diem("TCV", 5, "k")["ok"], so.du()), (1, 7500))


@ca("v1114 khách tự dùng điểm: link sai, chưa đăng nhập, bàn chưa có hoá đơn, hoá đơn của số khác hay chưa gắn số, hạng không dùng điểm, không có điểm thì không trừ gì")
def _khach_khong_duoc():
	for ten, bill, k in (
		("link sai", {}, dict(link=False)), ("chưa đăng nhập", {}, dict(phien=(None, None))), ("bàn hết hoá đơn mở", {}, dict(mo=False)),
		("số khác", {}, dict(phien=("0909123499", KH2))), ("chưa gắn số", dict(customer=LE), {}), ("số chưa có hồ sơ", {}, dict(phien=("0909123412", None))),
		("ô khách ăn điểm là người khác", dict(vgb_khach_no=KH2), {})):
		so = _So(_bill(**bill))
		with _tai_ban(so, **k):
			a, b = t.dung_diem("TCV", 5, "k"), t.bo_diem("TCV", 5, "k")
		la(ten, (a["ok"], b["ok"], so.du(KH), so.du(KH2), so.si.luu, bool(a["cau"])), (0, 0, 100000, 100000, 0, True))
	so = _So(_bill(), {KH: 0, KH2: 0})
	with _tai_ban(so):
		la("không có điểm", (t.dung_diem("TCV", 5, "k")["ok"], so.si.luu), (0, 0))
	so = _So(_bill())
	with _tai_ban(so), patch.object(_fr.db, "get_value", side_effect=lambda dt, n, f=None, **k: "OWNER" if f == "vgb_hang" else so.get_value(dt, n, f, **k)):
		la("hạng không dùng điểm", (t.dung_diem("TCV", 5, "k")["ok"], so.du()), (0, 100000))


@ca("v1114 số khác không bỏ được điểm người đang dùng; không gỡ được phần giảm thì lỗi, không trả điểm mà vẫn giảm tiền")
def _khach_bo():
	so = _So(_bill())
	with _tai_ban(so):
		t.dung_diem("TCV", 5, "k")
	with _tai_ban(so, phien=("0909123499", KH2)):
		la("số khác", (t.bo_diem("TCV", 5, "k")["ok"], so.du()), (0, 7500))
	with _tai_ban(so), patch.object(o, "dat_giam_diem", side_effect=RuntimeError("lưu hỏng")):
		nem("báo lỗi để lùi cả lượt", lambda: t.bo_diem("TCV", 5, "k"), _Loi)


@ca("v1114 bút trả điểm đã ghi mà tính lại số dư hỏng (Codex #1096): khách bấm Bỏ thì báo lỗi, KHÔNG chốt vào sổ; bill không dùng điểm thì Bỏ vẫn êm")
def _bo_dang_do():
	so = _So(_bill())
	with _tai_ban(so):
		t.dung_diem("TCV", 5, "k")

		def ghi_hong(*a, **k):
			so.ghi(*a, **k)
			raise RuntimeError("tính lại số dư hỏng")
		chot = []
		with patch.object(sys.modules["vagabond.khach_hang"], "_ghi_so_diem", ghi_hong), patch.object(_fr.db, "commit", lambda: chot.append(1)):
			nem("khách bỏ", lambda: t.bo_diem("TCV", 5, "k"), _Loi)
			la("không chốt", (chot, so.si.vgb_giam_diem), ([], 92500.0))
	so = _So(_bill())
	with _tai_ban(so):
		t.dung_diem("TCV", 5, "k")
		so.si.vgb_giam_diem = 0
		with patch.object(sys.modules["vagabond.khach_hang"], "_ghi_so_diem", side_effect=RuntimeError("chưa ghi được")):
			nem("bill hết giảm mà điểm chưa trả", lambda: t.bo_diem("TCV", 5, "k"), _Loi)
	so = _So(_bill())
	with _tai_ban(so):
		la("bill không dùng điểm", (t.bo_diem("TCV", 5, "k")["ok"], so.du()), (1, 100000))


@ca("v1114 áp khuyến mãi khi bill đang dùng điểm: luôn áp được; điểm vượt mức 50% thì máy hạ về đúng mức, trả phần dư")
def _ap_km():
	for diem, giu in ((40000, 40000), (90000, 83250)):
		so = _So(_bill())
		with _ban(so.si), _may(so), patch.object(t, "_la_gop", side_effect=lambda m: m == LE):
			_tru(so, diem)
			luu = so.si.luu
			with patch("vagabond.quyen_quay.muc", return_value="tu_do"):
				r = u.ap_quay(so.si.name, "ctkm", "CTKM-10")
		la("áp khi dùng %d điểm (%s)" % (diem, r.get("cau")), (r["ok"], so.si.luu - luu, r.get("tra_diem")), (1, 1, diem - giu))
		la("bill và sổ khớp nhau", (so.si.vgb_giam_diem, so.du(), so.si.discount_amount), (float(giu), 100000 - giu, 18500.0 + giu))


@ca("v1114 khuyến mãi lớn hơn phần tiền còn lại sau điểm (Codex #1096): khuyến mãi áp đủ trước, điểm nhường; ở quầy, lúc khách gọi thêm món, lúc chốt")
def _km_lon():
	def bill():
		so = _So(_bill())
		so.lon = patch.object(u, "_tinh", side_effect=lambda si, ud, **k: {"ap": [{"ma": "CTKM-10", "ten": "Giảm lớn", "loai": "giam", "giam": 150000}], "tong_giam": 150000})
		return so
	cho = (150000.0, 17500.0, 167500.0, 82500)

	def so_bill(so):
		return (so.si.get("vgb_giam_ud"), so.si.vgb_giam_diem, so.si.discount_amount, so.du())
	so = bill()
	with _ban(so.si), _may(so), so.lon, patch.object(t, "_la_gop", side_effect=lambda m: m == LE), patch("vagabond.quyen_quay.muc", return_value="tu_do"):
		_tru(so, 90000)
		r = u.ap_quay(so.si.name, "ctkm", "CTKM-10")
		la("quầy áp (%s)" % r.get("cau"), (r["ok"], r.get("giam"), r.get("tra_diem")), (1, 150000, 72500))
		la("bill nhận đủ khuyến mãi", so_bill(so), cho)
	so = bill()
	with _may(so), so.lon:
		_tru(so, 90000)
		so.si.vgb_ud_ban = json.dumps({"loai": "ctkm", "ma": "CTKM-10", "ten": "Giảm lớn", "giam": 0, "ly_do": "", "luc": "2026-12-27 19:00:00"})
		nem("chốt: ưu đãi đổi số thì lưu, dừng để báo khách", lambda: u.truoc_chot(so.si), _Loi)
		la("số lưu lại đã nhường điểm", so_bill(so), cho)
	# Khách gọi thêm món, quầy nhận: chạy _vao_phieu_tam thật, đối chiếu số đã lưu.
	so = bill()
	with _may(so), so.lon, patch.object(goi_mon_ban, "_phieu_tam_cua_ban", return_value=so.si.name):
		_tru(so, 90000)
		so.si.vgb_ud_ban = json.dumps({"loai": "ctkm", "ma": "CTKM-10", "ten": "Giảm lớn", "giam": 0, "ly_do": "", "luc": "2026-12-27 19:00:00"})
		luu = so.si.luu
		kq = goi_mon_ban._vao_phieu_tam({"name": "TQ-9", "diem": "TCV", "ban": 5, "ghi_chu": "",
			"mon": json.dumps([{"ma": "NUTR00021", "ten": "Trà", "sl": 1, "gia": 25000}])})
		la("vào phiếu có sẵn, lưu một lần", (kq, so.si.luu - luu), ((so.si.name, 1), 1))
		la("210.000 trừ khuyến mãi 150.000, điểm còn một nửa phần còn lại", so_bill(so), (150000.0, 30000.0, 180000.0, 70000))
		la("tổng đã lưu", so.si.grand_total, 30000.0)


@ca("v1114 đổi khách trên bill thì xoá liên hệ, địa chỉ của khách cũ (bench 27/12/2026: ERPNext chặn lưu 'Contact Person does not belong to')")
def _doi_lien_he():
	o_lh = ("contact_person", "contact_display", "contact_mobile", "contact_email", "customer_address", "address_display", "shipping_address_name", "shipping_address")
	so = _So(_bill(**{x: "của khách cũ" for x in o_lh}))
	with _may(so):
		t.gan_quay(so.si.name, khach=KH)
		la("không đổi khách thì giữ", {so.si.get(x) for x in o_lh}, {"của khách cũ"})
		t.gan_quay(so.si.name, khach=KH2)
	la("quầy đổi khách", (so.si.customer, {so.si.get(x) for x in o_lh}), (KH2, {None}))
	cay = ast.parse((GOC / "vagabond/ban_hang.py").read_text(encoding="utf-8"))
	for ten in ("luu_khach_no", "chot_mot_don"):
		than = ast.unparse(next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == ten))
		la(ten + " không tự đặt khách", ("si.customer =" in than, "doi_khach_tren_don(si" in than), (False, True))
	# v1326: đơn đặt trước đổi số điện thoại (31/12/2026, đơn kẹt cả buổi vì người liên hệ của khách cũ).
	ve = ast.parse((GOC / "vagabond/don_ve_erp.py").read_text(encoding="utf-8"))
	than = ast.unparse(next(n for n in ve.body if isinstance(n, ast.FunctionDef) and n.name == "_ghi"))
	la("đơn đặt trước đổi khách qua cùng hàm", ("'customer':" in than, "doi_khach_tren_don(so" in than), (False, True))


@ca("v1114 tỷ lệ đổi điểm thay giữa lúc bill còn mở (Codex #1096): hạ điểm theo tỷ lệ của lượt đã trừ, không theo cài đặt mới")
def _doi_ty_le():
	for ty_le in (0.5, 2.0):
		so = _So(_bill())
		with _may(so):
			_tru(so, 90000)
			cu = o.tien_truoc_diem(so.si)
			so.si["items"] = [dict(so.si["items"][0], qty=1, rate=100000)]
			with patch.object(o, "_cd", return_value=dict(o._cd(), quy_doi=ty_le)):
				la("tỷ lệ mới %s" % ty_le, (o.ha_diem_vua_muc(so.si, cu), so.si.vgb_giam_diem, so.du()), (40000, 50000.0, 50000))


@ca("v1114 sửa bill đang dùng điểm: bớt món làm điểm vượt mức thì máy hạ về đúng mức, trả phần dư; thêm món hay chỉ sửa ghi chú thì không đổi điểm")
def _bot_mon():
	so = _So(_bill())
	with _may(so):
		_tru(so, 90000)
		cu = o.tien_truoc_diem(so.si)
		la("tiền trước điểm", cu, 185000.0)
		la("không đổi món", o.ha_diem_vua_muc(so.si, cu), 0)
		with patch.object(o, "_cd", return_value=dict(o._cd(), tran_pt=10.0)):
			la("hạ mức sau khi đã dùng, chỉ sửa ghi chú: giữ điểm", (o.ha_diem_vua_muc(so.si, cu), so.du()), (0, 10000))
		so.si.append("items", {"item_code": "X", "qty": 1, "rate": 20000})
		la("thêm món", (o.ha_diem_vua_muc(so.si, cu), so.du()), (0, 10000))
		so.si["items"] = so.si["items"][:1]
		moi = o.tien_truoc_diem(so.si)
		tra = o.ha_diem_vua_muc(so.si, cu)
		la("bớt món", (tra > 0, so.si.vgb_giam_diem, so.du()), (True, float(int(moi / 2)), 100000 - int(moi / 2)))
		la("gọi lần hai không trả thêm", (o.ha_diem_vua_muc(so.si, cu), so.du()), (0, 100000 - int(moi / 2)))
		so.si["items"][0]["qty"], so.si["items"][0]["rate"] = 1, 9000
		o.ha_diem_vua_muc(so.si, cu)
		la("bill dưới mức tối thiểu: trả hết", (so.si.vgb_giam_diem, so.du()), (0.0, 100000))
	cay = ast.parse((GOC / "vagabond/ban_hang.py").read_text(encoding="utf-8"))
	for ten in ("pos_sua_don", "pos_chot"):
		than = ast.unparse(next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == ten))
		dung(ten + " xét trước khi lưu", "ha_diem_vua_muc" in than and than.index("ha_diem_vua_muc") < than.index("si.save("))


@ca("v1114 bill Tạm tính các ngày trước còn treo của đúng điểm bán: máy chủ trả kèm, chỉ khi xem hôm nay")
def _tam_cu():
	cay = ast.parse((GOC / "vagabond/ban_hang.py").read_text(encoding="utf-8"))
	from datetime import timedelta
	hoi = []
	gl = {"TAM_CU_NGAY": 14, "add_days": lambda d, n: d + timedelta(days=n), "gan_khach_vao_dong": lambda ds: ds,
		"frappe": types.SimpleNamespace(get_all=lambda dt, **k: hoi.append(k) or [{"name": "HD-CU"}])}
	n = next(x for x in cay.body if isinstance(x, ast.FunctionDef) and x.name == "_tam_tinh_ngay_truoc")
	exec(compile(ast.Module(body=[n], type_ignores=[]), "ban_hang.py", "exec"), gl)
	loc = {"vgb_quay": "TCV", "posting_date": "2026-12-27", "docstatus": ["<", 2]}
	la("trả về", gl["_tam_tinh_ngay_truoc"](loc, LUC.date()), [{"name": "HD-CU"}])
	la("lọc", hoi[0]["filters"], {"vgb_quay": "TCV", "posting_date": ["between", ["2026-12-13", "2026-12-26"]], "docstatus": 0,
		"vgb_tam_tinh": 1, "vgb_huy": 0})
	la("không cắt danh sách", hoi[0]["limit_page_length"], 0)
	la("bộ lọc gốc giữ nguyên", loc["posting_date"], "2026-12-27")


@ca("v1114 màn hình (node, mã nguồn thật): danh sách bill Tạm tính ở Tính tiền, khối Đổi điểm trên bill")
def _js():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/doi_diem_bill_1114.js"], cwd=GOC, capture_output=True, text=True, timeout=90)
	la("doi_diem_bill_1114.js\n" + r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
