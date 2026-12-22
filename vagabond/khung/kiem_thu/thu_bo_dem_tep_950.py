# -*- coding: utf-8 -*-
"""v950 (Request Logs Frappe Cloud 22/12/2026 07:00-14:05 VN, sau v913).

Quản lý D1 báo "2 chi nhánh lúc chọn món cho khách, app vẫn còn bị chậm". Nhật ký lời
gọi: tab In store (kiem_kho.con_tren_quay_web) vẫn tính trong request 135 lượt, tổng
2.176 giây, lượt dài nhất 63 giây, cứ khoảng 8 phút một đợt: bản trên Redis mất (dù
hạn 3 giờ), lượt kế tiếp tính 15 giây, các lượt sau chờ 12 giây rồi tính chồng.

Ca chạy hàm thật của bo_dem_web với Redis giả của ca v693 và thư mục site tạm:
- Redis mất bản, tệp dự phòng cùng ngày còn: trả bản tệp ngay, xếp đúng một việc nền,
  không tính trong request;
- tệp còn tươi (dưới 30 giây): trả luôn, không xếp việc;
- request khác đang giữ khoá: trả bản tệp ngay, không chờ;
- Redis lỗi hẳn: trả bản tệp, không tính; không có tệp thì tính như cũ;
- tệp hỏng: bỏ qua, tính như cũ;
- ghi bộ đệm (trong request hay việc nền) ghi cả tệp, chỉ cho hàm có việc nền, xoá tệp
  ngày cũ của cùng hàm, không đụng tệp hàm khác;
- tệp ghi bằng bộ đổi kiểu JSON của Frappe (Decimal ra số như khách vẫn nhận)."""

import decimal
import json
import os
import sys
import tempfile
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_bo_dem_nen_912 import NGAY, _dem, _Frappe as _Frappe912
from vagabond.khung.kiem_thu.thu_bo_dem_web_693 import _Moc, _Redis

TEN = "con_tren_quay_web"


class _Frappe(_Frappe912):
	def __init__(self, redis, goc, **kw):
		super().__init__(redis, **kw)
		self._goc = goc

	def get_site_path(self, *phan):
		return os.path.join(self._goc, *phan)


class _RedisNo(_Redis):
	"""Redis ném lỗi khi đọc (kiểu trước v16 hay lỗi khác ngoài ConnectionError)."""

	def get_value(self, k, expires=False):
		raise ConnectionError("redis")


def _goi(bd, fr, moc, tinh, ten=TEN):
	with um.patch.object(bd, "frappe", fr), um.patch("frappe.utils.nowdate", lambda: NGAY, create=True):
		return bd.qua_bo_dem(ten, tinh, bay=moc.bay, ngu=moc.ngu)


def _dat_tep(bd, goc, ten, ngay, goi):
	duong = os.path.join(goc, "private", bd.THU_MUC_TEP, bd.ten_tep(bd.khoa_dem(ten, ngay)))
	os.makedirs(os.path.dirname(duong), exist_ok=True)
	with open(duong, "w", encoding="utf-8") as f:
		f.write(goi if isinstance(goi, str) else json.dumps(goi))
	return duong


@ca("v950 bộ đệm: Redis mất bản, tệp dự phòng cùng ngày còn: trả tệp ngay, việc nền tính, không tính trong request")
def _redis_mat_ban():
	from vagabond import bo_dem_web as bd
	with tempfile.TemporaryDirectory() as goc:
		r, m = _Redis(), _Moc()
		_dat_tep(bd, goc, TEN, NGAY, {"luc": m.t - 120, "gt": {"lan": "tep"}})
		fr = _Frappe(r, goc)
		d, tinh = _dem()
		la("trả bản tệp", _goi(bd, fr, m, tinh), {"lan": "tep"})
		la("không tính trong request", len(d), 0)
		la("xếp một việc nền", len(fr.xep), 1)
		la("không chờ", m.ngu_tong, 0.0)
		_dat_tep(bd, goc, TEN, NGAY, {"luc": m.t - 5, "gt": {"lan": "tuoi"}})
		r2 = _Redis()
		fr2 = _Frappe(r2, goc)
		la("tệp còn tươi: trả luôn", _goi(bd, fr2, m, tinh), {"lan": "tuoi"})
		la("tệp tươi: không xếp việc", fr2.xep, [])
		la("tệp tươi: không tính", len(d), 0)


@ca("v950 bộ đệm: request khác đang giữ khoá mà Redis mất bản: trả bản tệp ngay, không chờ không tính")
def _khoa_dang_giu():
	from vagabond import bo_dem_web as bd
	with tempfile.TemporaryDirectory() as goc:
		r, m = _Redis(), _Moc()
		k = bd.khoa_dem(TEN, NGAY)
		r.khoa_giu.add(r.make_key(k + ":dang_tinh"))
		_dat_tep(bd, goc, TEN, NGAY, {"luc": m.t - 300, "gt": {"lan": "tep"}})
		d, tinh = _dem()
		la("trả bản tệp", _goi(bd, _Frappe(r, goc), m, tinh), {"lan": "tep"})
		la("không chờ", m.ngu_tong, 0.0)
		la("không tính", len(d), 0)


