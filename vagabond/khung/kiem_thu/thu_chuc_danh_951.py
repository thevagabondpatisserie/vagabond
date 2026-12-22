"""Ca kiểm v951: chức danh trong từng bộ phận (anh Việt 22/12/2026).

Bộ phận là Marketing, chức danh là Designer. Chức danh một nguồn ở Employee.designation, tách khỏi Cấp quản lý (ô
chuc_vu trên hồ sơ nhân sự, đi kèm quyền). Dữ liệu trong ca là dữ liệu giả.
"""

import json
import re
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import bo_phan_ns as bpn
from vagabond import chuc_danh_ns as cv
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]


def _kh(dang_co, *goi, goc=None):
	return cv.ke_hoach(dang_co, dang_co if goc is None else goc, [{"cu": a, "ten": b} for a, b in goi])


@ca("v951 danh mục chức danh: thêm, đổi tên, bỏ; bỏ rồi thêm lại đúng tên là giữ nguyên; tên trống, trùng không dấu, quá dài bị chặn")
def _ke_hoach():
	loi, k = _kh(["Designer", "Chụp ảnh"], ("Designer", "  Thiết   kế "), ("", "Content"))
	la("đổi, bỏ, thêm", (loi, k), ("", {"doi": [("Designer", "Thiết kế")], "bo": ["Chụp ảnh"], "them": ["Content"], "ds": ["Thiết kế", "Content"]}))
	loi, k = _kh(["Designer"], ("", "Designer"))
	la("bỏ rồi thêm lại đúng tên", (loi, k["bo"], k["them"], k["doi"]), ("", [], [], []))
	loi, k = _kh(["Thu ngan"], ("", "Thu ngân"))
	la("bỏ rồi thêm lại khác dấu là sửa cách viết", (loi, k["bo"], k["them"], k["doi"]), ("", [], [], [("Thu ngan", "Thu ngân")]))
	loi, k = _kh(["A", "B"], ("A", "B"), ("B", "A"))
	la("đổi tên cho nhau", (loi, k["doi"]), ("", [("A", "B"), ("B", "A")]))
	dung("trống", _kh([], ("", " "))[0] == "Ghi tên chức danh.")
	dung("trùng không dấu", _kh([], ("", "Pha chế"), ("", "pha che"))[0].startswith("Bộ phận đã có chức danh"))
	dung("dài", "60 ký tự" in _kh([], ("", "x" * 61))[0])
	dung("dấu lạ", bool(_kh([], ("", "<b>A"))[0]))
	la("sai dạng", [bool(cv.ke_hoach([], [], x)[0]) for x in (None, "A", ["A"], [{"ten": "x%d" % i} for i in range(41)])], [True] * 4)


@ca("v951 màn mở từ lúc danh mục còn cũ thì bị chặn, không xoá nhầm chức danh người khác vừa thêm")
def _may_khac():
	la("máy khác vừa thêm Content", _kh(["Designer", "Content"], ("Designer", "Designer"), goc=["Designer"])[0], cv.VUA_DOI)
	la("thiếu danh mục gốc", cv.ke_hoach(["Designer"], None, [])[0], cv.VUA_DOI)
	la("tên đang có không còn", _kh(["Designer"], ("Lạ", "Designer"))[0], cv.VUA_DOI)
	la("khác thứ tự thì được", _kh(["A", "B"], ("A", "A"), ("B", "B"), goc=["B", "A"])[0], "")


@ca("v951 chọn chức danh cho người: phải thuộc bộ phận, chức danh phải trong danh mục, tài khoản chưa có hồ sơ thì không chọn được")
def _nguoi():
	la("đúng cách viết danh mục", cv.kiem_nguoi({"E:1": "designer", "E:2": ""}, ["E:1", "E:2"], ["Designer"]), ("", {"1": "Designer", "2": ""}))
	dung("ngoài bộ phận", bool(cv.kiem_nguoi({"E:9": "Designer"}, ["E:1"], ["Designer"])[0]))
	dung("chức danh lạ", "không có trong bộ phận" in cv.kiem_nguoi({"E:1": "Giám đốc"}, ["E:1"], ["Designer"])[0])
	dung("tài khoản chưa có hồ sơ", "chưa có hồ sơ" in cv.kiem_nguoi({"U:a@example.com": "Designer"}, ["U:a@example.com"], ["Designer"])[0])
	dung("sai dạng", bool(cv.kiem_nguoi(["E:1"], ["E:1"], [])[0]))


