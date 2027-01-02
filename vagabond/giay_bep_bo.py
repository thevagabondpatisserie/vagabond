"""Bộ giấy cân theo từng bánh ở màn In giấy cho bếp. THUẦN, không chạm Frappe.

Anh Việt 27/12/2026: phiếu cân mẻ in rời từng bán thành phẩm, bếp phải tự xếp lại theo bánh, theo bếp.
Anh chọn "Bộ gọn, đồ dùng chung để riêng":
- mỗi bánh một bộ, mọi size chung một bộ: phần ráp bánh rồi tới các bán thành phẩm riêng của bánh đó;
- bán thành phẩm từ 2 bánh trong lần in cùng dùng thì gom vào bộ Dùng chung, cân một lần, nằm trên cùng;
- mỗi bếp một xấp. Phần Bếp Baker làm cho bánh của Bếp Pastry nằm ở xấp Bếp Baker, ghi rõ cho bánh nào.
Mọi ô điền số có đơn vị in sẵn; số cái ghi vào ô đúng size như Phiếu cân mẻ.

Phần đọc hệ thống ở giay_bep.py. Ca kiểm thu_giay_bo_1095.py.
"""
import re

from vagabond.can_ba_lan_thuan import LUAT, SO_LAN, chu_lan, la_vo
from vagabond.giay_bep_thuan import (
	_GOI_IN, CAC_SIZE, CHUA_KHAI_BEP, _css_can_me, bung_ycsx, don_vi_in, e, kem_anh, la_dem_cai, mo_cong_thuc,
	la_btp_can, la_thanh_pham, so_vn, sap_ycsx, ten_dong_in, ten_gon,
)
from vagabond.ten_btp import la_ma_btp

_SIZE = re.compile(r"[\s,]*\bsize\s*(\d+(?:[.,]\d+)?)\s*(?:cm)?\b", re.I)
THU_TU_BEP = ("Bếp Pastry", "Bếp Baker")


def ho_banh(ten):
	"""Tên bánh -> (tên chung cho mọi size, chữ size). "Bánh A, size 16cm" -> ("Bánh A", "16"). THUẦN."""
	t = ten_gon(ten)
	m = _SIZE.search(t)
	if not m:
		return t, ""
	return re.sub(r"\s+", " ", _SIZE.sub("", t, count=1)).strip(" ,") or t, m.group(1)


def thu_tu_bep(bep):
	"""Khoá xếp bếp: Pastry, Baker, bếp khác theo tên, chưa khai ở cuối. THUẦN."""
	return (THU_TU_BEP.index(bep) if bep in THU_TU_BEP else 3 if bep == CHUA_KHAI_BEP else 2, bep)


def _luong_mo(b, bom_cai):
	"""Các dòng cho MỘT đơn vị của món, đã mở bánh khuôn, ruột bánh. Dòng có "kho" là lượng theo đơn vị kho. THUẦN."""
	return mo_cong_thuc(b.get("dong") or [], bom_cai, 1.0 / (float(b.get("me") or 0) or 1.0), duong=(b["ma"],))


