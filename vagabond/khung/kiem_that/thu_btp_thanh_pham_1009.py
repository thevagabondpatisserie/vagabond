# -*- coding: utf-8 -*-
"""v1009 chạy THẬT: hook chặn Kho tổng 307 cho thành phẩm và bản vá bếp, kho, tắt mã BTP.

Câu tầng khung không trả lời được: dòng Item Default của Item thật có đi qua hook đúng như
bản giả không (get_doc_before_save, bảng con), câu SQL đọc lệnh sản xuất, hoá đơn, công thức
của bản vá có chạy trên ERPNext thật không, và execute() có giữ mã còn dùng không.

Mọi mã, kho trong ca dựng riêng, dữ liệu giả, tự lùi về điểm lưu. Kho tổng 307 thay bằng
một kho riêng của ca. execute() đọc dữ liệu chỉ cho các mã của ca, danh sách tắt là mã của
ca, và KHÔNG gọi bep_phu_trach.dung() (ô Bếp phụ trách là metadata dùng chung, Codex #773).
"""

import random
from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu


def _ma(tien_to):
	for _ in range(50):
		ma = "%s%05d" % (tien_to, random.randint(90000, 99999))
		# Tên món chỉ mang 5 số cuối: hai tiền tố khác nhau trùng số thì trùng tên, mà v1007 chặn tên trùng.
		if not frappe.db.exists("Item", ma) and not frappe.db.exists("Item", {"item_name": "Món thử 1009 " + ma[-5:]}):
			return ma
	raise AssertionError("không tìm được mã trống cho ca")


def _mon(ma, ct, kho, **k):
	d = {"doctype": "Item", "item_code": ma, "item_name": "Món thử 1009 " + ma[-5:], "item_group": _nhom_hang(),
		"stock_uom": "Nos", "is_stock_item": 1,
		"item_defaults": [{"company": ct, "default_warehouse": kho}] if kho else []}
	d.update(k)
	return frappe.get_doc(d)


def _kho(m, ct):
	return frappe.db.get_value("Item Default", {"parent": m, "parenttype": "Item", "company": ct}, "default_warehouse")


