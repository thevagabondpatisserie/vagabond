# -*- coding: utf-8 -*-
"""Thành phần Thu mua của Vagabond Atelier (#825): so giá, theo dõi giá.

Hai loại app Thu mua dùng chung một bộ đọc dữ liệu và một phép tính:
- So giá nhà cung cấp: cần mua N đơn vị mặt hàng X, mỗi báo giá nhà cung cấp
  thành bao nhiêu tiền tới kho (làm tròn lên theo gói, cộng phí giao, VAT nếu
  chọn), rẻ nhất là ai, chênh bao nhiêu so với mốc.
- Theo dõi giá một mặt hàng: giá tốt nhất hiện có mỗi đơn vị so với mốc.

Nguồn chỉ đọc:
- Báo giá nhà cung cấp (Supplier Quotation) của ERPNext: đã gửi là báo giá xác
  nhận, nháp là giá tham khảo (anh Việt để Claude chọn 16/12/2026, #825 comment
  7769857733). Phí giao là dòng "Actual" trong bảng thuế và phí của báo giá,
  không tính dòng thuế 133.
- Giá đang mua: gia_mua.gia_kho, một nguồn giá mua của #838.
- VAT đầu vào theo mẫu thuế của món: gom_mua._thue.

Phần THUẦN ở trên (ca kiểm khung/kiem_thu/thu_atelier_889.py), phần đọc Frappe ở
dưới. Không có hàm nào ở đây ghi gì xuống cơ sở dữ liệu.
"""

import math

from vagabond import atelier_core as ac

TK_THUE_VAO = "133"


# ------------------------------------------------------------------ THUẦN


def he_so_don_vi(don_vi, dvt_kho, he_so_mon):
	"""1 `don_vi` = bao nhiêu đơn vị kho. None nếu không quy được. THUẦN.

	he_so_mon: {tên đơn vị: hệ số} từ UOM Conversion Detail của món. Không khai
	thì thử quy đổi vật lý (kg và gram, lít và ml)."""
	if not don_vi or not dvt_kho:
		return None
	a, k = ac.bo_dau(don_vi).strip(), ac.bo_dau(dvt_kho).strip()
	if a == k:
		return 1.0
	for ten, hs in (he_so_mon or {}).items():
		if ac.bo_dau(ten).strip() == a and hs and float(hs) > 0:
			return float(hs)
	vl = {"kg": ("gram", 1000.0), "lit": ("ml", 1000.0)}
	if a in vl and vl[a][0] == k:
		return vl[a][1]
	for to, (nho, hs) in vl.items():
		if a == nho and k == to:
			return 1.0 / hs
	return None


def lam_tron_goi(can_kho, he_so_goi):
	"""Số gói phải mua để đủ `can_kho` đơn vị kho. THUẦN."""
	if not he_so_goi or he_so_goi <= 0:
		return None
	return int(math.ceil(round(float(can_kho) / float(he_so_goi), 9)))


