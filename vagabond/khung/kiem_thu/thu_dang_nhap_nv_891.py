# -*- coding: utf-8 -*-
"""v891 nhân viên đăng nhập bằng số điện thoại + mã Zalo (anh Việt 17/12/2026).

Gốc sự cố 17/12: một bạn Giao hàng đặt mật khẩu, đăng nhập được một lần rồi quên, gõ sai 19 lần;
lời mời chép dán Zalo khi đó không còn link đặt mật khẩu. Ca ở đây giữ:
- so khớp số điện thoại mọi dạng (0..., 84..., +84, dấu cách) qua ba nguồn;
- chặn số không gắn tài khoản, gắn nhiều tài khoản, tài khoản tắt, tài khoản quản trị;
- cửa gửi mã và cửa đăng nhập xét lại tài khoản mỗi lượt, mã sai không mở phiên;
- lời mời gửi lại / chép Zalo kèm link đặt mật khẩu khi hồ sơ chưa duyệt kể cả đã đăng nhập.
Dữ liệu giả cùng dạng.
"""

import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import dang_nhap_nv as nv
from vagabond import moi_nhan_vien as m


@ca("v891 chín số cuối: 0..., 84..., +84, dấu cách đều về một dạng; số lạ trả rỗng")
def _chin_so():
	for s in ("0900 000 412", "84900000412", "+84 900 000 412", "900000412"):
		la(s, nv.chin_so(s), "900000412")
	for s in ("", None, "0900", "12345678901234", "abc"):
		la("số lạ %r" % (s,), nv.chin_so(s), "")


@ca("v891 tìm tài khoản theo số: gom ba nguồn, bỏ dòng thiếu tài khoản và Administrator, số khác không lẫn")
def _theo_so():
	cap = [("0900 000 412", "a@vi-du.vn"), ("+84900000412", "a@vi-du.vn"), ("0900000412", ""),
		("0900000412", "Administrator"), ("0900000413", "b@vi-du.vn")]
	la("một tài khoản dù ba dòng", nv.tai_khoan_theo_so("900000412", cap), {"a@vi-du.vn"})
	la("số rỗng không khớp gì", nv.tai_khoan_theo_so("", cap), set())


@ca("v891 xét tài khoản: không có, nhiều tài khoản, quản trị, tài khoản tắt đều bị chặn kèm câu chữ; nhân viên đang bật thì được")
def _xet():
	ok = {"tk": "a@vi-du.vn", "bat": 1, "vai": ["Sales User"]}
	la("không có", nv.xet([]), ("khong_co", ""))
	la("hai tài khoản cùng số", nv.xet([ok, dict(ok, tk="b@vi-du.vn")]), ("nhieu", ""))
	la("System Manager dùng mật khẩu", nv.xet([dict(ok, vai=["System Manager"])]), ("quan_tri", ""))
	la("Quản lý người dùng dùng mật khẩu", nv.xet([dict(ok, vai=["Quản lý người dùng"])]), ("quan_tri", ""))
	la("tài khoản tắt", nv.xet([dict(ok, bat=0)]), ("tat", ""))
	la("nhân viên đang bật", nv.xet([ok]), ("", "a@vi-du.vn"))
	for k in ("khong_co", "nhieu", "tat", "quan_tri", "ma_khong_dung", "ma_het_han"):
		dung("có câu cho %s" % k, bool(nv.tra_loi(k)["cau"]))
	dung("không gạch dài", all(chr(0x2013) not in c and chr(0x2014) not in c for c in nv.CAU.values()))


def _chay(ung_vien, phat=None, kiem="", goi=None):
	"""Chạy THẬT hai cửa với nguồn tài khoản, gửi mã, đối mã và phiên đăng nhập giả."""
	from vagabond import dang_nhap as dn
	import frappe as fr
	goi = goi if goi is not None else []
	lm = types.SimpleNamespace(login_as=lambda u: goi.append(("login_as", u)))
	vs = [um.patch.object(nv, "_ung_vien", lambda so9: [dict(u) for u in ung_vien]),
		um.patch.object(dn, "phat_ma", lambda s, k=None: goi.append(("phat_ma", s, k)) or (phat or {"ok": 1, "kenh": "zalo"})),
		um.patch.object(dn, "kiem_ma", lambda s, ma: goi.append(("kiem_ma", s, ma)) or kiem),
		um.patch.object(fr, "local", types.SimpleNamespace(login_manager=lm), create=True)]
	for v in vs:
		v.start()
	return vs, goi


