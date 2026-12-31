# -*- coding: utf-8 -*-
"""Size của món bán ra: chọn trong khuôn, không gõ tự do (anh Việt 31/12/2026).

Vì sao có tệp này
-----------------
Màn Đề xuất món mới có một ô "Quy cách hoặc size" gõ tay. Bánh ổ bốn cỡ thì người đề
xuất gõ cả bốn cỡ vào một ô, duyệt xong ra đúng một mã sai. Ghi "12cm" thiếu chữ size
thì web không đọc ra cỡ bánh (kiem_banh.RE_SIZE) và bày thành một bánh riêng.

Mỗi size là một KHOÁ "loại:số", ví dụ "cm:12", "gram:110", "chu:lon"; khoá trống là món
một cỡ. Chữ gắn vào tên mã hàng luôn do nhan() viết, nên mọi mã cùng một kiểu chữ. Cả
tệp là phép THUẦN, không chạm hệ.
"""

import re
import statistics

from vagabond import tim_kiem

# k, tên nút, đơn vị sau ô số, khuôn chữ trong tên mã, khuôn chữ gọn, số nhỏ nhất, lớn nhất.
LOAI = (
	("cm", "Đường kính", "cm", "size %dcm", "%d cm", 4, 60),
	("gram", "Khối lượng", "gram", "%d gram", "%d gram", 5, 20000),
	("ml", "Dung tích", "ml", "%d ml", "%d ml", 10, 5000),
	("cai", "Hộp nhiều cái", "cái", "hộp %d cái", "Hộp %d cái", 2, 100),
)
_LOAI = {x[0]: x for x in LOAI}
# Size gọi bằng chữ.
CHU = (("nho", "size nhỏ", "Size nhỏ"), ("vua", "size vừa", "Size vừa"), ("lon", "size lớn", "Size lớn"),
	("slice", "slice", "Slice"))
_CHU = {x[0]: x for x in CHU}
MOT_CO = ""
TOI_DA_SIZE = 12
# Giá lệch quá mức này so với gợi ý thì nhắc soát lại (thiếu hoặc thừa số 0). Chỉ nhắc.
LECH_THAP, LECH_CAO = 0.5, 2.0

_DV = {"cm": "cm", "gram": "gram", "gam": "gram", "gr": "gram", "g": "gram", "ml": "ml"}
_RE_DO = re.compile(r"^(?:size|cỡ|ø|đường kính)?\s*ø?\s*(\d+)\s*(cm|gram|gam|gr|g|ml)?$", re.I)
_RE_HOP = re.compile(r"^(?:hộp|set)\s*(\d+)\s*(?:cái|bánh|viên)$", re.I)
_RE_NGAT = re.compile(r"\s*(?:[,;/+&|\n]|\bvà\b|\s-\s)\s*", re.I)
_CHU_DOC = {"nhỏ": "nho", "vừa": "vua", "lớn": "lon", "slice": "slice"}
# Cỡ nằm trong tên: "size 12cm", "Ø 12 cm", "110 gram", "250ml", "hộp 6 cái", "size lớn".
_RE_TRONG_TEN = re.compile(
	r"[\s,(]*(?<![\w.,])(?<!x )((?:size|cỡ)\s*\d+\s*(?:cm)?|ø?\s*\d+\s*cm|\d+\s*(?:gram|gam|gr|g|ml)|hộp\s*\d+\s*(?:cái|bánh|viên)|size\s+(?:nhỏ|vừa|lớn))(?!\w)(?!\s*x\s*\d)\)?",
	re.I)


def _gon(s):
	return " ".join(str(s or "").split())


def khoa(k):
	"""Khoá size sạch, hoặc None khi không đúng khuôn. THUẦN."""
	t = _gon(k).lower()
	if t == MOT_CO:
		return MOT_CO
	loai, _, so = t.partition(":")
	if loai == "chu":
		return t if so in _CHU else None
	x = _LOAI.get(loai)
	if not x or not re.fullmatch(r"[0-9]{1,5}", so) or not x[5] <= int(so) <= x[6]:
		return None
	return "%s:%d" % (loai, int(so))


