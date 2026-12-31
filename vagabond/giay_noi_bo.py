"""Bốn giấy còn lại theo khuôn chung `mau_giay` (v1315): biên bản bàn giao tiền mặt, biên bản đối chiếu nhà cung cấp,
phiếu nhập kho, chứng từ thanh toán. Phần dựng THUẦN; hai hàm `vgb_giay_*` cuối tệp là cửa cho mẫu in Jinja.

Dữ liệu vẫn đọc ở nơi cũ (`nop_quy`, `doi_chieu_ncc`, `mau_in/*.html`), ở đây chỉ trình bày."""

import re

from vagabond import mau_giay as mg


def _so(v):
	return float(v or 0)


def _ngay_vn(v):
	s = str(v or "")[:10].split("-")
	return "/".join(reversed(s)) if len(s) == 3 else str(v or "")


def _chu(html):
	return re.sub(r"<[^>]+>", "", str(html or ""))


def _ma_lien(chu):
	"""Số chứng từ có gạch ngang không bị ngắt giữa chừng khi xuống dòng."""
	return re.sub(r"\b[A-Z]{2,}(?:-\w+)+", r'<span style="white-space:nowrap">\g<0></span>', chu)


def _cao_tin(cot):
	"""Ước chiều cao hàng thông tin (mm). cot: [([dòng HTML], rộng mm)]."""
	return 12 + 4.9 * max(sum(mg.so_dong(_chu(d), r, 11) for d in ds if d) for ds, r in cot)


# ------------------------------------------------------------ bàn giao tiền mặt

def ban_giao_tien(d, ngay_chu, bang_chu, theo_ngay=False, ban_in=True, logo=""):
	e, nhan_du = mg.e, (d.get("ten_nguoi_nhan_du_kien") or "").strip()
	giao, nhan = d.get("ten_nguoi_giao") or "", d.get("ten_nguoi_nhan") or (nhan_du + " (dự kiến)" if nhan_du else "")
	cot_giao = ["<b>%s</b>" % e(giao), "Đại diện cửa hàng"]
	cot_nhan = ["<b>%s</b>" % e(nhan or "..............."), "Đại diện kế toán, quỹ"]
	if theo_ngay:
		tu, den = str(d.get("tu_ngay") or ""), str(d.get("den_ngay") or "")
		ky = "Ngày %s" % ngay_chu(tu) if tu == den else "Từ %s đến %s (%s ngày)" % (ngay_chu(tu), ngay_chu(den), int(d.get("so_ngay") or 0))
		ds = ["<b>%s</b>" % e(d.get("ten_diem_ban") or d.get("diem_ban")), "Doanh thu: %s" % ky[0].lower() + ky[1:] if ky else "", e(d.get("noi_dung")),
			"Giao nhận tại: %s" % e(d.get("noi_giao_nhan")) if d.get("noi_giao_nhan") else ""]
	else:
		ds = ["<b>%s</b>" % e(", ".join(sorted({str(c.get("quay") or "") for c in d.get("ca") or []} - {""})) or "Theo ca làm việc"), "Tiền mặt thu tại quầy theo ca"]
	tin = mg.cot_tin([("Số", "No.", ["<b>%s</b>" % e(d.get("ma")), "Ngày %s" % e(ngay_chu(d.get("ngay")))], 52), ("Bên giao", "From", cot_giao, 40), ("Bên nhận", "To", cot_nhan, 40),
		("Nguồn tiền", "Source", ds, None)])
	cao = _cao_tin(((cot_giao, 38), (cot_nhan, 38), (ds, 48)))
	than = ""
	if not theo_ngay:
		hang = [["<b>%s</b>" % e(c.get("ca")), e(c.get("quay")), e(_ngay_vn(c.get("ngay"))), mg.tien(c.get("tien_mat_dem"))] for c in d.get("ca") or []]
		than += mg.bang((("Mã ca", "Shift", None, ""), ("Quầy", "Counter", 40, ""), ("Ngày", "Date", 34, "k"), ("Tiền mặt đếm lúc chốt", "Cash counted", 48, "p")), hang)
		cao += 16 + 7.8 * max(1, len(hang))
	mg_hang = [["<b>%s</b>" % mg.tien(m["menh_gia"]), mg.tien(m["so_to"]), mg.tien(m["thanh_tien"])] for m in d.get("menh_gia") or []]
	than += mg.bang((("Mệnh giá", "Denomination", None, ""), ("Số tờ", "Notes", 40, "p"), ("Thành tiền", "Amount", 48, "p")), mg_hang)
	cao += 16 + 7.8 * max(1, len(mg_hang))
	lech = _so(d.get("lech"))
	cong = [] if theo_ngay else [("Tiền lẻ để lại quầy cho ca sau", "Float kept", mg.tien(d.get("tien_le_giu_lai")))]
	cong.append(("Doanh thu tiền mặt theo hệ thống" if theo_ngay else "Số tiền kỳ vọng bàn giao", "Expected", mg.tien(d.get("tien_ky_vong"))))
	them = ""
	if abs(lech) >= 1:
		cong.append(("Chênh lệch so với kỳ vọng, %s" % ("thừa" if lech > 0 else "thiếu"), "Difference", ("+" if lech > 0 else "-") + mg.tien(abs(lech))))
		them = mg.doan("Lý do chênh lệch", e(d.get("ly_do_lech") or "(chưa ghi)"))
	cam = "Hai bên đã cùng kiểm đếm. Biên bản là chứng từ gốc ghi sổ quỹ. Bên nhận chịu trách nhiệm từ lúc ký nhận."
	ky = mg.ky([{"nhan": n, "en": en, "ten": ten or "", "anh": anh, "luc": "Ký lúc %s %s" % (str(luc)[11:16], _ngay_vn(luc)) if luc and anh else ""} for n, en, ten, anh, luc in (
		("Bên giao", "Handed over by", giao, d.get("chu_ky_ben_giao"), d.get("giao_luc")), ("Bên nhận", "Received by", d.get("ten_nguoi_nhan"), d.get("chu_ky_ben_nhan"), d.get("nhan_luc")))])
	cuoi = mg.cong(cong) + mg.tong("Thực nhận", "Cash received", _so(d.get("tong_thuc_nhan"))) + mg.bang_chu(bang_chu(d.get("tong_thuc_nhan"))) + them + '<div class="g-doan">%s</div>' % cam + ky + mg.chan(d.get("ma"))
	return mg.to_giay(("biên bản bàn giao", "tiền mặt"), (47, 28), tin, than, cuoi, ban_in, logo, (cao + mg.QUOC_HIEU[1], 88 + 6 * len(cong) + (9 if them else 0)), mg.QUOC_HIEU[0])


