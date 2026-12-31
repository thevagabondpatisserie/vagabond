# -*- coding: utf-8 -*-
"""v954 Kế hoạch marketing: phần hai của app Marketing (anh Việt 22/12/2026, đề xuất của Marketing).

Vì sao có tệp này
-----------------
Mỗi dịp lễ phải bắt đầu trước ba, bốn tuần: chốt món, brief, chụp, viết bài, mở đặt trước.
Danh sách đó nằm trong đầu từng người nên năm nào cũng có việc trễ. Ở đây có lịch các dịp
(dương lịch, âm lịch, ngày đôi), chọn dịp và mẫu là ra sẵn danh sách việc lùi ngày từ Ngày
chính, mỗi việc một người, một hạn, tới hạn thì nhắc đúng người.

  Không chi tiền:  Đang chạy -> Đã xong
  Có ngân sách:    Chờ giám đốc -> Đang chạy -> Đã xong
                        ^  |
                        |  v
                       Trả lại          (tăng ngân sách khi đang chạy thì giám đốc duyệt lại)

  - Chờ duyệt ngân sách vẫn làm được các việc không tốn tiền; chỉ khoá phần Đã chi.
  - Đã chi là số Marketing tự ghi để so với ngân sách. KHÔNG ghi sổ kế toán; chi tiền thật vẫn
    đi qua Hồ sơ thanh toán, Đề nghị chi như trước.
  - Người lập là người soạn được bài đăng; người được giao việc thấy đúng kế hoạch có việc của
    mình. Quyền đọc một nguồn với brief_thiet_ke._bac.
  - Việc Viết brief, Viết bài nối thẳng sang Brief thiết kế và Bài đăng mạng xã hội.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import math
from datetime import date, timedelta

import frappe

from vagabond.brief_thiet_ke import ngay

from vagabond.bo_loc_luu import dk_sql, tri, tri_sach

DT = "Vagabond Ke Hoach MKT"
DT_VIEC = "Vagabond Ke Hoach MKT Viec"

TT_GD, TT_TRA, TT_CHAY, TT_XONG, TT_HUY = "Chờ giám đốc", "Trả lại", "Đang chạy", "Đã xong", "Đã huỷ"
TT_MO = (TT_GD, TT_TRA, TT_CHAY)
TRANG_THAI = (TT_GD, TT_TRA, TT_CHAY, TT_XONG, TT_HUY)

V_BRIEF, V_BAI = "brief", "bai"
TOI_DA_VIEC = 60
TOI_DA_CHI = 200
TRAN_TIEN = 10 ** 10
MOT_TRANG = 30
SO_NGAY_LICH = 400

# Mẫu việc: (số ngày trước Ngày chính, tên việc, loại). Số âm là sau Ngày chính.
MAU = {
	"letang": ("Dịp tặng quà", "Valentine, 8/3, 20/10, 20/11, Giáng sinh.", (
		(28, "Chốt món chủ lực, hộp quà và ưu đãi", ""), (21, "Chốt hình ảnh, viết brief thiết kế", V_BRIEF), (16, "Chụp ảnh hộp quà", ""),
		(14, "Viết loạt bài gợi ý quà theo người nhận", V_BAI), (12, "Quay video đóng gói quà", ""), (10, "Mở nhận đặt trước trên web", ""),
		(7, "Nhắn khách cũ từng đặt dịp này", ""), (3, "Nhắc hạn đặt cuối, kiểm lịch đăng", ""), (0, "Đăng bài trong ngày, trực tin nhắn", ""),
		(-4, "Báo cáo kết quả", ""))),
	"tet": ("Tết Nguyên đán", "Quà Tết, quà doanh nghiệp và lịch nghỉ.", (
		(45, "Chốt hộp quà Tết và bảng giá doanh nghiệp", ""), (40, "Gửi thư chào quà Tết cho khách công ty", ""), (35, "Viết brief hộp quà, thiệp, phong bì", V_BRIEF),
		(30, "Chụp ảnh hộp quà, phong bì", ""), (25, "Viết loạt bài mở bán", V_BAI), (21, "Quay video câu chuyện món quà Tết", ""),
		(14, "Đăng lịch giao hàng và hạn đặt cuối", V_BAI), (7, "Đăng lịch nghỉ Tết trên mọi kênh", V_BAI), (0, "Đăng lời chúc năm mới", ""),
		(-5, "Đăng bài mở cửa lại", V_BAI), (-10, "Báo cáo mùa Tết", ""))),
	"ramat": ("Ra mắt bánh mới", "Từ lúc chốt tên bánh tới tuần đầu lên kệ.", (
		(21, "Chốt tên, câu chuyện, giá và ngày lên kệ", ""), (17, "Viết brief poster và ảnh web", V_BRIEF), (14, "Chụp ảnh sản phẩm và lát cắt", ""),
		(12, "Quay video quy trình làm bánh", ""), (9, "Viết bài giới thiệu cho từng kênh", V_BAI), (5, "Đưa bánh lên web, kiểm ảnh, mô tả, giá", ""),
		(3, "Duyệt lần cuối và lên lịch đăng", ""), (0, "Đăng bài ra mắt, báo Sales và Quầy", ""), (-3, "Đăng cảm nhận của khách đầu tiên", V_BAI),
		(-7, "Báo cáo tuần đầu", ""))),
	"ngaydoi": ("Ngày đôi, ưu đãi ngắn", "Từ 3.3 tới 12.12, Black Friday.", (
		(10, "Chốt ưu đãi và giới hạn số lượng", ""), (7, "Viết brief banner web và ảnh đăng", V_BRIEF), (5, "Viết bài và tin nhắn", V_BAI),
		(3, "Tạo mã, kiểm thử, lên lịch", ""), (1, "Đăng bài nhắc trước một ngày", ""), (0, "Đăng bài trong ngày, theo dõi số lượng", ""),
		(-2, "Báo cáo nhanh", ""))),
	"sukien": ("Sự kiện tại tiệm", "Lớp làm bánh, tiệc, buổi ra mắt.", (
		(30, "Chốt chủ đề, số khách, ngân sách", ""), (25, "Viết brief thiệp mời và trang đăng ký", V_BRIEF), (21, "Mở đăng ký, gửi lời mời", ""),
		(14, "Đăng bài giới thiệu sự kiện", V_BAI), (7, "Xác nhận danh sách khách và phân công", ""), (2, "Duyệt không gian và kịch bản chương trình", ""),
		(0, "Quay chụp sự kiện", ""), (-2, "Đăng ảnh và cảm ơn khách", V_BAI), (-5, "Báo cáo sự kiện", ""))),
	"khachcu": ("Kéo khách cũ quay lại", "Dành cho khách lâu chưa mua.", (
		(14, "Chọn nhóm khách và ưu đãi, xin duyệt", ""), (10, "Tạo mã ưu đãi", ""), (8, "Viết tin nhắn, hai phiên bản để so", V_BAI),
		(5, "Gửi thử nội bộ, kiểm mã ở Quầy và web", ""), (0, "Gửi tin", ""), (-5, "Nhắc mã sắp hết hạn", ""), (-14, "So hai phiên bản và báo cáo", ""))),
	"hoptac": ("Hợp tác thương hiệu", "Làm chung với đối tác hoặc người sáng tạo nội dung.", (
		(30, "Chốt quyền lợi hai bên bằng văn bản", ""), (24, "Thống nhất câu chuyện chung và sản phẩm", ""), (18, "Viết brief hình ảnh dùng logo hai bên", V_BRIEF),
		(12, "Chụp và quay chung", ""), (7, "Viết bài, hai bên duyệt", V_BAI), (3, "Thống nhất giờ đăng", ""), (0, "Cùng đăng bài", ""), (-7, "Gửi số liệu cho đối tác", ""))),
	"trong": ("Tự ghi việc", "Bắt đầu trống, tự thêm từng việc.", ()),
}

L_QUA, L_AM, L_LE, L_DOI = "Tặng quà", "Âm lịch", "Nghỉ lễ", "Ngày đôi"
DUONG = {(12, 24): ("Giáng sinh", L_QUA), (1, 1): ("Tết Dương lịch", L_LE), (2, 14): ("Valentine", L_QUA), (3, 8): ("Quốc tế Phụ nữ", L_QUA),
	(4, 30): ("Lễ 30/4 và 1/5", L_LE), (6, 1): ("Quốc tế Thiếu nhi", L_QUA), (9, 2): ("Quốc khánh", L_LE), (10, 20): ("Phụ nữ Việt Nam", L_QUA),
	(10, 31): ("Halloween", L_QUA), (11, 20): ("Nhà giáo Việt Nam", L_QUA)}
AM = {(1, 1): "Tết Nguyên đán", (1, 10): "Vía Thần Tài", (1, 15): "Rằm tháng Giêng", (3, 10): "Giỗ Tổ Hùng Vương", (5, 5): "Tết Đoan Ngọ",
	(7, 7): "Thất Tịch", (7, 15): "Vu Lan", (8, 15): "Trung thu", (12, 23): "Ông Công Ông Táo"}


# ------------------------------------------------------------ âm lịch (thuật toán Hồ Ngọc Đức, múi giờ +7)

_JD0 = 1721425  # date.toordinal() + _JD0 = số ngày Julius lúc trưa


def _soc(k):
	"""THUẦN: số ngày Julius (giờ Việt Nam) của ngày Sóc thứ k tính từ 01/01/1900."""
	t = k / 1236.85
	t2, t3, dr = t * t, t * t * t, math.pi / 180
	jd = 2415020.75933 + 29.53058868 * k + 0.0001178 * t2 - 0.000000155 * t3 + 0.00033 * math.sin((166.56 + 132.87 * t - 0.009173 * t2) * dr)
	m = (359.2242 + 29.10535608 * k - 0.0000333 * t2 - 0.00000347 * t3) * dr
	p = (306.0253 + 385.81691806 * k + 0.0107306 * t2 + 0.00001236 * t3) * dr
	f = (21.2964 + 390.67050646 * k - 0.0016528 * t2 - 0.00000239 * t3) * dr
	c = ((0.1734 - 0.000393 * t) * math.sin(m) + 0.0021 * math.sin(2 * m) - 0.4068 * math.sin(p) + 0.0161 * math.sin(2 * p) - 0.0004 * math.sin(3 * p)
		+ 0.0104 * math.sin(2 * f) - 0.0051 * math.sin(m + p) - 0.0074 * math.sin(m - p) + 0.0004 * math.sin(2 * f + m) - 0.0004 * math.sin(2 * f - m)
		- 0.0006 * math.sin(2 * f + p) + 0.0010 * math.sin(2 * f - p) + 0.0005 * math.sin(2 * p + m))
	if t < -11:
		dt = 0.001 + 0.000839 * t + 0.0002261 * t2 - 0.00000845 * t3 - 0.000000081 * t * t3
	else:
		dt = -0.000278 + 0.000265 * t + 0.000262 * t2
	return int(math.floor(jd + c - dt + 0.5 + 7 / 24.0))


def _cung(jdn):
	"""THUẦN: cung hoàng đạo 0..11 của mặt trời lúc nửa đêm đầu ngày jdn (giờ Việt Nam)."""
	t = (jdn - 2451545.5 - 7 / 24.0) / 36525
	t2, dr = t * t, math.pi / 180
	m = 357.52910 + 35999.05030 * t - 0.0001559 * t2 - 0.00000048 * t * t2
	l0 = 280.46645 + 36000.76983 * t + 0.0003032 * t2
	dl = ((1.914600 - 0.004817 * t - 0.000014 * t2) * math.sin(dr * m) + (0.019993 - 0.000101 * t) * math.sin(2 * dr * m) + 0.000290 * math.sin(3 * dr * m))
	return int(((l0 + dl) % 360) / 30)


def _thang_11(nam):
	"""THUẦN: ngày đầu tháng 11 âm lịch của năm."""
	k = int(math.floor((date(nam, 12, 31).toordinal() + _JD0 - 2415021) / 29.530588853))
	n = _soc(k)
	return _soc(k - 1) if _cung(n) >= 9 else n


def am_lich(d):
	"""THUẦN: (ngày, tháng, có phải tháng nhuận) âm lịch Việt Nam của một ngày dương."""
	jd = d.toordinal() + _JD0
	k = int(math.floor((jd - 2415021.076998695) / 29.530588853))
	dau = _soc(k + 1)
	if dau > jd:
		dau = _soc(k)
	a, b = _thang_11(d.year), _thang_11(d.year)
	if a >= dau:
		a = _thang_11(d.year - 1)
	else:
		b = _thang_11(d.year + 1)
	cach = int((dau - a) // 29)
	thang, nhuan = cach + 11, False
	if b - a > 365:
		k11 = int(math.floor(0.5 + (a - 2415021.076998695) / 29.530588853))
		i, truoc = 1, None
		cung = _cung(_soc(k11 + 1))
		while cung != truoc and i < 14:
			truoc = cung
			i += 1
			cung = _cung(_soc(k11 + i))
		vi = i - 1
		if cach >= vi:
			thang = cach + 10
			nhuan = cach == vi
	if thang > 12:
		thang -= 12
	return jd - dau + 1, thang, nhuan


def cac_dip(tu, so_ngay=SO_NGAY_LICH):
	"""THUẦN: các dịp từ ngày `tu` trở đi, xếp theo ngày: {ten, loai, ngay, mau, bat_dau}."""
	tu, ra = ngay(tu), []
	for i in range(so_ngay):
		d = tu + timedelta(days=i)
		co = []
		if (d.month, d.day) in DUONG:
			co.append(DUONG[(d.month, d.day)])
		n, t, nhuan = am_lich(d)
		if not nhuan and (t, n) in AM:
			co.append((AM[(t, n)], L_AM))
		if d.month == 5 and d.weekday() == 6 and 8 <= d.day <= 14:
			co.append(("Ngày của Mẹ", L_QUA))
		if d.month == 6 and d.weekday() == 6 and 15 <= d.day <= 21:
			co.append(("Ngày của Cha", L_QUA))
		if d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29:
			co.append(("Black Friday", L_DOI))
		if d.month == d.day and d.month > 2:
			co.append(("Ngày đôi %d.%d" % (d.month, d.day), L_DOI))
		for ten, loai in co:
			mau = "tet" if ten == "Tết Nguyên đán" else ("ngaydoi" if loai == L_DOI else "letang")
			ra.append({"ten": ten, "loai": loai, "ngay": d.isoformat(), "mau": mau, "bat_dau": (d - timedelta(days=max(v[0] for v in MAU[mau][2]))).isoformat()})
	return ra


def ky_lich(xem, moc):
	"""THUẦN: kỳ của lịch nhìn cả tháng, cả quý chứa ngày `moc`: {tu, den, ten, truoc, sau}."""
	d = ngay(moc)
	n = 3 if xem == "quy" else 1
	dau = date(d.year, (d.month - 1) // n * n + 1, 1)

	def lui(k):
		m = dau.month - 1 + k * n
		return date(dau.year + m // 12, m % 12 + 1, 1)
	ten = "Quý %d/%d" % ((dau.month - 1) // 3 + 1, dau.year) if n == 3 else "Tháng %02d/%d" % (dau.month, dau.year)
	return {"tu": dau, "den": lui(1) - timedelta(days=1), "ten": ten, "truoc": lui(-1).isoformat(), "sau": lui(1).isoformat()}


def muc_ngay(d, hom_nay, trang_thai, chac):
	"""THUẦN: một ngày trên lịch đang thế nào, MỘT nguồn cho màu ô và số ngày trống. trang_thai: trạng thái
	các bài có giờ trong ngày; chac: các trạng thái đã chắc lên bài. Ngày đã qua mà không có bài thì không gọi là trống."""
	if any(t in chac for t in trang_thai):
		return "chac"
	if trang_thai:
		return "dang_soan"
	return "trong" if ngay(d) >= ngay(hom_nay) else "qua"


def gio_dien(d, gio_bai, gio_vang, bay_gio):
	"""THUẦN: giờ hẹn điền sẵn khi soạn bài từ lịch: giờ vàng còn trống đầu tiên, hết thì giờ tròn còn trống
	đầu tiên trong ngày. Kín cả ngày hoặc hôm nay đã qua hết giờ thì trống, không bao giờ trả giờ sát bài đang có."""
	from vagabond.bai_dang import khung_gio_ngay, khung_trong
	return (khung_trong(d, gio_bai, gio_vang, bay_gio) or khung_trong(d, gio_bai, khung_gio_ngay(gio_vang), bay_gio) or [""])[0]


# ------------------------------------------------------------ kế hoạch

def viec_tu_mau(mau, ngay_chinh, hom_nay):
	"""THUẦN: danh sách việc lùi ngày từ Ngày chính. Việc lỡ ngày thì dồn về hôm nay, không sinh sẵn việc trễ."""
	n, hn = ngay(ngay_chinh), ngay(hom_nay)
	return [{"lech": l, "ten": t, "loai": k, "han": max(n - timedelta(days=l), hn).isoformat(), "don": int(n - timedelta(days=l) < hn)} for l, t, k in MAU[mau][2]]


def doi_ngay_viec(han, cu, moi, hom_nay):
	"""THUẦN: hạn mới của một việc chưa xong khi Ngày chính dời từ cu sang moi. Không lùi về trước hôm nay
	trừ khi việc vốn đã trễ hơn thế."""
	h2 = ngay(han) + (ngay(moi) - ngay(cu))
	return max(h2, min(ngay(han), ngay(hom_nay))).isoformat()


def tien(v):
	"""THUẦN: số tiền đồng từ ô gõ tay ("5.000.000 đ"). Trống là 0; sai, âm hay quá trần là None."""
	if v is None or v == "":
		return 0
	if isinstance(v, (int, float)):
		return int(v) if 0 <= v <= TRAN_TIEN else None
	s = str(v).replace("đ", "").replace(" ", "").replace("\u00a0", "")
	if not s:
		return 0
	s = s.replace(".", "").replace(",", "")
	return int(s) if s.isdigit() and int(s) <= TRAN_TIEN else None


def chuan(d):
	"""THUẦN: ô của form."""
	d = d or {}
	n = ngay(d.get("ngay"))
	return {"ten": " ".join(str(d.get("ten") or "").split())[:140], "mau": d.get("mau") if d.get("mau") in MAU else "",
		"ngay": n.isoformat() if n else "", "ngan_sach": tien(d.get("ngan_sach"))}


def thieu(d, hom_nay, ngay_cu=None):
	"""THUẦN: việc còn thiếu trên form đã chuan(). Rỗng là lưu được."""
	ra = []
	if not d["mau"]:
		ra.append("Chọn mẫu việc")
	if not d["ten"]:
		ra.append("Điền Tên kế hoạch")
	n = ngay(d["ngay"])
	if not n:
		ra.append("Chọn Ngày chính")
	elif n < ngay(hom_nay) and n != ngay(ngay_cu):
		ra.append("Ngày chính đã qua, chọn ngày từ hôm nay")
	if d["ngan_sach"] is None:
		ra.append("Ngân sách ghi bằng số, từ 0 tới 10 tỷ")
	return ra


def sau_ngan_sach(tt, cu, moi, gd):
	"""THUẦN: trạng thái sau khi lưu ngân sách mới. cu là None khi vừa lập.
	Giám đốc tự ghi thì coi như đã duyệt. Giảm ngân sách đã duyệt thì không phải duyệt lại."""
	if not moi or gd:
		return TT_CHAY if tt in (None, TT_GD, TT_TRA) else tt
	if tt in (None, TT_GD, TT_TRA) or moi > (cu or 0):
		return TT_GD
	return tt


def sau_viec(tt, so_viec, so_xong):
	"""THUẦN: mọi việc xong thì kế hoạch Đã xong; bỏ đánh dấu hay thêm việc thì chạy tiếp."""
	if tt == TT_CHAY and so_viec and so_xong >= so_viec:
		return TT_XONG
	if tt == TT_XONG and so_xong < so_viec:
		return TT_CHAY
	return tt


def quyen(d, user, soan, gd):
	"""THUẦN: người này làm được gì. d: {trang_thai, ngan_sach, nguoi_viec}. Một nguồn cho nút và cổng máy chủ."""
	tt = d.get("trang_thai")
	return {
		"xem": bool(soan or gd or user in (d.get("nguoi_viec") or ())),
		"sua": bool(soan and tt in TT_MO),
		"viec": bool(soan and tt in TT_MO + (TT_XONG,)),
		"chi": bool(soan and tt in (TT_CHAY, TT_XONG) and (d.get("ngan_sach") or 0) > 0),
		"duyet": bool(gd and tt == TT_GD),
		"huy": bool(soan and tt in TT_MO),
	}


def danh_dau_duoc(q, tt, nguoi, user):
	"""THUẦN: đánh dấu xong được việc này không: người lập kế hoạch, hoặc đúng người được giao."""
	return bool(tt != TT_HUY and (q["viec"] or nguoi == user))


def khoang_ngay(k, hom_nay):
	"""THUẦN: (từ, tới) theo Ngày chính cho chip khoảng ngày."""
	dau = ngay(hom_nay).replace(day=1)
	sau = (dau + timedelta(days=32)).replace(day=1)
	if k == "thang_nay":
		return dau, sau - timedelta(days=1)
	if k == "thang_sau":
		return sau, (sau + timedelta(days=32)).replace(day=1) - timedelta(days=1)
	return None, None


def tin_nhac(ds, hom_nay):
	"""THUẦN: (tiêu đề, dòng) tin 08:20 gom mọi việc tới hạn của MỘT người. ds: {ten, ke_hoach, han}, xếp theo hạn."""
	hn, dong = ngay(hom_nay), []
	for v in ds[:6]:
		tre = (hn - ngay(v["han"])).days
		dong.append("%s (%s): %s" % (v["ten"], v["ke_hoach"], "trễ %d ngày" % tre if tre > 0 else "hạn hôm nay"))
	if len(ds) > 6:
		dong.append("và %d việc nữa" % (len(ds) - 6))
	return "%d việc marketing tới hạn" % len(ds), dong


# ==================================================================== PHẦN CHẠM HỆ


def _b():
	from vagabond import brief_thiet_ke
	return brief_thiet_ke


def _bac(user=None, vai=None):
	"""(soạn, giám đốc): cùng bộ quyền với Bài đăng và Brief thiết kế."""
	soan, _duyet, gd = _b()._bac(user, vai)
	return soan or gd, gd


def _quyen(doc):
	return quyen({"trang_thai": doc.trang_thai, "ngan_sach": doc.ngan_sach, "nguoi_viec": [v.nguoi for v in doc.viec]}, frappe.session.user, *_bac())


def _doc_khoa(ma):
	"""Đọc kế hoạch SAU khi khoá dòng: hai người bấm cùng lúc thì người sau thấy bản mới."""
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy kế hoạch %s." % (ma or ""))
	return frappe.get_doc(DT, ma, for_update=True)


def _kiem(doc, viec, cau):
	if not _quyen(doc)[viec]:
		frappe.throw(cau, frappe.PermissionError)


def _doi(doc, ban_luu):
	try:
		return int(ban_luu) != int(doc.ban_luu or 0)
	except (TypeError, ValueError):
		return True


def _luu(doc, chu="", tt=None):
	b = _b()
	doc.trang_thai = sau_viec(tt or doc.trang_thai, len(doc.viec), sum(1 for v in doc.viec if int(v.xong or 0)))
	if chu:
		b._ghi_nk(doc, chu)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_ke_hoach = True
	doc.save(ignore_permissions=True)


def _da_chi(doc):
	return sum(int(c.so_tien or 0) for c in doc.chi)


def _link(ma=""):
	from vagabond import lien_ket_app
	return lien_ket_app.link("/ke-hoach-marketing" + ("?mo=%s" % ma if ma else ""))


def con_mo(nguon):
	"""kenh_zalo.DIEU_KIEN. "mã|trạng thái": kế hoạch còn ở bước đó. "viec:<tài khoản>": còn việc tới hạn."""
	nguon = str(nguon or "")
	if nguon.startswith("viec:"):
		return bool(_viec_toi_han(nguon[5:]))
	ma, _x, tt = nguon.partition("|")
	return frappe.db.get_value(DT, ma, "trang_thai") == tt


def _bao(doc, viec, nguoi, them="", khoa=""):
	"""Zalo riêng cho đúng người tới lượt. Không tự báo chính mình."""
	nguoi = [u for u in dict.fromkeys(nguoi or []) if u and u != frappe.session.user]
	if not nguoi:
		return
	from vagabond import kenh_zalo
	td = {"gd": "Ngân sách marketing chờ giám đốc duyệt: %s", "duyet": "Đã duyệt ngân sách: %s", "tra": "Ngân sách bị trả lại: %s",
		"giao": "Việc marketing giao cho bạn: %s", "huy": "Kế hoạch marketing đã huỷ: %s"}[viec] % doc.ten
	dong = ["Ngày chính: %s" % ngay(doc.ngay).strftime("%d/%m")]
	if viec in ("gd", "duyet"):
		dong.append("Ngân sách: %s đ" % "{:,}".format(int(doc.ngan_sach or 0)).replace(",", "."))
	if them:
		dong.append(them)
	chung = dict(link=_link(doc.name), khoa=khoa or "ke_hoach_mkt:%s:%s:%s" % (viec, doc.name, doc.ban_luu),
		nguoi_giu=[nguoi], kiem="ke_hoach_mkt_con_mo", nguon="%s|%s" % (doc.name, doc.trang_thai))
	if viec == "gd":
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="bgd_ke_hoach_cho_duyet", **chung)
	else:
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="mkt_ke_hoach", **chung)


def _cho_man(doc, **them):
	b, hn, q, gd = _b(), _b()._hom_nay(), _quyen(doc), _bac()[1]
	me = frappe.session.user
	try:
		nk = json.loads(doc.nhat_ky or "[]")
	except ValueError:
		nk = []
	tt_brief = {r.name: r.trang_thai for r in frappe.get_all(b.DT, filters={"name": ["in", [v.brief for v in doc.viec if v.brief] or [""]]}, fields=["name", "trang_thai"], limit_page_length=0)}
	viec = [{"ma": v.name, "ten": v.ten, "loai": v.loai or "", "han": str(ngay(v.han) or ""), "nguoi": v.nguoi, "ten_nguoi": b._ten(v.nguoi), "xong": int(v.xong or 0),
		"xong_luc": str(v.xong_luc or ""), "tre": max(0, (hn - ngay(v.han)).days) if not int(v.xong or 0) and doc.trang_thai != TT_HUY else 0,
		"brief": v.brief or "", "tt_brief": tt_brief.get(v.brief, ""), "bai_dang": v.bai_dang or "",
		"danh_dau": int(danh_dau_duoc(q, doc.trang_thai, v.nguoi, me))} for v in doc.viec]
	viec.sort(key=lambda v: (v["han"], v["ten"]))
	ra = {"name": doc.name, "ten": doc.ten, "mau": doc.mau, "ten_mau": MAU.get(doc.mau, MAU["trong"])[0], "ngay": str(ngay(doc.ngay) or ""), "trang_thai": doc.trang_thai,
		"ngan_sach": int(doc.ngan_sach or 0), "da_chi": _da_chi(doc), "ly_do_tra": doc.ly_do_tra or "", "ly_do_huy": doc.ly_do_huy or "", "ban_luu": doc.ban_luu,
		"ten_lap": b._ten(doc.nguoi_lap), "ten_duyet": b._ten(doc.nguoi_duyet), "viec": viec, "quyen": q, "con_ngay": (ngay(doc.ngay) - hn).days,
		"chi": [{"ma": c.name, "ngay": str(ngay(c.ngay) or ""), "noi_dung": c.noi_dung, "so_tien": int(c.so_tien or 0), "nguoi": b._ten(c.nguoi),
			"xoa": int(q["chi"] and (gd or c.nguoi == me))} for c in doc.chi],
		"nhat_ky": [dict(x, nguoi=b._ten(x.get("nguoi"))) for x in reversed(nk)]}
	ra.update(them)
	return ra


@frappe.whitelist()
def cai_dat():
	"""Mẫu việc và người chọn được (chỉ người lập kế hoạch)."""
	soan, gd = _bac()
	ra = {"soan": int(soan), "gd": int(gd), "mau": [{"k": k, "ten": v[0], "mo": v[1], "viec": [{"lech": x[0], "ten": x[1]} for x in v[2]]} for k, v in MAU.items()]}
	if soan:
		ra["nguoi"] = _b()._nguoi_chon()
	return ra


def co_ke_hoach(user=None, vai=None, da_giao=None):
	"""Ô Kế hoạch marketing có hiện cho người này không: 2 có việc được giao, 1 người lập theo vai, 0 không.

	v1101: như brief_thiet_ke.co_brief, trang chủ chỉ cho người lập theo vai thấy ô khi thuộc nhóm
	Marketing; người được giao việc thì luôn thấy."""
	user = user or frappe.session.user
	if da_giao if da_giao is not None else frappe.db.exists(DT_VIEC, {"nguoi": user, "parenttype": DT}):
		return 2
	return 1 if any(_bac(user, vai)) else 0


@frappe.whitelist()
def lich():
	"""Lịch dịp 13 tháng tới, dịp nào đã có kế hoạch cùng Ngày chính thì kèm mã để mở."""
	soan, _gd = _bac()
	if not soan:
		frappe.throw("Lịch dịp dành cho Marketing, quản lý và giám đốc.", frappe.PermissionError)
	hn = _b()._hom_nay()
	ds, co = cac_dip(hn), {}
	for r in frappe.get_all(DT, filters={"ngay": [">=", hn], "trang_thai": ["!=", TT_HUY]}, fields=["name", "ten", "ngay"], order_by="creation asc", limit_page_length=0):
		co.setdefault(str(r.ngay), []).append({"name": r.name, "ten": r.ten})
	for d in ds:
		d["con"] = (ngay(d["ngay"]) - hn).days
		d["ke_hoach"] = co.get(d["ngay"], [])
	return {"ds": ds, "loai": [L_QUA, L_AM, L_LE, L_DOI]}


@frappe.whitelist()
def lich_ky(xem="thang", moc=None, hieu=None):
	"""Lịch nhìn cả tháng hoặc cả quý: ngày nào đã có bài, ngày nào còn trống, kèm việc của kế hoạch và dịp.
	Bài đọc cùng nguồn với màn Bài đăng mạng xã hội (bai_dang._doc_bai). hieu trống là mọi thương hiệu."""
	return _lich_ky(xem, moc, hieu)


def _lich_ky(xem="thang", moc=None, hieu=None, chi_bai=None, chi_kh=None):
	"""Phần đọc của lich_ky. chi_bai, chi_kh: chỉ đọc các bài, kế hoạch có mã này ngay ở truy vấn (ca bench
	cách ly bản ghi); None là đọc hết. Không mở hai ô này ra cửa ngoài."""
	from vagabond import bai_dang as bd
	soan, _gd = _bac()
	if not soan:
		frappe.throw("Lịch dành cho Marketing, quản lý và giám đốc.", frappe.PermissionError)
	hn, gio = _b()._hom_nay(), bd._bay_gio()
	xem = "quy" if xem == "quy" else "thang"
	k = ky_lich(xem, ngay(moc) or hn)
	hieu = hieu if hieu in bd.TEN_HIEU else ""
	ma_kh = None if chi_kh is None else (tuple(chi_kh) or ("",))
	loc_kh = {} if ma_kh is None else {"name": ["in", ma_kh]}
	theo, gio_co, viec_n, dip_n, kh = {}, {}, {}, {}, {}
	for t in bd._doc_bai("%s 00:00:00" % k["tu"], "%s 23:59:59" % k["den"], chi=chi_bai):
		if t["hieu"] == bd.HIEU_VGB:
			# Bài soạn từ lịch là bài The Vagabond, nên giờ điền sẵn tránh bài The Vagabond dù đang lọc thương hiệu nào.
			gio_co.setdefault(t["ngay"], []).append(t["gio"])
		if not hieu or t["hieu"] == hieu:
			theo.setdefault(t["ngay"], []).append({x: t[x] for x in ("name", "tieu_de", "gio", "trang_thai", "kieu", "hieu")})
	for v in frappe.db.sql("""select k.name as ma, k.ten as ke_hoach, v.ten, v.han, v.xong from `tab%s` v join `tab%s` k on k.name = v.parent and v.parenttype = '%s'
		where k.trang_thai != %%s and v.han between %%s and %%s%s order by v.han asc, k.ngay asc, v.idx asc""" % (DT_VIEC, DT, DT, "" if ma_kh is None else " and k.name in %s"),
		(TT_HUY, k["tu"], k["den"]) + (() if ma_kh is None else (ma_kh,)), as_dict=True):
		viec_n.setdefault(str(v.han), []).append({"ma": v.ma, "ke_hoach": v.ke_hoach, "ten": v.ten, "xong": int(v.xong or 0)})
	for r in frappe.get_all(DT, filters=dict(loc_kh, ngay=["between", [k["tu"], k["den"]]], trang_thai=["!=", TT_HUY]), fields=["name", "ten", "ngay"], order_by="creation asc", limit_page_length=0):
		kh.setdefault(str(r.ngay), []).append({"name": r.name, "ten": r.ten})
	so = (k["den"] - k["tu"]).days + 1
	for d in cac_dip(k["tu"], so):
		dip_n.setdefault(d["ngay"], []).append({"ten": d["ten"], "mau": d["mau"]})
	vang, ra = bd.gio_vang(), []
	for i in range(so):
		n = (k["tu"] + timedelta(days=i)).isoformat()
		bai = theo.get(n, [])
		muc = muc_ngay(n, hn, [b["trang_thai"] for b in bai], bd.TT_DA_DUYET)
		o = {"ngay": n, "muc": muc, "bai": bai, "viec": viec_n.get(n, []), "dip": dip_n.get(n, []), "ke_hoach": kh.get(n, [])}
		if ngay(n) >= hn:
			o["gio"] = gio_dien(n, gio_co.get(n, []), vang, gio)
		ra.append(o)
	mo = frappe.get_all(DT, filters=dict(loc_kh, trang_thai=["in", TT_MO]), fields=["name", "ten", "ngay"], order_by="ngay asc", limit_page_length=0)
	return {"xem": xem, "moc": k["tu"].isoformat(), "ten": k["ten"], "truoc": k["truoc"], "sau": k["sau"], "hom_nay": hn.isoformat(), "hieu": hieu, "ngay": ra,
		"so_trong": sum(1 for x in ra if x["muc"] == "trong"), "ke_hoach_mo": [{"name": r.name, "ten": r.ten, "ngay": str(r.ngay)} for r in mo]}


@frappe.whitelist()
def danh_sach(trang_thai=None, mau=None, khoang=None, tim=None, trang=1):
	"""Danh sách kế hoạch. Người lập thấy hết; người được giao việc thấy kế hoạch có việc của mình."""
	soan, _gd = _bac()
	hn = _b()._hom_nay()
	dk, gt = {}, {"hn": hn}
	mo = "k.trang_thai in ('%s')" % "','".join(TT_MO)
	tre = "exists (select 1 from `tab%s` t where t.parent = k.name and t.parenttype = '%s' and t.xong = 0 and t.han < %%(hn)s)" % (DT_VIEC, DT)
	if not soan:
		dk["nguoi"] = "exists (select 1 from `tab%s` m where m.parent = k.name and m.parenttype = '%s' and m.nguoi = %%(toi)s)" % (DT_VIEC, DT)
		gt["toi"] = frappe.session.user
	m, v = dk_sql("k.mau", mau, MAU, "mau")
	if m:
		dk["mau"], gt["mau"] = m, v
	tu, den = khoang_ngay(khoang, hn)
	if tu:
		dk["khoang"] = "k.ngay between %(tu)s and %(den)s"
		gt.update(tu=tu, den=den)
	tim = " ".join(str(tim or "").split())[:80]
	if tim:
		dk["tim"] = "(k.ten like %(tim)s or k.name like %(tim)s)"
		gt["tim"] = "%" + tim.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"

	def _tt(k):
		if k == "mo":
			return mo
		if k == "tre":
			return mo + " and " + tre
		return "k.trang_thai = " + frappe.db.escape(k)

	tru, chon = tri(tri_sach(trang_thai, ("mo", "tre") + TRANG_THAI))
	if chon:
		# ifnull: dòng thiếu hạn cho ra NULL, loại trừ mà không bọc thì dòng đó biến mất.
		dk["tt"] = ("not " if tru else "") + "ifnull(%s, 0)" % " or ".join("(%s)" % _tt(k) for k in chon)

	def _where(bo=""):
		return " from `tab%s` k where " % DT + (" and ".join("(%s)" % v for k, v in dk.items() if k != bo) or "1=1")

	dem_tt = {"tat_ca": 0, "mo": 0, "tre": 0}
	for r in frappe.db.sql("select k.trang_thai as tt, count(*) as n, sum(" + tre + ") as tre" + _where("tt") + " group by k.trang_thai", gt, as_dict=True):
		dem_tt[r.tt] = int(r.n)
		dem_tt["tat_ca"] += int(r.n)
		if r.tt in TT_MO:
			dem_tt["mo"] += int(r.n)
			dem_tt["tre"] += int(r.tre or 0)
	dem_mau = {r.mau: int(r.n) for r in frappe.db.sql("select k.mau, count(*) as n" + _where("mau") + " group by k.mau", gt, as_dict=True)}
	dem_mau["tat_ca"] = sum(dem_mau.values())
	try:
		trang = max(1, int(trang or 1))
	except (TypeError, ValueError):
		trang = 1
	# Đang mở xếp theo Ngày chính gần nhất; đã đóng xếp mới nhất trước.
	ds = frappe.db.sql("select k.name, k.ten, k.mau, k.trang_thai, k.ngay, k.ngan_sach" + _where()
		+ " order by (" + mo + ") desc, if(" + mo + ", k.ngay, null) asc, k.ngay desc, k.name desc limit %(lay)s offset %(bo)s",
		dict(gt, lay=MOT_TRANG + 1, bo=(trang - 1) * MOT_TRANG), as_dict=True)
	con_nua = len(ds) > MOT_TRANG
	ds = ds[:MOT_TRANG]
	so, tiep = {}, {}
	if ds:
		for v in frappe.get_all(DT_VIEC, filters={"parenttype": DT, "parent": ["in", [r.name for r in ds]]}, fields=["parent", "ten", "han", "xong"], order_by="han asc, idx asc", limit_page_length=0):
			s = so.setdefault(v.parent, [0, 0, 0])
			s[0] += 1
			s[1] += int(v.xong or 0)
			if not int(v.xong or 0):
				s[2] += int(ngay(v.han) < hn)
				tiep.setdefault(v.parent, {"ten": v.ten, "han": str(v.han)})
	return {"ds": [{"name": r.name, "ten": r.ten, "ten_mau": MAU.get(r.mau, MAU["trong"])[0], "trang_thai": r.trang_thai, "ngay": str(r.ngay or ""), "con_ngay": (ngay(r.ngay) - hn).days,
		"ngan_sach": int(r.ngan_sach or 0), "so_viec": so.get(r.name, [0, 0, 0])[0], "so_xong": so.get(r.name, [0, 0, 0])[1],
		"so_tre": so.get(r.name, [0, 0, 0])[2] if r.trang_thai in TT_MO else 0, "tiep": tiep.get(r.name) if r.trang_thai in TT_MO else None} for r in ds],
		"dem_tt": dem_tt, "dem_mau": dem_mau, "trang": trang, "con_nua": int(con_nua), "soan": int(soan)}


@frappe.whitelist()
def chi_tiet(ma=None):
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy kế hoạch %s." % (ma or ""))
	doc = frappe.get_doc(DT, ma)
	_kiem(doc, "xem", "Kế hoạch này không có việc giao cho bạn nên không mở được.")
	return _cho_man(doc)


@frappe.whitelist()
def tao(du_lieu=None, nguoi=None, khoa_tao=None):
	"""Lập kế hoạch: sinh việc theo mẫu, giao hết cho người phụ trách. khoa_tao do màn sinh một lần cho
	mỗi form: bấm hai lần hay mạng gửi lại vẫn đúng một kế hoạch."""
	b = _b()
	soan, gd = _bac()
	if not soan:
		frappe.throw("Chỉ Marketing, quản lý và giám đốc lập được kế hoạch marketing.", frappe.PermissionError)
	khoa_tao = str(khoa_tao or "").strip()[:60]
	if len(khoa_tao) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi lập lại kế hoạch.")
	khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)

	def _co_roi(khoa=""):
		ma = frappe.db.sql("select name from `tab%s` where khoa_tao=%%s%s" % (DT, khoa), (khoa_tao,))
		return _cho_man(frappe.get_doc(DT, ma[0][0]), da_co=1) if ma else None
	co = _co_roi()
	if co:
		return co
	d, hn = chuan(b._doc_json(du_lieu, {})), b._hom_nay()
	loi = thieu(d, hn)
	if loi:
		frappe.throw("Kế hoạch còn thiếu: %s." % "; ".join(loi))
	b._kiem_nguoi_lam(nguoi)
	doc = frappe.get_doc(dict(d, doctype=DT, trang_thai=sau_ngan_sach(None, None, d["ngan_sach"], gd), nguoi_lap=frappe.session.user, ban_luu=1, khoa_tao=khoa_tao))
	if gd and d["ngan_sach"]:
		doc.nguoi_duyet, doc.duyet_luc = frappe.session.user, b._bay_gio()
	for v in viec_tu_mau(d["mau"], d["ngay"], hn):
		doc.append("viec", {"ten": v["ten"], "loai": v["loai"], "lech": v["lech"], "han": v["han"], "nguoi": nguoi, "xong": 0})
	b._ghi_nk(doc, "Lập kế hoạch, %d việc" % len(doc.viec))
	doc.flags.vgb_ke_hoach = True
	frappe.db.savepoint("vgb_ke_hoach_tao")
	try:
		doc.insert(ignore_permissions=True)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		frappe.db.rollback(save_point="vgb_ke_hoach_tao")
		co = _co_roi(" for update")
		if co:
			return co
		raise
	if doc.trang_thai == TT_GD:
		_bao(doc, "gd", b._nguoi_gd())
	if doc.viec:
		_bao(doc, "giao", [nguoi], "%d việc, việc đầu hạn %s" % (len(doc.viec), min(ngay(v.han) for v in doc.viec).strftime("%d/%m")), khoa="ke_hoach_mkt:giao:%s" % doc.name)
	return _cho_man(doc)


@frappe.whitelist()
def sua(ma=None, ban_luu=None, du_lieu=None):
	"""Đổi tên, Ngày chính, ngân sách. Dời Ngày chính thì việc chưa xong dời theo cùng số ngày."""
	b = _b()
	doc = _doc_khoa(ma)
	_kiem(doc, "sua", "Kế hoạch %s nên không sửa được." % doc.trang_thai.lower())
	if _doi(doc, ban_luu):
		return _cho_man(doc, xung_dot=1)
	gd, hn = _bac()[1], b._hom_nay()
	d = chuan(b._doc_json(du_lieu, {}))
	d["mau"] = doc.mau
	loi = thieu(d, hn, doc.ngay)
	if loi:
		frappe.throw("Kế hoạch còn thiếu: %s." % "; ".join(loi))
	ns, ns_cu = d["ngan_sach"], int(doc.ngan_sach or 0)
	if not ns and _da_chi(doc):
		frappe.throw("Kế hoạch đã ghi khoản chi nên ngân sách phải lớn hơn 0.")
	doi, cu = [], ngay(doc.ngay)
	if d["ten"] != doc.ten:
		doi.append("tên")
		doc.ten = d["ten"]
	if ngay(d["ngay"]) != cu:
		so = 0
		for v in doc.viec:
			if not int(v.xong or 0):
				v.han = doi_ngay_viec(v.han, cu, d["ngay"], hn)
				so += 1
		doc.ngay = d["ngay"]
		doi.append("Ngày chính sang %s, dời %d việc chưa xong" % (ngay(d["ngay"]).strftime("%d/%m/%Y"), so))
	tt = sau_ngan_sach(doc.trang_thai, ns_cu, ns, gd)
	if ns != ns_cu:
		doc.ngan_sach = ns
		doi.append("ngân sách từ %s thành %s đ" % ("{:,}".format(ns_cu).replace(",", "."), "{:,}".format(ns).replace(",", ".")))
	gui = tt == TT_GD and (doc.trang_thai != TT_GD or ns != ns_cu)
	if not doi and tt == doc.trang_thai:
		return _cho_man(doc)
	if tt != TT_TRA:
		doc.ly_do_tra = ""
	if gui:
		doc.nguoi_duyet = doc.duyet_luc = None
	elif gd and ns and (ns != ns_cu or doc.trang_thai in (TT_GD, TT_TRA)):
		doc.nguoi_duyet, doc.duyet_luc = frappe.session.user, b._bay_gio()
	_luu(doc, "; ".join(x for x in ("Đổi " + ", ".join(doi) if doi else "", "Gửi giám đốc duyệt ngân sách" if gui else "") if x), tt)
	if gui:
		_bao(doc, "gd", b._nguoi_gd())
	return _cho_man(doc)


def _dong(doc, dong):
	for v in doc.viec:
		if v.name == dong:
			return v
	frappe.throw("Việc này không còn trong kế hoạch. Tải lại rồi xem lại.")


@frappe.whitelist()
def luu_viec(ma=None, dong=None, ten=None, han=None, nguoi=None):
	"""Thêm (dong trống) hoặc sửa một việc: tên, hạn, người làm. Người mới được giao thì nhận tin."""
	b = _b()
	doc = _doc_khoa(ma)
	_kiem(doc, "viec", "Kế hoạch %s hoặc bạn không phải người lập nên không sửa việc được." % doc.trang_thai.lower())
	ten, h = " ".join(str(ten or "").split())[:140], ngay(han)
	if not ten or not h:
		frappe.throw("Điền tên việc và chọn hạn.")
	if dong:
		v = _dong(doc, dong)
		if (v.ten, ngay(v.han), v.nguoi) == (ten, h, nguoi):
			return _cho_man(doc)
	else:
		if len(doc.viec) >= TOI_DA_VIEC:
			frappe.throw("Một kế hoạch tối đa %d việc." % TOI_DA_VIEC)
		# Bấm hai lần hay mạng gửi lại: việc giống hệt đang mở thì không thêm nữa.
		if any((v.ten, ngay(v.han), v.nguoi, int(v.xong or 0)) == (ten, h, nguoi, 0) for v in doc.viec):
			return _cho_man(doc)
		v = doc.append("viec", {"loai": "", "lech": (ngay(doc.ngay) - h).days, "xong": 0})
	cu = v.nguoi
	if nguoi != cu:
		b._kiem_nguoi_lam(nguoi)
	v.ten, v.han, v.nguoi = ten, h.isoformat(), nguoi
	_luu(doc, "%s việc: %s" % ("Sửa" if dong else "Thêm", ten))
	if nguoi != cu:
		_bao(doc, "giao", [nguoi], "%s, hạn %s" % (ten, h.strftime("%d/%m")))
	return _cho_man(doc)


@frappe.whitelist()
def xoa_viec(ma=None, dong=None):
	"""Bỏ một việc không làm nữa. Nhật ký vẫn ghi tên việc."""
	doc = _doc_khoa(ma)
	_kiem(doc, "viec", "Kế hoạch %s hoặc bạn không phải người lập nên không bỏ việc được." % doc.trang_thai.lower())
	bo = [v for v in doc.viec if v.name == dong]
	if bo:
		doc.set("viec", [v for v in doc.viec if v.name != dong])
		for i, v in enumerate(doc.viec, 1):
			v.idx = i
		_luu(doc, "Bỏ việc: %s" % bo[0].ten)
	return _cho_man(doc)


@frappe.whitelist()
def danh_dau(ma=None, dong=None, xong=1):
	doc = _doc_khoa(ma)
	v = _dong(doc, dong)
	if not danh_dau_duoc(_quyen(doc), doc.trang_thai, v.nguoi, frappe.session.user):
		frappe.throw("Việc này giao cho người khác nên không đánh dấu được.", frappe.PermissionError)
	x = 1 if frappe.utils.cint(xong) else 0
	if int(v.xong or 0) != x:
		_xong(v, x)
		_luu(doc, "%s: %s" % ("Xong việc" if x else "Mở lại việc", v.ten))
	return _cho_man(doc)


def _xong(v, x):
	v.xong = x
	v.xong_luc = _b()._bay_gio() if x else None
	v.nguoi_xong = frappe.session.user if x else ""


@frappe.whitelist()
def ghi_chi(ma=None, so_tien=None, noi_dung=None, ngay_chi=None, khoa=None):
	"""Ghi một khoản đã chi để so với ngân sách. Không ghi sổ kế toán."""
	b = _b()
	doc = _doc_khoa(ma)
	khoa = str(khoa or "").strip()[:60]
	if khoa and any(c.khoa == khoa for c in doc.chi):
		_kiem(doc, "xem", "Kế hoạch này không có việc giao cho bạn nên không mở được.")
		return _cho_man(doc)
	_kiem(doc, "chi", "Ngân sách chưa được duyệt nên chưa ghi khoản chi được." if doc.trang_thai in (TT_GD, TT_TRA) else "Kế hoạch này không ghi khoản chi được.")
	st, nd = tien(so_tien), " ".join(str(noi_dung or "").split())[:140]
	if not st:
		frappe.throw("Nhập số tiền đã chi, lớn hơn 0.")
	if not nd:
		frappe.throw("Ghi chi cho việc gì.")
	n = ngay(ngay_chi) or b._hom_nay()
	if n > b._hom_nay():
		frappe.throw("Ngày chi không được sau hôm nay.")
	if len(doc.chi) >= TOI_DA_CHI:
		frappe.throw("Một kế hoạch tối đa %d khoản chi." % TOI_DA_CHI)
	doc.append("chi", {"ngay": n.isoformat(), "noi_dung": nd, "so_tien": st, "nguoi": frappe.session.user, "khoa": khoa})
	_luu(doc, "Ghi khoản chi: %s, %s đ" % (nd, "{:,}".format(st).replace(",", ".")))
	return _cho_man(doc)


@frappe.whitelist()
def xoa_chi(ma=None, dong=None):
	"""Bỏ khoản chi ghi nhầm: người ghi hoặc giám đốc. Nhật ký giữ số đã bỏ."""
	doc = _doc_khoa(ma)
	_kiem(doc, "chi", "Kế hoạch này không sửa khoản chi được.")
	bo = [c for c in doc.chi if c.name == dong]
	if bo:
		if bo[0].nguoi != frappe.session.user and not _bac()[1]:
			frappe.throw("Khoản chi này do người khác ghi. Nhờ người đó hoặc giám đốc bỏ.", frappe.PermissionError)
		doc.set("chi", [c for c in doc.chi if c.name != dong])
		for i, c in enumerate(doc.chi, 1):
			c.idx = i
		_luu(doc, "Bỏ khoản chi: %s, %s đ" % (bo[0].noi_dung, "{:,}".format(int(bo[0].so_tien or 0)).replace(",", ".")))
	return _cho_man(doc)


@frappe.whitelist()
def duyet(ma=None, ban_luu=None):
	"""Giám đốc duyệt ngân sách đang thấy trên màn; số vừa đổi ở máy khác thì phải xem lại."""
	doc = _doc_khoa(ma)
	if doc.trang_thai != TT_GD or _doi(doc, ban_luu):
		_kiem(doc, "xem", "Kế hoạch này không có việc giao cho bạn nên không mở được.")
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "duyet", "Chỉ giám đốc duyệt ngân sách marketing.")
	doc.nguoi_duyet, doc.duyet_luc, doc.ly_do_tra = frappe.session.user, _b()._bay_gio(), ""
	_luu(doc, "Duyệt ngân sách %s đ" % "{:,}".format(int(doc.ngan_sach or 0)).replace(",", "."), TT_CHAY)
	_bao(doc, "duyet", [doc.nguoi_lap])
	return _cho_man(doc)


@frappe.whitelist()
def tra_lai(ma=None, ban_luu=None, ly_do=None):
	doc = _doc_khoa(ma)
	if doc.trang_thai != TT_GD or _doi(doc, ban_luu):
		_kiem(doc, "xem", "Kế hoạch này không có việc giao cho bạn nên không mở được.")
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "duyet", "Chỉ giám đốc trả lại ngân sách marketing.")
	ly_do = str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi lý do để Marketing biết sửa gì.")
	doc.ly_do_tra = ly_do
	_luu(doc, "Trả lại ngân sách: %s" % ly_do, TT_TRA)
	_bao(doc, "tra", [doc.nguoi_lap], ly_do[:200])
	return _cho_man(doc)


@frappe.whitelist()
def huy(ma=None, ly_do=None):
	doc = _doc_khoa(ma)
	if doc.trang_thai == TT_HUY:
		_kiem(doc, "xem", "Kế hoạch này không có việc giao cho bạn nên không mở được.")
		return _cho_man(doc)
	_kiem(doc, "huy", "Kế hoạch %s nên không huỷ được." % doc.trang_thai.lower())
	ly_do = str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi lý do huỷ để người được giao việc biết.")
	doc.ly_do_huy = ly_do
	_luu(doc, "Huỷ kế hoạch: %s" % ly_do, TT_HUY)
	_bao(doc, "huy", [v.nguoi for v in doc.viec if not int(v.xong or 0)], ly_do[:200])
	return _cho_man(doc)


@frappe.whitelist()
def tao_bai(ma=None, dong=None):
	"""Việc viết bài: tạo bài nháp trong Bài đăng mạng xã hội, giờ hẹn để người soạn chọn. Đã tạo thì trả đúng bài đó."""
	from vagabond import bai_dang as bd
	doc = _doc_khoa(ma)
	_kiem(doc, "viec", "Chỉ người soạn được bài đăng tạo bài từ kế hoạch.")
	v = _dong(doc, dong)
	if not (v.bai_dang and frappe.db.exists(bd.DT, v.bai_dang)):
		bai = bd.tao()["bai"]
		bai = bd.luu(bai["name"], bai["ban_luu"], {"y_chinh": "%s: %s" % (doc.ten, v.ten)})["bai"]
		v.bai_dang = bai["name"]
		_luu(doc, "Tạo bài đăng cho việc: %s" % v.ten)
	return _cho_man(doc, bai_moi=v.bai_dang)


@frappe.whitelist()
def banh_con():
	"""v1229: bánh mùa còn bán bao nhiêu, nên đăng món nào. Cùng một bản số với Việc hôm nay và Kiểm bánh. Chỉ đọc."""
	if not any(_bac()):
		frappe.throw("Phần này dành cho người soạn được kế hoạch marketing.", frappe.PermissionError)
	from vagabond import mua_vu_dem
	T = mua_vu_dem.T
	thu_tu = [k for k, _ten in T.NEN]
	ds = [dict({k: d[k] for k in ("ma", "ten", "hinh", "con", "chua_so", "da_ban", "nhip", "thua", "den_ngay", "dem_luc", "dem_cu", "cho_chot", "tren_web", "ten_mua")}, nen=T.nen_dang(d))
		for d in mua_vu_dem.tinh_hinh()]
	ds.sort(key=lambda d: (thu_tu.index(d["nen"]), -d["thua"], -d["con"], d["ten"]))
	return {"ds": ds, "nen": [{"k": k, "ten": t} for k, t in T.NEN]}


@frappe.whitelist(methods=["POST"])
def soan_bai_banh(ma=None):
	"""Tạo bài nháp cho một món đang nên đăng. Người soạn vẫn xem, sửa, xin duyệt như mọi bài."""
	from vagabond import bai_dang as bd
	d = next((x for x in banh_con()["ds"] if x["ma"] == ma), None)
	if not d or d["nen"] not in ("day", "ban"):
		frappe.throw("Món này lúc này không nên đăng bài. Tải lại màn để xem số mới.")
	bai = bd.tao()["bai"]
	y = "%s, đang nhận đặt trên web tới hết ngày %s. Không ghi số lượng còn lại trong bài." % (d["ten"], ngay(d["den_ngay"]).strftime("%d/%m"))
	return {"bai": bd.luu(bai["name"], bai["ban_luu"], {"y_chinh": y})["bai"]["name"]}


def brief_cua_viec(nguon):
	"""brief_thiet_ke.tao gọi trước khi tạo brief: khoá kế hoạch rồi đọc brief việc này đã có. Rỗng là chưa có."""
	ma, _x, dong = str(nguon or "").partition("|")
	if not dong or not frappe.db.exists(DT, ma):
		return ""
	doc = _doc_khoa(ma)
	v = next((x for x in doc.viec if x.name == dong), None)
	return v.brief if v and v.brief and frappe.db.exists(_b().DT, v.brief) else ""


def noi_brief(nguon, brief):
	"""brief_thiet_ke.tao gọi khi brief được viết từ một việc của kế hoạch: nối vào việc và đánh dấu xong.
	Việc vừa bị bỏ hay kế hoạch vừa huỷ thì thôi, brief vẫn gửi bình thường."""
	ma, _x, dong = str(nguon or "").partition("|")
	if not dong or not frappe.db.exists(DT, ma):
		return
	doc = _doc_khoa(ma)
	v = next((x for x in doc.viec if x.name == dong), None)
	if not v or v.brief or not _quyen(doc)["viec"]:
		return
	v.brief = brief
	_xong(v, 1)
	_luu(doc, "Gửi brief %s, xong việc: %s" % (brief, v.ten))


# ------------------------------------------------------------ Việc cần làm, nhắc hạn


def _viec_toi_han(user=None, toi=None, chi_ma=None):
	"""Việc chưa xong có hạn tới ngày `toi` (mặc định hôm nay), của kế hoạch đang mở."""
	gt = {"toi": toi or _b()._hom_nay(), "user": user, "ma": tuple(chi_ma or ()) or ("",)}
	return frappe.db.sql("""select k.name as ma, k.ten as ke_hoach, v.ten, v.han, v.nguoi from `tab%s` v join `tab%s` k on k.name = v.parent and v.parenttype = '%s'
		where k.trang_thai in ('%s') and v.xong = 0 and v.han <= %%(toi)s %s %s order by v.han asc, k.ngay asc, v.idx asc"""
		% (DT_VIEC, DT, DT, "','".join(TT_MO), "and v.nguoi = %(user)s" if user else "", "and k.name in %(ma)s" if chi_ma is not None else ""), gt, as_dict=True)


def viec(nguoi, vai):
	"""Dòng Việc cần làm: mỗi kế hoạch một dòng gom việc tới hạn trong 3 ngày của đúng người này;
	giám đốc thêm ngân sách chờ duyệt; người lập thêm ngân sách bị trả lại."""
	from vagabond import bai_dang as bd
	from vagabond import viec_tu_dong as vtd
	hn, ra, gom = _b()._hom_nay(), [], {}
	for r in _viec_toi_han(nguoi, hn + timedelta(days=3)):
		gom.setdefault(r.ma, []).append(r)
	for ma, ds in gom.items():
		tre = ngay(ds[0].han) < hn
		d = vtd.dong_viec("ke_hoach_mkt", ma, "Việc marketing tới hạn", "%s · %s%s" % (ds[0].ke_hoach, ds[0].ten, " và %d việc nữa" % (len(ds) - 1) if len(ds) > 1 else ""), str(ds[0].han), tre)
		if not tre:
			d["tt"] = "cho_lam"
		ra.append(d)

	def them(loc, nhom, tt):
		for r in frappe.get_all(DT, filters=loc, fields=["name", "ten", "ngay", "ngan_sach"], order_by="ngay asc", limit_page_length=0):
			d = vtd.dong_viec("ke_hoach_mkt", r.name, nhom, "%s · %s đ" % (r.ten, "{:,}".format(int(r.ngan_sach or 0)).replace(",", ".")), str(r.ngay or ""), False)
			d["tt"] = tt
			ra.append(d)
	if bd.la_giam_doc(set(vai or ())):
		them({"trang_thai": TT_GD}, "Ngân sách marketing chờ duyệt", "cho_duyet")
	them({"trang_thai": TT_TRA, "nguoi_lap": nguoi}, "Ngân sách marketing bị trả lại", "tra_lai")
	return ra


def nhac_han(chi_ma=None):
	"""08:20 mỗi sáng: mỗi người một tin gom mọi việc tới hạn hôm nay hoặc đã trễ. chi_ma: chỉ xét các
	kế hoạch này (ca kiểm tích hợp)."""
	from vagabond import kenh_zalo
	hn, theo = _b()._hom_nay(), {}
	for r in _viec_toi_han(chi_ma=chi_ma):
		if r.nguoi:
			theo.setdefault(r.nguoi, []).append(r)
	for u, ds in theo.items():
		td, dong = tin_nhac(ds, hn)
		mot = len({r.ma for r in ds}) == 1
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="mkt_ke_hoach", link=_link(ds[0].ma if mot else ""), khoa="ke_hoach_mkt_nhac:%s:%s" % (u, hn),
			nguoi_giu=[[u]], kiem="ke_hoach_mkt_con_mo", nguon="viec:%s" % u)
	return len(theo)