def nhan(k):
	"""Chữ gắn vào tên mã hàng: "size 12cm". Món một cỡ thì trống. THUẦN."""
	k = khoa(k)
	if not k:
		return ""
	loai, _, so = k.partition(":")
	return _CHU[so][1] if loai == "chu" else _LOAI[loai][3] % int(so)


def ngan(k):
	"""Chữ gọn trên nút và dòng giá: "12 cm". THUẦN."""
	k = khoa(k)
	if not k:
		return "Một cỡ"
	loai, _, so = k.partition(":")
	return _CHU[so][2] if loai == "chu" else _LOAI[loai][4] % int(so)


def khuon():
	"""Khuôn size cho màn: loại đo, đơn vị, chữ gọn, số nhỏ nhất và lớn nhất; size bằng chữ. THUẦN."""
	return {"loai": [{"k": x[0], "ten": x[1], "dv": x[2], "ngan": x[4], "tu": x[5], "den": x[6]} for x in LOAI],
		"chu": [{"k": "chu:" + x[0], "ngan": x[2]} for x in CHU], "toi_da": TOI_DA_SIZE}


def thu_tu(k):
	"""Xếp size từ nhỏ tới lớn, cùng loại đứng cạnh nhau. THUẦN."""
	loai, _, so = str(k or "").partition(":")
	if loai == "chu":
		return (8, [x[0] for x in CHU].index(so) if so in _CHU else 99)
	ds = [x[0] for x in LOAI]
	return (ds.index(loai) if loai in ds else -1, int(so) if so.isdigit() else 0)


def _doc_mot(t, dv=None):
	t = _gon(t).strip(" .()")
	m = _RE_DO.match(t)
	if m:
		loai = _DV.get((m.group(2) or "").lower()) or dv or "cm"
		return khoa("%s:%s" % (loai, m.group(1)))
	m = _RE_HOP.match(t)
	if m:
		return khoa("cai:%s" % m.group(1))
	c = re.sub(r"^size\s+", "", t.lower())
	return "chu:" + _CHU_DOC[c] if c in _CHU_DOC else None


def doc(chu):
	"""Mọi size đọc được trong ô quy cách gõ tay của phiếu và mã cũ. THUẦN.

	"12cm, 14cm và 16cm" ra ba khoá; "12, 14, 16 cm" thì đơn vị cuối áp cho cả ba. Có
	đoạn không hiểu ("30 x 11 cm", "16cm cao 8cm") thì trả None: không đoán."""
	ds = [d for d in _RE_NGAT.split(_gon(chu)) if d]
	if not ds:
		return []
	dv = None
	for d in reversed(ds):
		m = _RE_DO.match(d.strip(" .()"))
		if m and m.group(2):
			dv = _DV[m.group(2).lower()]
			break
	ra = []
	for d in ds:
		k = _doc_mot(d, dv)
		if k is None:
			return None
		if k not in ra:
			ra.append(k)
	return ra


def nhieu_size(chu):
	"""Ô quy cách đang ghi gộp từ hai size trở lên: một mã chỉ mang một size. THUẦN."""
	return len(doc(chu) or []) > 1


def cau_gop(chu):
	"""THUẦN."""
	return ('Ô size đang ghi gộp nhiều cỡ: "%s". Mỗi size là một mã với giá riêng, nên phải tạo từng size. '
		"Phiếu Đề xuất món mới thì bấm Trả lại để người đề xuất chọn lại từng size." % _gon(chu))


def chuan_quy_cach(chu):
	"""Quy cách ghi đúng một đường kính thì viết về "size 12cm", kiểu web đọc được. Chữ
	khác giữ nguyên. THUẦN."""
	t = _gon(chu)
	if re.search(r"\d\s*cm$", t, re.I):
		ds = doc(t)
		if ds and len(ds) == 1 and ds[0].startswith("cm:"):
			return nhan(ds[0])
	return t


