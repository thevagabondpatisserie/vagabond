# -*- coding: utf-8 -*-
"""Tem HACCP không cần lô (v560).

Từ 30/09/2026 anh Việt tắt quản lý lô cho toàn bộ mã hàng. Tem HACCP cũ là
mẫu in trên Batch, nên tắt lô là nút In tem chỉ còn báo "chưa bật theo dõi
lô". Anh Việt chốt 03/10/2026 (bảng duyệt sổ tay, việc số 1): đổi dòng lô
thành "Ngày: ..." để nhân viên điền tay.

Tem mới dựng từ hồ sơ Món (và mã lệnh nếu có), trang /tem-lenh trả HTML in
được bằng cả đường trình duyệt lẫn đường in ngầm QZ, như /printview cũ.
Mọi phép ở đây là THUẦN để kiểm không cần site; trang www chỉ đọc dữ liệu
rồi gọi sang.
"""

import datetime
import unicodedata
from html import escape

import frappe

TRAN_TEM = 200

C39 = {
	"0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "3": "wnwwnnnnn", "4": "nnnwwnnnw",
	"5": "wnnwwnnnn", "6": "nnwwwnnnn", "7": "nnnwnnwnw", "8": "wnnwnnwnn", "9": "nnwwnnwnn",
	"A": "wnnnnwnnw", "B": "nnwnnwnnw", "C": "wnwnnwnnn", "D": "nnnnwwnnw", "E": "wnnnwwnnn",
	"F": "nnwnwwnnn", "G": "nnnnnwwnw", "H": "wnnnnwwnn", "I": "nnwnnwwnn", "J": "nnnnwwwnn",
	"K": "wnnnnnnww", "L": "nnwnnnnww", "M": "wnwnnnnwn", "N": "nnnnwnnww", "O": "wnnnwnnwn",
	"P": "nnwnwnnwn", "Q": "nnnnnnwww", "R": "wnnnnnwwn", "S": "nnwnnnwwn", "T": "nnnnwnwwn",
	"U": "wwnnnnnnw", "V": "nwwnnnnnw", "W": "wwwnnnnnn", "X": "nwnnwnnnw", "Y": "wwnnwnnnn",
	"Z": "nwwnwnnnn", "-": "nwnnnnwnw", ".": "wwnnnnwnn", "*": "nwnnwnwnn",
}


def so_tem(n):
	"""Số tem in: ít nhất 1, nhiều nhất TRAN_TEM, chữ rác thành 1."""
	try:
		n = int(float(n))
	except (TypeError, ValueError):
		return 1
	return max(1, min(TRAN_TEM, n))


def chu_bao_quan(bq):
	from vagabond.an_toan_mon import chu_tem_bao_quan

	return chu_tem_bao_quan(None, bq)


# Icon cách bảo quản, nét đen dày để máy in nhiệt 203 điểm vẫn rõ ở cỡ 3mm. ISO không có bộ
# riêng cho tủ mát, tủ đông; nhiệt kế và ô che mưa theo ký hiệu giới hạn nhiệt độ, giữ khô
# của ISO 780, bông tuyết là cách ghi quen dùng cho hàng đông.
_NHIET_KE = '<path d="M9 14V5a3 3 0 0 1 6 0v9a5 5 0 1 1-6 0z"/><path d="M12 9v8" stroke-width="3"/><path d="M18 5h4M18 11h4"/>'
HINH_BAO_QUAN = {
	"dong": '<path d="M12 1v22M2.5 6.5l19 11M21.5 6.5l-19 11M9 3l3 3 3-3M9 21l3-3 3 3M2.6 10.6l4-1-1.1-4M21.4 13.4l-4 1 1.1 4M21.4 10.6l-4-1 1.1-4M2.6 13.4l4 1-1.1 4"/>',
	"mat": _NHIET_KE,
	"mat_8_12": _NHIET_KE,
	"phong": '<path d="M2 12L12 3l10 9M5 10v11h14V10M10 21v-6h4v6"/>',
	"hop_kin": '<path d="M2 14a10 9 0 0 1 20 0zM12 14v6a2.5 2.5 0 0 0 5 0M6 1v2M12 0v3M18 1v2"/>',
}


