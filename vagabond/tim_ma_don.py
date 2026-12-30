# -*- coding: utf-8 -*-
"""Tìm đơn theo mã khách đọc, mọi ngày (anh Việt 28/12/2026 09:31, v1134).

Màn Đơn hàng chỉ đọc một khoảng ngày. Khách khiếu nại thường nói về đơn đã giao, và đọc mã của nơi
khách đặt (DW trên web, O2O tại bàn), không phải mã nội bộ. Ô tìm không thấy trong khoảng đang đọc thì
gọi vào đây, nhận ngày của đơn rồi mở đúng ngày đó. Chỉ đọc, không ghi gì."""

import json

import frappe

from vagabond import so_don_thuan as t

# Mỗi nguồn lấy tối đa chừng này đơn khớp, mới nhất trước.
TRAN = 5


def _tra(bang, o_ma, truong, k, loc=""):
	"""Các bản ghi có một trong các ô mã chứa k (đã bỏ gạch, bỏ khoảng trắng hai bên). loc: điều kiện cố định trong mã nguồn."""
	dk = " or ".join("replace(ifnull(`%s`, ''), '-', '') like %%(k)s" % o for o in o_ma)
	return frappe.db.sql("select %s from `tab%s` where (%s) %s order by creation desc limit %d" % (
		", ".join("`%s`" % x for x in truong), bang, dk, loc, TRAN), {"k": "%" + k + "%"}, as_dict=True)


def _dong(ma, nguon, ngay="", khach="", ghi_chu="", khoa="", man="", mo=""):
	return {"ma": ma, "nguon": nguon, "ngay": str(ngay or "")[:10], "khach": str(khach or "").strip(), "ghi_chu": ghi_chu,
		"khoa": str(khoa or ma), "man": man, "mo": mo}


def _tim_van_don(k):
	from vagabond import van_don

	loc = "and ifnull(la_dieu_chuyen, 0) = 0" + (" and ifnull(loai_van_don, '') != 'Nội bộ'"
		if "loai_van_don" in van_don.loc_don_khach({}) else "")
	return [_dong(d.ma_don or d.name, "Giao hàng", d.ngay_giao, d.khach, khoa=d.don_si or d.don_event or d.pancake_id)
		for d in _tra("Van Don", ("ma_don", "pancake_id", "name", "booking_id"),
			("name", "ma_don", "pancake_id", "don_si", "don_event", "ngay_giao", "khach"), k, loc)]


def _tim_web(k):
	from vagabond import don_quay, so_don

	ds = _tra("Vagabond Don Web", ("name", "pancake_display_id", "pancake_id"),
		("name", "creation", "ho_ten", "ngay_nhan", "pancake_id", "vgb_kenh", "vgb_tt_quay"), k)
	ngay = so_don._ngay_van_don([d.pancake_id for d in ds if d.pancake_id])
	ra = []
	for d in ds:
		if (d.vgb_kenh or "") != don_quay.KENH:
			ra.append(_dong(d.name, t.NHAN_NGUON["web"], (ngay.get(d.pancake_id) or [d.ngay_nhan])[0], d.ho_ten, khoa=d.pancake_id))
		elif d.vgb_tt_quay == don_quay.TT_CHO_TRA:
			ra.append(_dong(d.name, t.NHAN_NGUON["quay"], khach=d.ho_ten, ghi_chu="Khách chưa trả tiền nên đơn chưa vào quầy."))
		else:
			ra.append(_dong(d.name, t.NHAN_NGUON["quay"], d.creation, d.ho_ten))
	return ra


def _tim_chat(k):
	from vagabond import so_don
	from vagabond.hop_thu_don import DT

	ds = _tra(DT, ("name", "ma_don", "don_pancake", "phieu_dat"), ("name", "ma_don", "don_pancake", "du_lieu"), k,
		"and trang_thai in ('Đã lên đơn', 'Đang gửi')")
	ngay = so_don._ngay_van_don([d.don_pancake for d in ds if d.don_pancake])
	ra = []
	for d in ds:
		try:
			p = json.loads(d.du_lieu or "{}")
		except ValueError:
			p = {}
		ra.append(_dong(d.ma_don or d.name, t.NHAN_NGUON["chat"], (ngay.get(d.don_pancake) or [p.get("ngay")])[0], p.get("ten"), khoa=d.don_pancake))
	return ra