# ------------------------------------------------------------ đối chiếu nhà cung cấp

def doi_chieu(bb, khoi, ncc, cty, ngay_vn, tien, tam_tinh="", xac_nhan="", ban_in=False, logo=""):
	"""tien(số, tiền tệ) như `doi_chieu_ncc_thuan.tien`; tam_tinh, xac_nhan: câu đã dựng sẵn (HTML an toàn)."""
	e = mg.e
	ben = lambda x, ten: ["<b>%s</b>" % e(ten), "Mã số thuế: %s" % e(x.get("tax_id")) if x.get("tax_id") else ""]
	mua, ban = ben(cty, cty.get("company_name")), ben(ncc, ncc.get("supplier_name"))
	tin = mg.cot_tin([("Kỳ đối chiếu", "Period", ["<b>%s</b>" % e(ngay_vn(bb.get("tu_ngay"))), "<b>đến hết %s</b>" % e(ngay_vn(bb.get("den_ngay")))], 46), ("Bên mua", "Buyer", mua, 64), ("Bên bán", "Supplier", ban, None)])
	than, cao = mg.doan("Tạm tính", tam_tinh), _cao_tin(((mua, 60), (ban, 66))) + (9 if tam_tinh else 0)
	cuoi, cao_cuoi = "", 55
	for i, o in enumerate(khoi):
		tt = o["tien_te"]
		if o["dong"]:
			hang = []
			for x in o["dong"]:
				ten = "%s%s" % (x["loai"], " số %s" % x["so_hd"] if x["so_hd"] else "")
				hang.append([e(ngay_vn(x["ngay_goc"] or x["ngay"])), '<b>%s</b> <i class="c">%s</i>' % (e(ten), e(x["ma"]))] + [tien(x[c], tt) if x[c] else "" for c in ("phat_sinh", "thanh_toan", "dieu_chinh")])
				cao += mg.cao_hang([(ten + " " + str(x["ma"] or ""), 62, 10.5)])
			than += mg.bang((("Ngày", "Date", 24, "k"), ("Chứng từ", "Document", None, ""), ("Phát sinh", "Charges", 31, "p"), ("Thanh toán", "Paid", 31, "p"), ("Điều chỉnh", "Adjusted", 29, "p")), hang)
			cao += 19
		khoi_cong = mg.cong([("Số dư đầu kỳ, bên mua còn phải trả", "Opening", tien(o["dau"], tt)), ("Phát sinh trong kỳ", "Charges", tien(o["phat_sinh"], tt)), ("Đã thanh toán", "Paid", tien(o["thanh_toan"], tt)),
			("Điều chỉnh, cấn trừ", "Adjusted", tien(o["dieu_chinh"], tt))]) + mg.tong("Số dư còn lại", "Closing balance", str(tien(o["cuoi"], tt)))
		if i < len(khoi) - 1:
			than += '<div class="g-cuoi">%s</div>' % khoi_cong
			cao += 54
		else:
			cuoi += khoi_cong
			cao_cuoi += 48
	if not khoi:
		than += mg.doan("Kết quả", "Không có công nợ hay phát sinh trong kỳ.")
		cao += 9
	cuoi += mg.doan("Xác nhận", xac_nhan) + mg.ky([{"nhan": "Đại diện bên mua", "en": "Buyer", "luc": "Ký, đóng dấu"}, {"nhan": "Đại diện bên bán", "en": "Supplier", "luc": "Ký, đóng dấu"}]) + mg.chan("Kỳ %s" % (bb.get("ky") or ""))
	return mg.to_giay(("biên bản đối chiếu", "công nợ"), (45, 28), tin, than, cuoi, ban_in, logo, (cao, cao_cuoi + (14 if xac_nhan else 0)))


