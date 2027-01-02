# -*- coding: utf-8 -*-
"""v1150: đổi tạm người trong lượt gọi xong, phiên đăng nhập THẬT của Frappe phải còn nguyên.

Chạy `frappe.sessions.Session` thật: mở phiên cho tài khoản giả, dựng lượt gọi mang
đúng cookie, làm việc, chạy `session_obj.update` như Frappe làm sau khi trả lời, rồi
dựng lượt gọi thứ hai và hỏi "tôi là ai". Tài khoản, phiên, đợt chi là của ca."""
import frappe

from vagabond import doi_nguoi, du_chi, thu_tien
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la
from vagabond.khung.kiem_that.thu_dang_nhap_nv_891 import _Phien, _so_trong, _tk
from vagabond.khung.kiem_that.thu_du_chi_711 import _dot, _hoa_don_mua


class _May(object):
	"""Phiên thật của một tài khoản; `luot(viec)` là một lượt gọi mang cookie của phiên đó."""

	def __init__(self, tk):
		from frappe.sessions import Session
		self.tk = tk
		with _Phien():
			s = Session(user=tk, resume=False, full_name="Thử", user_type="System User")
			self.sid = s.sid
			self.khoa = getattr(s, "sid_hash", s.sid)
		# _Phien dọn bộ đệm lúc ra: lượt đầu đọc phiên từ bảng Sessions, như sau khi bộ đệm bị xoá.

	def luot(self, viec):
		from frappe.sessions import Session
		from frappe.utils import set_request
		with _Phien():
			set_request(method="POST", path="/api/method/ping", headers={"Cookie": "sid=%s" % self.sid})
			frappe.local.form_dict = frappe._dict()
			s = Session(user=None, resume=True)
			frappe.local.session_obj = s
			ra = (frappe.session.user, viec() if viec else None)
			s.update()
			giu = frappe.cache.hget("session", self.khoa)
		if giu:
			# _Phien vừa dọn khoá này; trả lại đúng bản Frappe đã ghi để lượt sau đọc thấy.
			frappe.cache.hset("session", self.khoa, giu)
		return ra

	def don(self):
		frappe.cache.hdel("session", self.khoa)


@ca("v1150 phiên THẬT: sau khi máy làm thay người khác, lượt gọi kế tiếp vẫn là người đang đăng nhập")
def _giu_phien():
	tk, khac = _tk("gd1150", _so_trong()), _tk("tm1150", _so_trong())

	def lam_thay():
		with doi_nguoi.lam_thay(khac):
			return frappe.session.user

	def nang_quyen():
		with thu_tien.nang_quyen_lap_phieu():
			return frappe.session.user

	for ten, viec, mong in (("làm thay người lập đợt", lam_thay, khac), ("nâng quyền lập phiếu thu", nang_quyen, "Administrator")):
		m = _May(tk)
		try:
			la(ten + ": lượt đầu đang đăng nhập", m.luot(None)[0], tk)
			la(ten + ": trong khối đúng người", m.luot(viec), (tk, mong))
			la(ten + ": lượt kế tiếp còn đăng nhập", m.luot(None)[0], tk)
			la(ten + ": lượt sau nữa còn đăng nhập", m.luot(None)[0], tk)
		finally:
			m.don()


@ca("v1150 phiên THẬT: chốt đợt dự chi do người khác lập, APP đứng tên người lập, người duyệt không bị văng")
def _chot_dot():
	uyen = _tk("lap1150", _so_trong(), vai=("Purchase User", "Purchase Manager", "Accounts User"))
	gd = _tk("duyet1150", _so_trong(), vai=("System Manager",))
	hd = _hoa_don_mua(5000000)
	dot = _dot(hd, 5000000, du_chi.TT_DA_DUYET)
	frappe.db.set_value(du_chi.DT, dot.name, "nguoi_lap", uyen)
	m = _May(gd)
	try:
		ai, kq = m.luot(lambda: du_chi.chot(dot.name))
		la("người bấm là người duyệt", ai, gd)
		la("lập đúng một APP, không lỗi", (len(kq["lap"]), kq["loi"]), (1, []))
		_DA_TAO.append(("Vagabond Ho So TT", kq["lap"][0]))
		la("APP đứng tên người lập đợt", frappe.db.get_value("Vagabond Ho So TT", kq["lap"][0], "nguoi_tao"), uyen)
		la("bấm tiếp vẫn đang đăng nhập", m.luot(None)[0], gd)
	finally:
		m.don()
