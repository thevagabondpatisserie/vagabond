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

from vagabond.mien_phi_km import cau_hop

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
# v728: trang riêng (không phải màn của trang đặt bánh) đứng cuối nhóm Trải nghiệm, số nối tiếp
# (menu-muc.js MUC_NGOAI).
MUC_NGOAI = (("/blog", "mm_blog", "Blog"),)
SO_ANH_TAI_NGAY = 2
ID_MOI = "vgb-in-san"
# du-lieu.js CONFIG, SLOTS; kho-banh.js SO_NGAY_RAIL, SO_NGAY_DAT_TRUOC, lechMacDinh, pickedSlot.
GIO_CHUAN_BI, NGAY_MAI_TU = 4, 13
KHUNG = tuple({"t": "%dh - %dh" % (h, h + 2), "tu": h} for h in range(7, 21))
SO_NGAY_RAIL, SO_NGAY_DAT_TRUOC, LECH_MAC_DINH = 14, 3, 2
SO_NGAY_LICH_TOI_DA = 62  # kho-banh.js SO_NGAY_MUA_TOI_DA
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
	("bsi_ly_do_3", "Quảng cáo kéo khách cùng The Vagabond trên mọi nền tảng"), ("bsi1188_ly_do_4", "Xuất hoá đơn đúng mặt hàng, đầy đủ giấy phép khi được yêu cầu thanh tra"))
SI_ZALO_ANH = "/assets/vagabond/web_order/logo-kenh/zalo.png"
# v769 (#704): si/kho-si.js NHU_CAU, si/app.js ANH_SI, BUOC_SI (ca thu_banh_si_thu_769 so hai bên).
SI_NHU_CAU = (("thu_banh", "bsi769_nc_thu", "Thử bánh"), ("bang_gia", "bsi769_nc_gia", "Nhận bảng giá"))
SI_ANH = (("anh_si_croissant", "bsi769_anh_1", "Croissant bơ Échiré"), ("anh_si_mat_cat", "bsi769_anh_2", "Mặt cắt croissant"))
SI_BUOC = (("bsi769_buoc_1", "Thử bánh tại quán"), ("bsi769_buoc_2", "Chọn món và nhận giá riêng"), ("bsi769_buoc_3", "Đặt hàng từ tài khoản sỉ"))
# chu.js RE_ANH_WEB: ô ảnh trong sổ nhãn chỉ nhận tệp công khai /files/.
RE_ANH_WEB = re.compile(r"/files/[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.(?:png|jpe?g|webp)")
RONG_MUC = {"uu_dai": "Chưa có ưu đãi trong nhóm này. Quý khách có thể xem các nhóm khác.",
	"tuyen_dung": "Hiện chưa có vị trí nào đang tuyển trong nhóm này. Bạn quay lại sau nhé."}
KHOA_DEM, SONG_DEM_GIAY = "vgb_in_san_", 60


# ---------------------------------------------------------------- phép thuần nhỏ
def e(v):
	return html.escape(str(v if v is not None else ""), quote=True)


