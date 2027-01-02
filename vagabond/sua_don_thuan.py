"""v780 Sửa đơn đã lên từ Chat tư vấn khách (anh Việt chọn 1A, 10/12/2026). Phần THUẦN.

Sales bấm Sửa đơn trên bảng xem lại đơn: thẻ Tạo đơn mở với dữ liệu của đúng đơn đó,
bấm Cập nhật đơn thì sửa thẳng đơn gốc, giữ nguyên mã:
  - đơn lên ERP (phiếu đặt mã VGB, CHT cũ): đổi dòng phiếu đặt bằng cửa Update Items của ERPNext;
  - đơn lên Pancake: sửa đơn Pancake cùng mã, có công tắc riêng (mặc định tắt) vì đổi món qua
    API Pancake cần thử trên một đơn thử trước khi dùng thật.
Tổng tăng thì Gửi QR phần còn thiếu; tổng giảm mà khách đã trả nhiều hơn thì ghi khách trả dư
để kế toán hoàn. Đơn đã huỷ, đã có vận đơn (đã gọi xe), đã giao, đã xuất hoá đơn, đã vào sản xuất
thì khoá.

Không chạm Frappe: mọi phép ở đây kiểm bằng ca kiểm khung (thu_sua_don_780).
"""

LECH = 1  # đồng: lệch làm tròn giữa tổng đơn và tiền đã trả

# Trạng thái đơn Pancake còn sửa được: 0 Mới, 1 Đã xác nhận. Từ Đã gửi hàng trở đi thì khoá.
PANCAKE_SUA_DUOC = (0, 1)

# Ô không đổi được khi sửa đơn: cách trả quyết định đường tiền (mã QR, link thẻ, tiền mặt) đã
# gửi cho khách; đơn trong sổ đơn ERP đổi cách trả bằng don_erp.doi_cach, đơn khác thì huỷ, lên đơn mới.
O_GIU = ("thanh_toan", "don_web", "tang_ma", "tang_them")

TRAN_LICH_SU = 20


def _so(x):
	try:
		return int(round(float(x or 0)))
	except (TypeError, ValueError):
		return 0


def nguon(d):
	"""Nguồn của đơn GỐC, không theo công tắc lên đơn hiện tại: có phiếu đặt là ERP."""
	return "ERP" if (d or {}).get("phieu_dat") else "Pancake"


def ly_do_khoa(nguon_don, tt):
	"""Câu vì sao đơn không sửa được, rỗng là sửa được. tt: {
	trang_thai (dòng đơn), huy, don_web, van_don (trạng thái vận đơn còn sống hay ""),
	pancake_tt (mã trạng thái đơn Pancake đọc về, None khi chưa đọc), per_delivered, per_billed,
	so_status, co_san_xuat}."""
	tt = tt or {}
	if tt.get("trang_thai") != "Đã lên đơn":
		return "Đơn chưa lên xong, chưa sửa được. Mở thẻ Tạo đơn để kiểm."
	if tt.get("huy"):
		return "Đơn đã huỷ, không sửa được. Cần thì lên đơn mới."
	if tt.get("don_web"):
		return "Đơn khách tự gửi qua form web: sửa trên màn đơn web, không sửa ở đây."
	if tt.get("van_don"):
		return "Đơn đã có vận đơn (%s). Huỷ vận đơn trước rồi mới sửa đơn." % tt["van_don"]
	if nguon_don == "ERP":
		if str(tt.get("so_status") or "") in ("Closed", "Completed", "Cancelled"):
			return "Phiếu đặt đã đóng, không sửa được."
		if float(tt.get("per_delivered") or 0) > 0:
			return "Đơn đã xuất kho giao một phần, không sửa được."
		if float(tt.get("per_billed") or 0) > 0:
			return "Đơn đã xuất hoá đơn, không sửa được. Báo kế toán nếu cần điều chỉnh."
		if tt.get("co_san_xuat"):
			return "Đơn đã có lệnh sản xuất, không sửa được. Báo bếp trước khi đổi món."
		return ""
	ma = tt.get("pancake_tt")
	if ma is None:
		return "Chưa đọc được đơn trong sổ đơn. Chờ một phút rồi bấm lại."
	try:
		ma = int(ma)
	except (TypeError, ValueError):
		return "Chưa đọc được trạng thái đơn trong sổ đơn. Chờ một phút rồi bấm lại."
	if ma not in PANCAKE_SUA_DUOC:
		return "Đơn trong sổ đơn đã qua bước xác nhận (đang gửi, đã giao hay đã huỷ), không sửa ở đây."
	return ""


