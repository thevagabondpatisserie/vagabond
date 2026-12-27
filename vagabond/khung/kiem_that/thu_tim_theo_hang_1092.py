# -*- coding: utf-8 -*-
"""v1092 chạy THẬT: gõ tên hãng ra món ở cửa tìm của app và ô chọn mã hàng của ERPNext.

Tầng khung không trả lời được: ô Thương hiệu có thật trên Item, hàm gốc ERPNext nhận cách
hỏi lại bằng mã, bộ lọc của ô chọn còn áp. Mã, hãng dựng riêng bằng chữ ngẫu nhiên.

Ô Thương hiệu tạo tay trên site, bench cài mới không có. Tạo ô trong ca là lệnh đổi bảng, làm mất
điểm lưu, nên khi thiếu thì ca đọc hãng ở một ô chữ có sẵn của ERPNext, cùng kiểu dữ liệu.
"""

import unittest.mock as um

import frappe

from vagabond import tim_kiem as K, tim_mon as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_kho_quyen_585 import _ghi
from vagabond.khung.kiem_that.thu_tim_mon_1014 import BOM_Q, CHUNG_Q, _mon, _tim


def _mon_hang(ten, hang, **k):
	d = _mon(ten, **k)
	frappe.db.set_value("Item", d.name, K.O_HANG, hang, update_modified=False)
	return d


@ca("v1092 gõ tên hãng ra món ở app và ô chọn ERPNext, mã chung ra theo hãng của mã đã gom, bộ lọc vẫn áp")
def _tim_theo_hang_1092():
	o = K.O_HANG if frappe.db.has_column("Item", K.O_HANG) else "default_manufacturer_part_no"
	dung("ô ghi hãng có thật", frappe.db.has_column("Item", o))
	with um.patch.object(K, "O_HANG", o):
		_chay()


def _chay():
	x = "zq" + "".join(c for c in frappe.generate_hash(length=24) if c.isalpha())[:8]
	h1, h2 = "Hãng%sa" % x, "Hãng%sb" % x
	chung = _mon_hang("Kem %s béo" % x, hang=h1)
	con = _mon_hang("Kem %s béo hộp lớn" % x, hang=h2, vgb_ma_chung=chung.name)
	an = _mon_hang("Kem %s không dùng sản xuất" % x, hang=h1, include_item_in_manufacturing=0)
	frappe.local.vgb_hang_cua_mon = None
	T.gan_vao_erpnext()
	loc = {"include_item_in_manufacturing": 1, "is_fixed_asset": 0}

	def app(q):
		return sorted(r["name"] for r in K.tim("Item", q, cot='["name", "item_name"]', filters='{"disabled": 0}'))
	la("app: hãng", app(h1), sorted([chung.name, an.name]))
	la("app: hãng của mã đã gom", app(h2), sorted([chung.name, con.name]))
	la("app: tên kèm hãng", app("kem %s %s" % (x, h2)), sorted([chung.name, con.name]))
	la("công thức: bộ lọc vẫn áp", _tim(h1, BOM_Q, loc), [chung.name])
	la("chung: hãng của mã đã gom", _tim(h2, CHUNG_Q), sorted([chung.name, con.name]))
	la("chung: bộ lọc nhóm không có", _tim(h2, CHUNG_Q, {"item_group": "zz khong co"}), [])
	dung("bảng hãng cho app", h2 in K.hang_theo_ma().get(chung.name, ""))
	frappe.local.vgb_hang_cua_mon = None


