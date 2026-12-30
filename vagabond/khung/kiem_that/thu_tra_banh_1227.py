# -*- coding: utf-8 -*-
"""Bench v1227: tra bánh có sẵn chạy THẬT trên MariaDB. Phiếu Kiểm bánh ở ngày rất xa, món, hội thoại, tin đều của ca;
bảng của hôm nay trên site không bị đọc sửa. Chỉ ĐỌC Kiểm bánh: ca chứng minh phiếu không đổi. Không đường ghi sổ."""

from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import btp, hop_thu_don as D, hop_thu_khach as H, kiem_banh as KB, tra_banh as B
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu
from vagabond.khung.kiem_that.thu_nhac_mon_san_1074 import _mon


@ca("1227 bảng tra: đúng số Có thể bán của phiếu, đủ khoá, không sửa phiếu; món trong Gửi món biết hết hay còn")
def _bang():
	a, b, ngay = _mon(), _mon(), "2099-11-14"
	p = frappe.get_doc({"doctype": "Kiem Banh Ngay", "ngay": ngay, "dong": [
		{"ma_hang": a, "ten_banh": "Bánh kiểm 1227 A", "ton_d1": 3, "huy": 1},
		{"ma_hang": b, "ten_banh": "Bánh kiểm 1227 B", "ton_d1": 1, "huy": 1}]}).insert(ignore_permissions=True)
	_DA_TAO.append((p.doctype, p.name))
	truoc = str(frappe.db.get_value(p.doctype, p.name, "modified"))
	# Mọi nguồn đọc phụ đều của ca: suất web đang giữ, bảng BTP (số nhận mai), bánh đang có hôm nay.
	with patch.object(B, "_phieu", lambda: frappe.get_doc(p.doctype, p.name)), patch.object(KB, "_giu_web_chua_dem", lambda ngay: {}), \
			patch.object(btp, "bang_btp", lambda: {"dong": [{"ma_hang": b, "web": [["2099-11-15", 4]]}]}), \
			patch.object(D, "_banh_dang_co", lambda: {"nhom": [], "mon": []}):
		la("số từng mã, kể cả hết", B.con_theo_ma(), {a: 2, b: 0})
		r = khong_nem("bảng tra", B.bang_tra)
		co = {s["ma"]: s["con"] for g in r["ds"] for s in g["co"]}
		la("bảng tra cùng số", (r["co_so"], co), (1, {a: 2, b: 0}))
		la("số nhận mai", {s["ma"]: s["mai"] for g in r["ds"] for s in g["co"]}, {a: 0, b: 4})
		la("tên mọi bánh trên bảng", B.ten_tren_bang(), sorted(KB._tach_ten_size("Bánh kiểm 1227 " + x)[0] for x in "AB"))
		dung("bánh nào cũng có ảnh, tình trạng", all(g["anh"] and g["loai"] in ("co", "mai", "het") for g in r["ds"]))
	la("chỉ đọc, phiếu không đổi", str(frappe.db.get_value(p.doctype, p.name, "modified")), truoc)
	with patch.object(B, "_phieu", lambda: None):
		la("chưa mở bảng hôm nay", B.bang_tra()["co_so"], 0)


@ca("1227 khách hỏi bánh có sẵn: Gợi ý mở Gửi món đúng mã; Sales trả lời rồi thì hết gợi ý; câu chào tự động không tính")
def _goi_y():
	khoa = frappe.generate_hash(length=10)
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": "kiem1227-" + khoa, "ma_khach_kenh": "k" + khoa,
		"ten_hien": "Khách Giả 1227", "giai_doan": "Mới hỏi"})).name
	bay = now_datetime().replace(hour=12, minute=0, second=0, microsecond=0)

	def tin(chieu, nguon, chu, giay):
		_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": chieu, "loai": "Chữ", "noi_dung": chu, "nguon": nguon,
			"trang_thai": "Đã nhận" if chieu == "Vào" else "Đã gửi", "ma_tin": "kt1227-%s-%s" % (khoa, giay), "luc": add_to_date(bay, seconds=giay)}))
	nhom = [{"ten": "Thử", "sizes": [{"ma": "KT1227A", "cm": 12, "gia": 500000, "con": 2}]}]
	with patch.object(D, "_banh_dang_co", lambda: {"nhom": nhom, "mon": []}):
		tin("Vào", "Khách", "Tiệm ơi hôm nay bánh nào có sẵn", 0)
		la("một việc, đúng mã", [(v["ma"], v["mon"]) for v in B.viec_goi_y(ht)], [("co_san", ["KT1227A"])])
		tin("Ra", "Trang hoặc Pancake", "Chào mừng bạn", 3)
		la("câu chào tự động", len(B.viec_goi_y(ht)), 1)
		tin("Ra", "Sales", "Dạ gửi Quý khách menu ạ", 60)
		la("Sales đã trả lời", B.viec_goi_y(ht), [])
