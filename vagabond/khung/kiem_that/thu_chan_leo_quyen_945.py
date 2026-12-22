# -*- coding: utf-8 -*-
"""v945 trên ERPNext thật: người giữ gói Giám đốc vận hành (có Quản lý người dùng) không lên được Giám đốc.

Chỉ tạo và đổi tài khoản giả của ca.
"""

import json
import uuid

import frappe

from vagabond import nguoi_dung as nd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _user(email, vai=()):
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử", "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	if vai:
		u.add_roles(*vai)
	return email


def _bi_chan(ten, goi, chu):
	try:
		goi()
	except frappe.ValidationError as e:
		dung("%s: câu báo đúng lý do" % ten, chu in str(e))
		frappe.clear_messages()
		return
	dung("%s phải bị chặn" % ten, False)


@ca("v945 Quản lý người dùng trên ERPNext thật: không cấp quyền giám đốc cho mình, người khác hay lời mời; Giám đốc cấp được")
def _leo_quyen():
	co = set(frappe.get_all("Role", filters={"disabled": 0}, pluck="name"))
	for v in (nd.VAI_QLND, nd.ROLE_GIAM_DOC, "AP Giám đốc", "Accounts Manager"):
		if v not in co:
			frappe.get_doc({"doctype": "Role", "role_name": v, "desk_access": 1}).insert(ignore_permissions=True)
			nen._DA_TAO.append(("Role", v))
	tag = uuid.uuid4().hex[:8]
	ql = _user("ql%s@example.com" % tag, [nd.VAI_QLND])
	khac = _user("khac%s@example.com" % tag)
	gd = _user("gd%s@example.com" % tag, [nd.ROLE_GIAM_DOC, "AP Giám đốc", nd.VAI_QLND])
	moi = "moi%s@example.com" % tag
	goc = frappe.session.user
	try:
		frappe.set_user(ql)
		_bi_chan("tự xếp gói Giám đốc", lambda: nd.dat_goi(ql, "giamdoc"), "quyền giám đốc")
		_bi_chan("tự xếp gói Kế toán", lambda: nd.dat_goi(ql, "nhansu,ketoan"), "chính mình")
		_bi_chan("cấp Giám đốc cho người khác", lambda: nd.dat_goi(khac, "giamdoc"), "quyền giám đốc")
		_bi_chan("chỉnh lẻ duyệt chi", lambda: nd.sua_quyen_le(khac, json.dumps(["AP Giám đốc"])), "quyền giám đốc")
		_bi_chan("hạ gói Giám đốc", lambda: nd.dat_goi(gd, "quay"), "quyền giám đốc")
		_bi_chan("mời tài khoản Giám đốc", lambda: nd.moi(moi, "Người Mới", goi="giamdoc", gui_thu=0), "quyền giám đốc")
		dung("lời mời bị chặn không tạo tài khoản", not frappe.db.exists("User", moi))
		nd.dat_goi(khac, "ketoan")
		dung("vẫn xếp gói Kế toán cho người khác được", "Accounts Manager" in nd._vai_cua(khac))
		la("tài khoản quản lý người dùng giữ nguyên quyền", sorted(nd._vai_cua(ql) & nd.VAI_QUAN_LY), [nd.VAI_QLND])
		dung("Giám đốc giữ nguyên quyền", nd.VAI_CAP_GD <= nd._vai_cua(gd))
		frappe.set_user(gd)
		nd.dat_goi(khac, "giamdoc")
		dung("Giám đốc cấp được gói Giám đốc", nd.VAI_CAP_GD <= nd._vai_cua(khac))
	finally:
		frappe.set_user(goc)
