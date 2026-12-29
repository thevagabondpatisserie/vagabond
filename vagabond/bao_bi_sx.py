# -*- coding: utf-8 -*-
"""v1023 (tên tệp ca kiểm giữ 1015) Bao bì trong công thức thành phẩm trừ ở kho nào (anh Việt chốt 24/12, sửa 29/12/2026).

VÌ SAO
------
Công thức Bûche có hộp và túi (nhóm Bao bì, đúng QT-32: bao bì chỉ ở công thức bánh
thành phẩm). Pastry làm bánh nhập thẳng Kho Sales. ERPNext lấy MỌI dòng nguyên liệu
của lệnh từ cùng một kho của lệnh (WorkOrder.set_required_items ưu tiên
source_warehouse của lệnh trước kho ghi ở dòng công thức), tức kho nguyên liệu Pastry.
Nhưng hộp, túi không bao giờ về Pastry: Kho tổng 307 chuyển sang Sales giữ. Khải
phải xoá tay hai dòng bao bì trước khi ghi phiếu hoàn tất.

v1183 LUẬT (QT-41 sửa 29/12/2026, anh Việt 09:57 cùng ngày: "nếu như bếp còn tồn đế và hộp thì trừ ở
đó", "Còn không thì tự trừ ở sales"): xét TỪNG dòng, kho bếp của lệnh đủ thì trừ ở bếp, không đủ thì
trừ ở kho nhận bánh. Không xét kho nào nhiều hơn, không giữ Kho Sales của lệnh cũ khi bếp đang đủ.
Vì sao: luật v1023 kéo MỌI bao bì về kho nhận bánh. Đúng với hộp, túi (Sales giữ), sai với đế
bánh (bếp giữ, kho nhận bánh không có cái nào): bếp chọn lại kho Pastry thì lần lưu sau máy kéo
đi tiếp, phải xoá dòng đế mới ghi được phiếu. Bánh nhập kho bếp thì giữ như cũ.
Phép thuần: `chon_kho_bao_bi`. Tồn đọc bằng hàm của lo_hang, không chép phép tính thứ hai.

Hai chỗ, cùng một phép:
- Lệnh sản xuất (validate): dự kiến kho trừ của dòng bao bì theo tồn lúc lập lệnh.
- Phiếu kho Manufacture (before_validate): quyết lại theo tồn lúc lưu, lúc ghi sổ. Dòng ở
  kho khác hai kho trên, dòng đã chọn lô hay gói lô thì giữ; lệnh đi qua kho
  dở dang (skip_transfer = 0, hoặc from_wip_warehouse = 1) thì cả lệnh lẫn phiếu không
  đụng, vì nguyên liệu lấy từ kho dở dang (`qua_kho_do_dang`, một nguồn với màn lệnh).
- Hook phiếu chạy TRƯỚC hai hook chọn lô, mã thay thế (lo_hang) để chúng đọc tồn ở
  kho đã quyết.
- `doc_lenh`: app /bep đọc lệnh qua hàm này (thay frappe.client.get). Lệnh đã nộp trước
  bản này vẫn ghi kho bếp ở dòng bao bì; hàm trả lệnh với dòng bao bì đã theo cùng luật,
  CHỈ trong bản đọc, không lưu gì, để bước kiểm tồn và phiếu xin kho tổng của app khớp
  với kho phiếu sẽ trừ (Codex PR 990 vòng 2). Hoàn tất cả nhóm lệnh thì đọc qua `doc_lenh_nhom`.

v1073 BÁNH CON CỦA HỘP THEO MÙA: lệnh đóng hộp lấy bánh con ở kho nhập hộp (cùng là thành phẩm),
kể cả khi đó là kho Thành phẩm của bếp. Chỉ đổi dòng đang trỏ kho Nguyên liệu bếp (kho máy điền
sẵn theo lệnh, nơi không bao giờ có bánh thành phẩm); kho khác là người chọn thì giữ. Mã nào là
bánh con: một nguồn `hop_qua.banh_con_cua_hop`.
"""

import frappe

from vagabond.kho_san_xuat import NGUYEN_LIEU, TEN_KHO, bep_cua_kho

