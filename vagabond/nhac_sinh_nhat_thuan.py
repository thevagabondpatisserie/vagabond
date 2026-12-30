"""Phần THUẦN của nhắc sinh nhật nhiều mốc và gợi ý bánh, Birthday Concierge (v1220, #760 mục 3). Không chạm Frappe."""

import hashlib
import re

MOC_CHUAN = "14, 7, 3, 0"
MOC_XA_NHAT = 30
MOC_TOI_DA = 6
BU_TRE = 2          # việc nền lỡ vài ngày thì mốc đó vẫn được bù trong bấy nhiêu ngày
TRUOC_DIP, SAU_DIP = 3, 7   # đơn nhận bánh trong khoảng này quanh sinh nhật là đơn của dịp đó
KENH_ZALO, KENH_TRANG, KENH_TAT = "Zalo", "Trang thành viên", "Không nhắc"
KENH = (KENH_ZALO, KENH_TRANG, KENH_TAT)
# Khẩu phần theo cỡ của tiệm, chỉ dùng khi Marketing chưa ghi ô Khẩu phần ở Biên tập web.
NGUOI_THEO_CO = {12: (2, 4), 16: (6, 8), 18: (8, 10), 20: (10, 12)}
NGUOI = (0, 4, 8, 12, 20)            # 0 là chưa chọn
NGAN_SACH = (0, 700000, 1000000, 1500000)
SO_GOI_Y = 4
NGAY_TOI_DA = 20     # số ngày một khách thêm được
TEN_DIP_DAI = 40
NGAY_THANG = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def doc_ngay(ngay, thang):
	"""Ngày, tháng khách chọn, None khi không có thật. 29/02 hợp lệ, năm thường nhắc vào 28/02."""
	try:
		n, t = int(ngay), int(thang)
	except (TypeError, ValueError):
		return None
	return (n, t) if 1 <= t <= 12 and 1 <= n <= NGAY_THANG[t - 1] else None


def doc_ten_dip(chu):
	"""Tên dịp khách gõ: một dòng, gọn, để trống thì là Ngày đáng nhớ."""
	x = re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f<>]", " ", str(chu or ""))).strip()
	return x[:TEN_DIP_DAI].strip() or "Ngày đáng nhớ"


def gom_ngay(dong):
	"""Các lần mua bánh nguyên ổ [(ngày mua, tên bánh)] gom theo ngày và tháng: {(ngày, tháng): {nam: [mới nhất trước], banh: tên bánh lần mới nhất}}."""
	ra = {}
	for d, ten in sorted(dong, key=lambda x: str(x[0]), reverse=True):
		o = ra.setdefault((d.day, d.month), {"nam": [], "banh": ten})
		if d.year not in o["nam"]:
			o["nam"].append(d.year)
	return ra


def tach_khoa(khoa):
	"""Khoá tin thành (năm, (ngày, tháng) của ngày khách thêm hoặc None khi là sinh nhật)."""
	p = str(khoa or "").split(":")
	nam = int(p[-1]) if p[-1].isdigit() else 0
	m = re.fullmatch(r"(\d{2})(\d{2})-\d+", p[-2]) if len(p) > 1 else None
	return nam, (int(m.group(1)), int(m.group(2))) if m else None


def doc_moc(chu):
	"""Ô mốc nhắc thành danh sách số ngày giảm dần. Trả (danh sách, câu lỗi)."""
	x = [p for p in re.split(r"[\s,;]+", str(chu or "").strip()) if p]
	if not x:
		return [], "Nhập ít nhất một mốc nhắc, ví dụ 14, 7, 3, 0."
	if any(not re.fullmatch(r"\d{1,2}", p) or int(p) > MOC_XA_NHAT for p in x):
		return [], "Mỗi mốc là số ngày từ 0 tới %d, cách nhau bằng dấu phẩy, ví dụ 14, 7, 3, 0." % MOC_XA_NHAT
	ds = sorted({int(p) for p in x}, reverse=True)
	if len(ds) > MOC_TOI_DA:
		return [], "Tối đa %d mốc nhắc mỗi sinh nhật." % MOC_TOI_DA
	return ds, ""


def viet_moc(ds):
	return ", ".join(str(x) for x in ds)


def moc_cua(con, ds):
	"""Mốc áp cho khách còn `con` ngày tới sinh nhật, None là hôm nay không nhắc. Lỡ ngày thì bù tối đa BU_TRE ngày,
	nhưng không bù khi đã sang mốc sau, và mốc đúng ngày sinh nhật thì chỉ đúng ngày."""
	if con is None or con < 0:
		return None
	m = min((x for x in ds if x >= con), default=None)
	if m is None or m - con > BU_TRE or (con == 0 and m != 0):
		return None
	return m


