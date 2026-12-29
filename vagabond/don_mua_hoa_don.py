"""v1186: đơn mua đã có hoá đơn tới đâu, MỘT nguồn cho màn Đơn mua, danh sách và cảnh báo trả trước.

Uyên báo 29/12/2026: phiếu nhập đã nối hoá đơn mà màn Đơn mua vẫn ghi "chưa có hoá đơn nào". ERPNext chỉ cộng per_billed
khi dòng hoá đơn mang mã đơn mua, còn màn Đối chiếu mua nối hoá đơn vào PHIẾU NHẬP. Ở đây đọc cả hai đường.

Chỉ ĐỌC. Cố ý không ghi mã đơn mua vào dòng hoá đơn: ERPNext tính phần trăm theo TIỀN nên hoá đơn rẻ hơn giá đặt vẫn báo
thiếu, và có mã đó thì ERPNext chặn ghi sổ dòng vượt quá mức cho phép (nay 10%) với người không có vai được vượt. Chứng từ
đã ghi sổ thì không sửa.
"""

import frappe
from frappe.utils import flt

PO = "Purchase Order"
PI = "Purchase Invoice"


def tinh(dong_don, dong_hd):
	"""{đơn: phần trăm đã có hoá đơn}. THUẦN.

	dong_don: [{don, dong, ton, tien}] từng dòng đơn mua, ton là số lượng theo đơn vị kho.
	dong_hd: [{don, dong, ton}] từng dòng hoá đơn đã ghi sổ; trả hàng thì ton âm.
	Tính theo SỐ LƯỢNG, không theo tiền: nhà cung cấp xuất hoá đơn rẻ hơn giá đặt thì đơn vẫn là đủ hoá đơn. Mỗi dòng đếm
	tối đa bằng số đặt, để món thừa không bù cho món thiếu.
	"""
	da = {}
	for r in dong_hd or ():
		k = (r.get("don"), r.get("dong"))
		da[k] = da.get(k, 0.0) + flt(r.get("ton"))
	theo = {}
	for r in dong_don or ():
		theo.setdefault(r.get("don"), []).append(r)
	ra = {}
	for don, ds in theo.items():
		# Đơn toàn hàng tặng (0 đ) thì cân theo số dòng.
		co_tien = any(flt(r.get("tien")) > 0 for r in ds)
		tong = duoc = 0.0
		for r in ds:
			dat = flt(r.get("ton"))
			nang = max(flt(r.get("tien")), 0.0) if co_tien else 1.0
			if dat <= 0 or not nang:
				continue
			tong += nang
			duoc += nang * min(max(da.get((don, r.get("dong")), 0.0) / dat, 0.0), 1.0)
		ra[don] = round(duoc * 100.0 / tong, 2) if tong else 0.0
	return ra


def _dong_hoa_don(cac_don):
	"""Dòng hoá đơn mua của các đơn, qua mã đơn trên dòng hoặc qua dòng phiếu nhập. Mỗi dòng hoá đơn chỉ ra một lần."""
	huy = "and ifnull(pi.vgb_huy, 0) = 0" if frappe.db.has_column(PI, "vgb_huy") else ""
	cot = "pii.name, pii.parent as hoa_don, pi.docstatus, pi.is_return, pii.stock_qty as ton"
	thang = frappe.db.sql("""select {0}, pii.purchase_order as don, pii.po_detail as dong
		from `tabPurchase Invoice Item` pii join `tabPurchase Invoice` pi on pi.name = pii.parent
		where pii.purchase_order in %(ds)s and pi.docstatus < 2 {1}""".format(cot, huy), {"ds": cac_don}, as_dict=True)
	co = {r.name for r in thang}
	qua = frappe.db.sql("""select {0}, pri.purchase_order as don, pri.purchase_order_item as dong
		from `tabPurchase Receipt Item` pri join `tabPurchase Invoice Item` pii on pii.pr_detail = pri.name
		join `tabPurchase Invoice` pi on pi.name = pii.parent
		where pri.purchase_order in %(ds)s and pri.docstatus = 1 and pi.docstatus < 2 {1}""".format(cot, huy),
		{"ds": cac_don}, as_dict=True)
	return thang + [r for r in qua if r.name not in co]


def doc(cac_don):
	"""{đơn: {phan_tram, hoa_don, hoa_don_nhap}}. Hai câu hỏi cho hoá đơn, một câu cho dòng đơn, dù bao nhiêu đơn."""
	cac_don = sorted({d for d in cac_don or () if d})
	if not cac_don:
		return {}
	ra = {d: {"phan_tram": 0.0, "hoa_don": [], "hoa_don_nhap": []} for d in cac_don}
	ds = [r for r in _dong_hoa_don(cac_don) if r.don in ra]
	for r in ds:
		o = ra[r.don]["hoa_don" if r.docstatus == 1 else "hoa_don_nhap"]
		if r.hoa_don not in o:
			o.append(r.hoa_don)
	co = sorted(d for d in cac_don if ra[d]["hoa_don"])
	if co:
		dong = frappe.get_all("Purchase Order Item", filters={"parent": ["in", co], "parenttype": PO},
			fields=["name", "parent", "stock_qty", "amount"], limit_page_length=0)
		for d, pt in tinh([{"don": r.parent, "dong": r.name, "ton": r.stock_qty, "tien": r.amount} for r in dong],
				[r for r in ds if r.docstatus == 1]).items():
			ra[d]["phan_tram"] = pt
	for o in ra.values():
		o["hoa_don"].sort()
		o["hoa_don_nhap"].sort()
	return ra


def phan_tram(per_billed, theo_don):
	"""Phần trăm đã có hoá đơn của một đơn: lấy số lớn hơn giữa ERPNext và phần đọc qua phiếu nhập. THUẦN."""
	return max(flt(per_billed), flt((theo_don or {}).get("phan_tram")))
