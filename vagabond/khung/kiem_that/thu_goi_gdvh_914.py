# -*- coding: utf-8 -*-
"""v914 gói Giám đốc vận hành trên ERPNext thật (anh Việt 19/12/2026, Codex #879).

Tài khoản giả đang giữ Quản lý cửa hàng + Kho + Quản lý người dùng + duyệt chi giám đốc
được xếp vào gói Giám đốc vận hành bằng nguoi_dung.dat_goi thật. Đọc lại vai đã lưu,
rồi đăng nhập bằng tài khoản đó gọi đúng cửa quyền duyệt chi (ho_so_tt) và cửa Tài chính.
Chỉ tạo và đọc tài khoản giả của ca, không chạm tài khoản thật.
"""

import uuid

import frappe

from vagabond import ho_so_tt as hs_tt
from vagabond import nguoi_dung as nd
from vagabond import tai_chinh as tc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

VAI_NGOAI_GOI = "KT914 Vai ngoài gói"


def _vai_co_that():
	# Vai ngoài gói của riêng ca (bench cài mới không có sẵn vai nào ngoài gói chắc chắn có, 19/12).
	if not frappe.db.exists("Role", VAI_NGOAI_GOI):
		frappe.get_doc({"doctype": "Role", "role_name": VAI_NGOAI_GOI, "desk_access": 1}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("Role", VAI_NGOAI_GOI))
	return set(frappe.get_all("Role", pluck="name"))


def _user(email, vai):
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử", "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	u.add_roles(*vai)
	return email


@ca("v914 xếp gói Giám đốc vận hành trên ERPNext thật: gỡ duyệt chi giám đốc, đủ vai vận hành, giữ vai ngoài gói; "
	"cửa duyệt chi kế toán, giám đốc và Tài chính đều từ chối")
def _gdvh():
	co = _vai_co_that()
	dau = (set(nd.GOI_THEO_KEY["qlch"]["vai"]) | set(nd.GOI_THEO_KEY["kho"]["vai"]) | {"AP Giám đốc", VAI_NGOAI_GOI}) & co
	dung("ca có vai AP Giám đốc và vai ngoài gói trên site thử", {"AP Giám đốc", VAI_NGOAI_GOI} <= dau)
	email = _user("gdvh%s@example.com" % uuid.uuid4().hex[:8], sorted(dau))
	that_truoc = {r.name: r.enabled for r in frappe.get_all("User", filters={"name": ["not like", "gdvh%@example.com"]},
		fields=["name", "enabled"], limit_page_length=0)}
	kq = nd.dat_goi(email, "gdvh")
	la("tên gói", kq["goi_ten"], "Giám đốc vận hành")
	sau = set(frappe.get_roles(email))
	dung("đã gỡ AP Giám đốc", "AP Giám đốc" not in sau)
	dung("vai ngoài gói giữ nguyên", VAI_NGOAI_GOI in sau)
	la("vai trong gói đúng gói Giám đốc vận hành", sorted(sau & nd.VAI_QUAN_LY), sorted(set(nd.GOI_THEO_KEY["gdvh"]["vai"]) & co))
	la("không vai tài chính nào", sorted(sau & nd.VAI_TAI_CHINH), [])
	goc = frappe.session.user
	try:
		frappe.set_user(email)
		for ten, nhom in (("giám đốc", hs_tt.VAI_GD), ("kế toán", hs_tt.VAI_FIN)):
			try:
				hs_tt._kiem(nhom, "duyệt hồ sơ ở cấp %s" % ten)
				dung("duyệt chi cấp %s phải bị chặn" % ten, False)
			except frappe.ValidationError:
				frappe.clear_messages()
		dung("không vào được phân hệ Tài chính", not tc.co_quyen())
		dung("vẫn quản lý cửa hàng và kho", {"VGB - Quản lý cửa hàng", "Stock Manager"} & co <= set(frappe.get_roles()))
	finally:
		frappe.set_user(goc)
	that_sau = {r.name: r.enabled for r in frappe.get_all("User", filters={"name": ["not like", "gdvh%@example.com"]},
		fields=["name", "enabled"], limit_page_length=0)}
	la("tài khoản khác của site giữ nguyên", that_sau, that_truoc)
