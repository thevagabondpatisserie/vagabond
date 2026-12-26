# -*- coding: utf-8 -*-
"""v1073 chạy THẬT: công thức hộp bánh theo mùa có bánh con (anh Việt chọn 26/12/2026).

Câu tầng khung không trả lời được: ERPNext có giữ dòng bánh con không phân rã sau insert, submit
không; lệnh sản xuất nhiều tầng có đòi đúng cái bánh không; phiếu hoàn tất có trừ bánh ở kho nhập
hộp, giữ nguyên bột ở kho bếp không; giá trị hộp có đủ tiền bánh và sổ cái có khớp sổ kho không.

Mọi mã, mùa, kho dựng riêng trong ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import bao_bi_sx, cong_thuc, hop_qua
from vagabond import kho_san_xuat as ksx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cau_loi, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_sx_1015 import _luu, _mon, _nhom_bao_bi
from vagabond.khung.kiem_that.thu_kho_dich_512 import _kho_bep, _nhap, _sle_kho
from vagabond.khung.kiem_that.thu_ma_cap_so import _uom


def _nhom(goc):
	"""Nhóm lá thử dưới nhóm gốc của luật QT-32 (site trắng thì dựng nhóm gốc)."""
	if not frappe.db.exists("Item Group", goc):
		cha = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
		_luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": goc, "parent_item_group": cha, "is_group": 1}))
	return _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Nhóm thử " + chu_thu(),
		"parent_item_group": goc, "is_group": 0})).name


def _banh(ten, nhom):
	"""Mã đầu BASS như bánh thật: ngoại lệ chỉ nhận mã thành phẩm."""
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": "BASSKT" + chu_thu(6).upper(), "item_name": ten,
		"item_group": nhom, "stock_uom": _uom(), "is_stock_item": 1, "vgb_ly_do_ma_rieng": "Loại hàng khác hẳn"})).name


def _the_gioi():
	from vagabond.de_xuat_cong_thuc import NHOM_NL_CONG_THUC

	cty = cong_ty()
	w = frappe._dict(cty=cty, bep=_kho_bep(cty, "pastry", ksx.NGUYEN_LIEU))
	w.sales = _luu(frappe.get_doc({"doctype": "Warehouse", "warehouse_name": "Kho Sales thử " + chu_thu(), "company": cty})).name
	goc = frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")
	banh = _luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": "Hộp mùa thử " + chu_thu(),
		"parent_item_group": goc, "is_group": 0})).name
	w.bot = _mon("Bột thử " + chu_thu(), _nhom(NHOM_NL_CONG_THUC[0]))
	w.tui = _mon("Hộp giấy thử " + chu_thu(), _nhom_bao_bi())
	w.b1, w.b2, w.la, w.hop = [_banh("%s thử %s" % (t, chu_thu()), banh) for t in ("Bánh một", "Bánh hai", "Bánh lạ", "Hộp mùa")]
	for ma, sl, kho in ((w.bot, 1000, w.bep), (w.tui, 20, w.sales), (w.b1, 50, w.sales), (w.b2, 50, w.sales)):
		_nhap(ma, kho, sl, cty)
	hn = nowdate()
	w.mua = _luu(frappe.get_doc({"doctype": "Vagabond Mua Vu", "ten_mua": "Mùa thử 1073 " + chu_thu(), "tinh_trang": "Dang ban",
		"tu_ngay": hn, "den_ngay": add_days(hn, 30),
		"dong": [{"ma_hang": m, "ten_banh": m} for m in (w.hop, w.b1, w.b2)],
		"dinh_muc": [{"ma_hop": w.hop, "ma_banh": w.b1, "so_luong": 2}, {"ma_hop": w.hop, "ma_banh": w.b2, "so_luong": 1}]})).name
	return w


def _bom_app(w, mon, dong, so=1):
	"""Đúng cửa của màn Công thức. Công ty mặc định đặt trong Cài đặt giả của ca, bản thật giữ nguyên."""
	that = nen._dong_that(("Global Defaults",))
	with nen.singles_rieng("Global Defaults"):
		frappe.db.set_single_value("Global Defaults", "default_company", w.cty)
		ten = cong_thuc.tao_moi(mon, so, None, json.dumps([{"ma": m, "sl": s} for m, s in dong]))["bom_nhap"]
	la("Cài đặt thật giữ nguyên", nen._dong_that(("Global Defaults",)), that)
	nen._DA_TAO.append(("BOM", ten))
	return ten


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return cau_loi(e)
	return ""


@ca("v1073 bench: công thức hộp nhận bánh đã khai Định mức, chặn bánh lạ và chặn ở món khác; màn đọc đúng số một hộp")
def _cong():
	w = _the_gioi()
	m = frappe.get_doc("Vagabond Mua Vu", w.mua)
	cu = _mon("Cây đánh trứng thử " + chu_thu(), frappe.db.get_value("Item", w.la, "item_group"))
	m.append("dong", {"ma_hang": cu, "ten_banh": cu})
	m.append("dinh_muc", {"ma_hop": w.hop, "ma_banh": cu, "so_luong": 1})
	m.save(ignore_permissions=True)
	dung("công cụ lỡ khai vào Định mức vẫn bị chặn", bool(_nem(lambda: _bom_app(w, w.hop, [(w.b1, 2), (cu, 1)]))))
	la("bánh trong hộp cho màn", [(x["ma"], x["sl"]) for x in cong_thuc.banh_trong_hop(w.hop)], [(w.b1, 2.0), (w.b2, 1.0)])
	la("món thường", cong_thuc.banh_trong_hop(w.b1), [])
	dung("bánh chưa khai bị chặn, chỉ chỗ khai", "Định mức" in _nem(lambda: _bom_app(w, w.hop, [(w.b1, 2), (w.la, 1)])))
	dung("món khác không nhận bánh con", bool(_nem(lambda: _bom_app(w, w.la, [(w.b1, 2)]))))
	ten = _bom_app(w, w.hop, [(w.b1, 2), (w.b2, 1), (w.tui, 1)])
	la("đã lưu nháp đủ dòng", frappe.db.count("BOM Item", {"parent": ten}), 3)
	dung("sửa nháp thêm bánh lạ vẫn bị chặn", bool(_nem(lambda: cong_thuc.sua_nhap(ten, 1, json.dumps(
		[{"ma": w.b1, "sl": 2}, {"ma": w.la, "sl": 1}])))))


@ca("v1073 bench: đóng hộp trừ đúng bánh con ở kho nhập hộp, không trừ lại bột; giá hộp đủ tiền bánh; sổ cái khớp sổ kho")
def _dong_hop():
	w = _the_gioi()
	con = frappe.get_doc("BOM", _bom_app(w, w.b1, [(w.bot, 10)]))
	con.submit()
	hop = frappe.get_doc("BOM", _bom_app(w, w.hop, [(w.b1, 2), (w.b2, 1), (w.tui, 1)]))
	hop.submit()
	d = {x.item_code: x for x in frappe.get_doc("BOM", hop.name).items}
	la("bánh có công thức riêng vẫn không phân rã", (d[w.b1].do_not_explode, d[w.b1].bom_no or ""), (1, ""))
	dung("bảng phân rã không có bột", not frappe.db.exists("BOM Explosion Item", {"parent": hop.name, "item_code": w.bot}))

	wo = frappe.new_doc("Work Order")
	wo.update({"production_item": w.hop, "bom_no": hop.name, "qty": 3, "company": w.cty, "source_warehouse": w.bep,
		"fg_warehouse": w.sales, "wip_warehouse": w.bep, "skip_transfer": 1, "use_multi_level_bom": 1,
		"planned_start_date": frappe.utils.now_datetime()})
	wo.set_work_order_operations()
	wo.get_items_and_operations_from_bom()
	_luu(wo)
	wo.submit()
	la("lệnh đòi bánh, túi ở kho nhập hộp", sorted((x.item_code, x.required_qty, x.source_warehouse) for x in wo.required_items),
		sorted([(w.b1, 6.0, w.sales), (w.b2, 3.0, w.sales), (w.tui, 3.0, w.sales)]))

	se = frappe.get_doc(bao_bi_sx.phieu_tu_lenh(wo.name, 3))
	_luu(se)
	se.submit()
	la("trừ bánh một", _sle_kho(se.name, w.b1), [(w.sales, -6.0)])
	la("trừ bánh hai", _sle_kho(se.name, w.b2), [(w.sales, -3.0)])
	la("không trừ bột", _sle_kho(se.name, w.bot), [])
	# Nhập mỗi mã giá 1000: 6 + 3 bánh + 3 túi = 12.000 vào ba hộp.
	gt = frappe.db.sql("""select item_code, warehouse, sum(stock_value_difference) gt from `tabStock Ledger Entry`
		where voucher_no=%s and is_cancelled=0 group by item_code, warehouse""", se.name, as_dict=True)
	la("giá trị hộp nhập kho", [flt(x.gt, 2) for x in gt if x.item_code == w.hop], [12000.0])
	la("tổng xuất bằng tổng nhập", flt(sum(x.gt for x in gt), 2), 0.0)

	from erpnext.stock import get_warehouse_account_map
	tk = get_warehouse_account_map(w.cty)
	mong, co = {}, {}
	if frappe.db.get_value("Company", w.cty, "enable_perpetual_inventory"):
		for x in gt:
			a = tk[x.warehouse]["account"]
			mong[a] = flt(mong.get(a, 0) + x.gt, 2)
	for g in frappe.get_all("GL Entry", filters={"voucher_no": se.name, "is_cancelled": 0}, fields=["account", "debit", "credit"]):
		co[g.account] = flt(co.get(g.account, 0) + g.debit - g.credit, 2)
	la("sổ cái theo tài khoản kho khớp sổ kho, không tài khoản nào khác lệch",
		{a: v for a, v in co.items() if v}, {a: v for a, v in mong.items() if v})
	la("bánh con đọc từ một nguồn", hop_qua.banh_con_cua_hop(w.hop), {w.b1, w.b2})
