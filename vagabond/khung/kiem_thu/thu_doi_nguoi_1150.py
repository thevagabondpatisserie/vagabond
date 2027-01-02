# -*- coding: utf-8 -*-
"""v1150 (anh Việt 28/12/2026): duyệt đợt dự chi xong, bấm lùi thì ra màn đăng nhập.

Máy đổi tạm người bằng `frappe.set_user` rồi chỉ trả lại tên. Mã phiên và dữ liệu
phiên hỏng theo, Frappe ghi bản hỏng vào bộ đệm, lượt gọi sau thành khách.

Bản giả dưới đây chép đúng bốn đoạn của Frappe 16.36.1 liên quan: `set_user`,
`Session.update`, đọc phiên từ bộ đệm, đọc phiên từ bảng. Ca bench cùng tên chạy
`Session` thật."""
import ast
import glob
import os
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
if "frappe.rate_limiter" not in sys.modules:
	_rl = types.ModuleType("frappe.rate_limiter")
	_rl.rate_limit = lambda *a, **k: (lambda ham: ham)
	sys.modules["frappe.rate_limiter"] = _rl

from vagabond import doi_nguoi, du_chi, hddt_cho_xuat, thu_tien, uu_dai_ban  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class _D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__


class _He(object):
	"""Máy chủ giả: một phiên thật trong bộ đệm và trong bảng, mỗi `luot` là một lượt gọi."""

	def __init__(self, nguoi="giamdoc@x.invalid"):
		self.nguoi, self.sid = nguoi, "ma-phien-that"
		self.dem = {self.sid: {"user": nguoi, "sid": self.sid, "data": _D(user=nguoi, last_updated="nay", csrf_token="t")}}

	def _doc(self):
		"""Session.resume của 16.36.1: có bản trong bộ đệm thì tin bản đó, kể cả khi thiếu tên người."""
		data = self.dem[self.sid]["data"]
		return _D(data=data, user=data.get("user") or "Guest", sid=self.sid)

	def ai(self):
		return self._doc().user

	def luot(self, viec):
		p = self._doc()

		def set_user(u):
			p.user, p.sid, p.data = u, u, _D()
		with um.patch.object(doi_nguoi.frappe, "session", p), um.patch.object(doi_nguoi.frappe, "set_user", set_user, create=True):
			try:
				viec(p)
			finally:
				# Session.update chạy sau khi trả lời: không có last_updated thì ghi lại bộ đệm.
				if p.user != "Guest" and not p.data.get("last_updated"):
					p.data.last_updated = "nay"
					self.dem[self.sid] = {"user": p.user, "sid": p.sid, "data": p.data}
		return p


def _ham_ban_hang(ten, **ns):
	"""Chạy đúng thân hàm trong ban_hang.py. Không nạp cả tệp vì CI không có requests."""
	with open(os.path.join(GOC, "ban_hang.py"), encoding="utf-8") as f:
		cay = ast.parse(f.read())
	ham = [x for x in cay.body if isinstance(x, ast.FunctionDef) and x.name == ten]
	exec(compile(ast.Module(body=ham, type_ignores=[]), "ban_hang.py", "exec"), ns)
	return ns[ten]


def _nem(*a, **k):
	raise RuntimeError("hỏng giữa chừng")


@ca("v1150 bản giả đúng lỗi thật: đổi người rồi chỉ trả lại tên thì lượt gọi sau thành khách")
def _():
	he = _He()

	def cu(p):
		doi_nguoi.frappe.set_user("thumua@x.invalid")
		doi_nguoi.frappe.set_user(he.nguoi)
	he.luot(cu)
	la("lượt sau là khách", he.ai(), "Guest")


