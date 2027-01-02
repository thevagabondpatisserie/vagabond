# -*- coding: utf-8 -*-
"""Điểm sáng trong tuần (màn Hôm nay của giám đốc): phép tính THUẦN, không chạm Frappe.

Tuần là bảy ngày trọn, từ thứ Sáu tới hết thứ Năm, để sáng thứ Sáu có báo cáo.
"""

import datetime

THU = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
THU_GON = ("T2", "T3", "T4", "T5", "T6", "T7", "CN")
KIEU = ("pho", "vutru", "tau")
# Đơn rất lớn: từ 30 triệu và từ 5% tiền bán của tuần đó.
LON_TIEN, LON_PHAN = 30000000.0, 0.05
LECH_DANG_NOI = 10
VIEC_IT_NHAT, VIEC_TOT = 10, 0.9


def _ngay(x):
	return x if type(x) is datetime.date else datetime.datetime.strptime(str(x)[:10], "%Y-%m-%d").date()


def khoang(hom):
	"""(đầu, cuối) của tuần gần nhất đã trọn: thứ Sáu tới thứ Năm. Hôm nay thứ Sáu thì tuần vừa hết hôm qua."""
	d = _ngay(hom)
	den = d - datetime.timedelta(days=(d.weekday() - 4) % 7 + 1)
	return den - datetime.timedelta(days=6), den


def truoc(tu):
	return _ngay(tu) - datetime.timedelta(days=7), _ngay(tu) - datetime.timedelta(days=1)


def tuan_so(den):
	return _ngay(den).toordinal() // 7


def dm(d):
	return "%02d/%02d" % (_ngay(d).day, _ngay(d).month)


def phan_tram(nay, cu):
	"""Phần trăm tăng, làm tròn; None khi tuần trước không có gì để so."""
	return int(round((nay - cu) * 100.0 / cu)) if cu > 0 else None


def so_voi(nay, cu):
	p = phan_tram(nay, cu)
	if p is None:
		return ""
	return "Bằng tuần trước" if p == 0 else "%s %d%% so với tuần trước" % ("Tăng" if p > 0 else "Giảm", abs(p))


def don_lon(hd):
	"""Các hoá đơn rất lớn trong tuần. hd: [tiền từng hoá đơn]."""
	nguong = max(LON_TIEN, LON_PHAN * sum(hd))
	return [t for t in hd if t >= nguong]


def cau_don_lon(nay, cu):
	"""Đơn rất lớn làm lệch phép so thì nói ra, không để một con số phần trăm đánh lừa. nay, cu: [tiền từng hoá đơn]."""
	a, b = don_lon(nay), don_lon(cu)
	goc, bo = phan_tram(sum(nay), sum(cu)), phan_tram(sum(nay) - sum(a), sum(cu) - sum(b))
	if not (a or b) or goc is None or bo is None or abs(goc - bo) < LECH_DANG_NOI:
		return ""
	co = ["%s có %d đơn rất lớn, cộng %s triệu" % (ten, len(x), nghin(round(sum(x) / 1e6))) for ten, x in (("Tuần này", a), ("Tuần trước", b)) if x]
	co = co[0] + ("; " + co[1][0].lower() + co[1][1:] if len(co) > 1 else "")
	return "%s. Không tính các đơn đó thì tuần này %s." % (co, "bằng tuần trước" if bo == 0 else "%s %d%%" % ("tăng" if bo > 0 else "giảm", abs(bo)))


def nghin(n):
	return "{:,}".format(int(n)).replace(",", ".")


def banh_tang(nay, cu, bo=()):
	"""Ba bánh có tiền bán tăng thêm nhiều nhất. nay, cu: dòng món [{ma, ten, sl, tien}]; bo: mã không phải bánh."""
	def gom(ds):
		ra = {}
		for d in ds:
			if d["ma"] in bo:
				continue
			o = ra.setdefault(d["ma"], {"ten": d["ten"], "sl": 0.0, "tien": 0.0})
			o["sl"] += float(d["sl"] or 0)
			o["tien"] += float(d["tien"] or 0)
			o["ten"] = d["ten"] or o["ten"]
		return ra
	a, b, khong = gom(nay), gom(cu), {"sl": 0.0, "tien": 0.0}
	ds = sorted(((v["tien"] - b.get(k, khong)["tien"], k) for k, v in a.items() if v["sl"] > 0), key=lambda x: (-x[0], x[1]))
	ra = []
	for tang, k in ds[:3]:
		if tang <= 0:
			break
		ten = a[k]["ten"] or k
		t = ten.lower().replace("û", "u")
		ra.append({"ma": k, "ten": ten, "sl": int(round(a[k]["sl"])), "cu": max(0, int(round(b.get(k, khong)["sl"]))),
			"hinh": "khuc" if "buche" in t or "khúc cây" in t else ""})
	return ra


