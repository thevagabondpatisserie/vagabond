# -*- coding: utf-8 -*-
"""Bench v1136: tin giao hàng tự gửi theo trạng thái Vận đơn, chạy THẬT trên MariaDB. Hội thoại, đơn, vận đơn đều giả;
Cài đặt đọc ghi ở bản riêng; lưới chỉ soát vận đơn của ca (`chi`); không gửi ra ngoài, không đường ghi sổ."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import get_datetime, nowdate

from vagabond import hop_thu_don as D, hop_thu_khach as H, tin_tu_dong as TD
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu


def _bo(so, khoa, tam=0, **vd):
	"""Một hội thoại, một đơn chat đã lên và Vận đơn của đơn đó."""
	ma = "KT1136X%s%d" % (khoa, so)
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1136-%s-%d" % (khoa, so), "ma_khach_kenh": "k%s%d" % (khoa, so),
		"ten_hien": "Khách Giả 1136", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
	_luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma, "tong": 300000, "tam": tam,
		"du_lieu": json.dumps({"khung_gio": "9h - 11h", "ngay": nowdate()}, ensure_ascii=False)}))
	d = {"doctype": "Van Don", "ngay_giao": nowdate(), "ma_don": ma, "khach": "Khách giả", "sdt": "0900001136", "dia_chi": "1 Đường Thử",
		"kenh": "Shipper nội bộ", "shipper": "Administrator", "trang_thai": "Đang giao"}
	d.update(vd)
	return ht, _luu(frappe.get_doc(d)).name


@ca("1136 thật: phân công xong khách nhận một tin kèm link, đi BE cũng có tin; chưa tới giờ, đơn Tạm, đơn chưa phân công thì không; đã có tin thì cả lưới lẫn nút không gửi thêm")
def _():
	khoa = nen.ma_chu()
	xep, gui = [], []

	def xep_gia(ham="", **k):
		if str(ham or k.get("method") or "").endswith("gui_su_kien"):
			xep.append(k)

	def gui_gia(ht, chu, nguon, nguoi, khoa_gui, *a, **k):
		gui.append((ht, chu, khoa_gui))
		return {"ok": 1, "tin": "", "loi": ""}

	def luc(gio):
		return get_datetime("%s %s" % (nowdate(), gio))
	with nen.singles_rieng(H.DT_CD), patch.object(frappe, "enqueue", xep_gia), patch.object(H, "gui_trong_khoa", gui_gia):
		for o, v in (("bat", 1), ("zl_gui", 1), ("tin_tu_dong", json.dumps({"tin": {"goi_xe": {"bat": 1}, "dang_giao": {"bat": 1}, "san_sang": {"bat": 1}}}))):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		ht1, v1 = _bo(1, khoa)
		_ht2, v2 = _bo(2, khoa, kenh="BE", shipper=None)
		_ht3, v3 = _bo(3, khoa, tam=1)
		_ht4, v4 = _bo(4, khoa, trang_thai="Chờ giao", shipper=None)
		_ht5, v5 = _bo(5, khoa, ghi_chu="Khách nhận 11h")  # v1353: khách hẹn 11h, chưa gửi từ 8h
		cua_ca = [v1, v2, v3, v4, v5]
		xep.clear()
		with patch.object(TD, "now_datetime", lambda: luc("07:30:00")):
			la("chưa tới giờ", (khong_nem("quét sớm", lambda: TD.quet_giao(cua_ca)), xep), (0, []))
		with patch.object(TD, "now_datetime", lambda: luc("08:30:00")):
			la("hai tin", khong_nem("quét", lambda: TD.quet_giao(cua_ca)), 2)
			la("đúng đơn, đúng loại", sorted((k["ma"], k["khoa"]) for k in xep), sorted([("dang_giao", "td:dg:" + v1), ("goi_xe", "td:gx:%s:" % v2)]))
			k = [x for x in xep if x["ma"] == "dang_giao"][0]
			viec = {x: k[x] for x in ("ma", "ht", "gia_tri", "khoa", "vd", "don_giao")}
			frappe.db.set_value(D.DT, k["don_giao"], "huy_luc", luc("08:29:00"))
			la("đơn huỷ lúc việc nền chờ thì không gửi", (khong_nem("đơn huỷ", lambda: TD.gui_su_kien(**viec)), gui), ("huy", []))
			frappe.db.set_value(D.DT, k["don_giao"], "huy_luc", None)
			frappe.db.set_value("Van Don", v1, "trang_thai", "Chờ giao")
			la("rút phân công thì không gửi", (khong_nem("rút phân công", lambda: TD.gui_su_kien(**viec)), gui), ("huy", []))
			frappe.db.set_value("Van Don", v1, "trang_thai", "Đang giao")
			la("còn hiệu lực thì gửi", khong_nem("việc nền gửi", lambda: TD.gui_su_kien(**viec)), "gui")
			la("gửi một tin đúng hội thoại, đúng khoá", [(a, c) for a, _b, c in gui], [(ht1, "td:dg:" + v1)])
			dung("tin có link và khung giờ", "https://" in gui[0][1] and "9h - 11h" in gui[0][1])
			_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht1, "chieu": "Ra", "noi_dung": gui[0][1], "luc": luc("08:30:00"),
				"nguon": "Hệ thống", "trang_thai": "Đã gửi", "khoa_gui": "td:dg:" + v1}))
			xep.clear()
			la("đã có tin: lưới thôi", (TD.quet_giao([v1]), xep), (0, []))
		with patch.object(TD, "now_datetime", lambda: luc("10:00:00")):
			la("tới một tiếng trước giờ hẹn thì gửi", (TD.quet_giao([v5]), [k["khoa"] for k in xep]), (1, ["td:dg:" + v5]))
