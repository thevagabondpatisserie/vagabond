# -*- coding: utf-8 -*-
"""Tách ô ghi chú để in của đơn thành từng phần có tên, để màn hình không phải bày nguyên khối chữ. THUẦN.

Anh Việt 30/12/2026: "Sao mặt hàng bị lặp lại? Lời chúc thì em tách chip ra chứ nhìn cho khoa học."

Web ghi mỗi chiếc bánh một dòng "1. Tên Ø12cm | màu bánh: ... | lời chúc: ... | thiệp nhỏ: ... | kèm: ...", Sales thì gõ tự
do chung lời chúc, giờ nhận, thông tin hoá đơn. Luật của tệp này: KHÔNG MẤT CHỮ. Phần nào không nhận ra thì nằm
nguyên trong "con" (ghi chú còn lại). Lời chúc hiện ở thẻ đơn và lời chúc in lên cờ dùng chung phép của co_banh_thuan.
"""

import re
import unicodedata

from vagabond import co_banh_thuan as co

_DAU_NGAN = " \t,;/|-"
_RE_TANG = re.compile(r"^BÁNH TẶNG\s*-?\s*KHÔNG KÈM HO(?:Á|A|Ó)\s*Đ?A?\s*ĐƠN", re.I)
_RE_DI_UNG = re.compile(r"^DỊ ỨNG\s*:\s*", re.I)
_RE_BIT = re.compile(r"^(màu bánh|lời chúc|không cắm cờ|thiệp[^:|]{0,24}|kèm|dụng cụ)\s*(?::\s*(.*))?$", re.I | re.S)
_RE_DAU_DONG = re.compile(r"^\s*(?:\d{1,3}\.\s+)?")
# Chỉ có tên công ty hay một số điện thoại thì chưa phải thông tin hoá đơn.
_RE_HD_CHAC = re.compile(r"\bMST\b|m[aã] s[oố] thu[eế]|xu[aấ]t h(?:[oó]a|o[aá]) đ[oơ]n|\bVAT\b|[\w.+-]+@[\w-]+\.[\w.]+", re.I)
_RE_CTY = re.compile(r"^(?:c[oô]ng ty|cty)$", re.I)
_RE_SO_THUE = re.compile(r"\b\d{10}(?:-?\d{3})?\b")
_RE_DONG_GOI = re.compile(r"người (?:nhận|đặt)|liên hệ|gọi|điện thoại|\b(?:sđt|sdt|đt|tel|phone|zalo|call)\b", re.I)
_RE_MUNG = re.compile(r"chúc|mừng|khai trương|kỷ niệm|happy|congrat|welcome|anniversary", re.I)
_RE_HD_DAU = re.compile(r"c[oô]ng ty|\bcty\b|\bMST\b|m[aã] s[oố] thu[eế]|(?:thông tin\s+)?xu[aấ]t h(?:[oó]a|o[aá]) đ[oơ]n|\bVAT\b|[\w.+-]+@[\w-]+\.[\w.]+", re.I)
_RE_THIEP_DONG = re.compile(r"^(thiệp\b[^:]{0,24}):\s*(.*)$", re.I)
_RE_DUOI = re.compile(r"^(.+),\s*((?:size\s+)?[^,]{1,18})$", re.I)
_TRANG = "để trắng"


def _bit(chu):
	"""(loại, nhãn, chữ) của một mẩu "nhãn: chữ"; None khi không phải mẩu của web."""
	m = _RE_BIT.match(chu.strip())
	if not m:
		return None
	nhan = " ".join(m.group(1).split())
	loai = "thiep" if nhan.lower().startswith("thiệp") else nhan.lower()
	if m.group(2) is None and loai != "không cắm cờ":
		return None
	return loai, nhan, (m.group(2) or "").strip()


