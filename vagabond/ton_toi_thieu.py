# -*- coding: utf-8 -*-
"""v1035: máy tính tồn tối thiểu của Kho tổng 307 và soạn hàng cần mua (anh Việt 24/12/2026).

Anh Việt: Thu mua chủ động đi mua, gom hàng về trữ, khống chế tồn kho trong một mức tiền,
giải phóng bếp khỏi việc đặt hàng.

Luật:
  - Chỉ nguyên vật liệu ở Kho tổng 307. Nhu cầu là lượng Kho tổng xuất ra thật (chuyển cho
    bếp, xuất dùng), lấy mức cao hơn giữa 28 ngày và 7 ngày gần nhất để bắt kịp mùa cao điểm.
  - Món xuất dưới 4 ngày trong 28 ngày là món ít dùng: bếp tự xin, máy không đoán.
  - Tồn tối thiểu = lượng dùng một ngày x (số ngày nhà cung cấp giao + số ngày dự phòng).
    Dưới mức đó thì mua đủ dùng thêm "số ngày mua đủ dùng".
  - Hàng tươi, mau hỏng (ô Hạn sử dụng trên món): không trữ quá nửa hạn dùng.
  - Trần tiền: giá trị hàng dự kiến nằm ở Kho tổng lúc hàng về. Vượt trần thì hoãn món chưa
    gấp; món sẽ hết trước khi hàng về thì luôn mua. Máy chỉ soạn mỗi sáng một lần, nên món
    chờ tới sáng mai mới đặt là trễ cũng tính là gấp.

Thay cho viec_tu_dong.goi_y_mua: bản đó tính cả kho bếp, coi hàng chuyển sang bếp là đã dùng
hết, xin cả bao bì, đồ in và đòi người gửi duyệt nháp.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import math

import frappe
from frappe.utils import add_days, cint, date_diff, flt, getdate, nowdate

SO_NGAY_DO = 28
SO_NGAY_GAN = 7
IT_NHAT_NGAY_XUAT = 4
NGAY_CHO_MAC_DINH = 5
NGAY_CHO_TOI_DA = 21
SO_NGAY_DO_GIAO = 120
SO_NGAY_NGHI = 3
NHIP_NGAY = 1
NHOM_NVL = ("Nguyên vật liệu Thô", "Nguyên vật liệu Sonneto")
EPS = 0.0001
BO_PHAN_KE_HOACH = "Hệ thống, kế hoạch sản xuất"


# ================================================================== THUẦN


def dung_mot_ngay(xuat, hom_nay):
	"""Lượng xuất một ngày. `xuat`: {ngày: số}. THUẦN. Món ít ngày xuất thì 0."""
	trong = {getdate(n): flt(s) for n, s in (xuat or {}).items() if flt(s) > 0 and 0 < date_diff(hom_nay, n) <= SO_NGAY_DO}
	if len(trong) < IT_NHAT_NGAY_XUAT:
		return 0.0
	gan = sum(s for n, s in trong.items() if date_diff(hom_nay, n) <= SO_NGAY_GAN)
	return max(sum(trong.values()) / SO_NGAY_DO, gan / SO_NGAY_GAN)


def ngay_cho_hang(cac_lan):
	"""Số ngày từ lúc đặt tới lúc nhận: trung vị các lần mua, chưa có thì mặc định. THUẦN."""
	ds = sorted(max(cint(x), 0) for x in cac_lan or [])
	if not ds:
		return NGAY_CHO_MAC_DINH
	return min(max(ds[len(ds) // 2], 1), NGAY_CHO_TOI_DA)


def theo_han(du_phong, du_dung, han):
	"""(ngày dự phòng, ngày mua đủ dùng) sau khi xét hạn dùng của món. THUẦN.

	Trái cây hạn 7 ngày mà mua đủ 7 ngày cộng 3 ngày dự phòng là bỏ. han trống hay 0 là chưa khai."""
	du_phong, du_dung, han = cint(du_phong), cint(du_dung), cint(han)
	if han <= 0:
		return du_phong, du_dung
	du_phong = min(du_phong, max(han // 4, 1))
	return du_phong, min(du_dung, max(han // 2, 1))


def _gap(m):
	"""Món phải mua sáng nay: chờ lượt soạn sáng mai thì hết trước khi hàng về. THUẦN."""
	return flt(m["con_ngay"]) <= flt(m["cho"]) + NHIP_NGAY


def can_mua(co, dung, cho, du_phong, du_dung):
	"""(tồn tối thiểu, số cần mua) theo đơn vị kho. THUẦN.

	co: tồn cộng đang chờ về, trừ phần bếp đã xin chưa lấy. Số mua để LÚC HÀNG VỀ đủ `du_dung` ngày:
	hết hàng trước khi giao thì mấy ngày trống đó không ai dùng, không mua bù, nếu không hàng tươi về
	là vượt hạn. co âm là phần bếp đang xin mà kho không có, hàng về phải giao trả đủ."""
	toi_thieu = flt(dung) * (flt(cho) + flt(du_phong))
	if flt(dung) <= 0 or flt(co) >= toi_thieu - EPS:
		return round(toi_thieu, 3), 0.0
	luc_ve = flt(co) if flt(co) < 0 else max(flt(co) - flt(dung) * flt(cho), 0)
	return round(toi_thieu, 3), round(max(flt(dung) * flt(du_dung) - luc_ve, 0), 6)


def chan_goi(can, he_so):
	"""Số gói mua (đơn vị mua) đủ cho `can` đơn vị kho, làm tròn lên. THUẦN."""
	he_so = flt(he_so) or 1.0
	return int(math.ceil(flt(can) / he_so - 1e-6)) if flt(can) > EPS else 0


def gia_nhom(ma, cac_ma, gia, bin_):
	"""Giá một đơn vị kho của mã chung. THUẦN.

	Mã chung mới gom chưa mua lần nào, chưa có tồn riêng: lấy giá mua của mã theo hãng (cao nhất,
	để không lọt trần), rồi tới giá trị tồn bình quân. Trả 0 chỉ khi cả nhóm không có giá nào."""
	def mua(m):
		return flt((gia.get(m) or {}).get("gia"))
	co = [b for b in ((bin_.get(m) or {}) for m in cac_ma) if flt(b.get("actual_qty")) > EPS and flt(b.get("stock_value")) > 0]
	sl = sum(flt(b.get("actual_qty")) for b in co)
	return (mua(ma) or max([mua(m) for m in cac_ma] or [0]) or (sum(flt(b.get("stock_value")) for b in co) / sl if sl else 0)
		or max([flt((bin_.get(m) or {}).get("valuation_rate")) for m in cac_ma] or [0]))


def chia_tran(mon, gia_tri_nen, tran):
	"""Chia các món cần mua thành (mua, hoãn) theo trần tiền. THUẦN.

	mon: [{ma, tien, con_ngay, cho}]. Món hết trước khi hàng về luôn mua, rồi tới món còn ít
	ngày nhất. tran trống hay 0 là không đặt trần."""
	mua, hoan, tong = [], [], flt(gia_tri_nen)
	for m in sorted(mon or [], key=lambda x: (not _gap(x), flt(x["con_ngay"]), x["ma"])):
		gap = _gap(m)
		if gap or flt(tran) <= 0 or tong + flt(m["tien"]) <= flt(tran) + EPS:
			mua.append(dict(m, gap=1 if gap else 0))
			tong += flt(m["tien"])
		else:
			hoan.append(dict(m, gap=0))
	return mua, hoan, round(tong)


# ============================================================ PHẦN CHẠM HỆ


def _nhom():
	ra = set(NHOM_NVL)
	for g in NHOM_NVL:
		if frappe.db.exists("Item Group", g):
			ra |= set(frappe.db.get_descendants("Item Group", g) or [])
	return sorted(ra)


def _xuat(kho, cac_ma, hom_nay, so_ngay=SO_NGAY_DO):
	ra = {}
	for r in frappe.db.sql("""select item_code as ma, posting_date as ngay, -sum(actual_qty) as sl
			from `tabStock Ledger Entry`
			where is_cancelled = 0 and actual_qty < 0 and voucher_type = 'Stock Entry'
				and warehouse = %(kho)s and item_code in %(ma)s and posting_date >= %(tu)s and posting_date < %(nay)s
			group by item_code, posting_date""", {"kho": kho, "ma": tuple(cac_ma), "nay": hom_nay,
			"tu": add_days(hom_nay, -so_ngay)}, as_dict=True):
		ra.setdefault(r.ma, {})[str(r.ngay)] = flt(r.sl)
	return ra


def _cho_giao(cac_ma, hom_nay):
	ra = {}
	for r in frappe.db.sql("""select pri.item_code as ma, datediff(pr.posting_date, po.transaction_date) as ngay
			from `tabPurchase Receipt Item` pri join `tabPurchase Receipt` pr on pr.name = pri.parent
				join `tabPurchase Order` po on po.name = pri.purchase_order
			where pr.docstatus = 1 and pr.is_return = 0 and pri.item_code in %(ma)s and pr.posting_date >= %(tu)s""",
			{"ma": tuple(cac_ma), "tu": add_days(hom_nay, -SO_NGAY_DO_GIAO)}, as_dict=True):
		ra.setdefault(r.ma, []).append(r.ngay)
	return ra


def _bep_dang_xin(kho, cac_ma):
	"""Phiếu xin chuyển kho đã gửi mà Kho tổng chưa giao, theo đơn vị kho. Dòng xin nhầm đơn vị thì không
	tính vào số cần mua: màn phiếu xin nhắc người lập sửa."""
	from vagabond import phieu_xin

	return phieu_xin.tong_theo_mon(phieu_xin.bo_dong_nghi_nham(
		phieu_xin.dong_con(kho_xuat=kho, cac_ma=cac_ma, tu_ngay=add_days(nowdate(), -SO_NGAY_GAN))))


def dong_don_nhap(cac_ma, bo_qua_don=None, kho=None):
	"""Từng dòng đơn mua NHÁP còn hiệu lực: [{ma, sl (đơn vị kho), hen}]. Chốt đơn mà chưa xác nhận được (thiếu giá,
	thiếu ngày) thì đơn nằm nháp, dòng xin đã rời Gom: không đếm ở đây là lần sau đặt trùng.

	Dòng còn hiện ở Gom chỉ mang phần CHƯA nằm trong đơn nháp nên không đếm hai lần. Bỏ đơn nháp quá lâu không ai xác nhận.
	bo_qua_don: đơn đang được hỏi, không tính chính nó. kho None là mọi kho."""
	from vagabond.gom_mua import SO_NGAY_DA_DUYET

	if not cac_ma:
		return []
	dk = " and coalesce(nullif(poi.warehouse, ''), %(kho)s) = %(kho)s" if kho else ""
	return frappe.db.sql("""select poi.item_code as ma, poi.qty * poi.conversion_factor as sl, coalesce(poi.schedule_date, po.schedule_date) as hen
			from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
			where po.docstatus = 0 and coalesce(po.vgb_huy, 0) = 0 and po.name != %(bo)s and po.creation >= %(tu)s and poi.item_code in %(ma)s""" + dk,
		{"kho": kho, "ma": tuple(cac_ma), "bo": bo_qua_don or "", "tu": add_days(nowdate(), -SO_NGAY_DA_DUYET)}, as_dict=True)


def _don_nhap(kho, cac_ma, bo_qua_don=None):
	"""{mã: lượng nằm trong đơn mua nháp về kho này}."""
	ra = {}
	for r in dong_don_nhap(cac_ma, bo_qua_don, kho):
		ra[r.ma] = ra.get(r.ma, 0) + flt(r.sl)
	return ra


def _vua_tu_choi(cac_ma):
	"""Món hệ thống soạn mà Thu mua vừa từ chối: nghỉ mấy ngày rồi mới soạn lại."""
	return {r[0] for r in frappe.db.sql("""select distinct mri.item_code from `tabMaterial Request Item` mri
			join `tabMaterial Request` mr on mr.name = mri.parent
		where mr.docstatus = 1 and mr.vgb_may_soan = 1 and mri.item_code in %(ma)s and mri.duyet_luc >= %(tu)s
			and coalesce(mri.nguoi_duyet_dong, '') != '' and (coalesce(mri.sl_duyet, 0) <= 0 or coalesce(mri.ly_do_duyet, '') != '')""",
		{"ma": tuple(cac_ma), "tu": add_days(nowdate(), -SO_NGAY_NGHI)})}


def gop_so(mon, kho, hom_nay, cho_gom, thieu=None, bin_=None, so_ngay=SO_NGAY_DO):
	"""{mã: tồn, giá trị, đang chờ về, bếp đang xin, lượng xuất từng ngày, các lần giao} của một kho, mã theo hãng cộng
	về mã chung. Một nguồn cho lượt soạn mỗi sáng và số nên đặt ở mọi chỗ đặt hàng (nen_dat_deu.py)."""
	from vagabond import duyet_ycmh
	from vagabond.hang_duoc_mua import ma_chung_cua

	ma = sorted(mon)
	if bin_ is None:
		bin_ = {b.item_code: b for b in frappe.get_all("Bin", filters={"warehouse": kho, "item_code": ["in", ma]},
			fields=["item_code", "actual_qty", "stock_value"], limit_page_length=0)}
	xuat, giao, xin = _xuat(kho, ma, hom_nay, so_ngay), _cho_giao(ma, hom_nay), _bep_dang_xin(kho, ma)
	bc = duyet_ycmh.boi_canh_hang(ma, kho=kho, ve_dung_kho=1)
	# Mã theo hãng đã gom thì mọi con số về mã chung; khác đơn vị kho thì không cộng được, để riêng.
	ve = {c: d for c, d in ma_chung_cua(ma).items() if d in mon and mon[c].stock_uom == mon[d].stock_uom}
	gop = {}
	for m in ma:
		g = gop.setdefault(ve.get(m, m), {"ton": 0.0, "tien": 0.0, "cho_ve": 0.0, "xin": 0.0, "thieu": 0.0, "xuat": {}, "giao": [], "cac_ma": []})
		g["cac_ma"].append(m)
		b, c = bin_.get(m) or {}, bc.get(m) or {}
		g["ton"] += max(flt(b.get("actual_qty")), 0)
		g["tien"] += max(flt(b.get("stock_value")), 0)
		# Đang chờ về KHO NÀY gồm đơn mua chưa giao, đơn mua nháp và yêu cầu mua chưa lên đơn: không xin trùng.
		g["cho_ve"] += flt(c.get("cho_ve")) + cho_gom.get(m, 0)
		g["xin"] += xin.get(m, 0)
		g["thieu"] += flt((thieu or {}).get(m))
		g["giao"] += giao.get(m, [])
		for n, s in xuat.get(m, {}).items():
			g["xuat"][n] = g["xuat"].get(n, 0) + s
	return gop


def tinh(du_phong=3, du_dung=7, tran=0, kho=None, thieu=None):
	"""Tồn tối thiểu và hàng cần mua của Kho tổng.

	thieu: {mã: số theo đơn vị kho} nguyên liệu kế hoạch sản xuất thiếu mà Kho tổng cũng không có
	(kho_san_xuat.thieu_ca_kho_tong). Trừ phần đang chờ về; còn lại phải mua ngay, dù món ít dùng
	không có tồn tối thiểu. Dòng như vậy mang `ke_hoach` = 1.
	Trả {mua, hoan, gia_tri, du_kien, tran}: mua, hoan là danh sách món kèm số gói mua."""
	from vagabond import gia_mua, gom_mua
	from vagabond.kho_san_xuat import KHO_GOC

	kho, hom_nay = kho or KHO_GOC, getdate(nowdate())
	rong = {"mua": [], "hoan": [], "gia_tri": 0, "du_kien": 0, "tran": flt(tran)}
	mon = {i.name: i for i in frappe.get_all("Item", filters={"item_group": ["in", _nhom()], "is_stock_item": 1},
		fields=["name", "item_name", "stock_uom", "purchase_uom", "disabled", "is_purchase_item", "vgb_hang_can", "shelf_life_in_days", "end_of_life"],
		limit_page_length=0)}
	if not mon:
		return rong
	ma = sorted(mon)
	bin_ = {b.item_code: b for b in frappe.get_all("Bin", filters={"warehouse": kho, "item_code": ["in", ma]},
		fields=["item_code", "actual_qty", "stock_value", "valuation_rate"], limit_page_length=0)}
	gia = gia_mua.gia_kho(ma)
	# Chỉ tính yêu cầu mua còn hiện ở Gom yêu cầu mua. Phiếu cũ đã duyệt mà đơn mua lập tay không
	# nối phiếu thì treo mãi: đếm cả chúng là món nào cũng tưởng đang chờ mua.
	dang_gom = gom_mua.dong_cho_gom(ma)
	cho_gom = _don_nhap(kho, ma)
	for d in dang_gom:
		if (d.get("kho") or kho) == kho:
			cho_gom[d["ma"]] = cho_gom.get(d["ma"], 0) + flt(d["xin"])
	gop = gop_so(mon, kho, hom_nay, cho_gom, thieu, bin_)
	he_so = {(r.parent, r.uom): flt(r.conversion_factor) for r in frappe.get_all("UOM Conversion Detail",
		filters={"parent": ["in", ma], "parenttype": "Item"}, fields=["parent", "uom", "conversion_factor"], limit_page_length=0)}
	nghi = _vua_tu_choi(ma)
	can, nen = [], 0.0
	for m, g in gop.items():
		i = mon[m]
		dung, cho = dung_mot_ngay(g["xuat"], hom_nay), ngay_cho_hang(g["giao"])
		don_gia = gia_nhom(m, g["cac_ma"], gia, bin_)
		co = g["ton"] + g["cho_ve"] - g["xin"]
		gia_ton = g["tien"] / g["ton"] if g["ton"] > EPS else don_gia
		nen += max(co - dung * cho, 0) * gia_ton
		# Mã hết hạn dùng: ERPNext chặn cả phiếu vì một dòng, các món khác mất theo.
		if i.disabled or not i.is_purchase_item or m in nghi or (i.end_of_life and getdate(i.end_of_life) <= hom_nay):
			continue
		toi_thieu, sl = can_mua(co, dung, cho, *theo_han(du_phong, du_dung, i.shelf_life_in_days))
		phai_co = max(g["thieu"] - g["cho_ve"], 0)
		sl = max(sl, phai_co)
		if sl <= EPS:
			continue
		dvt, hs = i.stock_uom, 1.0
		if i.purchase_uom and not i.vgb_hang_can and he_so.get((m, i.purchase_uom)):
			dvt, hs = i.purchase_uom, he_so[(m, i.purchase_uom)]
		goi = chan_goi(sl, hs)
		can.append({"ma": m, "ten": i.item_name or m, "dvt_kho": i.stock_uom, "ton": round(g["ton"], 3), "cho_ve": round(g["cho_ve"], 3),
			"dung": round(dung, 3), "cho": cho, "toi_thieu": toi_thieu, "ke_hoach": 1 if phai_co > EPS else 0,
			"con_ngay": 0 if phai_co > EPS else round(max(co, 0) / dung, 1),
			"sl": goi, "dvt": dvt, "he_so": hs, "tien": round(goi * hs * don_gia)})
	mua, hoan, du_kien = chia_tran(can, nen, tran)
	return {"mua": mua, "hoan": hoan, "gia_tri": round(sum(g["tien"] for g in gop.values())), "du_kien": du_kien, "tran": flt(tran)}


def don_phieu_cu(chi=None):
	"""Huỷ phiếu máy soạn chưa ai đụng tới, để số hôm nay thay số cũ.

	Chỉ phiếu mang dấu Máy soạn, chưa dòng nào có người duyệt hay lên đơn (kể cả đơn nháp).
	`chi`: chỉ xét các phiếu này (ca kiểm truyền vào để không đụng phiếu thật)."""
	from vagabond.gop_dong_mua import con_don
	from vagabond.viec_tu_dong import loc_may_soan

	bo = []
	for ten in frappe.get_all("Material Request", filters=loc_may_soan(docstatus=1, status="Pending"), pluck="name", limit_page_length=0):
		if chi is not None and ten not in chi:
			continue
		d = frappe.get_doc("Material Request", ten, for_update=True)
		if d.docstatus != 1 or any((r.get("nguoi_duyet_dong") or "").strip() or flt(r.ordered_qty) for r in d.items):
			continue
		if frappe.db.exists("Purchase Order Item", {"material_request": ten, "docstatus": ["<", 2]}) or con_don(ten):
			continue
		d.flags.ignore_permissions = True
		d.cancel()
		bo.append(ten)
	return bo


def lap_phieu(mua, kho=None, bo_phan="Hệ thống, tồn tối thiểu"):
	"""Một phiếu yêu cầu mua ĐÃ GỬI cho Kho tổng: vào thẳng Gom yêu cầu mua, Thu mua chốt.

	Không ghi sổ kho, không ghi tiền. Đơn mua chỉ sinh ra khi Thu mua bấm Chốt đơn."""
	from vagabond.kho_san_xuat import KHO_GOC

	if not mua:
		return None
	kho, ngay = kho or KHO_GOC, getdate(nowdate())
	mr = frappe.new_doc("Material Request")
	mr.material_request_type = "Purchase"
	mr.vgb_may_soan = 1
	mr.company = frappe.db.get_value("Warehouse", kho, "company")
	mr.transaction_date = ngay
	mr.set_warehouse = kho
	if frappe.get_meta("Material Request").has_field("bo_phan_yeu_cau"):
		mr.bo_phan_yeu_cau = bo_phan
	for m in mua:
		can = add_days(ngay, max(int(flt(m["con_ngay"])), 1))
		mr.append("items", {"item_code": m["ma"], "qty": m["sl"], "uom": m["dvt"], "stock_uom": m["dvt_kho"],
			"conversion_factor": m["he_so"], "warehouse": kho, "schedule_date": can})
	mr.schedule_date = min(getdate(r.schedule_date) for r in mr.items)
	mr.flags.ignore_permissions = True
	mr.insert(ignore_permissions=True)
	mr.submit()
	return mr.name


def cau_tinh_hinh(c):
	"""Dòng tình hình trên thẻ ở Cài đặt tự động hoá: (câu, màu)."""
	k = tinh(c.get("nguong"), c.get("du"), c.get("tran_tien"))
	cau = "Tồn Kho tổng %s đ" % _tien(k["gia_tri"])
	if k["tran"]:
		cau += " trên trần %s đ" % _tien(k["tran"])
	if k["mua"]:
		cau += ", %d món cần mua thêm" % len(k["mua"])
	if k["hoan"]:
		cau += ", hoãn %d món vì vượt trần" % len(k["hoan"])
	return cau, "y" if k["mua"] or k["hoan"] else "g"


def _tien(n):
	return "{:,.0f}".format(flt(n)).replace(",", ".")