def doi_khong_duoc(p_cu, p_moi, nguon_don, tam=0, so_erp=True):
	"""Các thay đổi không cho phép khi sửa đơn. Trả danh sách câu (rỗng là được). Đơn Tạm lưu được khi chưa chọn cách trả,
	chưa điền lý do tặng, nên lúc sửa phải điền tiếp được, không thì đơn kẹt ở Tạm (Codex #1347)."""
	p_cu, p_moi = p_cu or {}, p_moi or {}
	ra = []
	tt_cu, tt_moi = str(p_cu.get("thanh_toan") or ""), str(p_moi.get("thanh_toan") or "")
	if tam and not tt_cu:
		if tt_moi == "hang_tang" and not so_erp:
			ra.append("Hàng tặng chỉ dùng cho đơn nằm trong ERP. Chọn cách trả khác.")
	elif tt_cu != tt_moi:
		ra.append("Không đổi cách trả ở thẻ Sửa đơn. Đổi ở màn Đơn hàng Madeleine, mở đơn, mục Thanh toán." if so_erp else "Không đổi cách thanh toán khi sửa đơn. Cần đổi thì huỷ đơn rồi lên đơn mới.")
	if not tam and tt_cu == tt_moi == "hang_tang" and _ly_do_tang(p_cu) != _ly_do_tang(p_moi):
		ra.append("Đơn tặng đã xác nhận thì đổi lý do tặng ở Doanh số, không đổi khi sửa đơn.")
	if nguon_don == "ERP" and _so(p_cu.get("giam")) + _giam_combo(p_cu) != _so(p_moi.get("giam")) + _giam_combo(p_moi):
		# Update Items của ERPNext không đổi chiết khấu trên tổng của phiếu đặt đã ghi sổ.
		ra.append("Đơn ERP không đổi giảm giá khi sửa. Cần đổi thì huỷ đơn rồi lên đơn mới.")
	return ra


def giu_gia_cu(mon_moi, mon_cu):
	"""Món đã có trong đơn giữ giá lúc lên đơn (bảng giá đổi sau đó không đổi giá đơn cũ);
	món mới thêm lấy giá hiện hành đã gắn ở máy chủ."""
	gia = {}
	for m in mon_cu or []:
		if isinstance(m, dict) and m.get("ma") and m.get("gia") is not None and m["ma"] not in gia:
			gia[m["ma"]] = _so(m["gia"])
	ra = []
	for m in mon_moi or []:
		if not isinstance(m, dict):
			continue
		x = dict(m)
		if x.get("ma") in gia:
			x["gia"] = gia[x["ma"]]
		ra.append(x)
	return ra


def goi_qr_ngay(c, thanh_toan, nguon_don):
	"""Sau khi cập nhật có mời Sales gửi mã QR ngay không: chỉ chuyển khoản; đơn ERP khi còn
	thiếu (mã ERP tính theo phần còn lại của phiếu đặt); đơn Pancake chỉ khi khách chưa trả gì."""
	if thanh_toan != "chuyen_khoan":
		return False
	if c.get("loai") == "chua_tra":
		return True
	return c.get("loai") == "thu_them" and nguon_don == "ERP"


