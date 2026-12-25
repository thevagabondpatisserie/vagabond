# -*- coding: utf-8 -*-
"""v1039 Bốn số lãi trên màn Hôm nay của giám đốc: phần THUẦN.

Anh Việt 25/12/2026 chọn "Làm cả bốn số": lãi theo món, lãi theo kênh, lương trên doanh thu,
tiền còn đủ chi mấy tuần. Số nào chưa chắc thì chip và dòng ghi nói rõ còn thiếu gì, không giấu.
"""

import re
from collections import Counter

SO_NGAY = 28
# Hai mức của chip "Tin được": phần doanh thu đã có giá vốn trên tổng doanh thu hàng.
PHU_TOT = 90
PHU_TAM = 70
# Món đáng nhắc: chiếm ít nhất 3% doanh thu và lãi thấp hơn mức chung từ 10 điểm.
XEM_DOANH_THU = 3
XEM_THAP_HON = 10
# Đơn lớn bán dưới giá thường: từ 10 cái một dòng, giá dưới 90% giá hay bán nhất.
DON_LON = 10
GIA_THAP = 0.9
# Tiền còn đủ chi: dưới 2 tuần là đỏ, dưới 4 tuần là vàng.
TUAN_DO, TUAN_VANG = 2, 4

TAI_QUAY, ONLINE, SI, KHAC = "Tại quầy", "Đơn online", "Khách sỉ", "Kênh khác"
SAN = ("GrabFood", "ShopeeFood", "BeFood", "GreenSM Food")
# Kênh dưới 1% doanh thu không vẽ thanh: vài đơn lẻ làm tỉ lệ nhảy lung tung.
KENH_NHO = 1

# mã, tên, màn mở khi bấm (khoá vgbGo)
BON = (
	("mon", "Lãi theo món", "GVT"),
	("kenh", "Lãi theo kênh", "GRABLAI"),
	("luong", "Lương trên doanh thu", "TCTL"),
	("tien", "Tiền còn đủ chi", "TCDB"),
)


def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def pt(x):
	"""73.62 -> "73,6%"."""
	return ("%.1f%%" % x).replace(".", ",")


def gon(x):
	"""Tiền viết gọn để liếc: 631100000 -> "631 triệu", 1823500000 -> "1,82 tỷ"."""
	v = _f(x)
	if round(abs(v) / 1e6) >= 1000:
		return ("%.2f" % (v / 1e9)).rstrip("0").rstrip(".").replace(".", ",") + " tỷ"
	return "%d triệu" % round(v / 1e6)


def gia_von_ma(ket, ma_bom, bo_qua=()):
	"""Mã -> giá vốn một đơn vị kho, CHỈ mã có công thức tính được trọn vẹn.

	ket, ma_bom: của gia_von_tam. Công thức thiếu giá một nguyên liệu, vòng, hay số ra bằng 0
	thì bỏ: tính non giá vốn sẽ ra lãi đẹp giả. bo_qua: mã không cần giá (nước máy)."""
	ra = {}
	for ma, bom in (ma_bom or {}).items():
		k = (ket or {}).get(bom)
		if not k or k.get("vong") or k.get("so_ra_loi") or set(k.get("thieu") or ()) - set(bo_qua):
			continue
		if _f(k.get("gia")) > 0:
			ra[ma] = _f(k["gia"])
	return ra


def cong(dong, gia):
	"""Cộng một tập dòng bán: doanh thu, phần đã có giá vốn, tiền vốn, lãi %, độ phủ %."""
	dt = phu = von = 0.0
	for d in dong:
		t = _f(d.get("tien"))
		dt += t
		g = gia.get(d.get("ma"))
		if g is not None:
			phu += t
			von += g * _f(d.get("sl"))
	return {"doanh_thu": dt, "phu": phu, "von": von,
		"lai": (phu - von) / phu * 100 if phu > 0 else None,
		"do_phu": min(100.0, max(0.0, phu / dt * 100)) if dt > 0 else 0.0}


