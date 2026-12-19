# -*- coding: utf-8 -*-
"""v917: ca TÍCH HỢP cho mời nhân viên chỉ bằng số điện thoại (anh Việt 19/12/2026).

Tầng khung chốt phép thuần và màn app. Tầng này hỏi điều bản giả không trả lời được, trên ERPNext thật:
  1. mời bằng số tạo đúng một tài khoản có số trong User và một hồ sơ để người mới tự điền;
     tài khoản đó mở được bằng đăng nhập mã Zalo (đọc đúng nguồn _cap_so_tai_khoan);
  2. mời lại cùng số (kể cả dạng +84) bị chặn, không ra hồ sơ thứ hai;
  3. người mới tự lưu phần Công việc ở tiệm bằng phiên của chính mình; bộ phận lạ bị chặn ở cửa
     lưu; chọn bộ phận CHƯA cấp gói quyền nào;
  4. tới lúc duyệt mới ghi bộ phận lên tài khoản và xếp gói theo bộ phận;
  5. huỷ lời mời xoá hồ sơ, tắt tài khoản, gỡ số: số đó không còn đăng nhập được; mời lại thì bật lại
     đúng tài khoản đó.

Dữ liệu giả: số di động ngẫu nhiên không trùng số nào trên site, bộ phận riêng của ca, điểm lưu của
nen.py. Tin Zalo không gửi (cờ vagabond_kiem_that). Ca không gọi danh_sach (đọc mọi hồ sơ thật).
"""

import json
import random
import uuid

import frappe

from vagabond import dang_nhap_nv as nv
from vagabond import ho_so_nhan_su as hs
from vagabond import moi_nhan_vien as mnv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _so_trong():
	"""Số di động giả chưa gắn tài khoản nào, chưa có hồ sơ nào trên site (đọc đúng nguồn của tính năng)."""
	co = {nv.chin_so(so) for so, _ in nv._cap_so_tai_khoan()}
	co |= {nv.chin_so(r[0]) for r in frappe.db.sql("select sdt from `tab%s` where ifnull(sdt, '') != ''" % hs.DT)}
	while True:
		so9 = "9" + "".join(random.choice("0123456789") for _ in range(8))
		if so9 not in co and not frappe.db.exists("User", mnv.email_ao(so9)):
			return so9


def _bo_phan(ten):
	"""Bộ phận RIÊNG của ca (không ai thuộc), tên gợi gói để thấy máy xếp gói lúc duyệt."""
	goc = frappe.db.get_value("Department", {"is_group": 1}, "name") or "All Departments"
	d = frappe.get_doc({"doctype": "Department", "department_name": "%s %s" % (ten, uuid.uuid4().hex[:6]),
		"parent_department": goc, "company": nen.cong_ty()})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Department", d.name))
	return d.name


def _bi_chan(ten, goi, loai=frappe.ValidationError):
	try:
		goi()
	except loai:
		return
	dung("%s phải bị chặn" % ten, False)


def _moi(sdt, ho_ten=""):
	r = mnv.moi(json.dumps({"loai": "nhan_vien", "sdt": sdt, "ho_ten": ho_ten}))
	nen._DA_TAO.append((hs.DT, r["k"]))
	nen._DA_TAO.append(("User", mnv.email_ao(sdt)))
	return r


@ca("v917 mời bằng số trên ERPNext thật: một tài khoản có số, một hồ sơ người mới tự điền; mã Zalo tìm thấy tài khoản; "
	"mời lại cùng số (dạng +84) bị chặn")
def _moi_so():
	so9 = _so_trong()
	sdt = "0" + so9
	tk = mnv.email_ao(sdt)
	r = _moi("+84 " + so9, "Kiểm Thử Số")
	la("trả đúng", (r["ok"], r["tai_khoan_moi"], r["da_gui"]), (1, 1, 0))
	dung("chưa gửi Zalo thì có lời mời chữ để chép", sdt in r["chu"])
	h = frappe.db.get_value(hs.DT, r["k"], ["nguon", "nguoi_dung", "tai_khoan_moi", "nv_tu_dien", "trang_thai", "sdt", "zalo_moi",
		"bo_phan"], as_dict=True)
	la("hồ sơ", (h.nguon, h.nguoi_dung, int(h.tai_khoan_moi), int(h.nv_tu_dien), h.trang_thai, h.sdt, h.zalo_moi, h.bo_phan),
		(mnv.NGUON_MOI, tk, 1, 1, hs.CHUA_GUI, sdt, "chua", None))
	u = frappe.db.get_value("User", tk, ["enabled", "mobile_no", "user_type"], as_dict=True)
	la("tài khoản bật, có số, System User", (int(u.enabled), u.mobile_no, u.user_type), (1, sdt, "System User"))
	from vagabond import nguoi_dung as nd
	la("chưa có gói quyền nào", nd._goi_da_luu(tk), [])
	# Đăng nhập mã Zalo đọc đúng nguồn thật: số mọi dạng tìm thấy đúng tài khoản này.
	la("mã Zalo tìm thấy tài khoản", nv.tai_khoan_theo_so(nv.chin_so("84" + so9), nv._cap_so_tai_khoan()), {tk})
	_bi_chan("mời lại cùng số", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "sdt": "84" + so9})))
	la("không ra hồ sơ thứ hai", frappe.db.count(hs.DT, {"sdt": sdt}), 1)
	_bi_chan("số sai", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "sdt": "0900"})))


