# -*- coding: utf-8 -*-
"""Đơn event, tea break có chi tiết gói (v930). PHẦN THUẦN: không chạm Frappe.

Anh Việt chọn hướng A ngày 21/12/2026: Sales lên đơn event ngay trên app, thôi lên
Pancake bằng một mã gói. Một đơn mang đủ món trong gói (món có mã và món bếp làm
riêng chưa có mã), số khách, ngày giờ giao. Khách sửa thì Sales lưu bản mới, máy
ghi khách đổi gì để bếp đọc đúng phần đổi. Sửa trong 24 giờ trước giờ giao thì
bếp trưởng phải đồng ý mới lưu.

Đơn event nằm trên doctype Hop Dong Ban Hang (trạng thái Đang thực hiện), nên màn
Đơn tiệc / B2B, xuất nguyên liệu và lãi lỗ theo dự án (tiec.py) dùng lại được.
"""

import datetime
import hashlib
import json
import re

# Mã đơn: EV + năm tháng + gạch + số chạy trong tháng (EV2612-015). Gạch ngang giữ mã không
# thành một dãy số dài (cổng gửi tin chặn dãy giống số tài khoản). Bộ đếm của Frappe (tabSeries)
# cấp số, khoá dòng nên hai người lưu cùng lúc không trùng mã.
TIEN_TO_MA = "EV"
SO_CHU_SO = 3
GIO_KHOA = 24

# Loại của Hop Dong Ban Hang dùng cho đơn event. B2B sỉ có màn riêng.
LOAI = (
	("Teabreak", "Tea break"),
	("Event - Catering", "Event"),
	("Bánh thiết kế", "Bánh thiết kế riêng"),
	("Khác", "Khác"),
)
TEN_LOAI = dict(LOAI)

TT_HUY = "Huỷ"
TT_CHAY = "Đang thực hiện"

# Trạng thái trên từng dòng (2b điều 3): màu đi kèm chữ.
TT_DONG = (
	("xin_doi", "Khách xin đổi", "do"),
	("bep_chua_xem", "Bếp chưa xem", "vang"),
	("sap_toi", "Sắp tới", "xanh"),
	("da_qua", "Đã qua", "xam"),
	("huy", "Đã huỷ", "xam"),
)

_GIO = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")


def tien_to_ma(hom_nay):
	"""'EV2612-' cho tháng 12/2026: phần đứng trước số chạy (getseries đếm theo phần này). THUẦN."""
	d = _ngay(hom_nay) or datetime.date.today()
	return "%s%02d%02d-" % (TIEN_TO_MA, d.year % 100, d.month)


def _ngay(x):
	if isinstance(x, datetime.datetime):
		return x.date()
	if isinstance(x, datetime.date):
		return x
	s = str(x or "").strip()[:10]
	try:
		return datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
	except (ValueError, IndexError):
		return None


def chuan_gio(s):
	"""'8:0', '08:00', '8h' -> '08:00'. Rỗng trả ''. Sai dạng trả None. THUẦN."""
	t = str(s or "").strip().lower().replace("h", ":").replace(".", ":")
	if not t:
		return ""
	if t.endswith(":"):
		t += "00"
	if ":" not in t:
		t += ":00"
	a, b = t.split(":", 1)
	if len(b) == 1:
		b = "0" + b
	m = _GIO.match("%s:%s" % (a, b))
	if not m:
		return None
	return "%02d:%s" % (int(m.group(1)), m.group(2))


def _so(x):
	try:
		return float(str(x).replace(",", "."))
	except (TypeError, ValueError):
		return None


def _gon(x):
	return " ".join(str(x or "").split())


