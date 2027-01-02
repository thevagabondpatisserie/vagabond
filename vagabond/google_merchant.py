"""Đưa bánh nổi bật và bánh theo mùa lên Google (v672, anh Việt duyệt 18/11/2026).

Google Merchant Center đọc tệp /google-merchant.xml theo lịch (nguồn dữ liệu
"tìm nạp theo lịch"), bánh hiện miễn phí trên Google Tìm kiếm, Google Mua sắm,
Google Maps và Google Business Profile của tiệm. Mỗi bánh có trang riêng
/mon/<mã hàng> do máy chủ dựng sẵn (Google đọc giá và tình trạng còn hàng trên
trang đích, trang /banh là ứng dụng một trang nên Google không đọc chắc được).

Chỉ đưa hai nhóm (anh Việt: "đồng bộ những sản phẩm nào highlight, seasonal
thôi để tăng nhận diện"):
  - Đặc biệt tuần này: các món của đợt khách đang thấy trên trang /banh.
  - Theo mùa: hàng của mùa vụ đang chạy (mua_vu.hang_theo_mua).

MỘT NGUỒN: tệp cho Google và trang /mon/<mã> cùng gọi `mon_dua_google()`, nên
giá và tình trạng trên hai nơi không bao giờ lệch nhau (Google gỡ sản phẩm khi
giá trên trang đích khác giá trong tệp).

Phần dựng XML, dựng trang và gộp danh sách là THUẦN để kiểm không cần site.
"""
import json
import re
from urllib.parse import quote
from xml.sax.saxutils import escape

from vagabond import anh_web

# v697: ảnh nền lấy từ anh_web (một nguồn); bộ CAC_ANH_NEN gồm cả bản PNG cũ.
ANH_NEN, CAC_ANH_NEN = anh_web.ANH_NEN, anh_web.CAC_ANH_NEN

GOC = "https://thevagabondpatisserie.com"
THUONG_HIEU = "The Vagabond Pâtisserie"
# Mã danh mục sản phẩm Google: Food, Beverages & Tobacco > Food Items > Bakery.
DANH_MUC_GG = "1876"
NGUON_DAC_BIET, NGUON_MUA = "dac_biet", "theo_mua"
TEN_NGUON = {NGUON_DAC_BIET: "Đặc biệt tuần này", NGUON_MUA: "Theo mùa"}
CON, HET, DAT_TRUOC = "in_stock", "out_of_stock", "preorder"
CHU_CON = {CON: "Đang nhận đặt", HET: "Đã hết đợt này", DAT_TRUOC: "Sắp mở đặt"}
TRAN_TEN, TRAN_MO_TA = 150, 5000
TRAN_MO_TA_GG = 300
# v708 (anh Việt 02/12/2026): câu mô tả cho Google anh soạn riêng cho bánh mùa Giáng
# sinh 2026. Ô "Mô tả trên Google" ở thẻ Bánh đã ghi thì thắng bảng này.
MO_TA_GG_SOAN_SAN = {
	"BASS00061": "Classic Panettone ủ men tự nhiên, bơ AOP Échiré, vỏ cam ngâm vanilla và nho khô tẩm rum. Công thức cổ điển vùng Milano, đặt online tại The Vagabond Pâtisserie TP.HCM.",
	"BASS00062": "Classic Panettone bản Mini 250gr, ủ men tự nhiên, bơ AOP, vỏ cam vanilla và nho khô tẩm rum. Món quà Giáng sinh nhỏ xinh từ The Vagabond Pâtisserie TP.HCM.",
	"BASS00063": "Tiramittone, panettone thấm cà phê Robusta và Kahlúa, mascarpone và chocolate đen Callebaut 70%. Tiramisu trong dáng bánh Milano, đặt online tại The Vagabond Pâtisserie.",
	"BASS00064": "Tiramittone bản Mini 250gr, panettone vị tiramisu với cà phê Robusta, mascarpone và chocolate đen 70%. Quà Giáng sinh từ The Vagabond Pâtisserie TP.HCM.",
	"BASS00065": "Saigonettone, panettone mặn với trứng muối, lạp xưởng Cai Lậy, phô mai Emmental và cream cheese. Bánh Ý nói giọng Sài Gòn, đặt online tại The Vagabond Pâtisserie.",
	"BASS00066": "Saigonettone bản Mini 250gr, panettone mặn trứng muối, lạp xưởng Cai Lậy và phô mai. Quà Giáng sinh mang vị Sài Gòn từ The Vagabond Pâtisserie TP.HCM.",
	"BASS00067": "Ours Bûche, khúc gỗ chocolate ôm gấu mẹ và gấu con, phủ ganache tiramisu, nhân crémeux hạt dẻ cười và mứt cam. Bûche de Noël đặt trước 2 ngày tại The Vagabond Pâtisserie.",
	"BASS00068": "Greenwood Bûche phủ chantilly xanh, ba lớp hạt dẻ cười, mousse lựu và compote dứa mơ trên đế chocolate Ruby. Bûche de Noël đặt trước 2 ngày tại The Vagabond Pâtisserie.",
}
KHOA_DEM = "vgb_google_merchant"
SONG_DEM_GIAY = 600
MUI_GIO = "+07:00"


