# -*- coding: utf-8 -*-
"""v900 (anh Việt 18/12/2026): mời nhân viên là máy tự xếp gói theo bộ phận.

Shipper và Sales mới được mời vào app mà không thấy Giao hàng, chỉ thấy các phân hệ ai cũng
thấy. Đường mời tạo tài khoản, ghi bộ phận, không xếp gói; khung thấy tài khoản không có vai vào
Desk thì xếp loại tài khoản web, và màn Quản lý người dùng giấu tài khoản web không vai, nên người
quản lý cũng không tìm ra người mới để mở quyền.

Ca ở đây gọi hàm thật của nguoi_dung với lớp Frappe giả (nen.py) và bản thay tạm từng hàm đọc
site. Ca bench thu_moi_nhan_vien_741 kiểm phần ghi vai thật trên ERPNext.
"""

import io
import os

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

# Giống thu_quan_ly_nguoi_dung: nguoi_dung kéo nhan_su, nhan_su cần lớp User của khung.
import sys  # noqa: E402
import types  # noqa: E402

for _ten in ("frappe.core", "frappe.core.doctype", "frappe.core.doctype.user",
		"frappe.core.doctype.user.user"):
	if _ten not in sys.modules:
		sys.modules[_ten] = types.ModuleType(_ten)
if not hasattr(sys.modules["frappe.core.doctype.user.user"], "User"):
	sys.modules["frappe.core.doctype.user.user"].User = type("User", (object,), {})
if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import nguoi_dung as nd  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(*p):
	with io.open(os.path.join(GOC, *p), encoding="utf-8") as f:
		return f.read()


# ------------------------------------------------------------------ phép thuần

@ca("v900 chỉ gói bậc thấp được tự xếp: Shipper, Quầy, Bếp, Marketing, Sales")
def _goi_tu_dong():
	la("gói tự xếp", sorted(nd.GOI_TU_DONG), sorted(["shipper", "quay", "bep", "marketing", "sales"]))
	for g in nd.GOI:
		if g["k"] in nd.GOI_TU_DONG:
			dung("gói %s bậc <= 3" % g["k"], g["bac"] <= 3)
			dung("gói %s không mang vai quản trị" % g["k"], "System Manager" not in g["vai"])


@ca("v900 đoán gói theo tên bộ phận (Department có đuôi công ty, có dấu)")
def _theo_ten():
	for ten, mong in (
		("Giao hàng - TV", "shipper"),
		("GIAO HÀNG", "shipper"),
		("Sales - TV", "sales"),
		("Sales và bán sỉ - TV", "sales"),
		("Cửa hàng D1 - TV", "quay"),
		("Cửa hàng NVHTN", "quay"),
		("Bếp Pastry - TV", "bep"),
		("Bếp Baker", "bep"),
		("Sonneto Lab - TV", "bep"),
		("Marketing - TV", "marketing"),
		("Kho - TV", ""),
		("Kế toán - TV", ""),
		("Thu mua - TV", ""),
		("Ban Giám đốc - TV", ""),
		("Blab - TV", ""),
		("", ""),
		(None, ""),
	):
		la("bộ phận %r" % ten, nd.goi_goi_y(ten, {})[0], mong)
	la("nguồn là tên bộ phận", nd.goi_goi_y("Giao hàng - TV")[1], "ten_bo_phan")