def chuan_dong(ds):
	"""Dòng món người gõ -> (dòng sạch, lỗi). THUẦN.

	Dòng không tên bị bỏ. Số lượng phải lớn hơn 0 (0 là gõ thiếu, không phải chọn).
	Món có mã thì 'ma' là mã danh mục, máy chủ kiểm lại mã ở cửa ghi."""
	ra, loi = [], []
	for i, x in enumerate(ds or []):
		x = x or {}
		ten = _gon(x.get("ten"))
		ma = _gon(x.get("ma"))
		if not ten and not ma and not _gon(x.get("mon_goc")):
			continue
		sl = _so(x.get("sl"))
		if sl is None or sl <= 0:
			loi.append("Dòng %d (%s): số lượng phải lớn hơn 0." % (i + 1, ten or ma))
			continue
		d = {
			"ma": ma, "ten": ten or ma, "sl": sl, "dvt": _gon(x.get("dvt")),
			"ghi_chu": _gon(x.get("ghi_chu")), "lam_rieng": 0 if ma else 1,
			"mon_goc": "", "ty_le": 0, "hop": "",
		}
		# v1019 (anh Việt 24/12): món làm riêng "Làm từ món có sẵn": bánh gốc, cỡ, hộp.
		if not ma:
			d["mon_goc"] = _gon(x.get("mon_goc"))
			d["hop"] = _gon(x.get("hop"))
			if d["mon_goc"]:
				tl = chuan_ty_le(x.get("ty_le"))
				if tl is None:
					loi.append("Dòng %d (%s): chọn cỡ 1/2, 1/3, 1/4 hoặc ghi phần trăm từ 1 tới 100." % (i + 1, ten or d["mon_goc"]))
					continue
				d["ty_le"] = tl
		ra.append(d)
	return ra, loi


# Cỡ hay dùng khi cắt nhỏ bánh có sẵn cho vừa ngân sách khách (Bûche cắt 1/3...).
CO_SAN = (("1/2", 0.5), ("1/3", 0.3333), ("1/4", 0.25))


def chuan_ty_le(x):
	"""'1/3', '35%', '35', 0.5 -> tỷ lệ cỡ so với bánh gốc, trong (0, 1]. Sai dạng hay ngoài
	khoảng -> None. Số lớn hơn 1 hiểu là phần trăm (35 là 35%). THUẦN."""
	if x is None or isinstance(x, bool):
		return None
	s = str(x).strip().replace(" ", "").replace(",", ".")
	if not s:
		return None
	try:
		if "/" in s:
			a, b = s.split("/", 1)
			v = float(a) / float(b)
		elif s.endswith("%"):
			v = float(s[:-1]) / 100
		else:
			v = float(s)
			if v > 1:
				v = v / 100
	except (ValueError, ZeroDivisionError):
		return None
	if not (0 < v <= 1):
		return None
	return round(v, 4)


def ten_co(ty_le):
	"""0.3333 -> '1/3', 0.35 -> '35%', 1 -> 'nguyên cỡ'. THUẦN."""
	v = float(ty_le or 0)
	if v >= 0.9999:
		return "nguyên cỡ"
	for ten, x in CO_SAN:
		if abs(v - x) < 0.0005:
			return ten
	return "%s%%" % so_gon(round(v * 100, 1))


def nvl_lam_tu(thanh_phan, so_ra, ty_le, sl):
	"""Nguyên liệu cho sl cái cỡ ty_le, từ thành phần công thức bánh gốc. THUẦN.

	thanh_phan: [(mã, số lượng)] cho so_ra cái bánh gốc. Trả [(mã, số lượng cần)]."""
	he = float(ty_le or 0) * float(sl or 0) / (float(so_ra or 0) or 1)
	return [(ma, float(q) * he) for ma, q in (thanh_phan or []) if ma and float(q or 0) > 0]


def gom_nvl(*ds):
	"""Cộng dồn nhiều danh sách [(mã, số lượng)], giữ thứ tự gặp đầu. THUẦN."""
	thu_tu, tong = [], {}
	for d in ds:
		for ma, q in d or []:
			if ma not in tong:
				tong[ma] = 0.0
				thu_tu.append(ma)
			tong[ma] += float(q or 0)
	return [(ma, tong[ma]) for ma in thu_tu]


def bo_bao_bi(tp, la_bao_bi):
	"""Công thức bánh gốc bỏ dòng bao bì (hộp, túi của bánh bán lẻ). THUẦN.

	Codex #1002: bánh làm từ món có sẵn dùng hộp Sales chọn trên dòng đơn; hộp gốc nhân cỡ thì đơn 10 cái cỡ 1/2
	đòi thêm 5 hộp lớn và giá vốn đội giá hộp gốc. Một quy tắc cho nhu cầu, xuất cho event và giá vốn.
	tp: [(mã, sl, ...)]; la_bao_bi: hàm mã -> True nếu mã thuộc nhóm Bao bì."""
	return [x for x in tp or [] if x[0] and not la_bao_bi(x[0])]


