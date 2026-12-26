# -*- coding: utf-8 -*-
"""Bench v1072: khách đã xem, chạy THẬT trên MariaDB. Trang, khách, tin đều giả, mã theo giờ chạy; Cài đặt ở bản riêng;
chỉ chạm hội thoại do ca tạo. Không gọi ra ngoài."""

import time
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import get_datetime, now_datetime

from vagabond import da_xem as D, hop_thu_khach as H
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


@ca("1072 khách đã xem: ghi đúng mốc, chỉ tiến không lùi, không lẫn hội thoại; kênh tắt hoặc qua Pancake thì bỏ; khung chat đọc được")
def _():
	bay = int(time.time())
	trang = "KT1072%d" % bay
	gio = now_datetime().replace(microsecond=0)

	def ht(ma):
		return frappe.get_doc({"doctype": H.DT_HT, "kenh": "instagram", "khoa": H.t.khoa_hoi_thoai("instagram", trang, ma), "ma_kenh": trang,
			"ma_khach_kenh": ma, "ten_hien": "Khách Kiểm " + ma, "giai_doan": "Mới hỏi"}).insert(ignore_permissions=True).name

	def tin(h, ma, phut, chieu="Ra"):
		return frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": h, "chieu": chieu, "loai": "Chữ", "noi_dung": "tin " + ma, "ma_tin": H.t.khoa_tin("instagram", ma),
			"luc": gio - timedelta(minutes=phut), "nguon": "Sales" if chieu == "Ra" else "Khách", "trang_thai": "Đã gửi" if chieu == "Ra" else "Đã nhận"}).insert(ignore_permissions=True).name

	def xem(khach, ma, moc=None):
		goi = {"object": "instagram", "entry": [{"id": trang, "messaging": [{"sender": {"id": khach}, "recipient": {"id": trang},
			"timestamp": moc if moc is not None else bay * 1000, "read": {"mid": ma}}]}]}
		khong_nem("ghi đã xem", lambda: D.nhan(D.doc_meta, goi))

	def moc(h):
		x = frappe.db.get_value(H.DT_HT, h, "khach_xem_luc")
		return get_datetime(x) if x else None
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(H, "_kiem", lambda *a, **k: None):
		for o, v in (("bat", 1), ("ig_nhan", 1), ("ig_nguon", "Meta")):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		a, b = ht("a%d" % bay), ht("b%d" % bay)
		dai = "m" * 170 + str(bay)
		m1, m2 = tin(a, "m1-%d" % bay, 30), tin(a, dai, 20)
		tin(a, "k-%d" % bay, 10, "Vào")
		sua = frappe.db.get_value(H.DT_HT, a, "modified")
		la("gói lạ không làm cửa nhận nổ", khong_nem("gói lạ", lambda: D.nhan(D.doc_whatsapp, {"entry": ["x"]})), None)
		xem("a%d" % bay, dai)
		la("đúng giờ của tin đã xem, mã Instagram dài", moc(a), gio - timedelta(minutes=20))
		la("không đổi giờ sửa hội thoại", frappe.db.get_value(H.DT_HT, a, "modified"), sua)
		xem("a%d" % bay, "m1-%d" % bay)
		la("sự kiện cũ tới sau không kéo lùi", moc(a), gio - timedelta(minutes=20))
		la("khách khác không dính", moc(b), None)
		r = khong_nem("mở khung chat", lambda: H.mo(a)) or {}
		la("khung chat nhận mốc", r.get("da_xem"), {a: str(gio - timedelta(minutes=20))})
		dung("tin mang tên hội thoại để ghép", {x["hoi_thoai"] for x in r.get("tin") or []} == {a} and {m1, m2} <= {x["name"] for x in r["tin"]})
		la("chưa xem thì rỗng", H.mo(b).get("da_xem"), {})
		xem("b%d" % bay, "chua-co-ma", (bay - 5 * 86400) * 1000)
		la("mã lạ, mốc cũ nhiều ngày: không đoán", moc(b), None)
		xem("b%d" % bay, "chua-co-ma")
		dung("mã chưa kịp lưu: lấy giờ xem", moc(b) and abs((moc(b) - gio).total_seconds()) < 120)
		truoc = moc(a)
		tin(a, "m3-%d" % bay, 1)
		frappe.db.set_single_value(H.DT_CD, "ig_nguon", "Pancake", update_modified=False)
		xem("a%d" % bay, "m3-%d" % bay)
		la("đang nhận qua Pancake thì bỏ", moc(a), truoc)
		frappe.db.set_single_value(H.DT_CD, "ig_nguon", "Meta", update_modified=False)
		frappe.db.set_single_value(H.DT_CD, "ig_nhan", 0, update_modified=False)
		xem("a%d" % bay, "m3-%d" % bay)
		la("kênh tắt thì bỏ", moc(a), truoc)
		frappe.db.set_single_value(H.DT_CD, "ig_nhan", 1, update_modified=False)
		xem("la%d" % bay, "m3-%d" % bay)
		la("khách chưa có hội thoại: không tạo", frappe.db.count(H.DT_HT, {"ma_kenh": trang}), 2)


@ca("1072 khách đã xem: Messenger báo mốc của tin cuối đã đọc, khách đọc muộn hai ngày vẫn ghi đúng mốc tin; mốc quá 30 ngày thì bỏ")
def _():
	bay = int(time.time())
	trang, khach = "KTF1072%d" % bay, "f%d" % bay

	def xem(tuoi):
		goi = {"object": "page", "entry": [{"id": trang, "messaging": [{"sender": {"id": khach}, "recipient": {"id": trang}, "timestamp": bay * 1000,
			"read": {"watermark": (bay - tuoi) * 1000}}]}]}
		khong_nem("ghi đã xem", lambda: D.nhan(D.doc_meta, goi))
		return frappe.db.get_value(H.DT_HT, ten, "khach_xem_luc")
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		for o, v in (("bat", 1), ("fb_nhan", 1), ("fb_nguon", "Meta")):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		ten = frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": H.t.khoa_hoi_thoai("facebook", trang, khach), "ma_kenh": trang,
			"ma_khach_kenh": khach, "ten_hien": "Khách Kiểm Messenger", "giai_doan": "Mới hỏi"}).insert(ignore_permissions=True).name
		la("mốc 40 ngày trước: bỏ, không thành giờ hiện tại", xem(40 * 86400), None)
		moc = xem(2 * 86400)
		la("mốc hai ngày trước", str(moc), str(H._luc((bay - 2 * 86400) * 1000)))
		dung("không phải giờ hiện tại", moc and (now_datetime() - get_datetime(moc)).total_seconds() > 86400)
		la("mốc cũ hơn tới sau không kéo lùi", str(xem(3 * 86400)), str(moc))
