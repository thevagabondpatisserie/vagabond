# -*- coding: utf-8 -*-
"""In sẵn nội dung trang đặt bánh trong HTML máy chủ trả về (anh Việt 04/12/2026).

Trang đặt bánh dựng bằng JS nên máy tìm kiếm và trợ lý AI không chạy JS chỉ nhận
được một trang rỗng. Mô đun này dựng sẵn phần khách thấy đầu tiên của từng màn
đặt vào trong #app. Khi Vue dựng xong, bản của Vue thay vào.

Các màn: In season (v714); Có sẵn hôm nay, Đặt bánh trước, chi tiết một bánh
theo mùa, Ưu đãi, Tuyển dụng, Bánh sỉ (v715).

Ba luật:
  1. Thẻ, lớp, chữ CHÉP đúng khuôn của trang trong public/web_vue/ (banh/mau.js,
     banh/noi-dung.js, si/app.js) và các phép thuần trong kho/thuan.js,
     banh/kho-banh.js, để CSS đã duyệt áp y nguyên và lúc Vue thay vào trang
     không giật. Sửa khuôn bên đó thì sửa cả đây (ca thu_in_san_714, 715 so từng
     khoá nhãn, câu mặc định, lớp CSS; ca DOM F67, F68 so vị trí từng phần tử).
  2. Dữ liệu lấy từ ĐÚNG hàm trang đang gọi (kiem_banh.co_the_ban_hom_nay,
     mua_vu.hang_theo_mua, nội dung đã xuất bản của Biên tập web). Nội dung in
     sẵn là nội dung khách thấy, không có chữ nào dành riêng cho máy.
  3. Kèm một thẻ dữ liệu mồi (đúng dữ liệu vừa dùng để in) cho Vue dựng ra y nội
     dung đang in sẵn ngay nhịp đầu; trang vẫn hỏi máy chủ như cũ lấy số mới.

Hai công tắc ở Cài đặt Vagabond, tắt là trang về cách chạy cũ ngay, không cần
deploy: "In sẵn nội dung trang bánh theo mùa" (/in-season) và "In sẵn nội dung
các trang đặt bánh khác" (các màn còn lại).
"""
import datetime
import html
import json
import math
import re
import unicodedata
from urllib.parse import quote, unquote

# ---------------------------------------------------------------- hằng chép từ trang
# public/web_vue/kho/thuan.js, banh/du-lieu.js, kho/chu.js, banh/kho-banh.js.
NGUONG_TON = 10
LOAI_MUA_CO_LUAT = ("panettone", "buche")
THU = ("Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật")  # date.weekday(): 0 là thứ 2
# v722 (anh Việt 05/12/2026): web không đưa số điện thoại; hỗ trợ qua Zalo OA (kho/chu.js ZALO_GOC).
ZALO_GOC = "https://zalo.me/thevagabondsaigon"
LOGO = "/assets/vagabond/web_order/logo-trang.png"
ANH_NEN = "/assets/vagabond/web_order/anh-bia.jpg"
# Các màn có đường sạch, cho máy tìm kiếm lần theo (cùng danh sách với chân trang).
# v722: tên mục theo bảng chọn mục (menu-muc.js), nhóm theo menu-muc.js NHOM_TRAI_NGHIEM.
MUC = (("/", "mm_banh_o_hom_nay", "Bánh ổ hôm nay"), ("/dat-truoc", "mm_dat_banh_o_truoc", "Đặt bánh ổ trước"),
	("/in-season", "mm_dat_banh_cua_mua", "Đặt bánh của mùa"), ("/uu-dai", "tab_uu_dai", "Ưu đãi"), ("/tuyen-dung", "tab_tuyen_dung", "Tuyển dụng"))
MUC_TRAI_NGHIEM = ("/uu-dai", "/tuyen-dung")
SO_ANH_TAI_NGAY = 2
ID_MOI = "vgb-in-san"
# du-lieu.js CONFIG, SLOTS; kho-banh.js SO_NGAY_RAIL, SO_NGAY_DAT_TRUOC, lechMacDinh, pickedSlot.
GIO_CHUAN_BI, NGAY_MAI_TU = 4, 13
KHUNG = tuple({"t": "%dh - %dh" % (h, h + 2), "tu": h} for h in range(7, 21))
SO_NGAY_RAIL, SO_NGAY_DAT_TRUOC, LECH_MAC_DINH = 14, 3, 2
NHAN_MAC_DINH = {
	"cau_co_san": "{so} bánh có sẵn",
	"cau_nhan_tu": "nhận từ {khung}",
	"cau_het_khung": "hôm nay đã hết khung giờ nhận",
	"cau_chuan_bi": "Bếp cần khoảng {gio} tiếng để chuẩn bị và đóng gói, nên hôm nay nhận được từ khung {khung} trở đi.",
	"cau_chuan_bi_het": "Hôm nay đã hết khung giờ nhận. Quý khách vui lòng chọn ngày mai.",
}
# du-lieu.js cakesGoc(): danh mục nền của trang (thứ tự thẻ, tên hiện, nhãn theo mùa). Tên,
# giá, ảnh thật do máy chủ làm tươi qua tron_mon; ca thu_in_san_715 so danh sách này với tệp JS.
_CDN = "https://content.pancake.vn/"
BANH_GOC = (
	{"k": "CANDLE", "img": _CDN + "2-2606/2026/6/30/139b1df386ce67703afce4788cf08cdef7a420be.png",
		"sizes": ((12, 650000, "BAWC00139"), (16, 880000, "BAWC00140"), (18, 1100000, "BAWC00141"))},
	{"k": "Phi Tử Tiếu", "img": _CDN + "2-2606/2026/6/15/91be1cf434f8adadd8782baab5422eee03463a84.png",
		"sizes": ((12, 660000, "BAWC00135"), (16, 880000, "BAWC00136"), (18, 1060000, "BAWC00137"), (20, 1300000, "BAWC00138"))},
	{"k": "Roman de la Rose", "img": "", "seasonal": "Bánh theo mùa",
		"sizes": ((12, 660000, "BAWC00066"), (16, 880000, "BAWC00067"), (18, 1060000, "BAWC00068"))},
	{"k": "Kankin", "img": _CDN + "2-2604/2026/4/16/17b4c63d0601ba527e237131c0860ad0f167cb8b.jpg",
		"sizes": ((12, 680000, "BAWC00122"), (16, 910000, "BAWC00123"), (18, 1090000, "BAWC00124"))},
	{"k": "BOHOL Cheesecake", "img": _CDN + "2-2604/2026/4/8/85760695886bee709e8e23064b23c69891918140.jpg",
		"sizes": ((12, 600000, "BAWC00125"), (16, 750000, "BAWC00126"), (18, 1060000, "BAWC00120"))},
	{"k": "MEKONG Cheesecake", "img": _CDN + "2-2604/2026/4/14/9a782d9a301b7f2be3bfd2891f699943f786ffdf.png",
		"sizes": ((12, 600000, "BAWC00117"), (16, 750000, "BAWC00118"), (18, 1060000, "BAWC00119"))},
	{"k": "VERGER Cheesecake", "img": _CDN + "2-2605/2026/5/8/23464664f9a9f707557968343d22124a6f43a076.jpg",
		"sizes": ((12, 600000, "BAWC00127"), (16, 750000, "BAWC00128"), (18, 1060000, "BAWC00129"))},
	{"k": "Meraki", "img": _CDN + "2-2604/2026/4/29/ef3303b65f4a7a68064cf6590eb223ad51a93be6.png",
		"sizes": ((16, 740000, "BAWC00131"), (18, 1060000, "BAWC00132"))},
)
# noi-dung.js LOAI_RIENG, LOAI_AN_O_BANH, GAP_TU.
LOAI_RIENG = ("tieu_de_muc", "kenh_dat_hang", "zalo_oa", "nut_kenh", "uu_dai", "tuyen_dung", "tiec")
LOAI_AN_O_BANH = ("cau_chuyen",)
GAP_TU = 420
CONG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'
# si/kho-si.js LOAI_HINH, LUONG.
SI_LOAI_HINH = (("cafe", "bsi_lh_cafe", "Quán cà phê"), ("khach_san", "bsi_lh_ks", "Khách sạn"), ("nha_hang", "bsi_lh_nh", "Nhà hàng"), ("khac", "bsi_lh_khac", "Khác"))
SI_LUONG = (("duoi_50", "bsi_luong_1", "Dưới 50 cái"), ("50_200", "bsi_luong_2", "50 - 200 cái"), ("tren_200", "bsi_luong_3", "Trên 200 cái"))
# si/app.js BIEU_TUONG, LY_DO_SI (v722 phương án H): ca thu_menu_muc_722 so hai bên.
SI_BIEU_TUONG = {
	"cafe": (("path", {"d": "M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V9z"}), ("path", {"d": "M16 10h1.5a2.5 2.5 0 0 1 0 5H16"}), ("path", {"d": "M8 3c0 1.5 1 1.5 1 3M12 3c0 1.5 1 1.5 1 3"})),
	"khach_san": (("path", {"d": "M3 18V7M3 13h18v5M21 18v-3a3 3 0 0 0-3-3h-8v1"}), ("circle", {"cx": "7", "cy": "10", "r": "2"})),
	"nha_hang": (("path", {"d": "M7 3v8M5 3v5a2 2 0 0 0 4 0V3M7 11v10"}), ("path", {"d": "M17 3c-2 2-2 6 0 8v10"})),
	"khac": (("circle", {"cx": "6", "cy": "12", "r": "1.2"}), ("circle", {"cx": "12", "cy": "12", "r": "1.2"}), ("circle", {"cx": "18", "cy": "12", "r": "1.2"})),
}
SI_LY_DO = (("bsi_ly_do_1", "Bánh chất lượng với tiêu chuẩn khắt khe"), ("bsi_ly_do_2", "Nguyên liệu tuyển lựa từ các vùng tốt nhất trên thế giới"),
	("bsi_ly_do_3", "Quảng cáo kéo khách cùng The Vagabond trên mọi nền tảng"), ("bsi_ly_do_4", "Thời gian giao bánh linh hoạt"))