def von_lam_tu(dong_bom, so_ra, ty_le):
	"""Giá vốn một cái làm từ bánh gốc: tổng thành tiền các dòng công thức (đã bỏ bao bì) chia số ra, nhân cỡ. THUẦN.
	dong_bom: [(mã, sl, thành tiền)]."""
	tl = chuan_ty_le(ty_le) or 0
	tong = sum(float(x[2] or 0) for x in dong_bom or [])
	return tong / (float(so_ra or 0) or 1) * tl


def nhu_cau_don(mon, cong_thuc):
	"""Nguyên liệu và hộp cả đơn cần, từ các dòng làm từ món có sẵn và dòng có hộp. THUẦN.

	cong_thuc: {mã bánh gốc: (số ra, [(mã, sl)])}; thiếu công thức thì bỏ qua dòng đó."""
	nvl, hop = [], []
	for m in mon or []:
		if m.get("mon_goc") and m["mon_goc"] in cong_thuc:
			so_ra, tp = cong_thuc[m["mon_goc"]]
			nvl.append(nvl_lam_tu(tp, so_ra, m.get("ty_le"), m.get("sl")))
		if m.get("hop"):
			hop.append([(m["hop"], float(m.get("sl") or 0))])
	return gom_nvl(*nvl), gom_nvl(*hop)


def thieu_hang(can, ton):
	"""[(mã, cần)] và {mã: tồn} -> [(mã, cần, tồn, thiếu)] chỉ dòng thiếu. THUẦN."""
	ra = []
	for ma, q in can or []:
		co = float((ton or {}).get(ma) or 0)
		if q - co > 1e-6:
			ra.append((ma, q, co, q - co))
	return ra


def _khoa_dong(d):
	return d["ma"] if d.get("ma") else "r:" + d["ten"].lower()


def _theo_dong(ds):
	"""Dòng món theo khoá (mã hoặc tên món làm riêng) kèm lần xuất hiện thứ mấy, để hai dòng
	trùng tên không đè nhau khi so hai bản (Codex #913). THUẦN."""
	ra, dem = {}, {}
	for d in ds or []:
		k = _khoa_dong(d)
		dem[k] = dem.get(k, 0) + 1
		ra[(k, dem[k])] = d
	return ra


def _sl_dv(d):
	return so_gon(d["sl"]) + (" " + d["dvt"] if d.get("dvt") else "")


def chuan_mst(s):
	"""THUẦN. Mã số thuế khách gõ -> chỉ số (10 công ty, 12 hộ kinh doanh, 13 chi nhánh).
	Rỗng -> "" (không có mã). Sai dạng -> None để cửa ghi chặn."""
	so = "".join(c for c in str(s or "") if c.isdigit())
	if not so and not str(s or "").strip():
		return ""
	return so if len(so) in (10, 12, 13) else None


def mo_ta_thuc_don(mon):
	"""THUẦN. Ô Mô tả mà màn Đơn tiệc / Xuất cho event đọc làm thực đơn: giữ đơn vị (4 bình khác 4 lít)."""
	return "\n".join("- %s x %s%s" % (m["ten"], _sl_dv(m), (" (%s)" % m["ghi_chu"]) if m.get("ghi_chu") else "")
		for m in mon)


def so_gon(x):
	"""1.0 -> '1', 1.5 -> '1,5'. THUẦN."""
	f = float(x or 0)
	if f == int(f):
		return str(int(f))
	return ("%.3f" % f).rstrip("0").rstrip(".").replace(".", ",")


def tien(x):
	"""18500000 -> '18.500.000'. THUẦN."""
	return "{:,.0f}".format(float(x or 0)).replace(",", ".")


DAU_DON = (
	("ten", "Tên event", None),
	("ngay", "Ngày giao", "ngay"),
	("gio", "Giờ giao", None),
	("dia_diem", "Địa điểm", None),
	("so_khach", "Số khách", "so"),
	("gia_tri", "Giá gói", "tien"),
	("ghi_chu_bep", "Ghi chú bếp", None),
	("co_in", "In logo, thiệp", "co"),
	("noi_dung_in", "Nội dung in", None),
)


def _hien(gt, kieu):
	if gt in (None, ""):
		return "(trống)"
	if kieu == "ngay":
		d = _ngay(gt)
		return d.strftime("%d/%m") if d else str(gt)
	if kieu == "so":
		return so_gon(gt)
	if kieu == "tien":
		return tien(gt)
	if kieu == "co":
		return "Có" if gt else "Không"
	return str(gt)