def tinh_dong(bg, can_kho, ch, vat_mon, hom_nay):
	"""Một dòng báo giá -> tiền tới kho cho đúng số cần mua. THUẦN.

	bg: {"bao_gia", "ncc", "ten_ncc", "ngay", "han", "xac_nhan", "uom", "he_so",
	"gia", "phi_giao"} (gia theo uom, trước thuế; phi_giao None là báo giá chưa
	có dòng phí). Trả dòng kết quả có "xep": True nếu được xếp hạng, không thì
	"ly_do" nói vì sao không xếp."""
	d = {k: bg.get(k) for k in ("bao_gia", "ncc", "ten_ncc", "ngay", "han", "xac_nhan", "uom")}
	d["nguon"] = ac.NGUON["bao_gia_xac_nhan" if bg.get("xac_nhan") else "bao_gia_tham_khao"]
	d["xep"] = False
	han = str(bg.get("han") or "")[:10]
	hn = str(hom_nay)[:10]
	d["het_han"] = bool(han and han < hn)
	if d["het_han"] and ch.get("chi_con_han"):
		d["ly_do"] = "Báo giá hết hạn"
		return d
	if ch.get("chi_con_han") and not han:
		d["ly_do"] = "Báo giá không ghi hạn"
		return d
	hs = bg.get("he_so")
	gia = bg.get("gia")
	if not hs or float(hs) <= 0:
		d["ly_do"] = "Khác đơn vị, chưa có quy đổi về đơn vị kho"
		return d
	if gia is None or float(gia) <= 0:
		d["ly_do"] = "Báo giá chưa có giá"
		return d
	so_goi = lam_tron_goi(can_kho, hs)
	d.update({"so_goi": so_goi, "sl_kho": so_goi * float(hs), "tien_hang": so_goi * float(gia)})
	phi = bg.get("phi_giao")
	d["phi_giao"] = phi
	tong = d["tien_hang"]
	if ch.get("phi_giao"):
		if phi is None:
			d["ly_do"] = "Báo giá chưa có phí giao"
			d["tong"] = None
			return d
		tong += float(phi)
	d["vat_pt"] = vat_mon
	d["vat"] = (d["tien_hang"] + (float(phi) if (ch.get("phi_giao") and phi) else 0.0)) * vat_mon / 100.0 if vat_mon is not None else None
	if ch.get("vat") == "sau_vat":
		if vat_mon is None:
			d["ly_do"] = "VAT của mặt hàng chưa rõ"
			d["tong"] = None
			return d
		tong += d["vat"]
	d["tong"] = tong
	d["don_gia_kho"] = tong / d["sl_kho"] if d["sl_kho"] else None
	d["xep"] = True
	return d


def so_gia(ch, bao_gia, mon, gia_dang_mua, vat_mon, hom_nay):
	"""Kết quả app So giá. THUẦN.

	mon: {"ma", "ten", "dvt_kho", "he_so": {đơn vị: hệ số}}.
	gia_dang_mua: giá một đơn vị kho (gia_mua.gia_kho) hoặc None.
	Trả {"can_kho", "dong" (đã xếp, rẻ trước), "loai" (không xếp, có lý do),
	"tot_nhat", "moc", "chenh", "phan_tram", "vuot", "hoi_lai"}."""
	ra = {"dong": [], "loai": [], "tot_nhat": None, "moc": None, "chenh": None, "phan_tram": None,
		"vuot": False, "hoi_lai": [], "ghi_chu": []}
	hs_cau = he_so_don_vi(ch.get("don_vi"), mon.get("dvt_kho"), mon.get("he_so"))
	if hs_cau is None:
		ra["hoi_lai"].append("Mặt hàng tính kho theo %s, hệ thống chưa quy được %s ra %s. Bạn đổi đơn vị, ví dụ: đổi thành 48 %s."
			% (mon.get("dvt_kho") or "?", ch.get("don_vi") or "?", mon.get("dvt_kho") or "?", mon.get("dvt_kho") or ""))
		return ra
	can_kho = float(ch.get("so_luong") or 0) * hs_cau
	ra["can_kho"] = can_kho
	ra["he_so_cau"] = hs_cau
	nguon = set(ch.get("nguon") or [])
	tot_theo_ncc = {}
	for bg in bao_gia or []:
		loai = "bao_gia_xac_nhan" if bg.get("xac_nhan") else "bao_gia_tham_khao"
		if loai not in nguon:
			continue
		d = tinh_dong(bg, can_kho, ch, vat_mon, hom_nay)
		if not d["xep"]:
			ra["loai"].append(d)
			continue
		cu = tot_theo_ncc.get(d["ncc"])
		# Một nhà cung cấp nhiều báo giá: giữ báo giá rẻ nhất, bằng nhau thì báo giá mới hơn.
		if cu is None or (d["tong"], -_ngay_so(d["ngay"])) < (cu["tong"], -_ngay_so(cu["ngay"])):
			if cu is not None:
				cu = dict(cu, xep=False, ly_do="Cùng nhà cung cấp có báo giá rẻ hơn")
				ra["loai"].append(cu)
			tot_theo_ncc[d["ncc"]] = d
		else:
			ra["loai"].append(dict(d, xep=False, ly_do="Cùng nhà cung cấp có báo giá rẻ hơn"))
	dong = sorted(tot_theo_ncc.values(), key=lambda d: (d["tong"], -_ngay_so(d["ngay"]), d.get("ncc") or ""))
	lon = max([d["tong"] for d in dong] or [0])
	for d in dong:
		# Thanh so sánh đúng tỷ lệ: dài theo tổng tiền, tính từ 0.
		d["ty_le"] = round(d["tong"] / lon, 4) if lon > 0 else 0
		d["don_gia_cau"] = d["tong"] / (can_kho / hs_cau) if can_kho else None
	ra["dong"] = dong
	if dong:
		ra["tot_nhat"] = dong[0]
	moc = tinh_moc(ch, mon, gia_dang_mua, vat_mon, can_kho)
	ra.update(moc)
	if ra["tot_nhat"] and ra["moc"] is not None:
		ra["chenh"] = ra["moc"] - ra["tot_nhat"]["tong"]
		ra["phan_tram"] = ac.phan_tram_giam(ra["moc"], ra["tot_nhat"]["tong"])
		if ch.get("canh_bao"):
			ra["vuot"] = ac.vuot_nguong(ra["moc"], ra["tot_nhat"]["tong"], ch.get("chieu"), ch.get("nguong"))
	return ra


