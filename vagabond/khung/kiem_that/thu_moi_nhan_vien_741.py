"""v741 Mời nhân viên: ca tích hợp THẬT trên ERPNext (Codex #678).

Tầng khung chốt phép thuần và màn app với máy chủ giả. Tầng này hỏi điều bản giả không trả lời
được: mời nhân viên có tạo đúng một hồ sơ nhân sự và một tài khoản không vai; mời Phòng Nhân sự
có gán đúng một vai VGB - Phòng Nhân sự qua add_roles thật; huỷ lời mời có gỡ vai, chỉ tắt tài
khoản do chính lời mời tạo, giữ nguyên tài khoản có sẵn; ai được gọi hàm nào.

Dữ liệu giả, email ngẫu nhiên, điểm lưu của nen.py. Email mời không gửi (cờ vagabond_kiem_that).
Ca chỉ đọc, sửa hồ sơ, tài khoản do chính ca tạo; không gọi danh_sach (đọc mọi hồ sơ thật).
"""

import json
import uuid

import frappe

from vagabond import moi_nhan_vien as mnv
from vagabond import ho_so_nhan_su as hs
from vagabond.onboard import VAI_PNS
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan


def _vai(u):
	"""Vai nghiệp vụ: bỏ vai Frappe tự gán (Desk User cho System User, bench 08/12 thấy thật)."""
	return sorted(mnv._vai_nghiep_vu(u))


def _user(email, vai=()):
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử", "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	if vai:
		u.add_roles(*vai)
	return email


def _bi_chan(ten, goi, loai=frappe.PermissionError):
	try:
		goi()
	except loai:
		return
	dung("%s phải bị chặn" % ten, False)


@ca("v741 mời nhân viên trên ERPNext thật: một hồ sơ, một tài khoản không vai; mời lại bị chặn; huỷ xoá hồ sơ, tắt tài khoản vừa tạo")
def _moi_nv():
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	email = "mnv%s@example.com" % tag
	r = mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Kiểm Thử Mời %s" % tag, "email": email.upper(), "bo_phan": bp, "loai_nv": "Toàn thời gian"}))
	ma = r["k"]
	nen._DA_TAO.append((hs.DT, ma))
	nen._DA_TAO.append(("User", email))
	h = frappe.db.get_value(hs.DT, ma, ["nguon", "nguoi_dung", "tai_khoan_moi", "trang_thai", "bo_phan", "email"], as_dict=True)
	la("hồ sơ đúng nguồn, tài khoản, trạng thái", (h.nguon, h.nguoi_dung, int(h.tai_khoan_moi), h.trang_thai, h.bo_phan, h.email),
		(mnv.NGUON_MOI, email, 1, hs.CHUA_GUI, bp, email))
	la("tài khoản mới đang bật", int(frappe.db.get_value("User", email, "enabled")), 1)
	# Codex #678 vòng 3: khoá email còn giữ sau khi hàm trả về (nhả lúc giao dịch kết thúc), để lượt
	# mời thứ hai đợi tới khi hồ sơ của lượt đầu đã commit.
	la("khoá email giữ tới hết giao dịch", frappe.db.sql("select is_used_lock(%s) = connection_id()", ("vgb_moi_nv:" + email,))[0][0], 1)
	# v900 (Codex #864): bộ phận riêng của ca (_bo_phan), tên không gợi gói nào nên máy không tự
	# xếp gói; ca gói theo bộ phận ở cuối tệp dựng bộ phận riêng có tên gợi gói.
	from vagabond import nguoi_dung as nd
	la("bộ phận riêng không ai thuộc: không tự xếp gói", nd._goi_da_luu(email), [])
	la("tài khoản không có vai nào", _vai(email), [])
	la("đúng một hồ sơ", frappe.db.count(hs.DT, {"email": email}), 1)
	_bi_chan("mời lại cùng email", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Lần hai", "email": email, "bo_phan": bp, "loai_nv": "Toàn thời gian"})),
		frappe.ValidationError)
	la("mời lại không tạo hồ sơ thứ hai", frappe.db.count(hs.DT, {"email": email}), 1)
	_bi_chan("bộ phận không có trong danh mục", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Sai bộ phận",
		"email": "khac%s@example.com" % tag, "bo_phan": "Khong Co %s" % tag, "loai_nv": "Toàn thời gian"})), frappe.ValidationError)
	la("người mới thấy việc Hoàn thiện hồ sơ", [x["nhom"] for x in hs.viec(email, set(frappe.get_roles(email)), chi_ma=[ma])],
		["Hoàn thiện hồ sơ nhân sự"])
	mnv.huy(ma)
	dung("huỷ xoá hồ sơ", not frappe.db.exists(hs.DT, ma))
	la("huỷ tắt tài khoản vừa tạo", int(frappe.db.get_value("User", email, "enabled")), 0)
	# Codex #678 vòng 2: mời lại email vừa huỷ (tài khoản đang tắt) bị chặn, không tạo hồ sơ.
	_bi_chan("mời lại email có tài khoản đang tắt", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Mời Lại", "email": email,
		"bo_phan": bp, "loai_nv": "Toàn thời gian"})), frappe.ValidationError)
	la("không tạo hồ sơ khi tài khoản tắt", frappe.db.count(hs.DT, {"email": email}), 0)