class _Kho:
	"""Bản giả đủ cho chuc_danh_ns.luu: danh mục, Nhân viên, Designation (không phân biệt hoa thường, dấu)."""

	def __init__(self, dong, nv, dm):
		self.dong, self.nv, self.dm = dict(dong), nv, list(dm)

	def get_all(self, dt, filters=None, fields=None, pluck=None, **k):
		if dt == cv.DT:
			ds = [(ma, c) for ma, (b, c) in self.dong.items() if b == filters.get("bo_phan") and filters.get("chuc_danh") in (None, c)]
			return [ma for ma, _c in ds] if pluck else [NS(bo_phan=filters["bo_phan"], chuc_danh=c) for _ma, c in ds]
		return [ma for ma, e in self.nv.items() if e == [filters["department"], filters["designation"]]]

	def get_value(self, dt, ten, o):
		if dt == "Designation":
			return next((x for x in self.dm if bpn._chuan(x) == bpn._chuan(ten)), None)
		return self.nv[ten][1]

	def set_value(self, dt, ten, o, v):
		if dt == cv.DT:
			self.dong[ten] = (self.dong[ten][0], v)
		else:
			self.nv[ten][1] = v

	def delete(self, dt, loc):
		self.dong = {ma: x for ma, x in self.dong.items() if x != (loc["bo_phan"], loc["chuc_danh"])}

	def sql(self, cau, ts):
		bp, ten = ts
		for e in self.nv.values():
			if e == [bp, ten]:
				e[1] = None

	def get_doc(self, d):
		def them(**k):
			if d["doctype"] == cv.DT:
				self.dong["D%d" % (len(self.dong) + 90)] = (d["bo_phan"], d["chuc_danh"])
			else:
				self.dm.append(d["designation_name"])
		return NS(flags=NS(), insert=them, name=d.get("designation_name"))

	def chay(self, bp, goi, ds_k):
		def throw(m, *a):
			raise ValueError(m)
		with patch.object(cv.frappe, "get_all", self.get_all), patch.object(cv.frappe, "get_doc", self.get_doc, create=True), \
				patch.object(cv.frappe, "throw", throw), patch.object(cv.frappe.db, "get_value", self.get_value, create=True), \
				patch.object(cv.frappe.db, "set_value", self.set_value, create=True), patch.object(cv.frappe.db, "delete", self.delete, create=True), \
				patch.object(cv.frappe.db, "sql", self.sql, create=True):
			return cv.luu(bp, goi, ds_k)


@ca("v951 lưu chức danh: hai chức danh đổi tên cho nhau không lẫn người; bộ phận khác dùng chung tên không bị đổi; bỏ chức danh thì người đang giữ về trống")
def _luu():
	k = _Kho({"D1": ("MK", "A"), "D2": ("MK", "B"), "D3": ("MK", "C"), "D4": ("BEP", "A")},
		{"1": ["MK", "A"], "2": ["MK", "B"], "3": ["MK", "C"], "4": ["BEP", "A"], "5": ["MK", None]}, ["A", "B", "C"])
	so = k.chay("MK", {"goc": ["A", "B", "C"], "ds": [{"cu": "A", "ten": "B"}, {"cu": "B", "ten": "A"}, {"cu": "", "ten": "Mới"}],
		"nguoi": {"E:5": "moi", "E:1": "B"}}, ["E:1", "E:2", "E:3", "E:5"])
	la("người theo đúng chức danh của mình", {m: e[1] for m, e in k.nv.items()}, {"1": "B", "2": "A", "3": None, "4": "A", "5": "Mới"})
	la("danh mục", (sorted(c for b, c in k.dong.values() if b == "MK"), k.dong["D4"]), (["A", "B", "Mới"], ("BEP", "A")))
	la("đếm người đổi tay", so, 1)
	try:
		k.chay("MK", {"goc": ["A"], "ds": [], "nguoi": {}}, [])
		dung("danh mục cũ phải bị chặn", False)
	except ValueError as e:
		la("câu chặn", str(e), cv.VUA_DOI)