def hinh_bao_quan(ma):
	"""Icon SVG của một cách bảo quản, rỗng khi không có. THUẦN."""
	net = HINH_BAO_QUAN.get(ma or "")
	return ('<svg class="ic" width="2.8mm" height="2.8mm" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="2.2" '
		'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % net) if net else ""


def han_dung(nsx, han_gio=0, han_ngay=0):
	"""Hạn dùng tính từ mốc `nsx` (moc_tem), CÙNG LUẬT với màn xem trước trong app.

	Có số giờ hạn dùng thì cộng giờ (ghi cả giờ). Không có thì cộng ngày,
	giữ giờ của NSX. Không khai gì thì trả None (tem in dấu gạch).
	"""
	try:
		han_gio = float(han_gio or 0)
	except (TypeError, ValueError):
		han_gio = 0
	try:
		han_ngay = int(han_ngay or 0)
	except (TypeError, ValueError):
		han_ngay = 0
	if han_gio > 0:
		return nsx + datetime.timedelta(hours=han_gio)
	if han_ngay > 0:
		return nsx + datetime.timedelta(days=han_ngay)
	return None


def moc_tem(bay_gio, luc_sx=None):
	"""THUẦN. Mốc tính NSX và HSD trên tem (Codex #914, v930).

	Hạn dùng tính từ lúc sản xuất (Ra lò, Hoàn thiện... Bếp chọn ở Hướng dẫn
	chế biến), không phải từ lúc in. Tem in theo lệnh đã hoàn tất thì lấy giờ
	lệnh được ghi sản xuất xong; in trước khi hoàn tất, in theo món, hay giờ
	ghi nằm sau lúc in (đồng hồ lệch) thì lấy lúc in.
	"""
	if not luc_sx:
		return bay_gio
	if isinstance(luc_sx, str):
		try:
			luc_sx = datetime.datetime.strptime(luc_sx[:19], "%Y-%m-%d %H:%M:%S")
		except ValueError:
			return bay_gio
	if luc_sx > bay_gio:
		return bay_gio
	return luc_sx


def luc_san_xuat(lenh):
	"""Giờ lệnh được ghi sản xuất xong: phiếu Manufacture đã duyệt mới nhất của lệnh."""
	if not lenh:
		return None
	r = frappe.db.sql(
		"""select max(timestamp(posting_date, posting_time)) from `tabStock Entry`
		where work_order=%s and purpose='Manufacture' and docstatus=1""", (lenh,))
	return r[0][0] if r and r[0] else None


def ma_vach_svg(chuoi):
	"""Mã vạch Code 39 dạng SVG, cùng cách vẽ với tem cũ (không cần font)."""
	gia_tri = "*" + "".join(c for c in (chuoi or "").upper() if c in C39 and c != "*") + "*"
	x, vach = 20, []
	for ch in gia_tri:
		mau = C39[ch]
		for i in range(9):
			rong = 5 if mau[i] == "w" else 2
			if i % 2 == 0:
				vach.append('<rect x="%d" y="0" width="%d" height="100"/>' % (x, rong))
			x += rong
		x += 2
	tong = x + 18
	return ('<svg class="b39s" width="%smm" height="8mm" viewBox="0 0 %d 100" '
		'preserveAspectRatio="none">%s</svg>') % (round(tong * 0.15, 2), tong, "".join(vach))


_EAN_L = ("0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011")
_EAN_NHOM = ("LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL")


def ean13_vach(ma):
	"""95 ô đen trắng của mã EAN-13, rỗng khi mã không đủ 13 số hay sai số kiểm tra. THUẦN."""
	ma = str(ma or "").strip()
	if len(ma) != 13 or not (ma.isascii() and ma.isdigit()):
		return ""
	so = [int(c) for c in ma]
	if (10 - sum(n * (3 if i % 2 else 1) for i, n in enumerate(so[:12])) % 10) % 10 != so[12]:
		return ""
	dao = str.maketrans("01", "10")
	trai = ""
	for n, kieu in zip(so[1:7], _EAN_NHOM[so[0]]):
		trai += _EAN_L[n] if kieu == "L" else _EAN_L[n].translate(dao)[::-1]
	return "101" + trai + "01010" + "".join(_EAN_L[n].translate(dao) for n in so[7:]) + "101"


def ean13_svg(ma):
	"""Mã vạch EAN-13 dạng SVG; bề ngang do nơi in đặt (113 ô, gồm 9 ô trắng mỗi bên). THUẦN."""
	o = ean13_vach(ma)
	if not o:
		return ""
	vach = "".join('<rect x="%d" y="0" width="1" height="10"/>' % (i + 9) for i, c in enumerate(o) if c == "1")
	return '<svg class="ean" viewBox="0 0 113 10" preserveAspectRatio="none" shape-rendering="crispEdges">%s</svg>' % vach


def du_lieu_tem(mon, bay_gio, lenh="", n=1):
	"""Gom mọi chữ in trên tem. `mon` là dict hồ sơ Món."""
	hsd = han_dung(bay_gio, mon.get("custom_han_dung_gio"), mon.get("shelf_life_in_days"))
	from vagabond.an_toan_mon import ma_bao_quan

	co_gio = bool(float(mon.get("custom_han_dung_gio") or 0) > 0)
	return {
		"ten": mon.get("item_name") or mon.get("name") or "",
		"ma": mon.get("name") or "",
		"klt": mon.get("custom_khoi_luong_tinh") or "",
		# v928: "_di_ung_tem", "_bao_quan_tem" do trang() đọc từ nguồn chung
		# an_toan_mon (Bếp chọn ở Hướng dẫn chế biến); chưa chọn thì ô cũ.
		"di_ung": mon.get("_di_ung_tem") or mon.get("custom_chat_gay_di_ung") or "",
		"bao_quan": mon.get("_bao_quan_tem") or chu_bao_quan(mon.get("custom_dieu_kien_bao_quan")),
		"bq_hinh": hinh_bao_quan(mon.get("_bao_quan_ma") or ma_bao_quan(None, mon.get("custom_dieu_kien_bao_quan"))),
		"nsx_gio": bay_gio.strftime("%H:%M"),
		"nsx_ngay": bay_gio.strftime("%d/%m/%Y"),
		"hsd_gio": hsd.strftime("%H:%M") if (hsd and co_gio) else "",
		"hsd_ngay": hsd.strftime("%d/%m/%Y") if hsd else "",
		"lenh": lenh or "",
		"n": so_tem(n),
	}


CSS = """
@page { size: 62mm 45mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { margin: 0; padding: 0; background: #fff; }
.tem { width: 62mm; height: 45mm; padding: 1.6mm 2mm; display: flex; flex-direction: column;
  background: #fff; color: #000; font-family: 'DejaVu Sans', Arial, Helvetica, sans-serif;
  overflow: hidden; page-break-after: always; break-after: page; }
.tem:last-child { page-break-after: auto; break-after: auto; }
.tem > * { flex: none; }
.tn { font-size: 9.5pt; font-weight: 700; line-height: 1.1; max-height: 7.4mm; overflow: hidden; }
.sub { display: flex; align-items: center; gap: 1.4mm; margin-top: .6mm; overflow: hidden; }
.kl { font-size: 6.4pt; white-space: nowrap; }
.bq { font-size: 6.4pt; font-weight: 700; border: .3mm solid #000; border-radius: .8mm; padding: .2mm 1.2mm; white-space: nowrap; }
.bq .ic { width: 2.8mm; height: 2.8mm; vertical-align: -.6mm; }
.alg { font-size: 5.2pt; line-height: 1.1; margin-top: .4mm; overflow-wrap: anywhere; }
/* Cảnh báo dài: nhường chỗ từ dòng ghi tay, rồi dòng nhắc, không bao giờ cắt chữ cảnh báo. */
.a3 .ngay, .a5 .ngay, .a5 .warn { display: none; }
.a5 .bx .k, .a5 .bx .v { line-height: 1.15; font-size: 7pt; padding-top: .1mm; padding-bottom: .1mm; }
.a5 .tn { font-size: 8.5pt; max-height: 6.7mm; }
.phu .alg { font-size: 6.4pt; margin-top: 1mm; }
.phu .ft { margin-top: auto; }
.bxs { display: flex; flex-direction: column; gap: .6mm; margin-top: .6mm; }
.bx { border: .45mm solid #000; border-radius: 1.4mm; display: flex; align-items: stretch; overflow: hidden; }
.bx .k { display: flex; align-items: center; font-size: 7pt; font-weight: 800; padding: 0 1.6mm; background: #000; color: #fff; }
.bx .v { flex: 1; display: flex; align-items: center; justify-content: center; padding: .2mm 1.2mm; font-size: 8pt; font-weight: 700; }
.warn { font-size: 5pt; line-height: 1.1; margin-top: .4mm; text-align: center; white-space: nowrap; overflow: hidden; }
.bc { margin-top: auto; text-align: center; }
/* Không đặt margin lên SVG: in ngầm (html2canvas) dời hình thêm một lần, mã vạch bị cắt bên phải. */
.b39s { display: inline-block; vertical-align: top; max-width: 58mm; height: 5mm; }
.ngay { font-size: 7pt; font-weight: 700; margin-top: .3mm; }
.ft { display: flex; justify-content: space-between; font-size: 5.6pt; opacity: .85; margin-top: .3mm; }
"""


ALG_RONG = 57.0  # mm, bề ngang chữ trên tem 62mm đã trừ lề, chừa 1mm
ALG_DONG = 5     # quá số dòng này thì in thêm tem phụ


def _rong_chu(s, pt):
	"""Bề ngang ước lượng (mm) theo DejaVu Sans, phông rộng nhất trong danh sách của tem. THUẦN."""
	r = 0.0
	for c in s:
		g = unicodedata.normalize("NFD", c)[0]
		r += .99 if g in "WMmw@%" else .33 if g in " ,.;:ijlI'|" else .42 if g in "()[]trf/-" else .78 if g.isupper() else .64
	return r * pt * 25.4 / 72


def chia_dong(chu, pt=5.2, rong=ALG_RONG):
	"""Ngắt chữ thành từng dòng như trình duyệt, để biết trước có vừa tem không. THUẦN."""
	dong, nay = [], ""
	for tu in str(chu or "").split():
		while _rong_chu(tu, pt) > rong:
			k = max(1, int(rong / (pt * 25.4 / 72)))
			dong += [nay] if nay else []
			nay = ""
			dong.append(tu[:k])
			tu = tu[k:]
		thu = (nay + " " + tu).strip()
		if _rong_chu(thu, pt) > rong:
			dong.append(nay)
			nay = tu
		else:
			nay = thu
	return dong + ([nay] if nay else [])


def bo_tri_di_ung(chu):
	"""(lớp bố cục, chữ trên tem chính, [chữ từng tem phụ]). THUẦN. Chữ dị ứng không bao giờ bị cắt:
	dài thì bỏ bớt dòng phụ của tem, dài nữa thì in thêm tem phụ dán kèm."""
	n = len(chia_dong("DỊ ỨNG: " + chu)) if chu else 0
	if n <= ALG_DONG:
		return ("" if n <= 2 else "a3" if n == 3 else "a5"), chu, []
	dong = chia_dong(chu, 6.4)
	return "", "ĐỌC TEM PHỤ DÁN KÈM", [" ".join(dong[i:i + 10]) for i in range(0, len(dong), 10)]


def html_tem(d):
	"""HTML đầy đủ của N tem. Mọi chữ lấy từ dữ liệu đều được thoát."""
	e = lambda s: escape(str(s or ""))
	nsx = (e(d["nsx_gio"]) + " " + e(d["nsx_ngay"])).strip()
	hsd = ((e(d["hsd_gio"]) + " ") if d["hsd_gio"] else "") + (e(d["hsd_ngay"]) or "-")
	sub = ""
	if d["klt"]:
		sub += '<span class="kl">KL tịnh %s</span>' % e(d["klt"])
	if d["bao_quan"]:
		sub += '<span class="bq">%s%s</span>' % ((d["bq_hinh"] + " ") if d.get("bq_hinh") else "", e(d["bao_quan"]))
	lop, chu, phu = bo_tri_di_ung(d["di_ung"])
	o_alg = lambda c: '<div class="alg"><b>Dị ứng:</b> %s</div>' % e(c) if c else ""
	alg = o_alg(chu)
	vach = ma_vach_svg(d["ma"])
	mot = []
	for i in range(1, d["n"] + 1):
		mot.append(
			'<div class="tem%s"><div class="tn">%s</div><div class="sub">%s</div>%s'
			'<div class="bxs"><div class="bx"><div class="k">NSX</div><div class="v">%s</div></div>'
			'<div class="bx"><div class="k">HSD</div><div class="v">%s</div></div></div>'
			'<div class="warn">Không dùng khi bao bì hư hỏng hoặc đã quá HSD</div>'
			'<div class="bc">%s</div>'
			'<div class="ngay">Ngày: ............................</div>'
			'<div class="ft"><span>The Vagabond Pâtisserie · %s</span><span>%s%s/%s</span></div></div>'
			% (" " + lop if lop else "", e(d["ten"]), sub, alg, nsx, hsd, vach, e(d["ma"]),
				(e(d["lenh"]) + " · ") if d["lenh"] else "", i, d["n"])
		)
		for c in phu:
			mot.append('<div class="tem phu"><div class="tn">%s</div>%s<div class="ft"><span>Tem phụ, dán kèm tem chính · %s</span><span>%s/%s</span></div></div>'
				% (e(d["ten"]), o_alg(c), e(d["ma"]), i, d["n"]))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">'
		'<title>Tem HACCP</title><style>%s</style></head><body>%s'
		# Cua so trinh duyet thi tu bung hop in; duong in ngam QZ cat bo
		# trigger_print truoc khi chup nen khong bung gi.
		'<script>if(/[?&]trigger_print=1/.test(location.search))'
		'window.addEventListener("load",function(){window.print();});</script>'
		'</body></html>'
		% (CSS, "".join(mot)))


