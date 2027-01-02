# -*- coding: utf-8 -*-
"""Nguyên liệu kho bếp còn thiếu cho kế hoạch sản xuất, để xin Kho tổng 307 chuyển sang (v1026).

VÌ SAO KHÔNG DÙNG PHÉP CỦA ERPNext NỮA (đo trên site 24/12/2026)
---------------------------------------------------------------
Phép `get_items_for_material_requests` trả lời câu "phải MUA thêm gì": nó trừ tồn ở kho mặc
định của món (Kho tổng) và tính theo đơn vị mua. Việc ở đây là câu khác: kho BẾP còn thiếu gì
so với kế hoạch, tính theo đơn vị kho. Dùng nhầm phép nên:
  - một mã thiếu quy đổi đơn vị mua là cả bảng nguyên liệu trống, bếp không có phiếu nào;
  - món Kho tổng đang còn đủ thì không hiện trong phiếu chuyển, đúng món cần chuyển nhất.

Phép ở đây đi từ số bánh còn phải làm, trừ bán thành phẩm bếp đang có, xuống tới nguyên liệu,
cộng theo từng bếp. Phần thiếu, phần đã xin và phiếu xin dùng chung một đường với nút Gửi phiếu
xin kho tổng (kho_san_xuat). Món máy không tính được thì để riêng kèm lý do, không chặn món khác.
"""

import frappe
from frappe.utils import cint, flt, getdate, nowdate

SAU_TOI_DA = 10
TAT, KHONG_BEP, CHUA_CONG_THUC = "đã ngừng dùng", "chưa khai Bếp phụ trách", "bán thành phẩm chưa có công thức"
PHIEU_CHAN = "hệ thống không nhận dòng này"


# ------------------------------------------------------------ phần thuần

def con_lam(can, da_lam, ton):
	"""Số bánh còn phải làm. THUẦN. Bánh làm xong nằm trong tồn hoặc đã ra điểm bán, nên lấy số lớn hơn."""
	return max(0.0, flt(can) - max(flt(da_lam), flt(ton), 0.0))


def viec_con_lam(gom, ton):
	"""Chia tồn cho các dòng kế hoạch, phần dư để lại cho công thức của món khác. THUẦN.

	gom: {(mã, bom): (số cần, số đã làm)}, ton: {mã: tồn ở kho bếp}. Bán thành phẩm có thể vừa là
	một dòng kế hoạch vừa nằm trong bánh khác: dòng của nó chỉ giữ đúng phần nó cần.
	Trả ([{ma, bom, sl}], tồn còn lại)."""
	con = {m: max(0.0, flt(s)) for m, s in (ton or {}).items()}
	viec = []
	for (ma, bom), (can, lam) in sorted(gom.items(), key=str):
		co = con.get(ma, 0.0)
		viec.append({"ma": ma, "bom": bom, "sl": con_lam(can, lam, co)})
		if co:
			con[ma] = co - min(co, max(0.0, flt(can)))
	return viec, con


