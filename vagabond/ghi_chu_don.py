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
_RE_HD_CHAC = re.compile(r"\bMST\b|m[aã] s[oố] thu[eế]|xu[aấ]t h(?:[oó]a|o[aá]) đ[oơ]n|\bVAT\b|[\w.+-]+@[\w-]+\.[\w.]+|(?:c[oô]ng ty|\bcty\b)[\s\S]*\b\d{10}(?:-?\d{3})?\b", re.I)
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
	x = {"ten": "", "co": "", "mau": "", "khong_co": 0, "chuc": "", "thiep": [], "kem": [], "truoc": "", "noi": ""}
	if not dau:
		ten = _RE_DAU_DONG.sub("", manh[0], count=1)
		g = co._RE_GIO.match(ten)
		if g and re.search(r"\d", g.group(0)):
			x["truoc"], ten = g.group(0).strip(_DAU_NGAN), ten[g.end():]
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
	x["noi"] = "" if re.match(r"^\s*\d{1,3}\.\s", d) else cuoi or ""
	for t in x["thiep"]:
		if t["chu"].lower() == _TRANG:
			t["chu"], t["trang"] = "", 1
			x["noi"] = "" if x["noi"] == "thiep" else x["noi"]
	return x


def _tu_do(chu, ra):
	"""Chữ Sales gõ tự do: lời chúc, thiệp, thông tin hoá đơn, phần còn lại."""
	if _RE_HD_CHAC.search(chu):
		m = _RE_HD_DAU.search(chu)
		ra["hd"], chu = chu[m.start():].strip(), chu[:m.start()].rstrip(_DAU_NGAN + ":\n")
	loi, con, thiep = [], [], []
	ds = chu.split("\n")
	for i, d in enumerate(ds):
		d = d.strip()
		if not d:
			continue
		m = _RE_THIEP_DONG.match(d)
		if m:
			# Chữ trên thiệp thường dài nhiều dòng: từ đây tới hết là của thiệp.
			thiep.append({"loai": " ".join(m.group(1).split()).capitalize(), "chu": "\n".join([m.group(2)] + [y.strip() for y in ds[i + 1:]]).strip()})
			break
		if re.search(r"(?<!\d)0\d{9}(?!\d)", d):
			con.append(d)  # dòng có số điện thoại là lời dặn, không phải lời chúc
			continue
		# Tên công ty đứng trong lời chúc không phải thông tin hoá đơn, để nguyên dòng.
		giu = d if co._RE_HD.search(d) else co.bo_viec(d)
		o = d.find(giu) if giu else -1
		if not giu:
			con.append(d)
		elif o < 0:
			loi.append(d)
		else:
			loi.append(giu)
			con += [y for y in (d[:o].strip(_DAU_NGAN), d[o + len(giu):].strip(_DAU_NGAN)) if y]
	goc = "\n".join(loi)
	chuc = co.sach_chu(goc) if len(goc) < co.CHU_TOI_DA else goc
	if goc and not chuc:
		con.append(goc)  # "không", "không cần cờ": không phải lời chúc, nhưng vẫn là chữ của khách
	if chuc or thiep:
		ra["banh"].append({"ten": "", "co": "", "mau": "", "khong_co": 0, "chuc": chuc, "thiep": thiep, "kem": []})
	return con


def tach(chu):
	"""{"tang", "di_ung", "khong_co", "banh": [{ten, co, mau, khong_co, chuc, thiep: [{loai, chu, trang}], kem: [chữ]}], "hd", "con"}."""
	ra = {"tang": 0, "di_ung": "", "khong_co": 0, "banh": [], "hd": "", "con": ""}
	khac, con, noi, tay = [], [], None, 0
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
			x.pop("truoc")
			noi = (x, x["noi"]) if x["noi"] else None
			tay = tay or (1 if noi else 0)
			x.pop("noi")
			ra["banh"].append(x)
		elif d and noi and co.bo_viec(d) == d.rstrip(" ,;") and not _RE_THIEP_DONG.match(d):
			# Dòng tiếp theo của lời chúc hay thiệp người gõ tay (Codex #1233); giờ, việc cần làm, hoá đơn thì hết lời chúc.
			if noi[1] == "chuc":
				noi[0]["chuc"] = (noi[0]["chuc"] + "\n" + d).strip()
			else:
				t = noi[0]["thiep"][-1]
				t["chu"] = (t["chu"] + "\n" + d).strip()
		elif d:
			noi = None
			khac.append(d)
	con += khac if ra["banh"] and not tay else _tu_do("\n".join(khac), ra)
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