@ca("v1150 duyệt đợt dự chi: máy lập APP đứng tên người lập đợt, xong giám đốc vẫn còn đăng nhập, kể cả khi lập hỏng")
def _():
	for hong in (False, True):
		he, dung_ten = _He(), []

		def tao(**k):
			dung_ten.append(doi_nguoi.frappe.session.user)
			if hong:
				_nem()
			return {"ma": "APP-1"}

		def viec(p):
			with um.patch.object(du_chi, "_ho_so", lambda: types.SimpleNamespace(tao=tao)):
				for _i in range(2):  # nhiều nhà cung cấp trong một lượt duyệt
					try:
						du_chi._lap_app_thay("thumua@x.invalid", "NCC", [{"hoa_don": "HD", "so_tra": 1}], "DC")
					except RuntimeError:
						pass
		p = he.luot(viec)
		la("hỏng=%s: APP đứng tên người lập đợt" % hong, dung_ten, ["thumua@x.invalid"] * 2)
		la("hỏng=%s: phiên còn nguyên" % hong, (p.user, p.sid, p.data.get("csrf_token")), (he.nguoi, he.sid, "t"))
		la("hỏng=%s: lượt gọi sau vẫn là giám đốc" % hong, he.ai(), he.nguoi)


@ca("v1150 mọi đường nâng quyền khác (lập phiếu thu, ưu đãi tại bàn, hoá đơn ngày cũ, ghi sổ khi hàng đợi hỏng) cũng giữ phiên")
def _():
	def boc(lop):
		def viec(p):
			with lop() as goc:
				la("trả về người gọi", goc, "giamdoc@x.invalid")
				la("trong khối là quyền hệ thống", doi_nguoi.frappe.session.user, "Administrator")
		return viec

	def ngay_cu(p):
		with um.patch.object(hddt_cho_xuat, "_chay_nen_da_nang_quyen", lambda *a, **k: 1):
			hddt_cho_xuat.chay_nen("2026-12-27", "giu_ngay")

	def nen(*a, **k):
		doi_nguoi.frappe.set_user("Administrator")

	def tai_cho(ten_ham, *doi):
		"""Hàng đợi hỏng nên việc nền chạy ngay trong lượt gọi của người dùng."""
		def viec(p):
			_ham_ban_hang(ten_ham, frappe=types.SimpleNamespace(enqueue=_nem, log_error=lambda *a, **k: None, get_traceback=lambda: ""),
				hddt_bu=types.SimpleNamespace(GIAY_MOI_DON=1, job_ghi_so=str), giu_phien=doi_nguoi.giu_phien,
				ghi_so_mot_don_nen=nen, cho_ghi_so_roi_phat_hanh=nen)(*doi)
		return viec

	for ten, viec in (("phiếu thu", boc(thu_tien.nang_quyen_lap_phieu)), ("ưu đãi", boc(uu_dai_ban._luu_bang_quyen_he_thong)),
			("hoá đơn ngày cũ", ngay_cu), ("ghi sổ tại chỗ", tai_cho("_xep_ghi_so", ["HD-1", "HD-2"], "2026-12-28")),
			("lượt chờ tại chỗ", tai_cho("_giao_luot_cho", "2026-12-28", ["HD-1"], True, "cuoi-ngay", "x"))):
		he = _He()
		p = he.luot(viec)
		la(ten + ": phiên còn nguyên", (p.user, p.sid, p.data.get("csrf_token")), (he.nguoi, he.sid, "t"))
		la(ten + ": lượt gọi sau vẫn đăng nhập", he.ai(), he.nguoi)


@ca("v1150 đổi người lồng nhau, và người gọi vốn là Administrator: ra khỏi khối là phiên như cũ")
def _():
	he = _He()

	def long_nhau(p):
		with doi_nguoi.lam_thay("a@x.invalid"):
			with doi_nguoi.lam_thay("Administrator"):
				pass
			la("ra lớp trong thì về người lớp ngoài", doi_nguoi.frappe.session.user, "a@x.invalid")
	he.luot(long_nhau)
	la("lồng nhau: vẫn đăng nhập", he.ai(), he.nguoi)
	he = _He("Administrator")

	def cung_ten(p):
		with doi_nguoi.giu_phien():
			doi_nguoi.frappe.set_user("Administrator")
	he.luot(cung_ten)
	la("cùng tên mà dữ liệu phiên bị làm trống: vẫn đăng nhập", he.ai(), "Administrator")