# ------------------------------------------------------------ phiếu nhập kho

def nhap_kho(doc, so, d, ban_in=True, logo=""):
	"""so: kết quả `pnk_so_in`; d: {kho, dia_chi, don, ma_ncc, dia_chi_ncc, ngay, nguoi_lap, luc_in, vach(mã, cao)}."""
	e = mg.e
	nhap = doc.get("docstatus") == 0
	tt = "Bản in, chờ kiểm đếm và ký nhận" if nhap else "Đã nhập kho, số thực nhận theo máy" if so["da_nhap"] else "Phiếu đã huỷ" if doc.get("docstatus") == 2 else "Phiếu trả hàng nhà cung cấp" if doc.get("is_return") else ""
	giao = ["<b>%s</b>" % e(doc.get("supplier_name") or doc.get("supplier")), "Mã: %s" % e(d["ma_ncc"]) if d.get("ma_ncc") else "", e(d.get("dia_chi_ncc"))]
	nhan = ["<b>%s</b>" % e(d.get("kho")), e(d.get("dia_chi")), "Bộ phận: Kho tổng 307"]
	don = [e(x) for x in d.get("don") or []]
	so_ds = ["<b>%s</b>" % e(doc.get("name")), e(d.get("ngay"))]
	tin = mg.cot_tin([("Số", "No.", so_ds, 46), ("Bên giao", "Supplier", giao, None), ("Nhập tại kho", "Warehouse", nhan, 48), ("Theo đơn mua", "PO no.", don, 40) if don else None])
	tin += '<table class="g-tin"><tr><td style="width:100mm">%s</td><td class="c"><b>%s</b><br>Quét mã này trên điện thoại để mở phiếu.</td></tr></table>' % (d["vach"](doc.get("name"), 11).replace("margin:0 auto", "margin:0"), e(tt))
	hang, cao = [], _cao_tin(((giao, 42), (nhan, 44), (don, 38))) + 22
	for i, (r, x) in enumerate(zip(doc.get("items") or [], so["dong"]), 1):
		hang.append(["%02d" % i, "%s%s" % (d["vach"](r.get("item_code"), 8).replace("margin:0 auto", "margin:0"), '<i class="c" style="display:block">%s</i>' % e(r.get("item_code"))), "<b>%s</b>" % e(r.get("item_name")), e(r.get("uom")),
			mg.tien(x["sl_dat"], 3), "<b>%s</b>" % mg.tien(x["sl_nhan"], 3) if x["sl_nhan"] is not None else "&nbsp;", e(x["hsd"]).replace("-", "/").replace(", ", "<br>") or "&nbsp;", e(x["ghi_chu"]) or "&nbsp;"])
		cao += max(15.5, mg.cao_hang([(r.get("item_name"), 38, 10.5), (x["hsd"], 21, 10.5)]))
	ghi = ("kho đã nhập", "theo lô") if so["da_nhap"] else ("ghi tay", "ghi tay")
	bang = mg.bang((("#", "", 7, ""), ("Mã hàng", "Code", 42, "v"), ("Tên hàng", "Item", None, ""), ("ĐVT", "Unit", 13, ""), ("SL đặt", "Ordered", 18, "p"), ("Thực nhận", ghi[0], 21, "p"), ("HSD", ghi[1], 25, "p"),
		("Ghi chú", "Note", 18, "p")), hang)
	cong = [("Tổng số lượng đặt", "Ordered", mg.tien(so["tong_dat"], 3))] + ([("Tổng thực nhận", "Received", mg.tien(so["tong_nhan"], 3))] if so["da_nhap"] else [])
	luu = ("Thực nhận là số kho đã xác nhận trên máy, hạn sử dụng theo lô đã ghi. Hàng nhận thiếu còn treo trên đơn mua để nhận đợt sau." if so["da_nhap"] else
		"Thực nhận và hạn sử dụng ghi tay khi kiểm đếm. Quét mã vạch trên phiếu cho hàng không có mã của nhà sản xuất. Phiếu chỉ nhập máy sau khi hai bên ký.")
	cuoi = mg.cong(cong) + mg.doan("Lưu ý", luu) + mg.ky([{"nhan": "Bên giao hàng", "en": "Delivered by"}, {"nhan": "Bên nhận hàng", "en": "Received by"}]) + mg.chan(doc.get("name"), "Lập: %s, in %s" % (d.get("nguoi_lap") or "", d.get("luc_in") or ""))
	return mg.to_giay(("phiếu nhập", "kho"), (66, 46), tin, bang, cuoi, ban_in, logo, (cao + 19, 64 + 6 * len(cong)))


