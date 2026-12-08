"""v750 Mời nhân viên từ đề xuất onboard đã duyệt, chức vụ cấp quyền: ca tích hợp THẬT trên ERPNext.

Anh Việt 08/12/2026 chọn 2A (mời ngay khi Kế toán duyệt) và 3A (chức vụ tự cấp quyền). Tầng khung
chốt phép thuần; tầng này hỏi điều bản giả không trả lời được: mời từ đề xuất có tạo đúng một hồ sơ
nối đề xuất (qua hàm thật ho_so_nhan_su.tao_tu_onboard) với loại nhân viên, chức vụ; Phòng Nhân sự
duyệt sau có KHÔNG tạo hồ sơ thứ hai; đề xuất chưa duyệt bị chặn; Phòng Nhân sự không chọn được
chức vụ quản lý.

Dữ liệu giả, email ngẫu nhiên, điểm lưu của nen.py. Email không gửi (cờ vagabond_kiem_that).
Cài đặt chấm công là của CA (trong bộ nhớ, như Codex #640): không đọc, không ghi cài đặt thật của
site. Ca không gọi danh_sach (đọc mọi đề xuất, hồ sơ thật).
"""

import json
import unittest.mock as um
import uuid

import frappe

from vagabond import cham_cong as cc
from vagabond import moi_nhan_vien as mnv
from vagabond import ho_so_nhan_su as hs
from vagabond import onboard as ob
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan, _du, _ung_vien


