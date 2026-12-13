"""v800 vai riêng "VGB - Cài đặt nhân sự" (anh Việt 13/12/2026): ca tích hợp THẬT trên ERPNext.

Tầng khung chốt cửa máy chủ bằng vai giả. Tầng này hỏi điều bản giả không trả lời được: vai có được dựng
khi migrate (vai_cua_hang.dung trong after_migrate), và một tài khoản thật chỉ mang vai này cùng vai bán
hàng có qua được các cửa Cài đặt nhân sự khi frappe.get_roles đọc vai thật (Has Role), trong khi Báo cáo
nhân sự vẫn chặn.

Dữ liệu giả: tài khoản thử email example.com do ca tạo, xoá bằng điểm lưu của nen.py. Ca chỉ gọi các cửa
kiểm quyền (không đọc người, nhân viên hay cài đặt thật, Codex #750); phép kiểm cuối chứng minh khối cài đặt
chấm công trên site giữ nguyên.
"""

import uuid

import frappe

from vagabond import bao_cao_ns, bo_phan_ns, cong_viec, onboard, vai_cua_hang
from vagabond import cham_cong as cc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _tk(vai):
	u = "cdns%s@example.com" % uuid.uuid4().hex[:6]
	d = frappe.get_doc({"doctype": "User", "email": u, "first_name": "Quản lý thử", "send_welcome_email": 0,
		"user_type": "System User", "roles": [{"role": v} for v in vai]})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u))
	return u


def _qua(ham):
	try:
		ham()
		return "qua"
	except frappe.PermissionError:
		frappe.clear_messages()
		return "chan"


@ca("v800 vai VGB - Cài đặt nhân sự có sau migrate; tài khoản thật chỉ mang vai này và Sales User mở được mọi màn Cài đặt nhân sự, Báo cáo nhân sự vẫn chặn; không có vai thì bị chặn")
def _vai_that():
	# Chỉ dựng đúng vai này nếu site chưa migrate (không đụng hồ sơ vai thật).
	if not frappe.db.exists("Role", cc.VAI_CAI_DAT_NS):
		vai_cua_hang._dung_vai(cc.VAI_CAI_DAT_NS)
	dung("vai có trong BANG_VAI", any(m["vai"] == cc.VAI_CAI_DAT_NS for m in vai_cua_hang.BANG_VAI))
	dung("vai đã dựng", frappe.db.exists("Role", cc.VAI_CAI_DAT_NS))
	truoc = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='cham_cong'", cc.DT_CD)
	co = _tk([cc.VAI_CAI_DAT_NS, "Sales User"])
	khong = _tk(["Sales User"])
	goc = frappe.session.user
	# Codex #750 (loại 15): chỉ gọi các cửa kiểm quyền, KHÔNG gọi hàm đọc danh sách người, nhân viên,
	# cài đặt thật. Tầng khung (kiem_thu/thu_vai_cai_dat_ns_800) đã chạy thật từng hàm whitelist qua đúng cửa.
	cua = (("cham_cong.la_cai_dat_ns", lambda: cc.la_cai_dat_ns() or frappe.throw("chặn", frappe.PermissionError)),
		("onboard._kiem_cai_dat", onboard._kiem_cai_dat), ("bo_phan_ns._quyen", bo_phan_ns._quyen),
		("cong_viec._kiem_sua", cong_viec._kiem_sua))
	try:
		frappe.set_user(co)
		dung("get_roles đọc vai thật", cc.VAI_CAI_DAT_NS in frappe.get_roles())
		for ten, ham in cua:
			la(ten + ": có vai", _qua(ham), "qua")
		la("Báo cáo nhân sự: có vai vẫn chặn", _qua(bao_cao_ns._kiem_kt_gd), "chan")
		frappe.set_user(khong)
		for ten, ham in cua:
			la(ten + ": không có vai", _qua(ham), "chan")
	finally:
		frappe.set_user(goc)
	la("cài đặt chấm công trên site giữ nguyên", frappe.db.sql("select value from `tabSingles` where doctype=%s and field='cham_cong'", cc.DT_CD), truoc)
