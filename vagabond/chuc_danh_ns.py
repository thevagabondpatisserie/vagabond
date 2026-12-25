# -*- coding: utf-8 -*-
"""v997: Chức danh trong từng bộ phận (anh Việt 22/12/2026).

Anh: "ngoại trừ bộ phận thì cần phải chia nhỏ thêm nữa bên trong bộ phận là chức vụ": bộ phận là
Marketing, chức danh là Designer, Digital Marketer, Content Marketing. Cùng ngày anh hỏi lại chữ: tên công việc gọi là chức danh, chức vụ
là vị trí quản lý, nên mọi màn ghi "Chức danh".

MỘT nguồn: chức danh của một người là ô Chức danh của hồ sơ Nhân viên (Employee.designation). Danh mục
của từng bộ phận là "Vagabond Chuc Danh" (một dòng một chức danh trong một bộ phận, trỏ tới Designation
của ERPNext), khai ở màn Bộ phận. Hai bộ phận dùng chung một tên chức danh được.

KHÁC với "Cấp quản lý" (ô chuc_vu trên hồ sơ nhân sự: Nhân viên, Quản lý bộ phận, Quản lý điểm bán,
Quản lý nhân sự): cấp quản lý đi kèm quyền xếp lịch, duyệt. Chức danh ở đây KHÔNG cấp hay đổi quyền gì.
"""

import re

import frappe

DT = "Vagabond Chuc Danh"
TOI_DA = 40
VUA_DOI = "Danh sách chức danh vừa đổi ở máy khác. Mở lại màn rồi sửa lại."


# ------------------------------------------------------------- thuần

def gon(ten):
	"""THUẦN: tên chức danh bỏ khoảng trắng dư."""
	return re.sub(r"\s+", " ", str(ten or "")).strip()


def khop(ten, ds):
	"""THUẦN: tên đúng như trong danh mục ds của tên người dùng ghi (không phân biệt hoa thường, dấu);
	không có thì trả chuỗi rỗng."""
	from vagabond.bo_phan_ns import _chuan
	t = _chuan(ten)
	return next((x for x in ds or [] if t and _chuan(x) == t), "")


def ke_hoach(dang_co, goc, goi):
	"""THUẦN: việc phải làm để danh mục của một bộ phận thành đúng danh sách màn gửi.
	dang_co: tên chức danh đang có trên máy chủ. goc: danh mục lúc màn mở (khác dang_co là máy khác vừa sửa:
	chặn, để không xoá nhầm chức danh người kia vừa thêm). goi: [{"cu": tên đang có hoặc rỗng, "ten": tên muốn}].
	Trả (lỗi, {"doi": [(cũ, mới)], "bo": [tên], "them": [tên], "ds": [tên cuối cùng]})."""
	from vagabond.bo_phan_ns import _chuan
	rong = {"doi": [], "bo": [], "them": [], "ds": []}
	if not isinstance(goi, list) or not all(isinstance(x, dict) for x in goi):
		return "Danh sách chức danh không đúng.", rong
	dang_co = list(dang_co or [])
	if not isinstance(goc, list) or sorted(str(x) for x in goc) != sorted(dang_co):
		return VUA_DOI, rong
	if len(goi) > TOI_DA:
		return "Mỗi bộ phận tối đa %d chức danh." % TOI_DA, rong
	ra = {"doi": [], "bo": [], "them": [], "ds": []}
	da_ten, da_cu = set(), set()
	for x in goi:
		cu, ten = str(x.get("cu") or ""), gon(x.get("ten"))
		if not ten:
			return "Ghi tên chức danh.", rong
		if len(ten) > 60:
			return "Tên chức danh tối đa 60 ký tự.", rong
		if re.search(r"[<>]", ten):
			return "Tên chức danh không dùng dấu < hoặc >.", rong
		if _chuan(ten) in da_ten:
			return "Bộ phận đã có chức danh tên %s." % ten, rong
		if cu and (cu not in dang_co or cu in da_cu):
			return VUA_DOI, rong
		da_ten.add(_chuan(ten))
		if cu:
			da_cu.add(cu)
			if cu != ten:
				ra["doi"].append((cu, ten))
		else:
			ra["them"].append(ten)
		ra["ds"].append(ten)
	ra["bo"] = [x for x in dang_co if x not in da_cu]
	# Bỏ rồi thêm lại đúng tên đó trong một lượt sửa: coi như giữ (chỉ khác cách viết thì là đổi tên).
	for ten in list(ra["them"]):
		cu = khop(ten, ra["bo"])
		if cu:
			ra["bo"].remove(cu)
			ra["them"].remove(ten)
			if cu != ten:
				ra["doi"].append((cu, ten))
	return "", ra


