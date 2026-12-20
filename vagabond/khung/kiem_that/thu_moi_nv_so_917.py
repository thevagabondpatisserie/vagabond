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
	# Loại tài khoản do Frappe tự đặt theo vai (chưa vai thì Website User, như mời bằng email); gói
	# quyền lúc duyệt thêm vai vào Desk.
	u = frappe.db.get_value("User", tk, ["enabled", "mobile_no"], as_dict=True)
	la("tài khoản bật, có số", (int(u.enabled), u.mobile_no), (1, sdt))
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


@ca("v917 Codex #882 trên ERPNext thật: đề xuất onboard không email mời bằng số; sửa số rồi duyệt lại thì hồ sơ sang tài khoản số đúng, "
	"số cũ không còn đăng nhập; hồ sơ đã gửi duyệt thì không sửa số được")
def _onboard_doi_so():
	from vagabond import onboard as ob
	from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan as bp_ca, _du, _ung_vien
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "dong_gui_ke_toan": 0}))
	bp = bp_ca()
	so_a, so_b = _so_trong(), None
	while not so_b or so_b == so_a:
		so_b = _so_trong()
	uv = _ung_vien(bp)
	r = ob.luu(uv, _du(bp, email="", sdt="0" + so_a), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	ma_ob = r["ma"]
	ma = frappe.db.get_value(hs.DT, {"onboard": ma_ob}, "name")
	dung("duyệt đề xuất không email tự mời bằng số: %s" % r.get("moi_nhan_vien"), bool(ma))
	tk_a, tk_b = mnv.email_ao("0" + so_a), mnv.email_ao("0" + so_b)
	nen._DA_TAO.append((hs.DT, ma))
	nen._DA_TAO.append(("User", tk_a))
	la("hồ sơ theo số A", frappe.db.get_value(hs.DT, ma, ["nguoi_dung", "sdt"]), (tk_a, "0" + so_a))
	# Codex #882 vòng 2: lời mời bằng số từ đề xuất hiện trên danh sách Mời nhân viên (đúng bộ lọc
	# của danh_sach, giới hạn vào hồ sơ của ca), để Chép lời mời, Gửi lại được.
	la("hiện trên danh sách đã mời", frappe.get_all(hs.DT, filters={"name": ma}, or_filters=mnv.LOC_DANH_SACH, pluck="name"), [ma])
	r = ob.luu(uv, _du(bp, email="", sdt="0" + so_b), frappe.db.get_value(ob.DT, ma_ob, "ban_luu"), 1)
	r = ob.duyet(ma_ob, r["ban_luu"])
	nen._DA_TAO.append(("User", tk_b))
	la("vẫn một hồ sơ", frappe.db.count(hs.DT, {"onboard": ma_ob}), 1)
	la("hồ sơ sang số B", frappe.db.get_value(hs.DT, ma, ["nguoi_dung", "sdt"]), (tk_b, "0" + so_b))
	cap = nv._cap_so_tai_khoan()
	la("số B đăng nhập đúng tài khoản B", nv.tai_khoan_theo_so(so_b, cap), {tk_b})
	la("số A không còn đăng nhập", nv.tai_khoan_theo_so(so_a, cap), set())
	la("tài khoản A tắt", int(frappe.db.get_value("User", tk_a, "enabled")), 0)
	frappe.db.set_value(hs.DT, ma, "trang_thai", hs.CHO_DUYET, update_modified=False)
	_bi_chan("hồ sơ đã gửi duyệt: sửa số ở phiếu", lambda: ob.luu(uv, _du(bp, email="", sdt="0" + so_a),
		frappe.db.get_value(ob.DT, ma_ob, "ban_luu"), 1))
	la("số giữ nguyên", frappe.db.get_value(hs.DT, ma, "sdt"), "0" + so_b)


@ca("v917 Codex #882 vòng 2 trên ERPNext thật: hồ sơ mời bằng số mà phiếu đổi số VÀ thêm email rồi duyệt lại: hồ sơ sang tài khoản "
	"email, mang số mới; số cũ không còn đăng nhập")
def _onboard_sang_email():
	from vagabond import onboard as ob
	from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan as bp_ca, _du, _ung_vien
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "dong_gui_ke_toan": 0}))
	bp = bp_ca()
	so_a, so_b = _so_trong(), None
	while not so_b or so_b == so_a:
		so_b = _so_trong()
	email = "kt917%s@example.com" % uuid.uuid4().hex[:8]
	uv = _ung_vien(bp)
	r = ob.luu(uv, _du(bp, email="", sdt="0" + so_a), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	ma_ob = r["ma"]
	ma = frappe.db.get_value(hs.DT, {"onboard": ma_ob}, "name")
	tk_a = mnv.email_ao("0" + so_a)
	nen._DA_TAO.append((hs.DT, ma))
	nen._DA_TAO.append(("User", tk_a))
	r = ob.luu(uv, _du(bp, email=email, sdt="0" + so_b), frappe.db.get_value(ob.DT, ma_ob, "ban_luu"), 1)
	r = ob.duyet(ma_ob, r["ban_luu"])
	# Đề xuất có email: duyệt không tự cập nhật nữa (cách v750); bước cập nhật của hồ sơ đã có chạy ở
	# hàm chung tao_tu_onboard, như lúc Phòng Nhân sự duyệt.
	hs.tao_tu_onboard(ob._doc_khoa(ma_ob))
	nen._DA_TAO.append(("User", email))
	la("hồ sơ sang email, mang số mới", frappe.db.get_value(hs.DT, ma, ["nguoi_dung", "sdt"]), (email, "0" + so_b))
	cap = nv._cap_so_tai_khoan()
	la("số cũ không còn đăng nhập", nv.tai_khoan_theo_so(so_a, cap), set())
	la("tài khoản số cũ gỡ số", frappe.db.get_value("User", tk_a, "mobile_no") or "", "")


# Cài đặt nhân sự RIÊNG của ca (#793 P0, loại 15): ca onboard ghi Cài đặt nhân sự.
from vagabond import onboard as _ob  # noqa: E402
nen.cai_dat_rieng_cho_tep(__name__, _ob.DT_CD)
