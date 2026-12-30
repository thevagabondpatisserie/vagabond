# -*- coding: utf-8 -*-
"""Cờ cắm bánh, phần THUẦN: đọc lời chúc trên đơn thành từng lá cờ, chọn màu theo loại bánh.

Anh Việt 29/12/2026: "Cờ màu vàng cho bánh bắp, cờ màu đỏ cho bánh cherry chẳng hạn... Sales chỉ việc cắt
chứ không cần phải đụng vào Figma nữa." Hình lá cờ và trang A4 vẽ ở trình duyệt (bep/63-don-dat-truoc.js).
"""

import hashlib
import json
import re
import unicodedata

# (mã, tên, màu nền, màu chữ). Lấy theo ảnh bánh đã cắm cờ tiệm gửi khách 20 tới 29/12/2026; nền vàng thì chữ đen.
# Mã màu lấy đúng tệp Figma "IN CỜ VGB" Sales đang dùng.
MAU = (("do", "Đỏ", "#e60046", "#ffffff"), ("vang", "Vàng", "#f8c600", "#1c1a17"), ("cam", "Cam đất", "#c45d34", "#ffffff"),
	("xanh_la", "Xanh lá", "#6f8f00", "#ffffff"), ("xanh_duong", "Xanh dương", "#211fcf", "#ffffff"),
	("hong", "Hồng", "#f054a4", "#ffffff"), ("tim", "Tím", "#7d1db5", "#ffffff"))
MA_MAU = tuple(m[0] for m in MAU)
MAU_MAC_DINH = "cam"
# Chữ có trong tên bánh (bỏ dấu, đúng từ) thì ra màu nào; dòng trên thắng dòng dưới. Vàng cho bánh bắp, đỏ cho
# bánh cherry là anh Việt nêu; các bánh khác rút từ ảnh cờ đang dùng. Màu đã nhớ cho một bánh thắng bảng này.
QUY_LUAT = (
	("do", ("cherry", "roman", "rose")),
	("vang", ("epi", "bap", "corn", "monsoon")),
	("cam", ("tira", "tiramisu", "ours")),
	("xanh_la", ("matcha", "greenwood")),
	("xanh_duong", ("candle",)),
)
# Bánh khách chọn màu (web ghi "màu bánh: ..."): cờ đi theo màu bánh. So cụm dài trước.
THEO_MAU_BANH = (("xanh duong", "xanh_duong"), ("xanh bien", "xanh_duong"), ("xanh navy", "xanh_duong"), ("xanh la", "xanh_la"),
	("hong", "hong"), ("vang", "vang"), ("cam", "cam"), ("tim", "tim"), ("do", "do"))
CHU_TOI_DA = 300
CO_CO = (100, 120, 130, 150, 160, 170, 180, 190, 200, 220)  # bề ngang lá cờ (mm), trùng CO_CO trong bep/63-don-dat-truoc.js
SO_CO_TOI_DA = 60

_RE_DONG_WEB = re.compile(r"^\s*\d{1,3}\.\s+(?P<ten>[^|]+?)\s*(?:\|\s*(?P<bit>.*))?$")
_RE_SIZE = re.compile(r"(?:,?\s*size(?:\s+bánh)?\s*|\s*Ø\s*)(\d{1,2})\s*cm\b", re.I)
_RE_SL = re.compile(r"\s+x(\d{1,3})\s*$", re.I)
_RE_BIT = re.compile(r"^(màu bánh|lời chúc|không cắm cờ|thiệp|kèm|dụng cụ)", re.I)
# Sales sửa dòng web: bỏ số thứ tự, thêm giờ hoặc "BÁNH TẶNG" lên đầu, xoá mất tên bánh.
_RE_BIT_SAU = re.compile(r"\s*\|\s*(?=(?:thiệp|kèm|dụng cụ|màu bánh)\b)", re.I)
_RE_WEB_THIEU_SO = re.compile(r"^[^|]*\bØ\s*\d{1,2}\s*cm\b[^|]*(?:$|\|)", re.I)
_RE_NHAN = re.compile(r"^\s*(?:(?:nội dung|chữ|lời chúc|ghi|viết|in|làm|cờ|cắm|trên|lên|bánh|là)\s*)+[:：]\s*|^\s*nội dung(?:\s+(?:cờ|trên cờ|ghi|in))?\s+là\s+|^\s*(?:\d{1,2}\s+cờ|cờ\s+\d{1,2}\s+bánh)\s+|^\s*cờ\s+(?=[\"“])", re.I)
_RE_KHONG = re.compile(r"^(?:không|ko|k|khong|no|none|-+|\.+)(?:\s+(?:cần|có|ghi|cắm|in|lấy|làm|để))*(?:\s+(?:cờ|co|lời chúc|gì|chữ|thiệp|nội dung))*\s*[.!]*$", re.I)
_RE_KHONG_CO = re.compile(r"(?:^|/)\s*(?:không|ko|k)\s+(?:(?:cần|cắm|in|lấy|làm|có)\s+)?cờ\s*[.!]*\s*$", re.I | re.M)
# Sales ghi giờ nhận, COD, việc cần làm chung ô với lời chúc: "18h", "trước 11g", "9h-11h / cod", "17h, HAPPY...".
_GIO = r"\d{1,2}\s*[hg](?:\s*\d{2})?(?!\w)"
_RE_GIO = re.compile(r"^(?:(?:nhận(?:\s+bánh)?|giao|trước|sau|từ|tầm|khoảng|trễ nhất|đúng|lúc|hoặc|cod(?:\s*[\d.,]+\s*k?)?|" + _GIO +
	r"(?:\s*(?:-|đến|tới)\s*" + _GIO + r")?|không trễ(?:\s+hơn)?|ghé lấy|lấy)(?!\w)[\s,:;/|.-]*)+", re.I)