def kiem_nguoi(nguoi, ds_k, ds_ten):
	"""THUẦN: chức danh chọn cho từng người. nguoi: {khoá người: tên chức danh hoặc rỗng}. ds_k: khoá người
	thuộc bộ phận sau khi lưu. ds_ten: danh mục sau khi lưu. Trả (lỗi, {mã nhân viên: tên hoặc rỗng})."""
	if not isinstance(nguoi, dict):
		return "Danh sách chức danh không đúng.", {}
	ra = {}
	for k, ten in nguoi.items():
		k = str(k)
		if k not in (ds_k or []):
			return "Có người không còn thuộc bộ phận này. Mở lại màn rồi chọn lại.", {}
		if not k.startswith("E:"):
			if gon(ten):
				return "Người chưa có hồ sơ nhân viên thì chưa chọn được chức danh.", {}
			continue
		dung = khop(ten, ds_ten)
		if gon(ten) and not dung:
			return "Chức danh %s không có trong bộ phận này. Chọn lại." % gon(ten), {}
		ra[k[2:]] = dung
	return "", ra


# ------------------------------------------------------------- phần chạm Frappe

def theo_bo_phan(chi_bp=None):
	"""{mã bộ phận: [tên chức danh]} theo thứ tự thêm vào."""
	loc = {"bo_phan": chi_bp} if chi_bp else {}
	ra = {}
	for r in frappe.get_all(DT, filters=loc, fields=["bo_phan", "chuc_danh"], order_by="creation asc, name asc", limit_page_length=0):
		ra.setdefault(r.bo_phan, []).append(r.chuc_danh)
	return ra


def cua_bo_phan(bp):
	return theo_bo_phan(bp).get(bp) or [] if bp else []


def giu_khi_chuyen(nhan_vien, bp):
	"""Người chuyển sang bộ phận bp: giữ chức danh khi bộ phận mới có đúng chức danh đó, không thì để trống
	(một người không mang chức danh của bộ phận cũ sang bộ phận mới). Trả chức danh trước khi chuyển để nơi gọi ghi lịch sử."""
	cu = frappe.db.get_value("Employee", nhan_vien, "designation") or ""
	if cu and not khop(cu, cua_bo_phan(bp)):
		frappe.db.set_value("Employee", nhan_vien, "designation", None)
	return cu


def dang_giu(bp, them=()):
	"""{mã nhân viên: chức danh đang ghi} của người thuộc bộ phận và những người trong them."""
	ra = {}
	for loc in ({"department": bp}, {"name": ["in", list(them) or [""]]}):
		for e in frappe.get_all("Employee", filters=loc, fields=["name", "designation"], limit_page_length=0):
			ra[e.name] = e.designation or ""
	return ra


def ghi_lich_su(truoc, nguon=None, hieu_luc=None):
	"""MỘT nơi ghi lịch sử đổi chức danh: ô nằm ở hồ sơ Nhân viên nên không qua controller hồ sơ nhân sự. truoc:
	{mã nhân viên: chức danh trước khi đổi}. Gọi SAU bước cuối của cả lượt để mỗi người đúng một dòng, trước và sau
	(Codex #935). nguon, hieu_luc: của phiếu biến động, để cùng ngày với các mục khác của phiếu. Chỉ sửa cách viết (hoa thường, dấu) thì không phải đổi chức danh."""
	from vagabond import ho_so_nhan_su as hs_m, lich_su_ns
	from vagabond.bo_phan_ns import _chuan
	if not truoc:
		return
	nay = {e.name: e.designation or "" for e in frappe.get_all("Employee", filters={"name": ["in", list(truoc)]},
		fields=["name", "designation"], limit_page_length=0)}
	doi = [ma for ma in truoc if _chuan(truoc[ma]) != _chuan(nay.get(ma))]
	# v1061: không ai đổi thì thôi. Lọc in [""] của Frappe khớp cả ô TRỐNG: hồ sơ chưa nối nhân viên lọt vào,
	# lưu bộ phận nào không đổi chức danh cũng hỏng (KeyError None).
	if not doi:
		return
	for h in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", doi]}, fields=["name", "nguoi_dung", "nhan_vien", "ho_ten"],
			limit_page_length=0):
		lich_su_ns.ghi_mot(h, "chuc_danh", truoc[h.nhan_vien], nay.get(h.nhan_vien), nguon, hieu_luc=hieu_luc)


