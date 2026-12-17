# -*- coding: utf-8 -*-
"""v891: ca TÍCH HỢP cho đăng nhập nhân viên bằng số điện thoại + mã Zalo (Codex #856).

Codex đòi: ca khung thay nguồn tài khoản, phép đối mã và `login_as` bằng hàm giả nên chỉ
chứng minh thứ tự gọi. Ở đây chạy THẬT trên ERPNext:
  1. tài khoản giả có số điện thoại thật sự lưu trong User, đọc qua `_cap_so_tai_khoan`;
  2. mã thật trong bảng Vagabond OTP (băm bằng đúng `dang_nhap._bam`), đối bằng `kiem_ma`;
  3. `LoginManager.login_as` thật của Frappe mở phiên: phiên mới mang ĐÚNG tài khoản;
  4. tài khoản tắt, tài khoản quản trị, mã sai: không mở phiên, mã sai được đếm.

Mọi tài khoản, mã, phiên là dữ liệu giả của ca, nằm trong điểm lưu của nen.py rồi lùi lại.
Phiên Frappe còn một bản trong bộ đệm: ca tự xoá khoá đó và trả người dùng, phiên, request
về như trước khi chạy. Số điện thoại giả chọn sao cho không trùng số nào đang có trên site.
"""

import random
from datetime import timedelta

import frappe
from frappe.utils import now_datetime

from vagabond import dang_nhap as dn
from vagabond import dang_nhap_nv as nv
from vagabond.khung.kiem_that.nen import ca, dung, la


def _so_trong():
	"""Số di động giả chưa gắn tài khoản nào trên site (đọc đúng nguồn của tính năng)."""
	co = {nv.chin_so(so) for so, _ in nv._cap_so_tai_khoan()}
	while True:
		so9 = "9" + "".join(random.choice("0123456789") for _ in range(8))
		if so9 not in co:
			return so9


def _tk(ten, so9, bat=1, vai=(), dang_so=None, khong_so=False):
	email = "%s-%s@kiem-thu.vi-du.vn" % (ten, so9)
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Thử " + ten, "send_welcome_email": 0,
		"enabled": 1, "user_type": "System User", "mobile_no": "" if khong_so else (dang_so or ("0" + so9))})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	for v in vai:
		if not frappe.db.exists("Role", v):
			# Bench cài mới chưa có vai riêng của site (Quản lý người dùng): dựng trong điểm lưu của ca.
			frappe.get_doc({"doctype": "Role", "role_name": v, "desk_access": 1}).insert(ignore_permissions=True)
		u.append("roles", {"role": v})
	if vai:
		u.save(ignore_permissions=True)
	if not bat:
		frappe.db.set_value("User", email, "enabled", 0)
	return email


def _ma(so9, ma="246810"):
	d = frappe.new_doc("Vagabond OTP")
	d.sdt = "84" + so9
	d.ma_bam = dn._bam(ma)
	d.het_han = now_datetime() + timedelta(minutes=5)
	d.insert(ignore_permissions=True)
	return d.name


class _Phien(object):
	"""Ngữ cảnh request + LoginManager thật để `login_as` chạy như lúc nhân viên bấm Đăng nhập.
	Trả lại người dùng, phiên, request, cookie, login_manager như cũ khi ra."""

	def __enter__(self):
		from frappe.auth import CookieManager, LoginManager
		from frappe.utils import set_request
		loc = frappe.local
		# Chỉ nhớ thuộc tính đang có: thuộc tính vốn vắng mà trả về None thì mã khác thấy request None (hasattr) rồi ngã.
		self.cu = {k: getattr(loc, k) for k in ("request", "session", "session_obj", "login_manager",
			"cookie_manager", "request_ip") if hasattr(loc, k)}
		self.vang = [k for k in ("request", "session_obj", "login_manager", "cookie_manager", "request_ip")
			if not hasattr(loc, k)]
		self.nguoi = frappe.session.user
		set_request(method="POST", path="/api/method/vagabond.dang_nhap_nv.dang_nhap")
		loc.request_ip = "127.0.0.1"
		loc.cookie_manager = CookieManager()
		lm = LoginManager.__new__(LoginManager)
		lm.user, lm.info, lm.full_name, lm.user_type, lm.resume = None, None, None, None, False
		loc.login_manager = lm
		return self

	def sid(self):
		return (getattr(frappe.local, "session", None) or {}).get("sid")

	def __exit__(self, *a):
		s = self.sid()
		if s and s != (self.cu.get("session") or {}).get("sid"):
			try:
				frappe.cache.hdel("session", s)
			except Exception:
				pass
		frappe.set_user(self.nguoi)
		for k, v in self.cu.items():
			setattr(frappe.local, k, v)
		for k in self.vang:
			if hasattr(frappe.local, k):
				try:
					delattr(frappe.local, k)
				except Exception:
					pass
		return False


@ca("v891 đăng nhập mã Zalo: mã đúng mở phiên Frappe THẬT của đúng tài khoản nhân viên, mã đã dùng không dùng lại được")
def _vao_that():
	so9 = _so_trong()
	tk = _tk("nv", so9, vai=("Sales User",))
	ma_ten = _ma(so9)
	with _Phien() as p:
		r = nv.dang_nhap("0" + so9, "246810")
		la("trả ok", r, {"ok": 1})
		la("phiên mới mang đúng tài khoản", frappe.session.user, tk)
		dung("có mã phiên mới", bool(p.sid()))
	la("ra khỏi ca: người chạy bench trở lại như cũ", frappe.session.user != tk, True)
	la("mã đã đánh dấu dùng", frappe.db.get_value("Vagabond OTP", ma_ten, "da_dung"), 1)
	with _Phien():
		r = nv.dang_nhap("0" + so9, "246810")
		la("dùng lại mã: không mở phiên", (r.get("ok"), r.get("ly_do"), frappe.session.user != tk), (0, "ma_het_han", True))


