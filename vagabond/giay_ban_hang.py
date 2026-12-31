"""Giấy tờ bán hàng theo khuôn chung `mau_giay` (v1315): báo giá, đầu và ô ký của hợp đồng mua bán, phiếu giao hàng.

THUẦN: `bao_gia._html`, `hop_dong_pdf._html`, `van_don.phieu_in` đọc hệ rồi gọi vào đây."""

from vagabond import mau_giay as mg

THIEU = "..............."


def _so(v):
	return float(v or 0)


# ------------------------------------------------------------ báo giá


def dong_thue(tt, tien=mg.tien):
	"""Các dòng tiền trước thuế và thuế GTGT. LUẬT (anh Việt 25/12/2026): luôn có dòng thuế, kể cả thuế bằng 0."""
	muc = [m for m in tt["theo_muc"] if _so(m["tien_hang"]) or _so(m["tien_thue"])]
	ra = [("Cộng tiền hàng chưa thuế", "Subtotal excluding VAT", tien(tt["tien_hang"]))]
	if len(muc) > 1:
		ra += [("Thuế GTGT %g%% trên %s" % (_so(m["thue_pt"]), tien(m["tien_hang"])), "VAT %g%%" % _so(m["thue_pt"]), tien(m["tien_thue"])) for m in muc]
		return ra + [("Cộng tiền thuế GTGT", "Total VAT", tien(tt["tien_thue"]))]
	return ra + [("Thuế GTGT %g%%" % (_so(muc[0]["thue_pt"]) if muc else 0), "VAT", tien(tt["tien_thue"]))]


