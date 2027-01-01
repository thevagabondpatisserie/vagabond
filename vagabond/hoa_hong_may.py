# -*- coding: utf-8 -*-
"""Máy tự tính hoa hồng cho Sales, Marketing và Quản lý cửa hàng (từ kỳ 01/2027).

Anh Việt 01/01/2027: "sau này máy phụ trách hết nhé", chọn "3 vị trí trước, cả tiệm sau". Luật tính lấy nguyên từ
chính sách anh duyệt 03/12/2026 (docs/de-xuat-chinh-sach-hoa-hong-11-2026.md, mục 3.0 tới 3.3, 3.7, 3.8, 7.1).

Tệp này chỉ có phép THUẦN: nhận số đã gom, trả từng dòng tính và số tiền. Đọc hoá đơn và lập phiếu nằm ở
hoa_hong_lap.py, màn vẫn là phân hệ KPI.
"""
import calendar
import datetime

SALES, MARKETING, CUA_HANG = "hh_sales", "hh_marketing", "hh_cua_hang"
VAI = {SALES: "Sales", MARKETING: "Marketing", CUA_HANG: "Quản lý cửa hàng"}
THEO_QUY = (SALES, MARKETING)
KY_DAU = "2027-01"

# (khoá, nhãn, mức anh duyệt, đơn vị, nhóm). None là chưa khai: máy báo thiếu chứ không đoán. 0 là không có khoản đó.
O = (
	("tran_thang", "Trần hoa hồng thường mỗi tháng", 6000000, "đ", "chung"),
	("tran_mua", "Trần thưởng mùa vụ mỗi mùa", 4000000, "đ", "chung"),
	("sl_pt", "Bánh ổ đặt trước", 3.0, "%", SALES),
	("sl_moc", "Mốc trừ mỗi tháng", 600000000, "đ", SALES),
	("sl_kem", "Món bán kèm đơn bánh ổ", 5.0, "%", SALES),
	("sl_mua", "Bánh theo mùa", 0.3, "%", SALES),
	("mk_moc", "Mốc trừ mỗi tháng", 600000000, "đ", MARKETING),
	("mk_pt_cao", "Bánh ổ, khi quảng cáo còn rẻ", 1.5, "%", MARKETING),
	("mk_qc_re", "Quảng cáo rẻ là tới", 10.0, "%", MARKETING),
	("mk_pt_thap", "Bánh ổ, khi quảng cáo đắt", 0.75, "%", MARKETING),
	("mk_qc_dat", "Quảng cáo đắt là từ", 15.0, "%", MARKETING),
	("mk_qc_duyet", "Quảng cáo mỗi tháng trên mức này phải xin duyệt", 100000000, "đ", MARKETING),
	("mk_app", "App giao hàng", 1.0, "%", MARKETING),
	("mk_km_du", "Khuyến mãi app: hưởng đủ tới", 15.0, "%", MARKETING),
	("mk_km_het", "Khuyến mãi app: hết hưởng từ", 21.0, "%", MARKETING),
	("mk_mua", "Bánh theo mùa", 0.3, "%", MARKETING),
	("ch_pt", "Đơn bánh ổ, bánh theo mùa nhận tại quầy", 5.0, "%", CUA_HANG),
	("ch_sp", "Phần ShopeeFood vượt chỉ tiêu", 1.0, "%", CUA_HANG),
	("ch_sp_ct", "Chỉ tiêu ShopeeFood mỗi tháng", None, "đ", CUA_HANG),
)
NHOM_O = {k: n for k, _t, _v, _d, n in O}
MUC = {k: v for k, _t, v, _d, _n in O}


# ------------------------------------------------------------- ngày, kỳ

def ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def dau_cuoi(ky):
	"""Ngày đầu và ngày cuối của tháng "2027-01"."""
	n, t = int(ky[:4]), int(ky[5:7])
	return datetime.date(n, t, 1), datetime.date(n, t, calendar.monthrange(n, t)[1])


def ky_truoc(ky):
	return (dau_cuoi(ky)[0] - datetime.timedelta(days=1)).strftime("%Y-%m")


def cac_thang_quy(ky):
	"""Các tháng của quý, từ đầu quý tới hết quý."""
	n, t = int(ky[:4]), int(ky[5:7])
	d = (t - 1) // 3 * 3 + 1
	return ["%04d-%02d" % (n, x) for x in (d, d + 1, d + 2)]


