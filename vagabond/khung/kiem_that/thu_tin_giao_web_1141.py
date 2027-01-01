# -*- coding: utf-8 -*-
"""Bench v1141: tin Zalo đang giao cho đơn web, chạy THẬT trên MariaDB. Đơn web, Vận đơn đều giả; lưới chỉ soát Vận đơn
của ca (`chi`); hàm gọi Zalo thay bằng bản giả; không đường ghi sổ."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import get_datetime, nowdate

from vagabond import hop_thu_don as D, hop_thu_khach as H, kenh_khach, tin_giao_web as W, tin_tu_dong as TD, tin_xac_nhan_don as X, zalo
from vagabond.khung.kiem_that import nen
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


@ca("1141 thật: đơn web đã phân công thì người đặt nhận đúng một tin Zalo có mã theo dõi của Vận đơn; đi BE, hẹn tự lấy rồi đổi sang giao cũng có; đơn huỷ, tự lấy, chưa phân công, chờ Sales xác nhận thì không; quét lại không gửi thêm")
def _():
	khoa = nen.ma_chu()
	goi = []

	def gui_gia(cfg, so, mau, data, dau):
		goi.append((so, data, frappe.db.get_value(X.DT, dau[len("vgb-gh-"):], W.O_TT)))
		return {"error": 0}

	def luc(gio):
		return get_datetime("%s %s" % (nowdate(), gio))
	bo = [_bo(1, khoa), _bo(2, khoa, kenh="BE", shipper=None), _bo(3, khoa, {"trang_thai": "Da huy"}), _bo(4, khoa, {"tu_lay": 1}, kenh="Khách tự lấy", trang_thai="Chờ khách lấy", shipper=None),
		_bo(5, khoa, trang_thai="Chờ giao", shipper=None), _bo(6, khoa, {"vgb_cho_xn": "Cho xac nhan"}),
		_bo(7, khoa, {"tu_lay": 1}, kenh="BE", shipper=None)]  # hẹn tự lấy rồi đổi sang giao tận nơi
	cua_ca = [v for _w, v in bo]
	with patch.object(W, "_mau", lambda: "700001"), patch.object(zalo, "gui_mau", gui_gia), \
			patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}):
		with patch.object(W, "_bay_gio", lambda: luc("07:30:00")):
			la("chưa tới giờ", (khong_nem("quét sớm", lambda: W.quet(cua_ca)), goi), (0, []))
		with patch.object(W, "_bay_gio", lambda: luc("08:30:00")):
			la("ba tin", khong_nem("quét", lambda: W.quet(cua_ca)), 3)
			la("quét lại không gửi thêm", (W.quet(cua_ca), len(goi)), (0, 3))
			la("bản mới trong bộ nhớ không đổi trạng thái đơn", frappe.db.get_value(X.DT, bo[0][0], "trang_thai"), "Da nhan")
	la("đúng số người đặt, đã ghi Đang gửi trước khi gọi", sorted({(a, c) for a, _b, c in goi}), [("84900001141", "Dang gui")])
	la("mã theo dõi là của đúng Vận đơn", sorted(b["ma_theo_doi"] for _a, b, _c in goi),
		sorted(frappe.db.get_value("Van Don", v, "ma_theo_doi") for v in cua_ca[:2] + cua_ca[6:]))
	dung("khung giờ có ngày", all(b["khung_gio"].startswith("9h - 11h, ") for _a, b, _c in goi))
	la("trạng thái từng đơn", [frappe.db.get_value(X.DT, w, W.O_TT) or "" for w, _v in bo], ["Da gui", "Da gui", "", "", "", "", "Da gui"])
	dung("có giờ gửi", frappe.db.get_value(X.DT, bo[0][0], W.O_LUC))
	dung("dữ liệu tin đọc được", json.dumps(goi[0][1], ensure_ascii=False))


@ca("1141 thật (Codex #1134): đơn web từ khung chat, tin chat chờ thì đợi, chat đã gửi thì bỏ, chat hỏng hay tắt thì đi Zalo; Zalo đã gửi thì việc nền của chat không gửi thêm")
def _():
	khoa = nen.ma_chu()
	goi = []
	gio = get_datetime("%s 08:30:00" % nowdate())

	def bo(so):
		w, v = _bo(so, khoa)
		pid, ma = frappe.db.get_value("Van Don", v, ["pancake_id", "ma_don"])
		ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1141-%s-%d" % (khoa, so), "ma_khach_kenh": "k%s%d" % (khoa, so),
			"ten_hien": "Khách Giả 1141", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
		d = _luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma, "don_pancake": pid, "tong": 300000,
			"du_lieu": json.dumps({"khung_gio": "9h - 11h", "ngay": nowdate()}, ensure_ascii=False)})).name
		return w, v, ht, d

	def tin(b, trang_thai):
		_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": b[2], "chieu": "Ra", "noi_dung": "Tin giả", "luc": gio, "nguon": "Hệ thống",
			"trang_thai": trang_thai, "khoa_gui": "td:dg:" + b[1]}))

	def bat(x):
		frappe.db.set_single_value(H.DT_CD, "tin_tu_dong", json.dumps({"tin": {"goi_xe": {"bat": x}, "dang_giao": {"bat": x}}}), update_modified=False)
	with nen.singles_rieng(H.DT_CD), patch.object(W, "_mau", lambda: "700001"), patch.object(W, "_bay_gio", lambda: gio), \
			patch.object(zalo, "gui_mau", lambda c, so, m, data, dau: goi.append(dau) or {"error": 0}), \
			patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}):
		bat(1)
		cho, da, hong = bo(1), bo(2), bo(3)
		tin(da, "Đã gửi")
		tin(hong, "Lỗi")
		ba = [cho[1], da[1], hong[1]]
		la("chỉ đơn có tin chat hỏng đi Zalo", (khong_nem("quét", lambda: W.quet(ba)), goi), (1, ["vgb-gh-" + hong[0]]))
		la("trạng thái", [frappe.db.get_value(X.DT, b[0], W.O_TT) or "" for b in (cho, da, hong)], ["", "Bo qua", "Da gui"])
		la("việc nền của chat: đơn đang chờ thì gửi, đơn Zalo đã gửi thì thôi",
			[khong_nem("còn giao", lambda: TD._con_giao("dang_giao", b[1], b[3], "td:dg:" + b[1])) for b in (cho, hong)], [True, False])
		bat(0)
		la("tắt tin chat thì đơn đang chờ đi Zalo", (W.quet(ba), len(goi)), (1, 2))
		huy, mat = bo(4), bo(5)
		frappe.db.set_value(D.DT, huy[3], "huy_luc", gio)
		la("đơn chat đã huỷ thì tắt chat cũng không đi Zalo", (W.quet([huy[1]]), len(goi)), (0, 2))
		with patch.object(zalo, "gui_mau", lambda *a, **k: {"error": -1}):
			khong_nem("Zalo mất phản hồi", lambda: W.quet([mat[1]]))
		la("ghi Chưa rõ", frappe.db.get_value(X.DT, mat[0], W.O_TT), W.TT_CHUA_RO)
		bat(1)
		la("bật lại chat vẫn không gửi thêm", TD._con_giao("dang_giao", mat[1], mat[3], "td:dg:" + mat[1]), False)


@ca("1244 thật: khách web không dùng Zalo thì nhận link qua WhatsApp đúng một lần, ghi Đã gửi kèm lý do; WhatsApp cũng từ chối thì ghi Lỗi, không gọi lại")
def _():
	khoa = nen.ma_chu()
	goi = []
	gio = get_datetime("%s 08:30:00" % nowdate())
	bo = [_bo(1, khoa), _bo(2, khoa)]

	def wa(c, so, loai, gt):
		goi.append((so, loai, gt["ma_theo_doi"]))
		return (True, "") if len(goi) == 1 else (False, "Mẫu chưa duyệt")
	with patch.object(W, "_mau", lambda: "700001"), patch.object(W, "_bay_gio", lambda: gio), \
			patch.object(zalo, "gui_mau", lambda *a, **k: {"error": -118}), patch.object(kenh_khach, "gui_du_phong", wa), \
			patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}):
		la("một tin tới khách", khong_nem("quét đơn một", lambda: W.quet([bo[0][1]])), 1)
		la("đơn hai không tới", khong_nem("quét đơn hai", lambda: W.quet([bo[1][1]])), 0)
		la("quét lại không gửi thêm", (W.quet([v for _w, v in bo]), len(goi)), (0, 2))
	la("đúng số, đúng link từng đơn", goi, [("84900001141", "dang_giao", frappe.db.get_value("Van Don", v, "ma_theo_doi")) for _w, v in bo])
	la("trạng thái", [frappe.db.get_value(X.DT, w, W.O_TT) for w, _v in bo], ["Da gui", "Loi"])
	dung("ghi rõ kênh", "WhatsApp" in frappe.db.get_value(X.DT, bo[0][0], W.O_LOI))


@ca("1244 thật: đơn chat không có đơn web, khung chat không gửi được thì Zalo tới số người đặt đúng một lần, ghi dấu trên Vận đơn, chat thôi gửi; chat còn chờ thì đợi")
def _():
	khoa = nen.ma_chu()
	goi = []
	gio = get_datetime("%s 08:30:00" % nowdate())

	def bo(so, dong):
		w, v = _bo(so, khoa)
		pid, ma = frappe.db.get_value("Van Don", v, ["pancake_id", "ma_don"])
		frappe.db.set_value(X.DT, w, "pancake_id", "", update_modified=False)  # đơn chat thường: không đơn web nào mang mã này
		frappe.db.set_value("Van Don", v, {"sdt_dat": "0900001244", "sdt": "0900009999", "khach": "Khách Giả 1244"}, update_modified=False)
		ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1244-%s-%d" % (khoa, so), "ma_khach_kenh": "c%s%d" % (khoa, so),
			"ten_hien": "Khách Giả 1244", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
		d = _luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma, "don_pancake": pid, "tong": 300000,
			"du_lieu": json.dumps({"khung_gio": "9h - 11h", "ngay": nowdate()}, ensure_ascii=False)})).name
		if dong:
			_luu(frappe.get_doc(dict({"doctype": H.DT_TIN, "hoi_thoai": ht, "noi_dung": "Tin giả", "luc": gio, "nguon": "Hệ thống",
				"khoa_gui": "td:dg:" + v}, **dong)))
		return v, ht, d
	with nen.singles_rieng(H.DT_CD), patch.object(W, "_mau", lambda: "700001"), patch.object(W, "_bay_gio", lambda: gio), \
			patch.object(zalo, "gui_mau", lambda c, so, m, data, dau: goi.append((so, dau, data["ma_don"])) or {"error": 0}), \
			patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}):
		frappe.db.set_single_value(H.DT_CD, "tin_tu_dong", json.dumps({"tin": {"goi_xe": {"bat": 1}, "dang_giao": {"bat": 1}}}), update_modified=False)
		cho, chan = bo(1, None), bo(2, {"chieu": "Nội bộ", "trang_thai": "Đã nhận"})
		hai = [cho[0], chan[0]]
		la("một tin", khong_nem("quét", lambda: W.quet(hai)), 1)
		la("đúng số người đặt, đúng Vận đơn", goi, [("84900001244", "vgb-gh-" + chan[0], frappe.db.get_value(D.DT, chan[2], "ma_don"))])
		la("quét lại không gửi thêm", (W.quet(hai), len(goi)), (0, 1))
		la("dấu trên Vận đơn", [frappe.db.get_value("Van Don", v, W.VD_TT) or "" for v in hai], ["", "Da gui"])
		dung("Sales thấy dòng ghi trong khung chat", frappe.db.exists(H.DT_TIN, {"hoi_thoai": chan[1], "khoa_gui": "td:zl:" + chan[0], "chieu": "Nội bộ"}))
		la("việc nền của chat", [TD._con_giao("dang_giao", b[0], b[2], "td:dg:" + b[0]) for b in (cho, chan)], [True, False])
		# Codex #1367: hẹn giao lại thì tin lượt cũ không tính cho lượt mới, ở cả khung chat, Zalo dự phòng lẫn tin hỏi trước giao.
		v, ht, d = cho
		tin = lambda khoa_gui, **o: _luu(frappe.get_doc(dict({"doctype": H.DT_TIN, "hoi_thoai": ht, "noi_dung": "Tin giả", "luc": gio, "nguon": "Hệ thống",  # noqa: E731
			"khoa_gui": khoa_gui}, **o)))
		doc = lambda: frappe.db.get_value("Van Don", v, W.O_VD, as_dict=True)  # noqa: E731
		tin("td:dg:" + v, chieu="Ra", trang_thai="Đã gửi")
		tin("td:gx:%s:XE1" % v, chieu="Ra", trang_thai="Đã gửi")
		la("lượt đầu đã nhận", W.tin_chat(doc(), gio), "da_gui")
		frappe.db.set_value("Van Don", v, "giao_lai", 1, update_modified=False)
		la("việc nền xếp từ lượt trước chạy muộn thì thôi, việc của lượt này thì gửi", [TD._con_giao(m, v, d, k) for m, k in (("dang_giao", "td:dg:" + v),
			("sap_toi", "td:st:" + v), ("dang_giao", "td:dg:%s:L1" % v), ("sap_toi", "td:st:%s:L1" % v))], [False, False, True, True])
		la("lượt giao lại: khung chat còn sẽ gửi", W.tin_chat(doc(), gio), "cho")
		tin("td:dg:%s:L1" % v, chieu="Nội bộ", trang_thai="Đã nhận")
		la("khung chat hết hạn: Zalo gửi đúng một tin mới", (W.quet([v]), W.quet([v]), len(goi)), (1, 0, 2))