SI_ZALO_ANH = "/assets/vagabond/web_order/logo-kenh/zalo.png"
RONG_MUC = {"uu_dai": "Chưa có ưu đãi trong nhóm này. Quý khách có thể xem các nhóm khác.",
	"tuyen_dung": "Hiện chưa có vị trí nào đang tuyển trong nhóm này. Bạn quay lại sau nhé."}
KHOA_DEM, SONG_DEM_GIAY = "vgb_in_san_", 60


# ---------------------------------------------------------------- phép thuần nhỏ
def e(v):
	return html.escape(str(v if v is not None else ""), quote=True)


def tien_vn(n):
	"""1250000 thành "1.250.000 đ" (thuan.js tienVN)."""
	try:
		so = int(round(float(n or 0)))
	except (TypeError, ValueError):
		so = 0
	return "{:,}".format(so).replace(",", ".") + " đ"


def dmy(d):
	return "%02d/%02d" % (d.day, d.month)


def ngay_vn(iso):
	"""noi-dung.js ngay: 2026-12-31 thành 31/12/2026."""
	return "/".join(reversed(str(iso or "").split("-")))


def chu_thu_mua(thu):
	return ", ".join("Chủ nhật" if x == 8 else "thứ %s" % x for x in thu or [])


def _bo_dau(s):
	s = unicodedata.normalize("NFD", str(s or "").lower())
	return "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")


def slug(s):
	"""thuan.js slug: tên bánh thành đường link /banh/<tên>."""
	return re.sub(r"[^a-z0-9]+", "-", _bo_dau(s)).strip("-")


def vgb_chuan(s):
	return re.sub(r"[^a-z0-9]", "", _bo_dau(s))