def tach_ten(ten):
	"""("Bánh Ổ Mẫu", "cm:12") từ "Bánh Ổ Mẫu, size 12cm". Tên không ghi cỡ thì khoá trống. THUẦN."""
	t = _gon(ten)
	ds = list(_RE_TRONG_TEN.finditer(t))
	if not ds:
		m = re.match(r"^(.+?)\s*,\s*slice$", t, re.I)
		return (m.group(1), "chu:slice") if m else (t, MOT_CO)
	m = ds[-1]
	k = _doc_mot(m.group(1))
	# Hai số đo khác nhau trong một tên ("16cm cao 8cm") thì không đoán cỡ nào là size.
	if not k or len({_doc_mot(x.group(1)) for x in ds}) > 1:
		return t, MOT_CO
	return _gon((t[:m.start()] + " " + t[m.end():]).strip(" ,")), k


# ------------------------------------------------------- gợi ý từ mã đang bán

def _chu(ten):
	return tim_kiem.chuan(ten)


def _do_la(ten, k):
	"""Tên có ghi số đo mà không đọc ra size chuẩn ("30 x 11 cm"). THUẦN."""
	return k == MOT_CO and bool(re.search(r"\d\s*(?:cm|gram|gr|ml)\b", str(ten or ""), re.I))


def gom_mon(ds):
	"""Gom các mã cùng tên khác size thành một món. THUẦN.

	ds: [{"ma","ten","gia","anh"}], mới nhất đứng trước. Trả [{"ten","anh","sizes":[{"k","ma","gia"}]}]."""
	ra = {}
	for d in ds or ():
		goc, k = tach_ten(d.get("ten"))
		khoa_mon = _chu(goc)
		if not khoa_mon or _do_la(goc, k):
			continue
		m = ra.setdefault(khoa_mon, {"ten": goc, "anh": "", "sizes": []})
		m["anh"] = m["anh"] or d.get("anh") or ""
		if k not in [s["k"] for s in m["sizes"]]:
			m["sizes"].append({"k": k, "ma": d.get("ma"), "gia": int(d.get("gia") or 0)})
	for m in ra.values():
		m["sizes"].sort(key=lambda s: thu_tu(s["k"]))
	return list(ra.values())


def dau_ten(mon):
	"""Cụm mở đầu quen dùng của nhóm ("Bánh Ổ"), từ 60 phần trăm số món trở lên và ít
	nhất 3 món. Không có thì trống. THUẦN."""
	for n in (2, 1):
		dem = {}
		for m in mon or ():
			w = m["ten"].split()
			if len(w) > n:
				k = _chu(" ".join(w[:n]))
				dem.setdefault(k, []).append(" ".join(w[:n]))
		if dem:
			cum = max(dem.values(), key=len)
			if len(cum) >= 3 and len(cum) >= 0.6 * len(mon):
				return max(sorted(set(cum)), key=cum.count)
	return ""


def _chu_rieng(ten, bo):
	return {w for w in _chu(ten).split() if len(w) > 1 and not w.isdigit()} - bo


def xep_giong(ten, mon):
	"""Xếp món theo số chữ riêng trùng với tên đang gõ (bỏ cụm mở đầu của nhóm và các chữ
	số), rồi món nhiều size, rồi món mới hơn. Thêm "giong" vào từng món. THUẦN."""
	bo = set(_chu(dau_ten(mon)).split())
	toi = _chu_rieng(ten, bo)
	ra = [dict(m, giong=len(toi & _chu_rieng(m["ten"], bo))) for m in mon or ()]
	thu = {id(m): i for i, m in enumerate(ra)}
	return sorted(ra, key=lambda m: (-m["giong"], -len(m["sizes"]), thu[id(m)]))