_RE_VIEC = re.compile(r"^[-+*•\s]*(?:mcc\b|give\s?away|cod\b|không thu tiền|(?:làm )?hoàn tiền|bánh của |bánh .*gửi tặng|in thiệp|ghi chú thêm|không decor|thùng xốp|đá gel|nón |người nhận|sđt|đt\s*:|địa chỉ|đ/?c\s*:|thông tin|gọi |chụp |viết thiệp|xuất |giao sớm|"
	r"giao |nhận |bánh tặng|đúng thiệp|miễn phí giao|thẻ pancake|mới có|tách |tm |\[hoá đơn\])", re.I)
# Cùng phép tách với sddTachHd (bep/63): thông tin hoá đơn lẫn trong ô lời chúc không được lên cờ.
_RE_HD = re.compile(r"(c[oô]ng ty|\bcty\b|\bMST\b|m[aã] s[oố] thu[eế]|xu[aấ]t h[oó]a đ[oơ]n|xu[aấ]t ho[aá] đ[oơ]n|\bVAT\b|[\w.+-]+@[\w-]+\.[\w.]+|\b\d{10,13}\b)", re.I)


def bo_dau(s):
	s = unicodedata.normalize("NFD", str(s or "").lower())
	return "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")


def ten_gon(ten):
	"""("Bánh Ổ VERY CHERRY 2.0, size 12cm") ra ("Very Cherry 2.0", "12cm"). "Epi Ø12cm x2" ra ("Epi", "12cm")."""
	t = " ".join(unicodedata.normalize("NFC", str(ten or "")).split())
	t = _RE_SL.sub("", t)
	m = _RE_SIZE.search(t)
	co = "%scm" % m.group(1) if m else ""
	t = _RE_SIZE.sub("", t).strip(" ,-")
	t = re.sub(r"^(?:bánh\s+ổ\s+|bánh\s+)", "", t, flags=re.I).strip() or t
	return (t.title() if t.isupper() and len(t) > 3 else t), co


def khoa(ten):
	"""Khoá của một bánh, mọi cỡ và mọi cách viết hoa như nhau."""
	return " ".join(re.sub(r"[^a-z0-9.]+", " ", bo_dau(ten_gon(ten)[0])).split())[:80]


def _tim_mau(chu):
	k = " %s " % " ".join(re.sub(r"[^a-z]+", " ", bo_dau(chu)).split())
	return next((ma for ten, ma in THEO_MAU_BANH if " %s " % ten in k), "")


def mau_khach(chu):
	"""Khách xin màu trong ngoặc: "Happy Birthday (cho em cờ màu xanh dương)" ra ("Happy Birthday", "xanh_duong")."""
	s = str(chu or "")
	for m in re.finditer(r"\(([^()]*)\)", s):
		ma = _tim_mau(m.group(1)) if re.search(r"\b(cờ|màu)\b", m.group(1), re.I) else ""
		if ma:
			return " ".join((s[:m.start()] + " " + s[m.end():]).split(" ")).strip(), ma
	return s, ""