def don_lon_gia_thap(dong):
	"""(số đơn, số cái, tổng cái) của các dòng lớn bán dưới giá hay bán nhất của món."""
	co = [(d, _f(d.get("tien")) / _f(d.get("sl"))) for d in dong if _f(d.get("sl")) > 0 and _f(d.get("tien")) > 0]
	tong = sum(_f(d.get("sl")) for d, _g in co)
	if not co:
		return 0, 0, 0
	dem = Counter(round(g / 1000) for _d, g in co)
	cao = max(dem.values())
	thuong = max(g for g, n in dem.items() if n == cao) * 1000
	lon = [d for d, g in co if _f(d.get("sl")) >= DON_LON and g < thuong * GIA_THAP]
	return len({d.get("hd") for d in lon}), int(round(sum(_f(d.get("sl")) for d in lon))), int(round(tong))


def mon_can_xem(dong, gia, chung):
	"""Món đáng nhắc nhất: trong các món bán nhiều mà lãi thấp hẳn, chọn món hụt nhiều tiền nhất."""
	theo = {}
	for d in dong:
		if d.get("ma") in gia:
			theo.setdefault(d["ma"], []).append(d)
	tong = sum(_f(d.get("tien")) for ds in theo.values() for d in ds)
	hon, chon = 0.0, None
	for ma, ds in theo.items():
		c = cong(ds, gia)
		if c["lai"] is None or tong <= 0 or c["phu"] / tong * 100 < XEM_DOANH_THU or chung - c["lai"] < XEM_THAP_HON:
			continue
		hut = (chung - c["lai"]) * c["phu"]
		if hut > hon:
			hon, chon = hut, {"ma": ma, "ten": ds[-1].get("ten") or ma, "lai": c["lai"], "don_lon": don_lon_gia_thap(ds)}
	return chon


def _dong(ma, **k):
	ten, mo = next((t, m) for x, t, m in BON if x == ma)
	return dict({"ma": ma, "ten": ten, "mo": mo, "so": "", "canh": "", "thanh": [], "ghi": ""}, **k)


def chua_doc(ma):
	return _dong(ma, chip="Chưa đọc được", mau="x", ghi="Số này máy đọc hỏng ở lần tính gần nhất, ba số kia không bị ảnh hưởng.")


def the_mon(dong, gia):
	c = cong(dong, gia)
	if c["lai"] is None:
		return _dong("mon", chip="Chưa có số", mau="x", ghi="%d ngày qua chưa có món nào vừa bán vừa có giá vốn." % SO_NGAY)
	mau = "g" if c["do_phu"] >= PHU_TOT else "y" if c["do_phu"] >= PHU_TAM else "r"
	ghi = []
	x = mon_can_xem(dong, gia, c["lai"])
	if x:
		cau = "Cần xem: %s lãi %d%%" % (x["ten"], round(x["lai"]))
		don, cai, tong = x["don_lon"]
		if don and cai >= tong * 0.2:
			cau += " vì %d đơn lớn (%d trên %d cái) bán dưới giá thường" % (don, cai, tong)
		ghi.append(cau + ".")
	ban = {}
	for d in dong:
		if d.get("ma") not in gia:
			ban[d.get("ma")] = ban.get(d.get("ma"), 0.0) + _f(d.get("tien"))
	thieu = len([m for m, t in ban.items() if t > 0])
	if thieu:
		ghi.append("%d món chưa có giá vốn, chưa tính vào số này." % thieu)
	return _dong("mon", chip="%s %d%%" % ("Tin được" if mau == "g" else "Mới đủ", int(c["do_phu"])), mau=mau, so=pt(c["lai"]),
		canh="còn lại sau tiền nguyên liệu", ghi=" ".join(ghi))


def ten_kenh(nguon):
	"""Nguồn đơn trên hoá đơn -> kênh trên thanh."""
	n = str(nguon or "").strip()
	if n in SAN:
		return n
	if n.startswith("Tại chỗ") or n.startswith("Mang về") or n == "QR tại bàn":
		return TAI_QUAY
	if n in ("Pancake", "Web", "Website"):
		return ONLINE
	return SI if n == "Khách sỉ" else KHAC


def phu_phi(hoa_don, bao_cao):
	"""Báo cáo phí của sàn phủ bao nhiêu % doanh thu hoá đơn trong kỳ.

	hoa_don, bao_cao: {ngày: tiền khách trả}. Lấy số thấp hơn của hai cách đo: theo ngày có báo cáo
	(tổng tiền báo cáo cao hơn hoá đơn không che được ngày thiếu) và theo tiền (một điểm bán có báo
	cáo không thay cho điểm bán kia cùng ngày)."""
	tong = sum(_f(t) for t in hoa_don.values())
	if tong <= 0:
		return 0.0
	ngay = sum(_f(t) for n, t in hoa_don.items() if n in bao_cao)
	return max(0.0, min(100.0, ngay / tong * 100, sum(_f(t) for t in bao_cao.values()) / tong * 100))


