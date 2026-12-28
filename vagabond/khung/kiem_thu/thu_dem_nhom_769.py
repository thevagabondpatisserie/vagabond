# -*- coding: utf-8 -*-
"""v769: Frappe v16 chặn hàm SQL viết dạng chuỗi trong fields của get_all/get_list
("count(name) as so"). Sự cố 10/12/2026: nút Gửi món báo "Chưa tải được món" trên site.

Ca chốt:
  - quét AST cả app: không còn lời gọi get_all, get_list, get_value, get_values, qb.get_query nào có
    chuỗi hàm SQL (count, sum, max, min, avg...) trong fields;
  - dem_nhom.dem_theo gửi đúng cú pháp dict và trả {nhóm: số};
  - mon_de_gui và ds_tin đi qua dem_nhom (chip nhóm món xếp nhiều món trước).
Dữ liệu trong ca là dữ liệu giả.
"""

import ast
import os
import re
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HAM_SQL = re.compile(r"^\s*(count|sum|max|min|avg|group_concat|distinct|ifnull|coalesce|concat|date|timestamp)\s*\(", re.I)
GOI = {"get_all", "get_list", "get_value", "get_values", "get_query", "get_cached_value"}


def _cho_sai(goc=GOC):
	sai = []
	for thu_muc, con, tep in os.walk(goc):
		if "kiem_thu" in thu_muc.split(os.sep) or "node_modules" in thu_muc:
			continue
		for t in tep:
			if not t.endswith(".py"):
				continue
			p = os.path.join(thu_muc, t)
			try:
				cay = ast.parse(open(p, encoding="utf-8").read())
			except SyntaxError:
				continue
			for n in ast.walk(cay):
				if not isinstance(n, ast.Call):
					continue
				ten = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
				if ten not in GOI:
					continue
				vung = [k.value for k in n.keywords if k.arg in ("fields", "fieldname")] + list(n.args[1:3])
				for v in vung:
					for c in ast.walk(v):
						if isinstance(c, ast.Constant) and isinstance(c.value, str) and HAM_SQL.match(c.value):
							sai.append("%s:%d %s" % (os.path.relpath(p, GOC), c.lineno, c.value))
	return sai


@ca("v769 không còn hàm SQL dạng chuỗi trong fields của get_all/get_list/get_value (Frappe v16 chặn)")
def _quet():
	la("chỗ còn viết hàm SQL dạng chuỗi", _cho_sai(), [])


@ca("v769 bộ quét bắt được đúng dạng đã gây sự cố (chuỗi count(name) as so trong fields)")
def _quet_bat_duoc():
	import tempfile

	with tempfile.TemporaryDirectory() as d:
		open(os.path.join(d, "x.py"), "w").write(
			'import frappe\nfrappe.get_all("Item", fields=["item_group", "count(name) as so"], group_by="item_group")\n'
			'frappe.db.get_value("Item", {}, "sum(standard_rate)")\n'
			'frappe.get_all("Item", fields=["item_group", {"COUNT": "name", "as": "so"}])\n')
		la("bắt hai chỗ sai, bỏ qua cú pháp dict", len(_cho_sai(d)), 2)


@ca("v769 dem_theo: gửi đếm dạng dict, nhóm theo cột, trả {nhóm: số}, truyền or_filters khi có")
def _dem():
	from vagabond import dem_nhom

	ghi = {}

	def ga(dt, filters=None, fields=None, group_by=None, limit_page_length=None, **kw):
		ghi.update(dt=dt, filters=filters, fields=fields, group_by=group_by, kw=kw)
		return [frappe._dict(item_group="Bánh mì", so=3), frappe._dict(item_group="Bánh kem", so="5")]

	with um.patch.object(frappe, "get_all", ga, create=True):
		ra = dem_nhom.dem_theo("Item", "item_group", {"disabled": 0})
		la("kết quả", ra, {"Bánh mì": 3, "Bánh kem": 5})
		la("fields dạng dict", ghi["fields"], ["item_group", {"COUNT": "name", "as": "so"}])
		la("nhóm theo cột", ghi["group_by"], "item_group")
		la("không có or_filters thì không gửi", ghi["kw"], {})
		dem_nhom.dem_theo("Item", "item_group", {}, [["name", "like", "%a%"]])
		la("có or_filters thì gửi", ghi["kw"], {"or_filters": [["name", "like", "%a%"]]})


@ca("v769 mon_de_gui: chip nhóm món đếm qua dem_nhom, nhiều món trước, tổng đúng")
def _mon_de_gui():
	from vagabond import dem_nhom, hop_thu_don as hd, hop_thu_khach as hk

	dem = {"Bánh mì": 3, "Bánh kem": 5, None: 1}
	with um.patch.object(hk, "_kiem", lambda *a, **k: None), \
			um.patch.object(dem_nhom, "dem_theo", lambda *a, **k: dict(dem)), \
			um.patch.object(frappe, "get_all", lambda *a, **k: [], create=True), \
			um.patch.object(hd, "_the_tu_item", lambda rows: []):
		ra = hd.mon_de_gui()
		la("chip xếp nhiều món trước, bỏ nhóm rỗng", [(c["ma"], c["so"]) for c in ra["nhom"]], [("Bánh kem", 5), ("Bánh mì", 3)])
		la("tổng", ra["tong"], 9)
		ra = hd.mon_de_gui(nhom="Bánh lạ")
		dung("nhóm đang chọn ngoài chip vẫn có chip, số 0", ra["nhom"][-1] == {"ma": "Bánh lạ", "ten": "Bánh lạ", "so": 0})
