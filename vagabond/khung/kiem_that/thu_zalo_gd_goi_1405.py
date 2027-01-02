# -*- coding: utf-8 -*-
"""Bench v1406: gọi người soạn ngay, chạy THẬT trên MariaDB: ba ô mới, mã lưu dạng mã hoá, dấu đã gọi ghi trước khi gọi, xoá khi ngừng.
Người dùng, trang, tin, mã đều do ca tạo; Cài đặt đọc ghi ở bản riêng; cửa mạng là giả, không gọi ra ngoài."""

import time
import types
from unittest.mock import patch

import frappe

from vagabond import zalo_gd as Z, zalo_gd_goi as G, zalo_gd_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_zalo_gd_1192 import _nguoi, _thu


@ca("1405 gọi người soạn: khai mã, gọi một lần không kèm nội dung, hỏng thì nghỉ, người khác không khai được, ngừng thì xoá mã")
def _():
	bay = int(time.time())
	trang, ma, dc = "pzl_7%d" % bay, "ma-ket-noi-gia-1405-0123456789", "https://api.anthropic.com/v1/claude_code/routines/trig_GiaGia1405/fire"
	chu, qt = _nguoi("Giám Đốc Giả", "Giám đốc"), _nguoi("Quản Trị Giả", "System Manager", "Giám đốc")
	ten, goi, tra = T.ten_dong(chu, "cuoc-gia-1405"), [], [200, 401]

	def post(dia_chi, **k):
		goi.append((dia_chi, k["json"], k["headers"]["Authorization"], bool(frappe.db.get_single_value(Z.DT, "goi_tt", cache=False))))
		x = tra.pop(0)
		return types.SimpleNamespace(status_code=x() if callable(x) else x, headers={})

	def dan_ma_moi():
		frappe.set_user(chu)
		Z.luu(goi_ma=ma + "9")
		frappe.set_user("Administrator")
		return 401

	def dong(ms):
		tin = [{"id": "t%d" % ms, "ra": 0, "ai": "Người Nhắn Giả", "chu": "cau gia bi mat", "ms": ms}]
		return {"kin": Z._dong({"ma": "cuoc-gia-1405", "ten": "VGB Người Giả", "tin": tin}, chu), "trang_thai": T.CHUA_DAP, "tin_cuoi": "d%d" % ms}

	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(Z, "_khong_trung_chat_khach", lambda t: None), patch.object(T, "trong_gio", lambda n: True), patch("requests.post", post), patch("vagabond.loi_gian.ghi", lambda *a, **k: None):
		try:
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			la("Cài đặt của ca mang tên giả", Z._cd().name, ban_do[Z.DT])
			frappe.set_user(chu)
			khong_nem("khai Zalo", lambda: Z.luu(trang, "ma-gia-1405", 1))
			m = khong_nem("khai gọi", lambda: Z.luu(goi_dia_chi=dc, goi_ma=ma)) or {}
			la("màn", ((m.get("goi") or {}).get("co"), ma in str(m)), (1, False))
			kin = frappe.get_doc(Z.DT).get_password("goi_ma")
			la("ô khoá là bản mã, mã Pancake còn nguyên", (ma in kin, G._ma(Z._cd()), Z._tok(Z._cd())), (False, ma, "ma-gia-1405"))
			frappe.set_user(qt)
			la("quản trị không đổi được", _thu(lambda: Z.luu(goi_bo=1)), "chan")
			frappe.set_user("Administrator")
			x = frappe.get_doc(dict(dong((bay - 200) * 1000), doctype=Z.DT_TIN, chu=chu, luc=frappe.utils.now_datetime()))
			x.flags.vgb_zalo_gd = True
			x.insert(ignore_permissions=True, set_name=ten)
			la("gọi một lần", (G.goi(Z._cd()), G.goi(Z._cd()), goi), (1, 0, [(dc, {"text": G.CAU}, "Bearer " + ma, True)]))
			frappe.db.set_value(Z.DT_TIN, ten, dong((bay - 150) * 1000))
			frappe.db.set_single_value(Z.DT, "goi_tt", Z._dong(dict(G._tt(Z._cd()), luc=0), chu), update_modified=False)
			la("mã hỏng thì nghỉ", (G.goi(Z._cd()), G.goi(Z._cd()), len(goi)), (0, 0, 2))
			frappe.set_user(chu)
			dung("màn báo lỗi", ((khong_nem("màn", Z.cho_man) or {}).get("goi") or {}).get("loi"))
			frappe.set_user("Administrator")
			frappe.db.set_single_value(Z.DT, "goi_tt", Z._dong(dict(G._tt(Z._cd()), luc=0, nghi=0, loi=""), chu), update_modified=False)
			tra.append(dan_ma_moi)
			la("dán mã mới lúc mã cũ đang gọi: lỗi của mã cũ không dính sang", (G.goi(Z._cd()), len(goi), G._tt(Z._cd()).get("loi"), G._ma(Z._cd())), (0, 3, "", ma + "9"))
			frappe.set_user(chu)
			khong_nem("ngừng", lambda: Z.luu(goi_bo=1))
			la("xoá mã, giữ mã Pancake", (G._ma(Z._cd()), Z._cd().goi_dia_chi or "", Z._tok(Z._cd())), ("", "", "ma-gia-1405"))
		finally:
			frappe.set_user("Administrator")
			frappe.db.delete(Z.DT_TIN, {"chu": chu})
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (Z.DT, ban_do[Z.DT], Z.DT))
