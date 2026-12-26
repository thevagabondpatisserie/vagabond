"""Ca bench v997: chức danh trong từng bộ phận trên ERPNext thật (anh Việt 22/12/2026).

Bộ phận, nhân viên, ứng viên và tên chức danh đều là dữ liệu giả của ca (tên chức danh có mã riêng của lượt chạy);
không đọc, không sửa bản ghi thật.
"""

import datetime
import json
import unittest.mock as um
import uuid

import frappe

from vagabond import bo_phan_ns as bpn
from vagabond import chuc_danh_ns as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond import lich_su_ns as ls
from vagabond import onboard as ob
from vagabond import thu_viec as tv
from vagabond.bo_phan_nguoi import ten_ngan_bo_phan
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _bo_phan_rieng, _nguoi
from vagabond.khung.kiem_that.thu_onboard_699 import _du, _ung_vien


def _cd(nv):
	return frappe.db.get_value("Employee", nv, "designation") or ""


def _lich_su(nv):
	"""Các lần đổi chức danh của một người theo thứ tự, [(trước, sau)]."""
	ds = frappe.get_all(ls.DT, filters={"nhan_vien": nv, "muc": "chuc_danh"}, fields=["name", "cu", "moi"], order_by="creation asc, name asc")
	for x in ds:
		nen._DA_TAO.append((ls.DT, x.name))
	return [(x.cu or "", x.moi or "") for x in ds]


def _luu(bp, k, goc, ds, nguoi=None):
	"""Lưu qua đúng đường của màn Bộ phận. ds: [(tên đang có hoặc rỗng, tên muốn)]."""
	r = bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), k, 1, k,
		{"goc": goc, "ds": [{"cu": a, "ten": b} for a, b in ds], "nguoi": nguoi or {}})
	for x in frappe.get_all(cv.DT, filters={"bo_phan": bp}, fields=["name", "chuc_danh"]):
		nen._DA_TAO.append((cv.DT, x.name))
		nen._DA_TAO.append(("Designation", x.chuc_danh))
	return r


def _chan(viec, mo_ta):
	try:
		viec()
		dung(mo_ta + " phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()


@ca("v997 chức danh trên ERPNext thật: khai, chọn cho người, đổi tên cho nhau, sửa dấu, bỏ; bộ phận khác dùng chung tên không đổi; chuyển bộ phận thì về trống; app bản cũ lưu không mất chức danh; quyền không đổi")
def _chuc_danh():
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp, _ho = _nguoi("CV" + tag, 2)
	_hs2, nv2, bp2, _ho2 = _nguoi("CX" + tag, 1)
	k, k2 = ["E:" + x for x in nv], ["E:" + nv2[0]]
	a, b = "Thiet ke %s" % tag, "Noi dung %s" % tag
	r = _luu(bp, k, [], [("", a), ("", b)], {k[0]: a, k[1]: b.upper()})
	la("ghi vào hồ sơ Nhân viên", [_cd(x) for x in nv], [a, b])
	la("màn đọc lại", ([x["chuc_danh"] for x in r["bo_phan"] if x["ma"] == bp], {x["k"]: x["chuc_danh"] for x in r["nguoi"]}, r["doi_chuc_danh"]),
		([[a, b]], {k[0]: a, k[1]: b}, 2))
	_luu(bp2, k2, [], [("", a)], {k2[0]: a})
	la("hai bộ phận chung một chức danh ERPNext", frappe.db.count("Designation", {"name": a}), 1)
	_luu(bp, k, [a, b], [(a, b), (b, a)])
	la("đổi tên cho nhau không lẫn người, bộ phận kia giữ nguyên", ([_cd(x) for x in nv], _cd(nv2[0])), ([b, a], a))
	_chan(lambda: _luu(bp, k, [a], [(a, a)]), "danh mục mở từ trước khi máy khác thêm")
	co_dau = "Thiết kế %s" % tag
	hien = cv.cua_bo_phan(bp)
	_luu(bp, k, hien, [(x, co_dau if x == a else x) for x in hien])
	la("sửa dấu: đổi tên thật, mọi người đang giữ theo", ([_cd(x) for x in nv], _cd(nv2[0]), cv.cua_bo_phan(bp2)), ([b, co_dau], co_dau, [co_dau]))
	bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), k, 1, k)
	la("app bản cũ không gửi chức danh thì giữ nguyên", [_cd(x) for x in nv], [b, co_dau])
	ds = {d["nhan_vien"]: d for d in tv.danh_sach_nv(["Accounts Manager"], chi_hs=hs, chi_nv=nv)["dong"]}
	la("màn Nhân viên: chức danh và cấp quản lý là hai ô", [(ds[x]["chuc_danh"], ds[x]["chuc_vu"]) for x in nv],
		[(b, frappe.db.get_value(hs_m.DT, hs[0], "chuc_vu") or ""), (co_dau, frappe.db.get_value(hs_m.DT, hs[1], "chuc_vu") or "")])
	hai = k + k2
	bpn._luu_khoa(bp2, ten_ngan_bo_phan(bp2), hai, 1, hai)
	la("chuyển bộ phận: giữ khi bộ phận mới có đúng chức danh, không thì trống", [_cd(x) for x in nv], ["", co_dau])
	c = "Quay phim %s" % tag
	bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), [], 1, hai, {"goc": cv.cua_bo_phan(bp), "ds": [], "nguoi": {}})
	_luu(bp2, hai, [co_dau], [(co_dau, co_dau), ("", c)], {hai[0]: c})
	bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), [hai[0]], 1, hai, {"goc": [], "ds": [{"cu": "", "ten": c}], "nguoi": {}})
	la("vừa thêm chức danh vừa chuyển người đang giữ sang thì vẫn giữ", (_cd(nv[0]), cv.cua_bo_phan(bp)), (c, [c]))
	for x in frappe.get_all(cv.DT, filters={"bo_phan": bp}, pluck="name"):
		nen._DA_TAO.append((cv.DT, x))
	bpn._luu_khoa(bp2, ten_ngan_bo_phan(bp2), hai, 1, hai)
	la("chuyển lại", _cd(nv[0]), c)
	_luu(bp2, hai, [co_dau, c], [])
	la("bỏ chức danh thì người đang giữ về trống", [_cd(x) for x in nv + nv2], ["", "", ""])
	la("lịch sử hồ sơ đủ từng lần đổi, sửa dấu và lưu lại không đổi thì không ghi", _lich_su(nv[0]), [("", a), (a, b), (b, ""), ("", c), (c, "")])