def bao_gia(d, c, tra, anh, ngay_vn, bang_chu, ngay_ky, chu_ky="", logo="", ck_tien="", ban_in=False):
	"""Thư báo giá. d: như `bao_gia._goi`; c: thông tin bên bán; tra: {ten, ngan_hang, stk, tien, noi_dung, anh} hoặc {};
	anh: hàm đọc ảnh món; ngay_ky: (tiếng Việt, tiếng Anh). Tờ chỉ tiếng Việt thì không một chữ Anh nào được in."""
	e, sng = mg.e, bool(d.get("song_ngu"))
	en = lambda chu: chu if sng else ""
	hai = lambda vi, a="": mg.hai_tieng(mg.xuong_dong(vi), mg.xuong_dong(en(a)))
	cot = lambda *ds: tuple((vi, en(a), rong, lop) for vi, a, rong, lop in ds)
	ra = []

	def khoi(vi, a, chu):
		ra.append(mg.muc(vi, en(a)) + '<div class="g-doan" style="margin-top:1.5mm">%s</div>' % chu)

	hl = int(d.get("hieu_luc_ngay") or 30)
	tin = mg.cot_tin([("Mã báo giá", en("Quotation no."), ["<b>%s</b>" % e(d.get("name"))], 56), ("Ngày báo giá", en("Date"), ["<b>%s</b>" % e(ngay_vn(d.get("ngay_bao_gia")))], 40),
		("Hiệu lực", en("Validity"), ["<b>%d ngày</b>, đến hết %s" % (hl, e(ngay_vn(d.get("hieu_luc_den")))), "<i>%d days from the date of issue</i>" % hl if sng else ""], None)])
	if str(d.get("ten") or "").strip():
		ra.append('<div class="g-muc">%s</div>' % mg.nhan(d["ten"], en(d.get("ten_en"))))
	if str(d.get("loi_mo") or "").strip():
		ra.append('<div class="g-doan">%s</div>' % hai(d["loi_mo"], d.get("loi_mo_en")))

	nh = (("Đơn vị", "Company"), ("Mã số thuế", "Tax code"), ("Đại diện", "Representative"), ("Chức vụ", "Title"), ("Địa chỉ", "Address"), ("Điện thoại", "Tel"), ("Email", ""))
	mua = [d.get(k) for k in ("ten_khach", "ma_so_thue", "nguoi_lien_he", "chuc_vu", "dia_chi", "dien_thoai", "email")]
	ban = [c.get("ten_ban"), c.get("mst_ban"), d.get("ten_nguoi_lap_in"), d.get("chuc_vu_lap"), c.get("dia_chi_ban"), d.get("dt_nguoi_lap"), d.get("email_lap")]
	ra.append(mg.ben([(ten, en(a), [(n[0], en(n[1]), x) for n, x in zip(nh, ds)]) for ten, a, ds in (("Bên mua", "Buyer", mua), ("Bên bán", "Seller", ban))]))

	dong = d.get("dong") or []
	mons = [x for x in dong if (x.get("loai") or "Món") == "Món"]
	if any(x.get("mo_ta") or x.get("hinh") or x.get("di_ung_vi") or x.get("kich_thuoc") for x in mons):
		hang = []
		for x in mons:
			phu = [mg.nhan(vi, en(a), True) + " " + e(x.get(k)) + (" / <i>%s</i>" % e(x[ka]) if sng and ka and x.get(ka) else "")
				for vi, a, k, ka in (("Danh mục", "Category", "danh_muc_vi", "danh_muc_en"), ("Dị ứng", "Allergen", "di_ung_vi", "di_ung_en"), ("Kích thước", "Size", "kich_thuoc", "")) if x.get(k)]
			a = anh(x.get("hinh"))
			hang.append(["<b class=\"n\">%s</b>%s%s" % (e(x.get("ten_mon")), '<div class="g-en">%s</div>' % e(x["ten_en"]) if sng and x.get("ten_en") else "", "".join('<div class="g-nho">%s</div>' % p for p in phu)),
				hai(x.get("mo_ta"), x.get("mo_ta_en")), '<img src="%s" style="width:34mm;max-height:30mm">' % a if a else ""])
		ra.append(mg.muc("Các món đề xuất", en("Proposed menu")) + mg.bang(cot(("Tên món", "Name", 66, ""), ("Mô tả", "Description", None, ""), ("Minh hoạ", "Image", 34, "")), hang))

	ghi = ("Đơn giá đã bao gồm VAT.", "Unit prices include VAT.") if d.get("gia_da_gom_vat") else ("Đơn giá chưa bao gồm VAT.", "Unit prices exclude VAT.")
	ra.append(mg.muc("Báo giá tạm tính", en("Estimated quotation")) + "<div>%s%s</div>" % (e(ghi[0]), " <i>%s</i>" % ghi[1] if sng else ""))
	co_ck = any(_so(x.get("chiet_khau")) for x in dong)
	hang = []
	for i, x in enumerate(dong, 1):
		ck = _so(x.get("chiet_khau"))
		hang.append(["%02d" % i, hai(x.get("ten_mon"), x.get("ten_en")), mg.tien(x.get("don_gia")), mg.tien(x.get("so_luong"), 3) + (" " + e(x["dvt"]) if x.get("dvt") else "")]
			+ ([("-" if not ck else mg.tien(ck) if (x.get("kieu_ck") or "") == ck_tien else "%g%%" % ck)] if co_ck else []) + [mg.tien(x.get("thanh_tien"))])
	ra.append(mg.bang(cot(("#", "", 9, ""), ("Hạng mục", "Description", None, ""), ("Đơn giá", "Unit price", 27, "p"), ("Số lượng", "Qty", 26, "p"),
		*([("Chiết khấu", "Discount", 25, "p")] if co_ck else []), ("Thành tiền", "Amount", 32, "p")), hang))
	cong, tt = [], d.get("tom_tat_thue") or None
	if _so(d.get("chiet_khau_tien")) or _so(d.get("phi_giao")) or _so(d.get("thue_tien")) or tt:
		cong.append(("Cộng tiền hàng", "Subtotal", mg.tien(d.get("tam_tinh"))))
	if _so(d.get("chiet_khau_tien")):
		cong.append(("Chiết khấu" if (d.get("kieu_ck") or "") == ck_tien else "Chiết khấu %g%%" % _so(d.get("chiet_khau_pt")), "Discount", "-" + mg.tien(d["chiet_khau_tien"])))
	if _so(d.get("phi_giao")):
		cong.append(("Phí giao hàng", "Delivery fee", mg.tien(d["phi_giao"])))
	cong += dong_thue(tt) if tt else [("Thuế GTGT %g%%" % _so(d.get("thue_pt")), "VAT", mg.tien(d.get("thue_tien")))]
	ra.append('<div class="g-cuoi">%s</div>' % (mg.cong([(a, en(b), s) for a, b, s in cong]) + mg.tong("Tổng tiền tạm tính", en("Estimated total"), d.get("tong_cong")) + mg.bang_chu(bang_chu(d.get("tong_cong")))))

	if d.get("dich_vu"):
		ra.append(mg.muc("Dịch vụ thêm", en("Additional services")) + mg.bang(cot(("#", "", 9, ""), ("Hạng mục", "Description", None, ""), ("Đơn giá", "Unit price", 60, "")),
			[["%02d" % i, hai(x.get("ten_vi"), x.get("ten_en")), hai(x.get("gia_vi"), x.get("gia_en"))] for i, x in enumerate(d["dich_vu"], 1)]))
	if d.get("moc"):
		ra.append(mg.muc("Quy trình vận hành", en("Operation process")) + mg.bang(cot(("Mốc thời gian", "Timeline", 42, ""), ("Nội dung", "Action", None, ""), ("Trách nhiệm", "Responsibility", 36, "")),
			[[hai(x.get("moc_vi"), x.get("moc_en")), hai(x.get("noi_dung_vi"), x.get("noi_dung_en")), e(x.get("trach_nhiem"))] for x in d["moc"]]))
	if str(d.get("yeu_cau_vi") or "").strip():
		khoi("Yêu cầu vận hành", "Operation requirements", hai(d["yeu_cau_vi"], d.get("yeu_cau_en")))

	tra_chu = hai(d["thanh_toan"], d.get("thanh_toan_en")) if str(d.get("thanh_toan") or "").strip() else ""
	if _so(d.get("dat_coc_tien")):
		tra_chu += '<div style="margin-top:1.5mm"><b>%s: %s đ</b></div>' % (mg.nhan("Số tiền đặt cọc (%g%%)" % _so(d.get("dat_coc_pt")), en("Deposit")), mg.tien(d["dat_coc_tien"]))
	khoi("Điều khoản thanh toán", "Payment terms", tra_chu)
	if tra.get("stk"):
		ra.append(mg.cach_tra([mg.o_tra("Chuyển khoản", tra.get("anh"), [("Ngân hàng", tra.get("ngan_hang")), ("Số tài khoản", tra["stk"]), ("Tên tài khoản", tra.get("ten")), ("Số tiền", mg.tien(tra.get("tien")) + " đ"), ("Nội dung", tra.get("noi_dung"))],
			("Quét mã để chuyển khoản" + (" / Scan to pay" if sng else "")) if tra.get("anh") else "")]))
	for vi, a, k, ka in (("Chính sách huỷ và thay đổi", "Cancellation and amendment policy", "chinh_sach_huy_vi", "chinh_sach_huy_en"), ("Lưu ý", "Notes", "luu_y_vi", "luu_y_en")):
		if str(d.get(k) or "").strip():
			khoi(vi, a, hai(d[k], d.get(ka)))
	them = [mg.doan(vi, mg.xuong_dong(d.get(k)), en(a)) for vi, a, k in (("Thời gian và địa điểm giao hàng", "Delivery", "giao_hang"), ("Quy cách đóng gói", "Packaging", "dong_goi"), ("Ghi chú", "Notes", "ghi_chu")) if str(d.get(k) or "").strip()]
	if them:
		ra.append(mg.muc("Nội dung khác", en("Other details")) + "".join(them))

	# Phần cuối cùng đi liền ô ký, để không có trang nào chỉ có hai ô ký trống nội dung.
	cuoi = (ra.pop() + '<div style="margin-top:6mm">%s</div>' % mg.hai_tieng(e(ngay_ky[0]), e(en(ngay_ky[1])))
		+ mg.ky([{"nhan": "Đại diện bên mua", "en": en("Buyer"), "ten": ""}, {"nhan": "Đại diện bên bán", "en": en("Seller"), "ten": d.get("ten_nguoi_lap_in"), "anh": chu_ky, "luc": d.get("chuc_vu_lap")}])
		+ '<div class="g-nho" style="margin-top:3mm">%s</div>' % mg.hai_tieng("Khi ký vào thư báo giá này, hai bên đồng ý với toàn bộ điều khoản nêu trên.",
			en("By signing, both parties agree to the terms and conditions stated in this quotation.")) + mg.chan(d.get("name") or ""))
	return mg.to_giay(("thư", "báo giá"), (62, 40), tin, "".join(ra), cuoi, ban_in, logo)


