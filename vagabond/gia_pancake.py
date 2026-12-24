"""Doc gia mot dong hang tren don Pancake. THUAN, khong cham Frappe.

Vi sao tach ra mot tep rieng
----------------------------
Cong kiem truoc deploy (`kiem_diem_otp.py`) boc ma nguon cua tung ham roi
chay tran, khong co Frappe, khong co site. Phep tinh gia ma nam trong
`ban_hang.py` thi khong kiem duoc, vi tep do `import frappe` ngay dong dau.
Cung ly do da tach `khop_sao_ke.py` ra khoi `doi_soat_sepay.py` o v295.

Loi da xay ra that, don 91853 ngay 22/08/2026
---------------------------------------------
Pancake gui ve HAI truong di cung nhau tren moi dong hang:

    discount_each_product   con so giam
    is_discount_percent     con so do la PHAN TRAM hay la DONG

Tu truoc toi nay ma cua tiem chi doc con so, khong doc co. Don 91853 co
`discount_each_product = 5` kem `is_discount_percent = true`, y la giam 5
PHAN TRAM. May tru thang 5 DONG:

    dung : 2.200.000 - 5%  = 2.090.000
    sai  : 2.200.000 - 5đ  = 2.199.995

Khach chuyen dung 7.820.000, phieu ben minh ghi 8.229.970. Chenh 409.970.

Quet 2.623 don tu 01/07 den 24/08/2026 thi co 6 don dinh, trong do hai don
si banh trung thu chua dong bo ve (63 hop giam 10%, 39 hop giam 7%) - neu
khong sua truoc khi dong bo thi hai don do sai gan chin trieu.

Vi sao KHONG dung thang truong `discount` cua Pancake
----------------------------------------------------
Pancake co san truong `discount` la so tien giam moi don vi (110.000 cho
dong 2.200.000 giam 5%). Dung no thi ngan hon that. Nhung do la con so
Pancake TU TINH, minh khong biet no gom nhung gi: co tinh ca khuyen mai
cap don khong, co tru truoc thue khong. Doc hai truong goc roi tu tinh thi
minh biet chinh xac minh dang tinh gi. Con `discount` thi dung lam phep
DOI CHIEU o `lech_tong` ben duoi - hai duong tinh doc lap gap nhau moi tin.
"""


def _so(v):
	"""Doi ve so thuc. Doc khong ra thi tra 0, khong nem loi.

	Khong dung frappe.utils.flt: tep nay phai chay duoc khi khong co Frappe.
	"""
	try:
		return float(v)
	except (TypeError, ValueError):
		return 0.0


def la_phan_tram(dong):
	"""Dong hang nay dang giam theo phan tram hay theo so tien?

	Nhan ca dict lan doi tuong co thuoc tinh. Thieu co thi coi nhu KHONG
	phai phan tram, tuc giu nguyen cach hieu cu - mot don cu khong co truong
	nay khong duoc doi nghia sau lung.
	"""
	if isinstance(dong, dict):
		v = dong.get("is_discount_percent")
	else:
		v = getattr(dong, "is_discount_percent", None)
	if isinstance(v, str):
		return v.strip().lower() in ("1", "true", "yes", "t")
	return bool(v)


def giam_moi_don_vi(gia, giam, phan_tram=False):
	"""So tien giam cho MOT don vi hang.

	gia        gia niem yet mot don vi (retail_price)
	giam       con so Pancake gui (discount_each_product)
	phan_tram  con so do la phan tram hay la dong

	Chan hai dau:
	  - Giam am thi coi nhu khong giam. Mot con so am o day se lam gia
	    PHONG len, tuc ban dat hon gia niem yet ma khong ai thay.
	  - Giam qua gia thi cat bang gia. Gia am khong ton tai, va ERPNext se
	    nhan nguyen con so am do vao so cai.
	"""
	gia = _so(gia)
	giam = _so(giam)
	if giam <= 0:
		return 0.0
	if phan_tram:
		if giam > 100:
			giam = 100.0
		giam = gia * giam / 100.0
	if giam > gia:
		giam = gia
	return giam


def gia_mot_don_vi(gia, dong):
	"""Gia ban thuc te mot don vi, sau khi tru phan giam.

	dong la dict cua mot dong hang Pancake. Tra ve so khong am.
	"""
	return dong_gia(gia, dong)["gia_ban"]