def so_sanh(cu, moi):
	"""Khách đổi gì giữa hai bản: danh sách câu ngắn, món trước rồi tới đầu đơn. THUẦN.

	cu, moi: {ten, ngay, gio, dia_diem, so_khach, gia_tri, ghi_chu_bep, mon: [dòng sạch]}.
	cu rỗng (đơn mới) trả []."""
	if not cu:
		return []
	ra = []
	a = _theo_dong(cu.get("mon"))
	b = _theo_dong(moi.get("mon"))
	for k, d in b.items():
		if k not in a:
			ra.append("Thêm %s: %s" % (d["ten"], _sl_dv(d)))
			continue
		o = a[k]
		if float(o["sl"]) != float(d["sl"]):
			chenh = float(d["sl"]) - float(o["sl"])
			ra.append("%s%s %s (%s → %s)" % ("+" if chenh > 0 else "-", so_gon(abs(chenh)), d["ten"],
				so_gon(o["sl"]), so_gon(d["sl"])))
		if (o.get("dvt") or "") != (d.get("dvt") or ""):
			ra.append("Đơn vị %s: %s → %s" % (d["ten"], o.get("dvt") or "(trống)", d.get("dvt") or "(trống)"))
		if (o.get("ghi_chu") or "") != (d.get("ghi_chu") or ""):
			ra.append("Ghi chú %s: %s" % (d["ten"], d.get("ghi_chu") or "(bỏ)"))
		if (o.get("mon_goc") or "") != (d.get("mon_goc") or ""):
			ra.append("Bánh gốc %s: %s → %s" % (d["ten"], o.get("ten_goc") or o.get("mon_goc") or "(không)",
				d.get("ten_goc") or d.get("mon_goc") or "(không)"))
		elif d.get("mon_goc") and abs(float(o.get("ty_le") or 0) - float(d.get("ty_le") or 0)) > 1e-6:
			ra.append("Cỡ %s: %s → %s" % (d["ten"], ten_co(o.get("ty_le")), ten_co(d.get("ty_le"))))
		if (o.get("hop") or "") != (d.get("hop") or ""):
			ra.append("Hộp %s: %s → %s" % (d["ten"], o.get("ten_hop") or o.get("hop") or "(không)",
				d.get("ten_hop") or d.get("hop") or "(không)"))
	for k, o in a.items():
		if k not in b:
			ra.append("Bỏ %s (%s)" % (o["ten"], _sl_dv(o)))
	for k, nhan, kieu in DAU_DON:
		x, y = cu.get(k), moi.get(k)
		if kieu in ("so", "tien", "co"):
			x, y = float(x or 0), float(y or 0)
		elif kieu == "ngay":
			x, y = str(x or "")[:10], str(y or "")[:10]
		else:
			x, y = _gon(x), _gon(y)
		if x != y:
			ra.append("%s %s → %s" % (nhan, _hien(x, kieu), _hien(y, kieu)))
	return ra


# Ô nghiệp vụ của đơn event chỉ đổi qua vagabond.don_event (Codex #913 vòng 2): Desk hay
# đường khác sửa thì bỏ qua khoá 24 giờ, số bản, lịch sử và tin bếp.
TRUONG_KHOA = ("ma_event", "trang_thai", "ten", "loai", "ngay_su_kien", "gio_giao", "thoi_gian_giao",
	"dia_diem_giao", "so_khach", "gia_tri", "ghi_chu_bep", "khach_hang", "ten_khach", "sdt_khach", "mo_ta",
	"ban_so", "bep_xem_ban", "lich_su_event", "doi_cho_bep", "co_in", "noi_dung_in", "brief_in", "viec_bo_phan", "tra_sau_hd")
TRUONG_MON = ("item_code", "ten", "sl", "dvt", "ghi_chu", "lam_rieng", "mon_goc", "ty_le", "hop")


def _gt_so(v):
	if v in (None, ""):
		return ""
	try:
		f = float(v)
		return str(int(f)) if f == int(f) else repr(f)
	except (TypeError, ValueError):
		return str(v).strip()