@ca("v951 chuyển bộ phận: giữ chức danh khi bộ phận mới có đúng chức danh đó, không thì để trống")
def _chuyen():
	for bp, mong in (("BEP", "Quản lý"), ("MK", None), (None, None)):
		k = _Kho({"D1": ("BEP", "Quản lý")}, {"1": [bp, "Quản lý"]}, ["Quản lý"])
		with patch.object(cv.frappe, "get_all", k.get_all), patch.object(cv.frappe.db, "get_value", k.get_value, create=True), \
				patch.object(cv.frappe.db, "set_value", k.set_value, create=True):
			cv.giu_khi_chuyen("1", bp)
		la("sang %s" % bp, k.nv["1"][1], mong)


@ca("v951 thêm hay đổi tên chức danh rồi chuyển người đang giữ đúng tên đó sang trong cùng lượt lưu: vẫn giữ chức danh (Codex #935)")
def _chuyen_cung_luot():
	def luu(dong, nv, goc, ds, nguoi):
		k = _Kho(dong, nv, ["A", "B"])
		ds_nguoi = lambda chi=None: [{"k": "E:" + m, "bo_phan": e[0]} for m, e in k.nv.items()]

		def dat(kk, bp):
			k.nv[kk[2:]][0] = bp
			cv.giu_khi_chuyen(kk[2:], bp)
		co = NS(name="MK", is_group=0, department_name="MK")
		goc_gv = k.get_value
		k.get_value = lambda dt, ten, o, **x: co if dt == "Department" else goc_gv(dt, ten, o)
		goc_sv = k.set_value
		k.set_value = lambda dt, ten, o, v: None if dt == "Department" else goc_sv(dt, ten, o, v)
		goi = {"goc": goc, "ds": [{"cu": a, "ten": b} for a, b in ds], "nguoi": nguoi}
		k.luu = lambda: bpn._luu("MK", "MK", ["E:" + m for m in nv], 1, None, goi)
		with patch.object(bpn, "_ds_bo_phan", lambda *a: [co]), patch.object(bpn, "_nguoi", ds_nguoi), \
				patch.object(bpn, "_ds", lambda *a: {}), patch.object(bpn, "_dat_bo_phan", dat), patch.object(bpn, "ten_ngan_bo_phan", lambda b: b), \
				patch.object(cv.frappe, "get_all", k.get_all), patch.object(cv.frappe, "get_doc", k.get_doc, create=True), \
				patch.object(cv.frappe.db, "get_value", k.get_value, create=True), patch.object(cv.frappe.db, "set_value", k.set_value, create=True), \
				patch.object(cv.frappe.db, "delete", k.delete, create=True), patch.object(cv.frappe.db, "sql", k.sql, create=True):
			r = k.luu()
		return {m: e[1] for m, e in k.nv.items()}, r["doi_chuc_danh"]
	la("vừa thêm A, người bộ phận khác đang là A", luu({}, {"1": ["BEP", "A"]}, [], [("", "A")], {}), ({"1": "A"}, 0))
	la("vừa đổi A thành B, người bộ phận khác đang là B", luu({"D1": ("MK", "A")}, {"1": ["MK", "A"], "2": ["BEP", "B"]}, ["A"], [("A", "B")], {}),
		({"1": "B", "2": "B"}, 0))
	la("người bộ phận khác đang là A cũ thì về trống như màn hiện", luu({"D1": ("MK", "A")}, {"1": ["MK", "A"], "2": ["BEP", "A"]}, ["A"], [("A", "B")], {}),
		({"1": "B", "2": None}, 0))
	la("chọn tay chức danh mới cho người vừa chuyển sang", luu({}, {"1": ["BEP", "A"]}, [], [("", "B")], {"E:1": "B"}), ({"1": "B"}, 1))


