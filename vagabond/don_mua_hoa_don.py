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
CHUA_DU = 99.9  # trần khi còn dòng chưa đủ, dưới mốc 99.99 mà các nơi dùng để coi là đủ


def tinh(dong_don, dong_hd):
	"""{đơn: phần trăm đã có hoá đơn}. THUẦN.

	dong_don: [{don, dong, ton, tien}] từng dòng đơn mua, ton là số lượng theo đơn vị kho.
	dong_hd: [{don, dong, ton}] từng dòng hoá đơn đã ghi sổ; trả hàng thì ton âm.
	Tính theo SỐ LƯỢNG, không theo tiền: nhà cung cấp xuất hoá đơn rẻ hơn giá đặt thì đơn vẫn là đủ hoá đơn. Mỗi dòng đếm
	tối đa bằng số đặt, để món thừa không bù cho món thiếu. Còn thiếu dù rất ít thì không bao giờ ra 100: con số này dùng để
	chặn trả trước nên không được làm tròn lên thành đủ.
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
		thieu = False
		for r in ds:
			dat = flt(r.get("ton"))
			nang = max(flt(r.get("tien")), 0.0) if co_tien else 1.0
			if dat <= 0 or not nang:
				continue
			co = min(max(da.get((don, r.get("dong")), 0.0) / dat, 0.0), 1.0)
			tong += nang
			duoc += nang * co
			thieu = thieu or co < 1 - 1e-6
		pt = round(duoc * 100.0 / tong, 2) if tong else 0.0
		ra[don] = min(pt, CHUA_DU) if thieu else pt
	return ra


def ve_quy_cach_goc(dong, can_cu):
	"""Lượng hoá đơn theo đúng quy cách lúc đặt. THUẦN. can_cu: {he_so_cu, he_so_moi, uom} của dòng phiếu nhập, hoặc None.

	Phiếu nhập ghi sai quy cách rồi được xác nhận lại (quy_cach_doi_chieu) thì hoá đơn mang hệ số mới còn đơn mua vẫn giữ hệ
	số cũ. Đơn đặt 18 hộp x 500 g, hoá đơn 9 hộp x 1.000 g là một nửa đơn, không phải đủ. Cùng đơn vị thì đếm theo số hộp,
	đúng cả với hoá đơn còn ghi hệ số cũ (như luong_da_ghi)."""
	if not can_cu or flt(can_cu.get("he_so_moi")) <= 0:
		return flt(dong.get("ton"))
	if dong.get("uom") == can_cu.get("uom"):
		return flt(dong.get("qty")) * flt(can_cu.get("he_so_cu"))
	return flt(dong.get("ton")) * flt(can_cu.get("he_so_cu")) / flt(can_cu.get("he_so_moi"))


def _can_cu(cac_dong_nhap):
	"""Căn cứ sửa quy cách đã ghi sổ của các dòng phiếu nhập."""
	if not cac_dong_nhap:
		return {}
	return {r.dong_nhap: r for r in frappe.db.sql("""select q.dong_nhap, q.he_so_cu, q.he_so_moi, pri.uom
		from `tabVagabond Quy Cach Doi Chieu` q join `tabPurchase Receipt Item` pri on pri.name = q.dong_nhap
		where q.docstatus = 1 and q.dong_nhap in %(ds)s""", {"ds": cac_dong_nhap}, as_dict=True)}


def _dong_hoa_don(cac_don):
	"""Dòng hoá đơn mua của các đơn, qua mã đơn trên dòng hoặc qua dòng phiếu nhập. Mỗi dòng hoá đơn chỉ ra một lần."""
	huy = "and ifnull(pi.vgb_huy, 0) = 0" if frappe.db.has_column(PI, "vgb_huy") else ""
	cot = "pii.name, pii.parent as hoa_don, pi.docstatus, pi.is_return, pii.stock_qty as ton, pii.qty, pii.uom, pii.pr_detail"
	thang = frappe.db.sql("""select {0}, pii.purchase_order as don, pii.po_detail as dong
		from `tabPurchase Invoice Item` pii join `tabPurchase Invoice` pi on pi.name = pii.parent
		where pii.purchase_order in %(ds)s and pi.docstatus < 2 {1}""".format(cot, huy), {"ds": cac_don}, as_dict=True)
	co = {r.name for r in thang}
	qua = frappe.db.sql("""select {0}, pri.purchase_order as don, pri.purchase_order_item as dong
		from `tabPurchase Receipt Item` pri join `tabPurchase Invoice Item` pii on pii.pr_detail = pri.name
		join `tabPurchase Invoice` pi on pi.name = pii.parent
		where pri.purchase_order in %(ds)s and pri.docstatus = 1 and pi.docstatus < 2 {1}""".format(cot, huy),
		{"ds": cac_don}, as_dict=True)
	ra = thang + [r for r in qua if r.name not in co]
	can_cu = _can_cu(sorted({r.pr_detail for r in ra if r.pr_detail}))
	for r in ra:
		r["ton"] = ve_quy_cach_goc(r, can_cu.get(r.pr_detail))
	return ra


def doc(cac_don):
	"""{đơn: {phan_tram, hoa_don, hoa_don_nhap}}. Hai câu hỏi cho hoá đơn, một câu cho quy cách, một câu cho dòng đơn, dù bao nhiêu đơn."""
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