def no_cong_thuc(viec, cong_thuc, mac_dinh, bep_cua, ton, tat=()):
	"""Nổ công thức xuống tới món không còn công thức, trừ bán thành phẩm đang có. THUẦN.

	viec: [{ma, bom, sl}], cong_thuc: {bom: {so_ra, dong: [{ma, sl, bom}]}}, mac_dinh: {mã: bom},
	bep_cua: {mã: bếp}, ton: {mã bán thành phẩm: tồn ở các kho bếp}. Tồn chỉ trừ một lần cho cả
	kế hoạch. Nguyên liệu thuộc về bếp làm ra món chứa nó; món chưa khai bếp thì theo bếp của món cha,
	bánh chưa khai thì theo bếp của bán thành phẩm con đầu tiên có khai. tat: các mã đã ngừng dùng;
	món có công thức mà đã ngừng thì không làm được, không nổ tiếp mà trả chính nó với dấu `lam`.
	Trả {(mã, bếp): {can, cua: {mã món cha}[, lam]}}."""
	con = {m: max(0.0, flt(s)) for m, s in (ton or {}).items()}
	ra = {}

	def dong_cua(bom):
		return (cong_thuc.get(bom) or {}).get("dong") or []

	def ghi(ma, bep, can, cha, lam=0):
		x = ra.setdefault((ma, bep), {"can": 0.0, "cua": set()})
		x["can"] += can
		x["cua"].add(cha)
		if lam:
			x["lam"] = 1

	def xuong(ma, bom, sl, bep, duong):
		o = cong_thuc.get(bom) or {}
		if sl <= 0 or flt(o.get("so_ra")) <= 0 or len(duong) > SAU_TOI_DA:
			return
		for d in dong_cua(bom):
			can = flt(d["sl"]) / flt(o["so_ra"]) * sl
			ct = d.get("bom") or mac_dinh.get(d["ma"])
			if ct and d["ma"] in tat:
				ghi(d["ma"], bep, can, ma, 1)
			elif ct and ct in cong_thuc and d["ma"] not in duong:
				lay = min(con.get(d["ma"], 0.0), can)
				if lay > 0:
					con[d["ma"]] -= lay
				xuong(d["ma"], ct, can - lay, bep_cua.get(d["ma"]) or bep, duong + (d["ma"],))
			else:
				ghi(d["ma"], bep, can, ma)

	for v in viec or []:
		bep = bep_cua.get(v["ma"]) or next((bep_cua[d["ma"]] for d in dong_cua(v.get("bom")) if bep_cua.get(d["ma"])), "")
		if v["ma"] in tat:
			if flt(v.get("sl")) > 0:
				ghi(v["ma"], bep, flt(v["sl"]), v["ma"], 1)
			continue
		xuong(v["ma"], v.get("bom"), flt(v.get("sl")), bep, (v["ma"],))
	return ra


def bo_banh_con(cong_thuc, goc, banh_con):
	"""Bánh con trong hộp theo mùa có lệnh sản xuất riêng nên nguyên liệu của nó tính ở lệnh đó.
	Bỏ dòng bánh con khỏi công thức hộp, không thì xin nguyên liệu hai lần. THUẦN (v1073).

	goc: [(mã món, bom)], banh_con: {mã hộp: {mã bánh con}}."""
	for ma, bom in goc or []:
		if banh_con.get(ma) and bom in cong_thuc:
			cong_thuc[bom]["dong"] = [d for d in cong_thuc[bom]["dong"] if d["ma"] not in banh_con[ma]]


def chia_dong(can, mon, kho_cua, bep_co_kho):
	"""Chia phần cần thành dòng xin được và dòng để riêng kèm lý do. THUẦN.

	mon: {mã: {ten, dvt, tat, quan_ton, loai}} với loai là "nvl", "btp" hoặc "" (bao bì, dụng cụ).
	kho_cua: {bếp: kho nguyên liệu}. Món làm ở quầy (bếp khai nhưng không có kho bếp) thì không xin ở đây."""
	xin, rieng = [], []
	for (ma, bep), x in sorted(can.items()):
		m = mon.get(ma) or {}
		if not x.get("lam") and (not m.get("quan_ton") or not m.get("loai")):
			continue
		d = {"ma": ma, "ten": m.get("ten") or ma, "dvt": m.get("dvt") or "", "can": x["can"], "cua": sorted(x["cua"])}
		if x.get("lam") or m.get("tat"):
			rieng.append(dict(d, vi=TAT))
		elif m["loai"] == "btp":
			rieng.append(dict(d, vi=CHUA_CONG_THUC))
		elif not bep:
			rieng.append(dict(d, vi=KHONG_BEP))
		elif bep in bep_co_kho and kho_cua.get(bep):
			xin.append(dict(d, bep=bep, kho=kho_cua[bep]))
	return xin, rieng