def bo_so(chu):
	"""Bỏ số tự ghi đầu dòng nhỏ của mục ("00 / Giao bánh"), cùng luật boSo của kho/chu.js. THUẦN."""
	return re.sub(r"^\s*\d{1,2}\s*/\s*", "", str(chu or ""))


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
			# v821: banner chữ "Mời vào Club" chỉ vẽ ở trình duyệt (ẩn theo máy khách:
			# đã bấm ẩn hoặc hồ sơ đã đủ), không in sẵn để khách đã ẩn không thấy nháy.
			if k.get("kieu"):
				continue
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
			for duong, kk, mm in ds) + ("".join('<a class="mm-muc" href="%s"><span class="mm-so">%02d</span><span class="mm-ten">%s</span></a>' % (
				duong, len(MUC) + i + 1, e(t(kk, mm))) for i, (duong, kk, mm) in enumerate(MUC_NGOAI)) if k == "trai_nghiem" else "")))
	return "".join(['<div class="mm-khung"><div class="mm-hang"><button type="button" class="mm-thanh" id="mmThanh" aria-haspopup="dialog" aria-expanded="false" aria-controls="mmBang">',
		'<span class="mm-dang-nhan">%s</span><span class="mm-dang-ten">%s</span></button>' % (
			e(t("mm_dang_xem", "Đang xem")), e(ten or t("mm_chon_muc", "Chọn mục"))),
		'<button type="button" class="mm-tim" id="mmTim" aria-haspopup="dialog" aria-label="%s"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg></button>' % e(t("goi_ban_tim_nut", "Tìm món")),
		'<button type="button" class="mm-nut-mo" aria-haspopup="dialog" aria-controls="mmBang"><svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 5h12M3 9h12M3 13h12"/></svg><span>%s</span></button></div>' % e(t("mm980_muc", "Mục")),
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
	ten = (d or {}).get("ten_loai") or {}
	return " · ".join((ten.get(loai) or ("Panettone" if loai == "panettone" else "Bûche")) + ": " + chu_luat_loai(d, loai, t)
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
		'<div class="meta"><span class="num" id="muaSo"><span>%s</span></span></div>' % e(bo_so(t("dat_banh_323acda9d", "00 / Đặt bánh của mùa"))),
		'<%s class="h1" id="muaTen">%s</%s>' % (the_ten, e(d.get("ten_mua") or t("dat_banh_d7e8f3298", "Hàng theo mùa")), the_ten),
		'<div class="mua-han" id="muaHan">%s</div>' % e(han_mua(d, bay, t))]
	luat = luat_tab_mua(d, t)
	if luat:
		ra.append('<div class="mua-luat" id="muaLuat">%s</div>' % e(luat))
		ra.append('<div class="mua-luat mua-ngung" id="muaNgung">%s</div>' % e(t("mv_ngung_bao", "Bánh có thể ngưng nhận đặt do đã nhận đủ đơn hàng mà không thể báo trước")))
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


def dai_anh(anhs, ma, t):
	"""THUẦN: dải ảnh nhỏ dưới ảnh lớn, dùng chung cho bánh ổ và bánh theo mùa. Dưới hai ảnh thì không có dải."""
	if len(anhs or []) < 2:
		return ""
	return '<div class="thumbs" id="%s">%s</div>' % (ma, "".join('<button class="th%s" type="button" aria-label="%s"><img loading="lazy" src="%s" alt=""></button>' % (
		" on" if i == 0 else "", e(t("anh_thu_tu", "Ảnh {so}", {"so": i + 1})), e(u)) for i, u in enumerate(anhs)))


def html_the_vi(vi, t):
	"""THUẦN: các thẻ vị bánh trong hộp (mau.js #sm-vi)."""
	return '<div id="sm-vi"><h2 class="h-sec">%s <em>%s</em></h2><div class="vi-ds">%s</div></div>' % (
		e(t("mv_vi_banh", "Vị bánh")), e(t("mv_vi_trong_hop", "trong hộp")),
		"".join('<div class="vi-the"><div class="vi-chu"><h3>%s</h3>%s%s</div><img src="%s" alt="%s" loading="lazy"></div>' % (
			e(x["ten"]), "<b>%s</b>" % e(x["luong"]) if x.get("luong") else "", "<p>%s</p>" % e(x["mo_ta"]) if x.get("mo_ta") else "", e(x["anh"]), e(x["ten"])) for x in vi))


def khoi_trang_mon(m, nhan, bay=None):
	"""THUẦN (01/01/2027): các khối của trang /mon/<bánh> vẽ từ nội dung thẻ Bánh và Mùa vụ (google_merchant.noi_dung_trang),
	cùng câu chữ với html_mua_chi_tiet. Bánh không có phần nào thì khối đó rỗng, trang như cũ."""
	w = m.get("web") or {}
	t = _chu({"nhan": nhan})
	bay = bay or datetime.datetime.now()
	anhs = w.get("anhs") or []
	ten = e(m["ten"])
	ra = {"dai_anh": dai_anh(anhs, "mon-thumbs", t), "cac_anh": [e(u) for u in anhs],
		"khoi_lich": "", "khoi_vi": "", "mo_ta": e(w.get("mo_ta") or m["mo_ta"])}
	ra["nhan_anh"] = [e(t("anh_thu_tu", "Ảnh {so}", {"so": i + 1})) + ": " + ten for i in range(len(ra["cac_anh"]))]
	dong = []
	luat = chu_luat_loai(w, w.get("loai"), t)
	if luat:
		dong.append("%s %s." % (e(t("mv_luat_tieu", "Lịch nhận bánh:")), e(luat)))
	# Hạn nhận đặt là của cả mùa: bánh loại Khác không có lịch nhận riêng vẫn phải hiện (Codex #1418).
	han = han_mua(w, bay, t)
	if han:
		dong.append(e(han) + ".")
	if w.get("hop"):
		dong.append(e(cau_hop(w["hop"], t)))
	if dong:
		ra["khoi_lich"] = '<ul class="mon-lich">%s</ul>' % "".join("<li>%s</li>" % x for x in dong)
	vi = [html_the_vi(w["vi"], t)] if w.get("vi") else []
	for o, khoa, tieu in (("di_ung", "ct675_di_ung", "Thành phần dễ gây dị ứng"), ("bao_quan", "ct675_bao_quan", "Bảo quản và sử dụng")):
		if w.get(o):
			vi.append('<div class="mon-tt-them"><h2 class="h-sec">%s</h2><p>%s</p></div>' % (e(t(khoa, tieu)), e(w[o])))
	ra["khoi_vi"] = "".join(vi)
	return ra


def html_mua_chi_tiet(d, nd, khoa, bay=None, duong_mon=""):
	"""THUẦN: /in-season/<bánh>: màn In season và bảng chi tiết bánh đang mở (mau.js #sheetMua):
	ảnh, tên, mô tả, nguyên liệu, dị ứng, bảo quản, các size và giá, lịch nhận. Tên bánh là link
	sang trang /mon của bánh (duong_mon). Không tìm ra bánh thì trả rỗng."""
	d = d or {}
	nhom = nhom_mua(d)
	g = next((x for x in nhom if str(x.get("khoa")) == str(khoa)), None) or next(
		(x for x in nhom if any(str(z.get("ma")) == str(khoa) for z in x.get("sizes") or [])), None)
	if not g:
		from vagabond.mua_vu_web import khoa_con_dung

		cu = khoa_con_dung([x.get("khoa") for x in nhom], khoa)
		g = next((x for x in nhom if cu and str(x.get("khoa")) == cu), None)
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
	vi = g.get("vi_hinh") or []
	anhs = [u for u in g.get("anhs") or [] if u][:5]
	# H1 của trang này là tên bánh (bảng chi tiết che kín màn In season phía sau). Vue vẽ tên bánh bằng
	# thẻ h2 nên kiểu chữ chép nguyên từ ba luật đang áp cho thẻ đó: nen.css ".s-head h2", thao-tac.css
	# "html body .sheet .s-head h2" (cỡ chữ, giãn dòng) và banh.css ".sheet.mua .s-head h2" (màu);
	# ca thu_in_san_715 so từng luật, ca DOM F68 so vị trí và cỡ của #sm-name trước, sau khi Vue dựng.
	kieu_ten = ("margin:0;font-family:'Vagabond Sans',var(--sans);font-size:clamp(34px,4vw,54px);line-height:1.15;letter-spacing:.02em;"
		"text-transform:uppercase;font-weight:400;color:var(--cyan)")
	ra = [khung_dau(nd, t, bay, "/in-season"), _than_mua(d, nd, t, bay, "div"),
		'<section class="sheet mua open" id="sheetMua" role="dialog" aria-modal="true" aria-labelledby="sm-name"><div class="wrap"><div class="hero-img vuot">',
		'<a class="close" href="/in-season" aria-label="%s"><svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg></a>' % e(t("dong_chi_tiet_banh", "Đóng chi tiết bánh")),
		'<img id="sm-img" src="%s" alt="%s"></div></div><div class="wrap">' % (e(anh or ANH_NEN), e(ten)), dai_anh(anhs, "sm-thumbs", t),
		'<div class="s-head"><h1 id="sm-name" style="%s">%s</h1><div id="sm-avail"><div class="avail">%s</div></div></div>' % (kieu_ten, 
			'<a href="%s" style="color:inherit;text-decoration:none">%s</a>' % (e(duong_mon), e(ten)) if duong_mon else e(ten), e(tinh))]
	if g.get("mo_ta") or tang or vi or g.get("di_ung") or g.get("bao_quan"):
		ra.append('<details class="tuy-chon" id="sm-thong-tin" open><summary><span>%s</span><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></summary>'
			% e(t("chi_tiet_huong_vi", "Mô tả và hương vị")))
		if g.get("mo_ta"):
			ra.append('<div class="desc" id="sm-desc">%s</div>' % e(g["mo_ta"]))
		if vi:
			ra.append(html_the_vi(vi, t))
		elif tang:
			tieu = ("%s <em>%s</em>" % (e(t("dat_banh_f84afdac6", "Tầng hương")), e(t("dat_banh_17a765496", "lớp vị")))) if g.get("loai") == "buche" else (
				"%s <em>%s</em>" % (e(t("mv_nguyen_lieu", "Nguyên liệu")), e(t("mv_nguyen_lieu_chinh", "chính"))))
			ra.append('<div id="sm-layers"><h2 class="h-sec">%s</h2><div class="layers">%s</div></div>' % (tieu,
				"".join('<div class="layer"><span class="i">%02d</span><div><b>%s</b></div></div>' % (i + 1, e(x)) for i, x in enumerate(tang))))
		if g.get("di_ung"):
			ra.append('<div class="them-tt" id="sm-di-ung"><h2 class="h-sec">%s</h2><p>%s</p></div>' % (e(t("ct675_di_ung", "Thành phần dễ gây dị ứng")), e(g["di_ung"])))
		if g.get("bao_quan"):
			ra.append('<div class="them-tt" id="sm-bao-quan"><h2 class="h-sec">%s</h2><p>%s</p></div>' % (e(t("ct675_bao_quan", "Bảo quản và sử dụng")), e(g["bao_quan"])))
		ra.append('</details>')
	if len(sizes) > 1:
		ra.append('<div class="sec"><span class="n">01</span><h2><span>%s</span></h2><i class="rule"></i></div><div class="sizes" id="sm-sizes">' % e(t("mv_chon_size", "Chọn size bánh")))
		for s in sizes:
			kp, kt = _t_mon(nd, s.get("ma"), "khau_phan", ""), _t_mon(nd, s.get("ma"), "kich_thuoc", "")
			ra.append('<button class="size%s" type="button"%s data-ma="%s"><b>%s</b><span>%s%s</span>%s<em>%s</em></button>' % (
				" on" if s is z else "", " disabled" if s.get("het") else "", e(s.get("ma")), e(tien_vn(s.get("gia") or 0)),
				e(s.get("nhan") or t("dat_banh_8a6c6356d", "1 cỡ")), e(" · " + kp if kp else ""),
				'<span class="size-kt">%s</span>' % e(kt) if kt else "", e(_tinh_size(g, s, t))))
		ra.append('</div>')
	else:
		ra.append('<div class="sec"><span class="n">01</span><h2><span>%s</span></h2><i class="rule"></i></div>' % e(t("dat_banh_71efef066", "Giá")))
		ra.append('<div id="sm-gia" style="font-size:22px;margin-top:14px"><b style="font-weight:400">%s</b></div>' % e(tien_vn(z.get("gia") or 0)))
		kt, kp = _t_mon(nd, z.get("ma"), "kich_thuoc", ""), _t_mon(nd, z.get("ma"), "khau_phan", "")
		if kt or kp:
			ra.append('<div class="size-hop" id="sm-size"><span class="size-hop-nhan">%s</span>%s%s</div>' % (e(t("kt703_size", "Size bánh")),
				"<b>%s</b>" % e(kt) if kt else "", "<span>%s</span>" % e(kp) if kp else ""))
	ra.append('<div class="fine"><span>%s</span></div>' % e(t("dat_banh_c02f89b47", "Giá đã gồm thuế GTGT. Chưa gồm phí vận chuyển nếu có.")))
	hop = d.get("mien_phi_hop")
	if hop and any(x.get("ma") == hop["ma"] for x in sizes):
		ra.append('<div class="fine mua-luat-ct" id="sm-mp-hop"><span>%s</span></div>' % e(cau_hop(hop, t)))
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
		# v728: nội dung thẻ Bánh (ảnh, mô tả, tầng hương, dị ứng, bảo quản) cho bảng chi tiết bánh,
		# cùng luật với thuan.js tronMon.
		if g.get("anhs"):
			c["anhs"] = list(g["anhs"])
		if g.get("tu_web"):
			c["tu_web"] = 1
			c["desc"] = g.get("mo_ta") or ""
			c["layers"] = []
			if "di_ung" in g:
				c["di_ung"] = g.get("di_ung") or ""
			if "bao_quan" in g:
				c["bao_quan"] = g.get("bao_quan") or ""
		elif g.get("mo_ta"):
			c["desc"] = g["mo_ta"]
		if g.get("tang"):
			c["layers"] = [tach_tang(x) for x in g["tang"]]


RE_TACH_TANG = re.compile(r"\s*[:\u2013\u2014-]\s+")


def tach_tang(x):
	"""thuan.js tronMon: "Tên lớp: diễn giải" thành [tên, diễn giải]; không có dấu tách thì [x, ""]."""
	v = RE_TACH_TANG.split(str(x))
	return [v[0], " - ".join(v[1:])] if len(v) > 1 else [x, ""]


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
	truoc, rf, mai, xa, nhan_xa, xa_thang = {}, {}, {}, {}, {}, {}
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
			if y.get("xa_ngay") is not None:
				nhan_xa[y.get("ma")] = y["xa_ngay"]
				xa_thang[y.get("ma")] = y.get("xa_thang")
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
		"co_truoc": chi_hien or bool(truoc),
		# v1096: ngày xa theo trần mỗi ngày (dat_xa_web): số còn của ngày đã có đơn, ngày cuối và trần.
		"nhan_xa": nhan_xa, "xa_thang": xa_thang, "mo_xa": (m.get("dat_truoc") or {}).get("xa")}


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
		if any(_so_xa(dm, ma, i, bay) > 0 for ma in dm.get("nhan_xa") or {}):
			return True
		iso = _iso_ngay_thu(bay, i)
		return any(_dot_refill(r, iso) for r in dm["rf"].values())
	ngay = [i for i in range(_so_ngay_lich(dm, bay)) if cua_tab(i)]
	chon = LECH_MAC_DINH
	if chon > 1 and not cua_tab(chon):
		chon = next((i for i in ngay if i > 0), chon)
	khung = next((i for i, k in enumerate(KHUNG) if k["tu"] >= 13), 0)
	if not _khung_ok(chon, KHUNG[khung], bay.hour):
		f = _khung_dau_tien(chon, bay.hour)
		khung = KHUNG.index(f) if f else len(KHUNG) - 1
	return {"ngay": ngay, "chon": chon, "khung": khung}


def _so_xa(dm, ma, i, bay):
	"""kho-banh.js soXa: số còn của ngày xa (từ ngày thứ tư tới ngày cuối) theo trần mỗi ngày."""
	da, mo = (dm.get("nhan_xa") or {}).get(ma), dm.get("mo_xa")
	iso = _iso_ngay_thu(bay, i)
	if da is None or not mo or i <= SO_NGAY_DAT_TRUOC or iso > mo["den"]:
		return 0
	# v1100: mỗi tháng một trần (menu đã duyệt); thiếu bảng tháng thì theo trần chung.
	thang = (dm.get("xa_thang") or {}).get(ma)
	return da.get(iso, mo["tran"] if thang is None else thang.get(iso[:7], 0))


def _so_ngay_lich(dm, bay):
	"""kho-banh.js soNgayRail khi giỏ trống."""
	if not dm.get("mo_xa"):
		return SO_NGAY_RAIL
	lech = (datetime.date.fromisoformat(dm["mo_xa"]["den"]) - bay.date()).days
	return max(SO_NGAY_RAIL, min(SO_NGAY_LICH_TOI_DA, lech + 1))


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
	if chon > SO_NGAY_DAT_TRUOC and dm.get("mo_xa"):
		return _so_xa(dm, ma, chon, bay)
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


def html_hom_nay(ton, nd=None, bay=None, gio_ton="", the_ten="h1", them=""):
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
		'<div class="meta"><span class="num"><span>%s</span></span><span id="dateline"></span></div>' % e(bo_so(t("dat_banh_9360a53fc", "01 / Có sẵn"))),
		'<%s class="h1">%s<em id="bigDate"></em></%s>' % (the_ten, _tieu_de_muc(nd, "today", ["Bánh", "hôm nay"]), the_ten),
		'<p class="dong-tt" id="dongTrangThai">%s<span class="live"><i class="dot"></i><span id="synced">%s %s</span></span></p></section><div class="wrap">' % (
			"".join('<span class="dtt-phan">%s ·</span> ' % p for p in phan), e(t("dat_banh_9c4a42cb2", "cập nhật")), e(gio_ton)),
		'<div class="note" id="prepNote">%s</div>' % ghi_chu,
		'<div class="grid" id="grid-today"%s>%s</div>' % ("" if the else ' style="display:none"', _the_banh_html(the, t)),
		'<div class="empty" id="empty-today" style="display:%s"><div class="big">%s</div><p>%s</p><a class="btn" href="/dat-truoc">%s</a></div></div></main>' % (
			"none" if the else "block", e(t("dat_banh_b69d165f8", "Hôm nay đã hết bánh")),
			e(t("dat_banh_2da45f7bd", "Bánh ra lò mỗi sáng và thường hết trong ngày.")), e(t("dat_banh_5e7da44cb", "Đặt bánh ổ trước")))]
	moi = dict(_moi_nd(nd, t, _ma_cua(dm["cakes"]), _khoi_cua_man(nd, "today")), ton=ton, gio_ton=gio_ton)
	# v728: bảng chi tiết bánh (them) đứng trước <main> để H1 của trang (tên bánh) đi trước các tiêu đề
	# mục của màn phía sau; bảng phủ kín màn hình nên vị trí trong mã không đổi thứ khách thấy.
	return ra[0] + (them(t) if callable(them) else them) + "".join(ra[1:]) + the_moi(moi)