@ca("v1061 lưu bộ phận không đổi chức danh trên ERPNext thật: hồ sơ chưa nối nhân viên không làm hỏng lượt lưu, không ghi lịch sử")
def _ho_so_chua_noi():
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp, _ho = _nguoi("CN" + tag, 2)
	frappe.db.set_value(hs_m.DT, hs[1], "nhan_vien", None)
	k = ["E:" + nv[0]]
	ma = bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), k, 1, k)["ma"]
	la("lưu xong, không dòng lịch sử nào", (ma, _lich_su(nv[0])), (bp, []))


@ca("v997 trang nhân sự trên ERPNext thật: cột chức vụ ghi chức danh đang chọn; chưa chọn thì ghi như trước")
def _trang_nhan_su():
	from vagabond import bang_ns
	from vagabond import cham_cong as cc
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp, _ho = _nguoi("CN" + tag, 2)
	a = "Quay dung %s" % tag
	_luu(bp, ["E:" + x for x in nv], [], [("", a)], {"E:" + nv[0]: a})
	ds = {n["nhan_vien"]: n for n in bang_ns.du_lieu(str(cc._hom_nay())[:7], chi_ma=[], chi_nv=nv)["nguoi"]}
	la("chức danh, và cấp quản lý khi chưa chọn", [ds[x]["chuc_vu"] for x in nv], [a, frappe.db.get_value(hs_m.DT, hs[1], "chuc_vu") or ""])
	_lich_su(nv[0])


@ca("v997 đổi tên bộ phận trên ERPNext thật: danh mục chức danh và chức danh của người đi theo tên mới")
def _doi_ten_bo_phan():
	from vagabond import cham_cong as cc
	tag = uuid.uuid4().hex[:5]
	_hs, nv, bp, _ho = _nguoi("CT" + tag, 1)
	k, a = ["E:" + nv[0]], "Pha che %s" % tag
	_luu(bp, k, [], [("", a)], {k[0]: a})
	tho = {"tho": {"bo_phan": {}}}
	with um.patch.object(cc, "_cd_tho", lambda: tho["tho"]), um.patch.object(cc, "_ghi_cd", lambda cu, m: tho.update(tho=m)):
		r = bpn._luu_khoa(bp, "KT997 Đổi %s" % tag, k, 1, k, {"goc": [a], "ds": [{"cu": a, "ten": a}], "nguoi": {}})
	nen._DA_TAO.append(("Department", r["ma"]))
	dung("mã mới", r["ma"] != bp)
	la("chức danh đi theo", (cv.cua_bo_phan(r["ma"]), cv.cua_bo_phan(bp), _cd(nv[0])), ([a], [], a))