# ------------------------------------------------------------------ THUẦN

def anh_tuyet_doi(u, goc=GOC):
	"""THUẦN: đường dẫn ảnh đầy đủ https, hoặc "" khi không dùng được cho Google
	(rỗng, ảnh riêng tư, ảnh nền thương hiệu thay cho ảnh bánh)."""
	u = str(u or "").strip()
	if not u or u.startswith("/private") or "/private/files/" in u or u.split("?")[0].endswith(CAC_ANH_NEN):
		return ""
	if u.startswith("//"):
		u = "https:" + u
	elif u.startswith("/"):
		u = goc.rstrip("/") + u
	return u if u.startswith("https://") else ""


def bo_anh(anh, anhs, goc=GOC):
	"""THUẦN: bộ ảnh của một bánh gửi Google: ảnh chính đứng đầu, rồi các ảnh khác của bánh,
	bỏ trùng và bỏ ảnh không dùng được. MỘT nguồn cho tệp Merchant và dữ liệu Product trên trang."""
	ra = []
	for u in [anh] + list(anhs or []):
		u = anh_tuyet_doi(u, goc)
		if u and u not in ra:
			ra.append(u)
	return ra[:anh_web.SO_ANH_TOI_DA]


def mo_ta_mac_dinh(ten):
	return "%s, bánh của %s, 9 Trần Cao Vân, Phường Sài Gòn, TP. Hồ Chí Minh. Đặt online, giao tận nơi hoặc nhận tại The Vagabond." % (ten, THUONG_HIEU)


def gop_mon(nhom, goc=GOC):
	"""THUẦN: gộp các nhóm bánh thành danh sách đưa Google.

	nhom: các danh sách [{"ma", "ten", "mo_ta", "anh", "gia", "con", "tu_luc", "nguon"}],
	nhóm đứng trước thắng khi trùng mã. Bỏ bánh không có giá, không có ảnh thật
	(Google từ chối ảnh nền), không có tên."""
	ra, da = [], set()
	for ds in nhom or []:
		for m in ds or []:
			m = m or {}
			ma = str(m.get("ma") or "").strip()
			ten = chu_google(" ".join(str(m.get("ten") or "").split()))[:TRAN_TEN]
			try:
				gia = int(float(m.get("gia") or 0))
			except (TypeError, ValueError):
				gia = 0
			anh = anh_tuyet_doi(m.get("anh"), goc)
			if not ma or ma in da or not ten or gia <= 0 or not anh:
				continue
			con = m.get("con") if m.get("con") in CHU_CON else CON
			tu_luc = str(m.get("tu_luc") or "")[:16]
			if con == DAT_TRUOC and not tu_luc:
				con = HET
			da.add(ma)
			# Mô tả trống được điền ở dien_mo_ta, sau khi biết size nào là trang chính.
			ra.append({"ma": ma, "ten": ten, "mo_ta": chu_google(str(m.get("mo_ta") or "").strip())[:TRAN_MO_TA],
				"anh": anh, "gia": gia, "con": con, "tu_luc": tu_luc if con == DAT_TRUOC else "",
				"nguon": m.get("nguon") or NGUON_MUA,
				# v708: ba ô SEO Marketing ghi ở thẻ Bánh của Biên tập web.
				"tieu_de_gg": " ".join(str(m.get("tieu_de_gg") or "").split())[:TRAN_TEN],
				"mo_ta_gg": " ".join(str(m.get("mo_ta_gg") or "").split())[:TRAN_MO_TA_GG],
				"duong": chuan_duong(m.get("duong")), "the": str(m.get("the") or ""), "chinh": "",
				# v708: khoá của thẻ trên trang /in-season/<khoá>, để trang đó chỉ Google về trang này.
				"khoa_nhom": str(m.get("khoa_nhom") or ""),
				# v784: tên thẻ của món Đặc biệt tuần trên trang đặt bánh, để nút Đặt bánh mở đúng món.
				"khoa_banh": str(m.get("khoa_banh") or ""),
				"anhs": bo_anh(anh, m.get("anhs"), goc),
				"web": m.get("web") or {},
				"vi": [{"ten": " ".join(x["ten"].split()), "chu": ". ".join(", ".join(" ".join(d.split()) for d in c.split("\n")).rstrip(". ") for c in (x.get("luong"), x.get("mo_ta")) if c)} for x in m.get("vi") or []]})
	return dien_mo_ta(chon_trang_chinh(ra))


def dien_mo_ta(ds):
	"""THUẦN (06/12/2026): bánh không có mô tả trong ERP thì thân trang /mon, dữ liệu
	Product và tệp Merchant dùng câu mô tả cho Google (ô Marketing ghi ở thẻ, rồi câu
	soạn sẵn theo mã), câu mẫu "bánh của ... 9 Trần Cao Vân" chỉ còn là đường lui.
	Trước đó ba nơi này chỉ có câu mẫu khoảng 30 chữ, Google xếp trang bánh rất thấp.
	Chạy sau chon_trang_chinh: size phụ đã bỏ ô của thẻ nên lấy câu soạn riêng của size đó.
	MỘT nguồn với thẻ meta description: dùng chung mo_ta_trang."""
	for m in ds:
		if not m["mo_ta"]:
			m["mo_ta"] = (mo_ta_trang(m) or chu_google(mo_ta_mac_dinh(m["ten"])))[:TRAN_MO_TA]
	return ds