def html_dat_truoc(ton, nd=None, bay=None, gio_ton="", the_ten="h1", them=""):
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
		return '<div class="sec"><span class="n"><span>%s</span></span><h2><span>%s</span></h2><i class="rule"></i></div>' % (e(t(chu_khoa, chu_md)), e(t(ten_khoa, ten_md)))
	ngay = []
	for i in lich["ngay"]:
		d = bay.date() + datetime.timedelta(days=i)
		ten = t("dat_banh_0048b6a40", "Hôm nay") if i == 0 else (t("dat_banh_b2d702504", "Ngày mai") if i == 1 else THU[d.weekday()])
		ngay.append('<button class="day%s%s" type="button"><span>%s</span><b>%s</b></button>' % (" on" if i == chon else "", " best" if i >= 2 else "", e(ten), dmy(d)))
	khung = []
	for i, k in enumerate(KHUNG):
		tat = not _khung_ok(chon, k, bay.hour)
		khung.append('<button class="slot%s" type="button"%s>%s</button>' % (" off" if tat else "",
			' disabled aria-disabled="true"' if tat else "", e(k["t"])))
	d = bay.date() + datetime.timedelta(days=chon)
	ghi = "%s <b>%s %s</b>. <b>%s</b>." % (e(t("dat_banh_c3baf86a6", "Nhận bánh")), THU[d.weekday()], dmy(d), e(t("chon_lai_gio", "Vui lòng chọn khung giờ còn nhận")))
	if chon == 0:
		ghi += " %s <b>%s</b>." % (e(t("dat_banh_342df54b8", "Đơn trong ngày cần trước")), e(t("dat_banh_ebdea35ca", "{gia_tri_a} tiếng", {"gia_tri_a": GIO_CHUAN_BI})))
	elif chon == 1:
		ghi += " %s <b>%s</b>%s" % (e(t("dat_banh_473907822", "Đơn cho ngày mai chỉ nhận")), e(t("dat_banh_5d91a62f2", "từ {gia_tri_a}h trở đi", {"gia_tri_a": NGAY_MAI_TU})),
			e(t("dat_banh_5551ce67c", ", vì bếp cần thời gian chuẩn bị nguyên liệu.")))
	elif chon <= SO_NGAY_DAT_TRUOC or (dm.get("mo_xa") and _iso_ngay_thu(bay, chon) <= dm["mo_xa"]["den"]):
		ghi += " %s <b>%s</b>%s" % (e(t("dat_banh_62b9a66ce", "Đặt trước từ 2 ngày là")), e(t("dat_banh_dcc009366", "tốt nhất")),
			e(t("dat_banh_223f30099", ", bếp chủ động được nguyên liệu và quý khách chọn được mọi khung giờ.")))
	else:
		ghi += " " + e(t("dat_truoc_ngay_me", "Ngày này dành cho bánh làm theo mẻ hoặc món cuối tuần trong giỏ."))
	rong = '<div style="grid-column:1/-1;padding:28px 8px;text-align:center;color:#8a8f98">%s</div>' % e(
		t("dat_banh_685100bce", "Danh mục đặt trước đang được bếp cập nhật, quý khách quay lại sau chút xíu"))
	ra = [khung_dau(nd, t, bay, "/dat-truoc"),
		'<main id="order"><div class="noi-dung-theo-tab" data-vgb-vi-tri="order">%s</div><section class="wrap hero">' % _khoi_vi_tri(nd, "order", bay),
		'<div class="meta"><span class="num"><span>%s</span></span><span><span>%s</span></span></div>' % (e(bo_so(t("dat_banh_d0d81dd57", "02 / Đặt trước"))), e(t("dat_banh_0dc2a0248", "Bếp làm theo đơn"))),
		'<%s class="h1">%s</%s></section><div class="wrap">' % (the_ten, _tieu_de_muc(nd, "order", ["Đặt", "bánh trước"]), the_ten),
		muc("dat_banh_6dcd4ce23", "A", "dat_banh_41d54a1aa", "Ngày nhận bánh"), '<div class="rail" id="rail">%s</div>' % "".join(ngay),
		'<div class="note hom-nay-goi"><a href="/">%s →</a></div>' % e(t("can_banh_hom_nay", "Cần bánh hôm nay? Xem mục Bánh ổ hôm nay")),
		muc("dat_banh_ae4f281df", "B", "dat_banh_722864cac", "Khung giờ nhận"), '<div class="rail" id="slots">%s</div>' % "".join(khung),
		'<div class="note" id="orderNote">%s</div>' % ghi,
		muc("dat_banh_32096c2e0", "C", "dat_banh_29bae8a2d", "Bánh ổ sinh nhật"),
		'<div class="grid" id="grid-cake">%s</div></div></main>' % (_the_banh_html(the, t) or rong)]
	moi = dict(_moi_nd(nd, t, _ma_cua(dm["cakes"]), _khoi_cua_man(nd, "order")), ton=ton, gio_ton=gio_ton)
	# v728: bảng chi tiết bánh (them) đứng trước <main> để H1 của trang (tên bánh) đi trước các tiêu đề
	# mục của màn phía sau; bảng phủ kín màn hình nên vị trí trong mã không đổi thứ khách thấy.
	return ra[0] + (them(t) if callable(them) else them) + "".join(ra[1:]) + the_moi(moi)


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


# ---------------------------------------------------------------- trang một bánh, một ưu đãi, một vị trí tuyển (v728)
# Anh Việt 07/12/2026 (Semrush: 18 trang chi tiết là vỏ trống với máy không chạy JS). Mỗi trang in
# sẵn đúng thứ Vue sẽ dựng: bảng chi tiết bánh (mau.js #sheet) phủ trên màn danh sách, hoặc bài chi
# tiết ưu đãi, vị trí tuyển (noi-dung.js ChiTietUuDai, ChiTietTuyen). Tên bánh, ưu đãi, vị trí là H1.
KIEU_TEN_BANH = ("margin:0;font-family:'Vagabond Sans',var(--sans);font-size:clamp(34px,4vw,54px);line-height:1.15;letter-spacing:.02em;"
	"text-transform:uppercase;font-weight:400;color:var(--cyan)")
VIEC_HIEN, GAP_TU = 4, 420


def tim_banh(dm, khoa):
	"""Bánh của trang /banh/<khoá> (khoá là slug của tên, như kho.T.slug ở app.js)."""
	khoa = str(khoa or "")
	return next((c for c in (dm or {}).get("cakes") or [] if khoa and slug(c["k"]) == khoa), None)


def trang_thai_banh(c, dm, nd, t, bay):
	"""app.js chiTiet, kichThuocDong lúc khách mở thẳng link một bánh: màn phía sau (Có sẵn hôm nay
	nếu hôm nay còn bánh này, không thì Đặt bánh trước), cỡ đang chọn, dòng tình trạng, các cỡ."""
	banh = t("dat_banh_3556aabb5", "bánh")
	hom_nay = any((dm["hom_nay"].get(s["id"]) or 0) > 0 for s in c["sizes"])
	chon = 0 if hom_nay else lich_dat_truoc(dm, bay)["chon"]
	if hom_nay:
		ds = [s for s in c["sizes"] if (dm["hom_nay"].get(s["id"]) or 0) > 0] if dm["hom_nay"] else list(c["sizes"])
	else:
		ds = [s for s in c["sizes"] if (dm["truoc"].get(s["id"]) or 0) > 0] if dm["co_truoc"] else list(c["sizes"])
	z = (ds or c["sizes"])[0]
	if hom_nay:
		tong = sum(dm["hom_nay"].get(s["id"]) or 0 for s in c["sizes"] if (dm["hom_nay"].get(s["id"]) or 0) > 0)
		tinh = {"loai": "co", "chu": t("san_pham_co_san", "Có sẵn hôm nay") + " · " + nhan_ton(tong, banh, t)}
	else:
		n = _so_dat_truoc(dm, z["id"], chon, bay)
		nhan_mua = _t_mon(nd, c["sizes"][0]["id"], "theo_mua", c.get("seasonal"))
		if n is not None:
			tinh = {"loai": "dat", "chu": t("ct677_dat_truoc_ngay", "Đặt trước, nhận {ngay}", {"ngay": dmy(bay.date() + datetime.timedelta(days=chon))}) + " · " + (
				nhan_ton(n, banh, t) if n > 0 else t("ct677_het_ngay_nay", "hết ngày này, quý khách chọn ngày khác"))}
		elif nhan_mua:
			tinh = {"loai": "mua", "chu": nhan_mua}
		else:
			tinh = {"loai": "truoc", "chu": t("dat_banh_786f9ed52", "Đặt trước · bếp làm theo đơn")}
	dong = []
	for s in ds:
		kp = _t_mon(nd, s["id"], "khau_phan", "")
		if hom_nay:
			em = nhan_ton(dm["hom_nay"].get(s["id"]) or 0, banh, t) if (dm["hom_nay"].get(s["id"]) or 0) else ""
		else:
			so = _so_dat_truoc(dm, s["id"], chon, bay)
			tr = (dm["truoc"].get(s["id"]) or 0) if so is None else so
			r = dm["rf"].get(s["id"])
			iso = str((r or {}).get("tu") or "")
			co_tu = t("refill_co_tu", "Có từ {ngay}", {"ngay": iso[8:10] + "/" + iso[5:7] if iso else ""}) if r and r.get("chi_refill") else ""
			if tr > 0:
				em = (co_tu or t("san_pham_dat_truoc", "Đặt trước")) + " · " + nhan_ton(tr, banh, t)
			elif so is not None:
				ngay = _iso_ngay_thu(bay, chon)
				em = t("dat_truoc_het_ngay", "hết ngày {ngay}", {"ngay": ngay[8:10] + "/" + ngay[5:7]})
			else:
				em = ""
		nhan = (t("dat_banh_2540d6d0f", "Ø {gia_tri_a}cm{gia_tri_b}", {"gia_tri_a": "%g" % s["cm"], "gia_tri_b": " · " + kp if kp else ""}) if s["cm"]
			else t("dat_banh_8a6c6356d", "1 cỡ") + (" · " + kp if kp else ""))
		dong.append({"ma": s["id"], "gia": s["p"], "nhan": nhan, "kt": _t_mon(nd, s["id"], "kich_thuoc", ""), "phu": em, "on": s is z})
	return {"hom_nay": hom_nay, "chon": chon, "z": z, "tinh": tinh, "dong": dong,
		"ten": _t_mon(nd, z["id"], "ten", c["k"]), "anhs": list(c.get("anhs") or ([c["img"]] if c.get("img") else []))[:5]}


def banh_in_duoc(c, dm):
	"""Chỉ in sẵn bánh có bộ nội dung web (thẻ Bánh ở Biên tập web): mô tả, tầng hương của bánh khác
	nằm trong tệp JS của trang, máy chủ không có. Món chỉ của đợt cuối tuần mở theo luật riêng nên cũng bỏ."""
	return bool(c and c.get("tu_web") and c.get("sizes") and not c.get("chi_dot") and not any(s["id"] in dm["dbt"] for s in c["sizes"]))