# ------------------------------------------------------------ chứng từ thanh toán

def chi_tien(doc, d, ban_in=True, logo=""):
	"""d: {dong: [{ngay, so, nd, tien}], chi_hoa_don, nhan_ma: (vi, en), ma, ten, mst, tk_nhan, tk_chi, noi_dung, ngay, dien_giai, tep, bang_chu, ky}."""
	e = mg.e
	tk = lambda b: ["<b>%s</b>" % e(b.get("so")), e(b.get("ten")), e(b.get("ngan_hang"))] if b else ["..............."]
	cho = ["<b>%s</b>" % e(d.get("ten")), "%s: %s" % (e(d["nhan_ma"][0]), e(d.get("ma"))), "Mã số thuế: %s" % e(d["mst"]) if d.get("mst") else ""]
	nhan, chi = tk(d.get("tk_nhan")), tk(d.get("tk_chi"))
	tin = mg.cot_tin([("Số", "Voucher no.", ["<b>%s</b>" % e(doc.get("name")), e(d.get("ngay"))], 42), ("Thanh toán cho", "Pay to", cho, None), ("Tài khoản nhận", "To account", nhan, 44), ("Thanh toán từ", "From account", chi, 42)])
	tin += mg.doan("Nội dung thanh toán", e(d.get("noi_dung")))
	hang, cao = [], _cao_tin(((cho, 46), (nhan, 40), (chi, 42))) + (3 + 5 * mg.so_dong(d.get("noi_dung"), 140) if d.get("noi_dung") else 0)
	for i, r in enumerate(d["dong"], 1):
		hang.append(["%02d" % i, e(r.get("ngay")), e(r.get("so")), '<span class="nd">%s</span>' % _ma_lien(e(r.get("nd"))), mg.tien(r.get("tien"))])
		cao += mg.cao_hang([(r.get("nd"), 72, 10.5), (r.get("so"), 34, 10.5)])
	hd = d.get("chi_hoa_don")
	bang = mg.bang((("#", "", 8, ""), ("Ngày hoá đơn" if hd else "Ngày chứng từ", "Invoice date" if hd else "Document date", 25, "k"), ("Số hoá đơn" if hd else "Số chứng từ", "Invoice no." if hd else "Document no.", 38, ""),
		("Nội dung", "Description", None, ""), ("Số tiền", "Amount", 32, "p")), hang)
	chi_ra, tong = _so(doc.get("paid_amount")), _so(doc.get("total_allocated_amount")) or _so(doc.get("paid_amount"))
	cong = [("Tổng", "Total", mg.tien(tong)), ("Trừ đã tạm ứng", "Less advance", "-" + mg.tien(tong - chi_ra))] if tong > chi_ra else []
	them = mg.doan("Diễn giải", e(d.get("dien_giai"))) + mg.doan("Chứng từ đính kèm", "<br>".join([""] + ["%d. %s" % (i, e(x)) for i, x in enumerate(d.get("tep") or [], 1)]) if d.get("tep") else "")
	cuoi = mg.cong(cong) + mg.tong("Còn lại" if cong else "Số tiền chi", "Amount paid", chi_ra) + mg.bang_chu(d.get("bang_chu")) + them + mg.ky(d["ky"]) + mg.chan(doc.get("name"), {0: "Chưa ghi sổ", 2: "Đã huỷ"}.get(doc.get("docstatus"), ""))
	cao_them = (3 + 5 * mg.so_dong(d["dien_giai"], 160) if d.get("dien_giai") else 0) + (8 + 5 * len(d["tep"]) if d.get("tep") else 0)
	return mg.to_giay(("chứng từ", "thanh toán"), (66, 38), tin, bang, cuoi, ban_in, logo, (cao + 15, 80 + 6 * len(cong) + cao_them))


