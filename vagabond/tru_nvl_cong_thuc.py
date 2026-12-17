# -*- coding: utf-8 -*-
"""v877: bán món không theo dõi tồn kho thì trừ thẳng nguyên liệu theo công thức.

VÌ SAO CÓ TỆP NÀY (Khải báo 16/12/2026)
---------------------------------------
Món nước của District 1 (mã NU...) đã có công thức (BOM) nhưng tắt "Theo dõi
tồn kho". Bấm Bill bán thì ERP không trừ nguyên liệu nào: luồng bán trừ kho
(hach_toan_kho, tru_kho_bu) chỉ trừ món có theo dõi tồn và thành phần bộ sản
phẩm. Bật lại theo dõi tồn thì quầy phải lập lệnh sản xuất trước mỗi ly.
Anh Việt chốt 16/12: D1 pha nước thì trừ thẳng nguyên liệu, không lệnh sản
xuất; bán thành phẩm pha tại D1 (Cheesefoam...) cũng bung công thức.

CÁCH LÀM
--------
Một món trên hoá đơn được bung công thức khi đủ cả bốn điều:
  1. Món không theo dõi tồn kho và không là bộ sản phẩm (bộ đã trừ theo
     thành phần ở luồng cũ).
  2. Món có công thức mặc định đã duyệt, đang dùng.
  3. "Kho nguồn mặc định" của công thức là kho điểm bán của hoá đơn. Đây là
     chỗ kế toán chọn món nào pha tại quầy nào. Bánh không theo dõi tồn mà
     công thức không ghi kho nguồn (bánh làm ở bếp) thì không bị bung.
  4. Hoá đơn ghi từ ngày "Trừ nguyên liệu theo công thức từ ngày" (Vagabond
     Settings). Trống là tắt, nên hoá đơn cũ không bao giờ bị trừ lại.

Bung: mỗi thành phần cần = số lượng bán x số lượng thành phần / số lượng ra
của công thức. Thành phần theo dõi tồn (nguyên liệu, bán thành phẩm nhận từ
Lab) thì trừ. Thành phần không theo dõi tồn mà có công thức (bán thành phẩm
pha tại chỗ) thì bung tiếp. Thành phần không theo dõi tồn, không công thức
(nước lọc) thì bỏ qua.

Phần trừ đi đúng đường trừ bù có sẵn (tru_kho_bu): sau khi hoá đơn ghi sổ, máy
lập Phiếu xuất dùng gắn hoá đơn, Nợ 632. Thiếu nguyên liệu thì vẫn bán, hoá
đơn hiện "Chưa trừ kho" và được trừ bù khi hàng về như mọi món khác. Huỷ hoá
đơn thì phiếu huỷ theo. Không lưu số cần ở chỗ thứ hai: tru_kho_bu.can_tu_dong
gọi hàm này cho cả nút Trừ bù, màn Hoá đơn chưa trừ kho và Xuất Excel.

Phần thuần nằm trên vạch `import frappe`.
"""

SAU_TOI_DA = 4


def bung_cong_thuc(dong, kho, la_ton, bom_cua, sau=SAU_TOI_DA):
	"""{(mã, kho): số} nguyên liệu cần trừ cho các dòng bán. THUẦN.

	dong: [(mã, số lượng theo đơn vị kho)].
	la_ton(mã) -> bool: món theo dõi tồn kho.
	bom_cua(mã) -> None hoặc {"sl": số ra, "kho": kho nguồn, "tp": [(mã, số)]}.
	Chỉ bung món gốc khi kho nguồn của công thức là kho điểm bán. Món con
	không theo dõi tồn có công thức thì bung tiếp, tối đa `sau` tầng, bỏ qua
	vòng lặp (công thức chứa lại chính nó).
	"""
	ra = {}
	if not kho:
		return ra

	def bung(ma, sl, cap, da_qua):
		b = bom_cua(ma)
		if not b:
			return
		ra_sl = float(b.get("sl") or 0)
		if ra_sl <= 0:
			return
		for con, q in b.get("tp") or []:
			can = sl * float(q or 0) / ra_sl
			if not con or can <= 0:
				continue
			if la_ton(con):
				k = (con, kho)
				ra[k] = ra.get(k, 0) + can
			elif cap < sau and con not in da_qua:
				bung(con, can, cap + 1, da_qua | {con})

	for ma, sl in dong or []:
		sl = float(sl or 0)
		if not ma or sl <= 0 or la_ton(ma):
			continue
		b = bom_cua(ma)
		if not b or (b.get("kho") or "") != kho:
			continue
		bung(ma, sl, 1, {ma})
	return {k: round(v, 6) for k, v in ra.items() if v > 0.000001}


def dong_luu(can):
	"""Chuỗi JSON chốt số nguyên liệu {(mã, kho): số} lúc ghi sổ hoá đơn. THUẦN."""
	import json
	return json.dumps([[k[0], k[1], v] for k, v in sorted((can or {}).items())], ensure_ascii=False)


def doc_luu(txt):
	"""{(mã, kho): số} từ chuỗi đã chốt; None nếu chưa chốt hoặc chuỗi hỏng. THUẦN.

	Codex #833 P1: trừ bù về sau phải dùng đúng số lúc bán, không đọc lại công
	thức mặc định đã đổi trong lúc hoá đơn chờ hàng về.
	"""
	import json
	if not txt:
		return None
	try:
		return {(m, k): float(v) for m, k, v in json.loads(txt)}
	except (ValueError, TypeError):
		return None


import frappe


def _nho():
	nho = getattr(frappe.local, "vgb_bom_ct", None)
	if nho is None:
		nho = {}
		frappe.local.vgb_bom_ct = nho
	return nho


def bom_cua(ma):
	"""Công thức mặc định đang dùng của một món không theo dõi tồn, đọc một lần mỗi lượt."""
	nho = _nho()
	if ma in nho:
		return nho[ma]
	b = None
	ten = frappe.get_cached_value("Item", ma, "default_bom") if ma else None
	if ten and not frappe.db.exists("Product Bundle", {"new_item_code": ma, "disabled": 0}):
		g = frappe.db.get_value("BOM", ten, ["quantity", "default_source_warehouse", "is_active", "docstatus", "item"],
			as_dict=True)
		if g and g.docstatus == 1 and g.is_active and g.item == ma:
			tp = frappe.get_all("BOM Item", filters={"parent": ten, "parenttype": "BOM"},
				fields=["item_code", "stock_qty"], order_by="idx asc", limit_page_length=0)
			b = {"sl": g.quantity, "kho": g.default_source_warehouse or "",
				"tp": [(d.item_code, d.stock_qty) for d in tp]}
	nho[ma] = b
	return b


def _la_ton(ma):
	return bool(ma and frappe.get_cached_value("Item", ma, "is_stock_item"))


def ap_dung(ngay):
	from vagabond import hach_toan_kho as hk
	return hk.ap_dung(ngay, hk._moc(hk.O_CT_TU))


def can_cong_thuc(items, kho, ngay):
	"""{(mã, kho): số} nguyên liệu theo công thức của các dòng hàng một hoá đơn."""
	if not kho or not ap_dung(ngay):
		return {}
	dong = [(d.get("item_code"), d.get("stock_qty")) for d in items or []]
	return bung_cong_thuc(dong, kho, _la_ton, bom_cua)
