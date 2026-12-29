# -*- coding: utf-8 -*-
"""v706: Bộ phận trong Cài đặt chấm công (anh Việt 01/12/2026).

Anh chụp màn Bộ phận: chỉ chọn được người phụ trách, "cần phải có nút thêm các bộ phận,
chỉnh sửa các bộ phận, người thuộc bộ phận đó". Màn này thêm bộ phận, đổi tên, ngừng dùng
và chọn người thuộc bộ phận.

Người thuộc bộ phận là MỘT nguồn: bộ phận của hồ sơ Nhân viên (Employee.department, kèm hồ sơ
nhân sự) và bộ phận của tài khoản app (User.custom_phong_ban, ô app đang dùng để biết người này
thấy phiếu sản xuất của bếp nào). Đổi ở đây thì đổi cả hai cho cùng một người, để chấm công,
duyệt yêu cầu và phiếu sản xuất không chỉ ra hai bộ phận khác nhau. Người chưa có hồ sơ nhân
viên (chưa chuyển từ iPOS) thì đổi theo tài khoản app.

v997: màn này khai luôn chức danh của bộ phận và chọn chức danh cho từng người (chuc_danh_ns.py).

Khoá người: "E:<mã Employee>" hoặc "U:<email tài khoản>". Chỉ Kế toán và giám đốc.
"""

import json
import re
import unicodedata

import frappe

from vagabond.bo_phan_nguoi import bep_cua_bo_phan, ten_ngan_bo_phan

KHOA_LOCK = "vgb_bo_phan_ns"
BO_QUA_USER = ("Administrator", "Guest")


# ------------------------------------------------------------- thuần

def _chuan(s):
	s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return re.sub(r"\s+", " ", s).strip().lower()


def kiem_ten(ten, ten_khac):
	"""THUẦN: tên bộ phận người dùng gõ. ten_khac: tên ngắn của các bộ phận khác đang có.
	Trả (lỗi, tên đã gọn)."""
	t = re.sub(r"\s+", " ", str(ten or "")).strip()
	if not t:
		return "Ghi tên bộ phận.", ""
	if len(t) > 60:
		return "Tên bộ phận tối đa 60 ký tự.", ""
	if " - " in t:
		return "Tên bộ phận không dùng dấu cách, gạch ngang, dấu cách (hệ thống tự thêm đuôi công ty).", ""
	if _chuan(t) in {_chuan(x) for x in ten_khac or []}:
		return "Đã có bộ phận tên %s." % t, ""
	return "", t


def kiem_doi_ten_bep(cu, moi):
	"""THUẦN: bộ phận bếp thấy phiếu sản xuất theo đầu tên (bo_phan_nguoi.BEP_THAY_PHIEU). Đổi tên làm mất
	hay đổi bếp thì người trong bộ phận không còn thấy đúng phiếu: chặn, nói cách gỡ. Trả lỗi hoặc ""."""
	b_cu, b_moi = bep_cua_bo_phan(cu), bep_cua_bo_phan(moi)
	if b_cu and b_moi != b_cu:
		return "Bộ phận này đang nhận phiếu sản xuất của %s. Tên mới phải bắt đầu bằng %s để người trong bộ phận vẫn thấy phiếu." % (b_cu, b_cu)
	return ""


def kiem_khoa(k):
	"""THUẦN: khoá người hợp lệ ("E:..." hoặc "U:...")."""
	k = str(k or "")
	return bool(re.match(r"^[EU]:[^\s]{1,140}$", k))


def chia_doi(cu, moi):
	"""THUẦN: (người thêm vào, người bỏ ra) giữa hai tập khoá."""
	cu, moi = set(cu or []), set(moi or [])
	return sorted(moi - cu), sorted(cu - moi)


