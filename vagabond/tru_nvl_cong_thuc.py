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

v975 (anh Việt chọn 22/12/2026): bán thành phẩm pha tại quầy CÓ theo dõi tồn
(Cheesefoam, kẹo dalgona, bình cà phê phin, bình trà sữa Lài ở D1 từng có
phiếu kho nên không tắt được ô theo dõi tồn) cũng bung ra nguyên liệu, không
trừ tồn bình. Dấu hiệu "pha tại quầy" là công thức mặc định của bán thành phẩm
ghi Kho nguồn mặc định đúng kho điểm bán của hoá đơn; bán thành phẩm nhận từ
Lab, Pastry ghi kho nguồn là kho bếp nên vẫn trừ tồn. Quy tắc chỉ áp cho thành
phần bên trong công thức món; bán thẳng một mã theo dõi tồn vẫn đi luồng trừ
kho cũ. Quầy không lập lệnh sản xuất cho các bán thành phẩm này nữa.

v976 (anh Việt chọn 23/12/2026): khách đổi sang sữa yến mạch. Công thức ghi
Sữa tươi Meiji mặc định; thu ngân bấm thêm dòng "Thay Sữa Yến Mạch" (NUTP00006,
không theo dõi tồn, không công thức) ngay sau ly đó. Máy gán mỗi dòng đổi sữa
cho ly có sữa tươi đứng trước gần nhất (không có thì ly đứng sau gần nhất),
tối đa đúng số ly của dòng đổi, và chuyển phần sữa tươi của các ly đó sang Sữa
yến mạch Oatside cùng số ml. Bảng đổi ở DOI_SUA.

