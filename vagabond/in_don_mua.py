"""Thuế từng món trên bản in Đơn đặt hàng gửi nhà cung cấp (v1054).

Mẫu in lập tay trên Desk đọc mức thuế từ TÊN mẫu thuế của món ("GTGT 8% - TV"). Đơn cần hàng
từ 01/01/2027 tính 10% nhưng tên mẫu vẫn là 8%, nên tờ in ra dòng 8% mà tổng 10%. Từ bản này
bản in đọc đúng mức đơn đã tính.
"""

import json

from vagabond import thue_don_mua as thue

TK_THUE_VAO = "1331"
MAU_IN = "Vagabond - Đơn đặt hàng"
DAU = "vgb_thue_in(doc, row)"

# Bốn chỗ trong mẫu in tự tính thuế. Phải thấy đủ, mỗi chỗ đúng một lần, mới thay.
CHO_THAY = (
	('{% set row_rate = (row.item_tax_template.split("%")[0].split(" ")[-1] | float) if row.item_tax_template '
		'and "%" in row.item_tax_template else vat_rate %}', "{% set tt = " + DAU + " %}"),
	("{% set vat = row.amount * row_rate / 100 %}", "{% set vat = tt.vat %}"),
	('{{ "{:g}".format(row_rate) }}%', "{{ tt.nhan }}"),
	('{{ "{:,.0f}".format(row.amount + vat) }}', '{{ "{:,.0f}".format(tt.tien) }}'),
)


def muc_cua_dong(doc, row):
	"""THUẦN: mức thuế đầu vào của một món đúng như đơn đã tính; None là đơn không có dòng thuế."""
	thue = [t for t in doc.get("taxes") or [] if str(t.get("account_head") or "").startswith(TK_THUE_VAO)]
	if not thue:
		return None
	try:
		bang = json.loads(row.get("item_tax_rate") or "{}")
	except ValueError:
		bang = {}
	rieng = [v for k, v in (bang.items() if isinstance(bang, dict) else []) if str(k).startswith(TK_THUE_VAO)]
	return float(rieng[0] if rieng else thue[0].get("rate") or 0)


def vgb_thue_in(doc, row):
	"""THUẦN: {nhan, vat, tien} của một dòng trên bản in. Đơn giá đã gồm thuế thì tách thuế ra,
	thành tiền giữ nguyên."""
	muc = muc_cua_dong(doc, row)
	tien = float(row.get("amount") or 0)
	if not muc:
		chon = doc.get(thue.O_CHON) or ""
		if chon == thue.NHIEU:
			chon = row.get(thue.O_DONG) or thue.CHUA_CHON
		if chon:
			return {"nhan": {thue.KCT: "KCT", "0%": "0%"}.get(chon, "-"), "vat": 0.0, "tien": tien}
		kct = "KHÔNG CHỊU THUẾ" in str(doc.get("taxes_and_charges") or "").upper()
		return {"nhan": "KCT" if kct else ("-" if muc is None else "0%"), "vat": 0.0, "tien": tien}
	gom = any(int(t.get("included_in_print_rate") or 0) for t in doc.get("taxes") or []
		if str(t.get("account_head") or "").startswith(TK_THUE_VAO))
	vat = tien * muc / (100 + muc) if gom else tien * muc / 100
	return {"nhan": "%g%%" % muc, "vat": vat, "tien": tien if gom else tien + vat}


def sua_mau_in(html):
	"""THUẦN: mẫu in đọc thuế theo đơn. Đã sửa thì giữ nguyên; không thấy đủ bốn chỗ thì None."""
	html = str(html or "")
	if DAU in html:
		return html
	if any(html.count(cu) != 1 for cu, _moi in CHO_THAY):
		return None
	for cu, moi in CHO_THAY:
		html = html.replace(cu, moi)
	return html


def sua_mau_in_tren_site(ten=MAU_IN):
	"""after_migrate. Mẫu đã bị sửa khác đi thì ghi nhật ký, không đoán, không làm ngã lượt cập nhật."""
	import frappe

	try:
		cu = frappe.db.get_value("Print Format", ten, "html")
		if not cu:
			return 0
		moi = sua_mau_in(cu)
		if moi is None:
			frappe.log_error("Mẫu in %s không còn đủ bốn chỗ tính thuế, bản in vẫn lấy thuế theo tên mẫu." % ten, "in_don_mua: mẫu in đơn mua")
			return 0
		if moi == cu:
			return 0
		frappe.db.set_value("Print Format", ten, "html", moi)
		frappe.clear_cache(doctype="Print Format")
		return 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "in_don_mua: mẫu in đơn mua")
		return 0
