# -*- coding: utf-8 -*-
"""In sẵn nội dung trang đặt bánh trong HTML máy chủ trả về (anh Việt 04/12/2026).

Trang đặt bánh dựng bằng JS nên máy tìm kiếm và trợ lý AI không chạy JS chỉ nhận
được một trang rỗng. Mô đun này dựng sẵn phần khách thấy đầu tiên của màn In
season (đầu trang, tên mùa, hạn đặt, lịch nhận, các thẻ bánh có tên, giá, ảnh,
đường link) đặt vào trong #app. Khi Vue dựng xong, bản của Vue thay vào.

Hai luật:
  1. Thẻ, lớp, chữ CHÉP đúng khuôn màn In season trong public/web_vue/banh/mau.js
     và các phép thuần trong public/web_vue/kho/thuan.js, để CSS đã duyệt áp y
     nguyên và lúc Vue thay vào trang không giật. Sửa khuôn bên đó thì sửa cả đây
     (ca thu_in_san_714 so từng lớp và từng câu mặc định).
  2. Dữ liệu lấy từ ĐÚNG hàm trang đang gọi (mua_vu.hang_theo_mua, nội dung đã
     xuất bản của Biên tập web). Nội dung in sẵn là nội dung khách thấy, không có
     chữ nào dành riêng cho máy.

Có công tắc "In sẵn nội dung trang bánh theo mùa" ở Cài đặt Vagabond: tắt là
trang về cách chạy cũ ngay, không cần deploy.
"""
import datetime
import html
import json
import math
from urllib.parse import quote

# Chép từ public/web_vue/kho/thuan.js, du-lieu.js, chu.js.
NGUONG_TON = 10
LOAI_MUA_CO_LUAT = ("panettone", "buche")
THU = ("Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật")  # date.weekday(): 0 là thứ 2
DT_GOC, DT_SO_GOC = "0931 224 334", "0931224334"
LOGO = "/assets/vagabond/web_order/logo-trang.png"
GOI = ("M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3"
	"a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.2a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7"
	"a2 2 0 0 1 1.7 2Z")
# Chiều cao vành chuyển mục: vanh.js lấy 150 px nhân hệ số co giãn theo bề ngang
# (1 ở 390 px, trần 1,45). Giữ đúng chỗ để các thẻ bánh không nhảy khi vành hiện.
CAO_VANH = "clamp(150px,38.4615vw,218px)"
# Các màn có đường sạch, cho máy tìm kiếm lần theo (cùng danh sách với chân trang).
MUC = (("/", "tab_today", "Có sẵn hôm nay"), ("/dat-truoc", "tab_order", "Đặt bánh trước"), ("/in-season", "tab_season", "In season"),
	("/uu-dai", "tab_uu_dai", "Ưu đãi"), ("/tuyen-dung", "tab_tuyen_dung", "Tuyển dụng"))
SO_ANH_TAI_NGAY = 2
KHOA_DEM, SONG_DEM_GIAY = "vgb_in_san_mua", 60
ID_MOI = "vgb-in-san"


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


def chu_thu_mua(thu):
	return ", ".join("Chủ nhật" if x == 8 else "thứ %s" % x for x in thu or [])


def _chu(nd):
	"""Hàm t(khoá, mặc định, thay) của chu.js: nhãn Marketing đã xuất bản thắng câu mặc định."""
	nhan = (nd or {}).get("nhan") or {}
	lh = (nd or {}).get("lien_he") or {}
	dt = lh.get("dien_thoai") or ""
	da_dung = {}

	def t(khoa, mac_dinh, thay=None):
		n = nhan.get(khoa)
		if isinstance(n, str) and n.strip():
			da_dung[khoa] = n
		chu = n if isinstance(n, str) and n.strip() else mac_dinh
		chu = str(chu or "")
		for k, v in (thay or {}).items():
			chu = chu.replace("{%s}" % k, str(v))
		return chu.replace(DT_GOC, dt) if dt and dt != DT_GOC else chu
	t.da_dung = da_dung
	return t


