"""v958 Giảm giá Food App, phần THUẦN: lãi còn lại khi giảm, mức giảm tối đa, xếp nhóm món, kết quả đợt.

Số của một món là số THẬT trên đơn đã nối hoá đơn và đã đủ giá vốn trong sổ kho:
  gia  giá trên app; tra  khách trả sau khuyến mại đang có; von  giá vốn;
  giu  tiệm giữ được bao nhiêu trên mỗi đồng khách trả, sau phí sàn và thuế.
Giảm p% thì lãi còn = gia x (1 - p) x giu - von: phí sàn và thuế giảm theo giá khách trả."""

import math

TRAN_GIAM = 20
LAI_TOI_THIEU = 20
MUC = (5, 10, 15, 20)
SO_NGAY = (3, 5, 7)
NGAY_XEM = 28
TON_LAU = 3
NHOM = ("giam", "combo", "giu", "khong", "chua")
TT_CHO, TT_TRA, TT_CAI, TT_DA, TT_HUY = "Chờ giám đốc duyệt", "Trả lại", "Chờ cài trên sàn", "Đã cài", "Đã huỷ"
TT_XONG, TT_LO = "Đã kết thúc", "Quá hạn chưa cài"
TRANG_THAI = (TT_CHO, TT_TRA, TT_CAI, TT_DA, TT_XONG, TT_LO, TT_HUY)


def so_mon(m, so_ngay):
	"""Số của một món từ grab_qc._mon. None khi món không có giá (đồ tặng kèm)."""
	sl, du = float(m.get("so_luong") or 0), float(m.get("sl_du") or 0)
	if sl <= 0 or (du > 0 and float(m.get("gop_du") or 0) <= 0):
		return None
	r = {"item": m["item"], "ten": m.get("ten") or m["item"], "anh": m.get("anh") or "", "ban": sl, "ban_du": du, "so_ngay": int(so_ngay or 0),
		"ton": m.get("ton_kho") if m.get("co_hang_kho") else None, "co_kho": int(m.get("co_hang_kho") or 0), "du": 0}
	tra, von = float(m.get("tra_du") or 0), float(m.get("von_du") or 0)
	# Món chưa có giá vốn, hoặc quá nửa số bán chưa đủ giá vốn: không tính lãi thay cho thật.
	if so_ngay > 0 and du * 2 >= sl and tra > 0 and von > 0 and float(m.get("rong_du") or 0) > 0:
		r.update(du=1, gia=m["gop_du"] / du, tra=tra / du, von=von / du, giu=m["rong_du"] / tra, lai_nay=(m["rong_du"] - von) / du)
		r["dang_giam"] = max(0.0, 100.0 * (1 - r["tra"] / r["gia"]))
	return r


def lai(s, p):
	return s["gia"] * (1 - p / 100.0) * s["giu"] - s["von"]


def toi_da(s):
	"""Mức giảm lớn nhất mà lãi còn từ LAI_TOI_THIEU phần trăm giá khách trả. Không mức nào đạt: 0."""
	for p in range(TRAN_GIAM, 0, -1):
		if lai(s, p) >= LAI_TOI_THIEU / 100.0 * s["gia"] * (1 - p / 100.0) - 1e-6:
			return p
	return 0


def can_them(s, p):
	"""Phần trăm phải bán thêm để tổng lãi bằng bây giờ (làm tròn lên). None: giảm xong không còn lãi."""
	l = lai(s, p)
	return None if l <= 0 else max(0, int(math.ceil((s["lai_nay"] / l - 1) * 100 - 1e-6)))


