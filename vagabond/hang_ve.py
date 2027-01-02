"""Phiếu nhập nháp nào hàng ĐÃ VỀ và Kho phải đếm, phiếu nào còn chờ nhà cung cấp giao.

Anh Việt chọn trên thẻ 02/01/2027: "Máy lo giấy tờ, Kho đếm một lần".

Thu mua lập sẵn phiếu nhập nháp ngay lúc đặt hàng, nên trước đây mọi phiếu nháp đều nằm chung ở
việc của Kho dù hàng chưa tới, và đơn quá hẹn lại được coi là "Kho đang nhận" nên không ai hỏi
nhà cung cấp. Nay MỘT nguồn phân loại cho tab Chờ nhận, số trên ô Nhập kho, việc trước Ra ca, Việc cần
làm, tin báo Kho và chữ "Kho đang nhận" trên đơn mua:

  - dem: có dấu hiệu hàng đã về (hoá đơn của đúng món, ảnh phiếu giao, hoặc phiếu lập lúc hàng tới).
  - du:  phần giao dư đã nằm ở kho, chờ Thu mua bấm Nhập kho phần dư.
  - cho: chưa thấy dấu hiệu, chờ nhà cung cấp giao. Quá hẹn là việc của Thu mua.

Máy chỉ phân loại và điền sẵn số. Ghi sổ vẫn do người đếm bấm. Phần THUẦN đứng trên vạch.
"""

import frappe
from frappe.utils import flt, nowdate

from vagabond.don_mua_cho import _ngay, hen_hieu_luc, ngay_vn, so_ngay_tre

EPS = 0.0001
DEM, DU, CHO = "dem", "du", "cho"
# Phiếu đã ghi sổ quanh ngày hoá đơn chừng này ngày thì được trừ trước: hoá đơn đó là của chuyến đã nhận.
CHUYEN_TRUOC, CHUYEN_SAU = 30, 3
# Phần hoá đơn còn lại phải từ nửa tờ trở lên: lệch vài đơn vị của chuyến cũ không phải là chuyến mới.
PHAN_CON = 0.5


# ----------------------------------------------------------------- THUẦN


def tru_da_nhan(hd, da_nhan):
	"""Trừ phần hàng đã ghi sổ khỏi từng hoá đơn, tờ cũ trừ trước. THUẦN.

	hd: [{ten, ngay, tao, can: {món: lượng}}]; da_nhan: [{ngay, con: {món: lượng}}], con bị trừ dần.
	Trả các tờ còn phần chưa có phiếu nào nhận, `can` là phần còn lại."""
	from vagabond.chon_phieu_nhap import cach_ngay

	kho = [dict(p, con=dict(p["con"])) for p in sorted(da_nhan or [], key=lambda x: str(x["ngay"]))]
	ra = []
	for h in sorted(hd or [], key=lambda x: (str(x["ngay"]), x["ten"])):
		con = {}
		for m, can in h["can"].items():
			sl = flt(can)
			for p in kho:
				xa = cach_ngay(p["ngay"], h["ngay"])
				if xa > (CHUYEN_SAU if _ngay(p["ngay"]) > _ngay(h["ngay"]) else CHUYEN_TRUOC):
					continue
				lay = min(sl, flt(p["con"].get(m)))
				if lay > EPS:
					p["con"][m] -= lay
					sl -= lay
			if sl > EPS and sl >= flt(can) * PHAN_CON:
				con[m] = sl
		if con:
			ra.append(dict(h, can=con))
	return ra