@ca("v900 bộ phận đã có người giữ gói: theo số đông, hoà lấy gói ít quyền, số đông gói cao thì không tự xếp")
def _theo_so_dong():
	la("số đông Sales", nd.goi_goi_y("Cửa hàng D1 - TV", {"quay": 1, "sales": 3}), ("sales", "dong_bo_phan"))
	la("hoà lấy Quầy (bậc 2) thay Sales (bậc 3)", nd.goi_goi_y("X", {"sales": 2, "quay": 2})[0], "quay")
	la("số đông Kho thì để người quản lý xếp", nd.goi_goi_y("Giao hàng - TV", {"kho": 3, "shipper": 1}), ("", ""))
	la("hoà Kho với Shipper lấy Shipper", nd.goi_goi_y("Kho - TV", {"kho": 1, "shipper": 1})[0], "shipper")
	la("số 0, chữ, khoá lạ bị bỏ, quay về đoán theo tên", nd.goi_goi_y("Giao hàng - TV", {"sales": 0, "quay": "x", "la": 9}),
		("shipper", "ten_bo_phan"))
	la("giám đốc số đông không bao giờ tự xếp", nd.goi_goi_y("Sales - TV", {"giamdoc": 5})[0], "")


@ca("v900 câu báo nói gói đã xếp và chỗ đổi, hoặc chỗ xếp tay khi bộ phận chưa có gói mặc định")
def _cau():
	c = nd.cau_xep_goi("Giao hàng - TV", "shipper", "ten_bo_phan")
	dung("nói tên gói", "Shipper" in c)
	dung("bỏ đuôi công ty", "Giao hàng" in c and " - TV" not in c)
	dung("chỉ chỗ đổi", "Quản lý người dùng" in c)
	c = nd.cau_xep_goi("Kho - TV", "", "")
	dung("chưa có gói: chỉ chip Chưa gán quyền", "chưa có gói quyền mặc định" in c and "Chưa gán quyền" in c)


@ca("v900 tài khoản web là nhân viên (có bộ phận, hồ sơ) thuộc màn Quản lý người dùng; khách vẫn không")
def _pham_vi():
	dung("nhân viên web không vai thuộc", nd.trong_pham_vi_quan_ly("Website User", set(), True))
	dung("khách không thuộc", not nd.trong_pham_vi_quan_ly("Website User", {"Customer"}, False))
	dung("mặc định vẫn như cũ", not nd.trong_pham_vi_quan_ly("Website User", set()))


# ------------------------------------------------------------- hàm chạm hệ (giả)