def dong_gia(gia, dong):
	"""Bo ba so cua mot dong hang: gia goc, phan giam, gia ban.

	Vi sao can ca ba chu khong chi mot con gia ban
	----------------------------------------------
	Anh Viet 24/08/2026: *"dong bo nhu vay ve phan gia cua pancake thi no
	thieu ban chat, tuc la minh khong thay duoc don nay la don giam gia cho
	khach"*.

	Truoc day ma cua tiem tru thang phan giam vao gia ban roi mang mot con
	so duy nhat sang hoa don. To hoa don ghi 2.090.000 va khong noi gi them,
	nhin vao khong biet day la hop banh 2.200.000 duoc giam 5 phan tram, hay
	la mot hop banh khac gia 2.090.000. Mat han y nghia thuong mai cua don.

	Ba so tra ve o day:
	  gia_goc   gia niem yet mot don vi, dung de ghi vao cot Gia bang gia
	  giam_pt   phan tram giam, 0 khi khach giam theo so tien
	  giam_tien so tien giam MOT DON VI
	  gia_ban   gia goc tru phan giam, dung de ghi vao cot Gia ban

	Giu ca hai duong giam: Pancake cho phep giam theo phan tram hoac theo so
	tien, va hai kieu do phai hien ra khac nhau tren hoa don. Ghi "giam 5%"
	trong khi khach duoc giam 110.000 dong chan cung la ghi sai.
	"""
	gia = _so(gia)
	if isinstance(dong, dict):
		raw = dong.get("discount_each_product")
	else:
		raw = getattr(dong, "discount_each_product", 0)
	pt = la_phan_tram(dong)
	giam = giam_moi_don_vi(gia, raw, pt)
	con = gia - giam
	if con < 0:
		con = 0.0
	# Phan tram chi ghi khi Pancake THAT SU noi la phan tram. Tu suy nguoc
	# ra phan tram tu so tien la bia: giam 110.000 tren 2.200.000 co the la
	# "giam 5%" ma cung co the la "giam 110.000 dong", hai cach ghi khac
	# nhau tren to hoa don VAT.
	so_pt = 0.0
	if pt and gia > 0 and giam > 0:
		so_pt = _so(raw)
		if so_pt > 100:
			so_pt = 100.0
	return {
		"gia_goc": gia,
		"giam_pt": so_pt,
		"giam_tien": giam,
		"gia_ban": con,
		"co_giam": 1 if giam > 0 else 0,
	}


def phi_thu_khach(o):
	"""THUẦN: phí giao THU CỦA KHÁCH trên đơn Pancake. MỘT nguồn cho hoá đơn, mã QR và đối chiếu tổng.

	Đơn đánh dấu miễn phí giao mà Pancake còn để số ở shipping_fee thì tổng khách trả bên Pancake KHÔNG gồm
	số đó (v1007: hai đơn 23 và 24/12/2026 hoá đơn dư đúng bằng phí giao). Sổ đơn ERP tự cộng phí khi
	tính tổng (so_don_erp_thuan.tinh_tien) nên giữ nguyên."""
	o = o or {}
	if o.get("is_free_shipping") and not o.get("so_don_erp"):
		return 0.0
	return max(0.0, _so(o.get("shipping_fee")))


# Các ô tiền từng kênh trên đơn. `prepaid` là tổng đã trả, ĐÃ gồm các ô này: đo 587 đơn giao 20-27/12/2026,
# không đơn nào lệch với ô `cod` của Pancake.
O_KENH = ("cash", "transfer_money", "charged_by_onepay", "charged_by_card", "charged_by_momo", "charged_by_vnpay", "charged_by_qrpay")


def tong_khach_tra(o):
	"""THUẦN: tổng khách phải trả của đơn. Bằng 0 là giảm hết, không phải thiếu số."""
	v = o.get("total_price_after_sub_discount")
	return max(0.0, _so(o.get("total_price") if v is None or v == "" else v))


def da_tra(o):
	"""THUẦN: khách đã trả bao nhiêu theo đơn. Không cộng `prepaid` với ô kênh: cộng là trừ hai lần
	khoản cọc và nhân viên giao hàng thu thiếu khách (v1007)."""
	return max(_so(o.get("prepaid")), sum(max(0.0, _so(o.get(k))) for k in O_KENH))