# ------------------------------------------------------------ hợp đồng mua bán


def _dam(html, *nhan):
	for x in nhan:
		html = html.replace("<td>%s " % x, "<td><b>%s</b> " % x)
	return html


def bang_hang_hd(d, vat, tien):
	"""Bảng hàng Điều 1. vat: chữ "(đã gồm VAT ...)" hoặc rỗng; không còn báo giá nguồn thì một dòng gộp."""
	e, dong = mg.e, d.get("dong_bao_gia") or []
	if dong:
		hang = [["%d." % i, e(x["ten_mon"]), e(x.get("dvt")), tien(x["so_luong"]), tien(x["don_gia"]), tien(x["thanh_tien"])] for i, x in enumerate(dong, 1)]
	else:
		hang = [["1.", e(d.get("ten") or "Hàng hoá theo báo giá đính kèm"), "Gói", "1", tien(d.get("gia_tri")), tien(d.get("gia_tri"))]]
	kem = " " + vat if vat else ""
	cong = [("TỔNG TIỀN" + kem, "TOTAL", tien(d.get("gia_tri")))]
	if d.get("tom_tat_thue"):
		cong += dong_thue(d["tom_tat_thue"], tien) + [("TỔNG CỘNG ĐÃ GỒM THUẾ", "Total including VAT", tien(d["tom_tat_thue"]["tong_cong"]))]
	bang = mg.bang((("STT", "No.", 11, ""), ("Tên hàng", "Description", None, ""), ("ĐVT", "Unit", 18, ""), ("Số lượng", "Qty", 21, "p"), ("Đơn giá" + kem, "Unit price", 34, "p"), ("Thành tiền" + kem, "Amount", 36, "p")), hang)
	if vat:
		bang = bang.replace(kem, "<br>" + vat)
	return (bang + '<div class="g-cuoi" style="margin-top:2mm">%s</div>' % _dam(mg.cong(cong), "TỔNG TIỀN" + kem, "TỔNG CỘNG ĐÃ GỒM THUẾ"))


