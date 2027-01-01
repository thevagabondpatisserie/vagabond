"""Khuôn chung cho giấy tờ khổ A4 của The Vagabond (v1329).

Anh Việt 31/12/2026 chốt mẫu "Khối chữ lớn" cho toàn bộ giấy A4: tên giấy chữ thật lớn bên trái, logo bên phải,
kẻ ngang, không khung ô. Hai bản: bản gửi điện tử có khối xanh, bản in nền trắng một vạch đen (mảng màu in ra máy
đen trắng thành khối đen). Chữ trong bảng từ 10,5 pt, nhỏ nhất 9 pt. Đặc tả: docs/thiet-ke/mau-giay-to/.

Mọi tờ gọi `to_giay`. Đổi cách trình bày thì đổi ở đây, không vẽ riêng ở từng tệp.

wkhtmltopdf trên máy chủ là trình dựng cũ: chỉ dùng bảng và khối thường, không flex, không grid. Mẫu in của Frappe ép
đệm ô bằng !important nên mọi đệm ô ở đây cũng phải có !important.

Tệp này THUẦN trừ `la_ban_in`, `logo_uri` và `phong_to` (không có Frappe thì trả cỡ mặc định).
"""

import base64
import html as _html
import os
import unicodedata

from vagabond.phong_chu import NGAN_XEP_DAM, NGAN_XEP_GIAY

XANH, DEN, NHAT = "#4FDCF2", "#101214", "#55504a"
CONG_TY = {"ten": "Công ty TNHH Patisserie Vagabond", "mst": "0318561568",
	"dia_chi": "9 Trần Cao Vân, Phường Sài Gòn, TP.HCM", "web": "thevagabondpatisserie.com"}
CAO = 267.0  # vùng in của A4 với lề 15 mm (mau_in/le_in.py)
PHONG_WEB = "/assets/vagabond/mau_in/"