def con_phai_thu(o, web=0):
	"""THUẦN: khách còn phải trả theo đơn. MỘT nguồn cho Vận đơn và thẻ Thu tại quầy.

	`web`: số khách đã trả online trên bản ghi đơn web. Lần ghi sang đơn có thể hỏng nên khách đã trả ít nhất
	bằng số này; không cộng với `prepaid` vì thường đã nằm trong đó."""
	web = max(0.0, _so(web))
	if o.get("so_don_erp"):
		con = max(0.0, _so(o.get("con_thu")))
		return min(con, max(0.0, tong_khach_tra(o) - web)) if web else con
	return max(0.0, tong_khach_tra(o) - max(da_tra(o), web))


def tra_kenh_khac(o):
	"""THUẦN: phần đã trả không nằm ở ô tiền mặt hay cà thẻ (chuyển khoản, ví, thẻ online chưa rõ kênh)."""
	return max(0.0, da_tra(o) - max(0.0, _so(o.get("cash"))) - max(0.0, _so(o.get("charged_by_card"))))


# Ma ket qua bao GIAO DICH THANH CONG trong payment_purchase_histories.
#
# Day la chot chan quan trong nhat cua ca phan nay. Do tren 340 don that:
# onepay tra "0" khi thanh cong va "253" khi that bai, mbbank tra "00". Neu
# anh xa theo `type` ma quen loc ma ket qua thi 19 giao dich HONG trong bay
# ngay do se thanh 19 lan ghi nhan thu tien khong co that.
MA_THANH_CONG = {"0", "00", "000"}


def lich_su_thanh_toan(o):
	"""Cac giao dich THANH CONG trong payment_purchase_histories.

	Tra ve [{kieu, tien, luc}]. Giao dich hong bi loai ngay o day, khong de
	no di sau vao trong.
	"""
	ra = []
	for g in (o or {}).get("payment_purchase_histories") or []:
		if not isinstance(g, dict):
			continue
		kieu = str(g.get("type") or "").strip().lower()
		if not kieu:
			continue
		ma = g.get("result_code")
		# Khong co ma ket qua thi coi la xong: vai kenh khong tra ma. Co ma
		# ma khong nam trong danh sach thanh cong thi BO, du so tien co dep.
		if ma is not None and str(ma).strip() not in MA_THANH_CONG:
			continue
		try:
			tien = float(g.get("amount") or 0)
		except (TypeError, ValueError):
			tien = 0.0
		if tien <= 0:
			continue
		ra.append({"kieu": kieu, "tien": tien, "luc": str(g.get("date") or "")})
	return ra


def lech_niem_yet(tien_hang, phi_giao, tong_pancake, nguong=1.0):
	"""THUẦN: lệch giữa tổng niêm yết của mình và total_price của Pancake (v988).

	Pancake gửi total_price khi thì GỒM phí giao, khi thì KHÔNG: đo 619 hoá đơn 10-23/12/2026, 361
	trên 362 đơn báo lệch lệch đúng bằng phí giao, tiền hoá đơn không sai. Khớp một trong hai cách là
	khớp. Lệch cả hai thì trả số lệch nhỏ hơn về độ lớn."""
	hang, phi = _so(tien_hang), max(0.0, _so(phi_giao))
	d = (lech_tong(hang + phi, tong_pancake, nguong), lech_tong(hang, tong_pancake, nguong))
	return min(d, key=abs)


def lech_tong(tong_minh, tong_pancake, nguong=1.0):
	"""So tien lech giua ban tinh cua minh va tong don ben Pancake.

	Tra 0 khi hai ben khop trong nguong cho phep. Nguong mac dinh 1 dong,
	du de bo qua sai so lam tron cua so thuc.

	Day la luoi cuoi cung, va no bat duoc ca nhung loi CHUA XAY RA: hom nay
	la truong `is_discount_percent`, mai kia Pancake them mot loai giam gia
	khac thi con so nay lech ngay, khong phai cho toi luc khach goi dien.
	"""
	pk = _so(tong_pancake)
	if pk <= 0:
		# Khong co gi de doi chieu thi im lang. Tra ve con so lech o day la
		# bia ra mot canh bao tu con so 0, va man hinh se ve dai bang do cho
		# moi don ma Pancake khong gui tong.
		return 0.0
	d = _so(tong_minh) - pk
	return 0.0 if abs(d) <= _so(nguong) else d
