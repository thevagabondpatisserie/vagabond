"""v889 ca TÍCH HỢP cho bàn giao tài sản (gộp PR #846).

Hỏi điều bản giả không trả lời được: doctype Vagabond Ban Giao Tai San qua đủ validation thật (Link
Employee, Link máy), chỉ tài khoản người nhận bấm Nhận được, chuyển người khác đóng dòng cũ là Đã
chuyển, thu về thiếu món là Trả thiếu và Kế toán xử lý, hồ sơ nhân sự và phiếu nghỉ việc đọc đúng
tài sản đang giữ, Việc cần làm có dòng Nhận tài sản. Người dùng, nhân viên, máy đều GIẢ của ca; mọi
thứ lùi về điểm lưu (nen.py). Không gửi email (cờ vagabond_kiem_that).
"""

import uuid
from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_tri_838 import DIEM, bo_phan_ca


def _nguoi(tag, i):
	"""Một User + Employee giả của ca, gắn nhau qua user_id."""
	email = "kiem889-ts-%s-%d@example.test" % (tag, i)
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm Tài Sản %d" % i, "enabled": 1, "send_welcome_email": 0,
		"roles": [{"role": "Employee"}]}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	cty = frappe.defaults.get_global_default("company") or frappe.get_all("Company", pluck="name", limit=1)[0]
	e = frappe.get_doc({"doctype": "Employee", "first_name": "Nhân viên giả %s %d" % (tag, i), "gender": "Male",
		"date_of_birth": "2000-01-01", "date_of_joining": "2025-01-01", "company": cty, "status": "Active", "user_id": email})
	e.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Employee", e.name))
	return email, e.name


