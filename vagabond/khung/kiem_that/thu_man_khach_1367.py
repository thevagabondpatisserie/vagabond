"""v1367 ca TÍCH HỢP: danh sách quảng cáo màn hình khách đọc đúng cột thật của ERPNext, đúng người được gọi.

Mã hàng là bản ghi tạm của ca. Truy vấn thật vẫn chạy trọn cột và bộ lọc, chỉ thêm điều kiện đúng mã của ca;
banner, bánh mùa, ưu đãi dùng nguồn giả nên không đọc bản ghi sẵn có (Codex PR 1441).
"""
import sys
from unittest.mock import patch

import frappe

from vagabond import banh_web, mua_vu
from vagabond import man_khach as m
from vagabond import noi_dung_web as nw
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
	loi, doc, that = [], [], frappe.get_all

	# Dựng đúng lúc bộ nhớ đệm còn lạnh: Frappe tự đọc Role, Custom DocPerm bằng get_all. Bench từng đỏ vì chỗ này.
	frappe.cache.hdel("roles", frappe.session.user)

	def rieng(dt, *a, **k):
		if not sys._getframe(1).f_globals["__name__"].startswith("vagabond."):
			return that(dt, *a, **k)  # Frappe tự đọc quyền, cấu trúc; không phải app đọc dữ liệu tiệm
		cot = {"Item": "item_code", banh_web.DT: "ma_hang"}[dt]  # nguồn khác là đọc ngoài phạm vi ca: KeyError, ca đỏ
		loc = dict(k.pop("filters", None) or {})
		kq = that(dt, *a, filters=[[dt, c] + (list(v) if isinstance(v, (list, tuple)) else ["=", v]) for c, v in loc.items()] + [[dt, cot, "=", ma]], **k)
		doc.append((dt, len(kq)))
		return kq

	banner = {"khoi": [{"id": "b", "loai": "banner", "vi_tri": m.VI_TRI, "hien": True, "tieu_de": "Banner của ca", "anh": "/files/kt1367-b.png", "ket_thuc": "2099-01-01"}]}
	with patch.object(frappe, "get_all", rieng), patch.object(nw, "_ban_cong_khai", lambda: banner), patch.object(mua_vu, "hang_theo_mua", lambda: {}), \
		patch.object(nw, "_the_uu_dai_erp", lambda: []), patch.object(banh_web, "dang_dung", lambda: True), patch.object(frappe, "log_error", lambda *a, **k: loi.append(k.get("message") or a)):
		ds = m.quang_cao()["ds"]
	la("không nguồn nào hỏng", loi, [])
	la("đúng hai trang của ca", [(x["loai"], x["ten"], x["gia"], x["anh"], x["den"]) for x in ds],
		[("hinh", "Banner của ca", 0, "/files/kt1367-b.png", "2099-01-01"), ("moi", ten, 123000, "/files/kt1367.png", "")])
	la("chỉ đọc bản ghi của ca", doc, [(banh_web.DT, 0), ("Item", 1)])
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