@ca("v951 onboard: bộ phận đã khai thì chức danh điền sẵn phải trùng danh mục, đề xuất chức danh lạ bị chặn, lưu nháp cho để dở; bộ phận chưa khai giữ cách gõ tay")
def _onboard():
	la("điền sẵn", [ob.chuc_danh_dien("designer", ["Designer"]), ob.chuc_danh_dien("Nhân viên mẫu", ["Designer"]), ob.chuc_danh_dien("Nhân viên mẫu", [])],
		["Designer", "", "Nhân viên mẫu"])

	def throw(m, *a):
		raise ValueError(m)

	def chay(ten, ds, dx):
		gt = {"bo_phan": "MK", "chuc_danh": ten}
		with patch.object(cv, "cua_bo_phan", lambda bp: ds), patch.object(ob.frappe, "throw", throw), patch.object(ob, "_ten_bp", lambda b: "Marketing"):
			ob._chuan_chuc_danh(gt, dx)
		return gt["chuc_danh"]
	la("ghi đúng cách viết", chay("DESIGNER", ["Designer"], True), "Designer")
	la("lưu nháp để dở", chay("Lạ", ["Designer"], False), "Lạ")
	la("chưa khai", chay("Lạ", [], True), "Lạ")
	try:
		chay("Lạ", ["Designer"], True)
		dung("phải chặn", False)
	except ValueError as e:
		la("câu chặn", str(e), "Chức danh Lạ không có trong bộ phận Marketing. Chọn lại chức danh.")


@ca("v951 một nguồn: chỉ chuc_danh_ns và lúc tạo Nhân viên ghi Employee.designation; phiếu biến động không ghi cấp quản lý vào đó; chức danh không đụng quyền")
def _mot_nguon():
	ghi = []
	for p in sorted((GOC / "vagabond").glob("*.py")):
		s = p.read_text()
		if re.search(r'set_value\("Employee"[^\n]*"designation"|\["designation"\]\s*=|set designation=|"designation": cv', s):
			ghi.append(p.name)
	la("nơi ghi", ghi, ["chuc_danh_ns.py", "ho_so_nhan_su.py"])
	n = (GOC / "vagabond" / "chuc_danh_ns.py").read_text()
	dung("không đụng quyền", not re.search(r"add_roles|Has Role|_cap_quyen|them_quyen", n))
	d = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_chuc_danh/vagabond_chuc_danh.json").read_text())
	la("ô nối danh mục thật (đổi tên bộ phận thì đi theo)", [(f["fieldname"], f["fieldtype"], f["options"]) for f in d["fields"]],
		[("bo_phan", "Link", "Department"), ("chuc_danh", "Link", "Designation")])


@ca("v951 nhãn: ô kèm quyền tên là Cấp quản lý ở phiếu biến động, giao việc, mời nhân viên; không còn hai ô cùng tên Chức danh")
def _nhan():
	from vagabond import bien_dong_ns as bd
	from vagabond import cong_viec as cvi
	la("phiếu biến động", bd.TEN_O["chuc_vu"], "Cấp quản lý")
	la("giao việc", dict(cvi.DOI_TUONG)["chuc_vu"], "Cấp quản lý")
	bep = GOC / "vagabond/public/js/bep"
	dung("mời nhân viên", "nhan('Cấp quản lý'" in (bep / "98-moi-nhan-vien.js").read_text())
	dung("Nhân viên có cả hai ô", "o: 'chuc_danh', t: 'Chức danh'" in (bep / "85-nhan-vien.js").read_text()
		and "o: 'chuc_vu', t: 'Cấp quản lý'" in (bep / "85-nhan-vien.js").read_text())
