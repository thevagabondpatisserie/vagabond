# -*- coding: utf-8 -*-
"""Cờ cắm bánh, phần chạm hệ. Đọc lời chúc hiện hành của các vận đơn, nhớ màu riêng của từng bánh.

Không sửa lời chúc trên đơn: chữ Sales sửa trên màn In cờ chỉ dùng cho lần in đó. Vận đơn chỉ nhận dấu đã in cờ (co_in_*).
"""

import json

import frappe

from vagabond import co_banh_thuan as t

O_MAU = "vgb_co_banh_mau"
SO_DON_TOI_DA = 60
DANH_DAU_TOI_DA = 500
O_IN = ("co_in_luc", "co_in_boi", "co_in_dau")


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


def _doc(names):
	"""[(vận đơn, các lá cờ)] theo đúng thứ tự gửi lên. Màn In cờ và dấu Đã in cờ cùng đọc ở đây."""
	from vagabond import cua_don, don_ve_erp
	from vagabond.mua_vu import TIEN_TO_MA

	if not names:
		return []
	don = {d.name: d for d in frappe.get_all("Van Don", filters={"name": ["in", names]},
		fields=["name", "ma_don", "khach", "ngay_giao", "gio_giao", "tag_gio", "ghi_chu_in", "pancake_id", "co_in_luc", "co_in_boi", "co_in_dau"], limit_page_length=0)}
	for n, chu in _loi_chuc_so_don({d.pancake_id: d.name for d in don.values() if cua_don.la_ma(d.pancake_id)}).items():
		don[n].ghi_chu_in = chu
	mon = {}
	for m in frappe.get_all("Van Don Mon", filters={"parent": ["in", list(don) or [""]]}, fields=["parent", "ma_hang", "ten", "so_luong"],
			order_by="parent asc, idx asc", limit_page_length=0):
		mon.setdefault(m.parent, []).append(m)
	bep = don_ve_erp.mon_bep_lam([m.ma_hang for ds in mon.values() for m in ds])
	ra = []
	for n in dict.fromkeys(names):
		d = don.get(n)
		if not d:
			continue
		banh = [{"ma": m.ma_hang, "ten": m.ten or (bep.get(m.ma_hang) or {}).get("item_name") or m.ma_hang, "sl": m.so_luong,
			"anh": (bep.get(m.ma_hang) or {}).get("image") or ""} for m in mon.get(n) or [] if m.ma_hang in bep]
		# Bánh ổ, bánh khúc cây mới cắm cờ; đơn không có bánh nào như vậy thì để mọi món bếp làm cho Sales chọn.
		banh = [b for b in banh if str(b["ma"]).upper().startswith(TIEN_TO_MA)] or banh
		co = t.tach(d.ghi_chu_in, banh, [x for m in mon.get(n) or [] for x in [t.mau_chon(m.ten)] * max(1, int(m.so_luong or 1)) if x])
		ra.append((d, co))
	return ra


@frappe.whitelist()
def lay(names):
	"""Cờ của các vận đơn đã chọn, mỗi đơn một khối, theo đúng thứ tự gửi lên."""
	from vagabond import so_don

	so_don._kiem_quyen()
	names = json.loads(names) if isinstance(names, str) else names
	names = [str(n) for n in names or [] if n]
	if not names:
		frappe.throw("Chưa có đơn nào để in cờ.")
	if len(names) > SO_DON_TOI_DA:
		frappe.throw("Mỗi lần in cờ tối đa %s đơn. Lọc bớt theo ngày hoặc điểm rồi bấm lại." % SO_DON_TOI_DA)
	nho, ra = _doc_nho(), []
	for d, co in _doc(names):
		for c in co:
			c["mau"], c["tu"] = t.mau(c["ten"], nho, c.get("mau_banh"), c.get("xin"))
		ra.append({"vd": d.name, "ma": d.ma_don or d.name, "khach": d.khach or "", "ngay": str(d.ngay_giao or "")[:10],
			"gio": d.tag_gio or str(d.gio_giao or ""), "ghi": str(d.ghi_chu_in or "").strip()[:1000], "dau": t.dau_in(co), "co": co})
	return {"don": ra, "mau": _bang_mau()}


def _bang_mau():
	"""Bảy màu cờ cho trình duyệt."""
	return [{"k": k, "ten": ten, "nen": nen, "chu": chu} for k, ten, nen, chu in t.MAU]