def mua_cua(ky):
	"""Mùa của tháng này, để trần mùa vụ tính gộp các tháng của một mùa."""
	n, t = int(ky[:4]), int(ky[5:7])
	if t <= 3:
		return "Tết %d" % n
	if 7 <= t <= 10:
		return "Trung thu %d" % n
	if t >= 11:
		return "Giáng sinh %d" % n
	return "Mùa khác %d" % n


def giao(tu, den, tu2, den2):
	"""Phần chung của hai khoảng ngày, None nếu không có. Đầu trống là không giới hạn."""
	a, b = max(x for x in (tu, tu2) if x), min(x for x in (den, den2) if x)
	return (a, b) if a <= b else None


def trong(d, giu):
	"""Ngày d nằm trong khoảng giữ vị trí (từ, tới hoặc None)."""
	return str(giu[0]) <= str(d)[:10] <= str(giu[1] or "9999")


def so_ngay(k):
	return (k[1] - k[0]).days + 1 if k else 0


# ------------------------------------------------------------- mức và ngày hiệu lực

def muc_cua(ban, ky):
	"""Mức có hiệu lực ở ngày đầu kỳ. ban: [{"tu": "2027-04-01", "muc": {...}}], mỗi bản chỉ ghi ô đã đổi."""
	dau = str(dau_cuoi(ky)[0])
	ra = dict(MUC)
	for b in sorted(ban or [], key=lambda x: str(x.get("tu") or "")):
		if str(b.get("tu") or "") <= dau:
			ra.update({k: v for k, v in (b.get("muc") or {}).items() if k in MUC})
	return ra


def hieu_luc_som_nhat(nhom, hom_nay):
	"""Mức Sales, Marketing và trần chung chỉ đổi từ đầu quý sau, mức khác từ đầu tháng sau (mục 7.1)."""
	d = ngay(hom_nay)
	ky = "%04d-%02d" % (d.year, d.month)
	cuoi = dau_cuoi(ky if nhom == CUA_HANG else cac_thang_quy(ky)[2])[1]
	return cuoi + datetime.timedelta(days=1)


def doi_muc(ban, moi, hom_nay):
	"""Đổi mức: trả (bản mới, các ô đã đổi [(khoá, cũ, mới, ngày hiệu lực)]).

	So với mức sẽ có hiệu lực ở ngày đó, không so với mức hôm nay, nên lưu hai lần không sinh bản trùng. Ô chưa
	khai lần nào thì dùng luôn cho phiếu tháng trước đang chờ góp ý, vì chưa có phiếu nào tính bằng ô đó."""
	d = ngay(hom_nay)
	nay = "%04d-%02d" % (d.year, d.month)
	ra = [dict(b, muc=dict(b.get("muc") or {})) for b in ban or []]
	doi = []
	for k, v in (moi or {}).items():
		if k not in MUC:
			continue
		tu = hieu_luc_som_nhat(NHOM_O[k], d)
		cu = muc_cua(ra, tu.strftime("%Y-%m"))[k]
		if cu == v:
			continue
		if cu is None:
			tu = dau_cuoi(max(ky_truoc(nay), KY_DAU))[0]
		b = next((b for b in ra if b.get("tu") == str(tu)), None)
		if not b:
			b = {"tu": str(tu), "muc": {}}
			ra.append(b)
		b["muc"][k] = v
		for s in ra:  # bản xếp lịch muộn hơn không được trả ô này về mức cũ
			if str(s.get("tu")) > str(tu):
				s["muc"].pop(k, None)
		doi.append((k, cu, v, str(tu)))
	return sorted([b for b in ra if b["muc"]], key=lambda x: x["tu"]), doi


def loi_muc(m):
	"""Các chỗ sai của bộ mức, rỗng là được."""
	ra = []
	for k, t, _v, dv, _n in O:
		v = m.get(k)
		if v is None:
			if MUC[k] is not None:
				ra.append("%s để trống. Không có khoản này thì ghi 0." % t)
			continue
		if v < 0 or (dv == "%" and v > 100):
			ra.append("%s phải từ 0%s." % (t, " tới 100" if dv == "%" else " trở lên"))
	if not ra:
		if m["mk_qc_re"] >= m["mk_qc_dat"]:
			ra.append("Mức quảng cáo rẻ phải nhỏ hơn mức quảng cáo đắt.")
		if m["mk_pt_thap"] > m["mk_pt_cao"]:
			ra.append("Tỷ lệ khi quảng cáo đắt không được cao hơn khi quảng cáo rẻ.")
		if m["mk_km_du"] >= m["mk_km_het"]:
			ra.append("Mức khuyến mãi hưởng đủ phải nhỏ hơn mức hết hưởng.")
	return ra


