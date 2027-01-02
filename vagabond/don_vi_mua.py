"""v1143: đơn vị mua gợi ý của từng món, và lời nhắc khi phiếu xin ghi số quá nhỏ.

Anh Việt 28/12/2026: "làm sao để không gõ nhầm 3ML, máy phải nhắc hay tự map chứ". Dầu bắp
chưa khai đơn vị mua nên phiếu xin lấy đơn vị kho (ML), bếp xin 3 chai thành 3 ML, đi thẳng lên
đơn mua. Đơn vị gợi ý lấy theo thứ tự: đơn vị mua đã khai trên món, Kg cho hàng cân, đơn vị hay
mua nhất trong một năm, rồi quy cách đóng gói duy nhất đã khai. Chỉ nhắc, không chặn.
"""

import json

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond.ten_hang_ncc import _DON_VI_DO, khoa

# Xin dưới một phần mười của một đơn vị mua (dưới 90 ML khi mua theo Chai 900 ML) thì nhắc.
PHAN_NHO = 0.1


def chon_don_vi(dvt_kho, dvt_khai, hang_can, quy_doi, da_mua):
	"""{"dvt", "he_so"} của đơn vị nên dùng khi xin mua. THUẦN.

	quy_doi: {đơn vị: hệ số về đơn vị kho}. da_mua: [(đơn vị, số đơn mua, ngày gần nhất)].
	Đơn vị thiếu quy đổi thì bỏ qua. Lấy đơn vị mua NHIỀU lần nhất, không lấy lần cuối: lần cuối
	có thể chính là đơn ghi nhầm."""
	hs = {k: flt(v) for k, v in (quy_doi or {}).items() if flt(v) > 0}
	hs[dvt_kho] = 1.0
	if dvt_khai in hs:
		return {"dvt": dvt_khai, "he_so": hs[dvt_khai]}
	if hang_can and "Kg" in hs:
		return {"dvt": "Kg", "he_so": hs["Kg"]}
	mua = [x for x in da_mua or [] if x[0] in hs]
	if mua:
		dvt = max(mua, key=lambda x: (x[1], str(x[2])))[0]
	else:
		goi = [k for k in hs if k != dvt_kho and hs[k] > 1 and khoa(k) not in _DON_VI_DO]
		dvt = goi[0] if len(goi) == 1 else dvt_kho
	return {"dvt": dvt, "he_so": hs[dvt]}


def nghi_nham(so, he_so, goi_y):
	"""Số xin quá nhỏ so với một đơn vị mua. THUẦN. so, he_so: số và hệ số của dòng phiếu xin."""
	cf = flt((goi_y or {}).get("he_so"))
	he_so = flt(he_so) or 1.0
	return bool(flt(so) > 0 and cf > he_so and flt(so) * he_so < PHAN_NHO * cf)


def dvt_dat(so_kho, dvt, he_so, goi_y):
	"""Đơn vị ghi trên đơn mua của dòng xin theo đơn vị kho: ra số chẵn đơn vị mua thì ghi đơn vị mua
	(2.700 ML là 3 Chai). Trả (đơn vị, hệ số). THUẦN."""
	cf = flt((goi_y or {}).get("he_so"))
	he_so = flt(he_so) or 1.0
	if he_so != 1 or cf <= 1:
		return dvt, he_so
	so = flt(so_kho) / cf
	return (goi_y["dvt"], cf) if so > 0.5 and abs(so - round(so)) < 1e-6 else (dvt, he_so)


def so_dung(d, goi_y):
	"""Số xin (đơn vị kho) nếu dòng đúng ra ghi theo đơn vị mua; None khi dòng không đáng ngờ. THUẦN.

	Xét SỐ GỐC trên phiếu: phiếu 2.700 ML đã mua 2.697 thì còn 3 ML là phần thiếu thật, không phải
	gõ nhầm (Codex PR 1140). Dòng đã lên đơn một phần cũng thôi, vì người mua đã xem số rồi."""
	he_so = flt(d.get("cf")) or 1.0
	so = flt(d.get("xin")) / he_so
	goc = so if d.get("qty") is None else flt(d["qty"])
	if flt(d.get("len_don")) > 0 or not (nghi_nham(so, he_so, goi_y) and nghi_nham(goc, he_so, goi_y)):
		return None
	return round(so * flt(goi_y["he_so"]), 6)