def ky_chi(doc, chu_ky, ten, ngay):
	"""Ba ô ký của chứng từ chi. Chỉ người ĐÃ bấm trên app mới có chữ ký; phiếu huỷ thì không ai."""
	huy, gs = doc.get("docstatus") == 2, doc.get("docstatus") == 1
	kt, gd = doc.get("custom_fin_verified_by"), doc.get("custom_approved_by")
	da_gui = bool(kt) or gs
	ra = []
	for vi, en, ai, luc, duoc in (("Người đề nghị", "Requested by", doc.get("owner"), doc.get("creation"), da_gui), ("Kế toán trưởng", "Chief accountant", kt, doc.get("custom_fin_verified_on"), True),
		("Giám đốc", "Director", gd, doc.get("custom_approved_on"), doc.get("workflow_state") == "Đã duyệt - Đã ghi sổ")):
		anh = chu_ky(ai, luc) if ai and luc and duoc and not huy else ""
		ra.append({"nhan": vi, "en": en, "ten": ten(ai) if ai else "", "anh": anh, "luc": "Ký trên app %s" % ngay(luc) if anh else ""})
	return ra


# ------------------------------------------------------------ phần chạm hệ

# ------------------------------------------------------------ phiếu giao hàng nội bộ (chuyển kho)

def kho_ngan(ten):
	"""Bỏ đuôi viết tắt công ty: "Kho Mẫu - TV" thành "Kho Mẫu"."""
	return str(ten or "").rsplit(" - ", 1)[0]