def tinh_moc(ch, mon, gia_dang_mua, vat_mon, can_kho):
	"""Tổng tiền của mốc cho đúng số cần mua. THUẦN."""
	ra = {"moc": None, "moc_chu": "", "moc_ghi_chu": ""}
	moc = ch.get("moc")
	vat = (1 + vat_mon / 100.0) if (ch.get("vat") == "sau_vat" and vat_mon is not None) else 1.0
	if moc == "gia_dang_mua":
		ra["moc_chu"] = "Giá đang mua"
		if gia_dang_mua is None:
			ra["moc_ghi_chu"] = "Mặt hàng chưa có giá đang mua trong Bảng giá nhập"
			return ra
		if ch.get("vat") == "sau_vat" and vat_mon is None:
			ra["moc_ghi_chu"] = "VAT của mặt hàng chưa rõ"
			return ra
		ra["moc"] = float(gia_dang_mua) * can_kho * vat
		ra["moc_ghi_chu"] = "Chưa gồm phí giao" if ch.get("phi_giao") else ""
		return ra
	if moc in ("gia_luc_luu", "so_cu_the"):
		ra["moc_chu"] = ac.MOC[moc]
		g = ch.get("moc_gia")
		if g is None:
			ra["moc_ghi_chu"] = "Mốc sẽ chốt lúc lưu app" if moc == "gia_luc_luu" else "Chưa có giá mốc"
			return ra
		hs = he_so_don_vi(ch.get("moc_don_vi"), mon.get("dvt_kho"), mon.get("he_so"))
		if hs is None:
			ra["moc_ghi_chu"] = "Chưa quy được đơn vị của giá mốc"
			return ra
		# Giá mốc là giá mỗi đơn vị đã gồm cách tính VAT lúc đặt, không nhân VAT lần nữa.
		ra["moc"] = float(g) / hs * can_kho
	return ra


