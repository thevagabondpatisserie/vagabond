"""v777: Gợi ý cho Sales, loại chat và tự điền nháp đơn chạy trên ERPNext thật trong điểm lưu.

Tầng khung đã chạy phép thuần, khoá giả và màn hình trong node. Tầng này hỏi điều tầng khung không
trả lời được: các cột mới có thật trên doctype (loai_chat, loai_chat_tay, loai_chat_luc, goi_y,
goi_y_cho), câu SQL khoá hàng, lọc và đếm theo loại trong danh_sach, hàm whitelist mới trả dữ liệu,
và nháp đơn lưu chồng hai máy trả xung đột theo mốc sửa thật.

Dữ liệu giả, riêng của ca: hội thoại và nháp do ca tạo, tìm bằng tên riêng của ca. Cài đặt Chat tư
vấn khách KHÔNG ghi: hai công tắc mới được thay bằng patch. Ca không đọc hay sửa hội thoại thật nào
(danh sách lọc theo tên riêng của ca).
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import hop_thu_don, hop_thu_goi_y, hop_thu_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _cd_bat():
	c = frappe.get_doc(hop_thu_khach.DT_CD)
	c.goi_y_bat, c.tu_dien_bat = 1, 1
	return c


@ca("777 Gợi ý cho Sales trên ERPNext thật: cột mới, giành lượt dưới khoá, loại tay giữ, lọc và đếm theo loại, tự điền trả đúng mốc, nháp lưu chồng báo xung đột")
def _():
	ten = "KiemBayBaySau" + frappe.generate_hash(length=6)
	luc = now_datetime()
	ht = _luu(frappe.get_doc({"doctype": hop_thu_khach.DT_HT, "kenh": "zalo", "khoa": "kiem776-" + frappe.generate_hash(length=10),
		"sdt": "0900000776", "ten_hien": ten, "giai_doan": "Tư vấn", "tin_cuoi_luc": luc, "tin_cuoi": "Chị hỏi giá bánh Noel"}))
	moc = add_to_date(luc, seconds=-5)
	frappe.db.set_value(hop_thu_khach.DT_HT, ht.name, "goi_y_cho", moc, update_modified=False)
	with patch.object(hop_thu_khach, "cd", _cd_bat):
		la("giành lượt lần đầu", hop_thu_goi_y.nhan_luot(ht.name, moc), True)
		la("lượt thứ hai cùng mốc không nhận", hop_thu_goi_y.nhan_luot(ht.name, moc), False)
		la("hẹn đã xoá", frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "goi_y_cho"), None)

		gy = {"tin": "TIN-KIEM-776", "luc": str(luc), "loai": "Chốt đơn", "tom_tat": "Chị hỏi giá, chưa có ngày nhận.",
			"viec": [{"ma": "gui_qr"}], "dien": {"ngay": "2026-12-24"}, "goi_y_mon": [], "chua_khop": [], "ten_mon": {}}
		la("ghi kết quả", hop_thu_goi_y.ghi(ht.name, gy), True)
		la("loại theo trợ lý", frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "loai_chat"), "Chốt đơn")
		cu = dict(gy, luc=str(add_to_date(luc, minutes=-10)), loai="Khác", tin="TIN-CU")
		la("kết quả về muộn của tin cũ không đè", (hop_thu_goi_y.ghi(ht.name, cu),
			json.loads(frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "goi_y"))["tin"]), (False, "TIN-KIEM-776"))

		la("Sales chọn Khiếu nại", hop_thu_goi_y.doi_loai(ht.name, "Khiếu nại"), {"ok": 1, "loai": "Khiếu nại", "tay": 1})
		hop_thu_goi_y.ghi(ht.name, dict(gy, luc=str(add_to_date(luc, minutes=1)), loai="Hỏi mua", tin="TIN-MOI"))
		la("trợ lý đọc tin mới: loại Sales chọn giữ", frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, ["loai_chat", "loai_chat_tay"]),
			("Khiếu nại", 1))

		r = hop_thu_khach.danh_sach(so_ngay=0, tim=ten, loai="Khiếu nại")
		la("lọc theo loại thấy đúng hội thoại của ca", len(r["ds"]), 1)
		la("đếm theo loại trên đủ bộ lọc (trừ chip loại)", (r["dem_loai"].get("Khiếu nại"), r["dem_loai"].get("")), (1, 1))
		la("dòng mang màu loại", r["ds"][0].get("loai_mau"), "do")
		la("lọc loại khác: không thấy", len(hop_thu_khach.danh_sach(so_ngay=0, tim=ten, loai="Hỏi mua")["ds"]), 0)

		g = hop_thu_goi_y.cho_hoi_thoai(frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "*", as_dict=True))
		la("phần gợi ý của màn hội thoại", (g["bat"], g["loai"], g["tay"], g["loai_ai"], [v["ma"] for v in g["viec"]]),
			# v789 BL-12: hội thoại Khiếu nại không gợi ý việc bán (Gửi QR...).
			(1, "Khiếu nại", 1, "Hỏi mua", []))
		a = hop_thu_goi_y.ai_cho(ht.name)
		la("tự điền trả theo tin mốc", (a["bat"], a["kq"]["tin"], a["kq"]["dien"]), (1, "TIN-MOI", {"ngay": "2026-12-24"}))
		# v789 BL-07 (Codex #736 vòng 2): lượt quét đã xoá hẹn mà việc nền chưa ghi kết quả thì vẫn khoá,
		# nhận ra bằng tin khách mới hơn tin gợi ý đã đọc (câu SQL chạy trên cột thật của Tin nhắn).
		la("chưa có tin mới hơn gợi ý: không khoá", g["dang_doc"], 0)
		moi = add_to_date(luc, minutes=2)
		_luu(frappe.get_doc({"doctype": hop_thu_khach.DT_TIN, "hoi_thoai": ht.name, "chieu": "Vào", "loai": "Chữ", "nguon": "Khách",
			"trang_thai": "Đã nhận", "noi_dung": "Chị đổi sang bánh khác nha", "luc": moi}))
		_luu(frappe.get_doc({"doctype": hop_thu_khach.DT_TIN, "hoi_thoai": ht.name, "chieu": "Vào", "loai": "Ảnh", "nguon": "Khách",
			"trang_thai": "Đã nhận", "noi_dung": "", "luc": add_to_date(luc, minutes=3)}))
		_luu(frappe.get_doc({"doctype": hop_thu_khach.DT_TIN, "hoi_thoai": ht.name, "chieu": "Vào", "loai": "Chữ", "nguon": "Khách",
			"trang_thai": "Đã bỏ", "noi_dung": "tin đã bỏ", "luc": add_to_date(luc, minutes=4)}))
		la("tin khách mới nhất có chữ (bỏ ảnh không chữ, tin đã bỏ)", str(hop_thu_goi_y._tin_khach_cuoi(ht.name))[:19], str(moi)[:19])
		h2 = frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "*", as_dict=True)
		la("hẹn đã xoá, việc nền đang đọc: vẫn khoá", (h2.get("goi_y_cho"), hop_thu_goi_y.cho_hoi_thoai(h2)["dang_doc"]), (None, 1))
		hop_thu_goi_y.ghi(ht.name, dict(gy, luc=str(moi), loai="Hỏi mua", tin="TIN-MOI-2"))
		la("có gợi ý theo tin mới: mở khoá", hop_thu_goi_y.cho_hoi_thoai(
			frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "*", as_dict=True))["dang_doc"], 0)

		r1 = hop_thu_don.luu_nhap(ht.name, "", json.dumps({"ten": "Khách Kiểm 776", "mon": [], "sales": ""}))
		_DA_TAO.append((hop_thu_don.DT, r1["ma"]))
		dung("lưu nháp trả phiên bản", bool(r1.get("phien_ban")))
		r2 = hop_thu_don.luu_nhap(ht.name, r1["ma"], json.dumps({"ten": "Khách Kiểm 776", "sdt": "0900000776", "mon": [], "sales": ""}),
			r1["phien_ban"])
		la("máy kia lưu theo đúng phiên bản: được", r2.get("ok"), 1)
		r3 = hop_thu_don.luu_nhap(ht.name, r1["ma"], json.dumps({"ten": "Tên Máy Cũ", "mon": [], "sales": ""}), r1["phien_ban"])
		la("máy này lưu theo phiên bản cũ: xung đột, không đè", (r3.get("xung_dot"), r3["p"].get("sdt"), r3.get("phien_ban") == r2.get("phien_ban")),
			(1, "0900000776", True))
		la("nháp trên máy chủ vẫn là bản máy kia", json.loads(frappe.db.get_value(hop_thu_don.DT, r1["ma"], "du_lieu")).get("ten"), "Khách Kiểm 776")

		la("trả loại về trợ lý", hop_thu_goi_y.doi_loai(ht.name, "")["tay"], 0)