def gan_hoa_don(phieu, hd):
	"""{phiếu: {"hd", "ngay", "sl": {dòng: lượng theo đơn vị của dòng}}}. THUẦN.

	Mỗi lượng trên hoá đơn chỉ làm chứng cho một phiếu, phiếu hẹn sớm trước: một tờ 10 hộp không thể báo
	hàng về cho hai phiếu 10 hộp. Hoá đơn trước ngày đặt, hoặc về máy trước lúc Kho bấm Hàng chưa về, thì bỏ."""
	hd = [dict(h, can=dict(h["can"])) for h in hd or []]
	ra = {}
	for p in sorted(phieu or [], key=lambda x: (x.get("hen") or "9999", x["ten"])):
		for h in hd:
			if p.get("dat") and _ngay(h["ngay"]) < _ngay(p["dat"]):
				continue
			if p.get("chua_ve") and _ngay(h["tao"]) <= _ngay(p["chua_ve"]):
				continue
			sl = {}
			for d in p["dong"]:
				lay = min(flt(h["can"].get(d["mon"])), flt(d["sl"]) * (flt(d.get("hs")) or 1.0))
				if lay > EPS:
					h["can"][d["mon"]] -= lay
					sl[d["dong"]] = round(lay / (flt(d.get("hs")) or 1.0), 6)
			if sl:
				ra[p["ten"]] = {"hd": h["ten"], "ngay": _ngay(h["ngay"]), "sl": sl}
				break
	return ra


def xep(p, hd, hom_nay):
	"""Một phiếu nháp thành {nhom, vi, hen, tre, hd, vi_hd, sl}. THUẦN.

	hd, vi_hd, sl là tờ hoá đơn để điền sẵn số, giữ cả khi lý do xếp nhóm là thứ khác (có ảnh, Kho báo chưa về)."""
	hen = p.get("hen") or ""
	tre = so_ngay_tre(hen, None, hom_nay) if hen else 0
	o = {"nhom": CHO, "vi": "", "hen": hen, "tre": tre, "hd": "", "vi_hd": "", "sl": {}}
	cho = "Trễ hẹn %d ngày" % tre if tre else ("Hẹn hôm nay" if hen and hen == _ngay(hom_nay) else "Hẹn %s" % ngay_vn(hen) if hen else "Chưa có ngày hẹn")
	if p.get("la_du"):
		return dict(o, nhom=DU, tre=0, vi="Hàng giao dư, chờ Thu mua duyệt")
	if hd:
		o.update(hd=hd["hd"], vi_hd="Hoá đơn %s đã về" % ngay_vn(hd["ngay"]), sl=hd["sl"])
	if p.get("chua_ve") and _ngay(p["chua_ve"]) >= _ngay(hom_nay):
		return dict(o, vi="Kho báo hôm nay chưa về")
	if p.get("anh"):
		return dict(o, nhom=DEM, vi="Đã có ảnh phiếu giao")
	if hd:
		return dict(o, nhom=DEM, vi=o["vi_hd"])
	if not p.get("co_don"):
		return dict(o, nhom=DEM, vi="Phiếu lập lúc hàng tới")
	return dict(o, vi=cho)


# -------------------------------------------------------------- chạm hệ


def _loc_song():
	"""Bộ lọc đọc phiếu nháp. Một chỗ duy nhất, để ca chạy thật thu hẹp về phiếu của chính ca (kiem_that/nen.py)."""
	return {"docstatus": 0, "is_return": 0}


def phieu_song():
	"""Phiếu nhập nháp còn hàng để chờ: bỏ phiếu trả, phiếu đã huỷ, phiếu của đơn đã đóng hay đã huỷ."""
	from vagabond import nhan_du

	loc = _loc_song()
	if nhan_du.co_o("Purchase Receipt", "vgb_huy"):
		loc["vgb_huy"] = ["!=", 1]
	ds = frappe.get_all("Purchase Receipt", filters=loc, pluck="name", order_by="name asc", limit_page_length=0)
	het = nhan_du.phieu_het_don(ds)
	return [x for x in ds if x not in het]