@ca("v741 mời nhân viên bằng email đã có tài khoản: dùng lại tài khoản; huỷ chỉ xoá lời mời, không tắt tài khoản")
def _moi_nv_co_san():
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	email = _user("mnvcu%s@example.com" % tag)
	r = mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Kiểm Thử Có Sẵn %s" % tag, "email": email, "bo_phan": bp, "loai_nv": "Toàn thời gian"}))
	nen._DA_TAO.append((hs.DT, r["k"]))
	la("báo dùng tài khoản có sẵn", r["tai_khoan_moi"], 0)
	la("hồ sơ ghi tài khoản có sẵn", int(frappe.db.get_value(hs.DT, r["k"], "tai_khoan_moi")), 0)
	mnv.huy(r["k"])
	dung("huỷ xoá hồ sơ", not frappe.db.exists(hs.DT, r["k"]))
	la("tài khoản có sẵn vẫn bật", int(frappe.db.get_value("User", email, "enabled")), 1)


@ca("v741 mời Phòng Nhân sự trên ERPNext thật: gán đúng một vai qua add_roles; huỷ gỡ vai và chỉ tắt tài khoản do lời mời tạo (Codex #678)")
def _moi_pns():
	tag = uuid.uuid4().hex[:8]
	email = "pns%s@example.com" % tag
	r = mnv.moi(json.dumps({"loai": "pns", "ho_ten": "Phòng Nhân sự Thử %s" % tag, "email": email}))
	nen._DA_TAO.append(("User", email))
	la("khoá dòng", r["k"], "pns:" + email)
	la("tài khoản mới mang đúng một vai", _vai(email), [VAI_PNS])
	la("không tạo hồ sơ nhân sự", frappe.db.count(hs.DT, {"email": email}), 0)
	_bi_chan("mời lại Phòng Nhân sự", lambda: mnv.moi(json.dumps({"loai": "pns", "ho_ten": "Lần hai", "email": email})), frappe.ValidationError)
	mnv.huy("pns:" + email)
	la("huỷ gỡ vai", _vai(email), [])
	la("huỷ tắt tài khoản do lời mời tạo", int(frappe.db.get_value("User", email, "enabled")), 0)
	_bi_chan("mời lại Phòng Nhân sự khi tài khoản đang tắt", lambda: mnv.moi(json.dumps({"loai": "pns", "ho_ten": "Lại", "email": email})),
		frappe.ValidationError)
	la("không gán lại vai khi tài khoản tắt", _vai(email), [])
	frappe.get_doc("User", email).add_roles(VAI_PNS)
	for ten, goi in (("gửi lại", lambda: mnv.gui_lai("pns:" + email)), ("chép Zalo", lambda: mnv.chep_zalo("pns:" + email))):
		_bi_chan("%s cho tài khoản đang tắt" % ten, goi, frappe.ValidationError)
	frappe.get_doc("User", email).remove_roles(VAI_PNS)

	# Codex #678: tài khoản có sẵn (chưa đăng nhập, không vai, ví dụ người chờ hoàn thiện hồ sơ)
	# được mời nhầm làm Phòng Nhân sự rồi huỷ: chỉ gỡ vai, tài khoản vẫn bật.
	cu = _user("pnscu%s@example.com" % tag)
	r = mnv.moi(json.dumps({"loai": "pns", "ho_ten": "Có Sẵn %s" % tag, "email": cu}))
	la("tài khoản có sẵn: báo không tạo mới", r["tai_khoan_moi"], 0)
	la("tài khoản có sẵn được gán vai", _vai(cu), [VAI_PNS])
	mnv.huy("pns:" + cu)
	la("tài khoản có sẵn: gỡ vai", _vai(cu), [])
	la("tài khoản có sẵn: vẫn bật", int(frappe.db.get_value("User", cu, "enabled")), 1)


