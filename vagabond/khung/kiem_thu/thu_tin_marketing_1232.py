# -*- coding: utf-8 -*-
"""v1232 nhóm Zalo Sales & Marketing thôi nhận tin máy (anh Việt chọn 30/12/2026 "Tắt hết, báo qua app").

Chốt điều dễ hỏng: tắt nhóm mà nơi phát không chỉ đích danh ai thì tin chỉ nằm ở chuông, điện thoại không rung,
Marketing lỡ giờ đăng bài. Mọi tin từng vào nhóm này phải tới từng người, có hay chưa nối Zalo riêng."""

import ast
import datetime as dt
import os
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

fr = gia_lap()
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import bai_dang, banh_web, de_xuat_mon, nguoi_giu, quang_cao_meta, zalo_kich_ban, zalo_rieng  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402

A, B, GD = "a@vi-du.vn", "b@vi-du.vn", "gd@vi-du.vn"


class _Bai(dict):
	__getattr__ = dict.get


def _bai(**them):
	return _Bai(dict({"name": "BD-GIA-1", "tieu_de": "Bài giả", "kenh_chon": "", "kieu": "", "ban_luu": 3,
		"hen_luc": "2026-12-30 10:00:00", "owner": B, "nguoi_gui_gd": A}, **them))


def _goi(ham, ai=GD):
	"""Chạy một nơi phát thật, bắt lời gọi kenh_zalo. Trả [(mã tin, người nhận, chỉ người giữ)]."""
	ra, loi = [], []

	def bat(*a, **k):
		ra.append((k["ma_tin"], k.get("nguoi_giu"), k.get("chi_giu", 0)))
		return ["x"]
	db = types.SimpleNamespace(sql=lambda *a, **k: [], commit=lambda: None)
	with um.patch("vagabond.kenh_zalo.bao", bat), um.patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", bat), \
		um.patch.object(nguoi_giu, "nhom_marketing", lambda: [A, B]), um.patch.object(fr, "db", db, create=True), \
		um.patch.object(fr, "session", types.SimpleNamespace(user=ai), create=True), \
		um.patch.object(fr.utils, "get_fullname", lambda u: "Người giả", create=True), \
		um.patch.object(fr, "log_error", lambda *a, **k: loi.append((a, k)), create=True):
		ham()
	la("không nuốt lỗi nào", loi, [])
	return ra


@ca("v1232 tin bài đăng: chờ duyệt, tới giờ, chưa tự lên báo từng người Marketing; giám đốc duyệt báo đúng người gửi")
def _bai_dang():
	with um.patch.object(bai_dang, "_link_man", lambda *a: "/x"):
		la("chờ duyệt", _goi(lambda: bai_dang._bao_cho_duyet(_bai())), [("mkt_bai_cho_duyet", [A, B], 0)])
		la("tới giờ", _goi(lambda: bai_dang._bao_den_gio(_bai(), ["Facebook"])), [("mkt_bai_dang_den_gio", [A, B], 0)])
		kenh = sorted(bai_dang.KENH)[0]
		la("chưa tự lên", _goi(lambda: bai_dang._bao_loi_dang(_bai(), kenh, "lỗi giả")), [("mkt_bai_dang_den_gio", [A, B], 0)])
		for viec in ("duyet", "noi_dung", "tra"):
			la("giám đốc " + viec, _goi(lambda: bai_dang._bao_gd(_bai(), viec)), [("mkt_bai_gd_duyet", [A], 1)])
		la("bài cũ chưa có người gửi thì về người lập", _goi(lambda: bai_dang._bao_gd(_bai(nguoi_gui_gd=None), "duyet"))[0][1], [B])
		la("giám đốc tự gửi tự duyệt: báo Marketing, không báo mình",
			_goi(lambda: bai_dang._bao_gd(_bai(nguoi_gui_gd=GD), "duyet"))[0][1], [A, B])


@ca("v1232 bánh chờ ảnh, tin Zalo cho khách bị dừng, báo cáo ưu đãi đều chỉ đích danh Marketing")
def _khac():
	bg = types.SimpleNamespace(ten="Bánh giả", khoa="banh-gia", name="BW-GIA")
	la("bánh mới", _goi(lambda: banh_web._nhac_mot(bg)), [("mkt_banh_cho_anh", [A, B], 0)])
	with um.patch.object(banh_web, "_bang_co", lambda: True), um.patch.object(fr, "get_all", lambda *a, **k: [bg], create=True), \
		um.patch.object(fr.utils, "nowdate", lambda: "2026-12-30", create=True), \
		um.patch.object(fr.utils, "now_datetime", lambda: dt.datetime(2026, 12, 30, 8, 41), create=True):
		la("nhắc 08:41", _goi(banh_web.nhac_cho_anh), [("mkt_banh_cho_anh", [A, B], 0)])
	with um.patch.object(zalo_kich_ban, "_bay_gio", lambda: dt.datetime(2026, 12, 28, 9, 7)), \
		um.patch.object(zalo_kich_ban, "_so_bao_cao_tuan", lambda luc: {}), \
		um.patch.object(zalo_kich_ban, "soan_bao_cao_tuan", lambda so, ngay: "tin giả"):
		la("báo cáo tuần", _goi(zalo_kich_ban.bao_cao_tuan), [("mkt_bao_cao_uu_dai", [A, B], 0)])
		la("mẫu tin lệch", _goi(lambda: zalo_kich_ban._bao_mau_loi({"ten": "Kịch bản giả", "ma": "kb"}, {"ma_mau": "1"}, "lệch")),
			[("mkt_zalo_mau_loi", [A, B], 0)])