# ------------------------------------------------------------- xếp hoá đơn

NGUON_DAT = "Pancake"  # đơn đặt trước online, kể cả đơn VGB lên thẳng trong ERP
NGUON_APP = ("GrabFood", "ShopeeFood", "BeFood", "GreenSM Food")
NHOM_BO, NHOM_MUA = "Bánh ổ sinh nhật", "Hộp bánh theo mùa"
# Mọi món khác trong đơn có bánh ổ là món bán kèm, trừ phí giao và hàng sỉ, tiệc.
NHOM_KHONG_KEM = (NHOM_BO, NHOM_MUA, "Dịch vụ Bán hàng", "Bánh Wholesale", "Event - Catering")
MA_PHI_GIAO = "DVBH00001"  # trùng phi_giao.MA_PHI_GIAO, ca kiểm chốt
KHONG_QUAY = ("", "SALES", "SUKIEN")  # khách lấy ở đây không phải đơn của quầy


def bi_loai(hd):
	"""Hoá đơn không tính hoa hồng: tạm tính, huỷ, nội bộ, hàng tặng, hợp đồng (F8)."""
	return any(hd.get(k) not in (None, "", 0, "0") for k in
		("vgb_tam_tinh", "vgb_huy", "vgb_noi_bo", "vgb_qua_tang", "vgb_tang_loai", "custom_hop_dong"))


def xep_hoa_don(hd, mon, diem="", co_bo=None):
	"""Một hoá đơn thành một dòng cho `gom`. mon: [{item_code, item_group, amount}], diem: mã điểm khách tới lấy.

	Giảm giá cả đơn chia đều theo tiền từng món, không chia cho phí giao. Tờ trả hàng mang số âm, cùng phép chia.
	co_bo: tờ trả hàng của đơn có bánh ổ thì món kèm trả lại vẫn bị trừ."""
	hang = [x for x in mon or [] if str(x.get("item_code") or "").strip().upper() != MA_PHI_GIAO]
	tong = sum(float(x.get("amount") or 0) for x in hang)
	giam = float(hd.get("discount_amount") or 0)
	he = min(1.0, max(0.0, (tong - giam) / tong)) if tong else 0.0
	bo = mua = kem = 0.0
	for x in hang:
		t, n = float(x.get("amount") or 0) * he, x.get("item_group") or ""
		if n == NHOM_BO:
			bo += t
		elif n == NHOM_MUA:
			mua += t
		elif n not in NHOM_KHONG_KEM:
			kem += t
	nguon = hd.get("custom_nguon") or ""
	return {"ngay": str(hd.get("posting_date"))[:10], "kenh": "dat" if nguon == NGUON_DAT else "app" if nguon in NGUON_APP else "khac",
		"shopee": 1 if nguon == "ShopeeFood" else 0, "d1": 1 if str(diem or "").upper() not in KHONG_QUAY else 0,
		"bo": bo, "mua": mua, "kem": kem, "co_bo": 1 if (bool(bo) if co_bo is None else co_bo) else 0, "tong": tong * he, "km": tong - tong * he}


# ------------------------------------------------------------- người giữ vị trí

def loi_nguoi(ds):
	"""Các chỗ sai của danh sách người giữ vị trí [{nguoi, vai, tu, den}], rỗng là được."""
	ra, sach = [], []
	for x in ds or []:
		tu, den = ngay(x.get("tu")), ngay(x.get("den"))
		if not x.get("nguoi") or x.get("vai") not in VAI or not tu:
			ra.append("Mỗi dòng cần đủ vị trí, người và ngày bắt đầu.")
			continue
		if x.get("den") and not den:
			ra.append("Ngày kết thúc không đọc được.")
			continue
		if den and den < tu:
			ra.append("Ngày kết thúc phải sau ngày bắt đầu.")
			continue
		sach.append((x, tu, den or datetime.date.max))
	for i, (a, t1, d1) in enumerate(sach):
		for b, t2, d2 in sach[i + 1:]:
			if a["vai"] == b["vai"] and t1 <= d2 and t2 <= d1:
				ra.append("Vị trí %s đang có hai người cùng lúc. Hoa hồng tính trên doanh thu cả tiệm nên mỗi lúc chỉ một người giữ." % VAI[a["vai"]])
			elif a["nguoi"] == b["nguoi"] and t1.strftime("%Y-%m") <= d2.strftime("%Y-%m") and t2.strftime("%Y-%m") <= d1.strftime("%Y-%m"):
				ra.append("Một người mỗi tháng chỉ giữ một vị trí, một lần. Đổi vị trí thì cho bắt đầu từ đầu tháng sau.")
	return list(dict.fromkeys(ra))