def cau_rieng(rieng, ten_mon=None):
	"""Mỗi lý do một dòng, nói đúng chỗ sửa. THUẦN."""
	ten_mon, nhom = ten_mon or {}, {}
	for d in rieng or []:
		# Chưa khai bếp thì lỗi nằm ở món cha, không phải ở nguyên liệu.
		cac = [ten_mon.get(c) or c for c in d["cua"]] if d["vi"] == KHONG_BEP else [d["ten"]]
		nhom.setdefault(d["vi"], []).extend(t for t in cac if t not in nhom.get(d["vi"], []))
	sua = {TAT: "Thay bằng mã đang dùng trong công thức, kế hoạch", KHONG_BEP: "Mở món, chọn Bếp phụ trách", CHUA_CONG_THUC: "Lên công thức cho món",
		PHIEU_CHAN: "Mở món, kiểm đơn vị kho và quy đổi"}
	return ["%s, %s: %s%s. %s." % (len(ds), vi, ", ".join(ds[:6]), " và %d món nữa" % (len(ds) - 6) if len(ds) > 6 else "", sua[vi])
		for vi, ds in nhom.items()]


def bi_chan(hong):
	"""Dòng ERPNext không nhận lúc gửi phiếu xin, đổi về dạng món để riêng. THUẦN."""
	return [dict(d, cua=[], vi=PHIEU_CHAN) for d in hong or []]


# ------------------------------------------------------------ phần chạm hệ

def _bom_dang_dung(goc):
	"""Công thức của các bom gốc và mọi bán thành phẩm bên dưới, đọc theo từng lớp."""
	cong_thuc, mac_dinh, hoi = {}, {}, {b for b in goc if b}
	da_hoi = set()
	for _i in range(SAU_TOI_DA + 1):
		hoi -= set(cong_thuc)
		if not hoi:
			break
		for b in frappe.get_all("BOM", filters={"name": ["in", sorted(hoi)], "docstatus": 1}, fields=["name", "quantity"], limit_page_length=0):
			cong_thuc[b.name] = {"so_ra": flt(b.quantity), "dong": []}
		moi, tiep = set(), set()
		for d in frappe.get_all("BOM Item", filters={"parent": ["in", sorted(hoi)], "parenttype": "BOM"},
				fields=["parent", "item_code", "stock_qty", "bom_no"], order_by="parent, idx", limit_page_length=0):
			if d.parent not in cong_thuc:
				continue
			cong_thuc[d.parent]["dong"].append({"ma": d.item_code, "sl": flt(d.stock_qty), "bom": d.bom_no or ""})
			moi.add(d.item_code)
			if d.bom_no:
				tiep.add(d.bom_no)
		moi -= da_hoi
		da_hoi |= moi
		if moi:
			for b in frappe.get_all("BOM", filters={"item": ["in", sorted(moi)], "docstatus": 1, "is_active": 1, "is_default": 1},
					fields=["name", "item"], limit_page_length=0):
				mac_dinh[b.item] = b.name
				tiep.add(b.name)
		hoi = tiep
	return cong_thuc, mac_dinh


def _chu_bep(cac_ma):
	"""{mã: chữ ở ô Bếp phụ trách}: ô trên món trước, trống thì nhóm hàng gần nhất có khai."""
	from vagabond.kho_san_xuat import _cay_nhom_hang, chu_bep_theo_nhom

	bep_cua, cha_cua = _cay_nhom_hang()
	ra = {}
	for i in frappe.get_all("Item", filters={"name": ["in", sorted(cac_ma)]}, fields=["name", "item_group", "custom_bep_phu_trach"],
			limit_page_length=0):
		ra[i.name] = (i.custom_bep_phu_trach or "").strip() or chu_bep_theo_nhom(i.item_group, bep_cua, cha_cua)
	return ra


