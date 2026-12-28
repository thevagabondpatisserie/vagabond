# -*- coding: utf-8 -*-
"""v1035: dòng đơn mua để giá 0 đ thì điền giá lần mua trước.

Anh Việt chọn ngày 24/12/2026 ("Ba việc, anh vẫn bấm duyệt"). Đơn mua không giá
kéo theo phiếu nhập kho 0 đ, rồi màn Rà hồ sơ so hoá đơn với phiếu nhập 0 đ và
báo lệch oan. Đặt ở hook của Đơn mua hàng để mọi đường lập đơn (app, Desk, máy
gom) đều được điền, không phải sửa từng màn.

Giá điền là giá TẠM: đơn giá trước thuế trên hoá đơn mua ĐÃ GHI SỔ gần nhất của
đúng món, ưu tiên cùng nhà cung cấp, đổi về đơn vị của dòng. Công nợ và giá vốn
vẫn theo hoá đơn thật, đơn mua không ghi sổ.

KHÔNG điền, để nguyên 0 đ:
  - dòng Hàng tặng;
  - đơn soạn từ báo giá: người soạn đã xem giá từng dòng;
  - dòng đã có trong đơn từ lần lưu trước: người lập xem rồi vẫn để 0 (hàng mẫu)
    thì hệ thống không điền lại;
  - giá lần trước lệch từ 10 lần so với giá mua đang khai: một trong hai đang
    sai đơn vị (giá cả gói ghi thành giá một gram), phải có người xem;
  - món chưa mua lần nào trong một năm, hoặc các lần mua trước là hàng khác hạng
    (món hạng F50 mà hoá đơn ghi MOK4, xem ten_hang_ncc.khac_hang);
  - thuế của đơn đã gồm trong giá (Codex #1008): giá trên hoá đơn trước là giá
    trước thuế, điền vào ô giá đã gồm thuế thì tiền hàng bị hụt mất phần thuế.
Ba trường hợp cuối thì nhắc người lập. Không chặn lưu đơn.

ERPNext tự lấy Bảng giá mua cho dòng CHƯA có ô giá bảng, SAU hook này. Dòng đang
nghi sai đơn vị hoặc đơn có thuế đã gồm trong giá thì khai luôn giá bảng 0 để nó
không điền chính con số vừa từ chối (bench #1008). Món chưa mua lần nào thì vẫn
để nó lấy Bảng giá mua, nên câu nhắc chỉ nói dòng còn 0 SAU khi lưu.
"""

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

from vagabond.thue_don_mua import O_CHON, O_GOM

SO_NGAY = 365
LECH_LAN = 10.0


# ------------------------------------------------------------------ THUẦN


def la_dong_moi(r, cu):
	"""Dòng chưa có trong lần lưu trước, hoặc vừa đổi sang món khác. THUẦN.

	cu: {tên dòng: mã món} của lần lưu trước."""
	ten = r.get("name")
	return not ten or ten not in cu or cu[ten] != r.get("item_code")


def can_dien(r):
	"""Dòng có món, không phải hàng tặng, chưa có giá nào. THUẦN."""
	return bool(r.get("item_code")) and not cint(r.get("is_free_item")) \
		and flt(r.get("rate")) == 0 and flt(r.get("price_list_rate")) == 0


def chon_lan(ds, ncc):
	"""Lần mua gần nhất, ưu tiên cùng nhà cung cấp. THUẦN.

	ds: [{ncc, ngay, luc, hd, gia, khac_hang}] giá theo một đơn vị kho. Lần mua hạng khác thì bỏ."""
	ds = [d for d in ds or [] if flt(d.get("gia")) > 0 and not d.get("khac_hang")]
	cung = [d for d in ds if ncc and d.get("ncc") == ncc]
	return max(cung or ds, key=lambda d: (str(d.get("ngay")), str(d.get("luc"))), default=None)


def tinh(lan, gia_khai, he_so):
	"""Giá điền cho một dòng theo đơn vị của dòng. THUẦN. Trả (giá, vì sao không điền)."""
	if not lan:
		return None, "chưa từng mua trong một năm"
	gia, khai = flt(lan["gia"]), flt(gia_khai)
	if khai > 0 and max(gia, khai) / min(gia, khai) >= LECH_LAN:
		return None, "giá lần mua trước và giá trong Bảng giá mua lệch nhau từ %d lần, có thể sai đơn vị" % LECH_LAN
	he_so = flt(he_so)
	if he_so <= 0:
		return None, "chưa có quy đổi ra đơn vị kho"
	return gia * he_so, ""


def gia_gom_thue(dong_thue):
	"""Đơn có dòng thuế nào khai "đã gồm trong giá" không. THUẦN."""
	return any(cint(t.get("included_in_print_rate")) for t in dong_thue or [])


def _so(v):
	v = flt(v, 2)
	chu = "{:,.2f}".format(v).rstrip("0").rstrip(".")
	return chu.replace(",", "_").replace(".", ",").replace("_", ".")


# --------------------------------------------------------------- CHẠM HỆ


def _lan_mua(ma, cong_ty):
	"""Các lần mua đã ghi sổ của từng món: {mã: [{ncc, ngay, luc, hd, gia}]}."""
	from vagabond import ten_hang_ncc

	ra, mon = {}, ten_hang_ncc.ten_de_so(ma)
	for r in frappe.db.sql(
			"""select i.item_code, i.ten_hang_ncc, i.parent, i.stock_qty, i.base_net_amount, p.supplier, p.posting_date, p.creation
			from `tabPurchase Invoice Item` i join `tabPurchase Invoice` p on p.name = i.parent
			where p.docstatus = 1 and p.is_return = 0 and p.company = %s and p.posting_date >= %s
			and i.item_code in %s and i.stock_qty > 0 and i.base_net_amount > 0""",
			(cong_ty, add_days(nowdate(), -SO_NGAY), tuple(ma)), as_dict=True):
		ra.setdefault(r.item_code, []).append({"ncc": r.supplier, "ngay": r.posting_date, "luc": r.creation,
			"hd": r.parent, "gia": flt(r.base_net_amount) / flt(r.stock_qty),
			"khac_hang": ten_hang_ncc.khac_hang(mon.get(r.item_code), r.ten_hang_ncc)})
	return ra


