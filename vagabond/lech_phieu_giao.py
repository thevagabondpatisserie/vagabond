"""Hoá đơn về mà lệch với hàng đã nhận: báo Thu mua ĐÚNG món lệch, kèm ba số phiếu
giao, kho nhận, hoá đơn (anh Việt chọn trên thẻ 25/12/2026: "trọn cụm").

Trước đây Thu mua phải mở từng hoá đơn mới biết tờ nào lệch, rồi lục ảnh phiếu giao
để biết lệch ở đâu. Nay mỗi sáng máy báo một tin, mỗi hoá đơn chỉ báo một lần.
"""

import frappe
from frappe.utils import add_days, flt, getdate, nowdate

EPS = 0.0001
O_SL_GIAO = "vgb_sl_phieu_giao"
O_DA_BAO = "vgb_da_bao_lech"
# Hoá đơn cũ hơn thì không báo: tin sáng chỉ nói việc còn hỏi nhà cung cấp được.
BAO_TRONG = 14
HD_TOI_DA = 8
MON_TOI_DA = 4

TRUONG_MOI = {
	"Purchase Receipt Item": [
		{"fieldname": O_SL_GIAO, "label": "Số trên phiếu giao", "fieldtype": "Float", "insert_after": "received_qty",
			"read_only": 1, "no_copy": 1,
			"description": "Máy đọc từ ảnh phiếu giao của nhà cung cấp. Bằng 0 là chưa đọc."},
	],
	"Purchase Invoice": [
		{"fieldname": O_DA_BAO, "label": "Đã báo Thu mua món lệch", "fieldtype": "Check", "insert_after": "vgb_may_noi",
			"read_only": 1, "no_copy": 1, "hidden": 1},
	],
}


# ----------------------------------------------------------------- THUẦN


def gom_giao(dong, nhom=None):
	"""{mã chung: tổng số trên phiếu giao, theo đơn vị kho}. THUẦN.

	Món có dòng nào chưa đọc phiếu giao thì KHÔNG có mặt: nói thiếu một đợt còn sai
	hơn không nói. Dòng của phiếu nhập phần giao dư (`la_du`) bỏ qua, vì số trên phiếu
	giao đã nằm trọn ở phiếu gốc của chuyến đó."""
	nhom = nhom or {}
	ra, thieu = {}, set()
	for r in dong:
		if r.get("la_du"):
			continue
		m = nhom.get(r["item_code"], r["item_code"])
		# Dòng đã bị hoá đơn khác lấy một phần: số trên phiếu giao là của cả đợt, hết so được.
		if flt(r.get(O_SL_GIAO)) <= EPS or flt(r.get("con_ngoai", r.get("nhan"))) < flt(r.get("nhan")) - EPS:
			thieu.add(m)
			continue
		ra[m] = ra.get(m, 0.0) + flt(r[O_SL_GIAO]) * flt(r.get("hs") or 1)
	return {m: v for m, v in ra.items() if m not in thieu}


def mon_lech(can, nhan, giao, ten):
	"""Món trên hoá đơn khác số kho đã nhận, lệch nhiều đứng trước. THUẦN."""
	ra = [{"ma": m, "ten": ten.get(m, {}).get("ten") or m, "dvt": ten.get(m, {}).get("dvt") or "",
			"hd": flt(v), "nhan": flt(nhan.get(m)), "giao": giao.get(m)}
		for m, v in can.items() if abs(flt(v) - flt(nhan.get(m))) > EPS]
	ra.sort(key=lambda x: (-abs(x["hd"] - x["nhan"]) / max(x["hd"], EPS), x["ten"]))
	return ra


def cau_mon(x):
	"""Một món lệch thành một câu, kèm bên nào khớp với phiếu giao. THUẦN."""
	from vagabond.don_mua_cho import so_gon as so

	cau = "%s: hoá đơn %s, kho nhận %s" % (x["ten"], so(x["hd"]), so(x["nhan"]))
	if x["giao"] is not None:
		cau += ", phiếu giao %s" % so(x["giao"])
	return cau + ((" " + x["dvt"]) if x["dvt"] else "")


def cau_hoa_don(o):
	"""Một hoá đơn thành một dòng tin. THUẦN."""
	mon = o["mon"]
	cau = "%s, %s: %s" % (o["ten_ncc"], o["hd"], "; ".join(cau_mon(x) for x in mon[:MON_TOI_DA]))
	if len(mon) > MON_TOI_DA:
		cau += "; +%d món khác" % (len(mon) - MON_TOI_DA)
	if o.get("cho_duyet"):
		cau += ". Đang có phần giao dư chờ Thu mua duyệt, duyệt xong có thể khớp"
	return cau


# -------------------------------------------------------------- chạm hệ