def gan_the(ds, seo):
	"""THUẦN: gắn cho từng bánh thẻ Bánh của nó và ba ô SEO Marketing ghi ở thẻ đó.
	seo: {mã: {the, tieu_de, mo_ta, duong}} (banh_web.seo_theo_ma)."""
	ra = []
	for m in ds or []:
		x = (seo or {}).get((m or {}).get("ma")) or {}
		ra.append(dict(m or {}, the=x.get("the") or "", tieu_de_gg=x.get("tieu_de") or "", mo_ta_gg=x.get("mo_ta") or "", duong=x.get("duong") or ""))
	return ra


def chon_trang_chinh(ds):
	"""THUẦN: một thẻ Bánh gộp nhiều size (bản lớn, bản Mini) thì trang /mon của size
	lớn (giá cao nhất) là trang chính: nó mang tiêu đề, mô tả, đường link Marketing
	ghi ở thẻ. Trang các size còn lại giữ tên, link theo mã và canonical của chính
	mình (Google Merchant đối chiếu giá trên đúng trang của từng size, nên không trỏ
	canonical sang size khác); "chinh" ghi mã size lớn. Hai thẻ trùng link: thẻ trước giữ."""
	lon = {}
	for m in ds:
		if m.get("the") and (m["the"] not in lon or m["gia"] > lon[m["the"]]["gia"]):
			lon[m["the"]] = m
	da = set()
	phu = []
	for m in ds:
		c = lon.get(m.get("the"))
		if c is not None and c is not m:
			m.update(tieu_de_gg="", mo_ta_gg="", duong="", chinh=c["ma"])
			phu.append((m, c))
		elif m.get("duong"):
			if m["duong"] in da:
				m["duong"] = ""
			da.add(m["duong"])
	# v728 (anh Việt 07/12/2026): trang size phụ (bản Mini) cũng mang đường dẫn chữ khi thẻ Bánh đã có
	# đường link: lấy từ chính tên bánh của size đó (mini-classic-panettone). Link theo mã cũ tự chuyển
	# 301 (tim_trang). Trùng đường khác hoặc tên không ra chữ thì giữ link theo mã.
	ma_dang_dung = set(m["ma"].lower() for m in ds)
	for m, c in phu:
		d = duong_tu_ten(m.get("ten")) if c.get("duong") else ""
		if d and d not in da and d.lower() not in ma_dang_dung:
			m["duong"] = d
			da.add(d)
	return ds


def duong_tu_ten(ten):
	"""THUẦN: đường dẫn chữ từ tên bánh: bỏ chữ "Bánh" đầu tên và phần quy cách sau dấu phẩy,
	bỏ dấu, nối bằng gạch. "Bánh Mini Classic Panettone, 250 gr/bánh" thành mini-classic-panettone."""
	import unicodedata

	goc = re.sub(r"^bánh\s+", "", str(ten or "").split(",")[0].strip(), flags=re.I)
	khong_dau = "".join(ch for ch in unicodedata.normalize("NFD", goc.lower()) if not unicodedata.combining(ch)).replace("đ", "d")
	return chuan_duong(re.sub(r"[^a-z0-9]+", "-", khong_dau).strip("-"))


def trang_chinh(ds, m):
	"""THUẦN: bánh có trang chính của trang này (chính nó khi là size lớn hoặc bánh một size)."""
	return (tim(ds, m["chinh"]) if m.get("chinh") else None) or m


def chu_google(s):
	"""THUẦN (v708): chữ của bánh đưa lên Google và trang /mon/<mã>. Tên món trong
	ERP gõ "Buche" không dấu, Google và khách tìm "Bûche"; địa chỉ tiệm ghi theo
	phường mới (Phường Sài Gòn), không còn Quận 1."""
	s = re.sub(r"\bBuche\b", "Bûche", str(s or ""))
	return re.sub(r"(9 Trần Cao Vân,?\s*)(?:Quận 1|Q\.\s?1|District 1)\b", r"\1Phường Sài Gòn", s)


def tieu_de_trang(m):
	"""THUẦN: thẻ title của trang /mon/<mã>: ô Tiêu đề trên Google nếu Marketing đã
	ghi, không thì tên bánh kèm tên tiệm."""
	return chu_google(m.get("tieu_de_gg") or "") or chu_google(m["ten"]) + " · " + THUONG_HIEU


def mo_ta_trang(m):
	"""THUẦN: thẻ meta description của trang /mon/<mã>: ô Mô tả trên Google nếu
	Marketing đã ghi, rồi câu soạn sẵn theo mã, rồi 160 ký tự đầu của mô tả bánh."""
	return chu_google(m.get("mo_ta_gg") or MO_TA_GG_SOAN_SAN.get(m.get("ma")) or m["mo_ta"][:160])