def _lay(ten):
	"""Chức danh của ERPNext theo tên, chưa có thì tạo. Trả tên đang ghi trong ERPNext (cơ sở dữ liệu không
	phân biệt hoa thường, dấu, nên tên có sẵn có thể khác cách gõ)."""
	co = frappe.db.get_value("Designation", ten, "name")
	if co:
		return co
	d = frappe.get_doc({"doctype": "Designation", "designation_name": ten})
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	return d.name


def _doi(dong, nhan_vien, cu, moi):
	"""Đổi tên một chức danh trong một bộ phận. Chỉ sửa cách viết (hoa thường, dấu) thì đổi luôn tên trong
	ERPNext; tên khác hẳn thì chỉ người của bộ phận này đổi, bộ phận khác đang dùng tên cũ giữ nguyên.
	dong, nhan_vien: dòng danh mục và người đang giữ chức danh cũ, đọc TRƯỚC khi đổi tên nào (hai chức danh đổi
	tên cho nhau trong một lượt thì không lẫn người)."""
	co = frappe.db.get_value("Designation", moi, "name")
	if co and co == cu:
		from frappe.model.rename_doc import rename_doc
		rename_doc(doctype="Designation", old=cu, new=moi, force=True, ignore_permissions=True, show_alert=False)
		return
	dung = _lay(moi)
	for ma in dong:
		frappe.db.set_value(DT, ma, "chuc_danh", dung)
	for ma in nhan_vien:
		frappe.db.set_value("Employee", ma, "designation", dung)


def luu(bp, goi, ds_k):
	"""Ghi danh mục và chức danh từng người của bộ phận bp. Gọi trong bo_phan_ns._luu, SAU khoá tên và TRƯỚC
	khi chuyển người (giu_khi_chuyen xét theo danh mục vừa ghi). ds_k: người thuộc bộ phận sau khi lưu. goi: {"goc": [tên lúc mở màn], "ds": [{cu, ten}], "nguoi": {khoá: tên}}. Trả số người đổi chức danh.
	Lịch sử do bo_phan_ns._luu ghi sau khi chuyển người xong."""
	if not isinstance(goi, dict):
		frappe.throw("Danh sách chức danh không đúng.")
	loi, kh = ke_hoach(cua_bo_phan(bp), goi.get("goc"), goi.get("ds"))
	if loi:
		frappe.throw(loi)
	loi, nguoi = kiem_nguoi(goi.get("nguoi") or {}, ds_k, kh["ds"])
	if loi:
		frappe.throw(loi)
	# Bỏ trước rồi mới đổi tên và thêm: đổi tên một chức danh thành đúng tên vừa bỏ thì không gộp nhầm người.
	giu = {cu: (frappe.get_all(DT, filters={"bo_phan": bp, "chuc_danh": cu}, pluck="name", limit_page_length=0),
		frappe.get_all("Employee", filters={"department": bp, "designation": cu}, pluck="name", limit_page_length=0)) for cu, _m in kh["doi"]}
	for ten in kh["bo"]:
		frappe.db.delete(DT, {"bo_phan": bp, "chuc_danh": ten})
		frappe.db.sql("update `tabEmployee` set designation=NULL where department=%s and designation=%s and status='Active'", (bp, ten))
	for cu, moi in kh["doi"]:
		_doi(giu[cu][0], giu[cu][1], cu, moi)
	for ten in kh["them"]:
		d = frappe.get_doc({"doctype": DT, "bo_phan": bp, "chuc_danh": _lay(ten)})
		d.flags.ignore_permissions = True
		d.insert(ignore_permissions=True)
	cuoi, so = cua_bo_phan(bp), 0
	for ma, ten in nguoi.items():
		ten = khop(ten, cuoi)
		if (frappe.db.get_value("Employee", ma, "designation") or "") != ten:
			frappe.db.set_value("Employee", ma, "designation", ten or None)
			so += 1
	return so