def ti_le_phi(so):
	"""Phí sàn cộng quảng cáo trên doanh thu trước thuế, %. None nếu chưa có báo cáo.

	so: {phi, qc, khach_tra (đã gồm thuế), he_so_thue (tiền có thuế chia tiền trước thuế, đọc từ
	chính hoá đơn của kênh, nên đổi mức thuế không phải sửa mã)}."""
	if not so or _f(so.get("khach_tra")) <= 0:
		return None
	hs = _f(so.get("he_so_thue"))
	return (_f(so.get("phi")) + _f(so.get("qc"))) / (_f(so["khach_tra"]) / (hs if hs >= 1 else 1.0)) * 100


def the_kenh(dong, gia, phi):
	"""phi: {tên sàn: dict cho ti_le_phi, thêm do_phu của phu_phi}. Báo cáo phí mới phủ một phần nhỏ
	thì tỉ lệ phí không đại diện cho cả kỳ: nêu tên, không vẽ thanh lãi giả."""
	theo = {}
	for d in dong:
		theo.setdefault(ten_kenh(d.get("nguon")), []).append(d)
	tong = sum(_f(d.get("tien")) for d in dong)
	thanh, chua_phi, thieu_gia, mot_phan, phi_phan = [], [], [], [], []
	for k, ds in theo.items():
		c = cong(ds, gia)
		if k == KHAC or tong <= 0 or c["doanh_thu"] / tong * 100 < KENH_NHO:
			continue
		# Lãi chỉ tính trên phần đã có giá vốn: phủ ít thì con số không đại diện cho kênh, không so được.
		if c["lai"] is None or c["do_phu"] < PHU_TAM:
			thieu_gia.append(k)
			continue
		lai = c["lai"]
		if k in SAN:
			so = (phi or {}).get(k) or {}
			p, phu = ti_le_phi(so), _f(so.get("do_phu"))
			if p is None or phu < PHU_TAM:
				chua_phi.append(k)
				continue
			if phu < PHU_TOT:
				phi_phan.append("%s %d%%" % (k, int(phu)))
			lai -= p
		if c["do_phu"] < PHU_TOT:
			mot_phan.append("%s %d%%" % (k, int(c["do_phu"])))
		thanh.append((lai, k))
	thanh.sort(key=lambda x: (-x[0], x[1]))
	ghi = "Đã trừ nguyên liệu, phí sàn, quảng cáo trên sàn. Chưa trừ phí giao, phí thẻ, quảng cáo Meta."
	if thieu_gia:
		ghi += " Chưa đủ giá vốn nên chưa so: %s." % ", ".join(sorted(thieu_gia))
	if mot_phan:
		ghi += " Mới có một phần giá vốn: %s." % ", ".join(sorted(mot_phan))
	if phi_phan:
		ghi += " Mới có một phần báo cáo phí: %s." % ", ".join(sorted(phi_phan))
	if chua_phi:
		ghi += " Chưa đủ báo cáo phí nên chưa tính: %s." % ", ".join(sorted(chua_phi))
	if not thanh:
		return _dong("kenh", chip="Chưa có số", mau="x", ghi=ghi)
	return _dong("kenh", chip="Tạm tính", mau="y", ghi=ghi,
		thanh=[[k, round(min(100.0, max(0.0, v)), 1), pt(v)] for v, k in thanh])


def _so_thang(t):
	return int(str(t)[5:7])


