# -*- coding: utf-8 -*-
"""v930 Trang theo dõi giao hàng cho khách: phần THUẦN (không chạm Frappe).

Anh Việt 21/12/2026: mỗi đơn giao có một link riêng
delivery.thevagabondpatisserie.com/<mã> gửi khách khi bánh rời tiệm, giao bằng
nhân viên giao hàng của tiệm hay gọi xe Ahamove, GreenSM đều dùng chung link này.

Những điều anh đã chốt khi duyệt ảnh trang (giữ nguyên khi sửa):
  - Ba bước: "The Vagabond đã xác nhận đơn", "Đang vận chuyển", "Đã giao" (anh Việt đổi chữ 31/12/2026).
  - Tên đầy đủ người giao kèm "(Nhân viên giao hàng nội bộ)". Không dùng chữ "shipper".
  - Gọi khách là "quý khách". Không có nút gọi điện cho tiệm.
  - KHÔNG nói còn mấy điểm giao trước đơn này (khách sốt ruột vì thấy đơn mình bị
    xếp sau). Bản đồ chỉ hiện khi đơn là điểm kế tiếp của người giao; chưa tới lượt
    thì chỉ hiện người giao và giờ dự kiến.
  - Mục bánh dùng khung giỏ hàng của web, không hiện giá.
  - Đơn đang trên đường thì không có nút nhắn tiệm (không đổi giờ, địa chỉ được nữa);
    nút "Nhắn The Vagabond qua Zalo" chỉ hiện khi đã giao.
  - Link hết hạn 24 giờ sau khi giao.
"""

import html
import math
import re

MIEN_GIAO = "delivery.thevagabondpatisserie.com"
# Đường dự phòng trên mọi tên miền khách (trước khi DNS delivery chạy, hoặc khi thử).
DAU_DU_PHONG = "theo-doi"

# Mã trong link: 10 ký tự chữ thường và số, bỏ chữ dễ nhầm (0 o 1 l i).
BANG_CHU = "23456789abcdefghjkmnpqrstuvwxyz"
DO_DAI_MA = 10
_MA = re.compile(r"^[%s]{%d}$" % (BANG_CHU, DO_DAI_MA))

GIO_HET_HAN = 24
# Vị trí người giao cũ hơn mốc này thì coi như không có (điện thoại khoá màn, tắt app).
PHUT_VI_TRI_MOI = 10

NHAN_NOI_BO = "(Nhân viên giao hàng nội bộ)"
KENH_NOI_BO = "Shipper nội bộ"
KENH_HANG_XE = ("Ahamove", "GreenSM", "BE", "Grab", "Lalamove")
# Đặt xe trên app của hãng, không có link tài xế: Vận đơn Đang giao nghĩa là Sales đã đặt xe (van_don.gan_shipper).
KENH_TU_DAT = ("BE", "Grab", "Lalamove")
BUOC = ("The Vagabond đã xác nhận đơn", "Đang vận chuyển", "Đã giao")
CHU_NHAN_TIEM = "Xin hãy nhắn tin cho The Vagabond nếu quý khách cần hỗ trợ về đơn hàng."


def tao_ma(rng):
	"""Mã mới. `rng` là hàm nhận số n trả số ngẫu nhiên 0..n-1 (secrets.randbelow)."""
	return "".join(BANG_CHU[rng(len(BANG_CHU))] for _ in range(DO_DAI_MA))


def ma_hop_le(ma):
	return bool(_MA.match(str(ma or "")))


def link(ma):
	return "https://%s/%s" % (MIEN_GIAO, ma)


def _mien(host):
	return str(host or "").split(":")[0].strip().lower()


def ma_tu_duong(host, duong):
	"""(mã, phần) nếu request này là trang theo dõi, None nếu không. THUẦN.

	phần là "" (trang) hoặc "anh" (ảnh giao hàng thành công).
	- Tên miền delivery: /<mã> và /<mã>/anh.
	- Mọi tên miền: /theo-doi/<mã> và /theo-doi/<mã>/anh (đường dự phòng)."""
	p = [x for x in str(duong or "").split("?")[0].strip("/").split("/") if x]
	if p and p[0] == DAU_DU_PHONG:
		p = p[1:]
	elif _mien(host) != MIEN_GIAO:
		return None
	if not p or len(p) > 2 or not ma_hop_le(p[0]):
		return None
	if len(p) == 2 and p[1] != "anh":
		return None
	return (p[0], p[1] if len(p) == 2 else "")


