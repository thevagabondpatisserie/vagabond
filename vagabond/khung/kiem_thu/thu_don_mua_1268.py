# -*- coding: utf-8 -*-
"""v1268: đơn bánh mùa hiện ở Kiểm bánh ngày (khối chỉ xem), số BTP âm không còn lộ ra ô Web nhận.

Chạy hàm THẬT _dong_bo_mot_lan và bang, chỉ thay tầng Frappe. Phần màn ở hanh_vi/kiem_banh_mua_1268.js, phần doctype
thật ở kiem_that/thu_don_mua_1268.py. Dữ liệu giả."""

import datetime
import json
import os
import shutil
import subprocess
from unittest.mock import patch

import frappe

from vagabond import btp, dat_banh
from vagabond import kiem_banh as kb
from vagabond import kiem_cuoi_ngay_thuan as t
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_cot_huy_kiem_banh import BangGia, CuaGia, _tao_dong

HANH_VI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi")


def _don(ma_don, tt, *mon):
	return {"id": ma_don, "status": tt, "bill_full_name": "Khách Thử", "items": [
		{"variation_info": {"display_id": m, "name": "Bánh " + m, "images": ["https://anh/" + m]}, "quantity": n} for m, n in mon]}


@ca("v1268 phép thuần don_mua: gom theo món, tách chờ chốt, cộng phiếu đặt tại quầy, bỏ đơn huỷ và món không phải bánh mùa, không mang tên khách")
def _thuan():
	ds = t.don_mua([_don("D2", 0, ("BASS00901", 1)), _don("D1", 1, ("BASS00901", 2), ("BASS00901", 1), ("BAWC00901", 5)),
		_don("D3", 6, ("BASS00901", 9)), _don("D4", 1, ("BASS00902", 0))],
		[{"ma": "bass00900", "sl": 2, "don": "SO-1"}, {"ma": "BASS00900", "sl": 0, "don": "SO-2"}], ("BASS",), {6, 7})
	la("hai món, xếp theo mã", [(m["ma"], m["so"], m["cho"], m["don"]) for m in ds],
		[("BASS00900", 2, 0, [["SO-1", 2, 0]]), ("BASS00901", 4, 1, [["D2", 1, 1], ["D1", 3, 0]])])
	la("tên và ảnh lấy từ đơn", (ds[1]["ten"], ds[1]["hinh"]), ("Bánh BASS00901", "https://anh/BASS00901"))
	dung("không có tên khách", "Khách Thử" not in json.dumps(ds, ensure_ascii=False))
	la("không có đơn", t.don_mua(None, None, ("BASS",), set()), [])
	la("ô hỏng thì rỗng", (t.doc_mua("x"), t.doc_mua(None), t.doc_mua('{"a":1}')), ([], [], []))


def _dong_bo(bang, dons, phieu=None, hong=False):
	ngay = str(bang.ngay)
	cua = CuaGia(**{"KB-" + ngay: bang})
	cua.btp = Doi({"dong": [], "cap_nhat_luc": None, "save": lambda *a, **k: None})
	from vagabond import giu_ton_web, pancake_nhip

	def doc_phieu(n=None):
		if hong:
			raise RuntimeError("csdl")
		return phieu or []
	nho = Doi({"get_value": lambda k: 1, "set_value": lambda *a, **k: None})
	with cua, patch.object(kb, "_keo_don", lambda c, k, kieu, d, c2: dons if kieu == "estimate_delivery_date" else []), \
			patch.object(kb, "cfg", lambda: Doi({"pancake_shop_id": "1"})), patch.object(kb, "key", lambda c, x: "k"), \
			patch.object(kb, "_dem_don_khac", lambda n, theo_doi=None: ({}, {})), patch.object(kb, "_con_nghi", lambda n: 0), \
			patch.object(kb, "_ghi_giu_cho", lambda doc, n: None), patch.object(kb, "_giu_cho_bay_gio", lambda n: {}), \
			patch.object(kb, "chuyen_lai_ton", lambda *a: None), patch.object(dat_banh, "dong_phieu_dat", doc_phieu), \
			patch.object(giu_ton_web, "khoa", lambda: None), patch.object(giu_ton_web, "da_dem", lambda *a: None), \
			patch.object(pancake_nhip, "ghi_ok", lambda: None), patch.object(frappe, "cache", lambda: nho, create=True), \
			patch.object(frappe, "get_all", lambda *a, **k: [], create=True), patch.object(frappe, "log_error", lambda *a, **k: None, create=True), \
			patch.object(frappe, "get_traceback", lambda: "tb", create=True), \
			patch.object(frappe.db, "get_value", lambda *a, **k: None, create=True), \
			patch.object(frappe.db, "set_value", lambda *a, **k: None, create=True), patch.object(frappe.db, "commit", lambda: None, create=True):
		kb._dong_bo_mot_lan(ngay)
		return kb.bang(ngay)


