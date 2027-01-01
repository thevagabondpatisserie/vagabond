"""v1234 Máy đề xuất lịch: soạn ca Nháp cho cả tuần, người phụ trách sửa rồi tự gửi.

Anh Việt chọn 30/12/2026 ("Nút đề xuất + báo ngày bận"), thay Lịch tự chạy chép tuần trước (v955) vì mỗi tuần mỗi
khác. Nhân viên báo ngày không làm được ở Đăng ký ca. Bấm Đề xuất lịch thì máy lấp các ca bộ phận cần người, chia
đều, tránh làm tối rồi sáng hôm sau. Máy KHÔNG gửi lịch, không đụng ca đã xếp tay, ca đã gửi, ca đăng ký đã nhận.
Bấm lại chỉ thay các ca Nháp máy đề xuất mà chưa ai sửa (ô de_xuat). Không đụng cách tính công.
Cửa hàng trả lời cùng ngày: báo ngày bận trễ nhất tối Thứ Sáu tuần trước; tối rồi sáng hôm sau được nhưng nên tránh;
xoay ca sáng tối giữa mọi người; Thu ngân nghỉ thì quản lý ca (MOD) mở ca (công tắc mod_mo của bộ phận).
"""

import datetime
import json
import math
import random

import frappe

from vagabond import bo_phan_chung
from vagabond import cham_cong as cc
from vagabond import tu_lo_lich as tl

DT_BAN = "Vagabond Ngay Ban"
TOAN_TG = "Toàn thời gian"
SO_NGAY_LAM = 6      # người toàn thời gian: sáu ca, nghỉ một ngày
TUAN_NHIN_LAI = 4    # đọc bốn tuần gần nhất để biết ai làm ca nào, ở điểm nào
NGHI_GIUA_CA = 12    # giờ nghỉ nên có giữa hai ca
TRUA = 720


# ------------------------------------------------------------- thuần

def doc_ngay(chu):
	"""THUẦN: danh sách ngày từ ô lưu hoặc từ màn gửi; hỏng thì None."""
	try:
		ds = json.loads(chu) if isinstance(chu, str) else (chu or [])
	except ValueError:
		return None
	if not isinstance(ds, list) or len(ds) > 7:
		return None
	ngay = [cc.ngay(x) if isinstance(x, str) else None for x in ds]
	return None if None in ngay else sorted({str(d) for d in ngay})


def han_ban(tuan):
	"""THUẦN: ngày cuối còn báo được, là Thứ Sáu trước tuần đó (hết ngày)."""
	return cc.dau_tuan(tuan) - datetime.timedelta(days=3)


def kiem_ban(moi, cu, tuan, da_gui, dang_ky):
	"""THUẦN: (lỗi, các ngày sẽ lưu).
	da_gui, dang_ky: các ngày người đó đang có ca đã gửi, đang có ca đăng ký chờ nhận."""
	if moi is None:
		return "Danh sách ngày không đúng. Mở lại màn rồi chọn lại.", None
	trong = {str(tuan + datetime.timedelta(days=i)) for i in range(7)}
	if set(moi) - trong:
		return "Chỉ báo các ngày trong tuần đang xem.", None
	for d in sorted(set(moi) - set(cu or [])):
		ten = cc.ngay(d).strftime("%d/%m")
		if d in da_gui:
			return "Ngày %s bạn đã có ca trong lịch. Mở Lịch làm việc, bấm Nhường ca." % ten, None
		if d in dang_ky:
			return "Ngày %s bạn đang đăng ký ca. Bỏ chọn ca đó, gửi lại đăng ký rồi báo bận." % ten, None
	return "", sorted(moi)


def con_xep(tg, co, tu, den, muc):
	"""THUẦN: số ca còn xếp thêm được cho một người. co: các ca đã có trong tuần, KỂ CẢ ca đã làm trước ngày tu.
	Người toàn thời gian tối đa sáu ca cả tuần (giữ một ngày nghỉ) và không nhiều hơn số ngày còn lại chưa có ca."""
	if not tg:
		return max(0, muc - len(co))
	sau = {str(cc.ngay(r["ngay"])) for r in co if cc.ngay(r["ngay"]) >= tu}
	return max(0, min(SO_NGAY_LAM - len(co), (den - tu).days + 1 - len(sau)))