def chuyen_mien_giao(host, duong):
	"""Tên miền delivery chỉ phát trang theo dõi. Đường khác (trừ /api, /assets...)
	thì đưa về trang chủ của tiệm, không để lộ app nội bộ hay Desk. THUẦN.

	Trả địa chỉ đích, hoặc "" nếu cho đi tiếp."""
	if _mien(host) != MIEN_GIAO:
		return ""
	d = "/" + str(duong or "").lstrip("/")
	for x in ("/api/", "/assets/", "/files/", "/socket.io/", "/.well-known/"):
		if d.startswith(x):
			return ""
	if d in ("/favicon.ico", "/robots.txt"):
		return ""
	if ma_tu_duong(host, d):
		return ""
	# v1085: mã của đơn chat (<mã đơn>-<8 ký tự>) mở đúng trang một link của đơn.
	from vagabond import trang_don_thuan

	ma = trang_don_thuan.ma_tu_duong_giao(d)
	return "https://thevagabondpatisserie.com" + (trang_don_thuan.DUONG + "/" + ma if ma else "")


def con_han(trang_thai, giao_luc, bay_gio):
	"""Link còn mở được không. Đã giao thì 24 giờ sau giờ giao; huỷ thì hết ngay."""
	if trang_thai == "Huỷ":
		return False
	if trang_thai != "Đã giao" or not giao_luc:
		return True
	return (bay_gio - giao_luc).total_seconds() < GIO_HET_HAN * 3600


def o_ban_do(vi_tri, bay_gio):
	"""Ô bản đồ từ một vị trí {lat, lng, luc}; None khi không có hoặc đã cũ. THUẦN. Dùng chung cho mọi trang khách."""
	if not vi_tri or not vi_tri.get("luc") or abs((bay_gio - vi_tri["luc"]).total_seconds()) > PHUT_VI_TRI_MOI * 60:
		return None
	return {"lat": round(float(vi_tri["lat"]), 5), "lng": round(float(vi_tri["lng"]), 5), "luc": _gio(vi_tri["luc"])}


def km_giua(a_lat, a_lng, b_lat, b_lng):
	"""Khoảng cách đường chim bay (km), Haversine."""
	r = 6371.0
	p1, p2 = math.radians(a_lat), math.radians(b_lat)
	dp = p2 - p1
	dl = math.radians(b_lng - a_lng)
	h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
	return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def chu_km(km):
	"""2.4 -> "2,4 km"; dưới 1 km -> "dưới 1 km"."""
	if km < 1:
		return "dưới 1 km"
	return ("%.1f km" % km).replace(".", ",")


def la_diem_ke_tiep(ten, cac_don):
	"""Đơn `ten` có phải điểm kế tiếp của người giao không. THUẦN.

	cac_don: các đơn người giao đang chở (đã rời tiệm, chưa giao), mỗi đơn
	{"name", "thu_tu"}. Có thứ tự (thu_tu > 0) thì điểm kế tiếp là đơn thứ tự nhỏ
	nhất. Không có thứ tự thì chỉ coi là kế tiếp khi người giao chỉ còn đúng một
	đơn: đoán sai thì khách thấy người giao đi hướng khác, đúng điều anh muốn tránh."""
	ds = [d for d in cac_don or [] if d.get("name")]
	if not any(d.get("name") == ten for d in ds):
		return False
	if len(ds) == 1:
		return True
	co_tt = [d for d in ds if (d.get("thu_tu") or 0) > 0]
	if len(co_tt) != len(ds):
		return False
	nho = min(d["thu_tu"] for d in co_tt)
	dau = [d for d in co_tt if d["thu_tu"] == nho]
	return len(dau) == 1 and dau[0]["name"] == ten


def ten_ngan(ten):
	"""Chữ cái đầu của tên (chữ cuối trong họ tên Việt) cho vòng tròn ảnh đại diện."""
	p = str(ten or "").strip().split()
	return (p[-1][:1] if p else "?").upper()