def co_khach(chu, co=""):
	"""Khách xin cỡ cờ trong ngoặc: "Happy Birthday (cờ to)" ra ("Happy Birthday", 220). Bề ngang tính bằng mm, 0 là không xin.
	Cờ to là to hơn cỡ thường của bánh đó: co "12cm" ra 150, bánh lớn hơn ra 220."""
	s, co_so = str(chu or ""), re.match(r"\d+", str(co or ""))
	to = 150 if co_so and int(co_so.group(0)) < 15 else 220
	for m in re.finditer(r"\(([^()]*\bcờ\b[^()]*)\)", s, re.I):
		x = m.group(1)
		so = re.search(r"\b(\d{1,2})\s*cm\b", x, re.I)
		r = min(CO_CO, key=lambda v: abs(v - int(so.group(1)) * 10)) if so else to if re.search(r"\b(to|lớn|bự)\b", x, re.I) else 100 if re.search(r"\bnhỏ\b", x, re.I) else 0
		if r:
			# Ngoặc ghi cả màu thì để mau_khach đọc rồi bỏ.
			return (s if _tim_mau(x) else (s[:m.start()].rstrip() + " " + s[m.end():].lstrip()).strip()), r
	return s, 0


def mau(ten, nho=None, mau_banh="", xin=""):
	"""(mã màu, nguồn). Nguồn: khach (khách xin trong lời chúc), banh (theo màu bánh khách chọn), nho (đã nhớ), quy_luat, chua (bánh chưa có màu riêng)."""
	k, mb = khoa(ten), _tim_mau(mau_banh)
	if xin in MA_MAU:
		return xin, "khach"
	if mb:
		return mb, "banh"
	if (nho or {}).get(k) in MA_MAU:
		return nho[k], "nho"
	for ma, chu in QUY_LUAT:
		if any(" %s " % c in " %s " % k for c in chu):
			return ma, "quy_luat"
	return MAU_MAC_DINH, "chua"


def la_khong_co(ten):
	"""Panettone, Saigonettone, Tiramittone không cắm cờ (web cũng không hỏi lời chúc)."""
	return any(x.endswith("ttone") for x in khoa(ten).split())


def sach_chu(chu):
	"""Chữ để in lên cờ: bỏ nhãn đứng đầu, bỏ ngoặc bao ngoài, "không" là không có chữ."""
	s = unicodedata.normalize("NFC", str(chu or "")).replace("\r", "")
	s = re.sub(r"/-heart|<3", "❤️", s)
	s = "\n".join(" ".join(d.split()) for d in s.split("\n") if d.strip())
	s = _RE_NHAN.sub("", s, count=1).strip()
	if len(s) > 1 and s[0] in "\"“'‘" and s[-1] in "\"”'’":
		s = s[1:-1].strip()
	return "" if _RE_KHONG.match(s) else s[:CHU_TOI_DA]


def bo_viec(chu):
	"""Chữ tự do Sales gõ, bỏ phần không phải lời chúc: giờ nhận, COD, việc cần làm, chữ trên thiệp, thông tin hoá đơn."""
	s = unicodedata.normalize("NFC", str(chu or "")).replace("\r", "").strip()
	m = _RE_HD.search(s)
	if m:
		s = re.sub(r"(?:thông tin|xuất|tên đơn vị|[\s,;:.\-|/])+$", "", s[:m.start()], flags=re.I)
	ra = []
	for d in s.split("\n"):
		d = _RE_BIT_SAU.split(d)[0].strip()
		if re.match(r"^thiệp\b.*:", d, re.I):
			break
		co_gio = re.search(_GIO + r"|\bcod\b", d, re.I)
		d = _RE_GIO.sub("", d).strip() if co_gio else d
		if d and not _RE_VIEC.match(d):
			ra.append(d.rstrip(" ,;"))
	return "\n".join(ra)


