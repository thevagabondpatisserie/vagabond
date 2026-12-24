# -*- coding: utf-8 -*-
"""Ca kiểm v1006 (anh Việt duyệt 24/12/2026): Quầy D1 ở ô Bếp phụ trách, bếp và kho mặc định
của thành phẩm, chặn Kho tổng 307 cho thành phẩm, tắt 18 mã BTP cũ.

Dữ liệu giả cùng dạng (MON-x, NHOM-x, kho "... - TV"), trừ danh sách mã tắt của chính bản vá.
"""

import io
import os
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import bep_phu_trach as bpt  # noqa: E402
from vagabond import kho_san_xuat as ks  # noqa: E402
from vagabond import ten_btp as B  # noqa: E402
from vagabond.patches import v1006_btp_thanh_pham as V  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CU = "\nBếp Pastry\nBếp Baker\nBếp Lab"
Q = "Quầy D1"
K307 = B.KHO_GOC


@ca("v1006 chèn Quầy D1 vào cuối, giữ dòng trống đầu và thứ tự cũ; lượt hai không đổi gì")
def _them():
	moi, them = bpt.them_lua_chon(CU)
	la("lượt một", (moi, them), (CU + "\n" + Q, [Q]))
	la("lượt hai giữ nguyên", bpt.them_lua_chon(moi), (moi, []))
	la("đã có, thừa khoảng trắng: không thêm trùng", bpt.them_lua_chon(CU + "\n Quầy D1 ")[1], [])
	la("ô rỗng", bpt.them_lua_chon(None), ("\n" + Q, [Q]))
	la_sau = CU + "\n" + Q + "\nBếp Lạ B"
	la("lựa chọn lạ thêm sau: lượt sau không đổi", bpt.them_lua_chon(la_sau), (la_sau, []))


class _Db:
	def __init__(self, cf, hong=None):
		self.cf, self.ghi, self.hong = cf, [], hong

	def get_value(self, dt, loc, truong):
		if dt == "Custom Field" and isinstance(loc, dict):
			x = self.cf.get(loc["dt"])
			return x["name"] if x and loc["fieldname"] == bpt.O_BEP else None
		for x in self.cf.values():
			if x["name"] == loc:
				return x[truong]
		raise AssertionError("đọc lạ %s %s" % (dt, loc))

	def set_value(self, dt, ten, truong, gia_tri):
		if ten == self.hong:
			raise RuntimeError("ghi Custom Field hỏng")
		self.ghi.append((dt, ten, truong))
		for x in self.cf.values():
			if x["name"] == ten:
				x[truong] = gia_tri


def _hai_o():
	return {"Item": {"name": "Item-custom_bep_phu_trach", "options": CU},
		"Item Group": {"name": "Item Group-custom_bep_phu_trach", "options": CU}}