def nguoi_cua_ky(ds, ky):
	"""Những người có giữ vị trí trong tháng: [(nguoi, vai, (tu, den))]."""
	dau, cuoi = dau_cuoi(ky)
	ra = []
	for x in ds or []:
		tu, den = ngay(x.get("tu")), ngay(x.get("den"))
		if tu and giao(dau, cuoi, tu, den):
			ra.append((x["nguoi"], x["vai"], (tu, den)))
	return ra


# ------------------------------------------------------------- gom số

O_SO = ("bo_online", "bo_d1", "kem_online", "mua_online", "mua_d1", "app", "app_km", "shopee", "qc")


def gom(hoa_don, quang_cao, tu, den, bo_app=(), hoan_den=None):
	"""Cộng hoá đơn và quảng cáo trong khoảng ngày.

	hoa_don: [{ngay, kenh: dat|app|khac, shopee, d1, bo, mua, kem, tong, km}] đã có VAT, đã trừ giảm giá, không gồm phí
	giao; tờ trả hàng mang số âm. quang_cao: {ngày: tiền}. bo_app: các tháng app giao hàng không
	đạt điều kiện huỷ đơn, điểm đánh giá nên không tính.

	Tờ trả hàng mang `goc` là ngày bán của đơn gốc và luôn trừ vào ngày bán đó, không trừ vào ngày trả: đơn bán lúc nào
	thì thuộc kỳ đó, người giữ lúc đó (F2b). hoan_den: lấy các tờ trả ghi sổ tới hết ngày này, mặc định là `den`."""
	ra = dict.fromkeys(O_SO, 0.0)
	a, b, c = str(tu), str(den), str(hoan_den or den)
	for h in hoa_don or []:
		goc = h.get("goc") or ""
		if not a <= str(goc or h["ngay"])[:10] <= b or (goc and str(h["ngay"])[:10] > c):
			continue
		if h["kenh"] == "app" and str(goc or h["ngay"])[:7] in bo_app:
			continue
		if h["kenh"] == "app":
			ra["app"] += h["tong"]
			ra["app_km"] += h["km"]
			if h.get("shopee"):
				ra["shopee"] += h["tong"]
		elif h["kenh"] == "dat":
			noi = "d1" if h.get("d1") else "online"
			ra["bo_" + noi] += h["bo"]
			ra["mua_" + noi] += h["mua"]
			if h["co_bo"] and noi == "online":
				ra["kem_online"] += h["kem"]
	ra["qc"] = sum(v for d, v in (quang_cao or {}).items() if a <= str(d)[:10] <= b)
	return ra


def giam_deu(x, tu, den, cao, thap):
	"""Tỷ lệ ở mức x: tới `tu` là cao, từ `den` là thấp, ở giữa giảm đều."""
	if x <= tu:
		return cao
	if x >= den:
		return thap
	return cao - (cao - thap) * (x - tu) / (den - tu)


# ------------------------------------------------------------- công thức

def tien(x):
	return "{:,.0f}".format(round(x)).replace(",", ".")


def pt(x):
	return ("%.2f" % x).rstrip("0").rstrip(".").replace(".", ",") + "%"


def _dong(ten, cach, so):
	return {"ten": ten, "cach": cach, "tien": int(round(so))}


def _vuot(ten, so, moc, ty_le):
	if so <= moc:
		return _dong(ten, "%s đ, chưa qua mốc %s đ" % (tien(so), tien(moc)), 0)
	return _dong(ten, "%s x (%s trừ mốc %s)" % (pt(ty_le), tien(so), tien(moc)), ty_le / 100.0 * (so - moc))


