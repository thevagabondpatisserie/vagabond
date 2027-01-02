# -*- coding: utf-8 -*-
"""v1197: khách chuyển khoản cho quầy thì điện thoại người đứng quầy trong ca báo.

Anh Việt 29/12/2026 14:14, sau khi bỏ Lark: "cả sale và cả quầy chứ nhỉ", "tiền mà về shinhan như kiểu tiền cà thẻ thì
đâu cần báo", "chỉ là báo những cái có giao dịch do các bạn làm thôi, số dư các bạn cũng không được xem".

  - Chỉ báo tiền VÀO có mã bill, hoặc vào tài khoản riêng của một điểm bán. Tiền thẻ Shinhan kết toán, khách sỉ trả nợ,
    tiền vào thẳng tài khoản công ty không mang hai dấu này nên không báo. Không ghi số dư.
  - Đơn đặt trước (mã VGB) báo riêng khi đủ tiền, không báo ở đây. Ghi chung với mã một bill đang có ở quầy thì báo quầy đối soát tay.
  - Người nhận: người khai ở Cài đặt điểm bán đang trong ca; không ai trong ca thì mọi người của điểm. Điểm Sales Online là vai Sales.
    Ngoài giờ bán chỉ báo người còn trong ca.
  - Gọi từ webhook SePay, mỗi dòng tiền báo một lần dù SePay gửi lại. Sao kê đã được kéo về trước webhook thì webhook tới vẫn báo,
    miễn giao dịch chưa quá GIU_PHUT phút; nạp bù sao kê cũ không báo. Chỉ báo, không chốt bill, không ghi sổ.
"""

import frappe
from frappe.utils import cint, flt

from vagabond import chiem_sao_ke, ma_bill, so_don_erp_thuan as don

BT = "Bank Transaction"
SI = "Sales Invoice"
DUONG = "/ban-tai-quay"
SALES = "SALES"
GIU_PHUT = 30
SAI_SO = 1


# ------------------------------------------------------------------ THUẦN

def ma_trong(mo_ta, ma_sepay=""):
	"""THUẦN: (mã bill trong nội dung chuyển khoản, có mã đơn đặt trước không).
	ma_sepay: mã của tài khoản ảo theo đơn, SePay gửi riêng khi nội dung không có."""
	chu = ("%s %s" % (mo_ta or "", ma_sepay or "")).upper()
	m = ma_bill.RE_MA.search(chu)
	return m.group(0) if m else "", bool(don.RE_MA.search(chu))


def con_moi(gio_gd, nay):
	"""THUẦN: giao dịch vừa xảy ra, còn đáng báo. Không biết giờ thì coi là cũ."""
	if not gio_gd:
		return False
	return abs((nay - frappe.utils.get_datetime(gio_gd)).total_seconds()) <= GIU_PHUT * 60


def diem_cua(ma, quay_bill, khoa_tk, ds_diem):
	"""THUẦN: điểm bán nhận khoản này, None nếu không của điểm nào.
	Theo thứ tự: bill đã lưu ở quầy nào, tiền tố mã bill, tài khoản riêng của điểm."""
	theo_ma = {d["ma"]: d for d in ds_diem}
	quay = str(quay_bill or "").strip().upper()
	if quay:
		return next((d for d in ds_diem if d.get("quay") == quay), None) or theo_ma.get(quay)
	tt = ma_bill.tach_tien_to(ma)[0]
	if tt and tt != ma_bill.TIEN_TO_CU:
		for d in ds_diem:
			if ma_bill.tien_to_cua(d["ma"]) == tt:
				return d
	khoa = str(khoa_tk or "")
	return theo_ma.get(khoa[6:].upper()) if khoa.startswith("@diem:") else None


def chu(ma, tien, ten_diem, tong=None, da_nhan=0, nhieu_ma=False):
	"""THUẦN: (tiêu đề, thân). tong: phần bill phải chuyển khoản, None khi chưa biết. nhieu_ma: có lần chuyển ghi hai mã, không nói đủ hay thiếu."""
	noi = (" tại %s" % ten_diem) if ten_diem else ""
	if not ma:
		return "Nhận %s" % don.vnd(tien), "Khách chuyển khoản%s, không ghi mã bill. Mở Bán tại quầy, bấm Dò tiền chuyển khoản." % noi
	tieu_de = "%s %s" % (ma, don.vnd(tien))
	if nhieu_ma:
		return tieu_de, "Khách ghi hai mã trong một lần chuyển%s. Đối soát tay trước khi chốt bill." % noi
	if tong is None:
		return tieu_de, "Khách vừa chuyển khoản%s. Xem đủ tiền rồi chốt bill." % noi
	if flt(da_nhan) < flt(tong) - SAI_SO:
		return tieu_de, "Khách vừa chuyển khoản%s, bill còn thiếu %s." % (noi, don.vnd(flt(tong) - flt(da_nhan)))
	return tieu_de, "Khách đã chuyển khoản đủ%s." % noi


# ------------------------------------------------------------- phần chạm hệ

def khi_co_giao_dich(ma_bt):
	"""sepay._webhook gọi sau khi dòng tiền đã lưu. Chỉ xếp việc, KHÔNG BAO GIỜ ném lỗi: hỏng phản hồi là SePay gửi lại mãi."""
	try:
		if flt(frappe.db.get_value(BT, ma_bt, "deposit")) > 0:
			frappe.enqueue("vagabond.bao_tien_quay.bao", queue="short", enqueue_after_commit=True,
				job_id="bao_tien_quay:%s" % ma_bt, deduplicate=True, ma_bt=ma_bt)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_tien_quay: xếp việc lỗi")