def _dung(vs):
	for v in reversed(vs):
		v.stop()


@ca("v891 cửa gửi mã: nhân viên đang bật thì gửi đúng số dạng 84; tài khoản tắt, quản trị, số lạ KHÔNG gửi (không tốn tin)")
def _gui():
	ok = {"tk": "a@vi-du.vn", "bat": 1, "vai": []}
	vs, goi = _chay([ok])
	try:
		r = nv.gui_ma("0900 000 412", "zalo")
	finally:
		_dung(vs)
	la("gửi được", (r["ok"], goi), (1, [("phat_ma", "84900000412", "zalo")]))
	for uv, so, ly in (([dict(ok, bat=0)], "0900000412", "tat"), ([dict(ok, vai=["System Manager"])], "0900000412", "quan_tri"),
			([], "0900000412", "khong_co"), ([ok], "0900", "so_dien_thoai_khong_dung")):
		vs, goi = _chay(uv)
		try:
			r = nv.gui_ma(so)
		finally:
			_dung(vs)
		la("chặn %s" % ly, (r["ok"], r["ly_do"], goi), (0, ly, []))
	vs, goi = _chay([ok], phat={"ok": 0, "ly_do": "khong_gui_duoc", "kenh": "zalo"})
	try:
		r = nv.gui_ma("0900000412")
	finally:
		_dung(vs)
	la("Zalo lỗi: báo câu và kênh đã thử", (r["ly_do"], r["kenh"], bool(r["cau"])), ("khong_gui_duoc", "zalo", True))


@ca("v891 cửa đăng nhập: mã đúng mở phiên ĐÚNG tài khoản; mã sai, thiếu mã, tài khoản vừa bị tắt thì không mở phiên")
def _vao():
	ok = {"tk": "a@vi-du.vn", "bat": 1, "vai": []}
	vs, goi = _chay([ok])
	try:
		r = nv.dang_nhap("0900000412", "12 34 56")
	finally:
		_dung(vs)
	la("vào được", (r, goi), ({"ok": 1}, [("kiem_ma", "84900000412", "123456"), ("login_as", "a@vi-du.vn")]))
	vs, goi = _chay([ok], kiem="ma_khong_dung")
	try:
		r = nv.dang_nhap("0900000412", "000000")
	finally:
		_dung(vs)
	la("mã sai không mở phiên", (r["ly_do"], [g for g in goi if g[0] == "login_as"]), ("ma_khong_dung", []))
	vs, goi = _chay([ok])
	try:
		r = nv.dang_nhap("0900000412", "123")
	finally:
		_dung(vs)
	la("thiếu mã không đối mã", (r["ly_do"], goi), ("thieu_du_lieu", []))
	vs, goi = _chay([dict(ok, bat=0)])
	try:
		r = nv.dang_nhap("0900000412", "123456")
	finally:
		_dung(vs)
	la("tài khoản bị tắt giữa chừng: không đối mã, không mở phiên", (r["ly_do"], goi), ("tat", []))