class _Gia(object):
	"""Thay tạm các hàm đọc ghi site của nguoi_dung trong lúc chạy một ca."""

	def __init__(self, vai=(), da_luu=(), dem=None, co_user=True, loi_dat=False):
		self.vai = set(vai)
		self.co = {}
		if da_luu:
			self.co[(nd.KHOA_GOI_DA_LUU, E)] = ",".join(da_luu)
		self.dem = dem or {}
		self.co_user = co_user
		self.loi_dat = loi_dat
		self.goi_dat = []
		self.lui = []
		self.cu = {}

	@property
	def da_luu(self):
		# Đọc bằng hàm thật của nguoi_dung qua frappe.defaults giả.
		return nd._goi_da_luu(E)

	@da_luu.setter
	def da_luu(self, ds):
		self.co[(nd.KHOA_GOI_DA_LUU, E)] = ",".join(ds)

	def __enter__(self):
		f = nd.frappe
		from contextlib import ExitStack
		from unittest.mock import patch
		from types import SimpleNamespace
		self.khoa = ExitStack()
		from vagabond import quyen_hieu_luc as h
		self.khoa.enter_context(patch.object(h, '_the_he_lich_su', return_value=None))
		for obj, key, val in [(f.db, "sql", lambda query, *a, **kw: [[1]] if "get_lock" in query else []), (f.db, "after_commit", SimpleNamespace(add=lambda fn: None)), (f.db, "after_rollback", SimpleNamespace(add=lambda fn: None)), (f.local, "_vgb_cap_khoa", False), (f.local, "_vgb_b3a_dau", None)]:
			self.khoa.enter_context(patch.object(obj, key, val, create=True))
		self.cu = {"exists": f.db.exists, "savepoint": getattr(f.db, "savepoint", None),
			"rollback": getattr(f.db, "rollback", None), "defaults": getattr(f, "defaults", None),
			"_vai_cua": nd._vai_cua, "_dat_vai": nd._dat_vai, "_dem_goi_bo_phan": nd._dem_goi_bo_phan,
			"generate_hash": getattr(f, "generate_hash", None)}
		g = self
		f.db.exists = lambda dt, ten=None, *a, **k: g.co_user
		f.db.savepoint = lambda moc: None
		f.db.rollback = lambda save_point=None, **k: g.lui.append(save_point)
		f.generate_hash = lambda length=10, **k: "x" * length
		self.cu["message_log"] = getattr(f.local, "message_log", None)
		f.local.message_log = []

		class _Md(object):
			@staticmethod
			def get_user_default(k, u=None):
				return g.co.get((k, u))

			@staticmethod
			def set_user_default(k, v, u=None):
				g.co[(k, u)] = v

			@staticmethod
			def clear_user_default(k, u=None):
				g.co.pop((k, u), None)
		f.defaults = _Md

		def _dat(email, vai_can, cham_vao):
			if g.loi_dat:
				raise f.ValidationError("gia lap luu vai hong")
			g.goi_dat.append((email, set(vai_can), set(cham_vao)))
			g.vai = (g.vai - set(cham_vao)) | (set(vai_can) & set(cham_vao))
			return [], []
		nd._dat_vai = _dat
		nd._vai_cua = lambda email: set(g.vai)

		nd._dem_goi_bo_phan = lambda bo_phan, tru=None: dict(g.dem)
		return self

	def __exit__(self, *a):
		f = nd.frappe
		f.db.exists = self.cu["exists"]
		for k in ("savepoint", "rollback"):
			if self.cu[k] is None:
				delattr(f.db, k)
			else:
				setattr(f.db, k, self.cu[k])
		for k in ("defaults", "generate_hash"):
			if self.cu[k] is None:
				delattr(f, k)
			else:
				setattr(f, k, self.cu[k])
		for k in ("_vai_cua", "_dat_vai", "_dem_goi_bo_phan"):
			setattr(nd, k, self.cu[k])
		if self.cu["message_log"] is None:
			delattr(f.local, "message_log")
		else:
			f.local.message_log = self.cu["message_log"]
		self.khoa.close()
		return False


E = "nv-moi@example.com"


@ca("v900 mời người mới bộ phận Giao hàng: xếp gói Shipper, lưu gói, đánh dấu gói máy xếp")
def _xep_moi():
	with _Gia() as g:
		k, cau = nd.xep_goi_nguoi_moi(E, "Giao hàng - TV")
		la("gói", k, "shipper")
		la("vai sau khi xếp", g.vai, {"Shipper"})
		la("gói đã lưu", g.da_luu, ["shipper"])
		la("dấu gói máy xếp", g.co.get((nd.KHOA_GOI_TU_DONG, E)), "shipper")
		la("chỉ chạm vai trong các gói", g.goi_dat[0][2], nd.VAI_QUAN_LY)
		dung("câu báo nói gói Shipper", "Shipper" in cau)


@ca("v900 người đã có gói hay đã có vai trong gói thì không đụng")
def _khong_dung():
	with _Gia(vai={"Sales User"}) as g:
		la("có vai gói", nd.xep_goi_nguoi_moi(E, "Giao hàng - TV"), ("", ""))
		la("không ghi vai", g.goi_dat, [])
	with _Gia(da_luu=["kho"]) as g:
		la("có gói lưu", nd.xep_goi_nguoi_moi(E, "Giao hàng - TV"), ("", ""))
		la("không ghi vai", g.goi_dat, [])
	with _Gia(co_user=False) as g:
		la("không có tài khoản", nd.xep_goi_nguoi_moi(E, "Giao hàng - TV"), ("", ""))


