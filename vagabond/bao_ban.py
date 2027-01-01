# -*- coding: utf-8 -*-
"""v1364: bàn gọi món qua QR, bàn cần trợ giúp thì điện thoại người đứng quầy trong ca báo ngay; nhóm Zalo chỉ báo khi chưa ai nhận.

Trước đây mỗi đơn, mỗi lần khách bấm chuông là một tin vào nhóm Zalo cửa hàng, kể cả khi quầy đang xử lý.

  - Báo điện thoại: cùng phép chọn người với báo tiền chuyển khoản (bao_tien_quay._nguoi): người khai ở Cài đặt điểm bán
    đang trong ca; không ai trong ca thì mọi người của điểm.
  - Nhóm Zalo: một dòng, mỗi đơn hay lời gọi một lần, khi chờ quá số phút khai ở điểm bán (phut_bao_nhom). Chọn 0 là báo ngay.
  - Không máy nào nhận được thông báo (chưa ai bật, điểm chưa khai người) thì báo nhóm ngay, không đợi.
  - Chỉ báo. Không nhận đơn, không đổi trạng thái đơn.
"""

from datetime import timedelta

import frappe
from frappe.utils import now_datetime

from vagabond import goi_mon_ban as g

DUONG = "/ban-tai-quay"
MON, GIUP = "mon", "giup"
LY_DO_NGAN = {"Gọi nhân viên tới bàn": "gọi nhân viên", "Xin tính tiền": "xin tính tiền", "Xin thêm nước lọc, đá": "xin nước, đá",
	"Xin thêm dao, nĩa, khăn giấy": "xin dao nĩa"}
# loại: (doctype, trạng thái đang chờ, số phút thì hết hạn)
LOAI = {
	MON: (g.DT, g.TT_CHO, g.PHUT_HET_HAN),
	GIUP: (g.DT_TG, g.TG_CHO, g.PHUT_TG_HET_HAN),
}

MA_TIN = {MON: "bh_goi_mon_tai_ban", GIUP: "bh_khach_can_tro_giup"}


# ------------------------------------------------------------------ THUẦN

def viec(loai, r):
	"""THUẦN: "Bàn 5 gọi 4 món", "Bàn 5 xin tính tiền". Tên bàn đứng đầu vì tiêu đề iPhone chỉ hiện khoảng 20 chữ."""
	if loai == MON:
		lam = "gọi %d món" % sum(int(m.get("sl") or 0) for m in g._doc_mon(r))
	else:
		lam = LY_DO_NGAN.get(r.get("ly_do") or "", "cần hỗ trợ")
	return "Bàn %s %s" % (r.get("ban"), lam)


def chu_may(loai, r, ten_diem):
	"""THUẦN: (tiêu đề, thân) của thông báo điện thoại. Không số tiền."""
	if loai == MON:
		return viec(loai, r), "%s. Nhận đơn trong %d phút." % (ten_diem, g.PHUT_HET_HAN)
	nhan = str(r.get("chi_tiet") or "").strip()
	return viec(loai, r), ten_diem + (". Khách nhắn: %s" % nhan[:g.DAI_CHI_TIET] if nhan else "")


def chu_nhom(loai, r, ten_diem, bay_gio):
	"""THUẦN: một dòng cho nhóm Zalo. Không số tiền, không liệt kê món."""
	p = g.phut_cho(r.get("luc"), bay_gio)
	chua = "chưa ai nhận" if loai == MON else "chưa ai tới bàn"
	return "%s · %s, %s" % (viec(loai, r), ten_diem, ("chờ %d phút, %s" % (p, chua)) if p else chua)


def toi_han_nhom(luc, bay_gio, phut):
	"""THUẦN: đã chờ đủ số phút của điểm để báo nhóm."""
	return g.het_han(luc, bay_gio, phut)


# ------------------------------------------------------------- phần chạm hệ

def xep(loai, ten):
	"""Gọi trong lượt ghi đơn: chỉ xếp việc sau commit. Hỏng thì nhịp quet vẫn báo nhóm, khách vẫn gọi được món."""
	try:
		frappe.enqueue("vagabond.bao_ban.rung", queue="short", enqueue_after_commit=True,
			job_id="bao_ban:%s:%s" % (loai, ten), deduplicate=True, loai=loai, ten=ten)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_ban: xếp việc lỗi")