def la_chu_viet(s):
	return bool(re.search(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", str(s or ""), re.I))


def an_toan(u):
	"""noi-dung.js anToan: chỉ đường dẫn trong web, # hoặc HTTPS."""
	return isinstance(u, str) and not re.search(r"[\s\\]", u) and (
		(u[:1] == "/" and u[1:2] != "/") or u[:1] == "#" or re.match(r"^https://[^/@]+(?:/|$)", u) is not None)


def cac_dong(s):
	return [x.strip() for x in str(s or "").split("\n") if x.strip()]


def _chu(nd):
	"""Hàm t(khoá, mặc định, thay) của chu.js: nhãn Marketing đã xuất bản thắng câu mặc định.
	Ghi lại nhãn đã dùng (t.da_dung) để gửi kèm làm dữ liệu mồi."""
	nhan = (nd or {}).get("nhan") or {}
	da_dung = {}

	def t(khoa, mac_dinh, thay=None):
		n = nhan.get(khoa)
		if isinstance(n, str) and n.strip():
			da_dung[khoa] = n
		chu = n if isinstance(n, str) and n.strip() else mac_dinh
		chu = str(chu or "")
		for k, v in (thay or {}).items():
			chu = chu.replace("{%s}" % k, str(v))
		return chu
	t.da_dung = da_dung
	return t


def _t_mon(nd, ma, truong, mac_dinh):
	"""tMon của chu.js: chữ Marketing ghi cho từng mã ở Nội dung bánh."""
	x = ((nd or {}).get("san_pham") or {}).get(ma) or {}
	chu = x.get(truong) if isinstance(x, dict) else None
	return chu if isinstance(chu, str) and chu.strip() else (mac_dinh or "")


def nhan_ton(con, don_vi, t):
	"""thuan.js nhanTon: nhãn tồn cho khách đọc; chưa có số thì rỗng."""
	if con is None or con == "":
		return ""
	try:
		n = float(con)
	except (TypeError, ValueError):
		return ""
	if n != n or n in (float("inf"), float("-inf")):
		return ""
	if n <= 0:
		return t("dat_banh_053152152", "Tạm hết")
	if n <= NGUONG_TON:
		return t("dat_banh_65a87a844", "Chỉ còn") + " " + ("%g" % n) + (" " + don_vi if don_vi else "")
	return t("dat_banh_9c6b482c5", "Còn hàng")


def _cau_co_so(mau, thay):
	"""chu-giau.js cauCoSo: chỗ điền {so} thành chữ đậm, phần còn lại chữ thường (đã thoát HTML)."""
	ra, i = [], 0
	for m in re.finditer(r"\{([a-z_]+)\}", mau or ""):
		ra.append(e(mau[i:m.start()]))
		if m.group(1) in (thay or {}):
			ra.append("<b>%s</b>" % e(thay[m.group(1)]))
		i = m.end()
	ra.append(e((mau or "")[i:]))
	return "".join(ra)


def _nhan_cau(nd, khoa, t):
	"""kho-banh.js nhan(khoa): câu Marketing sửa hoặc câu mặc định của NHAN_MAC_DINH."""
	n = ((nd or {}).get("nhan") or {}).get(khoa)
	if isinstance(n, str) and n.strip():
		t.da_dung[khoa] = n
		return n
	return NHAN_MAC_DINH.get(khoa) or ""


# ---------------------------------------------------------------- khung chung của trang
def _zalo(nd):
	"""chu.js zaloTiem: ô Zalo của thẻ Liên hệ nếu là link https hợp lệ, không thì OA gốc."""
	u = str(((nd or {}).get("lien_he") or {}).get("zalo") or "")
	if not re.match(r"^https://[^\s/@\\]+(/|$)", u) or re.search(r"\s", u):
		return ZALO_GOC
	# Link theo số điện thoại (zalo.me/09...) không nhận: hay mở ra trang lỗi, và web không đưa số.
	return ZALO_GOC if re.match(r"^https://(www\.)?zalo\.me/\+?[0-9]{8,12}/?$", u, re.I) else u


def _khoi_vi_tri(nd, vi_tri, bay):
	"""noi-dung.js KhoiNoiDung: các khối Marketing đặt ở một vị trí (banner, hỏi đáp, thông báo)."""
	hn = bay.strftime("%Y-%m-%d")
	ra = []
	for k in (nd or {}).get("khoi") or []:
		if not k.get("hien") or k.get("loai") in LOAI_RIENG or k.get("loai") in LOAI_AN_O_BANH or (k.get("vi_tri") or "cuoi_trang") != vi_tri:
			continue
		kid = e(k.get("id"))
		if k.get("loai") == "banner":
			if not k.get("anh") or not an_toan(k.get("anh")) or not ((not k.get("bat_dau") or k["bat_dau"] <= hn) and (not k.get("ket_thuc") or k["ket_thuc"] >= hn)):
				continue
			nguon = '<source media="(max-width: 640px)" srcset="%s">' % e(k["anh_dt"]) if k.get("anh_dt") and an_toan(k.get("anh_dt")) else ""
			anh = '<picture>%s<img class="web-banner-anh" src="%s" alt="%s" loading="%s" decoding="async"></picture>' % (
				nguon, e(k["anh"]), e(k.get("mo_ta_anh") or k.get("tieu_de") or ""), "eager" if k.get("vi_tri") == "dau_trang" else "lazy")
			if an_toan(k.get("lien_ket")):
				ra.append('<a class="web-banner" data-khoi="%s" data-banner="%s" href="%s">%s</a>' % (kid, e(k.get("vi_tri")), e(k["lien_ket"]), anh))
			else:
				ra.append('<div class="web-banner" data-khoi="%s" data-banner="%s">%s</div>' % (kid, e(k.get("vi_tri")), anh))
			continue
		if k.get("loai") == "hoi_dap":
			ra.append('<details class="web-khoi web-hoi-dap" data-khoi="%s"><summary>%s</summary><p class="web-doan">%s</p></details>' % (
				kid, e(k.get("tieu_de")), e(k.get("noi_dung"))))
			continue
		con = '<img class="web-anh" src="%s" alt="%s" loading="%s">' % (e(k["anh"]), e(k.get("mo_ta_anh") or ""),
			"eager" if k.get("loai") == "anh_bia" else "lazy") if k.get("anh") else ""
		chu = '<p class="web-nhan">%s</p><h2 class="web-tieu-de">%s</h2><p class="web-doan">%s</p>' % (e(k.get("nhan")), e(k.get("tieu_de")), e(k.get("noi_dung")))
		if k.get("nut") and k.get("lien_ket"):
			chu += '<a class="web-nut" href="%s">%s</a>' % (e(k["lien_ket"]), e(k["nut"]))
		ra.append('<section class="web-khoi web-%s" data-khoi="%s">%s<div class="web-chu">%s</div></section>' % (e(k.get("loai")), kid, con, chu))
	return "".join(ra)


def _tieu_de_muc(nd, vi_tri, dong):
	"""noi-dung.js TieuDeMuc: tiêu đề mục Marketing thay được; chưa thay thì hai dòng mặc định."""
	k = next((x for x in (nd or {}).get("khoi") or [] if x.get("loai") == "tieu_de_muc" and x.get("vi_tri") == vi_tri), None)
	if k and k.get("hien"):
		return '<span data-vgb-tieu-de="%s" data-khoi="%s">%s</span>' % (e(vi_tri), e(k.get("id")), e(k.get("tieu_de")))
	return '<span data-vgb-tieu-de="%s"%s>%s</span>' % (e(vi_tri), ' data-khoi="%s"' % e(k.get("id")) if k else "", "<br>".join(e(d) for d in dong))


def khung_dau(nd, t, bay, dang):
	"""Đầu trang, dòng ngày và danh sách mục của trang đặt bánh (mau.js, phần trên các màn)."""
	return "".join(['<header><div class="wrap hd">',
		'<div class="hd-left"><a href="/" aria-label="%s"><img class="logo" src="%s" alt="%s"></a></div>' % (
			e(t("dat_banh_86376d53a", "Về trang chủ")), LOGO, e(t("dat_banh_913466c0d", "The Vagabond Pâtisserie"))),
		'<nav class="dich-vu" aria-label="%s"><a href="/dat-ban">%s</a><a href="/banh-si">%s</a><a href="/thanh-vien">%s</a></nav>' % (
			e(t("dat_banh_2c5093996", "Dịch vụ")), e(t("nut_dat_ban", "Đặt bàn")), e(t("nut_khach_si", "Khách sỉ")), e(t("nut_thanh_vien", "Thành viên"))),
		'</div></header>',
		'<div id="noi-dung-marketing" data-vgb-vi-tri="dau_trang" aria-label="%s">%s</div><div id="danh-muc-banh" tabindex="-1"></div>' % (
			e(t("dat_banh_f4a541343", "Lời chào từ chúng tôi")), _khoi_vi_tri(nd, "dau_trang", bay)),
		'<p class="ngay-ban" id="ngayBan">%s, %s</p>' % (THU[bay.weekday()], dmy(bay)),
		_menu_muc(t, dang)])


def _menu_muc(t, dang):
	"""menu-muc.js MenuMuc lúc bảng đóng: thanh Đang xem (cùng chiều cao, phần dưới không nhảy)
	và bảng chọn mục ẩn chứa các liên kết đường sạch cho máy tìm kiếm."""
	ten = next((t(khoa, mac) for duong, khoa, mac in MUC if duong == dang), "")
	nhom = []
	for k, khoa, mac, ds in (("giao_hang", "mm_nhom_giao_hang", "Giao hàng", [m for m in MUC if m[0] not in MUC_TRAI_NGHIEM]),
			("trai_nghiem", "mm_nhom_trai_nghiem", "Trải nghiệm", [m for m in MUC if m[0] in MUC_TRAI_NGHIEM])):
		nhom.append('<div class="mm-nhom" data-nhom="%s"><p class="mm-nhom-ten">%s</p>%s</div>' % (k, e(t(khoa, mac)), "".join(
			'<a class="mm-muc%s" href="%s"%s><span class="mm-so">%02d</span><span class="mm-ten">%s</span></a>' % (
				" on" if duong == dang else "", duong, ' aria-current="page"' if duong == dang else "", MUC.index((duong, kk, mm)) + 1, e(t(kk, mm)))
			for duong, kk, mm in ds)))
	return "".join(['<div class="mm-khung"><button type="button" class="mm-thanh" id="mmThanh" aria-haspopup="dialog" aria-expanded="false" aria-controls="mmBang">',
		'<span class="mm-dang"><span class="mm-dang-nhan">%s</span><span class="mm-dang-ten">%s</span></span>' % (
			e(t("mm_dang_xem", "Đang xem")), e(ten or t("mm_chon_muc", "Chọn mục"))),
		'<span class="mm-nut-mo"><svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 5h12M3 9h12M3 13h12"/></svg><span>%s</span></span></button>' % e(t("mm_tat_ca_muc", "Tất cả mục")),
		'<div class="mm-bang" id="mmBang" role="dialog" aria-modal="true" aria-label="%s" hidden><nav class="mm-ds" aria-label="%s">%s</nav></div></div>' % (
			e(t("vanh_nhan", "Các mục của trang")), e(t("vanh_nhan", "Các mục của trang")), "".join(nhom))])


def the_moi(moi):
	"""Thẻ dữ liệu mồi cho trang (chu.js docMoi, apMoi): đúng dữ liệu vừa dùng để in sẵn, để Vue
	dựng ra y nội dung đang in ngay từ nhịp đầu. Thiếu nó thì lúc mạng chậm nội dung biến mất
	vài giây rồi mới hiện lại. Trang vẫn hỏi máy chủ như cũ và lấy số mới nhất."""
	chu = json.dumps(moi, ensure_ascii=False, default=str, separators=(",", ":"))
	# Trong thẻ script: không để lọt "</script", "<!--" hay ký tự ngắt dòng JS.
	chu = chu.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
	return '<script type="application/json" id="%s">%s</script>' % (ID_MOI, chu)


def _moi_nd(nd, t, ma=(), khoi=None, them=None):
	"""Phần nội dung Biên tập web của dữ liệu mồi: chỉ nhãn có mặt trên màn, chữ riêng của các
	mã bánh trên màn, liên hệ và các khối của màn."""
	sp = (nd or {}).get("san_pham") or {}
	moi = {"nhan": t.da_dung, "san_pham": {m: sp[m] for m in ma if m in sp}, "lien_he": (nd or {}).get("lien_he") or None}
	if khoi is not None:
		moi["khoi"] = khoi
	moi.update(them or {})
	return moi


def _khoi_cua_man(nd, vi_tri, loai=()):
	"""Các khối Vue cần để dựng đúng màn này ngay nhịp đầu: khối đầu trang, khối và tiêu đề mục
	của màn, và các thẻ của chuyên mục (ưu đãi, tuyển dụng) nếu màn là chuyên mục."""
	return [k for k in (nd or {}).get("khoi") or [] if k.get("loai") in loai
		or (k.get("loai") == "tieu_de_muc" and k.get("vi_tri") == vi_tri)
		or (k.get("loai") not in LOAI_RIENG and (k.get("vi_tri") or "cuoi_trang") in ("dau_trang", vi_tri))]


# ---------------------------------------------------------------- màn In season (v714)
def nhom_mua(d):
	"""kho-banh.js nhomMua: nhóm máy chủ gửi; dữ liệu cũ chưa có nhóm thì mỗi món một thẻ."""
	n = (d or {}).get("nhom")
	if isinstance(n, list) and n:
		return n
	return [{"khoa": m.get("ma"), "ten": m.get("ten"), "gop": 0, "loai": "", "anh": m.get("anh") or "", "ruot": m.get("ruot") or "",
		"het": m.get("het"), "gia_tu": m.get("gia") or 0,
		"sizes": [{"ma": m.get("ma"), "nhan": "", "ten": m.get("ten"), "gia": m.get("gia") or 0, "anh": m.get("anh") or "",
			"con": m.get("con"), "het": m.get("het")}]} for m in (d or {}).get("mon") or []]


def chu_luat_loai(d, loai, t):
	x = ((d or {}).get("luat") or {}).get(loai)
	if not x:
		return ""
	ve = []
	if isinstance(x.get("thu"), list):
		ve.append(t("mv_the_thu", "nhận {thu}", {"thu": chu_thu_mua(x["thu"])}))
	ve.append(t("mv_the_truoc", "đặt trước ít nhất {so} ngày", {"so": x["truoc"]}) if x.get("truoc") else t("mv_the_ngay", "nhận được trong ngày"))
	return ", ".join(ve)


def luat_tab_mua(d, t):
	nhom = nhom_mua(d)
	return " · ".join(("Panettone" if loai == "panettone" else "Bûche") + ": " + chu_luat_loai(d, loai, t)
		for loai in LOAI_MUA_CO_LUAT if any(g.get("loai") == loai for g in nhom) and chu_luat_loai(d, loai, t))


def han_mua(d, bay, t):
	"""kho-banh.js hanMua: "Nhận đặt tới hết 31/12 · còn 28 ngày"."""
	den = (d or {}).get("den_ngay")
	if not den:
		return ""
	try:
		ngay = datetime.datetime.strptime(str(den)[:10], "%Y-%m-%d")
	except ValueError:
		return ""
	con = math.ceil((ngay - bay).total_seconds() / 86400.0)
	dau = t("dat_banh_0474d5ceb", "Nhận đặt tới hết") + " " + dmy(ngay)
	return dau + " " + t("dat_banh_971a4e76d", "· còn") + " %d " % con + t("dat_banh_8ccdd0407", "ngày") if con > 0 else dau


def _tinh_size(g, z, t):
	"""app.js tinhSize: nhãn tồn của một size hàng mùa vụ."""
	return t("dat_banh_053152152", "Tạm hết") if z.get("het") else nhan_ton(z.get("con"),
		t("dat_banh_3556aabb5", "bánh") if g.get("loai") else t("dat_banh_d2cd4ec77", "phần"), t)


def the_mua(g, nd, t):
	"""app.js monMua: chữ của một thẻ bánh mùa vụ."""
	sizes = g.get("sizes") or []
	ma = sizes[0].get("ma") if sizes else ""
	chips = []
	for z in sizes:
		if len(sizes) > 1 and z.get("nhan"):
			chu = z["nhan"] + " · " + _tinh_size(g, z, t) if z.get("het") else z["nhan"]
		else:
			chu = _tinh_size(g, z, t)
		chips.append({"has": not z.get("het"), "chu": chu})
	return {"khoa": g.get("khoa") or "", "ten": _t_mon(nd, ma, "ten", g.get("ten")), "anh": g.get("anh") or "", "het": bool(g.get("het")),
		"mo_ta": "" if g.get("gop") else _t_mon(nd, ma, "mo_ta", g.get("ruot")), "tu": len(sizes) > 1,
		"gia": tien_vn(g.get("gia_tu") or 0), "chips": chips, "nhanh": len(sizes) == 1 and not g.get("loai") and not g.get("het")}


def _than_mua(d, nd, t, bay, the_ten="h1"):
	"""Phần màn In season (mau.js <main id="season">): tên mùa, hạn đặt, lịch nhận, các thẻ bánh.
	the_ten: thẻ của tên mùa; trang chi tiết một bánh dùng "div" vì H1 của trang đó là tên bánh."""
	ra = ['<main id="season"><div class="noi-dung-theo-tab" data-vgb-vi-tri="season">%s</div><section class="wrap"><div class="mua-hd">' % _khoi_vi_tri(nd, "season", bay),
		'<div class="meta"><span class="num" id="muaSo"><span>%s</span></span></div>' % e(t("dat_banh_323acda9d", "00 / Đặt bánh của mùa")),
		'<%s class="h1" id="muaTen">%s</%s>' % (the_ten, e(d.get("ten_mua") or t("dat_banh_d7e8f3298", "Hàng theo mùa")), the_ten),
		'<div class="mua-han" id="muaHan">%s</div>' % e(han_mua(d, bay, t))]
	luat = luat_tab_mua(d, t)
	if luat:
		ra.append('<div class="mua-luat" id="muaLuat">%s</div>' % e(luat))
	ra.append('</div><div class="grid" id="muaLuoi">')
	for i, g in enumerate(nhom_mua(d)):
		x = the_mua(g, nd, t)
		ra.append('<div class="card-o"><a class="card mua%s" data-nhom="%s" href="/in-season/%s">' % (
			" het" if x["het"] else "", e(x["khoa"]), e(quote(str(x["khoa"]), safe=""))))
		anh = '<img%s src="%s" alt="%s">' % ("" if i < SO_ANH_TAI_NGAY else ' loading="lazy"', e(x["anh"]), e(x["ten"])) if x["anh"] else ""
		ra.append('<div class="ph"><i class="tagline">%s</i>%s</div>' % (e(t("nhan_seasonal", "Seasonal")), anh))
		ra.append('<div class="c-body"><div class="c-name">%s</div>' % e(x["ten"]))
		ra.append('<div class="c-price">%s<b>%s</b></div>' % ('<span class="c-tu">%s</span>' % e(t("mv_gia_tu", "từ")) if x["tu"] else "", e(x["gia"])))
		if x["mo_ta"]:
			ra.append('<div class="ruot">%s %s</div>' % (e(t("dat_banh_afcf62369", "Gồm")), e(x["mo_ta"])))
		ra.append('<div class="c-sizes">%s</div>' % "".join('<i class="sz%s">%s</i>' % (" has" if c["has"] else "", e(c["chu"])) for c in x["chips"]))
		ra.append('<div class="c-go">%s</div></div></a>' % e(t("dat_banh_00b018c50", "Xem chi tiết →")))
		if x["nhanh"]:
			ra.append('<button class="c-them" type="button" aria-label="%s">%s</button>' % (e(t("them_nhanh_mon", "Thêm nhanh {ten} vào giỏ", {"ten": x["ten"]})), CONG))
		ra.append('</div>')
	ra.append('</div></section></main>')
	return "".join(ra)


def _ma_mua(d):
	return [z.get("ma") for g in nhom_mua(d) for z in (g.get("sizes") or [])]


def html_mua(d, nd=None, bay=None):
	"""THUẦN: HTML in sẵn của màn In season. d là kết quả mua_vu.hang_theo_mua(), nd là nội
	dung đã xuất bản (noi_dung_web.cong_khai()), bay là giờ hiện tại của tiệm. Không có mùa
	đang chạy thì trả chuỗi rỗng (trang chạy như cũ)."""
	d = d or {}
	if not d.get("co") or not nhom_mua(d):
		return ""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	than = khung_dau(nd, t, bay, "/in-season") + _than_mua(d, nd, t, bay)
	return than + the_moi(dict(_moi_nd(nd, t, _ma_mua(d), _khoi_cua_man(nd, "season")), mua=d))


def html_mua_chi_tiet(d, nd, khoa, bay=None, duong_mon=""):
	"""THUẦN: /in-season/<bánh>: màn In season và bảng chi tiết bánh đang mở (mau.js #sheetMua):
	ảnh, tên, mô tả, nguyên liệu, dị ứng, bảo quản, các size và giá, lịch nhận. Tên bánh là link
	sang trang /mon của bánh (duong_mon). Không tìm ra bánh thì trả rỗng."""
	d = d or {}
	nhom = nhom_mua(d)
	g = next((x for x in nhom if str(x.get("khoa")) == str(khoa)), None) or next(
		(x for x in nhom if any(str(z.get("ma")) == str(khoa) for z in x.get("sizes") or [])), None)
	if not d.get("co") or not g or not g.get("sizes"):
		return ""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	sizes = g["sizes"]
	z = next((x for x in sizes if str(x.get("ma")) == str(khoa)), None) or sizes[0]
	ten = _t_mon(nd, sizes[0].get("ma"), "ten", g.get("ten"))
	anh = ((g.get("anhs") or [None])[0]) or z.get("anh") or g.get("anh") or ""
	tinh = t("dat_banh_7fbd55eb5", "Hết hàng mùa này") if z.get("het") else (d.get("ten_mua") or t("dat_banh_d7e8f3298", "Hàng theo mùa")) + " · " + _tinh_size(g, z, t)
	tang = [str(x) for x in g.get("tang") or [] if str(x).strip()]
	# H1 của trang này là tên bánh (bảng chi tiết che kín màn In season phía sau). Vue vẽ tên bánh bằng
	# thẻ h2 nên kiểu chữ chép nguyên từ ba luật đang áp cho thẻ đó: nen.css ".s-head h2", thao-tac.css
	# "html body .sheet .s-head h2" (cỡ chữ, giãn dòng) và banh.css ".sheet.mua .s-head h2" (màu);
	# ca thu_in_san_715 so từng luật, ca DOM F68 so vị trí và cỡ của #sm-name trước, sau khi Vue dựng.
	kieu_ten = ("margin:0;font-family:'Vagabond Sans',var(--sans);font-size:clamp(34px,4vw,54px);line-height:1.15;letter-spacing:.02em;"
		"text-transform:uppercase;font-weight:400;color:var(--amber)")
	ra = [khung_dau(nd, t, bay, "/in-season"), _than_mua(d, nd, t, bay, "div"),
		'<section class="sheet mua open" id="sheetMua" role="dialog" aria-modal="true" aria-labelledby="sm-name"><div class="wrap"><div class="hero-img">',
		'<a class="close" href="/in-season" aria-label="%s"><svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg></a>' % e(t("dong_chi_tiet_banh", "Đóng chi tiết bánh")),
		'<img id="sm-img" src="%s" alt="%s"></div></div><div class="wrap">' % (e(anh or ANH_NEN), e(ten)),
		'<div class="s-head"><h1 id="sm-name" style="%s">%s</h1><div id="sm-avail"><div class="avail">%s</div></div></div>' % (kieu_ten, 
			'<a href="%s" style="color:inherit;text-decoration:none">%s</a>' % (e(duong_mon), e(ten)) if duong_mon else e(ten), e(tinh))]
	if g.get("mo_ta") or tang or g.get("di_ung") or g.get("bao_quan"):
		ra.append('<details class="tuy-chon" id="sm-thong-tin" open><summary><span>%s</span><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></summary>'
			% e(t("chi_tiet_huong_vi", "Mô tả và hương vị")))
		if g.get("mo_ta"):
			ra.append('<div class="desc" id="sm-desc">%s</div>' % e(g["mo_ta"]))
		if tang:
			tieu = ("%s <em>%s</em>" % (e(t("dat_banh_f84afdac6", "Tầng hương")), e(t("dat_banh_17a765496", "lớp vị")))) if g.get("loai") == "buche" else (
				"%s <em>%s</em>" % (e(t("mv_nguyen_lieu", "Nguyên liệu")), e(t("mv_nguyen_lieu_chinh", "chính"))))
			ra.append('<div id="sm-layers"><h3 class="h-sec">%s</h3><div class="layers">%s</div></div>' % (tieu,
				"".join('<div class="layer"><span class="i">%02d</span><div><b>%s</b></div></div>' % (i + 1, e(x)) for i, x in enumerate(tang))))
		if g.get("di_ung"):
			ra.append('<div class="them-tt" id="sm-di-ung"><h3 class="h-sec">%s</h3><p>%s</p></div>' % (e(t("ct675_di_ung", "Thành phần dễ gây dị ứng")), e(g["di_ung"])))
		if g.get("bao_quan"):
			ra.append('<div class="them-tt" id="sm-bao-quan"><h3 class="h-sec">%s</h3><p>%s</p></div>' % (e(t("ct675_bao_quan", "Bảo quản và sử dụng")), e(g["bao_quan"])))
		ra.append('</details>')
	if len(sizes) > 1:
		ra.append('<div class="sec"><span class="n">01</span><h3><span>%s</span></h3><i class="rule"></i></div><div class="sizes" id="sm-sizes">' % e(t("mv_chon_size", "Chọn size bánh")))
		for s in sizes:
			kp, kt = _t_mon(nd, s.get("ma"), "khau_phan", ""), _t_mon(nd, s.get("ma"), "kich_thuoc", "")
			ra.append('<button class="size%s" type="button"%s data-ma="%s"><b>%s</b><span>%s%s</span>%s<em>%s</em></button>' % (
				" on" if s is z else "", " disabled" if s.get("het") else "", e(s.get("ma")), e(tien_vn(s.get("gia") or 0)),
				e(s.get("nhan") or t("dat_banh_8a6c6356d", "1 cỡ")), e(" · " + kp if kp else ""),
				'<span class="size-kt">%s</span>' % e(kt) if kt else "", e(_tinh_size(g, s, t))))
		ra.append('</div>')
	else:
		ra.append('<div class="sec"><span class="n">01</span><h3><span>%s</span></h3><i class="rule"></i></div>' % e(t("dat_banh_71efef066", "Giá")))
		ra.append('<div id="sm-gia" style="font-size:22px;margin-top:14px"><b style="font-weight:400">%s</b></div>' % e(tien_vn(z.get("gia") or 0)))
		kt, kp = _t_mon(nd, z.get("ma"), "kich_thuoc", ""), _t_mon(nd, z.get("ma"), "khau_phan", "")
		if kt or kp:
			ra.append('<div class="size-hop" id="sm-size"><span class="size-hop-nhan">%s</span>%s%s</div>' % (e(t("kt703_size", "Size bánh")),
				"<b>%s</b>" % e(kt) if kt else "", "<span>%s</span>" % e(kp) if kp else ""))
	ra.append('<div class="fine"><span>%s</span></div>' % e(t("dat_banh_c02f89b47", "Giá đã gồm thuế GTGT. Chưa gồm phí vận chuyển nếu có.")))
	luat = chu_luat_loai(d, g.get("loai"), t)
	if luat:
		ra.append('<div class="fine mua-luat-ct" id="sm-luat"><span>%s %s.</span></div>' % (e(t("mv_luat_tieu", "Lịch nhận bánh:")), e(luat)))
	ra.append('</div></section>')
	return "".join(ra) + the_moi(dict(_moi_nd(nd, t, _ma_mua(d), _khoi_cua_man(nd, "season")), mua=d))


# ---------------------------------------------------------------- Có sẵn hôm nay, Đặt bánh trước
def tron_mon(cakes, nhom):
	"""thuan.js tronMon: gom danh sách "có thể bán" của máy chủ vào danh mục của trang."""
	for g in nhom or []:
		gs = g.get("sizes") or []
		if not gs:
			continue
		ten = vgb_chuan(g.get("ten"))
		c = next((x for x in cakes if vgb_chuan(x["k"]) == ten), None) or next(
			(x for x in cakes if any(s["id"] == y.get("ma") for s in x["sizes"] for y in gs)), None)
		if c is None:
			c = {"k": g.get("ten"), "img": g.get("anh") or "", "sizes": []}
			cakes.append(c)
		for y in gs:
			s = next((x for x in c["sizes"] if x["cm"] == y.get("cm")), None)
			gia = y.get("gia")
			if s:
				s["id"] = y.get("ma")
				if isinstance(gia, (int, float)) and not isinstance(gia, bool) and gia == gia and gia >= 0:
					s["p"] = gia
			else:
				c["sizes"].append({"cm": y.get("cm"), "p": gia or 0, "id": y.get("ma")})
		c["sizes"].sort(key=lambda x: x["cm"] or 0)
		if g.get("anh"):
			c["img"] = g["anh"]


def danh_muc(ton):
	"""kho-banh.js napTon: từ kết quả kiem_banh.co_the_ban_hom_nay() dựng danh mục và các bảng số
	(có sẵn hôm nay, đặt trước, mẻ refill, số ngày mai, số ngày kia và ngày thứ ba, món của đợt)."""
	m = ton or {}
	cakes = [{"k": c["k"], "img": c.get("img") or "", "seasonal": c.get("seasonal") or "",
		"sizes": [{"cm": cm, "p": p, "id": ma} for cm, p, ma in c["sizes"]]} for c in BANH_GOC]
	hom_nay = dict(m.get("banh") or {})
	tron_mon(cakes, m.get("nhom"))
	dt = ((m.get("dat_truoc") or {}).get("nhom")) or []
	tron_mon(cakes, dt)
	truoc, rf, mai, xa = {}, {}, {}, {}
	for g in dt:
		for y in g.get("sizes") or []:
			if (y.get("con") or 0) > 0:
				truoc[y.get("ma")] = y["con"]
				if y.get("refill"):
					rf[y.get("ma")] = y["refill"]
			if "con_mai" in y:
				mai[y.get("ma")] = y.get("con_mai") or 0
			if "con_xa" in y:
				xa[y.get("ma")] = y.get("con_xa") or 0
	db = m.get("dac_biet") or []
	da_co = set(id(c) for c in cakes)
	tron_mon(cakes, db)
	dbt = set(y.get("ma") for g in db for y in g.get("sizes") or [])
	for c in cakes:
		if id(c) not in da_co and any(z["id"] in dbt for z in c["sizes"]):
			c["chi_dot"] = 1
	chi_hien = bool(m.get("chi_hien"))
	if chi_hien:
		duoc = set(y.get("ma") for g in list(m.get("nhom") or []) + list(dt) + list(db) for y in g.get("sizes") or [])
		cakes = [c for c in cakes if any(z["id"] in duoc for z in c["sizes"])]
	return {"cakes": cakes, "hom_nay": hom_nay, "truoc": truoc, "rf": rf, "mai": mai, "xa": xa, "dbt": dbt, "chi_hien": chi_hien,
		"co_truoc": chi_hien or bool(truoc)}


def _khung_ok(lech, khung, gio_nay):
	"""thuan.js lichConHopLe: khung giờ còn nhận cho ngày cách hôm nay `lech` ngày."""
	toi_thieu = gio_nay + GIO_CHUAN_BI if lech == 0 else (NGAY_MAI_TU if lech == 1 else 0)
	return lech >= 0 and khung["tu"] >= toi_thieu


def _khung_dau_tien(lech, gio_nay):
	return next((k for k in KHUNG if _khung_ok(lech, k, gio_nay)), None)


def _iso_ngay_thu(bay, i):
	return (bay.date() + datetime.timedelta(days=i)).isoformat()


def _dot_refill(r, iso):
	"""kho-banh.js dotRefill: đợt của mẻ refill có khoảng ngày chứa ngày iso."""
	ds = (r.get("ds") if isinstance(r, dict) and r.get("ds") else [r]) if r else []
	return next((k for k in ds if str(k.get("tu") or "") <= iso <= str(k.get("den") or "")), None)


def lich_dat_truoc(dm, bay):
	"""Lịch của màn Đặt bánh trước khi giỏ đang trống (kho-banh.js ngayRailDatTruoc, theoNgayMai,
	fixSlot): các ngày có trên lịch, ngày đang chọn, khung giờ đang chọn."""
	def cua_tab(i):
		if i == 1:
			return True
		if i < 1:
			return False
		if i <= SO_NGAY_DAT_TRUOC and any((n or 0) > 0 for n in dm["xa"].values()):
			return True
		iso = _iso_ngay_thu(bay, i)
		return any(_dot_refill(r, iso) for r in dm["rf"].values())
	ngay = [i for i in range(SO_NGAY_RAIL) if cua_tab(i)]
	chon = LECH_MAC_DINH
	if chon > 1 and not cua_tab(chon):
		chon = next((i for i in ngay if i > 0), chon)
	khung = next((i for i, k in enumerate(KHUNG) if k["tu"] >= 13), 0)
	if not _khung_ok(chon, KHUNG[khung], bay.hour):
		f = _khung_dau_tien(chon, bay.hour)
		khung = KHUNG.index(f) if f else len(KHUNG) - 1
	return {"ngay": ngay, "chon": chon, "khung": khung}


def _so_dat_truoc(dm, ma, chon, bay):
	"""kho-banh.js soDatTruoc: số bánh đặt trước còn nhận của một mã cho đúng ngày đang chọn."""
	if ma in dm["dbt"] or not dm["co_truoc"]:
		return None
	r = dm["rf"].get(ma)
	if r:
		k = _dot_refill(r, _iso_ngay_thu(bay, chon))
		if k:
			return k.get("con") or 0
		if r.get("chi_refill"):
			return r.get("con") or 0
	if 1 <= chon <= SO_NGAY_DAT_TRUOC and (ma in dm["mai"] or ma in dm["xa"]):
		return (dm["mai"].get(ma) if chon == 1 else dm["xa"].get(ma)) or 0
	return dm["truoc"].get(ma) or 0


def the_banh(c, hom_nay, dm, nd, t, chon=LECH_MAC_DINH, bay=None):
	"""kho-banh.js theBanh: chữ của một thẻ bánh ở màn Có sẵn hôm nay hoặc Đặt bánh trước."""
	banh = t("dat_banh_3556aabb5", "bánh")
	mot_co = t("dat_banh_8a6c6356d", "1 cỡ")
	avail = [s for s in c["sizes"] if (dm["hom_nay"].get(s["id"]) or 0) > 0]
	truoc = [s for s in c["sizes"] if (dm["truoc"].get(s["id"]) or 0) > 0] if dm["co_truoc"] else c["sizes"]
	if hom_nay:
		chips = [{"chu": ("%scm" % s["cm"] if s["cm"] else mot_co) + " · " + nhan_ton(dm["hom_nay"].get(s["id"]), banh, t), "co": True} for s in avail]
		gia_ds = [s["p"] for s in avail] or [0]
		gia = (t("dat_banh_c826c3782", "từ") + " " if min(gia_ds) != max(gia_ds) else "") + tien_vn(min(gia_ds))
	else:
		chips = []
		for s in truoc:
			n = _so_dat_truoc(dm, s["id"], chon, bay) if dm["co_truoc"] else None
			het = n is not None and n <= 0
			if n is None:
				nh = ""
			elif het:
				iso = _iso_ngay_thu(bay, chon)
				nh = t("dat_truoc_het_ngay", "hết ngày {ngay}", {"ngay": iso[8:10] + "/" + iso[5:7]})
			else:
				nh = nhan_ton(n, banh, t)
			chips.append({"chu": ("%scm" % s["cm"] if s["cm"] else mot_co) + (" · " + nh if nh else ""), "co": dm["co_truoc"] and not het})
		gia = t("dat_banh_c826c3782", "từ") + " " + tien_vn(min(s["p"] for s in (truoc or c["sizes"])))
	ma = c["sizes"][0]["id"]
	return {"ten": _t_mon(nd, ma, "ten", c["k"]), "nhan_mua": _t_mon(nd, ma, "theo_mua", c.get("seasonal")), "gia": gia, "chips": chips,
		"vi": la_chu_viet(c["k"]), "anh": c.get("img") or ANH_NEN, "duong": "/banh/" + slug(c["k"])}


def _the_banh_html(ds, t):
	ra = []
	for i, x in enumerate(ds):
		ra.append('<div class="card-o"><a class="card" href="%s"><div class="ph">%s<img%s src="%s" alt="%s"></div>' % (
			e(x["duong"]), '<i class="tagline">%s</i>' % e(x["nhan_mua"]) if x["nhan_mua"] else "",
			"" if i < SO_ANH_TAI_NGAY else ' loading="lazy"', e(x["anh"]), e(x["ten"])))
		ra.append('<div class="c-body"><div class="c-name%s">%s</div><div class="c-price"><b>%s</b></div>' % (" vi" if x["vi"] else "", e(x["ten"]), e(x["gia"])))
		ra.append('<div class="c-sizes">%s</div>' % "".join('<i class="sz%s">%s</i>' % (" has" if z["co"] else "", e(z["chu"])) for z in x["chips"]))
		ra.append('<div class="c-go">%s</div></div></a>' % e(t("dat_banh_00b018c50", "Xem chi tiết →")))
		ra.append('<button class="c-them" type="button" aria-label="%s">%s</button></div>' % (e(t("them_nhanh_mon", "Thêm nhanh {ten} vào giỏ", {"ten": x["ten"]})), CONG))
	return "".join(ra)


def _ma_cua(cakes):
	return [s["id"] for c in cakes for s in c["sizes"]]


def html_hom_nay(ton, nd=None, bay=None, gio_ton=""):
	"""THUẦN: màn Có sẵn hôm nay (trang chủ, /banh): dòng trạng thái và các bánh có sẵn (tên, giá,
	ảnh, cỡ còn, link). ton là kết quả kiem_banh.co_the_ban_hom_nay()."""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	dm = danh_muc(ton)
	gio_ton = gio_ton or bay.strftime("%H:%M")
	cakes = [c for c in dm["cakes"] if any((dm["hom_nay"].get(s["id"]) or 0) > 0 for s in c["sizes"])]
	f = _khung_dau_tien(0, bay.hour)
	phan = [_cau_co_so(_nhan_cau(nd, "cau_co_san", t), {"so": "%g" % sum(dm["hom_nay"].values())}),
		_cau_co_so(_nhan_cau(nd, "cau_nhan_tu", t), {"khung": f["t"]}) if f else _cau_co_so(_nhan_cau(nd, "cau_het_khung", t), {})]
	ghi_chu = _cau_co_so(_nhan_cau(nd, "cau_chuan_bi", t), {"gio": GIO_CHUAN_BI, "khung": f["t"]}) if f else _cau_co_so(_nhan_cau(nd, "cau_chuan_bi_het", t), {})
	the = [the_banh(c, True, dm, nd, t) for c in cakes]
	ra = [khung_dau(nd, t, bay, "/"),
		'<main id="today"><div class="noi-dung-theo-tab" data-vgb-vi-tri="today">%s</div><section class="wrap hero">' % _khoi_vi_tri(nd, "today", bay),
		'<div class="meta"><span class="num"><span>%s</span></span><span id="dateline"></span></div>' % e(t("dat_banh_9360a53fc", "01 / Có sẵn")),
		'<h1 class="h1">%s<em id="bigDate"></em></h1>' % _tieu_de_muc(nd, "today", ["Bánh", "hôm nay"]),
		'<p class="dong-tt" id="dongTrangThai">%s<span class="live"><i class="dot"></i><span id="synced">%s %s</span></span></p></section><div class="wrap">' % (
			"".join(p + " · " for p in phan), e(t("dat_banh_9c4a42cb2", "cập nhật")), e(gio_ton)),
		'<div class="note" id="prepNote">%s</div>' % ghi_chu,
		'<div class="grid" id="grid-today"%s>%s</div>' % ("" if the else ' style="display:none"', _the_banh_html(the, t)),
		'<div class="empty" id="empty-today" style="display:%s"><div class="big">%s</div><p>%s</p><a class="btn" href="/dat-truoc">%s</a></div></div></main>' % (
			"none" if the else "block", e(t("dat_banh_b69d165f8", "Hôm nay đã hết bánh")),
			e(t("dat_banh_2da45f7bd", "Bánh ra lò mỗi sáng và thường hết trong ngày.")), e(t("dat_banh_5e7da44cb", "Đặt bánh ổ trước")))]
	moi = dict(_moi_nd(nd, t, _ma_cua(dm["cakes"]), _khoi_cua_man(nd, "today")), ton=ton, gio_ton=gio_ton)
	return "".join(ra) + the_moi(moi)


def html_dat_truoc(ton, nd=None, bay=None, gio_ton=""):
	"""THUẦN: màn Đặt bánh trước: ngày và khung giờ nhận, thời gian cần đặt trước, các bánh nhận
	đặt (tên, giá từ, các cỡ còn nhận, link)."""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	dm = danh_muc(ton)
	gio_ton = gio_ton or bay.strftime("%H:%M")
	lich = lich_dat_truoc(dm, bay)
	chon = lich["chon"]
	cakes = [c for c in dm["cakes"] if any((dm["truoc"].get(s["id"]) or 0) > 0 for s in c["sizes"])] if dm["co_truoc"] else [c for c in dm["cakes"] if not c.get("chi_dot")]
	the = [the_banh(c, False, dm, nd, t, chon, bay) for c in cakes]

	def muc(chu_khoa, chu_md, ten_khoa, ten_md):
		return '<div class="sec"><span class="n"><span>%s</span></span><h3><span>%s</span></h3><i class="rule"></i></div>' % (e(t(chu_khoa, chu_md)), e(t(ten_khoa, ten_md)))
	ngay = []
	for i in lich["ngay"]:
		d = bay.date() + datetime.timedelta(days=i)
		ten = t("dat_banh_0048b6a40", "Hôm nay") if i == 0 else (t("dat_banh_b2d702504", "Ngày mai") if i == 1 else THU[d.weekday()])
		ngay.append('<button class="day%s%s" type="button"><span>%s</span><b>%s</b></button>' % (" on" if i == chon else "", " best" if i >= 2 else "", e(ten), dmy(d)))
	khung = []
	for i, k in enumerate(KHUNG):
		tat = not _khung_ok(chon, k, bay.hour)
		khung.append('<button class="slot%s%s" type="button"%s>%s</button>' % (" on" if i == lich["khung"] and not tat else "", " off" if tat else "",
			' disabled aria-disabled="true"' if tat else "", e(k["t"])))
	d = bay.date() + datetime.timedelta(days=chon)
	ghi = "%s <b>%s %s</b>, khung <b>%s</b>." % (e(t("dat_banh_c3baf86a6", "Nhận bánh")), THU[d.weekday()], dmy(d), e(t("chon_lai_gio", "Vui lòng chọn khung giờ còn nhận")))
	if chon == 0:
		ghi += " %s <b>%s</b>." % (e(t("dat_banh_342df54b8", "Đơn trong ngày cần trước")), e(t("dat_banh_ebdea35ca", "{gia_tri_a} tiếng", {"gia_tri_a": GIO_CHUAN_BI})))
	elif chon == 1:
		ghi += " %s <b>%s</b>%s" % (e(t("dat_banh_473907822", "Đơn cho ngày mai chỉ nhận")), e(t("dat_banh_5d91a62f2", "từ {gia_tri_a}h trở đi", {"gia_tri_a": NGAY_MAI_TU})),
			e(t("dat_banh_5551ce67c", ", vì bếp cần thời gian chuẩn bị nguyên liệu.")))
	elif chon <= SO_NGAY_DAT_TRUOC:
		ghi += " %s <b>%s</b>%s" % (e(t("dat_banh_62b9a66ce", "Đặt trước từ 2 ngày là")), e(t("dat_banh_dcc009366", "tốt nhất")),
			e(t("dat_banh_223f30099", ", bếp chủ động được nguyên liệu và quý khách chọn được mọi khung giờ.")))
	else:
		ghi += " " + e(t("dat_truoc_ngay_me", "Ngày này dành cho bánh làm theo mẻ hoặc món cuối tuần trong giỏ."))
	rong = '<div style="grid-column:1/-1;padding:28px 8px;text-align:center;color:#8a8f98">%s</div>' % e(
		t("dat_banh_685100bce", "Danh mục đặt trước đang được bếp cập nhật, quý khách quay lại sau chút xíu"))
	ra = [khung_dau(nd, t, bay, "/dat-truoc"),
		'<main id="order"><div class="noi-dung-theo-tab" data-vgb-vi-tri="order">%s</div><section class="wrap hero">' % _khoi_vi_tri(nd, "order", bay),
		'<div class="meta"><span class="num"><span>%s</span></span><span><span>%s</span></span></div>' % (e(t("dat_banh_d0d81dd57", "02 / Đặt trước")), e(t("dat_banh_0dc2a0248", "Bếp làm theo đơn"))),
		'<h1 class="h1">%s</h1></section><div class="wrap">' % _tieu_de_muc(nd, "order", ["Đặt", "bánh trước"]),
		muc("dat_banh_6dcd4ce23", "A", "dat_banh_41d54a1aa", "Ngày nhận bánh"), '<div class="rail" id="rail">%s</div>' % "".join(ngay),
		'<div class="note hom-nay-goi"><a href="/">%s →</a></div>' % e(t("can_banh_hom_nay", "Cần bánh hôm nay? Xem mục Bánh ổ hôm nay")),
		muc("dat_banh_ae4f281df", "B", "dat_banh_722864cac", "Khung giờ nhận"), '<div class="rail" id="slots">%s</div>' % "".join(khung),
		'<div class="note" id="orderNote">%s</div>' % ghi,
		muc("dat_banh_32096c2e0", "C", "dat_banh_29bae8a2d", "Bánh ổ sinh nhật"),
		'<div class="grid" id="grid-cake">%s</div></div></main>' % (_the_banh_html(the, t) or rong)]
	moi = dict(_moi_nd(nd, t, _ma_cua(dm["cakes"]), _khoi_cua_man(nd, "order")), ton=ton, gio_ton=gio_ton)
	return "".join(ra) + the_moi(moi)


# ---------------------------------------------------------------- Ưu đãi, Tuyển dụng
def khach_thay(k, hom_nay):
	"""noi-dung.js khachThay cho thẻ ưu đãi, tuyển dụng: đang hiện và chưa quá ngày kết thúc."""
	return bool(k.get("hien")) and (not k.get("ket_thuc") or str(k["ket_thuc"]) >= hom_nay)


def _ngay_con(kt, hom_nay):
	try:
		return (datetime.date.fromisoformat(str(kt or "")[:10]) - datetime.date.fromisoformat(str(hom_nay)[:10])).days
	except ValueError:
		return None


def thoi_gian_uu_dai(k, t):
	bd, kt = k.get("bat_dau"), k.get("ket_thuc")
	if bd and kt:
		return ngay_vn(bd) if bd == kt else ngay_vn(bd) + " - " + ngay_vn(kt)
	if kt:
		return t("ud_den", "Đến") + " " + ngay_vn(kt)
	if bd:
		return t("ud_tu", "Từ") + " " + ngay_vn(bd)
	return t("ud_dang_dien_ra", "Đang diễn ra")


def han_uu_dai(k, hom_nay, t):
	if k.get("bat_dau") and str(k["bat_dau"]) > hom_nay:
		return t("sap_dien_ra", "Sắp diễn ra")
	con = _ngay_con(k.get("ket_thuc"), hom_nay)
	if con == 0:
		return t("ud_ngay_cuoi", "Ngày cuối")
	if con is not None and 0 < con <= 7:
		return t("ud_con_ngay", "Còn {so} ngày", {"so": con})
	return ""


def _the_uu_dai(k, hom_nay, t):
	"""noi-dung.js TheUuDai."""
	anh = k.get("anh") if an_toan(k.get("anh")) else ""
	ds = cac_dong(k.get("dieu_kien"))
	muc = (ds[0] if ds else "") if k.get("nguon") == "erp" else ""
	nhom = k.get("nhan") or k.get("nhom")
	han = han_uu_dai(k, hom_nay, t)
	nen = (str(muc or "").split(",")[0].strip() or k.get("nhan") or k.get("nhom") or t("ud_o_uu_dai", "Ưu đãi"))
	duoi = muc or ((t("ma_uu_dai", "Mã ưu đãi") + " " + str(k["ma_uu_dai"])) if k.get("ma_uu_dai") else t("xem_chi_tiet_muc", "Xem chi tiết"))
	return ('<a class="td-the ud-the" href="/uu-dai/%s" data-khoi="%s" data-ud="%s"><div class="td-anh ud-anh%s">%s%s%s</div>'
		'<div class="td-nd"><h2>%s</h2><p class="td-meta">%s</p><div class="td-duoi"><span class="td-luong ud-muc">%s</span><span class="td-mui" aria-hidden="true">→</span></div></div></a>') % (
		e(quote(str(k.get("id") or ""), safe="")), e(k.get("id")), e(k.get("id")), "" if anh else " ud-nen",
		'<img src="%s" alt="%s" loading="lazy">' % (e(anh), e(k.get("mo_ta_anh") or "")) if anh else '<span class="ud-nen-chu" aria-hidden="true">%s</span>' % e(nen),
		'<span class="td-bp">%s</span>' % e(nhom) if nhom else "", '<span class="td-gap">%s</span>' % e(han) if han else "",
		e(k.get("tieu_de")), e(thoi_gian_uu_dai(k, t)), e(duoi))


def _the_tuyen(k, t):
	"""noi-dung.js TheTuyen: thẻ một vị trí đang tuyển (lấy từ phiếu Vị trí trên app)."""
	anh = k.get("anh_the") if an_toan(k.get("anh_the")) else (k.get("anh") if an_toan(k.get("anh")) else "")
	return ('<a class="td-the" href="/tuyen-dung/%s" data-khoi="%s" data-vt="%s"><div class="td-anh">%s%s%s</div>'
		'<div class="td-nd"><h2>%s</h2><p class="td-meta">%s</p><div class="td-duoi"><span class="td-luong">%s</span><span class="td-mui" aria-hidden="true">→</span></div></div></a>') % (
		e(quote(str(k.get("ma") or ""), safe="")), e(k.get("id")), e(k.get("ma")),
		'<img src="%s" alt="" loading="lazy">' % e(anh) if anh else "", '<span class="td-bp">%s</span>' % e(k["nhom"]) if k.get("nhom") else "",
		'<span class="td-gap">%s</span>' % e(t("td_gap", "Tuyển gấp")) if k.get("tuyen_gap") else "",
		e(k.get("tieu_de")), e(" · ".join(x for x in (k.get("noi_lam"), k.get("hinh_thuc")) if x)), e(k.get("luong_gon") or t("td_thoa_thuan_gon", "Lương thoả thuận")))


def _the_muc_tuyen(k, nd, hom_nay, t):
	"""noi-dung.js TheMuc cho thẻ tuyển dụng Marketing soạn tay (không có mã vị trí)."""
	nhan = " · ".join(x for x in (k.get("nhan") or k.get("nhom"), t("sap_dien_ra", "Sắp diễn ra") if str(k.get("bat_dau") or "") > hom_nay else "") if x)
	ra = ['<p class="cm-nhan">%s</p><h2>%s</h2>' % (e(nhan), e(k.get("tieu_de")))]
	if k.get("bat_dau") or k.get("ket_thuc"):
		ngay = []
		for x in (k.get("bat_dau"), k.get("ket_thuc")):
			if x and x not in ngay:
				ngay.append(x)
		ra.append('<p class="cm-ngay">%s</p>' % e(" - ".join(ngay_vn(x) for x in ngay)))
	chu = str(k.get("noi_dung") or "")
	dai = len(chu) > GAP_TU
	ra.append('<div class="cm-gap-khung"><p class="cm-doan%s">%s</p>%s</div>' % (" cm-gap" if dai else "", e(chu),
		'<button class="cm-doc-tiep" type="button" aria-expanded="false">%s</button>' % e(t("cm_doc_tiep", "Đọc tiếp")) if dai else ""))
	ds = cac_dong(k.get("yeu_cau"))
	if ds:
		ra.append('<p class="cm-nhan">%s</p><ul class="cm-ds">%s</ul>' % (e(t("cm_yeu_cau", "Yêu cầu và quyền lợi")), "".join("<li>%s</li>" % e(x) for x in ds)))
	if not k.get("ket_thuc"):
		ra.append('<p class="cm-ngay">%s</p>' % e(t("chua_han", "Đến khi đủ người")))
	ra.append('<p class="cm-thong-tin">%s</p>' % e(" · ".join(x for x in (k.get("noi_lam"), k.get("hinh_thuc")) if x)))
	duong = k.get("lien_ket") if an_toan(k.get("lien_ket")) else ""
	email = k.get("email") or (((nd or {}).get("thong_tin") or {}).get("lien_he") or {}).get("email") or ""
	if not duong and re.match(r"^[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
		duong = "mailto:" + email + "?subject=" + quote("Ứng tuyển - " + str(k.get("tieu_de") or ""), safe="-_.!~*'()")
	if duong:
		ra.append('<a class="cm-nut" href="%s">%s</a>' % (e(duong), e(k.get("nut") or t("ung_tuyen", "Ứng tuyển vị trí này"))))
	anh = '<img class="cm-anh" src="%s" alt="%s" loading="lazy">' % (e(k["anh"]), e(k.get("mo_ta_anh") or "")) if k.get("anh") and an_toan(k.get("anh")) else ""
	return '<article class="cm-the cm-tuyen_dung" data-khoi="%s">%s<div class="cm-noi-dung">%s</div></article>' % (e(k.get("id")), anh, "".join(ra))


def html_chuyen_muc(loai, nd=None, bay=None):
	"""THUẦN: màn Ưu đãi (/uu-dai) hoặc Tuyển dụng (/tuyen-dung): các thẻ đang hiện, lấy từ nội
	dung đã xuất bản (ưu đãi và vị trí tuyển do ERP đổ vào, noi-dung.js ChuyenMuc)."""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	hn = bay.strftime("%Y-%m-%d")
	ds = [k for k in (nd or {}).get("khoi") or [] if k.get("loai") == loai and khach_thay(k, hn)]
	nhom = []
	for k in ds:
		if k.get("nhom") and k["nhom"] not in nhom:
			nhom.append(k["nhom"])
	goi_y = t("tim_muc", "Tìm theo tên, nhóm hoặc nơi làm")
	if loai == "uu_dai":
		the = [_the_uu_dai(k, hn, t) for k in ds]
	else:
		the = [_the_tuyen(k, t) if k.get("ma") else _the_muc_tuyen(k, nd, hn, t) for k in ds]
	ra = [khung_dau(nd, t, bay, "/" + loai.replace("_", "-")),
		'<section class="wrap" id="%s"><header class="sec-head"><h1 class="h1">%s</h1></header><div id="noi-%s">' % (loai,
			e(t("tab_uu_dai", "Ưu đãi") if loai == "uu_dai" else t("tab_tuyen_dung", "Tuyển dụng")), loai),
		'<div class="cm-loc">%s</div>' % ('<input type="search" placeholder="%s" aria-label="%s" value="">' % (e(goi_y), e(goi_y)) if len(ds) > 3 else ""),
		'<div class="cm-chips">%s</div>' % "".join('<button aria-pressed="%s" type="button">%s</button>' % ("true" if not n else "false", e(n or t("tat_ca_muc", "Tất cả")))
			for n in ([""] + nhom if nhom else [])),
		'<div class="cm-danh-sach td-ds">%s</div></div></section>' % ("".join(the) or '<p class="cm-rong">%s</p>' % e(t(loai + "_rong", RONG_MUC[loai])))]
	them = {"du": 1, "thong_tin": (nd or {}).get("thong_tin") or {}}
	if loai == "tuyen_dung":
		them["tuyen_dung_chung"] = (nd or {}).get("tuyen_dung_chung") or None
	return "".join(ra) + the_moi(_moi_nd(nd, t, (), _khoi_cua_man(nd, loai, (loai,)), them))


# ---------------------------------------------------------------- Bánh sỉ
def html_banh_si(nd=None):
	"""THUẦN: trang Bánh sỉ (/banh-si), màn công khai (si/app.js veNgoai, phương án H anh Việt chọn
	06/12/2026): logo và chữ "Khách sỉ", thẻ có nút gạt "Đã có tài khoản" / "Đăng ký nhận bảng giá"
	đang mở thẻ đăng ký, bốn lý do, nút Zalo. Không có giá. Chữ lấy từ nhãn của Biên tập web."""
	t = _chu(nd)
	zalo = _zalo(nd)
	phu = t("bsi_khong_bat_buoc", "Không bắt buộc")

	def bieu_tuong(k):
		con = "".join("<%s %s></%s>" % (the, " ".join('%s="%s"' % (a, v) for a, v in thuoc.items()), the) for the, thuoc in SI_BIEU_TUONG.get(k, ()))
		return '<svg class="si-bt" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % con

	def o_khung(nhan, o, phu_chu="", zalo_anh=False):
		return '<label class="si-o2"><span class="si-o2-dau"><small>%s</small>%s</span><span class="si-o2-than">%s%s</span></label>' % (
			e(nhan), "<em>%s</em>" % e(phu_chu) if phu_chu else "",
			'<img src="%s" alt="" width="22" height="22">' % SI_ZALO_ANH if zalo_anh else "", o)

	def o_chon(ds, khoa, bt):
		return "".join('<button type="button" class="si-o-chon" aria-pressed="false" data-si-%s="%s">%s<span>%s</span></button>' % (
			khoa, k, bieu_tuong(k) if bt else "", e(t(kk, md))) for k, kk, md in ds)
	gat = "".join('<button type="button" role="tab" class="%s" aria-selected="%s" data-si-the="%s">%s</button>' % (
		"on" if k == "dk" else "", "true" if k == "dk" else "false", k, e(t(kk, md)))
		for k, kk, md in (("dn", "bsi_the_dn", "Đã có tài khoản"), ("dk", "bsi_the_dk", "Đăng ký nhận bảng giá")))
	ra = ['<div class="si"><main class="wrap si-main si-ngoai" id="siNgoai"><div class="si-dau">',
		'<a class="si-logo" href="/banh"><img src="%s" alt="%s" width="78" height="32"></a>' % (LOGO, e(t("dat_banh_913466c0d", "The Vagabond Pâtisserie"))),
		'<h1 class="si-ks">%s<span>%s</span></h1></div>' % (e(t("bsi_khach_si", "Khách sỉ")), e(t("bsi_tieu_de_phu", "Bánh cho quán cà phê, khách sạn, nhà hàng"))),
		'<section class="si-cua" id="siCua"><div class="si-gat" role="tablist">%s</div>' % gat,
		'<form class="si-dk" id="siDangKy">',
		'<div class="si-nhom"><p class="si-lbl">%s</p>' % e(t("bsi_nhom_quan", "Về quán")),
		o_khung(t("bsi_dk_ten", "Tên quán hoặc công ty"), '<input value="" name="si_dk_ten_quan" maxlength="140" autocomplete="organization" placeholder="%s">' % e(t("bsi_dk_ten_vd", "Ví dụ: Café Lá Me"))),
		'<div class="si-o-luoi" role="radiogroup" aria-label="%s">%s</div></div>' % (e(t("bsi_dk_loai", "Loại hình")), o_chon(SI_LOAI_HINH, "loai", True)),
		'<div class="si-nhom"><p class="si-lbl">%s</p>' % e(t("bsi_nhom_lien_he", "Liên hệ")),
		o_khung(t("bsi_dk_sdt", "Số Zalo"), '<input value="" name="si_dk_sdt" type="tel" inputmode="tel" autocomplete="tel" placeholder="%s">' % e(t("bsi_dk_sdt_vd", "09xx xxx xxx")), zalo_anh=True),
		'<p class="si-goi-y">%s</p>' % e(t("bsi_dk_sdt_goi_y", "Dùng số này để đăng nhập sau này, không cần mật khẩu.")),
		o_khung(t("bsi_dk_mst", "Mã số thuế"), '<input value="" name="si_dk_mst" inputmode="numeric" maxlength="16" placeholder="%s">' % e(t("bsi_dk_mst_vd", "Để xuất hoá đơn VAT")), phu),
		'</div><div class="si-nhom"><p class="si-lbl">%s</p><p class="si-goi-y">%s</p>' % (e(t("bsi_nhom_nhu_cau", "Nhu cầu")), e(t("bsi_dk_luong", "Dự kiến mỗi tuần"))),
		'<div class="si-o-luoi ba" role="radiogroup" aria-label="%s">%s</div>' % (e(t("bsi_dk_luong", "Dự kiến mỗi tuần")), o_chon(SI_LUONG, "luong", False)),
		o_khung(t("bsi_dk_ghi_chu", "Ghi chú"), '<textarea rows="2" maxlength="500" name="si_dk_ghi_chu" placeholder="%s"></textarea>' % e(t("bsi_dk_ghi_chu_vd", "Món quan tâm, giờ giao mong muốn")), phu),
		'</div><button class="si-btn" type="submit" data-si-gui-dk="1">%s</button>' % e(t("bsi_dk_gui", "Gửi đăng ký")),
		'<p class="si-note">%s</p></form></section>' % e(t("bsi_dk_note", "Sales nhắn Zalo trong một ngày làm việc, gửi bảng giá và mở tài khoản.")),
		'<section class="si-vi-sao"><p class="si-lbl">%s</p><ol class="si-ly-do">%s</ol></section>' % (e(t("bsi_vi_sao", "Vì sao chọn Vagabond")),
			"".join("<li><b>0%d</b><span>%s</span></li>" % (i + 1, e(t(k, md))) for i, (k, md) in enumerate(SI_LY_DO))),
		'<div class="si-hoi"><span>%s</span><a class="si-zalo" href="%s" target="_blank" rel="noopener noreferrer"><img src="%s" alt="" width="30" height="30"><span>%s</span></a></div></main>' % (
			e(t("bsi_hoi_them", "Cần hỏi thêm?")), e(zalo), SI_ZALO_ANH, e(t("nut_zalo", "Zalo"))),
		'<footer class="wrap si-chan"><a href="/banh">%s</a> · <a href="%s" target="_blank" rel="noopener">%s</a></footer></div>' % (e(t("bsi_ve_banh", "Về trang đặt bánh")), e(zalo), e(t("nut_zalo", "Zalo")))]
	return "".join(ra) + the_moi(_moi_nd(nd, t, (), None, {"si": 1}))


# ---------------------------------------------------------------- chọn màn theo đường dẫn
def chuan_duong(duong):
	d = "/".join(x for x in str(duong or "").split("?")[0].split("/") if x)
	return "/" if d in ("", "banh") else "/" + d


def html_trang(duong, nguon, bay=None, duong_mon=None):
	"""THUẦN: HTML in sẵn của một đường dẫn, hoặc rỗng nếu màn đó không in sẵn. nguon là ba hàm
	đọc dữ liệu {"ton", "mua", "nd"} (đúng các hàm trang đang gọi); duong_mon(khoa) trả link
	trang /mon của một bánh theo mùa."""
	d = chuan_duong(duong)
	bay = bay or datetime.datetime.now()
	if d == "/":
		return html_hom_nay(nguon["ton"](), nguon["nd"](), bay)
	if d == "/dat-truoc":
		return html_dat_truoc(nguon["ton"](), nguon["nd"](), bay)
	if d == "/in-season":
		return html_mua(nguon["mua"](), nguon["nd"](), bay)
	if d.startswith("/in-season/") and d.count("/") == 2:
		khoa = unquote(d.split("/")[2])
		return html_mua_chi_tiet(nguon["mua"](), nguon["nd"](), khoa, bay, duong_mon(khoa) if duong_mon else "")
	if d in ("/uu-dai", "/tuyen-dung"):
		return html_chuyen_muc(d[1:].replace("-", "_"), nguon["nd"](), bay)
	if d == "/banh-si":
		return html_banh_si(nguon["nd"]())
	return ""


def cong_tac_cua(duong):
	"""Tên ô công tắc ở Cài đặt Vagabond quyết việc in sẵn của một đường dẫn."""
	return "web_in_san" if chuan_duong(duong) == "/in-season" else "web_in_san_khac"


def dang_bat(duong="/in-season"):
	"""Công tắc ở Cài đặt Vagabond. Thêm ?in_san=1 hoặc ?in_san=0 vào đường dẫn để xem thử một
	chiều mà không đổi công tắc. Đọc lỗi (chưa migrate) coi như tắt."""
	try:
		import frappe

		thu = str((getattr(frappe.local, "form_dict", None) or {}).get("in_san") or "")
		if thu in ("0", "1"):
			return thu == "1"
		return bool(int(frappe.db.get_single_value("Vagabond Settings", cong_tac_cua(duong), cache=True) or 0))
	except Exception:
		return False


def _duong_mon(khoa):
	"""Link trang /mon của một bánh theo mùa (cùng phép canonical của web_vue.seo_banh)."""
	try:
		from vagabond import google_merchant as gm

		m = gm.tim_theo_duong(gm.mon_dua_google(), khoa)
		return gm.duong_cua(m, "") if m else ""
	except Exception:
		return ""


def trang(duong):
	"""HTML in sẵn của một đường dẫn, hoặc rỗng khi công tắc tắt, màn không in sẵn, hoặc đọc
	hỏng (trang chạy như cũ, không bao giờ ngã vì phần in sẵn). Nhớ 60 giây theo đường dẫn."""
	d = chuan_duong(duong)
	if not dang_bat(d):
		return ""
	import frappe

	khoa = KHOA_DEM + d
	try:
		c = frappe.cache().get_value(khoa)
		if isinstance(c, str):
			return c
	except Exception:
		pass
	try:
		from vagabond import kiem_banh, mua_vu, noi_dung_web

		ra = html_trang(d, {"ton": kiem_banh.co_the_ban_hom_nay, "mua": mua_vu.hang_theo_mua, "nd": noi_dung_web.cong_khai},
			frappe.utils.now_datetime(), _duong_mon)
	except Exception:
		frappe.log_error(title="Trang %s: không dựng được nội dung in sẵn" % d[:60], message=frappe.get_traceback())
		return ""
	try:
		frappe.cache().set_value(khoa, ra, expires_in_sec=SONG_DEM_GIAY)
	except Exception:
		pass
	return ra


def in_season():
	"""Giữ tên của v714: HTML in sẵn của màn In season."""
	return trang("/in-season")