def _khung(r):
	return cc.khung_ca(r["ngay"], r["gio_vao"], r["gio_ra"])


def phat_sat_nhau(x, y):
	"""THUẦN: mức nên tránh khi một người làm cả hai ca: chồng giờ là không được, nghỉ dưới 12 giờ là nên tránh."""
	(a, b), (c, d) = _khung(x), _khung(y)
	if a < d and c < b:
		return 100000
	return 20 if max(a - d, c - b) < datetime.timedelta(hours=NGHI_GIUA_CA) else 0


def giai(nguoi, cho, gio_tuan, hat="0"):
	"""THUẦN: chia người vào các chỗ của một tuần. Cùng đầu vào thì cùng kết quả.
	nguoi: [{ma, tg, toi_da (số ca thêm nhiều nhất), nhan (tập chỉ số chỗ nhận được), co (các dòng lịch đang có), cuoi_tuan (số ca cuối tuần gần đây)}]
	cho: [{ngay, ca, gio_vao, gio_ra, nghi_giua, can, toi_da, co (số người đã đứng), mod (1: thiếu thì quản lý ca mở thay)}]
	Trả [(ma người, chỉ số chỗ)]. Thứ tự ưu tiên: đủ người mỗi ca; người toàn thời gian đủ số ca; nghỉ đủ giữa hai
	ca; sáng tối đều nhau; người thừa rải đều các ngày; cuối tuần chia đều. Người bán thời gian chỉ lấp chỗ thiếu."""
	ngay = sorted({str(x["ngay"]) for x in cho})
	vi_tri = {d: i for i, d in enumerate(ngay)}
	phut = [tl.phut_lam(x) for x in cho]
	sang = [cc.phut(x["gio_vao"]) < TRUA for x in cho]
	cuoi = [cc.ngay(x["ngay"]).weekday() >= 5 for x in cho]
	canh = {}
	for i, x in enumerate(cho):
		for j, y in enumerate(cho):
			if 0 < abs((cc.ngay(x["ngay"]) - cc.ngay(y["ngay"])).days) == 1:
				canh[i, j] = phat_sat_nhau(x, y)
	o = []      # (người, ngày) còn trống và các chỗ nhận được
	xep = [[None] * len(ngay) for _p in nguoi]
	nen = []
	for p, n in enumerate(nguoi):
		co = [r for r in n["co"] if not r.get("nghi_ca")]
		nen.append({"phut": sum(tl.phut_lam(r) for r in co if cc.dau_tuan(r["ngay"]) == cc.dau_tuan(ngay[0])) if ngay else 0,
			"lech": sum((1 if cc.phut(r["gio_vao"]) < TRUA else -1) for r in co if r.get("gio_vao")),
			"phat": {i: sum(phat_sat_nhau(cho[i], r) for r in co if r.get("gio_vao") and r.get("gio_ra")) for i in n["nhan"]}})
		for d in ngay:
			ds = sorted(i for i in n["nhan"] if str(cho[i]["ngay"]) == d and cho[i]["toi_da"] > cho[i]["co"])
			if ds:
				o.append((p, vi_tri[d], ds))
	if not o:
		return []
	dem = [x["co"] for x in cho]

	def gia_cho(i, k):
		x = cho[i]
		# Thiếu người thì chừa ca mở có quản lý ca đứng thay, không chừa ca đóng.
		return (800 if x.get("mod") else 1000) * max(0, x["can"] - k) + 100000 * max(0, k - x["toi_da"]) + 3 * max(0, k - x["can"]) ** 2

	def gia_nguoi(p):
		n, b = nguoi[p], nen[p]
		ds = [i for i in xep[p] if i is not None]
		tong = b["phut"] + sum(phut[i] for i in ds)
		g = 100000 * (max(0, len(ds) - n["toi_da"]) + (1 if tong > gio_tuan * 60 and ds else 0))
		g += 40 * max(0, n["toi_da"] - len(ds)) if n["tg"] else 15 * len(ds)
		g += 5 * abs(b["lech"] + sum(1 if sang[i] else -1 for i in ds)) + sum(b["phat"][i] for i in ds)
		g += min(n["cuoi_tuan"], 8) * sum(1 for i in ds if cuoi[i])
		for a, c in zip(xep[p], xep[p][1:]):
			if a is not None and c is not None:
				g += canh.get((a, c), 0)
		return g
	gn = [gia_nguoi(p) for p in range(len(nguoi))]

	def thu(doi):
		"""Áp các thay đổi [(người, ngày, chỗ mới)], trả (chênh giá, cách trả lại)."""
		cu = [(p, d, xep[p][d]) for p, d, _m in doi]
		ch, ai = {}, {p for p, _d, _m in doi}
		for p, d, m in doi:
			if xep[p][d] is not None:
				ch[xep[p][d]] = ch.get(xep[p][d], 0) - 1
			if m is not None:
				ch[m] = ch.get(m, 0) + 1
			xep[p][d] = m
		them = sum(gia_cho(i, dem[i] + k) - gia_cho(i, dem[i]) for i, k in ch.items() if k)
		moi = {p: gia_nguoi(p) for p in ai}
		return them + sum(moi[p] - gn[p] for p in ai), cu, ch, moi

	def giu(ch, moi):
		for i, k in ch.items():
			dem[i] += k
		for p, g in moi.items():
			gn[p] = g

	def tra(cu):
		for p, d, m in cu:
			xep[p][d] = m
	rd = random.Random(str(hat))
	theo_ngay, theo_nguoi = {}, {}
	for x in o:
		theo_ngay.setdefault(x[1], []).append(x)
		theo_nguoi.setdefault(x[0], []).append(x)

	def nuoc():
		p, d, ds = rd.choice(o)
		k = rd.random()
		if k < 0.5:
			return [(p, d, rd.choice(ds + [None]))]
		if k < 0.75:   # hai người đổi ca trong một ngày
			p2, _d, ds2 = rd.choice(theo_ngay[d])
			a, b = xep[p][d], xep[p2][d]
			return [(p, d, b), (p2, d, a)] if p2 != p and (b is None or b in ds) and (a is None or a in ds2) else []
		_p, d2, ds2 = rd.choice(theo_nguoi[p])   # một người dời ngày nghỉ
		return [(p, d, None), (p, d2, rd.choice(ds2))] if d2 != d else []
	vong = min(40000, 500 * len(o))
	gia, tot, ban = 0, 0, [list(x) for x in xep]
	for v in range(vong):
		doi = [x for x in nuoc() if xep[x[0]][x[1]] != x[2]]
		if not doi:
			continue
		nong = 300.0 * (0.003 ** (v / float(vong)))
		c, cu, ch, moi = thu(doi)
		if c <= 0 or rd.random() < math.exp(-c / nong):
			giu(ch, moi)
			gia += c
			if gia < tot:
				tot, ban = gia, [list(x) for x in xep]
		else:
			tra(cu)
	return sorted(((nguoi[p]["ma"], i) for p, x in enumerate(ban) for i in x if i is not None), key=lambda y: (y[1], y[0]))


