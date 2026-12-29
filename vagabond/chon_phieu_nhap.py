"""Máy chọn phiếu nhập kho cho hoá đơn mua, và tự nối khi khớp (anh Việt chọn
trên thẻ 25/12/2026: "trọn cụm").

Vì sao có tệp này
-----------------
Màn Đối chiếu hoá đơn mua chỉ tìm phiếu nhập trong 60 ngày quanh ngày hoá đơn.
Nhà cung cấp giao làm nhiều đợt rồi mới xuất hoá đơn thì phiếu đợt đầu biến mất
khỏi màn: Thu mua thấy phiếu đã nhập kho mà không có gì để nối. Lại phải tự
nhẩm đợt nào cộng đợt nào ra đúng số trên hoá đơn.

Nay:
  - Phiếu nhập còn hàng chưa lên hoá đơn thì hiện, bao lâu cũng hiện.
  - Máy tự ghép các đợt giao thành đúng số lượng trên hoá đơn và tích sẵn.
  - Khớp hẳn (đủ từng món, đúng tiền, không nhầm lẫn được với đợt khác) thì máy
    nối luôn. Máy KHÔNG BAO GIỜ ghi sổ: tờ nằm ở nhóm Chờ ghi sổ chờ Kế toán.

Phần THUẦN (ghép đợt) ở trên, phần chạm hệ ở dưới.
"""

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

EPS = 0.0001
# Phép ghép đúng số chỉ thử ngần này phiếu gần ngày hoá đơn nhất, mỗi tổ hợp tối
# đa ngần này đợt. Quá thì vẫn tích sẵn theo phép gom dần, chỉ không tự nối.
PHIEU_THU_TOI_DA = 24
DOT_TOI_DA = 6
BUOC_TOI_DA = 20000
# Phiếu cách ngày hoá đơn không quá ngần này là cùng chuyến giao.
GAN_NGAY = 3
# Phiếu cách xa hơn thì chờ hoá đơn đủ ngần này ngày tuổi mới tự nối: hoá đơn có
# khi về trước lúc Kho nhập phiếu, nối vội là dính nhầm phiếu cũ cùng số lượng.
CHO_NGAY = 3
# Hoá đơn nháp cũ hơn thì máy không tự nối, chỉ tích sẵn cho người bấm.
TU_NOI_TRONG = 180
O_MAY_NOI = "vgb_may_noi"

TRUONG_MOI = {
	"Purchase Invoice": [
		{"fieldname": O_MAY_NOI, "label": "Máy đã tự nối phiếu nhập", "fieldtype": "Check",
			"insert_after": "bill_date", "read_only": 1, "no_copy": 1, "hidden": 1,
			"description": "Máy chỉ tự nối một lần. Gỡ dấu nối rồi thì máy không nối lại."},
	],
}


# ----------------------------------------------------------------- THUẦN


def cach_ngay(a, b):
	"""Số ngày giữa hai ngày, không dấu. Thiếu ngày thì coi như rất xa."""
	if not a or not b:
		return 9999
	return abs((getdate(a) - getdate(b)).days)


def _khop_ma(can, co):
	return all(abs(flt(co.get(m)) - flt(can.get(m))) <= EPS for m in set(can) | set(co))


def ghep_dung(can, phieu, ngay):
	"""Mọi cách ghép phiếu ra ĐÚNG số lượng từng món. THUẦN.

	can: {mã: lượng}; phieu: [{name, ngay, con: {mã: lượng còn}}].
	Trả (danh sách tổ hợp, đã xét hết chưa). Chỉ phiếu không chứa món ngoài hoá
	đơn và không món nào vượt số hoá đơn mới được vào tổ hợp."""
	hop = [p for p in phieu
		if any(flt(v) > EPS for v in p["con"].values())
		and all(flt(v) <= EPS or flt(v) <= flt(can.get(m)) + EPS for m, v in p["con"].items())]
	hop.sort(key=lambda p: (cach_ngay(p["ngay"], ngay), p["name"]))
	het = len(hop) <= PHIEU_THU_TOI_DA
	hop = hop[:PHIEU_THU_TOI_DA]
	ra, buoc, cut = [], [0], [False]

	def di(i, chon, co):
		if chon and _khop_ma(can, co):
			ra.append(list(chon))
			return
		if len(chon) >= DOT_TOI_DA:
			# Còn phiếu ghép thêm được mà phải dừng: chưa loại trừ được cách ghép khác.
			if any(all(flt(co.get(m)) + flt(v) <= flt(can.get(m)) + EPS for m, v in p["con"].items()) for p in hop[i:]):
				cut[0] = True
			return
		for j in range(i, len(hop)):
			buoc[0] += 1
			if buoc[0] > BUOC_TOI_DA:
				return
			them = dict(co)
			vuot = False
			for m, v in hop[j]["con"].items():
				them[m] = flt(them.get(m)) + flt(v)
				if them[m] > flt(can.get(m)) + EPS:
					vuot = True
					break
			if not vuot:
				di(j + 1, chon + [hop[j]], them)

	if can:
		di(0, [], {})
	return ra, het and not cut[0] and buoc[0] <= BUOC_TOI_DA