CSS = (
	"@page{size:A4 portrait;margin:15mm}"
	"@font-face{font-family:'Vagabond Giay Web';src:url(%(w)sVagabondGiay-Regular.woff2) format('woff2')}"
	"@font-face{font-family:'Vagabond Giay Web';font-weight:700;src:url(%(w)sVagabondGiay-Bold.woff2) format('woff2')}"
	"@font-face{font-family:'Vagabond Giay Web';font-style:italic;src:url(%(w)sVagabondGiay-Italic.woff2) format('woff2')}"
	"@font-face{font-family:'Vagabond Giay Dam Web';src:url(%(w)sVagabondGiayDam-Regular.woff2) format('woff2')}"
	".vgb-g,.vgb-g *{font-family:%(p)s;box-sizing:border-box}"
	".vgb-g{color:%(d)s;font-size:10.5pt;line-height:1.36;width:100%%;-webkit-print-color-adjust:exact;print-color-adjust:exact}"
	".vgb-g .g-dam{font-family:%(q)s;font-weight:400}"
	".vgb-g table{width:100%%;border-collapse:collapse;table-layout:fixed;margin:0;border:0;page-break-inside:auto}"
	".vgb-g table td,.vgb-g table th{padding:0 !important;border:0;text-align:left;vertical-align:top !important;font-weight:400;background:none !important;"
	"color:%(d)s;font-size:10.5pt;word-wrap:break-word}"
	".vgb-g tr{page-break-inside:avoid}.vgb-g thead{display:table-header-group}"
	".vgb-g i{font-size:.9em;font-weight:400;color:%(n)s;font-style:italic}"
	".vgb-g .g-dau{position:relative;height:54mm}"
	".vgb-g .g-khoi{position:absolute;left:0;top:0;width:58mm;height:54mm;background:%(x)s}"
	".vgb-g .g-ten{position:absolute;left:5mm;top:2mm;line-height:1;letter-spacing:-.03em;white-space:nowrap}"
	".vgb-g .g-logo{position:absolute;right:0;top:0;width:36mm}.vgb-g .g-logo img{width:36mm !important;height:auto !important;display:block}"
	".vgb-g.g-in .g-khoi{background:none;width:100%%;height:2.4mm;border-top:2.4mm solid %(d)s}"
	".vgb-g.g-in .g-ten{left:-.3mm;top:4.5mm}.vgb-g.g-in .g-logo{top:7mm}"
	".vgb-g.g-gon .g-dau{height:24mm}.vgb-g.g-gon .g-khoi{height:24mm;width:40mm}.vgb-g.g-gon.g-in .g-khoi{height:2.4mm;width:100%%}"
	".vgb-g.g-gon .g-ten{top:3.5mm}.vgb-g.g-gon.g-in .g-ten{top:4mm}"
	".vgb-g .g-tin{margin-top:4mm}.vgb-g .g-tin td{font-size:10pt;padding-right:3mm !important}.vgb-g .g-tin td.c{padding-right:0 !important}"
	".vgb-g .g-tin span{display:block;font-size:9.5pt;margin-bottom:.8mm}.vgb-g .g-tin b{font-size:11pt}.vgb-g .g-tin b.v{font-size:10pt}"
	".vgb-g .g-hang{margin-top:4mm}"
	".vgb-g .g-hang th{font-size:9.5pt;font-weight:700;padding:0 2mm 1.8mm 0 !important;border-bottom:.9mm solid %(d)s;line-height:1.3}"
	".vgb-g .g-hang th i{display:block}"
	".vgb-g .g-hang td{padding:1.9mm 2mm 1.8mm 0 !important;border-bottom:.25mm solid %(d)s}"
	".vgb-g .g-hang td b.n{font-size:12pt;line-height:1.25}.vgb-g .g-hang td i.c{font-size:9pt;white-space:nowrap}.vgb-g .g-hang td.p,.vgb-g .g-hang th.p{text-align:right}.vgb-g .g-hang td.p,.vgb-g .g-hang td.k{white-space:nowrap}"
	".vgb-g .g-hang td.z,.vgb-g .g-hang th.z{padding-right:0 !important}.vgb-g .g-hang td.z{font-weight:700}"
	".vgb-g .g-hang td.b{padding:0 !important}.vgb-g .g-hang .g-mon{margin:0}"
	".vgb-g .g-hang .g-mon td.m{border-bottom:0;padding-bottom:0 !important}.vgb-g .g-hang .g-mon td.q{padding-top:.2mm !important;padding-bottom:1.8mm !important;padding-right:0 !important;font-size:10pt}"
	".vgb-g .g-tt span{margin-right:4mm;white-space:nowrap}.vgb-g .g-nho{font-size:9.5pt;line-height:1.36}"
	".vgb-g .g-cuoi{margin-top:4mm;page-break-inside:avoid}"
	".vgb-g .g-cong td{padding:.5mm 0 !important;font-size:11pt}.vgb-g .g-cong td.p{text-align:right;font-weight:700;white-space:nowrap}"
	".vgb-g .g-to{border-top:.9mm solid %(d)s;margin-top:1.5mm}.vgb-g .g-to td{padding-top:2.5mm !important;vertical-align:bottom !important}"
	".vgb-g .g-to b{font-size:13pt;display:block}.vgb-g .g-to td.s{text-align:right;padding-right:.6mm !important;white-space:nowrap;letter-spacing:-.015em;line-height:.95}"
	".vgb-g .g-chu{font-size:10pt;margin-top:2mm}"
	".vgb-g .g-ky{margin-top:4mm}.vgb-g .g-ky td{border-top:.25mm solid %(d)s;padding-top:1.6mm !important}.vgb-g .g-ky td.h{border:0}"
	".vgb-g .g-ky i{margin-left:1.4mm}.vgb-g .g-ky .o{height:15mm;padding-top:1mm;overflow:hidden}.vgb-g .g-ky .o img{max-height:13.5mm !important;max-width:46mm !important;width:auto;height:auto}"
	".vgb-g .g-ky .t{font-weight:700;min-height:4.8mm}.vgb-g .g-ky .l{font-size:9pt;color:%(n)s}"
	".vgb-g .g-chan{border-top:.25mm solid %(d)s;margin-top:3mm}.vgb-g .g-chan td{font-size:9pt;padding-top:1.8mm !important}.vgb-g .g-chan td.p{text-align:right}"
	".vgb-g .g-quoc{text-align:center;font-size:10.5pt;height:14mm}"
	".vgb-g .g-doan{margin-top:3mm}.vgb-g .g-the{font-size:12pt;font-weight:700}"
	".vgb-g .g-en{font-style:italic;color:%(n)s;font-size:.9em}"
	".vgb-g .g-muc{margin-top:5mm;padding-top:1mm;font-size:14pt;font-weight:700;line-height:1.25;page-break-inside:avoid}.vgb-g .g-muc:after{content:\"\";display:block;height:26mm;margin-bottom:-26mm}.vgb-g .g-muc i{font-size:10pt;margin-left:1mm}"
	".vgb-g .g-gach{page-break-inside:avoid;margin-top:1.4mm;padding-left:4mm;text-indent:-4mm}.vgb-g .g-thut{margin:.4mm 0 0 4mm}"
	".vgb-g .g-ben{margin-top:4mm}.vgb-g .g-ben td.o{border-top:.9mm solid %(d)s;padding:2mm 0 0 !important}.vgb-g .g-ben .d{margin-top:.8mm}"
	".vgb-g .g-mau td{padding:.7mm 0 !important}"
	".vgb-g .g-tra{margin-top:4mm;page-break-inside:avoid}.vgb-g .g-tra td.o{border-top:.9mm solid %(d)s;padding-top:2mm !important}"
	".vgb-g .g-tra td.a{width:33mm;padding-top:1.5mm !important}.vgb-g .g-tra td.a img{width:30mm !important;height:30mm !important;display:block}"
	".vgb-g .g-tra td.x{padding-top:1mm !important;font-size:10pt;line-height:1.42}.vgb-g .g-tra b.l{font-size:11.5pt}.vgb-g .g-tra td.x i{display:block;font-size:9pt;margin-top:.8mm}"
	".vgb-g .g-hang td.v img{margin:0 !important;max-width:39mm !important}"
	# wkhtmltopdf trên site co cả trang còn 80% nên phải phóng lại đúng cỡ, xem `phong_to`; nó không hiểu @supports, trình duyệt thì hiểu.
	".vgb-g{zoom:1.25}@supports (display:grid){.vgb-g{zoom:1}}"
	"@media screen{body>.vgb-g{width:180mm;margin:12mm auto}}"
) % {"p": NGAN_XEP_GIAY, "q": NGAN_XEP_DAM, "d": DEN, "n": NHAT, "x": XANH, "w": PHONG_WEB}