def tron(gia, buoc=5000):
	return int((float(gia) + buoc / 2.0) // buoc * buoc)


def gia_tung_size(mon):
	"""{khoá: {"gia","nguon","so","thap","cao","mon"}} từ các món đã xếp bởi xep_giong. THUẦN.

	Có món gần tên cùng size thì lấy trung vị tối đa 3 món gần nhất. Không thì trung vị mọi
	món cùng nhóm cùng size. Chưa món nào có size đó thì không có khoá: màn nói chưa gợi ý
	được, không bịa số."""
	theo = {}
	for m in mon or ():
		for s in m["sizes"]:
			if s["gia"] > 0:
				theo.setdefault(s["k"], []).append((m.get("giong") or 0, m["ten"], s["gia"]))
	ra = {}
	for k, ds in theo.items():
		gan = [d for d in ds if d[0] > 0][:3]
		dung, gia = gan or ds, [d[2] for d in ds]
		ra[k] = {"gia": tron(statistics.median([d[2] for d in dung])), "nguon": "gan" if gan else "nhom", "so": len(dung),
			"thap": min(gia), "cao": max(gia), "mon": [{"ten": d[1], "gia": d[2]} for d in gan]}
	return ra


def size_quen(mon, toi_da=8):
	"""Các size nhóm này hay bán, nhiều món dùng nhất, hiện từ nhỏ tới lớn. THUẦN."""
	dem = {}
	for m in mon or ():
		for s in m["sizes"]:
			dem[s["k"]] = dem.get(s["k"], 0) + 1
	dau = sorted(dem, key=lambda k: (-dem[k], thu_tu(k)))[:toi_da]
	return [{"k": k, "ngan": ngan(k), "so": dem[k]} for k in sorted(dau, key=thu_tu)]


def nhom_hop(ten, ds, toi_da=3):
	"""Nhóm món nên chọn cho cái tên đang gõ, theo tên các món đang bán. THUẦN.

	ds: [{"ten","nhom"}]. Hai chữ đầu trùng nhau ("Bánh Ổ") là dấu mạnh nhất."""
	toi = _chu(tach_ten(ten)[0]).split()
	if len(toi) < 2:
		return []
	bo, diem = set(toi), {}
	for d in ds or ():
		w = _chu(tach_ten(d.get("ten"))[0]).split()
		chung = len(bo & set(w))
		if chung < 2:
			continue
		diem.setdefault(d.get("nhom"), []).append(chung + (2 if w[:2] == toi[:2] else 0))
	tong = {n: sum(sorted(v, reverse=True)[:5]) for n, v in diem.items() if n}
	return sorted(tong, key=lambda n: (-tong[n], n))[:toi_da]


def gop_ngan(ds):
	"""Chữ gọn cho nhiều size: "12, 14, 16 cm". THUẦN."""
	ds = [k for k in ds if k]
	loai = {k.partition(":")[0] for k in ds}
	if len(ds) > 1 and len(loai) == 1 and loai <= {"cm", "gram", "ml"}:
		return "%s %s" % (", ".join(k.partition(":")[2] for k in ds), _LOAI[loai.pop()][2])
	return ", ".join(ngan(k) for k in ds)


def tach_thanh_phan(chu):
	"""Các thành phần trong ô chữ của phiếu, không trùng. THUẦN."""
	ra = []
	for t in re.split(r"[;,\n]", str(chu or "")):
		t = _gon(t).strip(" .-")
		if t and t.lower() not in [x.lower() for x in ra]:
			ra.append(t)
	return ra


def thanh_phan_hay_dung(ds, toi_da=8):
	"""Thành phần nhiều đề xuất cùng nhóm ghi nhất. THUẦN. ds: các ô chữ thành phần."""
	dem, chu = {}, {}
	for d in ds or ():
		for t in tach_thanh_phan(d):
			dem[t.lower()] = dem.get(t.lower(), 0) + 1
			chu.setdefault(t.lower(), t)
	return [chu[k] for k in sorted(dem, key=lambda k: (-dem[k], k))[:toi_da]]


def nhac_gia(dong):
	"""Câu nhắc soát giá, KHÔNG chặn. THUẦN. dong: [{"k","gia_ban","gia_goi_y"}]."""
	ra = []
	for d in dong or ():
		g, y = d.get("gia_ban"), d.get("gia_goi_y")
		if g and y and not LECH_THAP <= float(g) / float(y) <= LECH_CAO:
			ra.append("%s: giá %s nhiều so với các món cùng size, xem có thiếu hoặc thừa số 0 không." % (
				ngan(d["k"]), "thấp hơn" if g < y else "cao hơn"))
	xep = sorted([d for d in dong or () if d.get("k") and d.get("gia_ban")], key=lambda d: thu_tu(d["k"]))
	for a, b in zip(xep, xep[1:]):
		if thu_tu(a["k"])[0] == thu_tu(b["k"])[0] and b["gia_ban"] <= a["gia_ban"]:
			ra.append("%s đang không đắt hơn %s. Xem lại hai giá." % (ngan(b["k"]), ngan(a["k"])))
	return ra
