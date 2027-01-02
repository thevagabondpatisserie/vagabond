# -*- coding: utf-8 -*-
"""v1405: bàn gọi món qua QR, bàn cần trợ giúp thì điện thoại người đang trong ca báo. KHÔNG vào nhóm Zalo nào.

Anh Việt 02/01/2027 chọn "Tắt hẳn ngay bây giờ" cho hai loại tin này trong nhóm Zalo cửa hàng. Trước đó mỗi đơn, mỗi lần
khách bấm chuông là một tin vào nhóm, kể cả khi quầy đang xử lý.

  - Báo ngay: điện thoại người khai ở Cài đặt điểm bán đang trong ca (bao_tien_quay._nguoi). Gọi món, xin tính tiền chỉ báo
    người được đứng màn Tính tiền (cua_tinh_tien); không máy nào của họ nhận được thì báo những người còn lại của ca.
  - Quá PHUT_NHAC phút chưa ai nhận: báo lại một lần, lần này cả ca.
  - Mỗi đơn hay lời gọi có một dòng ở chuông trong app (chi_app), kể cả khi không điện thoại nào nhận được.
  - Chỉ báo. Không nhận đơn, không đổi trạng thái đơn.
"""

from datetime import timedelta

import frappe
from frappe.utils import now_datetime

from vagabond import goi_mon_ban as g

DUONG = "/ban-tai-quay"
DUONG_APP = "/bep"
MON, GIUP = "mon", "giup"
PHUT_NHAC = 3
XIN_TINH_TIEN = "Xin tính tiền"
LY_DO_NGAN = {"Gọi nhân viên tới bàn": "gọi nhân viên", XIN_TINH_TIEN: "xin tính tiền", "Xin thêm nước lọc, đá": "xin nước, đá",
	"Xin thêm dao, nĩa, khăn giấy": "xin dao nĩa"}
# loại: (doctype, trạng thái đang chờ, số phút thì hết hạn)
LOAI = {
	MON: (g.DT, g.TT_CHO, g.PHUT_HET_HAN),
	GIUP: (g.DT_TG, g.TG_CHO, g.PHUT_TG_HET_HAN),
}


# ------------------------------------------------------------------ THUẦN

def viec(loai, r):
	"""THUẦN: "Bàn 5 gọi 4 món", "Bàn 5 xin tính tiền". Tên bàn đứng đầu vì tiêu đề iPhone chỉ hiện khoảng 20 chữ."""
	if loai == MON:
		lam = "gọi %d món" % sum(int(m.get("sl") or 0) for m in g._doc_mon(r))
	else:
		lam = LY_DO_NGAN.get(r.get("ly_do") or "", "cần hỗ trợ")
	return "Bàn %s %s" % (r.get("ban"), lam)


def chu_may(loai, r, ten_diem, cho=0):
	"""THUẦN: (tiêu đề, thân) của thông báo điện thoại. Không số tiền. cho: số phút đã chờ, chỉ khi báo lại."""
	than = [ten_diem]
	if cho:
		than.append("Chờ %d phút, %s" % (cho, "chưa ai nhận" if loai == MON else "chưa ai tới bàn"))
	elif loai == MON:
		than.append("Nhận đơn trong %d phút" % g.PHUT_HET_HAN)
	nhan = str(r.get("chi_tiet") or "").strip() if loai == GIUP else ""
	if nhan:
		than.append("Khách nhắn: %s" % nhan[:g.DAI_CHI_TIET])
	return viec(loai, r), ". ".join(than)


def can_quay(loai, r):
	"""THUẦN: việc phải làm trên màn Tính tiền. Gọi nhân viên, xin nước thì ai trong ca cũng làm được."""
	return loai == MON or (r.get("ly_do") or "") == XIN_TINH_TIEN


# ------------------------------------------------------------- phần chạm hệ

def xep(loai, ten):
	"""Gọi trong lượt ghi đơn: đăng ký xếp việc sau commit. Không dùng enqueue_after_commit: lỗi hàng đợi khi đó ném ra từ
	commit, khách thấy báo lỗi dù đơn đã lưu (Codex PR #1438)."""
	frappe.db.after_commit.add(lambda: _xep(loai, ten))


def _xep(loai, ten):
	"""Chạy sau commit, không ném lỗi: hàng đợi hỏng thì nhịp quet vẫn báo."""
	try:
		frappe.enqueue("vagabond.bao_ban.rung", queue="short", job_id="bao_ban:%s:%s" % (loai, ten), deduplicate=True,
			loai=loai, ten=ten)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_ban: xếp việc lỗi")