def e(chu):
	return _html.escape(str("" if chu is None else chu), quote=True)


def tien(so, le=0):
	"""1234567 thành 1.234.567. Tiền Việt không số lẻ; `le` cho số lượng, bỏ số 0 cuối."""
	chu = ("{:,.%df}" % le).format(float(so or 0))
	if le:
		chu = chu.rstrip("0").rstrip(".")
	return chu.translate(str.maketrans(",.", ".,"))


def nhan(vi, en, hai_cham=False):
	"""Nhãn song ngữ. Dấu hai chấm chỉ ở tiếng Việt."""
	return "%s%s%s" % (e(vi), ":" if hai_cham else "", " <i>%s</i>" % e(en) if en else "")


def cot_tin(ds):
	"""Hàng thông tin đầu giấy. ds: [(tiếng Việt, tiếng Anh, [dòng HTML đã an toàn], rộng mm hoặc None)]."""
	ds = [x for x in ds if x]
	return '<table class="g-tin"><tr>%s</tr></table>' % "".join('<td%s%s><span>%s</span>%s</td>' % (
		' class="c"' if i == len(ds) - 1 else "", ' style="width:%smm"' % rong if rong else "", nhan(vi, en, True), "<br>".join(d for d in dong if d))
		for i, (vi, en, dong, rong) in enumerate(ds))


