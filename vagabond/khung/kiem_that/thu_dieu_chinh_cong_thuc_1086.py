# -*- coding: utf-8 -*-
"""v1086 chạy THẬT: điều chỉnh công thức có nguyên liệu đã ngừng, và bánh theo bản mới của nhân.

Câu tầng khung không trả lời được: ERPNext có cho bản nháp ra đời khi còn món đã ngừng không, số
quy đổi của món thay có đúng không, ô Công thức mặc định và đường nối của công thức cha có đổi
trong đúng lượt ghi sổ không, việc nền của ERPNext có phân rã ra nguyên liệu mới không.

Mọi mã dựng riêng trong ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import json

import frappe

from vagabond import cong_thuc as ct
from vagabond import de_xuat_cong_thuc as dx
from vagabond.hang_duoc_mua import O_CHUNG
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cau_loi, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _bom(mon, dong, **them):
	b = frappe.get_doc(dict({"doctype": "BOM", "item": mon, "company": nen.cong_ty(), "quantity": 100, "is_active": 1,
		"is_default": 1, "rm_cost_as_per": "Valuation Rate", "items": [{"item_code": m, "qty": s} for m, s in dong]}, **them))
	b.insert(ignore_permissions=True)
	nen._DA_TAO.append(("BOM", b.name))
	b.submit()
	return b.name


def _the_gioi(gram=0):
	t = chu_thu(5).upper()
	w = frappe._dict({k: _mon_thu("KT1086-%s-%s" % (k.upper(), t)) for k in ("cu", "moi", "sua", "nhan", "banh")})
	vao_nhom_nl(w.cu, w.moi, w.sua, w.nhan)
	if gram:
		if not frappe.db.exists("UOM", "Gram"):
			frappe.get_doc({"doctype": "UOM", "uom_name": "Gram"}).insert(ignore_permissions=True)
			nen._DA_TAO.append(("UOM", "Gram"))
		for m in (w.cu, w.moi, w.sua):
			frappe.db.set_value("Item", m, "stock_uom", "Gram")
			frappe.db.set_value("UOM Conversion Detail", {"parent": m, "parenttype": "Item"}, "uom", "Gram")
			frappe.clear_document_cache("Item", m)
	for m, g in ((w.cu, 100), (w.moi, 200), (w.sua, 10)):
		frappe.db.set_value("Item", m, "valuation_rate", g, update_modified=False)
	w.b1 = _bom(w.nhan, [(w.cu, 40), (w.sua, 60)], is_phantom_bom=1)
	w.cha = _bom(w.banh, [(w.nhan, 50)])
	la("nền: bánh trỏ bản đầu", _tro(w), w.b1)
	frappe.db.set_value("Item", w.cu, "disabled", 1)
	frappe.clear_document_cache("Item", w.cu)
	return w


def _tro(w):
	return frappe.db.get_value("BOM Item", {"parent": w.cha, "item_code": w.nhan}, "bom_no")


def _dong(ten):
	return sorted((r.item_code, float(r.qty), float(r.stock_qty)) for r in frappe.get_doc("BOM", ten).items)


def _nem(ham):
	diem = "kt1086"
	frappe.db.savepoint(diem)
	try:
		ham()
	except Exception as e:
		frappe.db.rollback(save_point=diem)
		return cau_loi(e)
	return ""


def _nhap(ten_cu):
	r = ct.dieu_chinh(ten_cu)
	nen._DA_TAO.append(("BOM", r["bom_nhap"]))
	return r


def _dang_dung(mon):
	return frappe.get_all("BOM", filters={"item": mon, "docstatus": 1, "is_active": 1}, pluck="name")


@ca("v1086 bench: món đã ngừng tự đổi sang món thay trong bản nháp; ghi sổ thì công thức mặc định, bánh cha, phân rã đều theo bản mới")
def _tu_thay():
	w = _the_gioi()
	frappe.db.set_value("Item", w.cu, O_CHUNG, w.moi)
	r = _nhap(w.b1)
	n = r["bom_nhap"]
	la("nháp giữ số lượng, đổi mã", _dong(n), sorted([(w.moi, 40.0, 40.0), (w.sua, 60.0, 60.0)]))
	d = [x for x in frappe.get_doc("BOM", n).items if x.item_code == w.moi][0]
	la("tên và giá theo món mới", (d.item_name, float(d.rate)), (frappe.db.get_value("Item", w.moi, "item_name"), 200.0))
	la("giữ dấu không quản tồn của bản gốc", frappe.db.get_value("BOM", n, "is_phantom_bom"), 1)
	dung("báo đã thay", "Đã thay" in r["ghi_chu"])
	la("phiếu đề xuất điều chỉnh cũng nhận món thay", sorted(x["ma"] for x in dx.tu_cong_thuc(w.b1)["du_lieu"]["dong"]), sorted([w.moi, w.sua]))
	# Bản bánh cũ đã lui về lưu lịch sử, cũng trỏ nhân bản đầu.
	luu = _bom(w.banh, [(w.nhan, 80)], is_default=0)
	frappe.db.set_value("BOM", luu, "is_active", 0)
	def anh_luu():
		b = frappe.get_doc("BOM", luu)
		return ([(x.item_code, x.bom_no, float(x.rate)) for x in b.items],
			sorted((x.item_code, float(x.stock_qty)) for x in b.exploded_items), float(b.total_cost), str(b.modified))
	goc_luu = anh_luu()
	kq = ct.ghi_so(n)
	la("chỉ một bản đang chạy", _dang_dung(w.nhan), [n])
	la("ô Công thức mặc định trên Món", frappe.db.get_value("Item", w.nhan, "default_bom"), n)
	la("bánh cha trỏ bản mới ngay", _tro(w), n)
	dung("báo số công thức đã chuyển", "1 công thức" in kq["ghi_chu"])
	ct.tinh_lai_cha(n)
	la("bánh phân rã ra món mới, đúng nửa mẻ", sorted((x.item_code, float(x.stock_qty)) for x in frappe.get_doc("BOM", w.cha).exploded_items),
		sorted([(w.moi, 20.0), (w.sua, 30.0)]))
	la("giá vốn bánh theo món mới", float(frappe.db.get_value("BOM", w.cha, "raw_material_cost")), 20.0 * 200 + 30.0 * 10)
	la("bản bánh lưu lịch sử giữ nguyên đường nối, phân rã, giá", anh_luu(), goc_luu)
	# Đem bản bánh lưu ra sửa: nhân tự theo công thức đang dùng, không vướng bản đã tắt.
	la("nháp từ bản lưu trỏ nhân đang dùng", frappe.db.get_value("BOM Item", {"parent": _nhap(luu)["bom_nhap"], "item_code": w.nhan}, "bom_no"), n)


@ca("v1086 bench: món đã ngừng chưa có món thay thì vẫn ra bản nháp, dòng đó có dấu; lưu và ghi sổ đều chặn tới khi thay xong")
def _chon_tay():
	w = _the_gioi()
	r = _nhap(w.b1)
	n = r["bom_nhap"]
	dung("câu báo gọi tên món", frappe.db.get_value("Item", w.cu, "item_name") in r["ghi_chu"])
	la("đánh dấu đúng dòng", sorted((x["ma"], x["ngung"]) for x in ct.chi_tiet(n)["dong"]), sorted([(w.cu, 1), (w.sua, 0)]))
	dung("ghi sổ bị chặn", "Đã ngừng dùng" in _nem(lambda: ct.ghi_so(n)))
	giu = json.dumps([{"ma": w.cu, "sl": 40}, {"ma": w.sua, "sl": 60}])
	dung("lưu nháp bị chặn", "Đã ngừng dùng" in _nem(lambda: ct.sua_nhap(n, 100, giu)))
	la("bản đang dùng chưa đổi", (_dang_dung(w.nhan), _tro(w)), ([w.b1], w.b1))
	ct.sua_nhap(n, 100, json.dumps([{"ma": w.moi, "sl": 40}, {"ma": w.sua, "sl": 60}]))
	ct.ghi_so(n)
	la("thay xong thì ghi được", (_dang_dung(w.nhan), _tro(w), _dong(n)), ([n], n, sorted([(w.moi, 40.0, 40.0), (w.sua, 60.0, 60.0)])))


@ca("v1086 bench: lấy một bản cũ ra sửa lại thì bản đang dùng cũng lui, bánh theo bản vừa ghi sổ")
def _tu_ban_cu():
	w = _the_gioi()
	frappe.db.set_value("Item", w.cu, O_CHUNG, w.moi)
	b2 = _nhap(w.b1)["bom_nhap"]
	ct.ghi_so(b2)
	b3 = _nhap(w.b1)["bom_nhap"]
	kq = ct.ghi_so(b3)
	la("chỉ bản vừa ghi sổ chạy", _dang_dung(w.nhan), [b3])
	la("bánh và ô mặc định", (_tro(w), frappe.db.get_value("Item", w.nhan, "default_bom")), (b3, b3))
	dung("nói rõ bản đang dùng đã lui", b2 in kq["ban_cu"])


@ca("v1086 bench: món thay ngoài nhóm nguyên liệu thì không tự thay, để người soạn chọn")
def _sai_nhom():
	w = _the_gioi()
	khac = _mon_thu("KT1086-CC-%s" % chu_thu(5).upper())
	nhom = frappe.get_doc({"doctype": "Item Group", "item_group_name": "KT1086 dung cu %s" % chu_thu(5), "is_group": 0,
		"parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["in", ["", None]]}, "name")})
	nhom.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Group", nhom.name))
	frappe.db.set_value("Item", khac, "item_group", nhom.name)
	frappe.db.set_value("Item", w.cu, O_CHUNG, khac)
	r = _nhap(w.b1)
	la("bản nháp giữ dòng cũ", _dong(r["bom_nhap"]), sorted([(w.cu, 40.0, 40.0), (w.sua, 60.0, 60.0)]))
	dung("nhắc chọn tay", "cần chọn món thay" in r["ghi_chu"])
	la("phiếu đề xuất cũng không nhận", sorted(x["ma"] for x in dx.tu_cong_thuc(w.b1)["du_lieu"]["dong"]), sorted([w.cu, w.sua]))


@ca("v1086 bench: món thay thuộc quy ước ghi Gram vẫn ra bản nháp với hệ số đúng")
def _quy_uoc_gram():
	from unittest.mock import patch

	from vagabond import gram_bom_252 as g

	w = _the_gioi(gram=1)
	frappe.db.set_value("Item", w.cu, O_CHUNG, w.moi)
	with patch.object(g, "MA_NGUYEN_LIEU", (w.moi,)):
		la("đơn vị khác Gram thì để chọn tay", ct._khop_dvt(w.cu, w.moi, "KT-HOP"), False)
		la("ra bản nháp", _dong(_nhap(w.b1)["bom_nhap"]), sorted([(w.moi, 40.0, 40.0), (w.sua, 60.0, 60.0)]))
