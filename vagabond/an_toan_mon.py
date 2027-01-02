# -*- coding: utf-8 -*-
"""Dị ứng, hạn dùng, bảo quản của một món: MỘT nguồn trên hồ sơ Món (v928).

Anh Việt 21/12/2026: phần Dị ứng và bảo quản của màn Hướng dẫn chế biến
không cho viết tay, nghĩ hết trường hợp cho Bếp bấm chọn; hạn dùng tính bằng
SỐ GIỜ kể từ lúc sản xuất, tách nhỏ theo từng chặng. Anh chọn trên thẻ:
"Một nguồn trên Món, dị ứng tự suy".

Trước bản này cùng một thông tin được gõ tay ở bốn nơi không nơi nào đọc
của nơi nào: ô chữ của Hướng dẫn chế biến, ô trên hồ sơ Món mà tem đọc, ô
Marketing gõ ở thẻ Bánh trên web, ô dị ứng của Báo giá. Bếp điền đẹp ở
Hướng dẫn nhưng tem vẫn in hạn dùng "-".

Nay:
- Hạn dùng chặng chính ghi vào ô sẵn có `custom_han_dung_gio` (tem đã tính
  theo giờ từ v560). Các chặng khác, điều kiện bảo quản, cách đựng, cách dùng,
  mức "có thể lẫn vết" và lưu ý ăn kiêng ghi vào MỘT ô `vgb_an_toan` (JSON).
- Dị ứng "có trong món" KHÔNG chọn tay: suy từ nhãn dị ứng của từng nguyên
  liệu (ô `vgb_di_ung_nl` trên mã nguyên liệu), đi xuống hết công thức mặc
  định của các bán thành phẩm. Đổi công thức là dị ứng tự đổi theo.
- Tem, trang bánh trên web, bảng chọn món của Báo giá cùng đọc qua tệp này.

Phần đầu tệp là phép THUẦN (không chạm Frappe), phần sau đọc ghi hệ.
"""

import json

# ---------------------------------------------------------------- danh mục

# Nhóm chất gây dị ứng phải ghi nhãn (Codex Alimentarius, nhãn hàng hoá VN),
# hạt cây tách từng loại vì khách dị ứng hạnh nhân chưa chắc dị ứng hạt điều.
# (mã, chữ tiếng Việt, chữ tiếng Anh)
DI_UNG = (
	("gluten", "Gluten (lúa mì, lúa mạch, yến mạch)", "Gluten (wheat, barley, oats)"),
	("trung", "Trứng", "Egg"),
	("sua", "Sữa", "Milk"),
	("dau_phong", "Đậu phộng", "Peanut"),
	("dau_nanh", "Đậu nành", "Soy"),
	("me", "Mè (vừng)", "Sesame"),
	("hanh_nhan", "Hạnh nhân", "Almond"),
	("hat_phi", "Hạt phỉ", "Hazelnut"),
	("oc_cho", "Óc chó", "Walnut"),
	("hat_dieu", "Hạt điều", "Cashew"),
	("ho_tran", "Hồ trăn (pistachio)", "Pistachio"),
	("mac_ca", "Mắc ca", "Macadamia"),
	("ho_dao", "Hồ đào (pecan)", "Pecan"),
	("sulfite", "Sulfite (rượu vang, trái cây sấy)", "Sulphites"),
	("hai_san", "Cá, tôm, cua, nhuyễn thể", "Fish, crustaceans, molluscs"),
	("can_tay_mu_tat", "Cần tây, mù tạt", "Celery, mustard"),
)
MA_DI_UNG = tuple(x[0] for x in DI_UNG)
# Nhãn của một nguyên liệu đã xác nhận KHÔNG có nhóm nào. Khác với để trống
# (chưa ai xác nhận): chưa xác nhận thì món chưa được chuyển sang Đang dùng.
KHONG_CO = "khong"

AN_KIENG = (
	("ruou", "Có rượu", "Contains alcohol"),
	("gelatin", "Có gelatin (heo hoặc bò)", "Contains gelatin"),
	("chay", "Chay được", "Vegetarian"),
	("khong_gluten", "Không gluten", "Gluten free"),
)

MOC_HAN = (
	("ra_lo", "Ra lò"),
	("hoan_thien", "Trang trí xong"),
	("nau_xong", "Nấu xong"),
	("ra_dong_xong", "Rã đông xong"),
)

# (mã, chữ trên màn, chữ trên tem, giá trị ô cũ custom_dieu_kien_bao_quan)
# v1091, anh Việt 27/12/2026: tủ mát ghi 2 - 4°C, không ghi 0°C vì 0°C là đóng băng;
# chữ trên tem gọi đúng nơi cất (TỦ MÁT, TỦ ĐÔNG, NHIỆT ĐỘ PHÒNG).
BAO_QUAN = (
	("dong", "Tủ đông -18°C", "BẢO QUẢN TỦ ĐÔNG -18°C", "Freeze"),
	("mat", "Tủ mát 2 - 4°C", "BẢO QUẢN TỦ MÁT 2 - 4°C", "Chill"),
	("mat_8_12", "Tủ mát 8 - 12°C", "BẢO QUẢN TỦ MÁT 8 - 12°C", "Chill"),
	("phong", "Nhiệt độ phòng", "BẢO QUẢN NHIỆT ĐỘ PHÒNG", "Room Temp"),
	("hop_kin", "Hộp kín chống ẩm", "HỘP KÍN, KHÔNG ĐỂ TỦ MÁT", "Room Temp"),
)

# Câu dặn khách theo điều kiện bảo quản (web, tin giao).
BAO_QUAN_KHACH = {
	"dong": "Bảo quản ngăn đông -18°C.",
	"mat": "Bảo quản ngăn mát tủ lạnh 2 - 4°C.",
	"mat_8_12": "Bảo quản nơi mát 8 - 12°C, tránh ngăn lạnh sâu.",
	"phong": "Để nơi khô ráo, thoáng mát.",
	"hop_kin": "Giữ trong hộp kín, không để tủ lạnh.",
}

CACH_DUNG = (
	("hop_nap", "Hộp kín nắp"),
	("boc_mang", "Bọc màng sát mặt"),
	("xa_mui", "Tách xa đồ có mùi"),
	("tranh_nang", "Tránh nắng"),
	("khong_chong", "Không chồng đè"),
	("de_dung", "Để đứng, không nghiêng"),
	("tach_nhan", "Tách nhân, lắp khi bán"),
)

CACH_DUNG_KHACH = (
	("an_lanh", "Ăn lạnh", "Serve chilled"),
	("de_phong", "Để ngoài 15 - 30 phút trước khi ăn", "Rest 15 - 30 minutes at room temperature before serving"),
	("ham_lo", "Hâm lò 160°C 3 - 5 phút", "Warm in the oven at 160°C for 3 - 5 minutes"),
	("khong_vi_song", "Không hâm lò vi sóng", "Do not microwave"),
	("trong_ngay", "Dùng trong ngày", "Best enjoyed the same day"),
)