NHOM_BAO_BI_GOC = "Bao bì"
LI_TI = 0.0001


# ------------------------------------------------------------ phần thuần


def kho_bao_bi(kho_thanh_pham):
	"""THUẦN: kho nhận bánh mà bao bì có thể trừ ở đó. None là bánh nhập kho bếp, giữ kho đang có.
	"""
	k = (kho_thanh_pham or "").strip()
	if not k or bep_cua_kho(k) is not None:
		return None
	return k


def qua_kho_do_dang(skip_transfer, from_wip_warehouse):
	"""THUẦN: lệnh lấy nguyên liệu từ kho dở dang (WIP) chứ không thẳng từ kho nguồn."""
	return not skip_transfer or bool(from_wip_warehouse)


def _gan_kho(d, o_kho, kho):
	"""Dòng con của Frappe (Document) không nhận gán kiểu d[o] = ...; bản dict (phiếu dựng từ
	make_stock_entry, frappe._dict hay dict thường) thì gán theo khoá."""
	if isinstance(d, dict):
		d[o_kho] = kho
	else:
		setattr(d, o_kho, kho)


def chon_kho_bao_bi(dong, kho_bep, kho_nhan, ton, con=None):
	"""THUẦN (v1183): kho trừ của từng dòng bao bì. Trả danh sách kho cùng thứ tự với `dong`.

	dong: [{"ma", "kho", "can", "giu"}]; can theo ĐƠN VỊ KHO; giu là dòng đã chọn lô, gói lô.
	ton(mã, kho): tồn dùng được cho đúng phiếu này.
	Dòng trước lấy trước, dòng sau xét trên phần còn lại của cùng mã, cùng kho.
	con: sổ phần còn lại dùng chung khi nhiều lệnh ghi nối nhau trong một lượt; None là chỉ một lệnh.
	"""
	con = {} if con is None else con

	def con_lai(ma, kho):
		if (ma, kho) not in con:
			con[(ma, kho)] = max(0.0, float(ton(ma, kho) or 0)) if kho else 0.0
		return con[(ma, kho)]

	ra = []
	for d in dong or []:
		ma, cu, can = d["ma"], (d.get("kho") or "").strip(), float(d.get("can") or 0)
		# Kho bếp của DÒNG: dòng đang ở kho bếp nào thì bếp đó, không thì kho nguồn của lệnh.
		bep = cu if cu and cu != kho_nhan and bep_cua_kho(cu) is not None else (kho_bep or "")
		if d.get("giu") or not kho_nhan or (cu and cu not in (bep, kho_nhan)):
			chon = cu
		else:
			chon = bep if bep and con_lai(ma, bep) + LI_TI >= can else kho_nhan
		if chon:
			con[(ma, chon)] = max(0.0, con_lai(ma, chon) - can)
		ra.append(chon)
	return ra


def thieu_bao_bi(cua_lenh, tren_phieu):
	"""THUẦN (v1183): mã bao bì lệnh cần mà phiếu hoàn tất không còn dòng nào. Giữ thứ tự của lệnh."""
	co = {m for m in tren_phieu or [] if m}
	ra = []
	for m in cua_lenh or []:
		if m and m not in co and m not in ra:
			ra.append(m)
	return ra


def la_kho_nl_bep(kho):
	"""THUẦN: kho Nguyên liệu của một bếp, hoặc ô kho để trống."""
	k = (kho or "").strip()
	return not k or (bep_cua_kho(k) is not None and (TEN_KHO[NGUYEN_LIEU] % "") in k)


def doi_banh_con(dong, banh_con, kho, o_kho):
	"""THUẦN (v1073): dòng bánh con đang ở kho Nguyên liệu bếp về `kho` nhập hộp. Trả [(mã, kho cũ)]."""
	kho, doi = (kho or "").strip(), []
	for d in (dong or []) if kho and banh_con else []:
		ma, cu = d.get("item_code"), d.get(o_kho) or ""
		if ma in banh_con and cu != kho and la_kho_nl_bep(cu):
			_gan_kho(d, o_kho, kho)
			doi.append((ma, cu))
	return doi


# ------------------------------------------------------------ phần chạm hệ