def giao_noi_bo(doc, d, logo=""):
	"""Hai liên của một phiếu chuyển kho. d: {ngay, nguoi_soan}. Số nhận để TRỐNG cho kho nhận ghi tay."""
	e, dong = mg.e, doc.get("items") or []
	dau = dong[0] if dong else {}
	hang = [["%02d" % i, "<b>%s</b> <i>%s</i>" % (e(r.get("item_name")), e(r.get("item_code"))), e(r.get("uom")), "<b>%s</b>" % mg.tien(r.get("qty"), 3), "&nbsp;", "&nbsp;"] for i, r in enumerate(dong, 1)]
	dvt = {str(r.get("uom") or "") for r in dong}
	# Cộng gram với cái ra một số vô nghĩa: khác đơn vị thì chỉ ghi số dòng.
	cong = ("Tổng cộng", "Total", "%s %s" % (mg.tien(sum(_so(r.get("qty")) for r in dong), 3), next(iter(dvt)))) if len(dvt) == 1 else ("Tổng cộng", "Total", "%d mặt hàng" % len(dong))
	bang = mg.bang((("#", "", 9, ""), ("Tên hàng", "Item", None, ""), ("ĐVT", "Unit", 18, ""), ("SL giao", "Sent", 24, "p"), ("SL nhận", "ghi tay", 26, "p"), ("Ghi chú", "Note", 32, "p")), hang)
	tin = mg.cot_tin([("Số", "No.", ["<b>%s</b>" % e(doc.get("name")), e(d.get("ngay")), "Phiếu nháp, chưa chốt" if doc.get("docstatus") == 0 else ""], 48), ("Kho xuất", "From", ["<b>%s</b>" % e(kho_ngan(dau.get("s_warehouse"))), "Người soạn: %s" % e(d.get("nguoi_soan"))], None),
		("Kho nhận", "To", ["<b>%s</b>" % e(kho_ngan(dau.get("t_warehouse"))), "Người nhận: ..............................."], None), ("Theo yêu cầu", "Request", [e(dau.get("material_request"))], 36) if dau.get("material_request") else None])
	luu = "Người nhận đếm đủ số lượng rồi ghi cột SL nhận và ký. Nếu thiếu so với SL giao, ghi rõ ở cột Ghi chú và báo ngay cho quản lý kho, không sửa số trên phiếu. Sau khi ký, người nhận vào app bấm Xác nhận đã nhận hàng để kết thúc phiếu."
	ky = mg.ky([{"nhan": "Người soạn hàng", "ten": d.get("nguoi_soan")}, {"nhan": "Người vận chuyển"}, {"nhan": "Người nhận hàng"}])
	ra = []
	for i, lien in enumerate(("Liên 1, kho giao giữ", "Liên 2, đi theo hàng, kho nhận giữ")):
		to = mg.to_giay(("phiếu giao hàng", "nội bộ"), (30, 30), tin, bang, mg.cong([cong]) + mg.doan("Lưu ý", luu) + ky + mg.chan(doc.get("name"), lien), True, logo, gon=True, css=not i)
		ra.append('<div style="page-break-inside:avoid%s">%s</div>' % (";padding-top:8mm" if i else "", to))
	return "".join(ra)


# ------------------------------------------------------------ kế hoạch sản xuất

def ke_hoach(doc, d, logo="", ban_in=True):
	"""Tờ dán bếp. d: {ngay_bep, ngay_lap, nguoi_lap, chu_ky, ten_mon(mã)}. Ba bảng theo thứ tự bếp làm: thành phẩm, bán thành
	phẩm, nguyên liệu. KHÔNG in cột tồn đầu ngày của thành phẩm: giấy nằm cả ngày, số cũ sau một giờ."""
	e = mg.e
	so = lambda v, dv="": "%s %s" % (mg.tien(v, 3), e(dv)) if dv else mg.tien(v, 3)
	ten = lambda t, ma: "<b>%s</b> <i>%s</i>" % (e(t or ma), e(ma))
	yc = [x.get("material_request") for x in doc.get("material_requests") or [] if x.get("material_request")]
	tin = mg.cot_tin([("Ngày bếp làm", "Date", ["<b>%s</b>" % e(d.get("ngay_bep"))], 44), ("Phiếu", "No.", ["<b>%s</b>" % e(doc.get("name")), "BẢN NHÁP, CHƯA CHỐT" if doc.get("docstatus") == 0 else ""], 56),
		("Gom từ", "From", ["%d phiếu yêu cầu sản xuất" % len(yc) if yc else "", "gồm %s phiếu quá hạn" % e(doc.get("vgb_qua_han")) if doc.get("vgb_qua_han") else "", '<span class="g-nho">%s</span>' % ", ".join('<span style="display:inline;white-space:nowrap;font-size:9.5pt">%s</span>' % e(x) for x in yc) if yc else ""], None)])
	than = mg.muc("1. Thành phẩm phải ra") + mg.bang((("Tên món", "", None, ""), ("Kho nhập", "", 46, ""), ("Đã ra lệnh", "", 26, "p"), ("Cần", "", 32, "p")),
		[[ten(d["ten_mon"](r.get("item_code")), r.get("item_code")), e(kho_ngan(r.get("warehouse"))), so(r.get("ordered_qty")), so(r.get("planned_qty"), r.get("stock_uom"))] for r in doc.get("po_items") or []])
	than += mg.muc("2. Bán thành phẩm phải làm") + mg.bang((("Tên món", "", None, ""), ("Cấp", "", 13, "p"), ("Tồn", "", 28, "p"), ("Đã ra lệnh", "", 26, "p"), ("Cần", "", 34, "p")),
		[[ten(r.get("item_name"), r.get("production_item")), str(int(_so(r.get("bom_level")))), so(r.get("actual_qty")), so(r.get("ordered_qty")), so(r.get("qty"), r.get("stock_uom") or r.get("uom"))] for r in doc.get("sub_assembly_items") or []])
	than += mg.muc("3. Nguyên liệu cần chuẩn bị") + mg.bang((("Tên nguyên liệu", "", None, ""), ("Kho nhận", "", 46, ""), ("Tồn bếp", "", 28, "p"), ("Cần", "", 34, "p")),
		[[ten(r.get("item_name"), r.get("item_code")), e(kho_ngan(r.get("warehouse"))), so(r.get("actual_qty")), so(r.get("quantity"), r.get("uom"))] for r in doc.get("mr_items") or []])
	cuoi = mg.ky([{"nhan": "Bếp trưởng"}, {"nhan": "Người lập", "ten": d.get("nguoi_lap"), "anh": d.get("chu_ky"), "luc": d.get("ngay_lap")}]) + mg.chan(doc.get("name"))
	return mg.to_giay(("kế hoạch", "sản xuất"), (62, 40), tin, than, cuoi, ban_in, logo)