def cac_con(ds):
	"""Các số ngày còn lại cần quét để không sót mốc nào, kể cả phần bù."""
	return sorted({c for c in range(0, MOC_XA_NHAT + 1) if moc_cua(c, ds) is not None})


def kenh(chon):
	"""Khách chưa chọn thì là Zalo như trước nay (vẫn cần đồng ý nhận tin)."""
	return chon if chon in KENH else KENH_ZALO


def vi_sao_khong(kh, con_lai, da_dat, co_banh, tin_qua=False):
	"""Vì sao KHÔNG nhắc khách này lúc này, rỗng là nhắc được. MỘT phép cho lúc quét, lúc mô phỏng và ngay trước khi gửi."""
	if kh.get("kqc"):
		return "Khách trong Danh sách không quảng cáo."
	k = kenh(kh.get("kenh_nhac"))
	if k == KENH_TAT:
		return "Khách đã chọn không nhắc sinh nhật."
	if k == KENH_TRANG:
		return "Khách chọn chỉ xem nhắc trên trang thành viên."
	if not kh.get("dong_y"):
		return "Khách không còn đồng ý nhận tin Zalo."
	if con_lai is None or con_lai < 0:
		return "Khách đã qua sinh nhật (hoặc ngày nhờ nhắc), hoặc không còn ngày sinh, không gửi lời nhắc muộn."
	if da_dat:
		return "Khách đã đặt bánh cho dịp này: %s." % da_dat
	if tin_qua:
		return "Hôm nay khách đã có tin chúc mừng kèm voucher."
	if not co_banh:
		return "Chưa có bánh nào nhận đặt được cho dịp này."
	return ""


def doi_chung(khach, phan_tram):
	"""Chia nhóm cố định theo khách, cùng khách luôn cùng nhóm."""
	return int(hashlib.sha256(("nhac_sinh_nhat|%s" % khach).encode("utf-8")).hexdigest()[:8], 16) % 100 < int(phan_tram or 0)


def so_nguoi(chu, cm=None):
	"""Ô Khẩu phần "6 - 8 người" thành (6, 8); thiếu thì theo cỡ bánh; không biết thì None."""
	x = [int(n) for n in re.findall(r"\d{1,3}", str(chu or ""))]
	if x:
		return min(x[:2]), max(x[:2])
	try:
		return NGUOI_THEO_CO.get(int(float(cm))) if cm else None
	except (TypeError, ValueError):
		return None


def chon_so(v, cho_phep):
	"""Số khách bấm trên trang, ngoài danh sách thì coi như chưa chọn."""
	try:
		n = int(v)
	except (TypeError, ValueError):
		return 0
	return n if n in cho_phep else 0


def goi_y(ds, nguoi=0, ngan_sach=0, so=SO_GOI_Y):
	"""ds: [{banh, ma, gia, nguoi: (a, b) hoặc None, con}]. Chỉ bánh còn nhận được, trong ngân sách, đủ phần. Mỗi loại bánh một cỡ:
	cỡ vừa đủ người nhất, bằng nhau thì rẻ hơn. Chưa biết khẩu phần thì không hứa đủ người, nên loại khi khách đã chọn số người."""
	tot = {}
	for x in ds:
		if (x.get("con") or 0) <= 0 or not x.get("gia") or (ngan_sach and x["gia"] > ngan_sach):
			continue
		ng = x.get("nguoi")
		if nguoi and (not ng or ng[1] < nguoi):
			continue
		diem = ((ng[1] - nguoi) if nguoi else 0, x["gia"], x["ma"])
		if x["banh"] not in tot or diem < tot[x["banh"]][0]:
			tot[x["banh"]] = (diem, x)
	return [x for _d, x in sorted(tot.values(), key=lambda t: t[0])][:so]


def so_sanh(nhan, dc):
	"""Mỗi nhóm {khach, dat, lai}. Dưới 30 khách mỗi nhóm thì chưa kết luận, không đưa số cho người đọc hiểu nhầm."""
	tl = lambda n: round(n["dat"] * 100.0 / n["khach"], 1) if n["khach"] else 0.0  # noqa: E731
	du = nhan["khach"] >= 30 and dc["khach"] >= 30
	return {"n_nhan": nhan["khach"], "n_dc": dc["khach"], "tl_nhan": tl(nhan), "tl_dc": tl(dc), "du": 1 if du else 0,
		"lai_them": round((nhan["lai"] / nhan["khach"] - dc["lai"] / dc["khach"]) * nhan["khach"]) if du else None}