def chenh_lech(tong_moi, da_tra):
	"""Tiền sau khi sửa: {loai, so}. loai: thu_them (khách còn phải trả so), tra_du (khách đã trả
	dư so, kế toán hoàn), du (đủ), chua_tra (chưa trả đồng nào)."""
	tong_moi, da_tra = _so(tong_moi), _so(da_tra)
	if da_tra <= 0:
		return {"loai": "chua_tra", "so": tong_moi}
	if da_tra > tong_moi + LECH:
		return {"loai": "tra_du", "so": da_tra - tong_moi}
	if tong_moi > da_tra + LECH:
		return {"loai": "thu_them", "so": tong_moi - da_tra}
	return {"loai": "du", "so": 0}


def _vnd(x):
	return "{:,}".format(_so(x)).replace(",", ".") + " đ"


def cau_tien(c, thanh_toan, nguon_don="ERP"):
	"""Câu cho Sales sau khi cập nhật, theo chênh lệch tiền. Đơn Pancake khách đã trả một phần:
	mã QR do Pancake tính theo tiền Pancake ghi đã trả (có thể chưa biết khoản khách chuyển),
	nên không gửi QR tự động, Sales kiểm trong sổ đơn trước."""
	loai, so = c.get("loai"), c.get("so")
	if thanh_toan == "hang_tang" and loai in ("thu_them", "chua_tra"):
		return "Đơn hàng tặng, không thu tiền khách."
	if loai == "tra_du":
		return "Khách đã trả dư %s. Đã ghi để kế toán hoàn tiền cho khách." % _vnd(so)
	if loai == "thu_them":
		if thanh_toan == "tien_mat":
			return "Khách trả thêm %s khi nhận bánh." % _vnd(so)
		if nguon_don != "ERP":
			return "Khách còn phải trả thêm %s. Kiểm tiền đã trả trong sổ đơn rồi mới gửi mã phần còn thiếu." % _vnd(so)
		return "Khách còn phải trả thêm %s. Bấm Gửi QR để gửi khách mã phần còn thiếu." % _vnd(so)
	if loai == "du":
		return "Khách đã trả đủ theo tổng mới."
	if thanh_toan == "tien_mat":
		return "Khách trả %s khi nhận bánh." % _vnd(so)
	return "Khách chưa trả. Bấm Gửi QR để gửi khách mã theo tổng mới."


def _ly_do_tang(p):
	"""Câu lý do tặng của đơn, chưa đủ thì ghép phần đã chọn, đã gõ. Rỗng khi đơn không phải hàng tặng."""
	from vagabond import hang_tang, hang_tang_don

	if (p or {}).get("thanh_toan") != "hang_tang":
		return ""
	du = hang_tang_don.cau_ly_do(p.get("tang_ma"), p.get("tang_them"))
	nhan = (hang_tang.ly_do_theo_ma(p.get("tang_ma")) or {}).get("nhan")
	return du or ": ".join(x for x in (nhan, str(p.get("tang_them") or "").strip()) if x)


def _giam_combo(p):
	from vagabond import combo_don

	return combo_don.giam_cua(p)


def _ten_cach_tra(ma):
	from vagabond import hop_thu_thuan

	return {x[0]: x[1] for x in hop_thu_thuan.THANH_TOAN}.get(str(ma or ""), "")


def _ten_mon(m):
	return str(m.get("ten") or m.get("ma") or "")


