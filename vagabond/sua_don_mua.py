# -*- coding: utf-8 -*-
"""Thu mua sửa giá, tên hàng của một dòng đơn mua khi hàng chưa về.

Thu mua báo 28/12/2026: đơn matcha hạng F50 mang tên và giá của hạng MOK4 mà không sửa được, vì
Gom yêu cầu mua xác nhận đơn ngay lúc chốt. Đơn mua không ghi sổ kho, không ghi tiền, nên trước khi có
phiếu nhập, hoá đơn hay phiếu trả trước thì sửa thẳng trên đơn là đúng việc của Thu mua. Đã có một
trong ba thứ đó (kể cả còn nháp) thì số cũ đã chép sang chứng từ khác, không sửa ở đây.

Mọi số tổng do lõi tính lại (calculate_taxes_and_totals), tệp này không tự cộng. Mỗi lần sửa để lại
một dòng ghi chú trên đơn: ai, từ giá nào, tên nào sang giá nào, tên nào."""

import frappe
from frappe.utils import cint, flt

from vagabond import dac_diem_hang as dd
from vagabond import ten_hang_ncc as th

PO = "Purchase Order"


# ================================================================== THUẦN


def ly_do_khoa(don, lien):
	"""Vì sao đơn không sửa được, rỗng là sửa được. THUẦN.

	don: {docstatus, status, vgb_huy}. lien: [(loại, mã)] chứng từ đang nối với đơn, chưa huỷ."""
	if cint(don.get("docstatus")) == 2 or cint(don.get("vgb_huy")):
		return "Đơn này đã huỷ."
	if don.get("status") in ("Closed", "On Hold", "Delivered", "Completed"):
		return "Đơn này đã đóng."
	if lien:
		loai, ma = lien[0]
		return "Đơn đã có %s %s nên không sửa giá, tên hàng ở đây được. Cần đổi thì báo Kế toán." % (loai, ma)
	return ""


def doc_gia(v):
	"""Giá gõ trên màn, lớn hơn 0; hỏng thì None. THUẦN."""
	try:
		g = float(v)
	except (TypeError, ValueError):
		return None
	return g if 0 < g < 1e12 else None


# ============================================================ PHẦN CHẠM HỆ


def _lien(don):
	"""Phiếu nhập, hoá đơn, phiếu trả trước đang nối với đơn, kể cả nháp."""
	ra = []
	for loai, dt, loc in (("phiếu nhập", "Purchase Receipt Item", {"purchase_order": don}),
			("hoá đơn mua", "Purchase Invoice Item", {"purchase_order": don}),
			("phiếu trả trước", "Payment Entry Reference", {"reference_doctype": PO, "reference_name": don})):
		ra += [(loai, x) for x in frappe.get_all(dt, filters=dict(loc, docstatus=["<", 2]), pluck="parent", limit_page_length=1)]
	return ra


def khoa_vi(d):
	"""Câu giải thích khi đơn không sửa được, cho màn chi tiết đơn."""
	return ly_do_khoa({"docstatus": d.docstatus, "status": d.status, "vgb_huy": d.get("vgb_huy")}, _lien(d.name))


def _quyen():
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("sửa giá, tên hàng trên đơn mua")


def _dong(d, dong):
	r = next((x for x in d.get("items") if x.name == dong), None)
	if not r:
		frappe.throw("Dòng này không còn trên đơn. Tải lại màn.")
	return r


def _ngoai_te(d):
	return bool(d.get("currency")) and d.currency != frappe.get_cached_value("Company", d.company, "default_currency")


def _lua(d, r):
	"""Tên hàng của đúng nhà cung cấp, đúng cỡ của đơn vị trên dòng."""
	return [o for o in th.lua_chon([r.item_code]).get(r.item_code) or []
		if o["ncc"] == d.supplier and th.dung_quy_cach(o, r.uom, r.conversion_factor, r.stock_uom)]


def _dang_ghi(d, r):
	"""Ba ô người bấm thấy lúc mở hộp: chữ trên dòng, đơn cũ còn trống thì phần hệ thống điền được."""
	return str(r.get(dd.O) or "") or dd.tinh([dd.cua_dong(r, d.supplier)])[0]


