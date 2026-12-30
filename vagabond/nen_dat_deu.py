# -*- coding: utf-8 -*-
"""Số nên đặt của hàng dùng quanh năm, để mọi món cần mua đều có số, không riêng hộp cup bánh mùa (anh Việt 30/12/2026).

Cùng một phép với hàng Kho tổng máy soạn mỗi sáng (ton_toi_thieu.py): mức dùng thật là lượng kho nhận hàng
xuất ra, hàng đang có cộng đang về trừ phần bộ phận đang xin. Khác hai điểm:
  - Không tính yêu cầu mua đang chờ gom, vì đó chính là thứ người mua đang quyết.
  - Hàng không phải nguyên liệu, và nguyên liệu ít xuất, đo trong 90 ngày thay vì 28.
Món xuất quá ít lần thì nói chưa đủ số liệu, không đoán. Phần THUẦN đứng trước vạch.
"""

import frappe
from frappe.utils import add_days, cint, date_diff, flt, getdate, nowdate

from vagabond import ton_toi_thieu as tt
from vagabond.nen_dat import chu_so

EPS = tt.EPS
# Bao bì, vật tư, dụng cụ, văn phòng phẩm đặt thưa hơn nguyên liệu: đo dài hơn, trữ nhiều hơn.
NGAY_DO_CHAM = 90
IT_NHAT_NGAY_DO = 14
DU_PHONG_CHAM, DU_DUNG_CHAM = 7, 30


# ================================================================== THUẦN


def dung_cham(xuat, hom_nay):
	"""Lượng xuất một ngày của món xuất thưa: mức cao hơn giữa 90 ngày và 28 ngày. THUẦN. Ít ngày xuất thì 0.

	Món mới dùng thì chia cho số ngày từ lần xuất đầu, không chia cho cả 90 ngày."""
	trong = {getdate(n): flt(s) for n, s in (xuat or {}).items() if flt(s) > 0 and 0 < date_diff(hom_nay, n) <= NGAY_DO_CHAM}
	if len(trong) < tt.IT_NHAT_NGAY_XUAT:
		return 0.0
	dai = max(date_diff(hom_nay, min(trong)), IT_NHAT_NGAY_DO)
	gan = sum(s for n, s in trong.items() if date_diff(hom_nay, n) <= tt.SO_NGAY_DO)
	return max(sum(trong.values()) / dai, gan / tt.SO_NGAY_DO)


def tinh_mon(xuat, hom_nay, la_nvl, cho, co, han=0, du_phong=3, du_dung=7):
	"""{"dung", "nen", "tran"} theo đơn vị kho, None khi món xuất quá ít. THUẦN.

	nen: số mua để lúc hàng về đủ dùng, 0 khi hàng còn trên mức tối thiểu. tran: mua tới đây vẫn hợp lý
	(đủ số ngày mua cộng dự phòng), quá mức này mới hỏi lý do, để không hỏi vặt mỗi lần làm tròn gói."""
	dung = tt.dung_mot_ngay(xuat, hom_nay) if la_nvl else 0.0
	if dung <= 0:
		dung, du_phong, du_dung = dung_cham(xuat, hom_nay), DU_PHONG_CHAM, DU_DUNG_CHAM
	if dung <= 0:
		return None
	du_phong, du_dung = tt.theo_han(du_phong, du_dung, han)
	_, nen = tt.can_mua(co, dung, cho, du_phong, du_dung)
	return {"dung": dung, "nen": nen, "tran": max(dung * (flt(cho) + du_phong + du_dung) - flt(co), nen, 0.0)}


def cau(d):
	"""Vì sao ra số này, một kho nhận. THUẦN."""
	ra = "%s còn %s" % (d["ten_kho"], chu_so(d["ton"], d["dvt"]))
	if d["cho_ve"] > EPS:
		ra += ", đang về %s" % chu_so(d["cho_ve"], d["dvt"])
	if d["xin"] > EPS:
		ra += ", bộ phận đang xin %s" % chu_so(d["xin"], d["dvt"])
	con = max(d["ton"] + d["cho_ve"] - d["xin"], 0) / d["dung"]
	return ra + ": đủ khoảng %d ngày. Mỗi ngày dùng %s, đặt %d ngày thì về." % (int(con), chu_so(d["dung"], d["dvt"]), d["cho"])


def them_ke_hoach(k, can, dvt):
	"""Thêm phần kế hoạch sản xuất đang thiếu ở ĐÚNG kho này. k: {"nen", "muc", "giai"} hoặc None khi chưa đủ số liệu xuất.
	Thiếu cho kế hoạch là số đã biết, nên có nó thì không còn là chưa tính được (Codex PR 1275). THUẦN."""
	can = flt(can)
	if can <= EPS or (k and can <= k["nen"] + EPS):
		return k
	cau_kh = "Kế hoạch sản xuất đang thiếu %s." % chu_so(can, dvt)
	if not k:
		return {"nen": can, "muc": can, "giai": cau_kh}
	return {"nen": can, "muc": max(k["muc"], can), "giai": k["giai"] + " " + cau_kh}


def gop_kho(cac):
	"""Một món nhận về nhiều kho: cộng số từng kho. Một kho chưa đủ số liệu thì cả món chưa tính được. THUẦN."""
	if not cac or any(x is None for x in cac):
		return None
	return {"nen": sum(x["nen"] for x in cac), "muc": sum(x["muc"] for x in cac), "giai": " ".join(x["giai"] for x in cac)}


# ============================================================ PHẦN CHẠM HỆ