def _tim_phieu_dat(k):
	"""Đơn thiết kế riêng, đơn sỉ và số đơn đặt trước ERP. Hai loại đầu mở thẳng màn gốc, đúng quyền của màn đó."""
	from vagabond import so_don

	ds = _tra("Sales Order", ("name", "vgb_tkr_ma", "vgb_si_ma"), ("name", "customer_name", "delivery_date", "vgb_tkr_ma", "vgb_si_ma", "vgb_pc_id"), k)
	ngay = so_don._ngay_van_don([d.vgb_pc_id for d in ds if d.vgb_pc_id])
	ra = []
	for d in ds:
		if d.vgb_tkr_ma:
			if so_don._co_quyen(so_don._quyen_tkr()):
				ra.append(_dong(d.vgb_tkr_ma, t.NHAN_NGUON["dat_truoc"], d.delivery_date, d.customer_name, khoa=d.name, man="DDT", mo=d.name))
		elif d.vgb_si_ma:
			if so_don._co_quyen(so_don._quyen_si()):
				ra.append(_dong(d.vgb_si_ma, t.NHAN_NGUON["si"], d.delivery_date, d.customer_name, khoa=d.name, man="BSI", mo=d.name))
		elif d.vgb_pc_id:
			ra.append(_dong(d.name, "Đơn đặt trước ERP", (ngay.get(d.vgb_pc_id) or [d.delivery_date])[0], d.customer_name, khoa=d.vgb_pc_id))
	return ra


def _tim_event(k):
	from vagabond import don_event

	if not don_event.xem_duoc():
		return []
	return [_dong(d.ma_event, t.NHAN_NGUON["event"], d.ngay_su_kien, d.ten_khach or d.ten, khoa=d.name, man="EVT", mo=d.name)
		for d in _tra(don_event.DT, ("ma_event",), ("name", "ma_event", "ngay_su_kien", "ten", "ten_khach"), k, "and ifnull(ma_event, '') != ''")]


def _tim_tang(k):
	from vagabond import so_don

	ds = _tra("Vagabond Tang Qua VIP", ("name", "don_pancake"), ("name", "ten_khach", "don_pancake_id"), k)
	ngay = so_don._ngay_van_don([d.don_pancake_id for d in ds if d.don_pancake_id])
	return [_dong(d.name, "Đơn tặng", (ngay.get(d.don_pancake_id) or [""])[0], d.ten_khach, khoa=d.don_pancake_id,
		ghi_chu="" if d.don_pancake_id in ngay else "Phiếu tặng này chưa có đơn giao.") for d in ds]


def _tim_tai_ban(k):
	"""Khách gọi món tại bàn: không giao đi nên không nằm trong danh sách đơn, nói rõ bàn nào, hoá đơn nào."""
	from vagabond import so_don

	diem = {d["ma"]: d["ten_ngan"] or d["ten"] for d in so_don._ds_diem()}
	return [_dong(d.name, "Gọi món tại bàn", ghi_chu=" · ".join(x for x in (
		frappe.utils.format_datetime(d.luc or d.creation, "HH:mm dd/MM/yyyy"), diem.get(d.diem, d.diem), ("bàn %s" % d.ban) if d.ban else "", d.trang_thai,
		("hoá đơn %s" % d.hoa_don) if d.hoa_don else "chưa có hoá đơn") if x))
		for d in _tra("Vagabond Goi Mon Ban", ("name", "hoa_don"), ("name", "creation", "luc", "diem", "ban", "trang_thai", "hoa_don"), k)]


def _tim_mot(ma):
	from vagabond import so_don

	k = t.ma_tran(ma)
	if not t.giong_ma(k):
		return []
	an = []
	# Đơn web, chat đứng trước vận đơn: cùng một đơn thì giữ dòng mang mã khách biết.
	for ham in (_tim_web, _tim_chat, _tim_tang, _tim_phieu_dat, _tim_event, _tim_van_don, _tim_tai_ban):
		an += so_don._thu(ham.__name__, lambda h=ham: h(k), []) or []
	return t.gop_tim_ma(an)


@frappe.whitelist()
def tim(ma=None):
	"""Đơn mang mã này ở mọi ngày, mọi nguồn. Gõ có gạch hay không gạch, gõ phần đuôi (từ năm ký tự) đều được.
	Dán nhiều mã một lượt thì trả đơn của từng mã, kèm thieu là các mã không có đơn nào."""
	from vagabond import so_don

	so_don._kiem_quyen()
	nhieu = t.tach_ma(ma)
	if not nhieu:
		return {"ds": _tim_mot(ma)}
	ds, thieu = [], []
	for x in nhieu:
		co = _tim_mot(x)
		ds += co
		if not co:
			thieu.append(x)
	return {"ds": t.gop_tim_ma(ds), "thieu": thieu}