def tim_theo_duong(ds, doan):
	"""THUẦN: bánh ứng với trang /in-season/<đoạn> của trang đặt bánh. Đoạn là mã
	hàng (thẻ một size) hoặc khoá của thẻ gộp nhiều size; thẻ gộp thì lấy size
	lớn (giá cao nhất), đúng size trang đặt bánh xếp đầu. Không thấy thì None."""
	doan = str(doan or "").strip()
	if not doan:
		return None
	from vagabond.mua_vu_web import khoa_con_dung

	khoa = khoa_con_dung([m.get("khoa_nhom") for m in ds or []], doan)
	cung = [m for m in ds or [] if khoa and m.get("khoa_nhom") == khoa]
	m = tim(ds, doan) or (max(cung, key=lambda m: m["gia"]) if cung else None)
	return trang_chinh(ds, m) if m else None


def ten_tren_web(g):
	"""THUẦN (01/01/2027): tên Marketing đặt ở ô Nhóm trên web của Mùa vụ, để trang /mon trùng tên với trang đặt
	bánh. Thẻ gộp nhiều size thì trả "" (mỗi size giữ tên riêng), chưa đặt tên nhóm cũng vậy."""
	g = g or {}
	return str(g.get("ten") or "").strip() if g.get("gop") and len(g.get("sizes") or []) == 1 else ""


def giu_cum(ten):
	"""THUẦN: dấu cách trong ngoặc kép thành dấu cách dính, để tên như "Eau de Mùi" không bị cắt đôi khi xuống dòng."""
	return re.sub(r'"[^"]*"', lambda x: x.group(0).replace(" ", "\u00a0"), str(ten or ""))


def noi_dung_trang(d, g, m):
	"""THUẦN (01/01/2027): phần trang /mon lấy chung nguồn với bảng chi tiết trên trang đặt bánh: bộ ảnh, mô tả, thẻ vị,
	dị ứng, bảo quản, lịch nhận, mức miễn phí giao theo số hộp. Không đưa vào tệp gửi Google (mô tả ở thẻ Bánh
	có câu ưu đãi, Google không nhận chữ khuyến mại trong mô tả sản phẩm)."""
	if not g:
		return {}
	anhs = [u for u in g.get("anhs") or [] if u]
	# Thẻ gộp nhiều size: ảnh của đúng size đang xem đứng đầu.
	if anhs and len(g.get("sizes") or []) > 1 and m.get("anh"):
		anhs = [m["anh"]] + [u for u in anhs if u != m["anh"]]
	hop = d.get("mien_phi_hop")
	return {"anhs": anhs[:5], "mo_ta": g.get("mo_ta") or "", "vi": g.get("vi_hinh") or [], "di_ung": g.get("di_ung") or "",
		"bao_quan": g.get("bao_quan") or "", "loai": g.get("loai") or "", "luat": d.get("luat") or {}, "den_ngay": d.get("den_ngay") or "",
		"hop": hop if hop and hop.get("ma") == m.get("ma") else None}


def mon_theo_mua(d):
	"""THUẦN: kết quả mua_vu.hang_theo_mua() thành danh sách bánh Theo mùa, mỗi bánh
	kèm khoá thẻ của nó trên trang /in-season. Mô tả giữ như trước (ruột hộp, trống
	thì câu mẫu): trang /mon/<mã> khách thấy không đổi."""
	d = d or {}
	nhom = {s.get("ma"): g for g in d.get("nhom") or [] for s in g.get("sizes") or []}
	return [{"ma": m.get("ma"), "ten": ten_tren_web(nhom.get(m.get("ma"))) or m.get("ten"), "web": noi_dung_trang(d, nhom.get(m.get("ma")), m), "mo_ta": m.get("ruot") or "", "anh": m.get("anh"),
		"gia": m.get("gia"), "con": HET if m.get("het") else CON, "nguon": NGUON_MUA, "khoa_nhom": (nhom.get(m.get("ma")) or {}).get("khoa") or "",
		# 28/12/2026: bộ ảnh và các vị trong hộp, cho dữ liệu Product của Google.
		"anhs": (nhom.get(m.get("ma")) or {}).get("anhs") or [], "vi": (nhom.get(m.get("ma")) or {}).get("vi_hinh") or []}
		for m in d.get("mon") or []]


def duong_dat(m):
	"""THUẦN (v784, anh Việt 11/12/2026): link nút "Đặt bánh" trên trang /mon mở thẳng
	đúng bánh trên trang đặt bánh, không về trang chủ.
	  - bánh theo mùa: khung chọn bánh của mùa, chọn sẵn đúng size của trang này
	    (/in-season/<mã size>, kho-banh.js timNhomMua nhận cả mã size);
	  - món Đặc biệt tuần: khung chọn bánh của món (/banh/<tên thẻ>, cùng luật slug thuan.js);
	  - thiếu dữ liệu: trang đặt bánh như cũ.
	Viết dạng /banh#/<màn> để chạy trên mọi tên miền: tên miền khách tự đổi sang đường
	sạch lúc nạp trang (duong-sach.js doiLinkCu), tên miền khác giữ #/ như cũ."""
	m = m or {}
	ma = str(m.get("ma") or "").strip()
	if m.get("nguon") == NGUON_MUA and ma:
		return "/banh#/in-season/" + quote(ma, safe="")
	if m.get("nguon") == NGUON_DAC_BIET and m.get("khoa_banh"):
		from vagabond.in_san_web import slug

		s = slug(m["khoa_banh"])
		if s:
			# Codex #726: giữ đúng cỡ của trang (?co=<mã>), trang đặt bánh chọn sẵn cỡ đó.
			return "/banh?co=" + quote(ma, safe="") + "#/banh/" + s if ma else "/banh#/banh/" + s
	return "/banh"