def _doc(loai, ten, khoa=False):
	"""Bản ghi còn đang chờ, None nếu đã có người xử lý hoặc hết hạn."""
	dt, cho, han = LOAI[loai]
	cot = ["name", "diem", "ban", "trang_thai", "luc", "bao_nhom_luc"] + (["mon"] if loai == MON else ["ly_do", "chi_tiet"])
	r = frappe.db.get_value(dt, ten, cot, as_dict=True, for_update=khoa)
	return r if r and r.trang_thai == cho and not g.het_han(r.luc, now_datetime(), han) else None


def _ten(d):
	return d.get("ten_ngan") or d.get("ten") or d["ma"]


def rung(loai, ten):
	"""Việc nền: báo điện thoại. Trả số máy đã nhận."""
	from vagabond import bao_tien_quay, diem_ban, thong_bao

	r = _doc(loai, ten)
	d = diem_ban.theo_ma(r.diem) if r else None
	if not d:
		return 0
	tieu_de, than = chu_may(loai, r, _ten(d))
	n = sum((thong_bao.gui(u, tieu_de, than, DUONG, "ban-" + ten, giu_phut=LOAI[loai][2]) or {}).get("gui") or 0
		for u in bao_tien_quay._nguoi(d))
	if not n or not d["phut_bao_nhom"]:
		bao_nhom(loai, ten)
	return n


def bao_nhom(loai, ten):
	"""Một dòng vào nhóm Zalo, mỗi bản ghi một lần. Đọc lại SAU khoá: thu ngân vừa nhận hay lượt khác vừa báo thì thôi.
	Chỉ đánh dấu khi dòng tin (nhóm Zalo hay chuông app) THẬT SỰ có trong sổ: kenh_zalo.bao nuốt lỗi lẻ, kết quả trả về
	và dấu chuông không nói chắc được. Chưa có dòng thì phút sau quet báo lại. Trả True khi đã báo."""
	from vagabond import diem_ban, kenh_zalo

	r = _doc(loai, ten, khoa=True)
	d = diem_ban.theo_ma(r.diem) if r and not r.bao_nhom_luc else None
	da_bao = False
	if d:
		bay = now_datetime()
		chu = chu_nhom(loai, r, _ten(d), bay)
		if loai == MON:
			kenh_zalo.bao("viec", "ban_hang", chu, [], khoa="goi-mon:" + ten, kiem="goi_mon_cho", nguon=ten, ma_tin="bh_goi_mon_tai_ban")
		else:
			kenh_zalo.bao("viec", "ban_hang", chu, [], khoa="tro-giup:" + ten, kiem="tro_giup_cho", nguon=ten, ma_tin="bh_khach_can_tro_giup")
		da_bao = bool(frappe.db.exists("Vagabond Tin Kenh", {"nguon": ten, "ma_tin": MA_TIN[loai]}))
		if da_bao:
			frappe.db.set_value(LOAI[loai][0], ten, "bao_nhom_luc", bay, update_modified=False)
	frappe.db.commit()
	return da_bao


def quet(chi=None):
	"""Lịch mỗi phút: đơn và lời gọi chờ quá số phút của điểm mà chưa báo nhóm. chi: chỉ xét các bản ghi này (ca kiểm trên bench)."""
	from vagabond import diem_ban

	bay, so, phut = now_datetime(), 0, None
	for loai, (dt, cho, han) in LOAI.items():
		loc = {"trang_thai": cho, "bao_nhom_luc": ["is", "not set"], "luc": [">", bay - timedelta(minutes=han)]}
		if chi is not None:
			loc["name"] = ["in", chi]
		for r in frappe.get_all(dt, filters=loc, fields=["name", "diem", "luc"], order_by="luc asc", limit_page_length=0):
			if phut is None:
				phut = {d["ma"]: d["phut_bao_nhom"] for d in diem_ban.ds()}
			if r.diem not in phut or not toi_han_nhom(r.luc, bay, phut[r.diem]):
				continue
			try:
				so += 1 if bao_nhom(loai, r.name) else 0
			except Exception:
				frappe.db.rollback()
				frappe.log_error(frappe.get_traceback(), "bao_ban: báo nhóm lỗi")
	return so
