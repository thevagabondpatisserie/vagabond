# -*- coding: utf-8 -*-
"""v994 chạy THẬT: hook tên BTP khi lưu Item và bản vá áp bảng đổi tên.

Câu tầng khung không trả lời được: ERPNext có thật sự nhận tên đã dọn, dòng Item Default
máy thêm hay sửa có qua được validate của Item không, và bản vá có giữ mã còn dùng không.

Mọi mã, kho trong ca dựng riêng, dữ liệu giả, tự lùi về điểm lưu. Bản vá chạy với
`chi_ma` là các mã của ca, không đụng mã thật.
"""

import random

import frappe

from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu


def _ma():
	for _ in range(50):
		ma = "BTPB%05d" % random.randint(90000, 99999)
		if not frappe.db.exists("Item", ma):
			return ma
	raise AssertionError("không tìm được mã BTPB trống cho ca")


def _mon(ma, ten, **k):
	d = {"doctype": "Item", "item_code": ma, "item_name": ten, "item_group": _nhom_hang(),
		"stock_uom": "Nos", "is_stock_item": 1}
	d.update(k)
	return frappe.get_doc(d)


@ca("v994 lưu mã BTP trên Desk: tên tự dọn, tên hai phẩy bị chặn, sửa ô khác của mã tên cũ không bị chặn")
def _hook_994():
	ma = _ma()
	m = khong_nem("tạo BTP tên có mã, ngày, chữ bếp", lambda: _luu(_mon(ma, "%s BTP Sablé 231226 PASTRY ,đế bánh thử" % ma)))
	la("tên đã dọn trong sổ", frappe.db.get_value("Item", m.name, "item_name"), "Sablé, đế bánh thử")
	try:
		_luu(_mon(_ma(), "Sablé, đế, bánh thử"))
		dung("tên hai phẩy phải bị chặn", False)
	except frappe.ValidationError as e:
		dung("câu chặn chỉ khuôn tên", "dấu phẩy" in str(e))
	frappe.db.set_value("Item", m.name, "item_name", "Sablé, đế, bánh cũ thử", update_modified=False)
	cu = frappe.get_doc("Item", m.name)
	cu.description = "sửa mô tả thử"
	khong_nem("mã tên cũ lưu việc khác", lambda: cu.save(ignore_permissions=True))
	la("tên cũ giữ nguyên", frappe.db.get_value("Item", m.name, "item_name"), "Sablé, đế, bánh cũ thử")


@ca("v994 bản vá áp bảng: đổi tên, bếp, kho chỉ khi còn kho cũ; tắt mã không dùng, giữ mã còn tồn")
def _ban_va_994():
	from vagabond.patches import v994_ten_btp as bv

	ct = cong_ty()
	k_cu, k_moi, k_rieng = (_kho_rieng(ct, "994-" + n)[0] for n in ("CU", "MOI", "RIENG"))
	a, b, c, d = _ma(), _ma(), _ma(), _ma()
	while len({a, b, c, d}) < 4:
		d = _ma()
	for ma, kho in ((a, k_cu), (b, k_rieng), (c, k_cu), (d, k_cu)):
		khong_nem("dựng " + ma, lambda ma=ma, kho=kho: _luu(_mon(ma, "Tên cũ thử " + ma[-5:],
			item_defaults=[{"company": ct, "default_warehouse": kho}])))
	# d còn tồn: một dòng Bin giả không qua sổ kho là đủ cho phép kiểm "còn dùng".
	frappe.db.sql("""insert into `tabBin` (name, item_code, warehouse, actual_qty, creation, modified)
		values (%s, %s, %s, 2, now(), now())""", (frappe.generate_hash(length=10), d, k_cu))
	bang = {
		a: {"ten": "Choux thử, vỏ su thử", "bep": "Bếp Pastry", "kho": k_moi, "kho_cu": k_cu},
		b: {"ten": "Sablé thử, đế bánh thử", "kho": k_moi, "kho_cu": k_cu},
		c: {"ten": "Mã thừa thử, không dùng", "tat": 1},
		d: {"ten": "Mã còn tồn thử, giữ", "tat": 1},
		"BTPB0000000X": {"ten": "Không có mã này, bỏ qua"},
	}
	dem = khong_nem("chạy bản vá trên mã của ca", lambda: bv.ap_bang(bang, chi_ma=set(bang)))
	gv = lambda ma, f: frappe.db.get_value("Item", ma, f)  # noqa: E731
	kho = lambda ma: frappe.db.get_value("Item Default", {"parent": ma, "company": ct}, "default_warehouse")  # noqa: E731
	la("tên a", gv(a, "item_name"), "Choux thử, vỏ su thử")
	if frappe.get_meta("Item").has_field("custom_bep_phu_trach"):
		la("bếp a", gv(a, "custom_bep_phu_trach"), "Bếp Pastry")
	la("kho a từ kho cũ sang kho mới", kho(a), k_moi)
	la("kho b người dùng đã đổi thì giữ", kho(b), k_rieng)
	la("c tắt", gv(c, "disabled"), 1)
	la("d còn tồn thì giữ", gv(d, "disabled"), 0)
	la("đếm", (dem["tat"], dem["giu"], dem["kho"]), (1, 1, 1))
	dem2 = bv.ap_bang(bang, chi_ma=set(bang))
	la("chạy lại không đổi gì", (dem2["ten"], dem2["bep"], dem2["kho"], dem2["tat"]), (0, 0, 0, 0))
	dung("bảng thật đọc được, 376 mã", len(bv.doc_bang()) == 376)
	# Thân bản vá chạy thật như lượt cập nhật site (site thử: mã thật không có thì bỏ qua).
	khong_nem("execute() của bản vá", bv.execute)
	la("execute() không đụng mã của ca đã đúng", gv(a, "item_name"), "Choux thử, vỏ su thử")