def truong_bi_doi(cu, moi):
	"""Ô nghiệp vụ nào của đơn event khác giữa bản cũ và bản đang lưu. cu, moi: dict có các ô
	TRUONG_KHOA và 'mon_event' (danh sách dict). Trả danh sách tên ô (mon_event nếu bảng món đổi). THUẦN."""
	ra = [k for k in TRUONG_KHOA if _gt_so((cu or {}).get(k)) != _gt_so((moi or {}).get(k))]
	mon = lambda d: [tuple(_gt_so(x.get(k)) for k in TRUONG_MON) for x in (d or {}).get("mon_event") or []]
	if mon(cu) != mon(moi):
		ra.append("mon_event")
	return ra


def khoa_tin_bep(ten, kieu, ban_so, ma_yc=None):
	"""Khoá chống gửi trùng tin bếp. Tin xin đổi kèm mã yêu cầu: yêu cầu sau (thay A, hay gửi lại
	sau khi bị từ chối) cùng số bản vẫn là tin mới (Codex #913 vòng 2). THUẦN."""
	k = "event:%s:%s:%s" % (ten, kieu, int(ban_so or 0))
	return k + ":" + ma_yc if (kieu == "xin_doi" and ma_yc) else k


def dung_yeu_cau(cho, ban_cho):
	"""Bếp trưởng đang duyệt đúng bản xin đổi đang chờ chưa. Bắt buộc có mã; bản xin đổi
	không có ma_yc thì không duyệt được, Sales gửi lại. THUẦN."""
	ma = (cho or {}).get("ma_yc")
	return bool(ma) and str(ban_cho or "") == str(ma)


def moc_giao(ngay, gio):
	"""Ngày giờ giao. Thiếu giờ thì tính đầu ngày (khoá sớm hơn, không muộn hơn). THUẦN."""
	d = _ngay(ngay)
	if not d:
		return None
	g = chuan_gio(gio) or "00:00"
	return datetime.datetime(d.year, d.month, d.day, int(g[:2]), int(g[3:]))


def da_khoa_sua(ngay, gio, bay_gio, gio_khoa=GIO_KHOA):
	"""Đã vào 24 giờ trước giờ giao chưa (kể cả đã qua giờ giao). THUẦN."""
	m = moc_giao(ngay, gio)
	if not m or not bay_gio:
		return False
	return bay_gio >= m - datetime.timedelta(hours=gio_khoa)


def tt_dong(r, hom_nay):
	"""Khoá trạng thái của một đơn trên danh sách. THUẦN."""
	if r.get("trang_thai") == TT_HUY:
		return "huy"
	if r.get("cho_bep"):
		return "xin_doi"
	d, h = _ngay(r.get("ngay")), _ngay(hom_nay)
	if d and h and d < h:
		return "da_qua"
	if int(r.get("ban_so") or 0) > int(r.get("bep_xem_ban") or 0):
		return "bep_chua_xem"
	return "sap_toi"


def dem_tt(rows):
	"""Đếm theo trạng thái dòng, đủ mọi khoá (kể cả 0). THUẦN."""
	ra = {k: 0 for k, _n, _m in TT_DONG}
	for r in rows:
		ra[r["tt"]] = ra.get(r["tt"], 0) + 1
	return ra


def tom_tat_mon(mon, toi_da=6):
	"""'Croissant 160, Su kem 100 và 3 món nữa'. THUẦN (2b điều 17: không nối dài vô hạn)."""
	mon = list(mon or [])
	chu = ", ".join("%s %s" % (m["ten"], _sl_dv(m)) for m in mon[:toi_da])
	if len(mon) > toi_da:
		chu += " và %d món nữa" % (len(mon) - toi_da)
	return chu


def cho_bep(thay_doi):
	"""Các dòng thay đổi Bếp cần biết: bỏ dòng tiền (Giá gói...). Tin Zalo nhóm Bếp không mang
	số tiền, và đổi giá không đổi việc bếp làm (Codex #913 vòng 5). THUẦN."""
	dau_tien = tuple("%s " % nhan for _k, nhan, kieu in DAU_DON if kieu == "tien")
	return [x for x in (thay_doi or []) if not str(x).startswith(dau_tien)]


