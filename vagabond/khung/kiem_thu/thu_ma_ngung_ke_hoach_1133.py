# -*- coding: utf-8 -*-
"""v1133: mã đã ngừng trên phiếu yêu cầu sản xuất cũ không làm hỏng cả kế hoạch sản xuất.

28/12/2026 nhịp 00:00 không lập được kế hoạch: hai mã sỉ đã gộp và tắt chiều 27/12 còn nằm trong
phiếu yêu cầu mở; ERPNext để trống đơn vị tính của dòng mã tắt nên lưu phiếu báo thiếu stock_uom.
Mã đã gộp thì đổi sang mã đang dùng (Anh Xa Ma Si), mã ngừng khác bỏ riêng dòng, báo rõ.
Ca bench: kiem_that/thu_ma_ngung_ke_hoach_1133.py.
"""

from unittest import mock
import importlib

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import gop_ma_si as gms  # noqa: E402
from vagabond import ke_hoach_sx as kh  # noqa: E402

MOI = {"BANU00099": {"stock_uom": "Cái", "bom": "BOM-BANU00099-001", "description": "Bánh lẻ"},
	"BANU00098": {"stock_uom": "Cái", "bom": None, "description": "Chưa công thức"}}


@ca("v1133 chọn mã thay: mã gộp có công thức thì đổi, mã gộp vào món chưa công thức hay mã ngừng không ánh xạ thì bỏ riêng")
def _():
	r = kh.chon_ma_thay({"BAWS90001", "BAWS90002", "BAWS90003"},
		{"BAWS90001": "BANU00099", "BAWS90002": "BANU00098"}, MOI)
	la("đổi", r["BAWS90001"][0], "BANU00099")
	la("món thay chưa công thức: bỏ", r["BAWS90002"][0], None)
	dung("nói rõ chưa có công thức", "chưa có công thức" in r["BAWS90002"][1])
	la("không ánh xạ: bỏ", r["BAWS90003"], (None, "BAWS90003 đã ngừng dùng, không có mã thay"))
	la("rỗng", kh.chon_ma_thay(set(), {}, {}), {})


class _Dong(_fr._dict):
	pass


class _Phieu:
	def __init__(self, dong):
		self.po_items = dong
		self.flags = _fr._dict()

	def set(self, k, v):
		setattr(self, k, v)


def _chay(dong, tat, anh_xa, mon):
	doc = _Phieu(dong)

	def get_all(dt, filters=None, fields=None, pluck=None, **k):
		if pluck:
			return [m for m in filters["name"][1] if m in tat]
		return [_fr._dict(dict(mon[m], name=m, default_bom=mon[m]["bom"])) for m in filters["name"][1] if m in mon]
	with mock.patch.object(_fr, "get_all", get_all), \
			mock.patch.object(_fr.db, "get_value", lambda dt, f, c="name", *a, **k: f.get("name") if isinstance(f, dict) else None), \
			mock.patch.object(importlib.import_module("vagabond.vagabond.doctype.anh_xa_ma_si.anh_xa_ma_si"), "bang_anh_xa", lambda: anh_xa):
		ghi = kh._sua_ma_ngung(doc)
	return doc, ghi


@ca("v1133 CỔNG CHẶN: phiếu có dòng mã sỉ đã tắt (đơn vị tính trống) vẫn lập được; dòng gộp đổi mã giữ tham chiếu phiếu yêu cầu, dòng không mã thay bỏ riêng, dòng thường giữ nguyên")
def _():
	mon = {"BANU00099": {"stock_uom": "Cái", "bom": "BOM-BANU00099-001", "description": "Bánh lẻ"},
		"BANU00001": {"stock_uom": "Cái", "bom": "BOM-BANU00001-001", "description": "Bánh thường"}}
	dong = [
		_Dong(item_code="BANU00001", stock_uom="Cái", bom_no="BOM-BANU00001-001", planned_qty=5,
			material_request="YCSX-1", material_request_item="d1", idx=1),
		_Dong(item_code="BAWS90001", stock_uom="", bom_no="", planned_qty=20,
			material_request="YCSX-2", material_request_item="d2", idx=2),
		_Dong(item_code="BAWS90003", stock_uom="", bom_no="", planned_qty=7,
			material_request="YCSX-3", material_request_item="d3", idx=3),
	]
	doc, ghi = _chay(dong, {"BAWS90001", "BAWS90003"}, {"BAWS90001": "BANU00099"}, mon)
	la("còn hai dòng", [(d.item_code, d.stock_uom, d.bom_no, d.planned_qty, d.material_request_item, d.idx) for d in doc.po_items],
		[("BANU00001", "Cái", "BOM-BANU00001-001", 5, "d1", 1), ("BANU00099", "Cái", "BOM-BANU00099-001", 20, "d2", 2)])
	la("không dòng nào thiếu đơn vị tính hay công thức", [d for d in doc.po_items if not d.stock_uom or not d.bom_no], [])
	la("ghi đổi và bỏ, kèm phiếu", (len(ghi["doi"]), len(ghi["bo"])), (1, 1))
	dung("câu nêu phiếu bị bỏ", "YCSX-3" in kh.cau_ma_ngung(ghi) and "BAWS90003" in kh.cau_ma_ngung(ghi))
	doc2, ghi2 = _chay([_Dong(item_code="BANU00001", stock_uom="Cái", bom_no="B", planned_qty=1, idx=1)], set(), {}, mon)
	la("phiếu không mã ngừng: giữ nguyên, không câu báo", (len(doc2.po_items), kh.cau_ma_ngung(ghi2)), (1, ""))


