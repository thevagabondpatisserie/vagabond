"""Sửa đơn của sổ đơn ERP (v965, v975), phần THUẦN: ô trên thẻ Tạo đơn <-> đơn dạng Pancake.

Hai bước: ra_man/than_don đổi giữa đơn và các ô của đơn; ra_the/tu_the đổi giữa các ô đó và ô của thẻ
Tạo đơn dùng chung với Chat tư vấn khách."""

import datetime
import re

from vagabond import so_don_erp_thuan as S
from vagabond.hoi_truoc_giao_thuan import sales_da_chon
from vagabond.so_don_thuan import diem_theo_dia_chi, diem_theo_ten

# Thẻ yêu cầu Sales bấm trên màn. Mã theo don_hang.TEN_THE (một nguồn tên thẻ).
THE_CHON = (33, 32, 73, 98)
TEN_CHIP = {33: "Gọi trước", 32: "Chụp ảnh trước", 73: "Cấp đông", 98: "Viết thiệp"}
THE_HD = 74
DAU_LAM = "Cửa hàng làm và giao: "
DAU_NHAN = "Nhận tại quầy: "
# Cách trả ghi tay -> ô tiền của đơn.
CACH_TRA = {"tien_mat": ("cash", "Tiền mặt"), "chuyen_khoan": ("transfer_money", "Chuyển khoản"), "the": ("charged_by_card", "Quẹt thẻ")}


def da_tra_cach(o, cach):
	"""Tổng khách đã trả bằng một cách. Chuyển khoản gồm cả phần sao kê đã báo về."""
	return int(S.so(o.get(CACH_TRA[cach][0]))) + (int(S.tu_ngan_hang(o)) if cach == "chuyen_khoan" else 0)


def ghi_tra(o, cach, so):
	"""Tổng mới Sales ghi cho một cách -> (thân sửa, câu lỗi). Phần sao kê đã báo về không ghi lần hai."""
	so, tong = int(S.so(so)), int(S.so(o.get("total_price_after_sub_discount")))
	cu = da_tra_cach(o, cach)
	khac = int(S.so(o.get("prepaid"))) - cu
	# Đơn đang ghi dư (bớt món sau khi trả) thì sửa GIẢM luôn được, chỉ chặn ghi thêm.
	if so < 0 or (so > cu and so + max(0, khac) > tong):
		return None, "Số đã trả không được âm và không vượt tổng đơn %s." % S.vnd(tong)
	nh = int(S.tu_ngan_hang(o)) if cach == "chuyen_khoan" else 0
	if so < nh:
		return None, "Sao kê đã báo về %s cho đơn này. Tổng chuyển khoản không được nhỏ hơn số đó." % S.vnd(nh)
	return {CACH_TRA[cach][0]: so - nh}, ""


def da_soat(than):
	"""Có người vừa ghi lại tổng chuyển khoản: mọi dòng cũ coi như đã xác nhận, phần chưa thấy trên sao kê là số vừa ghi. Chỉ
	áp cho đơn thời Pancake (cua_don.sua)."""
	return {"mo": {"ds": [], "da": int(S.so(than.get("transfer_money")))}, "chua_ro": 0}


RE_VET_TRA = re.compile(r"^Ghi khách đã trả (.+?): ([\d.]+)")


def _lan_ghi_tay(vet, ten, so):
	"""Các lần Sales ghi một cách trả. Mỗi vết ghi TỔNG mới của cách đó nên lần trả là phần tăng thêm; tổng ghi lại thấp hơn là
	sửa số ghi nhầm, tính lại từ đó. Tổng cuối khác số đang có trên đơn thì không đoán từng lần: một dòng, giờ ghi gần nhất."""
	lan, tong, luc = [], 0, ""
	for v in vet:
		m = RE_VET_TRA.match(str(v.get("chu") or ""))
		if not m or m.group(1) != ten:
			continue
		moi, luc = int(m.group(2).replace(".", "")), v.get("luc") or ""
		lan = (lan if moi >= tong else []) + ([{"tien": moi - (tong if moi >= tong else 0), "luc": luc}] if moi != tong and moi else [])
		tong = moi
	return lan if tong == so else [{"tien": so, "luc": luc}]