def bang(cot, hang):
	"""Bảng kẻ ngang. cot: [(tiếng Việt, tiếng Anh, rộng mm hoặc None, "p" canh phải | "k" không ngắt | "")].

	hang: mỗi dòng là danh sách ô HTML đã an toàn, hoặc (danh sách ô, HTML dòng phụ chạy hết chiều ngang)."""
	n = len(cot)
	lop = [" ".join(x for x in (c[3], "z" if i == n - 1 else "") if x) for i, c in enumerate(cot)]
	ra = ['<table class="g-hang"><thead><tr>']
	for i, (vi, en, rong, _l) in enumerate(cot):
		ra.append('<th class="%s"%s>%s</th>' % (lop[i], ' style="width:%smm"' % rong if rong else "", nhan(vi, en)))
	ra.append("</tr></thead><tbody>")
	for h in hang:
		o, phu = h if isinstance(h, tuple) else (h, "")
		dong = "<tr>%s</tr>" % "".join('<td class="%s%s"%s>%s</td>' % (lop[i], " m" if phu else "",
			' style="width:%smm"' % cot[i][2] if phu and cot[i][2] else "", x) for i, x in enumerate(o))
		if phu:
			# Hai hàng của một món nằm trong một hàng bảng ngoài, để không bị cắt đôi sang trang sau.
			dong = '<tr><td class="b" colspan="%d"><table class="g-mon">%s<tr><td class="q"></td><td class="q g-tt" colspan="%d">%s</td></tr></table></td></tr>' % (n, dong, n - 1, phu)
		ra.append(dong)
	if not hang:
		ra.append('<tr><td colspan="%d">Chưa có dòng nào.</td></tr>' % n)
	return "".join(ra) + "</tbody></table>"


def cong(ds):
	"""Các dòng cộng trước số tổng. ds: [(tiếng Việt, tiếng Anh, chữ số)]."""
	ds = [x for x in ds if x]
	return '<table class="g-cong">%s</table>' % "".join('<tr><td>%s</td><td class="p" style="width:60mm">%s</td></tr>' % (nhan(a, b), e(c)) for a, b, c in ds) if ds else ""


def co_so(chu):
	"""Cỡ chữ số tổng (pt) theo độ dài để số hàng tỷ không tràn. THUẦN."""
	n = len(str(chu))
	return 46 if n <= 13 else 38 if n <= 16 else 30


def tong(vi, en, so, don_vi="đ", co=0):
	chu = "%s %s" % (tien(so), don_vi) if not isinstance(so, str) else so
	return '<table class="g-to"><tr><td style="width:50mm"><b>%s</b><i>%s</i></td><td class="s g-dam" style="font-size:%dpt">%s</td></tr></table>' % (
		e(vi), e(en), co or co_so(chu), e(chu))


def bang_chu(chu):
	chu = str(chu or "").strip().rstrip(".")
	return '<div class="g-chu"><b>Bằng chữ.</b> %s.</div>' % e(chu) if chu else ""


def ky(ds):
	"""Ô ký. ds: [{nhan, en, ten, anh, luc}]. Thiếu ảnh thì ô trống để ký tay, không điền thay ai."""
	o = []
	for x in ds:
		o.append('<td><b>%s</b> <i>%s</i><div class="o">%s</div><div class="t">%s</div><div class="l">%s</div></td>' % (
			e(x["nhan"]), e(x.get("en")), '<img src="%s">' % e(x["anh"]) if x.get("anh") else "", e(x.get("ten")),
			e(x.get("luc")) if x.get("anh") or x.get("luc") else "Ký, ghi rõ họ tên"))
	return '<table class="g-ky"><tr>%s</tr></table>' % '<td class="h" style="width:5mm"></td>'.join(o)


def chan(so, them=""):
	c = CONG_TY
	return '<table class="g-chan"><tr><td style="width:78%%"><b>%s</b>, MST %s<br>%s, %s</td><td class="p">%s%s</td></tr></table>' % (
		e(c["ten"]), c["mst"], e(c["dia_chi"]), c["web"], e(so), "<br>" + e(them) if them else "")