Phần thuần nằm trên vạch `import frappe`.
"""

SAU_TOI_DA = 4


def bung_cong_thuc(dong, kho, la_ton, bom_cua, sau=SAU_TOI_DA):
	"""{(mã, kho): số} nguyên liệu cần trừ cho các dòng bán. THUẦN.

	dong: [(mã, số lượng theo đơn vị kho)].
	la_ton(mã) -> bool: món theo dõi tồn kho.
	bom_cua(mã) -> None hoặc {"sl": số ra, "kho": kho nguồn, "tp": [(mã, số)]}.
	Chỉ bung món gốc khi kho nguồn của công thức là kho điểm bán. Món con
	không theo dõi tồn có công thức thì bung tiếp; món con theo dõi tồn mà
	công thức ghi kho nguồn là kho điểm bán (pha tại quầy, v975) cũng bung
	tiếp. Tối đa `sau` tầng, bỏ qua vòng lặp (công thức chứa lại chính nó);
	chạm trần thì món con theo dõi tồn bị trừ nguyên mã.
	"""
	ra = {}
	if not kho:
		return ra

	def pha_tai_quay(ma):
		"""v975: bán thành phẩm theo dõi tồn mà công thức ghi kho nguồn là kho điểm bán."""
		return pha_tai(kho, bom_cua(ma))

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
			if la_ton(con) and not (cap < sau and con not in da_qua and pha_tai_quay(con)):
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


def pha_tai(kho, b):
	"""Công thức con `b` (dạng bom_cua) pha ngay tại kho `kho`. THUẦN.

	Một nguồn cho hai việc: máy trừ kho lúc bán (bung_cong_thuc) và ô Không
	triển khai trên dòng công thức (co_dong_diem_ban, v993).
	"""
	return bool(kho) and bool(b) and (b.get("kho") or "") == kho and float(b.get("sl") or 0) > 0


def co_dong_diem_ban(kho, b_con):
	"""Cờ của một dòng trong công thức món pha tại điểm bán `kho` (v993). THUẦN.

	Anh Việt 23/12/2026, theo cách Khải đánh dấu trên Desk:
	- Bán thành phẩm pha ngay tại quầy (công thức con ghi kho nguồn là kho điểm
	  bán): phân rã ra nguyên liệu. Không triển khai = 0, trỏ công thức con.
	- Bán thành phẩm làm ở bếp khác (Lab, Pastry) rồi chuyển sang: trừ bằng chính
	  mã đó. Không triển khai = 1, bỏ công thức con.
	- Dòng không có công thức con (nguyên liệu mua vào): không đổi gì, trả {}.
	b_con: công thức mặc định đang dùng của mã dòng (dạng bom_cua) hoặc None.
	"""
	if not b_con or not b_con.get("ten"):
		return {}
	if pha_tai(kho, b_con):
		return {"do_not_explode": 0, "bom_no": b_con["ten"], "is_phantom_item": 1 if b_con.get("phantom") else 0}
	return {"do_not_explode": 1, "bom_no": "", "is_phantom_item": 0}


def dong_can_doi(kho, dong, bom_cua):
	"""[(chỉ số dòng, {ô: giá trị mới})] cho các dòng đang lệch luật. THUẦN.

	dong: [{"item_code", "do_not_explode", "bom_no", "is_phantom_item"}].
	"""
	ra = []
	for i, d in enumerate(dong or []):
		can = co_dong_diem_ban(kho, bom_cua(d.get("item_code")))
		doi = {k: v for k, v in can.items() if (d.get(k) or (0 if k != "bom_no" else "")) != v}
		if doi:
			ra.append((i, doi))
	return ra


# Dòng bill "đổi thành phần": mã dòng -> (mã bỏ ra, mã thay vào), cùng số lượng.
DOI_SUA = {"NUTP00006": ("NVLT00012", "NVLT00017")}  # Thay Sữa Yến Mạch: Meiji -> Oatside


def bung_ca_bill(dong, kho, la_ton, bom_cua, doi=None, sau=SAU_TOI_DA):
	"""Như bung_cong_thuc cho cả hoá đơn, thêm dòng đổi thành phần (v976). THUẦN.

	dong: [(mã, số lượng)] theo đúng thứ tự trên hoá đơn. Mỗi dòng đổi (mã có
	trong `doi`) với số lượng n được gán cho n ly có thành phần bỏ ra: ưu tiên
	ly đứng trước gần nhất, hết thì ly đứng sau gần nhất. Một ly chỉ đổi một
	lần. Phần thành phần bỏ ra của mỗi ly được đổi chuyển sang mã thay vào.
	Dòng đổi không gán được ly nào (bill không có ly sữa tươi) thì bỏ qua.
	"""
	doi = DOI_SUA if doi is None else doi
	tung = [(ma, float(sl or 0), bung_cong_thuc([(ma, sl)], kho, la_ton, bom_cua, sau))
		for ma, sl in dong or []]
	da_doi = [0.0] * len(tung)
	goc_ly = [{m: v for (m, k), v in c.items()} for _, _, c in tung]
	for i, (ma, sl, _) in enumerate(tung):
		cap = doi.get(ma)
		if not cap or sl <= 0:
			continue
		cu, moi = cap
		con = sl
		for j in list(range(i - 1, -1, -1)) + list(range(i + 1, len(tung))):
			if con <= 0:
				break
			_, slj, cj = tung[j]
			# Một ly bằng số gốc của dòng chia số ly, không chia phần còn lại sau lần đổi trước.
			goc = goc_ly[j].get(cu, 0)
			trong = slj - da_doi[j]
			if goc <= 0 or trong <= 0:
				continue
			n = min(con, trong)
			chuyen = goc / slj * n
			cj[(cu, kho)] = cj.get((cu, kho), 0) - chuyen
			cj[(moi, kho)] = cj.get((moi, kho), 0) + chuyen
			da_doi[j] += n
			con -= n
	ra = {}
	for _, _, c in tung:
		for k, v in c.items():
			ra[k] = ra.get(k, 0) + v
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
from frappe.utils import cint


def _nho():
	nho = getattr(frappe.local, "vgb_bom_ct", None)
	if nho is None:
		nho = {}
		frappe.local.vgb_bom_ct = nho
	return nho


def bom_cua(ma):
	"""Công thức mặc định đang dùng của một món, đọc một lần mỗi lượt."""
	nho = _nho()
	if ma in nho:
		return nho[ma]
	b = None
	ten = frappe.get_cached_value("Item", ma, "default_bom") if ma else None
	if ten and not frappe.db.exists("Product Bundle", {"new_item_code": ma, "disabled": 0}):
		g = frappe.db.get_value("BOM", ten, ["quantity", "default_source_warehouse", "is_active", "docstatus", "item",
			"is_phantom_bom"],
			as_dict=True)
		if g and g.docstatus == 1 and g.is_active and g.item == ma:
			tp = frappe.get_all("BOM Item", filters={"parent": ten, "parenttype": "BOM"},
				fields=["item_code", "stock_qty"], order_by="idx asc", limit_page_length=0)
			b = {"sl": g.quantity, "kho": g.default_source_warehouse or "", "ten": ten, "phantom": cint(g.is_phantom_bom),
				"tp": [(d.item_code, d.stock_qty) for d in tp]}
	nho[ma] = b
	return b


def _la_ton(ma):
	return bool(ma and frappe.get_cached_value("Item", ma, "is_stock_item"))


def moc_ap_dung():
	"""Ngày bật trừ nguyên liệu theo công thức, đọc thẳng bảng Cài đặt. Màn danh sách đọc MỘT lần cho cả lượt."""
	from vagabond import hach_toan_kho as hk
	return hk._moc(hk.O_CT_TU) or ""


def ap_dung(ngay, moc=None):
	"""moc None là tự đọc; chuỗi rỗng là đã đọc và đang tắt."""
	from vagabond import hach_toan_kho as hk
	return hk.ap_dung(ngay, moc_ap_dung() if moc is None else moc)


def can_cong_thuc(items, kho, ngay, moc=None):
	"""{(mã, kho): số} nguyên liệu theo công thức của các dòng hàng một hoá đơn."""
	if not kho or not ap_dung(ngay, moc):
		return {}
	dong = [(d.get("item_code"), d.get("stock_qty")) for d in items or []]
	return bung_ca_bill(dong, kho, _la_ton, bom_cua)


O_AN_BOM = ("default_target_warehouse",)


def an_kho_dich():
	"""v975: ẩn ô Kho đích mặc định của công thức (BOM). Hook after_migrate trong hooks.py.

	Anh Việt 22/12/2026: ô không dùng thì ẩn cho khỏi hoang mang. App không đọc
	ô này: trừ nguyên liệu theo công thức chỉ đọc Kho nguồn mặc định, lệnh sản
	xuất của bếp tự chọn kho thành phẩm theo bếp (kho_san_xuat). Chỉ ẩn trên
	form, giá trị cũ giữ nguyên. Lặp lại được: make_property_setter ghi đè
	đúng một bản ghi.
	"""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	for o in O_AN_BOM:
		make_property_setter("BOM", o, "hidden", 1, "Check", validate_fields_for_doctype=False)


def kho_diem():
	"""Kho của các điểm bán (Cài đặt điểm bán, ô kho tặng/kho bán)."""
	from vagabond.tru_kho_bu import tat_ca_kho_diem
	return tat_ca_kho_diem()


def dat_co_dong(doc, method=None):
	"""v993: BOM before_validate. Công thức có kho nguồn là kho điểm bán thì máy tự
	đặt ô Không triển khai từng dòng theo co_dong_diem_ban, người không phải tích.

	Chỉ áp công thức của điểm bán: công thức bếp (bánh, ruột C1, khuôn C2) giữ
	hợp đồng riêng (de_xuat_cong_thuc.co_dong, phantom.py). Công thức đã duyệt
	không sửa được dòng: bản vá v993_co_dong_diem_ban lo phần đã có.
	"""
	kho = doc.get("default_source_warehouse")
	if not kho or cint(doc.get("docstatus")) > 1 or kho not in kho_diem():
		return
	frappe.local.vgb_bom_ct = {}
	dong = list(doc.get("items") or [])
	for i, doi in dong_can_doi(kho, [d.as_dict() for d in dong], bom_cua):
		for k, v in doi.items():
			dong[i].set(k, v)


def thu_tu_dung_lai_cha(sua, cap):
	"""v993 (Codex #973): THUẦN. sua: công thức vừa đổi cờ; cap: [(cha, con)] giữa
	các công thức đang dùng. Trả các công thức phải tính lại giá và dựng lại bảng nổ
	(sua và mọi công thức phía trên), CON TRƯỚC CHA SAU, vòng lặp không treo."""
	from vagabond.patches.no_phantom_chuan import thu_tu_dung_lai
	cha_cua = {}
	for cha, con in cap:
		cha_cua.setdefault(con, set()).add(cha)
	thay, hang = set(sua), list(sua)
	while hang:
		for c in cha_cua.get(hang.pop(), ()):
			if c not in thay:
				thay.add(c)
				hang.append(c)
	con_cua = {t: [] for t in thay}
	for cha, con in cap:
		if cha in thay and con in thay:
			con_cua[cha].append(con)
	return thu_tu_dung_lai(con_cua)


def sua_cong_thuc_da_duyet(ten_ds=None):
	"""v993: công thức đã duyệt, đang dùng, kho nguồn là kho điểm bán: đặt lại cờ
	từng dòng lệch luật, rồi tính lại giá và dựng lại bảng nổ của chúng và mọi
	công thức cha, con trước cha sau (Codex #973). Trả {công thức: số dòng đã sửa}.

	ten_ds: chỉ xét các công thức này (ca bench truyền công thức của ca).
	"""
	kho_ds = sorted(kho_diem())
	if not kho_ds:
		return {}
	loc = {"docstatus": 1, "is_active": 1, "default_source_warehouse": ["in", kho_ds]}
	if ten_ds is not None:
		loc["name"] = ["in", list(ten_ds) or [""]]
	frappe.local.vgb_bom_ct = {}
	ra = {}
	for b in frappe.get_all("BOM", filters=loc, fields=["name", "default_source_warehouse"], limit_page_length=0):
		dong = frappe.get_all("BOM Item", filters={"parent": b.name, "parenttype": "BOM"},
			fields=["name", "item_code", "do_not_explode", "bom_no", "is_phantom_item"],
			order_by="idx asc", limit_page_length=0)
		doi = dong_can_doi(b.default_source_warehouse, dong, bom_cua)
		for i, gt in doi:
			frappe.db.set_value("BOM Item", dong[i].name, gt, update_modified=False)
		if doi:
			ra[b.name] = len(doi)
	if not ra:
		return ra
	dang = [x.name for x in frappe.get_all("BOM", filters={"docstatus": 1, "is_active": 1},
		fields=["name"], limit_page_length=0)]
	cap = [(d.parent, d.bom_no) for d in frappe.get_all("BOM Item", filters={"parenttype": "BOM",
		"parent": ["in", dang], "bom_no": ["!=", ""]}, fields=["parent", "bom_no"], limit_page_length=0)]
	for ten in thu_tu_dung_lai_cha(list(ra), cap):
		doc = frappe.get_doc("BOM", ten)
		# Giá dòng BTP đổi nguồn (giá tồn thay giá công thức con) rồi mới chép vào bảng nổ.
		doc.update_cost(update_parent=False, from_child_bom=True, update_hour_rate=False, save=True)
		doc.update_exploded_items(save=True)
	return ra