def _dong_web(d):
	"""Một dòng bánh của web, kể cả khi Sales đã bỏ số thứ tự, thêm giờ vào trước hay xoá tên bánh. None khi không phải."""
	manh = re.split(r"\s*\|\s*", d.strip())
	bits = [_bit(x) for x in manh]
	dau = bits[0]
	if not any(bits) or (len(manh) == 1 and dau[0] != "lời chúc"):
		m = re.match(r"^\s*\d{1,3}\.\s+([^|]*(?:Ø\s*\d|\d\s*gr\b)[^|]*)$", d)
		if not m:
			return None
	x = {"ten": "", "co": "", "mau": "", "khong_co": 0, "chuc": "", "thiep": [], "kem": [], "truoc": "", "noi": "", "tay": 0}
	if not dau:
		ten = _RE_DAU_DONG.sub("", manh[0], count=1)
		g = co._RE_GIO.match(ten)
		if g and re.search(r"\d", g.group(0)):
			x["truoc"], ten = g.group(0).strip(_DAU_NGAN), _RE_DAU_DONG.sub("", ten[g.end():].lstrip(_DAU_NGAN), count=1)
		x["ten"], x["co"] = co.ten_gon(ten)
	cuoi = None
	for manh_chu, b in list(zip(manh, bits))[0 if dau else 1:]:
		if not b:
			# Khách gõ dấu gạch đứng trong lời chúc hay thiệp: vẫn là chữ của phần đang ghi.
			if cuoi == "thiep":
				x["thiep"][-1]["chu"] += " | " + manh_chu
			elif cuoi == "chuc":
				x["chuc"] += " | " + manh_chu
			else:
				x["kem"].append(manh_chu)
			continue
		loai, nhan, chu = b
		cuoi = {"lời chúc": "chuc", "thiep": "thiep"}.get(loai)
		if loai == "màu bánh":
			x["mau"] = chu
		elif loai == "không cắm cờ":
			x["khong_co"] = 1
		elif loai == "lời chúc":
			x["chuc"] = chu
		elif loai == "thiep":
			x["thiep"].append({"loai": nhan[:1].upper() + nhan[1:], "chu": chu})
		else:
			x["kem"].append(chu)
	# Ô trên web chỉ gõ được một dòng nên dòng có số thứ tự là trọn vẹn; dòng người gõ tay thì lời chúc có thể xuống dòng.
	x["tay"] = 0 if re.match(r"^\s*\d{1,3}\.\s", d) else 1
	x["noi"] = cuoi or "" if x["tay"] else ""
	for t in x["thiep"]:
		if t["chu"].lower() == _TRANG:
			t["chu"], t["trang"] = "", 1
			x["noi"] = "" if x["noi"] == "thiep" else x["noi"]
	return x


def _banh_moi():
	return {"ten": "", "co": "", "mau": "", "khong_co": 0, "chuc": "", "thiep": [], "kem": []}


def _chia(d):
	"""Một dòng người gõ ra (phần có thể là lời chúc hay chữ trên thiệp, [phần chắc chắn là việc cần làm: giờ nhận, COD, số điện thoại...])."""
	if re.search(r"(?<!\d)0\d{9}(?!\d)", d):
		return "", [d]
	# Tên công ty đứng trong lời chúc không phải thông tin hoá đơn, để nguyên dòng.
	giu = d if co._RE_HD.search(d) else co.bo_viec(d)
	o = d.find(giu) if giu else -1
	if not giu:
		return "", [d]
	return (d, []) if o < 0 else (giu, [y for y in (d[:o].strip(_DAU_NGAN), d[o + len(giu):].strip(_DAU_NGAN)) if y])


def _dau_hd(khoi):
	"""Vị trí bắt đầu thông tin hoá đơn trong khối chữ, None khi không có. Tên công ty trong câu chúc và số điện thoại
	người nhận không phải thông tin hoá đơn (Codex #1233)."""
	for m in _RE_HD_DAU.finditer(khoi):
		dau = khoi.rfind("\n", 0, m.start()) + 1
		cty = _RE_CTY.match(m.group(0))
		if cty and _RE_MUNG.search(khoi[dau:m.start()]):
			continue
		sau = khoi[m.start():]
		if _RE_HD_CHAC.search(sau) or (cty and any(_RE_SO_THUE.search(x) and not _RE_DONG_GOI.search(x) for x in sau.split("\n"))):
			return m.start()
	return None