@ca("v1150 trả lại người gọi hỏng thì ném lỗi, không chạy tiếp bằng quyền người khác")
def _():
	p = _D(user="a@x.invalid", sid="s", data=_D())

	def set_user(u):
		if u == "Administrator":
			p.user = u
	with um.patch.object(doi_nguoi.frappe, "session", p), um.patch.object(doi_nguoi.frappe, "set_user", set_user, create=True), \
			um.patch.object(doi_nguoi.frappe, "PermissionError", PermissionError, create=True):
		def chay():
			with doi_nguoi.lam_thay():
				pass
		nem("ném lỗi", chay)


# Việc nền (lịch chạy, hàng đợi): không có phiên đăng nhập của ai để hỏng.
# KHÔNG thêm hàm chạy trong lượt gọi của người dùng vào đây: dùng doi_nguoi.lam_thay.
VIEC_NEN = {
	("atelier_ai.py", "chay_nen"), ("ban_hang.py", "ra_trung_hang_dem"), ("ban_hang.py", "dong_bo_doanh_so_tu_dong"),
	("ban_hang.py", "ghi_so_mot_don_nen"), ("ban_hang.py", "chuoi_cuoi_ngay_nen"), ("ban_hang.py", "cho_ghi_so_roi_phat_hanh"),
	("ban_hang.py", "phat_hanh_cuoi_ngay"), ("ban_hang.py", "canh_bao_hddt_sot"), ("ban_hang.py", "xuat_rai_trong_ngay"),
	("ban_hang.py", "bao_dong_ghi_so"), ("ban_hang.py", "xuat_hddt_con_thieu_tu_dong"), ("de_nghi_chi.py", "doi_soat_tu_dong"),
	("diem_han.py", "het_han_tu_dong"), ("doi_soat_thu.py", "doc_dinh_ky"), ("doi_soat_vendor.py", "quet_moi_gio"),
	("hoa_don_thu.py", "doc_dinh_ky"), ("hoan_tien.py", "doi_soat_tu_dong"), ("ke_hoach_sx.py", "tu_lap_nua_dem"),
	("viec_tu_dong.py", "chay"), ("zalo_tro_ly.py", "tra_loi"),
}


def _goi_set_user(ma):
	"""[(tên hàm, có whitelist)] các hàm gọi thẳng frappe.set_user."""
	ra = []
	for x in ast.walk(ast.parse(ma)):
		if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
				isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", "")) == "set_user" for c in ast.walk(x)):
			ra.append((x.name, any("whitelist" in ast.dump(d) for d in x.decorator_list)))
	return ra


@ca("v1150 không chỗ mới nào gọi thẳng frappe.set_user trong lượt gọi của người dùng")
def _():
	la("phép dò nhận ra", _goi_set_user("@frappe.whitelist()\ndef a():\n\tfrappe.set_user('x')\ndef b():\n\tpass"), [("a", True)])
	co, mo_cua = set(), []
	for p in glob.glob(os.path.join(GOC, "**", "*.py"), recursive=True):
		tep = os.path.relpath(p, GOC).replace(os.sep, "/")
		if tep.startswith(("khung/", "patches/")) or tep == "doi_nguoi.py":
			continue
		with open(p, encoding="utf-8") as f:
			ma = f.read()
		if "set_user" not in ma:
			continue
		for ten, wl in _goi_set_user(ma):
			co.add((tep, ten))
			if wl:
				mo_cua.append((tep, ten))
	la("chỉ các việc nền đã khai", sorted(co - VIEC_NEN), [])
	la("danh sách không có tên thừa", sorted(VIEC_NEN - co), [])
	dung("không việc nền nào mở cửa cho người dùng gọi", not mo_cua)