def _banh_con(ma_hop):
	from vagabond.hop_qua import banh_con_cua_hop
	return banh_con_cua_hop(ma_hop)


def _bo_loc_bao_bi(cac_ma):
	"""Hàm la_bao_bi cho một lượt: mã thuộc nhóm Bao bì hoặc nhóm con."""
	cac_ma = sorted({m for m in cac_ma if m})
	if not cac_ma:
		return lambda m: False
	goc = frappe.db.get_value("Item Group", NHOM_BAO_BI_GOC, ["lft", "rgt"], as_dict=True)
	if not goc:
		return lambda m: False
	nhom = set(frappe.get_all("Item Group", filters={"lft": [">=", goc.lft], "rgt": ["<=", goc.rgt]},
		pluck="name"))
	cua = dict(frappe.get_all("Item", filters={"name": ["in", cac_ma]}, fields=["name", "item_group"], as_list=1))
	return lambda m: cua.get(m) in nhom


def _doc_ton(cac_ma, cac_kho, luc=None):
	"""Hàm ton(mã, kho) cho một phiếu: tồn DÙNG ĐƯỢC tại giờ của phiếu, đọc bằng lo_hang.

	Mã theo lô mà mọi kho chỉ còn lô quá hạn thì tính cả lô đó: lo_hang vẫn vét chúng ở vòng cuối,
	nên phải chọn đúng kho đang có hàng thay vì kho trống."""
	from vagabond import lo_hang

	nho = {}

	def ton(ma, kho):
		if (ma, kho) in nho:
			return nho[(ma, kho)]
		if not lo_hang._theo_lo(ma):
			nho[(ma, kho)] = lo_hang._ton_khong_lo(ma, kho, luc)
			return nho[(ma, kho)]
		so = {k: sum(lo_hang._ton_tung_lo(ma, k, luc=luc).values()) for k in cac_kho | {kho}}
		if not any(v > LI_TI for v in so.values()):
			so = {k: sum(lo_hang._ton_tung_lo(ma, k, ke_ca_qua_han=True, luc=luc).values()) for k in so}
		nho.update({(ma, k): v for k, v in so.items()})
		return nho[(ma, kho)]

	return ton


def _dat(dong, o_kho, kho_bep, kho_nhan, can, luc=None, con=None):
	"""Đặt `o_kho` các dòng bao bì theo `chon_kho_bao_bi`. can(dòng): nhu cầu theo đơn vị kho. Trả [(mã, cũ, mới)]."""
	la_bao_bi = _bo_loc_bao_bi([d.get("item_code") for d in dong])
	bb = [d for d in dong if d.get("item_code") and la_bao_bi(d.get("item_code"))]
	if not bb:
		return []
	kho_co = {k for k in [kho_bep, kho_nhan] + [d.get(o_kho) for d in bb] if k}
	moi = chon_kho_bao_bi([{"ma": d.get("item_code"), "kho": d.get(o_kho), "can": can(d),
		"giu": bool(d.get("batch_no") or d.get("serial_and_batch_bundle"))} for d in bb],
		kho_bep, kho_nhan, _doc_ton({d.get("item_code") for d in bb}, kho_co, luc), con)
	doi = []
	for d, k in zip(bb, moi):
		cu = d.get(o_kho) or ""
		if not k or k == cu:
			continue
		_gan_kho(d, o_kho, k)
		doi.append((d.get("item_code"), cu, k))
	return doi


def _dat_kho_lenh(doc, luc=None, so_lam=None, con_ton=None):
	"""Dự kiến kho dòng bao bì, bánh con của một lệnh. Trả [(mã, kho cũ, kho mới)].
	so_lam: số làm lần này (None là hết phần còn lại). con_ton: sổ tồn chung của cả nhóm lệnh."""
	if qua_kho_do_dang(doc.get("skip_transfer"), doc.get("from_wip_warehouse")):
		return []
	kho = kho_bao_bi(doc.get("fg_warehouse"))
	dong = doc.get("required_items") or []
	if not dong:
		return []
	tp = doc.get("fg_warehouse")
	con = [(m, cu, tp) for m, cu in doi_banh_con(dong, _banh_con(doc.get("production_item")), tp, "source_warehouse")]
	if not kho and con_ton is None:
		return con

	def can(d):
		if so_lam is not None:
			return float(d.get("required_qty") or 0) * so_lam / (float(doc.get("qty") or 0) or 1)
		return max(0.0, float(d.get("required_qty") or 0) - float(d.get("consumed_qty") or 0))

	return con + _dat(dong, "source_warehouse", doc.get("source_warehouse"), kho, can, luc, con_ton)


