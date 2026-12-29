# -*- coding: utf-8 -*-
"""v1015, sửa v1183, chạy THẬT: bao bì của công thức thành phẩm trừ ở kho nào (QT-41).

Câu tầng khung không trả lời được: hook before_validate đổi kho dòng bao bì có được
ERPNext giữ tới lúc ghi sổ kho không, sổ kho có trừ đúng kho nhận bánh và KHÔNG trừ kho
bếp không, và nguyên liệu thường vẫn trừ kho bếp.

Mọi mã, kho dựng riêng trong ca, dữ liệu giả, tự lùi về điểm lưu. Kho bếp dùng kho lá
Pastry của ca thu_kho_dich_512 (site trắng thì dựng tạm).
"""

import frappe
from frappe.utils import add_days, flt, nowdate, nowtime

from vagabond import bao_bi_sx
from vagabond import kho_san_xuat as ksx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, cong_ty, la
from vagabond.khung.kiem_that.thu_kho_dich_512 import _kho_bep, _nhap, _sle_kho
from vagabond.khung.kiem_that.thu_ma_cap_so import _nhom_hang, _uom


def _luu(doc):
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((doc.doctype, doc.name))
	return doc


def _nhom_bao_bi():
	if not frappe.db.exists("Item Group", "Bao bì"):
		goc = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
		_luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Bao bì", "parent_item_group": goc, "is_group": 1}))
	return _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Bao bì thử " + chu_thu(),
		"parent_item_group": "Bao bì", "is_group": 0})).name


def _mon(ten, nhom):
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": "KTBB" + chu_thu(6).upper(), "item_name": ten,
		"item_group": nhom, "stock_uom": _uom(), "is_stock_item": 1,
		"vgb_ly_do_ma_rieng": "Loại hàng khác hẳn"})).name


@ca("v1015 phiếu hoàn tất bánh nhập kho Sales: bếp không đủ hộp thì trừ ở kho Sales, nguyên liệu trừ kho bếp, kho bếp không mất hộp")
def _bao_bi_1015():
	cty = cong_ty()
	bep = _kho_bep(cty, "pastry", ksx.NGUYEN_LIEU)
	sales = _luu(frappe.get_doc({"doctype": "Warehouse", "warehouse_name": "Kho Sales thử " + chu_thu(), "company": cty})).name
	nhom_nl = _nhom_hang()
	nvl = _mon("Bột thử " + chu_thu(), nhom_nl)
	hop = _mon("Hộp bánh thử " + chu_thu(), _nhom_bao_bi())
	tp = _mon("Bánh thử " + chu_thu(), nhom_nl)
	_nhap(nvl, bep, 10, cty)
	_nhap(hop, sales, 5, cty)
	_nhap(hop, bep, 1, cty)

	se = frappe.new_doc("Stock Entry")
	se.company, se.purpose, se.stock_entry_type = cty, "Manufacture", "Manufacture"
	se.set_posting_time, se.posting_date, se.posting_time = 1, nowdate(), nowtime()
	se.append("items", {"item_code": nvl, "qty": 2, "s_warehouse": bep})
	se.append("items", {"item_code": hop, "qty": 3, "s_warehouse": bep})
	se.append("items", {"item_code": tp, "qty": 1, "t_warehouse": sales, "is_finished_item": 1, "basic_rate": 5000})
	_luu(se)
	se.submit()

	la("hộp trừ ở kho Sales", _sle_kho(se.name, hop), [(sales, -3.0)])
	la("nguyên liệu trừ kho bếp", _sle_kho(se.name, nvl), [(bep, -2.0)])
	la("kho bếp còn nguyên 1 hộp", flt(frappe.db.get_value("Bin", {"item_code": hop, "warehouse": bep}, "actual_qty")), 1.0)


