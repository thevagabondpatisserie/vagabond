# -*- coding: utf-8 -*-
"""v1189: khách chuyển khoản cho quầy thì điện thoại người đứng quầy trong ca báo.

Anh Việt 29/12/2026 14:14, sau khi bỏ Lark: "cả sale và cả quầy chứ nhỉ", "tiền mà về shinhan như kiểu tiền cà thẻ thì
đâu cần báo", "chỉ là báo những cái có giao dịch do các bạn làm thôi, số dư các bạn cũng không được xem".

  - Chỉ báo tiền VÀO có mã bill, hoặc vào tài khoản riêng của một điểm bán. Tiền thẻ Shinhan kết toán, khách sỉ trả nợ,
    tiền vào thẳng tài khoản công ty không mang hai dấu này nên không báo. Không ghi số dư.
  - Đơn đặt trước (mã VGB) báo riêng khi đủ tiền, không báo ở đây.
  - Người nhận: người khai ở Cài đặt điểm bán đang trong ca; không ai trong ca thì mọi người của điểm. Điểm Sales Online là vai Sales.
    Ngoài giờ bán chỉ báo người còn trong ca.
  - Gọi từ webhook SePay nên mỗi dòng tiền một lần; nạp bù sao kê cũ không báo. Chỉ báo, không chốt bill, không ghi sổ.
"""

import frappe
from frappe.utils import cint, flt

from vagabond import ma_bill, so_don_erp_thuan as don

BT = "Bank Transaction"
SI = "Sales Invoice"
DUONG = "/ban-tai-quay"
SALES = "SALES"
GIU_PHUT = 30
SAI_SO = 1


# ------------------------------------------------------------------ THUẦN

def ma_trong(mo_ta, ma_sepay=""):
	"""THUẦN: mã bill trong nội dung chuyển khoản; None là tiền của đơn đặt trước, không báo ở đây.
	ma_sepay: mã của tài khoản ảo theo đơn, SePay gửi riêng khi nội dung không có."""
	chu = ("%s %s" % (mo_ta or "", ma_sepay or "")).upper()
	if don.RE_MA.search(chu):
		return None
	m = ma_bill.RE_MA.search(chu)
	return m.group(0) if m else ""


def ghi_nhieu_ma(cac_mo_ta):
	"""THUẦN: có lần chuyển nào ghi hai mã bill khác nhau không. Có thì không biết tiền chia cho bill nào."""
	return any(len(set(ma_bill.RE_MA.findall(str(x or "").upper()))) > 1 for x in cac_mo_ta)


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


def chu(ma, tien, ten_diem, tong=None, da_nhan=0):
	"""THUẦN: (tiêu đề, thân). tong: tổng bill đã lưu, None khi bill chưa lưu hoặc không cộng được (một lần chuyển ghi hai mã)."""
	noi = (" tại %s" % ten_diem) if ten_diem else ""
	if not ma:
		return "Nhận %s" % don.vnd(tien), "Khách chuyển khoản%s, không ghi mã bill. Mở Bán tại quầy, bấm Dò tiền chuyển khoản." % noi
	tieu_de = "%s %s" % (ma, don.vnd(tien))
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


def _bill(ma):
	r = frappe.get_all(SI, filters={"custom_pancake_display_id": ma, "docstatus": ["<", 2], "vgb_huy": 0},
		fields=["name", "vgb_quay", "grand_total"], order_by="creation desc", limit_page_length=1) if ma else []
	return r[0] if r else None


def _da_nhan(ma):
	"""Tổng đã nhận của bill; 0 khi chưa có hoặc có lần chuyển ghi nhiều mã, để không nói đủ hay thiếu.
	Phép cộng chung chỉ dò đúng mã đang hỏi nên không tự thấy mã thứ hai."""
	from vagabond import ban_hang

	o = ban_hang._sepay_bill(ma) or {}
	gd = frappe.get_all(BT, filters={"name": ["in", o["gd"]]}, fields=["description", "reference_number"]) if o.get("gd") else []
	return 0 if ghi_nhieu_ma("%s %s" % (g.description or "", g.reference_number or "") for g in gd) else flt(o.get("nhan"))


def _nguoi(d):
	"""Người nhận của một điểm bán, cùng phép chọn ca với chuông chat."""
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
	return chuong_chat.chon_nguoi(ds, trong_ca, set())


def bao(ma_bt):
	"""Việc nền. Trả số máy đã nhận."""
	from vagabond import diem_ban, doi_soat_ck, thong_bao

	g = frappe.db.get_value(BT, ma_bt, ["deposit", "description", "reference_number", "docstatus", "vgb_ma_sepay"], as_dict=True)
	if not g or cint(g.docstatus) != 1 or flt(g.deposit) <= 0:
		return 0
	mo_ta = "%s %s" % (g.description or "", g.reference_number or "")
	ma = ma_trong(mo_ta, g.vgb_ma_sepay)
	if ma is None:
		return 0
	b = _bill(ma)
	khoa = doi_soat_ck.thuoc_tk(mo_ta, doi_soat_ck.bang_dau_he())[0]
	d = diem_cua(ma, b.vgb_quay if b else None, khoa, diem_ban.ds())
	if not d:
		return 0
	nhan = _da_nhan(ma) if b else 0
	tieu_de, than = chu(ma, g.deposit, d.get("ten_ngan") or d.get("ten") or d["ma"], b.grand_total if b and nhan else None, nhan)
	return sum((thong_bao.gui(u, tieu_de, than, DUONG, "tien-quay-" + str(ma_bt), giu_phut=GIU_PHUT) or {}).get("gui") or 0 for u in _nguoi(d))