def _t_mon(nd, ma, truong, mac_dinh):
	"""tMon của chu.js: chữ Marketing ghi cho từng mã ở Nội dung bánh."""
	x = ((nd or {}).get("san_pham") or {}).get(ma) or {}
	chu = x.get(truong)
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


def the_mua(g, nd, t):
	"""app.js monMua: chữ của một thẻ bánh mùa vụ."""
	sizes = g.get("sizes") or []
	ma = sizes[0].get("ma") if sizes else ""

	def tinh(z):
		return t("dat_banh_053152152", "Tạm hết") if z.get("het") else nhan_ton(z.get("con"),
			t("dat_banh_3556aabb5", "bánh") if g.get("loai") else t("dat_banh_d2cd4ec77", "phần"), t)
	chips = []
	for z in sizes:
		if len(sizes) > 1 and z.get("nhan"):
			chu = z["nhan"] + " · " + tinh(z) if z.get("het") else z["nhan"]
		else:
			chu = tinh(z)
		chips.append({"has": not z.get("het"), "chu": chu})
	return {"khoa": g.get("khoa") or "", "ten": _t_mon(nd, ma, "ten", g.get("ten")), "anh": g.get("anh") or "", "het": bool(g.get("het")),
		"mo_ta": "" if g.get("gop") else _t_mon(nd, ma, "mo_ta", g.get("ruot")), "tu": len(sizes) > 1,
		"gia": tien_vn(g.get("gia_tu") or 0), "chips": chips}


def html_mua(d, nd=None, bay=None):
	"""THUẦN: HTML in sẵn của màn In season. d là kết quả mua_vu.hang_theo_mua(), nd
	là nội dung đã xuất bản (noi_dung_web.cong_khai()), bay là giờ hiện tại của tiệm.
	Không có mùa đang chạy thì trả chuỗi rỗng (trang chạy như cũ)."""
	d = d or {}
	nhom = nhom_mua(d)
	if not d.get("co") or not nhom:
		return ""
	bay = bay or datetime.datetime.now()
	t = _chu(nd)
	lh = (nd or {}).get("lien_he") or {}
	tel_chu = lh.get("dien_thoai") or DT_GOC
	tel_so = "".join(c for c in str(lh.get("dien_thoai_so") or lh.get("dien_thoai") or "") if c.isdigit() or c == "+") or DT_SO_GOC
	ra = ['<header><div class="wrap hd">',
		'<div class="hd-left"><a href="/" aria-label="%s"><img class="logo" src="%s" alt="%s"></a></div>' % (
			e(t("dat_banh_86376d53a", "Về trang chủ")), LOGO, e(t("dat_banh_913466c0d", "The Vagabond Pâtisserie"))),
		'<a class="hd-phone" href="tel:%s"><svg viewBox="0 0 24 24"><path d="%s"/></svg>%s</a>' % (e(tel_so), GOI, e(tel_chu)),
		'<nav class="dich-vu" aria-label="%s"><a href="/dat-ban">%s</a><a href="/banh-si">%s</a><a href="/thanh-vien">%s</a></nav>' % (
			e(t("dat_banh_2c5093996", "Dịch vụ")), e(t("nut_dat_ban", "Đặt bàn")), e(t("nut_khach_si", "Khách sỉ")), e(t("nut_thanh_vien", "Thành viên"))),
		'</div></header>',
		'<p class="ngay-ban" id="ngayBan">%s, %s</p>' % (THU[bay.weekday()], dmy(bay)),
		# Danh sách mục cho máy đọc và bàn phím, cùng lớp ẩn khỏi mắt mà vành đang dùng
		# (vanh-ds); khung vành giữ đúng chiều cao để phần dưới không nhảy.
		'<div class="vanh-khung"><nav class="tabs vanh-ds" aria-label="%s">%s</nav><div class="vanh" aria-hidden="true" style="height:%s"></div></div>' % (
			e(t("vanh_nhan", "Các mục của trang")),
			"".join('<a href="%s"%s>%s</a>' % (duong, ' aria-current="page"' if duong == "/in-season" else "", e(t(khoa, mac))) for duong, khoa, mac in MUC),
			CAO_VANH),
		'<main id="season"><section class="wrap"><div class="mua-hd">',
		'<div class="meta"><span class="num" id="muaSo"><span>%s</span></span></div>' % e(t("dat_banh_323acda9d", "00 / In season")),
		'<h1 class="h1" id="muaTen">%s</h1>' % e(d.get("ten_mua") or t("dat_banh_d7e8f3298", "Hàng theo mùa")),
		'<div class="mua-han" id="muaHan">%s</div>' % e(han_mua(d, bay, t))]
	luat = luat_tab_mua(d, t)
	if luat:
		ra.append('<div class="mua-luat" id="muaLuat">%s</div>' % e(luat))
	ra.append('</div><div class="grid" id="muaLuoi">')
	for i, g in enumerate(nhom):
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
		ra.append('<div class="c-go">%s</div></div></a></div>' % e(t("dat_banh_00b018c50", "Xem chi tiết →")))
	ra.append('</div></section></main>')
	ra.append(the_moi(d, nd, t.da_dung, nhom))
	return "".join(ra)