def _gio(dt):
	return dt.strftime("%H:%M") if dt else ""


THU = ("Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật")


def _ngay_gio(dt):
	if not dt:
		return ""
	return "%s, %s · %s" % (THU[dt.weekday()], dt.strftime("%d/%m"), dt.strftime("%H:%M"))


def _ngay(d):
	if not d:
		return ""
	return "%s, %s" % (THU[d.weekday()], d.strftime("%d/%m"))


def khung_gio(chu):
	"""'14:00-16:00' -> 'khung giờ 14h - 16h'. Chữ lạ thì giữ nguyên."""
	s = str(chu or "").strip()
	if not s:
		return ""
	m = re.match(r"^(\d{1,2})(?::(\d{2}))?\s*[-\u2013]\s*(\d{1,2})(?::(\d{2}))?$", s)
	if not m:
		return "khung giờ " + s
	def g(h, p):
		return "%sh" % int(h) + (p if p and p != "00" else "")
	return "khung giờ %s - %s" % (g(m.group(1), m.group(2)), g(m.group(3), m.group(4)))


def lich(vd):
	"""Ngày và giờ giao cho hai chip trên trang khách. THUẦN.

	Giờ lẻ dạng "04:00" trong `gio_giao` là giờ Pancake ghi kèm ngày, không phải giờ hẹn khách (31/12/2026: khách
	thấy "khung giờ 04:00" vì ô này còn theo giờ quốc tế). Đơn không có khung thì ghi "Trong ngày", đúng chữ tin Zalo.
	Đơn event ghi đủ ngày và giờ Việt Nam thì hiện giờ đó."""
	s, g = str(vd.get("tag_gio") or "").strip(), str(vd.get("gio_giao") or "").strip()
	if not s:
		m = re.match(r"^\d{4}-\d{2}-\d{2}[ T](\d{2}):(\d{2})", g)
		if m:
			s = "%dh%s" % (int(m.group(1)), m.group(2) if m.group(2) != "00" else "") if m.group(1) + m.group(2) != "0000" else ""
		elif not re.match(r"^\d{1,2}:\d{2}(:\d{2})?$", g):
			s = g
	return {"ngay": _ngay(vd.get("ngay_giao")), "gio": khung_gio(s).replace("khung giờ ", "", 1) or "Trong ngày"}