def _xa_nhat(bo, ngay):
	return max(cach_ngay(p["ngay"], ngay) for p in bo)


def chon_to_hop(can, phieu, ngay):
	"""Chọn các phiếu nhập cho một hoá đơn. THUẦN.

	Trả {"phieu": [tên...], "kieu": "khop" | "du" | "thieu" | "", "chac": 0/1}.
	  khop  ghép ra đúng số lượng từng món.
	  du    các phiếu chọn đủ hàng cho hoá đơn, còn thừa hoặc có món khác.
	  thieu gom hết phiếu liên quan vẫn chưa đủ số trên hoá đơn.
	chac = 1 khi đã xét hết và chỉ có một cách ghép, hoặc cách tốt nhất cùng chuyến giao (trong
	GAN_NGAY) còn mọi cách khác xa hơn hẳn. Hai chuyến giống hệt nhau cách đều
	ngày hoá đơn thì chac = 0: máy tích sẵn, người bấm."""
	can = {m: flt(v) for m, v in (can or {}).items() if m and flt(v) > EPS}
	if not can or not phieu:
		return {"phieu": [], "kieu": "", "chac": 0}
	bo, het = ghep_dung(can, phieu, ngay)
	if bo:
		bo.sort(key=lambda b: (_xa_nhat(b, ngay), len(b), sorted(p["name"] for p in b)))
		xa = _xa_nhat(bo[0], ngay)
		# Chưa xét hết mọi cách ghép thì không bao giờ chắc, dù đang có một hay nhiều cách.
		chac = 1 if het and (len(bo) == 1 or (xa <= GAN_NGAY and xa < _xa_nhat(bo[1], ngay))) else 0
		return {"phieu": [p["name"] for p in bo[0]], "kieu": "khop", "chac": chac}
	# Không ghép đúng được: gom dần từ phiếu gần ngày hoá đơn nhất, phiếu nào góp
	# được món còn thiếu mới lấy.
	con, chon = dict(can), []
	for p in sorted(phieu, key=lambda p: (cach_ngay(p["ngay"], ngay), p["name"])):
		gop = [m for m, v in p["con"].items() if flt(v) > EPS and flt(con.get(m)) > EPS]
		if not gop:
			continue
		chon.append(p["name"])
		for m in gop:
			con[m] = flt(con[m]) - flt(p["con"][m])
		if all(v <= EPS for v in con.values()):
			break
	if not chon:
		return {"phieu": [], "kieu": "", "chac": 0}
	return {"phieu": chon, "kieu": "du" if all(v <= EPS for v in con.values()) else "thieu", "chac": 0}


def duoc_tu_noi(kq, phieu, ngay, hom_nay):
	"""Tổ hợp này máy nối luôn được chưa. THUẦN.

	Phiếu cùng chuyến giao thì nối ngay. Phiếu xa hơn thì chờ hoá đơn đủ CHO_NGAY
	ngày tuổi: hôm nay Kho có thể chưa kịp nhập phiếu của chính chuyến này."""
	if kq.get("kieu") != "khop" or not kq.get("chac"):
		return False
	chon = [p for p in phieu if p["name"] in kq["phieu"]]
	if _xa_nhat(chon, ngay) <= GAN_NGAY:
		return True
	return (getdate(hom_nay) - getdate(ngay)).days >= CHO_NGAY


