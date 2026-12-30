"""v1231 khoá app khi điện thoại chưa bật thông báo, trên ERPNext THẬT.

Luật bench #592: người, thiết bị, đăng ký thông báo do ca tự tạo; không tin nào ra ngoài, không đọc bản ghi thật."""

from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import thong_bao as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_bao_cham_cong_1079 import _tk
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung


@ca("v1231 thật: tình hình thông báo báo khoá theo công tắc, chỉ người có hồ sơ và khi hệ gửi được; đếm iPhone của đúng người, bỏ đăng ký hết dùng; mở app là nhớ máy ĐÃ DUYỆT, không nhớ máy chờ duyệt hay máy của người khác")
def _tinh_hinh():
	truoc, nho = frappe.session.user, []
	with _dung(so=2) as h, patch.object(cc, "_dat_ck_tb", nho.append), patch.object(tb, "_kiem_nguoi_nhan", lambda: None):
		toi, khac = _tk("Người thử"), _tk("Người khác")

		def dk(nguoi, ep, dung=1):
			d = frappe.get_doc({"doctype": tb.DT_DK, "nguoi": nguoi, "endpoint": ep + frappe.generate_hash(length=10), "khoa_p256dh": "gia", "khoa_auth": "gia", "con_dung": dung})
			d.insert(ignore_permissions=True)
			nen._DA_TAO.append((tb.DT_DK, d.name))

		def may(nv, ma, tt):
			d = frappe.get_doc({"doctype": cc.DT_TB, "nhan_vien": nv, "ho_ten": "Người thử", "ma": cc.ma_thiet_bi(ma), "trang_thai": tt})
			d.flags.vgb_cc_tb = True
			d.insert(ignore_permissions=True)
			nen._DA_TAO.append((cc.DT_TB, d.name))

		apple, fcm = "https://web.push.apple.com/GIA", "https://fcm.googleapis.com/fcm/send/GIA"
		dk(toi, fcm)
		dk(toi, apple, 0)
		dk(khac, apple)
		duyet, cho, nguoi_khac = "p" * 30, "q" * 30, "r" * 30
		may(h.nv[0], duyet, "Đã duyệt")
		may(h.nv[0], cho, "Chờ duyệt")
		may(h.nv[1], nguoi_khac, "Đã duyệt")
		khoa = {"push_khoa_cong_khai": "GIA"}
		try:
			frappe.set_user(toi)
			with patch.object(tb, "_cai_dat", lambda: khoa):
				doc = lambda *a: tb.tinh_hinh(*a)
				r = doc()
				la("bật công tắc", (r["khoa_app"], r["may_cua_toi"], r["may_iphone"]), (r["co_thu_vien"], 1, 0))
				h.cd["khoa_app_thong_bao"] = 0
				la("tắt công tắc", doc()["khoa_app"], 0)
				h.cd["khoa_app_thong_bao"] = 1
				khoa["push_khoa_cong_khai"] = ""
				la("hệ chưa có khoá gửi tin", doc()["khoa_app"], 0)
				khoa["push_khoa_cong_khai"] = "GIA"
				with patch.object(cc, "toi", lambda: None):
					la("chưa có hồ sơ", (doc(duyet)["khoa_app"], nho), (0, []))
				for ma in (cho, nguoi_khac, "la" * 15, "", None):
					doc(ma)
				la("máy chưa duyệt, máy người khác, máy lạ, không gửi mã", nho, [])
				doc(duyet)
				la("máy đã duyệt", nho, [duyet])
			frappe.set_user(truoc)
			dk(toi, apple)
			frappe.set_user(toi)
			la("iPhone còn dùng", tb.tinh_hinh()["may_iphone"], 1)
		finally:
			frappe.set_user(truoc)