def _ob_da_duyet(bp, email, **k):
	uv = _ung_vien(bp)
	r = ob.luu(uv, _du(bp, email=email, **k), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	la("đề xuất đã duyệt", r["trang_thai"], ob.DA_DUYET)
	return r


def _cd_ca():
	return {"tho": {"diem": [{"ma": "kt750", "ten": "Bếp thử", "phu_trach": ""}], "quyen": {}, "bo_phan": {}}}


@ca("v750 2A mời từ đề xuất Kế toán vừa duyệt: một hồ sơ nối đề xuất, đúng loại nhân viên, chức vụ, quyền; Phòng Nhân sự duyệt sau không tạo hồ sơ thứ hai")
def _moi_tu_ob():
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	email = "ob750%s@example.com" % tag
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "dong_gui_ke_toan": 0}))
	r = _ob_da_duyet(bp, email, cach_tinh_luong="Theo giờ", luong_gio=28000, luong_chinh_thuc=0)
	ma_ob = r["ma"]
	cd = _cd_ca()
	with um.patch.object(cc, "_cd_tho", lambda: cd["tho"]), um.patch.object(cc, "_ghi_cd", lambda cu, m: cd.update(tho=m)):
		kq = mnv.moi(json.dumps({"loai": "nhan_vien", "onboard": ma_ob, "chuc_vu": "ql_bo_phan",
			# Màn gửi thêm ô lạ cũng không được dùng: mọi thông tin đọc từ đề xuất.
			"ho_ten": "Tên Giả Mạo", "email": "khac%s@example.com" % tag}))
	nen._DA_TAO.append((hs.DT, kq["k"]))
	nen._DA_TAO.append(("User", email))
	h = frappe.db.get_value(hs.DT, kq["k"], ["onboard", "email", "nguoi_dung", "loai_nv", "chuc_vu", "trang_thai", "ho_ten", "bo_phan"], as_dict=True)
	la("hồ sơ nối đề xuất, theo email đề xuất", (h.onboard, h.email, h.nguoi_dung), (ma_ob, email, email))
	la("loại nhân viên theo lương giờ", h.loai_nv, "Bán thời gian")
	la("chức vụ", h.chuc_vu, "Quản lý bộ phận")
	la("chưa gửi hồ sơ", h.trang_thai, hs.CHUA_GUI)
	dung("tên theo đề xuất, không theo ô màn gửi", h.ho_ten != "Tên Giả Mạo")
	dung("không tạo tài khoản theo email màn gửi", not frappe.db.exists("User", "khac%s@example.com" % tag))
	la("quyền bộ phận trong cài đặt của ca", cd["tho"]["quyen"].get(email),
		{"duyet": 1, "xep_lich": 1, "bang_cong": 1, "nhan_vien": 1, "bo_phan": [bp]})
	la("đề xuất vẫn Đã duyệt", frappe.db.get_value(ob.DT, ma_ob, "trang_thai"), ob.DA_DUYET)
	# Mời lại cùng đề xuất: bị chặn, không hồ sơ thứ hai.
	try:
		mnv.moi(json.dumps({"loai": "nhan_vien", "onboard": ma_ob, "chuc_vu": "nhan_vien"}))
		dung("mời lại phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("một hồ sơ", frappe.db.count(hs.DT, {"onboard": ma_ob}), 1)
	# Gửi Phòng Nhân sự rồi Phòng Nhân sự duyệt (mốc cũ tạo hồ sơ): không tạo hồ sơ thứ hai.
	ban = frappe.db.get_value(ob.DT, ma_ob, "ban_luu")
	r = ob.gui(ma_ob, ban)
	r = ob.pns_duyet(ma_ob, r["ban_luu"])
	la("Phòng Nhân sự duyệt", r["trang_thai"], ob.PNS_DUYET)
	la("vẫn một hồ sơ", frappe.db.count(hs.DT, {"onboard": ma_ob}), 1)
	la("hồ sơ giữ chức vụ", frappe.db.get_value(hs.DT, kq["k"], "chuc_vu"), "Quản lý bộ phận")
	viec = [x.viec for x in frappe.get_doc(ob.DT, ma_ob).nhat_ky]
	dung("nhật ký đề xuất ghi không gửi thư lần hai: %s" % viec, "Hồ sơ nhân sự đã có từ lúc mời, không gửi thư mời lần hai" in viec
		and "Mời người mới vào app" in viec)


@ca("v750 đề xuất chưa duyệt (Chờ duyệt) không mời được; Quản lý điểm bán theo nơi làm của đề xuất gán đúng điểm của ca")
def _chan_va_diem():
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	uv = _ung_vien(bp)
	r = ob.luu(uv, _du(bp, email="cd750%s@example.com" % tag), 0, 1)
	la("Chờ duyệt", r["trang_thai"], ob.CHO_DUYET)
	try:
		mnv.moi(json.dumps({"loai": "nhan_vien", "onboard": r["ma"], "chuc_vu": "nhan_vien"}))
		dung("đề xuất chưa duyệt phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("không tạo hồ sơ", frappe.db.count(hs.DT, {"onboard": r["ma"]}), 0)
	email = "diem750%s@example.com" % tag
	r = _ob_da_duyet(bp, email)
	cd = _cd_ca()
	with um.patch.object(cc, "_cd_tho", lambda: cd["tho"]), um.patch.object(cc, "_ghi_cd", lambda cu, m: cd.update(tho=m)), \
			um.patch.object(mnv, "_diem_co", lambda: {"kt750": "Bếp thử"}):
		kq = mnv.moi(json.dumps({"loai": "nhan_vien", "onboard": r["ma"], "chuc_vu": "ql_diem"}))
	nen._DA_TAO.append((hs.DT, kq["k"]))
	nen._DA_TAO.append(("User", email))
	la("phụ trách điểm của ca", cd["tho"]["diem"][0]["phu_trach"], email)
	la("không thêm Quyền nhân sự", cd["tho"]["quyen"], {})


@ca("v750 Phòng Nhân sự mời được Nhân viên nhưng không chọn được chức vụ quản lý (cấp quyền là việc của Kế toán, giám đốc)")
def _pns_khong_cap():
	tag = uuid.uuid4().hex[:8]
	bp = _bo_phan()
	cd = _cd_ca()
	with um.patch.object(mnv, "_quyen", lambda vai=None: (True, False)), um.patch.object(mnv, "_diem_co", lambda: {"kt750": "Bếp thử"}), \
			um.patch.object(cc, "_cd_tho", lambda: cd["tho"]), um.patch.object(cc, "_ghi_cd", lambda cu, m: cd.update(tho=m)):
		for cv in ("ql_bo_phan", "ql_diem", "ql_nhan_su"):
			try:
				mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Thử %s" % tag, "email": "p%s%s@example.com" % (cv[:4], tag),
					"bo_phan": bp, "loai_nv": "Toàn thời gian", "chuc_vu": cv, "diem": "kt750"}))
				dung("%s phải bị chặn" % cv, False)
			except frappe.PermissionError:
				frappe.clear_messages()
		email = "pnv%s@example.com" % tag
		kq = mnv.moi(json.dumps({"loai": "nhan_vien", "ho_ten": "Thử %s" % tag, "email": email, "bo_phan": bp,
			"loai_nv": "Toàn thời gian", "chuc_vu": "nhan_vien"}))
	nen._DA_TAO.append((hs.DT, kq["k"]))
	nen._DA_TAO.append(("User", email))
	la("không cấp quyền nào", cd["tho"]["quyen"], {})
	la("chức vụ Nhân viên, loại nhân viên ghi vào hồ sơ", tuple(frappe.db.get_value(hs.DT, kq["k"], ["chuc_vu", "loai_nv"])),
		("Nhân viên", "Toàn thời gian"))