def _mai():
	return str(datetime.date.today() + datetime.timedelta(days=1))


@ca("v1268 đồng bộ: đơn bánh mùa hiện ở khối riêng, KHÔNG tự thành dòng và KHÔNG đổi Bán được; món đã có dòng thì ghi là đã có")
def _khong_dung_bang():
	b = BangGia(ngay=_mai(), dong=[_tao_dong(ma_hang="BAWC00901", sx=3), _tao_dong(ma_hang="BASS00902", sx=2)])
	m = _dong_bo(b, [_don("D1", 1, ("BASS00901", 2), ("BAWC00901", 1)), _don("D2", 0, ("BASS00902", 1))],
		[{"item_code": "BASS00901", "parent": "SO-1", "qty": 3, "delivered_qty": 1, "da_xuat_hd": 0}])
	la("vẫn hai dòng cũ", sorted(d.ma_hang for d in b.dong), ["BASS00902", "BAWC00901"])
	la("Bán được chỉ trừ đơn của chính dòng đó", {d["ma_hang"]: d["co_the_ban"] for d in m["dong"]}, {"BAWC00901": 2, "BASS00902": 1})
	la("khối bánh mùa", [(x["ma"], x["so"], x["cho"], x["co_dong"]) for x in m["don_mua"]], [("BASS00901", 4, 0, 0), ("BASS00902", 1, 1, 1)])


@ca("v1268 bảng đã chốt: đơn mùa tới sau vẫn hiện, các số lúc chốt giữ nguyên; đơn huỷ hết thì khối về rỗng")
def _da_chot():
	b = BangGia(ngay=_mai(), tinh_trang="Da chot", dong=[_tao_dong(ma_hang="BAWC00901", sx=3, da_dat=1)])
	m = _dong_bo(b, [_don("D1", 1, ("BASS00901", 2)), _don("D2", 1, ("BAWC00901", 1))])
	la("hiện đơn mùa", [(x["ma"], x["so"]) for x in m["don_mua"]], [("BASS00901", 2)])
	la("danh sách mới được lưu xuống bảng", b.so_lan_luu, 1)
	la("số lúc chốt", (b.dong[0].sx, b.dong[0].da_dat, len(b.dong)), (3, 1, 1))
	b.dong_bo_luc = None
	la("huỷ hết", _dong_bo(b, [_don("D1", 6, ("BASS00901", 2)), _don("D2", 1, ("BAWC00901", 1))])["don_mua"], [])


@ca("v1268 đọc phiếu đặt hỏng: giữ danh sách bánh mùa của lần trước, các cột của bảng vẫn cập nhật")
def _hong():
	b = BangGia(ngay=_mai(), dong=[_tao_dong(ma_hang="BAWC00901", sx=3)])
	_dong_bo(b, [_don("D1", 1, ("BASS00901", 2))])
	b.dong_bo_luc = None
	m = _dong_bo(b, [_don("D2", 1, ("BAWC00901", 1))], hong=True)
	la("giữ danh sách cũ", [(x["ma"], x["so"]) for x in m["don_mua"]], [("BASS00901", 2)])
	la("bảng vẫn đếm", m["dong"][0]["da_dat"], 1)


@ca("v1268 bu_so_am: chỉ bỏ phần BTP lưu âm, BTP dương mà đơn vượt thì vẫn âm; mã không có trong phép tính không bị thêm vào")
def _bu():
	dong = [Doi({"ma_hang": m, "so_btp": n}) for m, n in (("A", -103), ("B", -5), ("C", 4), ("D", None), ("E", -9))]
	la("số còn nhận", btp.bu_so_am(dong, {"A": -103, "B": -7, "C": -2, "D": 0}), {"A": 0, "B": -2, "C": -2, "D": 0})


@ca("v1268 màn Kiểm bánh: khối bánh mùa hiện món, số, mã đơn; thu gọn, thêm vào bảng, bảng đã chốt chỉ xem (chạy mã trang thật)")
def _man():
	if not shutil.which("node"):
		return
	r = subprocess.run(["node", os.path.join(HANH_VI, "kiem_banh_mua_1268.js")], capture_output=True, text=True, timeout=120)
	dung("ca hành vi: " + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