def dung_trang(vd, mon, bay_gio, ten_nguoi_giao="", vi_tri=None, ke_tiep=False):
	"""Dựng dữ liệu cho trang theo dõi từ một Vận đơn. THUẦN.

	vd: dict các trường Vận đơn (trang_thai, kenh, ma_don, ngay_giao, gio_giao,
	gio_du_kien, dia_chi, lat, lng, roi_bep_luc, giao_luc, anh_giao, tracking_url,
	creation, xac_nhan_luc). mon: [{"ten", "ma_hang", "so_luong", "ghi_chu", "anh"}].
	vi_tri: {"lat", "lng", "luc"} vị trí mới nhất của người giao, hoặc None.
	Trả dict; "het_han" = 1 thì trang chỉ báo link đã hết hạn, không lộ gì của đơn."""
	tt = vd.get("trang_thai") or ""
	if not con_han(tt, vd.get("giao_luc"), bay_gio):
		return {"het_han": 1}
	kenh = vd.get("kenh") or ""
	hang_xe = kenh in KENH_HANG_XE
	da_giao = tt == "Đã giao"
	roi = vd.get("roi_bep_luc")
	# Hãng xe: có tài xế (đã gọi xe xong) là đang vận chuyển.
	dang_chay = not da_giao and (bool(roi) or (hang_xe and bool(vd.get("tracking_url")))
		or (kenh in KENH_TU_DAT and tt == "Đang giao"))

	if da_giao:
		tieu_de = "Bánh đã tới tay quý khách"
		phu = "Giao lúc <b>%s</b> · cảm ơn quý khách đã chọn The Vagabond" % _gio(vd.get("giao_luc"))
	elif dang_chay:
		if hang_xe:
			tieu_de = "Tài xế đang giao bánh"
			phu = "Tài xế %s nhận bánh" % html.escape(kenh) + (" lúc <b>%s</b>" % _gio(roi) if roi else "")
		else:
			tieu_de = "Bánh đang tới chỗ quý khách" if ke_tiep else "Bánh đang trên đường giao"
			du = str(vd.get("gio_du_kien") or "").strip()
			phu = ("Dự kiến tới <b>%s</b>" % html.escape(du)) if du else "Nhân viên giao hàng đã nhận bánh lúc <b>%s</b>" % _gio(roi)
	else:
		tieu_de = "The Vagabond đang\u00a0chuẩn\u00a0bị\u00a0bánh"  # khoảng trắng dính: xuống dòng sau The Vagabond, không cắt đôi "chuẩn bị"
		phu = ""

	buoc = []
	moc = [
		_ngay_gio(vd.get("xac_nhan_luc") or vd.get("creation")),
		("Nhận bánh lúc %s" % _gio(roi)) if roi else ("Tài xế đã nhận đơn" if dang_chay else "Khi bánh rời The Vagabond"),
		("%s · có ảnh giao hàng thành công" % _gio(vd.get("giao_luc")) if vd.get("anh_giao")
			else _gio(vd.get("giao_luc"))) if da_giao else "Ảnh chụp khi trao bánh",
	]
	for i, ten in enumerate(BUOC):
		if da_giao or i == 0:
			k = "xong"
		elif i == 1 and dang_chay:
			k = "dang"
		else:
			k = "cho"
		buoc.append({"ten": ten, "phu": moc[i], "kieu": k})

	the = None
	if da_giao and vd.get("anh_giao"):
		the = {"loai": "anh_giao",
			"phu": "%s, %s trao cho người nhận" % (_gio(vd.get("giao_luc")), ten_nguoi_giao) if ten_nguoi_giao and not hang_xe
				else _gio(vd.get("giao_luc"))}
	elif dang_chay and hang_xe:
		the = {"loai": "hang_xe", "hang": kenh, "link": vd.get("tracking_url") or ""}
		bd = o_ban_do(vi_tri, bay_gio)
		if bd:
			the["ban_do"] = bd
	elif dang_chay and ten_nguoi_giao:
		the = {"loai": "nguoi", "ten": ten_nguoi_giao, "chu_cai": ten_ngan(ten_nguoi_giao), "nhan": NHAN_NOI_BO,
			"phu": "Nhận bánh lúc %s" % _gio(roi) if roi else ""}
		bd = o_ban_do(vi_tri, bay_gio) if ke_tiep else None
		if bd:
			the["ban_do"] = bd
			if vd.get("lat") and vd.get("lng"):
				the["phu"] = "Còn khoảng %s" % chu_km(km_giua(float(vi_tri["lat"]), float(vi_tri["lng"]),
					float(vd["lat"]), float(vd["lng"])))

	ds_mon = []
	for m in mon or []:
		# Chỉ tên và mã (anh Việt 31/12/2026): ghi chú món hay là cả đoạn mô tả bánh, có khi kèm số tiền.
		ds_mon.append({"ten": m.get("ten") or m.get("ma_hang") or "",
			"phu": ("Mã %s" % m["ma_hang"]) if m.get("ma_hang") else "",
			"anh": m.get("anh") or "", "so_luong": _so(m.get("so_luong"))})
	return {
		"het_han": 0,
		"nhan": "Đơn %s · %s" % (vd.get("ma_don") or "", _ngay(vd.get("ngay_giao"))),
		"tieu_de": tieu_de, "phu": phu, "lich": None if da_giao else lich(vd), "buoc": buoc, "the": the, "mon": ds_mon,
		"dia_chi": str(vd.get("dia_chi") or "").strip(),
		"nhan_tiem": 1 if da_giao else 0, "chu_nhan_tiem": CHU_NHAN_TIEM if da_giao else "",
		"lam_moi": 0 if da_giao else 1,
	}


def _so(x):
	try:
		f = float(x or 0)
	except (TypeError, ValueError):
		return ""
	return str(int(f)) if f == int(f) else ("%g" % f).replace(".", ",")