def khi_gui_lai(ma_gd):
	"""sepay._webhook gọi khi dòng tiền đã có sẵn: nhịp kéo lấy về trước, hoặc SePay gửi lại. Không ném lỗi."""
	try:
		g = frappe.db.get_value(BT, {"transaction_id": ma_gd}, ["name", "vgb_gio_gd"], as_dict=True)
		if g and con_moi(g.vgb_gio_gd, frappe.utils.now_datetime()):
			khi_co_giao_dich(g.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_tien_quay: xếp việc lỗi")


def _lan_dau(ma_gd):
	"""Giành quyền báo cho giao dịch này (mã giao dịch SePay, không dùng tên dòng vì số lùi thì tên bị cấp lại); bộ nhớ đệm hỏng thì thà báo còn hơn im."""
	try:
		c = frappe.cache()
		return bool(c.set(c.make_key("vgb:bao_tien_quay:%s" % ma_gd), 1, nx=True, ex=86400))
	except Exception:
		return True


def _bill(ma):
	r = frappe.get_all(SI, filters={"custom_pancake_display_id": ma, "docstatus": ["<", 2], "vgb_huy": 0},
		fields=["name", "vgb_quay", "grand_total"], order_by="creation desc", limit_page_length=1) if ma else []
	return r[0] if r else None


def _da_nhan(ma, b):
	"""(tổng đã nhận của bill, phần phải chuyển khoản, có lần chuyển ghi nhiều mã không).
	Bill chia nhiều cách trả chỉ đòi phần chuyển khoản, cùng nguồn _can_ck với cửa ghi sổ."""
	from vagabond import ban_hang

	nhan, _gd, nhieu_ma = chiem_sao_ke.phan_ro(ban_hang._sepay_bill(ma))
	return nhan, ban_hang._can_ck(b), bool(nhieu_ma)


def qua_cua(u):
	"""Người này được đứng màn Tính tiền (cua_tinh_tien, một luật với cửa của màn)."""
	from vagabond import cua_tinh_tien

	return cua_tinh_tien.duoc_tinh_tien(frappe.get_roles(u), cua_tinh_tien._bo_phan(u))


def _nguoi(d, chi_quay=True):
	"""Người nhận của một điểm bán, cùng phép chọn ca với chuông chat.
	chi_quay (v1408): điểm có quầy thì chỉ người qua được cửa màn Tính tiền, xét SAU khi chọn ca để không gọi thu ngân đang
	nghỉ. Ca không có ai như vậy thì giữ cả ca: thà báo nhầm người còn hơn không ai biết."""
	from vagabond import chuong_chat

	if d["ma"] == SALES:
		ds = chuong_chat._sales()
	else:
		ds = list(d.get("nhan_vien") or [])
		ds = frappe.get_all("User", filters={"name": ["in", ds], "enabled": 1}, pluck="name", order_by="name") if ds else []
	nay = frappe.utils.now_datetime()
	trong_ca = chuong_chat._dang_lam(nay)
	if not chuong_chat.GIO_TU <= nay.hour < chuong_chat.GIO_DEN:
		ds = [u for u in ds if u in trong_ca]
	ra = chuong_chat.chon_nguoi(ds, trong_ca, set())
	return [u for u in ra if qua_cua(u)] or ra if chi_quay and d.get("quay") else ra


def bao(ma_bt):
	"""Việc nền. Trả số máy đã nhận."""
	from vagabond import diem_ban, doi_soat_ck, thong_bao

	g = frappe.db.get_value(BT, ma_bt, ["deposit", "description", "reference_number", "docstatus", "vgb_ma_sepay", "transaction_id"], as_dict=True)
	if not g or cint(g.docstatus) != 1 or flt(g.deposit) <= 0:
		return 0
	mo_ta = "%s %s" % (g.description or "", g.reference_number or "")
	ma, co_don = ma_trong(mo_ta, g.vgb_ma_sepay)
	b = _bill(ma)
	if co_don and not b:
		return 0
	khoa = doi_soat_ck.thuoc_tk(mo_ta, doi_soat_ck.bang_dau_he())[0]
	d = diem_cua(ma, b.vgb_quay if b else None, khoa, diem_ban.ds())
	if not d:
		return 0
	nguoi = _nguoi(d)
	if not nguoi or not _lan_dau(g.transaction_id or ma_bt):
		return 0
	nhan, can, nhieu = _da_nhan(ma, b) if b else (0, 0, False)
	du = can > 0 and nhan >= can - SAI_SO  # các khoản ghi một mã đã đủ thì khoản hai mã không còn đáng nhắc
	nhieu = co_don or (not du and (nhieu or chiem_sao_ke.ghi_nhieu_ma(mo_ta)))
	tieu_de, than = chu(ma, g.deposit, d.get("ten_ngan") or d.get("ten") or d["ma"], can if can > 0 and nhan else None, nhan, nhieu)
	return sum((thong_bao.gui(u, tieu_de, than, DUONG, "tien-quay-" + str(ma_bt), giu_phut=GIU_PHUT) or {}).get("gui") or 0 for u in nguoi)