def _hoa_don(ncc, tu):
	"""Hoá đơn mua chưa nối phiếu nhập của các nhà cung cấp, từ ngày đặt đơn cũ nhất. {nhà cung cấp: [tờ]}."""
	from vagabond import chon_phieu_nhap as cp

	loc = {"docstatus": ["<", 2], "is_return": 0, "update_stock": 0, "supplier": ["in", ncc], "posting_date": [">=", tu]}
	if cp._co_huy():
		loc["vgb_huy"] = ["!=", 1]
	hd = {h.name: dict(h, dong=[]) for h in frappe.get_all("Purchase Invoice", filters=loc,
		fields=["name", "supplier", "posting_date", "creation"], limit_page_length=0)}
	for r in frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", list(hd) or [""]], "parenttype": "Purchase Invoice"},
			fields=["parent", "item_code", "qty", "conversion_factor", "amount", "pr_detail"], limit_page_length=0):
		if r.item_code and not r.pr_detail:
			hd[r.parent]["dong"].append(r)
	ra = {}
	for h in hd.values():
		if h["dong"]:
			ra.setdefault(h["supplier"], []).append(h)
	return ra


def phan_loai(ds=None):
	"""{phiếu nháp: xep(...)}. ds None là mọi phiếu còn sống; truyền vào thì chỉ TRẢ các phiếu đó, còn việc chia
	hoá đơn vẫn xét đủ mọi phiếu nháp để hai nơi hỏi cùng một phiếu luôn nhận cùng một câu trả lời."""
	from vagabond import chon_phieu_nhap as cp, don_mua_cho, nhan_du
	from vagabond.viec_he_thong import O_CHUA_VE

	song = phieu_song()
	if ds is not None:
		ds = set(ds)
		if not ds & set(song):
			return {}
	if not song:
		return {}
	o_anh = [x for x in nhan_du.O_ANH if nhan_du.co_o("Purchase Receipt", x)]
	o_ve = [O_CHUA_VE] if nhan_du.co_o("Purchase Receipt", O_CHUA_VE) else []
	dau = frappe.get_all("Purchase Receipt", filters={"name": ["in", song]}, fields=["name", "supplier"] + o_anh + o_ve, limit_page_length=0)
	dong = {}
	for r in frappe.get_all("Purchase Receipt Item", filters={"parent": ["in", song], "parenttype": "Purchase Receipt"},
			fields=["name", "parent", "item_code", "qty", "conversion_factor", "purchase_order", "purchase_order_item"], order_by="parent, idx", limit_page_length=0):
		dong.setdefault(r.parent, []).append(r)
	o_hen = [don_mua_cho.O_HEN_LAI] if don_mua_cho.co_o_hen_lai() else []
	o_du = [nhan_du.O_TU_PHIEU] if nhan_du.co_o("Purchase Order", nhan_du.O_TU_PHIEU) else []
	don = {p.name: p for p in frappe.get_all("Purchase Order", filters={"name": ["in", sorted({r.purchase_order for x in dong.values() for r in x if r.purchase_order}) or [""]]},
		fields=["name", "schedule_date", "transaction_date"] + o_hen + o_du, limit_page_length=0)}
	# Phiếu nháp ghi 5.000 mà đơn chỉ còn 2.000 thì chỉ chờ 2.000 (đơn đã nhận một đợt).
	con = {r.name: max(0.0, flt(r.qty) - flt(r.received_qty)) for r in frappe.get_all("Purchase Order Item",
		filters={"name": ["in", sorted({r.purchase_order_item for x in dong.values() for r in x if r.purchase_order_item}) or [""]]}, fields=["name", "qty", "received_qty"], limit_page_length=0)}
	phieu = []
	for p in dau:
		cua = [don[r.purchase_order] for r in dong.get(p.name, []) if r.purchase_order in don]
		phieu.append({"ten": p.name, "ncc": p.supplier, "co_don": 1 if cua else 0, "anh": any(p.get(x) for x in o_anh),
			"chua_ve": p.get(O_CHUA_VE) if o_ve else None, "la_du": bool(o_du and cua and all(d.get(o_du[0]) for d in cua)),
			"hen": max([hen_hieu_luc(d.schedule_date, d.get(don_mua_cho.O_HEN_LAI)) for d in cua] or [""]),
			"dat": min([_ngay(d.transaction_date) for d in cua] or [""]), "tho": dong.get(p.name, [])})
	can = [p for p in phieu if p["co_don"] and not p["la_du"]]
	hd_ncc = _hoa_don(sorted({p["ncc"] for p in can}), min(p["dat"] for p in can)) if can else {}
	gan = {}
	if hd_ncc:
		nhan = cp.phieu_con_hang(sorted(hd_ncc))
		nhom = cp.bang_ma([r for x in hd_ncc.values() for h in x for r in h["dong"]], {"nhan": [p for x in nhan.values() for p in x], "nhap": [{"dong": p["tho"]} for p in can]})
		for ncc, hds in hd_ncc.items():
			to = [{"ten": h["name"], "ngay": h["posting_date"], "tao": h["creation"], "can": cp.can_cua_hoa_don(h["dong"], nhom)[0]} for h in hds]
			to = tru_da_nhan(to, [{"ngay": p["posting_date"], "con": cp.gom_mon(p["dong"], nhom)[0]} for p in nhan.get(ncc) or []])
			cua = [dict(p, dong=[{"dong": r.name, "mon": nhom.get(r.item_code, r.item_code), "hs": flt(r.conversion_factor) or 1.0,
				"sl": min(flt(r.qty), con.get(r.purchase_order_item, flt(r.qty)))} for r in p["tho"]]) for p in can if p["ncc"] == ncc]
			gan.update(gan_hoa_don(cua, to))
	nay = nowdate()
	return {p["ten"]: xep(p, gan.get(p["ten"]), nay) for p in phieu if ds is None or p["ten"] in ds}