def duong_sach(d):
	"""THUẦN (v784): đường dạng /banh#/<màn> thành đường sạch của tên miền khách (/<màn>),
	"/banh" thành "/". Dùng cho link gửi khách qua chat, luôn ở tên miền khách."""
	d = str(d or "")
	m = re.match(r"^/banh(\?[^#]*)?#(/.*)$", d)
	if m:
		return m.group(2) + (m.group(1) or "")
	return "/" if d in ("", "/banh") else d


def link_dat_theo_ma(web, cakes, goc=GOC):
	"""THUẦN (v784, anh Việt 11/12/2026): mã hàng -> link mở thẳng khung chọn bánh trên trang đặt
	bánh, cho thẻ Gửi món trong Chat tư vấn khách (trước: link trang /mon cho Google, hoặc trang chủ).
	  - bánh trên trang đặt bánh (cakes của in_san_web.danh_muc): /banh/<tên bánh> (slug thuan.js);
	  - bánh theo mùa, món Đặc biệt tuần (web = mon_dua_google): theo duong_dat, thắng dòng trên.
	Mã không có ở đâu thì không có trong kết quả; nơi gọi tự về trang chủ."""
	from vagabond.in_san_web import slug

	goc = str(goc or "").rstrip("/")
	ra = {}
	for c in cakes or []:
		s = slug((c or {}).get("k"))
		if not s:
			continue
		for z in c.get("sizes") or []:
			if z.get("id"):
				# Codex #726: mỗi cỡ một link, trang đặt bánh chọn sẵn đúng cỡ Sales gửi.
				ra.setdefault(z["id"], goc + "/banh/" + s + "?co=" + quote(str(z["id"]), safe=""))
	for m in web or []:
		if (m or {}).get("ma"):
			d = duong_sach(duong_dat(m))
			if d != "/" or m["ma"] not in ra:
				ra[m["ma"]] = goc + d
	return ra


def quy_cach(ten):
	"""THUẦN (v784): phần quy cách ngắn của tên một size, cho chip chọn cỡ trên trang /mon.
	"Bánh Mini Classic Panettone, 250 gr/bánh" -> "250 gr/bánh"; "Bánh X 16cm" -> "16cm"; không có thì ""."""
	t = " ".join(str(ten or "").split())
	if "," in t:
		return t.rsplit(",", 1)[1].strip()[:16]
	m = re.search(r"(\d+\s?cm)$", t, flags=re.I)
	return m.group(1) if m else ""


def cac_co(ds, m, goc=""):
	"""THUẦN (v784): các size của cùng một bánh (cùng thẻ trên /in-season, hoặc cùng món Đặc biệt
	tuần) để trang /mon có chip chọn cỡ, rẻ trước. Một size thì rỗng (không hiện chip).
	Trả [{gia, nhan, duong, on}]."""
	m = m or {}
	k = "khoa_nhom" if m.get("nguon") == NGUON_MUA else "khoa_banh"
	if not m.get(k):
		return []
	cung = [x for x in ds or [] if x.get("nguon") == m.get("nguon") and x.get(k) == m.get(k)]
	if len(cung) < 2:
		return []
	cung.sort(key=lambda x: (x.get("gia") or 0, x.get("ma") or ""))
	return [{"gia": chu_gia(x.get("gia") or 0), "nhan": quy_cach(x.get("ten")), "duong": duong_cua(x, goc),
		"on": x.get("ma") == m.get("ma")} for x in cung]


def duong_mon(ma, goc=GOC):
	return goc.rstrip("/") + "/mon/" + quote(str(ma), safe="")


def chuan_duong(v):
	"""THUẦN (v708): đường link Marketing đặt cho trang một bánh ở Biên tập web, ví dụ
	classic-panettone. Chỉ chữ thường không dấu, số và gạch nối, 3 tới 80 ký tự,
	không gạch nối ở đầu, cuối. Sai dạng thì "" (trang dùng link theo mã)."""
	v = str(v or "").strip()
	return v if re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{1,78})[a-z0-9]", v) and "--" not in v else ""


def duong_cua(m, goc=GOC):
	"""THUẦN: link trang của một bánh: link Marketing đặt nếu có, không thì theo mã.
	MỘT nguồn cho tệp gửi Google, sơ đồ trang, canonical và dữ liệu Product."""
	return goc.rstrip("/") + "/mon/" + m["duong"] if m.get("duong") else duong_mon(m["ma"], goc)