@ca("v1232 nhóm Zalo đã tắt: người nối Zalo nhận Zalo riêng, người chưa nối nhận chuông và rung, không ai bị sót")
def _khong_sot():
	rieng = [zalo_rieng.dong_noi_nhan({"user": A, "chat_id": "z1"}, kz.TIN_GOP)]
	for ma in ("mkt_bai_cho_duyet", "mkt_bai_dang_den_gio", "mkt_banh_cho_anh", "mkt_zalo_mau_loi", "mkt_bao_cao_uu_dai"):
		nhan, chuong, _b = nguoi_giu.chon([], rieng, [[A, B]], ma, kz.GOP)
		la(ma, ([n["user"] for n in nhan], chuong), ([A], [B]))
		la(ma + " chưa ai nối Zalo", nguoi_giu.chon([], [], [[A, B]], ma, kz.GOP)[:2], ([], [A, B]))


@ca("v1232 người nhận: bỏ tài khoản giám đốc có kèm vai Marketing, nhưng không để danh sách trống")
def _loc():
	la("bỏ giám đốc", nguoi_giu.loc_marketing([A, B, GD], [GD]), [A, B])
	la("chỉ còn giám đốc thì giữ", nguoi_giu.loc_marketing([GD], [GD]), [GD])
	la("không ai", nguoi_giu.loc_marketing([], [GD]), [])
	with um.patch("vagabond.giao_viec._nguoi_theo_vai", lambda vai: [A, GD] if "Marketing" in vai else [GD]):
		la("đọc theo vai", nguoi_giu.nhom_marketing(), [A])


@ca("v1232 món mới: có mã thì báo Marketing, trả lại thì báo đúng người đề xuất; Meta lỗi báo Marketing")
def _mon_va_meta():
	la("có mã", _goi(lambda: de_xuat_mon._bao_bo_phan("mkt_mon_moi", "thong_bao", "t", [], "k", "n")), [("mkt_mon_moi", [A, B], 0)])
	la("trả lại", _goi(lambda: de_xuat_mon._bao_bo_phan("mkt_mon_moi", "viec", "t", [], "k", "n", nguoi=B)), [("mkt_mon_moi", [B], 0)])
	loi = types.SimpleNamespace(loai="loi_gia")
	with um.patch.object(quang_cao_meta, "_luu_trang_thai", lambda *a, **k: None), \
		um.patch.object(quang_cao_meta, "now_datetime", lambda: "2026-12-30 09:00:00"), um.patch.object(quang_cao_meta, "nowdate", lambda: "2026-12-30"):
		la("Meta lỗi", _goi(lambda: quang_cao_meta._bao_loi("tk-gia", loi)), [("mkt_meta_loi", [A, B], 0)])


def _thieu_nguoi_nhan(nguon):
	"""Mã tin mkt_ mà lời gọi bao(), bao_hoac_ghi_loi() không truyền nguoi_giu (kể cả qua **chung)."""
	co, thieu = [], []
	cay = ast.parse(nguon)
	# "**chung": dict(...) cùng tệp có nguoi_giu thì tính là đã truyền.
	chung = any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "dict" and any(k.arg == "nguoi_giu" for k in n.keywords)
		for n in ast.walk(cay))
	for n in ast.walk(cay):
		if not isinstance(n, ast.Call) or getattr(n.func, "attr", "") not in ("bao", "bao_hoac_ghi_loi"):
			continue
		kw = {k.arg: k.value for k in n.keywords}
		ma = getattr(kw.get("ma_tin"), "value", "")
		if isinstance(ma, str) and ma.startswith("mkt_"):
			co.append(ma)
			if "nguoi_giu" not in kw and not (None in kw and chung):
				thieu.append(ma)
	return co, thieu


@ca("v1232 quét mọi nơi phát: tin Marketing nào cũng phải chỉ đích danh người nhận, thêm tin mới mà quên là đỏ")
def _quet():
	goc = os.path.dirname(os.path.abspath(bai_dang.__file__))
	thay = set()
	for ten in sorted(os.listdir(goc)):
		if ten.endswith(".py"):
			with open(os.path.join(goc, ten), encoding="utf-8") as f:
				co, thieu = _thieu_nguoi_nhan(f.read())
			thay |= set(co)
			la(ten, thieu, [])
	la("quét đủ mọi mã Marketing trong danh mục", sorted(m for m in kz.TIN if m.startswith("mkt_") and m not in thay), [])
	la("bắt được chỗ quên", _thieu_nguoi_nhan('kenh_zalo.bao("viec", "x", "t", ma_tin="mkt_gia")')[1], ["mkt_gia"])