def lich_su_tra(o, sao_ke=None, the=None, quay=None, vet=None):
	"""Từng khoản khách đã trả của một đơn, cũ trước mới sau, khoản chưa rõ ngày đứng cuối. THUẦN.

	sao_ke {tên dòng sao kê: giờ tiền về}, the: nhật ký OnePay, quay: khoản quầy thu hộ (không nằm trong ô Đã trả của đơn),
	vet: [{chu, luc}] vết Ghi đã trả, cũ trước. Tổng các dòng, trừ dòng quầy, luôn bằng Đã trả: phần không rõ từ đâu
	thành một dòng riêng, không giấu."""
	o, ra = o or {}, []

	def them(cach, tien, luc="", **k):
		if int(S.so(tien)) > 0:
			ra.append(dict({"cach": cach, "tien": int(S.so(tien)), "luc": str(luc or "")[:16]}, **k))
	for gd, tien in (o.get("bank_payments") or {}).items():
		them("Chuyển khoản", tien, (sao_ke or {}).get(gd), gd=gd)
	con_the = int(S.so(o.get("charged_by_onepay")))
	for g in the or []:
		if g.get("trang_thai") == "da_ghi" and 0 < int(S.so(g.get("so_ghi"))) <= con_the:
			them("Thẻ OnePay", g.get("so_ghi"), g.get("ghi_luc"))
			con_the -= int(S.so(g.get("so_ghi")))
	them("Thẻ OnePay", con_the)
	for cach, (o_tien, ten) in CACH_TRA.items():
		so = int(S.so(o.get(o_tien)))
		if so <= 0:
			continue
		if cach == "chuyen_khoan":
			# Vết của chuyển khoản ghi cả phần sao kê đã báo về nên không tách từng lần được.
			luc = [v.get("luc") for v in vet or [] if str(v.get("chu") or "").startswith("Ghi khách đã trả %s:" % ten)]
			them(ten, so, luc[-1] if luc else "", tay=1)
			continue
		for x in _lan_ghi_tay(vet or [], ten, so):
			them(ten, x["tien"], x["luc"], tay=1)
	them("Khoản khác", int(S.so(o.get("prepaid"))) - sum(x["tien"] for x in ra))
	if quay:
		them("Quầy thu hộ", quay.get("so"), quay.get("luc"), quay=1)
	return sorted(ra, key=lambda x: (not x["luc"], x["luc"]))


VD_KHOA = ("Đang giao", "Đã giao")


def _chu(v, n=500):
	return str(v or "").strip()[:n]


def _so_dt(v):
	return re.sub(r"\D", "", str(v or ""))[:15]


def khung_cua(o, giao_vn):
	"""Khung giờ hai tiếng của đơn: thẻ khung giờ, không có thì theo giờ giao."""
	for x in o.get("tags") or []:
		if S.RE_THE_GIO.match(x.get("name") or ""):
			return x["name"]
	the = S.the_gio_tu_moc(giao_vn)
	return the["name"] if the else ""


def tach_ghi_chu(note):
	"""(tên cửa hàng, phần ghi chú còn lại)."""
	ch, con = "", []
	for d in str(note or "").splitlines():
		dau = next((x for x in (DAU_LAM, DAU_NHAN) if d.strip().startswith(x)), "")
		if dau and not ch:
			ch = d.strip()[len(dau):].strip()
		else:
			con.append(d)
	return ch, "\n".join(con).strip()