def _hang_bep(cty):
	from vagabond.de_xuat_cong_thuc import NHOM_NL_CONG_THUC
	from vagabond.khung.kiem_that.thu_cong_thuc_hop_1073 import _nhom

	bep = _kho_bep(cty, "pastry", ksx.NGUYEN_LIEU)
	sales = _luu(frappe.get_doc({"doctype": "Warehouse", "warehouse_name": "Kho Sales thử " + chu_thu(), "company": cty})).name
	nl = _nhom(NHOM_NL_CONG_THUC[0])
	return bep, sales, _mon("Bột thử " + chu_thu(), nl), _mon("Đế thử " + chu_thu(), _nhom_bao_bi()), \
		_mon("Hộp thử " + chu_thu(), _nhom_bao_bi()), _nhom_hang()


def _lenh(cty, bep, sales, tp, dong, sl):
	bom = frappe.get_doc({"doctype": "BOM", "item": tp, "quantity": 1, "company": cty, "with_operations": 0,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": m, "qty": q} for m, q in dong]})
	_luu(bom)
	bom.submit()
	wo = frappe.new_doc("Work Order")
	wo.update({"production_item": tp, "bom_no": bom.name, "qty": sl, "company": cty, "source_warehouse": bep,
		"fg_warehouse": sales, "wip_warehouse": bep, "skip_transfer": 1, "use_multi_level_bom": 1,
		"planned_start_date": frappe.utils.now_datetime()})
	wo.get_items_and_operations_from_bom()
	_luu(wo)
	wo.submit()
	return wo


@ca("v1183 lệnh thật: đế ở kho bếp, hộp ở kho Sales, một phiếu trừ đúng hai kho; lệnh cũ mang kho Sales vẫn trừ đế ở bếp; sổ cái khớp sổ kho")
def _de_o_bep():
	cty = cong_ty()
	bep, sales, bot, de, hop, nhom = _hang_bep(cty)
	tp = _mon("Bánh thử " + chu_thu(), nhom)
	for ma, sl, kho in ((bot, 100, bep), (de, 20, bep), (hop, 20, sales)):
		_nhap(ma, kho, sl, cty)
	wo = _lenh(cty, bep, sales, tp, [(bot, 2), (de, 1), (hop, 1)], 4)
	la("lệnh dự kiến đúng kho", {x.item_code: x.source_warehouse for x in wo.required_items}, {bot: bep, de: bep, hop: sales})
	# Lệnh mở trước bản này: dòng đế đang mang kho Sales.
	frappe.db.set_value("Work Order Item", {"parent": wo.name, "item_code": de}, "source_warehouse", sales)
	se = frappe.get_doc(bao_bi_sx.phieu_tu_lenh(wo.name, 4))
	_luu(se)
	la("đế về kho bếp", [d.s_warehouse for d in se.items if d.item_code == de], [bep])
	se.save(ignore_permissions=True)
	la("lưu lần hai không kéo đi", [d.s_warehouse for d in se.items if d.item_code == de], [bep])
	se.submit()
	la("sổ kho", [_sle_kho(se.name, m) for m in (bot, de, hop)], [[(bep, -8.0)], [(bep, -4.0)], [(sales, -4.0)]])
	gt = frappe.db.sql("""select warehouse, sum(stock_value_difference) from `tabStock Ledger Entry`
		where voucher_no=%s and is_cancelled=0 group by warehouse""", se.name)
	la("tổng xuất bằng tổng nhập", flt(sum(flt(x[1]) for x in gt), 2), 0.0)
	if frappe.db.get_value("Company", cty, "enable_perpetual_inventory"):
		from erpnext.stock import get_warehouse_account_map
		tk, mong, co = get_warehouse_account_map(cty), {}, {}
		for kho, v in gt:
			a = tk[kho]["account"]
			mong[a] = flt(mong.get(a, 0) + flt(v), 2)
		for g in frappe.get_all("GL Entry", filters={"voucher_no": se.name, "is_cancelled": 0}, fields=["account", "debit", "credit"]):
			co[g.account] = flt(co.get(g.account, 0) + g.debit - g.credit, 2)
		la("sổ cái khớp sổ kho", {a: v for a, v in co.items() if v}, {a: v for a, v in mong.items() if v})


@ca("v1183 hoàn tất nhóm hai lệnh thật, bếp có 5 đế, Sales có 10, mỗi lệnh cần 4: kho đọc trước khi ghi đúng bằng kho từng phiếu trừ")
def _nhom_hai_lenh():
	cty = cong_ty()
	bep, sales, bot, de, hop, nhom = _hang_bep(cty)
	tp = _mon("Bánh thử " + chu_thu(), nhom)
	for ma, sl, kho in ((bot, 100, bep), (de, 5, bep), (de, 10, sales)):
		_nhap(ma, kho, sl, cty)
	hai = [_lenh(cty, bep, sales, tp, [(bot, 2), (de, 1)], 4) for i in range(2)]
	doc = bao_bi_sx.doc_lenh_nhom([{"ten": w.name, "so": 4} for w in hai])
	du_kien = [next(x["source_warehouse"] for x in d["required_items"] if x["item_code"] == de) for d in doc]
	la("dự kiến", du_kien, [bep, sales])
	la("chỉ đọc, không lưu", [frappe.db.get_value("Work Order Item", {"parent": w.name, "item_code": de}, "source_warehouse") for w in hai], [bep, bep])
	so = []
	for w in hai:
		se = frappe.get_doc(bao_bi_sx.phieu_tu_lenh(w.name, 4))
		_luu(se)
		se.submit()
		so.append(_sle_kho(se.name, de))
	la("sổ kho", so, [[(bep, -4.0)], [(sales, -4.0)]])


@ca("v1183 phiếu thật ghi lùi: tồn xét tại giờ của phiếu, đế về bếp sau giờ đó không tính là có")
def _lui_ngay():
	cty = cong_ty()
	bep, sales, bot, de, hop, nhom = _hang_bep(cty)
	_nhap(de, bep, 5, cty)
	hom_qua = add_days(nowdate(), -1)
	luc = {"posting_date": hom_qua, "posting_time": "10:00:00"}
	la("giờ hiện tại thấy 5", bao_bi_sx._doc_ton({de}, {bep, sales})(de, bep), 5.0)
	la("hôm qua chưa có", bao_bi_sx._doc_ton({de}, {bep, sales}, luc)(de, bep), 0.0)
	d = frappe._dict(docstatus=0, purpose="Manufacture", set_posting_time=1, items=[
		frappe._dict(item_code=de, qty=1, conversion_factor=1, s_warehouse=bep),
		frappe._dict(item_code=bot, qty=1, t_warehouse=sales, is_finished_item=1)], **luc)
	bao_bi_sx._dat_kho_phieu(d)
	la("cả hai kho đều trống ở giờ đó: kho nhận bánh", d["items"][0].s_warehouse, sales)


@ca("v1183 phiếu thật bị xoá dòng hộp vẫn ghi sổ được, máy nhận ra đúng hộp thiếu")
def _xoa_dong():
	cty = cong_ty()
	bep, sales, bot, de, hop, nhom = _hang_bep(cty)
	tp = _mon("Bánh thử " + chu_thu(), nhom)
	_nhap(bot, bep, 100, cty)
	_nhap(de, bep, 20, cty)
	wo = _lenh(cty, bep, sales, tp, [(bot, 2), (de, 1), (hop, 1)], 2)
	se = frappe.get_doc(bao_bi_sx.phieu_tu_lenh(wo.name, 2))
	se.set("items", [d for d in se.items if d.item_code != hop])
	_luu(se)
	se.submit()
	la("ghi sổ được", se.docstatus, 1)
	la("đúng món thiếu", bao_bi_sx._thieu_cua_phieu(wo.name, se.items), [hop])