@ca("v900 bộ phận không có gói mặc định (Kho): không xếp, câu báo chỉ chỗ xếp tay")
def _khong_goi():
	with _Gia() as g:
		k, cau = nd.xep_goi_nguoi_moi(E, "Kho - TV")
		la("không gói", k, "")
		la("không ghi vai", g.goi_dat, [])
		dung("câu chỉ chỗ xếp tay", "Quản lý người dùng" in cau)


@ca("v900 lưu vai hỏng: lùi điểm lưu, lời mời vẫn đi, câu báo nói xếp tay")
def _loi_dat():
	with _Gia(loi_dat=True) as g:
		k, cau = nd.xep_goi_nguoi_moi(E, "Sales - TV")
		la("không gói", k, "")
		la("đã lùi đúng một điểm lưu", len(g.lui), 1)
		dung("điểm lưu có tên", bool(g.lui[0]))
		dung("câu báo xếp tay", "Chưa xếp được gói Sales" in cau)
		la("không đánh dấu gói máy xếp", g.co.get((nd.KHOA_GOI_TU_DONG, E)), None)


@ca("v900 huỷ lời mời gỡ đúng gói máy tự xếp; gói người quản lý đã đổi thì giữ")
def _thu_goi():
	with _Gia() as g:
		nd.xep_goi_nguoi_moi(E, "Sales - TV")
		dung("có vai Sales", "Sales User" in g.vai)
		cau = nd.thu_goi_tu_dong(E)
		la("gỡ hết vai gói", g.vai & nd.VAI_QUAN_LY, set())
		la("bỏ gói lưu", g.da_luu, [])
		la("bỏ dấu", g.co.get((nd.KHOA_GOI_TU_DONG, E)), None)
		dung("câu báo", "Sales" in cau)
		la("gọi lần hai không làm gì", nd.thu_goi_tu_dong(E), "")
	with _Gia() as g:
		nd.xep_goi_nguoi_moi(E, "Sales - TV")
		g.da_luu = ["qlch"]
		la("quản lý đã đổi gói: không gỡ", nd.thu_goi_tu_dong(E), "")
		dung("vai còn nguyên", "Sales User" in g.vai)
		la("dấu đã bỏ", g.co.get((nd.KHOA_GOI_TU_DONG, E)), None)
	with _Gia() as g:
		la("không có dấu: không làm gì", nd.thu_goi_tu_dong(E), "")
		la("không ghi vai", g.goi_dat, [])


@ca("v900 câu báo sau khi mời từ onboard đọc đúng gói máy đã xếp")
def _cau_sau_moi():
	with _Gia():
		la("chưa xếp, chưa có vai: báo xếp tay", "chưa có gói quyền mặc định" in nd.cau_goi_sau_moi(E, "Kho - TV"), True)
		nd.xep_goi_nguoi_moi(E, "Giao hàng - TV")
		dung("đã xếp: nói Shipper", "Shipper" in nd.cau_goi_sau_moi(E, "Giao hàng - TV"))
	with _Gia(vai={"Stock User"}):
		la("có vai sẵn: không nói gì", nd.cau_goi_sau_moi(E, "Kho - TV"), "")


@ca("v900 Đổi gói chức vụ bỏ dấu gói máy xếp, để huỷ lời mời sau đó không gỡ gói người quản lý chọn")
def _dat_goi_bo_dau():
	cu_kiem, cu_vet = nd._kiem, nd._ghi_vet
	nd._kiem = lambda *a, **k: None
	nd._ghi_vet = lambda *a, **k: None
	try:
		with _Gia() as g:
			nd.xep_goi_nguoi_moi(E, "Sales - TV")
			nd.dat_goi(E, "sales")
			la("dấu đã bỏ", g.co.get((nd.KHOA_GOI_TU_DONG, E)), None)
			la("huỷ lời mời không gỡ", nd.thu_goi_tu_dong(E), "")
			dung("vai Sales còn", "Sales User" in g.vai)
	finally:
		nd._kiem, nd._ghi_vet = cu_kiem, cu_vet


