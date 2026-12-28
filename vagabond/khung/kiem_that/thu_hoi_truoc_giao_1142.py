# -*- coding: utf-8 -*-
"""Bench: xác nhận trước khi giao chạy THẬT trên MariaDB. Vận đơn, đơn, hội thoại đều giả; Cài đặt đọc ghi ở
bản riêng; lịch chỉ xét vận đơn của ca (`chi`); không gửi ra ngoài, không đường ghi sổ."""

import json
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import add_days, get_datetime, nowdate

from vagabond import hoi_truoc_giao as G
from vagabond import hop_thu_don as D
from vagabond import hop_thu_khach as H
from vagabond import so_don, theo_doi_giao, van_don
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _la_nguoi, _nguoi


@ca("1142 thật: lịch hỏi đúng đơn ngày mai một lần, link không giá; khách bấm xin đổi thì Đơn hàng, Vận đơn cùng thấy; Sales bấm Đã sắp xếp; nhân viên giao hàng không bấm được")
def _():
	khoa = frappe.generate_hash(length=8).upper()
	mai = str(add_days(nowdate(), 1))
	luc = get_datetime(nowdate() + " 16:10:00")
	ma = "KT1142X" + khoa
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1142-" + khoa, "ma_khach_kenh": "k" + khoa,
		"ten_hien": "Khách Giả 1142", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
	_luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma, "tong": 780000,
		"du_lieu": json.dumps({"khung_gio": "14h - 16h", "ngay": mai}, ensure_ascii=False)}))

	def vd(so, **k):
		d = {"doctype": "Van Don", "ngay_giao": mai, "tag_gio": "14h - 16h", "ma_don": ma + so, "khach": "Khách giả", "sdt": "0900001142",
			"dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "trang_thai": "Chờ giao", "tien_thu_ho": 780000}
		d.update(k)
		ten = _luu(frappe.get_doc(d)).name
		frappe.db.set_value("Van Don", ten, "creation", luc - timedelta(days=1), update_modified=False)
		return ten

	v1 = vd("", mon=[{"ten": "Bánh thử", "so_luong": 1, "gia": 780000, "ghi_chu": "Ít ngọt; thu 780.000đ"}])
	v2, v3 = vd("B"), vd("C", kenh="Khách tự lấy")
	cua_ca, gui, viec = [v1, v2, v3], [], []

	def gui_gia(h, chu, nguon, nguoi, khoa_gui, *a, **k):
		gui.append((h, chu, khoa_gui))
		return {"ok": 1, "tin": "", "loi": ""}

	with nen.singles_rieng(H.DT_CD), patch.object(H, "gui_trong_khoa", gui_gia), patch.object(G, "_mau", lambda: ""), \
			patch.object(G, "now_datetime", lambda: luc), patch.object(theo_doi_giao, "now_datetime", lambda: luc), \
			patch.object(frappe, "enqueue", lambda m="", **k: viec.append((m, k.get("name")))):
		for o, v in (("bat", 1), ("zl_gui", 1), ("tin_tu_dong", json.dumps({"tin": {"hoi_giao": {"bat": 0}}}))):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		la("tin đang tắt", (G.quet(cua_ca, luc), gui), (0, []))
		frappe.db.set_single_value(H.DT_CD, "tin_tu_dong", json.dumps({"tin": {"hoi_giao": {"bat": 1}}}), update_modified=False)
		la("một đơn chat", khong_nem("quét", lambda: G.quet(cua_ca, luc)), 1)
		la("lượt sau không gửi thêm", (G.quet(cua_ca, luc), len(gui)), (0, 1))
		theo = frappe.db.get_value("Van Don", v1, "ma_theo_doi")
		la("đúng hội thoại, đúng khoá", (gui[0][0], gui[0][2]), (ht, "td:hg:%s:1" % v1))
		dung("link theo dõi, không giá", ("delivery.thevagabondpatisserie.com/" + theo) in gui[0][1] and "780" not in gui[0][1])
		la("đơn khác không đụng", [frappe.db.get_value("Van Don", x, "xn_so_lan") or 0 for x in (v2, v3)], [0, 0])
		tra = getattr(G.tra_loi, "__wrapped__", G.tra_loi)
		trang = theo_doi_giao.du_lieu(theo)
		dung("trang không có giá", "780" not in json.dumps(trang, ensure_ascii=False, default=str) and trang["xn"]["k"] == "")
		viec.clear()
		kq = khong_nem("khách bấm", lambda: tra(theo, "xin_doi", trang["xn"]["dau"], "Giao sau 17h"))
		la("trang mới", kq["trang"]["xn"]["k"], "xin_doi")
		la("báo Sales một việc", viec, [("vagabond.hoi_truoc_giao.bao_sales", v1)])
		khong_nem("việc nền báo", lambda: G.bao_sales(v1))
		dung("có dòng nội bộ trong khung chat", frappe.db.exists(H.DT_TIN, {"hoi_thoai": ht, "chieu": "Nội bộ", "noi_dung": ["like", "%Giao sau 17h%"]}))
		sales, giao = _nguoi("Sales User"), _nguoi("Shipper")

		def xem():
			r = [x for x in so_don.danh_sach(mai, mai)["rows"] if x.get("vd") == v1][0]
			d = [x for x in van_don.danh_sach(mai) if x.name == v1][0]
			la("hai màn cùng một nội dung", (r["vdo"]["xn"], van_don.dau_chong_nham(v1)["xn"]), (d["xn"], d["xn"]))
			la("đúng yêu cầu", (d["xn"]["k"], d["xn"]["nd"]), ("xin_doi", "Giao sau 17h"))
			return d["xn"]["luc"]

		moc = _la_nguoi(sales, xem)
		_la_nguoi(giao, lambda: _phai_chan(lambda: G.da_sap_xep(v1, moc)))
		la("Sales bấm", _la_nguoi(sales, lambda: G.da_sap_xep(v1, moc)), {"ok": 1})
		la("đã ghi", frappe.db.get_value("Van Don", v1, "xn_tt"), "Đã sắp xếp")


def _phai_chan(ham):
	try:
		ham()
	except Exception:
		frappe.local.message_log = []
		return dung("nhân viên giao hàng bị chặn", True)
	dung("nhân viên giao hàng phải bị chặn", False)