def tim_trang(ds, doan):
	"""THUẦN: bánh của trang /mon/<đoạn>. Trả (bánh, vào_bằng_mã_cũ): đoạn là mã hàng
	mà bánh đã có link riêng thì trang chuyển hẳn sang link riêng."""
	doan = str(doan or "").strip()
	m = tim(ds, doan)
	if m:
		return m, bool(m.get("duong"))
	return next((x for x in ds or [] if doan and x.get("duong") == doan), None), False


def luc_gg(luc):
	"""THUẦN: "YYYY-MM-DDTHH:MM" giờ Việt Nam thành dạng ISO 8601 có múi giờ."""
	luc = str(luc or "")[:16]
	return luc + MUI_GIO if len(luc) == 16 else ""


def xml_tep(ds, goc=GOC):
	"""THUẦN: tệp RSS 2.0 có không gian tên g: theo đặc tả dữ liệu sản phẩm của Google."""
	e = lambda s: escape(str(s if s is not None else ""))
	dong = ['<?xml version="1.0" encoding="UTF-8"?>',
		'<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">', "<channel>",
		"<title>%s</title>" % e(THUONG_HIEU), "<link>%s</link>" % e(goc.rstrip("/") + "/"),
		"<description>%s</description>" % e("Bánh đặc biệt tuần này và bánh theo mùa của " + THUONG_HIEU)]
	for m in ds or []:
		dong.append("<item>")
		dong.append("<g:id>%s</g:id>" % e(m["ma"]))
		dong.append("<title>%s</title>" % e(m["ten"]))
		dong.append("<description>%s</description>" % e(m["mo_ta"]))
		dong.append("<link>%s</link>" % e(duong_cua(m, goc)))
		dong.append("<g:image_link>%s</g:image_link>" % e(m["anh"]))
		# 31/12/2026: Google chấm "Hình ảnh cho mỗi mặt hàng" theo số ảnh gửi kèm; trước đó tệp chỉ có một ảnh.
		for u in (m.get("anhs") or [])[1:]:
			dong.append("<g:additional_image_link>%s</g:additional_image_link>" % e(u))
		dong.append("<g:availability>%s</g:availability>" % e(m["con"]))
		if m["con"] == DAT_TRUOC:
			dong.append("<g:availability_date>%s</g:availability_date>" % e(luc_gg(m["tu_luc"])))
		dong.append("<g:price>%d VND</g:price>" % m["gia"])
		dong.append("<g:brand>%s</g:brand>" % e(THUONG_HIEU))
		dong.append("<g:condition>new</g:condition>")
		dong.append("<g:identifier_exists>no</g:identifier_exists>")
		dong.append("<g:google_product_category>%s</g:google_product_category>" % DANH_MUC_GG)
		dong.append("<g:custom_label_0>%s</g:custom_label_0>" % e(m["nguon"]))
		dong.append("</item>")
	dong += ["</channel>", "</rss>"]
	return "\n".join(dong) + "\n"


def con_theo_suat(con_dot, toi_da, da_dat):
	"""THUẦN: tình trạng một bánh của đợt Đặc biệt. Đợt đang mở mà bánh đã hết suất
	(số tối đa trừ số đã đặt còn 0) thì hết, đúng như trang đặt bánh khoá món đó (Codex
	#587). Để trống số tối đa là không giới hạn."""
	if con_dot != CON or not str(toi_da or "").strip():
		return con_dot
	try:
		return CON if int(toi_da) - int(da_dat or 0) > 0 else HET
	except (TypeError, ValueError):
		return con_dot


def chu_gia(gia):
	return "{:,}".format(int(gia)).replace(",", ".") + " ₫"


def product_ld(m, goc=GOC):
	"""THUẦN: khối Product của một bánh, cho trang /mon/<mã> và trang /in-season/<bánh>: đủ bộ ảnh, giá,
	tình trạng còn hàng, các vị trong hộp (Google đối chiếu với tệp)."""
	offer = {"@type": "Offer", "price": str(m["gia"]), "priceCurrency": "VND",
		"availability": "https://schema.org/" + {CON: "InStock", HET: "OutOfStock", DAT_TRUOC: "PreOrder"}[m["con"]],
		"url": duong_cua(m, goc), "itemCondition": "https://schema.org/NewCondition"}
	if m["con"] == DAT_TRUOC and m.get("tu_luc"):
		offer["availabilityStarts"] = luc_gg(m["tu_luc"])
	d = {"@context": "https://schema.org", "@type": "Product", "sku": m["ma"], "name": m["ten"],
		"description": m["mo_ta"], "image": m.get("anhs") or [m["anh"]], "brand": {"@type": "Brand", "name": THUONG_HIEU},
		"offers": offer}
	if m.get("vi"):
		d["additionalProperty"] = [{"@type": "PropertyValue", "name": x["ten"], "value": x["chu"] or x["ten"]} for x in m["vi"]]
	return d


def json_ld(m, goc=GOC):
	"""THUẦN: product_ld dạng chuỗi nhúng thẳng vào thẻ script của trang /mon."""
	# Chặn "</script>" trong chữ Marketing gõ làm gãy thẻ script.
	return json.dumps(product_ld(m, goc), ensure_ascii=False).replace("</", "<\\/")


