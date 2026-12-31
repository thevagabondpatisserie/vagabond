"""Hai phiếu gửi khách theo khuôn chung `mau_giay` (v1315): đề nghị thanh toán công nợ và thanh toán hợp đồng.

THUẦN: `cong_no._phieu_html` và `thu_hop_dong._phieu_html` đọc hệ rồi gọi vào đây. Khách nhận bản điện tử nên có khối xanh."""

from vagabond import mau_giay as mg

THIEU = "..............."


def _so(v):
	return float(v or 0)


def cach_tra(ck, the=None):
	"""Khối cách thanh toán. ck: {ngan_hang, stk, ten, noi_dung, tien, anh, loi}; the: {anh, link} khi thu thẻ qua OnePay."""
	o = mg.o_tra("Chuyển khoản", ck.get("anh"), [("Ngân hàng", ck.get("ngan_hang") or THIEU), ("Số tài khoản", ck.get("stk") or THIEU), ("Tên tài khoản", ck.get("ten") or THIEU),
		("Số tiền", mg.tien(ck.get("tien")) + " đ"), ("Nội dung", ck.get("noi_dung"))],
		"" if ck.get("anh") else mg.e("%s Vui lòng chuyển tay theo thông tin trên." % (ck.get("loi") or "Chưa có mã QR.")))
	if not the:
		return mg.cach_tra([o])
	return mg.cach_tra([o, mg.o_tra("Hoặc thẻ qua OnePay", the.get("anh"), [("Nhận thẻ", "Visa, Mastercard, JCB, Amex, ATM nội địa"), ("Số tiền", mg.tien(ck.get("tien")) + " đ")],
		'Quét bằng camera điện thoại, hoặc mở: <span style="word-break:break-all">%s</span>' % mg.e(the.get("link")))])


def _cuoi(cong, nhan_tong, en_tong, tien, bang_chu, ck, the, loi_nhan, ghi_chu, nguoi_lap, so):
	return (mg.cong(cong) + mg.tong(nhan_tong, en_tong, tien) + mg.bang_chu(bang_chu(tien)) + cach_tra(ck, the)
		+ '<div class="g-nho" style="margin-top:2mm">%s</div>' % mg.e(loi_nhan) + mg.doan("Ghi chú", mg.e(str(ghi_chu or "").strip()))
		+ mg.ky([{"nhan": "Đại diện bên mua", "en": "Customer", "ten": ""}, {"nhan": "The Vagabond Pâtisserie", "en": "Issued by", "ten": nguoi_lap}]) + mg.chan(so, ""))


def _cao_cuoi(cong, ghi_chu, the=None):
	return (143 if the else 125) + 6 * len(cong) + (5 * mg.so_dong(ghi_chu, 180) + 3 if str(ghi_chu or "").strip() else 0)


def cong_no(d, ck, the, ngay_vn, bang_chu, nguoi_lap="", logo="", ban_in=False):
	"""Phiếu đề nghị thanh toán gửi khách sỉ. d: như `cong_no.xem_phieu`."""
	e = mg.e
	cac_khach = d.get("cac_khach") or []
	ten = {x["khach"]: x["ten"] for x in cac_khach}
	nhieu = len(cac_khach) > 1
	hang, cao = [], 0
	for i, x in enumerate(d.get("dong") or [], 1):
		cua = (ten.get(x.get("khach")) or x.get("khach") or "") if nhieu else ""
		hang.append((["%02d" % i, e(ngay_vn(x.get("ngay")) or "-"), "<b>%s</b>" % e(x.get("hoa_don") or "-"), e(x.get("so_gtgt") or "-"), mg.tien(x.get("so_tien"))], e(cua)))
		cao += mg.cao_hang([(x.get("hoa_don"), 60, 10.5)], cua)
	bang = mg.bang((("#", "", 9, ""), ("Ngày hoá đơn", "Invoice date", 32, "k"), ("Số hoá đơn", "Invoice no.", None, ""), ("Số hoá đơn GTGT", "VAT invoice no.", 40, ""), ("Số tiền", "Amount", 36, "p")), hang)
	khach = d.get("ten_khach") or d.get("khach") or ""
	gui = ["<b>%s</b>" % e(khach)]
	if (d.get("khach") or "") != (d.get("ten_khach") or "") and d.get("khach"):
		gui.append("Mã khách hàng: %s" % e(d["khach"]))
	if nhieu:
		gui += ["Gồm hoá đơn của:"] + ["%s (%s hoá đơn)" % (e(x["ten"]), x["so_hd"]) for x in cac_khach]
	so = d.get("ma_phieu") or ""
	tin = mg.cot_tin([("Số", "No.", ["<b>%s</b>" % e(so), e(ngay_vn(d.get("ngay_tao")))], 54), ("Kính gửi", "To", gui, None),
		("Hạn thanh toán", "Due date", ["<b>%s</b>" % e(ngay_vn(d.get("han_qr")) or THIEU), "%d hoá đơn" % len(d.get("dong") or [])], 44)])
	tong, thu = _so(d.get("tong_tien")), _so(d.get("sepay"))
	con = max(0.0, tong - thu)
	cong = [("Tổng cộng", "Total", mg.tien(tong)), ("Đã nhận", "Received", "-" + mg.tien(thu))] if thu > 0 else []
	cuoi = _cuoi(cong, "Còn phải thanh toán" if thu > 0 else "Tổng cộng", "Balance due" if thu > 0 else "Total", con if thu > 0 else tong, bang_chu, ck, the,
		"Quý khách vui lòng ghi đúng nội dung chuyển khoản để The Vagabond đối soát công nợ." if not the else "Quý khách chọn một trong hai cách. Quý khách cũng có thể trả tiền mặt tại 9 Trần Cao Vân.", d.get("ghi_chu"), nguoi_lap, so)
	cot = sum(mg.so_dong(c.replace("<b>", "").replace("</b>", ""), 76, 11) for c in gui)
	return mg.to_giay(("phiếu đề nghị", "thanh toán"), (60, 32), tin, bang, cuoi, ban_in, logo, (14 + max(3, cot) * 4.9 + 15 + cao, _cao_cuoi(cong, d.get("ghi_chu"), the)))


