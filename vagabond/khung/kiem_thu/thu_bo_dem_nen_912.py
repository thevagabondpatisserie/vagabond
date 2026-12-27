# -*- coding: utf-8 -*-
"""v912 (nhân viên 18/12/2026 "app load chậm, thêm món hay bấm nút 15-20 giây").

Nhật ký lời gọi trên Frappe Cloud 18/12 17:00-22:30: tab In store của trang đặt bánh
(kiem_kho.con_tren_quay_web) tính lại NGAY TRONG request khách 94 lượt, 2-20 giây mỗi
lượt, có lúc hai lượt cùng tính. Mỗi lượt giữ chỗ một luồng web của máy chủ, thao tác của
nhân viên phải xếp hàng chờ.

Ca chạy hàm thật của bo_dem_web với Redis giả (cùng lớp giả của ca v693):
- bản cũ, giành được khoá: trả bản cũ NGAY, xếp đúng một việc nền, không tính trong request,
  khoá giữ (hạn GIAY_KHOA_NEN) tới khi việc nền xong;
- 20 request trong lúc việc nền chưa xong: đều nhận bản cũ, không xếp thêm việc;
- việc nền tính, ghi bản mới, nhả khoá; request sau nhận bản mới;
- việc nền lỗi vẫn nhả khoá, bản cũ giữ nguyên;
- xếp việc nền lỗi: request tự tính như trước v912 và nhả khoá;
- chưa có bản nào (đầu ngày): tính trong request như cũ, không xếp việc;
- tên hàm ngoài bảng NEN: tính trong request như cũ;
- bảng NEN trỏ đúng hàm tính thật;
- Pancake lỗi hay quá giờ: nhớ "chưa có" 10 phút, lượt sau không hỏi lại."""

import json
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_bo_dem_web_693 import _Moc, _Redis

NGAY = "2026-12-18"


class _Frappe:
	"""frappe giả: có request, cache, enqueue và get_attr."""

	def __init__(self, redis, co_request=True, enqueue_loi=False, ham=None):
		self.local = types.SimpleNamespace()
		if co_request:
			self.local.request = object()
		self._redis, self.xep, self._loi, self._ham = redis, [], enqueue_loi, ham or {}

	def cache(self):
		return self._redis

	def enqueue(self, duong, **kw):
		if self._loi:
			raise RuntimeError("redis queue")
		self.xep.append((duong, kw))

	def get_attr(self, duong):
		return self._ham[duong]


def _goi(bd, fr, moc, tinh, ten="con_tren_quay_web"):
	with um.patch.object(bd, "frappe", fr), um.patch("frappe.utils.nowdate", lambda: NGAY, create=True):
		return bd.qua_bo_dem(ten, tinh, bay=moc.bay, ngu=moc.ngu)


def _dem():
	d = []

	def tinh():
		d.append(1)
		return {"lan": len(d)}
	return d, tinh


def _co_ban_cu(bd, r, m, ten="con_tren_quay_web"):
	k = bd.khoa_dem(ten, NGAY)
	r.kho[k] = {"luc": m.t - 60, "gt": {"lan": "cu"}}
	return k


@ca("v912 bộ đệm: bản cũ thì trả ngay và xếp một việc nền, request không tự tính")
def _tra_cu_xep_nen():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	k = _co_ban_cu(bd, r, m)
	fr = _Frappe(r)
	d, tinh = _dem()
	la("trả bản cũ", _goi(bd, fr, m, tinh), {"lan": "cu"})
	la("không tính trong request", len(d), 0)
	la("xếp đúng một việc nền", fr.xep, [("vagabond.bo_dem_web.tinh_nen",
		{"queue": "short", "timeout": bd.GIAY_KHOA_NEN, "ten": "con_tren_quay_web", "khoa": k})])
	la("khoá còn giữ cho việc nền", r.khoa_giu, {r.make_key(k + ":dang_tinh")})
	ra = [_goi(bd, fr, m, tinh) for _ in range(20)]
	la("20 request trong lúc chờ: đều bản cũ", ra, [{"lan": "cu"}] * 20)
	la("không xếp thêm việc", len(fr.xep), 1)
	la("vẫn không tính trong request", len(d), 0)