def ben_hd(vi, en, dong):
	"""Thông tin một bên của hợp đồng. dong: [(nhãn, nhãn Anh, HTML đã an toàn)]; thiếu thì in chấm để điền tay."""
	return '<div class="g-doan" style="page-break-inside:avoid"><div class="g-the">%s</div><div class="g-en">%s</div><table class="g-mau">%s</table></div>' % (mg.e(vi), mg.e(en), "".join(
		'<tr><td style="width:44mm">%s</td><td>%s</td></tr>' % (mg.nhan(a, b), c or "...........") for a, b, c in dong))


def ky_hd(ds):
	"""Ô ký hợp đồng: LUÔN trống để ký tay và đóng dấu. ds: [(bên, tiếng Anh, tên, chức vụ)]."""
	return '<table class="g-ky"><tr>%s</tr></table>' % '<td class="h" style="width:6mm"></td>'.join(
		'<td><b>%s</b><div class="g-en">%s</div><div class="g-nho">(Ký, ghi rõ họ tên và đóng dấu)</div><div class="g-en">(Signature, full name and seal)</div><div style="height:26mm"></div><div class="t">%s</div><div>%s</div></td>' % (
			mg.e(a), mg.e(b), mg.e(ten) or "...........", mg.e(chuc)) for a, b, ten, chuc in ds)