@frappe.whitelist()
def chon_banh():
	"""Bánh cắm được cờ kèm ảnh và màu cờ, cho hộp Tạo cờ nhanh chọn bằng nút. Bánh hay đặt 30 ngày qua đứng trước."""
	from frappe.utils import add_days, nowdate
	from vagabond import so_don
	from vagabond.dem_nhom import dem_theo
	from vagabond.mua_vu import TIEN_TO_MA

	so_don._kiem_quyen()
	mon = frappe.get_all("Item", filters={"disabled": 0, "has_variants": 0}, or_filters=[["name", "like", x + "%"] for x in TIEN_TO_MA],
		fields=["name", "item_name", "image"], order_by="name asc", limit_page_length=0)
	dem = dem_theo("Van Don Mon", "ma_hang", {"ma_hang": ["in", [m.name for m in mon]], "creation": [">=", add_days(nowdate(), -30)]}) if mon else {}
	return {"banh": t.gom_banh(mon, dem, _doc_nho()), "mau": _bang_mau()}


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


def gan(rows):
	"""r["co_in"] cho màn Đơn hàng: chua, doi, roi (co_banh_thuan.tinh_trang_in); đơn không cần cờ thì không có khoá này."""
	from vagabond.mua_vu import TIEN_TO_MA

	rows = [r for r in rows if r.get("nhom") != "huy" and r.get("nguon") not in ("si", "quay", "dat_truoc")]
	theo = {d.name: (d, t.dau_in(co)) for d, co in _doc([r["vdo"]["name"] for r in rows if (r.get("vdo") or {}).get("name")])}
	boi = sorted({d.co_in_boi for d, _dau in theo.values() if d.co_in_boi})
	ten = {u.name: u.full_name for u in frappe.get_all("User", filters={"name": ["in", boi]}, fields=["name", "full_name"], limit_page_length=0)} if boi else {}
	for r in rows:
		d, dau = theo.get((r.get("vdo") or {}).get("name")) or (None, "")
		if not d:
			# Đơn chưa vào danh sách giao hàng: vẫn phải thấy là chưa in.
			mon = [m for m in r.get("mon") or [] if not m.get("kem")]
			banh = [m for m in mon if str(m.get("ma") or "").upper().startswith(TIEN_TO_MA)] or mon
			dau = t.dau_in(t.tach(r.get("loi_chuc"), banh)) if r.get("loi_chuc") else ""
		tt = t.tinh_trang_in(dau, d and d.co_in_luc, d and d.co_in_dau)
		if not tt or (r.get("nhom") == "xong" and tt != "roi"):
			continue  # bánh đã giao thì không còn cờ phải in
		r["co_in"] = tt
		if d:
			r["co_dau"] = dau
			if d.co_in_luc:
				r["co_in_luc"], r["co_in_ten"] = str(d.co_in_luc)[:16], ten.get(d.co_in_boi) or str(d.co_in_boi or "").split("@")[0]


@frappe.whitelist(methods=["POST"])
def da_in(don, bo=0):
	"""Ghi các đơn vừa in cờ. don: [{vd, dau}], dau là dấu lời chúc lúc người in đọc đơn: đơn đổi chữ giữa chừng thì hiện
	phải in lại. Không gửi dau thì lấy chữ hiện hành. bo=1: đánh dấu lại là chưa in."""
	from frappe.utils import cint, now_datetime
	from vagabond import so_don

	so_don._kiem_quyen()
	don = json.loads(don) if isinstance(don, str) else don
	theo = {str(x.get("vd")): str(x.get("dau") or "")[:12] for x in don or [] if x.get("vd")}
	if not theo:
		frappe.throw("Chưa có đơn nào để đánh dấu in cờ.")
	if len(theo) > DANH_DAU_TOI_DA:
		frappe.throw("Mỗi lần đánh dấu tối đa %s đơn. Lọc bớt rồi làm lại." % DANH_DAU_TOI_DA)
	co_that = set(frappe.get_all("Van Don", filters={"name": ["in", list(theo)]}, pluck="name", limit_page_length=0))
	thieu = [n for n in theo if n in co_that and not theo[n]]
	nay = {d.name: t.dau_in(co) for d, co in _doc(thieu)} if thieu and not cint(bo) else {}
	luc = now_datetime()
	for n in sorted(co_that):
		gt = (None, None, None) if cint(bo) else (luc, frappe.session.user, theo[n] or nay.get(n, ""))
		# Không đổi mốc sửa: người đang mở vận đơn vẫn lưu được.
		frappe.db.set_value("Van Don", n, dict(zip(O_IN, gt)), update_modified=False)
	return {"so": len(co_that)}