@frappe.whitelist()
def xem(don, dong):
	"""Các tên hàng chọn được cho một dòng, giá theo đơn vị của dòng và theo cách đơn ghi giá: giá lần mua
	trước là giá trước thuế, đơn ghi giá đã gồm VAT thì cộng thuế của món vào. Đơn ngoại tệ thì
	giá để 0, màn giữ nguyên giá đang ghi: giá lần mua trước là tiền đồng, cùng luật gia_don_mua (Codex #1159)."""
	from vagabond.gia_don_mua import gia_gom_thue
	from vagabond.thue_don_mua import he_so_gom

	_quyen()
	d = frappe.get_doc(PO, don)
	vi = khoa_vi(d)
	if vi:
		frappe.throw(vi)
	r = _dong(d, dong)
	lua = _lua(d, r)
	chu = dd.tinh([dict(dd.cua_dong(r, d.supplier), hang=o["ten"], hieu=o.get("hieu")) for o in lua])
	qc = dd.qc_bao_bi([r.item_code])
	he_so = 0 if _ngoai_te(d) else flt(r.conversion_factor) * (he_so_gom(d.get("taxes"), r.get("item_tax_rate")) or 0)
	return {"gom": int(gia_gom_thue(d.get("taxes"))), "dd": _dang_ghi(d, r), "dd_sua": 0 if qc else 1, "qc": qc.get(r.item_code), "hang": [{"ten": o["ten"], "gia": flt(o["gia"] * he_so, 6), "ngay": o["ngay"],
		"khac_hang": o["khac_hang"], "hieu": o.get("hieu"), "moi": o.get("moi") or 0, "dd": o["dd"] if o.get("moi") else c} for o, c in zip(lua, chu)]}