# ------------------------------------------------------------ cham he
#
# Tra HTML tho qua /api/method: Frappe tra thang doi tuong Response cua
# werkzeug ra ngoai, khong boc vao JSON. Nho vay mot duong dan dung duoc cho
# ca hai loi in: cua so trinh duyet va chup anh in ngam qua QZ Tray.

TRUONG_MON = ["name", "item_name", "shelf_life_in_days", "custom_han_dung_gio",
	"custom_dieu_kien_bao_quan", "custom_khoi_luong_tinh", "custom_chat_gay_di_ung"]
# O chuan cua ERPNext luon co; o tu them (custom_) chi doc khi site co that.
# Codex #421: tren site chua tao custom_khoi_luong_tinh hay
# custom_chat_gay_di_ung thi get_value bao loi cot la, MOI lan in tem hong.
TRUONG_CHUAN = {"name", "item_name", "shelf_life_in_days"}


def truong_doc_duoc(co_truong):
	"""THUAN. Loc TRUONG_MON con nhung o site that su co."""
	return [f for f in TRUONG_MON if f in TRUONG_CHUAN or co_truong(f)]


def an_toan_tem(ma):
	"""Dòng dị ứng và bảo quản cho tem từ nguồn chung (v928). Lỗi thì rỗng:
	in tem không bao giờ được hỏng vì phần này."""
	from vagabond import an_toan_mon as at

	try:
		d = at.doc_mon(ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tem_lenh: doc an toan %s" % ma)
		return {}
	ra = {}
	tt = d["tt"]
	if tt.get("bao_quan"):
		ra["_bao_quan_tem"] = at.chu_tem_bao_quan(tt)
		ra["_bao_quan_ma"] = at.ma_bao_quan(tt)
	co = at.co_cho_khach(tt, d["di_ung"])
	if tt.get("moc") and co is not None:
		ra["_di_ung_tem"] = at.chu_di_ung(co, tt.get("vet"), vet_khac=at.vet_khac(tt), ngan=True) or "Không có"
	return ra


def du_lieu_trang(ma=None, lenh=None, n=1, truoc=0):
	"""MỘT đường dựng dữ liệu tem cho trang in và màn xem trước (v930).

	`truoc` = in trước phần còn lại của lệnh (chưa Hoàn tất): NSX là lúc in,
	kể cả khi lệnh đã có đợt sản xuất trước đó (Codex #904).
	"""
	from frappe.utils import cint, now_datetime

	if frappe.session.user == "Guest":
		frappe.throw("Đăng nhập rồi mới in tem.", frappe.PermissionError)
	if lenh:
		if not frappe.has_permission("Work Order", "read", lenh):
			frappe.throw("Không có quyền xem lệnh %s." % lenh, frappe.PermissionError)
		ma = ma or frappe.db.get_value("Work Order", lenh, "production_item")
	if not ma or not frappe.db.exists("Item", ma):
		frappe.throw("Không tìm thấy món để in tem.")
	meta = frappe.get_meta("Item")
	mon = frappe.db.get_value("Item", ma, truong_doc_duoc(meta.has_field), as_dict=True) or {}
	mon.update(an_toan_tem(ma))
	luc = luc_san_xuat(lenh) if (lenh and not cint(truoc)) else None
	moc = moc_tem(now_datetime(), luc)
	d = du_lieu_tem(mon, moc, lenh or "", n)
	d["moc"] = moc.strftime("%Y-%m-%d %H:%M:%S")
	return d


@frappe.whitelist()
def trang(ma=None, lenh=None, n=1, truoc=0):
	from werkzeug.wrappers import Response

	d = du_lieu_trang(ma, lenh, n, truoc)
	return Response(html_tem(d), mimetype="text/html")


@frappe.whitelist()
def xem_tem(ma=None, lenh=None, truoc=0):
	"""Màn xem trước tem trong app đọc đúng giờ và dòng bảo quản sẽ in, để số
	và chữ trên màn trùng tem in ra (cùng du_lieu_trang)."""
	d = du_lieu_trang(ma, lenh, 1, truoc)
	return {"luc": d["moc"], "bao_quan": d["bao_quan"], "phu": len(bo_tri_di_ung(d["di_ung"])[2])}