def soan_bo(mon, btp, bom_cai, bom_cua):
	"""Gom món đã chọn thành các bộ. THUẦN.

	mon: [{ma, ten, can, dvt, bep, me, dong, anh}] món trên phiếu, can theo đơn vị kho. Món có mã nằm trong btp là
	bán thành phẩm đặt thẳng trên phiếu. btp: {mã: {ma, ten, me, bep, dong}} bán thành phẩm cân mẻ có công thức.
	bom_cai: {mã đếm theo cái: {me, dong}} để mở bánh khuôn, ruột bánh.
	bom_cua: bảng công thức của _ycsx. Lượng cần tính bằng đúng bung_ycsx của Sổ kho máy soạn, không tự tính ở đây.
	Trả [{bep, ten, anh, chung, rap: [...], khoi: [...]}] theo thứ tự in.
	"""
	mo = {}

	def dong_cua(ma):
		if ma not in mo:
			mo[ma] = _luong_mo(btp[ma], bom_cai)
		return mo[ma]

	can, bep_goc, theo_ho = {}, {}, {}

	def gan_bep(ma, bep):
		"""Bán thành phẩm chưa khai bếp thì theo bếp của món dùng nó."""
		hang = [(ma, bep)]
		while hang:
			ma, bep = hang.pop(0)
			for d in (bom_cua.get(ma) or {}).get("dong") or []:
				m2 = d.get("ma") or ""
				if la_ma_btp(m2) and m2 not in bep_goc:
					bep_goc[m2] = (btp.get(m2) or {}).get("bep") or bep
					hang.append((m2, bep_goc[m2]))

	rap = {}
	for m in sorted(mon, key=lambda x: (ho_banh(x["ten"])[0].lower(), float((ho_banh(x["ten"])[1] or "0").replace(",", ".")), x["ma"])):
		ho, size = ho_banh(m["ten"])
		bep = m.get("bep") or CHUA_KHAI_BEP
		theo_ho.setdefault(ho, {})[m["ma"]] = float(m["can"])
		if m["ma"] in btp:
			bep_goc.setdefault(m["ma"], bep)
		gan_bep(m["ma"], bep)
		if m["ma"] in btp:
			continue
		dong = _luong_mo(m, bom_cai)
		rap.setdefault((bep, ho), []).append({"ma": m["ma"], "ten": ho, "size": size, "can": float(m["can"]), "dvt": don_vi_in(m.get("dvt")), "dong": dong})
	for ho, sl in theo_ho.items():
		for ma, x in bung_ycsx(sl, bom_cua)[0].items():
			if ma in btp:
				can.setdefault(ma, {})[ho] = x["can"]

	tang = {}

	def tang_cua(ma, duong=()):
		"""Thứ khác cần tới thì đứng trước (vd gelatine mass trước kem, glaze)."""
		if ma not in tang:
			con = [d["ma"] for d in dong_cua(ma) if d["ma"] in can and d["ma"] not in duong + (ma,)]
			t = 1 + max([tang_cua(c, duong + (ma,)) for c in con] or [-1])
			if duong:
				return t
			tang[ma] = t
		return tang[ma]

	thu = {b["ma"]: i for i, b in enumerate(sap_ycsx([btp[m] for m in can]))}
	bo = {k: {"bep": k[0], "ten": k[1], "chung": 0, "rap": r, "khoi": []} for k, r in rap.items()}
	for ma in sorted(can, key=lambda m: (tang_cua(m), thu[m])):
		cho = sorted(can[ma], key=str.lower)
		chung = 1 if len(cho) > 1 else 0
		k = (bep_goc[ma], "" if chung else cho[0])
		b = bo.setdefault(k, {"bep": k[0], "ten": "Dùng chung" if chung else k[1], "chung": chung, "rap": [], "khoi": []})
		b["khoi"].append({"ma": ma, "ten": btp[ma]["ten"], "me": float(btp[ma].get("me") or 0), "can": sum(can[ma].values()), "cho": cho, "dong": mo_cong_thuc(btp[ma].get("dong") or [], bom_cai, duong=(ma,))})
	anh = {}
	for m in mon:
		if m.get("anh"):
			anh.setdefault(ho_banh(m["ten"])[0], m["anh"])
	for b in bo.values():
		b["anh"] = "" if b["chung"] else anh.get(b["ten"], "")
	return sorted(bo.values(), key=lambda b: (thu_tu_bep(b["bep"]), 0 if b["chung"] else 1, b["ten"].lower()))