def ra_man(o, giao_vn, ds_ch):
	"""Đơn -> các ô trên màn sửa đơn."""
	sa = o.get("shipping_address") or {}
	ten, sdt = o.get("bill_full_name") or "", o.get("bill_phone_number") or ""
	nhan, sdt_nhan = sa.get("full_name") or "", sa.get("phone_number") or ""
	ch, ghi_chu = tach_ghi_chu(o.get("note"))
	hd = ((o.get("invoice_info_list") or [{}])[0] or {}).get("invoice_detail") or {}
	the = {x.get("id") for x in o.get("tags") or []}
	return {"ten": ten, "sdt": sdt, "ten_nhan": nhan, "sdt_nhan": sdt_nhan,
		"nhan_rieng": 1 if (nhan and nhan != ten) or (sdt_nhan and sdt_nhan != sdt) else 0,
		"nhan_chac": 1 if sa.get("nhan_chac") else 0,
		"tu_lay": 1 if o.get("received_at_shop") else 0, "cua_hang": diem_theo_ten(ch, ds_ch) or (diem_theo_dia_chi(sa.get("address"), ds_ch) if o.get("received_at_shop") else ""),
		"dia_chi": "" if o.get("received_at_shop") else sa.get("full_address") or sa.get("address") or "",
		"ngay": giao_vn.strftime("%Y-%m-%d") if giao_vn else "", "khung_gio": khung_cua(o, giao_vn),
		"mon": [{"dong": x.get("id"), "ma": x["variation_id"], "ten": x["variation_info"]["name"], "sl": x["quantity"],
			"gia": x["variation_info"]["retail_price"], "giam": x.get("total_discount") or 0,
			"anh": (x["variation_info"].get("images") or [""])[0], "qua": 1 if x.get("is_bonus_product") else 0,
			"qua_may": 1 if x.get("qua_cho") else 0} for x in o.get("items") or []],
		"phi_giao": int(S.so(o.get("shipping_fee"))), "giam": int(S.so(o.get("total_discount"))), "loi_chuc": o.get("note_print") or "", "ghi_chu": ghi_chu,
		"the": [x for x in THE_CHON if x in the], "hd": 1 if hd.get("company_tax_id") or hd.get("company_name") else 0, "mst": hd.get("company_tax_id") or "",
		"ten_cty": hd.get("company_name") or "", "dia_chi_cty": hd.get("company_address") or "", "email_hd": hd.get("company_email") or ""}


O_CHUNG = ("ten", "sdt", "ten_nhan", "sdt_nhan", "dia_chi", "cua_hang", "ngay", "khung_gio", "loi_chuc", "ghi_chu", "phi_giao", "giam", "mst", "ten_cty",
	"dia_chi_cty", "email_hd")
# Ô thẻ bắt buộc khi LÊN đơn nhưng đơn web, đơn tặng không có: sửa đơn thì không đòi.
O_KHONG_DOI = ("sales", "thanh_toan")


def ra_the(m):
	"""Các ô của đơn -> ô của thẻ Tạo đơn."""
	p = {k: m.get(k) for k in O_CHUNG}
	p.update({"nguoi_nhan_la_nguoi_dat": 0 if m.get("nhan_rieng") else 1, "tai_quay": m.get("tu_lay") or 0, "vat": m.get("hd") or 0,
		"mien_phi": 0, "ly_do_giam": "", "sales": "", "thanh_toan": "", "the": [], "mon": [dict(x) for x in m.get("mon") or []],
		# Mở lại đơn đã chốt người nhận: thẻ nhớ lựa chọn đó, dán hay lưu địa chỉ có số lạ không tự đổi (Codex #1342).
		"sales_chon": ["nguoi_nhan_la_nguoi_dat"] if m.get("nhan_chac") and not m.get("nhan_rieng") else []})
	return p