def _tay(ds, ra, con, co_web):
	"""Các dòng không phải của web, đi từ trên xuống. MỘT chỗ quyết định ranh giới cho mọi kiểu gõ (Codex #1233, ba lượt):
	chữ thường nối vào phần đang mở (lời chúc hoặc thiệp), giờ và việc cần làm luôn ra ghi chú, hoá đơn thì hết.

	ds: [(dòng, None)] hoặc [("", (bánh, phần đang mở, gõ tay))] ở chỗ có dòng bánh. co_web: đơn có dòng web, chữ rời quanh đó là lời dặn."""
	mo, moi = None, []
	for i, (d, banh) in enumerate(ds):
		if banh:
			x, noi, tay = banh
			mo = (x, noi) if noi else None
			if not tay:
				continue
			# Dòng bánh người gõ tay: chữ ngay sau nhãn cũng qua cùng một ranh giới như các dòng nối tiếp.
			moi.append(x)
			for o, k in [(x, "chuc")] + [(t, "chu") for t in x["thiep"]]:
				if o is (x if noi == "chuc" else x["thiep"][-1] if noi else None):
					d, o[k] = o[k], ""
				elif o[k]:
					o[k], viec = _chia(o[k])
					con += viec
			if not d:
				continue
		sau = [d]
		for x, b in ds[i + 1:]:
			if b:
				break
			sau.append(x)
		khoi = "\n".join(sau)
		h = _dau_hd(khoi)
		if h is not None and h <= len(d):
			ra["hd"] = "\n".join(x for x in (ra["hd"], khoi[h:].strip()) if x)
			d, het = d[:h].rstrip(_DAU_NGAN + ":"), len(sau)
		else:
			het = 0
		t = _RE_THIEP_DONG.match(d)
		if t:
			if not mo:
				mo = (_banh_moi(), "thiep")
				ra["banh"].append(mo[0])
			mo[0]["thiep"].append({"loai": " ".join(t.group(1).split()).capitalize(), "chu": ""})
			mo, d = (mo[0], "thiep"), t.group(2).strip()
		giu, viec = _chia(d) if d else ("", [])
		con += viec
		if giu and not mo and co_web:
			con.append(giu)
		elif giu:
			if not mo:
				mo = (_banh_moi(), "chuc")
				ra["banh"].append(mo[0])
				moi.append(mo[0])
			o, k = (mo[0]["thiep"][-1], "chu") if mo[1] == "thiep" else (mo[0], "chuc")
			o[k] = (o[k] + "\n" + giu).strip()
		if het:
			for k in range(i + 1, i + het):
				ds[k] = ("", None)
			mo = None
	for b in moi:
		goc = b["chuc"]
		b["chuc"] = co.sach_chu(goc) if len(goc) < co.CHU_TOI_DA else goc
		if goc and not b["chuc"]:
			con.append(goc)  # "không", "không cần cờ": không phải lời chúc, nhưng vẫn là chữ của khách
		if not any(b.values()):
			ra["banh"] = [x for x in ra["banh"] if x is not b]


def tach(chu):
	"""{"tang", "di_ung", "khong_co", "banh": [{ten, co, mau, khong_co, chuc, thiep: [{loai, chu, trang}], kem: [chữ]}], "hd", "con"}."""
	ra = {"tang": 0, "di_ung": "", "khong_co": 0, "banh": [], "hd": "", "con": ""}
	ds, con, co_web = [], [], False
	s = unicodedata.normalize("NFC", str(chu or "")).replace("\r\n", "\n").replace("\r", "\n")
	for d in s.split("\n"):
		d = d.strip()
		m = _RE_TANG.match(d)
		if m:
			ra["tang"], d = 1, d[m.end():].strip(_DAU_NGAN)
		m = _RE_DI_UNG.match(d)
		if m:
			ra["di_ung"] = "; ".join(x for x in (ra["di_ung"], d[m.end():].strip()) if x)
			continue
		if co._RE_KHONG_CO.match(d):
			ra["khong_co"] = 1
			continue
		x = _dong_web(d) if d else None
		if x:
			if x["truoc"]:
				con.append(x["truoc"])
			noi, tay = x.pop("noi"), x.pop("tay")
			x.pop("truoc")
			co_web = co_web or not tay
			ra["banh"].append(x)
			ds.append(("", (x, noi, tay)))
		elif d:
			ds.append((d, None))
	_tay(ds, ra, con, co_web)
	ra["con"] = "\n".join(con).strip(_DAU_NGAN + "\n")
	return ra