def gan_nhac(nhom, dong, goi_y):
	"""Gắn `don_vi_nho` vào món ở Gom yêu cầu mua khi có phiếu xin số quá nhỏ. THUẦN.

	`nen` là số mua (đơn vị kho) nếu các dòng đó đúng ra tính theo đơn vị mua; `dung` trên từng
	phiếu là phần của riêng phiếu đó, để chia hàng đúng kho."""
	theo_ten = {d["ten"]: d for d in dong or []}
	for g in nhom or []:
		for m in g["mon"]:
			y, cac, nen = (goi_y or {}).get(m["ma"]), [], flt(m["xin"])
			for p in m["phieu"]:
				d = theo_ten.get(p["dong"]) or {}
				dung = so_dung(dict(d, xin=p["xin"]), y)
				if dung is not None:
					p["dung"] = dung
					cac.append({"phieu": p["phieu"], "so": round(flt(p["xin"]) / (flt(d.get("cf")) or 1.0), 6), "dvt": d.get("uom") or m["dvt"]})
					nen += dung - flt(p["xin"])
			if cac:
				m["don_vi_nho"] = {"dvt": y["dvt"], "he_so": y["he_so"], "phieu": cac, "nen": round(nen, 6)}
	return nhom


# ============================================================ PHẦN CHẠM HỆ


def cung_quy_cach(xem, y):
	"""Quy cách người bấm đã xem {"dvt", "he_so"} có đúng quy cách bây giờ không. THUẦN."""
	return isinstance(xem, dict) and bool(y) and xem.get("dvt") == y["dvt"] and abs(flt(xem.get("he_so")) - flt(y["he_so"])) < 1e-6


def cua_mon(cac_ma):
	"""{mã: {"dvt", "he_so"}} cho các mã đưa vào."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	if not cac_ma:
		return {}
	quy_doi, da_mua = {}, {}
	for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ["in", cac_ma], "parenttype": "Item"},
			fields=["parent", "uom", "conversion_factor"], limit_page_length=0):
		quy_doi.setdefault(r.parent, {})[r.uom] = r.conversion_factor
	for r in frappe.db.sql("""select poi.item_code as ma, poi.uom, count(distinct po.name) as so, max(po.transaction_date) as ngay
			from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
			where po.docstatus = 1 and poi.item_code in %(ma)s and po.transaction_date >= %(tu)s
			group by poi.item_code, poi.uom""", {"ma": tuple(cac_ma), "tu": add_days(nowdate(), -365)}, as_dict=True):
		da_mua.setdefault(r.ma, []).append((r.uom, r.so, r.ngay))
	return {i.name: chon_don_vi(i.stock_uom, i.purchase_uom, i.vgb_hang_can, quy_doi.get(i.name), da_mua.get(i.name))
		for i in frappe.get_all("Item", filters={"name": ["in", cac_ma]},
			fields=["name", "stock_uom", "purchase_uom", "vgb_hang_can"], limit_page_length=0)}


@frappe.whitelist()
def goi_y(ma_hang):
	"""Đơn vị mua gợi ý cho màn tạo Yêu cầu mua hàng. Chỉ trả đơn vị và hệ số, không có giá."""
	from vagabond.don_mua_cho import _coi_duoc_mon_da_dat

	_coi_duoc_mon_da_dat()
	cac = json.loads(ma_hang or "[]") if isinstance(ma_hang, str) else ma_hang
	return {"mon": cua_mon([str(x) for x in cac or [] if x][:500])}