# Chặng hạn dùng. Giá trị lưu: None = chưa chọn, 0 = Không áp dụng,
# -1 = lựa chọn chữ riêng của chặng (nếu có), số dương = số giờ.
# (mã, chữ, chip giờ, chữ của -1 hoặc None)
CHANG = (
	("chinh", "Ở điều kiện bảo quản chính", (4, 6, 8, 12, 24, 36, 48, 72, 96, 120, 168), None),
	("trung_bay", "Trưng tủ quầy, để ngoài tối đa", (1, 2, 3, 4, 6, 8, 12), "Bán hết trong ngày"),
	("dong", "Trữ đông tối đa", (168, 336, 720, 1440, 2160), None),
	("sau_ra_dong", "Sau rã đông dùng trong", (6, 12, 24, 48, 72), None),
	("ngoai_tu", "Khách để ngoài tủ mát tối đa", (1, 2, 3, 4), "Không giới hạn"),
	("ngon_nhat", "Ngon nhất trong", (2, 4, 6, 12, 24), None),
	("mo_hop", "Bán thành phẩm sau khi mở hộp, cắt ra", (4, 8, 12, 24, 48, 72), None),
)
RA_DONG_O = (("tu_mat", "Tủ mát"), ("phong", "Nhiệt độ phòng"))
RA_DONG_PHUT = (30, 60, 120, 240, 480, 720)

# Số đo tại bàn cho tiêu chí "Thế nào là đạt" (anh Việt 21/12/2026: khúc xạ
# kế Brix cho ganache và nhân, cân theo cốc chuẩn cho mousse, bắt pha loãng).
# (mã, chữ, đơn vị, gợi ý dùng cho)
SO_DO = (
	("brix", "Độ Brix", "°Bx", "ganache, siro, nhân trái cây, coulis"),
	("gram_coc", "Gram theo cốc chuẩn", "gram / cốc", "mousse, kem đánh, meringue"),
	("nhiet_do", "Nhiệt độ", "°C", "nấu, tempering, làm nguội"),
	("ph", "Độ pH", "pH", "nhân trái cây"),
	("gram_tp", "Gram thành phẩm", "gram / cái", "bánh, lớp nhân"),
	("cham_nem", "Chấm nếm so mẫu đối chứng", "điểm / 5", "mọi món, thang 1 - 5"),
)
TIEU_CHI = (
	"Màu vỏ", "Chiều cao, độ phồng", "Kết cấu ruột", "Lớp tổ ong", "Độ bóng",
	"Độ giòn", "Hình dạng, kích thước", "Mùi vị", "Độ ngọt, độ đặc", "Độ chua",
	"Nhiệt độ khi nấu", "Trọng lượng",
)
XU_LY = ("Huỷ", "Làm lại", "Chuyển ăn nội bộ", "Dùng làm vụn bánh", "Báo bếp trưởng")

# Gợi ý nhãn dị ứng theo tên nguyên liệu. Chỉ là GỢI Ý tô sẵn trên màn,
# người gắn nhãn vẫn phải bấm Lưu nhãn; không tự ghi lên mã nào.
_GOI_Y_TU = (
	("gluten", ("bot mi", "flour", "farine", "lua mi", "wheat", "bot banh mi", "bread", "yen mach", "oat",
		"lua mach", "malt", "panko", "biscuit", "cookie", "sable", "feuilletine", "croissant", "brioche")),
	("trung", ("trung", "egg", "long do", "long trang", "yolk", "meringue")),
	("sua", ("sua", "milk", "bo lat", "butter", "beurre", "kem tuoi", "whipping", "cream", "creme",
		"cheese", "pho mai", "mascarpone", "phomai", "yogurt", "sua chua", "white chocolate",
		"chocolate sua", "milk chocolate", "lactose", "ghee", "condensed")),
	("dau_phong", ("dau phong", "peanut", "lac ")),
	("dau_nanh", ("dau nanh", "soy", "lecithin", "dau hu")),
	("me", ("vung", "sesame", "tahini", "hat me")),
	("hanh_nhan", ("hanh nhan", "almond", "amande", "marzipan", "frangipane", "praline")),
	("hat_phi", ("hat phi", "hazelnut", "noisette", "gianduja", "praline", "nutella")),
	("oc_cho", ("oc cho", "walnut")),
	("hat_dieu", ("hat dieu", "cashew")),
	("ho_tran", ("ho tran", "pistachio", "pistache", "de cuoi")),
	("mac_ca", ("mac ca", "macadamia")),
	("ho_dao", ("ho dao", "pecan")),
	("sulfite", ("ruou vang", "wine", "nho kho", "raisin", "trai cay say", "say kho", "mo kho", "sulfit")),
	("hai_san", ("tom", "cua", "ca ", "fish", "shrimp", "muc")),
	("can_tay_mu_tat", ("can tay", "celery", "mu tat", "mustard")),
)


def _bo_dau(s):
	import unicodedata

	s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
	return "".join(c for c in s if unicodedata.category(c) != "Mn")


def goi_y_di_ung_nl(ten):
	"""Nhóm dị ứng gợi ý cho một nguyên liệu theo tên. THUẦN."""
	t = " " + _bo_dau(ten) + " "
	return [ma for ma, tu in _GOI_Y_TU if any(x in t for x in tu)]


def _ma_hop_le(ds, tap, ten_nhom):
	"""Danh sách mã đã chuẩn hoá theo thứ tự danh mục. Mã lạ thì báo lỗi.
	THUẦN. Nhận list hoặc chuỗi phẩy."""
	if ds is None or ds == "":
		return []
	if isinstance(ds, str):
		ds = [x.strip() for x in ds.split(",")]
	co = set()
	for m in ds:
		m = str(m or "").strip()
		if not m:
			continue
		if m not in tap:
			raise ValueError("%s không có lựa chọn \"%s\"." % (ten_nhom, m))
		co.add(m)
	return [m for m in tap if m in co]


def doc_nhan_nl(chuoi):
	"""Nhãn dị ứng lưu trên một nguyên liệu. THUẦN.

	Trả None khi chưa ai gắn (ô trống), [] khi đã xác nhận không có nhóm nào,
	còn lại là danh sách mã. Mã lạ trong ô (ai đó gõ tay trên Desk) bị bỏ."""
	s = str(chuoi or "").strip()
	if not s:
		return None
	ds = [x.strip() for x in s.split(",") if x.strip()]
	if ds == [KHONG_CO]:
		return []
	return [m for m in MA_DI_UNG if m in ds]


def ghi_nhan_nl(ds):
	"""Chuỗi lưu vào ô nhãn dị ứng của nguyên liệu. THUẦN. [] thành "khong"."""
	ma = _ma_hop_le(ds, MA_DI_UNG, "Nhóm dị ứng")
	return ",".join(ma) if ma else KHONG_CO