@ca("v1092 người bị giới hạn theo từng mã hàng: bảng hãng và ô tìm không lộ mã ngoài quyền")
def _quyen_1092():
	o = K.O_HANG if frappe.db.has_column("Item", K.O_HANG) else "default_manufacturer_part_no"
	with um.patch.object(K, "O_HANG", o):
		x = "zq" + "".join(c for c in frappe.generate_hash(length=24) if c.isalpha())[:8]
		duoc, cam = _mon_hang("Bột %s được xem" % x, hang="Hãng" + x), _mon_hang("Bột %s ngoài quyền" % x, hang="Hãng" + x)
		u = _ghi(frappe.get_doc({"doctype": "User", "email": "kt1092-%s@example.test" % frappe.generate_hash(length=8),
			"first_name": "Kiểm quyền 1092", "enabled": 1, "send_welcome_email": 0, "roles": [{"role": "Stock User"}]}))
		_ghi(frappe.get_doc({"doctype": "User Permission", "user": u.name, "allow": "Item",
			"for_value": duoc.name, "apply_to_all_doctypes": 1}))
		frappe.local.vgb_hang_cua_mon = None
		la("quản trị thấy cả hai", {duoc.name, cam.name} <= set(K.hang_theo_ma()), True)
		frappe.set_user(u.name)
		try:
			la("bảng hãng", sorted(K.hang_theo_ma()), [duoc.name])
			la("ô tìm app", [r["name"] for r in K.tim("Item", "Hãng" + x, cot='["name", "item_name"]')], [duoc.name])
			la("ô chọn ERPNext", _tim("Hãng" + x, CHUNG_Q), [duoc.name])
		finally:
			frappe.set_user("Administrator")
			frappe.local.vgb_hang_cua_mon = None


@ca("v1098 tên hàng trên hoá đơn đã mua và trong bảng nối tên hàng ra món dù không ai khai hãng; huỷ hoá đơn thì thôi nhớ")
def _nho_da_mua_1098():
	from vagabond.khung.kiem_that import thu_ten_hang_ncc_991 as M

	def chu():
		return "zq" + "".join(c for c in frappe.generate_hash(length=24) if c.isalpha())[:8]
	h1, h2, h3 = chu(), chu(), chu()

	def tim(q):
		frappe.cache().delete_value(K.KHOA_DA_MUA)
		frappe.local.vgb_hang_cua_mon = None
		return [r["name"] for r in K.tim("Item", q, cot='["name", "item_name"]', filters='{"disabled": 0}')]
	try:
		with um.patch.object(M, "X", "Kem thử hiệu %s 1L" % h1), um.patch.object(M, "Y", "Kem thử hiệu %s 500ml" % h2):
			w = M._the_gioi(False)
		la("hãng trên hoá đơn", tim(h1), [w.mon])
		la("tên kèm hãng", tim("kem " + h2), [w.mon])
		la("tên lạ", tim(h3), [])
		ax = frappe.get_doc({"doctype": "MInvoice NCC Map", "supplier_mst": "0000001098", "ten_ncc": "Kem hiệu " + h3, "item_code": w.mon})
		ax.flags.ignore_mandatory = ax.flags.ignore_permissions = True
		_ghi(ax)
		la("hãng trong bảng nối tên hàng", tim(h3), [w.mon])
		la("ô chọn ERPNext", _tim(h1, CHUNG_Q), [w.mon])
		hd, dong = frappe.db.get_value("Purchase Invoice Item", {"item_code": w.mon, "ten_hang_ncc": ["like", "%" + h1 + "%"]}, ["parent", "name"])
		if frappe.db.has_column("Purchase Invoice Item", "vgb_mon_may_doan"):
			frappe.db.set_value("Purchase Invoice Item", dong, "vgb_mon_may_doan", w.mon, update_modified=False)
			la("dòng máy đoán chưa chốt", tim(h1), [])
			frappe.db.set_value("Purchase Invoice Item", dong, "vgb_mon_may_doan", "", update_modified=False)
			la("chốt rồi thì nhớ lại", tim(h1), [w.mon])
		frappe.get_doc("Purchase Invoice", hd).cancel()
		la("hoá đơn đã huỷ", tim(h1), [])
	finally:
		frappe.cache().delete_value(K.KHOA_DA_MUA)
		frappe.local.vgb_hang_cua_mon = None