def tu_the(p, m_cu, mon_hop_le):
	"""Ô của thẻ Tạo đơn -> các ô của đơn. Trả (các ô, câu lỗi). mon_hop_le: {mã: tên} món đang bán.
	Dòng món cũ nhận ra theo mã dòng nên giữ giảm giá, quà tặng, kể cả món đã ngừng bán."""
	p, cu = p if isinstance(p, dict) else {}, {x.get("dong"): x for x in m_cu.get("mon") or []}
	m = {k: p.get(k) for k in O_CHUNG}
	m.update({"nhan_rieng": 0 if p.get("nguoi_nhan_la_nguoi_dat") else 1, "tu_lay": 1 if p.get("tai_quay") else 0, "hd": 1 if p.get("vat") else 0,
		"the": m_cu.get("the") or []})
	# Codex #1347: Sales tự bấm người nhận là người đặt thì vận đơn không đoán lại theo số trong ô địa chỉ.
	m["nhan_chac"] = 0 if m["nhan_rieng"] else 1 if sales_da_chon(p) or m_cu.get("nhan_chac") else 0
	if p.get("mien_phi") or m["tu_lay"]:
		m["phi_giao"] = 0
	if _so_dt(m["mst"]) == _so_dt(m_cu.get("mst")):
		m["mst"] = m_cu.get("mst")
	if not m["nhan_rieng"]:
		m.update({"ten_nhan": m["ten"], "sdt_nhan": m["sdt"]})
	mon, loi = [], []
	for x in p.get("mon") or []:
		ma, g = _chu((x or {}).get("ma"), 140), cu.get((x or {}).get("dong")) or {}
		if not g or g.get("ma") != ma:
			g = {}
			if ma not in mon_hop_le:
				loi.append("Món %s không có trong danh mục đang bán." % (_chu(x.get("ten"), 140) or ma))
				continue
		mon.append({"dong": g.get("dong"), "ma": ma, "ten": g.get("ten") or mon_hop_le.get(ma) or ma, "sl": x.get("sl")})
	m["mon"] = mon
	return m, loi


def thieu_the(o_thieu_moi, o_thieu_cu, giam_doi):
	"""Ô còn thiếu của thẻ khi SỬA đơn: chỉ đòi ô mà đơn gốc đang có đủ, đơn web thiếu sẵn ô nào thì không
	chặn việc sửa ô khác. Đổi giảm giá thì phải có lý do."""
	bo = set(O_KHONG_DOI) | {k for k, _c in o_thieu_cu if k != "ly_do_giam"} | (set() if giam_doi else {"ly_do_giam"})
	return [(k, c) for k, c in o_thieu_moi if k not in bo]


def moc_giao(ngay, khung):
	"""datetime giờ Việt Nam từ ngày và khung giờ; sai thì None."""
	try:
		d = datetime.datetime.strptime(str(ngay or "")[:10], "%Y-%m-%d")
	except ValueError:
		return None
	m = re.match(r"^(\d{1,2})h", str(khung or ""))
	return d.replace(hour=int(m.group(1))) if m and int(m.group(1)) < 24 else None


def loi_o(p, ds_ch, hom_nay, ngay_cu=""):
	"""Các ô còn thiếu hay sai, câu nào cũng nói phải làm gì."""
	ra = []
	if not _chu(p.get("ten")):
		ra.append("Điền tên người đặt.")
	if not 9 <= len(_so_dt(p.get("sdt"))) <= 15:
		ra.append("Điền số điện thoại người đặt.")
	if p.get("nhan_rieng") and _so_dt(p.get("sdt_nhan")) and len(_so_dt(p.get("sdt_nhan"))) < 9:
		ra.append("Số điện thoại người nhận chưa đủ số.")
	if p.get("tu_lay") and p.get("cua_hang") not in {c["ma"] for c in ds_ch}:
		ra.append("Chọn cửa hàng khách tới lấy.")
	if not p.get("tu_lay") and len(_chu(p.get("dia_chi"))) < 8:
		ra.append("Điền địa chỉ giao đủ số nhà, đường, phường.")
	if not moc_giao(p.get("ngay"), p.get("khung_gio")):
		ra.append("Chọn ngày nhận và khung giờ.")
	elif str(p["ngay"])[:10] < str(hom_nay)[:10] and str(p["ngay"])[:10] != str(ngay_cu)[:10]:
		ra.append("Ngày nhận đã qua, chọn lại ngày.")
	mon = p.get("mon") or []
	if not any(S.so(x.get("sl")) > 0 for x in mon):
		ra.append("Thêm ít nhất một món.")
	if any(S.so(x.get("sl")) != int(S.so(x.get("sl"))) or S.so(x.get("sl")) > 9999 for x in mon):
		ra.append("Số lượng món phải là số nguyên, tối đa 9999.")
	if S.so(p.get("phi_giao")) < 0 or S.so(p.get("giam")) < 0:
		ra.append("Phí giao và giảm giá không được âm.")
	if p.get("hd"):
		from vagabond import hoa_don_vat

		loi_hd = hoa_don_vat.loi_nguoi_mua(p.get("mst"), p.get("ten_cty"))
		if loi_hd:
			ra.append(loi_hd)
	return ra