@frappe.whitelist(methods=["POST"])
def sua(don, dong, gia, ten="", gia_cu=None, ten_cu="", dac_diem=None, hieu=None, moi=None, them=0, quy_cach=None):
	"""Ghi giá (theo đơn vị của dòng) và tên hàng mới. `gia_cu`, `ten_cu` là số người bấm đang nhìn.
	`dac_diem`: các ô Nhãn hiệu, Xuất xứ, Quy cách người bấm đã sửa (dac_diem_hang.doc_gui); nhớ cho các đơn sau.
	`hieu`: nhãn hiệu đã chọn khi tên hàng có nhiều nhãn hiệu. `them` 1: ghi thêm nhãn hiệu khác cùng tên này.
	`moi` 1: hàng chưa có hoá đơn, `ten` trống, ba ô ghi trên dòng; 0: không ghi tên hàng; không gửi: giữ như đang ghi.
	`quy_cach` [chữ lúc mở, chữ mới]: ô Quy cách của mã bao bì, ghi vào mã hàng.
	Trả `nho` 0 khi tên hàng chưa nối nên chưa nhớ được."""
	_quyen()
	if not frappe.db.sql("select name from `tabPurchase Order` where name = %s for update", don):
		frappe.throw("Không tìm thấy đơn mua %s." % don)
	d = frappe.get_doc(PO, don)
	vi = khoa_vi(d)
	if vi:
		frappe.throw(vi)
	r = _dong(d, dong)
	gia_moi = doc_gia(gia)
	if gia_moi is None:
		frappe.throw("Giá mua chưa đúng, gõ số lớn hơn 0.")
	cu, hang_cu = flt(r.rate), str(r.get(th.O_HANG) or "")
	if gia_cu is not None and abs(flt(gia_cu) - cu) > 1e-6 or th.khoa(ten_cu) != th.khoa(hang_cu):
		frappe.throw("Dòng này vừa có người sửa. Tải lại màn rồi sửa lại.")
	ten, dd_cu = str(ten or "").strip(), str(r.get(dd.O) or "")
	bao_bi, hang_moi, o = dd.qc_bao_bi([r.item_code]), dd.bo_hang_moi(dd_cu, hang_cu), None
	gui = None if bao_bi else dd.hoac_chan(dd.doc_gui, dac_diem)
	la_moi = not ten and not bao_bi and (bool(cint(moi)) if moi is not None else bool(hang_moi))
	doi_hieu = hieu is not None and th.khoa(hieu) != th.khoa(dict(dd.doc(dd_cu)).get(dd.HIEU))
	if ten and (th.khoa(ten) != th.khoa(hang_cu) or doi_hieu):
		o = th.tim(_lua(d, r), ten, d.supplier, hieu)
		if not o:
			frappe.throw("Tên hàng \"%s\" không còn trong danh sách của món này. Tải lại màn rồi chọn lại." % ten)
		ten = o["ten"]
	elif ten:
		ten = hang_cu
	da_nho = True
	if la_moi:
		# Vừa bấm Đổi (có `hieu`) thì màn gửi đủ ba ô của lựa chọn: hai hàng mới có thể cùng nhãn hiệu, khác quy cách (Codex #1208).
		nen = hang_moi if hang_moi and hieu is None else {}
		nguoi = dd.hoac_chan(dd.ghep, nen, gui or {})
		if not nguoi[dd.HIEU]:
			frappe.throw("Ghi Nhãn hiệu của hàng mới rồi lưu.")
		r.set(th.O_HANG, "")
		dd_moi = dd.viet(list(nguoi.items()))
	else:
		gui = gui if ten else None
		hien = _dang_ghi(d, r) if gui and not o else ""
		r.set(th.O_HANG, ten)
		dong = dd.cua_dong(r, d.supplier)
		if o:
			dong["hieu"] = o.get("hieu")
		if gui and o:
			hien = dd.tinh([dong])[0]
		hien = dict(dd.doc(hien))
		if gui and cint(them):
			nguoi = {dd.HIEU: "", dd.XU: "", dd.CACH: "", **{n: v[1] for n, v in gui.items()}}
		else:
			nguoi = dd.hoac_chan(dd.ghep, hien, gui) if gui else None
		if gui:
			da_nho = dd.hoac_chan(dd.nho, d.supplier, ten, gui, hien, False, bool(cint(them)))
		if quy_cach and bao_bi:
			qc = frappe.parse_json(quy_cach)
			if not isinstance(qc, list) or len(qc) != 2:
				frappe.throw("Quy cách gửi lên chưa đọc được. Tải lại màn rồi sửa lại.")
			dd.ghi_quy_cach(r.item_code, qc[0], qc[1])
		tinh_lai = nguoi or o or ten != hang_cu or (quy_cach and bao_bi) or (hang_moi and moi is not None)
		dd_moi = dd.tinh([dict(dong, nguoi=nguoi)])[0] if tinh_lai else dd_cu
		if gui and cint(them) and not nguoi[dd.HIEU]:
			frappe.throw("Ghi nhãn hiệu mới rồi lưu.")
	if abs(gia_moi - cu) <= 1e-6 and ten == hang_cu and dd_moi == dd_cu and not gui:
		return {"ok": 1, "doi": 0}
	r.set(dd.O, dd_moi)
	r.description = th.mo_ta_moi(r.get("description"), ten)
	# Giá Thu mua chốt là giá cuối: bỏ giá bảng, chiết khấu cũ để lõi không tính ngược lại giá sai.
	r.update({"rate": gia_moi, "price_list_rate": gia_moi, "discount_percentage": 0, "discount_amount": 0, "margin_type": "",
		"margin_rate_or_amount": 0, "rate_with_margin": 0, "pricing_rules": ""})
	d.flags.ignore_permissions = True
	if d.docstatus == 1:
		_ghi_don_da_xac_nhan(d)
	else:
		d.save()
	le, dv = (2, d.currency) if _ngoai_te(d) else (0, "đ")
	so = lambda v: frappe.utils.fmt_money(v, precision=le)  # noqa: E731
	d.add_comment("Info", "Sửa dòng %s: giá %s thành %s %s mỗi %s, tên hàng \"%s\" thành \"%s\"%s."
		% (r.idx, so(cu), so(gia_moi), dv, r.uom, frappe.utils.escape_html(hang_cu or "không ghi"), frappe.utils.escape_html(ten or "không ghi"),
			"; " + frappe.utils.escape_html(dd_moi.replace("\n", ", ")) if dd_moi and dd_moi != dd_cu else ""))
	return {"ok": 1, "doi": 1, "nho": 1 if da_nho else 0, "tong": flt(d.grand_total)}


def _ghi_don_da_xac_nhan(d):
	"""Các bước của nút Update Items trong lõi (accounts_controller.update_child_qty_rate) cho việc chỉ đổi giá:
	không đổi số lượng nên không đụng phiếu xin, số đang đặt ở kho."""
	from erpnext.buying.utils import update_last_purchase_rate

	d.flags.ignore_validate_update_after_submit = True
	d.calculate_taxes_and_totals()
	d.set_total_in_words()
	d.set_payment_schedule()
	d.validate_budget()
	frappe.get_cached_doc("Authorization Control").validate_approving_authority(d.doctype, d.company, d.base_grand_total, d)
	d.save()
	# Giá sai đã kịp thành "giá mua lần cuối" của món lúc xác nhận đơn.
	update_last_purchase_rate(d, is_submit=1)