def tinh_thuong(vai, so, m, he_moc):
	"""Các khoản thường trước trần. he_moc: số tháng quy đổi của mốc (1 cho tháng đủ, 3 cho quý đủ)."""
	if vai == SALES:
		kem = max(0.0, so["kem_online"])
		return [_vuot("Bánh ổ đặt trước", so["bo_online"], m["sl_moc"] * he_moc, m["sl_pt"]),
			_dong("Món bán kèm đơn bánh ổ", "%s x %s" % (pt(m["sl_kem"]), tien(kem)), m["sl_kem"] / 100.0 * kem)]
	if vai == MARKETING:
		bo = so["bo_online"] + so["bo_d1"]
		# Không bán được bánh ổ mà vẫn chạy quảng cáo thì coi như đắt nhất.
		qc = so["qc"] / bo * 100.0 if bo > 0 else (100.0 if so["qc"] else 0.0)
		r = giam_deu(qc, m["mk_qc_re"], m["mk_qc_dat"], m["mk_pt_cao"], m["mk_pt_thap"])
		d = _vuot("Bánh ổ đặt trước, cả nhận tại quầy", bo, m["mk_moc"] * he_moc, r)
		d["cach"] += ". Quảng cáo %s đ, bằng %s doanh thu bánh ổ" % (tien(so["qc"]), pt(qc))
		niem_yet = so["app"] + so["app_km"]
		km = so["app_km"] / niem_yet * 100.0 if niem_yet > 0 else 0.0
		ra = giam_deu(km, m["mk_km_du"], m["mk_km_het"], m["mk_app"], 0.0)
		a = max(0.0, so["app"])
		return [d, _dong("App giao hàng", "%s x %s. Khuyến mãi %s giá niêm yết" % (pt(ra), tien(a), pt(km)), ra / 100.0 * a)]
	d1 = max(0.0, so["bo_d1"] + so["mua_d1"])
	ra = [_dong("Đơn bánh ổ, bánh theo mùa nhận tại quầy", "%s x %s" % (pt(m["ch_pt"]), tien(d1)), m["ch_pt"] / 100.0 * d1)]
	if m["ch_sp_ct"] is None:
		ra.append(_dong("ShopeeFood vượt chỉ tiêu", "%s đ, chưa khai chỉ tiêu tháng nên chưa tính" % tien(so["shopee"]), 0))
	else:
		ra.append(_vuot("ShopeeFood vượt chỉ tiêu", so["shopee"], m["ch_sp_ct"] * he_moc, m["ch_sp"]))
	return ra


def phieu_cua(truoc, vai, giu, cac):
	"""Phiếu của đúng lần giữ vị trí này trong các tháng `cac`. Rời đi rồi quay lại là hai lần, không trừ lẫn nhau."""
	return [p for p in truoc if p["ky"] in cac and p["vai"] == vai and giao(*dau_cuoi(p["ky"]), *giu)]


def dau_ky_tinh(vai, ky):
	"""Ngày đầu của kỳ quyết toán đang mở: đầu quý với Sales, Marketing, đầu tháng với Quản lý cửa hàng. Đơn bán trước
	ngày này mà trả lại thì không trừ vào doanh thu kỳ này, đi đường thu_hoi."""
	return dau_cuoi(cac_thang_quy(ky)[0] if vai in THEO_QUY else ky)[0]


O_DONG = {SALES: (("bo_online",), ("kem_online",)), MARKETING: (("bo_online", "bo_d1"), ("app",)), CUA_HANG: (("bo_d1", "mua_d1"), ("shopee",))}


def hoan_toi(p):
	"""Phiếu đã trừ các tờ trả hàng ghi sổ tới hết ngày này."""
	return str(p.get("hoan_den") or dau_cuoi(p["ky"])[1])


