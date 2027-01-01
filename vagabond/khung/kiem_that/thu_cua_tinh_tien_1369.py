# -*- coding: utf-8 -*-
"""v1369 bench: cửa màn Tính tiền chạy trên tài khoản, vai, lượt chấm THẬT của ca.

Cổng chặn nên chốt cả hai chiều: người không được phép thì bill, ca quầy KHÔNG đổi; người được phép thì vẫn làm được.
Không có đường ghi sổ mới. Tài khoản, lượt chấm, ca quầy, bill đều do ca tạo."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, now_datetime, nowdate

from vagabond import ban_hang, ca_quay
from vagabond import cua_tinh_tien as C
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don


def _nguoi(*vai):
	u = frappe.get_doc({"doctype": "User", "email": "kt1369-%s@example.test" % frappe.generate_hash(length=10), "first_name": "Ca kiểm quầy",
		"enabled": 1, "send_welcome_email": 0, "roles": [{"role": v} for v in vai]})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	return u.name


def _cham(user, loai, luc):
	d = frappe.get_doc({"doctype": C.DT_LUOT, "name": "KT1369-" + frappe.generate_hash(length=10), "luc": luc, "nguoi_dung": user,
		"nhan_vien": "KT1369", "loai": loai})
	d.db_insert()
	nen._DA_TAO.append((C.DT_LUOT, d.name))


class _la_nguoi:
	"""Đứng vai một tài khoản với bộ phận và giờ mở phiên cho trước."""

	def __init__(self, user, bo_phan="", mo=None):
		self.user, self.bo_phan, self.mo = user, bo_phan, mo

	def __enter__(self):
		self.truoc = frappe.session.user
		frappe.set_user(self.user)
		self.p = [patch.object(C, "_bo_phan", lambda u: self.bo_phan), patch.object(C, "_mo_phien", lambda: self.mo)]
		for p in self.p:
			p.start()

	def __exit__(self, *a):
		for p in self.p:
			p.stop()
		frappe.set_user(self.truoc)


def _chan(ham, cau):
	try:
		ham()
	except frappe.PermissionError as e:
		la("đúng câu từ chối", str(e), cau)
	else:
		dung("phải bị chặn", False)


@ca("v1369 bench: Sales không mở ca, không lưu, sửa, huỷ được bill quầy; thu ngân làm được; điểm không quầy giữ cửa cũ")
def _vai():
	diem = "KT1369" + frappe.generate_hash(length=6).upper()
	sales, kt = _nguoi("Sales User"), _nguoi("Accounts User")
	hd = _hoa_don(False)
	hd.db_set({"vgb_quay": diem, "vgb_ghi_chu": "gốc"})
	with _la_nguoi(sales, "Sales - TV"):
		_chan(lambda: ca_quay.mo_ca(diem, 0), C.CAU_QUYEN)
		for ham in (ban_hang.pos_luu_don, ban_hang.pos_sua_don, ban_hang.pos_xoa, ban_hang.pos_chot):
			_chan(lambda ham=ham: ham(hd.name), C.CAU_QUYEN)
		_chan(lambda: ban_hang.pos_ds_bill(diem), C.CAU_QUYEN)
		la("điểm không có quầy", C.hoi("SALES")["duoc"], 1)
		la("quầy", (C.hoi(diem)["duoc"], C.hoi(diem)["xem"]), (0, 0))
	la("không ca nào được mở", frappe.db.count(ca_quay.CA, {"quay": diem}), 0)
	la("bill giữ nguyên", tuple(frappe.db.get_value("Sales Invoice", hd.name, ["docstatus", "vgb_quay", "vgb_ghi_chu"])), (0, diem, "gốc"))
	with _la_nguoi(kt, "Kế toán - TV"):
		_chan(lambda: C.kiem(diem, nowdate()), C.CAU_QUYEN)
		C.kiem(diem, add_days(nowdate(), -1))
		C.kiem(diem, doi_soat=True)
		la("kế toán chỉ xem", (C.hoi(diem)["duoc"], C.hoi(diem)["xem"]), (0, 1))
	with _la_nguoi(sales, "Thu ngân - TV"):
		ma = ca_quay.mo_ca(diem, 0)["ma"]
		nen._DA_TAO.append((ca_quay.CA, ma))
	la("thu ngân mở được ca, đúng tên người", frappe.db.get_value(ca_quay.CA, ma, ["quay", "nguoi_mo"]), (diem, sales))


@ca("v1369 bench: chấm Ra ca thì phiên cũ hết quyền tính tiền, đăng nhập lại dùng được, Vào ca lại thì phiên cũ dùng tiếp")
def _ra_ca():
	diem = "KT1369" + frappe.generate_hash(length=6).upper()
	u, bay = _nguoi("Sales User"), now_datetime()
	sang, chieu = add_to_date(bay, hours=-7), add_to_date(bay, minutes=-10)
	def xem(mo):
		with _la_nguoi(u, "Thu ngân - TV", mo):
			return C.hoi(diem)["het_ca"]
	la("chưa chấm lần nào", xem(sang), 0)
	_cham(u, "Vào ca", sang)
	la("đang trong ca", xem(sang), 0)
	_cham(u, "Ra ca", chieu)
	la("phiên sáng hết quyền, phiên mới dùng được", (xem(sang), xem(None), xem(bay)), (1, 1, 0))
	with _la_nguoi(u, "Thu ngân - TV", sang):
		_chan(lambda: ca_quay.mo_ca(diem, 0), C.CAU_HET_CA)
	la("không ca nào được mở", frappe.db.count(ca_quay.CA, {"quay": diem}), 0)
	_cham(u, "Vào lại", add_to_date(bay, minutes=-2))
	la("vào lại", xem(sang), 0)
