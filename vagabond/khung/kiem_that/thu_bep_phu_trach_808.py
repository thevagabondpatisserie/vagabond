"""v808: ô "Bếp phụ trách" có thêm D1, chạy trên ERPNext thật.

Ô là Custom Field tạo trên Desk của site (bench CI dựng lại từ staging/cau_truc_cu.json,
chưa có D1). Ca chạy bep_phu_trach.dung() HAI lượt trong điểm lưu, rồi:
- lựa chọn cũ giữ nguyên thứ tự, D1 thêm đúng một lần;
- Món, Nhóm hàng GIẢ (KT808-...) lưu được D1 và đọc lại đúng; giá trị lạ vẫn bị ERPNext chặn;
- máy chủ: Món D1 hay nhóm con D1 không rơi về nhóm cha Baker;
- Món, Nhóm hàng thật không bị ghi: số món theo từng giá trị Bếp phụ trách giữ nguyên.
"""
import frappe

from vagabond import bep_phu_trach as bpt
from vagabond import kho_san_xuat as ks
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

O = bpt.O_BEP


def _co_o():
	return all(frappe.db.exists("Custom Field", {"dt": dt, "fieldname": O}) for dt in bpt.LOAI_CO_O)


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


@ca("v808 site: thêm D1 vào ô Bếp phụ trách hai lượt, lưu và đọc lại trên Món, Nhóm giả; nhóm gần nhất quyết")
def _():
	if not _co_o():
		dung("site/bench chưa có ô Bếp phụ trách: dung() bỏ qua, không tạo ô", bpt.dung() == {"Item": [], "Item Group": []}
			and not frappe.db.exists("Custom Field", {"dt": "Item", "fieldname": O}))
		return
	truoc = _dem_that()
	cu = {dt: frappe.db.get_value("Custom Field", {"dt": dt, "fieldname": O}, "options") or "" for dt in bpt.LOAI_CO_O}
	bpt.dung()
	bpt.dung()
	for dt in bpt.LOAI_CO_O:
		moi = frappe.db.get_value("Custom Field", {"dt": dt, "fieldname": O}, "options") or ""
		la(dt + ": lựa chọn cũ giữ nguyên thứ tự", moi.split("\n")[:len(cu[dt].split("\n"))], cu[dt].split("\n"))
		la(dt + ": D1 đúng một lần", [x.strip() for x in moi.split("\n")].count("D1"), 1)
		dung(dt + ": meta thấy D1", "D1" in (frappe.get_meta(dt).get_field(O).options or "").split("\n"))
		# Site bổ sung lựa chọn lạ sau này: migrate lượt nữa giữ nguyên (trong savepoint của ca).
		ten_cf = frappe.db.get_value("Custom Field", {"dt": dt, "fieldname": O}, "name")
		co_la = moi + "\nBếp KT808 lạ"
		frappe.db.set_value("Custom Field", ten_cf, "options", co_la)
		bpt.dung()
		la(dt + ": lựa chọn lạ còn nguyên sau migrate", frappe.db.get_value("Custom Field", ten_cf, "options"), co_la)
		frappe.db.set_value("Custom Field", ten_cf, "options", moi)
		frappe.clear_cache(doctype=dt)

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

	la("Món D1 trong nhóm trống, cha Baker: không phải Baker", ks._bep_cua_mon(m_d1), None)
	la("Món trống trong nhóm con D1, cha Baker: không phải Baker", ks._bep_cua_mon(mon(con, "")), None)
	la("Món trống trong nhóm trống, cha Baker: theo cha như cũ", ks._bep_cua_mon(mon(trong, "")), "baker")
	la("Món Pastry trong nhóm con D1: món thắng", ks._bep_cua_mon(mon(con, "Bếp Pastry")), "pastry")
	la("Món, Nhóm hàng thật không bị ghi", _dem_that(), truoc)