def _tron(muc, mx):
	return max(5, int(min(muc, mx) // 5 * 5))


def xet(s, ban_ds):
	"""(nhóm, mức đề xuất, vì sao). ban_ds: số bán mọi món của cửa hàng trong cùng khoảng."""
	if not s["du"]:
		return "chua", 0, "Chưa đủ giá vốn thật để tính lãi."
	mx = toi_da(s)
	if s["co_kho"] and s["ton"] is not None and s["ton"] <= 0:
		return "khong", 0, "Hết hàng ở kho bán."
	if s["dang_giam"] >= 5:
		return "giu", 0, "Đang giảm sẵn trung bình %d%%, chưa nên giảm thêm." % round(s["dang_giam"])
	a = sorted(ban_ds)
	n = len(a) - 1
	it, giua, cao = a[int(n * .25)], a[int(n * .5)], a[int(math.ceil(n * .75))]
	if mx < 5:
		if s["ban"] >= giua and s["lai_nay"] > 0:
			return "combo", 0, "Bán được nhưng lãi mỏng. Ghép với món lãi cao."
		return "khong", 0, "Lãi mỏng, giảm 5%% là dưới mức lãi tối thiểu %d%%." % LAI_TOI_THIEU
	if s["ban"] < it or s["ban"] == a[0]:
		return "giam", _tron(10, mx), "Bán chậm, thuộc nhóm thấp nhất của cửa hàng."
	if s["co_kho"] and s["ton"] is not None:
		ngay = s["ton"] / (s["ban"] / float(s["so_ngay"]))
		if ngay >= TON_LAU:
			return "giam", _tron(20 if ngay >= 14 else 15, mx), "Tồn đủ bán khoảng %d ngày, nhiều hơn mức %d ngày." % (round(ngay), TON_LAU)
	if s["ban"] >= cao and mx >= 10:
		return "giam", 5, "Bán chạy, lãi còn dày. Giảm nhẹ, đặt kèm đơn tối thiểu."
	return "giu", 0, "Bán đều. Giảm lúc này chỉ mất lãi."


def bang(s):
	"""Các mức được chọn, mỗi mức kèm giá, lãi, phần trăm bán thêm, số phần mỗi tuần để lãi bằng bây giờ."""
	if not s["du"]:
		return []
	mx, tuan, ra = toi_da(s), s["ban"] / float(s["so_ngay"]) * 7, []
	for p in MUC:
		if p <= mx:
			t = can_them(s, p)
			ra.append({"muc": p, "gia": round(s["gia"] * (1 - p / 100.0)), "lai": round(lai(s, p)), "them": t, "tuan": int(math.ceil(tuan * (1 + (t or 0) / 100.0) - 1e-6))})
	return ra


def tt_xem(tt, den, hom_nay):
	"""Trạng thái hiện trên màn: đợt đã cài qua ngày cuối là Đã kết thúc, đợt chưa cài mà qua ngày cuối là Quá hạn."""
	if den < hom_nay:
		return {TT_DA: TT_XONG, TT_CAI: TT_LO}.get(tt, tt)
	return tt


def ket_qua(s, ban_ngay, lai_cu, so_ngay):
	"""So với không giảm: s là số món trong đợt (None: không bán được phần nào)."""
	thuong = ban_ngay * so_ngay
	ra = {"so_ngay": so_ngay, "thuong": round(thuong, 1), "lai_thuong": round(thuong * lai_cu), "ban": 0, "ban_du": 0, "lai": 0}
	if s:
		# Còn phần chưa đủ giá vốn thì chưa kết luận lãi: không lấy lãi của phần đã đủ nhân cho cả đợt.
		ra["ban"], ra["ban_du"] = s["ban"], s["ban_du"]
		ra["lai"] = round(s["lai_nay"] * s["ban"]) if s["du"] and s["ban_du"] >= s["ban"] - 1e-6 else None
	ra["hon"] = None if ra["lai"] is None else ra["lai"] - ra["lai_thuong"]
	return ra


def quyen(d, user, lap, gd):
	"""Ai bấm được gì. d: {trang_thai (đã qua tt_xem), nguoi_lap, con (còn ngày sau hôm nay)}."""
	tt, giu = d["trang_thai"], gd or (lap and d["nguoi_lap"] == user)
	return {"duyet": int(gd and tt == TT_CHO), "tra": int(gd and tt == TT_CHO), "sua": int(bool(giu and tt in (TT_CHO, TT_TRA))), "cai": int(bool((lap or gd) and tt == TT_CAI)),
		"huy": int(bool(giu and tt in (TT_CHO, TT_TRA, TT_CAI, TT_LO))), "dung": int(bool((lap or gd) and tt == TT_DA and d.get("con")))}