def gom_nguoi(nhan_vien, tai_khoan):
	"""THUẦN: một danh sách người cho màn chọn. nhan_vien: [{ma, ten, bo_phan, nguoi_dung}]
	(nguoi_dung là email tài khoản nối với hồ sơ, có thể trống). tai_khoan: [{ma, ten, bo_phan}].
	Tài khoản đã nối với một nhân viên thì không hiện thêm lần nữa."""
	da_noi = {x.get("nguoi_dung") for x in nhan_vien if x.get("nguoi_dung")}
	ra = [{"k": "E:" + x["ma"], "ten": x.get("ten") or x["ma"], "bo_phan": x.get("bo_phan") or "", "loai": "nv",
		"chuc_danh": x.get("chuc_danh") or ""} for x in nhan_vien]
	ra += [{"k": "U:" + x["ma"], "ten": x.get("ten") or x["ma"], "bo_phan": x.get("bo_phan") or "", "loai": "tk"}
		for x in tai_khoan if x["ma"] not in da_noi]
	return sorted(ra, key=lambda x: _chuan(x["ten"]))


# ------------------------------------------------------------- phần chạm Frappe

def _quyen():
	from vagabond import cham_cong as cc
	if not cc.la_cai_dat_ns():
		frappe.throw("Bộ phận chỉ Kế toán, giám đốc và người có vai Cài đặt nhân sự sửa được.", frappe.PermissionError)


def _co_o_user():
	try:
		return bool(frappe.get_meta("User").has_field("custom_phong_ban"))
	except Exception:
		return False


def _ds_bo_phan(ca_ngung=False):
	loc = {"is_group": 0}
	if not ca_ngung:
		loc["disabled"] = 0
	return frappe.get_all("Department", filters=loc, fields=["name", "disabled"], order_by="name asc", limit_page_length=0)


def _nguoi(chi=None):
	"""Mọi người chọn được: nhân viên đang làm và tài khoản app đang bật (người chưa có hồ sơ).
	chi: ca bench truyền đúng khoá người của ca để không đọc bản ghi thật (#592)."""
	from vagabond import ho_so_nhan_su as hs_m
	loc_e, loc_u = {"status": "Active"}, {"enabled": 1, "user_type": "System User", "name": ["not in", list(BO_QUA_USER)]}
	if chi is not None:
		loc_e["name"] = ["in", [k[2:] for k in chi if k.startswith("E:")] or [""]]
		loc_u["name"] = ["in", [k[2:] for k in chi if k.startswith("U:")] or [""]]
	nv_ds = frappe.get_all("Employee", filters=loc_e, fields=["name", "employee_name", "department", "user_id", "designation"],
		limit_page_length=0)
	nd = {h.nhan_vien: h.nguoi_dung for h in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", [e.name for e in nv_ds] or [""]]},
		fields=["nhan_vien", "nguoi_dung"], limit_page_length=0)}
	nv = [{"ma": e.name, "ten": e.employee_name, "bo_phan": e.department or "", "nguoi_dung": nd.get(e.name) or e.user_id or "",
		"chuc_danh": e.designation or ""} for e in nv_ds]
	f = ["name", "full_name"] + (["custom_phong_ban"] if _co_o_user() else [])
	tk = [{"ma": u.name, "ten": u.full_name or u.name, "bo_phan": u.get("custom_phong_ban") or ""}
		for u in frappe.get_all("User", filters=loc_u, fields=f, limit_page_length=0)]
	return gom_nguoi(nv, tk)


@frappe.whitelist()
def ds():
	"""Bộ phận đang dùng (và đã ngừng) kèm số người, và mọi người chọn được."""
	_quyen()
	return _ds()


def _ds(chi=None):
	from vagabond import chuc_danh_ns
	nguoi = _nguoi(chi)
	cv = chuc_danh_ns.theo_bo_phan()
	dem = {}
	for n in nguoi:
		if n["bo_phan"]:
			dem[n["bo_phan"]] = dem.get(n["bo_phan"], 0) + 1
	for n in nguoi:
		n["ten_bo_phan"] = ten_ngan_bo_phan(n["bo_phan"]) if n["bo_phan"] else ""
	return {"bo_phan": [{"ma": b.name, "ten": ten_ngan_bo_phan(b.name), "dung": 0 if b.disabled else 1, "so_nguoi": dem.get(b.name, 0),
		"chuc_danh": cv.get(b.name) or []}
		for b in _ds_bo_phan(True)], "nguoi": nguoi}


def _cong_ty():
	cty = frappe.defaults.get_global_default("company")
	if not cty:
		cty = (frappe.get_all("Company", pluck="name", limit_page_length=1) or [None])[0]
	if not cty:
		frappe.throw("Chưa có công ty trên hệ thống. Báo quản trị hệ thống.")
	return cty


