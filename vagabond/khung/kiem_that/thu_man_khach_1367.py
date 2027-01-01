"""v1367 ca TÍCH HỢP: danh sách quảng cáo màn hình khách đọc đúng cột thật của ERPNext, đúng người được gọi.

Chỉ đọc. Mã hàng là bản ghi tạm của ca.
"""
from unittest.mock import patch

import frappe

from vagabond import man_khach as m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


@ca("Màn hình khách: món vừa lập, có ảnh và giá thì lên quảng cáo; mọi nguồn đọc được, không lỗi cột")
def _():
	if not frappe.db.exists("Item Group", "Bánh lạnh"):
		cha = frappe.db.get_value("Item Group", {"is_group": 1}, "name")
		frappe.get_doc(dict(doctype="Item Group", item_group_name="Bánh lạnh", parent_item_group=cha)).insert(ignore_permissions=True)
	ten = "Bánh màn khách " + nen.chu_thu()
	ma = _mon_thu("KT1367-" + frappe.generate_hash(length=8))
	frappe.db.set_value("Item", ma, {"item_name": ten, "item_group": "Bánh lạnh", "image": "/files/kt1367.png", "standard_rate": 123000, "is_sales_item": 1})
	loi = []
	with patch.object(frappe, "log_error", lambda *a, **k: loi.append(k.get("message") or a)):
		ds = m.quang_cao()["ds"]
	la("không nguồn nào hỏng", loi, [])
	cua_ca = [x for x in ds if x["ten"] == ten]
	la("món của ca", [(x["loai"], x["gia"], x["anh"]) for x in cua_ca], [("moi", 123000, "/files/kt1367.png")])
	dung("không mang mã hàng", ma not in frappe.as_json(ds))


@ca("Màn hình khách: người không có quyền bán hàng thì không gọi được")
def _():
	cu = frappe.session.user
	try:
		frappe.set_user("Guest")
		try:
			m.quang_cao()
			loi = ""
		except Exception as e:
			loi = str(e)
	finally:
		frappe.set_user(cu)
	dung("bị chặn", "quyền bán hàng" in loi)