def lenh_dat_kho(doc, method=None):
	"""Hook validate Work Order: dự kiến kho trừ của dòng bao bì."""
	if doc.docstatus != 0:
		return
	_dat_kho_lenh(doc)


@frappe.whitelist()
def doc_lenh(ten):
	"""App /bep đọc một lệnh sản xuất. Như frappe.client.get (cùng kiểm quyền đọc), thêm:
	lệnh đã nộp thì dòng bao bì mang kho phiếu hoàn tất sẽ trừ theo tồn lúc này. Không lưu."""
	doc = frappe.get_doc("Work Order", ten)
	doc.check_permission("read")
	if doc.docstatus == 1:
		_dat_kho_lenh(doc)
	return doc.as_dict()


@frappe.whitelist()
def doc_lenh_nhom(ds):
	"""App /bep đọc cả nhóm lệnh sắp ghi nối nhau. ds: [{"ten", "so"}] theo thứ tự ghi, so là số làm lần này.

	Như doc_lenh, nhưng lệnh sau xét kho trên phần tồn các lệnh trước để lại, đúng như lúc ghi từng phiếu.
	Đọc riêng từng lệnh thì hai lệnh cùng thấy đủ một chỗ tồn, cộng lại báo thiếu oan. Không lưu."""
	ds = frappe.parse_json(ds) if isinstance(ds, str) else ds
	ra, con_ton = [], {}
	for x in ds or []:
		so = float(x.get("so") or 0)
		if so <= 0:
			ra.append(None)
			continue
		doc = frappe.get_doc("Work Order", x.get("ten"))
		doc.check_permission("read")
		if doc.docstatus < 2:
			_dat_kho_lenh(doc, so_lam=so, con_ton=con_ton)
		ra.append(doc.as_dict())
	return ra


def _dat_kho_phieu(doc, kem_nhac=False):
	"""Đặt kho dòng bao bì, bánh con của một phiếu Manufacture (Document hay dict).
	Trả ([(mã, kho cũ, kho mới)], [mã bao bì của lệnh mà phiếu đã bị xoá dòng])."""
	from vagabond import lo_hang

	hanh_dong = None if isinstance(doc, dict) else getattr(doc, "_action", None)
	if not lo_hang.con_sua_lo(doc.get("docstatus"), hanh_dong) or (doc.get("purpose") or "") != "Manufacture":
		return [], []
	dong = doc.get("items") or []
	ra = next((d for d in dong if d.get("is_finished_item") and d.get("t_warehouse")), None)
	if not ra:
		return [], []
	tp = ra.get("t_warehouse")
	kho, con = kho_bao_bi(tp), _banh_con(ra.get("item_code"))
	lenh = doc.get("work_order")
	if not kho and not con and not (lenh and kem_nhac):
		return [], []
	w = {}
	if lenh:
		w = frappe.db.get_value("Work Order", lenh, ["skip_transfer", "from_wip_warehouse", "source_warehouse"],
			as_dict=True) or {}
	thieu = _thieu_cua_phieu(lenh, dong) if lenh and kem_nhac else []
	if lenh and qua_kho_do_dang(w.get("skip_transfer"), w.get("from_wip_warehouse")):
		return [], thieu
	nl = [d for d in dong if d.get("s_warehouse") and not d.get("is_finished_item") and not d.get("is_scrap_item")]
	doi = [(m, cu, tp) for m, cu in doi_banh_con(nl, con, tp, "s_warehouse")]
	if kho:
		# Phiếu không theo lệnh: kho bếp là kho nguyên liệu đang ghi trên các dòng khác.
		bep = w.get("source_warehouse") or doc.get("from_warehouse") or next(
			(d.get("s_warehouse") for d in nl if bep_cua_kho(d.get("s_warehouse")) is not None), "")
		doi += _dat(nl, "s_warehouse", bep, kho,
			lambda d: float(d.get("qty") or 0) * (float(d.get("conversion_factor") or 0) or 1), lo_hang.luc_cua_phieu(doc))
	return doi, thieu