def tin_bep(don, kieu, thay_doi=None):
	"""Tin Zalo cho nhóm Bếp: (tiêu đề, các dòng). Không có tiền (luật tin Bếp). THUẦN.

	kieu: 'moi', 'doi', 'xin_doi', 'huy'."""
	ma = don.get("ma") or ""
	ten = don.get("ten") or ""
	d = _ngay(don.get("ngay"))
	ngay = d.strftime("%d/%m") if d else ""
	gio = don.get("gio") or ""
	dau = {
		"moi": "Đơn event mới %s" % ma,
		"doi": "Khách đổi đơn event %s (bản %s)" % (ma, don.get("ban_so") or ""),
		"xin_doi": "Khách xin đổi đơn event %s sát giờ, chờ bếp trưởng" % ma,
		"huy": "Đơn event %s đã huỷ" % ma,
	}[kieu]
	dong = ["%s · giao %s%s" % (ten, ngay, (" " + gio) if gio else "")]
	if don.get("so_khach"):
		dong.append("%s khách · %s" % (so_gon(don["so_khach"]), don.get("dia_diem") or ""))
	thay_doi = cho_bep(thay_doi)
	if kieu in ("doi", "xin_doi") and thay_doi:
		dong += ["Đổi: " + x for x in thay_doi[:8]]
		if len(thay_doi) > 8:
			dong.append("và %d thay đổi nữa" % (len(thay_doi) - 8))
	elif kieu == "moi":
		dong.append("Món: " + tom_tat_mon(don.get("mon")))
		if don.get("ghi_chu_bep"):
			dong.append("Ghi chú bếp: " + don["ghi_chu_bep"])
	return dau, dong


# Sửa tên, số điện thoại người liên hệ: không đổi bản, bếp không cần xem.
VIEC_SUA_KHACH = "Sửa thông tin khách"
# Chỉ dòng lịch sử bắt đầu bằng chữ này là một bản mới bếp phải làm theo. Bếp trưởng không đồng ý,
# huỷ đơn, sửa thông tin khách cũng ghi lịch sử nhưng không đổi món bếp làm.
VIEC_BAN_MOI = "Lưu bản"


def doi_chua_xem(lich_su, bep_xem_ban):
	"""Các lần đổi bếp chưa xem (bản lớn hơn bản bếp đã xem), mới trước. Bản 1 là lên đơn,
	không phải đổi. THUẦN: màn Event sắp tới tô vàng phần này."""
	xem = int(bep_xem_ban or 0)
	ra = []
	for x in lich_su or []:
		ban = int(x.get("ban") or 0)
		if not str(x.get("viec") or "").startswith(VIEC_BAN_MOI):
			continue
		if ban > max(xem, 1) and x.get("thay_doi"):
			ra.append({"ban": ban, "thay_doi": list(x.get("thay_doi") or [])})
	ra.sort(key=lambda x: -x["ban"])
	return ra


# ============================================================ VIỆC CÁC BỘ PHẬN (v1019)
#
# Anh Việt 24/12/2026: "Gửi vào nhóm là chỉ để thông báo thôi, còn lại tất cả phải thiết kế được
# luồng đồng bộ giữa các bộ phận ở trên app". Mỗi bộ phận có phần việc của mình trên đơn, bấm xong
# thì bên kia thấy. Khách đổi đúng phần bộ phận đó cần thì việc của bộ phận mở lại.
#
# Dấu việc: băm các ô bộ phận đó dựa vào. Bộ phận bấm xong thì máy lưu dấu lúc đó; dấu hiện
# tại khác dấu đã lưu là việc mở lại (Sales sửa hộp, cỡ, số lượng thì Thu mua phải xem lại).

BP_BEP, BP_THU_MUA, BP_MKT, BP_KE_TOAN = "bep", "thu_mua", "mkt", "ke_toan"
BO_PHAN_EV = (
	(BP_BEP, "Bếp", "🍳"),
	(BP_THU_MUA, "Thu mua", "🛒"),
	(BP_MKT, "Marketing", "🎨"),
	(BP_KE_TOAN, "Kế toán", "🧾"),
)
TEN_BP = {k: n for k, n, _i in BO_PHAN_EV}
# Nút bộ phận bấm: khoá -> (bộ phận, chữ trạng thái sau khi bấm).
NUT_BP = {
	"du_hang": (BP_THU_MUA, "Đủ hàng"),
	"da_dat": (BP_THU_MUA, "Đã đặt mua phần thiếu"),
	"da_kiem": (BP_KE_TOAN, "Đã kiểm"),
	"da_sua_brief": (BP_MKT, "Đã cập nhật brief"),
}


