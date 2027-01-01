# -*- coding: utf-8 -*-
"""v1372 (khách sót đơn 30/12/2026): thẻ, câu chào do trang tự bật từng bị tính là tiệm đã trả lời, nên khách rời danh sách chờ.

1. Mọi thẻ rỗng cũ ghi lại đúng là tin tự động của trang, không còn hiện "[Chữ]". Chỉ đổi nhãn, không đổi giờ, không gửi gì.
2. Khách nhắn trong 7 ngày gần đây, sau đó chỉ có tin tự động: đưa trở lại Chưa trả lời. Khách đã được đáp ở kênh khác cùng hồ sơ thì thôi.
"""

import frappe
from frappe.utils import add_days, get_datetime, now_datetime

from vagabond import chat_rieng
from vagabond import hop_thu_khach as H

NGAY = 7


def execute(chi=None):
	"""chi: chỉ xét các hội thoại này (ca kiểm trên bench)."""
	t = H.t
	loc = {"chieu": "Ra", "nguon": "Trang hoặc Pancake"}
	if chi is not None:
		loc["hoi_thoai"] = ["in", list(chi) or ["__khong__"]]
	nhan = {"nguon": "Hệ thống", "nguoi_gui": t.TU_BAT}
	for x in frappe.get_all(H.DT_TIN, filters=dict(loc, loai="Chữ", noi_dung=["is", "not set"], tep=["is", "not set"]), pluck="name", limit_page_length=0):
		frappe.db.set_value(H.DT_TIN, x, dict(nhan, noi_dung=t.CHU_TU_BAT), update_modified=False)
	return [ht for ht in _nghi(chi) if _tra_lai(ht, nhan)]


def _nghi(chi):
	loc = {"cho_tra_loi": 0, "luu_tru": 0, "khong_nhan": 0, "kenh": ["!=", chat_rieng.RIENG], "khach_nhan_cuoi": [">=", add_days(now_datetime(), -NGAY)]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or ["__khong__"]]
	return [x.name for x in frappe.get_all(H.DT_HT, filters=loc, fields=["name", "ma_khach_kenh"], limit_page_length=0) if not H.P.la_nhom(x.ma_khach_kenh)]


def _tra_lai(ht, nhan):
	"""Hội thoại mà sau tin khách cuối chỉ có tin tự động thì đưa lại Chưa trả lời. Trả 1 khi có đổi."""
	from vagabond import gop_kenh

	t = H.t
	h = frappe.db.get_value(H.DT_HT, ht, ["name", "kenh", "khach", "khach_nhan_cuoi", "so_chua_doc"], as_dict=True)
	moc = get_datetime(h.khach_nhan_cuoi)
	sau = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "trang_thai": ["in", ["Đã gửi", "Đang gửi"]], "luc": [">=", moc]},
		fields=["name", "loai", "noi_dung", "tep", "luc", "nguon", "nguoi_gui"], limit_page_length=0)
	may = [x for x in sau if x.nguoi_gui == t.TU_BAT or (x.nguon == "Trang hoặc Pancake"
		and t.la_tu_bat(h.kenh, x.loai, x.noi_dung, x.tep, (get_datetime(x.luc) - moc).total_seconds()))]
	if not may or len(may) < len(sau):
		return 0
	khac = gop_kenh.nhom(ht, h.khach)[1:]
	if khac and frappe.db.exists(H.DT_TIN, {"hoi_thoai": ["in", khac], "chieu": "Ra", "trang_thai": "Đã gửi", "nguon": ["in", H.TIEM_DAP], "luc": [">=", moc]}):
		return 0
	for x in may:
		if x.nguoi_gui != t.TU_BAT:
			frappe.db.set_value(H.DT_TIN, x.name, nhan, update_modified=False)
	cuoi = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Vào"}, fields=["noi_dung", "loai", "luc"], order_by="luc desc, creation desc", limit_page_length=1)
	gt = {"cho_tra_loi": 1, "so_chua_doc": max(1, int(h.so_chua_doc or 0))}
	if cuoi:
		gt.update({"tin_cuoi": t.xem_truoc("Vào", cuoi[0].noi_dung, cuoi[0].loai), "tin_cuoi_luc": cuoi[0].luc, "tin_cuoi_chieu": "Vào"})
	frappe.db.set_value(H.DT_HT, ht, gt, update_modified=False)
	return 1