QUOC_HIEU = ('<div class="g-quoc"><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br>Độc lập - Tự do - Hạnh phúc</div>', 14)


def doan(vi, chu, en=""):
	"""Một đoạn có nhãn đậm đứng đầu: ghi chú, diễn giải. Rỗng thì không in. `chu` là HTML đã an toàn."""
	return '<div class="g-doan"><b>%s.</b>%s %s</div>' % (e(vi), " <i>%s</i>" % e(en) if en else "", chu) if chu else ""


def muc(vi, en=""):
	"""Tựa một phần trong tờ dài."""
	return '<div class="g-muc">%s</div>' % nhan(vi, en)


def xuong_dong(chu):
	return e(str("" if chu is None else chu).strip()).replace("\n", "<br>")


def hai_tieng(vi, en=""):
	"""Tiếng Việt trên, tiếng Anh nghiêng nhạt bên dưới. Hai chuỗi là HTML đã an toàn."""
	return "<div>%s</div>%s" % (vi, '<div class="g-en">%s</div>' % en if en else "")


def ben(ds):
	"""Các bên đứng cạnh nhau. ds: [(tiếng Việt, tiếng Anh, [(nhãn, nhãn Anh, chữ)])]; ô rỗng thì bỏ dòng."""
	o = []
	for vi, en, dong in ds:
		o.append('<td class="o"><div class="g-the">%s</div>%s</td>' % (nhan(vi, en), "".join(
			'<div class="d">%s <b>%s</b></div>' % (nhan(a, b, True), xuong_dong(c)) for a, b, c in dong if str(c or "").strip())))
	return '<table class="g-ben"><tr>%s</tr></table>' % '<td style="width:6mm"></td>'.join(o)


def o_tra(tieu, anh, dong, ghi=""):
	"""Một cách thanh toán: mã QR bên trái, chữ bên phải. dong: [(nhãn, chữ)]; thiếu mã QR thì `ghi` nói vì sao."""
	chu = "".join('<div>%s: <b%s>%s</b></div>' % (e(a), ' class="l"' if a in ("Số tài khoản", "Số tiền", "Nội dung") else "", e(b)) for a, b in dong if b)
	return '<div class="g-the">%s</div><table><tr>%s<td class="x">%s%s</td></tr></table>' % (
		e(tieu), '<td class="a"><img src="%s"></td>' % anh if anh else "", chu, "<i>%s</i>" % ghi if ghi else "")


def cach_tra(o):
	"""Một hoặc hai ô cách thanh toán đứng cạnh nhau."""
	return '<table class="g-tra"><tr>%s</tr></table>' % '<td style="width:5mm"></td>'.join('<td class="o">%s</td>' % x for x in o)


# ------------------------------------------------------------ đẩy phần tổng xuống đáy trang

# Bề ngang từng ký tự ASCII 32 tới 126 của phông Vagabond Giay (phần nghìn cỡ chữ). Đổi phông thì đo lại.
_NGANG = {
	False: "250 220 403 600 614 844 608 254 299 299 469 628 220 429 220 325 645 645 645 645 645 645 645 645 645 645 220 223 628 628 628 524 974 653 638 722 689 580 554 730 708 232 535 634 535 857 710 749 612 749 632 614 610 703 653 949 646 643 613 299 325 299 438 454 241 518 565 523 565 536 306 565 547 206 206 507 206 839 547 549 565 565 322 475 311 547 512 752 507 512 479 385 296 385 628",
	True: "214 247 472 625 652 938 647 271 332 332 536 655 245 445 245 364 645 645 645 645 645 645 645 645 645 645 245 247 655 655 655 567 1007 713 645 726 701 608 582 736 718 259 562 686 557 894 725 748 631 748 650 652 635 704 706 997 697 690 634 332 364 332 463 475 295 553 598 555 598 562 371 598 585 246 246 550 246 884 585 581 598 598 373 520 369 585 554 818 537 554 523 439 347 439 655",
}
_NGANG = {k: [int(x) for x in v.split()] for k, v in _NGANG.items()}