def gio_ra_chu(gio):
	"""Chữ phụ dưới chip giờ, cho dễ hình dung. THUẦN. 72 thành "3 ngày"."""
	try:
		g = int(gio)
	except (TypeError, ValueError):
		return ""
	if g <= 0:
		return ""
	if g % 24 == 0:
		ngay = g // 24
		if ngay % 30 == 0:
			return "%d tháng" % (ngay // 30)
		if ngay % 7 == 0 and ngay >= 7:
			return "%d tuần" % (ngay // 7)
		return "%d ngày" % ngay
	if g > 24:
		return "%d ngày %d giờ" % (g // 24, g % 24)
	return ""


def _chu(tap, ma, cot=1):
	for x in tap:
		if x[0] == ma:
			return x[cot]
	return ""


# "Khác" (anh Việt 21/12/2026, sau bản chip đầu): mỗi nhóm có một lựa chọn
# Khác để Bếp tự gõ khi danh mục chưa có. Chữ Khác nằm riêng trong ô khac,
# không bao giờ lẫn vào mã danh mục; chặng giờ thì Khác là số giờ tự gõ.
KHAC = "khac"
NHOM_KHAC = ("moc", "bao_quan", "dung", "khach", "vet", "an_kieng")
KHAC_TOI_DA = 120
GIO_TOI_DA = 8760


def chu_khac(s):
	"""Chữ Bếp gõ ở ô Khác, đã dọn: một dòng, tối đa KHAC_TOI_DA ký tự. THUẦN."""
	s = " ".join(str(s or "").replace("\u2013", "-").replace("\u2014", "-").split())
	return s[:KHAC_TOI_DA].strip()


def ten_moc(tt):
	"""Chữ của mốc tính hạn (cả Khác). THUẦN."""
	moc = (tt or {}).get("moc")
	if moc == KHAC:
		t = ((tt or {}).get("khac") or {}).get("moc") or ""
		# Câu dùng là "tính từ lúc <mốc>": Bếp gõ "Lúc ..." thì bỏ chữ lúc thừa.
		return t[4:].strip() if t.lower().startswith("lúc ") else t
	return _chu(MOC_HAN, moc) if moc else ""


def chuan_hoa(du_lieu):
	"""Kiểm và chuẩn hoá phần an toàn Bếp gửi lên. THUẦN.

	Mọi giá trị phải nằm trong danh mục ở đầu tệp: đây là cửa ghi DUY NHẤT nên
	ai gửi thẳng API cũng không lọt chữ tự do vào. Giá trị 0, False là lựa
	chọn thật (Không áp dụng, Không cấp đông lại), chỉ None mới là chưa chọn.
	Sai thì ValueError với câu tiếng Việt."""
	d = du_lieu or {}
	ra = {}
	kv = d.get("khac") if isinstance(d.get("khac"), dict) else {}
	ra["khac"] = {}
	for k in NHOM_KHAC:
		t = chu_khac(kv.get(k))
		if t:
			ra["khac"][k] = t
	moc = d.get("moc")
	if moc in (None, ""):
		ra["moc"] = None
	elif moc in [x[0] for x in MOC_HAN] or moc == KHAC:
		ra["moc"] = moc
	else:
		raise ValueError("Mốc tính hạn không có lựa chọn \"%s\"." % moc)

	chang_vao = d.get("chang") or {}
	ra["chang"] = {}
	for ma, ten, chip, chu_am in CHANG:
		v = chang_vao.get(ma)
		if v is None or v == "":
			ra["chang"][ma] = None
			continue
		try:
			v = int(v)
		except (TypeError, ValueError):
			raise ValueError("%s: \"%s\" không phải số giờ." % (ten, v))
		# Ngoài chip, Bếp gõ được số giờ Khác (1 tới GIO_TOI_DA).
		if v == 0 and ma == "chinh":
			raise ValueError("%s: phải có số giờ." % ten)
		if v == -1 and not chu_am:
			raise ValueError("%s: không có lựa chọn này." % ten)
		if v < -1 or v > GIO_TOI_DA:
			raise ValueError("%s: %s giờ nằm ngoài 1 tới %d giờ." % (ten, v, GIO_TOI_DA))
		ra["chang"][ma] = v

	ro = d.get("ra_dong_o")
	if ro in (None, ""):
		ra["ra_dong_o"] = None
	elif ro in [x[0] for x in RA_DONG_O]:
		ra["ra_dong_o"] = ro
	else:
		raise ValueError("Rã đông ở đâu không có lựa chọn \"%s\"." % ro)
	rp = d.get("ra_dong_phut")
	if rp in (None, ""):
		ra["ra_dong_phut"] = None
	else:
		try:
			rp = int(rp)
		except (TypeError, ValueError):
			raise ValueError("Thời gian rã đông \"%s\" không phải số phút." % rp)
		if not 1 <= rp <= 2880:
			raise ValueError("Thời gian rã đông %s phút nằm ngoài 1 tới 2880 phút." % rp)
		ra["ra_dong_phut"] = rp
	cd = d.get("cap_dong_lai")
	ra["cap_dong_lai"] = None if cd is None else bool(cd)

	bq = d.get("bao_quan")
	if bq in (None, ""):
		ra["bao_quan"] = None
	elif bq in [x[0] for x in BAO_QUAN] or bq == KHAC:
		ra["bao_quan"] = bq
	else:
		raise ValueError("Điều kiện bảo quản không có lựa chọn \"%s\"." % bq)

	ra["dung"] = _ma_hop_le(d.get("dung"), [x[0] for x in CACH_DUNG], "Cách đựng")
	ra["khach"] = _ma_hop_le(d.get("khach"), [x[0] for x in CACH_DUNG_KHACH], "Cách dùng cho khách")
	ra["vet"] = _ma_hop_le(d.get("vet"), MA_DI_UNG, "Có thể lẫn vết")
	ra["an_kieng"] = _ma_hop_le(d.get("an_kieng"), [x[0] for x in AN_KIENG], "Lưu ý ăn kiêng")
	# Dị ứng Bếp xác nhận cho món mới, lúc công thức chưa đủ nhãn. Chưa xác nhận thì không có khoá này; [] là xác nhận không có nhóm nào.
	if d.get("co_xn") is not None:
		ra["co_xn"] = _ma_hop_le(d["co_xn"], MA_DI_UNG, "Nhóm dị ứng")
	# Dấu hệ thống ghi theo chuẩn chung (chuan_bao_quan). Người tự chọn thì không có dấu này, hệ thống không ghi đè nữa.
	if d.get("chuan"):
		ra["chuan"] = 1
	return ra


def doc_o(chuoi):
	"""Đọc ô vgb_an_toan đã lưu. THUẦN. Ô hỏng hay trống thì như chưa chọn gì."""
	try:
		d = json.loads(chuoi) if chuoi else {}
	except (TypeError, ValueError):
		d = {}
	try:
		return chuan_hoa(d if isinstance(d, dict) else {})
	except ValueError:
		# Ô bị sửa tay thành giá trị lạ: coi như chưa chọn, để màn hỏi lại.
		return chuan_hoa({})


def thieu(tt, co_di_ung=None, chua_gan=None):
	"""Còn thiếu gì để món chuyển sang Đang dùng. THUẦN.

	`tt` là kết quả chuan_hoa (kèm chang.chinh đọc từ ô giờ của tem);
	`co_di_ung` là danh sách mã suy từ công thức; `chua_gan` là nguyên liệu
	chưa ai gắn nhãn dị ứng."""
	tt = tt or {}
	chang = tt.get("chang") or {}
	nhac = []
	khac = tt.get("khac") or {}
	if not tt.get("moc"):
		nhac.append("Chưa chọn mốc bắt đầu tính hạn dùng.")
	elif tt.get("moc") == KHAC and not khac.get("moc"):
		nhac.append("Chọn Khác ở mốc tính hạn thì phải gõ mốc đó.")
	if not chang.get("chinh"):
		nhac.append("Chưa chọn số giờ hạn dùng ở điều kiện bảo quản chính (số in lên tem).")
	if not tt.get("bao_quan"):
		nhac.append("Chưa chọn điều kiện bảo quản.")
	elif tt.get("bao_quan") == KHAC and not khac.get("bao_quan"):
		nhac.append("Chọn Khác ở điều kiện bảo quản thì phải gõ điều kiện đó.")
	if (chang.get("dong") or 0) > 0 and chang.get("sau_ra_dong") is None:
		nhac.append("Có trữ đông thì phải chọn sau rã đông dùng trong bao nhiêu giờ.")
	if chua_gan:
		nhac.append("Còn %d nguyên liệu chưa gắn nhãn dị ứng, nên chưa biết món có những nhóm nào." % len(chua_gan))
	if "khong_gluten" in (tt.get("an_kieng") or []) and (
		"gluten" in (co_di_ung or []) or "gluten" in (tt.get("vet") or [])):
		nhac.append("Món có gluten (hoặc có thể lẫn vết) nên không ghi \"Không gluten\" được.")
	return nhac


HAT_CAY = ("hanh_nhan", "hat_phi", "oc_cho", "hat_dieu", "ho_tran", "mac_ca", "ho_dao")


def chu_di_ung(co, vet, en=False, vet_khac="", ngan=False):
	"""Dòng dị ứng in tem, trang web, báo giá. THUẦN. vet_khac: chữ Khác Bếp gõ. ngan: bỏ chú giải trong
	ngoặc của TÊN NHÓM cho vừa tem; chữ Khác giữ nguyên văn, vì ngoặc ở đó có thể là tên chất (#1506)."""
	cot = 2 if en else 1
	ten = lambda m: _chu(DI_UNG, m, cot).split(" (")[0] if ngan else _chu(DI_UNG, m, cot)
	co = [m for m in MA_DI_UNG if m in (co or [])]
	vet = [m for m in MA_DI_UNG if m in (vet or []) and m not in co]
	# Bếp dùng nhiều loại hạt thì nói gộp một câu, không kể tên từng loại.
	hat = [m for m in vet if m in HAT_CAY]
	gop = len(hat) > 2
	ten_vet = [ten(m) for m in vet if not (gop and m in hat)] + ([("tree nuts" if en else "các loại hạt")] if gop else []) + ([vet_khac] if vet_khac else [])
	phan = []
	if co:
		phan.append(", ".join(ten(m) for m in co))
	if ten_vet:
		phan.append(("May contain traces of: " if en else "Có thể lẫn vết: ") + ", ".join(ten_vet))
	return ". ".join(phan)


def vet_khac(tt):
	return ((tt or {}).get("khac") or {}).get("vet") or ""


def chu_bao_quan_khach(tt, han_gio=None):
	"""Câu "Bảo quản và sử dụng" cho khách (web, tin giao). THUẦN."""
	tt = tt or {}
	chang = tt.get("chang") or {}
	cau = []
	khac = tt.get("khac") or {}
	bq = tt.get("bao_quan")
	if bq == KHAC:
		if khac.get("bao_quan"):
			cau.append(khac["bao_quan"].rstrip(".") + ".")
	elif bq:
		cau.append(BAO_QUAN_KHACH.get(bq, ""))
	gio = han_gio if han_gio is not None else chang.get("chinh")
	moc = ten_moc(tt)
	# Hạn tính từ mốc sản xuất Bếp chọn, không phải từ lúc khách nhận: bánh giao
	# muộn thì phần còn lại ngắn hơn (Codex #904). Khách xem giờ hết hạn trên tem.
	if gio and gio > 0 and moc:
		cau.append("Hạn dùng %d giờ%s tính từ lúc %s, xem giờ hết hạn in trên tem." % (
			gio, (" (" + gio_ra_chu(gio) + ")") if gio_ra_chu(gio) else "", moc.lower()))
	nt = chang.get("ngoai_tu")
	if nt == -1:
		pass
	elif nt and nt > 0:
		cau.append("Không để ngoài tủ mát quá %d giờ." % nt)
	nn = chang.get("ngon_nhat")
	if nn and nn > 0:
		cau.append("Ngon nhất trong %d giờ đầu." % nn)
	for m in tt.get("khach") or []:
		cau.append(_chu(CACH_DUNG_KHACH, m) + ".")
	if khac.get("khach"):
		cau.append(khac["khach"].rstrip(".") + ".")
	return " ".join(cau)


def chu_tem_bao_quan(tt, cu=None):
	"""Chữ bảo quản in tem: chọn mới trước, ô cũ Freeze/Chill/Room Temp sau. THUẦN."""
	bq = (tt or {}).get("bao_quan")
	if bq == KHAC:
		t = ((tt or {}).get("khac") or {}).get("bao_quan")
		if t:
			return ("BẢO QUẢN " + t).upper()
	elif bq:
		return _chu(BAO_QUAN, bq, 2)
	return _chu(BAO_QUAN, MA_TU_O_CU.get(cu), 2) if cu in MA_TU_O_CU else ""


# Ô cũ trên Món chỉ có ba giá trị, ứng với ba cách bảo quản chính.
MA_TU_O_CU = {"Freeze": "dong", "Chill": "mat", "Room Temp": "phong"}


def co_cho_khach(tt, du):
	"""THUẦN: các nhóm dị ứng nói với khách, None khi chưa ai biết chắc. Công thức và phần Bếp xác nhận lệch nhau thì nói cả hai:
	thà báo dư còn hơn sót."""
	xn, chua = (tt or {}).get("co_xn"), bool(du.get("chua_gan"))
	if chua and xn is None:
		return None
	return [m for m in MA_DI_UNG if m in (du.get("co") or []) or m in (xn or [])]


def thieu_cho_khach(tt, du):
	"""THUẦN: món còn thiếu gì để khách đọc được dị ứng, bảo quản, hạn dùng. Rỗng là đủ."""
	tt, ra = tt or {}, []
	khac = tt.get("khac") or {}
	if co_cho_khach(tt, du) is None:
		ra.append("dị ứng")
	elif tt.get("co_xn") is not None and not tt.get("chuan") and set(du.get("co") or []) - set(tt["co_xn"]):
		ra.append("đối chiếu dị ứng với công thức")
	if not tt.get("bao_quan") or (tt["bao_quan"] == KHAC and not khac.get("bao_quan")):
		ra.append("bảo quản")
	if not tt.get("moc") or (tt["moc"] == KHAC and not khac.get("moc")) or not (tt.get("chang") or {}).get("chinh"):
		ra.append("hạn dùng")
	return ra


def chuan_xac_nhan(d):
	"""THUẦN: bốn ô ngắn của món mới (phiếu Đề xuất món mới, việc Xác nhận của Bếp) -> {di_ung, moc_han, han_gio, bao_quan}.
	di_ung: chuỗi mã, "khong" là không có nhóm nào, trống là chưa chọn. Sai thì ValueError."""
	d = d or {}
	du, gio = str(d.get("di_ung") or "").strip(), d.get("han_gio")
	try:
		gio = int(gio) if gio not in (None, "", 0, "0") else None
	except (TypeError, ValueError):
		raise ValueError("Hạn dùng phải là số giờ.")
	tt = chuan_hoa({"moc": d.get("moc_han"), "bao_quan": d.get("bao_quan"), "chang": {"chinh": gio}})
	if tt["moc"] == KHAC or tt["bao_quan"] == KHAC or (gio is not None and gio < 1):
		raise ValueError("Chọn lại mốc tính hạn, số giờ và cách bảo quản trong danh sách.")
	return {"di_ung": "" if not du else KHONG_CO if du == KHONG_CO else ghi_nhan_nl(du), "moc_han": tt["moc"] or "", "han_gio": gio or 0, "bao_quan": tt["bao_quan"] or ""}


def ma_bao_quan(tt, cu=None):
	"""Mã cách bảo quản để vẽ icon trên tem; Khác thì không có icon. THUẦN."""
	bq = (tt or {}).get("bao_quan")
	return ("" if bq == KHAC else bq) if bq else MA_TU_O_CU.get(cu or "", "")


def gia_tri_o_cu(bq):
	"""Giá trị ô cũ custom_dieu_kien_bao_quan ứng với lựa chọn mới. THUẦN."""
	# Khác không ứng với Freeze/Chill/Room Temp nào: giữ nguyên ô cũ.
	return _chu(BAO_QUAN, bq, 3) if bq and bq != KHAC else None


def suy_di_ung(ma_goc, cong_thuc, nhan, la_nl):
	"""Suy dị ứng của một món từ cây công thức. THUẦN.

	cong_thuc: {mã: [mã thành phần]} của công thức mặc định; mã không có
	công thức là lá. nhan: {mã lá: nhãn đã đọc bằng doc_nhan_nl}. la_nl:
	tập mã lá là nguyên liệu (bao bì, công cụ không tính).
	Trả {"co": [mã nhóm], "nguon": {nhóm: [mã lá]}, "chua_gan": [mã lá]}.
	Vòng lặp trong công thức (A chứa B chứa A) không làm treo."""
	co, nguon, chua_gan, da_qua = set(), {}, [], set()
	ngan = [ma_goc]
	while ngan:
		ma = ngan.pop()
		if ma in da_qua:
			continue
		da_qua.add(ma)
		con = cong_thuc.get(ma)
		if con:
			ngan.extend(reversed(con))
			continue
		# Món không có công thức (hàng mua về bán lại) thì chính nó là lá:
		# đọc nhãn của nó, chưa gắn thì hỏi. Không bao giờ coi là "không có".
		if ma != ma_goc and ma not in la_nl:
			continue
		n = nhan.get(ma)
		if n is None:
			chua_gan.append(ma)
			continue
		for g in n:
			co.add(g)
			nguon.setdefault(g, []).append(ma)
	return {"co": [m for m in MA_DI_UNG if m in co], "nguon": nguon, "chua_gan": chua_gan}


def danh_muc():
	"""Mọi danh mục cho màn hình, một lần. THUẦN."""
	return {
		"di_ung": [{"ma": a, "ten": b} for a, b, _ in DI_UNG],
		"an_kieng": [{"ma": a, "ten": b} for a, b, _ in AN_KIENG],
		"moc": [{"ma": a, "ten": b} for a, b in MOC_HAN],
		"khac": KHAC, "khac_toi_da": KHAC_TOI_DA, "gio_toi_da": GIO_TOI_DA,
		"bao_quan": [{"ma": a, "ten": b} for a, b, _, _ in BAO_QUAN],
		"dung": [{"ma": a, "ten": b} for a, b in CACH_DUNG],
		"khach": [{"ma": a, "ten": b} for a, b, _ in CACH_DUNG_KHACH],
		"chang": [{"ma": a, "ten": b, "chip": [{"gio": g, "phu": gio_ra_chu(g)} for g in c], "chu_am": d}
			for a, b, c, d in CHANG],
		"ra_dong_o": [{"ma": a, "ten": b} for a, b in RA_DONG_O],
		"ra_dong_phut": list(RA_DONG_PHUT),
		"so_do": [{"ma": a, "ten": b, "dvt": c, "cho": d} for a, b, c, d in SO_DO],
		"tieu_chi": list(TIEU_CHI),
		"xu_ly": list(XU_LY),
	}


def chuan_tieu_chi(dong):
	"""Kiểm một dòng tiêu chí QC. THUẦN. Trả dòng đã chuẩn hoá hoặc ValueError.

	Tiêu chí, loại số đo, cách xử lý chỉ nhận lựa chọn trong danh mục; chữ cũ
	đã lưu trước bản này thì giữ nguyên (không bắt Bếp làm lại cả bảng)."""
	d = dict(dong or {})
	loai = str(d.get("loai_do") or "").strip()
	if loai and loai not in [x[0] for x in SO_DO]:
		raise ValueError("Loại số đo \"%s\" không có trong danh mục." % loai)
	d["loai_do"] = loai
	for o in ("do_tu", "do_den"):
		v = d.get(o)
		if v in (None, ""):
			d[o] = None
			continue
		try:
			d[o] = float(str(v).replace(",", "."))
		except (TypeError, ValueError):
			raise ValueError("Khoảng đạt \"%s\" không phải số." % v)
	if loai and (d["do_tu"] is None or d["do_den"] is None):
		raise ValueError("%s: chọn đủ số thấp và số cao của khoảng đạt." % _chu(SO_DO, loai))
	if loai and d["do_tu"] > d["do_den"]:
		raise ValueError("%s: số thấp lớn hơn số cao." % _chu(SO_DO, loai))
	if not loai:
		d["do_tu"] = d["do_den"] = None
	d["don_vi"] = _chu(SO_DO, loai, 2) if loai else ""
	xl = d.get("xu_ly_chon")
	khac = chu_khac(d.get("xu_ly_khac"))
	if xl is not None:
		d["xu_ly"] = ", ".join(_ma_hop_le(xl, list(XU_LY), "Không đạt thì làm gì") + ([khac] if khac else []))
	d.pop("xu_ly_chon", None)
	d.pop("xu_ly_khac", None)
	if d.get("tieu_chi") is not None:
		d["tieu_chi"] = chu_khac(d.get("tieu_chi"))
	return d


def khoang_dat(dong):
	"""Chữ khoảng đạt của một tiêu chí đo, dùng chung màn, bản in. THUẦN."""
	d = dong or {}
	if not d.get("loai_do") or d.get("do_tu") is None or d.get("do_den") is None:
		return ""

	def so(x):
		x = float(x)
		return ("%d" % x) if x == int(x) else ("%g" % x).replace(".", ",")
	return "%s - %s %s" % (so(d["do_tu"]), so(d["do_den"]), _chu(SO_DO, d["loai_do"], 2))


# ------------------------------------------------------- phần chạm Frappe

O_NL = "vgb_di_ung_nl"
O_AN_TOAN = "vgb_an_toan"
O_GIO = "custom_han_dung_gio"
O_BQ_CU = "custom_dieu_kien_bao_quan"

TRUONG_MOI = {
	"Item": [
		{"fieldname": "vgb_sec_an_toan", "label": "Dị ứng, hạn dùng (Vagabond)", "fieldtype": "Section Break",
			"insert_after": "shelf_life_in_days", "collapsible": 1},
		{"fieldname": O_NL, "label": "Nhóm dị ứng (nguyên liệu)", "fieldtype": "Small Text",
			"insert_after": "vgb_sec_an_toan", "read_only": 1,
			"description": "Gắn ở màn Hướng dẫn chế biến trên app. \"khong\" là đã xác nhận không có nhóm nào."},
		{"fieldname": O_AN_TOAN, "label": "Hạn dùng theo chặng, bảo quản (máy lưu)", "fieldtype": "Small Text",
			"insert_after": O_NL, "read_only": 1, "hidden": 1},
	],
}


def _co_o(o):
	import frappe
	try:
		return bool(frappe.get_meta("Item").has_field(o))
	except Exception:
		return False


def doc_cong_thuc(ma_goc):
	"""{mã: [thành phần]} của công thức mặc định, đi xuống từ ma_goc (một mã, hoặc danh sách mã).
	Mỗi tầng một câu hỏi, có trần số mã để công thức hỏng không làm treo."""
	import frappe

	ra, tang, da = {}, [ma_goc] if isinstance(ma_goc, str) else list(ma_goc), set()
	toi_da = 400 * max(1, len(tang))
	while tang and len(da) < toi_da:
		tang = [m for m in tang if m not in da]
		if not tang:
			break
		da.update(tang)
		bom = frappe.get_all("BOM", filters={"item": ["in", tang], "is_default": 1, "is_active": 1, "docstatus": 1},
			fields=["name", "item"], limit_page_length=0)
		cua = {b.name: b.item for b in bom}
		for m in tang:
			ra.setdefault(m, None)
		if not cua:
			break
		dong = frappe.get_all("BOM Item", filters={"parent": ["in", list(cua)], "parenttype": "BOM"},
			fields=["parent", "item_code", "idx"], order_by="parent asc, idx asc", limit_page_length=0)
		moi = []
		for b in cua.values():
			ra[b] = []
		for d in dong:
			ra[cua[d.parent]].append(d.item_code)
			moi.append(d.item_code)
		tang = moi
	# Mã chưa có công thức: không phải khoá trong cong_thuc (là lá).
	return {k: v for k, v in ra.items() if v is not None}


def la_can_nhan(la, thuc_pham, bao_bi):
	"""Lá của cây công thức phải có nhãn dị ứng. THUẦN.

	Chỉ bỏ bao bì (nhóm Bao bì, không phải thực phẩm). Mã đã ngưng dùng hay nằm
	ngoài nhóm nguyên liệu mà công thức vẫn trỏ tới thì VẪN phải có nhãn: bỏ
	qua âm thầm là kết luận sai "không có dị ứng" (Codex #904)."""
	bo = set(bao_bi or ()) - set(thuc_pham or ())
	return set(la or ()) - bo


def la_cua_cay(ma, ct):
	"""THUẦN: các mã lá (không có công thức) đi tới được từ một món. Món chưa có công thức thì lá là chính nó."""
	la, ngan, da = set(), [ma], set()
	while ngan:
		m = ngan.pop()
		if m in da:
			continue
		da.add(m)
		if m in ct:
			ngan.extend(ct[m])
		elif m != ma:
			la.add(m)
	if not ct.get(ma):
		la.add(ma)
	return la


def la_nhieu_mon(cac_ma):
	"""(công thức chung, {món: {mã lá cần nhãn: {ma, ten}}}). Đọc một lượt cho mọi món: trang khách hiện cả trăm bánh,
	đọc từng món là hàng nghìn câu hỏi mỗi lần mở trang (v1403)."""
	import frappe
	from vagabond import de_xuat_cong_thuc as dx

	cac_ma = list(cac_ma)
	ct = doc_cong_thuc(cac_ma)
	la = {m: la_cua_cay(m, ct) for m in cac_ma}
	ds = sorted(set().union(*la.values())) if la else []
	if not ds:
		return ct, {m: {} for m in cac_ma}
	tp = {x["ma"] for x in dx.ma_trong_nhom(ds, ca_ngung=True)}
	bb = {x["ma"] for x in dx.ma_trong_nhom(ds, bao_bi=True, ca_ngung=True)}
	can = {m: la_can_nhan(la[m], tp, bb) | (set() if ct.get(m) else {m}) for m in cac_ma}
	ten = {r.name: r.item_name for r in frappe.get_all("Item", filters={"name": ["in", ds]}, fields=["name", "item_name"],
		limit_page_length=0)}
	return ct, {m: {x: {"ma": x, "ten": ten.get(x) or x} for x in can[m]} for m in cac_ma}


def la_cua_mon(ma):
	"""(công thức, {mã lá cần nhãn: {ma, ten}}) của một món. Một nguồn cho màn
	đọc dị ứng và cửa ghi nhãn (luu_nhan_nl)."""
	ct, la = la_nhieu_mon([ma])
	return ct, la[ma]


def ds_la_nhan(nl, nhan):
	"""Danh sách lá cho hộp Gắn nhãn: chưa gắn lên đầu, kèm nhãn hiện tại và
	gợi ý theo tên. THUẦN. nl: {mã: {ma, ten}}; nhan: {mã: None|[mã nhóm]}."""
	ra = []
	for m, x in nl.items():
		n = nhan.get(m)
		ra.append({"ma": m, "ten": x.get("ten") or m, "nhan": n, "goi_y": goi_y_di_ung_nl(x.get("ten") or m)})
	ra.sort(key=lambda x: (x["nhan"] is not None, x["ten"]))
	return ra


def di_ung_mon(ma):
	"""Dị ứng suy từ công thức của một món, kèm tên nguyên liệu nguồn."""
	return di_ung_nhieu([ma])[ma]


def di_ung_nhieu(cac_ma):
	"""{món: dị ứng suy từ công thức}, đọc một lượt."""
	import frappe

	ct, la = la_nhieu_mon(cac_ma)
	moi = sorted(set().union(*la.values())) if la else []
	nhan = {}
	if moi and _co_o(O_NL):
		for r in frappe.get_all("Item", filters={"name": ["in", moi]}, fields=["name", O_NL], limit_page_length=0):
			nhan[r.name] = doc_nhan_nl(r.get(O_NL))
	ra = {}
	for ma, nl in la.items():
		kq = suy_di_ung(ma, ct, nhan, set(nl))
		ten = lambda m: (nl.get(m) or {}).get("ten") or m
		kq["co_cong_thuc"] = 1 if ct.get(ma) else 0
		kq["chua_gan"] = [{"ma": m, "ten": ten(m), "goi_y": goi_y_di_ung_nl(ten(m))} for m in kq["chua_gan"]]
		kq["nguon"] = {g: [ten(m) for m in ds] for g, ds in kq["nguon"].items()}
		kq["la"] = ds_la_nhan(nl, nhan)
		ra[ma] = kq
	return ra


def gio_chinh(r, tt):
	"""THUẦN: số giờ hạn dùng chính. r: dòng Món vừa đọc. Site có ô giờ của tem thì ô đó là nguồn; site chưa có ô (cài mới) thì đọc số giữ trong ô an toàn."""
	gio = r.get(O_GIO) if O_GIO in r else (tt.get("chang") or {}).get("chinh")
	return int(gio) if gio else None


def doc_mon(ma):
	"""Toàn bộ phần an toàn của một món, đã chuẩn hoá, kèm dị ứng suy ra."""
	return doc_nhieu([ma])[ma]


def doc_nhieu(cac_ma):
	"""{mã: phần an toàn như doc_mon}, đọc một lượt cho mọi mã."""
	import frappe

	cac_ma = list(cac_ma)
	cot = [o for o in (O_AN_TOAN, O_GIO, O_BQ_CU) if _co_o(o)]
	dong = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", cac_ma or [""]]}, fields=["name"] + cot,
		limit_page_length=0)} if cot else {}
	du, ra = di_ung_nhieu(cac_ma), {}
	for ma in cac_ma:
		r = dong.get(ma) or {}
		tt = doc_o(r.get(O_AN_TOAN))
		# Ô giờ của tem là nguồn của chặng chính; số đã gõ trên Desk trước bản
		# này vẫn hiện (nằm ngoài chip thì Bếp chọn lại).
		tt["chang"]["chinh"] = gio_chinh(r, tt)
		ra[ma] = {"tt": tt, "di_ung": du[ma], "bao_quan_cu": r.get(O_BQ_CU) or "",
			"thieu": thieu(tt, du[ma]["co"], du[ma]["chua_gan"])}
	return ra


def nguoi_luu(cu, moi):
	"""THUẦN: bản người lưu từ màn Hướng dẫn chế biến. Lưu mà không đổi gì ở phần này thì món vẫn theo chuẩn chung; đổi một
	ô là món theo lựa chọn của người, mất dấu `chuan` nên việc soát hằng ngày không ghi đè."""
	moi = chuan_hoa(moi)
	bo = lambda d: {k: v for k, v in chuan_hoa(d).items() if k not in ("chuan", "co_xn")}
	if cu.get("chuan") and bo(cu) == bo(moi):
		return dict(cu)
	moi.pop("chuan", None)
	return moi


def ghi_mon(ma, du_lieu, nguoi=0):
	"""Cửa ghi DUY NHẤT phần an toàn lên hồ sơ Món. Trả bản đã chuẩn hoá.

	Ghi bằng set_value: chỉ đụng ba ô này, không chạy kiểm tra của Item (món
	đang bán không được hỏng vì một ô ngoài liên quan). nguoi=1: người lưu từ màn."""
	import frappe

	try:
		tt = nguoi_luu(doc_mon(ma)["tt"], du_lieu) if nguoi else chuan_hoa(du_lieu)
	except ValueError as e:
		frappe.throw(str(e))
	if not _co_o(O_AN_TOAN):
		frappe.throw("Hệ thống chưa dựng ô an toàn trên Món. Báo quản trị hệ thống chạy cập nhật.")
	# Màn khác không biết phần Bếp xác nhận thì giữ nguyên, không xoá. Chuẩn chung thì soạn lại trọn vẹn.
	if "co_xn" not in (du_lieu or {}) and not tt.get("chuan"):
		cu_xn = doc_o(frappe.db.get_value("Item", ma, O_AN_TOAN)).get("co_xn")
		if cu_xn is not None:
			tt["co_xn"] = cu_xn
	gio = tt["chang"].pop("chinh", None)
	if not _co_o(O_GIO) and gio:
		tt["chang"]["chinh"] = gio
	vao = {O_AN_TOAN: json.dumps(tt, ensure_ascii=False, sort_keys=True)}
	# Hai ô cũ tem đang đọc chỉ ghi khi có giá trị thật: chưa chọn giờ hay chọn
	# bảo quản Khác thì GIỮ ô cũ, không xoá (Codex #904 vòng 2).
	if _co_o(O_GIO) and gio:
		vao[O_GIO] = gio
	cu = gia_tri_o_cu(tt.get("bao_quan"))
	if _co_o(O_BQ_CU) and cu is not None:
		vao[O_BQ_CU] = cu
	frappe.db.set_value("Item", ma, vao)
	tt["chang"]["chinh"] = gio
	return tt


def ghi_xac_nhan(ma, x):
	"""Ghi bốn ô đã chuẩn (chuan_xac_nhan) lên một món, các phần khác Bếp đã chọn ở Hướng dẫn chế biến giữ nguyên."""
	import frappe

	r = frappe.db.get_value("Item", ma, [o for o in (O_AN_TOAN, O_GIO) if _co_o(o)], as_dict=True) or {}
	tt = doc_o(r.get(O_AN_TOAN))
	tt["chang"]["chinh"] = x["han_gio"] or gio_chinh(r, tt)
	tt["moc"], tt["bao_quan"] = x["moc_han"] or tt["moc"], x["bao_quan"] or tt["bao_quan"]
	tt.pop("chuan", None)
	if x["di_ung"]:
		tt["co_xn"] = doc_nhan_nl(x["di_ung"])
	return ghi_mon(ma, tt)


def chu_in_tu(tt, du):
	"""Ba dòng cho bản in A4 Hướng dẫn chế biến. THUẦN. Chưa chọn thì rỗng."""
	tt = tt or {}
	du = du or {}
	chang = tt.get("chang") or {}
	if not tt.get("moc"):
		return {"han": "", "han_chinh": "", "di_ung": "", "bao_quan": ""}
	phan = []
	for ma, ten, _c, chu_am in CHANG:
		v = chang.get(ma)
		if v is None or v == 0:
			continue
		phan.append("%s: %s" % (ten, chu_am if v == -1 else ("%d giờ" % v + (" (" + gio_ra_chu(v) + ")" if gio_ra_chu(v) else ""))))
	khac = tt.get("khac") or {}
	han = "Tính từ lúc %s. %s" % (ten_moc(tt).lower(), "; ".join(phan))
	if du.get("chua_gan"):
		di = "còn %d nguyên liệu chưa gắn nhãn" % len(du["chua_gan"])
	else:
		di = chu_di_ung(du.get("co"), tt.get("vet"), vet_khac=vet_khac(tt)) or "không có nhóm nào"
	kieng = ", ".join([_chu(AN_KIENG, m) for m in tt.get("an_kieng") or []] + ([khac["an_kieng"]] if khac.get("an_kieng") else []))
	if kieng:
		di += ". " + kieng
	bq = []
	if tt.get("bao_quan") == KHAC:
		if khac.get("bao_quan"):
			bq.append(khac["bao_quan"])
	elif tt.get("bao_quan"):
		bq.append(_chu(BAO_QUAN, tt["bao_quan"]))
	bq.extend(_chu(CACH_DUNG, m) for m in tt.get("dung") or [])
	if khac.get("dung"):
		bq.append(khac["dung"])
	g = chang.get("chinh")
	han_chinh = ("%d giờ" % g + (" (" + gio_ra_chu(g) + ")" if gio_ra_chu(g) else "")) if g else ""
	return {"han": han, "han_chinh": han_chinh, "di_ung": di, "bao_quan": ", ".join(bq)}


def chu_in(ma):
	"""Cho bản in A4 (jinja). Lỗi thì rỗng: bản in giữ chữ cũ."""
	try:
		d = doc_mon(ma)
		return chu_in_tu(d["tt"], d["di_ung"])
	except Exception:
		import frappe
		frappe.log_error(frappe.get_traceback(), "an_toan_mon: in %s" % ma)
		return {"han": "", "han_chinh": "", "di_ung": "", "bao_quan": ""}


CAU_RUOU = "Có rượu, không phù hợp cho trẻ em, phụ nữ mang thai và người cần tránh cồn."


def chu_khach(tt, co, en=False):
	"""THUẦN: {di_ung, bao_quan, chuan} khách đọc. co: nhóm dị ứng nói với khách, None là chưa biết chắc."""
	if not tt.get("moc"):
		return {"di_ung": "", "bao_quan": ""}
	di = chu_di_ung(co, tt.get("vet"), en=en, vet_khac=vet_khac(tt)) if co is not None else ""
	if not di and co is not None and not en:
		di = "Không có nhóm chất dễ gây dị ứng."
	if di and "ruou" in (tt.get("an_kieng") or []):
		di = di.rstrip(".") + (". Contains alcohol" if en else ". " + CAU_RUOU)
	return {"di_ung": di, "bao_quan": "" if en else chu_bao_quan_khach(tt), "chuan": tt.get("chuan") or 0}


# Số nhỏ là phải giữ lạnh hơn; loại không có ở đây là nhiệt độ phòng.
DO_LANH = {"dong": 0, "mat": 1, KHAC: 2, "mat_8_12": 3}


def lanh_hon(a, b):
	"""THUẦN: cách giữ a có lạnh hơn cách giữ b không."""
	return DO_LANH.get(a, 4) < DO_LANH.get(b, 4)


def gop_size(ds):
	"""THUẦN: (tt, co) chung cho các size của một bánh, khi trang khách chỉ có một đoạn chữ. ds: [(tt, co)] đã có mốc.

	Dị ứng, lẫn vết, rượu gộp mọi size; cách giữ theo size phải giữ lạnh nhất, số giờ lấy mức ngắn nhất."""
	tt = dict(min((x[0] for x in ds), key=lambda t: (DO_LANH.get(t.get("bao_quan"), 4), t["chang"].get("chinh") or 10 ** 6)))
	tt["chang"] = dict(tt["chang"])
	for k in ("chinh", "ngoai_tu", "ngon_nhat"):
		gio = [t["chang"][k] for t, _c in ds if (t["chang"].get(k) or 0) > 0]
		if gio:
			tt["chang"][k] = min(gio)
	# Chữ Khác người gõ (lẫn vết, dặn khách) của size nào cũng phải còn.
	tt["khac"] = dict(tt.get("khac") or {})
	for k in ("vet", "khach"):
		chu = list(dict.fromkeys(t["khac"][k].rstrip(".") for t, _c in ds if (t.get("khac") or {}).get(k)))
		if chu:
			tt["khac"][k] = ", ".join(chu) if k == "vet" else ". ".join(chu)
	co = None if any(c is None for _t, c in ds) else [m for m in MA_DI_UNG if any(m in c for _t, c in ds)]
	tt["vet"] = [m for m in MA_DI_UNG if any(m in (t.get("vet") or []) for t, _c in ds)]
	tt["an_kieng"] = ["ruou"] if any("ruou" in (t.get("an_kieng") or []) for t, _c in ds) else []
	if any(t.get("chuan") for t, _c in ds):
		tt["chuan"] = 1
	return tt, co


def chu_cua(cac_doc, en=False):
	"""THUẦN: {di_ung, bao_quan, chuan} khách đọc từ kết quả doc_mon của các size một bánh. Rỗng khi chưa size nào được chọn."""
	ds = [(d["tt"], co_cho_khach(d["tt"], d["di_ung"])) for d in cac_doc if d["tt"].get("moc")]
	if not ds:
		return {"di_ung": "", "bao_quan": ""}
	return chu_khach(*(ds[0] if len(ds) == 1 else gop_size(ds)), en=en)


def chu_cho_khach(ma, en=False):
	"""{di_ung, bao_quan} của một mã để báo giá hiện. Rỗng khi món chưa được chọn (nơi đó giữ chữ cũ của họ)."""
	try:
		return chu_cua([doc_mon(ma)], en=en)
	except Exception:
		import frappe
		frappe.log_error(frappe.get_traceback(), "an_toan_mon: doc %s" % ma)
		return {"di_ung": "", "bao_quan": ""}