# 06/12/2026: trang cấp trên của trang một bánh, cho đường dẫn mục và liên kết nội bộ.
# Mọi chữ khách thấy trên trang /mon nằm trong sổ nhãn (chu-mac-dinh.json, khoá mon725_*,
# nhóm Chi tiết bánh), Marketing sửa ở Biên tập web (luật 2b.20, Codex #663).
TRANG_NHOM = {NGUON_MUA: ("mon725_nhom_mua", "/in-season"), NGUON_DAC_BIET: ("mon725_nhom_tuan", "/")}
KHOA_CHIP = {NGUON_MUA: "mon725_chip_mua", NGUON_DAC_BIET: "mon725_chip_tuan"}
KHOA_TINH_TRANG = {CON: "mon725_con", HET: "mon725_het", DAT_TRUOC: "mon725_sap_mo"}
TRAN_CUNG_NHOM = 8


def chu(nhan, khoa):
	"""THUẦN: chữ của một khoá sổ nhãn trang /mon. nhan là bộ đã xuất bản
	(noi_dung_web.nhan_cong_khai, đã điền mặc định); thiếu khoá thì lấy mặc định
	trong sổ, để trang không bao giờ hiện chữ rỗng."""
	v = (nhan or {}).get(khoa)
	if isinstance(v, str) and v.strip():
		return v.strip()
	from vagabond import noi_dung_web
	return noi_dung_web.NHAN[khoa]["mac_dinh"]


def nhom_cua(m, nhan=None):
	"""THUẦN: (tên mục cha, đường mục cha) của trang một bánh, tên theo sổ nhãn."""
	khoa, duong = TRANG_NHOM.get(m.get("nguon"), TRANG_NHOM[NGUON_MUA])
	return chu(nhan, khoa), duong


def la_trang_chinh(m):
	"""THUẦN: trang này là trang chính của thẻ (size lớn hoặc bánh một size)."""
	return not m.get("chinh")


def cung_nhom(ds, m, goc=""):
	"""THUẦN (06/12/2026): các bánh khác cùng nhóm (cùng mùa, cùng đợt đặc biệt) để trang
	/mon/<mã> trỏ sang nhau. Trước đó không trang nào trỏ tới trang bánh, Google chỉ biết
	chúng qua sơ đồ trang. Chỉ lấy trang chính (bỏ size phụ), bỏ chính bánh này và size
	lớn của nó, tối đa TRAN_CUNG_NHOM bánh. Trả [{ten, duong, anh}]."""
	bo = {m.get("ma"), m.get("chinh")}
	ra = []
	for x in ds or []:
		if x.get("nguon") != m.get("nguon") or x.get("ma") in bo or not la_trang_chinh(x):
			continue
		ra.append({"ten": chu_google(x["ten"]), "duong": duong_cua(x, goc), "anh": x.get("anh") or "",
			"gia": chu_gia(x.get("gia") or 0)})
		if len(ra) >= TRAN_CUNG_NHOM:
			break
	return ra


def _ld(d):
	# Chặn "</script>" trong chữ Marketing gõ làm gãy thẻ script.
	return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def json_ld_duong_dan(m, goc=GOC, nhan=None):
	"""THUẦN (06/12/2026): dữ liệu BreadcrumbList của trang /mon/<mã>:
	Trang chủ > nhóm của bánh > tên bánh, để Google hiện đường dẫn mục trên kết quả.
	Tên mục cùng nguồn sổ nhãn với đường dẫn khách thấy."""
	ten_nhom, duong_nhom = nhom_cua(m, nhan)
	goc = goc.rstrip("/")
	muc = [(chu(nhan, "mon725_trang_chu"), goc + "/"), (ten_nhom, goc + duong_nhom), (chu_google(m["ten"]), duong_cua(m, goc))]
	if duong_nhom == "/":
		muc.pop(1)
	return _ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
		{"@type": "ListItem", "position": i + 1, "name": ten, "item": url} for i, (ten, url) in enumerate(muc)]})


def ds_mua_ld(ds, goc=GOC):
	"""THUẦN (06/12/2026): khối ItemList (dict) của trang /in-season trỏ trang /mon của
	từng bánh theo mùa (trang chính, bỏ size phụ). Không có bánh thì None."""
	ds = [m for m in ds or [] if m.get("nguon") == NGUON_MUA and la_trang_chinh(m)]
	if not ds:
		return None
	return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
		{"@type": "ListItem", "position": i + 1, "name": chu_google(m["ten"]), "url": duong_cua(m, goc)}
		for i, m in enumerate(ds)]}


def chu_tinh_trang(m, nhan=None):
	"""THUẦN: chữ tình trạng trên trang /mon, theo sổ nhãn (v725, Codex #663)."""
	if m["con"] == DAT_TRUOC and m.get("tu_luc"):
		t = m["tu_luc"]
		mau = chu(nhan, "mon725_mo_dat")
		return mau.replace("{gio}", "%s:%s" % (t[11:13], t[14:16])).replace("{ngay}", "%s/%s" % (t[8:10], t[5:7]))
	return chu(nhan, KHOA_TINH_TRANG[m["con"]])