def ten_co(ten):
	"""Tên bánh và cỡ để hiện thành hai phần: "Bánh Ổ Epi, size 12cm" ra ("Epi", "12cm"); giữ nguyên cách viết hoa."""
	t = " ".join(str(ten or "").split())
	m = _RE_DUOI.match(t)
	duoi = ""
	if m and re.search(r"\d|size", m.group(2), re.I):
		t, duoi = m.group(1).strip(), re.sub(r"^size\s+", "", m.group(2).strip(), flags=re.I)
	return re.sub(r"^bánh\s+ổ\s+", "", t, flags=re.I) or t, duoi


def _chuan(x):
	return " ".join(re.sub(r"[^a-z0-9]+", " ", co.bo_dau(x)).split())


# Web ghi "Nĩa gỗ × 2" (tenAddsGop trong web_vue/kho/thuan.js), Sales gõ "nĩa gỗ x2" hoặc "2 nĩa gỗ".
_RE_SL_CUOI = re.compile(r"\s*(?:×\s*|\sx\s?)(\d{1,3})$", re.I)


def _mon_kem(chu):
	"""Tách "kèm: Nến số 7, Nĩa gỗ × 2" thành từng món (anh Việt 30/12/2026: đồ kèm mỗi món một dòng, không ghi x2).
	Trả [{ten, sl}], sl None khi khách không ghi số ở cuối. Dấu phẩy trong tên ("Hộp giấy, size lớn", "2,5") không phải chỗ ngắt."""
	ra = []
	for x in re.split(r"\s*,(?!\d|\s*size\b)\s*", str(chu or ""), flags=re.I):
		m = _RE_SL_CUOI.search(x)
		ten = (x[:m.start()] if m else x).strip()
		if ten:
			ra.append({"ten": ten, "sl": int(m.group(1)) if m else None})
	return ra


def _mon_cua_kem(x, ten):
	"""Một món đồ kèm ra (vị trí món trên đơn hoặc None, số lượng): "2 nĩa gỗ" là hai, "Nến số 2" là một cây."""
	so = re.match(r"^(\d+)\s+", x["ten"])
	tu = _chuan(re.sub(r"^\d+\s+", "", x["ten"])).split()
	khop = [i for i, t in enumerate(ten) if tu and all(y in t.split() for y in tu)]
	return (min(khop, key=lambda i: len(ten[i])) if khop else None), x["sl"] or (int(so.group(1)) if so else 1)


def _bo_kem_da_co(ds, mon):
	"""Đồ kèm đã là món trên đơn ĐỦ SỐ LƯỢNG thì khỏi nhắc lại. Cộng của mọi bánh rồi mới so: đơn ít hơn ghi chú
	thì giữ nguyên để người chuẩn bị thấy chênh lệch; đơn nhiều hơn thì dòng món đã hiện số lớn hơn."""
	ten, can = [_chuan(m.get("ten")) for m in mon], {}
	doc = [[(x, *_mon_cua_kem(x, ten)) for k in b["kem"] for x in _mon_kem(k)] for b in ds]
	for cum in doc:
		for _x, i, n in cum:
			can[i] = can.get(i, 0) + n
	du = {i for i, n in can.items() if i is not None and n <= float(mon[i].get("sl") or 0)}
	for b, cum in zip(ds, doc):
		b["kem"] = [{k: v for k, v in x.items() if v is not None} for x, i, _n in cum if i not in du]


def _cung_ten_rieng(ten, mon):
	"""Tên trên web và tên mã hàng viết khác nhau nhưng cùng tên riêng trong ngoặc kép: 'Hộp bánh dứa Tết 2027 "Eau de Mùi" Hộp 9 bánh'
	là "Hộp bánh tết Eau De Mùi, năm 2027, Hộp 9 cái". Mọi con số phải khớp, để hộp 9 không nhận nhầm là hộp 6."""
	m = re.search(r"[\"“”]([^\"“”]{4,})[\"“”]", str(ten or ""))
	rieng, co_ten = _chuan(m.group(1)) if m else "", " %s " % _chuan(mon)
	return bool(rieng) and " %s " % rieng in co_ten and set(re.findall(r"\d+", _chuan(ten))) <= set(re.findall(r"\d+", co_ten))