@ca("v741 quyền mời trên ERPNext thật: Phòng Nhân sự mời được nhân viên, không mời được Phòng Nhân sự; người lạ không gọi được gì")
def _quyen():
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	pns = _user("pnsq%s@example.com" % tag, (VAI_PNS,))
	la_ai = _user("laq%s@example.com" % tag)
	try:
		frappe.set_user(pns)
		# v787 (Codex #737): công tắc Phòng Nhân sự duyệt trên app tắt thì tài khoản chỉ xem, không mời.
		import unittest.mock as um
		from vagabond import onboard as ob
		with um.patch.object(ob, "pns_lam_tren_app", lambda: False):
			_bi_chan("Phòng Nhân sự chỉ xem mời nhân viên", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "X", "email": "nvt%s@example.com" % tag, "bo_phan": bp, "loai_nv": "Toàn thời gian"})))
		dung("chỉ xem: không tạo tài khoản", not frappe.db.exists("User", "nvt%s@example.com" % tag))
		with um.patch.object(ob, "pns_lam_tren_app", lambda: True):
			r = mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Mời Bởi Nhân Sự %s" % tag, "email": "nvq%s@example.com" % tag, "bo_phan": bp, "loai_nv": "Toàn thời gian"}))
		nen._DA_TAO.append((hs.DT, r["k"]))
		nen._DA_TAO.append(("User", "nvq%s@example.com" % tag))
		dung("Phòng Nhân sự mời được nhân viên", bool(frappe.db.exists(hs.DT, r["k"])))
		# Codex #737 vòng 3: công tắc tắt thì các cửa ghi khác cũng chặn (chuyển hồ sơ iPOS, mời tạo
		# tài khoản, gửi lại email mời); hồ sơ của ca giữ nguyên nhật ký.
		from vagabond import chuyen_ho_so as chs
		nk0 = frappe.db.get_value(hs.DT, r["k"], ["nhat_ky", "modified"])
		with um.patch.object(ob, "pns_lam_tren_app", lambda: False):
			_bi_chan("chỉ xem: chuyển hồ sơ iPOS", lambda: chs.chuyen_that("", "[]", "{}"))
			_bi_chan("chỉ xem: mời tạo tài khoản", lambda: chs.moi_tai_khoan(r["k"]))
			_bi_chan("chỉ xem: gửi lại email mời", lambda: hs.gui_lai_thu_moi(r["k"]))
			la("chỉ xem: cờ nút chuyển hồ sơ", chs.co_quyen(), False)
		la("chỉ xem: hồ sơ không đổi", frappe.db.get_value(hs.DT, r["k"], ["nhat_ky", "modified"]), nk0)
		with um.patch.object(ob, "pns_lam_tren_app", lambda: True):
			la("bật: cờ nút chuyển hồ sơ", chs.co_quyen(), True)
		with um.patch.object(ob, "pns_lam_tren_app", lambda: True):
			_bi_chan("Phòng Nhân sự mời Phòng Nhân sự", lambda: mnv.moi(json.dumps({"loai": "pns", "ho_ten": "X", "email": "pnsx%s@example.com" % tag})))
		dung("không tạo tài khoản khi bị chặn", not frappe.db.exists("User", "pnsx%s@example.com" % tag))
		frappe.set_user(la_ai)
		for ten, goi in (("danh_sach", mnv.danh_sach),
				("moi", lambda: mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "X", "email": "nvx%s@example.com" % tag, "bo_phan": bp, "loai_nv": "Toàn thời gian"}))),
				("gui_lai", lambda: mnv.gui_lai(r["k"])), ("chep_zalo", lambda: mnv.chep_zalo(r["k"])), ("huy", lambda: mnv.huy(r["k"]))):
			_bi_chan("người lạ gọi %s" % ten, goi)
	finally:
		frappe.set_user(goc)