def theo_doi(ch, bao_gia, mon, gia_dang_mua, vat_mon, hom_nay):
	"""Kết quả app Theo dõi giá: giá tốt nhất mỗi đơn vị theo dõi so với mốc. THUẦN."""
	ra = {"dong": [], "loai": [], "tot_nhat": None, "moc": None, "phan_tram": None, "vuot": False,
		"hoi_lai": [], "ghi_chu": []}
	dv = ch.get("don_vi") or ch.get("moc_don_vi") or mon.get("dvt_kho")
	hs = he_so_don_vi(dv, mon.get("dvt_kho"), mon.get("he_so"))
	if hs is None:
		dv, hs = mon.get("dvt_kho"), 1.0
	ra["don_vi"] = dv
	co_sl = ch.get("so_luong") is not None
	so = float(ch.get("so_luong") or 1.0)
	can_kho = so * hs
	nguon = set(ch.get("nguon") or [])
	# Không ghi số lượng: giá mỗi đơn vị theo đúng một gói của báo giá, không làm tròn
	# lên cả gói và không chia phí giao (phí giao chỉ có nghĩa khi biết mua bao nhiêu).
	ch_dv = ch if co_sl else dict(ch, phi_giao=False)
	for bg in bao_gia or []:
		loai = "bao_gia_xac_nhan" if bg.get("xac_nhan") else "bao_gia_tham_khao"
		if loai not in nguon:
			continue
		d = tinh_dong(bg, can_kho if co_sl else (bg.get("he_so") or 0), ch_dv, vat_mon, hom_nay)
		if d["xep"]:
			d["gia_don_vi"] = d["tong"] / so if co_sl else d["tong"] / d["sl_kho"] * hs
			ra["dong"].append(d)
		else:
			ra["loai"].append(d)
	if "gia_dang_mua" in nguon:
		if gia_dang_mua is None:
			ra["ghi_chu"].append("Mặt hàng chưa có giá đang mua trong Bảng giá nhập")
		elif not (ch.get("vat") == "sau_vat" and vat_mon is None):
			vat = (1 + vat_mon / 100.0) if (ch.get("vat") == "sau_vat") else 1.0
			ra["dong"].append({"ncc": "", "ten_ncc": "Giá đang mua", "nguon": ac.NGUON["gia_dang_mua"], "xep": True,
				"gia_don_vi": float(gia_dang_mua) * hs * vat, "tong": float(gia_dang_mua) * can_kho * vat})
	ra["dong"].sort(key=lambda d: (d["gia_don_vi"], d.get("ncc") or ""))
	lon = max([d["gia_don_vi"] for d in ra["dong"]] or [0])
	for d in ra["dong"]:
		d["ty_le"] = round(d["gia_don_vi"] / lon, 4) if lon > 0 else 0
	if ra["dong"]:
		ra["tot_nhat"] = ra["dong"][0]
	g = ch.get("moc_gia")
	if g is not None:
		hm = he_so_don_vi(ch.get("moc_don_vi"), mon.get("dvt_kho"), mon.get("he_so"))
		if hm:
			ra["moc"] = float(g) / hm * hs
	ra["moc_chu"] = ac.MOC.get(ch.get("moc") or "", "")
	if ra["tot_nhat"] and ra["moc"] is not None:
		ra["phan_tram"] = ac.phan_tram_giam(ra["moc"], ra["tot_nhat"]["gia_don_vi"])
		ra["chenh"] = ra["moc"] - ra["tot_nhat"]["gia_don_vi"]
		if ch.get("canh_bao"):
			ra["vuot"] = ac.vuot_nguong(ra["moc"], ra["tot_nhat"]["gia_don_vi"], ch.get("chieu"), ch.get("nguong"))
	return ra


def gia_chot_moc(ch, kq):
	"""Giá mốc chốt lúc lưu app (mốc 'Giá lúc lưu'): (giá mỗi đơn vị, đơn vị) hoặc
	(None, None). THUẦN."""
	t = kq.get("tot_nhat")
	if not t:
		return None, None
	if ch.get("loai") == "so_gia":
		# Codex #848: chốt theo ĐÚNG số cần mua (tổng tới kho / số lượng yêu cầu), cùng cơ sở với
		# tinh_moc nhân lại số cần mua. Chia theo lượng thực mua sau làm tròn gói thì mở lại lệch.
		if not t.get("don_gia_cau"):
			return None, None
		return round(t["don_gia_cau"], 4), ch.get("don_vi")
	return round(t["gia_don_vi"], 4), kq.get("don_vi")