def _dong_gui(mon, cu):
	"""Dòng món gửi đi: dòng cũ giữ giảm giá, quà tặng, lời nhắn của nó."""
	theo = {x.get("id"): x for x in cu or []}
	ra = []
	for m in mon or []:
		sl = S.so(m.get("sl"))
		if sl <= 0:
			continue
		g = theo.get(m.get("dong")) or {}
		if g and g.get("variation_id") != m.get("ma"):
			g = {}
		ra.append({"variation_id": _chu(m.get("ma"), 140), "quantity": int(sl), "discount_each_product": g.get("discount_each_product") or 0,
			"is_discount_percent": bool(g.get("is_discount_percent")), "is_bonus_product": bool(g.get("is_bonus_product")),
			"note_product": g.get("note_product") or ""})
	return ra


def _nhu_cu(dong, cu):
	"""Bộ dòng gửi đi y hệt đơn đang có, kể cả giảm giá và quà tặng của từng dòng."""
	o = lambda ds: [(x.get("variation_id"), S.so(x.get("quantity")), S.so(x.get("discount_each_product")), bool(x.get("is_discount_percent")),  # noqa: E731
		bool(x.get("is_bonus_product"))) for x in ds or []]
	return o(dong) == o(cu)


def than_don(p, cu, ds_ch, hoa_don=None):
	"""Các ô trên màn -> thân ghi vào sổ đơn. cu: đơn đang có ({} khi lập mới).
	Món không đổi thì không gửi items: giữ nguyên từng dòng như lúc khách đặt."""
	ch = next((c for c in ds_ch if c["ma"] == p.get("cua_hang")), None) or {}
	tu_lay = bool(p.get("tu_lay"))
	ten, sdt = _chu(p.get("ten"), 140), _so_dt(p.get("sdt"))
	nhan, sdt_nhan = (_chu(p.get("ten_nhan"), 140) or ten, _so_dt(p.get("sdt_nhan")) or sdt) if p.get("nhan_rieng") else (ten, sdt)
	dia_chi = _chu(ch.get("dia_chi")) if tu_lay else _chu(p.get("dia_chi"))
	ghi = [((DAU_NHAN if tu_lay else DAU_LAM) + (ch.get("ten") or ch.get("ngan") or ""))] if ch else []
	if _chu(p.get("ghi_chu"), 2000):
		ghi.append(_chu(p.get("ghi_chu"), 2000))
	khung = _chu(p.get("khung_gio"), 20)
	giu = [x for x in (cu or {}).get("tags") or [] if x.get("id") not in THE_CHON + (THE_HD,) and not S.RE_THE_GIO.match(x.get("name") or "")]
	ma_gio = next((k for k, v in S.THE_GIO.items() if v == khung), 0)
	than = {"bill_full_name": ten, "bill_phone_number": sdt,
		"shipping_address": {"full_name": nhan, "phone_number": sdt_nhan, "address": dia_chi, "full_address": dia_chi,
			"nhan_chac": 1 if p.get("nhan_chac") else 0},
		"note": "\n".join(ghi), "note_print": _chu(p.get("loi_chuc"), 1000), "received_at_shop": tu_lay,
		"shipping_fee": 0 if tu_lay else int(S.so(p.get("phi_giao"))), "total_discount": int(S.so(p.get("giam"))),
		"estimate_delivery_date": S.utc_iso(moc_giao(p.get("ngay"), khung)),
		"tags": giu + ([{"id": ma_gio, "name": khung}] if khung else []) + [x for x in THE_CHON if x in (p.get("the") or [])] + ([THE_HD] if p.get("hd") else []),
		"invoice_info_list": (hoa_don or []) if p.get("hd") else []}
	dong = _dong_gui(p.get("mon"), (cu or {}).get("items"))
	if not _nhu_cu(dong, (cu or {}).get("items")):
		than["items"] = dong
	return than


