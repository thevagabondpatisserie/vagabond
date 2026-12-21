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
		if not ten and not ma:
			continue
		sl = _so(x.get("sl"))
		if sl is None or sl <= 0:
			loi.append("Dòng %d (%s): số lượng phải lớn hơn 0." % (i + 1, ten or ma))
			continue
		ra.append({
			"ma": ma, "ten": ten or ma, "sl": sl, "dvt": _gon(x.get("dvt")),
			"ghi_chu": _gon(x.get("ghi_chu")), "lam_rieng": 0 if ma else 1,
		})
	return ra, loi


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
	for k, o in a.items():
		if k not in b:
			ra.append("Bỏ %s (%s)" % (o["ten"], _sl_dv(o)))
	for k, nhan, kieu in DAU_DON:
		x, y = cu.get(k), moi.get(k)
		if kieu in ("so", "tien"):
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
	"ban_so", "bep_xem_ban", "lich_su_event", "doi_cho_bep")
TRUONG_MON = ("item_code", "ten", "sl", "dvt", "ghi_chu", "lam_rieng")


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