def _bang_banh(c, dm, nd, t, bay):
	tt = trang_thai_banh(c, dm, nd, t, bay)
	anh = (tt["anhs"] or [c.get("img") or ""])[0] or ANH_NEN
	ra = ['<section class="sheet open" id="sheet" role="dialog" aria-modal="true" aria-labelledby="s-name"><div class="wrap"><div class="hero-img vuot">',
		'<a class="close" href="%s" aria-label="%s"><svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg></a>' % (
			"/" if tt["hom_nay"] else "/dat-truoc", e(t("dong_chi_tiet_banh", "Đóng chi tiết bánh"))),
		'<img id="s-img" src="%s" alt="%s"></div></div><div class="wrap">' % (e(anh), e(tt["ten"]))]
	ra.append(dai_anh(tt["anhs"], "s-thumbs", t))
	ra.append('<div class="s-head"><h1 id="s-name"%s style="%s">%s</h1><div id="s-avail"><div class="avail">%s%s</div></div></div>' % (
		' class="vi"' if la_chu_viet(c["k"]) else "", KIEU_TEN_BANH, e(tt["ten"]), '<i class="dot"></i>' if tt["tinh"]["loai"] == "co" else "", e(tt["tinh"]["chu"])))
	ra.append('<details class="tuy-chon" id="s-thong-tin"><summary><span>%s</span><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></summary>'
		% e(t("chi_tiet_huong_vi", "Mô tả và hương vị")))
	ra.append('<div class="desc" id="s-desc">%s</div><div id="s-layers"><h2 class="h-sec">%s <em>%s</em></h2><div class="layers">%s</div></div>' % (
		e(c.get("desc") or ""), e(t("dat_banh_f84afdac6", "Tầng hương")), e(t("dat_banh_17a765496", "lớp vị")),
		"".join('<div class="layer"><span class="i">%02d</span><div><b>%s</b><i>%s</i></div></div>' % (i + 1, e(l[0]), e(l[1])) for i, l in enumerate(c.get("layers") or []))))
	if c.get("di_ung"):
		ra.append('<div class="them-tt" id="s-di-ung"><h2 class="h-sec">%s</h2><p>%s</p></div>' % (e(t("ct675_di_ung", "Thành phần dễ gây dị ứng")), e(c["di_ung"])))
	if c.get("bao_quan"):
		ra.append('<div class="them-tt" id="s-bao-quan"><h2 class="h-sec">%s</h2><p>%s</p></div>' % (e(t("ct675_bao_quan", "Bảo quản và sử dụng")), e(c["bao_quan"])))
	ra.append('</details>')
	ra.append('<div class="sec"><span class="n">01</span><h2><span>%s</span></h2><i class="rule"></i><button type="button" class="huong-size" id="s-huongsize" aria-haspopup="dialog" aria-controls="huongSize"><svg class="dau-hoi" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M9.3 9.4a2.8 2.8 0 1 1 4.2 2.4c-1 .6-1.5 1.2-1.5 2.3"/><path d="M12 17.2v.1"/></svg><span>%s</span></button></div>' % (
		e(t("dat_banh_0e619c4c4", "Giá bánh")), e(t("huong_size_nut", "Chọn cỡ bánh"))))
	ra.append('<div class="sizes" id="s-sizes">%s</div>' % "".join('<button class="size%s" type="button" data-ma="%s"><b>%s</b><span>%s</span>%s%s</button>' % (
		" on" if d["on"] else "", e(d["ma"]), e(tien_vn(d["gia"] or 0)), e(d["nhan"]), '<span class="size-kt">%s</span>' % e(d["kt"]) if d["kt"] else "",
		"<em>%s</em>" % e(d["phu"]) if d["phu"] else "") for d in tt["dong"]))
	ra.append('<div class="fine"><span>%s</span></div></div></section>' % e(t("dat_banh_c02f89b47", "Giá đã gồm thuế GTGT. Chưa gồm phí vận chuyển nếu có.")))
	return "".join(ra)


def html_banh_chi_tiet(ton, nd, khoa, bay=None, gio_ton=""):
	"""THUẦN: /banh/<bánh>: màn danh sách phía sau và bảng chi tiết bánh đang mở: ảnh, tên (H1), tình
	trạng và thời gian đặt trước, mô tả, tầng hương, dị ứng, bảo quản, các cỡ và giá. Không tìm ra
	bánh hoặc bánh chưa có nội dung ở thẻ Bánh thì trả rỗng (trang chạy như cũ)."""
	bay = bay or datetime.datetime.now()
	dm = danh_muc(ton)
	c = tim_banh(dm, khoa)
	if not banh_in_duoc(c, dm):
		return ""
	hom_nay = any((dm["hom_nay"].get(s["id"]) or 0) > 0 for s in c["sizes"])
	return (html_hom_nay if hom_nay else html_dat_truoc)(ton, nd, bay, gio_ton, "div", lambda t: _bang_banh(c, dm, nd, t, bay))


def _tien_gon(s):
	"""noi-dung.js tien: 500000 thành "500.000 đ"."""
	try:
		n = int(float(str(s).strip()))
	except (TypeError, ValueError):
		n = 0
	return ("{:,}".format(n)).replace(",", ".") + " đ"


def _gio_gon(s):
	"""noi-dung.js gio: 09:30 thành 9g30."""
	return re.sub(r"^0(\d)", r"\1", str(s or "")).replace(":", "g", 1)


def dieu_kien_uu_dai(k, t):
	"""noi-dung.js dieuKien."""
	ra = []
	try:
		toi_thieu = float(k.get("don_toi_thieu") or 0)
	except (TypeError, ValueError):
		toi_thieu = 0
	if toi_thieu > 0:
		ra.append(t("cm_don_tu", "Đơn từ") + " " + _tien_gon(k.get("don_toi_thieu")))
	if k.get("gio_bat_dau") and k.get("gio_ket_thuc"):
		ra.append(t("cm_khung_gio", "Khung giờ") + " " + _gio_gon(k["gio_bat_dau"]) + " - " + _gio_gon(k["gio_ket_thuc"]))
	return " · ".join(ra)


def _doan_gap(chu, t):
	"""noi-dung.js DoanGap lúc chưa mở."""
	dai = len(str(chu or "")) > GAP_TU
	return '<div class="cm-gap-khung"><p class="cm-doan%s">%s</p>%s</div>' % (" cm-gap" if dai else "", e(chu),
		'<button class="cm-doc-tiep" type="button" aria-expanded="false">%s</button>' % e(t("cm_doc_tiep", "Đọc tiếp")) if dai else "")


def _o_tom_tat(ds):
	return '<div class="td-luoi">%s</div>' % "".join('<div class="td-o%s"><span>%s</span><b>%s</b></div>' % (" td-o-" + lop if lop else "", e(nhan), e(chu)) for nhan, chu, lop in ds)


def tim_muc(nd, loai, khoa, hom_nay):
	"""Thẻ ưu đãi (theo id) hoặc vị trí tuyển (theo mã) khách đang thấy của trang chi tiết."""
	khoa = str(khoa or "")
	truong = "id" if loai == "uu_dai" else "ma"
	return next((k for k in (nd or {}).get("khoi") or [] if k.get("loai") == loai and khach_thay(k, hom_nay) and khoa and str(k.get(truong) or "") == khoa), None)


def _bai_uu_dai(k, hom_nay, t):
	"""noi-dung.js ChiTietUuDai."""
	anh = k.get("anh") if an_toan(k.get("anh")) else ""
	han = han_uu_dai(k, hom_nay, t)
	ds = cac_dong(k.get("dieu_kien"))
	erp = k.get("nguon") == "erp"
	muc, dk = ((ds[0] if ds else "") if erp else ""), (ds[1:] if erp else ds)
	them = dieu_kien_uu_dai(k, t)
	ds_dk = ([them] if them else []) + dk
	if k.get("dung_web") == 1:
		ap = t("ud_dat_web", "Đặt bánh trên web")
	elif k.get("dung_web") == 0 and any(re.search(r"cửa hàng|quầy", x, re.I) for x in dk):
		ap = t("ud_tai_quay", "Tại cửa hàng")
	else:
		ap = them or t("ud_xem_dk", "Xem điều kiện bên dưới")
	ma = k.get("ma_uu_dai") or (t("ud_ma_rieng", "The Vagabond gửi riêng từng khách") if any(re.search(r"dùng một lần", x, re.I) for x in dk) else t("ud_khong_ma", "Không cần mã"))
	rieng = k.get("lien_ket") if an_toan(k.get("lien_ket")) else ""
	duong = rieng or ("" if k.get("dung_web") == 0 else "/dat-truoc")
	ra = ['<article class="td-chi-tiet ud-chi-tiet" data-khoi="%s" data-ud="%s"><div class="td-hero%s">%s' % (e(k.get("id")), e(k.get("id")), "" if anh else " ud-nen",
			'<img src="%s" alt="%s" loading="eager">' % (e(anh), e(k.get("mo_ta_anh") or "")) if anh else ""),
		'<a class="td-lui" href="/uu-dai" aria-label="%s">←</a>' % e(t("ud_ve_ds", "Về danh sách ưu đãi")),
		'<div class="td-h"><p class="td-tren">%s</p><h1>%s</h1></div></div>' % (
			e(" · ".join(x for x in (k.get("nhan") or k.get("nhom"), han or t("ud_dang_dien_ra", "Đang diễn ra")) if x)), e(k.get("tieu_de"))),
		_o_tom_tat([(t("ud_o_uu_dai", "Ưu đãi"), muc or k.get("nhan") or k.get("nhom") or t("ud_o_uu_dai", "Ưu đãi"), "luong"),
			(t("ud_o_thoi_gian", "Thời gian"), thoi_gian_uu_dai(k, t), ""), (t("ud_o_ap_dung", "Áp dụng"), ap, ""), (t("ud_o_ma", "Mã"), ma, "")])]
	if k.get("ma_uu_dai"):
		ra.append('<div class="ud-ma"><div class="ud-ma-chu"><span>%s</span><b>%s</b></div><button class="ud-chep" type="button">%s</button><p class="ud-ma-bao" role="status"></p></div>' % (
			e(t("ma_uu_dai", "Mã ưu đãi")), e(k["ma_uu_dai"]), e(t("ud_chep", "Chép mã"))))
	if k.get("noi_dung"):
		ra.append('<section class="td-muc"><h2>%s</h2>%s</section>' % (e(t("ud_chi_tiet", "Chi tiết")), _doan_gap(k["noi_dung"], t)))
	if ds_dk:
		ra.append('<section class="td-muc"><h2>%s</h2><ul>%s</ul></section>' % (e(t("ud_dieu_kien", "Điều kiện")), "".join("<li>%s</li>" % e(x) for x in ds_dk)))
	if duong:
		ra.append('<div class="td-day"><a class="td-ung" href="%s">%s</a></div>' % (e(duong), e((k.get("nut") or t("xem_chi_tiet_muc", "Xem chi tiết")) if rieng else t("ud_dat_banh", "Đặt bánh ngay"))))
	ra.append("</article>")
	return "".join(ra)


def quyen_loi(k, chung):
	"""noi-dung.js quyenLoi: quyền lợi của vị trí cộng phúc lợi chung của tiệm, bỏ trùng."""
	ra, thay = [], set()
	for x in list(k.get("quyen_loi") or []) + list((chung or {}).get("phuc_loi") or []):
		s = str(x or "").strip()
		if s and s.lower() not in thay:
			thay.add(s.lower())
			ra.append(s)
	return ra