def _thieu_cua_phieu(lenh, dong):
	"""Mã bao bì của lệnh không còn dòng nào trên phiếu (dòng thay thế mang mã gốc ở original_item)."""
	can = frappe.get_all("Work Order Item", filters={"parent": lenh, "parenttype": "Work Order", "required_qty": [">", 0]},
		pluck="item_code", order_by="idx asc", limit_page_length=0)
	la_bao_bi = _bo_loc_bao_bi(can)
	co = [d.get("item_code") for d in dong] + [d.get("original_item") for d in dong]
	return thieu_bao_bi([m for m in can if la_bao_bi(m)], co)


def _ten_ma(cac_ma):
	ten = dict(frappe.get_all("Item", filters={"name": ["in", list(cac_ma) or [""]]}, fields=["name", "item_name"], as_list=1))
	return ", ".join(ten.get(m) or m for m in cac_ma)


def phieu_dat_kho(doc, method=None):
	"""Hook before_validate Stock Entry Manufacture: đặt kho trừ bao bì, nhắc dòng bao bì bị xoá."""
	doi, thieu = _dat_kho_phieu(doc, kem_nhac=True)
	if doi:
		theo = {}
		for m, cu, moi in doi:
			theo.setdefault((cu, moi), []).append(m)
		frappe.msgprint("<br>".join("%s: trừ ở %s%s." % (_ten_ma(ds), moi, (" thay cho " + cu) if cu else "")
			for (cu, moi), ds in theo.items()), title="Máy chọn kho trừ bao bì theo tồn", indicator="blue")
	if thieu:
		frappe.msgprint("Phiếu không có dòng %s mà lệnh sản xuất cần. Nếu có dùng thì thêm lại dòng để trừ kho và tính đủ giá vốn."
			% _ten_ma(thieu), title="Phiếu thiếu bao bì so với lệnh", indicator="orange")


def phieu_thieu_bao_bi(doc, method=None):
	"""Hook on_submit: phiếu đã ghi sổ mà thiếu bao bì so với lệnh thì báo chuông Kế toán. Không chặn."""
	if (doc.get("purpose") or "") != "Manufacture" or not doc.get("work_order"):
		return
	from vagabond.loi_csdl import chet_giao_dich

	try:
		thieu = _thieu_cua_phieu(doc.get("work_order"), doc.get("items") or [])
		if not thieu:
			return
		from vagabond import kenh_zalo
		kenh_zalo.bao("canh_bao", "hoa_don", "Phiếu sản xuất thiếu bao bì so với công thức",
			["Phiếu %s, lệnh %s" % (doc.name, doc.get("work_order")), "Không có dòng: " + _ten_ma(thieu),
				"Kho chưa trừ, giá vốn bánh đang thấp hơn thật."],
			link=frappe.utils.get_url("/app/stock-entry/" + doc.name), khoa="sx-thieu-bao-bi:" + doc.name,
			ma_tin="kt_sx_thieu_bao_bi", vao_nhom=0)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "bao_bi_sx: báo thiếu bao bì")


@frappe.whitelist()
def phieu_tu_lenh(work_order_id, qty=None):
	"""App /bep dựng phiếu hoàn tất từ lệnh (thay gọi thẳng make_stock_entry của ERPNext).

	Cùng make_stock_entry, thêm: dòng bao bì đã theo kho sẽ trừ NGAY trong bản trả về,
	nên khi ghi hỏng vì thiếu hàng, dòng xin kho tổng app dựng từ bản này đúng kho phiếu trừ
	(Codex PR 990 vòng 3). Không lưu gì; quyền do make_stock_entry của ERPNext kiểm."""
	from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

	se = make_stock_entry(work_order_id, "Manufacture", qty)
	_dat_kho_phieu(se)
	return se