def cau_tien(c):
	"""Câu tiền sau khi sửa, theo chênh lệch (sua_don_thuan.chenh_lech). Đơn web không ghi cách trả nên
	chỉ nói số tiền và nút cần bấm."""
	if c["loai"] == "tra_du":
		return "Khách đã trả dư %s, báo Kế toán hoàn cho khách." % S.vnd(c["so"])
	if c["loai"] == "du":
		return "Khách đã trả đủ theo tổng mới."
	return "Khách còn phải trả %s. Mở đơn, bấm Mã QR, link nếu khách chuyển khoản." % S.vnd(c["so"])


def ly_do_khoa(tt, vd="", hoa_don_ghi_so=0):
	"""Vì sao không sửa nội dung đơn được; rỗng là sửa được."""
	if tt in S.DA_HUY:
		return "Đơn đã huỷ."
	if hoa_don_ghi_so:
		return "Đơn đã ghi sổ hoá đơn. Cần đổi thì làm phiếu hoàn tiền hoặc báo kế toán."
	if tt >= S.TT_DA_GUI or vd in VD_KHOA:
		return "Đơn đang giao hoặc đã giao, không sửa nội dung nữa."
	return ""


def ly_do_khoa_tra(tt, vd="", hoa_don_ghi_so=0):
	"""Vì sao không ghi khách đã trả được; rỗng là ghi được. Anh Việt 28/12/2026 chọn "Cho ghi khi đang giao": đơn phân công trước
	khi có tiền thì Sales vẫn ghi được. Đã giao, đã ghi sổ, đã huỷ thì khoá như sửa đơn."""
	if tt == S.TT_DA_GUI and vd != "Đã giao":
		tt = S.TT_XAC_NHAN
	khoa = ly_do_khoa(tt, "" if vd == "Đang giao" else vd, hoa_don_ghi_so)
	return "Đơn đã giao, không ghi tiền ở đây nữa. Báo Kế toán." if khoa.startswith("Đơn đang giao") else khoa


# Khách bấm sang cổng thẻ rồi bỏ dở thì cổng không báo về: quá ngần này phút không còn coi là đang trả.
PHUT_CONG_THE = 15


def dang_o_cong(nhat_ky, bay_gio):
	"""Giờ khách sang cổng trả thẻ mà chưa có kết quả, "" là không có ai đang trả. nhat_ky: ô onepay_gd của đơn."""
	tu = (bay_gio - datetime.timedelta(minutes=PHUT_CONG_THE)).strftime("%Y-%m-%d %H:%M:%S")
	return max((str(g.get("tao_luc") or "") for g in nhat_ky or [] if g.get("trang_thai") == "cho" and str(g.get("tao_luc") or "") >= tu), default="")


def khoa_doi_cach(tt_cu, khoa, da_tra, cong, hd):
	"""Vì sao chưa đổi được cách trả của đơn đã lên, rỗng là đổi được. khoa: ly_do_khoa_tra (huỷ, đã giao, đã ghi sổ hoá đơn).
	hd: hoá đơn nháp {pt, do_may}. Đơn thẻ và chuyển khoản dùng chung một link nên đổi không làm hỏng link đã gửi khách."""
	if khoa:
		return khoa
	if tt_cu == "hang_tang":
		return "Đơn hàng tặng thì đổi cách trả ở Doanh số."
	if S.so(da_tra) > 0:
		return "Khách đã trả %s, không đổi cách trả nữa. Trả thêm bằng cách khác thì bấm Ghi đã trả." % S.vnd(da_tra)
	if cong:
		return "Khách đang ở trang trả thẻ từ %s. Chờ có kết quả, tối đa %d phút." % (cong[11:16], PHUT_CONG_THE)
	if (hd or {}).get("pt") and not int(hd.get("do_may") or 0):
		return "Hoá đơn nháp đã được chọn tay cách trả %s. Đổi ở Doanh số." % hd["pt"]
	return ""