@ca("v912 bộ đệm: khoá giữ cho việc nền đặt hạn dài hơn thời gian tính (120 giây), lượt tính đầu ngày cũng vậy (v913)")
def _han_khoa():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	_co_ban_cu(bd, r, m)
	han = []
	goc = r.set

	def set_ghi(ten, v, nx=False, ex=None):
		han.append(ex)
		return goc(ten, v, nx=nx, ex=ex)
	r.set = set_ghi
	_goi(bd, _Frappe(r), m, _dem()[1])
	la("khoá cho việc nền", han, [bd.GIAY_KHOA_NEN])
	dung("hạn khoá nền dài hơn lượt tính chậm nhất đã đo (20 giây)", bd.GIAY_KHOA_NEN >= 60)
	r2, m2 = _Redis(), _Moc()
	han.clear()
	goc2 = r2.set

	def set_ghi2(ten, v, nx=False, ex=None):
		han.append(ex)
		return goc2(ten, v, nx=nx, ex=ex)
	r2.set = set_ghi2
	_goi(bd, _Frappe(r2), m2, _dem()[1])
	# v913: lượt tính đầu ngày của In store có thể 20-35 giây, khoá 15 giây hết giữa chừng
	# làm request khác tính chồng; nay dùng chung hạn GIAY_KHOA_NEN (ca v913 kiểm hàm khác vẫn 15 giây).
	la("đầu ngày tính trong request: hạn khoá dài", han, [bd.GIAY_KHOA_NEN])


@ca("v912 việc nền: tính, ghi bản mới, nhả khoá; request sau nhận bản mới")
def _viec_nen_ghi():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	k = _co_ban_cu(bd, r, m)
	d, tinh = _dem()
	fr = _Frappe(r, co_request=False, ham={bd.NEN["con_tren_quay_web"]: tinh})
	_goi(bd, _Frappe(r), m, lambda: {"khong": "duoc goi"})
	with um.patch.object(bd, "frappe", fr):
		bd.tinh_nen("con_tren_quay_web", k, bay=m.bay)
	la("việc nền tính đúng một lần", len(d), 1)
	la("ghi bản mới kèm giờ", r.kho[k], {"luc": m.t, "gt": {"lan": 1}})
	la("nhả khoá", r.khoa_giu, set())
	fr2 = _Frappe(r)
	la("request sau: bản mới", _goi(bd, fr2, m, lambda: {"khong": "duoc goi"}), {"lan": 1})
	la("không xếp việc khi bản còn tươi", fr2.xep, [])


@ca("v912 việc nền lỗi: nhả khoá, giữ bản cũ, lượt sau xếp lại được")
def _viec_nen_loi():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	k = _co_ban_cu(bd, r, m)
	_goi(bd, _Frappe(r), m, _dem()[1])

	def hong():
		raise RuntimeError("pancake")
	with um.patch.object(bd, "frappe", _Frappe(r, co_request=False, ham={bd.NEN["con_tren_quay_web"]: hong})):
		bd.tinh_nen("con_tren_quay_web", k, bay=m.bay)
	la("nhả khoá", r.khoa_giu, set())
	la("bản cũ giữ nguyên", r.kho[k]["gt"], {"lan": "cu"})
	fr = _Frappe(r)
	_goi(bd, fr, m, _dem()[1])
	la("lượt sau xếp lại", len(fr.xep), 1)


@ca("v912 xếp việc nền lỗi, đầu ngày chưa có bản, hay hàm ngoài bảng: tính trong request như trước")
def _tinh_tai_cho():
	from vagabond import bo_dem_web as bd
	r, m = _Redis(), _Moc()
	_co_ban_cu(bd, r, m)
	d, tinh = _dem()
	la("xếp lỗi: tự tính", _goi(bd, _Frappe(r, enqueue_loi=True), m, tinh), {"lan": 1})
	la("xếp lỗi: nhả khoá", r.khoa_giu, set())
	r2, m2 = _Redis(), _Moc()
	fr2 = _Frappe(r2)
	d2, tinh2 = _dem()
	la("đầu ngày: tính trong request", _goi(bd, fr2, m2, tinh2), {"lan": 1})
	la("đầu ngày: không xếp việc", fr2.xep, [])
	r3, m3 = _Redis(), _Moc()
	_co_ban_cu(bd, r3, m3, ten="ham_khac")
	fr3 = _Frappe(r3)
	d3, tinh3 = _dem()
	la("hàm ngoài bảng: tính trong request", _goi(bd, fr3, m3, tinh3, ten="ham_khac"), {"lan": 1})
	la("hàm ngoài bảng: không xếp việc", fr3.xep, [])