@ca("v891 đăng nhập mã Zalo: mã sai không mở phiên và được đếm; tài khoản tắt, quản trị, số trùng hai tài khoản bị chặn trước khi đối mã")
def _chan_that():
	so9 = _so_trong()
	tk = _tk("nv", so9)
	ma_ten = _ma(so9)
	with _Phien():
		nguoi = frappe.session.user
		r = nv.dang_nhap("0" + so9, "111111")
		la("mã sai", (r.get("ok"), r.get("ly_do"), frappe.session.user), (0, "ma_khong_dung", nguoi))
	la("đếm một lần sai", frappe.db.get_value("Vagabond OTP", ma_ten, "so_lan_sai"), 1)
	for ten, bat, vai, ly in (("tat", 0, (), "tat"), ("qt", 1, ("System Manager",), "quan_tri"),
			("qlnd", 1, ("Quản lý người dùng",), "quan_tri")):
		s9 = _so_trong()
		_tk(ten, s9, bat=bat, vai=vai)
		m9 = _ma(s9)
		with _Phien():
			nguoi = frappe.session.user
			r = nv.dang_nhap("0" + s9, "246810")
			la("%s: chặn, không mở phiên" % ten, (r.get("ly_do"), frappe.session.user), (ly, nguoi))
		la("%s: mã không bị dùng" % ten, frappe.db.get_value("Vagabond OTP", m9, "da_dung"), 0)
	s9 = _so_trong()
	# User.mobile_no là khoá duy nhất trên v16: tài khoản thứ hai mang cùng số ở dạng khác (+84), như số lưu tay.
	_tk("a", s9)
	_tk("b", s9, dang_so="+84" + s9)
	with _Phien():
		r = nv.dang_nhap("0" + s9, "246810")
		la("hai tài khoản cùng số", r.get("ly_do"), "nhieu")
	la("tài khoản đầu không bị đụng", frappe.db.get_value("User", tk, "enabled"), 1)


@ca("v891 cửa gửi mã nhân viên: tài khoản tắt và quản trị KHÔNG sinh mã (không tốn tin), số lạ báo khong_co")
def _gui_that():
	for ten, bat, vai, ly in (("tat", 0, (), "tat"), ("qt", 1, ("System Manager",), "quan_tri")):
		s9 = _so_trong()
		_tk(ten, s9, bat=bat, vai=vai)
		r = nv.gui_ma("0" + s9)
		la("%s: chặn" % ten, r.get("ly_do"), ly)
		la("%s: không có mã nào cho số này" % ten, frappe.db.count("Vagabond OTP", {"sdt": "84" + s9}), 0)
	la("số chưa gắn tài khoản", nv.gui_ma("0" + _so_trong()).get("ly_do"), "khong_co")


def _ho_so(so9, tk, moi):
	"""Hồ sơ nhân sự giả tối thiểu (chỉ số, tài khoản, cờ tài khoản do lời mời tạo), ghi thẳng
	bảng để không chạy luồng mời (không gửi thư). Nằm trong điểm lưu của ca."""
	from vagabond import ho_so_nhan_su as hs_m
	d = frappe.new_doc(hs_m.DT)
	d.name = "HSNS-THU-891-" + so9
	d.sdt = "0" + so9
	d.nguoi_dung = tk
	d.tai_khoan_moi = moi
	d.db_insert()
	return d.name


@ca("v891 Codex #856 vòng 2: số người mời gõ trong hồ sơ nhân sự KHÔNG mở được tài khoản có sẵn; chỉ mở tài khoản do chính lời mời tạo")
def _so_ho_so_that():
	# 1. Tài khoản có sẵn đã có số riêng, người mời gõ số khác vào hồ sơ: số đó không mở được.
	so_chu, so_moi = _so_trong(), _so_trong()
	tk = _tk("coso", so_chu, vai=("Accounts Manager",))
	_ho_so(so_moi, tk, 0)
	_ma(so_moi)
	with _Phien():
		nguoi = frappe.session.user
		r = nv.dang_nhap("0" + so_moi, "246810")
		la("số người mời gõ: không mở phiên tài khoản có sẵn", (r.get("ly_do"), frappe.session.user), ("khong_co", nguoi))
	la("cửa gửi mã cũng không gửi tới số người mời gõ", nv.gui_ma("0" + so_moi).get("ly_do"), "khong_co")
	# 2. Tài khoản có sẵn chưa có số, hồ sơ mời vào tài khoản có sẵn (tai_khoan_moi 0): vẫn không tin.
	s2 = _so_trong()
	tk2 = _tk("chuaso", s2, khong_so=True)
	_ho_so(s2, tk2, 0)
	la("tài khoản có sẵn chưa có số: số hồ sơ không mở", nv._xet_so("0" + s2)[0], "khong_co")
	# 3. Tài khoản do chính lời mời tạo: số trong hồ sơ mở được (đường nhân viên mới).
	s3 = _so_trong()
	tk3 = _tk("moi", s3, khong_so=True)
	_ho_so(s3, tk3, 1)
	_ma(s3)
	with _Phien():
		r = nv.dang_nhap("0" + s3, "246810")
		la("tài khoản do lời mời tạo: mở phiên đúng tài khoản", (r.get("ok"), frappe.session.user), (1, tk3))
	# 4. Số riêng của tài khoản có sẵn vẫn mở được như cũ.
	la("số trong ô điện thoại tài khoản vẫn đúng tài khoản", nv._xet_so("0" + so_chu)[:2], ("", tk))