def _doc(loai, ten, khoa=False):
	"""(bản ghi còn đang chờ, điểm bán). (None, None) nếu đã có người xử lý, hết hạn hay điểm không còn."""
	from vagabond import diem_ban

	dt, cho, han = LOAI[loai]
	cot = ["name", "diem", "ban", "trang_thai", "luc", "nhac_lai_luc"] + (["mon"] if loai == MON else ["ly_do", "chi_tiet"])
	r = frappe.db.get_value(dt, ten, cot, as_dict=True, for_update=khoa)
	d = diem_ban.theo_ma(r.diem) if r and r.trang_thai == cho and not g.het_han(r.luc, now_datetime(), han) else None
	return (r, d) if d else (None, None)


def _ten(d):
	return d.get("ten_ngan") or d.get("ten") or d["ma"]


def _vao_chuong(loai, r, d):
	"""Một dòng ở chuông trong app, mỗi bản ghi một dòng (trùng khoá thì thôi). chi_app: không gửi Zalo dưới mọi hình thức,
	kể cả khi có người tích lại hai loại tin này cho một nhóm."""
	from vagabond import kenh_zalo
	from vagabond.lien_ket_app import goc_app

	tieu_de, dong = "%s · %s" % (viec(loai, r), _ten(d)), []
	if loai == GIUP and r.get("chi_tiet"):
		dong = ["Khách nhắn: %s" % str(r.chi_tiet)[:g.DAI_CHI_TIET]]
	chung = dict(link=goc_app() + DUONG, nguon=r.name, chi_app=1)
	if loai == MON:
		kenh_zalo.bao("viec", "ban_hang", tieu_de, dong, khoa="goi-mon:" + r.name, kiem="goi_mon_cho", ma_tin="bh_goi_mon_tai_ban", **chung)
	else:
		kenh_zalo.bao("viec", "ban_hang", tieu_de, dong, khoa="tro-giup:" + r.name, kiem="tro_giup_cho", ma_tin="bh_khach_can_tro_giup", **chung)


def _gui(loai, r, nguoi, tieu_de, than):
	"""Trả số máy đã nhận. Người không đứng được màn Tính tiền thì bấm vào mở trang chủ app, không mở màn bị chặn."""
	from vagabond import bao_tien_quay, thong_bao

	return sum((thong_bao.gui(u, tieu_de, than, DUONG if can_quay(loai, r) and bao_tien_quay.qua_cua(u) else DUONG_APP,
		"ban-" + r.name, giu_phut=LOAI[loai][2]) or {}).get("gui") or 0 for u in nguoi)


def rung(loai, ten):
	"""Việc nền: báo điện thoại rồi ghi chuông app. Trả số máy đã nhận."""
	from vagabond import bao_tien_quay

	r, d = _doc(loai, ten)
	if not r:
		return 0
	chu = chu_may(loai, r, _ten(d))
	truoc = bao_tien_quay._nguoi(d, can_quay(loai, r))
	n = _gui(loai, r, truoc, *chu)
	if not n:
		n = _gui(loai, r, [u for u in bao_tien_quay._nguoi(d, False) if u not in truoc], *chu)
	_vao_chuong(loai, r, d)
	return n


def nhac(loai, ten):
	"""Báo lại điện thoại cả ca, mỗi bản ghi một lần. Đọc lại SAU khoá: thu ngân vừa nhận hay lượt khác vừa nhắc thì thôi.
	Ghi mốc rồi mới gửi: gửi chậm thì nhịp sau không rung chồng. Trả True khi lượt này đã nhắc."""
	from vagabond import bao_tien_quay

	r, d = _doc(loai, ten, khoa=True)
	if not r or r.nhac_lai_luc:
		frappe.db.commit()
		return False
	bay = now_datetime()
	_vao_chuong(loai, r, d)
	frappe.db.set_value(LOAI[loai][0], ten, "nhac_lai_luc", bay, update_modified=False)
	frappe.db.commit()
	nguoi = bao_tien_quay._nguoi(d, can_quay(loai, r))
	nguoi += [u for u in bao_tien_quay._nguoi(d, False) if u not in nguoi]
	_gui(loai, r, nguoi, *chu_may(loai, r, _ten(d), g.phut_cho(r.luc, bay)))
	return True


def quet(chi=None):
	"""Lịch mỗi phút: đơn và lời gọi chờ quá PHUT_NHAC phút chưa được nhắc lại. chi: chỉ xét các bản ghi này (ca kiểm trên bench)."""
	bay, so = now_datetime(), 0
	for loai, (dt, cho, han) in LOAI.items():
		loc = [["trang_thai", "=", cho], ["nhac_lai_luc", "is", "not set"], ["luc", ">", bay - timedelta(minutes=han)],
			["luc", "<=", bay - timedelta(minutes=PHUT_NHAC)]]
		if chi is not None:
			loc.append(["name", "in", chi])
		for ten in frappe.get_all(dt, filters=loc, pluck="name", order_by="luc asc", limit_page_length=0):
			try:
				so += 1 if nhac(loai, ten) else 0
			except Exception:
				frappe.db.rollback()
				frappe.log_error(frappe.get_traceback(), "bao_ban: nhắc lại lỗi")
	return so