def khop_tien(tien_hd, tien_pnk, nguong):
	"""Tiền từng món hai bên lệch không quá `nguong`. THUẦN.

	So từng món, không so tổng: món này đắt lên món kia rẻ đi mà tổng bằng nhau
	thì vẫn phải có người xem."""
	return all(abs(flt(tien_hd.get(m)) - flt(tien_pnk.get(m))) <= nguong for m in set(tien_hd) | set(tien_pnk))


def gom_mon(dong_phieu, nhom=None):
	"""({mã chung: lượng còn}, {mã chung: tiền còn}) của các dòng một phiếu. THUẦN.

	Dòng phải đã có `con_ngoai`, `hs` (doi_chieu_mua._da_dung_o_hoa_don_khac)."""
	from vagabond import dvt_mua

	nhom = nhom or {}
	con, tien = {}, {}
	for r in dong_phieu:
		sl = max(0.0, flt(r.get("con_ngoai")))
		m = nhom.get(r["item_code"], r["item_code"])
		if sl <= EPS:
			continue
		con[m] = con.get(m, 0.0) + sl
		tien[m] = tien.get(m, 0.0) + dvt_mua.gia_moi_don_vi_kho(r.get("rate"), r["hs"]) * sl
	return con, tien


def can_cua_hoa_don(dong, nhom=None):
	"""({mã chung: lượng cần}, {mã chung: tiền}) của các dòng hoá đơn. THUẦN."""
	from vagabond import dvt_mua

	nhom = nhom or {}
	can, tien = {}, {}
	for d in dong:
		ma = (d.get("item_code") or "").strip()
		if not ma:
			continue
		m = nhom.get(ma, ma)
		can[m] = can.get(m, 0.0) + dvt_mua.ton(d.get("qty"), dvt_mua.he_so(d.get("conversion_factor")))
		tien[m] = tien.get(m, 0.0) + flt(d.get("amount"))
	return can, tien


# -------------------------------------------------------------- chạm hệ


def phieu_con_hang(ncc, cong_ty=None):
	"""Phiếu nhập đã ghi sổ của các nhà cung cấp mà hoá đơn chưa lấy hết.

	MỘT nguồn cho màn danh sách, màn chi tiết và lượt tự nối. KHÔNG giới hạn ngày.
	Trả {nhà cung cấp: [phiếu]}, mỗi phiếu có `dong` (đủ con_ngoai, hs, nhan)."""
	from vagabond import doi_chieu_mua as dc, dvt_mua
	from vagabond.quy_cach_doi_chieu import dong_hieu_luc

	ncc = sorted({x for x in ([ncc] if isinstance(ncc, str) else ncc or []) if x})
	if not ncc:
		return {}
	ds = frappe.get_all("Purchase Receipt",
		filters={"supplier": ["in", ncc], "docstatus": 1, "is_return": 0, "per_billed": ["<", 99.99], **({"company": cong_ty} if cong_ty is not None else {})},
		fields=["name", "supplier", "posting_date", "total", "grand_total", "per_billed"],
		order_by="posting_date asc, name asc", limit_page_length=0)
	if not ds:
		return {}
	kho = {}
	for r in dong_hieu_luc(frappe.get_all("Purchase Receipt Item",
		filters={"parent": ["in", [p["name"] for p in ds]], "docstatus": 1},
		fields=["name", "parent", "item_code", "item_name", "qty", "rate", "amount", "billed_amt",
			"uom", "conversion_factor", "stock_uom", "stock_qty", "vgb_hang_mua", "vgb_dac_diem"],
		order_by="parent asc, idx asc", limit_page_length=0)):
		r["hs"] = dvt_mua.he_so(r.get("conversion_factor"))
		r["nhan"] = dvt_mua.ton(r.get("qty"), r["hs"])
		r["phieu"] = r["parent"]
		kho[r["name"]] = r
	dc._da_dung_o_hoa_don_khac(kho, None, cong_ty=cong_ty) if cong_ty is not None else dc._da_dung_o_hoa_don_khac(kho, None)
	dong = {}
	for r in kho.values():
		dong.setdefault(r["parent"], []).append(r)
	ra = {}
	for p in ds:
		p["dong"] = dong.get(p["name"]) or []
		# per_billed của ERPNext tính theo TIỀN: hoá đơn rẻ hơn đơn đặt thì phiếu hết
		# hàng rồi vẫn dưới 100%. Hỏi thẳng số lượng còn lại.
		if any(flt(r.get("con_ngoai")) > EPS for r in p["dong"]):
			ra.setdefault(p["supplier"], []).append(p)
	return ra


