# -*- coding: utf-8 -*-
"""v1026 chạy THẬT: kế hoạch sản xuất tới phiếu xin Kho tổng chuyển nguyên liệu cho kho bếp.

Kế hoạch, công thức hai cấp bán thành phẩm, tồn kho đều là chứng từ thật của ca, ở kho riêng của ca,
tự lùi về điểm lưu. Khẳng định: đúng số, đúng kho, một món hệ thống không nhận không kéo cả phiếu,
không ghi dòng sổ kho hay sổ cái nào.
"""

import contextlib
import uuid
from unittest import mock as um

import frappe
from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as nhap
from frappe.utils import add_days, flt, today

from vagabond import ke_hoach_sx as khsx
from vagabond import kho_san_xuat as ksx
from vagabond import ma_trung
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _uom
from vagabond.khung.kiem_that.thu_tu_lam_cap_duoi_648 import _bom, _mon, _the_gioi


@contextlib.contextmanager
def _kho_cua_ca(w):
	"""Bench không có Kho tổng 307, kho bếp và ô Bếp phụ trách (ô tạo trên Desk): trỏ về của ca."""
	with um.patch.object(ksx, "KHO_GOC", w.tong), um.patch.object(khsx, "_kho_bep", lambda: [w.bep]), \
			um.patch.object(ksx, "ten_kho_cua", lambda b, c, *a: w.bep if b == "pastry" else None), \
			um.patch.object(ksx, "bep_cua_kho", lambda k: "pastry" if k == w.bep else None), \
			um.patch.object(nlk, "_chu_bep", lambda cac: {m: "Bếp Pastry" for m in (w.tp, w.tp2)}), \
			um.patch.object(ma_trung, "la_nguyen_lieu", lambda nhom: True):
		yield


def _dung():
	"""Hai bánh. Bánh ổ: 30 NVL + 2 khuôn (mỗi khuôn 100 NVL + 1 ruột, mỗi ruột 50 NVL) = 330 NVL.
	Bánh hai: 10 NVL, 5 món đã tắt, 5 món hết hạn dùng mã. Kho bếp có 30 NVL và 1 ruột bánh."""
	w = _the_gioi(ton_c1=1, nvl_bep=30, nvl_tong=5000)
	tag = uuid.uuid4().hex[:10]
	w.tat, w.hong, w.tp2 = _mon(tag, "TAT"), _mon(tag, "HONG"), _mon(tag, "TP2")
	w.cha2 = _bom(w.tp2, w.cty, [{"item_code": m, "qty": q, "uom": _uom(), "rate": 1000} for m, q in ((w.nvl, 10), (w.tat, 5), (w.hong, 5))])
	frappe.db.set_value("Item", w.tat, "disabled", 1)
	frappe.db.set_value("Item", w.hong, "end_of_life", add_days(today(), -1))
	frappe.clear_cache(doctype="Item")
	for m in (w.tat, w.hong, w.tp, w.tp2):
		frappe.clear_document_cache("Item", m)
	pp = frappe.get_doc({"doctype": "Production Plan", "company": w.cty, "posting_date": today(), "po_items": [
		{"item_code": m, "bom_no": b.name, "planned_qty": q, "warehouse": w.kho_tp, "stock_uom": _uom(), "planned_start_date": today()}
		for m, b, q in ((w.tp, w.cha, 2), (w.tp2, w.cha2, 1))]})
	pp.flags.ignore_permissions = True
	pp.insert()
	nen._DA_TAO.append(("Production Plan", pp.name))
	w.pp = pp
	return w


def _dong(ten):
	nen._DA_TAO.append(("Material Request", ten))
	mr = frappe.get_doc("Material Request", ten)
	return mr, [(i.item_code, i.from_warehouse, i.warehouse, flt(i.stock_qty)) for i in mr.items]


