# -*- coding: utf-8 -*-
"""Bench v1192: Zalo của giám đốc chạy THẬT trên Frappe và MariaDB: hai bảng mới, quyền, mã hoá, ô khoá, luồng đọc tới gửi.
Người dùng, trang, tin đều do ca tạo; Cài đặt đọc ghi ở bản riêng; Pancake và AI là giả, không gọi ra ngoài."""

import json
import time
from unittest.mock import patch

import frappe

from vagabond import chat_rieng as R, zalo_gd as Z, zalo_gd_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la


def _nguoi(ten, *vai):
	u = frappe.get_doc({"doctype": "User", "email": "kt1192-%s@example.test" % frappe.generate_hash(length=8), "first_name": ten, "enabled": 1,
		"send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", u.name))
	return u.name


def _thu(ham):
	try:
		ham()
		return "qua"
	except frappe.PermissionError:
		return "chan"
	except Exception as e:  # noqa: BLE001
		return "%s: %s" % (type(e).__name__, str(e)[:160])


@ca("1192 Zalo giám đốc: khai, đọc, soạn, gửi trên bảng thật; quản trị hệ thống không đọc được qua màn, Desk, API; bảng chỉ có bản mã")
def _():
	bay = int(time.time())
	trang, bi_mat = "pzl_7%d" % bay, "chuyen rieng gia %s" % frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijklmnop"))
	giay = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	chu, qt = _nguoi("Giám Đốc Giả", "Giám đốc"), _nguoi("Quản Trị Giả", "System Manager", "Giám đốc")
	tu = {"id": "pzl_u_%d1" % bay, "name": "Người Nhắn Giả", "is_group": False}
	hoi = {"id": "pzl_u_%s_%d1" % (trang[4:], bay), "type": "INBOX", "updated_at": giay(bay), "customers": [], "from": tu}
	tin = [{"id": "g%d" % bay, "type": "INBOX", "original_message": bi_mat, "from": tu, "inserted_at": giay(bay - 200)}]
	gui, chuong = [], []

	def goi(pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		la("mã truy cập mở đúng", tok, "ma-gia-1192")
		if pt == "POST":
			gui.append((frappe.db.get_value(Z.DT_TIN, ten, "trang_thai"), than["message"]))
			return {"id": "x"}
		return {"conversations": [hoi]} if duong.endswith("/conversations") else {"messages": list(tin)}

	ten = T.ten_dong(chu, hoi["id"])
	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(Z.PT, "_goi", goi), patch.object(Z, "_khong_trung_chat_khach", lambda t: None), \
			patch.object(Z, "_ai", lambda mo, luat, nd, dai: '{"muc": "quyet", "tom_tat": "xin duyet"}' if luat == T.LUAT_CHON else "Câu soạn giả"), \
			patch("vagabond.thong_bao.gui", lambda *a, **k: chuong.append(a)), patch.object(T, "trong_gio", lambda n: True):
		try:
			# Ô khoá nằm ở __Auth theo TÊN của Cài đặt: lưu sẵn bản riêng mang tên giả để ca không chạm khoá thật.
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			la("Cài đặt của ca mang tên giả", Z._cd().name, ban_do[Z.DT])
			frappe.set_user(chu)
			la("mời khai", Z.cho_man(), {"khai": 1})
			m = khong_nem("khai và bật", lambda: Z.luu(trang, "ma-gia-1192", 1)) or {}
			la("màn sau khi khai, không có mã", (m.get("bat"), m.get("co_ma"), "ma-gia-1192" in json.dumps(m, default=str)), (1, 1, False))
			kin = frappe.get_doc(Z.DT).get_password("ma")
			la("ô khoá là bản mã", (kin.startswith(R.DAU), "ma-gia-1192" in kin), (True, False))
			frappe.db.set_single_value(Z.DT, "tu", bay - 1000, update_modified=False)
			# v1306: chỉ Chat nhân viên đã chọn mới được AI xếp mức, soạn.
			frappe.db.set_single_value(Z.DT, "nhan_vien", Z._dong({ten: {"ma": hoi["id"], "ten": "Người Nhắn Giả", "nhom": 0}}, chu), update_modified=False)

			frappe.set_user("Administrator")
			la("một lượt", khong_nem("chạy", Z._mot_luot), 1)
			la("không rung gọi vào duyệt (v1306), chưa gửi gì", (chuong, gui), ([], []))
			tho = json.dumps(frappe.db.sql("select * from `tab%s` where name = %%s" % Z.DT_TIN, ten, as_dict=True), ensure_ascii=False, default=str)
			la("bảng không có chữ trần", (len(tho) > 200, bi_mat in tho, "Người Nhắn" in tho, "Câu soạn" in tho), (True, False, False, False))

			frappe.set_user(qt)
			la("quản trị: màn trống", Z.cho_man(), None)
			dau = frappe.db.get_value(Z.DT_TIN, ten, "tin_cuoi")
			for viec, ham in (("gửi", lambda: Z.gui(ten, dau, "chào")), ("bỏ qua", lambda: Z.bo_qua(ten, dau)), ("giành", lambda: Z.luu(trang, "x", 1)), ("thử", Z.thu),
					("API đọc dòng", lambda: frappe.get_doc(Z.DT_TIN, ten).check_permission("read")), ("API đọc cài đặt", lambda: frappe.get_doc(Z.DT).check_permission("read")),
					("Desk danh sách", lambda: frappe.get_list(Z.DT_TIN, limit_page_length=1))):
				la("quản trị %s" % viec, _thu(ham), "chan")

			frappe.set_user(chu)
			x = (khong_nem("màn của chủ", Z.cho_man) or {}).get("ds") or [{}]
			la("chủ đọc được", (x[0].get("ten"), x[0].get("muc"), x[0].get("soan"), [t["chu"] for t in x[0].get("tin") or []]), ("Người Nhắn Giả", T.QUYET, "Câu soạn giả", [bi_mat]))
			la("gửi", (khong_nem("gửi", lambda: Z.gui(ten, x[0].get("dau"), "Câu của chủ")) or {}).get("ok"), 1)
			la("gửi một tin, lúc gửi đã ghi Đang gửi", gui, [(T.DANG_GUI, "Câu của chủ")])
			dung("bấm lại bị chặn", _thu(lambda: Z.gui(ten, x[0].get("dau"), "lại")) != "qua" and len(gui) == 1)
			la("xong thì xoá nội dung", tuple(frappe.db.get_value(Z.DT_TIN, ten, ["trang_thai", "kin"])), (T.XONG, ""))
			la("không vào Madeleine", frappe.db.count(R.DT_HT, {"ma_kenh": trang}), 0)
		finally:
			frappe.set_user("Administrator")
			frappe.db.delete(Z.DT_TIN, {"chu": chu})
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (Z.DT, ban_do[Z.DT], Z.DT))