def rong_chu(chu, co=10.5, dam=True):
	"""Bề ngang một đoạn chữ (mm) theo số đo của phông; chữ có dấu rộng bằng chữ gốc."""
	r = 0
	for c in str(chu or "").replace("đ", "d").replace("Đ", "D"):
		m = ord(unicodedata.normalize("NFD", c)[0]) - 32
		r += _NGANG[dam][m] if 0 <= m < 95 else 700
	return r * co * .000353


def _xep(rong, rong_mm, cach):
	"""Số dòng khi xếp các mảnh có bề ngang `rong` nối nhau, giữa hai mảnh là `cach`; mảnh dài hơn cả dòng thì tự bẻ."""
	dong, con = 1, rong_mm
	for r in rong:
		if r > con and con < rong_mm:
			dong, con = dong + 1, rong_mm
		while r > rong_mm:
			dong, r = dong + 1, r - rong_mm
		con -= r + cach
	return dong


def so_dong(chu, rong_mm, co=10.5):
	"""Số dòng của một đoạn chữ trong ô rộng `rong_mm`, ngắt theo từ như trình in, tính theo nét đậm cho dư."""
	return sum(_xep([rong_chu(t, co) for t in d.split()], rong_mm, rong_chu(" ", co)) for d in str(chu or "").split("\n"))


def cao_hang(cac_o, phu=""):
	"""Ước chiều cao một dòng bảng (mm). cac_o: [(chữ, rộng mm, cỡ pt)]; phu: các mục "nhãn: chữ" của dòng phụ, cách nhau
	hai dấu cách. Mục ngắn không ngắt giữa chừng (`.g-tt span`) nên xếp theo mục; mục dài trên 60 chữ thì ngắt theo từ."""
	cao = max([so_dong(c, r, p) * p * 0.48 for c, r, p in cac_o] or [5]) + 3.9
	if not phu:
		return cao
	manh = []
	for m in str(phu).split("  "):
		if len(m) > 60:
			manh += [rong_chu(t + " ", 10, False) for t in m.split()]
		else:
			nhan_, _co, chu = m.rpartition(": ")
			manh.append((rong_chu(nhan_ + ":", 9, False) if nhan_ else 0) + rong_chu(" " + chu, 10, False) + 4.9)
	return cao + _xep(manh, 172, 0) * 4.9


DAU, DAU_GON, HO = 54, 24, 6  # chiều cao đầu giấy thường, đầu giấy một dòng, phần chừa dưới khối cuối khi đệm (mm)


def chia_trang(cao_than, cao_cuoi):
	"""(đầu gọn, đệm mm). Vừa một trang thì đệm cho khối cuối nằm sát đáy; chỉ thừa chút ít thì đầu giấy còn một dòng
	cho vừa; dài hơn nữa thì chữ chảy tự nhiên sang trang sau."""
	con = CAO - DAU - cao_than - cao_cuoi
	gon = con < 0
	if gon:
		con += DAU - DAU_GON
	return (gon, round(max(0, con - HO), 1)) if con >= 0 else (False, 0)


def to_giay(ten, co, tin, than, cuoi, ban_in=False, logo="", cao=(0, 999), tren="", gon=None, css=True):
	"""Ghép một tờ. ten: một hoặc hai dòng tên giấy (chữ thường); co: (cỡ hai dòng, cỡ một dòng) pt; cao: ước mm của
	(thông tin và bảng, khối cuối); tren: quốc hiệu của biên bản, nằm trên đầu giấy; gon: ép đầu giấy một dòng hay hai dòng,
	bỏ trống thì máy tự chọn theo `cao`; css: xấp nhiều tờ thì chỉ tờ đầu mang kiểu."""
	gon, cach = chia_trang(*cao) if gon is None else (gon, 0)
	return ('%s<div class="vgb-g%s%s">%s<div class="g-dau"><div class="g-khoi"></div><div class="g-ten g-dam" style="font-size:%spt">%s</div>'
		'<div class="g-logo">%s</div></div>%s%s%s<div class="g-cuoi">%s</div></div>') % (
		"<style>%s</style>" % CSS.replace("zoom:1.25", "zoom:" + phong_to()) if css else "", " g-in" if ban_in else "", " g-gon" if gon else "", tren, co[1 if gon else 0], (" " if gon else "<br>").join(e(x) for x in ten),
		'<img src="%s">' % logo if logo else "", tin, than, '<div style="height:%smm"></div>' % cach if cach else "", cuoi)