@ca("v1026 thật CỔNG CHẶN: kế hoạch hai bánh ra một phiếu chuyển đúng phần kho bếp thiếu; món đã tắt và món hệ thống không nhận để riêng, không kéo cả phiếu; không ghi sổ nào")
def _tu_ke_hoach():
	w = _dung()
	truoc = (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	with _kho_cua_ca(w):
		kq = khsx.xin_chuyen_nvl(w.pp.name, may=1)
		la("một phiếu", len(kq["phieu"]), 1)
		mr, dong = _dong(kq["phieu"][0])
		# 2 x 330 + 10 = 670; ruột bánh có sẵn 1 cái bớt 50; kho bếp có 30.
		la("NVL 670 - 50 - 30", dong, [(w.nvl, w.tong, w.bep, 590.0)])
		la("đã gửi, chuyển kho, dấu máy soạn", (mr.docstatus, mr.material_request_type, mr.vgb_may_soan), (1, "Material Transfer", 1))
		la("hai món để riêng, hai lý do", len(kq["rieng"]), 2)
		cau = " ".join(kq["rieng"])
		dung("nêu lý do", nlk.TAT in cau and nlk.PHIEU_CHAN in cau)
		lai = khsx.xin_chuyen_nvl(w.pp.name, may=1)
		la("bấm lại: không ra phiếu thứ hai", (lai["ok"], lai["phieu"]), (0, []))
	la("không thêm dòng sổ cái, sổ kho nào", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), truoc)


@ca("v1026 thật: bảng nguyên liệu trên phiếu kế hoạch theo kho bếp, lưu được, gồm số cần và tồn bếp")
def _bang():
	w = _dung()
	with _kho_cua_ca(w):
		khsx._nap_nvl(w.pp)
		w.pp.save()
	w.pp.reload()
	r = {d.item_code: d for d in w.pp.mr_items}
	la("có dòng NVL, món đã tắt không vào bảng", (w.nvl in r, w.tat in r), (True, False))
	d = r[w.nvl]
	la("cần 620, tồn bếp 30, kho nhận, kho gửi", (flt(d.quantity), flt(d.actual_qty), d.warehouse, d.from_warehouse), (620.0, 30.0, w.bep, w.tong))


@ca("v1026 thật CỔNG CHẶN: hôm sau máy đóng đúng phiếu máy gửi mà kho chưa đụng; phiếu bếp tự gửi và phiếu kho đang soạn dở thì giữ nguyên; xin lại đủ số")
def _hom_sau():
	w = _dung()
	with _kho_cua_ca(w):
		cu, _d = _dong(khsx.xin_chuyen_nvl(w.pp.name, may=1)["phieu"][0])
		la("phiếu hôm nay thì không đóng", nlk.dong_phieu_cu(), [])
		tay, _d = _dong(ksx.gui_xin_kho_tong([{"ma": w.nvl, "kho": w.bep, "can": 700}])["phieu"][0])
		do, _d = _dong(ksx.gui_xin_kho_tong([{"ma": w.nvl, "kho": w.bep, "can": 800}], may=1)["phieu"][0])
		se = nhap(item_code=w.nvl, qty=1, company=w.cty, from_warehouse=w.tong, to_warehouse=w.bep, do_not_save=True)
		se.items[0].update({"material_request": do.name, "material_request_item": do.items[0].name})
		se.insert()
		nen._DA_TAO.append(("Stock Entry", se.name))
		for m in (cu, tay, do):
			frappe.db.set_value("Material Request", m.name, "transaction_date", add_days(today(), -1), update_modified=False)
		la("chỉ đóng phiếu máy gửi chưa ai đụng", nlk.dong_phieu_cu(), [cu.name])
		la("trạng thái", [frappe.db.get_value("Material Request", m.name, "status") for m in (cu, tay, do)], ["Stopped", "Pending", "Pending"])
		for m in (tay, do):
			frappe.get_doc("Material Request", m.name).update_status("Stopped")
		_mr, dong = _dong(khsx.xin_chuyen_nvl(w.pp.name, may=1)["phieu"][0])
		la("phiếu đã đóng không còn che: xin lại đủ", dong[0][3], 590.0)