def _dong_web(d):
	"""Một dòng "1. Epi Ø12cm | lời chúc: ... | kèm: ..." của web. Trả None khi không phải."""
	d = re.sub(r"^\s*bánh tặng\b.*?(?=\d{1,3}\.\s)", "", unicodedata.normalize("NFC", d), flags=re.I)
	if not _RE_DONG_WEB.match(d) and _RE_WEB_THIEU_SO.match(d):
		d = "1. " + _RE_GIO.sub("", d.strip())
	m = _RE_DONG_WEB.match(d)
	if not m or not (m.group("bit") or re.search(r"Ø|\d\s*gr\b", m.group("ten"))):
		return None
	chu, cam, dang, mb = "", True, False, ""
	for b in re.split(r"\s*\|\s*", m.group("bit") or ""):
		k = _RE_BIT.match(b)
		if k:
			dang = k.group(1).lower() == "lời chúc"
			if k.group(1).lower() == "màu bánh":
				mb = b.split(":", 1)[-1].strip()
			cam = cam and k.group(1).lower() != "không cắm cờ"
			if dang:
				chu = b.split(":", 1)[1] if ":" in b else ""
		elif dang:
			chu += " | " + b  # khách gõ dấu gạch đứng trong lời chúc
	sl = _RE_SL.search(m.group("ten"))
	return {"ten": m.group("ten"), "chu": sach_chu(chu) if cam else "", "so": int(sl.group(1)) if sl else 1, "cam": cam, "mau_banh": mb}


def mau_chon(ten_mon):
	"""Món chọn màu của bánh Candle: "Chọn bánh màu Xanh Dương, Size 12 cm" ra "Xanh Dương". Không phải thì rỗng."""
	m = re.match(r"^\s*chọn bánh màu\s+([^,]+)", unicodedata.normalize("NFC", str(ten_mon or "")), re.I)
	return m.group(1).strip() if m else ""


def tach(ghi_chu, banh, mau_banh=()):
	"""Các lá cờ của một đơn. banh: [{ma, ten, sl, anh}] chỉ gồm bánh cắm được cờ. mau_banh: màu khách chọn cho
	bánh Candle, theo thứ tự trên đơn.

	Trả [{ten, co, khoa, anh, chu, so, mau_banh}]; so = 0 là chưa có chữ, màn vẫn hiện để Sales gõ."""
	co_mon = bool(banh)
	banh = [b for b in banh or [] if not la_khong_co(b.get("ten"))]
	chu = str(ghi_chu or "").replace("\r", "")
	web = [x for x in (_dong_web(d) for d in chu.split("\n")) if x]
	if web:
		ra = []
		for x in web:
			if not x["cam"] or la_khong_co(x["ten"]):
				continue
			ten, co = ten_gon(x["ten"])
			cung = [b for b in banh if khoa(b.get("ten")) == khoa(ten)]
			dung = [b for b in cung if ten_gon(b.get("ten"))[1] == co] or cung
			if not dung and not x["chu"]:
				continue  # món khác bánh ổ (hộp, dĩa) không có chữ
			ra.append(_co(ten, co, dung[0] if dung else {}, x["chu"], x["so"], x["mau_banh"]))
		if _RE_KHONG_CO.search(chu):
			ra = [c for c in ra if c["chu"]]
		return ra[:SO_CO_TOI_DA]
	if _RE_KHONG_CO.search(chu):
		return []
	# tung_chiec: từng chiếc bánh kèm màu khách chọn của đúng chiếc đó; một dòng món có thể nhiều chiếc.
	chu, ra, mau_con, tung_chiec = bo_viec(chu), [], list(mau_banh or ()), []
	for b in banh:
		ten, co = ten_gon(b.get("ten"))
		so = max(1, int(float(b.get("sl") or 1)))
		cua = [mau_con.pop(0) if khoa(ten) == "candle" and mau_con else "" for _ in range(so)]
		tung_chiec += [(ten, co, b, m) for m in cua]
		ra.append(_co(ten, co, b, "", 0, cua[0]))
	if not sach_chu(chu):
		return ra[:SO_CO_TOI_DA]
	if not ra:
		# Chỉ có Panettone thì không cờ. Không nhận ra bánh nào thì vẫn cho Sales thấy chữ, bấm thêm mới in.
		return [] if co_mon else [dict(_co("Bánh", "", {}, sach_chu(chu), 1), so=0)]
	dong = [sach_chu(re.sub(r"^\s*(?:\d{1,2}[.)]|[-+*•])\s+", "", d)) for d in chu.split("\n")]
	if len(dong) > 1 and len(dong) == len(tung_chiec) and all(re.match(r"\s*(?:\d{1,2}[.)]|[-+*•])\s+", d) for d in chu.split("\n")):
		# Sales đánh số mỗi bánh một dòng.
		return [_co(ten, co, b, d, 1, m) for (ten, co, b, m), d in zip(tung_chiec, dong)][:SO_CO_TOI_DA]
	moi_banh = re.match(r"^\s*cờ\s+(\d{1,2})\s+bánh\b", chu, re.I)
	for x in ra if moi_banh and int(moi_banh.group(1)) == len(ra) else ra[:1]:
		loi, r = co_khach(sach_chu(chu), x["co"])
		loi, xin = mau_khach(loi)
		x.update({"chu": loi, "xin": xin, "r": r, "so": 1})
	return ra[:SO_CO_TOI_DA]


