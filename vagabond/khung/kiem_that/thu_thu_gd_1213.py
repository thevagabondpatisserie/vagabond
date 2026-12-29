# -*- coding: utf-8 -*-
"""Bench v1213: Thư của giám đốc chạy THẬT trên Frappe và MariaDB: bảng Cài đặt mới, ô mật khẩu mã hoá, quyền, tắt là xoá.
Người dùng, địa chỉ, thư đều do ca tạo; Cài đặt đọc ghi ở bản riêng; hộp thư và AI là giả, không gọi ra ngoài."""

import imaplib
import json
import time
import types
from unittest.mock import patch

import frappe

from vagabond import chat_rieng as R, thu_gd as G, thu_gd_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la


def _nguoi(ten, *vai):
	u = frappe.get_doc({"doctype": "User", "email": "kt1213-%s@example.test" % frappe.generate_hash(length=8), "first_name": ten, "enabled": 1,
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


class _Hop:
	"""Một hộp thư giả có đúng một thư, nhận cách đây 10 phút."""
	error = imaplib.IMAP4.error
	tho = b""

	def __init__(self, *a, **k):
		self.literal, self.sock = None, types.SimpleNamespace(settimeout=lambda s: None)

	def login(self, dia, mk):
		if mk != "mat-khau-gia-1213":
			raise self.error("[AUTHENTICATIONFAILED] Authentication failed.")

	def logout(self):
		pass

	def list(self):
		return "OK", [b'(\\HasNoChildren) "." INBOX']

	def select(self, ma, readonly=False):
		return ("OK" if readonly else "NO"), [b"1"]

	def uid(self, lenh, *a):
		if lenh == "SEARCH":
			return "OK", [b"7"]
		luc = time.strftime('"%d-%b-%Y %H:%M:%S +0000"', time.gmtime(time.time() - 600))
		if "BODY" not in a[1]:
			return "OK", [("1 (UID 7 INTERNALDATE %s)" % luc).encode()]
		return "OK", [(("1 (UID 7 INTERNALDATE %s BODY[] {%d}" % (luc, len(self.tho))).encode(), self.tho), b")"]


@ca("1213 thư giám đốc: nối, tóm tắt, tìm, đọc, tắt trên bảng thật; quản trị hệ thống không đọc được qua màn, Desk, API; bảng chỉ có bản mã")
def _():
	bi_mat = "chuyen rieng gia %s" % frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijklmnop"))
	chu, qt = _nguoi("Giám Đốc Giả", "Giám đốc"), _nguoi("Quản Trị Giả", "System Manager", "Giám đốc")
	_Hop.tho = ("From: Nguoi Gui Gia <a@noi-khac.test>\r\nSubject: Ho so gia\r\n\r\n%s\r\n" % bi_mat).encode()
	chuong, hang, lay = [], [], frappe.get_all

	def get_all(dt, *a, **k):
		# Máy chủ thư lấy từ Email Account; ca đưa một dòng giả, không đọc hộp thư thật của site.
		return [{"email_id": "b@vi-du.test", "email_server": "thu.vi-du.test", "incoming_port": 993}] if dt == "Email Account" else lay(dt, *a, **k)

	with nen.singles_rieng(G.DT) as ban_do, patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(imaplib, "IMAP4_SSL", _Hop), patch.object(frappe, "get_all", get_all), patch.object(G, "_xep_hang", lambda: hang.append(1)), \
			patch.object(G, "_ai", lambda nd: '[{"i": 1, "muc": "xu_ly", "tom_tat": "Can ky ho so"}]'), patch("vagabond.thong_bao.gui", lambda *a, **k: chuong.append(a)):
		try:
			# Ô mật khẩu nằm ở __Auth theo TÊN của Cài đặt: lưu sẵn bản riêng mang tên giả để ca không chạm mật khẩu thật.
			d = frappe.get_doc(G.DT)
			d.name = ban_do[G.DT]
			d.update_single(d.get_valid_dict())
			la("Cài đặt của ca mang tên giả", G._cd().name, ban_do[G.DT])
			trong_auth = lambda: frappe.db.sql("select password from `__Auth` where doctype = %s and name = %s", (G.DT, ban_do[G.DT]))  # noqa: E731

			frappe.set_user(chu)
			la("mời nối", G.cho_man(), {"khai": 1})
			dung("sai mật khẩu bị báo", "sai mật khẩu" in _thu(lambda: G.luu("sep@vi-du.test", "sai")))
			la("sai thì chưa lưu gì", (G.cho_man(), len(trong_auth())), ({"khai": 1}, 0))
			m = khong_nem("nối", lambda: G.luu("sep@vi-du.test", "mat-khau-gia-1213")) or {}
			la("đã nối, xếp một lượt, không trả mật khẩu", (m.get("bat"), m.get("dia_chi"), hang, "mat-khau" in json.dumps(m, default=str)), (1, "sep@vi-du.test", [1], False))
			kin = frappe.get_doc(G.DT).get_password("ma")
			la("ô mật khẩu là bản mã", (kin.startswith(R.DAU), "mat-khau" in kin), (True, False))

			frappe.set_user("Administrator")
			la("một lượt sáng", khong_nem("chạy", lambda: G._mot_luot(1)), 1)
			la("chuông tới đúng chủ, không kèm nội dung", ([c[0] for c in chuong], bi_mat in str(chuong), "Ho so" in str(chuong)), ([chu], False, False))
			tho = json.dumps(frappe.db.sql("select * from tabSingles where doctype = %s", (ban_do[G.DT],), as_dict=True), ensure_ascii=False, default=str)
			la("bảng không có chữ trần", (R.DAU in tho, bi_mat in tho, "Nguoi Gui" in tho, "Can ky" in tho, "mat-khau" in tho), (True, False, False, False, False))

			frappe.set_user(qt)
			la("quản trị: màn trống", G.cho_man(), None)
			for viec, ham in (("tìm", lambda: G.tim("ho so")), ("đọc", lambda: G.xem("INBOX", 7)), ("giành", lambda: G.luu("sep@vi-du.test", "mat-khau-gia-1213")), ("tắt", G.tat), ("đọc lại", G.doc_lai),
					("API đọc cài đặt", lambda: frappe.get_doc(G.DT).check_permission("read")), ("Desk sửa", lambda: frappe.get_doc(G.DT).check_permission("write"))):
				la("quản trị %s" % viec, _thu(ham), "chan")

			frappe.set_user(chu)
			x = (khong_nem("màn của chủ", G.cho_man) or {}).get("ds") or [{}]
			la("chủ đọc được", (x[0].get("ten"), x[0].get("muc"), x[0].get("tom_tat"), x[0].get("uid")), ("Nguoi Gui Gia", T.XU_LY, "Can ky ho so", 7))
			la("tìm", [y["uid"] for y in (khong_nem("tìm", lambda: G.tim("ho so")) or {}).get("ds") or []], [7])
			la("đọc thư", (khong_nem("đọc", lambda: G.xem("INBOX", 7)) or {}).get("chu"), bi_mat)
			la("tắt", (khong_nem("tắt", G.tat) or {}).get("bat"), 0)
			la("tắt là xoá mật khẩu và tóm tắt", (len(trong_auth()), frappe.get_doc(G.DT).get_password("ma", raise_exception=False) or "", G.cho_man().get("ds")), (0, "", []))
			la("không thành Communication", frappe.db.count("Communication", {"content": ["like", "%%%s%%" % bi_mat]}), 0)
		finally:
			frappe.set_user("Administrator")
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (G.DT, ban_do[G.DT], G.DT))