def _bai_tuyen(k, nd, hom_nay, t):
	"""noi-dung.js ChiTietTuyen."""
	anh = k.get("anh_the") if an_toan(k.get("anh_the")) else (k.get("anh") if an_toan(k.get("anh")) else "")
	con = _ngay_con(k.get("ket_thuc"), hom_nay)
	han = (ngay_vn(k["ket_thuc"])[:5] + (" · hôm nay" if con == 0 else (" · còn %d ngày" % con if con and con > 0 else ""))) if k.get("ket_thuc") else t("chua_han", "Đến khi đủ người")
	ra = ['<article class="td-chi-tiet" data-khoi="%s" data-vt="%s"><div class="td-hero">%s' % (e(k.get("id")), e(k.get("ma")), '<img src="%s" alt="" loading="eager">' % e(anh) if anh else ""),
		'<a class="td-lui" href="/tuyen-dung" aria-label="%s">←</a>' % e(t("td_ve_ds", "Về danh sách vị trí")),
		'<div class="td-h"><p class="td-tren">%s</p><h1>%s</h1></div></div>' % (
			e(" · ".join(x for x in (k.get("nhom"), t("td_gap", "Tuyển gấp") if k.get("tuyen_gap") else t("td_dang_tuyen", "Đang tuyển")) if x)), e(k.get("tieu_de"))),
		_o_tom_tat([(t("td_luong", "Lương"), k.get("luong_gon") or k.get("luong") or t("td_thoa_thuan", "Thoả thuận khi phỏng vấn"), "luong"),
			(t("td_noi_lam", "Nơi làm"), k.get("noi_lam") or "The Vagabond Pâtisserie", ""),
			(t("td_hinh_thuc", "Hình thức"), k.get("hinh_thuc") or t("td_trao_doi", "Trao đổi khi phỏng vấn"), ""), (t("td_han", "Hạn nhận hồ sơ"), han, "")])]
	if k.get("muc"):
		for i, m in enumerate(k["muc"]):
			ds = list(m.get("dong") or [])
			gon = i == 0 and len(ds) > VIEC_HIEN + 1
			hien = ds[:VIEC_HIEN] if gon else ds
			ra.append('<section class="td-muc"><h2>%s</h2><ul>%s</ul>%s</section>' % (e(m.get("tieu_de")), "".join("<li>%s</li>" % e(x) for x in hien),
				'<button class="td-them" type="button" aria-expanded="false">%s ▾</button>' % e(t("td_xem_them", "Xem thêm {so} việc", {"so": len(ds) - len(hien)})) if gon else ""))
	elif k.get("noi_dung"):
		ra.append('<section class="td-muc"><h2>%s</h2>%s</section>' % (e(t("td_ban_se_lam", "Bạn sẽ làm")), _doan_gap(k["noi_dung"], t)))
	if k.get("luong") and k.get("luong") != k.get("luong_gon"):
		ra.append('<section class="td-muc td-thu-nhap"><h2>%s</h2><p>%s</p></section>' % (e(t("td_thu_nhap", "Thu nhập")), e(k["luong"])))
	if k.get("can"):
		ra.append('<section class="td-muc"><h2>%s</h2><ul>%s</ul></section>' % (e(t("td_can", "Chúng tôi cần")), "".join("<li>%s</li>" % e(x) for x in k["can"])))
	ql = quyen_loi(k, (nd or {}).get("tuyen_dung_chung"))
	if ql:
		ra.append('<section class="td-muc"><h2>%s</h2><div class="td-ql">%s</div></section>' % (e(t("td_quyen_loi", "Quyền lợi")), "".join("<span>%s</span>" % e(x) for x in ql)))
	ra.append('<section class="td-quy"><b>%s</b><p>%s</p><ol class="td-buoc">%s</ol></section>' % (e(t("td_quy_tieu_de", "Quy trình chỉ 3 bước")),
		e(t("td_quy_chu", "Gửi hồ sơ khoảng 3 phút, không bắt buộc có CV. Quản lý bộ phận gọi lại để hẹn phỏng vấn.")),
		"".join("<li><i>%d</i>%s</li>" % (i + 1, e(x)) for i, x in enumerate((t("td_b1", "Gửi hồ sơ"), t("td_b2", "Phỏng vấn"), t("td_b3", "Làm thử có công"))))))
	ung = k.get("lien_ket") if an_toan(k.get("lien_ket")) else "/ung-tuyen?vt=" + quote(str(k.get("ma") or ""), safe="")
	ra.append('<div class="td-day"><a class="td-ung" href="%s">%s</a></div></article>' % (e(ung), e(t("td_ung_tuyen", "Ứng tuyển ngay"))))
	return "".join(ra)


def html_muc_chi_tiet(loai, nd, khoa, bay=None):
	"""THUẦN: /uu-dai/<mã> hoặc /tuyen-dung/<mã>: bài chi tiết của một ưu đãi (điều kiện, hạn, mã)
	hoặc một vị trí tuyển (việc làm, lương, nơi làm, hạn, nút ứng tuyển). Tên là H1 của trang; tên
	chuyên mục phía trên in bằng thẻ div cùng kiểu chữ. Không tìm ra thẻ đang hiện thì trả rỗng."""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	hn = bay.strftime("%Y-%m-%d")
	k = tim_muc(nd, loai, khoa, hn)
	if not k or (loai == "tuyen_dung" and not k.get("ma")):
		return ""
	ra = [khung_dau(nd, t, bay, "/" + loai.replace("_", "-")),
		'<section class="wrap" id="%s"><header class="sec-head"><div class="h1">%s</div></header><div id="noi-%s">%s</div></section>' % (loai,
			e(t("tab_uu_dai", "Ưu đãi") if loai == "uu_dai" else t("tab_tuyen_dung", "Tuyển dụng")), loai,
			_bai_uu_dai(k, hn, t) if loai == "uu_dai" else _bai_tuyen(k, nd, hn, t))]
	them = {"du": 1, "thong_tin": (nd or {}).get("thong_tin") or {}}
	if loai == "tuyen_dung":
		them["tuyen_dung_chung"] = (nd or {}).get("tuyen_dung_chung") or None
	return "".join(ra) + the_moi(_moi_nd(nd, t, (), _khoi_cua_man(nd, loai, (loai,)), them))


# ---------------------------------------------------------------- title, mô tả, dữ liệu Product của trang chi tiết (v728)
TIEM = "The Vagabond Pâtisserie"
SEO_MAU = {  # câu mặc định khi sổ nhãn chưa có (ca cũ nạp riêng mô đun này); chữ thật ở noi_dung_web.NHAN
	"seo_td_banh": "Bánh {ten} · The Vagabond Pâtisserie",
	"seo_mt_banh": "Đặt bánh {ten} tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn, giá từ {gia}.",
	"seo_td_uu_dai_ct": "{ten} · Ưu đãi The Vagabond Pâtisserie",
	"seo_mt_uu_dai_ct": "Ưu đãi {ten} tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn.",
	"seo_td_tuyen_ct": "Tuyển {ten} · The Vagabond Pâtisserie",
	"seo_mt_tuyen_ct": "The Vagabond Pâtisserie tuyển {ten}, làm việc tại {noi}. Gửi hồ sơ trực tuyến trong 3 phút.",
	"seo_td_mua_banh": "Đặt {ten} {mua} · The Vagabond Pâtisserie",
	"seo_mt_mua_banh": "Đặt {ten} {mua} tại The Vagabond Pâtisserie, giá từ {gia}.",
}
TRAN_TD, SAN_MT, TRAN_MT = 65, 70, 155


def gon_chu(s):
	return " ".join(str(s or "").split())


def cat_chu(s, tran):
	"""THUẦN: cắt câu ở ranh giới từ cho vừa trần, thêm dấu ba chấm khi có cắt."""
	s = gon_chu(s)
	if len(s) <= tran:
		return s
	cat = s[:tran - 1]
	cat = cat[:cat.rfind(" ")] if " " in cat[20:] else cat
	return cat.rstrip(" ,.;:·-") + "…"


def bo_chu_banh(ten):
	"""Tên đã mở đầu bằng "Bánh" thì bỏ chữ đó để câu ghép không thành "Bánh Bánh ..."."""
	return re.sub(r"^bánh\s+", "", gon_chu(ten), flags=re.I)


def tieu_de_seo(mau, ten, them=None):
	"""THUẦN: thẻ title ghép từ câu mẫu và tên. Dài quá trần thì bỏ dần phần đuôi: câu mẫu, rồi tên
	kèm tên tiệm, rồi tên cắt gọn."""
	thay = dict(them or {}, ten=gon_chu(ten))
	day = gon_chu(re.sub(r"\{([a-z_]+)\}", lambda m: str(thay.get(m.group(1), "")), mau))
	for ung in (day, thay["ten"] + " · " + TIEM, thay["ten"]):
		if len(ung) <= TRAN_TD:
			return ung
	return cat_chu(thay["ten"], TRAN_TD)


def mo_ta_seo(mau, chinh, thay=None):
	"""THUẦN: thẻ meta description 70 tới 155 ký tự: nội dung chính của trang (mô tả bánh, điều kiện
	ưu đãi, việc của vị trí); ngắn quá thì câu mẫu đứng trước cho đủ dài."""
	chinh = gon_chu(chinh)
	dau = gon_chu(re.sub(r"\{([a-z_]+)\}", lambda m: str((thay or {}).get(m.group(1), "")), mau))
	if len(chinh) >= SAN_MT:
		return cat_chu(chinh, TRAN_MT)
	return cat_chu((dau + " " + chinh).strip(), TRAN_MT)