def tim(ds, ma):
	ma = str(ma or "").strip()
	return next((m for m in ds or [] if m["ma"] == ma), None)


# --------------------------------------------------------- CHẠM HỆ THỐNG

def _noi_dung_ma():
	"""{mã: {"ten", "mo_ta"}} Marketing đã sửa ở mục Trang từng bánh của biên tập web."""
	try:
		from vagabond import noi_dung_web
		return (noi_dung_web._ban_cong_khai() or {}).get("san_pham") or {}
	except Exception:
		return {}


def _ap_noi_dung(m, nd):
	x = nd.get(m["ma"]) or {}
	if str(x.get("ten") or "").strip():
		m["ten"] = str(x["ten"]).strip()
	if str(x.get("mo_ta") or "").strip():
		m["mo_ta"] = str(x["mo_ta"]).strip()
	return m


def _dac_biet():
	"""Các size của từng món trong đợt Đặc biệt tuần này khách đang thấy."""
	import frappe

	from vagabond import banh_web, dac_biet_tuan as dbt
	from vagabond.kiem_banh import _tach_ten_size

	dot = dbt.dot_cong_khai()
	if not dot:
		return []
	tt = dbt.trang_thai(dot, dbt.luc_vn())
	con = {"mo": CON, "chua_mo": DAT_TRUOC}.get(tt, HET)
	khoa = [m["khoa"] for m in dot.get("mon_dt") or []]
	the = {x.khoa: x for x in frappe.get_all(banh_web.DT, filters={"khoa": ["in", khoa]},
		fields=["khoa", "ten", "trang_thai", "anh", "mo_ta", "ma_hang"], limit_page_length=0, ignore_permissions=True)} if khoa else {}
	# Số đã đặt từng bánh: cùng hàm trang đặt bánh dùng để khoá món hết suất (MỘT nguồn).
	dat = dbt.da_dat(dot, dbt.ma_theo_khoa(dot)) if con == CON else {}
	ma_all = [ma for x in the.values() for ma in banh_web.tach_dong(x.ma_hang)]
	it = {x.item_code: x for x in frappe.get_all("Item", filters={"item_code": ["in", ma_all]},
		fields=["item_code", "item_name", "standard_rate", "disabled", "is_sales_item"], limit_page_length=0,
		ignore_permissions=True)} if ma_all else {}
	ra = []
	for m in dot.get("mon_dt") or []:
		x = the.get(m["khoa"])
		if not x or not banh_web.hien_duoc(x):
			continue
		anhs = [a["url"] for a in banh_web.doc_anh(x.anh)]
		anh = m.get("anh") or (anhs or [""])[0]
		con_mon = con_theo_suat(con, m.get("toi_da"), dat.get(m["khoa"]))
		for ma in banh_web.tach_dong(x.ma_hang):
			i = it.get(ma)
			if not i or i.disabled or not i.is_sales_item:
				continue
			cm = _tach_ten_size(i.item_name)[1]
			ra.append({"ma": ma, "ten": ("%s %dcm" % (x.ten, cm)) if cm else x.ten, "mo_ta": m.get("mo_ta") or x.mo_ta or "",
				"anh": anh, "anhs": anhs, "gia": i.standard_rate, "con": con_mon,
				"tu_luc": dot.get("mo_don") if con == DAT_TRUOC else "", "nguon": NGUON_DAC_BIET, "khoa_banh": m["khoa"]})
	return ra


def _theo_mua():
	from vagabond.mua_vu import hang_theo_mua

	return mon_theo_mua(hang_theo_mua())


def mon_dua_google(lam_moi=False):
	"""MỘT NGUỒN cho tệp /google-merchant.xml và trang /mon/<mã>. Nhớ 10 phút vì
	hàng theo mùa đọc danh mục Pancake. Một nhóm lỗi không làm mất nhóm kia."""
	import frappe

	if not lam_moi:
		try:
			c = frappe.cache().get_value(KHOA_DEM)
			if c is not None:
				return c
		except Exception:
			pass
	nhom = []
	for ham, ten in ((_dac_biet, "Đặc biệt tuần này"), (_theo_mua, "Theo mùa")):
		try:
			nhom.append(ham())
		except Exception:
			frappe.log_error(title="Google Merchant: không đọc được nhóm %s" % ten, message=frappe.get_traceback())
			nhom.append([])
	nd = _noi_dung_ma()
	# v708: tiêu đề, mô tả, đường link Marketing ghi ở thẻ Bánh; đọc hỏng thì trang
	# vẫn chạy với tên bánh và link theo mã.
	try:
		from vagabond import banh_web

		seo = banh_web.seo_theo_ma()
	except Exception:
		frappe.log_error(title="Google Merchant: không đọc được ô SEO của thẻ Bánh", message=frappe.get_traceback())
		seo = {}
	ra = gop_mon([gan_the([_ap_noi_dung(dict(m), nd) for m in ds], seo) for ds in nhom])
	try:
		frappe.cache().set_value(KHOA_DEM, ra, expires_in_sec=SONG_DEM_GIAY)
	except Exception:
		pass
	return ra