def toi_roi_sang(ds):
	"""THUẦN: các ngày một người vào ca khi mới nghỉ dưới 12 giờ từ ca hôm trước. ds: các dòng lịch của người đó."""
	ds = sorted((r for r in ds if r.get("gio_vao") and r.get("gio_ra")), key=lambda r: _khung(r)[0])
	return [str(cc.ngay(y["ngay"])) for x, y in zip(ds, ds[1:]) if cc.ngay(x["ngay"]) != cc.ngay(y["ngay"]) and phat_sat_nhau(x, y)]


def danh_dau_mod(cho):
	"""THUẦN: đánh dấu ca mở (ca vào sớm nhất) của từng ngày là ca quản lý ca mở thay được khi thiếu người."""
	som = {}
	for x in cho:
		d = str(x["ngay"])
		som[d] = min(som.get(d, 9999), cc.phut(x["gio_vao"]))
	for x in cho:
		x["mod"] = 1 if cc.phut(x["gio_vao"]) == som[str(x["ngay"])] else 0


def vi_sao_trong(dem):
	"""THUẦN: câu nói vì sao một ca còn trống. dem: {lý do: số người}."""
	ds = ["%d người %s" % (dem[k], chu) for k, chu in (("ban", "báo bận hoặc nghỉ"), ("co_ca", "đã có ca hôm đó"), ("du", "đã đủ ca trong tuần"), ("chua_bao", "chưa báo ngày làm được"), ("khac", "chưa từng làm ca này")) if dem.get(k)]
	return ", ".join(ds) if ds else "Bộ phận chưa có người nhận được ca này"


