# -*- coding: utf-8 -*-
"""v1372 (khách sót đơn 30/12/2026): thẻ, câu chào do trang tự bật từng bị tính là tiệm đã trả lời, nên khách rời danh sách chờ.

1. Mọi thẻ rỗng cũ ghi lại đúng là tin tự động của trang, không còn hiện "[Chữ]". Chỉ đổi nhãn, không đổi giờ, không gửi gì.
2. Khách nhắn trong 7 ngày gần đây, sau đó chỉ có tin tự động: đưa trở lại Chưa trả lời. Khách đã được đáp ở kênh khác cùng hồ sơ, hay Sales đã lên đơn sau tin đó thì thôi.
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


def _tin_tu(ht, moc):
	"""Tin của hội thoại từ lúc moc, cũ trước mới sau. Chiều Ra chỉ lấy tin đã hay đang gửi."""
	ds = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "luc": [">=", moc]},
		fields=["name", "chieu", "loai", "noi_dung", "tep", "luc", "nguon", "nguoi_gui", "trang_thai"], order_by="luc asc, creation asc", limit_page_length=0)
	return [x for x in ds if x.chieu == "Vào" or x.trang_thai in ("Đã gửi", "Đang gửi")]


def tach(kenh, ds, khach):
	"""THUẦN: tách tin chiều Ra thành (tự động của trang, tiệm trả lời thật). khach: lúc khách nhắn gần nhất trước ds, None khi không rõ.
	Tin Hệ thống tự báo (ngoài giờ, trạng thái đơn) không phải câu trả lời, như H._tra_loi_cuoi."""
	may, that = [], []
	for x in ds:
		luc = get_datetime(x["luc"])
		if x["chieu"] == "Vào":
			khach = luc
		elif x.get("nguoi_gui") == H.t.TU_BAT or (x["nguon"] == "Trang hoặc Pancake" and H.t.la_tu_bat(
				kenh, x.get("loai"), x.get("noi_dung"), x.get("tep"), (luc - khach).total_seconds() if khach else None)):
			may.append(x)
		elif x["nguon"] in H.TIEM_DAP:
			that.append(x)
	return may, that


def _tra_lai(ht, nhan):
	"""Hội thoại mà sau tin khách cuối chỉ có tin tự động thì đưa lại Chưa trả lời. Trả 1 khi có đổi."""
	from vagabond import gop_kenh

	t = H.t
	h = frappe.db.get_value(H.DT_HT, ht, ["name", "kenh", "khach", "khach_nhan_cuoi", "so_chua_doc"], as_dict=True)
	moc = get_datetime(h.khach_nhan_cuoi)
	may, that = tach(h.kenh, _tin_tu(ht, moc), moc)
	if that or not may:
		return 0
	# Kênh khác cùng hồ sơ: cũng phải bỏ tin tự động của kênh đó ra, không thì hai kênh cùng có câu chào sẽ che lẫn nhau (Codex #1449).
	nhom = gop_kenh.nhom(ht, h.khach)
	if frappe.db.exists("Vagabond Don Hop Thu", {"hoi_thoai": ["in", nhom], "trang_thai": "Đã lên đơn", "gui_luc": [">=", moc]}):
		# Sales lên đơn luôn, khách chỉ nhận tin xác nhận của Hệ thống: việc đã xong.
		return 0
	for k in nhom[1:]:
		truoc = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": k, "chieu": "Vào", "luc": ["<", moc]}, pluck="luc", order_by="luc desc", limit_page_length=1)
		if tach(frappe.db.get_value(H.DT_HT, k, "kenh"), _tin_tu(k, moc), get_datetime(truoc[0]) if truoc else None)[1]:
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
