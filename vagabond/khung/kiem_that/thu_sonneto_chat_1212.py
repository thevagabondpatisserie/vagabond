# -*- coding: utf-8 -*-
"""Bench v1212: tin Facebook, Instagram của Sonneto vào Madeleine, chạy THẬT trên MariaDB. Trang, khách, tin đều giả, mã theo
giờ chạy; Cài đặt đọc ghi ở bản riêng; không gọi Meta; không ghi sổ, không kho."""

import time
from unittest.mock import patch

import frappe
import requests

from vagabond import hop_thu_khach as H, hop_thu_thuan as t, kenh_sonneto as SO, mxh, tin_tu_dong as TD, tro_ly_hoc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


@ca("1212 Sonneto: đăng ký ghi mã Trang; hai Trang trong một gói ra hai kênh; Sales trả lời được, máy thì không; trợ lý không đọc, không học")
def _():
	bay = int(time.time())
	trang, ig, tv = "81%d" % bay, "82%d" % bay, "83%d" % bay
	da_gui = []

	class Req:
		@staticmethod
		def post(url, **k):
			class R:
				content = b"x"
				json = staticmethod(lambda: {"success": True})
			return R

	def goi(vat, *ds):
		return {"object": vat, "entry": [{"id": m, "messaging": [{"sender": {"id": "9%d" % bay}, "recipient": {"id": m}, "timestamp": bay * 1000,
			"message": {"mid": "kt1212-%s-%s" % (vat, m), "text": "Bánh còn không, số 0398000212"}}]} for m in ds]}
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(requests, "post", Req.post), patch.object(requests, "get", side_effect=AssertionError("ca không được gọi mạng")), \
			patch.object(mxh, "_trang_hieu", lambda c, h: {"id": trang, "ten": "Trang Giả", "token": "x", "ig": {"id": ig, "username": "gia"}}), \
			patch.object(H, "_gui_kenh", lambda h, *a, **k: da_gui.append(h.kenh) or "ra-%d-%d" % (bay, len(da_gui))):
		la("đăng ký", (khong_nem("đăng ký", lambda: H.dang_ky_trang("sonneto")) or {}).get("ok"), 1)
		c = H.cd()
		la("mã đã ghi vào Cài đặt", (c.get(SO.O_TRANG), c.get(SO.O_IG)), (trang, ig))
		for o in ("bat", "fb_nhan", "fbso_nhan", "fbso_gui", "igso_nhan", "tro_ly_bat", "goi_y_bat"):
			frappe.db.set_single_value(H.DT_CD, o, 1, update_modified=False)
		frappe.db.set_single_value(H.DT_CD, "igso_gui", 0, update_modified=False)
		frappe.db.set_single_value(H.DT_CD, "fb_nguon", "Meta", update_modified=False)
		bang = SO.bang_ma(c.get(SO.O_TRANG), c.get(SO.O_IG))
		for g in (goi("page", tv, trang), goi("instagram", ig)):
			for x in t.doc_meta(g, bang):
				dung("ghi tin %s" % x["kenh"], khong_nem("ghi tin", lambda x=x: H.ghi_tin(x)))
		ht = {m: frappe.db.get_value(H.DT_HT, {"ma_kenh": m}, ["name", "kenh", "sdt", "goi_y_cho"], as_dict=True) or {} for m in (tv, trang, ig)}
		la("ba kênh", [ht[m].get("kenh") for m in (tv, trang, ig)], ["facebook", SO.FB, SO.IG])
		la("số khách gõ vẫn lưu", ht[trang].get("sdt"), "0398000212")
		la("trợ lý không hẹn đọc chat Sonneto", (ht[trang].get("goi_y_cho"), ht[ig].get("goi_y_cho")), (None, None))
		la("bộ lọc kênh thấy đúng", [x["name"] for x in H.danh_sach(so_ngay=0, kenh=SO.FB, tim="0398000212")["ds"]], [ht[trang].name])
		la("Sales trả lời", (H.gui_trong_khoa(ht[trang].name, "Dạ còn ạ.", "Sales", frappe.session.user, "s%d" % bay)["ok"], da_gui), (1, [SO.FB]))
		la("máy không tự gửi", (H.gui_trong_khoa(ht[trang].name, "Dạ còn ạ.", "Trợ lý", "", "m%d" % bay)["ok"], len(da_gui)), (0, 1))
		try:
			H.gui_trong_khoa(ht[ig].name, "Dạ còn ạ.", "Sales", frappe.session.user, "i%d" % bay)
			dung("Instagram Sonneto chưa bật Trả lời phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("Instagram Sonneto chưa bật Trả lời bị chặn, câu báo nêu đúng kênh", "Instagram Sonneto" in str(e))
		la("chưa gọi kênh", len(da_gui), 1)
		la("không mời khách Sonneto đánh giá Google", TD.danh_gia(ht[trang].name)["duoc"], 0)
		ma = TD.T.MA[0]
		with patch.object(TD, "cai", lambda c_: {"tin": {ma: {"bat": 1}}}):
			la("tin tự động không gửi", TD.gui_su_kien(ma, ht[trang].name, {}, "td%d" % bay), "sonneto")
		cau = frappe.db.get_value(H.DT_TIN, {"hoi_thoai": ht[trang].name, "chieu": "Ra"}, "name")
		try:
			tro_ly_hoc.luu_cau_mau(cau)
			dung("câu mẫu từ Sonneto phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("câu mẫu từ Sonneto bị chặn", "Sonneto" in str(e))