# ------------------------------------------------------------- ngày bận

def _khoa_ban(nv, tuan):
	return "%s|%s" % (tuan, nv)


def ban_tuan(tuan, nvs):
	"""{nhân viên: [ngày]} của những người ĐÃ báo cho tuần này; danh sách rỗng là ngày nào cũng làm được."""
	return {r.nhan_vien: doc_ngay(r.ngay) or [] for r in frappe.get_all(DT_BAN, filters={"tuan": tuan, "nhan_vien": ["in", list(nvs) or [""]]},
		fields=["nhan_vien", "ngay"], limit_page_length=0)}


def ban_trong(d0, d1, nvs):
	"""{nhân viên: [ngày]} các ngày đã báo không làm được từ d0 tới d1."""
	d0, d1 = cc.ngay(d0), cc.ngay(d1)
	ra = {}
	for r in frappe.get_all(DT_BAN, filters={"tuan": ["between", [cc.dau_tuan(d0), d1]], "nhan_vien": ["in", list(nvs) or [""]]}, fields=["nhan_vien", "ngay"], limit_page_length=0):
		ds = [d for d in doc_ngay(r.ngay) or [] if str(d0) <= d <= str(d1)]
		if ds:
			ra.setdefault(r.nhan_vien, []).extend(ds)
	return ra


@frappe.whitelist(methods=["POST"])
def bao_ban(tuan=None, ngay=None):
	"""Nhân viên báo các ngày không làm được của một tuần; danh sách rỗng là tuần đó ngày nào cũng làm được."""
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản này chưa nối với hồ sơ nhân viên.")
	cd = cc._cd()
	if not cd["dang_ky_ca"]:
		frappe.throw("Đăng ký ca đang tắt. Hỏi người phụ trách bộ phận.")
	hn = cc._hom_nay()
	if not cc.ngay(tuan):
		frappe.throw("Chọn tuần cần báo.")
	bd = cc.dau_tuan(tuan)
	if hn > han_ban(bd):
		frappe.throw("Hạn báo ngày bận của tuần này là hết %s. Nhắn người phụ trách bộ phận." % cc.ten_ngay(han_ban(bd)))
	# Khoá người như lúc nhận ca, đăng ký ca: hai máy cùng bấm thì lượt sau thấy lượt trước.
	lich = tl._lich_khoa(hs.nhan_vien, bd)
	ma = _khoa_ban(hs.nhan_vien, bd)
	cu = frappe.db.sql("select name, ngay from `tab" + DT_BAN + "` where name=%s for update", (ma,), as_dict=True)
	dk = frappe.db.sql("select ngay from `tab" + cc.DT_LICH + "` where nhan_vien=%s and ngay between %s and %s and trang_thai=%s for update", (hs.nhan_vien, bd, bd + datetime.timedelta(days=6), cc.DANG_KY))
	loi, ds = kiem_ban(doc_ngay(ngay), doc_ngay(cu[0].ngay) if cu else [], bd,
		{str(cc.ngay(r["ngay"])) for r in lich if r["trang_thai"] in (cc.DA_GUI, cc.CHO_DUYET)}, {str(cc.ngay(r[0])) for r in dk})
	if loi:
		frappe.throw(loi)
	if cu:
		frappe.db.set_value(DT_BAN, ma, {"ngay": json.dumps(ds), "luc": cc._bay_gio()})
	else:
		frappe.get_doc({"doctype": DT_BAN, "khoa": ma, "nhan_vien": hs.nhan_vien, "tuan": bd, "ngay": json.dumps(ds), "luc": cc._bay_gio()}).insert(ignore_permissions=True)
	return {"ngay": ds}