def vgb_giay_noi_bo(doc):
	"""Hàm jinja của mẫu in Phiếu giao hàng nội bộ."""
	from frappe.utils import formatdate, get_fullname

	return mg.to_safe(giao_noi_bo(doc, {"ngay": formatdate(doc.get("posting_date"), "dd/MM/yyyy"), "nguoi_soan": get_fullname(doc.get("owner"))}, mg.logo_uri()))


def vgb_giay_ke_hoach(doc):
	"""Hàm jinja của mẫu in Kế hoạch sản xuất."""
	import frappe
	from frappe.utils import formatdate, get_fullname

	from vagabond.chu_ky_nguoi import vgb_chu_ky

	return mg.to_safe(ke_hoach(doc, {
		"ngay_bep": formatdate(doc.get("vgb_ngay_bep") or doc.get("posting_date"), "dd/MM/yyyy"), "ngay_lap": formatdate(doc.get("posting_date"), "dd/MM/yyyy"),
		"nguoi_lap": get_fullname(doc.get("owner")), "chu_ky": vgb_chu_ky(doc.get("owner"), doc.get("creation")) if doc.get("docstatus") == 1 else "",
		"ten_mon": lambda ma: frappe.db.get_value("Item", ma, "item_name") or ma}, mg.logo_uri(), mg.la_ban_in(True)))


def vgb_giay_nhap_kho(doc, so, d):
	"""Hàm jinja của mẫu in Phiếu nhập kho."""
	from vagabond.ma_vach import code39_img

	d = dict(d, vach=lambda ma, cao: code39_img(ma, cao_mm=cao, don_vi_mm=0.30 if cao > 9 else 0.22, hien_chu=False))
	return mg.to_safe(nhap_kho(doc, so, d, ban_in=mg.la_ban_in(True), logo=mg.logo_uri()))


def vgb_giay_chi_tien(doc, d):
	"""Hàm jinja của mẫu in Chứng từ thanh toán."""
	from frappe.utils import format_datetime, get_fullname

	from vagabond import nop_quy
	from vagabond.chu_ky_nguoi import vgb_chu_ky

	d = dict(d, bang_chu=nop_quy.chu_so_tien(doc.get("paid_amount")), ky=ky_chi(doc, vgb_chu_ky, get_fullname, lambda v: format_datetime(v, "dd/MM/yyyy")))
	return mg.to_safe(chi_tien(doc, d, ban_in=mg.la_ban_in(True), logo=mg.logo_uri()))