@ca("v900 danh sách Quản lý người dùng hiện nhân viên tài khoản web chưa có gói, đếm vào Chưa xếp gói; khách vẫn ẩn")
def _danh_sach():
	users = [
		{"name": "nv-web@example.com", "full_name": "NV Web", "enabled": 1, "last_active": None, "mobile_no": "",
			"phone": "", "creation": "2026-12-17", "user_type": "Website User"},
		{"name": "khach@example.com", "full_name": "Khach", "enabled": 1, "last_active": None, "mobile_no": "",
			"phone": "", "creation": "2026-12-17", "user_type": "Website User"},
	]
	f = nd.frappe
	cu = {"get_all": f.get_all, "_kiem": nd._kiem, "_vai_cua": nd._vai_cua, "_vai_co_that": nd._vai_co_that,
		"_goi_da_luu": nd._goi_da_luu, "_la_quan_tri": nd._la_quan_tri, "_email_nhan_vien": nd._email_nhan_vien}
	f.get_all = lambda dt, **k: [Doi(u) for u in users] if dt == "User" else []
	nd._kiem = lambda *a, **k: None
	nd._vai_cua = lambda e: {"Customer"} if e.startswith("khach") else set()
	nd._vai_co_that = lambda: {"Customer", "Shipper", "Sales User"}
	nd._goi_da_luu = lambda e: []
	nd._la_quan_tri = lambda: True
	nd._email_nhan_vien = lambda: {"nv-web@example.com"}
	try:
		r = nd.danh_sach()
		la("chỉ nhân viên hiện", [x["email"] for x in r["rows"]], ["nv-web@example.com"])
		la("đếm Chưa xếp gói", r["dem"]["chua_gan"], 1)
		r = nd.danh_sach(chip="chua_gan")
		la("chip Chưa gán quyền ra đúng người", [x["email"] for x in r["rows"]], ["nv-web@example.com"])
	finally:
		f.get_all = cu["get_all"]
		for k in ("_kiem", "_vai_cua", "_vai_co_that", "_goi_da_luu", "_la_quan_tri", "_email_nhan_vien"):
			setattr(nd, k, cu[k])


@ca("v900 mọi đường tạo tài khoản nhân viên đều gọi xếp gói; huỷ lời mời, đổi email gỡ gói máy xếp")
def _duong_goi():
	# Ca chốt nguồn (bổ sung cho các ca hành vi ở trên): đường mời mới thêm sau này phải đi qua
	# ho_so_nhan_su._xep_goi, không tự gán vai riêng.
	hs = _doc("ho_so_nhan_su.py")
	mnv = _doc("moi_nhan_vien.py")
	chs = _doc("chuyen_ho_so.py")
	la("số chỗ gọi _tai_khoan trong ho_so_nhan_su", hs.count("= _tai_khoan(email, co_ban)"), 2)
	la("hai chỗ đó đều xếp gói", hs.count(" _xep_goi(nguoi, co_ban"), 2)
	dung("mời thủ công xếp gói", "hs_m._xep_goi(nguoi, p[\"bo_phan\"])" in mnv)
	dung("mời tài khoản người chuyển từ iPOS xếp gói", "hs_m._xep_goi(nguoi, doc.bo_phan)" in chs)
	dung("huỷ lời mời gỡ gói máy xếp", "thu_goi_tu_dong(nguoi)" in mnv)
	dung("đổi email gỡ gói ở tài khoản email sai", "thu_goi_tu_dong(cu)" in hs)


@ca("v900 màn Quản lý người dùng không còn chữ tài khoản web với nhân viên, dòng chưa có gói nói việc cần làm")
def _js():
	js = _doc("public", "js", "bep", "20-danh-muc-quyen.js")
	dung("bỏ nhãn tài khoản web", "· tài khoản web" not in js)
	dung("dòng chưa có gói", "chưa vào được phân hệ nào, bấm để xếp gói" in js)
