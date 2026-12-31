# -*- coding: utf-8 -*-
"""Hàng in để tặng: ghi thẳng chi phí 6418, không nhập kho (31/12/2026).

Anh Việt chọn "nhập chi phí", kế toán trưởng trả lời tài khoản: "6418". Bánh tặng vẫn đi 64181 (hang_tang_kho.py). Tệp này
chỉ lo lúc MUA vào; lúc đem tặng có phải xuất hoá đơn không thì đang hỏi lại kế toán trưởng, chưa thành luật.

Cách làm: MỘT mã mua chung, không quản kho, tài khoản chi phí mặc định 6418. Tên thật của món in nằm ở ô tên hàng nhà cung
cấp trên dòng đơn. Hoá đơn mua đi 6418 vì dung_lai_hddt.tk_theo_mon lấy tài khoản khai trên mã; Kế toán vẫn là người ghi sổ.
Mã này không phải một mặt hàng: không gợi ý cho đơn khác, không làm mốc so giá, không học vào ánh xạ hoá đơn điện tử.
"""

import frappe
from frappe.utils import cint, flt

MA = "IN-TANG"
TEN = "In ấn để tặng"
SO_TK = "6418"


def con_thieu(hien_co, tk_theo_cty):
	"""THUẦN: [(công ty, tài khoản)] chưa khai. Công ty đã khai tài khoản, dù khác 6418, là lựa chọn của Kế toán: giữ."""
	da = {(d.get("company") or "").strip() for d in hien_co or [] if (d.get("expense_account") or "").strip()}
	return [(c, tk) for c, tk in sorted((tk_theo_cty or {}).items()) if tk and c not in da]


def tat_ca_khong_kho(cac_ma):
	"""THUẦN: đơn chỉ gồm hàng in để tặng."""
	return bool(cac_ma) and all(m == MA for m in cac_ma)


# ==================================================================== PHẦN CHẠM HỆ


def _tk():
	demo = (frappe.db.get_single_value("Global Defaults", "demo_company") or "").strip()
	return {c: frappe.db.get_value("Account", {"company": c, "account_number": SO_TK, "is_group": 0, "disabled": 0}, "name")
		for c in frappe.get_all("Company", pluck="name", limit_page_length=0) if c != demo}


def dam_bao():
	"""Mã mua chung có sẵn, mỗi công ty có 6418 thì có tài khoản. Chạy lại không đổi gì. Chưa công ty nào có 6418 thì chưa tạo."""
	tk = _tk()
	if not any(tk.values()):
		return ""
	if frappe.db.exists("Item", MA):
		it = frappe.get_doc("Item", MA)
	else:
		nhom = next((n for n in ("Văn phòng phẩm", "Dịch vụ") if frappe.db.exists("Item Group", {"name": n, "is_group": 0})), None)
		it = frappe.get_doc({"doctype": "Item", "item_code": MA, "item_name": TEN,
			"item_group": nhom or frappe.db.get_value("Item Group", {"is_group": 0}, "name"),
			"stock_uom": next((u for u in ("Cái", "Nos") if frappe.db.exists("UOM", u)), None) or frappe.db.get_value("UOM", {}, "name"),
			"is_stock_item": 0, "is_purchase_item": 1, "is_sales_item": 0,
			"description": "Mã chung cho hàng in để tặng. Hoá đơn mua ghi thẳng chi phí %s, không nhập kho." % SO_TK})
	thieu = con_thieu([d.as_dict() for d in it.get("item_defaults") or []], tk)
	for cty, t in thieu:
		d = next((d for d in it.get("item_defaults") or [] if d.company == cty), None)
		if d:
			d.expense_account = t
		else:
			it.append("item_defaults", {"company": cty, "expense_account": t})
	if it.is_new() or thieu:
		it.save(ignore_permissions=True)
	return it.name


def sau_cap_nhat():
	"""after_migrate. Hỏng thì ghi lỗi, không chặn cập nhật site."""
	try:
		frappe.db.savepoint("in_tang")
		return dam_bao()
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		frappe.db.rollback(save_point="in_tang")
		frappe.log_error(title="In để tặng: tạo mã mua chung", message=frappe.get_traceback())
		return ""


def dung_duoc(cong_ty=None):
	"""Mã đang mua được, không quản kho và công ty lập đơn đã khai tài khoản chi phí."""
	i = frappe.db.get_value("Item", {"name": MA, "disabled": 0, "is_purchase_item": 1, "is_stock_item": 0}, "name")
	cong_ty = cong_ty or frappe.defaults.get_global_default("company")
	return bool(i and frappe.db.get_value("Item Default", {"parent": MA, "parenttype": "Item", "company": cong_ty}, "expense_account"))


def khi_xac_nhan_don(doc, method=None):
	"""Purchase Order on_submit. Dòng hàng in để tặng không có phiếu nhập kho (luật v1134) nên coi như đã nhận ngay, không màn nào
	nhắc Kho nhận, nhắc trễ hẹn. Chỉ đổi số theo dõi trên đơn, không sinh bút toán, không đụng kho."""
	dong = [r for r in doc.get("items") or [] if r.item_code == MA and flt(r.received_qty) < flt(r.qty)]
	if not dong or cint(frappe.db.get_value("Item", MA, "is_stock_item")):
		return
	for r in dong:
		r.db_set("received_qty", r.qty, update_modified=False)
	doc.update_receiving_percentage()
	doc.set_status(update=True, update_modified=False)