def _mon_cua_kem(x, ten):
	"""Một thứ trong "kèm: ..." ra (vị trí món trên đơn hoặc None, số lượng): "2 nĩa gỗ", "Nĩa gỗ x2", "Nến số 2" (một cây)."""
	x = x.strip()
	so = re.match(r"^(\d+)\s+", x) or re.search(r"\s+x(\d+)$", x)
	tu = _chuan(re.sub(r"^\d+\s+|\s+x\d+$", "", x)).split()
	khop = [i for i, t in enumerate(ten) if tu and all(y in t.split() for y in tu)]
	return (min(khop, key=lambda i: len(ten[i])) if khop else None), int(so.group(1)) if so else 1


def _bo_kem_da_co(ds, mon):
	"""Đồ kèm đã là món trên đơn ĐỦ SỐ LƯỢNG thì khỏi nhắc lại. Cộng của mọi bánh rồi mới so: đơn ít hơn ghi chú
	thì giữ nguyên để người chuẩn bị thấy chênh lệch; đơn nhiều hơn thì dòng món đã hiện số lớn hơn."""
	ten, can = [_chuan(m.get("ten")) for m in mon], {}
	doc = [[(k, [_mon_cua_kem(x, ten) for x in re.split(r"\s*,\s*", k) if x.strip()]) for k in b["kem"] if k] for b in ds]
	for cum in doc:
		for _k, muc in cum:
			for i, n in muc:
				can[i] = can.get(i, 0) + n
	du = {i for i, n in can.items() if i is not None and n <= float(mon[i].get("sl") or 0)}
	for b, cum in zip(ds, doc):
		b["kem"] = [k for k, muc in cum if not all(i in du for i, _n in muc)]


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
		mon[candle[0]]["mau"] = ", ".join(c + (" x%d" % m["sl"] if len(ds_mau) > 1 else "") for m, c in ds_mau)
		for m, c in ds_mau:
			m["an"] = 1
	for b in gc["banh"]:
		k, b["o"] = co.khoa(b["ten"]) if b["ten"] else "", None
		cung = [i for i in banh if k and co.khoa(mon[i].get("ten")) == k]
		dung = [i for i in cung if co.ten_gon(mon[i].get("ten"))[1] == b["co"]]
		if k:
			# Cùng tên mà khác cỡ là ghi chú cũ: vẫn gắn vào bánh, nhưng giữ cỡ trên ghi chú để người đọc thấy.
			b["o"] = (dung or cung or [None])[0]
			b["lech_co"] = 1 if cung and not dung and b["co"] else 0
		elif len(banh) == 1:
			b["o"] = banh[0]
		if b["mau"] and b["o"] is not None and _chuan(b["mau"]) == _chuan(mon[b["o"]].get("mau")):
			b["mau"] = ""
	_bo_kem_da_co(gc["banh"], mon)
	# Đơn nhiều loại bánh: nơi xem ghi chú tách khỏi danh sách món phải ghi lời chúc nào của bánh nào.
	gc["nhieu"] = 1 if gc["banh"] and len(banh) > 1 else 0
	khac = str(khac or "").strip()
	if khac and (_chuan(khac) not in _chuan(ghi) if _chuan(khac) else khac not in str(ghi or "")):
		gc["con"] = "\n".join(x for x in (gc["con"], khac) if x)
	return {k: v for k, v in gc.items() if v}