def thu_hoi(vai, giu, hoa_don, quang_cao, muc, truoc, tu, den):
	"""Hoa hồng phải thu lại vì đơn của kỳ ĐÃ QUYẾT TOÁN bị trả hàng trong khoảng (tu, den]. giu: phần thời gian giữ
	vị trí nằm trong các kỳ đó. truoc: phiếu cũ, để biết đã trả bao nhiêu.

	Mỗi tờ trả hàng thu một lần: hoa hồng đã trả của đơn x tiền hoàn / tiền của đơn (F2c). Hoa hồng tính trên tổng doanh
	thu của kỳ nên phần của từng đơn chia theo tiền: khoản đã trả x tiền đơn / tổng tiền tính khoản đó. Chưa trả thì không
	thu. muc(ky): mức có hiệu lực ở kỳ đó. Thưởng mùa vụ đi đường riêng (thu_hoi_mua)."""
	ky = {}
	for h in hoa_don or []:
		if h.get("goc") and str(tu) < str(h["ngay"])[:10] <= str(den) and trong(h["goc"], giu):
			k = str(h["goc"])[:7]
			ky.setdefault(tuple(cac_thang_quy(k)) if vai in THEO_QUY else (k,), []).append(h)
	tong = 0
	for cac, ds in ky.items():
		cu = phieu_cua(truoc, vai, giu, cac)
		da_tra = sum(p["thuong"] for p in cu)
		if da_tra <= 0:
			continue
		dau, cuoi = dau_cuoi(cac[0])[0], dau_cuoi(cac[-1])[1]
		kt = giao(dau, cuoi, *giu)
		bo = [p["ky"] for p in cu if p.get("app_bo")]
		s = gom(hoa_don, quang_cao, kt[0], kt[1], bo, hoan_toi(cu[-1]))
		dong = tinh_thuong(vai, s, muc(cac[-1]), float(len(cac)) * so_ngay(kt) / so_ngay((dau, cuoi)))
		ca = float(sum(d["tien"] for d in dong))
		for h in ds if ca else []:
			r = gom([h], {}, kt[0], kt[1], bo, den)
			phan = [(d["tien"] / ca, -sum(r[o] for o in os), sum(s[o] for o in os)) for d, os in zip(dong, O_DONG[vai])]
			tong += int(round(sum(da_tra * p * hoan / nen for p, hoan, nen in phan if nen > 0)))
	return tong


def mua_duoc(cac_giu, hoa_don, muc, ten, hoan_den, den):
	"""Thưởng mùa vụ của cả mùa `ten`, trước trần, cộng mọi lần người này giữ Sales, Marketing: trần tính theo người.

	cac_giu: [(vai, (từ, tới))]. Hàng trả tới hết ngày hoan_den trừ vào tháng bán của đơn gốc."""
	tong = 0
	for vai, giu in cac_giu:
		if vai not in THEO_QUY:
			continue
		thang = {}
		for h in hoa_don:
			d = str(h.get("goc") or h["ngay"])[:10]
			if h["kenh"] != "dat" or mua_cua(d) != ten or not trong(d, giu) or (vai == SALES and h["d1"]):
				continue
			if str(h["ngay"])[:10] <= str(hoan_den if h.get("goc") else den):
				thang[d[:7]] = thang.get(d[:7], 0) + h["mua"]
		o = "sl_mua" if vai == SALES else "mk_mua"
		tong += sum(muc(k)[o] / 100.0 * max(0.0, v) for k, v in thang.items())
	return tong


def thu_hoi_mua(cac_giu, hoa_don, muc, truoc, tu, den, mua_nay):
	"""Thưởng mùa vụ phải thu lại của các mùa ĐÃ HẾT, vì hàng trả trong khoảng (tu, den], cùng cách chia như thu_hoi. Mùa
	đang chạy (mua_nay) thì tinh_phieu tính lại cả mùa nên không thu ở đây."""
	tong = 0
	for h in hoa_don or []:
		if not (h.get("goc") and h["mua"] and str(tu) < str(h["ngay"])[:10] <= str(den)) or mua_cua(h["goc"]) == mua_nay:
			continue
		ten = mua_cua(h["goc"])
		cu = [p for p in truoc if mua_cua(p["ky"]) == ten]
		da_tra = sum(p["mua"] for p in cu)
		ca = mua_duoc(cac_giu, hoa_don, muc, ten, hoan_toi(cu[-1]), dau_cuoi(cu[-1]["ky"])[1]) if da_tra > 0 else 0
		if ca > 0:
			tong += int(round(da_tra * mua_duoc(cac_giu, [dict(h, mua=-h["mua"])], muc, ten, den, den) / ca))
	return tong


def cac_thang_mua(ky):
	"""Các tháng của mùa này, từ đầu mùa tới tháng `ky`."""
	ra = [ky]
	while ky[5:7] != "01" and mua_cua(ky_truoc(ky)) == mua_cua(ky):
		ky = ky_truoc(ky)
		ra.insert(0, ky)
	return ra


def dau_mua(ky):
	"""Tháng đầu cần đọc để tính đủ quý và đủ mùa của tháng này. Mùa Trung thu bắt đầu từ quý trước."""
	return min(cac_thang_quy(ky)[0], cac_thang_mua(ky)[0])


