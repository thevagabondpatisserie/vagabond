# -*- coding: utf-8 -*-
"""v1159: máy báo Sales trong ca khi đơn sắp tới giờ mà chưa ai nhận giao, chưa gắn điểm lấy.

Anh Việt 28/12/2026 16:36 hỏi "Máy có giúp được gì trong phần này triệt để thêm không?" sau khi Sales xin mọi đơn trong
ngày, kể cả đơn chờ trả tiền, nằm ở ô Cần phân công "để không bị miss đơn".

  - Danh sách đơn lấy đúng từ màn Đơn hàng (so_don.danh_sach), nên máy báo và màn luôn cùng một luật.
  - Còn NHAC_PHUT phút tới khung giờ thì báo, gộp mọi đơn trong một thông báo, mỗi đơn một lần; dời giờ thì báo lại.
  - Chỉ thông báo trên điện thoại cho người trong ca, không vào nhóm Zalo. Không ghi tên khách: màn khoá ai cũng đọc được.
  - Chỉ nhắc, không chặn, không tự phân công.
"""

import frappe

from vagabond import chong_nham

NHAC_PHUT = 60
# Quá giờ lâu hơn chừng này thì thôi báo, dòng báo trễ trên màn đã nói.
QUA_PHUT = 60
DUONG = "/quan-ly-don-hang-dat-truoc"
TAG = "chua-phan-cong"


def chon(rows):
	"""THUẦN: đơn phải báo. con_phut do so_don chốt, chỉ có ở đơn chưa ai nhận."""
	return [r for r in rows or [] if r.get("con_phut") is not None and -QUA_PHUT <= r["con_phut"] <= NHAC_PHUT and (r.get("vdo") or {}).get("name")]


def hen(r):
	"""THUẦN: đơn hẹn lúc nào, để dời giờ thì báo lại."""
	return "%s %s" % (str(r.get("ngay") or "")[:10], r.get("gio") or "")


def chu(ds):
	"""THUẦN: (tiêu đề, thân). Tiêu đề iPhone chỉ hiện khoảng 20 chữ nên số đơn đứng đầu."""
	som = min(ds, key=lambda r: r["con_phut"])
	n = som["con_phut"]
	than = "Sớm nhất %s, %s." % (som.get("gio") or "hôm nay", "còn %d phút" % n if n > 0 else "đã tới giờ")
	tra = sum(1 for r in ds if r.get("tt") == "cho_tt")
	if tra:
		than += " %d đơn khách chưa trả tiền." % tra
	return "%d đơn chưa phân công" % len(ds), than + " Bấm để mở Đơn hàng."


def _giu(ds):
	"""Khoá vận đơn, bỏ đơn vừa có người nhận hoặc đã báo, ghi đã báo TRƯỚC khi gửi. Trả các đơn còn phải báo."""
	theo = {r["vdo"]["name"]: r for r in ds}
	ra = []
	for d in frappe.db.sql("""select name, ban_chup, shipper, booking_id, diem_pickup, trang_thai from `tabVan Don`
		where name in %(ten)s order by name for update""", {"ten": tuple(theo)}, as_dict=True):
		r = theo[d.name]
		if d.shipper or d.booking_id or d.diem_pickup or d.trang_thai != "Chờ giao" or not chong_nham.can_nhac(d.ban_chup, hen(r)):
			continue
		frappe.db.set_value("Van Don", d.name, "ban_chup", chong_nham.ghi_nhac(d.ban_chup, hen(r)), update_modified=False)
		ra.append(r)
	return ra


def nhac(rows):
	"""Báo một lượt từ các dòng của màn Đơn hàng. Trả số đơn vừa báo."""
	from vagabond import chuong_chat, thong_bao

	ds = chon(rows)
	ds = _giu(ds) if ds else []
	if not ds:
		return 0
	tieu_de, than = chu(ds)
	for u in chuong_chat.chon_nguoi(chuong_chat._sales(), chuong_chat._dang_lam(frappe.utils.now_datetime()), set()):
		thong_bao.gui(u, tieu_de, than, DUONG, TAG)
	return len(ds)


def quet():
	"""Lịch 15 phút một lần, trong giờ bán."""
	from vagabond import chuong_chat, so_don

	if not chuong_chat.GIO_TU <= frappe.utils.now_datetime().hour < chuong_chat.GIO_DEN:
		return 0
	nay = frappe.utils.nowdate()
	n = nhac(so_don.danh_sach(nay, nay)["rows"])
	frappe.db.commit()
	return n
