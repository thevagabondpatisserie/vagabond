"""v809: ô "Bếp phụ trách" có D1, chạy trên ERPNext thật.

Ca này nằm trong bộ chung có thể chạy trên site thật, nên KHÔNG gọi bep_phu_trach.dung()
và KHÔNG ghi Custom Field (metadata dùng chung, savepoint không cách ly cache; Codex #773).
Phép thử migrate hai lượt, giữ lựa chọn lạ nằm ở staging/bep_d1_ci.py, chỉ chạy trên
bench CI riêng (khoá fail-closed van_don_ci.khoa).

Ở đây chỉ ĐỌC options đang có. Có D1 (bench CI sau hai lượt migrate, hoặc site đã
phát hành v809) thì:
- Món, Nhóm hàng GIẢ (KT808-...) lưu được D1 và đọc lại đúng; giá trị lạ vẫn bị ERPNext chặn;
- máy chủ: Món D1 hay nhóm con D1 không rơi về nhóm cha Baker (cây nhóm chỉ đọc ba nhóm
  của ca, lọc trong truy vấn; get_all Item Group không lọc làm đỏ ca);
- Món, Nhóm hàng thật không bị ghi; options của hai Custom Field giữ nguyên.
Chưa có D1 thì bỏ qua; riêng bench CI thì báo hỏng (after_migrate phải đã thêm).
"""
import frappe

from vagabond import bep_phu_trach as bpt
from vagabond import kho_san_xuat as ks
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

O = bpt.O_BEP


def _dem_that():
	return {dt: sorted((r[0] or "", r[1]) for r in frappe.db.sql(
		"select `%s`, count(*) from `tab%s` where name not like 'KT808-%%' group by `%s`" % (O, dt, O)))
		for dt in bpt.LOAI_CO_O}


def _nhom(ten, cha, bep):
	d = frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "parent_item_group": cha,
		"is_group": 1 if bep == "cha" else 0, O: "" if bep == "cha" else bep})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


@ca("v809 site: Món, Nhóm giả lưu và đọc lại D1; nhóm gần nhất quyết; không ghi Custom Field dùng chung")
def _():
	import os
	bench_ci = os.environ.get("GITHUB_ACTIONS") == "true" and frappe.local.site == "bench-ci.localhost"
	op = {dt: frappe.db.get_value("Custom Field", {"dt": dt, "fieldname": O}, "options") for dt in bpt.LOAI_CO_O}
	co_d1 = all(v is not None and "D1" in [x.strip() for x in v.split("\n")] for v in op.values())
	if not co_d1:
		# Không tự thêm: chỉ after_migrate được sửa ô dùng chung.
		dung("site chưa có D1 trong ô Bếp phụ trách (chưa phát hành v809): bỏ qua, không ghi gì", not bench_ci)
		return
	truoc = _dem_that()
	for dt in bpt.LOAI_CO_O:
		dung(dt + ": meta thấy D1", "D1" in (frappe.get_meta(dt).get_field(O).options or "").split("\n"))

	goc = frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["in", ["", None]]}, "name") or "All Item Groups"
	cha = frappe.get_doc({"doctype": "Item Group", "item_group_name": "KT808-CHA-" + frappe.generate_hash(length=6),
		"parent_item_group": goc, "is_group": 1, O: "Bếp Baker"}).insert(ignore_permissions=True)
	_DA_TAO.append((cha.doctype, cha.name))
	con = _nhom("KT808-CON-" + frappe.generate_hash(length=6), cha.name, "D1")
	trong = _nhom("KT808-TRONG-" + frappe.generate_hash(length=6), cha.name, "")
	la("Nhóm giả lưu D1 và đọc lại", frappe.db.get_value("Item Group", con, O), "D1")

	def mon(nhom, bep):
		d = frappe.get_doc({"doctype": "Item", "item_code": "KT808-" + frappe.generate_hash(length=8),
			"item_name": "Món kiểm 808", "item_group": nhom, "stock_uom": frappe.db.get_value("UOM", {}, "name"),
			"is_stock_item": 0, "is_sales_item": 1, O: bep})
		d.insert(ignore_permissions=True)
		_DA_TAO.append((d.doctype, d.name))
		return d.name

	m_d1 = mon(trong, "D1")
	doc = frappe.get_doc("Item", m_d1)
	doc.reload()
	la("Món giả lưu D1, tải lại vẫn D1", doc.get(O), "D1")
	doc.description = "Sửa lần hai"
	doc.save(ignore_permissions=True)
	la("lưu lần hai giữ D1", frappe.db.get_value("Item", m_d1, O), "D1")
	try:
		mon(trong, "Bếp Không Có")
		chan = False
	except frappe.ValidationError:
		chan = True
	la("giá trị ngoài danh sách vẫn bị ERPNext chặn", chan, True)

	# Tra bếp chạy thật (_bep_cua_mon, bep_theo_nhom) nhưng cây nhóm chỉ đọc ĐÚNG ba nhóm
	# của ca, lọc ngay trong truy vấn (Codex #773): không đọc danh mục nhóm thật.
	# Mọi get_all Item Group không lọc theo tên trong lúc tra là lỗi ca.
	cua_ca = [cha.name, con, trong]

	def _cay_cua_ca():
		bep_cua, cha_cua = {}, {}
		for g in frappe.get_all("Item Group", filters={"name": ["in", cua_ca]},
				fields=["name", "parent_item_group", "custom_bep_phu_trach"]):
			if g.get("custom_bep_phu_trach"):
				bep_cua[g["name"]] = g["custom_bep_phu_trach"]
			if g.get("parent_item_group") in cua_ca:
				cha_cua[g["name"]] = g["parent_item_group"]
		return bep_cua, cha_cua

	get_all_goc = frappe.get_all
	doc_rong = []

	def _get_all_chan(dt, *a, **k):
		loc = k.get("filters") if "filters" in k else (a[0] if a and isinstance(a[0], (dict, list)) else None)
		if dt == "Item Group" and not loc:
			doc_rong.append(dt)
			raise AssertionError("ca dùng chung đọc Item Group không lọc")
		return get_all_goc(dt, *a, **k)

	m_trong_con, m_trong_trong, m_pastry = mon(con, ""), mon(trong, ""), mon(con, "Bếp Pastry")
	cay_goc = ks._cay_nhom_hang
	ks._cay_nhom_hang = _cay_cua_ca
	frappe.get_all = _get_all_chan
	try:
		la("Món D1 trong nhóm trống, cha Baker: không phải Baker", ks._bep_cua_mon(m_d1), None)
		la("Món trống trong nhóm con D1, cha Baker: không phải Baker", ks._bep_cua_mon(m_trong_con), None)
		la("Món trống trong nhóm trống, cha Baker: theo cha như cũ", ks._bep_cua_mon(m_trong_trong), "baker")
		la("Món Pastry trong nhóm con D1: món thắng", ks._bep_cua_mon(m_pastry), "pastry")
	finally:
		frappe.get_all = get_all_goc
		ks._cay_nhom_hang = cay_goc
	la("không lượt đọc Item Group nào thiếu bộ lọc", doc_rong, [])
	la("Món, Nhóm hàng thật không bị ghi", _dem_that(), truoc)
	la("options hai Custom Field dùng chung giữ nguyên (ca không ghi metadata)",
		{dt: frappe.db.get_value("Custom Field", {"dt": dt, "fieldname": O}, "options") for dt in bpt.LOAI_CO_O}, op)