def gan_sl_giao(dong):
	"""Gắn số trên phiếu giao và dấu phiếu nhập phần dư vào các dòng phiếu nhập (có `name`)."""
	from vagabond.nhan_du import O_TU_PHIEU, co_o

	ten = [r["name"] for r in dong]
	if not ten or not co_o("Purchase Receipt Item", O_SL_GIAO):
		return dong
	co_du = co_o("Purchase Order", O_TU_PHIEU)
	so = {x[0]: x for x in frappe.db.sql("""select r.name, r.%s, %s from `tabPurchase Receipt Item` r
		left join `tabPurchase Order` o on o.name = r.purchase_order where r.name in %%s"""
		% (O_SL_GIAO, ("ifnull(o.%s, '')" % O_TU_PHIEU) if co_du else "''"), (tuple(ten),))}
	for r in dong:
		x = so.get(r["name"])
		r[O_SL_GIAO] = flt(x[1]) if x else 0.0
		r["la_du"] = 1 if x and x[2] else 0
	return dong


def tim(chi_ten=None):
	"""Hoá đơn mua nháp mới về mà số lượng khác hàng đã nhận, chưa báo lần nào."""
	from vagabond import chon_phieu_nhap as cp, doi_chieu_mua as dc, nhan_du

	if not nhan_du.co_o("Purchase Invoice", O_DA_BAO):
		return []
	hom_nay = nowdate()
	loc = {"docstatus": 0, "is_return": 0, "update_stock": 0, O_DA_BAO: 0,
		"posting_date": [">=", str(add_days(hom_nay, -BAO_TRONG))]}
	if cp._co_huy():
		loc["vgb_huy"] = 0
	if chi_ten is not None:
		loc["name"] = ["in", list(chi_ten) or [""]]
	ds = frappe.get_all("Purchase Invoice", filters=loc, fields=["name", "supplier", "supplier_name", "posting_date"],
		order_by="posting_date asc, name asc", limit_page_length=0)
	if not ds:
		return []
	theo_hd = {}
	for r in frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", [d["name"] for d in ds]]},
		fields=["parent", "item_code", "item_name", "qty", "conversion_factor", "stock_uom", "amount", "pr_detail"],
		limit_page_length=0):
		theo_hd.setdefault(r["parent"], []).append(r)
	bo = set(dc._ho_so_chi_theo_hd([d["name"] for d in ds]))
	theo_ncc = cp.phieu_con_hang([d["supplier"] for d in ds])
	nhom = cp.bang_ma([r for x in theo_hd.values() for r in x], theo_ncc)
	cho = {}
	for p in nhan_du.cho_duyet():
		cho[p["supplier"]] = 1
	ra = []
	for d in ds:
		dong = theo_hd.get(d["name"]) or []
		# Đã nối phiếu thì người đã xem lệch rồi; chưa gắn mã thì chưa so được.
		if d["name"] in bo or not dong or any(r.get("pr_detail") or not r.get("item_code") for r in dong):
			continue
		dong = cp.dong_qua_kho(dong)
		hop, chon = cp.cham(dong, theo_ncc.get(d["supplier"]), d["posting_date"], nhom)
		if not chon["phieu"] or chon["kieu"] == "khop":
			continue
		bo_phieu = [p for p in hop if p["name"] in chon["phieu"]]
		gan = min(cp.cach_ngay(p["ngay"], d["posting_date"]) for p in bo_phieu)
		if gan > cp.GAN_NGAY and (getdate(hom_nay) - getdate(d["posting_date"])).days < cp.CHO_NGAY:
			# Kho có thể chưa kịp nhập phiếu của chính chuyến này.
			continue
		if dc._dieu_chinh(d["name"]).get("la_dieu_chinh"):
			continue
		can, _t = cp.can_cua_hoa_don(dong, nhom)
		nhan = {}
		for p in bo_phieu:
			for m, v in p["con"].items():
				nhan[m] = nhan.get(m, 0.0) + v
		dp = [r for p in bo_phieu for r in p["goc"]["dong"] if flt(r.get("con_ngoai")) > EPS]
		ten = {}
		for r in dong:
			ten.setdefault(nhom.get(r["item_code"], r["item_code"]), {"ten": r.get("item_name"), "dvt": r.get("stock_uom")})
		lech = mon_lech(can, nhan, gom_giao(gan_sl_giao(dp), nhom), ten)
		if lech:
			ra.append({"hd": d["name"], "ten_ncc": d["supplier_name"] or d["supplier"], "mon": lech,
				"cho_duyet": cho.get(d["supplier"], 0)})
	return ra


def bao(chi_ten=None):
	"""Lịch 08:50: một tin cho Thu mua, mỗi hoá đơn báo đúng một lần. Nhiều hơn HD_TOI_DA
	tờ thì phần còn lại sang hôm sau, không cắt rồi coi như đã báo."""
	from vagabond import tin_kho

	ds = tim(chi_ten)[:HD_TOI_DA]
	if ds and tin_kho.bao_lech_phieu_giao(ds):
		for o in ds:
			frappe.db.set_value("Purchase Invoice", o["hd"], O_DA_BAO, 1, update_modified=False)
	return ds