def _f(db, nhat_ky=None):
	f = um.MagicMock()
	f.db = db
	f.clear_cache = lambda **k: None
	f.get_traceback = lambda: "Traceback"
	f.log_error = (lambda *a, **k: nhat_ky.append(a)) if nhat_ky is not None else \
		(lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được lỗi")))
	return f


@ca("v1006 migrate hai lượt chỉ ghi options hai Custom Field một lần; site chưa có ô thì bỏ qua; ghi hỏng thì báo hỏng")
def _dung():
	db = _Db(_hai_o())
	with um.patch.object(bpt, "frappe", _f(db)):
		la("lượt một", bpt.dung(), {"Item": [Q], "Item Group": [Q]})
		la("lượt hai", bpt.dung(), {"Item": [], "Item Group": []})
	la("chỉ ghi hai lần vào options", db.ghi, [("Custom Field", "Item-custom_bep_phu_trach", "options"),
		("Custom Field", "Item Group-custom_bep_phu_trach", "options")])
	db = _Db({})
	with um.patch.object(bpt, "frappe", _f(db)):
		la("chưa có ô: không thêm", bpt.dung(), {"Item": [], "Item Group": []})
	la("chưa có ô: không ghi", db.ghi, [])
	s = io.open(os.path.join(GOC, "vagabond", "bep_phu_trach.py"), encoding="utf-8").read()
	dung("không tự tạo Custom Field", "create_custom_field" not in s and "insert(" not in s)
	nk = []
	db = _Db(_hai_o(), hong="Item-custom_bep_phu_trach")
	with um.patch.object(bpt, "frappe", _f(db, nk)):
		nem("ghi hỏng thì after_migrate báo hỏng", bpt.dung, RuntimeError)
	la("Error Log đúng ô", [a[1] for a in nk], ["bep_phu_trach: them lua chon Item"])
	la("ô còn lại vẫn được thêm", db.cf["Item Group"]["options"], CU + "\n" + Q)


def _ks_frappe(o_mon, nhom, bep_nhom):
	f = um.MagicMock()
	f.db.get_value = lambda dt, ma, truong: {"custom_bep_phu_trach": o_mon, "item_group": nhom}[truong]
	f.get_all = lambda *a, **k: [{"name": nhom, "parent_item_group": "", "custom_bep_phu_trach": bep_nhom}]
	return f


@ca("v1006 máy chủ: món Quầy D1 không rơi về bếp Baker của nhóm; nhóm gần nhất đã khai thì quyết")
def _uu_tien():
	def bep(o_mon, bep_nhom="Bếp Baker"):
		with um.patch.object(ks, "frappe", _ks_frappe(o_mon, "NHOM-A", bep_nhom)):
			return ks._bep_cua_mon("MON-1")
	la("món Quầy D1, nhóm Baker", bep(Q), None)
	la("món Bếp Lab, nhóm Baker", bep("Bếp Lab"), None)
	la("món Pastry", bep("Bếp Pastry"), "pastry")
	la("món trống theo nhóm", bep(""), "baker")
	la("món None theo nhóm", bep(None), "baker")
	la("nhóm Quầy D1", bep("", Q), None)
	la("Quầy D1 không thành mã bếp có kho", ks.bep_tu_chuoi(Q), None)
	bep_cua = {"NHOM-CHA": "Bếp Baker", "NHOM-CON": Q}
	cha = {"NHOM-CON": "NHOM-CHA", "NHOM-CHAU": "NHOM-CON"}
	la("cháu trống, con Quầy D1, cha Baker", ks.bep_theo_nhom("NHOM-CHAU", bep_cua, cha), None)
	la("con trống thì leo lên cha", ks.bep_theo_nhom("NHOM-CON", {"NHOM-CHA": "Bếp Baker"}, cha), "baker")
	la("vòng lặp không treo", ks.bep_theo_nhom("A", {}, {"A": "B", "B": "A"}), None)
	from vagabond import cong_thuc as ct
	la("tab công thức: món nước vẫn là Quầy Bar", ct.phan_tab(True, Q, "Cacao"), "bar")


@ca("v1006 kho_mac_dinh: Quầy D1 ra Kho D1; la_thanh_pham gồm tiền tố thành phẩm và BATP, không gồm BAPK, BTP")
def _thuan_ten():
	la("Quầy D1", B.kho_mac_dinh(Q), B.KHO_D1)
	la("viết thường", B.kho_mac_dinh("quầy d1"), B.KHO_D1)
	la("Pastry như cũ", B.kho_mac_dinh("Bếp Pastry"), "Pastry - Nguyên liệu - TV")
	for ma in list(ks.TIEN_TO_THANH_PHAM) + ["BATP"]:
		dung(ma + " là thành phẩm", B.la_thanh_pham(ma + "00001"))
	for ma in ("BAPK00001", "BTPB00001", "NVLT00001", "NUCF00001", ""):
		dung(ma + " không phải thành phẩm", not B.la_thanh_pham(ma))


@ca("v1006 kho_goc_moi_dat: chỉ chặn khi vừa đặt 307 (tạo mới, đổi sang 307), không chặn mã cũ còn 307")
def _goc_moi():
	la("tạo mới 307", B.kho_goc_moi_dat([("CT", K307)], None), ["CT"])
	la("đổi sang 307", B.kho_goc_moi_dat([("CT", K307)], {"CT": "Kho X - TV"}), ["CT"])
	la("trống sang 307", B.kho_goc_moi_dat([("CT", K307)], {"CT": None}), ["CT"])
	la("vốn 307, lưu việc khác", B.kho_goc_moi_dat([("CT", K307)], {"CT": K307}), [])
	la("kho khác", B.kho_goc_moi_dat([("CT", "Kho X - TV")], None), [])
	la("bỏ 307", B.kho_goc_moi_dat([("CT", None)], {"CT": K307}), [])


class _Mon(Doi):
	def __init__(self, moi=False, truoc=None, **k):
		super().__init__(**k)
		self._moi, self._truoc = moi, truoc

	def is_new(self):
		return self._moi

	def get_doc_before_save(self):
		return self._truoc

	def has_value_changed(self, f):
		return False


def _dong(kho):
	return [Doi(company="CT", default_warehouse=kho)]


@ca("v1006 hook lưu thành phẩm: tạo mới hay đổi sang 307 thì chặn; mã cũ còn 307 lưu việc khác được; BAPK, món không tồn kho không chặn")
def _hook():
	luu = lambda m: B.khi_luu_mon(m)  # noqa: E731
	nem("tạo thành phẩm kho 307", lambda: luu(_Mon(True, item_code="BAWC09999", is_stock_item=1,
		item_defaults=_dong(K307))), frappe.ValidationError)
	try:
		luu(_Mon(False, _Mon(item_defaults=_dong("Kho D1 - TV")), item_code="BAEN09999", is_stock_item=1,
			item_defaults=_dong(K307)))
		dung("đổi sang 307 phải bị chặn", False)
	except frappe.ValidationError as e:
		dung("câu chặn chỉ cách sửa", "Thành phẩm" in str(e) and "kho thành phẩm" in str(e))
	cu = _Mon(False, _Mon(item_defaults=_dong(K307)), item_code="BANU09999", is_stock_item=1,
		item_name="Bánh mì thử, giữ, tên cũ", item_defaults=_dong(K307))
	luu(cu)
	la("mã cũ còn 307 lưu việc khác được, không đụng tên", cu.item_name, "Bánh mì thử, giữ, tên cũ")
	luu(_Mon(True, item_code="BAPK09999", is_stock_item=1, item_defaults=_dong(K307)))
	luu(_Mon(True, item_code="BACF09999", is_stock_item=0, item_defaults=_dong(K307)))
	luu(_Mon(True, item_code="BATP09999", is_stock_item=1, item_defaults=_dong("Kho Sales Online - TV")))
	dung("ba mã trên lưu được", True)


@ca("v1006 bếp từ kho nguyên liệu, nhieu_nhat bỏ 307 và kho Huỷ, bằng nhau thì theo chữ")
def _bep_kho():
	la("Baker", V.bep_tu_kho("Baker - Nguyên liệu - TV"), "Bếp Baker")
	la("Pastry", V.bep_tu_kho("Pastry - BTP sẵn sàng - TV"), "Bếp Pastry")
	la("D1", V.bep_tu_kho("Kho D1 - TV"), Q)
	la("Lab", V.bep_tu_kho("Kho Lab - TV"), "Bếp Lab")
	la("307 không phải bếp", V.bep_tu_kho(K307), None)
	la("nhiều nhất", V.nhieu_nhat({"A - TV": 2, "B - TV": 5}), "B - TV")
	la("bỏ 307", V.nhieu_nhat({K307: 9, "A - TV": 1}), "A - TV")
	la("bỏ kho Huỷ", V.nhieu_nhat({"Kho Hủy - TV": 9, "Kho Huỷ D1 - TV": 9}), None)
	la("bằng nhau theo chữ", V.nhieu_nhat({"B - TV": 2, "A - TV": 2}), "A - TV")
	la("rỗng", V.nhieu_nhat({}), None)


@ca("v1006 đề xuất thành phẩm: bếp theo lệnh sản xuất rồi công thức; kho theo kho đích lệnh, rồi kho bán; không làm không bán thì bỏ 307; ô đã chọn giữ")
def _de_xuat():
	d = V.de_xuat_thanh_pham
	ra = d({"bep": "", "kho": K307}, dich={"Kho D1 - TV": 3, K307: 9}, nguon={"Pastry - Nguyên liệu - TV": 3, "Kho D1 - TV": 1})
	la("lsx", ra, {"bep": "Bếp Pastry", "ly_do_bep": "lsx", "kho": "Kho D1 - TV", "ly_do_kho": "lsx"})
	ra = d({"bep": "", "kho": ""}, ban={"Kho Sales Online - TV": 4, "Kho D1 - TV": 1}, bep_con=["Bếp Baker", "", "Bếp Baker", "Bếp Pastry"])
	la("bom và bán", ra, {"bep": "Bếp Baker", "ly_do_bep": "bom", "kho": "Kho Sales Online - TV", "ly_do_kho": "ban"})
	la("không làm không bán: bỏ 307", d({"bep": "Bếp Pastry", "kho": K307}), {"kho": "", "ly_do_kho": "bo307"})
	la("từng mua về thì giữ 307", d({"bep": "Bếp Pastry", "kho": K307}, da_mua=True), {})
	la("trống mà không có gì: để nguyên", d({"bep": "", "kho": ""}), {})
	la("bán chỉ ở 307: bỏ 307", d({"bep": "x", "kho": K307}, ban={K307: 5}), {"kho": "", "ly_do_kho": "bo307"})
	la("ô đã chọn khác thì giữ cả hai", d({"bep": "Bếp Lab", "kho": "Kho Riêng - TV"},
		dich={"Kho D1 - TV": 3}, nguon={"Baker - Nguyên liệu - TV": 2}), {})


@ca("v1006 Quầy D1: chỉ BTPN, NU có công thức lấy nguyên liệu ở Kho D1 và ô bếp còn trống")
def _quay():
	la("BTPN D1", V.de_xuat_quay("BTPN00099", "", B.KHO_D1), Q)
	la("NU D1", V.de_xuat_quay("NUCF00099", None, B.KHO_D1), Q)
	la("đã có bếp giữ", V.de_xuat_quay("BTPN00099", "Bếp Lab", B.KHO_D1), None)
	la("công thức kho Lab", V.de_xuat_quay("BTPN00099", "", "Kho Lab - TV"), None)
	la("chưa công thức", V.de_xuat_quay("NUCF00099", "", None), None)
	la("BA không thuộc luật này", V.de_xuat_quay("BANU00099", "", B.KHO_D1), None)


class _DbAp:
	"""Site giả cho ap(): Item {ma: {disabled, custom_bep_phu_trach}}, Item Default {name: (parent, kho)}."""

	def __init__(self, mon, dong, kho_co=()):
		self.mon, self.dong, self.kho_co, self.ghi = mon, dong, set(kho_co), []

	def get_value(self, dt, ma, f):
		assert dt == "Item"
		return self.mon.get(ma, {}).get(f)

	def set_value(self, dt, ten, f, v, update_modified=True):
		dung("không đổi giờ sửa", update_modified is False)
		self.ghi.append((dt, ten, f, v))
		if dt == "Item":
			self.mon[ten][f] = v
		else:
			self.dong[ten] = (self.dong[ten][0], v)

	def exists(self, dt, ten):
		return dt == "Warehouse" and ten in self.kho_co

	def sql(self, q, *a, **k):
		return []


def _ap(db, du, tat=(), them=None):
	f = um.MagicMock()
	f.db = db
	f.db.get_value = lambda dt, ma, fld: "CT" if dt == "Warehouse" else _DbAp.get_value(db, dt, ma, fld)

	class _Moi(Doi):
		def db_insert(self):
			(them if them is not None else []).append(dict(self))
	f.get_doc = lambda d: _Moi(d)
	f.get_all = lambda dt, filters=None, **k: [Doi(name=n, default_warehouse=w)
		for n, (p, w) in sorted(db.dong.items()) if p == filters["parent"]]
	with um.patch.dict("sys.modules", {"frappe": f}):
		return V.ap(du, tat=tat)


@ca("v1006 ap(): tắt mã không dùng; điền Quầy D1, bếp, kho chỉ khi còn trống/307; lượt hai không ghi gì")
def _ap_hai_luot():
	db = _DbAp({"TAT-1": {"disabled": 0}, "TAT-2": {"disabled": 1}, "BTPN-1": {"custom_bep_phu_trach": ""},
		"BA-1": {"custom_bep_phu_trach": ""}, "BA-2": {"custom_bep_phu_trach": "Bếp Lab"}, "BA-3": {"custom_bep_phu_trach": ""}},
		{"D1": ("BA-1", K307), "D2": ("BA-2", "Kho Riêng - TV"), "D3": ("BA-3", K307)}, kho_co={"Kho D1 - TV"})
	du = {"co_bep": True, "quay": [{"name": "BTPN00001", "bep": "", "kho_nguon": B.KHO_D1}],
		"mon": [{"name": "BA-1", "bep": "", "kho": K307}, {"name": "BA-2", "bep": "Bếp Lab", "kho": "Kho Riêng - TV"},
			{"name": "BA-3", "bep": "", "kho": K307}],
		"dich": {"BA-1": {"Kho D1 - TV": 2}}, "nguon": {"BA-1": {"Pastry - Nguyên liệu - TV": 2}}}
	db.mon["BTPN00001"] = {"custom_bep_phu_trach": ""}
	dem = _ap(db, du, tat=("TAT-1", "TAT-2"))
	la("đếm", dem, {"tat": 1, "giu": 0, "quay": 1, "bep": 1, "kho": 1, "bo307": 1})
	la("BA-1 kho D1", db.dong["D1"], ("BA-1", "Kho D1 - TV"))
	la("BA-2 giữ", db.dong["D2"], ("BA-2", "Kho Riêng - TV"))
	la("BA-3 bỏ 307", db.dong["D3"], ("BA-3", None))
	la("TAT-1 tắt", db.mon["TAT-1"]["disabled"], 1)
	la("BTPN Quầy D1", db.mon["BTPN00001"]["custom_bep_phu_trach"], Q)
	so = len(db.ghi)
	du2 = dict(du, mon=[{"name": "BA-1", "bep": "Bếp Pastry", "kho": "Kho D1 - TV"},
		{"name": "BA-2", "bep": "Bếp Lab", "kho": "Kho Riêng - TV"}, {"name": "BA-3", "bep": "", "kho": ""}])
	la("lượt hai", _ap(db, du2, tat=("TAT-1", "TAT-2")), {"tat": 0, "giu": 0, "quay": 0, "bep": 0, "kho": 0, "bo307": 0})
	la("lượt hai không ghi", len(db.ghi), so)
	# Dòng kho trên site đã khác giá trị lúc đọc (người dùng vừa đổi): không đè.
	db = _DbAp({"BA-4": {"custom_bep_phu_trach": "Bếp Pastry"}}, {"D4": ("BA-4", "Kho Người Sửa - TV")}, kho_co={"Kho D1 - TV"})
	_ap(db, {"co_bep": True, "mon": [{"name": "BA-4", "bep": "Bếp Pastry", "kho": K307}], "dich": {"BA-4": {"Kho D1 - TV": 1}}})
	la("dòng kho người dùng vừa đổi thì giữ", db.dong["D4"], ("BA-4", "Kho Người Sửa - TV"))


@ca("v1006 Codex #981: thành phẩm chưa có dòng mặc định thì thêm dòng; bếp thành phẩm suy từ BTP vừa điền Quầy D1 trong cùng lượt")
def _codex_981():
	db = _DbAp({"BA-5": {"custom_bep_phu_trach": "Bếp Pastry"}, "BA-6": {"custom_bep_phu_trach": ""},
		"BTPN00002": {"custom_bep_phu_trach": ""}}, {}, kho_co={"Kho D1 - TV"})
	them = []
	dem = _ap(db, {"co_bep": True, "quay": [{"name": "BTPN00002", "bep": "", "kho_nguon": B.KHO_D1}],
		"mon": [{"name": "BA-5", "bep": "Bếp Pastry", "kho": None}, {"name": "BA-6", "bep": "", "kho": "Kho X - TV"}],
		"dich": {"BA-5": {"Kho D1 - TV": 3}}, "bep_con": {"BA-6": [("BTPN00002", ""), ("BTPB-X", "")]}}, them=them)
	la("thêm đúng một dòng mặc định", [(x["parent"], x["parentfield"], x["company"], x["default_warehouse"]) for x in them],
		[("BA-5", "item_defaults", "CT", "Kho D1 - TV")])
	la("BA-6 nhận bếp Quầy D1 từ BTP vừa điền", db.mon["BA-6"]["custom_bep_phu_trach"], Q)
	la("đếm", (dem["quay"], dem["bep"], dem["kho"]), (1, 1, 1))
	la("bep_cac_con lấy bếp mới khi có", V.bep_cac_con([("A", "Bếp Lab"), ("B", "")], {"B": Q}), ["Bếp Lab", Q])
	# Đã có dòng (dù kho khác) thì không thêm dòng thứ hai.
	db = _DbAp({"BA-7": {"custom_bep_phu_trach": "x"}}, {"D7": ("BA-7", "Kho Riêng - TV")}, kho_co={"Kho D1 - TV"})
	them = []
	_ap(db, {"co_bep": True, "mon": [{"name": "BA-7", "bep": "x", "kho": None}], "dich": {"BA-7": {"Kho D1 - TV": 1}}}, them=them)
	la("có dòng thì không thêm", them, [])


@ca("v1006 danh sách tắt đúng 18 mã anh duyệt, không có 6 mã giữ; bản vá, hook đăng ký đúng chỗ")
def _dang_ky():
	la("18 mã", len(V.TAT), 18)
	la("không trùng", len(set(V.TAT)), 18)
	la("không có mã giữ", [m for m in ("BTPB00138", "BTPB00202", "BTPB00238", "BTPB00279", "BTPB00310", "BTPN00025") if m in V.TAT], [])
	p = io.open(os.path.join(GOC, "vagabond", "patches.txt"), encoding="utf-8").read().split("\n")
	dung("patches.txt có bản vá sau dòng v1006", p.index("vagabond.patches.v1006_btp_thanh_pham") > p.index("vagabond.patches.dong_bo_cau_truc #v1006"))
	from vagabond import hooks
	dung("after_migrate thêm lựa chọn", "vagabond.bep_phu_trach.dung" in hooks.after_migrate)
	dung("hook Item validate", "vagabond.ten_btp.khi_luu_mon" in hooks.doc_events["Item"]["validate"])
	dung("execute() thêm lựa chọn trước khi ghi", "bep_phu_trach.dung()" in io.open(V.__file__, encoding="utf-8").read())