@ca("v917 Công việc ở tiệm trên ERPNext thật: người mới tự lưu bằng phiên của mình; bộ phận lạ bị chặn; chọn bộ phận chưa cấp gói; "
	"duyệt mới ghi bộ phận lên tài khoản và xếp gói")
def _cong_viec():
	from vagabond import nguoi_dung as nd
	goc = frappe.session.user
	so9 = _so_trong()
	tk = mnv.email_ao("0" + so9)
	r = _moi("0" + so9)
	bp = _bo_phan("KT917 Giao hàng")
	try:
		frappe.set_user(tk)
		ban = frappe.db.get_value(hs.DT, r["k"], "ban_luu")
		_bi_chan("bộ phận không có trong danh mục", lambda: hs.luu_cong_viec(r["k"], json.dumps({"ho_ten": "A", "bo_phan": "Khong Co %s" % so9}), ban))
		kq = hs.luu_cong_viec(r["k"], json.dumps({"ho_ten": "Kiểm Thử Người Mới", "bo_phan": bp, "ngay_bat_dau": str(frappe.utils.today()),
			"loai_nv": mnv.LOAI_NV[0]}), ban)
	finally:
		frappe.set_user(goc)
	la("màn trả phần Công việc đủ", (kq.get("cong_viec") or {}).get("thieu"), [])
	h = frappe.db.get_value(hs.DT, r["k"], ["ho_ten", "bo_phan", "loai_nv"], as_dict=True)
	la("đã lưu", (h.ho_ten, h.bo_phan, h.loai_nv), ("Kiểm Thử Người Mới", bp, mnv.LOAI_NV[0]))
	la("tên tài khoản đổi theo", frappe.db.get_value("User", tk, "full_name"), "Kiểm Thử Người Mới")
	la("chọn bộ phận chưa cấp gói", nd._goi_da_luu(tk), [])
	doc = frappe.get_doc(hs.DT, r["k"])
	hs._goi_khi_duyet(doc)
	la("duyệt xếp gói theo bộ phận", nd._goi_da_luu(tk), ["shipper"])
	if frappe.get_meta("User").has_field("custom_phong_ban"):
		la("duyệt ghi bộ phận lên tài khoản", frappe.db.get_value("User", tk, "custom_phong_ban"), bp)
	# Hồ sơ đường khác (không tự điền) thì duyệt không xếp gói lần nữa.
	doc.nv_tu_dien = 0
	la("hồ sơ không tự điền: không làm gì", hs._goi_khi_duyet(doc), "")


@ca("v917 huỷ lời mời bằng số trên ERPNext thật: xoá hồ sơ, tắt tài khoản, gỡ số nên mã Zalo không còn mở; mời lại bật lại đúng tài khoản")
def _huy():
	so9 = _so_trong()
	sdt = "0" + so9
	tk = mnv.email_ao(sdt)
	r = _moi(sdt)
	mnv.huy(r["k"])
	dung("huỷ xoá hồ sơ", not frappe.db.exists(hs.DT, r["k"]))
	u = frappe.db.get_value("User", tk, ["enabled", "mobile_no"], as_dict=True)
	la("tắt và gỡ số", (int(u.enabled), u.mobile_no or ""), (0, ""))
	la("mã Zalo không còn tìm thấy", nv.tai_khoan_theo_so(so9, nv._cap_so_tai_khoan()), set())
	r2 = _moi(sdt, "Mời Lại")
	la("mời lại dùng đúng tài khoản cũ", frappe.db.get_value(hs.DT, r2["k"], "nguoi_dung"), tk)
	u = frappe.db.get_value("User", tk, ["enabled", "mobile_no"], as_dict=True)
	la("bật lại, có số", (int(u.enabled), u.mobile_no), (1, sdt))