def _ho_so(cac_ma):
	"""Hồ sơ món và bếp phụ trách. Món khai bếp không phải bếp sản xuất (quầy) giữ nguyên chữ khai."""
	from vagabond import kho_san_xuat as ksx
	from vagabond.de_xuat_cong_thuc import NHOM_BTP
	from vagabond.ma_trung import la_nguyen_lieu

	if not cac_ma:
		return {}, {}
	mon, bep, loai = {}, {}, {}
	cay_btp = set()
	for n in NHOM_BTP:
		cay_btp |= {n} | set(frappe.db.get_descendants("Item Group", n) or []) if frappe.db.exists("Item Group", n) else set()
	for i in frappe.get_all("Item", filters={"name": ["in", sorted(cac_ma)]}, fields=["name", "item_name", "stock_uom", "disabled",
			"is_stock_item", "item_group"], limit_page_length=0):
		if i.item_group not in loai:
			loai[i.item_group] = "btp" if i.item_group in cay_btp else ("nvl" if la_nguyen_lieu(i.item_group) else "")
		mon[i.name] = {"ten": i.item_name or i.name, "dvt": i.stock_uom, "tat": cint(i.disabled), "quan_ton": cint(i.is_stock_item),
			"loai": loai[i.item_group]}
	for m, b in _chu_bep(cac_ma).items():
		if b:
			bep[m] = ksx.bep_tu_chuoi(b) or b
	return mon, bep


def tinh(doc):
	"""Nguyên liệu các bếp cần cho phần kế hoạch CHƯA làm. Chỉ đọc.

	doc: Production Plan, lưu rồi hay chưa đều được. Trả (dòng xin, dòng để riêng, tên món)."""
	from vagabond import ke_hoach_sx as khsx
	from vagabond import kho_san_xuat as ksx
	from vagabond.hop_qua import banh_con_theo_hop

	gom = {}
	for r in doc.get("po_items") or []:
		g = gom.setdefault((r.item_code, r.bom_no), [0.0, 0.0])
		g[0] += flt(r.planned_qty)
		g[1] += flt(r.get("produced_qty"))
	cong_thuc, mac_dinh = _bom_dang_dung({b for _m, b in gom})
	bo_banh_con(cong_thuc, gom, banh_con_theo_hop([m for m, _b in gom]))
	cac_ma = {m for m, _b in gom} | {d["ma"] for o in cong_thuc.values() for d in o["dong"]}
	mon, bep_cua = _ho_so(cac_ma)
	# Đọc tồn mọi mã: bán thành phẩm có thể chỉ được chỉ định công thức, không có công thức mặc định.
	ton = khsx._ton_hien_tai(sorted(cac_ma), khsx._kho_bep())
	viec, ton = viec_con_lam(gom, ton)
	kho_cua = {}
	for b in ksx.BEP:
		k = ksx.ten_kho_cua(b, ksx.NGUYEN_LIEU)
		if k and frappe.db.exists("Warehouse", {"name": k, "disabled": 0}):
			kho_cua[b] = k
	xin, rieng = chia_dong(no_cong_thuc(viec, cong_thuc, mac_dinh, bep_cua, ton, {m for m, o in mon.items() if o["tat"]}), mon, kho_cua, set(ksx.BEP))
	return xin, rieng, {m: o["ten"] for m, o in mon.items()}


def nap_bang(doc):
	"""Đổ bảng nguyên liệu của kế hoạch (màn Kế hoạch sản xuất, mẫu in): số cần theo từng kho bếp."""
	from vagabond import kho_san_xuat as ksx

	xin, rieng, ten = tinh(doc)
	gom, thu_tu = ksx.gom_can_xin(xin)
	ton = ksx._ton_bep(xin)
	doc.set("mr_items", [])
	for k in thu_tu:
		g = gom[k]
		sl = ksx._lam_tron_len(g["can"])
		if sl > 0:
			doc.append("mr_items", {"item_code": g["ma"], "item_name": g["ten"], "quantity": sl, "required_bom_qty": sl, "uom": g["dvt"],
				"stock_uom": g["dvt"], "conversion_factor": 1, "actual_qty": flt(ton.get(k)), "warehouse": g["kho"], "from_warehouse": ksx.KHO_GOC,
				"material_request_type": "Material Transfer"})
	return rieng, ten