# ------------------------------------------------------------- đề xuất

def _bo_nhap_may(bo_phan, diem, tu, den):
	"""Bỏ các ca Nháp máy đề xuất lần trước mà chưa ai sửa. Đọc có khoá: ca vừa được gửi thì không đụng."""
	ds = frappe.db.sql("select name from `tab" + cc.DT_LICH + "` where bo_phan=%s and ifnull(diem, '')=%s and ngay between %s and %s and trang_thai=%s and de_xuat=1 and vao_luc is null and ra_luc is null for update",
		(bo_phan, diem, tu, den, cc.NHAP))
	for r in ds:
		frappe.delete_doc(cc.DT_LICH, r[0], ignore_permissions=True, force=True)
	return len(ds)


def _nhan_dang_ky(cd, bo_phan, diem, tu, den, pv):
	"""Nhận ca nhân viên đã đăng ký, còn chỗ thì vào Nháp. Trùng giờ, đã nghỉ, đủ người thì để nguyên cho người phụ trách.
	v1363: người đăng ký nhiều ca trùng giờ thì xét sau cùng, vào ca đang thiếu nhiều người nhất trong các ca đó."""
	khai, n = {c["ma"]: c for c in cd["ca"]}, 0
	cho = cc._dk_cho(cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tu, den]], "trang_thai": cc.DANG_KY}))
	trung = cc.dang_ky_trung(cho)

	def thieu(r):
		c = khai.get(r["ca"])
		return cc.so_nguoi_ca(cd, bo_phan, c)[0] - tl.so_dung_ca(cc.ngay(r["ngay"]), bo_phan, r["ca"], diem) if c else 0
	ds, sau = [r for r in cho if r["ma"] not in trung], [r for r in cho if r["ma"] in trung and (r["diem"] or "") == diem]
	while ds or sau:
		if ds:
			r = frappe._dict(ds.pop(0))
		else:
			r = frappe._dict(max(sau, key=thieu))
			sau = [x for x in sau if x["ma"] != r.ma]
		c = khai.get(r.ca)
		if (r.diem or "") != diem or not c:
			continue
		het = cc.so_nguoi_ca(cd, bo_phan, c)[1]
		if (not het and cc.co_so_rieng(cd, bo_phan)) or (het and tl.so_dung_ca(cc.ngay(r.ngay), bo_phan, r.ca, diem) >= het):
			continue
		try:
			cc._nhan_mot(r.name, pv)
			n += 1
		except (frappe.ValidationError, frappe.PermissionError):
			frappe.clear_messages()
	return n