# ------------------------------------------------------------ phiếu giao hàng

DAN_BANH = "Quý khách vui lòng kiểm tra bánh khi nhận, bảo quản ngăn mát tủ lạnh và dùng hết trong ngày."
O_TICK = '<span style="display:inline-block;width:4mm;height:4mm;border:.4mm solid #101214;margin:0 .6mm 0 2mm;vertical-align:-.8mm"></span>'


def _nguoi(ten, sdt, trong=THIEU):
	return ["<b>%s</b>" % mg.e(ten) if ten else trong, mg.e(sdt)]


def phieu_giao(d, ngay_vn, logo="", ban_in=True, dau=True):
	"""Phiếu giao hàng cho khách, hoặc phiếu giao nội bộ giữa hai kho khi `la_dieu_chuyen`. d: như `van_don.phieu_in`."""
	e, dc = mg.e, bool(d.get("la_dieu_chuyen"))
	giao = d.get("ten_shipper") or str(d.get("shipper") or "").split("@")[0]
	giao_them = " · ".join(x for x in (e(d.get("chuyen")), "điểm số %s" % e(d["thu_tu"]) if d.get("thu_tu") else "") if x)
	qr = '<div style="width:22mm;height:22mm">%s</div>' % d["qr"] if d.get("qr") else ""
	so = d.get("chung_tu_goc") if dc else d.get("ma_don")
	gio = d.get("tag_gio") or d.get("gio_giao")
	tin = mg.cot_tin([("Phiếu điều chuyển" if dc else "Số đơn", "Transfer no." if dc else "Order no.", ["<b>%s</b>" % e(so or d.get("ma_don") or d.get("name")), "Vận đơn %s" % e(d.get("name")), e(d.get("trang_thai"))], 56),
		("Ngày giao", "Delivery date", ["<b>%s</b>" % e(ngay_vn(d.get("ngay_giao"))), "<b>%s</b>" % e(gio) if gio and not dc else ""], 40),
		("Nhân viên giao hàng", "Delivered by", ["<b>%s</b>" % e(giao) if giao else "chưa phân công", giao_them], None), ("Mở trên app", "Scan", [qr], 24) if qr else None])
	ra = []
	if dc:
		ra.append(mg.ben([("Kho xuất, nơi lấy hàng", "", [("Kho", "", d.get("ten_kho_xuat") or d.get("kho_xuat")), ("Địa chỉ", "", d.get("dia_chi_lay")), ("Người giao", "", " · ".join(x for x in (d.get("nguoi_giao"), d.get("sdt_giao")) if x) or THIEU)]),
			("Kho nhận, nơi giao hàng", "", [("Kho", "", d.get("ten_kho_nhan") or d.get("kho_nhan")), ("Địa chỉ", "", d.get("dia_chi")), ("Người nhận", "", " · ".join(x for x in (d.get("nguoi_nhan"), d.get("sdt_nhan")) if x) or THIEU)])]))
		bq = d.get("bao_quan") if d.get("bao_quan") and d.get("bao_quan") != "Thường" else ""
		o = [("Số kiện", "Parcels", ["<b>%s kiện</b>" % e(d["so_kien"]) if d.get("so_kien") else "chưa đếm"], 40),
			("Bảo quản", "Storage", ["<b>%s</b>" % ("HÀNG ĐÔNG" if bq == "Đông" else "HÀNG MÁT"), "tối đa %s phút ngoài lạnh" % e(d["phut_ngoai_lanh"]) if d.get("phut_ngoai_lanh") else ""], None) if bq else ("Bảo quản", "Storage", ["Thường"], None),
			("Mã vạch phiếu", "Barcode", [d["ma_vach"]], 78) if d.get("ma_vach") else None]
		ra.append(mg.cot_tin(o))
	else:
		ra.append('<div class="g-ben" style="border-top:.9mm solid #101214;padding-top:2mm"><div class="g-the" style="font-size:14pt">%s</div></div>' % (e(d.get("dia_chi")) or THIEU))
		khac = d.get("nguoi_nhan") or ""
		ra.append(mg.cot_tin([("Người nhận", "Recipient", _nguoi(khac, d.get("sdt_nhan"), "như người đặt"), 60), ("Người đặt", "Ordered by", _nguoi(d.get("khach"), d.get("sdt")), 60),
			("Phường, xã", "Ward", ["<b>%s</b>" % e(d["phuong"]) if d.get("phuong") else "chưa rõ"], None)]))
		phu = [("Kênh giao", " · ".join(str(x) for x in (d.get("kenh"), d.get("booking_id")) if x)), ("Dự kiến đến", " · ".join(x for x in (str(d.get("gio_du_kien") or ""), "%s km" % d["km_chang"] if d.get("km_chang") else "") if x)), ("Hoá đơn", d.get("hoa_don")), ("Lập bởi", d.get("nguoi_tao"))]
		ra.append('<div class="g-doan g-tt">%s</div>' % "".join("<span>%s: <b>%s</b></span>" % (a, e(b)) for a, b in phu if b))
		the = [x for x, co in (("Gọi trước khi giao", d.get("goi_truoc")), ("Chụp ảnh gửi trước khi giao", d.get("chup_truoc"))) if co]
		for x in str(d.get("the_don") or "").split(", "):
			if x.strip() and x.strip() not in the:
				the.append(x.strip())
		if the:
			ra.append('<div class="g-doan"><b>Lưu ý khi giao.</b> %s</div>' % " ".join('<b style="border:.4mm solid #101214;padding:.4mm 2mm;margin-right:1.5mm;white-space:nowrap">%s</b>' % e(x) for x in the))
	if d.get("mon"):
		sl = lambda q: mg.tien(q, 3) if q is not None else ""
		ra.append(mg.bang((("#", "", 9, ""), ("Sản phẩm", "Item", None, ""), ("Số lượng", "Qty", 24, "p"), ("Đơn vị, nhận đủ", "Unit, received", 40, "p") if dc else ("Thành tiền", "Amount", 36, "p")),
			[["%02d" % i, "<b>%s</b>%s%s" % (e(m.get("item_name") or m.get("item_code")), " <i>%s</i>" % e(m["item_code"]) if m.get("item_code") else "",
				'<div class="g-nho">%s</div>' % e(m["ghi_chu"]) if m.get("ghi_chu") and not dc else ""), "<b>%s</b>" % sl(m.get("qty")),
				e(m.get("ghi_chu")) + O_TICK if dc else mg.tien(m["amount"]) + " đ" if _so(m.get("amount")) else "-"] for i, m in enumerate(d["mon"], 1)]))
	cuoi = mg.doan("Ghi chú giao hàng", mg.xuong_dong(d.get("ghi_chu_in"))) + mg.doan("Ghi chú nội bộ", mg.xuong_dong(d.get("ghi_chu")))
	if not dc:
		thu = _so(d.get("tien_thu_ho"))
		cuoi += mg.tong("Tiền thu hộ", "Cash on delivery", mg.tien(thu) + " đ" if thu else "Không thu", co=30) + '<div class="g-nho" style="margin-top:1.5mm">%s</div>' % DAN_BANH
	gio_ky = "Giờ ....... : ......." if dc else ""
	cuoi += mg.ky([{"nhan": "Người giao", "en": "Delivered by", "ten": "", "luc": gio_ky}, {"nhan": "Người nhận", "en": "Received by", "ten": "", "luc": gio_ky}]) + mg.chan(d.get("name") or "")
	return mg.to_giay(("phiếu giao hàng", "nội bộ") if dc else ("phiếu", "giao hàng"), (30, 30), tin, "".join(ra), cuoi, ban_in, logo, gon=True, css=dau)