def dong_phieu_cu():
	"""Phiếu chuyển máy gửi hôm trước mà Kho chưa đụng tới thì đóng lại trước khi tính phiếu hôm nay.

	Kho hay chuyển hàng không theo phiếu, nên phiếu cũ treo mãi. Để nguyên thì máy tưởng hàng sắp về,
	không xin nữa. Phiếu đã có chứng từ kho nào (kể cả nháp) thì không đụng."""
	from vagabond.kho_san_xuat import KHO_GOC

	ds = [r[0] for r in frappe.db.sql("""select mr.name from `tabMaterial Request` mr
		where mr.docstatus = 1 and mr.material_request_type = 'Material Transfer' and mr.vgb_may_soan = 1
			and mr.set_from_warehouse = %(goc)s and mr.status = 'Pending' and mr.transaction_date < %(nay)s
			and not exists (select 1 from `tabStock Entry Detail` d where d.material_request = mr.name and d.docstatus < 2)
		order by mr.name limit 100""", {"goc": KHO_GOC, "nay": nowdate()})]
	for m in ds:
		frappe.db.savepoint("dong_phieu_nvl")
		try:
			d = frappe.get_doc("Material Request", m, for_update=True)
			# Đọc lại sau khoá: kho có thể vừa giao phiếu này trong lúc máy đang rà danh sách.
			if d.status != "Pending" or frappe.db.sql("""select 1 from `tabStock Entry Detail` where material_request = %s
					and docstatus < 2 limit 1 lock in share mode""", (m,)):
				continue
			d.flags.ignore_permissions = True
			d.update_status("Stopped")
		except Exception:
			frappe.db.rollback(save_point="dong_phieu_nvl")
			frappe.log_error(frappe.get_traceback(), "nguyen_lieu_ke_hoach: đóng phiếu cũ %s" % m)
	return ds + _bo_phan_do(KHO_GOC)


def _bo_phan_do(kho):
	"""Phiếu máy gửi hôm trước Kho mới giao một phần: thôi phần còn lại, vì phiếu hôm nay tính lại từ tồn thật.

	Để nguyên thì số cũ vừa bị trừ khỏi phiếu mới, vừa nằm sẵn trong giỏ của Kho ở màn lập phiếu."""
	from vagabond import phieu_xin

	# Đi từ phần THẬT SỰ còn chờ, không lọc theo trạng thái rồi cắt số lượng: phiếu đã thôi chờ vẫn giữ trạng
	# thái giao một phần, tích lại sẽ che mất phiếu cũ hơn (Codex #1189). Pending là việc của dong_phieu_cu.
	nay = getdate(nowdate())
	ds = sorted({d["phieu"] for d in phieu_xin.dong_con(kho_xuat=kho) if d["may"] and d["tt"] != "Pending" and getdate(d["lap"]) < nay})
	ra = []
	for m in ds:
		frappe.db.savepoint("bo_phan_do")
		try:
			con = phieu_xin.dong_con(phieu=m, khoa=True)
			# Kho đang soạn nháp theo phiếu này thì để nguyên. Xem sau khoá.
			if not con or frappe.db.sql("""select 1 from `tabStock Entry Detail` where material_request = %s and docstatus = 0
					limit 1 lock in share mode""", (m,)):
				continue
			phieu_xin._ghi_bo(m, [(d, d["con"]) for d in con], "Máy tính lại cho ngày mới", dong_phieu=False)
			ra.append(m)
		except Exception:
			frappe.db.rollback(save_point="bo_phan_do")
			frappe.log_error(frappe.get_traceback(), "nguyen_lieu_ke_hoach: thôi phần dở %s" % m)
	return ra
