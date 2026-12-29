# -*- coding: utf-8 -*-
"""Phiếu yêu cầu điều chuyển: còn thiếu bao nhiêu, của ai, kho nào có.

Anh Việt 28/12/2026 ("sửa phần này thật triệt để"). Trước v1172 sáu nơi tự hỏi "phiếu này còn chờ
bao nhiêu" theo sáu cách: nơi trừ số đơn vị kho vào số đơn vị xin (300 Thùng trừ 200 cái ra 100
Thùng), nơi bỏ sót phiếu đã giao một phần, nơi chỉ đọc 30 phiếu mới nhất. Nay chỉ còn `dong_con`:

    còn thiếu = số xin - phần đã giao thật - phần đã giao bù - phần thôi không cần nữa

- mọi số theo ĐƠN VỊ KHO;
- phần đã giao thật = ordered_qty của ERPNext trừ phần bên nhận khai thiếu mà máy đã lập phiếu
  trả ghi sổ. Không sửa ordered_qty: phiếu trả bị huỷ thì số tự đúng lại;
- phần đã giao bù: ERPNext không cho nối quá số xin, nên hàng giao lại cho phần từng khai thiếu
  được nhớ ở ô `vgb_giao_bu_cho` của dòng phiếu chuyển thay vì ô nối của lõi, và cộng vào ô
  `vgb_sl_bu` của chính dòng yêu cầu lúc ghi sổ, huỷ (khi_ghi_so_chuyen);
- phần thôi không cần: người xin thu lại, Kho báo không giao, hoặc đã chuyển sang xin kho khác.

Đóng phiếu, thu lại, báo không giao không ghi sổ kho. Chỉ nhắc, không chặn người đang giao hàng.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

EPS = 0.0005
TT_CON = ("Pending", "Partially Ordered", "Partially Received")
O_BO, O_LY_DO, O_TU = "vgb_sl_bo", "vgb_ly_do_bo", "vgb_chuyen_tu"
O_BU, O_SL_BU = "vgb_giao_bu_cho", "vgb_sl_bu"
# Trước ngày này máy còn gom số nhận theo mã hàng nên có phiếu trả lập nhầm (chữa ở v1171): không tính.
TRA_TU = "2026-12-28"
NGAY_TU_NOI = 14      # phiếu cũ hơn thì máy không tự nối, người giao vẫn chọn tay được
NGAY_HOI_LAI = 7      # quá ngày cần chừng này mà chưa giao thì hỏi người xin
LAN_NHAM = 10         # số xin gấp chừng này lần mốc thường ngày thì nghi nhầm đơn vị
NGAY_MOC = 90

TRUONG_MOI = {
	"Material Request Item": [
		{"fieldname": O_BO, "label": "Số thôi không giao", "fieldtype": "Float", "insert_after": "ordered_qty",
			"read_only": 1, "allow_on_submit": 1, "no_copy": 1, "print_hide": 1,
			"description": "Theo đơn vị kho: người xin thu lại, kho báo không giao, hoặc đã chuyển sang xin kho khác."},
		{"fieldname": O_LY_DO, "label": "Lý do thôi không giao", "fieldtype": "Small Text", "insert_after": O_BO,
			"read_only": 1, "allow_on_submit": 1, "no_copy": 1, "print_hide": 1},
		{"fieldname": O_TU, "label": "Chuyển từ dòng yêu cầu", "fieldtype": "Data", "insert_after": O_LY_DO,
			"read_only": 1, "no_copy": 1, "print_hide": 1, "search_index": 1},
		{"fieldname": O_SL_BU, "label": "Đã giao bù", "fieldtype": "Float", "insert_after": O_TU,
			"read_only": 1, "allow_on_submit": 1, "no_copy": 1, "print_hide": 1,
			"description": "Theo đơn vị kho: hàng giao lại cho phần kho nhận từng khai thiếu. Máy tự cộng khi phiếu chuyển ghi sổ."},
	],
	"Stock Entry Detail": [
		{"fieldname": O_BU, "label": "Giao bù cho dòng yêu cầu", "fieldtype": "Data", "insert_after": "material_request_item",
			"read_only": 1, "no_copy": 1, "print_hide": 1, "search_index": 1,
			"description": "Hàng giao lại cho phần kho nhận từng khai thiếu."},
	],
}


# ------------------------------------------------------------------ THUẦN

def con_thieu(xin, da_dat, da_tra=0, bo=0, bu=0):
	"""Còn phải giao, theo đơn vị kho. Kho giao dư, bên nhận trả lại phần dư thì vẫn là 0, không âm.
	Phiếu chuyển vừa bị huỷ mà phiếu trả của nó còn đếm được thì không cộng quá số xin."""
	con = flt(xin) - max(0.0, flt(da_dat) + flt(bu) - flt(da_tra)) - flt(bo)
	return round(con, 6) if con > EPS else 0.0


def nghi_nham(xin, he_so, moc):
	"""Xin theo đơn vị lớn mà gấp nhiều lần mốc thường ngày. Không có mốc thì không đoán."""
	return flt(he_so) > 1 and flt(moc) > 0 and flt(xin) > LAN_NHAM * flt(moc)


def chia_theo_ngay(ton, cho):
	"""Tồn không đủ cho mọi phiếu: phiếu cần sớm lấy trước. cho: [{phieu, con, can_ngay, lap}].
	Trả {phiếu: số nên giao}."""
	ra, con = {}, max(0.0, flt(ton))
	for x in sorted(cho or [], key=lambda x: (str(x["can_ngay"] or "9999"), str(x["lap"] or ""), x["phieu"])):
		lay = min(con, flt(x["con"]))
		ra[x["phieu"]] = round(ra.get(x["phieu"], 0.0) + lay, 6)
		con -= lay
	return ra


def gom_phieu(dong):
	"""[{name, kho_xuat, kho_nhan, lap, can_ngay, nguoi, so_mon, mot_phan, ma}] từ các dòng của dong_con."""
	ra = {}
	for d in dong or []:
		p = ra.setdefault(d["phieu"], {"name": d["phieu"], "kho_xuat": d["kho_xuat"], "kho_nhan": d["kho_nhan"], "lap": str(d["lap"] or ""),
			"can_ngay": str(d["can_ngay"] or ""), "nguoi": d["nguoi"], "may": d["may"], "so_mon": 0, "mot_phan": 0, "dong": []})
		p["so_mon"] += 1
		p["mot_phan"] = p["mot_phan"] or int(d["da_giao"] > EPS)
		p["dong"].append(d)
	return ra


# ------------------------------------------------------------------ chạm hệ

def _co_o():
	from vagabond.nhan_du import co_o

	return co_o("Material Request Item", O_BO)


def _theo_dong(cau, ten):
	if ten is not None and not ten:
		return {}
	loc = "" if ten is None else " and %s in %%(ds)s"
	cot = "coalesce(nullif(d.material_request_item, ''), d.%s)" % O_BU
	rows = frappe.db.sql(cau.replace("COT", cot) + (loc % cot if loc else "") + " group by ten",
		{"ds": tuple(ten or [""]), "tu": TRA_TU}, as_dict=True)
	return {r.ten: flt(r.sl) for r in rows if r.ten and flt(r.sl) > EPS}


def _da_tra(ten):
	"""{dòng phiếu xin: phần đã giao mà bên nhận khai thiếu và phiếu trả ĐÃ GHI SỔ}. `ten` None: mọi dòng."""
	return _theo_dong("""select COT as ten,
			sum(d.transfer_qty - least(d.transfer_qty, ifnull(d.vgb_sl_nhan, d.qty) * ifnull(nullif(d.conversion_factor, 0), 1))) as sl
		from `tabStock Entry` t join `tabStock Entry Detail` d on d.parent = t.vgb_tra_thieu_cua
		where t.docstatus = 1 and t.vgb_tra_thieu_cua is not null and t.vgb_tra_thieu_cua != '' and t.creation >= %(tu)s and d.docstatus = 1""", ten)


def khi_ghi_so_chuyen(doc, method=None):
	"""Hook Stock Entry on_submit, on_cancel: cộng, trừ phần giao bù ngay trên dòng yêu cầu.

	Số nằm trên chính dòng mà dong_con khoá, nên hai người cùng giao bù thì người sau đọc được số người
	trước vừa ghi. Cộng lại từ các phiếu chuyển thì không: câu đọc thường sau khoá vẫn thấy bản chụp cũ."""
	dau = -1 if cint(doc.docstatus) == 2 else 1
	gom = {}
	for d in doc.get("items") or []:
		if d.get(O_BU):
			gom[d.get(O_BU)] = gom.get(d.get(O_BU), 0.0) + flt(d.get("transfer_qty"))
	for ten, sl in sorted(gom.items()):
		frappe.db.sql("update `tabMaterial Request Item` set {0} = greatest(0, ifnull({0}, 0) + %s) where name = %s".format(O_SL_BU), (dau * sl, ten))


def dong_con(kho_xuat=None, kho_nhan=None, cac_ma=None, phieu=None, tu_ngay=None, khoa=False, du=False, nguoi=None):
	"""Các dòng yêu cầu điều chuyển còn phải giao. MỘT nguồn cho mọi nơi hỏi "đang chờ bao nhiêu".

	kho_xuat, kho_nhan, cac_ma, phieu: một giá trị hay nhiều; tu_ngay: chỉ phiếu lập từ ngày đó.
	khoa: khoá phiếu theo tên tăng dần rồi tới dòng, đọc lại số sau khoá, mọi số trên dòng (đã giao, giao bù, thôi giao)
	là số mới nhất. du: trả cả dòng đã đủ."""
	def nhieu(v):
		return tuple(sorted({v} if isinstance(v, str) else set(v)))
	loc, gt = ["m.docstatus = 1", "m.material_request_type = 'Material Transfer'", "m.status not in ('Stopped', 'Cancelled')"], {}
	for cot, v, ten in (("coalesce(nullif(i.from_warehouse, ''), m.set_from_warehouse)", kho_xuat, "tu"),
			("coalesce(nullif(i.warehouse, ''), m.set_warehouse)", kho_nhan, "den"), ("i.item_code", cac_ma, "ma"), ("i.parent", phieu, "ph"),
			("m.owner", nguoi, "ng")):
		if v is None:
			continue
		if not v:
			return []
		loc.append("%s in %%(%s)s" % (cot, ten))
		gt[ten] = nhieu(v)
	if tu_ngay:
		loc.append("m.transaction_date >= %(ngay)s")
		gt["ngay"] = str(tu_ngay)
	hep = []
	if du:
		loc[2] = "m.status != 'Cancelled'"
	elif not khoa or phieu is None:
		# Chỉ để tìm phiếu cho nhanh. Đọc sau khoá thì lấy mọi dòng: đủ hay thiếu xét lại bằng số mới.
		hep = ["(i.stock_qty > i.ordered_qty or i.name in %(tra)s)"]
		gt["tra"] = tuple(_da_tra(None)) or ("",)
	mau = """select i.name as ten, i.parent as phieu, i.item_code as ma, i.item_name as ten_mon, i.stock_uom as dvt, i.uom as dvt_xin,
			i.qty as sl_xin, i.conversion_factor as he_so, i.stock_qty as xin, i.ordered_qty as dat, %s as bo, %s as ly_do, %s as bu,
			coalesce(nullif(i.from_warehouse, ''), m.set_from_warehouse) as kho_xuat, coalesce(nullif(i.warehouse, ''), m.set_warehouse) as kho_nhan,
			m.transaction_date as lap, m.creation as luc, coalesce(i.schedule_date, m.schedule_date) as can_ngay, m.owner as nguoi, m.status as tt,
			ifnull(m.vgb_may_soan, 0) as may, i.idx as stt
		from `tabMaterial Request Item` i join `tabMaterial Request` m on m.name = i.parent where %s order by m.creation, m.name, i.idx"""
	co = ("ifnull(i.%s, 0)" % O_BO, "i.%s" % O_LY_DO, "ifnull(i.%s, 0)" % O_SL_BU) if _co_o() else ("0", "''", "0")
	cau = mau % (co + (" and ".join(loc + hep),))
	if khoa:
		ds = sorted({r.phieu for r in frappe.db.sql(cau, gt, as_dict=True)})
		if not ds:
			return []
		frappe.db.sql("select name from `tabMaterial Request` where name in %(ds)s order by name for update", {"ds": tuple(ds)})
		loc.append("i.parent in %(khoa)s")
		gt["khoa"] = tuple(ds)
		cau = mau % (co + (" and ".join(loc),)) + " for update"
	rows = frappe.db.sql(cau, gt, as_dict=True)
	tra = _da_tra([r.ten for r in rows])
	ra = []
	for r in rows:
		r["da_giao"] = max(0.0, flt(r.dat) - tra.get(r.ten, 0.0) + flt(r.bu))
		r["con"] = 0.0 if r.tt == "Stopped" else con_thieu(r.xin, r.dat, tra.get(r.ten, 0.0), r.bo, r.bu)
		if du or r["con"] > EPS:
			ra.append(r)
	return ra


def tong_theo_mon(dong, khoa=lambda d: d["ma"]):
	ra = {}
	for d in dong:
		k = khoa(d)
		ra[k] = ra.get(k, 0.0) + flt(d["con"])
	return ra


def moc_thuong(cac_ma):
	"""{mã: lớn hơn giữa tồn toàn tiệm và phiếu chuyển lớn nhất 90 ngày}, để nhận ra số xin nhầm đơn vị."""
	cac_ma = tuple(sorted({m for m in cac_ma or [] if m}))
	if not cac_ma:
		return {}
	ra = {r[0]: flt(r[1]) for r in frappe.db.sql("select item_code, sum(greatest(actual_qty, 0)) from `tabBin` where item_code in %s group by item_code", (cac_ma,))}
	for ma, sl in frappe.db.sql("""select d.item_code, max(d.transfer_qty) from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
			where s.docstatus = 1 and s.purpose = 'Material Transfer' and d.item_code in %s and s.posting_date >= %s group by d.item_code""",
			(cac_ma, add_days(nowdate(), -NGAY_MOC))):
		ra[ma] = max(ra.get(ma, 0.0), flt(sl))
	return ra


def bo_dong_nghi_nham(dong):
	"""Bỏ dòng xin nhầm đơn vị khỏi số cần mua: một dòng 300 Thùng thay vì 300 cái là máy đặt mua hàng trăm nghìn cái."""
	can = [d for d in dong if flt(d["he_so"]) > 1]
	if not can:
		return dong
	moc = moc_thuong([d["ma"] for d in can])
	return [d for d in dong if not nghi_nham(d["xin"], d["he_so"], moc.get(d["ma"]))]


def _de_noi(ds):
	"""Dòng để nối vào phiếu chuyển. Phần vượt số lõi cho nối (từng giao rồi bị trả) đi bằng `bu`."""
	ra = []
	for d in ds:
		noi = min(d["con"], max(0.0, flt(d["xin"]) - flt(d["dat"])))
		for sl, bu in ((noi, 0), (d["con"] - noi, 1)):
			if sl > EPS:
				ra.append({"ten": d["ten"], "ma": d["ma"], "con": sl, "phieu": d["phieu"], "bu": bu})
	return ra


def dong_de_noi(kho_xuat, kho_nhan, cac_ma, chon=None):
	"""Dòng yêu cầu để nối vào phiếu chuyển lập tay: phiếu người giao chọn trước, rồi tới các phiếu khác
	cùng kho xuất, kho nhận, món cần sớm trước. Khoá mọi phiếu MỘT lượt, giữ tới hết giao dịch.

	Phiếu lập quá NGAY_TU_NOI ngày thì máy không tự nối: hàng giao hôm nay chưa chắc cho yêu cầu cũ đó."""
	moc = getdate(add_days(nowdate(), -NGAY_TU_NOI))
	ung = {d["phieu"] for d in dong_con(kho_xuat=kho_xuat, kho_nhan=kho_nhan, cac_ma=cac_ma) if getdate(d["lap"]) >= moc}
	if chon:
		ung.add(chon)
	ds = dong_con(kho_nhan=kho_nhan, cac_ma=cac_ma, phieu=ung, khoa=True)
	ds = [d for d in ds if d["phieu"] == chon or d["kho_xuat"] == kho_xuat]
	ds.sort(key=lambda d: (d["phieu"] != chon, str(d["can_ngay"] or "9999"), str(d["luc"]), d["stt"]))
	return _de_noi(ds)


def dong_moi_kho_xuat(cac_ma, kho_xuat, kho_nhan):
	"""Dòng yêu cầu về kho nhận, không kể xin kho nào: máy lấy hàng kho khác cho phiếu đó thì phần xin cũng
	đã có hàng. Phiếu xin đúng kho xuất được trừ trước."""
	ds = dong_con(kho_nhan=kho_nhan, cac_ma=cac_ma, khoa=True)
	ds.sort(key=lambda d: (d["kho_xuat"] != kho_xuat, str(d["luc"]), d["stt"]))
	return _de_noi(ds)


def soan_duoc(dong):
	"""Bỏ phiếu đã giao một phần mà kho xuất hết sạch món còn thiếu: không còn gì để soạn, người xin tự
	chuyển sang kho khác hoặc chờ hàng về. Phiếu chưa giao gì vẫn hiện để kho trả lời. Trả gom_phieu."""
	ph = gom_phieu(dong)
	ma, kho = {d["ma"] for d in dong}, {d["kho_xuat"] for d in dong if d["kho_xuat"]}
	ton = {(b.item_code, b.warehouse) for b in frappe.get_all("Bin", filters={"warehouse": ["in", sorted(kho)], "item_code": ["in", sorted(ma)],
		"actual_qty": [">", EPS]}, fields=["item_code", "warehouse"], limit_page_length=0)} if ma and kho else set()
	return {k: p for k, p in ph.items() if not p["mot_phan"] or any((d["ma"], d["kho_xuat"]) in ton for d in p["dong"])}


def phieu_da_noi(ten, bo=None):
	"""Các phiếu xin mà phiếu chuyển vừa ghi sổ được nối vào, trừ phiếu người giao tự chọn."""
	ds = frappe.get_all("Stock Entry Detail", filters={"parent": ten, "material_request": ["is", "set"]}, pluck="material_request", limit_page_length=0)
	mr = frappe.get_all("Material Request", filters={"name": ["in", sorted(set(ds) - {bo}) or [""]], "material_request_type": "Material Transfer"},
		pluck="name", order_by="name", limit_page_length=0)
	return mr


def ton_kho_khac(cac_ma, bo_kho):
	"""{mã: [{kho, ton}]} ở Kho tổng, Lab và kho nguyên liệu các bếp, nhiều trước."""
	from vagabond.tu_chuyen_nvl import _kho_nguon

	kho = [k for k in _kho_nguon() if k not in set(bo_kho)]
	cac_ma = sorted({m for m in cac_ma if m})
	if not kho or not cac_ma:
		return {}
	ra = {}
	for b in frappe.get_all("Bin", filters={"item_code": ["in", cac_ma], "warehouse": ["in", kho], "actual_qty": [">", EPS]},
			fields=["item_code", "warehouse", "actual_qty"], order_by="actual_qty desc, warehouse asc", limit_page_length=0):
		ra.setdefault(b.item_code, []).append({"kho": b.warehouse, "ton": flt(b.actual_qty)})
	return ra


# ------------------------------------------------------------------ quyền

def _vai():
	return set(frappe.get_roles())


def _quyen_tren(nguoi_xin, kho_xuat):
	"""(được thu lại, được báo không giao) với người đang đăng nhập."""
	from vagabond import xuat_kho

	la_kho = bool(xuat_kho.VAI_XUAT & _vai()) and (kho_xuat in xuat_kho._kho_phu_trach() or xuat_kho.duoc_duyet())
	return nguoi_xin == frappe.session.user or xuat_kho.duoc_duyet(), la_kho


def _kho_xuat(doc):
	return doc.set_from_warehouse or next((d.from_warehouse for d in doc.items if d.from_warehouse), "") or ""


def _doc_phieu(name):
	doc = frappe.get_doc("Material Request", name)
	doc.check_permission("read")
	if doc.material_request_type != "Material Transfer":
		frappe.throw("Phiếu %s không phải yêu cầu điều chuyển." % name)
	return doc


# ------------------------------------------------------------------ cửa cho app

@frappe.whitelist()
def tinh_trang(name=None):
	"""Từng món của phiếu: xin, đã giao, còn thiếu theo đơn vị kho; các phiếu chuyển liên quan; việc làm được."""
	doc = _doc_phieu(name)
	dong = dong_con(phieu=name, du=True) if doc.docstatus == 1 else []
	thieu = [d for d in dong if d["con"] > EPS]
	kho_xuat = _kho_xuat(doc)
	ton = {b.item_code: flt(b.actual_qty) for b in frappe.get_all("Bin", filters={"warehouse": kho_xuat or "", "item_code": ["in", [d["ma"] for d in thieu] or [""]]},
		fields=["item_code", "actual_qty"], limit_page_length=0)}
	khac = ton_kho_khac([d["ma"] for d in thieu if ton.get(d["ma"], 0) < d["con"]], [kho_xuat, doc.set_warehouse or ""])
	moc = moc_thuong([d["ma"] for d in thieu if flt(d["he_so"]) > 1])
	chuyen = {}
	for r in frappe.db.sql("""select distinct s.name, s.docstatus, s.posting_date, s.vgb_nhan_tt, s.vgb_phieu_tra_thieu from `tabStock Entry` s
			join `tabStock Entry Detail` d on d.parent = s.name
			where (d.material_request = %(ph)s or d.vgb_giao_bu_cho in %(ds)s) and s.docstatus < 2 and ifnull(s.vgb_huy, 0) = 0
			order by s.posting_date, s.name""", {"ph": name, "ds": tuple(d["ten"] for d in dong) or ("",)}, as_dict=True):
		chuyen[r.name] = {"name": r.name, "ngay": str(r.posting_date or ""), "nhap": int(r.docstatus == 0), "nhan": r.vgb_nhan_tt or "", "tra": r.vgb_phieu_tra_thieu or ""}
	thu, khong = _quyen_tren(doc.owner, kho_xuat)
	tiep = frappe.get_all("Material Request Item", filters={O_TU: ["in", [d["ten"] for d in dong] or [""]], "docstatus": 1},
		fields=["parent", "item_name"], limit_page_length=0) if _co_o() else []
	return {"name": name, "tt": doc.status, "kho_xuat": kho_xuat, "kho_nhan": doc.set_warehouse or "",
		"dong": [{"ten": d["ten"], "ma": d["ma"], "ten_mon": d["ten_mon"] or d["ma"], "dvt": d["dvt"], "xin": flt(d["xin"]), "da_giao": d["da_giao"],
			"con": d["con"], "bo": flt(d["bo"]), "ly_do": d["ly_do"] or "", "sl_xin": flt(d["sl_xin"]), "dvt_xin": d["dvt_xin"],
			"ton": ton.get(d["ma"], 0.0), "khac": (khac.get(d["ma"]) or [])[:3] if d["con"] > EPS else [],
			"nghi": int(d["con"] > EPS and nghi_nham(d["xin"], d["he_so"], moc.get(d["ma"])))} for d in dong],
		"chuyen": list(chuyen.values()), "tiep": sorted({t.parent for t in tiep}),
		"thu_lai": int(bool(thieu) and thu), "khong_giao": int(bool(thieu) and khong), "xin_kho_khac": int(bool(thieu) and (thu or khong))}


@frappe.whitelist()
def dang_cho(kho_nhan=None, ma_hang=None, kho_xuat=None):
	"""Trước khi gửi phiếu xin: món nào kho này đang chờ rồi, và số xin nào có vẻ nhầm đơn vị."""
	if not VAI_XEM & _vai():
		frappe.throw("Chỉ kho, bếp và bộ phận được lập yêu cầu mới xem được phần này.")
	ma = [m for m in (json.loads(ma_hang) if isinstance(ma_hang, str) else ma_hang or []) if isinstance(m, str) and m]
	if not kho_nhan or not ma:
		return {"cho": {}, "moc": {}}
	cho = {}
	for d in dong_con(kho_nhan=kho_nhan, cac_ma=ma):
		cho.setdefault(d["ma"], []).append({"phieu": d["phieu"], "con": d["con"], "dvt": d["dvt"], "lap": str(d["lap"] or ""),
			"kho_xuat": d["kho_xuat"], "cung_kho": int(d["kho_xuat"] == kho_xuat), "nguoi": frappe.utils.get_fullname(d["nguoi"]) or ""})
	return {"cho": cho, "moc": moc_thuong(ma)}


VAI_XEM = {"Stock User", "Stock Manager", "Manufacturing User", "Manufacturing Manager", "Purchase User", "Purchase Manager", "Sales User",
	"Sales Manager", "Nhan hang dieu chuyen", "Kiểm kê viên", "System Manager", "Bộ phận đặt hàng"}


def _chon_dong(name, dong):
	"""Các dòng người dùng chọn kèm số, đọc lại dưới khoá. dong rỗng: mọi dòng còn thiếu, cả phần còn lại."""
	con = {d["ten"]: d for d in dong_con(phieu=name, khoa=True)}
	if not con:
		frappe.throw("Phiếu %s không còn món nào chờ giao. Mở lại phiếu để xem." % name)
	gui = json.loads(dong) if isinstance(dong, str) and dong else dong or []
	if not gui:
		return [(d, d["con"]) for d in con.values()]
	ra = []
	for x in gui:
		d, sl = con.get(x.get("ten")), flt(x.get("sl"))
		if not d:
			frappe.throw("Có món vừa được giao đủ trong lúc xem phiếu. Mở lại phiếu để lấy số mới.")
		if sl <= EPS or sl > d["con"] + EPS:
			frappe.throw("%s chỉ còn %g %s chờ giao. Mở lại phiếu để lấy số mới." % (d["ten_mon"] or d["ma"], d["con"], d["dvt"]))
		ra.append((d, min(sl, d["con"])))
	return ra


def _ghi_bo(name, chon, ly_do, dong_phieu=True):
	"""Ghi phần thôi không giao. Hết món chờ thì đóng phiếu, để ERPNext cũng thôi coi là hàng sắp về.
	dong_phieu False: chỉ ghi số. ERPNext không cho huỷ phiếu chuyển nối vào phiếu xin đã đóng."""
	for d, sl in chon:
		cu = (d["ly_do"] or "").strip()
		frappe.db.set_value("Material Request Item", d["ten"], {O_BO: round(flt(d["bo"]) + sl, 6),
			O_LY_DO: ((cu + "\n") if cu else "") + "%s: %g %s" % (ly_do, sl, d["dvt"])})
	doc = frappe.get_doc("Material Request", name)
	doc.add_comment("Comment", "%s: %s." % (ly_do, ", ".join("%s %g %s" % (d["ten_mon"] or d["ma"], sl, d["dvt"]) for d, sl in chon)))
	if dong_phieu and not dong_con(phieu=name, khoa=True) and doc.status in TT_CON:
		doc.flags.ignore_permissions = True
		doc.update_status("Stopped")
		return 1
	return 0


def _ten_toi():
	return frappe.utils.get_fullname(frappe.session.user) or frappe.session.user


@frappe.whitelist(methods=["POST"])
def thu_lai(name=None, dong=None):
	"""Người xin thôi không cần phần chưa giao nữa."""
	doc = _doc_phieu(name)
	if not _quyen_tren(doc.owner, "")[0]:
		frappe.throw("Chỉ người lập phiếu hoặc quản lý kho mới thu lại được yêu cầu này.")
	het = _ghi_bo(name, _chon_dong(name, dong), "%s thu lại" % _ten_toi())
	frappe.db.commit()
	return {"ok": 1, "dong_phieu": het}


@frappe.whitelist(methods=["POST"])
def khong_giao(name=None, ly_do=None, dong=None):
	"""Kho xuất báo không giao phần còn thiếu, người xin nhận tin kèm lý do."""
	doc = _doc_phieu(name)
	if not _quyen_tren("", _kho_xuat(doc))[1]:
		frappe.throw("Chỉ người giữ kho xuất mới báo không giao được.")
	ly_do = (ly_do or "").strip()
	if not ly_do:
		frappe.throw("Ghi lý do để người xin biết mà tìm cách khác.")
	chon = _chon_dong(name, dong)
	het = _ghi_bo(name, chon, "%s báo không giao, %s" % (_ten_toi(), ly_do[:200]))
	if doc.owner != frappe.session.user and "@" in (doc.owner or ""):
		frappe.get_doc({"doctype": "Notification Log", "for_user": doc.owner, "type": "Alert", "document_type": "Material Request", "document_name": name,
			"subject": ("Kho không giao %s: %s" % (", ".join(d["ten_mon"] or d["ma"] for d, _sl in chon[:3]), ly_do))[:140]}).insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "dong_phieu": het}


@frappe.whitelist(methods=["POST"])
def xin_kho_khac(name=None, kho=None, dong=None):
	"""Kho được xin đã hết: chuyển đúng phần còn thiếu sang phiếu xin kho đang có hàng.

	Phiếu gốc giảm đúng phần đó và hai phiếu nối nhau, trong MỘT giao dịch: không lúc nào cùng một
	nhu cầu nằm ở hai phiếu. Kho mới vẫn tự soạn hàng và ghi sổ, máy không trừ kho của ai."""
	doc = _doc_phieu(name)
	thu, khong = _quyen_tren(doc.owner, _kho_xuat(doc))
	if not (thu or khong):
		frappe.throw("Chỉ người lập phiếu hoặc người giữ kho xuất mới chuyển yêu cầu sang kho khác được.")
	if not kho or kho in (_kho_xuat(doc), doc.set_warehouse) or not frappe.db.exists("Warehouse", {"name": kho, "is_group": 0, "disabled": 0}):
		frappe.throw("Chọn một kho khác đang có hàng.")
	chon = _chon_dong(name, dong)
	moi = frappe.new_doc("Material Request")
	moi.update({"material_request_type": "Material Transfer", "transaction_date": nowdate(), "company": doc.company,
		"schedule_date": max(str(doc.schedule_date or ""), nowdate()), "set_from_warehouse": kho, "set_warehouse": doc.set_warehouse})
	for o in ("bo_phan_yeu_cau", "nguoi_yeu_cau", "custom_bep_nhan"):
		if doc.meta.has_field(o):
			moi.set(o, doc.get(o))
	for d, sl in chon:
		moi.append("items", {"item_code": d["ma"], "qty": sl, "uom": d["dvt"], "stock_uom": d["dvt"], "conversion_factor": 1,
			"schedule_date": moi.schedule_date, "from_warehouse": kho, "warehouse": d["kho_nhan"], O_TU: d["ten"]})
	moi.flags.ignore_permissions = True
	moi.insert(ignore_permissions=True)
	moi.submit()
	# Người xin vẫn là chủ phiếu mới: thu lại được, và nhận tin khi kho mới báo không giao.
	if moi.owner != doc.owner:
		moi.db_set("owner", doc.owner, update_modified=False)
	_ghi_bo(name, chon, "Chuyển sang xin %s, phiếu %s" % (frappe.db.get_value("Warehouse", kho, "warehouse_name") or kho, moi.name))
	frappe.db.commit()
	return {"ok": 1, "name": moi.name}


def khi_huy(doc, method=None):
	"""Hook Material Request on_cancel: huỷ phiếu xin kho khác thì phần đó về lại phiếu gốc, phiếu gốc mở lại."""
	if doc.get("material_request_type") != "Material Transfer":
		return
	ve = [(r.get(O_TU), flt(r.stock_qty) - flt(r.get(O_BO))) for r in doc.items if r.get(O_TU)]
	if not ve:
		return
	cha = {r.name: r for r in frappe.get_all("Material Request Item", filters={"name": ["in", [t for t, _s in ve]], "docstatus": 1},
		fields=["name", "parent"], limit_page_length=0)}
	for ten in sorted({r.parent for r in cha.values()}):
		goc = frappe.get_doc("Material Request", ten, for_update=True)
		for dong, sl in ve:
			if dong in cha and cha[dong].parent == ten and sl > EPS:
				bo = flt(frappe.db.get_value("Material Request Item", dong, O_BO, for_update=True))
				frappe.db.set_value("Material Request Item", dong, O_BO, max(0.0, round(bo - sl, 6)))
		goc.add_comment("Comment", "Phiếu %s đã huỷ, phần chuyển sang đó quay lại chờ ở phiếu này." % doc.name)
		if goc.status == "Stopped":
			goc.flags.ignore_permissions = True
			goc.update_status("Submitted")


# ------------------------------------------------------------------ Việc cần làm

def viec(kho, nguoi):
	"""Dòng Việc cần làm của nhóm Chuyển kho: soạn hàng, đếm hàng tới, và hỏi lại phiếu quá hạn."""
	from vagabond import nhan_dieu_chuyen as ndc

	nay, ra = getdate(nowdate()), []

	def tre(ngay):
		return bool(ngay) and getdate(ngay) < nay
	if kho:
		for p in soan_duoc(dong_con(kho_xuat=kho)).values():
			ra.append({"loai": "chuyen_kho", "ma": p["name"], "nhom": "Kho bạn giữ phải soạn hàng",
				"phu": "%s → %s, %s%d món" % (p["kho_xuat"] or "", p["kho_nhan"] or "", "còn thiếu " if p["mot_phan"] else "", p["so_mon"]),
				"ngay": p["can_ngay"], "tt": "tre_hen" if tre(p["can_ngay"]) else "cho_soan"})
		nhan = [k for k in kho if ndc.phai_bam_nhan(k)]
		for s in frappe.get_all("Stock Entry", filters={"docstatus": 1, "purpose": "Material Transfer", "to_warehouse": ["in", nhan or [""]], "vgb_huy": ["!=", 1],
				"vgb_nhan_tt": ["is", "not set"], "vgb_tra_thieu_cua": ["is", "not set"], "posting_date": [">=", add_days(nowdate(), -30)]},
				fields=["name", "from_warehouse", "to_warehouse", "posting_date"], order_by="posting_date asc, name asc", limit_page_length=0) if nhan else []:
			ra.append({"loai": "chuyen_kho", "ma": s.name, "nhan": 1, "nhom": "Hàng đã chuyển, chờ bạn xác nhận nhận",
				"phu": "%s → %s" % (s.from_warehouse or "", s.to_warehouse or ""), "ngay": str(s.posting_date or ""), "tt": "cho_nhan"})
	da = {x["ma"] for x in ra}
	for p in gom_phieu([d for d in dong_con(nguoi=nguoi) if not cint(d["may"])]).values():
		if p["name"] in da or not p["can_ngay"] or getdate(p["can_ngay"]) >= getdate(add_days(nowdate(), -NGAY_HOI_LAI)):
			continue
		ra.append({"loai": "chuyen_kho", "ma": p["name"], "nhom": "Yêu cầu của bạn quá hẹn, còn cần không?",
			"phu": "%s còn thiếu %d món. Không cần nữa thì mở phiếu, bấm Thu lại." % (p["kho_xuat"] or "", p["so_mon"]), "ngay": p["can_ngay"], "tt": "tre_hen"})
	return ra