@ca("v889 thật: giao, chỉ đúng người bấm nhận, chuyển người khác đóng dòng cũ, thu về thiếu món, Kế toán xử lý; hồ sơ, nghỉ việc, Việc cần làm đọc đúng; dòng thật giữ nguyên")
def _vong_doi():
	from vagabond import bao_tri as bt
	from vagabond import tai_san_ban_giao as ts

	that = sorted(frappe.get_all(ts.DT, pluck="name", limit_page_length=0))
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:6]
	u1, nv1 = _nguoi(tag, 1)
	u2, nv2 = _nguoi(tag, 2)
	bp = bo_phan_ca()
	anh = "/files/kiem889-ts.jpg"
	try:
		with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None):
			m = bt.luu_may(du_lieu={"ten_may": "Máy ảnh kiểm 889", "loai": "Máy ảnh", "diem": "KIEM838", "bo_phan_dung": bp["quay"],
				"gia_tri": "38.000.000", "so_seri": "SR-GIA-TS"})
			la("máy văn phòng: nhóm, giá trị, không nhắc vệ sinh", (m["nhom"], float(m.get("gia_tri") or 0), m["chu_ky_ngay"]),
				("Thiết bị văn phòng", 38000000.0, 0))
			la("chi tiết máy gợi ý tem nhỏ", bt.chi_tiet(m["name"])["co_tem"], "nho")
			r = ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv1, "mon_kem": "Sạc\n2 pin", "anh_giao_1": anh, "tu": ""}))
			ma1 = r["cho"]["ma"]
			la("dòng Chờ nhận, giá trị lấy từ máy", (frappe.db.get_value(ts.DT, ma1, "trang_thai"), float(frappe.db.get_value(ts.DT, ma1, "gia_tri"))),
				(ts.CHO, 38000000.0))
			loi = ""
			try:
				ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "anh_giao_1": anh}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("đang chờ nhận thì không giao tiếp", "chờ" in loi)
			bi_chan = False
			try:
				ts.nhan(ma=ma1, dong_y=1)
			except frappe.PermissionError:
				bi_chan = True
			dung("quản trị không bấm nhận thay được", bi_chan)
			frappe.set_user(u1)
			viec = ts.viec(u1, set(frappe.get_roles()))
			la("Việc cần làm của người nhận", [(x["loai"], x["ma"], x["nhom"], x["may"]) for x in viec], [("tai_san", ma1, "Nhận tài sản", m["name"])])
			loi = ""
			try:
				ts.nhan(ma=ma1, dong_y=0)
			except frappe.ValidationError as e:
				loi = str(e)
			dung("chưa đồng ý thì không nhận", "cam kết" in loi)
			ts.nhan(ma=ma1, dong_y=1)
			d1 = frappe.db.get_value(ts.DT, ma1, ["trang_thai", "ma_kiem", "phien_ban_cam_ket"], as_dict=True)
			la("người nhận bấm: Đang giữ, có mã kiểm", (d1.trang_thai, len(d1.ma_kiem or ""), d1.phien_ban_cam_ket), (ts.GIU, 9, ts.PHIEN_BAN_CAM_KET))
			bb = ts.bien_ban(ma=ma1)["html"]
			dung("người nhận xem được biên bản", "biên bản bàn giao" in bb.lower() and "38.000.000" in bb)
			# Codex #846: biên bản chốt lúc nhận; Kho đổi số seri sau đó thì biên bản vẫn ghi số cũ.
			frappe.db.set_value(bt.DT_MAY, m["name"], "so_seri", "SR-GIA-DOI", update_modified=False)
			bb2 = ts.bien_ban(ma=ma1)["html"]
			dung("biên bản giữ số seri lúc ký", "SR-GIA-TS" in bb2 and "SR-GIA-DOI" not in bb2)
			# Người đang giữ tự chuyển cho người khác; người mới bấm nhận mới đổi người chịu trách nhiệm.
			loi = ""
			try:
				ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "anh_giao_1": anh, "tu": ""}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("màn mở lúc máy ở Kho, giờ đã có người giữ: chặn", "vừa đổi" in loi)
			r = ts.ban_giao(may=m["name"], du_lieu=frappe.as_json({"nhan_vien": nv2, "mon_kem": "Sạc\n2 pin", "anh_giao_1": anh, "tu": ma1}))
			ma2 = r["cho"]["ma"]
			frappe.set_user(u2)
			ts.nhan(ma=ma2, dong_y=1)
			frappe.set_user(goc)
			la("chuyển xong: dòng cũ Đã chuyển, dòng mới Đang giữ", (frappe.db.get_value(ts.DT, ma1, "trang_thai"), frappe.db.get_value(ts.DT, ma2, "trang_thai")),
				(ts.CHUYEN, ts.GIU))
			cua = ts.cua_nhan_vien(nv2)
			la("hồ sơ người mới: đang giữ, tổng giá trị", ([x["ma"] for x in cua["dang_giu"]], cua["tong_gia_tri"]), ([ma2], 38000000.0))
			la("hồ sơ người cũ: không còn giữ", ts.cua_nhan_vien(nv1)["dang_giu"], [])
			la("phiếu nghỉ việc đọc tài sản còn giữ", [x["ma"] for x in ts.con_giu_theo_nv([nv1, nv2]).get(nv2, [])], [ma2])
			la("sổ máy hiện người giữ", ts.dang_mo_theo_may([m["name"]])[m["name"]]["nhan_vien"], nv2)
			loi = ""
			try:
				ts.thu_ve(may=m["name"], du_lieu=frappe.as_json({"ma": ma1, "mon_co": ["2 pin"], "anh_tra": anh}))
			except frappe.ValidationError as e:
				loi = str(e)
			dung("Codex #846: màn Thu về mở lúc người cũ giữ thì không ghi vào người mới", "vừa đổi" in loi and
				frappe.db.get_value(ts.DT, ma2, "trang_thai") == ts.GIU)
			ts.thu_ve(may=m["name"], du_lieu=frappe.as_json({"ma": ma2, "mon_co": ["2 pin"], "anh_tra": anh}))
			d2 = frappe.db.get_value(ts.DT, ma2, ["trang_thai", "mon_thieu"], as_dict=True)
			la("thu về thiếu sạc: Trả thiếu", (d2.trang_thai, ts.doc_ds(d2.mon_thieu)), (ts.THIEU, ["Sạc"]))
			la("Kế toán, giám đốc có việc xử lý món thiếu", [x["ma"] for x in ts.viec(goc, {"Accounts Manager"}) if x["ma"] == ma2], [ma2])
			ts.xu_ly_thieu(ma=ma2, ghi_chu="Đã tìm thấy sạc, Kho nhận lại")
			la("xử lý xong hết việc", [x["ma"] for x in ts.viec(goc, {"Accounts Manager"}) if x["ma"] == ma2], [])
			la("máy về Kho", ts.dang_mo_theo_may([m["name"]]), {})
			bi_chan = False
			try:
				frappe.delete_doc(ts.DT, ma2, ignore_permissions=True)
			except frappe.ValidationError:
				bi_chan = True
			dung("Codex #846: không xoá được dòng bàn giao trên Desk", bi_chan and frappe.db.exists(ts.DT, ma2))
	finally:
		frappe.set_user(goc)
	moi = [x for x in frappe.get_all(ts.DT, pluck="name", limit_page_length=0) if x not in (ma1, ma2)]
	la("dòng bàn giao thật giữ nguyên", sorted(moi), that)