@ca("v1133 nạp dòng phiếu yêu cầu: chi tiết món rỗng của mã đã tắt (dict thường) thành frappe._dict, không nổ khi dòng thiếu mô tả; hàm gốc được trả lại")
def _():
	import sys
	import types
	goc = lambda ma, throw=False: {} if ma == "TAT" else {"description": "Bánh", "stock_uom": "Cái"}
	mod = types.ModuleType("pp")
	mod.get_item_details = goc
	ten = "erpnext.manufacturing.doctype.production_plan.production_plan"
	ve = []

	class P:
		def get_items(self):
			for ma in ("THUONG", "TAT"):
				r = mod.get_item_details(ma, throw=False)
				# frappe._dict thật đọc ô thiếu ra None (bản giả ném lỗi), nên chốt kiểu.
				ve.append((isinstance(r, _fr._dict), r.get("description")))
	cu = {k: sys.modules.get(k) for k in ("erpnext", "erpnext.manufacturing", "erpnext.manufacturing.doctype",
		"erpnext.manufacturing.doctype.production_plan", ten)}
	try:
		for k in cu:
			sys.modules[k] = types.ModuleType(k)
		sys.modules[ten] = mod
		sys.modules["erpnext.manufacturing.doctype.production_plan"].production_plan = mod
		kh._nap_dong_yc(P())
	finally:
		for k, v in cu.items():
			if v is None:
				sys.modules.pop(k, None)
			else:
				sys.modules[k] = v
	la("cả hai là frappe._dict, mã tắt mô tả rỗng", ve, [(True, "Bánh"), (True, None)])
	dung("trả lại hàm gốc", mod.get_item_details is goc)


def _lap(chay_that, ghi, con_dong=True):
	"""Chạy lap() thật với phiếu giả: chỉ thay phần chạm site (quyền, đọc phiếu yêu cầu, dựng phiếu)."""
	class Doc:
		def __init__(self):
			self.po_items = [_Dong(item_code="BANU00099")] if con_dong else []
			self.sub_assembly_items, self.mr_items, self.vgb_qua_han, self.name = [], [], 0, "PP-THU-1"
			self.flags = _fr._dict(vgb_ma_ngung=ghi)
			self.ghi_chu, self.da_luu = [], 0

		def insert(self):
			self.da_luu = 1

		def add_comment(self, loai, chu):
			self.ghi_chu.append((loai, chu))
	doc = Doc()
	with mock.patch.object(kh, "_chan", lambda *a: None), mock.patch.object(kh, "_cong_ty", lambda: "CTY"), \
			mock.patch.object(kh, "_phieu_cua_ngay", lambda n: None), \
			mock.patch.object(kh, "ycsx_can_lam", lambda *a, **k: [_fr._dict(name="YCSX-3", qua_han=0)]), \
			mock.patch.object(kh, "_dung_phieu", lambda *a: doc), mock.patch.object(kh, "_nap_nvl", lambda d: None), \
			mock.patch.object(_fr.db, "commit", lambda *a: None, create=True):
		return kh.lap("2026-12-28", chay_that=chay_that), doc


@ca("Codex PR 1116: nút Lập kế hoạch (chạy thử, chạy thật, phiếu không còn dòng) báo dòng mã ngừng trong câu trả lời; chạy thật ghi chú lên phiếu")
def _():
	ghi = {"doi": ["BAWS90001 đã gộp vào BANU00099 (phiếu YCSX-2)"], "bo": ["BAWS90003 đã ngừng dùng, không có mã thay (phiếu YCSX-3)"]}
	cau = kh.cau_ma_ngung(ghi)
	thu, doc = _lap(0, ghi)
	la("chạy thử: có câu báo, chưa lưu", (thu["ma_ngung"], cau in thu["ghi_chu"], doc.da_luu, doc.ghi_chu), (cau, True, 0, []))
	that, doc = _lap(1, ghi)
	la("chạy thật: lưu, câu trả lời và ghi chú trên phiếu", (that["ok"], cau in that["ghi_chu"], doc.da_luu, doc.ghi_chu),
		(1, True, 1, [("Comment", cau)]))
	rong, doc = _lap(1, ghi, con_dong=False)
	la("bỏ hết dòng: không lưu, vẫn nói dòng nào bỏ", (rong["ok"], cau in rong["ghi_chu"], doc.da_luu), (0, True, 0))
	sach, doc = _lap(1, {"doi": [], "bo": []})
	la("phiếu không mã ngừng: không câu báo, không ghi chú", (sach["ma_ngung"], doc.ghi_chu), ("", []))


@ca("v1133 gộp mã sỉ: phiếu yêu cầu sản xuất còn phần chưa ra lệnh là chứng từ mở, mã đó chưa tắt")
def _():
	cau = []

	def sql_list(q, a=None):
		cau.append(q)
		return ["BAWS90001"] if "Material Request Item" in q else []
	with mock.patch.object(_fr.db, "sql_list", sql_list, create=True):
		la("mã còn trong phiếu yêu cầu mở", gms._dang_mo({"BAWS90001", "BAWS90002"}), {"BAWS90001"})
	q = [x for x in cau if "Material Request Item" in x][0]
	dung("chỉ phiếu sản xuất còn phần chưa ra lệnh, so theo đơn vị kho", "Manufacture" in q and "stock_qty" in q and "ordered_qty" in q and "Stopped" in q)
	la("tắt được chỉ mã không còn mở", gms.tat_duoc({"BAWS90001": "X", "BAWS90002": "X"}, {"BAWS90001"}), ["BAWS90002"])


if __name__ == "__main__":
	import sys
	from vagabond.khung.kiem_thu import nen
	sys.exit(1 if nen.chay_het(im=1) else 0)