def bang_ma(dong_hd, theo_ncc):
	"""{mã theo hãng: mã chung} cho mọi mã xuất hiện ở hai bên."""
	from vagabond.hang_duoc_mua import ma_chung_cua

	return ma_chung_cua({(d.get("item_code") or "") for d in dong_hd}
		| {r["item_code"] for ds in theo_ncc.values() for p in ds for r in p["dong"]})


def dong_qua_kho(dong):
	"""Bỏ dòng dịch vụ, phí ship (Món không theo dõi tồn): phiếu nhập không bao giờ có
	chúng, để lại thì không hoá đơn nào có phí ship ghép đúng được. Một câu hỏi."""
	ma = sorted({(d.get("item_code") or "").strip() for d in dong} - {""})
	if not ma:
		return list(dong)
	bo = set(frappe.get_all("Item", filters={"name": ["in", ma], "is_stock_item": 0}, pluck="name", limit_page_length=0))
	return [d for d in dong if (d.get("item_code") or "").strip() not in bo]


def cham(dong, phieu, ngay, nhom=None):
	"""Phiếu nào trùng món với hoá đơn, và máy chọn những phiếu nào.

	Trả (danh sách phiếu trùng món kèm con/tien_con/trung, kết quả chon_to_hop)."""
	can, _t = can_cua_hoa_don(dong, nhom)
	hop = []
	for p in phieu or []:
		con, tien = gom_mon(p["dong"], nhom)
		trung = len(set(con) & set(can))
		if trung:
			hop.append({"name": p["name"], "ngay": str(p.get("posting_date") or ""), "con": con, "tien": tien,
				"trung": trung, "goc": p})
	return hop, chon_to_hop(can, hop, ngay)


def _co_huy():
	"""Ô huỷ mềm dựng tay trên Desk, bench cài mới có thể chưa có."""
	return bool(frappe.db.has_column("Purchase Invoice", "vgb_huy"))


def _dang_giu(cho, ten_dong):
	"""Dòng phiếu nhập mà hoá đơn NHÁP khác đang trỏ tới. Nháp không trừ lượng trong
	sổ, nên không loại ra thì hai hoá đơn giống nhau cùng được nối vào một phiếu."""
	if not ten_dong:
		return set()
	return {r[0] for r in frappe.db.sql(
		"""select d.pr_detail from `tabPurchase Invoice Item` d join `tabPurchase Invoice` p on p.name = d.parent
		where p.docstatus = 0 and p.name != %s and d.pr_detail in %s""" + (" and ifnull(p.vgb_huy, 0) = 0" if _co_huy() else ""),
		(cho, tuple(ten_dong)))}


