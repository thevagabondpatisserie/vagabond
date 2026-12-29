# -*- coding: utf-8 -*-
"""v1148: hai phiếu xin cùng một món về cùng một kho lên MỘT dòng đơn mua.

Thu mua xin 28/12/2026: Pastry xin 48 hộp sữa, Baker xin 48 hộp, đơn mua ra hai dòng, kho phải nhập
hai dòng và kế toán nối hoá đơn hai dòng trong khi nhà cung cấp chỉ ghi một dòng 96 hộp.

ERPNext chỉ cho một dòng đơn mua nối về MỘT dòng phiếu xin, và không cho đặt quá số của dòng đó. Nên
dòng gộp để trống hai ô nối của lõi, phần của từng phiếu ghi ở ô ẩn `vgb_gop_phieu` trên chính dòng
đơn: [[dòng phiếu xin, phiếu, lượng theo đơn vị kho], ...]. Tệp này là nơi DUY NHẤT đọc và ghi ô đó.
Số đã đặt, đã nhận, trạng thái phiếu xin và số đang xin ở kho được tính lại từ hai nguồn: dòng đơn nối
thẳng và dòng đơn gộp. Không ghi sổ kho, không ghi tiền."""
import json

import frappe
from frappe.utils import cint, flt

from vagabond.dac_diem_hang import O as O_DD
from vagabond.ten_hang_ncc import O_HANG

EPS = 0.0001
O_GOP = "vgb_gop_phieu"
TRUONG_MOI = {
	"Purchase Order Item": [
		{"fieldname": O_GOP, "label": "Gộp từ các phiếu xin", "fieldtype": "Long Text", "insert_after": "material_request_item",
			"hidden": 1, "read_only": 1, "print_hide": 1, "no_copy": 1},
	],
}


# ================================================================== THUẦN


def doc_o(v):
	"""Đọc ô gộp thành [(dòng phiếu xin, phiếu, lượng)]. Ô trống hay hỏng thì rỗng. THUẦN."""
	try:
		return [(str(a), str(b), flt(c)) for a, b, c in json.loads(v or "[]")]
	except (TypeError, ValueError):
		return []


def gop(cac_dong):
	"""Gộp các dòng sắp lên đơn cùng món, đơn vị, hệ số, kho, giá, tên hàng nhà cung cấp và nhãn hiệu. THUẦN.

	cac_dong: dict dòng đơn mua đã nối `material_request`, `material_request_item`. Dòng đứng một mình giữ
	nguyên nối của lõi. Dòng gộp lấy ngày cần sớm nhất."""
	ra, theo = [], {}
	for d in cac_dong:
		k = tuple(d.get(o) or "" for o in ("item_code", "uom", "conversion_factor", "warehouse", "rate", O_HANG, O_DD))
		if k in theo:
			theo[k].append(d)
		else:
			theo[k] = [d]
			ra.append(theo[k])
	kq = []
	for nhom in ra:
		x = dict(nhom[0])
		if len(nhom) > 1:
			cf = flt(x.get("conversion_factor")) or 1
			x["qty"] = round(sum(flt(d["qty"]) for d in nhom), 6)
			x["schedule_date"] = min(d["schedule_date"] for d in nhom)
			x[O_GOP] = json.dumps([[d["material_request_item"], d["material_request"], round(flt(d["qty"]) * cf, 6)] for d in nhom])
			x["material_request"] = x["material_request_item"] = None
		kq.append(x)
	return kq


def rai(phan, tong):
	"""Chia `tong` cho từng phiếu theo thứ tự, phiếu trước đủ rồi tới phiếu sau, phần dư về phiếu cuối.
	Trả {dòng phiếu xin: lượng}. THUẦN."""
	con, ra = flt(tong), {}
	for i, (ten, _p, sl) in enumerate(phan):
		lay = con if i == len(phan) - 1 else min(sl, con)
		con = round(con - lay, 6)
		ra[ten] = round(ra.get(ten, 0) + lay, 6)
	return ra


