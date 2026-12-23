# -*- coding: utf-8 -*-
"""v994: áp bảng đổi tên BTP anh Việt duyệt 23/12/2026 (giữ mã, đổi tên và ô).

Bảng ở v994_ten_btp.json, mỗi mã: tên mới, bếp phụ trách, kho mặc định (kèm kho
cũ lúc lập bảng), cờ tắt. Chỉ nâng giá trị còn cũ:
- kho mặc định chỉ đổi khi dòng kho của công ty vẫn đúng kho cũ trong bảng;
- tắt mã chỉ khi lúc chạy vẫn không công thức nào đang dùng, không còn tồn,
  không có giao dịch kho từ ngày lập bảng;
- bếp phụ trách chỉ điền khi ô đang trống hoặc khác.
Không sửa chứng từ nào: tên trên phiếu, hoá đơn cũ giữ nguyên.
"""

import json
import os

import frappe

NGAY_BANG = "2026-12-23"


def doc_bang():
	with open(os.path.join(os.path.dirname(__file__), "v994_ten_btp.json"), encoding="utf-8") as f:
		return json.load(f)


def _con_dung(ma):
	if frappe.db.sql("""select 1 from `tabBOM Item` bi join `tabBOM` b on b.name=bi.parent
		where bi.item_code=%s and b.is_active=1 and b.docstatus=1 limit 1""", (ma,)):
		return True
	if frappe.db.sql("select 1 from `tabBin` where item_code=%s and actual_qty!=0 limit 1", (ma,)):
		return True
	return bool(frappe.db.sql("""select 1 from `tabStock Ledger Entry` where item_code=%s
		and is_cancelled=0 and posting_date>=%s limit 1""", (ma, NGAY_BANG)))


def ap_bang(bang, chi_ma=None):
	"""chi_ma (ca bench): chỉ áp cho các mã của ca, không đụng mã thật."""
	dem = {"ten": 0, "bep": 0, "kho": 0, "tat": 0, "giu": 0}
	co_bep = frappe.get_meta("Item").has_field("custom_bep_phu_trach")
	for ma, d in bang.items():
		if chi_ma is not None and ma not in chi_ma:
			continue
		hien = frappe.db.get_value("Item", ma, ["item_name", "disabled"]
			+ (["custom_bep_phu_trach"] if co_bep else []), as_dict=True)
		if not hien:
			continue
		if d.get("ten") and hien.item_name != d["ten"]:
			frappe.db.set_value("Item", ma, "item_name", d["ten"], update_modified=False)
			dem["ten"] += 1
		if co_bep and d.get("bep") and hien.get("custom_bep_phu_trach") != d["bep"]:
			frappe.db.set_value("Item", ma, "custom_bep_phu_trach", d["bep"], update_modified=False)
			dem["bep"] += 1
		if d.get("kho") and frappe.db.exists("Warehouse", d["kho"]):
			for r in frappe.get_all("Item Default", filters={"parent": ma, "parenttype": "Item",
					"default_warehouse": d.get("kho_cu")}, pluck="name"):
				frappe.db.set_value("Item Default", r, "default_warehouse", d["kho"], update_modified=False)
				dem["kho"] += 1
		if d.get("tat") and not hien.disabled:
			if _con_dung(ma):
				dem["giu"] += 1
			else:
				frappe.db.set_value("Item", ma, "disabled", 1, update_modified=False)
				dem["tat"] += 1
	return dem


def execute():
	dem = ap_bang(doc_bang())
	frappe.clear_cache(doctype="Item")
	print("v994_ten_btp: %s" % dem)