def dau_in(co):
	"""Dấu của chữ trên các lá cờ một đơn, rỗng là đơn không có cờ cần in. Đổi giờ nhận, COD, màu cờ thì dấu giữ nguyên. THUẦN."""
	ds = [[c["khoa"], c["co"], c["so"], " ".join(c["chu"].split())] for c in co or [] if c.get("chu")]
	return hashlib.sha1(json.dumps(ds, ensure_ascii=False).encode()).hexdigest()[:12] if ds else ""


def tinh_trang_in(dau, luc, da_dau):
	"""Đơn đã in cờ chưa: chua, doi (lời chúc đổi sau khi in, phải in lại), roi; rỗng là đơn không cần cờ. THUẦN."""
	if not luc:
		return "chua" if dau else ""
	return "doi" if dau and dau != (da_dau or "") else "roi"


def gom_banh(mon, dem, nho=None):
	"""Các cỡ của một bánh gom thành một dòng {ten, khoa, anh, mau, tu}, bánh đặt nhiều đứng trước. THUẦN."""
	ra = {}
	for m in mon or []:
		ten, k = ten_gon(m.get("item_name"))[0], khoa(m.get("item_name"))
		if not k or la_khong_co(ten):
			continue
		x = ra.setdefault(k, {"ten": ten, "khoa": k, "anh": "", "so": 0})
		x["anh"] = x["anh"] or m.get("image") or ""
		x["so"] += (dem or {}).get(m.get("name"), 0)
	ds = sorted(ra.values(), key=lambda x: (-x["so"], x["khoa"]))
	for x in ds:
		x.pop("so")
		x["mau"], x["tu"] = mau(x["ten"], nho)
	return ds


_RE_CHUC = re.compile(r"^(?:happy|merry|joyeux|chuc|mung|cam on|thank|to|from|dear|love|congrat\w*|loi chuc|noi dung|co|chu|ghi)\b")


def tach_nhanh(chu):
	"""Tạo cờ nhanh: dán nguyên ghi chú đơn web, hoặc gõ mỗi dòng một cờ, có tên bánh đứng trước dấu hai chấm thì
	máy chọn màu theo bánh ("Very Cherry: Happy Birthday Anna"). Trả (các lá cờ, số dòng bỏ qua)."""
	ds = [d.strip() for d in str(chu or "").replace("\r", "").split("\n") if d.strip()]
	la_web = re.compile(r"\|\s*(?:lời chúc\s*:|không cắm cờ)", re.I)
	if any(la_web.search(d) for d in ds):
		web = [d if re.match(r"\d{1,3}\.\s", d) else "1. " + re.sub(r"^\d{1,3}\)\s*", "", d) for d in ds if la_web.search(d)]
		ra = tach("\n".join(web), [])
		return ra, len(ds) - len(web)
	ra, bo = [], 0
	for d in ds:
		d = re.sub(r"^(?:\d{1,2}[.)]|[-+*•])\s+", "", d)
		m = re.match(r"^([^:|]{2,40})\s*[:|]\s*(.+)$", d)
		ten, co = "", ""
		if m and re.search(r"[^\W\d_]", m.group(1)) and not _RE_CHUC.match(bo_dau(m.group(1)).strip()):
			(ten, co), d = ten_gon(m.group(1)), m.group(2)
		loi = sach_chu(bo_viec(d))
		if loi:
			ra.append(_co(ten, co, {}, loi, 1))
		else:
			bo += 1
	return ra[:SO_CO_TOI_DA], bo + max(0, len(ra) - SO_CO_TOI_DA)


def _co(ten, co, b, chu, so, mau_banh=""):
	chu, r = co_khach(chu, co)
	chu, xin = mau_khach(chu)
	return {"xin": xin, "r": r, "ten": ten, "co": co, "khoa": khoa(ten), "anh": b.get("anh") or "", "chu": chu, "so": min(so, 50) if chu else 0,
		"mau_banh": mau_banh}