@ca("v891 lời mời gửi lại, chép Zalo: hồ sơ chưa duyệt thì kèm link đặt mật khẩu kể cả đã đăng nhập (người mới quên mật khẩu)")
def _link():
	la("chưa đăng nhập", m.can_link_mk("Chưa gửi", False), True)
	la("đã đăng nhập, hồ sơ chưa gửi", m.can_link_mk("Chưa gửi", True), True)
	la("đã đăng nhập, chờ duyệt", m.can_link_mk("Chờ duyệt", True), True)
	la("đã duyệt và đã đăng nhập: không link", m.can_link_mk("Đã duyệt", True), False)
	la("đã duyệt nhưng chưa từng vào (chuyển từ iPOS): có link", m.can_link_mk("Đã duyệt", False), True)
	# Codex #856: người mời không được cầm link của tài khoản quản trị hay tài khoản có từ trước.
	for v in ("System Manager", "Quản lý người dùng", "Administrator"):
		la("vai %s: không link dù chưa đăng nhập" % v, m.can_link_mk("Chưa gửi", False, 1, ["Sales User", v]), False)
	la("tài khoản có từ trước đã đăng nhập: không link (như trước v891)", m.can_link_mk("Chưa gửi", True, 0), False)
	la("tài khoản lời mời tạo, đã đăng nhập, hồ sơ chưa gửi: có link", m.can_link_mk("Chưa gửi", True, 1, ["Sales User"]), True)
	t = m.van_ban_zalo("Phan Gia Huy", "Giao hàng", None, "https://app.vi-du.vn/k", "https://app.vi-du.vn")
	dung("lời mời chỉ cách đăng nhập bằng mã Zalo", "Đăng nhập bằng mã Zalo" in t)
	e = m.thu_html("Huy", "", "", None, "https://x.vn/dat", "https://app.vi-du.vn", goc_anh="")
	dung("email mời chỉ cách đăng nhập bằng mã Zalo", "Đăng nhập bằng mã Zalo" in e)


@ca("v891 Codex #856: hàm sinh link của lời mời trả rỗng cho tài khoản mang vai quản trị ở MỌI đường gọi")
def _lk_quan_tri():
	goi = []
	with um.patch.object(m, "_vai", lambda u=None: {"System Manager", "All"}), \
			um.patch("vagabond.nhan_su._lien_ket_dat_mat_khau", lambda d: goi.append(d) or "https://x.vn/k", create=True):
		la("quản trị: rỗng, không sinh link", (m._lk_mk("qt@vi-du.vn"), goi), ("", []))


@ca("v891 Codex #856 vòng 2: chỉ tin số đã xác nhận cho đúng tài khoản; số người mời gõ không thành chìa khoá tài khoản có sẵn")
def _tin_duoc():
	import frappe as fr
	user = [("0900000001", "co-so@vi-du.vn")]
	ho_so = [("0900000099", "co-so@vi-du.vn", 0),   # người mời gõ số mình vào hồ sơ tài khoản có sẵn
		("0900000098", "chua-so@vi-du.vn", 0),       # tài khoản có sẵn chưa có số: vẫn không tin
		("0900000097", "moi@vi-du.vn", 1),           # tài khoản do lời mời tạo: tin
		("0900000096", "co-so@vi-du.vn", 1),         # cờ mới nhưng tài khoản đã có số khác: không tin
		("0900000095", "moi-2@vi-du.vn", None)]      # thiếu cờ: không tin
	nhan_vien = [("0900000001", "co-so@vi-du.vn"), ("0900000094", "co-so@vi-du.vn"), ("0900000093", "nv@vi-du.vn")]
	cap = nv.cap_tin_duoc(user, ho_so, nhan_vien)
	for so9, mong in (("900000001", {"co-so@vi-du.vn"}), ("900000099", set()), ("900000098", set()),
			("900000097", {"moi@vi-du.vn"}), ("900000096", set()), ("900000095", set()),
			("900000094", set()), ("900000093", {"nv@vi-du.vn"})):
		la("số %s" % so9, nv.tai_khoan_theo_so(so9, cap), mong)
	# Hành vi qua đúng hàm đọc nguồn của cửa đăng nhập: get_all giả trả ba bảng như trên site.
	bang = {"User": [fr._dict(name=t, mobile_no=s) for s, t in user],
		"Employee": [fr._dict(cell_number=s, user_id=t) for s, t in nhan_vien]}
	from vagabond import ho_so_nhan_su as hs_m
	bang[hs_m.DT] = [fr._dict(sdt=s, nguoi_dung=t, tai_khoan_moi=m) for s, t, m in ho_so]
	with um.patch.object(fr, "get_all", lambda dt, **kw: bang[dt], create=True):
		cap2 = nv._cap_so_tai_khoan()
	la("hàm đọc nguồn không còn đưa số người mời gõ", nv.tai_khoan_theo_so("900000099", cap2), set())
	la("hàm đọc nguồn vẫn giữ số tài khoản do lời mời tạo", nv.tai_khoan_theo_so("900000097", cap2), {"moi@vi-du.vn"})