def _cac_cho(cd, bo_phan, diem, tu, den, dung, dem):
	"""Các ca bộ phận cần người trong khoảng ngày, chỉ ca đã có người của bộ phận làm trong bốn tuần qua."""
	khai, ra = {c["ma"]: c for c in cd["ca"]}, []
	for i in range((den - tu).days + 1):
		d = tu + datetime.timedelta(days=i)
		for o in cc.lua_chon_dang_ky(cd, bo_phan):
			c = khai[o["ca"]]
			can, het = cc.so_nguoi_ca(cd, bo_phan, c)
			if o["diem"] == diem and can and o["ca"] in dung:
				ra.append({"ngay": d, "ca": c["ma"], "ten_ca": c["ten"], "gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c["nghi_giua"], "can": can, "toi_da": het, "co": dem.get((str(d), c["ma"]), 0)})
	return ra


def _nguoi(cd, bo_phan, diem, tuan, cho, tu):
	"""(người đưa vào phép chia, {mã: hồ sơ}, tên người bán thời gian chưa báo, tên người chưa có ca nào ở điểm này).
	Người không có ca nào ở điểm trong bốn tuần qua thì không tự xếp: có thể là người quản lý hoặc làm nơi khác."""
	den = tuan + datetime.timedelta(days=6)
	nv = {n["nhan_vien"]: frappe._dict(n) for n in cc._nhan_vien_bp(bo_phan)}
	lich, nghi, bao = tl._lich(nv, tuan, den), tl._nghi(tuan, den, list(nv)), ban_tuan(tuan, nv)
	cu = {}
	for r in cc.dong_lich({"nhan_vien": ["in", list(nv) or [""]], "ngay": ["between", [tuan - datetime.timedelta(days=7 * TUAN_NHIN_LAI), tuan - datetime.timedelta(days=1)]],
			"trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0}):
		cu.setdefault(r.nhan_vien, []).append(r)
	ra, chua, la = [], [], []
	for ma, n in sorted(nv.items()):
		truoc = [r for r in cu.get(ma, []) if (r.diem or "") == diem]
		if not truoc:
			la.append(n.ho_ten)
			continue
		tg = n.loai_nv == TOAN_TG
		co = [r for r in lich[ma] if cc.ngay(r["ngay"]) >= tuan and cc.ngay(r["ngay"]) <= den]
		if not tg and ma not in bao:
			# Đã có ca tuần này (tự nhận, đăng ký) cũng không đoán thêm: người bán thời gian tự nói ngày mình rảnh.
			chua.append(n.ho_ten)
		theo = {}
		for r in truoc:
			theo[cc.dau_tuan(r.ngay)] = theo.get(cc.dau_tuan(r.ngay), 0) + 1
		quen = {r.ca for r in truoc}
		nhan = set() if not tg and ma not in bao else {i for i, x in enumerate(cho) if (tg or x["ca"] in quen) and not tl.ly_do_khong_nhan(x, lich[ma], nghi.get(ma))}
		ra.append({"ma": ma, "tg": tg, "toi_da": con_xep(tg, co, tu, den, max(theo.values())), "nhan": nhan, "co": lich[ma], "nghi": set(map(str, nghi.get(ma) or [])),
			"chua_bao": not tg and ma not in bao, "cuoi_tuan": sum(1 for r in truoc if cc.ngay(r.ngay).weekday() >= 5)})
	return ra, nv, chua, la


def _dem_ly_do(x, i, nguoi, xep, gio_tuan, cho):
	"""THUẦN: đếm vì sao từng người không đứng chỗ x."""
	dem, d = {}, str(x["ngay"])
	for n in nguoi:
		cua = [j for m, j in xep if m == n["ma"]]
		if i in cua:
			continue
		if d in n["nghi"]:
			k = "ban"
		elif any(str(cc.ngay(r["ngay"])) == d for r in n["co"]) or any(str(cho[j]["ngay"]) == d for j in cua):
			k = "co_ca"
		elif n["chua_bao"]:
			k = "chua_bao"
		elif i not in n["nhan"]:
			k = "khac"
		else:
			k = "du"
		dem[k] = dem.get(k, 0) + 1
	return dem


def _mot_bo_phan(cd, bo_phan, diem, tuan, tu, pv):
	bo_phan_chung.khoa(bo_phan)
	den = tuan + datetime.timedelta(days=6)
	bo = _bo_nhap_may(bo_phan, diem, tu, den)
	nhan = _nhan_dang_ky(cd, bo_phan, diem, tu, den, pv)
	ds = [r for r in cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tuan - datetime.timedelta(days=7 * TUAN_NHIN_LAI), den]], "trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0}) if (r.diem or "") == diem]
	nghi, dem = cc.ma_nghi(ds), {}
	for r in ds:
		if r.name not in nghi:
			k = (str(cc.ngay(r.ngay)), r.ca)
			dem[k] = dem.get(k, 0) + 1
	cho = _cac_cho(cd, bo_phan, diem, tu, den, {r.ca for r in ds}, dem)
	if int(((cd.get("bo_phan") or {}).get(bo_phan) or {}).get("mod_mo") or 0):
		danh_dau_mod(cho)
	nguoi, nv, chua, la = _nguoi(cd, bo_phan, diem, tuan, cho, tu)
	gio, khai, da = tl.cai_dat_bp(cd, bo_phan)[1], {c["ma"]: c for c in cd["ca"]}, []
	for ma, i in giai(nguoi, cho, gio, "%s|%s" % (tuan, bo_phan)):
		x = cho[i]
		# Người khác có thể vừa nhận ca, vừa được xếp: kiểm lại bằng phép đọc có khoá rồi mới ghi.
		if tl.so_dung_ca(x["ngay"], bo_phan, x["ca"], diem) >= x["toi_da"] or tl.ly_do_khong_nhan(x, tl._lich_khoa(ma, x["ngay"]), tl._nghi(x["ngay"], x["ngay"], [ma]).get(ma), gio):
			continue
		frappe.db.set_value(cc.DT_LICH, cc.dong_moi(x["ngay"], nv[ma], khai[x["ca"]], diem, cc.NHAP).name, "de_xuat", 1, update_modified=False)
		da.append((ma, i))
	thieu = []
	for i, x in enumerate(cho):
		con = x["can"] - x["co"] - sum(1 for y in da if y[1] == i)
		if con > 0:
			thieu.append({"ten_ca": x["ten_ca"], "ten_ngay": cc.ten_ngay(x["ngay"]), "thieu": con, "mod": x.get("mod") or 0, "vi_sao": vi_sao_trong(_dem_ly_do(x, i, nguoi, da, gio, cho))})
	sat = []
	for n in nguoi:
		moi = {str(cho[i]["ngay"]) for m, i in da if m == n["ma"]}
		ca = [r for r in n["co"] if not r.get("nghi_ca")] + [cho[i] for m, i in da if m == n["ma"]]
		ngay = [d for d in toi_roi_sang(ca) if d in moi or str(cc.ngay(d) - datetime.timedelta(days=1)) in moi]
		if ngay:
			sat.append({"ten": nv[n["ma"]].ho_ten, "ngay": [cc.ngay(d).strftime("%d/%m") for d in ngay]})
	return {"sat": sat, "da": len(da), "bo": bo, "nhan": nhan, "thieu": thieu, "chua_bao": chua if cho else [], "chua_xep": la if cho else [], "co_cho": 1 if cho else 0}


@frappe.whitelist(methods=["POST"])
def de_xuat(tuan=None, diem=None, bo_phan=None, tat_ca=None):
	"""Soạn ca Nháp cho tuần đang xem. Không gửi cho nhân viên; người phụ trách xem, sửa rồi bấm Gửi lịch cả tuần."""
	cc._kiem_quan_ly("xep_lich")
	pv = cc.quan_ly_cua(chuc="xep_lich")
	cd = cc._cd()
	if not diem or diem not in [d["ma"] for d in cd["diem"]]:
		frappe.throw("Chọn điểm làm trước khi đề xuất lịch.")
	ds_bp = cc._bp_ghi(pv, diem, bo_phan, tat_ca)
	for b in ds_bp:
		cc._kiem_pham_vi_xep(diem, b)
	hn = cc._hom_nay()
	bd = cc.dau_tuan(cc.ngay(tuan) or hn)
	tu = max(bd, hn + datetime.timedelta(days=1))
	if tu > bd + datetime.timedelta(days=6):
		frappe.throw("Tuần này không còn ngày nào để xếp. Chọn tuần sau.")
	from vagabond.onboard import _ten_bp
	ra = {"da": 0, "bo": 0, "nhan": 0, "thieu": [], "sat": [], "chua_bao": [], "chua_xep": [], "chua_khai": []}
	for b in sorted(ds_bp):
		r = _mot_bo_phan(cd, b, diem, bd, tu, pv)
		for k in ("da", "bo", "nhan"):
			ra[k] += r[k]
		ten = _ten_bp(b)
		ra["thieu"] += [dict(x, bo_phan=ten) for x in r["thieu"]]
		ra["sat"] += r["sat"]
		ra["chua_bao"] += r["chua_bao"]
		ra["chua_xep"] += r["chua_xep"]
		if not r["co_cho"]:
			ra["chua_khai"].append(ten)
	return ra