def thay_doi(p_cu, p_moi, ten_cua_hang=None, ten_sales=None):
	"""Các dòng thay đổi giữa đơn cũ và đơn sửa, để Sales xem trước khi bấm Cập nhật đơn và
	ghi một dòng nội bộ. Không hiện mã nội bộ."""
	p_cu, p_moi = p_cu or {}, p_moi or {}
	ten_cua_hang = ten_cua_hang or {}
	ten_sales = ten_sales or {}
	ra = []
	sl_cu, sl_moi, ten = {}, {}, {}
	for ds, sl in ((p_cu.get("mon"), sl_cu), (p_moi.get("mon"), sl_moi)):
		for m in ds or []:
			if isinstance(m, dict) and m.get("ma"):
				sl[m["ma"]] = sl.get(m["ma"], 0) + _so(m.get("sl"))
				ten.setdefault(m["ma"], _ten_mon(m))
	for ma in list(sl_cu) + [x for x in sl_moi if x not in sl_cu]:
		a, b = sl_cu.get(ma, 0), sl_moi.get(ma, 0)
		if a == b:
			continue
		if not a:
			ra.append("Thêm %s x%d" % (ten[ma], b))
		elif not b:
			ra.append("Bỏ %s (x%d)" % (ten[ma], a))
		else:
			ra.append("%s: %d thành %d" % (ten[ma], a, b))

	def doi(nhan, a, b):
		a, b = str(a or "").strip(), str(b or "").strip()
		if a != b:
			ra.append("%s: %s thành %s" % (nhan, a or "trống", b or "trống"))

	doi("Ngày nhận", str(p_cu.get("ngay") or "")[:10], str(p_moi.get("ngay") or "")[:10])
	doi("Khung giờ", p_cu.get("khung_gio"), p_moi.get("khung_gio"))
	tq_cu, tq_moi = bool(p_cu.get("tai_quay")), bool(p_moi.get("tai_quay"))
	if tq_cu != tq_moi:
		ra.append("Cách nhận: %s thành %s" % ("Nhận tại quầy" if tq_cu else "Giao tận nơi", "Nhận tại quầy" if tq_moi else "Giao tận nơi"))
	ch = lambda x: ten_cua_hang.get(str(x or "").strip().upper(), str(x or ""))  # noqa: E731
	doi("Cửa hàng", ch(p_cu.get("cua_hang")), ch(p_moi.get("cua_hang")))
	if not tq_moi:
		doi("Địa chỉ giao", "" if tq_cu else p_cu.get("dia_chi"), p_moi.get("dia_chi"))
	nhan = lambda p: "" if p.get("nguoi_nhan_la_nguoi_dat") else " ".join(  # noqa: E731
		x for x in (str(p.get("ten_nhan") or "").strip(), str(p.get("sdt_nhan") or "").strip()) if x)
	doi("Người nhận", nhan(p_cu) or "người đặt", nhan(p_moi) or "người đặt")
	doi("Tên người đặt", p_cu.get("ten"), p_moi.get("ten"))
	doi("Số điện thoại", p_cu.get("sdt"), p_moi.get("sdt"))
	phi = lambda p: 0 if p.get("tai_quay") or p.get("mien_phi") else _so(p.get("phi_giao"))  # noqa: E731
	if phi(p_cu) != phi(p_moi):
		ra.append("Phí giao: %s thành %s" % (_vnd(phi(p_cu)), _vnd(phi(p_moi))))
	if _so(p_cu.get("giam")) != _so(p_moi.get("giam")):
		ra.append("Giảm giá: %s thành %s" % (_vnd(p_cu.get("giam")), _vnd(p_moi.get("giam"))))
	if _giam_combo(p_cu) != _giam_combo(p_moi):
		ra.append("Giảm theo combo: %s thành %s" % (_vnd(_giam_combo(p_cu)), _vnd(_giam_combo(p_moi))))
	doi("Lý do giảm", p_cu.get("ly_do_giam"), p_moi.get("ly_do_giam"))
	doi("Cách trả", _ten_cach_tra(p_cu.get("thanh_toan")), _ten_cach_tra(p_moi.get("thanh_toan")))
	doi("Lý do tặng", _ly_do_tang(p_cu), _ly_do_tang(p_moi))
	doi("Lời chúc", p_cu.get("loi_chuc"), p_moi.get("loi_chuc"))
	doi("Ghi chú", p_cu.get("ghi_chu"), p_moi.get("ghi_chu"))
	# Codex #722: mọi ô còn mở trên thẻ sửa đều phải được nhận là thay đổi, không thì bấm
	# Cập nhật đơn bị báo "không có gì thay đổi" và bỏ mất chữ Sales vừa sửa.
	if not tq_moi:
		doi("Phường", "" if tq_cu else p_cu.get("phuong"), p_moi.get("phuong"))
	doi("Sales chốt đơn", ten_sales.get(p_cu.get("sales"), p_cu.get("sales")), ten_sales.get(p_moi.get("sales"), p_moi.get("sales")))
	the_cu = ", ".join(str(x) for x in p_cu.get("the") or [])
	the_moi = ", ".join(str(x) for x in p_moi.get("the") or [])
	doi("Thẻ đơn", the_cu, the_moi)
	vat_cu, vat_moi = bool(p_cu.get("vat")), bool(p_moi.get("vat"))
	if vat_cu != vat_moi:
		ra.append("Xuất hoá đơn VAT: %s thành %s" % ("có" if vat_cu else "không", "có" if vat_moi else "không"))
	if vat_moi:
		doi("Mã số thuế", p_cu.get("mst") if vat_cu else "", p_moi.get("mst"))
		doi("Tên công ty", p_cu.get("ten_cty") if vat_cu else "", p_moi.get("ten_cty"))
		doi("Địa chỉ công ty", p_cu.get("dia_chi_cty") if vat_cu else "", p_moi.get("dia_chi_cty"))
		doi("Email nhận hoá đơn", p_cu.get("email_hd") if vat_cu else "", p_moi.get("email_hd"))
	return ra