def ngung_can(cac_bo, lan):
	"""Bán thành phẩm đã đủ SO_LAN lần cân thì bỏ khỏi bộ (anh Việt 01/01/2027: "đã xong rồi thì đừng cho in nữa"). lan: {mã: số lần đã cân}.
	Mousse, cheesecake đủ rồi còn một khối gọn ("gon") chỉ ghi số cái, vì số đó đi vào BTP sẵn của Kiểm bánh. Bộ không còn gì thì bỏ. THUẦN."""
	ra = []
	for b in cac_bo:
		for x in b["rap"] + b["khoi"]:
			x["dong"] = [dict(d, du_can=1) if lan.get(d["ma"], 0) >= SO_LAN else d for d in x["dong"]]
		khoi = [dict(k, lan=lan.get(k["ma"], 0), gon=1 if lan.get(k["ma"], 0) >= SO_LAN else 0) for k in b["khoi"]]
		khoi = [k for k in khoi if not k["gon"] or la_vo(k["ten"])]
		if b["rap"] or khoi:
			ra.append(dict(b, khoi=khoi))
	return ra


# ---------- Chia tờ ----------
# Chiều cao tính bằng px màn hình (96 điểm một inch) của CSS bên dưới, khổ A4 trừ lề, chừa một ít cho phông chữ lệch.
CAO_TO, CAO_DAU, CAO_KHOI, CAO_KET, CAO_DONG, CAO_DONG_HAI, CAO_GON = 1045, 166, 60, 66, 23, 36, 76


def _cao_dong(chu, rong):
	return CAO_DONG if len(chu) <= rong else CAO_DONG_HAI


def _cao_rap(r):
	return CAO_KHOI + 10 + sum(_cao_dong(ten_gon(d["ten"]) + (d.get("note") or ""), 44) for d in r["dong"])


def _cao_khoi(k):
	if k.get("gon"):
		return CAO_GON + (16 if len(k["cho"]) > 1 else 0)
	return CAO_KHOI + CAO_KET + CAO_DONG + (16 if len(k["cho"]) > 1 else 0) + sum(
		_cao_dong(ten_gon(d["ten"]) + ("x" * 22 if la_ma_btp(d["ma"]) else ""), 46) for d in k["dong"])


