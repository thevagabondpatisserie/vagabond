# -*- coding: utf-8 -*-
"""v1416 Ghi sản xuất bếp Pastry theo Sổ lệnh bếp chụp (anh Việt giao 02/01/2027). Phần THUẦN.

Bếp ghi một tờ mỗi ngày: món, số làm xong, giao đi mỗi nơi mấy cái. Đêm đó máy nhập số làm xong vào kho thành phẩm
của bếp rồi lập phiếu chuyển theo số giao; phần dư nằm lại kho bếp. Trước đó máy chỉ biết số bán, nên bánh làm
ra chưa bán không có trên sổ.

Chỉ dòng ĐỌC RÕ mới được ghi. Dòng chưa chắc, món không có trên tờ, ngày không có tờ thì vẫn ghi theo số bán như
trước (may_ghi_sx.ke_hoach), để hoá đơn không bị kẹt."""

from vagabond import giay_bep_so_banh_thuan as T

LI = 0.0005
NOI = ("D1", "SALES", "NVHTN")
TEN_NOI = {"D1": "D1", "SALES": "Sales", "NVHTN": "NVHTN"}
# Tờ không ghi ngày làm: gửi từ giờ này trở đi thì là tờ của hôm đó. Gửi sáng thì có thể là tờ hôm qua.
GIO_CHAC = 12

LD_NGAY = "tờ không ghi ngày làm"
LD_TRE = "tờ của ngày %s gửi quá muộn, máy không tự ghi"
LD_CHUA_GIAO = "tờ chưa ghi giao đi đâu, bánh ghi theo số bán"
LD_DEM = "kho đã kiểm kê bánh này từ ngày %s, máy không ghi thêm theo tờ"


def _vn(d):
	return d.strftime("%d/%m")


def _g(x):
	return "%g" % round(float(x or 0), 3)


def ngay_lam(to, luc):
	"""Ngày làm ghi trên tờ. Ô để trống thì theo giờ gửi; có chữ mà không đọc ra ngày, hay ngày chưa tới, là None."""
	chu = str(to.get("ngay") or "").strip()
	if chu:
		d = T.doc_ngay(chu, luc.date())
		return d if d and d <= luc.date() else None
	return luc.date() if luc.hour >= GIO_CHAC else None


def _mot_luot(r, ngay):
	"""Các dòng Sổ lệnh của MỘT lượt gửi thuộc ngày làm `ngay`, khuôn của T.ghep."""
	to = [dict(t, can_cho=None, ngay="%02d/%02d" % (ngay.day, ngay.month)) for t in r["to"]
		if isinstance(t, dict) and t.get("loai") == "so_lenh" and ngay_lam(t, r["luc"]) == ngay]
	return [x for x in T.ghep({"to": to}, r["banh"], r["khoa"], ngay, r["luc"].date())["dong"] if x["o"] == "sx"] if to else []


def gop(cac, ngay):
	"""{mã: {"ten", "so", "giao": {nơi: số}, "nhac": [câu]}} của các tờ làm ngày `ngay`. nhac rỗng là dòng đọc rõ.

	cac: các lượt đã đọc, cũ trước: {"luc": giờ gửi, "to", "banh", "khoa"}. Chụp lại tờ đã ghi thêm thì lượt sau thay lượt
	trước, chỉ khi mọi số đều bằng hoặc hơn. Có số nhỏ đi thì không biết là sửa lại hay là tờ khác của nơi khác: để người xem."""
	ra = {}
	for r in cac:
		for x in _mot_luot(r, ngay):
			giao = dict(x.get("giao") or {})
			nhac = list(x["nhac"])
			if x.get("giao_mo"):
				nhac.append("số giao đọc chưa rõ")
			elif not giao:
				nhac.append(LD_CHUA_GIAO)
			cu = ra.get(x["ma"]) or {"xung": "", "ro": None}
			xung, ro = cu["xung"], cu["ro"]
			if not nhac:
				if ro and (x["so"] < ro[0] or any(giao.get(k, 0) < v for k, v in ro[1].items())):
					xung = "hai lần gửi ghi khác nhau: trước làm %s, sau làm %s" % (_g(ro[0]), _g(x["so"]))
				ro = (x["so"], giao)
				nhac = [xung] if xung else []
			ra[x["ma"]] = {"ten": x["ten"], "so": x["so"], "giao": giao, "nhac": nhac, "xung": xung, "ro": ro}
	return ra


def to_hong(cac, ngay_gui, cu_nhat):
	"""Câu cho các tờ gửi hôm `ngay_gui` mà máy không xếp được vào ngày nào, hoặc quá muộn so với `cu_nhat`."""
	ra = []
	for r in cac:
		if r["luc"].date() != ngay_gui:
			continue
		for t in r["to"]:
			if not isinstance(t, dict) or t.get("loai") != "so_lenh" or not t.get("dong") or "baker" in str(t.get("bep") or "").lower():
				continue
			d = ngay_lam(t, r["luc"])
			cau = LD_NGAY if d is None else (LD_TRE % _vn(d) if d < cu_nhat else "")
			if cau and cau not in ra:
				ra.append(cau)
	return ra


def con_lam(so, da):
	"""Còn phải nhập kho bao nhiêu để sổ bằng số trên tờ."""
	con = round(float(so) - float(da or 0), 6)
	return con if con > LI else 0.0


def cau_thu(lam, can, chan=""):
	"""Câu của đêm chạy thử: nói TỜ GHI gì so với sổ, không hứa sẽ ghi được vì chưa kiểm nguyên liệu."""
	return "chạy thử: theo tờ cần nhập thêm %s%s; %s" % (_g(lam), "".join(", chuyển %s %s" % (TEN_NOI[k], _g(v)) for k, v in can.items() if v),
		"sẽ chưa ghi được vì %s" % chan if chan else "chưa kiểm nguyên liệu có đủ không" if lam else "bánh đã có trên sổ")


def chia_giao(giao, da, co):
	"""({nơi: số chuyển ngay}, {nơi: số thiếu bánh để chuyển}). da: {nơi: số đã vào kho đó trong ngày}; co: bánh đang ở kho bếp."""
	chuyen, thieu, co = {}, {}, max(0.0, float(co or 0))
	for k in NOI:
		can = con_lam(giao.get(k) or 0, da.get(k))
		if not can:
			continue
		lay = min(can, co)
		if lay > LI:
			chuyen[k] = round(lay, 6)
			co -= lay
		if can - lay > LI:
			thieu[k] = round(can - lay, 6)
	return chuyen, thieu


def lech_giay(x, da_lam, da_giao):
	"""[(số, câu)] chỗ tờ không khớp chính nó hoặc không khớp phiếu đã ghi trong ngày."""
	ra, tong = [], sum(x["giao"].values())
	if tong - x["so"] > LI:
		ra.append((tong - x["so"], "tờ ghi giao %s, làm %s" % (_g(tong), _g(x["so"]))))
	if da_lam - x["so"] > LI:
		ra.append((da_lam - x["so"], "sổ kho đã nhập %s, tờ ghi làm %s" % (_g(da_lam), _g(x["so"]))))
	for k in NOI:
		if da_giao.get(k, 0) - x["giao"].get(k, 0) > LI:
			ra.append((da_giao[k] - x["giao"].get(k, 0), "%s đã nhận %s trên sổ, tờ ghi giao %s" % (TEN_NOI[k], _g(da_giao[k]), _g(x["giao"].get(k, 0)))))
	return ra