@ca("v1009 lưu thành phẩm: tạo mới hay đổi sang Kho tổng 307 thì chặn; mã cũ còn 307 lưu việc khác được; hàng mua BAPK không chặn")
def _hook_1009():
	from vagabond import ten_btp as B

	ct = cong_ty()
	k307, k_khac = (_kho_rieng(ct, "1009-" + n)[0] for n in ("GOC", "TP"))
	with patch.object(B, "KHO_GOC", k307):
		try:
			_luu(_mon(_ma("BAWC"), ct, k307))
			dung("tạo thành phẩm kho 307 phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("câu chặn chỉ kho thành phẩm", "kho thành phẩm" in str(e))
		m = khong_nem("tạo thành phẩm kho khác", lambda: _luu(_mon(_ma("BAEN"), ct, k_khac)))
		doc = frappe.get_doc("Item", m.name)
		doc.item_defaults[0].default_warehouse = k307
		try:
			doc.save(ignore_permissions=True)
			dung("đổi sang 307 phải bị chặn", False)
		except frappe.ValidationError:
			pass
		la("kho giữ như cũ", _kho(m.name, ct), k_khac)
		# Mã cũ mang 307 từ trước (dữ liệu nhập 07/2026): sửa mô tả vẫn lưu được.
		r = frappe.db.get_value("Item Default", {"parent": m.name, "parenttype": "Item"}, "name")
		frappe.db.set_value("Item Default", r, "default_warehouse", k307, update_modified=False)
		cu = frappe.get_doc("Item", m.name)
		cu.description = "sửa mô tả thử 1009"
		khong_nem("mã cũ còn 307 lưu việc khác", lambda: cu.save(ignore_permissions=True))
		khong_nem("hàng mua BAPK giữ được kho 307", lambda: _luu(_mon(_ma("BAPK"), ct, k307)))


@ca("v1009 bản vá: tắt mã không dùng, giữ mã còn tồn; thành phẩm không làm không bán thì bỏ 307; ô người dùng chọn giữ; execute() chỉ trên mã của ca; chạy lại không đổi gì")
def _ban_va_1009():
	from vagabond import bep_phu_trach
	from vagabond import ten_btp as B
	from vagabond.patches import v1009_btp_thanh_pham as V

	ct = cong_ty()
	k307, k_rieng = (_kho_rieng(ct, "1009-" + n)[0] for n in ("GOC2", "RIENG"))
	tat_ko, tat_ton = _ma("BTPB"), None
	while not tat_ton or tat_ton == tat_ko:
		tat_ton = _ma("BTPB")
	for m in (tat_ko, tat_ton):
		khong_nem("dựng " + m, lambda m=m: _luu(_mon(m, ct, None, item_name="Mã thử 1009, cũ " + m[-5:])))
	frappe.db.sql("""insert into `tabBin` (name, item_code, warehouse, actual_qty, creation, modified)
		values (%s, %s, %s, 2, now(), now())""", (frappe.generate_hash(length=10), tat_ton, k_rieng))
	with patch.object(B, "KHO_GOC", k307):
		ba_307 = _ma("BAWC")
		ba_rieng = _ma("BAWS")
		while ba_rieng == ba_307:
			ba_rieng = _ma("BAWS")
		# Dựng với kho riêng rồi đặt 307 bằng SQL, như dữ liệu nhập 07/2026 (hook chặn đặt mới).
		for m in (ba_307, ba_rieng):
			khong_nem("dựng " + m, lambda m=m: _luu(_mon(m, ct, k_rieng)))
		r = frappe.db.get_value("Item Default", {"parent": ba_307, "parenttype": "Item"}, "name")
		frappe.db.set_value("Item Default", r, "default_warehouse", k307, update_modified=False)
	cua_ca = [tat_ko, tat_ton, ba_307, ba_rieng]
	doc_that = V.doc_du_lieu
	da_goi = []
	with patch.object(V, "KHO_GOC", k307), patch.object(V, "TAT", (tat_ko, tat_ton)), \
			patch.object(V.ap, "__defaults__", ((tat_ko, tat_ton), None, V.MOC_BANG, None)), \
			patch.object(V, "doc_du_lieu", lambda: doc_that(chi_ma=cua_ca)), \
			patch.object(bep_phu_trach, "dung", lambda: da_goi.append(1)):
		khong_nem("execute() của bản vá trên mã của ca", V.execute)
		du = doc_that(chi_ma=cua_ca)
		la("chỉ đọc thành phẩm của ca", sorted(m.name for m in du["mon"]), sorted([ba_307, ba_rieng]))
		dem2 = V.ap(du, tat=(tat_ko, tat_ton), chi_ma=set(cua_ca))
	la("execute() gọi bước thêm lựa chọn trước", da_goi, [1])
	la("mã không dùng tắt", frappe.db.get_value("Item", tat_ko, "disabled"), 1)
	la("mã còn tồn giữ", frappe.db.get_value("Item", tat_ton, "disabled"), 0)
	la("thành phẩm không làm không bán: bỏ 307", _kho(ba_307, ct), None)
	la("thành phẩm kho người dùng chọn giữ", _kho(ba_rieng, ct), k_rieng)
	la("chạy lại không đổi gì", (dem2["tat"], dem2["quay"], dem2["bep"], dem2["kho"], dem2["bo307"]), (0, 0, 0, 0, 0))
	# Codex #981: thành phẩm chưa có dòng mặc định nào, kho đề xuất từ lệnh sản xuất: bản vá thêm
	# dòng Item Default thật cho công ty của kho; mã mở và lưu lại được trên ERPNext.
	ba_trong = _ma("BACF")
	khong_nem("dựng " + ba_trong, lambda: _luu(_mon(ba_trong, ct, None)))
	frappe.db.delete("Item Default", {"parent": ba_trong, "parenttype": "Item"})
	with patch.object(V, "KHO_GOC", k307):
		dem3 = V.ap({"co_bep": False, "mon": [{"name": ba_trong, "bep": "", "kho": None}],
			"dich": {ba_trong: {k_rieng: 2}}}, tat=())
	la("thêm một dòng kho", dem3["kho"], 1)
	la("dòng mới đúng kho, công ty", _kho(ba_trong, ct), k_rieng)
	d = frappe.get_doc("Item", ba_trong)
	la("Item đọc được dòng mới", [(x.company, x.default_warehouse) for x in d.item_defaults], [(ct, k_rieng)])
	d.description = "sửa mô tả thử 1009"
	khong_nem("lưu lại mã có dòng mới", lambda: d.save(ignore_permissions=True))