def noi_mot(ten):
	"""Nối MỘT hoá đơn nháp nếu khớp hẳn. Trả danh sách phiếu đã nối, hoặc [] nếu
	để người xem. Chạy dưới khoá của tờ hoá đơn, không commit, không ghi sổ."""
	from vagabond import doi_chieu_mua as dc

	doc = frappe.get_doc("Purchase Invoice", ten, for_update=True)
	if doc.docstatus != 0 or cint(doc.get("vgb_huy")) or cint(doc.get(O_MAY_NOI)) or cint(doc.get("update_stock")):
		return []
	if cint(doc.get("is_return")) or any((d.get("purchase_receipt") or d.get("pr_detail")) for d in doc.items):
		return []
	dieu = dc._dieu_chinh(ten)
	if dieu.get("la_dieu_chinh") or dieu.get("cac_to") or dc._ho_so_chi_theo_hd([ten]):
		return []
	hang = []
	for d in doc.items:
		# Chưa gắn mã, hay mã do máy đoán mà chưa ai chốt: để người xem.
		if not (d.get("item_code") or "").strip() or str(d.get("vgb_mon_may_doan") or "").strip():
			return []
		if not dc._khong_qua_kho(d.item_code):
			hang.append(d)
	if not hang:
		return []
	theo = phieu_con_hang(doc.supplier)
	phieu = theo.get(doc.supplier) or []
	giu = _dang_giu(ten, [r["name"] for p in phieu for r in p["dong"]])
	phieu = [p for p in phieu if not any(r["name"] in giu for r in p["dong"])]
	nhom = bang_ma(hang, {doc.supplier: phieu})
	hop, kq = cham(hang, phieu, doc.posting_date, nhom)
	if not duoc_tu_noi(kq, hop, doc.posting_date, nowdate()):
		return []
	_can, tien_hd = can_cua_hoa_don(hang, nhom)
	tien_pn = {}
	for p in hop:
		if p["name"] in kq["phieu"]:
			for m, t in p["tien"].items():
				tien_pn[m] = tien_pn.get(m, 0.0) + t
	if not khop_tien(tien_hd, tien_pn, dc.NGUONG_LECH):
		return []
	kho_hang = {id(d) for d in hang}
	frappe.flags.vgb_may_noi = True
	try:
		noi = dc._noi(doc, kq["phieu"], chi_tiet=True)
	finally:
		frappe.flags.vgb_may_noi = False
	if noi["chan_ghi_so"] or any(not d.get("pr_detail") for d in doc.items
		if id(d) in kho_hang or not dc._khong_qua_kho(d.item_code)):
		return []
	doc.set(O_MAY_NOI, 1)
	doc.flags.ignore_permissions = True
	doc.save()
	doc.add_comment("Info", "Máy tự nối phiếu nhập %s vì khớp đủ số lượng và tiền từng món. Kế toán kiểm rồi ghi sổ."
		% ", ".join(kq["phieu"]))
	return kq["phieu"]


def tu_noi(chi_ten=None):
	"""Lịch mỗi giờ: nối các hoá đơn mua nháp khớp hẳn với phiếu nhập. KHÔNG ghi sổ.

	chi_ten: ca kiểm truyền danh sách hoá đơn của ca, để không chạm bản ghi khác.
	Một tờ hỏng thì lùi đúng tờ đó, ghi Error Log, đi tiếp tờ sau."""
	if not frappe.db.has_column("Purchase Invoice", O_MAY_NOI):
		return []
	loc = {"docstatus": 0, "is_return": 0, "update_stock": 0, O_MAY_NOI: 0,
		"posting_date": [">=", str(add_days(nowdate(), -TU_NOI_TRONG))]}
	if _co_huy():
		loc["vgb_huy"] = 0
	if chi_ten is not None:
		loc["name"] = ["in", list(chi_ten) or [""]]
	ds = frappe.get_all("Purchase Invoice", filters=loc, fields=["name", "supplier", "posting_date"],
		order_by="posting_date asc, name asc", limit_page_length=0)
	if not ds:
		return []
	dong = {}
	for r in frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", [d["name"] for d in ds]]},
		fields=["parent", "item_code", "qty", "conversion_factor", "amount", "pr_detail"], limit_page_length=0):
		dong.setdefault(r["parent"], []).append(r)
	# Sàng một lượt bằng vài câu truy vấn, chỉ tờ có triển vọng mới mở và khoá.
	ds = [d for d in ds if dong.get(d["name"]) and not any(r.get("pr_detail") for r in dong[d["name"]])]
	theo = phieu_con_hang([d["supplier"] for d in ds])
	ds = [d for d in ds if theo.get(d["supplier"])]
	if not ds:
		return []
	nhom = bang_ma([r for d in ds for r in dong[d["name"]]], theo)
	ra = []
	for d in ds:
		co = {nhom.get(r["item_code"], r["item_code"]) for p in theo[d["supplier"]] for r in p["dong"]
			if flt(r.get("con_ngoai")) > EPS}
		if not any(nhom.get(r["item_code"], r["item_code"]) in co for r in dong[d["name"]]):
			continue
		moc = "tu_noi_" + frappe.generate_hash(length=8)
		frappe.db.savepoint(moc)
		try:
			phieu = noi_mot(d["name"])
		except Exception:
			frappe.db.rollback(save_point=moc)
			frappe.clear_messages()
			frappe.log_error(frappe.get_traceback(), "chon_phieu_nhap: tự nối %s" % d["name"])
			phieu = []
		if phieu:
			ra.append({"hd": d["name"], "phieu": phieu})
		# Nhả khoá từng tờ, không giữ tới hết lượt.
		if chi_ten is None:
			frappe.db.commit()
	return ra