def ghi_lich_su(p_moi, p_cu, luc, boi, tong_cu, tong_moi):
	"""Lịch sử sửa nằm trong dữ liệu đơn (tối đa 20 lần gần nhất). Trả p_moi đã gắn."""
	ls = [x for x in (p_cu or {}).get("sua") or [] if isinstance(x, dict)]
	ls.append({"luc": str(luc), "boi": str(boi or ""), "tong_cu": _so(tong_cu), "tong_moi": _so(tong_moi)})
	p = dict(p_moi or {})
	p["sua"] = ls[-TRAN_LICH_SU:]
	return p


def dong_cap_nhat(dong_moi, dong_cu):
	"""Dòng gửi cửa Update Items của ERPNext: mỗi dòng mới ghép vào một dòng cũ cùng mã món
	(giữ docname để ERPNext sửa tại chỗ), dòng cũ không còn thì ERPNext xoá, dòng mới thêm.
	dong_moi: [{item_code, qty, rate, delivery_date}] (don_chat_erp.dong_phieu_dat);
	dong_cu: [{name, item_code}] theo thứ tự trên phiếu."""
	con = [dict(x) for x in dong_cu or []]
	ra = []
	for x in dong_moi or []:
		y = {"item_code": x["item_code"], "qty": x["qty"], "rate": x["rate"], "delivery_date": x.get("delivery_date"),
			"conversion_factor": 1}
		for i, c in enumerate(con):
			if c.get("item_code") == x["item_code"]:
				y["docname"] = c["name"]
				con.pop(i)
				break
		ra.append(y)
	return ra


def da_tra_pancake(ds_yeu_cau, ds_khop):
	"""Tiền khách đã trả cho đơn Pancake: cộng số tiền các mã QR đã thanh toán, và mã chưa báo
	mà dòng sao kê đã khớp. ds_yeu_cau: [{name, so_tien, tinh_trang}]; ds_khop: tên yêu cầu đã khớp."""
	khop = set(ds_khop or [])
	return sum(_so(y.get("so_tien")) for y in ds_yeu_cau or []
		if y.get("tinh_trang") == "Da thanh toan" or y.get("name") in khop)


def than_sua_pancake(body):
	"""Thân PUT sửa đơn Pancake từ thân tạo đơn (hop_thu_thuan.than_don_pancake): bỏ trạng thái
	(không đưa đơn đã xác nhận về Mới) và mã cửa hàng (nằm trên đường dẫn)."""
	return {k: v for k, v in (body or {}).items() if k not in ("status", "shop_id")}


