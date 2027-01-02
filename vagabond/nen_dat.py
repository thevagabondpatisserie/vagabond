# -*- coding: utf-8 -*-
"""Nên đặt bao nhiêu, cho mọi món cần mua (anh Việt chọn 30/12/2026: "Làm luôn, vượt thì chỉ nhắc").

Một cửa cho mọi chỗ đặt hàng: `tinh`. Hộp, cup, túi của bánh mùa tính tới hết mùa, ngay trong tệp này. Mọi món
khác tính theo mức dùng thật, ở nen_dat_deu.py.

Mùa nào hộp cũng in dư vì lúc đặt không ai thấy một con số chung: người thì nói kho đếm thiếu, người thì
nói không kịp đếm. Tệp này là MỘT phép tính, mọi chỗ đặt đều đọc (Gom yêu cầu mua, Xác nhận đơn mua, duyệt
phần giao dư, In lại mẫu, ghi sổ đơn trên Desk):

  Nên đặt = Cần tới hết mùa - Có ở mọi kho - Đang về kịp mùa, và không quá phần dùng sau ngày hàng về.

KHÔNG chặn đơn nào. Đặt vượt thì người đặt chọn lý do, đơn mua giữ số hệ thống tính, lý do, tên người đặt.
Có người xin thêm thì hệ thống tự mở phiếu kiểm kê đúng vài mã đó ở từng kho đang giữ.

Hộp không bị trừ kho khi bán (công thức bánh thường chỉ có cup), nên tồn trên sổ của kho bán là số ảo.
"Có" vì vậy tính bằng: số đếm gần nhất, cộng trừ nhập xuất sau đó, trừ số bánh đã giao sau đó.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import json
import math

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

EPS = 0.0001
# Các kho bán đếm cách nhau quá chừng này ngày thì không ghép thành một lần đếm.
LECH_DEM_NGAY = 3
# Đã đếm trong chừng này ngày thì có người xin thêm cũng không mở phiếu đếm mới.
DEM_CON_MOI_NGAY = 2
# Bánh ra khỏi tiệm trong khoảng giờ này (từ, tới). Đếm ngoài khoảng này thì biết chắc bánh trong ngày đã đi hay chưa.
# Giao ít hơn số này thì chưa đủ để nói bao bì dùng ít hơn bánh.
IT_NHAT_SO_SANH = 30
GIO_GIAO = (8, 21)
# Mùa hết chưa quá chừng này ngày thì lượng dùng dịp đó còn nằm trong số đo 90 ngày của hàng quanh năm (nen_dat_deu.py).
MUA_VUA_HET_NGAY = 90
KHAC = "Khác"
LY_DO = [
	{"k": "Có đơn lớn sắp tới", "mo_ta": "Đơn công ty hoặc sự kiện chưa lên hệ thống"},
	{"k": "Nhà cung cấp có số đặt tối thiểu", "mo_ta": "Đặt ít hơn thì không nhận hoặc giá cao"},
	{"k": "Mua trữ, giá đang tốt", "mo_ta": "Sắp tăng giá, sắp nghỉ lễ hoặc hàng khó mua"},
	{"k": "Hàng đang có bị hỏng, sai mẫu", "mo_ta": "Có trong kho nhưng không dùng được"},
	{"k": "Để dành mùa sau", "mo_ta": "Mẫu không ghi năm, dùng lại được"},
	{"k": KHAC, "mo_ta": "Tự ghi lý do"},
]
O_LY_DO, O_AI = "vgb_vuot_ly_do", "vgb_vuot_nguoi"
O_NEN, O_GIAI = "vgb_nen_dat", "vgb_nen_dat_vi"

TRUONG_MOI = {
	"Purchase Order": [
		{"fieldname": O_LY_DO, "label": "Lý do đặt vượt số hệ thống tính", "fieldtype": "Data", "insert_after": "schedule_date",
			"allow_on_submit": 1, "no_copy": 1, "description": "Có món đặt nhiều hơn số hệ thống tính. Chỉ để tra lại, không chặn đơn."},
		{"fieldname": O_AI, "label": "Người đặt vượt", "fieldtype": "Data", "insert_after": O_LY_DO, "read_only": 1, "no_copy": 1},
	],
	"Purchase Order Item": [
		{"fieldname": O_NEN, "label": "Hệ thống tính nên đặt", "fieldtype": "Float", "insert_after": "vgb_giao_cho", "read_only": 1,
			"no_copy": 1, "description": "Theo đơn vị kho, tính lúc xác nhận đơn."},
		{"fieldname": O_GIAI, "label": "Vì sao ra số này", "fieldtype": "Small Text", "insert_after": O_NEN, "read_only": 1, "no_copy": 1},
	],
	"Chi Tiet Kiem Ke": [
		{"fieldname": "vgb_tren_banh", "label": "Đang đựng bánh chưa bán", "fieldtype": "Float", "insert_after": "so_luong",
			"description": "Hộp, cup đã dùng cho bánh còn nằm ở tiệm. Không cộng vào số đếm để ghi sổ."},
	],
}


_LON = {"gram": ("g", "kg"), "g": ("g", "kg"), "gam": ("g", "kg"), "gr": ("g", "kg"),
	"ml": ("ml", "lít"), "millilitre": ("ml", "lít"), "milliliter": ("ml", "lít"), "mililit": ("ml", "lít")}


# ================================================================== THUẦN


def _n(v):
	v = flt(v)
	return ("{:,.0f}".format(v) if abs(v - round(v)) < 1e-6 else "{:,.1f}".format(v)).replace(",", " ").replace(".", ",").replace(" ", ".")


def chu_so(v, dvt):
	"""Số kèm đơn vị cho người đọc: từ 1.000 gram thì ghi kg, như hàm kl của app. THUẦN."""
	nho, lon = _LON.get(str(dvt or "").strip().lower(), (str(dvt or "").lower(), ""))
	if lon and abs(flt(v)) >= 1000:
		return "%s %s" % (_n(round(flt(v) / 1000, 1)), lon)
	return ("%s %s" % (_n(round(flt(v), 0 if lon else 1)), nho)).strip()


def _ngay(d):
	return getdate(d).strftime("%d/%m")


def _ten_mua(m):
	"""Tên mùa đứng sau chữ "Mùa", "Bánh": bỏ chữ Mùa đã có sẵn trong tên. THUẦN."""
	t = " ".join(str(m.ten_mua or m.name).split())
	return t[4:] if t.lower().startswith("mùa ") else t


def gop_lich(dong):
	"""{bánh: {ngày: {"chot", "cho"}}} từ lịch các mùa. THUẦN.
	Một ngày nằm trong hai mùa (Giáng sinh, Tết) thì cùng một đơn hiện ở cả hai: lấy số lớn, không cộng.
	dong: [{mua, ma_hang, ngay, so_luong (đơn đã chốt), don_khac (quầy, sàn), cho_chot}]."""
	tung = {}
	for r in dong or []:
		if not r.get("ma_hang") or not r.get("ngay"):
			continue
		o = tung.setdefault((r["ma_hang"], getdate(r["ngay"])), {}).setdefault(r.get("mua"), [0, 0])
		o[0] += cint(r.get("so_luong")) + cint(r.get("don_khac"))
		o[1] += cint(r.get("cho_chot"))
	ra = {}
	for (ma, ngay), cac_mua in tung.items():
		chot, cho = max(cac_mua.values(), key=lambda x: (sum(x), x[0]))
		ra.setdefault(ma, {})[ngay] = {"chot": max(0, chot), "cho": max(0, cho)}
	return ra


def lich_ruot(dong, hop):
	"""Dòng lịch của hộp quà đổi thành dòng lịch của bánh nằm trong hộp, mã là (bánh, hộp). THUẦN.
	Mỗi mùa một định mức, nên nhân theo mùa của chính dòng đó. hop: {bánh: {hộp quà: {mùa: số bánh một hộp}}}."""
	return [dict(r, ma_hang=(b, r["ma_hang"]), **{k: cint(cint(r.get(k)) * sl) for k in ("so_luong", "don_khac", "cho_chot")})
		for r in dong for b, cac_hop in hop.items() for sl in [(cac_hop.get(r["ma_hang"]) or {}).get(r.get("mua"))] if sl]


def cong_trong_hop(giao, banh, cac_hop):
	"""Lịch của bánh lẻ cộng phần nằm trong các hộp quà. THUẦN. giao: kết quả gop_lich, có cả dòng của lich_ruot."""
	ra = {ng: dict(o) for ng, o in (giao.get(banh) or {}).items()}
	for hop in cac_hop or []:
		for ng, o in (giao.get((banh, hop)) or {}).items():
			x = ra.setdefault(ng, {"chot": 0, "cho": 0})
			x["chot"] += o["chot"]
			x["cho"] += o["cho"]
	return ra


def banh_va_hop(lien, hop, mua):
	"""({bánh: số cái một bánh}, {bánh: [hộp quà phải tính thêm]}) của một mã bao bì. THUẦN. mua: các mùa đang tính.

	Công thức của hộp quà bung ra đã gồm cup của bánh bên trong, nên hộp quà đã có mặt thì không cộng lần nữa. Phần
	suy ra từ cùng bộ chỉ biết số cái một bánh, không biết số cái một hộp quà, nên tính theo bánh bên trong hộp."""
	banh = dict(lien["banh"])
	trong = set(banh) if lien["nguon"] == "cong_thuc" else set(lien.get("trong_hop") or ())
	if lien["nguon"] == "bo":
		for h in sorted(trong):
			if any(m in mua for b in trong if b != h for m in hop.get(b, {}).get(h, {})):
				banh.pop(h, None)
	return banh, {b: [h for h in sorted(hop.get(b, {})) if h not in banh] if b in trong else [] for b in banh}


def da_giao(lich, tu, hom_nay):
	"""Số bánh đã giao từ thời điểm `tu` tới hết hôm qua. THUẦN.
	Đếm buổi chiều thì bánh giao trong ngày đếm đã đi rồi; đếm buổi sáng thì chưa đi. Đơn của hôm nay nằm bên Cần."""
	tu = tu if isinstance(tu, datetime.datetime) else datetime.datetime.combine(getdate(tu), datetime.time())
	dau = tu.date() if tu.hour < 12 else tu.date() + datetime.timedelta(days=1)
	return sum(o["chot"] for ng, o in (lich or {}).items() if dau <= ng < hom_nay)


def giao_ngay_dem(cac_moc, so_ngay):
	"""[(ngày, số)] bao bì đi theo bánh đúng ngày đếm, khi đếm giữa giờ giao. THUẦN. so_ngay(ngày): số đi trong ngày đó.
	Lịch chỉ có ngày giao, không có giờ bánh rời tiệm, nên không biết phần này đi trước hay sau lúc đếm (góp ý PR 1275)."""
	ngay = sorted({luc.date() for luc in cac_moc if GIO_GIAO[0] <= luc.hour < GIO_GIAO[1]})
	return [(ng, so) for ng, so in ((ng, flt(so_ngay(ng))) for ng in ngay) if so > EPS]


def nhip_ban(lich, hom_nay):
	"""Số bánh một ngày: lớn hơn giữa trung bình 3 ngày và 7 ngày vừa qua. THUẦN."""
	def tb(n):
		return sum((lich.get(hom_nay - datetime.timedelta(days=i)) or {}).get("chot", 0) for i in range(1, n + 1)) / float(n)
	return max(tb(3), tb(7)) if lich else 0.0


def can_banh(lich, mua, du_ban, hom_nay, tu_ngay=None, keo_sang=False):
	"""Còn phải giao bao nhiêu bánh từ `tu_ngay` (trống là hôm nay) tới hết mùa. None khi chưa có gì để tính. THUẦN.

	mua: (ngày đầu, ngày cuối). Lấy số lớn hơn giữa đơn khách đã đặt và dự kiến. Dự kiến: nửa đầu mùa tin dự
	bán; nửa sau lấy số nhỏ hơn giữa phần dự bán còn lại và nhịp bán thật; đã bán quá dự bán hay chưa nhập dự
	bán thì theo nhịp bán.
	keo_sang: bánh của mùa vừa hết bán tiếp sang mùa này. Chưa nhập dự bán thì chỉ tính đơn đã đặt: nhịp bán đo được
	là của dịp cao điểm trước, nhân tới hết mùa sau thì ra số in dư."""
	lich = lich or {}
	dau, cuoi = getdate(mua[0]), getdate(mua[1])
	goc = max(hom_nay, dau)
	tu = max(getdate(tu_ngay) if tu_ngay else goc, goc)
	dat = sum(o["chot"] + o["cho"] for ng, o in lich.items() if ng >= (max(getdate(tu_ngay), hom_nay) if tu_ngay else hom_nay))
	con_ngay, tong_ngay = max(0, (cuoi - tu).days + 1), max(1, (cuoi - goc).days + 1)
	da = sum(o["chot"] for ng, o in lich.items() if dau <= ng < hom_nay)
	if keo_sang and not du_ban:
		return {"so": dat, "dat": dat, "cach": "keo_sang"}
	nhip = nhip_ban(lich, hom_nay)
	con = None if du_ban is None else max(0, du_ban - da)
	if con and (goc - dau).days * 2 <= (cuoi - dau).days:
		cach, du = "du_ban", con
	elif con and da:
		du = min(con, nhip * tong_ngay)
		cach = "du_ban" if du == con else "nhip"
	elif con or (con == 0 and not nhip):
		cach, du = "du_ban", con
	elif nhip:
		cach, du = "nhip", nhip * tong_ngay
	else:
		if not dat:
			return None
		cach, du = "don", 0
	return {"so": max(dat, du * con_ngay / float(tong_ngay)), "dat": dat, "cach": cach}


def co_trong_kho(kho, giao_tu, kho_goc):
	"""Số còn lại thật ở mọi kho, gồm cả hộp đang đựng bánh chưa bán. THUẦN. Trả (có, mốc đếm hoặc None).

	kho: {tên kho: {"ton": tồn trên sổ, "dem": None hay {"luc", "so" (rời cộng đang đựng bánh)},
	  "dong": [(lúc, lượng, loại)] sổ kho của kho đó, loại: "dung" là dùng cho bánh hay bán, "dem" là điều
	  chỉnh kiểm kê, "dau" là tồn đầu kỳ (lượng là số đặt), "" là nhập xuất thường}}.
	giao_tu(lúc hoặc None): số bao bì đã đi theo bánh từ lúc đó (None là từ đầu).

	Kho đã đếm: số đếm cộng nhập xuất sau đó, không trừ phần dùng cho bánh, vì phần đó được trừ một lần khi
	bánh giao đi. Các kho bán phải cùng được đếm trong vài ngày thì số đếm mới dùng được; kho còn hàng mà
	chưa đếm thì đi từ đầu: mọi thứ đã nhận trừ mọi bánh đã giao."""
	kho = kho or {}
	ban = {k: o for k, o in kho.items() if k != kho_goc}
	con_hang = [o for o in ban.values() if flt(o.get("ton")) > EPS]
	moc = [o["dem"]["luc"] for o in ban.values() if o.get("dem")]
	du_dem = bool(moc) and all(o.get("dem") for o in con_hang) and (max(moc) - min(moc)).days <= LECH_DEM_NGAY
	goc = kho.get(kho_goc) or {}
	co_ban = any(o.get("dong") or flt(o.get("ton")) > EPS for o in ban.values())
	if not co_ban and goc.get("dem"):
		du_dem, moc = True, [goc["dem"]["luc"]]
	tu = min(moc) if du_dem else None
	tong = 0.0
	for ten, o in kho.items():
		dong = o.get("dong") or []
		if o.get("dem") and (ten == kho_goc or du_dem):
			tong += flt(o["dem"]["so"]) + sum(sl for luc, sl, loai in dong if luc > o["dem"]["luc"] and loai == "")
		elif ten == kho_goc or du_dem:
			tong += max(0.0, flt(o.get("ton"))) - sum(sl for luc, sl, loai in dong if loai == "dung" and (tu is None or luc > tu))
		else:
			tong += sum(sl for _luc, sl, loai in dong if loai in ("", "dau"))
	return max(0.0, tong - _da_di(ban, giao_tu, du_dem, tu)[0]), tu


def _da_di(ban, giao_tu, du_dem, tu):
	"""Bao bì đã đi theo bánh mà số đếm chưa biết. THUẦN. Trả (số, số này có phải ước không).

	Kho đếm khác lúc nhau: bánh giao giữa hai lần đếm đã nằm ngoài số của kho đếm sau, chỉ còn phải trừ ở kho đếm
	trước. Lịch giao không ghi bánh lấy ở kho nào, nên phần đó chia theo số hộp mỗi bên có: kho đếm trước là số đếm
	cộng nhập xuất tới lần đếm sau (góp ý PR 1275), không trừ quá số đó; kho đếm sau là số đếm được."""
	kho = [o for o in ban.values() if o.get("dem")] if du_dem else []
	moc = sorted({o["dem"]["luc"] for o in kho})
	if len(moc) < 2:
		return flt(giao_tu(tu)), False
	da_tru, uoc = 0.0, False
	for truoc, sau in zip(moc, moc[1:]):
		di = max(0.0, flt(giao_tu(truoc)) - flt(giao_tu(sau)))
		som = -da_tru
		for o in kho:
			if o["dem"]["luc"] <= truoc:
				som += flt(o["dem"]["so"]) + sum(sl for luc, sl, loai in o.get("dong") or [] if o["dem"]["luc"] < luc <= sau and loai == "")
		if di <= EPS or som <= EPS:
			continue
		muon = sum(flt(o["dem"]["so"]) for o in kho if o["dem"]["luc"] > truoc)
		da_tru += min(som, di * som / (som + muon))
		uoc = True
	return da_tru + flt(giao_tu(moc[-1])), uoc


def dung_it_hon(kho, giao_tu):
	"""(số bao bì đã dùng thật, số đáng lẽ dùng) tới lần đếm, khi dùng ít hơn hẳn số bánh đã giao; không thì None. THUẦN.

	Đếm hộp Panettone 30/12/2026 thấy nhiều bánh bán ra không kèm hộp. Chỉ nói cho người đặt biết, KHÔNG tự hạ số nên
	đặt: phần chênh có thể do dùng hộp cũ, hạ nhầm là thiếu hộp giữa mùa. Chỉ nói khi mọi kho từng có hàng đều đã đếm."""
	co = [o for o in (kho or {}).values() if o.get("dong") or flt(o.get("ton")) > EPS]
	if not co or not all(o.get("dem") for o in co):
		return None
	moc = [o["dem"]["luc"] for o in co]
	if (max(moc) - min(moc)).days > LECH_DEM_NGAY:
		return None
	nhan = sum(sl for o in co for luc, sl, loai in o["dong"] if loai in ("", "dau") and luc <= o["dem"]["luc"])
	dung = nhan - sum(flt(o["dem"]["so"]) for o in co)
	le_ra = flt(giao_tu(None)) - flt(giao_tu(min(moc)))
	return (dung, le_ra) if le_ra >= IT_NHAT_SO_SANH and 0 <= dung < le_ra * 0.8 else None


def tinh_nen_dat(can, co, dang_ve, can_sau_ve):
	"""Số nên đặt thêm. THUẦN. Không quá phần còn dùng sau ngày hàng về: hàng về sau mùa là hàng thừa."""
	return float(math.ceil(max(0.0, min(flt(can) - flt(co) - flt(dang_ve), flt(can_sau_ve))) - EPS)) or 0.0


def la_vuot(dat, nen, it_nhat=0, muc=0):
	"""Số đặt có vượt số nên đặt không. THUẦN. Còn cần mà nhà cung cấp đòi đặt ít nhất thì tính theo mức đó.
	muc: hàng dùng quanh năm mua tới mức này vẫn hợp lý (nen_dat_deu.py)."""
	muc = max(flt(nen), flt(it_nhat) if flt(nen) > EPS else 0.0, flt(muc))
	return flt(dat) > muc + EPS


def tim_vuot(dat, ds):
	"""[kết quả kèm "dat"] các món đặt vượt. THUẦN. dat: {mã: lượng đặt theo đơn vị kho}; ds: kết quả của tinh().

	Mã theo hãng của cùng một món chung một nhu cầu ("nhom"): cộng lượng đặt của cả nhóm rồi mới so, nhắc một dòng."""
	nhom = {}
	for m in sorted(dat):
		d = ds.get(m)
		if d and not d["chua_biet"]:
			nhom.setdefault(d.get("nhom") or m, []).append(m)
	ra = []
	for cac in nhom.values():
		d, tong = dict(ds[cac[0]]), sum(flt(dat[m]) for m in cac)
		# Quy cách từng hãng làm tròn khác nhau: lấy mức rộng nhất, khỏi nhắc oan.
		d.update({k: max(flt(ds[m].get(k)) for m in cac) for k in ("nen", "it_nhat", "muc") if k in d})
		if la_vuot(tong, d["nen"], d["it_nhat"], d.get("muc")):
			if len(cac) > 1:
				d.update(ten=", ".join(ds[m]["ten"] for m in cac), giai=d["giai"] + " Cộng %d mã của cùng một món." % len(cac))
			ra.append(dict(d, dat=tong))
	return ra


def cau_giai(d):
	"""Câu giải thích một món, lưu trên đơn và hiện khi nhắc. THUẦN."""
	dvt = str(d.get("dvt") or "").lower()
	cau = ["Còn cần %s %s tới %s" % (_n(d["can"]), dvt, _ngay(d["het_mua"]))]
	if d.get("khach_dat"):
		cau[0] += " (khách đã đặt %s)" % _n(d["khach_dat"])
	elif d.get("cach") == "nhip":
		cau[0] += " (ước theo nhịp bán)"
	nguon = "theo sổ, chưa kho bán nào đếm đủ"
	if d.get("dem_luc"):
		nguon = "đếm %s%s" % (d["dem_luc"].strftime("%H:%M %d/%m"), ", " + d["dem_boi"] if d.get("dem_boi") else "")
	cau.append("đang có %s (%s)" % (_n(d["co"]), nguon))
	if flt(d.get("dang_ve")) > EPS:
		cau.append("đang về %s" % _n(d["dang_ve"]))
	ra = ", ".join(cau) + "."
	if getdate(d["ve"]) > getdate(d["het_mua"]):
		ra += " Đặt hôm nay thì %s mới về, đã hết mùa." % _ngay(d["ve"])
	if d.get("keo_sang"):
		ra += " Bánh %s bán tiếp chưa có dự bán nên chỉ tính đơn khách đã đặt." % d["keo_sang"]
	if d.get("dung_it"):
		ra += " Tới lần đếm mới dùng %s, trong khi bánh đã giao cần %s: có thể đặt ít hơn." % (_n(d["dung_it"][0]), _n(d["dung_it"][1]))
	vi = ["các kho đếm khác lúc"] if d.get("uoc") else []
	vi += ["ngày %s có %s %s đi theo bánh, chưa rõ trước hay sau lúc đếm" % (_ngay(ng), _n(so), dvt) for ng, so in d.get("ngay_dem") or []]
	if vi:
		ra += " Số đang có là ước: %s. Nên đếm lại sau lần giao cuối trong ngày." % "; ".join(vi)
	return ra


def mua_da_het(cac_banh, ten, truoc, khoa_truoc, nam):
	"""Mùa vừa hết của một mã bao bì không còn dùng cho bánh nào đang bán, hoặc None. THUẦN.

	cac_banh: bánh mã này dùng cho (khai hay công thức); trống thì đọc mùa trong tên. truoc: {bánh: mùa vừa hết};
	khoa_truoc: {khoá của bao_bi.mua_cua: mùa vừa hết}."""
	from vagabond import bao_bi

	if cac_banh:
		cac = [truoc.get(b) for b in cac_banh]
		return max(cac, key=lambda m: getdate(m.den_ngay)) if all(cac) else None
	return next((khoa_truoc[k] for k in (bao_bi.mua_cua(ten, nam), bao_bi.mua_cua(ten, nam - 1)) if k in khoa_truoc), None)


def doc_ly_do(v):
	"""Lý do người đặt chọn, bỏ khoảng trắng thừa, tối đa 140 chữ. THUẦN."""
	return " ".join(str(v or "").split())[:140]


def xep_banh(cac_ma, khai, cong_thuc, bo, banh_mua, banh_khac):
	"""{mã bao bì: {"banh": {mã bánh: số cái một bánh}, "nguon"}}; nguồn "bo" thêm "trong_hop": bánh tính cả phần nằm trong hộp quà. THUẦN.

	khai: {mã: ([bánh khai ở ô Dùng cho bánh], số cái một bánh)}; cong_thuc: {mã: {bánh hay món: số cái}};
	bo: {mã: tên bộ}; banh_mua: mã bánh của các mùa chưa đóng; banh_khac: thành phẩm bán quanh năm có dùng mã đó.
	Thứ tự: người khai, công thức, phần khác cùng bộ. Bao bì dùng cả cho bánh quanh năm mà không ai khai thì
	bỏ qua, vì hết mùa vẫn dùng tiếp."""
	ra = {}
	for ma in cac_ma:
		ct = {b: sl for b, sl in (cong_thuc.get(ma) or {}).items() if b in banh_mua and sl > 0}
		ds, so = khai.get(ma) or ([], 0)
		ds = [b for b in ds if b in banh_mua]
		if ds:
			ra[ma] = {"banh": {b: ct.get(b) or so or 1.0 for b in ds}, "nguon": "khai"}
		elif ct and not banh_khac.get(ma):
			ra[ma] = {"banh": ct, "nguon": "cong_thuc"}
	for ma in cac_ma:
		if ma in ra or not bo.get(ma) or (khai.get(ma) or ([],))[0] or banh_khac.get(ma):
			continue
		cung = [m for m in sorted(bo) if m != ma and bo[m] == bo[ma] and m in ra]
		banh = {b for m in cung for b in ra[m]["banh"] if ra[m]["nguon"] != "bo"}
		if banh:
			ra[ma] = {"banh": {b: (khai.get(ma) or ([], 0))[1] or 1.0 for b in banh}, "nguon": "bo",
				"trong_hop": sorted({b for m in cung if ra[m]["nguon"] == "cong_thuc" for b in ra[m]["banh"]})}
	return ra


# ============================================================ PHẦN CHẠM HỆ


def _cac_mua(hom_nay):
	"""Mùa chưa đóng, chưa hết ngày bán."""
	return frappe.get_all("Vagabond Mua Vu", filters={"tinh_trang": ["!=", "Da dong"], "den_ngay": [">=", hom_nay]},
		fields=["name", "ten_mua", "tu_ngay", "den_ngay"], order_by="tu_ngay asc", limit_page_length=0)


def _mua_truoc(hom_nay):
	"""({bánh: mùa vừa hết có bán bánh đó}, {khoá mùa: mùa vừa hết})."""
	from vagabond import bao_bi

	mua = {m.name: m for m in frappe.get_all("Vagabond Mua Vu", filters={"den_ngay": ["between", [add_days(hom_nay, -MUA_VUA_HET_NGAY), add_days(hom_nay, -1)]]},
		fields=["name", "ten_mua", "den_ngay"], order_by="den_ngay asc", limit_page_length=0)}
	if not mua:
		return {}, {}
	banh = {r.ma_hang: mua[r.parent] for r in sorted(frappe.get_all("Vagabond Mua Vu Dong", filters={"parent": ["in", list(mua)], "parenttype": "Vagabond Mua Vu"},
		fields=["parent", "ma_hang"], limit_page_length=0), key=lambda r: getdate(mua[r.parent].den_ngay)) if r.ma_hang}
	khoa = {bao_bi.mua_cua(m.ten_mua, getdate(m.den_ngay).year): m for m in mua.values()}
	khoa.pop(None, None)
	return banh, khoa


def banh_dang_mua():
	"""[{ma, ten, anh}] bánh của các mùa chưa hết, cho ô Dùng cho bánh."""
	mua = [m.name for m in _cac_mua(getdate(nowdate()))]
	ra = {}
	for r in frappe.get_all("Vagabond Mua Vu Dong", filters={"parent": ["in", mua], "parenttype": "Vagabond Mua Vu"},
			fields=["ma_hang", "ten_banh"], order_by="idx asc", limit_page_length=0) if mua else []:
		if r.ma_hang:
			ra.setdefault(r.ma_hang, {"ma": r.ma_hang, "ten": r.ten_banh or r.ma_hang})
	return list(ra.values())


def _cong_thuc_co(cac_ma):
	"""({mã: {món có công thức dùng mã đó: số cái một món}}, {món chỉ là phần của món khác})."""
	dong = frappe.db.sql("""select e.item_code as ma, b.item as mon, sum(e.stock_qty) / max(b.quantity) as sl
		from `tabBOM Explosion Item` e join `tabBOM` b on b.name = e.parent
		join `tabItem` i on i.name = b.item
		where b.docstatus = 1 and b.is_active = 1 and b.is_default = 1 and i.disabled = 0 and e.item_code in %(ma)s
		group by e.item_code, b.item""", {"ma": tuple(cac_ma)}, as_dict=True)
	ra = {}
	for r in dong:
		ra.setdefault(r.ma, {})[r.mon] = flt(r.sl)
	mon = {r.mon for r in dong}
	phan = set(frappe.db.sql_list("""select distinct c.item_code from `tabBOM Item` c join `tabBOM` b on b.name = c.parent
		where b.docstatus = 1 and b.is_active = 1 and c.item_code in %s""", (tuple(mon),))) if mon else set()
	return ra, phan


def _so_kho(cac_ma):
	"""{mã: {kho: {"ton", "dem", "dong"}}} cho co_trong_kho."""
	from vagabond.kiem_ke import TRANG_THAI_DA_DEM
	from vagabond.moc_dem import _gio

	ts = {"ma": tuple(cac_ma)}
	ra = {m: {} for m in cac_ma}

	def o(ma, kho):
		return ra[ma].setdefault(kho, {"ton": 0.0, "dem": None, "dong": []})
	for r in frappe.db.sql("select item_code, warehouse, actual_qty from `tabBin` where item_code in %(ma)s", ts, as_dict=True):
		o(r.item_code, r.warehouse)["ton"] = flt(r.actual_qty)
	for r in frappe.db.sql("""select s.item_code, s.warehouse, s.posting_datetime as luc, s.actual_qty as sl, s.qty_after_transaction as sau,
				s.voucher_type as loai, se.purpose as viec, sr.purpose as viec_dem
			from `tabStock Ledger Entry` s
			left join `tabStock Entry` se on s.voucher_type = 'Stock Entry' and se.name = s.voucher_no
			left join `tabStock Reconciliation` sr on s.voucher_type = 'Stock Reconciliation' and sr.name = s.voucher_no
			where s.is_cancelled = 0 and s.item_code in %(ma)s order by s.posting_datetime, s.creation""", ts, as_dict=True):
		x, luc = o(r.item_code, r.warehouse), _gio(r.luc)
		if r.loai == "Stock Reconciliation":
			x["dem"] = {"luc": luc, "so": flt(r.sau), "boi": ""}
			x["dong"].append((luc, flt(r.sau), "dau" if r.viec_dem == "Opening Stock" or not x["dong"] else "dem"))
			continue
		dung = flt(r.sl) < 0 and (r.loai in ("Sales Invoice", "Delivery Note")
			or r.viec in ("Manufacture", "Repack", "Material Consumption for Manufacture"))
		x["dong"].append((luc, flt(r.sl), "dung" if dung else ""))
	if frappe.db.exists("DocType", "Phieu Kiem Ke"):
		tren = "ifnull(d.vgb_tren_banh, 0)" if frappe.db.has_column("Chi Tiet Kiem Ke", "vgb_tren_banh") else "0"
		# Phiếu chốt rồi mà chưa ghi sổ vẫn là số đếm thật: không bắt người đặt chờ kế toán ghi sổ.
		for r in frappe.db.sql("""select d.item_code, p.kho, p.nguoi_kiem, d.so_luong + """ + tren + """ as so,
					if(s.name is null, p.vgb_chup_luc, timestamp(s.posting_date, s.posting_time)) as luc
				from `tabPhieu Kiem Ke` p join `tabChi Tiet Kiem Ke` d on d.parent = p.name and d.parenttype = 'Phieu Kiem Ke'
				left join `tabStock Reconciliation` s on s.name = p.stock_reconciliation
				where p.trang_thai in %(tt)s and d.da_dem = 1 and d.item_code in %(ma)s and ifnull(s.docstatus, 1) = 1
				order by luc""", dict(ts, tt=tuple(TRANG_THAI_DA_DEM)), as_dict=True):
			if not r.luc:
				continue
			x, luc = o(r.item_code, r.kho), _gio(r.luc)
			if not x["dem"] or luc >= x["dem"]["luc"]:
				x["dem"] = {"luc": luc, "so": flt(r.so), "boi": _ten_nguoi(r.nguoi_kiem)}
	return ra


def _ten_nguoi(v):
	v = str(v or "").strip()
	return (frappe.db.get_value("User", v, "full_name") or v) if "@" in v else v


def tinh(cac_ma, bo_qua_don=None, hom_nay=None, kho_nhan=None):
	"""{mã: kết quả} cho MỌI món cần mua có theo dõi tồn (anh Việt 30/12/2026: phải dùng được cho tất cả các món).

	Bao bì của bánh mùa tính tới hết mùa; món khác tính theo mức dùng thật. Chưa đủ số liệu thì "chua_biet": 3."""
	from vagabond import nen_dat_deu

	ra = tinh_mua(cac_ma, bo_qua_don, hom_nay)
	ra.update(nen_dat_deu.tinh([m for m in cac_ma or [] if m not in ra], kho_nhan, bo_qua_don, hom_nay))
	return ra


def _kho_xin(cac_ma):
	"""{mã: [kho nhận]} theo các yêu cầu mua đang chờ gom."""
	from vagabond import gom_mua

	ra = {}
	for d in gom_mua.dong_cho_gom(sorted(cac_ma)) if cac_ma else []:
		ra.setdefault(d["ma"], set()).add(d.get("kho") or "")
	return ra


def tinh_mua(cac_ma, bo_qua_don=None, hom_nay=None):
	"""{mã: kết quả} cho các mã bao bì gắn với bánh mùa; mã khác không có trong kết quả.

	Mã đọc tên thấy là của mùa đang chạy mà chưa biết dùng cho bánh nào thì {"chua_biet": 1}: không đoán số."""
	from vagabond import bao_bi, don_mua_cho, ton_toi_thieu
	from vagabond.kho_san_xuat import KHO_GOC

	cac_ma = sorted({str(m).strip() for m in cac_ma or [] if str(m or "").strip()})
	item = {m: r for m, r in bao_bi._doc_ma(cac_ma).items() if r.item_group == bao_bi.NHOM}
	if not item:
		return {}
	hom_nay = getdate(hom_nay or nowdate())
	mua = _cac_mua(hom_nay)
	truoc, khoa_truoc = _mua_truoc(hom_nay)
	if not mua and not khoa_truoc and not truoc:
		return {}
	theo_ten = {m.name: m for m in mua}
	dong = frappe.get_all("Vagabond Mua Vu Dong", filters={"parent": ["in", list(theo_ten)], "parenttype": "Vagabond Mua Vu"},
		fields=["parent", "ma_hang", "du_ban", "du_ban_luc"], limit_page_length=0) if theo_ten else []
	banh_mua = {d.ma_hang for d in dong if d.ma_hang}

	# Cả bộ cùng đọc, để một phần có trong công thức thì phần khác của bộ biết theo.
	ten_bo = {r.get(bao_bi.O_BO) for r in item.values()} - {None, ""}
	ca_bo = dict(item)
	if ten_bo:
		them = frappe.get_all("Item", filters={"item_group": bao_bi.NHOM, bao_bi.O_BO: ["in", list(ten_bo)], "disabled": 0}, pluck="name", limit_page_length=0)
		ca_bo.update(bao_bi._doc_ma(them))
	ct, phan = _cong_thuc_co(list(ca_bo))
	moi_mua = set(frappe.get_all("Vagabond Mua Vu Dong", filters={"ma_hang": ["in", list({b for x in ct.values() for b in x}) or [""]]}, pluck="ma_hang", limit_page_length=0))
	lien = xep_banh(sorted(ca_bo), {m: (bao_bi.ds_banh(r.get(bao_bi.O_BANH)), flt(r.get(bao_bi.O_SO))) for m, r in ca_bo.items()}, ct,
		{m: r.get(bao_bi.O_BO) for m, r in ca_bo.items() if r.get(bao_bi.O_BO)}, banh_mua,
		{m: [b for b in x if b not in moi_mua and b not in phan] for m, x in ct.items()})

	ra = {}
	khoa_mua = {bao_bi.mua_cua(m.ten_mua, getdate(m.den_ngay).year) for m in mua} - {None}
	for m, r in item.items():
		if m not in lien and (bao_bi.mua_cua(r.item_name, hom_nay.year) in khoa_mua or bao_bi.mua_cua(r.item_name, hom_nay.year + 1) in khoa_mua):
			ra[m] = {"ma": m, "ten": r.item_name, "dvt": r.stock_uom, "chua_biet": 1}
		elif m not in lien:
			quanh_nam = [b for b in ct.get(m, {}) if b not in moi_mua and b not in phan]
			het = None if quanh_nam else mua_da_het(bao_bi.ds_banh(r.get(bao_bi.O_BANH)) or [b for b in ct.get(m, {}) if b in moi_mua], r.item_name, truoc, khoa_truoc, hom_nay.year)
			if het:
				ra[m] = {"ma": m, "ten": r.item_name, "dvt": r.stock_uom, "chua_biet": 0, "nen": 0.0, "it_nhat": flt(r.get(bao_bi.O_IT)), "nguon": "het_mua",
					"giai": "Mùa %s đã hết từ %s: dùng phần còn lại, chỉ đặt thêm khi đã có đơn khách." % (_ten_mua(het), _ngay(het.den_ngay))}
	can_tinh = [m for m in item if m in lien]
	if not can_tinh:
		return ra

	kho = _so_kho(can_tinh)
	hop = {}
	for d in frappe.get_all("Vagabond Mua Vu Dinh Muc", filters={"parenttype": "Vagabond Mua Vu"}, fields=["parent", "ma_hop", "ma_banh", "so_luong"], limit_page_length=0):
		if d.ma_hop and d.ma_banh and flt(d.so_luong) > 0:
			hop.setdefault(d.ma_banh, {}).setdefault(d.ma_hop, {})[d.parent] = flt(d.so_luong)
	banh = {b for m in can_tinh for b in lien[m]["banh"]}
	can_doc = banh | {h for b in banh for h in hop.get(b, {})}
	lich = [dict(r, mua=r.parent) for r in frappe.get_all("Vagabond Mua Vu Lich",
		filters={"ma_hang": ["in", list(can_doc)], "parenttype": "Vagabond Mua Vu"},
		fields=["parent", "ma_hang", "ngay", "so_luong", "don_khac", "cho_chot"], limit_page_length=0)]
	giao = gop_lich(lich + lich_ruot(lich, {b: hop[b] for b in banh if b in hop}))
	du_ban = {(d.parent, d.ma_hang): cint(d.du_ban) for d in dong if d.ma_hang and (d.du_ban_luc or cint(d.du_ban) > 0)}
	lam = bao_bi.lich_giao(can_tinh)
	don_mo = don_mua_cho.don_mo_theo_mon(can_tinh, bo_qua_don)
	# Đơn mua còn nháp cũng là đã đặt, đếm cùng phép với hàng quanh năm (nen_dat_deu).
	for x in ton_toi_thieu.dong_don_nhap(can_tinh, bo_qua_don):
		don_mo.setdefault(x.ma, []).append({"con_lai": flt(x.sl), "hen": x.hen})
	for m in can_tinh:
		ra[m] = _mot_ma(item[m], lien[m], kho[m], giao, hop, dong, theo_ten, du_ban, lam.get(m) or {}, don_mo.get(m) or [], hom_nay, KHO_GOC, truoc)
	return ra


def _mot_ma(r, lien, kho, giao, hop, dong, mua, du_ban, lam, don_mo, hom_nay, kho_goc, truoc=None):
	from vagabond import bao_bi

	banh, cung = banh_va_hop(lien, hop, mua)
	lich = {b: cong_trong_hop(giao, b, cung[b]) for b in banh}
	so_ngay = max(cint(r.get("lead_time_days")), cint(lam.get("can")))
	ve = getdate(add_days(hom_nay, so_ngay))
	can = sau = dat = 0.0
	het, cach, co_so, keo = None, set(), 0, set()
	for b, moi in banh.items():
		cua = sorted([mua[p] for p in {d.parent for d in dong if d.ma_hang == b}], key=lambda x: (getdate(x.tu_ngay) > hom_nay, -getdate(x.den_ngay).toordinal()
			if getdate(x.tu_ngay) <= hom_nay else getdate(x.tu_ngay).toordinal()))
		if not cua:
			continue
		mv = cua[0]
		db = [du_ban[(mv.name, x)] * sl for x, sl in [(b, 1)] + [(h, hop[b][h].get(mv.name) or 0) for h in cung[b]] if (mv.name, x) in du_ban]
		ky = (mv.tu_ngay, mv.den_ngay)
		cu = (truoc or {}).get(b)
		c = can_banh(lich[b], ky, sum(db) if db else None, hom_nay, None, bool(cu))
		het = max(het or getdate(mv.den_ngay), getdate(mv.den_ngay))
		if c is None:
			continue
		co_so = 1
		can += c["so"] * moi
		dat += c["dat"] * moi
		cach.add(c["cach"])
		if c["cach"] == "keo_sang":
			keo.add(_ten_mua(cu))
		sau += ((can_banh(lich[b], ky, sum(db) if db else None, hom_nay, ve, bool(cu)) or {}).get("so") or 0) * moi
	if not co_so:
		return {"ma": r.name, "ten": r.item_name, "dvt": r.stock_uom, "chua_biet": 2}

	def giao_tu(luc):
		# Chưa kho nào đếm thì tính từ lần đầu mã này vào sổ kho: bánh giao trước đó dùng hộp khác.
		if luc is None:
			dau = [x[0] for o in kho.values() for x in o["dong"]]
			luc = min(dau) if dau else datetime.datetime.combine(hom_nay, datetime.time())
			luc = datetime.datetime.combine(luc.date(), datetime.time())
		return sum(da_giao(lich[b], luc, hom_nay) * moi for b, moi in banh.items())
	co, dem_luc = co_trong_kho(kho, giao_tu, kho_goc)
	moc = [o["dem"]["luc"] for k, o in kho.items() if k != kho_goc and o["dem"]] or [dem_luc] if dem_luc else []
	ve_kip = sum(flt(x["con_lai"]) for x in don_mo if not x["hen"] or getdate(x["hen"]) <= het)
	boi = [o["dem"].get("boi") for o in kho.values() if o["dem"] and dem_luc and o["dem"]["luc"] == dem_luc and o["dem"].get("boi")]
	d = {"ma": r.name, "ten": r.item_name, "dvt": r.stock_uom, "can": float(math.ceil(can - EPS)), "co": co, "dang_ve": ve_kip, "khach_dat": dat,
		"cach": "nhip" if "nhip" in cach else "du_ban" if "du_ban" in cach else "don", "het_mua": het, "ve": ve, "dem_luc": dem_luc,
		"dem_boi": boi[0] if boi else "", "it_nhat": flt(r.get(bao_bi.O_IT)), "nguon": lien["nguon"], "chua_biet": 0,
		"uoc": _da_di({k: o for k, o in kho.items() if k != kho_goc}, giao_tu, bool(dem_luc), dem_luc)[1],
		"dung_it": dung_it_hon(kho, giao_tu), "keo_sang": ", ".join(sorted(keo)),
		"ngay_dem": giao_ngay_dem(moc, lambda ng: sum((lich[b].get(ng) or {}).get("chot", 0) * moi for b, moi in banh.items()))}
	d["nen"] = tinh_nen_dat(d["can"], co, ve_kip, sau)
	d["giai"] = cau_giai(d)
	return d


def _ra_man(d):
	"""Bỏ các ô ngày giờ, để gửi về màn được."""
	return dict({k: v for k, v in d.items() if k not in ("het_mua", "ve", "dem_luc", "ngay_dem", "dung_it", "nhom")}, da_dem=1 if d.get("dem_luc") else 0)


def _doc_mon(mon):
	"""[{ma, sl theo đơn vị kho}] -> {mã: tổng}."""
	if isinstance(mon, str):
		try:
			mon = json.loads(mon or "[]")
		except ValueError:
			frappe.throw("Danh sách món gửi lên không đọc được. Tải lại màn rồi thử lại.")
	ra = {}
	for x in mon or []:
		ma = str((x or {}).get("ma") or "").strip()
		if ma:
			ra[ma] = ra.get(ma, 0) + flt(x.get("sl"))
	return ra


@frappe.whitelist()
def xem(mon=None, don=None):
	"""Các món đặt vượt số hệ thống tính, để màn hỏi lý do trước khi đặt. Rỗng là đặt bình thường.

	mon: [{ma, sl}] theo đơn vị kho; hoặc don: tên đơn mua sắp xác nhận."""
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("xem số nên đặt")
	kho_nhan = {}
	if don:
		dong = frappe.get_all("Purchase Order Item", filters={"parent": don, "parenttype": "Purchase Order"},
			fields=["item_code", "stock_qty", "qty", "conversion_factor", "warehouse"], limit_page_length=0)
		mon = [{"ma": r.item_code, "sl": flt(r.stock_qty) or flt(r.qty) * (flt(r.conversion_factor) or 1)} for r in dong]
		for r in dong:
			kho_nhan.setdefault(r.item_code, set()).add(r.warehouse)
	dat = _doc_mon(mon)
	can = [m for m, sl in dat.items() if sl > EPS]
	ds = tinh(can, bo_qua_don=don or None, kho_nhan=kho_nhan if don else _kho_xin(can))
	return {"vuot": [_ra_man(d) for d in tim_vuot({m: dat[m] for m in can}, ds)], "ly_do": LY_DO}


def gan_mon(cac_mon):
	"""Gắn m["nen_dat"] vào từng món của Gom yêu cầu mua."""
	ma = [m["ma"] for m in cac_mon]
	ds = tinh(ma, kho_nhan=_kho_xin(ma))
	for m in cac_mon:
		if m["ma"] in ds:
			m["nen_dat"] = _ra_man(ds[m["ma"]])


def cau_cho_ma(ma):
	"""Một câu cho màn In lại mẫu; rỗng khi không tính được. Hỏng thì rỗng, không cản việc in lại."""
	if not ma:
		return ""
	try:
		d = tinh([ma]).get(ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nen_dat: câu cho mã")
		return ""
	return "Hệ thống tính nên đặt thêm %s. %s" % (chu_so(d["nen"], d["dvt"]), d["giai"]) if d and not d["chua_biet"] else ""


def dat_ly_do(po, ly_do):
	"""Ghi lý do người đặt vừa chọn lên đơn trước khi ghi sổ."""
	v = doc_ly_do(ly_do)
	if v:
		po.set(O_LY_DO, v)


def ghi_vet_don_mua(doc, method=None):
	"""Hook Purchase Order before_submit, MỌI đường lập đơn: giữ số hệ thống tính lúc đặt trên từng dòng; đặt vượt
	thì giữ tên người đặt, chưa có lý do thì nhắc. KHÔNG chặn, hỏng thì ghi nhật ký rồi cho đơn đi tiếp."""
	dong = [r for r in doc.get("items") or [] if r.get("item_code")]
	if not dong:
		return
	try:
		kho = {}
		for r in dong:
			kho.setdefault(r.item_code, set()).add(r.get("warehouse"))
		ds = tinh([r.item_code for r in dong], bo_qua_don=doc.name, kho_nhan=kho)
		dat = {}
		for r in dong:
			dat[r.item_code] = dat.get(r.item_code, 0) + (flt(r.get("stock_qty")) or flt(r.get("qty")) * (flt(r.get("conversion_factor")) or 1))
		for r in dong:
			d = ds.get(r.item_code)
			if d and not d["chua_biet"]:
				r.set(O_NEN, d["nen"])
				r.set(O_GIAI, "Hệ thống tính nên đặt %s. %s" % (chu_so(d["nen"], d["dvt"]), d["giai"]))
		vuot = tim_vuot(dat, ds)
		if not vuot:
			doc.set(O_LY_DO, "")
			doc.set(O_AI, "")
			return
		doc.set(O_AI, frappe.utils.get_fullname(frappe.session.user))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nen_dat: ghi vết đơn mua")
		return
	if not doc_ly_do(doc.get(O_LY_DO)):
		frappe.msgprint("<br>".join("%s: đặt %s, nên đặt %s. %s" % (frappe.utils.escape_html(d["ten"]), chu_so(d["dat"], d["dvt"]), chu_so(d["nen"], d["dvt"]),
			frappe.utils.escape_html(d["giai"])) for d in vuot) + "<br>Đơn vẫn được xác nhận. Ghi lý do ở ô Lý do đặt vượt số hệ thống tính.",
			title="Đặt nhiều hơn số cần", indicator="orange")


# ------------------------------------------------------------ phiếu đếm tự mở


def khi_xin_mua(doc, method=None):
	"""Hook Material Request on_submit: có người xin thêm bao bì bánh mùa thì mở phiếu đếm. Chạy nền sau khi
	phiếu xin đã lưu, nên không bao giờ làm hỏng hay làm chậm việc xin mua."""
	try:
		if doc.get("material_request_type") != "Purchase":
			return
		ma = sorted({r.get("item_code") for r in doc.get("items") or [] if r.get("item_code")})
		if ma and frappe.get_all("Item", filters={"name": ["in", ma], "item_group": "Bao bì"}, limit_page_length=1):
			frappe.enqueue("vagabond.nen_dat.mo_phieu_dem", queue="short", enqueue_after_commit=True, cac_ma=ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nen_dat: mở phiếu đếm khi xin mua")


def can_dem(cac_kho, dang_mo, hom_nay):
	"""{kho: [mã]} cần mở phiếu đếm. THUẦN. Kho hết hàng trên sổ, vừa đếm trong vài ngày, hay đang có phiếu
	mở cho mã đó thì thôi. cac_kho: {mã: {kho: {"ton", "dem"}}}; dang_mo: {(mã, kho)}."""
	ra = {}
	for ma, kho in sorted((cac_kho or {}).items()):
		for ten, o in sorted(kho.items()):
			moi = o.get("dem") and (hom_nay - o["dem"]["luc"].date()).days < DEM_CON_MOI_NGAY
			if flt(o.get("ton")) > EPS and not moi and (ma, ten) not in dang_mo:
				ra.setdefault(ten, []).append(ma)
	return ra


def mo_phieu_dem(cac_ma, chot=1):
	"""Mở phiếu kiểm kê đúng các mã bao bì mùa, mỗi kho đang giữ một phiếu. Trả danh sách phiếu.

	Phiếu không khoá nhập xuất và chụp lại tồn lúc chốt như phiếu Đếm hôm nay, nhưng KHÔNG tự ghi sổ:
	người duyệt phiếu kiểm kê vẫn là người ghi."""
	from vagabond import kiem_ke

	hom_nay = getdate(nowdate())
	ma = [m for m, d in tinh_mua(cac_ma).items() if d["chua_biet"] != 1]
	if not ma:
		return []
	if chot:
		frappe.db.commit()
	# Hai phiếu xin cùng lúc: người sau chờ ở đây rồi mới đọc phiếu đang mở.
	frappe.db.sql("select name from `tabItem` where name in %s order by name for update", (tuple(sorted(ma)),))
	dang_mo = {(r[0], r[1]) for r in frappe.db.sql("""select d.item_code, p.kho from `tabPhieu Kiem Ke` p
		join `tabChi Tiet Kiem Ke` d on d.parent = p.name and d.parenttype = 'Phieu Kiem Ke'
		where p.trang_thai = 'Đang kiểm' and p.ngay_kiem >= %s and d.item_code in %s""", (add_days(hom_nay, -DEM_CON_MOI_NGAY), tuple(ma)))}
	ra = []
	mon = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "item_name", "item_group", "stock_uom"], limit_page_length=0)}
	for kho, ds in can_dem(_so_kho(ma), dang_mo, hom_nay).items():
		doc = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": nowdate(), "pham_vi": "Tất cả", "trang_thai": "Đang kiểm",
			"nguoi_kiem": "", "ghi_chu": kiem_ke.GHI_CHU_BAO_BI % hom_nay.strftime("%d/%m/%Y"), "so_mon": 0,
			"items": [{"item_code": m, "item_name": mon[m].item_name, "item_group": mon[m].item_group, "dvt": mon[m].stock_uom, "da_dem": 0} for m in ds]})
		doc.flags.ignore_permissions = True
		doc.flags.ignore_mandatory = True
		doc.insert(ignore_permissions=True)
		ra.append(doc.name)
		_giao_dem(doc, [mon[m].item_name for m in ds])
	if chot:
		frappe.db.commit()
	return ra


def _giao_dem(doc, ten):
	"""Giao phiếu cho người giữ kho đang trong ca; không ai trong ca thì mọi người giữ kho đó."""
	from vagabond import chuong_chat, giao_viec, kiem_ke

	try:
		nguoi = giao_viec._nguoi_giu_kho(doc.kho) or giao_viec._nguoi_theo_vai(giao_viec._vai_kho())
		ca = set(chuong_chat._dang_lam(now_datetime(), nguoi) or []) if nguoi else set()
		giao_viec.giao("Phieu Kiem Ke", doc.name, [u for u in nguoi if u in ca] or nguoi,
			"Đếm %s ở %s trước khi đặt thêm" % (", ".join(ten[:2]) + (" và %d món" % (len(ten) - 2) if len(ten) > 2 else ""), kiem_ke.ten_noi_dem(doc.kho)))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nen_dat: giao phiếu đếm")