def dau_ket_qua(ch, kq):
	"""Dấu dữ liệu của một lần chạy, để không báo lặp khi dữ liệu giữ nguyên. THUẦN."""
	t = kq.get("tot_nhat") or {}
	return ac.dau_canh_bao(ch.get("loai"), ch.get("mat_hang"), ch.get("so_luong"), ch.get("nguong"), ch.get("chieu"),
		t.get("bao_gia"), t.get("ncc"), round(float(t.get("tong") or 0), 0), round(float(kq.get("moc") or 0), 0))


def chu_canh_bao(ch, kq):
	"""Một câu báo ngắn khi vượt ngưỡng, không số tài khoản, không tên người. THUẦN."""
	t = kq.get("tot_nhat") or {}
	pt = kq.get("phan_tram")
	chieu = "rẻ hơn" if (pt or 0) > 0 else "đắt hơn"
	if ch.get("loai") == "so_gia":
		return "%s: %s rẻ nhất %s tới kho, %s %s%% so với %s." % (
			ch.get("ten"), t.get("ten_ncc") or t.get("ncc") or "", ac.tien(t.get("tong")), chieu,
			ac._so_gon(abs(pt or 0)), (kq.get("moc_chu") or "mốc").lower())
	return "%s: giá tốt nhất %s/%s, %s %s%% so với %s." % (
		ch.get("ten"), ac.tien(t.get("gia_don_vi")), kq.get("don_vi") or "", chieu, ac._so_gon(abs(pt or 0)),
		(kq.get("moc_chu") or "mốc").lower())


def _ngay_so(v):
	s = str(v or "")[:10].replace("-", "")
	return int(s) if s.isdigit() else 0


def phi_giao_bao_gia(dong_phi, tk_thue=TK_THUE_VAO):
	"""Dòng thuế và phí của MỘT báo giá -> phí giao, None nếu không có dòng phí. THUẦN.

	Phí giao là dòng 'Actual' cộng vào (không phải dòng trừ), tài khoản không
	phải thuế đầu vào 133."""
	co, tong = False, 0.0
	for r in dong_phi or []:
		if (r.get("charge_type") or "") != "Actual":
			continue
		if (r.get("add_deduct_tax") or "Add") == "Deduct":
			continue
		if str(r.get("account_head") or "").strip().startswith(tk_thue):
			continue
		co = True
		tong += float(r.get("tax_amount") or 0)
	return tong if co else None


# ------------------------------------------------------------------ Frappe


def doc_mon(ma):
	"""{"ma", "ten", "dvt_kho", "he_so", "anh"} của một món. None nếu không có."""
	import frappe

	r = frappe.db.get_value("Item", ma, ["name", "item_name", "stock_uom", "image", "disabled"], as_dict=True)
	if not r:
		return None
	hs = {}
	for c in frappe.get_all("UOM Conversion Detail", filters={"parent": ma, "parenttype": "Item"},
			fields=["uom", "conversion_factor"], limit_page_length=0):
		hs[c.uom] = float(c.conversion_factor or 0)
	return {"ma": r.name, "ten": r.item_name or r.name, "dvt_kho": r.stock_uom, "he_so": hs, "anh": r.image or ""}


def tim_mon(chu, gioi_han=8):
	"""Món mua vào khớp cụm chữ người gõ, dùng chung phép tìm của app (tim_kiem, v583:
	có dấu, không dấu, đ và d đều ra). Trả [{"ma", "ten", "dvt_kho", "anh"}]."""
	import frappe
	from vagabond import tim_kiem

	chu = (chu or "").strip()
	if len(chu) < 2:
		return []
	ten = tim_kiem.ten_khop("Item", chu, ["name", "item_name"], 200) or []
	if not ten:
		return []
	ra = frappe.get_all("Item", filters={"name": ["in", ten], "disabled": 0, "is_purchase_item": 1, "has_variants": 0},
		fields=["name", "item_name", "stock_uom", "image"], order_by="item_name asc", limit_page_length=0)
	# Tên trùng khít (bỏ dấu, không phân biệt hoa thường) thì chỉ lấy món đó.
	dung = [d for d in ra if ac.bo_dau(d.item_name).strip() == ac.bo_dau(chu).strip()]
	ra = (dung or ra)[:gioi_han]
	return [{"ma": d.name, "ten": d.item_name or d.name, "dvt_kho": d.stock_uom, "anh": d.image or ""} for d in ra]