def seo_chi_tiet(duong, nguon, bay=None, mau=None, seo_the=None):
	"""THUẦN: title, mô tả, H1, ảnh (và dữ liệu Product của bánh) cho trang /banh/<bánh>,
	/uu-dai/<mã>, /tuyen-dung/<mã>. mau: {khoá: câu mẫu} đã xuất bản ở Biên tập web (nhóm Google);
	seo_the: {mã hàng: {tieu_de, mo_ta}} là hai ô Google của thẻ Bánh. Không phải trang chi tiết
	hoặc không tìm ra thì trả None (trang giữ title chung)."""
	d = chuan_duong(duong)
	p = d.split("/")
	if len(p) != 3 or p[1] not in ("banh", "uu-dai", "tuyen-dung"):
		return None
	bay = bay or datetime.datetime.now()
	khoa = unquote(p[2])
	m = dict(SEO_MAU, **{k: v for k, v in (mau or {}).items() if isinstance(v, str) and v.strip()})
	if p[1] == "banh":
		nd = nguon["nd"]()
		dm = danh_muc(nguon["ton"]())
		c = tim_banh(dm, khoa)
		if not c or not c.get("sizes"):
			return None
		ten = gon_chu(_t_mon(nd, c["sizes"][0]["id"], "ten", c["k"]))
		gia = [s["p"] for s in c["sizes"] if s.get("p")]
		the = next((seo_the[s["id"]] for s in c["sizes"] if (seo_the or {}).get(s["id"])), {}) if seo_the else {}
		thay = {"ten": bo_chu_banh(ten), "gia": tien_vn(min(gia)) if gia else ""}
		anhs = [u for u in (c.get("anhs") or [c.get("img")]) if u][:5]
		con = any((dm["hom_nay"].get(s["id"]) or 0) > 0 for s in c["sizes"])
		ra = {"loai": "banh", "h1": ten, "title": gon_chu(the.get("tieu_de")) or tieu_de_seo(m["seo_td_banh"], bo_chu_banh(ten)),
			"description": gon_chu(the.get("mo_ta")) or mo_ta_seo(m["seo_mt_banh"], c.get("desc"), thay), "image": anhs[0] if anhs else ""}
		if gia:
			ra["product"] = {"@context": "https://schema.org", "@type": "Product", "sku": c["sizes"][0]["id"], "name": ten, "description": ra["description"],
				"image": anhs, "brand": {"@type": "Brand", "name": TIEM},
				"offers": {"@type": "AggregateOffer", "priceCurrency": "VND", "lowPrice": str(int(min(gia))), "highPrice": str(int(max(gia))), "offerCount": len(gia),
					"availability": "https://schema.org/" + ("InStock" if con else "PreOrder"), "itemCondition": "https://schema.org/NewCondition"}}
		return ra
	nd = nguon["nd"]()
	t = _chu(nd)
	hn = bay.strftime("%Y-%m-%d")
	loai = p[1].replace("-", "_")
	k = tim_muc(nd, loai, khoa, hn)
	if not k or (loai == "tuyen_dung" and not k.get("ma")):
		return None
	ten = gon_chu(k.get("tieu_de"))
	anh = k.get("anh") if an_toan(k.get("anh")) else ""
	if loai == "uu_dai":
		ds = cac_dong(k.get("dieu_kien"))
		chinh = ". ".join(x.rstrip(". ") for x in [ten] + ds[:2] + [thoi_gian_uu_dai(k, t), gon_chu(k.get("noi_dung"))] if x)
		return {"loai": loai, "h1": ten, "title": tieu_de_seo(m["seo_td_uu_dai_ct"], ten), "description": mo_ta_seo(m["seo_mt_uu_dai_ct"], chinh, {"ten": ten}), "image": anh}
	viec = [x for mm in k.get("muc") or [] for x in mm.get("dong") or []][:2] or [gon_chu(k.get("noi_dung"))]
	noi = k.get("noi_lam") or TIEM
	chinh = ". ".join(x.rstrip(". ") for x in ["%s tuyển %s tại %s" % (TIEM, ten, noi), k.get("hinh_thuc"), k.get("luong_gon") or k.get("luong")] + viec if x)
	return {"loai": loai, "h1": ten, "title": tieu_de_seo(m["seo_td_tuyen_ct"], ten),
		"description": mo_ta_seo(m["seo_mt_tuyen_ct"], chinh, {"ten": ten, "noi": noi}), "image": (k.get("anh_the") if an_toan(k.get("anh_the")) else anh) or ""}


def seo_mua_banh(ten, ten_mua, gia, mo_ta, mau=None):
	"""THUẦN: title và mô tả của trang /in-season/<bánh>: "Đặt <tên bánh> <tên mùa>", khác title trang
	/mon của cùng bánh (Semrush báo trùng). Trang vẫn canonical về /mon."""
	m = dict(SEO_MAU, **{k: v for k, v in (mau or {}).items() if isinstance(v, str) and v.strip()})
	thay = {"ten": bo_chu_banh(ten), "mua": gon_chu(ten_mua), "gia": gia}
	dau = gon_chu(re.sub(r"\{([a-z_]+)\}", lambda x: str(thay.get(x.group(1), "")), m["seo_mt_mua_banh"]))
	return {"title": tieu_de_seo(m["seo_td_mua_banh"], thay["ten"], thay), "description": cat_chu((dau + " " + gon_chu(mo_ta)).strip(), TRAN_MT)}


# ---------------------------------------------------------------- Bánh sỉ
def html_banh_si(nd=None, bay=None, ch=None):
	"""THUẦN: trang Bánh sỉ (/banh-si), màn công khai (si/app.js veNgoai). v769 (#704): đầu trang có
	logo và nút Đăng nhập đặt sỉ; phần mở đầu croissant Échiré (chữ, ảnh Marketing đã tải, ba bước,
	nút Đăng ký thử bánh và Nhận bảng giá); thẻ có nút gạt "Đã có tài khoản" / "Quán mới đăng ký"
	đang mở thẻ đăng ký (nhu cầu Thử bánh), bốn lý do, nút Zalo. Không có giá. Chữ và ảnh lấy từ
	nhãn của Biên tập web. v1188: chân trang là chân trang của trang đặt bánh (chan_trang)."""
	t = _chu(nd)
	zalo = _zalo(nd)
	phu = t("bsi_khong_bat_buoc", "Không bắt buộc")

	def bieu_tuong(k):
		con = "".join("<%s %s></%s>" % (the, " ".join('%s="%s"' % (a, v) for a, v in thuoc.items()), the) for the, thuoc in SI_BIEU_TUONG.get(k, ()))
		return '<svg class="si-bt" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % con

	def o_khung(nhan, o, phu_chu=""):
		return '<label class="si-o2"><span class="si-o2-dau"><small>%s</small>%s</span><span class="si-o2-than">%s</span></label>' % (
			e(nhan), "<em>%s</em>" % e(phu_chu) if phu_chu else "",
			o)

	def o_chon(ds, khoa, bt):
		return "".join('<button type="button" class="si-o-chon" aria-pressed="false" data-si-%s="%s">%s<span>%s</span></button>' % (
			khoa, k, bieu_tuong(k) if bt else "", e(t(kk, md))) for k, kk, md in ds)
	def o_chon_nc():
		return "".join('<button type="button" class="si-o-chon%s" aria-pressed="%s" data-si-nc="%s"><span>%s</span></button>' % (
			" on" if k == "thu_banh" else "", "true" if k == "thu_banh" else "false", k, e(t(kk, md))) for k, kk, md in SI_NHU_CAU)
	gat = "".join('<button type="button" role="tab" class="%s" aria-selected="%s" data-si-the="%s">%s</button>' % (
		"on" if k == "dk" else "", "true" if k == "dk" else "false", k, e(t(kk, md)))
		for k, kk, md in (("dn", "bsi_the_dn", "Đã có tài khoản"), ("dk", "bsi769_the_dk", "Quán mới đăng ký")))
	anh = []
	for ka, kc, md in SI_ANH:
		u = t(ka, "")
		if RE_ANH_WEB.fullmatch(u):
			anh.append((ka, u, t(kc, md)))
	khoi_anh = ""
	if anh:
		khoi_anh = '<div class="si-anh-mo%s" data-si-anh="%d">%s</div>' % (" mot" if len(anh) == 1 else "", len(anh), "".join(
			'<figure data-si-anh-khoa="%s"><img src="%s" alt="%s" width="600" height="750" loading="eager" decoding="async"><figcaption>%s</figcaption></figure>' % (
				ka, e(u), e(chu), e(chu)) for ka, u, chu in anh))
	nhom_nc = e(t("bsi769_nhom_nc", "Quý khách cần"))
	ra = ['<div class="si"><main class="wrap si-main si-ngoai" id="siNgoai"><div class="si-dau">',
		'<a class="si-logo" href="/"><img src="%s" alt="%s" width="78" height="32"></a>' % (LOGO, e(t("dat_banh_913466c0d", "The Vagabond Pâtisserie"))),
		'<button type="button" class="si-dn-dau" data-si-mo-dn="1">%s</button></div>' % e(t("bsi769_mo_dn", "Đăng nhập đặt sỉ")),
		'<section class="si-mo-dau" id="siMoDau"><p class="si-ks">%s</p>' % e(t("bsi_khach_si", "Khách sỉ")),
		'<h1 class="si-h1-mo">%s</h1>' % e(t("bsi769_h1", "Croissant bơ Échiré cho quán cà phê")),
		'<p class="si-dan">%s</p>' % e(t("bsi769_dan", "Vỏ giòn, ruột tách lớp, thơm bơ Échiré AOP. Quý khách có thể đăng ký thử bánh trước khi chọn món cho quán.")),
		khoi_anh,
		'<ul class="si-buoc">%s</ul>' % "".join("<li>%s</li>" % e(t(k, md)) for k, md in SI_BUOC),
		'<div class="si-nut-mo"><button type="button" class="si-btn" data-si-thu-banh="1">%s</button>' % e(t("bsi769_nut_thu", "Đăng ký thử bánh")),
		'<button type="button" class="si-btn2" data-si-bang-gia="1">%s</button></div></section>' % e(t("bsi769_nut_gia", "Nhận bảng giá")),
		'<section class="si-cua" id="siCua"><div class="si-gat" role="tablist">%s</div>' % gat,
		'<form class="si-dk" id="siDangKy">',
		'<div class="si-nhom"><p class="si-lbl">%s</p><div class="si-o-luoi" role="radiogroup" aria-label="%s">%s</div></div>' % (nhom_nc, nhom_nc, o_chon_nc()),
		'<div class="si-nhom"><p class="si-lbl">%s</p>' % e(t("bsi_nhom_quan", "Về quán")),
		o_khung(t("bsi_dk_ten", "Tên quán hoặc công ty"), '<input value="" name="si_dk_ten_quan" maxlength="140" autocomplete="organization" placeholder="%s">' % e(t("bsi_dk_ten_vd", "Ví dụ: Café Lá Me"))),
		'<div class="si-o-luoi" role="radiogroup" aria-label="%s">%s</div></div>' % (e(t("bsi_dk_loai", "Loại hình")), o_chon(SI_LOAI_HINH, "loai", True)),
		'<div class="si-nhom"><p class="si-lbl">%s</p>' % e(t("bsi_nhom_lien_he", "Liên hệ")),
		o_khung(t("bsi_dk_sdt", "Số Zalo"), '<input value="" name="si_dk_sdt" type="tel" inputmode="tel" autocomplete="tel" placeholder="%s">' % e(t("bsi_dk_sdt_vd", "09xx xxx xxx"))),
		'<p class="si-goi-y">%s</p>' % e(t("bsi_dk_sdt_goi_y", "Dùng số này để đăng nhập sau này, không cần mật khẩu.")),
		'</div><div class="si-nhom"><p class="si-lbl">%s</p><p class="si-goi-y">%s</p>' % (e(t("bsi_nhom_nhu_cau", "Nhu cầu")), e(t("bsi_dk_luong", "Dự kiến mỗi tuần"))),
		'<div class="si-o-luoi ba" role="radiogroup" aria-label="%s">%s</div>' % (e(t("bsi_dk_luong", "Dự kiến mỗi tuần")), o_chon(SI_LUONG, "luong", False)),
		o_khung(t("bsi_dk_ghi_chu", "Ghi chú"), '<textarea rows="2" maxlength="500" name="si_dk_ghi_chu" placeholder="%s"></textarea>' % e(t("bsi_dk_ghi_chu_vd", "Món quan tâm, giờ giao mong muốn")), phu),
		'</div><button class="si-btn" type="submit" data-si-gui-dk="1">%s</button>' % e(t("bsi_dk_gui", "Gửi đăng ký")),
		'<p class="si-note">%s</p></form></section>' % e(t("bsi769_note_thu", "Sales nhắn Zalo để trao đổi mẫu bánh và lịch phù hợp.")),
		'<section class="si-vi-sao"><p class="si-lbl">%s</p><ol class="si-ly-do">%s</ol></section>' % (e(t("bsi_vi_sao", "Vì sao chọn Vagabond")),
			"".join("<li><b>0%d</b><span>%s</span></li>" % (i + 1, e(t(k, md))) for i, (k, md) in enumerate(SI_LY_DO))),
		'<div class="si-hoi"><span>%s</span><a class="si-zalo" href="%s" target="_blank" rel="noopener noreferrer"><img src="%s" alt="" width="30" height="30"><span>%s</span></a></div></main>' % (
			e(t("bsi_hoi_them", "Cần hỏi thêm?")), e(zalo), SI_ZALO_ANH, e(t("nut_zalo", "Zalo"))),
		chan_trang(nd, t, bay or datetime.datetime.now(), cau_hinh=ch, si=True), "</div>"]
	return "".join(ra) + the_moi(_moi_nd(nd, t, (), None, {"si": 1, "thong_tin": (nd or {}).get("thong_tin") or {}, "chinh_sach": (ch or {}).get("chinh_sach") or []}))