@ca("v912 bảng NEN trỏ đúng hàm tính thật của hai hàm trang khách")
def _bang_nen():
	import importlib
	from vagabond import bo_dem_web as bd, kiem_banh as kb, kiem_kho as kk
	la("đúng hai hàm", sorted(bd.NEN), ["co_the_ban_hom_nay", "con_tren_quay_web"])
	for ten, duong in bd.NEN.items():
		mod, ham = duong.rsplit(".", 1)
		dung("%s có thật" % duong, callable(getattr(importlib.import_module(mod), ham, None)))
	la("tại quầy", bd.NEN["con_tren_quay_web"], "vagabond.kiem_kho." + kk._con_tren_quay_web_tinh.__name__)
	la("có sẵn hôm nay", bd.NEN["co_the_ban_hom_nay"], "vagabond.kiem_banh." + kb._co_the_ban_hom_nay_tinh.__name__)


@ca("v912 Pancake lỗi hay quá giờ: nhớ 'chưa có' 10 phút, lượt sau không hỏi lại")
def _pancake_nho_loi():
	from vagabond import kiem_banh as kb
	kho, hoi = {}, []

	class _Mang:
		def get(self, *a, **kw):
			hoi.append(kw.get("timeout"))
			raise TimeoutError("pancake qua gio")

	def cs(k, v, ttl):
		kho[k] = (v, ttl)
	c = types.SimpleNamespace(pancake_shop_id="SHOP-GIA")
	with um.patch.object(kb, "_mang", lambda: _Mang()), um.patch.object(kb, "cache_get", lambda k: kho.get(k, (None,))[0]), \
			um.patch.object(kb, "_ghi_nho_sp", lambda ma, v, ttl, duoc: cs("vgb:sp:" + ma, json.dumps(v), ttl)):
		la("lần đầu: rỗng", kb._sp_pancake(c, "KHOA-GIA", "BANH001"), {"anhs": [], "mo_ta": ""})
		la("nhớ 10 phút", kho["vgb:sp:BANH001"][1], kb.CACHE_SP_LOI_GIAY)
		dung("hạn nhớ lỗi ngắn hơn hạn nhớ ảnh thật", kb.CACHE_SP_LOI_GIAY < kb.CACHE_SP_GIAY)
		la("lần sau: vẫn rỗng", kb._sp_pancake(c, "KHOA-GIA", "BANH001")["anhs"], [])
		la("chỉ hỏi Pancake một lần", len(hoi), 1)
		la("bản nhớ đọc được", json.loads(kho["vgb:sp:BANH001"][0]), {"anhs": [], "mo_ta": ""})


@ca("v912 bảng Chọn món Tính tiền: bấm món chỉ vẽ lại dòng đó, lần chọn đổi số dòng khác (combo, KMCB) vẽ lại cả bảng; hộp quét nút đóng một lần mỗi lượt vẽ (chạy posSheetMon, hopGan thật)")
def _chon_mon_node():
	"""Bẫy: mỗi lần bấm món vẽ lại cả danh sách hàng trăm món, và bộ theo dõi hộp quét cả hộp cho TỪNG dòng
	thêm vào (bình phương số dòng). Mã cũ: 0 dòng giữ nguyên, quét 30 lần (hanh_vi/chon_mon_912.js)."""
	import subprocess
	from pathlib import Path
	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/chon_mon_912.js"], cwd=goc, capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("bấm một món: 29 dòng khác giữ nguyên, dòng bấm vẽ mới, số 1, đúng thứ tự",
		k["mot_mon"], {"so_dong": 30, "dong_khac_giu": 29, "dong_bam_moi": 1, "dong_bam_ma": "3", "dong_bam_so": "1", "thu_tu": 1})
	la("bấm lần hai: số 2, dòng khác giữ", k["lan_hai"], {"so": "2", "dong_khac_giu": 29})
	la("combo: vẽ lại cả bảng, món thành phần hiện số", k["combo"], {"ve_lai_ca_bang": 1, "so_thanh_phan": "1"})
	la("combo qua mã hàng KMCB (Codex #872): vẽ lại cả bảng, món thành phần hiện số", k["kmcb"], {"ve_lai_ca_bang": 1, "so_thanh_phan": "1"})
	la("gõ tìm 30 dòng: quét nút đóng một lần", k["quet_nut_dong"], {"lan": 1, "so_dong": 30})