# ------------------------------------------------------------ phần chạm hệ

def logo_uri():
	"""Logo đen nền trong, nhúng thẳng: trình dựng PDF chạy tiến trình riêng, không chắc tải được đường dẫn."""
	from vagabond.mau_in import thuong_hieu
	from vagabond.phong_chu import bao_dam_phong

	# Tờ nào cũng gọi hàm này: chép phông ở đây để PDF tải từ trang in của Frappe cũng có đủ phông sau mỗi lần deploy.
	bao_dam_phong()
	duong = os.path.join(thuong_hieu.THU_MUC, "logo-giay.png")
	try:
		with open(duong, "rb") as f:
			return "data:image/png;base64," + base64.b64encode(f.read()).decode()
	except OSError:
		return thuong_hieu.logo()


# Cao 300 mm: bộ dựng co 80% thì còn 240 mm, vừa một trang; bộ dựng giữ đúng cỡ thì sang trang hai.
TO_DO = '<html><head><meta charset="utf-8"></head><body style="margin:0"><div style="height:300mm">dau</div><div>cuoi</div></body></html>'


def phong_to():
	"""Hệ số phóng cho bộ dựng PDF đang chạy: "1.25" nếu nó co trang còn 80%, "1" nếu giữ đúng cỡ.

	Hai bản wkhtmltopdf cùng số hiệu vẫn khác nhau vì cờ co trang do Frappe đặt, nên đo thẳng bằng một tờ thử rồi nhớ một ngày."""
	khoa = "vgb_phong_to_giay"
	try:
		import io

		import frappe
		from frappe.utils.pdf import get_pdf
		from pypdf import PdfReader

		nho = frappe.cache().get_value(khoa)
		if nho in ("1", "1.25"):
			return nho
		so = len(PdfReader(io.BytesIO(get_pdf(TO_DO, options={"page-size": "A4", "orientation": "Portrait"}))).pages)
		to = "1.25" if so == 1 else "1"
		frappe.cache().set_value(khoa, to, expires_in_sec=86400)
		return to
	except Exception:
		return "1.25"


def la_ban_in(mac_dinh=False):
	"""Người bấm In trên máy tính (trang in của Frappe) thì ra bản trắng; tải PDF hay gửi thư thì ra bản có khối xanh.

	Bộ hồ sơ nội bộ đặt cờ `vgb_ban_in` vì in ra giấy để ký, lưu."""
	import frappe

	co = frappe.flags.get("vgb_ban_in")
	if co is not None:
		return bool(co)
	rq = getattr(frappe.local, "request", None)
	duong = str(getattr(rq, "path", "") or "")
	if duong.startswith("/printview") or "printview.get_html_and_style" in duong or "printview.get_html_and_style" in str((frappe.local.form_dict or {}).get("cmd") or ""):
		return True
	return mac_dinh


def vgb_phong_dau():
	"""Hàm jinja cho mẫu giữ bố cục riêng (tờ dán bếp): phông và logo của khuôn chung."""
	phong = "@font-face" + CSS.split("@font-face", 1)[1].split(".vgb-g", 1)[0]
	return {"phong": to_safe(phong), "chu": to_safe(NGAN_XEP_GIAY), "dam": to_safe(NGAN_XEP_DAM), "logo": logo_uri()}


def to_safe(html):
	from markupsafe import Markup

	return Markup(html)