def the_moi(d, nd, nhan_da_dung, nhom):
	"""Mồi dữ liệu cho trang: đúng dữ liệu vừa dùng để in sẵn (mùa vụ, các nhãn Marketing
	đã sửa có mặt trên màn này, chữ riêng của các bánh trong mùa, liên hệ), để Vue dựng
	ra y nội dung đang in sẵn ngay từ nhịp đầu. Thiếu nó thì lúc mạng chậm các thẻ bánh
	biến mất vài giây rồi mới hiện lại. Trang vẫn hỏi máy chủ như cũ và lấy số mới nhất."""
	sp = (nd or {}).get("san_pham") or {}
	ma = [z.get("ma") for g in nhom for z in (g.get("sizes") or [])]
	moi = {"mua": d, "nhan": nhan_da_dung, "san_pham": {m: sp[m] for m in ma if m in sp}, "lien_he": (nd or {}).get("lien_he") or None}
	chu = json.dumps(moi, ensure_ascii=False, default=str, separators=(",", ":"))
	# Trong thẻ script: không để lọt "</script", "<!--" hay ký tự ngắt dòng JS.
	chu = chu.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
	return '<script type="application/json" id="%s">%s</script>' % (ID_MOI, chu)


def dang_bat():
	"""Công tắc ở Cài đặt Vagabond. Thêm ?in_san=1 hoặc ?in_san=0 vào đường dẫn để xem
	thử một chiều mà không đổi công tắc. Đọc lỗi (chưa migrate) coi như tắt."""
	try:
		import frappe

		thu = str((getattr(frappe.local, "form_dict", None) or {}).get("in_san") or "")
		if thu in ("0", "1"):
			return thu == "1"
		return bool(int(frappe.db.get_single_value("Vagabond Settings", "web_in_san", cache=True) or 0))
	except Exception:
		return False


def in_season():
	"""HTML in sẵn của màn In season, hoặc rỗng khi công tắc tắt, không có mùa, hoặc
	đọc hỏng (trang chạy như cũ, không bao giờ ngã vì phần in sẵn). Nhớ 60 giây."""
	if not dang_bat():
		return ""
	import frappe

	try:
		c = frappe.cache().get_value(KHOA_DEM)
		if isinstance(c, str):
			return c
	except Exception:
		pass
	try:
		from vagabond import mua_vu, noi_dung_web

		ra = html_mua(mua_vu.hang_theo_mua(), noi_dung_web.cong_khai(), frappe.utils.now_datetime())
	except Exception:
		frappe.log_error(title="Trang /in-season: không dựng được nội dung in sẵn", message=frappe.get_traceback())
		return ""
	try:
		frappe.cache().set_value(KHOA_DEM, ra, expires_in_sec=SONG_DEM_GIAY)
	except Exception:
		pass
	return ra