def chia_lai(phan, tong, con):
	"""Chia `tong` cho các phiếu, không phiếu nào quá số còn được đặt `con`: giữ phần đã ghi trước, thiếu thì lấy
	thêm ở phiếu còn chỗ theo thứ tự. Trả danh sách để ghi lại ô gộp, bỏ phiếu không còn phần. THUẦN."""
	cu, phieu = {}, {}
	for t, p, sl in phan:
		cu[t], phieu[t] = cu.get(t, 0) + sl, p
	thieu, ra = flt(tong), dict.fromkeys(cu, 0.0)
	for tran in (cu, None):
		for t in cu:
			muc = max(con.get(t, 0), 0) if tran is None else min(tran[t], max(con.get(t, 0), 0))
			lay = max(min(thieu, muc - ra[t]), 0)
			ra[t] += lay
			thieu -= lay
	return [[t, phieu[t], round(sl, 6)] for t, sl in ra.items() if sl > EPS]


def phan_tram(cap):
	"""cap: [(đã có, cần)]. Phần trăm theo phép của lõi: mỗi dòng không tính quá số cần. THUẦN."""
	can = sum(flt(c) for _d, c in cap)
	return round(sum(min(flt(d), flt(c)) for d, c in cap) / can * 100, 6) if can else 0.0


# ================================================================== Đọc