def can_dem(ds=None):
	"""Tập phiếu nháp Kho phải đếm."""
	return {k for k, v in phan_loai(ds).items() if v["nhom"] == DEM}


def da_toi_kho():
	"""Tập phiếu nháp mà hàng đã tới kho, kể cả phần giao dư chờ duyệt: đơn của nó không còn là "chưa giao"."""
	return {k for k, v in phan_loai().items() if v["nhom"] != CHO}


def _nguoi_dem(phieu):
	"""Người giữ kho nhận của phiếu và vào được màn nhận hàng."""
	from vagabond import giao_viec, nhan_hang

	kho = sorted({x for x in frappe.get_all("Purchase Receipt Item", filters={"parent": phieu}, pluck="warehouse", limit_page_length=0) if x})
	nguoi = sorted({u for k in kho for u in giao_viec._nguoi_giu_kho(k)})
	return [u for u in nguoi if nhan_hang.QUYEN_NHAN & set(frappe.get_roles(u))]


def bao_can_dem(chi_ten=None):
	"""Lịch 7:10 tới 20:10 mỗi giờ: phiếu vừa có dấu hiệu hàng về thì báo riêng người giữ kho đó, CHỈ trong app.

	Mỗi phiếu mỗi dấu hiệu một lần: khoá tin theo phiếu và lý do (ảnh, hay số hoá đơn), sổ tin tự chặn trùng."""
	from vagabond import tin_kho

	n = 0
	for ten, v in sorted(phan_loai(chi_ten).items()):
		# Phiếu lập lúc hàng tới đã có tin ngay khi lập (tin_kho.khi_lap_phieu_nhap).
		if v["nhom"] == DEM and (v["hd"] or "ảnh" in v["vi"]):
			n += 1 if tin_kho.bao_can_dem(ten, v, _nguoi_dem(ten)) else 0
	return n


def co_anh(doc):
	"""Phiếu đã kèm ảnh phiếu giao."""
	from vagabond.nhan_du import O_ANH

	return any(doc.get(o) for o in O_ANH)


def la_co_dau_hieu(doc):
	"""Phiếu VỪA lập: hàng đang ở trước mặt (không có đơn mua, hoặc đã kèm ảnh) hay Thu mua lập sẵn lúc đặt."""
	return not any(r.get("purchase_order") for r in doc.get("items") or []) or co_anh(doc)