def dau_van(truoc):
	"""Các số của phiếu kỳ trước mà phiếu này dựa vào. Đổi một số là phiếu này phải tính lại."""
	return [[p["ky"], p["vai"]] + [int(p.get(k) or 0) for k in ("thuong", "mua", "gt", "no_sau", "app_bo")] + [hoan_toi(p)] for p in truoc]


def tinh_phieu(vai, ky, giu, doc_so, m, truoc=(), gioi_thieu=0, nghi_viec=False, thang_le=False, thu=0, mua_ca=None):
	"""Một phiếu của một người một kỳ.

	giu: (ngày bắt đầu, ngày kết thúc hoặc None) giữ vị trí. doc_so(tu, den): số gom trong khoảng ngày.
	truoc: các phiếu máy tính của người này ở các kỳ trước [{ky, vai, thuong, mua, gt, no_sau}], cũ trước mới sau.
	thang_le: ô thử tính, bỏ phần quyết toán quý. thu: tiền thu lại của các kỳ đã quyết toán (thu_hoi).
	mua_ca: thưởng của cả mùa tới nay trước trần (mua_duoc); None thì cộng từng tháng qua doc_so.
	Trả {dong, hoa_hong, truoc_tran, thuong, mua, no_dau, tru_no, no_sau, quyet_toan, nhac}. None nếu không giữ vị trí."""
	dau, cuoi = dau_cuoi(ky)
	kt = giao(dau, cuoi, giu[0], giu[1])
	if not kt:
		return None
	quy = cac_thang_quy(ky)
	xong = bool(giu[1]) and giu[1] <= cuoi
	quyet = vai in THEO_QUY and not thang_le and (ky == quy[2] or xong)
	nhac = []
	so = doc_so(*kt)
	he = float(so_ngay(kt)) / so_ngay((dau, cuoi))
	gt = float(gioi_thieu or 0)
	if quyet:
		dq, cq = dau_cuoi(quy[0])[0], dau_cuoi(quy[2])[1]
		kq = giao(dq, cq, giu[0], giu[1])
		cu = phieu_cua(truoc, vai, giu, [k for k in quy if k < ky])
		heq = 3.0 * so_ngay(kq) / so_ngay((dq, cq))
		dong = tinh_thuong(vai, doc_so(*kq), m, heq)
		tong, tran = sum(d["tien"] for d in dong), m["tran_thang"] * heq
		da = sum(p["thuong"] for p in cu)
		# Giới thiệu nằm trong trần (3.7): chỉ trả tới phần trần còn lại sau các khoản đã trả trong quý.
		gt = min(gt, max(0.0, tran - da - sum(p["gt"] for p in cu)))
		con = max(0.0, tran - gt - sum(p["gt"] for p in cu))
		for d in dong:
			d["ten"] += " (cả quý)"
		if tong > con:
			dong.append(_dong("Vượt trần quý", "trần %s đ, gồm cả hoa hồng giới thiệu" % tien(tran), con - tong))
		if da:
			dong.append(_dong("Đã tính ở các tháng trước trong quý", ", ".join(p["ky"][5:7] + "/" + p["ky"][:4] for p in cu), -da))
		thuong = int(round(min(tong, con) - da))
	else:
		dong = tinh_thuong(vai, so, m, he)
		tong, tran = sum(d["tien"] for d in dong), m["tran_thang"] * (he if vai in THEO_QUY else 1.0)
		gt = min(gt, tran)
		con = max(0.0, tran - gt)
		if tong > con:
			dong.append(_dong("Vượt trần tháng", "trần %s đ, gồm cả hoa hồng giới thiệu" % tien(tran), con - tong))
		thuong = int(round(min(tong, con)))
	if float(gioi_thieu or 0) > gt:
		nhac.append("Hoa hồng giới thiệu %s đ vượt trần nên chỉ trả %s đ. Phần còn lại chỉ ghi nhận, muốn trả thêm thì giám đốc duyệt thưởng riêng."
			% (tien(float(gioi_thieu)), tien(gt)))
	if he < 1:
		nhac.append("Giữ vị trí %d trên %d ngày của tháng, mốc tính theo số ngày." % (so_ngay(kt), so_ngay((dau, cuoi))))

	# Mùa vụ: tính lại cả mùa tới nay rồi trừ phần đã tính, nên hàng trả lại và trần đều đúng theo mùa. Người đã thôi giữ
	# Sales, Marketing mà mùa chưa hết vẫn qua đây, để hàng trả về sau trừ đúng.
	def mot_thang(x):
		return m["sl_mua" if vai == SALES else "mk_mua"] / 100.0 * max(0.0, x["mua_online"] + (x["mua_d1"] if vai == MARKETING else 0.0))
	mua = 0
	cu_mua = [] if thang_le else [p for p in truoc if mua_cua(p["ky"]) == mua_cua(ky) and p["ky"] < ky]
	da_mua = sum(p["mua"] for p in cu_mua)
	if mua_ca is None:
		if thang_le:
			mua_ca = mot_thang(so) if vai in THEO_QUY else 0
		else:
			khac = sum(p["mua"] for p in cu_mua if p["vai"] != vai or dau_cuoi(p["ky"])[1] < giu[0])
			mua_ca = khac + (sum(mot_thang(doc_so(*giao(*dau_cuoi(k), *giu))) for k in cac_thang_mua(ky) if giao(*dau_cuoi(k), *giu))
				if vai in THEO_QUY else 0)
	duoc_mua = min(mua_ca, m["tran_mua"])
	if vai in THEO_QUY or int(round(duoc_mua - da_mua)):
		d = _dong("Bánh theo mùa (%s)" % mua_cua(ky), "cả mùa tới nay được %s đ%s" % (tien(duoc_mua), ", đã tính %s đ ở các tháng trước" % tien(da_mua) if da_mua else ""),
			duoc_mua - da_mua)
		if mua_ca > duoc_mua:
			d["cach"] += ", chạm trần %s đ một mùa" % tien(m["tran_mua"])
		dong.append(d)
		mua = d["tien"]
	if vai == MARKETING:
		if so["qc"] > m["mk_qc_duyet"]:
			nhac.append("Quảng cáo tháng này %s đ, trên %s đ: xem đã được giám đốc duyệt trước chưa." % (tien(so["qc"]), tien(m["mk_qc_duyet"])))
		if any(d["ten"].startswith("App giao hàng") and d["tien"] for d in dong):
			nhac.append("Khoản app giao hàng cần huỷ đơn không quá 3% và điểm đánh giá từ 4,7. Máy chưa đọc được hai số này, kế toán xem trên app, không đạt thì bấm Bỏ khoản app.")

	no_dau = int(truoc[-1]["no_sau"]) if truoc else 0
	if thu:
		dong.append(_dong("Trả hàng của đơn đã trả hoa hồng kỳ trước", "hoa hồng đã trả của đơn x tiền hoàn / tiền đơn", -thu))
	duoc = thuong + mua - int(thu)
	gt = int(round(gt))
	# Khoản chi thừa trừ vào mọi hoa hồng của kỳ, kể cả giới thiệu (F2d). Trừ hoa hồng trước, thiếu mới trừ giới thiệu.
	rong = duoc + gt - no_dau
	tra, no_sau = max(0, rong), max(0, -rong)
	gt_tra = min(gt, tra)
	hoa_hong = tra - gt_tra
	tru = max(0, duoc) - hoa_hong
	if tru:
		dong.append(_dong("Trừ phần đã chi thừa kỳ trước", "còn phải trừ %s đ" % tien(no_dau), -tru))
	if gt > gt_tra:
		nhac.append("Đã trừ %s đ chi thừa vào hoa hồng giới thiệu, còn trả %s đ." % (tien(gt - gt_tra), tien(gt_tra)))
	if no_sau and nghi_viec and xong:
		nhac.append("Chi thừa %s đ nhưng đã nghỉ việc nên không đòi lại." % tien(no_sau))
		no_sau = 0
	elif no_sau:
		nhac.append("Chi thừa %s đ, trừ dần vào hoa hồng các kỳ sau, không trừ lương." % tien(no_sau))
	return {"vai": vai, "ky": ky, "dong": dong, "hoa_hong": hoa_hong, "truoc_tran": int(round(tong)) + mua,
		"thuong": thuong, "mua": mua, "gt": gt, "gt_tra": gt_tra, "thu": int(thu), "dau_van": dau_van(truoc), "no_sau": no_sau, "quyet_toan": 1 if quyet else 0, "so": {k: int(round(v)) for k, v in so.items()},
		"nhac": nhac}