def _bo_phan_ten(ten):
	"""v900: bộ phận riêng của ca theo tên (không ai thuộc), để máy đoán gói theo tên."""
	goc = frappe.db.get_value("Department", {"is_group": 1}, "name") or "All Departments"
	d = frappe.get_doc({"doctype": "Department", "department_name": "%s %s" % (ten, uuid.uuid4().hex[:6]),
		"parent_department": goc, "company": nen.cong_ty()})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Department", d.name))
	return d.name


@ca("v900 mời nhân viên trên ERPNext thật: bộ phận Giao hàng tự xếp gói Shipper, Sales tự xếp gói Sales (vào Desk), "
	"Kho không tự xếp; huỷ lời mời gỡ gói máy xếp rồi tắt tài khoản")
def _v900_goi_theo_bo_phan():
	from vagabond import nguoi_dung as nd
	tag = uuid.uuid4().hex[:8]
	co_that = nd._vai_co_that()
	ket = {}
	for ten, mong in (("KT900 Giao hàng", "shipper"), ("KT900 Sales", "sales"), ("KT900 Kho", "")):
		bp = _bo_phan_ten(ten)
		email = "g900%s%s@example.com" % (mong or "kho", tag)
		r = mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Kiểm Thử Gói %s" % tag, "email": email, "bo_phan": bp,
			"loai_nv": "Toàn thời gian"}))
		nen._DA_TAO.append((hs.DT, r["k"]))
		nen._DA_TAO.append(("User", email))
		ket[mong] = (email, r)
		la("%s: gói đã lưu" % ten, nd._goi_da_luu(email), [mong] if mong else [])
		vai_mong = sorted(set(nd.GOI_THEO_KEY[mong]["vai"]) & co_that) if mong else []
		la("%s: vai trên ERPNext thật đúng vai gói" % ten, _vai(email), vai_mong)
		dung("%s: câu báo nói gói hoặc chỗ xếp tay" % ten,
			(nd.GOI_THEO_KEY[mong]["ten"] in r["loi_nhan"]) if mong else ("chưa có gói quyền mặc định" in r["loi_nhan"]))
		nk = frappe.db.get_value(hs.DT, r["k"], "nhat_ky") or ""
		# Có gói hay không, nhật ký hồ sơ đều ghi câu báo gói (Kho: chưa có gói mặc định, xếp tay).
		dung("%s: nhật ký hồ sơ ghi câu báo gói" % ten, "Gói quyền theo bộ phận" in nk
			and ((nd.GOI_THEO_KEY[mong]["ten"] in nk) if mong else ("chưa có gói quyền mặc định" in nk)))
	# Gói Sales có vai vào Desk: khung đổi tài khoản thành nội bộ. Shipper không có vai Desk.
	la("Sales: tài khoản nội bộ", frappe.db.get_value("User", ket["sales"][0], "user_type"), "System User")
	# Huỷ lời mời: gỡ gói máy xếp, tài khoản vừa tạo bị tắt như trước v900.
	email, r = ket["shipper"]
	mnv.huy(r["k"])
	la("huỷ: gỡ vai gói", _vai(email), [])
	la("huỷ: bỏ gói lưu", nd._goi_da_luu(email), [])
	la("huỷ: tắt tài khoản vừa tạo", int(frappe.db.get_value("User", email, "enabled")), 0)
	# Người quản lý đổi gói trước khi huỷ thì huỷ không gỡ gói người quản lý chọn.
	email, r = ket["sales"]
	nd.dat_goi(email, "quay")
	mnv.huy(r["k"])
	la("đổi gói rồi huỷ: giữ gói người quản lý chọn", nd._goi_da_luu(email), ["quay"])
	dung("đổi gói rồi huỷ: tài khoản không bị tắt vì còn vai", int(frappe.db.get_value("User", email, "enabled")) == 1)