def viec_tot(ds):
	"""Hai bộ phận làm gần đủ việc trong ca. ds: [{bo_phan, xong, tong}]."""
	co = [x for x in ds if x["bo_phan"] and x["tong"] >= VIEC_IT_NHAT and x["xong"] >= VIEC_TOT * x["tong"]]
	return sorted(co, key=lambda x: (-x["xong"] / float(x["tong"]), -x["tong"], x["bo_phan"]))[:2]


def quen10(quen, khach):
	return int(round(10.0 * quen / khach)) if khach else 0


def dung(tu, den, r):
	"""Ghép số thô thành thứ màn cần vẽ. None khi tuần không bán được gì (nghỉ Tết).
	r: hd, hd_cu ([(ngày, tiền)]); banh, khach, khach_cu, quen, gg, gg_cu, gg_tra_loi, sao, sao_cu, giao ({ngày: số}), giao_cu, tin, tin_cu, viec."""
	tu, den = _ngay(tu), _ngay(den)
	theo = {}
	for ngay, tien in r["hd"]:
		theo[str(ngay)[:10]] = theo.get(str(ngay)[:10], 0.0) + float(tien or 0)
	tong, tong_cu = sum(theo.values()), sum(float(t or 0) for _n, t in r["hd_cu"])
	if tong <= 0:
		return None
	ngay = []
	for i in range(7):
		d = tu + datetime.timedelta(days=i)
		ngay.append({"thu": THU_GON[d.weekday()], "ngay": dm(d), "t": round(max(0.0, theo.get(str(d), 0.0)) / 1e6, 2)})
	dinh = max(range(7), key=lambda i: (ngay[i]["t"], -i))
	d = tu + datetime.timedelta(days=dinh)
	nhin = ["Bán nhiều nhất là %s %s, chiếm %d%% cả tuần." % (THU[d.weekday()][0].lower() + THU[d.weekday()][1:], dm(d), round(ngay[dinh]["t"] * 1e8 / tong))]
	lon = cau_don_lon([float(t or 0) for _n, t in r["hd"]], [float(t or 0) for _n, t in r["hd_cu"]])
	giao = {str(k)[:10]: int(v) for k, v in r["giao"].items()}
	gd = max(sorted(giao), key=lambda k: giao[k]) if giao else ""
	return {"tu": str(tu), "den": str(den), "tuan": tuan_so(den), "kieu": KIEU[tuan_so(den) % len(KIEU)],
		"khoang": "Từ thứ Sáu %s tới thứ Năm %s" % (dm(tu), dm(den)), "dt": nghin(round(tong / 1e6)), "so_voi": so_voi(tong, tong_cu),
		"ngay": ngay, "dinh": dinh, "banh": r["banh"], "sao": r["sao"], "sao_cu": r["sao_cu"], "gg": r["gg"], "gg_het": int(r["gg"] > 0 and r["gg_tra_loi"] >= r["gg"]),
		"khach": r["khach"], "khach_cu": r["khach_cu"], "quen10": quen10(r["quen"], r["khach"]),
		"giao": sum(giao.values()), "giao_cu": r["giao_cu"], "giao_dinh": giao.get(gd, 0), "giao_ngay": dm(gd) if gd else "",
		"tin": r["tin"], "tin_cu": r["tin_cu"], "viec": viec_tot(r["viec"]), "nhin": nhin + ([lon] if lon else [])}


def soan_nhom(d, khen=""):
	"""(tiêu đề, các dòng) tin gửi nhóm Ban giám đốc. Phần nào không có số thì bỏ dòng. d: kết quả của dung()."""
	cu = lambda n: ", tuần trước %s" % nghin(n) if n else ""
	ra = ["Doanh thu %s triệu%s" % (d["dt"], ", " + d["so_voi"][0].lower() + d["so_voi"][1:] if d["so_voi"] else "")] + list(d["nhin"])
	if d["banh"]:
		ra.append("Bánh tăng mạnh nhất: " + "; ".join("%s %s cái%s" % (b["ten"], nghin(b["sl"]), " (tuần trước %s)" % nghin(b["cu"])) for b in d["banh"]))
	if khen:
		ra.append("Khách viết trên Google: \"%s\"" % khen)
	if d["sao"]:
		ra.append("%s đánh giá 5 sao%s" % (nghin(d["sao"]), cu(d["sao_cu"])))
	if d["khach"]:
		ra.append("%s khách mua%s%s" % (nghin(d["khach"]), cu(d["khach_cu"]), ". Cứ 10 khách thì khoảng %d khách quen" % d["quen10"] if d["quen10"] else ""))
	if d["giao"]:
		ra.append("%s đơn đã giao xong%s" % (nghin(d["giao"]), cu(d["giao_cu"])))
	if d["tin"]:
		ra.append("%s tin Sales trả lời khách%s" % (nghin(d["tin"]), cu(d["tin_cu"])))
	if d["viec"]:
		ra.append("Việc trong ca làm xong: " + "; ".join("%s %d/%d" % (v["bo_phan"], v["xong"], v["tong"]) for v in d["viec"]))
	return "Điểm sáng trong tuần, %s" % (d["khoang"][0].lower() + d["khoang"][1:]), ra