def chu_muc(i):
	"""0 -> "A", 25 -> "Z", 26 -> "A2". THUẦN."""
	return chr(65 + i % 26) + (str(i // 26 + 1) if i >= 26 else "")


def chia_to(bo):
	"""Xếp các khối của một bộ vào tờ cho ít giấy nhất mà không cắt đôi khối: tờ còn chỗ thì kéo khối nhỏ phía sau
	lên, miễn thứ khối đó cần đã nằm trước. Gắn "to" (số tờ), "chu" (mục) cho từng khối.
	Trả [[("rap"|"khoi", khối)]]. THUẦN."""
	cho = [("rap", r, _cao_rap(r)) for r in bo["rap"]] + [("khoi", k, _cao_khoi(k)) for k in bo["khoi"]]
	con_lai, to, so = {k["ma"] for k in bo["khoi"]}, [], 0
	while cho:
		to.append([])
		cao, i = CAO_DAU, 0
		while i < len(cho):
			loai, k, c = cho[i]
			du = loai == "rap" or k.get("gon") or not any(d["ma"] in con_lai and d["ma"] != k["ma"] for d in k["dong"])
			# Khối cao hơn cả tờ, hay công thức gọi vòng: vẫn phải in, đứng đầu một tờ.
			if (du and cao + c <= CAO_TO) or (i == 0 and not to[-1]):
				to[-1].append((loai, k))
				k["to"] = len(to)
				cao += c
				if loai == "khoi":
					con_lai.discard(k["ma"])
					k["chu"] = chu_muc(so)
					so += 1
				cho.pop(i)
				i = 0
			else:
				i += 1
	return to


# ---------- Dựng HTML ----------
_CSS_BO = """
@page { size:A4; margin:8mm 9mm; }
.to { page-break-after:always; } .to:last-of-type { page-break-after:auto; }
.dai { display:block; width:100%; margin-bottom:5px; -webkit-print-color-adjust:exact; print-color-adjust:exact; }
.tg td { border:1.2px solid #1d2324; height:32px; padding:2px 7px; font-size:9.5pt; font-weight:600; vertical-align:top; }
.cach { font-size:9pt; line-height:1.35; margin:6px 0 0; }
.khoi { margin-top:9px; page-break-inside:avoid; }
.td { display:flex; align-items:center; gap:8px; font-size:12pt; line-height:1.15; margin-bottom:3px; }
.ch { border:2px solid #1d2324; border-radius:13px; min-width:25px; height:25px; line-height:21px; text-align:center; font-weight:800; font-size:11.5pt; flex:none; }
.mm { font-family:"DejaVu Sans Mono",monospace; font-size:10pt; font-weight:700; }
.ln { border:2px solid #1d2324; padding:0 6px; font-size:10.5pt; font-weight:800; white-space:nowrap; flex:none; }
.can { margin-left:auto; font-size:10pt; font-weight:600; white-space:nowrap; }
.cho { font-size:9pt; line-height:16px; }
.b td { border:1px solid #1d2324; height:22px; padding:0 6px; font-size:9.6pt; line-height:1.15; }
.b th { font-size:8.8pt; padding:2px 4px; border-bottom-width:1.8px; }
.b td.stt { text-align:center; color:#4a5455; } .b td.cu { text-align:right; white-space:nowrap; }
.b small { color:#4a5455; font-size:8.3pt; } .b tr.cum td { border-top-width:2px; font-weight:700; }
.kq td { border:1px solid #1d2324; border-top:0; height:34px; font-size:9pt; padding:2px 6px; vertical-align:top; }
.kq td.sao { border:3px solid #1d2324; font-weight:700; } .kq small { font-size:8pt; font-weight:400; }
.kq .dvr, .cs .dvr { margin-top:13px; }
.cs td { border:1px solid #1d2324; border-top:0; height:34px; font-size:8.6pt; padding:2px 5px; vertical-align:top; }
.dvr { float:right; color:#4a5455; font-size:8.5pt; font-weight:400; }
"""
# Tờ số cái in chung với phiếu rời: giữ lề giấy của phiếu rời.
CSS_SO_CAI = _CSS_BO.replace("@page { size:A4; margin:8mm 9mm; }", "")
_PHONG = 'font-family="Vagabond Giay Web,Be Vietnam Pro,Noto Sans,Arial,sans-serif" fill="#fff"'


def _dai(b, i, n, ngay):
	"""Dải đen đầu tờ bằng hình SVG vì trình duyệt bỏ màu nền khi in."""
	ten = b["ten"].upper()
	co = min(44, int(610 / max(1, len(ten)) / 0.72))
	tren = "CÂN MỘT LẦN CHO NHIỀU BÁNH" if b["chung"] else "BỘ BÁNH" if b["rap"] else "PHẦN %s LÀM CHO BÁNH" % b["bep"].upper()
	return ('<svg class="dai" viewBox="0 0 1000 92" role="img" aria-label="%s"><rect width="1000" height="92" fill="#000"/>'
		'<text x="18" y="30" %s font-size="21" font-weight="600">%s</text><text x="18" y="76" %s font-size="%d" font-weight="800">%s</text>'
		'<text x="982" y="42" %s text-anchor="end" font-size="30" font-weight="800">%s</text>'
		'<text x="982" y="76" %s text-anchor="end" font-size="22">tờ %d/%d · nhận %s</text></svg>') % (
		e(b["ten"]), _PHONG, e(tren), _PHONG, co, e(ten), _PHONG, e(b["bep"].upper()), _PHONG, i, n, e(ngay))


def _luong(x):
	"""Lượng in trên giấy. Lá bạc, màu chỉ vài phần nghìn gram nên số nhỏ ghi ba số lẻ. THUẦN."""
	x = float(x or 0)
	if 0 < x < 0.1:
		return ("%.3f" % x).rstrip("0").replace(".", ",") if x >= 0.0005 else "dưới 0,001"
	return so_vn(x)


def _can(k):
	"""Lượng cần cho cả lần in, kèm số mẻ. THUẦN."""
	so_me = k["can"] / k["me"] if k["me"] > 0 else 0
	return "%s gram%s" % (so_vn(round(k["can"])) if k["can"] >= 10 else _luong(k["can"]),
		" (%s mẻ)" % (so_vn(round(so_me, 1)) if so_me >= 0.1 else "dưới 0,1") if so_me else "")


def _dv(d):
	dvt = d.get("dvt") or "Gram"
	return "gram" if dvt == "Gram" else dvt.lower()


def _lay_o(d, b, noi, to):
	"""Chữ chỉ chỗ lấy một dòng nguyên liệu, đứng ở tờ to của bộ b. THUẦN."""
	if d.get("du_can"):
		return "đủ 3 lần cân, làm theo công thức"
	if d["ma"] not in noi:
		if la_ma_btp(d["ma"]) and la_dem_cai(d.get("dvt")):
			return "lấy sẵn trong tủ"
		return "chưa có công thức" if la_btp_can(d["ma"], d["ten"], "Gram", 0) else "bánh làm sẵn" if la_thanh_pham(d["ma"]) else "kho"
	b2, k = noi[d["ma"]]
	if b2 is b:
		return "mục %s %s" % (k["chu"], "tờ này" if k["to"] == to else "tờ %d" % k["to"])
	return "%s, mục %s%s" % ("bộ Dùng chung" if b2["chung"] else "bộ " + b2["ten"], k["chu"], "" if b2["bep"] == b["bep"] else ", %s làm" % b2["bep"])


def _khoi_rap(r, b, noi):
	"""Phần ráp bánh: chỉ in công thức cho 1 cái như Phiếu cân mẻ thành phẩm, không in cột nhân sẵn theo số bánh
	(anh Việt 27/12/2026: "Không cần cột 2 cái"). Số bánh cần làm ghi ở đầu mục."""
	ra, stt = "", 0
	for d, ten in zip(r["dong"], ten_dong_in(r["dong"])):
		note = ' <small>(%s)</small>' % e(d["note"].strip()) if (d.get("note") or "").strip() else ""
		lui = "&#8627; " * int(d.get("cap") or 0)
		if d.get("nhom"):
			ra += '<tr class="cum"><td class="stt"></td><td>%s%s%s, gồm:</td><td class="cu">%s cái</td><td><span class="dvr">cái</span></td><td><small>có sẵn trong tủ thì ghi số cái, khỏi cân các dòng &#8627;</small></td></tr>' % (
				lui, e(re.sub(r"^(cap|cấp)\s*\d+\s+", "", ten, flags=re.I)), note, _luong(d["sl"]))
			continue
		stt += 1
		dv, o = e(_dv(d)), _lay_o(d, b, noi, r["to"])
		ra += '<tr><td class="stt">%d</td><td>%s%s%s</td><td class="cu">%s %s</td><td><span class="dvr">%s</span></td><td>%s</td></tr>' % (
			stt, lui, e(ten), note, _luong(d["sl"]), dv, dv, "kho" if o == "kho" else "<b>%s</b>" % e(o))
	return ('<div class="khoi"><div class="td"><span class="ch">★</span><b>Ráp bánh%s</b><span class="mm">%s</span><span class="can">Phiếu yêu cầu: %s %s</span></div>'
		'<table class="b"><tr><th style="width:4%%">#</th><th>Thành phần</th><th style="width:13%%">Cho 1 %s</th>'
		'<th style="width:18%%">Cân lấy ra thật<small>tổng cả số bánh làm</small></th><th style="width:23%%">Lấy ở đâu</th></tr>%s</table></div>') % (
		" size " + e(r["size"]) if r["size"] else "", e(r["ma"]), so_vn(r["can"]), e(r["dvt"]), e(r["dvt"]), ra)


def _o_ra_cai():
	"""Ô số cái theo từng size, đơn vị in sẵn, cùng các size của Phiếu cân mẻ (O_RA_CAI)."""
	return ('<table class="cs"><tr><td style="width:12%%"><b>Ra được</b></td>%s<td style="width:17%%">Size khác: ......<span class="dvr">cái</span></td>'
		'<td style="width:16%%">Không theo size<span class="dvr">cái</span></td></tr></table>') % "".join(
		'<td>Size %s<span class="dvr">cái</span></td>' % z for z in CAC_SIZE)


def _khoi_gon(k):
	return ('<div class="khoi"><div class="td"><span class="ch">%s</span><b>%s</b><span class="mm">%s</span><span class="can">Đã đủ %d lần cân, chỉ ghi số cái</span></div>%s%s</div>') % (
		k["chu"], e(ten_gon(k["ten"])), e(k["ma"]), SO_LAN, _cho(k), _o_ra_cai())


def _cho(k):
	return '<div class="cho">Cho: %s</div>' % e(", ".join(k["cho"])) if len(k["cho"]) > 1 else ""


def _khoi_btp(k, b, noi):
	if k.get("gon"):
		return _khoi_gon(k)
	ra = ""
	for i, (d, ten) in enumerate(zip(k["dong"], ten_dong_in(k["dong"]))):
		phu = "" if d.get("nhom") else _lay_o(d, b, noi, k["to"])
		dv, note = "cái" if d.get("nhom") else e(_dv(d)), (d.get("note") or "").strip()
		ra += '<tr><td class="stt">%d</td><td>%s%s</td><td class="cu">%s %s</td><td><span class="dvr">%s</span></td><td><small>%s</small></td></tr>' % (
			i + 1, "&#8627; " * int(d.get("cap") or 0) + e(ten), " <small>(%s)</small>" % e(phu) if phu not in ("", "kho") else "", _luong(d["sl"]), dv, dv, e(note))
	return ('<div class="khoi"><div class="td"><span class="ch">%s</span><b>%s</b><span class="mm">%s</span><span class="ln">%s</span><span class="can">Phiếu này cần: %s</span></div>%s'
		'<table class="b"><tr><th style="width:4%%">#</th><th>Nguyên liệu</th><th style="width:16%%">Công thức 1 mẻ</th><th style="width:18%%">Cân lấy ra thật</th><th style="width:20%%">Ghi chú</th></tr>%s'
		'<tr><td class="stt">+</td><td></td><td></td><td><span class="dvr">gram</span></td><td></td></tr></table>'
		'<table class="kq"><tr><td style="width:20%%">Làm mấy mẻ<span class="dvr">mẻ</span></td><td style="width:26%%">Phần bỏ đi<span class="dvr">gram</span></td>'
		'<td class="sao">★ Phần dùng được, BỎ TRỐNG LÀ PHẢI CÂN LẠI%s<span class="dvr">gram</span></td></tr></table>%s</div>') % (
		k["chu"], e(ten_gon(k["ten"])), e(k["ma"]), chu_lan(k.get("lan")), _can(k), _cho(k), ra,
		" <small>(công thức 1 mẻ ra %s gram)</small>" % _luong(k["me"]) if k["me"] > 0 else "", _o_ra_cai())


_TEN_NGAY = ('<table class="tg"><tr><td style="width:30%">Ngày làm: &nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td>'
	'<td>Người cân:</td><td>Bếp trưởng kiểm:</td></tr></table>')
_CACH = ('<div class="cach"><b>%s Hệ thống lấy số trung bình, món đủ rồi không in ở đây nữa.</b></div>' % LUAT +
	'<div class="cach"><b>Cách điền:</b> cân lúc lấy ra, kể cả phần sẽ bỏ. Nhiều mẻ thì ghi tổng và ghi số mẻ. Bán thành phẩm còn sẵn trong tủ '
	'thì gạch chéo cả mục đó. Ô ★ chỉ ghi gram, số cái ghi vào ô đúng size.%s</div>')


def html_bo(cac_bo, ngay, bep=""):
	"""(HTML, số tờ) của các bộ. bep: chỉ in xấp của bếp đó, để trống là mọi bếp. THUẦN."""
	xep = [(b, chia_to(b)) for b in cac_bo]
	noi = {k["ma"]: (b, k) for b in cac_bo for k in b["khoi"]}
	than, so = "", 0
	for b, cac_to in xep:
		if bep and b["bep"] != bep:
			continue
		for i, khoi in enumerate(cac_to):
			so += 1
			than += '<div class="to">%s%s%s</div>' % (
				kem_anh(_dai(b, i + 1, len(cac_to), ngay) + _TEN_NGAY, b.get("anh")), _CACH % (" Số bánh làm ra vẫn ghi ở Sổ lệnh sản xuất." if b["rap"] else ""),
				"".join(_khoi_rap(k, b, noi) if loai == "rap" else _khoi_btp(k, b, noi) for loai, k in khoi))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Bộ giấy cân theo bánh, nhận %s</title><style>%s%s</style></head><body>%s%s</body></html>'
		% (e(ngay), _css_can_me(), _CSS_BO, than, _GOI_IN), so)


SO_CAI_MOI_TO = 11


def trang_so_cai(ds):
	"""Các tờ chỉ ghi số cái của mousse, cheesecake đã đủ lần cân, in kèm phiếu rời. ds: [{ma, ten}]. THUẦN."""
	return ['<div class="trang"><div class="dau"><h1>PHIẾU CÂN MẺ: CHỈ GHI SỐ CÁI</h1></div>%s<div class="cach"><b>Các món này đã đủ %d lần cân, không cân gram nữa.</b> '
		'Đóng khuôn xong thì đếm số cái ghi vào đúng size. Món không làm thì gạch chéo.</div>%s</div>' % (_TEN_NGAY, SO_LAN, "".join(
			_khoi_gon(dict(x, chu=chu_muc(i + j), cho=[])) for j, x in enumerate(ds[i:i + SO_CAI_MOI_TO]))) for i in range(0, len(ds), SO_CAI_MOI_TO)]


def tom_tat_bo(cac_mon, cac_bo):
	"""Danh sách chọn trên màn: mỗi bánh một dòng [{ma, cac_ma, ten, anh, size, bep}], ma là mã đầu tiên làm khoá.
	cac_bo là kết quả soan_bo của cả ngày, để biết bánh có phần ở bếp nào. THUẦN."""
	bep = {}
	for b in cac_bo:
		for ho in ([b["ten"]] if not b["chung"] else []) + [h for k in b["khoi"] for h in k["cho"]]:
			bep.setdefault(ho, set()).add(b["bep"])
	gom = {}
	for m in cac_mon:
		ho, size = ho_banh(m["ten"])
		x = gom.setdefault(ho, {"ten": ho, "anh": "", "mon": []})
		x["anh"] = x["anh"] or m.get("anh") or ""
		x["mon"].append((float((size or "0").replace(",", ".")), m["ma"], "%s%s %s" % ("Size %s: " % size if size else "", so_vn(m["can"]), don_vi_in(m.get("dvt")))))
	ra = []
	for ho in sorted(gom, key=str.lower):
		x = gom[ho]
		x["mon"].sort()
		ra.append({"ma": x["mon"][0][1], "cac_ma": [i[1] for i in x["mon"]], "ten": ho, "anh": x["anh"], "size": ", ".join(i[2] for i in x["mon"]),
			"bep": sorted(bep.get(ho) or [], key=thu_tu_bep)})
	return ra
