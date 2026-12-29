# -*- coding: utf-8 -*-
"""Cờ cắm bánh, phần chạm hệ. Đọc lời chúc hiện hành của các vận đơn, nhớ màu riêng của từng bánh.

Không ghi vào đơn. Chữ Sales sửa trên màn In cờ chỉ dùng cho lần in đó.
"""

import json

import frappe

from vagabond import co_banh_thuan as t

O_MAU = "vgb_co_banh_mau"
SO_DON_TOI_DA = 60


def _doc_nho(khoa_dong=False):
	dong = frappe.db.sql("select value from `tabSingles` where doctype='Vagabond Settings' and field=%s" +
		(" for update" if khoa_dong else ""), O_MAU)
	try:
		o = json.loads(dong[0][0]) if dong and dong[0][0] else {}
	except (TypeError, ValueError):
		o = {}
	return {k: v for k, v in o.items() if v in t.MA_MAU} if isinstance(o, dict) else {}


def _loi_chuc_so_don(theo_ma):
	"""{vận đơn: lời chúc} đọc thẳng sổ đơn ERP: Sales vừa sửa lời chúc mà vận đơn chưa tới nhịp đồng bộ thì vẫn in chữ mới."""
	ra = {}
	for d in frappe.get_all("Vagabond So Don", filters={"name": ["in", list(theo_ma) or [""]]}, fields=["name", "du_lieu"], limit_page_length=0):
		try:
			o = json.loads(d.du_lieu or "{}")
		except ValueError:
			continue
		if "note_print" in o:
			ra[theo_ma[d.name]] = str(o.get("note_print") or "")
	return ra


@frappe.whitelist()
def lay(names):
	"""Cờ của các vận đơn đã chọn, mỗi đơn một khối, theo đúng thứ tự gửi lên."""
	from vagabond import cua_don, don_ve_erp, so_don
	from vagabond.mua_vu import TIEN_TO_MA
	from vagabond.quyen_vao import kiem_doc_o

	kiem_doc_o("QLDT", so_don._kiem_quyen)
	so_don._kiem_quyen()
	names = json.loads(names) if isinstance(names, str) else names
	names = [str(n) for n in names or [] if n]
	if not names:
		frappe.throw("Chưa có đơn nào để in cờ.")
	if len(names) > SO_DON_TOI_DA:
		frappe.throw("Mỗi lần in cờ tối đa %s đơn. Lọc bớt theo ngày hoặc điểm rồi bấm lại." % SO_DON_TOI_DA)
	don = {d.name: d for d in frappe.get_all("Van Don", filters={"name": ["in", names]},
		fields=["name", "ma_don", "khach", "ngay_giao", "gio_giao", "tag_gio", "ghi_chu_in", "pancake_id"], limit_page_length=0)}
	for n, chu in _loi_chuc_so_don({d.pancake_id: d.name for d in don.values() if cua_don.la_ma(d.pancake_id)}).items():
		don[n].ghi_chu_in = chu
	mon = {}
	for m in frappe.get_all("Van Don Mon", filters={"parent": ["in", list(don) or [""]]}, fields=["parent", "ma_hang", "ten", "so_luong"],
			order_by="parent asc, idx asc", limit_page_length=0):
		mon.setdefault(m.parent, []).append(m)
	bep = don_ve_erp.mon_bep_lam([m.ma_hang for ds in mon.values() for m in ds])
	nho, ra = _doc_nho(), []
	for n in dict.fromkeys(names):
		d = don.get(n)
		if not d:
			continue
		banh = [{"ma": m.ma_hang, "ten": m.ten or (bep.get(m.ma_hang) or {}).get("item_name") or m.ma_hang, "sl": m.so_luong,
			"anh": (bep.get(m.ma_hang) or {}).get("image") or ""} for m in mon.get(n) or [] if m.ma_hang in bep]
		# Bánh ổ, bánh khúc cây mới cắm cờ; đơn không có bánh nào như vậy thì để mọi món bếp làm cho Sales chọn.
		banh = [b for b in banh if str(b["ma"]).upper().startswith(TIEN_TO_MA)] or banh
		co = t.tach(d.ghi_chu_in, banh, [x for m in mon.get(n) or [] for x in [t.mau_chon(m.ten)] * max(1, int(m.so_luong or 1)) if x])
		for c in co:
			c["mau"], c["tu"] = t.mau(c["ten"], nho, c.get("mau_banh"), c.get("xin"))
		ra.append({"vd": n, "ma": d.ma_don or n, "khach": d.khach or "", "ngay": str(d.ngay_giao or "")[:10],
			"gio": d.tag_gio or str(d.gio_giao or ""), "ghi": str(d.ghi_chu_in or "").strip()[:1000], "co": co})
	return {"don": ra, "mau": _bang_mau()}


def _bang_mau():
	return [{"k": k, "ten": ten, "nen": nen, "chu": chu} for k, ten, nen, chu in t.MAU]


@frappe.whitelist(methods=["POST"])
def tao_nhanh(chu):
	"""Cờ từ chữ gõ hoặc dán tay, không cần đơn. Chỉ đọc màu đã nhớ, không ghi gì."""
	from vagabond import so_don

	so_don._kiem_quyen()
	co, bo = t.tach_nhanh(str(chu or "")[:10000])
	nho = _doc_nho()
	for c in co:
		c["mau"], c["tu"] = t.mau(c["ten"], nho, c.get("mau_banh"), c.get("xin"))
	return {"co": co, "bo": bo, "mau": _bang_mau()}


@frappe.whitelist(methods=["POST"])
def nho_mau(banh, mau):
	"""Từ nay cờ của bánh này mang màu này, cho mọi người."""
	from vagabond import so_don

	so_don._kiem_quyen()
	k = t.khoa(banh)
	if not k:
		frappe.throw("Chưa rõ bánh nào để nhớ màu.")
	if mau not in t.MA_MAU:
		frappe.throw("Màu cờ này không có trong danh sách.")
	nho = _doc_nho(True)
	nho[k] = mau
	frappe.db.set_single_value("Vagabond Settings", O_MAU, json.dumps(nho, ensure_ascii=False))
	return {"khoa": k, "mau": mau}