def doc_bao_gia(ma):
	"""Mọi dòng Báo giá nhà cung cấp (nháp và đã gửi, chưa huỷ) của một mã.

	Không cắt theo số dòng: một mã có bao nhiêu báo giá thì đọc bấy nhiêu."""
	import frappe

	dong = frappe.get_all("Supplier Quotation Item", filters={"item_code": ma, "docstatus": ["<", 2],
		"parenttype": "Supplier Quotation"},
		fields=["parent", "uom", "conversion_factor", "rate", "amount", "qty"], limit_page_length=0)
	if not dong:
		return []
	cha = {p.name: p for p in frappe.get_all("Supplier Quotation", filters={"name": ["in", sorted({d.parent for d in dong})],
		"docstatus": ["<", 2]}, fields=["name", "supplier", "supplier_name", "transaction_date", "valid_till", "docstatus"],
		limit_page_length=0)}
	phi = {}
	for r in frappe.get_all("Purchase Taxes and Charges", filters={"parenttype": "Supplier Quotation",
			"parent": ["in", sorted(cha)]}, fields=["parent", "charge_type", "account_head", "tax_amount", "add_deduct_tax"],
			limit_page_length=0):
		phi.setdefault(r.parent, []).append(r)
	# Báo giá nhiều mặt hàng: chia phí giao theo tiền hàng của từng dòng.
	tien_bg = {}
	for r in frappe.get_all("Supplier Quotation Item", filters={"parent": ["in", sorted(cha)],
			"parenttype": "Supplier Quotation"}, fields=["parent", "amount"], limit_page_length=0):
		tien_bg[r.parent] = tien_bg.get(r.parent, 0.0) + float(r.amount or 0)
	ra = []
	for d in dong:
		p = cha.get(d.parent)
		if not p:
			continue
		f = phi_giao_bao_gia(phi.get(d.parent))
		if f is not None and tien_bg.get(d.parent):
			f = f * float(d.amount or 0) / tien_bg[d.parent]
		ra.append({"bao_gia": p.name, "ncc": p.supplier, "ten_ncc": p.supplier_name or p.supplier,
			"ngay": str(p.transaction_date or "")[:10], "han": str(p.valid_till or "")[:10],
			"xac_nhan": p.docstatus == 1, "uom": d.uom, "he_so": float(d.conversion_factor or 0),
			"gia": float(d.rate or 0), "phi_giao": f})
	return ra


def doc_du_lieu(ma):
	"""Món, báo giá, giá đang mua (một đơn vị kho) và VAT (%) của một mã."""
	from vagabond import gia_mua, gom_mua

	mon = doc_mon(ma)
	if not mon:
		return None
	g = (gia_mua.gia_kho([ma]).get(ma) or {}).get("gia")
	vat = gom_mua._thue([ma]).get(ma)
	return {"mon": mon, "bao_gia": doc_bao_gia(ma), "gia_dang_mua": g, "vat": vat}


def chay(ch, hom_nay=None, du_lieu=None):
	"""Chạy một cấu hình đã kiểm. Trả kết quả của đúng loại app."""
	from frappe.utils import nowdate

	hom_nay = hom_nay or nowdate()
	dl = du_lieu or doc_du_lieu(ch.get("mat_hang"))
	if not dl:
		return {"loi": "Mặt hàng không còn trong danh mục."}
	f = so_gia if ch.get("loai") == "so_gia" else theo_doi
	kq = f(ch, dl["bao_gia"], dl["mon"], dl["gia_dang_mua"], dl["vat"], hom_nay)
	kq["mon"] = {k: dl["mon"].get(k) for k in ("ma", "ten", "dvt_kho", "anh")}
	kq["gia_dang_mua"] = dl["gia_dang_mua"]
	kq["vat_pt"] = dl["vat"]
	return kq