def _so_ngay_cai():
	"""(dự phòng, mua đủ dùng) đang khai ở việc Giữ tồn tối thiểu Kho tổng, cùng số với lượt soạn mỗi sáng."""
	from vagabond import viec_tu_dong

	c = viec_tu_dong.cau_hinh().get("ycmh_tu_dong") or {}
	return tuple(m if c.get(k) is None else cint(c.get(k)) for k, m in (("nguong", 3), ("du", 7)))


def _ke_hoach_xin(cac_ma, bo_qua_don=None):
	"""{(mã, kho): số chưa lên đơn} máy vừa soạn vì kế hoạch sản xuất thiếu: phải mua, không coi là vượt.

	Đọc các dòng đang chờ cùng nguồn với Gom, để phần đã nằm trong đơn nháp, dòng gộp, đơn lập tay hay đã từ chối đều được trừ (Codex PR 1275)."""
	from vagabond import gom_mua
	from vagabond.kho_san_xuat import KHO_GOC

	tu, ra = getdate(add_days(nowdate(), -tt.SO_NGAY_NGHI)), {}
	for d in gom_mua.dong_con_thieu(sorted(cac_ma), bo_qua_don=bo_qua_don or ""):
		if (d.get("bo_phan") or "") == tt.BO_PHAN_KE_HOACH and getdate(d["tao"]) >= tu:
			k = (d["ma"], d.get("kho") or KHO_GOC)
			ra[k] = ra.get(k, 0) + flt(d["xin"])
	return ra


def tinh(cac_ma, kho_nhan=None, bo_qua_don=None, hom_nay=None):
	"""{mã: kết quả} cho hàng có theo dõi tồn. kho_nhan: {mã: [kho nhận hàng]}, thiếu thì là Kho tổng.

	Cùng dạng với nen_dat.tinh; "chua_biet": 3 là chưa đủ số liệu."""
	from vagabond import bao_bi, kiem_ke
	from vagabond.hang_duoc_mua import ma_chung_cua, ma_con_cua
	from vagabond.kho_san_xuat import KHO_GOC

	hom_nay = getdate(hom_nay or nowdate())
	hoi = sorted({m for m in cac_ma or [] if m})
	if not hoi:
		return {}
	chung = ma_chung_cua(hoi)
	con = ma_con_cua(sorted(set(hoi) | set(chung.values())))
	ca = sorted(set(hoi) | set(chung.values()) | set(con))
	o_it = [bao_bi.O_IT] if frappe.db.has_column("Item", bao_bi.O_IT) else []
	mon = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", ca], "is_stock_item": 1}, fields=["name", "item_name",
		"item_group", "stock_uom", "purchase_uom", "vgb_hang_can", "shelf_life_in_days"] + o_it, limit_page_length=0)}
	hoi = [m for m in hoi if m in mon]
	if not hoi:
		return {}
	nvl, cai = set(tt._nhom()), _so_ngay_cai()
	he_so = {(r.parent, r.uom): flt(r.conversion_factor) for r in frappe.get_all("UOM Conversion Detail",
		filters={"parent": ["in", hoi], "parenttype": "Item"}, fields=["parent", "uom", "conversion_factor"], limit_page_length=0)}
	ke_hoach = _ke_hoach_xin(ca, bo_qua_don)
	kho_cua = {m: sorted({k or KHO_GOC for k in (kho_nhan or {}).get(m) or [""]}) for m in hoi}
	bang = {}
	for kho in sorted({k for ds in kho_cua.values() for k in ds}):
		bang[kho] = tt.gop_so(mon, kho, hom_nay, tt._don_nhap(kho, sorted(mon), bo_qua_don), so_ngay=NGAY_DO_CHAM)
	ra = {}
	for m in hoi:
		i, cac = mon[m], []
		# Mã theo hãng cùng đơn vị kho với mã chung thì tính chung một nhu cầu; "nhom" để nơi so lượng đặt cộng lại.
		goc = chung[m] if chung.get(m) in mon and mon[chung[m]].stock_uom == i.stock_uom else m
		for kho in kho_cua[m]:
			g = bang[kho].get(goc if goc in bang[kho] else m)
			cho = tt.ngay_cho_hang(g["giao"])
			s = tinh_mon(g["xuat"], hom_nay, i.item_group in nvl, cho, g["ton"] + g["cho_ve"] - g["xin"], i.shelf_life_in_days, *cai)
			can = sum(ke_hoach.get((x, kho), 0) for x in {m, *g["cac_ma"]})
			if s is None:
				cac.append(them_ke_hoach(None, can, i.stock_uom))
				continue
			hs = he_so.get((m, i.purchase_uom)) if i.purchase_uom and not i.vgb_hang_can else 0
			goi = lambda v, hs=hs or 1.0: tt.chan_goi(v, hs) * hs  # noqa: E731
			cac.append(them_ke_hoach({"nen": goi(s["nen"]), "muc": goi(s["tran"]), "giai": cau({"ten_kho": kiem_ke.ten_noi_dem(kho), "ton": g["ton"],
				"cho_ve": g["cho_ve"], "xin": g["xin"], "dung": s["dung"], "cho": cho, "dvt": i.stock_uom})}, can, i.stock_uom))
		k = gop_kho(cac)
		d = {"ma": m, "ten": i.item_name or m, "dvt": i.stock_uom, "nguon": "deu", "nhom": "|".join([goc] + kho_cua[m])}
		if not k:
			ra[m] = dict(d, chua_biet=3)
			continue
		ra[m] = dict(d, chua_biet=0, nen=k["nen"], muc=k["muc"], it_nhat=flt(i.get(bao_bi.O_IT)), giai=k["giai"])
	return ra