# ---------------------------------------------------------------- chọn màn theo đường dẫn
# ---------------------------------------------------------------- cuối trang và chân trang (v728)
# Anh Việt 07/12/2026: chân trang in sẵn link Facebook, Instagram, TikTok, chỉ đường của tiệm. Chép
# chan-trang.js ChanTrang ở NHỊP ĐẦU của Vue (cấu hình trang chưa về: chưa có dòng miễn phí giao và
# mục Chính sách), cộng các khối Marketing đặt cuối trang (hỏi đáp), để Vue dựng xong không xê dịch.
TAGLINE = "Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015"
TAGLINE_DONG = ("Nhà sáng tạo bánh ngọt", "tại Sài Gòn từ 2015")
ZALO_GOC = "https://zalo.me/thevagabondsaigon"
RE_LINK_HTTPS = re.compile(r"^https://[^\s/@\\]+(/|$)")
RE_EMAIL = re.compile(r"^[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="%s" stroke="%s" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
BIEU_TUONG_MXH = {
	"instagram": _SVG % ("none", "currentColor", '<rect x="3.5" y="3.5" width="17" height="17" rx="5"></rect><circle cx="12" cy="12" r="4"></circle><circle cx="17" cy="7" r="0.9" fill="currentColor" stroke="none"></circle>'),
	"facebook": _SVG % ("currentColor", "none", '<path d="M13.5 21v-7.2h2.6l.4-3h-3V8.9c0-.9.3-1.5 1.5-1.5h1.6V4.7c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H7.9v3h2.6V21z"></path>'),
	"zalo": '<span class="ctr-mxh-chu" aria-hidden="true">Zalo</span>',
	"tiktok": _SVG % ("none", "currentColor", '<path d="M14 3.5v11.2a3.6 3.6 0 1 1-3.6-3.6"></path><path d="M14 3.5c.4 2.7 2.2 4.4 5 4.6"></path>'),
}


def link_hop_le(u):
	"""thuan.js linkHopLe: chỉ link https không có khoảng trắng."""
	u = str(u or "")
	return u if RE_LINK_HTTPS.match(u) and not re.search(r"\s", u) else ""


def link_zalo_oa(u):
	"""chu.js linkZaloOa: link Zalo theo số điện thoại thì bỏ (web không đưa số)."""
	l = link_hop_le(u)
	if not l:
		return ""
	m = re.match(r"^https://([^/?#]+)([^?#]*)", l)
	if m and re.match(r"^(www\.)?zalo\.me$", m.group(1), re.I) and re.match(r"^/\+?[0-9]{8,12}/?$", m.group(2) or "/"):
		return ""
	return l


def mang_xa_hoi(lh):
	"""chan-trang.js mangXaHoi: mạng xã hội có link hợp lệ ở thẻ Liên hệ, đúng thứ tự mẫu."""
	o = lh or {}
	ra = []
	for k, ten in (("instagram", "Instagram"), ("facebook", "Facebook"), ("zalo", "Zalo"), ("tiktok", "TikTok")):
		url = ((link_zalo_oa(o.get(k)) or ZALO_GOC) if link_hop_le(o.get(k)) else "") if k == "zalo" else link_hop_le(o.get(k))
		if url:
			ra.append({"k": k, "ten": ten, "url": url})
	return ra


def cua_hang_hien(nd):
	"""noi-dung.js cuaHangHien."""
	ds = ((nd or {}).get("thong_tin") or {}).get("cua_hang")
	return [c for c in (ds if isinstance(ds, list) else []) if c and c.get("hien") and c.get("dia_chi")]


def chan_trang(nd, t, bay, co_mua=False, cau_hinh=None, si=False):
	"""chan-trang.js ChanTrang lúc Vue vừa dựng: lời mời, thương hiệu và mạng xã hội, cửa hàng (địa
	chỉ, giờ mở cửa, chỉ đường), liên hệ, các mục mua bánh, cam kết, pháp nhân. si: trang Bánh sỉ, bỏ các câu chỉ đúng cho đơn lẻ."""
	lh = (nd or {}).get("lien_he") or {}
	mxh = mang_xa_hoi(lh)
	email = str(lh.get("email") or "").strip()
	email = email if RE_EMAIL.match(email) else ""
	zalo = link_zalo_oa(lh.get("zalo")) or ZALO_GOC
	cau = t("tagline_tiem", TAGLINE)
	dong = TAGLINE_DONG if cau == TAGLINE else (cau,)

	def muc(k, ten, con, id_, mo=False):
		return ('<section class="ctr-muc ctr-%s%s" data-muc="%s"><h3 class="ctr-h">%s</h3><button class="ctr-mo" type="button" aria-expanded="%s" aria-controls="%s">'
			'<span>%s</span><i class="ctr-dau" aria-hidden="true"></i></button><div class="ctr-than" id="%s">%s</div></section>') % (
			k.replace("_", "-"), " mo" if mo else "", k, e(ten), "true" if mo else "false", id_, e(ten), id_, con)
	chi_duong = t("cua_hang_chi_duong", "Chỉ đường") + " ›"
	ch = "".join('<div class="ctr-ch" data-cua-hang="%s"><b>%s</b><p>%s</p>%s%s</div>' % (e(c.get("id")), e(c.get("ten")), e(c.get("dia_chi")),
		'<p class="ctr-gio">%s</p>' % e(c["gio_mo_cua"]) if c.get("gio_mo_cua") else "",
		'<a class="ctr-chi-duong" href="%s" target="_blank" rel="noopener">%s</a>' % (e(c["chi_duong"]), e(chi_duong)) if link_hop_le(c.get("chi_duong")) else "") for c in cua_hang_hien(nd))
	ch += '<div class="ctr-bep" id="ctrBep"><p class="ctr-bep-h">%s</p><p>%s</p></div>' % (e(t("ct667_bep_tieu_de", "Bếp trung tâm")), e(t("ct667_bep_dia_chi", "307/1 Nguyễn Văn Trỗi, Phường Tân Sơn Hoà")))
	mua = [("today", t("mm_banh_o_hom_nay", "Bánh ổ hôm nay"), "/"), ("order", t("mm_dat_banh_o_truoc", "Đặt bánh ổ trước"), "/dat-truoc")]
	if co_mua:
		mua.append(("season", t("mm_dat_banh_cua_mua", "Đặt bánh của mùa"), "/in-season"))
	mua += [("uu_dai", t("tab_uu_dai", "Ưu đãi"), "/uu-dai"), ("", t("mm_blog", "Blog"), "/blog"), ("", t("nut_thanh_vien", "Thành viên"), "/thanh-vien"),
		("", t("ct630_banh_si", "Bánh sỉ cho quán"), "/banh-si"), ("tuyen_dung", t("tab_tuyen_dung", "Tuyển dụng"), "/tuyen-dung")]
	# ch: phần cấu hình trang mà chân trang dùng (mốc miễn phí giao, bán kính, các trang chính sách đang hiện).
	cfg = cau_hinh or {}
	try:
		mien_phi, km = float(cfg.get("mien_phi_tu") or 0), float(cfg.get("mien_phi_km") or 0)
	except (TypeError, ValueError):
		mien_phi, km = 0, 0
	if si:
		cam_ket = [(t("ct630_gtgt", "Giá đã gồm thuế GTGT"), "")]
	elif mien_phi > 0:
		cam_ket = [(t("ct630_gtgt", "Giá đã gồm thuế GTGT"), ""), ((t("ct675_mien_phi_km", "Miễn phí giao cho đơn từ {tien} trong bán kính {km} km", {"tien": tien_vn(mien_phi), "km": "%g" % km})
			if km > 0 else t("ct630_mien_phi", "Miễn phí giao cho đơn từ {tien}", {"tien": tien_vn(mien_phi)})), "fNotePhi")]
	else:
		cam_ket = [(t("dat_banh_8b550092a", "Giá đã gồm thuế GTGT, chưa gồm phí vận chuyển"), "fNotePhi")]
	hop = cfg.get("mien_phi_hop")
	if hop and not si:
		cam_ket.append((cau_hop(hop, t), "fMpHop"))
	cam_ket.append((t("ct630_hoa_don", "Xuất hoá đơn điện tử theo yêu cầu"), ""))
	if not si:
		cam_ket.append((t("dat_banh_4c203e5ec", "Giá và tồn kho thay đổi theo mùa và nguyên liệu nhập khẩu"), ""))
	cs = [c for c in (cfg.get("chinh_sach") if isinstance(cfg.get("chinh_sach"), list) else []) if c and re.match(r"^/[a-z-]+$", str(c.get("duong") or ""))]
	ten_cs = t("dat_banh_e9ba7dd58", "Chính sách")
	ten_mua = t("ct630_mua_banh", "Mua bánh")
	return "".join(['<footer class="ctr" id="chanTrang"><div class="wrap ctr-khung">',
		'<section class="ctr-moi" aria-labelledby="ctrMoiH"><h2 class="ctr-moi-h" id="ctrMoiH">%s<em>%s</em></h2>' % (e(t("ct630_moi_tieu_de", "Cùng ngồi lại")), e(t("ct630_moi_phu", "Bánh mới mỗi sáng"))),
		'<div class="ctr-moi-nut"><a class="ctr-nut ctr-nut-chinh" id="ctrChonBanh" href="/">%s</a><a class="ctr-nut ctr-nut-vien" href="/dat-ban" id="ctrDatBan">%s</a></div></section>' % (
			e(t("ct630_chon_banh", "Chọn bánh")), e(t("nut_dat_ban", "Đặt bàn"))),
		'<div class="ctr-luoi"><div class="ctr-thuong-hieu"><img class="ctr-logo" src="%s" alt="%s"><p class="ctr-cau" aria-label="%s">%s</p>' % (
			LOGO, e(t("dat_banh_913466c0d", "The Vagabond Pâtisserie")), e(cau), "".join('<span class="ctr-cau-dong" aria-hidden="true">%s</span>' % e(d) for d in dong)),
		('<nav class="ctr-mxh" id="ctrMxh" aria-label="%s">%s</nav>' % (e(t("ct630_mxh", "Mạng xã hội")), "".join(
			'<a class="ctr-mxh-nut" href="%s" target="_blank" rel="noopener noreferrer" data-mxh="%s" aria-label="%s" title="%s">%s</a>' % (e(x["url"]), x["k"], x["ten"], x["ten"], BIEU_TUONG_MXH[x["k"]]) for x in mxh))) if mxh else "",
		'</div>', muc("cua_hang", t("ct630_cua_hang", "Cửa hàng"), ch, "ctrCuaHang", True),
		muc("lien_he", t("ct630_lien_he", "Liên hệ"), '<div id="fLienHe"><a class="ctr-zalo" href="%s" target="_blank" rel="noopener noreferrer" aria-label="%s"><img src="/assets/vagabond/web_order/logo-kenh/zalo.png" alt="" width="28" height="28"><span>%s</span></a>%s</div>' % (
			e(zalo), e(t("mm_zalo_nhan", "Mở chat Zalo của The Vagabond")), e(t("nut_zalo", "Zalo")), '<a href="mailto:%s">%s</a>' % (e(email), e(email)) if email else ""), "ctrLienHe"),
		muc("mua", ten_mua, '<nav class="ctr-ds" aria-label="%s">%s</nav>' % (e(ten_mua), "".join('<a href="%s"%s>%s</a>' % (h_, ' data-tab="%s"' % k if k else "", e(ten)) for k, ten, h_ in mua)), "ctrMua"),
		'</div><ul class="ctr-cam-ket" id="ctrCamKet">%s</ul>' % "".join('<li%s><i aria-hidden="true">✓</i>%s</li>' % (' id="%s"' % i if i else "", e(c)) for c, i in cam_ket),
		'<div class="ctr-day"><div class="ctr-phap-ly" id="fPhapNhan"><p><span>© %s %s</span><span class="ctr-cham" aria-hidden="true"> · </span><span>%s</span></p><p>%s</p></div></div>' % (
			bay.strftime("%Y"), e(t("dat_banh_15f2c7f29", "Công ty TNHH Patisserie Vagabond")), e(t("dat_banh_2085c9658", "Mã số thuế 0318561568")),
			e(t("dat_banh_2f7b911ea", "Cửa hàng Sài Gòn: 9 Trần Cao Vân, Phường Sài Gòn (Quận 1 cũ), TP. Hồ Chí Minh"))),
		'</div></footer>']).replace('</div></div></div></footer>', '</div>%s</div></div></footer>' % (muc("chinh_sach", ten_cs, '<nav class="ctr-cs" id="fChinhSach" aria-label="%s">%s</nav>' % (
			e(ten_cs), "".join('<a href="%s">%s</a>' % (e(c["duong"]), e(c.get("ten"))) for c in cs)), "ctrChinhSach") if cs else ""))


def them_cuoi_trang(trang_html, nd, bay, co_mua=False, ch=None):
	"""Chèn khối cuối trang và chân trang vào trước thẻ dữ liệu mồi của một màn đã in sẵn, và bổ sung
	dữ liệu mồi (khối cuối trang, cửa hàng, nhãn của chân trang) để Vue dựng ra đúng phần vừa in."""
	dau = '<script type="application/json" id="%s">' % ID_MOI
	i = trang_html.rfind(dau)
	if i < 0:
		return trang_html
	t = _chu(nd)
	cuoi = '<div data-vgb-vi-tri="cuoi_trang" aria-label="%s">%s</div>%s' % (e(t("dat_banh_b69802262", "Câu chuyện Vagabond")), _khoi_vi_tri(nd, "cuoi_trang", bay), chan_trang(nd, t, bay, co_mua, ch))
	j = trang_html.index("</script>", i)
	moi = json.loads(trang_html[i + len(dau):j])
	moi["nhan"] = dict(moi.get("nhan") or {}, **t.da_dung)
	if "khoi" in moi:
		da = set(id(k) for k in moi["khoi"])
		co = set(str(k.get("id")) for k in moi["khoi"])
		moi["khoi"] = moi["khoi"] + [k for k in (nd or {}).get("khoi") or [] if k.get("loai") not in LOAI_RIENG and (k.get("vi_tri") or "cuoi_trang") == "cuoi_trang"
			and id(k) not in da and str(k.get("id")) not in co]
	moi.setdefault("thong_tin", (nd or {}).get("thong_tin") or {})
	return trang_html[:i] + cuoi + the_moi(moi) + trang_html[j + len("</script>"):]


def chuan_duong(duong):
	d = "/".join(x for x in str(duong or "").split("?")[0].split("/") if x)
	return "/" if d in ("", "banh") else "/" + d


def html_trang(duong, nguon, bay=None, duong_mon=None):
	"""THUẦN: HTML in sẵn của một đường dẫn, hoặc rỗng nếu màn đó không in sẵn. nguon là ba hàm
	đọc dữ liệu {"ton", "mua", "nd"} (đúng các hàm trang đang gọi); duong_mon(khoa) trả link
	trang /mon của một bánh theo mùa. v728: mọi màn của trang đặt bánh có thêm khối cuối trang và
	chân trang (trang Bánh sỉ tự in chân trang trong html_banh_si, không có khối cuối trang)."""
	d = chuan_duong(duong)
	bay = bay or datetime.datetime.now()
	nho, goc = {}, nguon

	def mot_lan(k):
		def doc():
			if k not in nho:
				nho[k] = goc[k]()
			return nho[k]
		return doc
	nguon = {k: mot_lan(k) for k in goc}
	ra = _html_man(d, nguon, bay, duong_mon) if d != "/banh-si" else html_banh_si(nguon["nd"](), bay, _ch(nguon))
	if not ra or d == "/banh-si":
		return ra
	# Chân trang có mục Đặt bánh của mùa khi đang có mùa (đúng trạng thái của trang sau khi nạp xong).
	try:
		co_mua = bool((nguon["mua"]() or {}).get("co")) if "mua" in nguon else False
	except Exception:
		co_mua = False
	return them_cuoi_trang(ra, nguon["nd"](), bay, co_mua, _ch(nguon))


def _ch(nguon):
	"""Cấu hình của chân trang; đọc hỏng thì chân trang vẫn in, thiếu phần đó."""
	try:
		return nguon["ch"]() if "ch" in nguon else None
	except Exception:
		return None


def _html_man(d, nguon, bay, duong_mon):
	if d in ("/", "/banh-co-san-hom-nay"):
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
	# v728: trang một bánh, một ưu đãi, một vị trí tuyển.
	if d.count("/") == 2 and d.split("/")[1] in ("banh", "uu-dai", "tuyen-dung"):
		muc, khoa = d.split("/")[1], unquote(d.split("/")[2])
		if muc == "banh":
			return html_banh_chi_tiet(nguon["ton"](), nguon["nd"](), khoa, bay)
		return html_muc_chi_tiet(muc.replace("-", "_"), nguon["nd"](), khoa, bay)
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


def _cau_hinh_chan_trang():
	"""Phần của don_web.cau_hinh_web mà chân trang dùng (không đọc cả cấu hình: bảng phường, cổng thẻ)."""
	from vagabond import don_web, mien_phi_km, noi_dung_web

	return {"mien_phi_tu": don_web.nguong_mien_phi(), "mien_phi_km": mien_phi_km.doc(), "mien_phi_hop": mien_phi_km.hop_dang_ap(), "chinh_sach": noi_dung_web.chinh_sach_dang_hien()}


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

		ra = html_trang(d, {"ton": kiem_banh.co_the_ban_hom_nay, "mua": mua_vu.hang_theo_mua, "nd": noi_dung_web.cong_khai, "ch": _cau_hinh_chan_trang},
			frappe.utils.now_datetime(), _duong_mon)
	except Exception:
		frappe.log_error(title="Trang %s: không dựng được nội dung in sẵn" % d[:60], message=frappe.get_traceback())
		return ""
	try:
		frappe.cache().set_value(khoa, ra, expires_in_sec=SONG_DEM_GIAY)
	except Exception:
		pass
	return ra


def duong_chi_tiet(nguon, bay=None):
	"""THUẦN: đường của mọi trang chi tiết khách đang mở được: /banh/<bánh> (bánh đang có ở màn Có sẵn
	hôm nay hoặc Đặt bánh trước), /uu-dai/<mã>, /tuyen-dung/<mã>. Cho sơ đồ trang và IndexNow."""
	bay = bay or datetime.datetime.now()
	hn = bay.strftime("%Y-%m-%d")
	ra = []
	dm = danh_muc(nguon["ton"]())
	for c in dm["cakes"]:
		co = any((dm["hom_nay"].get(s["id"]) or 0) > 0 or (dm["truoc"].get(s["id"]) or 0) > 0 for s in c["sizes"])
		if co and not c.get("chi_dot") and slug(c["k"]):
			ra.append("/banh/" + slug(c["k"]))
	for k in (nguon["nd"]() or {}).get("khoi") or []:
		if k.get("loai") == "uu_dai" and khach_thay(k, hn) and k.get("id"):
			ra.append("/uu-dai/" + quote(str(k["id"]), safe=""))
		elif k.get("loai") == "tuyen_dung" and khach_thay(k, hn) and k.get("ma"):
			ra.append("/tuyen-dung/" + quote(str(k["ma"]), safe=""))
	da = set()
	return [d for d in ra if not (d in da or da.add(d))]


def duong_chi_tiet_that():
	"""Các trang chi tiết đang mở trên site (duong_chi_tiet với dữ liệu thật). Đọc hỏng thì trả rỗng."""
	try:
		import frappe
		from vagabond import kiem_banh, noi_dung_web

		return duong_chi_tiet({"ton": kiem_banh.co_the_ban_hom_nay, "nd": noi_dung_web.cong_khai}, frappe.utils.now_datetime())
	except Exception:
		try:
			import frappe

			frappe.log_error(title="Sơ đồ trang: không đọc được các trang chi tiết", message=frappe.get_traceback())
		except Exception:
			pass
		return []


def seo_trang(duong):
	"""Title, mô tả, H1, dữ liệu Product của một trang chi tiết (seo_chi_tiet), hoặc None. Không theo
	công tắc in sẵn: title và mô tả riêng luôn có. Nhớ 60 giây; đọc hỏng thì trang giữ title chung."""
	d = chuan_duong(duong)
	if d.count("/") != 2 or d.split("/")[1] not in ("banh", "uu-dai", "tuyen-dung"):
		return None
	import frappe

	khoa = KHOA_DEM + "seo" + d
	try:
		c = frappe.cache().get_value(khoa)
		if isinstance(c, dict):
			return c or None
	except Exception:
		pass
	try:
		from vagabond import kiem_banh, noi_dung_web

		nd = noi_dung_web.cong_khai()
		seo_the = None
		if d.startswith("/banh/"):
			try:
				from vagabond import banh_web

				seo_the = banh_web.seo_theo_ma()
			except Exception:
				seo_the = None
		ra = seo_chi_tiet(d, {"ton": kiem_banh.co_the_ban_hom_nay, "nd": lambda: nd}, frappe.utils.now_datetime(), nd.get("nhan") or {}, seo_the)
	except Exception:
		frappe.log_error(title="Trang %s: không dựng được title, mô tả riêng" % d[:60], message=frappe.get_traceback())
		return None
	try:
		frappe.cache().set_value(khoa, ra or {}, expires_in_sec=SONG_DEM_GIAY)
	except Exception:
		pass
	return ra


def in_season():
	"""Giữ tên của v714: HTML in sẵn của màn In season."""
	return trang("/in-season")