def _bam(x):
	return hashlib.md5(json.dumps(x, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:12]


def can_thu_mua(mon):
	"""Đơn có dòng làm từ món có sẵn hoặc dòng có hộp thì Thu mua phải kiểm hàng. THUẦN."""
	return any(m.get("mon_goc") or m.get("hop") for m in mon or [])


def dau_viec(don):
	"""Dấu từng bộ phận theo đúng ô bộ phận đó dựa vào. THUẦN.

	don: {ngay, gia_tri, khach_hang, co_in, noi_dung_in, mon: [...]}."""
	mon = don.get("mon") or []
	return {
		BP_THU_MUA: _bam([str(don.get("ngay") or "")[:10]] + sorted(
			[m.get("mon_goc") or "", round(float(m.get("ty_le") or 0), 4), m.get("hop") or "", float(m.get("sl") or 0)]
			for m in mon if m.get("mon_goc") or m.get("hop"))),
		# Brief in mang tổng số bánh của đơn (evBriefSan, ô Chất liệu): đổi số lượng thì Marketing phải giao lại
		# (Codex #1002 vòng 3). Đơn không in thì không tính số, để đổi số không mở việc Marketing vô cớ.
		BP_MKT: _bam([1 if don.get("co_in") else 0, _gon(don.get("noi_dung_in")), str(don.get("ngay") or "")[:10]]
			+ ([round(sum(float(m.get("sl") or 0) for m in mon), 3)] if don.get("co_in") else [])),
		BP_KE_TOAN: _bam([don.get("khach_hang") or "", float(don.get("gia_tri") or 0)]),
	}


def viec_bo_phan(don, luu, brief=None):
	"""Trạng thái việc từng bộ phận cho khối "Việc các bộ phận". THUẦN.

	luu: {bộ phận: {"tt", "dau", "nguoi", "luc"}} máy đã lưu khi bộ phận bấm.
	brief: {"ma", "trang_thai"} brief in logo, thiệp đã giao (nếu có).
	Mỗi dòng: {bp, ten, can (1 là đơn cần bộ phận này), xong, mo_lai, tt (chữ), nut: [khoá]}."""
	luu = luu or {}
	dau = dau_viec(don)
	ra = []
	ban, xem = int(don.get("ban_so") or 0), int(don.get("bep_xem_ban") or 0)
	ra.append({"bp": BP_BEP, "xong": 1 if xem >= ban else 0, "mo_lai": 1 if 0 < xem < ban else 0,
		"tt": ("Đã xem bản %d" % ban) if xem >= ban else ("Chưa xem bản %d" % ban), "nut": []})
	# Thu mua
	if can_thu_mua(don.get("mon")):
		x = luu.get(BP_THU_MUA) or {}
		dung = x.get("dau") == dau[BP_THU_MUA]
		ra.append({"bp": BP_THU_MUA, "xong": 1 if dung else 0, "mo_lai": 1 if x and not dung else 0,
			"tt": x.get("tt") if dung else ("Khách đổi hộp, cỡ, số lượng: kiểm lại" if x else "Cần kiểm hàng"),
			"nut": [] if dung else ["du_hang", "da_dat"]})
	# Marketing: chỉ khi có in logo, thiệp. Việc làm trên brief thiết kế (màn Brief thiết kế có sẵn).
	if don.get("co_in"):
		x = luu.get(BP_MKT) or {}
		b = brief or {}
		dung = x.get("dau") == dau[BP_MKT]
		if not b.get("ma") or b.get("trang_thai") == "Đã huỷ":
			r = {"xong": 0, "mo_lai": 0, "tt": "Cần giao brief thiết kế", "nut": ["giao_brief"]}
		elif not dung and b.get("trang_thai") == "Đã duyệt":
			# Codex #1002: brief đã duyệt không sửa được nữa; khách đổi nội dung in thì giao brief mới thay brief cũ.
			r = {"xong": 0, "mo_lai": 1, "tt": "Khách đổi nội dung in sau khi thiết kế đã duyệt: giao brief mới",
				"nut": ["giao_brief", "mo_brief"]}
		elif not dung:
			r = {"xong": 0, "mo_lai": 1, "tt": "Khách đổi nội dung in: sửa brief", "nut": ["mo_brief", "da_sua_brief"]}
		elif b.get("trang_thai") == "Đã duyệt":
			r = {"xong": 1, "mo_lai": 0, "tt": "Thiết kế đã duyệt", "nut": ["mo_brief"]}
		else:
			r = {"xong": 0, "mo_lai": 0, "dang": 1, "tt": "Brief: %s" % (b.get("trang_thai") or ""), "nut": ["mo_brief"]}
		r["bp"] = BP_MKT
		ra.append(r)
	x = luu.get(BP_KE_TOAN) or {}
	dung = x.get("dau") == dau[BP_KE_TOAN]
	cho = int(don.get("cho_ghi_so") or 0)
	r = {"bp": BP_KE_TOAN, "xong": 1 if dung and not cho else 0, "mo_lai": 1 if x and not dung else 0,
		"tt": x.get("tt") if dung else ("Khách hoặc giá gói đổi: kiểm lại" if x else "Cần kiểm khách, giá, cọc"),
		"nut": [] if dung else ["da_kiem"]}
	# v1019: phiếu thu (tiền mặt, thẻ, chuyển khoản) Sales ghi cho đơn chờ kế toán ghi sổ là việc của kế toán.
	if cho:
		r["tt"] = "%d phiếu thu chờ ghi sổ" % cho + ("" if dung else " · " + r["tt"])
	ra.append(r)
	for r in ra:
		r["ten"] = TEN_BP[r["bp"]]
	return ra


def bam_xong(luu, don, nut, nguoi, luc):
	"""Ghi lần bộ phận bấm nút: lưu dấu hiện tại của bộ phận đó. Trả bản luu mới. THUẦN."""
	if nut not in NUT_BP:
		raise ValueError(nut)
	bp, tt = NUT_BP[nut]
	moi = dict(luu or {})
	moi[bp] = {"tt": tt, "dau": dau_viec(don)[bp], "nguoi": nguoi, "luc": luc}
	return moi


def gan_dau_brief(luu, don, nguoi, luc):
	"""Giao brief in logo, thiệp: lưu dấu Marketing lúc giao. THUẦN."""
	moi = dict(luu or {})
	moi[BP_MKT] = {"tt": "Đã giao brief", "dau": dau_viec(don)[BP_MKT], "nguoi": nguoi, "luc": luc}
	return moi



# ============================================================ TIỀN CỦA ĐƠN (v1019)

def tien_don(gia_tri, phieu, nap):
	"""Giá gói, đã ghi sổ, chờ kế toán ghi sổ, còn phải thu. THUẦN.

	phieu: phiếu thanh toán của đơn [{so_tien, da_thu, huy}]; da_thu chỉ cộng khi kế toán ghi sổ.
	nap: phiếu nạp gắn các phiếu đó [{so_tien, docstatus}] (đã lọc bỏ phiếu huỷ). Chờ ghi sổ là nháp."""
	da = sum(float(p.get("da_thu") or 0) for p in phieu or [])
	cho = sum(float(n.get("so_tien") or 0) for n in nap or [] if int(n.get("docstatus") or 0) == 0)
	gt = float(gia_tri or 0)
	return {"gia_tri": gt, "da_ghi_so": round(da), "cho_ghi_so": round(cho), "con": round(max(0.0, gt - da - cho))}


def xet_ghi_tien(tien, td):
	"""Ghi khách trả `tien` cho đơn được không: lớn hơn 0, không vượt phần còn phải thu (lệch 1 đồng). THUẦN."""
	t = float(tien or 0)
	if t <= 0:
		return False, "Số tiền phải lớn hơn 0."
	if float(td.get("gia_tri") or 0) <= 0:
		return False, "Đơn chưa có giá gói. Sales sửa đơn, ghi giá gói trước."
	if t > float(td.get("con") or 0) + 1:
		return False, "Khách trả %s đ, nhiều hơn số còn phải thu %s đ (đã tính cả phiếu chờ kế toán ghi sổ)." % (
			tien_chu(t), tien_chu(td.get("con")))
	return True, ""


def tien_chu(x):
	return "{:,.0f}".format(float(x or 0)).replace(",", ".")


def chon_phieu_cho(tien, phieu, nap_cho):
	"""Phiếu thanh toán đang chờ của đơn chứa được khoản này (còn = số tiền - đã thu - phiếu nạp chưa ghi sổ),
	cũ trước. Không có thì "" (máy lập phiếu mới). THUẦN."""
	for p in phieu or []:
		if p.get("huy") or p.get("xong"):
			continue
		con = float(p.get("so_tien") or 0) - float(p.get("da_thu") or 0) - float((nap_cho or {}).get(p["ma"]) or 0)
		if float(tien or 0) <= con + 1:
			return p["ma"]
	return ""