def the_luong(thang_ds):
	"""thang_ds: các tháng đã hết, mới nhất trước: [{thang, luong, ncc, doanh_thu}].

	Lấy tháng mới nhất đã có lương. Tháng mà hoá đơn đơn vị trả lương chưa về (ncc = 0 trong khi
	tháng khác có) thì bỏ qua, kẻo một khoản thưởng lẻ bị đọc thành lương cả tháng."""
	co_ncc = any(_f(t.get("ncc")) > 0 for t in thang_ds)
	du = [t for t in thang_ds if _f(t.get("doanh_thu")) > 0 and _f(t.get("luong")) > 0 and (_f(t.get("ncc")) > 0 or not co_ncc)]
	if not du:
		return _dong("luong", chip="Chưa có số", mau="x", ghi="Chưa thấy hoá đơn lương hay bút toán lương của ba tháng gần nhất.")
	a = du[0]
	tl = lambda t: _f(t["luong"]) / _f(t["doanh_thu"]) * 100
	canh = "tháng %d là %s" % (_so_thang(du[1]["thang"]), pt(tl(du[1]))) if len(du) > 1 else ""
	ghi = "%s trên %s doanh thu." % (gon(a["luong"]), gon(a["doanh_thu"]))
	if a is not thang_ds[0]:
		ghi += " Tháng %d chưa có hoá đơn lương." % _so_thang(thang_ds[0]["thang"])
	return _dong("luong", chip="Tháng %d" % _so_thang(a["thang"]), mau="b" if a is thang_ds[0] else "y", so=pt(tl(a)), canh=canh, ghi=ghi)


def chu_tuan(t):
	return ("%.1f tuần" % t).replace(".", ",")


def the_tien(so):
	"""so: {tien, chi, so_ngay, no, chua_chot, loi}. tien: None khi chưa có số dư nào.

	tien không gồm tài khoản thấu chi; no là tiền đang nợ thấu chi (số dương)."""
	if so.get("tien") is None:
		return _dong("tien", chip="Chưa có số", mau="x", ghi="Chưa chốt số dư đầu cho tài khoản, két nào. Vào Cài đặt tài chính để chốt.")
	moi_tuan = _f(so.get("chi")) / max(1, int(so.get("so_ngay") or SO_NGAY)) * 7
	if moi_tuan <= 0:
		return _dong("tien", chip="Chưa có số", mau="x", ghi="Chưa thấy khoản chi nào trong %d ngày qua." % SO_NGAY)
	tuan = max(0.0, _f(so["tien"]) / moi_tuan)
	no = _f(so.get("no"))
	con = max(0.0, (_f(so["tien"]) - no) / moi_tuan)
	ghi = []
	if no > 0:
		ghi.append("Trừ %s nợ thấu chi thì còn %s." % (gon(no), chu_tuan(con)))
	thieu = int(so.get("chua_chot") or 0)
	if thieu:
		ghi.append("%d tài khoản, két chưa chốt số dư đầu." % thieu)
	if so.get("loi"):
		ghi.append("%d tài khoản, két chưa đọc được số dư." % int(so["loi"]))
	if thieu or so.get("loi"):
		chip, mau = "Chưa chắc", "r"
	else:
		chip, mau = ("Dưới %d tuần" % TUAN_DO, "r") if con < TUAN_DO else ("Dưới %d tuần" % TUAN_VANG, "y") if con < TUAN_VANG else ("Ổn", "g")
	ghi.append("Mỗi tuần chi khoảng %s." % gon(moi_tuan))
	return _dong("tien", chip=chip, mau=mau, so=chu_tuan(tuan), canh="nếu không bán thêm đồng nào", ghi=" ".join(ghi))


_KY = re.compile(r"(?:\bT|th[aá]ng\s*)(\d{1,2})\s*(?:[/.\-]|n[aă]m)\s*(\d{4})\b", re.I)


def ky_luong(chu, ngay_hd):
	"""Tháng lương của một dòng hoá đơn đơn vị trả lương, "2099-11".

	Đọc "T11/2099", "tháng 11/2099", "tháng 11 năm 2099" trong mô tả. Không có, hoặc tháng ghi
	lệch quá sáu tháng so với ngày hoá đơn, thì là tháng liền trước: hoá đơn về đầu tháng sau."""
	nam, th = int(str(ngay_hd)[:4]), int(str(ngay_hd)[5:7])
	hd = nam * 12 + th - 1
	m = _KY.search(str(chu or ""))
	if m and 1 <= int(m.group(1)) <= 12:
		k = int(m.group(2)) * 12 + int(m.group(1)) - 1
		if 0 <= hd - k <= 6:
			hd = k + 1
	return "%04d-%02d" % ((hd - 1) // 12, (hd - 1) % 12 + 1)