def khop_pancake(don, hang):
	"""Đơn Pancake đọc lại sau khi sửa có đúng món và số lượng đã gửi không. don: data đơn đọc về
	(None khi không đọc được); hang: [{variation_id, quantity}]. Gộp theo món, không theo thứ tự.
	v1161: dòng quà máy tự thêm (qua_cho) không nằm trong món Sales gửi, không so (Codex #1156)."""
	if not isinstance(don, dict):
		return False
	don = dict(don, items=[x for x in don.get("items") or [] if not (isinstance(x, dict) and x.get("qua_cho"))])

	def gop(ds, ma, sl):
		ra = {}
		for x in ds or []:
			if not isinstance(x, dict):
				continue
			v = str(x.get(ma) or "")
			if v:
				ra[v] = ra.get(v, 0) + _so(x.get(sl))
		return {k: v for k, v in ra.items() if v}

	doc_ve = gop(don.get("items"), "variation_id", "quantity")
	if not doc_ve:
		doc_ve = {}
		for x in don.get("items") or []:
			if isinstance(x, dict):
				v = str((x.get("variation_info") or {}).get("id") or x.get("variation_id") or "")
				if v:
					doc_ve[v] = doc_ve.get(v, 0) + _so(x.get("quantity"))
		doc_ve = {k: v for k, v in doc_ve.items() if v}
	return bool(doc_ve) and doc_ve == gop(hang, "variation_id", "quantity")


def _chu_so(x):
	return "".join(c for c in str(x or "") if c.isdigit())


def _chu(x):
	return " ".join(str(x or "").split())


# Ô bắt buộc phải đọc về đúng (Codex #722: đơn cũ đọc về vẫn khớp món nên PUT hỏng vẫn báo được).
O_PANCAKE_BAT_BUOC = ("note", "shipping_fee", "shipping_address.address")
O_PANCAKE_SO_NEU_CO = ("bill_full_name", "bill_phone_number", "shipping_address.full_name", "shipping_address.phone_number",
	"note_print", "received_at_shop", "is_free_shipping", "total_discount")


def _lay(d, khoa):
	for k in khoa.split("."):
		if not isinstance(d, dict) or k not in d:
			return None, False
		d = d[k]
	return d, True


def _bang(khoa, a, b):
	if khoa in ("bill_phone_number", "shipping_address.phone_number"):
		return _chu_so(a)[-9:] == _chu_so(b)[-9:]
	if khoa in ("shipping_fee", "total_discount"):
		return _so(a) == _so(b)
	if khoa in ("received_at_shop", "is_free_shipping"):
		return bool(a) == bool(b)
	return _chu(a) == _chu(b)


def lech_pancake(ma_http, don, body, hang):
	"""Các ô của bản sửa mà đơn Pancake đọc lại KHÔNG mang (rỗng là Pancake đã nhận đủ).
	Pancake trả mã lỗi thì coi là chưa nhận, kể cả khi đơn đọc về trùng (đơn cũ trùng món).
	Ô bắt buộc phải có và đúng; ô khác so khi Pancake có trả ô đó."""
	if not (200 <= int(ma_http or 0) < 300):
		return ["Sổ đơn trả mã %s" % (ma_http or "mạng")]
	if not isinstance(don, dict):
		return ["không đọc lại được đơn"]
	ra = [] if khop_pancake(don, hang) else ["món, số lượng"]
	for k in O_PANCAKE_BAT_BUOC + O_PANCAKE_SO_NEU_CO:
		gui, co_gui = _lay(body, k)
		if not co_gui:
			continue
		ve, co_ve = _lay(don, k)
		if not co_ve:
			if k in O_PANCAKE_BAT_BUOC:
				ra.append(k)
			continue
		if not _bang(k, gui, ve):
			ra.append(k)
	return ra