@ca("v950 bộ đệm: Redis lỗi hẳn trả bản tệp; không có tệp hay tệp hỏng thì tính như cũ")
def _redis_loi_va_tep_hong():
	from vagabond import bo_dem_web as bd
	with tempfile.TemporaryDirectory() as goc:
		m = _Moc()
		_dat_tep(bd, goc, TEN, NGAY, {"luc": m.t - 600, "gt": {"lan": "tep"}})
		d, tinh = _dem()
		la("Redis lỗi: trả bản tệp", _goi(bd, _Frappe(_Redis(mat=True), goc), m, tinh), {"lan": "tep"})
		la("Redis lỗi: không tính", len(d), 0)
		fr_no = _Frappe(_RedisNo(), goc)
		la("Redis ném lỗi khi đọc: trả bản tệp", _goi(bd, fr_no, m, tinh), {"lan": "tep"})
		la("Redis ném lỗi: không tính, không xếp việc", (len(d), fr_no.xep), (0, []))
		la("Redis lỗi, hàm khác: vẫn tính", _goi(bd, _Frappe(_Redis(mat=True), goc), m, tinh, ten="x"), {"lan": 1})
	with tempfile.TemporaryDirectory() as goc:
		m = _Moc()
		d, tinh = _dem()
		la("Redis lỗi, chưa có tệp: tính", _goi(bd, _Frappe(_Redis(mat=True), goc), m, tinh), {"lan": 1})
		_dat_tep(bd, goc, TEN, NGAY, "{hong")
		with um.patch.object(bd, "frappe", _Frappe(_Redis(), goc)):
			la("tệp hỏng: đọc ra None", bd._doc_tep(bd.khoa_dem(TEN, NGAY)), None)
		_dat_tep(bd, goc, TEN, NGAY, {"luc": "x", "gt": 1})
		with um.patch.object(bd, "frappe", _Frappe(_Redis(), goc)):
			la("tệp sai dạng: đọc ra None", bd._doc_tep(bd.khoa_dem(TEN, NGAY)), None)
		r = _Redis()
		la("tệp hỏng: tính trong request", _goi(bd, _Frappe(r, goc), m, tinh), {"lan": 2})


@ca("v950 bộ đệm: ghi bộ đệm ghi cả tệp cho hàm có việc nền, xoá tệp ngày cũ cùng hàm, không đụng hàm khác")
def _ghi_tep():
	from vagabond import bo_dem_web as bd
	with tempfile.TemporaryDirectory() as goc:
		r, m = _Redis(), _Moc()
		cu = _dat_tep(bd, goc, TEN, "2026-12-17", {"luc": 1, "gt": {}})
		khac = _dat_tep(bd, goc, "co_the_ban_hom_nay", "2026-12-17", {"luc": 1, "gt": {}})
		fr = _Frappe(r, goc)
		d, tinh = _dem()
		_goi(bd, fr, m, tinh)
		k = bd.khoa_dem(TEN, NGAY)
		with um.patch.object(bd, "frappe", fr):
			la("tính trong request: tệp có bản mới", bd._doc_tep(k), {"luc": m.t, "gt": {"lan": 1}})
		dung("tệp ngày cũ cùng hàm đã xoá", not os.path.exists(cu))
		dung("tệp hàm khác giữ nguyên", os.path.exists(khac))
		dung("không để lại tệp tạm", not [t for t in os.listdir(os.path.dirname(cu)) if t.endswith(".tam")])
		m.t += 60
		fr2 = _Frappe(r, goc, ham={bd.NEN[TEN]: lambda: {"lan": "nen"}})
		with um.patch.object(bd, "frappe", fr2):
			bd.tinh_nen(TEN, k, bay=m.bay)
			la("việc nền: tệp có bản mới", bd._doc_tep(k), {"luc": m.t, "gt": {"lan": "nen"}})
		_goi(bd, _Frappe(_Redis(), goc), m, tinh, ten="x")
		dung("hàm ngoài bảng NEN không ghi tệp",
			not os.path.exists(os.path.join(goc, "private", bd.THU_MUC_TEP, bd.ten_tep(bd.khoa_dem("x", NGAY)))))


@ca("v950 bộ đệm: tệp ghi bằng bộ đổi kiểu JSON của Frappe (Decimal ra số)")
def _doi_kieu():
	from vagabond import bo_dem_web as bd
	phan = types.ModuleType("frappe.utils.response")

	def json_handler(o):
		if isinstance(o, decimal.Decimal):
			return float(o)
		raise TypeError(o)
	phan.json_handler = json_handler
	with tempfile.TemporaryDirectory() as goc, um.patch.dict(sys.modules, {"frappe.utils.response": phan}):
		r, m = _Redis(), _Moc()
		fr = _Frappe(r, goc)
		la("tính", _goi(bd, fr, m, lambda: {"con": decimal.Decimal("2.5")}), {"con": decimal.Decimal("2.5")})
		with um.patch.object(bd, "frappe", fr):
			la("tệp giữ số", bd._doc_tep(bd.khoa_dem(TEN, NGAY))["gt"], {"con": 2.5})
