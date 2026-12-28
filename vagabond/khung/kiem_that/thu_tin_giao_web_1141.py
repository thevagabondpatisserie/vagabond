# -*- coding: utf-8 -*-
"""Bench v1141: tin Zalo đang giao cho đơn web, chạy THẬT trên MariaDB. Đơn web, Vận đơn đều giả; lưới chỉ soát Vận đơn
của ca (`chi`); hàm gọi Zalo thay bằng bản giả; không đường ghi sổ."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import get_datetime, nowdate

from vagabond import tin_giao_web as W, tin_xac_nhan_don as X, zalo
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu

THAM_SO = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "ma_don", "khung_gio", "ma_theo_doi")]


def _bo(so, khoa, don=None, **vd):
	"""Một đơn web giả đã vào Pancake và Vận đơn nối theo mã Pancake."""
	pid = "KT1141-%s-%d" % (khoa, so)
	w = frappe.new_doc(X.DT)
	w.update({"trang_thai": "Da nhan", "thanh_toan": "bank", "tien_banh": 300000, "tu_lay": 0, "ho_ten": "Khách Giả 1141",
		"dien_thoai": "0900001141", "pancake_id": pid, "pancake_display_id": "9%d1141" % so})
	w.update(don or {})
	d = {"doctype": "Van Don", "ngay_giao": nowdate(), "ma_don": "KT1141X%s%d" % (khoa, so), "pancake_id": pid, "khach": "Khách giả",
		"sdt": "0900001141", "dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "shipper": "Administrator", "trang_thai": "Đang giao",
		"tag_gio": "9h - 11h"}
	d.update(vd)
	return _luu(w).name, _luu(frappe.get_doc(d)).name


@ca("1141 thật: đơn web đã phân công thì người đặt nhận đúng một tin Zalo có mã theo dõi của Vận đơn; đi BE cũng có; đơn huỷ, tự lấy, chưa phân công thì không; quét lại không gửi thêm")
def _():
	khoa = frappe.generate_hash(length=8).upper()
	goi = []

	def gui_gia(cfg, so, mau, data, dau):
		goi.append((so, data, frappe.db.get_value(X.DT, dau[len("vgb-gh-"):], W.O_TT)))
		return {"error": 0}

	def luc(gio):
		return get_datetime("%s %s" % (nowdate(), gio))
	bo = [_bo(1, khoa), _bo(2, khoa, kenh="BE", shipper=None), _bo(3, khoa, {"trang_thai": "Da huy"}), _bo(4, khoa, {"tu_lay": 1}),
		_bo(5, khoa, trang_thai="Chờ giao", shipper=None)]
	cua_ca = [v for _w, v in bo]
	with patch.object(W, "_mau", lambda: "700001"), patch.object(zalo, "gui_mau", gui_gia), \
			patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}):
		with patch.object(W, "_bay_gio", lambda: luc("07:30:00")):
			la("chưa tới giờ", (khong_nem("quét sớm", lambda: W.quet(cua_ca)), goi), (0, []))
		with patch.object(W, "_bay_gio", lambda: luc("08:30:00")):
			la("hai tin", khong_nem("quét", lambda: W.quet(cua_ca)), 2)
			la("quét lại không gửi thêm", (W.quet(cua_ca), len(goi)), (0, 2))
			la("bản mới trong bộ nhớ không đổi trạng thái đơn", frappe.db.get_value(X.DT, bo[0][0], "trang_thai"), "Da nhan")
	la("đúng số người đặt, đã ghi Đang gửi trước khi gọi", sorted({(a, c) for a, _b, c in goi}), [("84900001141", "Dang gui")])
	la("mã theo dõi là của đúng Vận đơn", sorted(b["ma_theo_doi"] for _a, b, _c in goi),
		sorted(frappe.db.get_value("Van Don", v, "ma_theo_doi") for v in cua_ca[:2]))
	dung("khung giờ có ngày", all(b["khung_gio"].startswith("9h - 11h, ") for _a, b, _c in goi))
	la("trạng thái từng đơn", [frappe.db.get_value(X.DT, w, W.O_TT) or "" for w, _v in bo], ["Da gui", "Da gui", "", "", ""])
	dung("có giờ gửi", frappe.db.get_value(X.DT, bo[0][0], W.O_LUC))
	dung("dữ liệu tin đọc được", json.dumps(goi[0][1], ensure_ascii=False))