def loi_doi_tt(tu, sang, ly_do, khoa):
	if khoa:
		return khoa
	if sang == S.TT_XAC_NHAN:
		return "" if tu == S.TT_MOI else "Đơn đã xác nhận rồi."
	if sang == S.TT_HUY:
		return "" if len(_chu(ly_do)) >= 5 else "Ghi lý do huỷ, ít nhất 5 ký tự."
	return "Không đổi được sang trạng thái này."


O_CTY = (("mst", "Mã số thuế"), ("ten_cty", "Tên công ty"), ("dia_chi_cty", "Địa chỉ công ty"), ("email_hd", "Email nhận hoá đơn"))


def thay_doi(a, b):
	"""Câu ngắn từng thay đổi giữa hai bản ô trên màn, để Sales đọc trước khi lưu và để lưu vết."""
	ra = []
	for k, ten in (("ten", "Tên người đặt"), ("sdt", "Số điện thoại"), ("ten_nhan", "Người nhận"), ("sdt_nhan", "Điện thoại nhận"),
			("dia_chi", "Địa chỉ"), ("ngay", "Ngày nhận"), ("khung_gio", "Khung giờ"), ("loi_chuc", "Lời chúc"), ("ghi_chu", "Ghi chú")) + (O_CTY if b.get("hd") else ()):
		if _chu(a.get(k), 2000) != _chu(b.get(k), 2000):
			ra.append("%s: %s thành %s" % (ten, _chu(a.get(k), 60) or "trống", _chu(b.get(k), 60) or "trống"))
	if bool(a.get("hd")) != bool(b.get("hd")):
		ra.append("Xuất hoá đơn VAT: %s" % ("không thành có" if b.get("hd") else "có thành không"))
	if bool(a.get("tu_lay")) != bool(b.get("tu_lay")):
		ra.append("Đổi sang khách tự lấy" if b.get("tu_lay") else "Đổi sang giao tận nơi")
	if b.get("nhan_chac") and not a.get("nhan_chac"):
		ra.append("Chốt người nhận là người đặt")
	if a.get("cua_hang") != b.get("cua_hang"):
		ra.append("Đổi cửa hàng")
	for k, ten in (("phi_giao", "Phí giao"), ("giam", "Giảm giá")):
		if int(S.so(a.get(k))) != int(S.so(b.get(k))):
			ra.append("%s: %s thành %s" % (ten, S.vnd(a.get(k)), S.vnd(b.get(k))))

	# So từng DÒNG: hai dòng cùng món có thể khác mức giảm hay là quà tặng, cộng theo mã thì mất thay đổi giữa chúng.
	cu = {x["dong"]: x for x in a.get("mon") or [] if x.get("dong")}

	def gop(ds):
		r, dong = {}, {}
		for x in ds or []:
			g = cu.get(x.get("dong"))
			k = (x["ma"], x["dong"] if g and g["ma"] == x["ma"] else None)
			r[k] = r.get(k, 0) + int(S.so(x.get("sl")))
			dong.setdefault(k, x)
		return r, dong
	(ma, da), (mb, db) = gop(a.get("mon")), gop(b.get("mon"))
	khoa = list(ma) + [k for k in mb if k not in ma]
	for k in khoa:
		if ma.get(k, 0) == mb.get(k, 0):
			continue
		x, chu = da.get(k) or db[k], ""
		if len([1 for z in khoa if z[0] == k[0]]) > 1:
			chu = " (quà tặng)" if x.get("qua") else " (đã giảm %s)" % S.vnd(x["giam"]) if S.so(x.get("giam")) else " (dòng mới)" if k not in ma else ""
		ra.append("%s%s: %d thành %d" % (x.get("ten") or k[0], chu, ma.get(k, 0), mb.get(k, 0)))
	if sorted(a.get("the") or []) != sorted(b.get("the") or []):
		ra.append("Đổi yêu cầu kèm theo")
	return ra