def _dat_bo_phan(k, bp, nguon=None, hieu_luc=None, ghi_cv=True):
	"""Đổi bộ phận của một người (bp None là bỏ khỏi bộ phận), ở cả hồ sơ nhân viên và tài khoản app.
	nguon, hieu_luc: của phiếu biến động, cho dòng lịch sử. ghi_cv False: nơi gọi tự ghi lịch sử chức danh cuối lượt."""
	from vagabond import ho_so_nhan_su as hs_m
	loai, ma = k.split(":", 1)
	email = ""
	if loai == "E":
		if not frappe.db.exists("Employee", ma):
			frappe.throw("Không thấy nhân viên %s." % ma)
		frappe.db.set_value("Employee", ma, "department", bp)
		from vagabond import chuc_danh_ns
		cv_cu = chuc_danh_ns.giu_khi_chuyen(ma, bp)
		if ghi_cv:
			chuc_danh_ns.ghi_lich_su({ma: cv_cu}, nguon, hieu_luc)
		for h in frappe.get_all(hs_m.DT, filters={"nhan_vien": ma}, fields=["name", "nguoi_dung", "nhan_vien", "ho_ten", "bo_phan",
				"ten_bo_phan"], limit_page_length=0):
			if (h.bo_phan or None) != (bp or None):
				# v944: ghi thẳng ô nên không qua controller hồ sơ, tự ghi lịch sử sửa ở đây.
				from vagabond import lich_su_ns
				lich_su_ns.ghi_mot(h, "ten_bo_phan", h.ten_bo_phan, ten_ngan_bo_phan(bp) if bp else "", nguon, hieu_luc=hieu_luc)
			frappe.db.set_value(hs_m.DT, h.name, {"bo_phan": bp, "ten_bo_phan": ten_ngan_bo_phan(bp) if bp else ""}, update_modified=False)
			email = email or h.nguoi_dung or ""
		email = email or frappe.db.get_value("Employee", ma, "user_id") or ""
	else:
		email = ma
		if email in BO_QUA_USER or not frappe.db.exists("User", email):
			frappe.throw("Không thấy tài khoản %s." % email)
	if email and _co_o_user():
		frappe.db.set_value("User", email, "custom_phong_ban", bp, update_modified=False)
		if frappe.get_meta("User").has_field("custom_bo_phan"):
			frappe.db.set_value("User", email, "custom_bo_phan", ten_ngan_bo_phan(bp) if bp else "", update_modified=False)


def _doi_ten_kem(cu, ma):
	"""Sau khi đổi tên bộ phận (Codex #640): rename_doc chỉ đổi ô Link. Ô chữ tên bộ phận của hồ sơ và tài khoản
	đang thuộc bộ phận đổi theo tên mới; mã trong Cài đặt chấm công (JSON) đổi sang mã mới."""
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m
	ten = ten_ngan_bo_phan(ma)
	frappe.db.sql("update `tab%s` set ten_bo_phan=%%s where bo_phan=%%s" % hs_m.DT, (ten, ma))
	if _co_o_user() and frappe.get_meta("User").has_field("custom_bo_phan"):
		frappe.db.sql("update `tabUser` set custom_bo_phan=%s where custom_phong_ban=%s", (ten, ma))
	cc.doi_ten_bo_phan(cu, ma)


@frappe.whitelist(methods=["POST"])
def luu(ma=None, ten=None, nguoi=None, dung=1, chuc_danh=None):
	"""Thêm (ma trống) hoặc sửa một bộ phận: tên, người thuộc bộ phận, ngừng dùng.
	nguoi: JSON danh sách khoá người SAU khi sửa. chuc_danh: JSON {"goc": [tên], "ds": [{cu, ten}],
	"nguoi": {khoá: tên}} (chuc_danh_ns.luu); không gửi (app bản cũ) thì chức danh giữ nguyên. Khoá tên rồi mới đọc người đang thuộc bộ phận."""
	_quyen()
	ds_k = json.loads(nguoi) if isinstance(nguoi, str) else (nguoi or [])
	if not isinstance(ds_k, list) or not all(kiem_khoa(k) for k in ds_k):
		frappe.throw("Danh sách người không đúng.")
	cv = json.loads(chuc_danh) if isinstance(chuc_danh, str) and chuc_danh else (chuc_danh or None)
	if not frappe.db.sql("select get_lock(%s, 10)", (KHOA_LOCK,))[0][0]:
		frappe.throw("Đang có người sửa bộ phận. Đợi vài giây rồi bấm lại.")
	try:
		return _luu(ma, ten, ds_k, int(dung or 0), cv=cv)
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA_LOCK,))