@ca("v997 onboard trên ERPNext thật: bộ phận đã khai chức danh thì đề xuất chức danh lạ bị chặn, chọn đúng thì lưu; tạo hồ sơ Nhân viên có sẵn chức danh")
def _onboard():
	tag = uuid.uuid4().hex[:5]
	bp, a = _bo_phan_rieng("CO" + tag), "Thu kho %s" % tag
	_luu(bp, [], [], [("", a)])
	uv = _ung_vien(bp)
	_chan(lambda: ob.luu(uv, _du(bp, chuc_danh="Chức danh lạ"), 0, 1), "đề xuất chức danh ngoài danh mục")
	la("bị chặn thì không tạo phiếu", frappe.db.count(ob.DT, {"ung_vien": uv}), 0)
	r = ob.luu(uv, _du(bp, chuc_danh=a.upper()), 0, 1)
	nen._DA_TAO.append((ob.DT, r["ma"]))
	la("ghi đúng cách viết, màn nhận danh mục", (r["phieu"]["chuc_danh"], r["chuc_danh_bo_phan"].get(bp)), (a, [a]))
	gia = frappe._dict(nhan_vien=None, onboard=r["ma"], bo_phan=bp, ho_ten="Kiểm Thử Chức Danh " + tag, gioi_tinh="Nữ",
		ngay_sinh="2000-01-01", ngay_bat_dau="2026-12-01")
	e = hs_m._tao_nhan_vien(gia)
	nen._DA_TAO.append(("Employee", e))
	la("Nhân viên mới có sẵn chức danh", frappe.db.get_value("Employee", e, ["department", "designation"]), (bp, a))


@ca("v997 lịch sử chức danh trên ERPNext thật: đổi tên rồi bỏ người khỏi bộ phận trong một lượt chỉ một dòng; phiếu chuyển bộ phận duyệt muộn thì cùng ngày hiệu lực với dòng đổi bộ phận (Codex #935)")
def _mot_dong_va_ngay():
	from vagabond import bien_dong_ns as bd
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp, ho = _nguoi("CG" + tag, 2)
	k, a, b = ["E:" + x for x in nv], "Ve hinh %s" % tag, "Dung phim %s" % tag
	_luu(bp, k, [], [("", a)], {k[0]: a, k[1]: a})
	bpn._luu_khoa(bp, ten_ngan_bo_phan(bp), [k[1]], 1, k, {"goc": [a], "ds": [{"cu": a, "ten": b}], "nguoi": {}})
	for x in frappe.get_all(cv.DT, filters={"bo_phan": bp}, fields=["name", "chuc_danh"]):
		nen._DA_TAO += [(cv.DT, x.name), ("Designation", x.chuc_danh)]
	la("một lượt một dòng", (_lich_su(nv[0]), _lich_su(nv[1])), ([("", a), (a, "")], [("", a), (a, b)]))
	bp2 = _bo_phan_rieng("CK" + tag)
	hl = bd._hom_nay().replace(day=1) - datetime.timedelta(days=1)
	p = frappe.get_doc({"doctype": bd.DT, "ho_so": hs[1], "nhan_vien": nv[1], "ho_ten": ho[1].ho_ten, "loai": bd.DOI, "ngay_hieu_luc": hl,
		"ly_do": "Ca thử", "trang_thai": bd.DUYET, "ban_luu": 0, "cu": json.dumps({"bo_phan": bp}), "moi": json.dumps({"bo_phan": bp2})})
	p.flags.vgb_bien_dong = True
	p.insert(ignore_permissions=True)
	nen._DA_TAO.append((bd.DT, p.name))
	bd.ap(p.name, chi_ma=[])
	la("phiếu đã áp", frappe.db.get_value(bd.DT, p.name, "trang_thai"), bd.AP)
	ds = [x for x in ls.ds(chi_nv=[nv[1]]) if x.nguon == ls.NGUON_PHIEU]
	la("hai mục cùng ngày hiệu lực", sorted((x.muc, x.cu or "", str(x.hieu_luc or "")) for x in ds),
		sorted([("chuc_danh", b, str(hl)), ("ten_bo_phan", ten_ngan_bo_phan(bp), str(hl))]))
	_lich_su(nv[1])
