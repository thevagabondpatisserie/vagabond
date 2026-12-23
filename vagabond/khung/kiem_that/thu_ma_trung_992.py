# -*- coding: utf-8 -*-
"""v992 chạy THẬT: chặn tạo mã hàng trùng ở mọi cửa của ERPNext.

Khung không trả lời được: hook validate có chạy khi lưu Item như trên Desk không, câu đọc
khoá có chạy được trên MariaDB không, máy có cấp số không trùng mã người khác vừa tạo tay
không. Tên hàng ngẫu nhiên, dữ liệu giả, tự lùi về điểm lưu.
"""

import uuid

import frappe

from vagabond import danh_muc, de_xuat_cong_thuc, ma_trung
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang


def _nhom(ten):
	if not frappe.db.exists("Item Group", ten):
		g = frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "is_group": 0,
			"parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")})
		g.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Item Group", g.name))
	if frappe.db.get_value("Item Group", ten, "is_group"):
		return frappe.db.get_value("Item Group", {"parent_item_group": ten, "is_group": 0}, "name")
	return ten


def _mon(ten, nhom, ma=None, **k):
	d = frappe.get_doc({"doctype": "Item", "item_code": ma or "KT992-" + uuid.uuid4().hex[:10], "item_name": ten,
		"item_group": nhom, "stock_uom": "Nos", "is_stock_item": 0, **k})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", d.name))
	return d


def _loi(ham):
	try:
		ham()
	except frappe.ValidationError as e:
		return str(e)
	return ""


@ca("v992 thật: lưu Item như trên Desk, trùng tên bị chặn, cùng loại phải có lý do; mã cũ sửa bình thường")
def _desk():
	chu = "Kem thử %s" % uuid.uuid4().hex[:8]
	nl = _nhom("Nguyên vật liệu Thô")
	a = _mon(chu + ", Hãng X", nl)
	cau = _loi(lambda: _mon(chu + ", Hãng Y", nl))
	dung("cùng loại: " + cau, a.name in cau and "Vì sao cần mã riêng" in cau)
	b = _mon(chu + ", Hãng Y", nl, **{ma_trung.O_LY_DO: "Khác dị ứng"})
	la("ô lý do lưu được", frappe.db.get_value("Item", b.name, ma_trung.O_LY_DO), "Khác dị ứng")
	cau = _loi(lambda: _mon((chu + " hãng x").upper(), _nhom_hang()))
	dung("trùng tên khác hoa thường, dấu phẩy, khác nhóm: " + cau, a.name in cau and "đúng tên này" in cau)
	dung("lý do ngoài danh sách", _loi(lambda: _mon(chu + ", Hãng Z", nl, **{ma_trung.O_LY_DO: "Khác hãng"})) != "")

	# Mã trùng có từ trước (dựng thẳng vào bảng, như dữ liệu cũ): sửa ô khác vẫn lưu.
	frappe.db.set_value("Item", b.name, "item_name", chu + ", Hãng X", update_modified=False)
	b = frappe.get_doc("Item", b.name)
	b.description = "sửa mô tả"
	la("sửa mã cũ", _loi(lambda: b.save(ignore_permissions=True)), "")
	b.reload()
	b.disabled = 1
	la("khoá mã cũ", _loi(lambda: b.save(ignore_permissions=True)), "")
	b.reload()
	b.disabled = 0
	dung("bật lại thành trùng", a.name in _loi(lambda: b.save(ignore_permissions=True)))
	dung("có chỉ mục để không khoá cả bảng", frappe.db.has_index("tabItem", "vgb_modified"))
	la("còn khoá", frappe.db.get_value("Item", b.name, "disabled"), 1)


@ca("v992 thật: hai đường cấp mã chung một bộ đếm, không giẫm mã người dùng vừa tạo tay")
def _bo_dem():
	tt = "KT" + "".join(chr(65 + int(c, 16)) for c in uuid.uuid4().hex[:4])
	nhom = _nhom_hang()
	_mon("Mã tay %s" % tt, nhom, tt + "00041")
	la("màn Danh mục", danh_muc._ma_moi(tt), tt + "00042")
	_mon("Mã tay hai %s" % tt, nhom, tt + "00043")
	import unittest.mock as um
	with um.patch.object(danh_muc, "_tien_to_khai", lambda n: tt):
		la("tiền tố lấy ở Mã master", danh_muc.tien_to_nhom(nhom), tt)
		ma = de_xuat_cong_thuc._tao_ma(nhom, "BTP thử %s" % tt, "", "Nos", False, None)
	nen._DA_TAO.append(("Item", ma))
	la("phiếu công thức", ma, tt + "00044")
