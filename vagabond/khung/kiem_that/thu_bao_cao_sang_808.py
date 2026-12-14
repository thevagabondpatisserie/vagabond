"""v808 bench (#764, Codex P1): chỉ tài khoản có vai giám đốc xác nhận được chat nhận bản tin sáng.

Chạy với vai THẬT của Frappe: tài khoản kiểm thử chỉ có System Manager bị từ chối ghép, tài khoản có
Giám đốc (nếu site có vai này) ghép được. Không đọc Cài đặt thật, không gọi Telegram: mã bot, getChat và
giờ đều là bản giả của ca; doc là bản giả, không lưu Vagabond Settings."""
from unittest.mock import patch

import frappe

from vagabond import bao_cao_sang_meta as B
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

TOK = "123456:" + "K" * 30
RIENG = {"id": 123456789, "type": "private", "first_name": "Kiem", "last_name": "808"}


class _Doc(frappe._dict):
	def __init__(self, truoc=None, **k):
		super().__init__(**k)
		self["_truoc"] = truoc

	def get_doc_before_save(self):
		return self["_truoc"]


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 808",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _xac_nhan(email):
	"""Lần lưu thứ hai (đã thấy tên chat, tích xác nhận) dưới tài khoản email."""
	goi = []
	truoc = _Doc(None, bao_cao_sang_tg_token="*" * 10, bao_cao_sang_tg_chat="123456789",
		bao_cao_sang_chat_thay=B.mo_ta_chat(RIENG, ""))
	doc = _Doc(truoc, **dict(truoc, bao_cao_sang_xac_nhan=1))
	cu = frappe.session.user
	try:
		frappe.set_user(email)
		with patch.object(B, "_mat", lambda f: TOK), patch.object(B, "doc_chat", lambda t, c: (goi.append(c) or RIENG, "")):
			try:
				B.kiem_luu_cai_dat(doc)
				return doc, None
			except frappe.PermissionError as e:
				return doc, e
	finally:
		frappe.set_user(cu)


@ca("v808 #764 Codex P1: tài khoản chỉ có System Manager không ghép được chat nhận bản tin sáng (vai thật)")
def _chi_quan_tri():
	sm = _nguoi("kiem-808-sm@example.invalid", ["System Manager"])
	la("tài khoản kiểm thử chỉ có System Manager", sorted(set(frappe.get_roles(sm)) & (B.QUYEN_XAC_NHAN | {"System Manager"})),
		["System Manager"])
	doc, loi = _xac_nhan(sm)
	dung("bị từ chối", loi is not None and "giám đốc" in str(loi))
	dung("không có bản ghép", not doc.get("bao_cao_sang_ghep"))
	vai_gd = [r for r in sorted(B.QUYEN_XAC_NHAN) if frappe.db.exists("Role", r)]
	if vai_gd:
		gd = _nguoi("kiem-808-gd@example.invalid", [vai_gd[0]])
		doc, loi = _xac_nhan(gd)
		dung("vai %s ghép được" % vai_gd[0], loi is None and bool(doc.get("bao_cao_sang_ghep")))