def _gop_giong(ds):
	"""Nhiều chiếc cùng một bánh, cùng chữ (15 hộp cùng thiệp để trắng) thì hiện một lần kèm số chiếc ("sl").
	Chiếc có đồ kèm thì để riêng, vì gộp lại không rõ đồ kèm là của một chiếc hay của mọi chiếc."""
	ra = []
	for b in ds:
		co_chu = b["o"] is None or b["mau"] or b["khong_co"] or b["chuc"] or b["thiep"]
		cu = next((x for x in ra if co_chu and not b["kem"] and {k: v for k, v in x.items() if k != "sl"} == b), None)
		if cu:
			cu["sl"] = cu.get("sl", 1) + 1
		else:
			ra.append(b)
	return ra


def ghep(mon, ghi, khac=""):
	"""Gắn từng phần của ghi chú vào đúng bánh trên đơn, ghi thẳng vào mon (ten_ngan, co, mau, an) và trả khối "gc".

	gc["banh"][i]["o"] là vị trí bánh trong mon, None khi không khớp bánh nào (Sales đã đổi bánh mà ghi chú còn tên cũ:
	màn phải ghi rõ tên trên ghi chú). mon phải có cờ kem (đồ kèm) từ trước. khac: ô ghi chú riêng của đơn."""
	gc = tach(ghi)
	for m in mon:
		m["ten_ngan"], m["co"] = ten_co(m.get("ten"))
	mau = [(m, co.mau_chon(m.get("ten"))) for m in mon]
	banh = [i for i, (m, c) in enumerate(mau) if not m.get("kem") and not c]
	candle = [i for i in banh if co.khoa(mon[i].get("ten")) == "candle"]
	ds_mau = [(m, c) for m, c in mau if c]
	if ds_mau and len(candle) == 1:
		# Màu khách chọn là một dòng món riêng: gắn vào bánh, không bày thành món thứ hai.
		mon[candle[0]]["mau"] = ", ".join(c + (" %d cái" % m["sl"] if len(ds_mau) > 1 else "") for m, c in ds_mau)
		for m, c in ds_mau:
			m["an"] = 1
	da_gan = {}
	for b in gc["banh"]:
		k, b["o"] = co.khoa(b["ten"]) if b["ten"] else "", None
		cung = [i for i in banh if k and co.khoa(mon[i].get("ten")) == k] or [i for i in banh if k and _cung_ten_rieng(b["ten"], mon[i].get("ten"))]
		dung = [i for i in cung if co.ten_gon(mon[i].get("ten"))[1] == b["co"]]
		if k:
			# Cùng tên mà khác cỡ là ghi chú cũ: vẫn gắn vào bánh, nhưng giữ cỡ trên ghi chú để người đọc thấy.
			# Một mã nằm ở hai dòng (10 hộp và 5 hộp) thì đủ số dòng đầu mới sang dòng sau.
			chon = dung or cung or [None]
			b["o"] = next((i for i in chon if i is not None and da_gan.get(i, 0) < float(mon[i].get("sl") or 0)), chon[0])
			da_gan[b["o"]] = da_gan.get(b["o"], 0) + 1
			b["lech_co"] = 1 if cung and not dung and b["co"] else 0
		elif len(banh) == 1:
			b["o"] = banh[0]
		if b["mau"] and b["o"] is not None and _chuan(b["mau"]) == _chuan(mon[b["o"]].get("mau")):
			b["mau"] = ""
	_bo_kem_da_co(gc["banh"], mon)
	gc["banh"] = _gop_giong(gc["banh"])
	# Đơn nhiều loại bánh: nơi xem ghi chú tách khỏi danh sách món phải ghi lời chúc nào của bánh nào.
	gc["nhieu"] = 1 if gc["banh"] and len(banh) > 1 else 0
	khac = str(khac or "").strip()
	if khac and (_chuan(khac) not in _chuan(ghi) if _chuan(khac) else khac not in str(ghi or "")):
		gc["con"] = "\n".join(x for x in (gc["con"], khac) if x)
	return {k: v for k, v in gc.items() if v}