def hop_dong(d, ck, ngay_vn, bang_chu, nguoi_lap="", logo="", ban_in=False):
	"""Phiếu thanh toán hợp đồng theo đợt. d: như `thu_hop_dong.xem_phieu`."""
	e = mg.e
	hang, cao = [], 0
	for x in d.get("dot") or []:
		dang = x.get("tinh_trang") == "Đang thu"
		dam = (lambda c: "<b>%s</b>" % c) if dang else (lambda c: c)
		hang.append([e(x.get("stt")), dam(e(x.get("noi_dung"))), e(x.get("ty_le")), dam(e(x.get("tinh_trang"))), mg.tien(x.get("so_tien"))])
		cao += mg.cao_hang([(x.get("noi_dung"), 72, 10.5)])
	bang = mg.bang((("Đợt", "No.", 12, ""), ("Nội dung", "Description", None, ""), ("Tỷ lệ", "Share", 18, "k"), ("Tình trạng", "Status", 32, "k"), ("Số tiền", "Amount", 36, "p")), hang)
	gui = ["<b>%s</b>" % e(d.get("ten_khach"))] + ["%s: %s" % (a, e(d[k])) for a, k in (("Mã số thuế", "ma_so_thue"), ("Người liên hệ", "nguoi_lien_he")) if d.get(k)]
	hd = ["<b>%s</b>" % e(d.get("so_hop_dong")), e(d.get("ten_hop_dong"))]
	so = d.get("ma_phieu") or d.get("name") or ""
	tin = mg.cot_tin([("Số", "No.", ["<b>%s</b>" % e(so), e(ngay_vn(d.get("ngay_tao")))], 46), ("Kính gửi", "To", gui, None), ("Theo hợp đồng", "Contract", hd, 50),
		("Hạn thanh toán", "Due date", ["<b>%s</b>" % e(ngay_vn(d.get("han_tt")) or THIEU)], 36)])
	tien, thu = _so(d.get("so_tien")), _so(d.get("da_thu"))
	con = max(0.0, tien - thu)
	cong = [("Giá trị hợp đồng", "Contract value", mg.tien(d.get("gia_tri_hd")))]
	if thu > 0:
		cong += [("Phải thanh toán lần này", "Due this time", mg.tien(tien)), ("Đã nhận", "Received", "-" + mg.tien(thu))]
	cuoi = _cuoi(cong, "Còn phải thanh toán" if thu > 0 else "Thanh toán lần này", "Balance due" if thu > 0 else "Due this time", con, bang_chu, ck, None,
		"Quý khách vui lòng giữ nguyên nội dung chuyển khoản. Khi nhận được tiền, The Vagabond xuất hoá đơn giá trị gia tăng và gửi qua email trong 24 giờ làm việc.",
		d.get("ghi_chu"), nguoi_lap, so)
	cot = max(sum(mg.so_dong(c.replace("<b>", "").replace("</b>", ""), r, 11) for c in ds if c) for ds, r in ((gui, 44), (hd, 47)))
	return mg.to_giay(("phiếu thanh toán", "hợp đồng"), (47, 30), tin, bang, cuoi, ban_in, logo, (14 + max(3, cot) * 4.9 + 15 + cao, _cao_cuoi(cong, d.get("ghi_chu")) + 5))