def _dong_gop(ma, da_ghi_so=False, cong_ty=None):
	"""Dòng đơn mua gộp còn hiệu lực của các món. da_ghi_so: chỉ đơn đã xác nhận, đúng phép đếm của lõi."""
	if not ma:
		return []
	tham_doc = dict({"ma": tuple(ma)}, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	return frappe.db.sql("""select poi.name, poi.parent, poi.stock_qty, poi.received_qty * poi.conversion_factor as nhan, poi.`{o}` as o
		from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
		where poi.item_code in %(ma)s and coalesce(poi.`{o}`, '') != '' and {dk}""".format(o=O_GOP,
			dk="po.docstatus = 1" if da_ghi_so else "po.docstatus < 2 and coalesce(po.vgb_huy, 0) = 0") + (" and po.company = %(cong_ty)s" if cong_ty is not None else ""),
		tham_doc, as_dict=True)


def da_dat(ma, da_ghi_so=False, cot="stock_qty", cong_ty=None):
	"""{dòng phiếu xin: lượng nằm trong các dòng gộp, theo đơn vị kho}."""
	ra = {}
	for r in _dong_gop(ma, da_ghi_so, cong_ty=cong_ty):
		for ten, sl in rai(doc_o(r.o), r[cot]).items():
			ra[ten] = ra.get(ten, 0) + sl
	return ra


def phieu_cua_don(cac_don):
	"""[(đơn, món, phiếu xin)] của các dòng gộp, để nơi đọc bộ phận xin không sót."""
	if not cac_don:
		return []
	return [(r.parent, r.item_code, p) for r in frappe.get_all("Purchase Order Item",
		filters={"parent": ["in", list(cac_don)], O_GOP: ["is", "set"]}, fields=["parent", "item_code", O_GOP + " as o"],
		order_by="idx", limit_page_length=0) for _t, p, _s in doc_o(r.o)]


def con_don(phieu, da_ghi_so=False):
	"""Đơn mua gộp còn hiệu lực đang giữ phần của phiếu xin này, hoặc rỗng."""
	ma = frappe.get_all("Material Request Item", filters={"parent": phieu}, pluck="item_code", limit_page_length=0)
	return next((r.parent for r in _dong_gop(sorted(set(ma)), da_ghi_so) if any(p == phieu for _t, p, _s in doc_o(r.o))), "")


# ================================================================== Ghi lại phần của phiếu xin


def _tinh_lai(theo_phieu, don="", xac_nhan=False):
	"""theo_phieu: {phiếu: [dòng phiếu xin]}. Tính lại đã đặt, đã nhận rồi trạng thái phiếu và số đang xin ở kho.

	Khoá phiếu xin TRƯỚC rồi mới đọc số, để hai người xác nhận hai đơn cùng lúc không ghi đè số của nhau.
	don: đơn mua đang có hiệu lực vừa ghi, thì tổng mọi đơn không được quá số Thu mua duyệt
	(số duyệt cộng dồn các đợt, xem gom_mua._ghi_duyet).
	xac_nhan: đúng bước xác nhận, thì phiếu xin phải còn hiệu lực. Lõi tự chặn hai điều này cho dòng nối thẳng."""
	from vagabond.duyet_ycmh import _so

	for phieu in sorted(theo_phieu):
		mr = frappe.get_doc("Material Request", phieu, for_update=True)
		if xac_nhan and (mr.docstatus != 1 or mr.status == "Stopped"):
			frappe.throw("Phiếu xin %s đã huỷ hoặc đã dừng nên chưa xác nhận được đơn %s. Bỏ dòng gộp có phiếu này rồi chốt lại ở màn Gom yêu cầu mua."
				% (phieu, don))
		if mr.docstatus != 1:
			continue
		ten = set(theo_phieu[phieu])
		dong = [r for r in mr.items if r.name in ten]
		ma = sorted({r.item_code for r in dong})
		dat, nhan = da_dat(ma, True), da_dat(ma, True, "nhan")
		for r in dong:
			thang = [flt(frappe.db.sql("select sum(stock_qty) from `tab%s` where material_request_item = %%s and docstatus = 1" % dt, r.name)[0][0])
				for dt in ("Purchase Order Item", "Purchase Receipt Item")]
			da = round(thang[0] + dat.get(r.name, 0), 6)
			tran = flt(r.get("sl_duyet")) * (flt(r.conversion_factor) or 1)
			if don and da > tran + EPS:
				frappe.throw("%s: thu mua chỉ duyệt phiếu %s %s %s nhưng các đơn mua cộng lại %s. Giảm số ở đơn %s."
					% (r.item_name or r.item_code, phieu, _so(tran), r.stock_uom or "", _so(da), don))
			r.db_set({"ordered_qty": da, "received_qty": round(thang[1] + nhan.get(r.name, 0), 6)},
				update_modified=False)
		mr.db_set({"per_ordered": phan_tram([(r.ordered_qty, r.stock_qty) for r in mr.items]),
			"per_received": phan_tram([(r.received_qty, r.stock_qty) for r in mr.items])}, update_modified=False)
		if mr.status != "Stopped":
			mr.set_status(update=True)
		mr.update_requested_qty([r.name for r in dong])


def _gom_phieu(cac_o):
	ra = {}
	for o in cac_o:
		for ten, phieu, _s in doc_o(o):
			ra.setdefault(phieu, []).append(ten)
	return ra


def khi_doi_don(doc, method=None):
	"""Đơn mua xác nhận, huỷ hay sửa số sau xác nhận. Chạy SAU lõi: lõi vừa ghi số đã đặt chỉ theo dòng nối
	thẳng, nên dòng phiếu xin nào còn phần nằm ở đơn gộp thì cũng phải tính lại."""
	hieu_luc = cint(doc.get("docstatus")) == 1
	theo = _gom_phieu(r.get(O_GOP) for r in doc.items)
	thang = {r.material_request_item: r.material_request for r in doc.items if r.get("material_request_item")}
	if thang:
		con = da_dat(sorted({r.item_code for r in doc.items if r.get("material_request_item")}), True)
		for ten, phieu in thang.items():
			if ten in con:
				theo.setdefault(phieu, []).append(ten)
	_tinh_lai(theo, doc.name if hieu_luc else "", hieu_luc and method == "on_submit")


def khi_doi_phieu_nhap(doc, method=None):
	"""Phiếu nhập ghi sổ hay huỷ: phần đã nhận của dòng đơn gộp chia về từng phiếu xin."""
	po = sorted({r.purchase_order_item for r in doc.items if r.get("purchase_order_item")})
	theo = _gom_phieu(frappe.get_all("Purchase Order Item", filters={"name": ["in", po], O_GOP: ["is", "set"]}, pluck=O_GOP,
		limit_page_length=0)) if po else {}
	thang = {r.material_request_item: r.material_request for r in doc.items if r.get("material_request_item")}
	if thang:
		con = da_dat(sorted({r.item_code for r in doc.items if r.get("material_request_item")}), True)
		for ten, phieu in thang.items():
			if ten in con:
				theo.setdefault(phieu, []).append(ten)
	_tinh_lai(theo)


def giu_phieu_xin(doc, method=None):
	"""Huỷ phiếu xin đang có đơn mua: lõi tự chặn khi dòng đơn nối thẳng, dòng gộp thì phải tự chặn cùng luật."""
	don = con_don(doc.name, True)
	if don:
		frappe.throw("Phiếu %s đã lên đơn mua %s. Huỷ đơn mua đó trước rồi mới huỷ được phiếu xin." % (doc.name, don))


def theo_so_duyet(doc, method=None):
	"""Dòng gộp cũng phải theo số Thu mua duyệt, như dòng nối thẳng (duyet_ycmh.dong_bo_don_mua_theo_duyet).

	Đơn nháp thì hạ số và báo; lúc xác nhận thì chặn, vì phiếu xin có thể vừa đổi sau khi lưu nháp."""
	from vagabond.duyet_ycmh import _da_duyet, _so

	cac = {p[0] for r in doc.get("items") or [] for p in doc_o(r.get(O_GOP))}
	if not cac or cint(doc.get("docstatus")) > 1:
		return
	xin = {m.name: m for m in frappe.get_all("Material Request Item", filters={"name": ["in", sorted(cac)]},
		fields=["name", "item_code", "sl_duyet", "nguoi_duyet_dong", "conversion_factor"], limit_page_length=0)}
	# Số duyệt là của CẢ dòng phiếu xin: trừ phần ở dòng nối thẳng trước, rồi trừ dần qua từng dòng gộp.
	con = {t: flt(m.sl_duyet) * (flt(m.conversion_factor) or 1) for t, m in xin.items()}
	for r in doc.get("items") or []:
		if r.get("material_request_item") in con:
			con[r.material_request_item] -= flt(r.qty) * (flt(r.conversion_factor) or 1)
	for r in doc.get("items") or []:
		phan = doc_o(r.get(O_GOP))
		if not phan:
			continue
		ten = r.get("item_name") or r.item_code
		if any(xin[t].item_code != r.item_code for t, _p, _s in phan if t in xin):
			# Đổi sang món khác thì dòng này không còn là phần của phiếu xin nào.
			r.set(O_GOP, None)
			continue
		if any(t not in xin or not _da_duyet(xin[t]) for t, _p, _s in phan):
			frappe.throw("%s chưa được thu mua duyệt. Mở màn Gom yêu cầu mua, bấm Chốt đơn cho nhà cung cấp đó là có đơn mua." % ten)
		cf = flt(r.conversion_factor) or 1
		cho = sum(max(con[t], 0) for t in {p[0] for p in phan})
		if cho <= EPS:
			frappe.throw("%s: số thu mua duyệt đã nằm hết ở các dòng khác của đơn, hoặc đã bị từ chối. Bỏ dòng này khỏi đơn." % ten)
		if flt(r.qty) * cf > cho + EPS:
			if cint(doc.get("docstatus")):
				frappe.throw("%s: thu mua chỉ duyệt %s nhưng đơn đang đặt %s. Lưu lại đơn để máy hạ số rồi xác nhận."
					% (ten, _so(round(cho / cf, 6)), _so(r.qty)))
			cu, r.qty = r.qty, round(cho / cf, 6)
			frappe.msgprint("Hạ %s từ %s xuống %s theo số thu mua duyệt" % (ten, _so(cu), _so(r.qty)), indicator="orange")
		moi = chia_lai(phan, flt(r.qty) * cf, con)
		for t, _p, sl in moi:
			con[t] -= sl
		r.set(O_GOP, json.dumps(moi))