def _dong_thue(doc):
	"""Dòng thuế đơn SẼ dùng. Bảng thuế còn trống thì ERPNext điền sau hook này, từ mẫu
	trên đơn hoặc mẫu mặc định của công ty (AccountsController.set_taxes), nên đọc trước mẫu đó."""
	if doc.get("taxes"):
		return doc.get("taxes")
	mau = doc.get("taxes_and_charges") or frappe.db.get_value("Purchase Taxes and Charges Template",
		{"is_default": 1, "company": doc.company}, "name")
	return frappe.get_all("Purchase Taxes and Charges", filters={"parenttype": "Purchase Taxes and Charges Template",
		"parent": mau}, fields=["included_in_print_rate"]) if mau else []


def _he_so(r):
	"""Một đơn vị của dòng bằng bao nhiêu đơn vị kho. Lúc này ERPNext chưa điền hệ số cho đơn lập trên máy chủ."""
	if flt(r.get("conversion_factor")) > 0:
		return flt(r.conversion_factor)
	kho = frappe.get_cached_value("Item", r.item_code, "stock_uom")
	if not r.get("uom") or r.uom == kho:
		return 1.0
	return flt(frappe.db.get_value("UOM Conversion Detail", {"parenttype": "Item", "parent": r.item_code, "uom": r.uom}, "conversion_factor"))


def dien_gia_trong(doc, method=None):
	"""Hook before_validate của Đơn mua hàng."""
	if doc.flags.get("vgb_gia_da_xem"):
		# Đơn soạn từ báo giá: người soạn đã xem từng đơn giá và tổng, 0 đ là món tặng thật.
		return
	if cint(doc.get("docstatus")) or cint(doc.get("is_subcontracted")):
		return
	cty_tien = frappe.get_cached_value("Company", doc.company, "default_currency") if doc.get("company") else None
	if not cty_tien or (doc.get("currency") or cty_tien) != cty_tien:
		return
	truoc = doc.get_doc_before_save()
	cu = {r.name: r.item_code for r in truoc.get("items") or []} if truoc else {}
	dong = [r for r in doc.get("items") or [] if can_dien(r) and la_dong_moi(r, cu)]
	if not dong:
		return
	from vagabond import gia_mua

	ma = sorted({r.item_code for r in dong})
	# v1056: đơn có ô chọn thuế thì bảng thuế dựng SAU hook này theo ô Giá đã gồm VAT, đọc thẳng ô đó.
	gom_thue = bool(cint(doc.get(O_GOM))) if doc.get(O_CHON) else gia_gom_thue(_dong_thue(doc))
	lan, khai = ({}, {}) if gom_thue else (_lan_mua(ma, doc.company), gia_mua.gia_kho(ma))
	da, chua = [], []
	for r in dong:
		ten = r.get("item_name") or frappe.get_cached_value("Item", r.item_code, "item_name") or r.item_code
		if gom_thue:
			r.price_list_rate = 0
			chua.append((r, "%s: đơn đang dùng thuế đã gồm trong giá, điền giá đã gồm thuế." % ten))
			continue
		l = chon_lan(lan.get(r.item_code), doc.get("supplier"))
		gia, vi_sao = tinh(l, (khai.get(r.item_code) or {}).get("gia"), _he_so(r))
		khac = any(x.get("khac_hang") for x in lan.get(r.item_code) or [])
		if khac and not l:
			vi_sao = "các lần mua trước là hàng khác hạng"
		if gia is None:
			if l or khac:
				r.price_list_rate = 0
			chua.append((r, "%s: %s." % (ten, vi_sao)))
			continue
		r.rate = flt(gia, 2)
		r.discount_percentage = r.discount_amount = 0
		da.append("%s: %s đ mỗi %s, theo hoá đơn %s ngày %s." % (ten, _so(r.rate),
			r.get("uom") or r.get("stock_uom") or "đơn vị", l["hd"], getdate(l["ngay"]).strftime("%d/%m/%Y")))
	doc.flags.vgb_gia_tam, doc.flags.vgb_gia_thieu = da, chua


def ghi_vet(doc, method=None):
	"""Hook on_update: báo người lập và ghi lên dòng thời gian giá nào là giá tạm hệ thống điền."""
	da = doc.flags.pop("vgb_gia_tam", None) or []
	chua = [c for r, c in doc.flags.pop("vgb_gia_thieu", None) or [] if not flt(r.get("rate"))]
	cau = []
	if da:
		cau.append("Dòng để giá 0 đ đã được điền giá tạm theo lần mua trước. Giá đã chốt khác thì sửa lại trên đơn.<br>- "
			+ "<br>- ".join(frappe.utils.escape_html(c) for c in da))
		doc.add_comment("Info", "Hệ thống điền giá tạm theo lần mua trước: " + " ".join(da))
	if chua:
		cau.append("Dòng còn 0 đ, cần điền giá:<br>- " + "<br>- ".join(frappe.utils.escape_html(c) for c in chua))
	if cau:
		frappe.msgprint("<br><br>".join(cau), title="Giá trên đơn mua", indicator="orange")