def _luu_khoa(ma, ten, ds_k, dung, chi, cv=None):
	"""Cho ca bench: cùng khoá tên như luu(), đọc người trong phạm vi chi của ca."""
	if not frappe.db.sql("select get_lock(%s, 10)", (KHOA_LOCK,))[0][0]:
		frappe.throw("Đang có người sửa bộ phận. Đợi vài giây rồi bấm lại.")
	try:
		return _luu(ma, ten, ds_k, dung, chi, cv)
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA_LOCK,))


def _luu(ma, ten, ds_k, dung, chi=None, cv=None):
	co = _ds_bo_phan(True)
	if ma:
		r = frappe.db.get_value("Department", ma, ["name", "is_group", "department_name"], as_dict=True)
		if not r or r.is_group:
			frappe.throw("Không thấy bộ phận này. Mở lại màn rồi chọn lại.")
	loi, ten = kiem_ten(ten, [ten_ngan_bo_phan(b.name) for b in co if b.name != ma])
	if loi:
		frappe.throw(loi)
	if not ma:
		d = frappe.get_doc({"doctype": "Department", "department_name": ten, "company": _cong_ty()})
		d.flags.ignore_permissions = True
		d.insert(ignore_permissions=True)
		ma = d.name
	elif ten != ten_ngan_bo_phan(ma):
		loi = kiem_doi_ten_bep(ma, ten)
		if loi:
			frappe.throw(loi)
		# ERPNext tự thêm đuôi viết tắt công ty khi đổi tên và cập nhật mọi chỗ trỏ tới bộ phận.
		# frappe.rename_doc của v16 không nhận ignore_permissions; hàm gốc trong frappe.model thì nhận.
		from frappe.model.rename_doc import rename_doc
		cu_ma = ma
		ma = rename_doc(doctype="Department", old=ma, new=ten, force=True, ignore_permissions=True, show_alert=False)
		frappe.db.set_value("Department", ma, "department_name", ten)
		_doi_ten_kem(cu_ma, ma)
	nguoi = _nguoi(chi)
	cu = [n["k"] for n in nguoi if n["bo_phan"] == ma]
	co_k = {n["k"] for n in nguoi}
	if [k for k in ds_k if k not in co_k]:
		frappe.throw("Có người không còn trong danh sách nhân viên đang làm. Mở lại màn rồi chọn lại.")
	them, bo = chia_doi(cu, ds_k)
	if not dung and ds_k:
		frappe.throw("Bộ phận còn %d người. Chuyển hết người sang bộ phận khác rồi mới ngừng dùng." % len(ds_k))
	# Ghi danh mục chức danh TRƯỚC khi chuyển người: chức danh vừa thêm hay vừa đổi tên trong lượt lưu này đã có thì
	# người chuyển sang đang giữ đúng tên đó mới được giữ (Codex #935).
	from vagabond import chuc_danh_ns
	truoc = chuc_danh_ns.dang_giu(ma, [k[2:] for k in list(ds_k) + bo if k.startswith("E:")])
	so_cv = 0
	if cv is not None:
		so_cv = chuc_danh_ns.luu(ma, cv, ds_k)
	for k in them:
		_dat_bo_phan(k, ma, ghi_cv=False)
	for k in bo:
		_dat_bo_phan(k, None, ghi_cv=False)
	chuc_danh_ns.ghi_lich_su(truoc)
	frappe.db.set_value("Department", ma, "disabled", 0 if dung else 1)
	kq = _ds(chi)
	kq["ma"] = ma
	kq["them"], kq["bo"], kq["doi_chuc_danh"] = len(them), len(bo), so_cv
	return kq


@frappe.whitelist()
def ds_nscdc():
	from vagabond.quyen_vao import kiem_doc_o, o_vao
	kiem_doc_o(o_vao("NSCDC", "NSCD"), lambda: None)
	return ds()
