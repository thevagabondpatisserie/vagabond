# -*- coding: utf-8 -*-
"""v1200 Kiểm bánh cuối ngày: phần THUẦN (không chạm Frappe).

Ba việc: đếm kín, nối Nhận bánh vào đợt nhập, chỉ chỗ lệch. Lý do và luật ở
docs/nghiep-vu/kiem-banh-cuoi-ngay-de-xuat-29-12-2026.md.

Bánh TRONG TỦ khác ô Bán được: đơn đã bán mà khách chưa lấy, xe chưa chở thì bánh vẫn nằm
trong tủ. Đếm xong mà còn bán tiếp thì lấy số đếm trừ phần rời tủ SAU lúc đếm, không bắt đếm lại.
"""

import json
import re

SO_TOI_DA = 9999
# Bốn lô của bảng Kiểm bánh ngày (tab Sales): ô tồn, ô đếm, ngày làm.
LO = (("ton_cu", "dem_cu", "nsx_cu"), ("ton_d2", "dem_d2", "nsx_d2"), ("ton_d1", "dem_d1", "nsx_d1"), ("sx", "dem_sx", ""))
O_DEM = tuple(x[1] for x in LO)
O_KHO = "kiem_tay"
LY_DO = (("hong", "Hỏng, bỏ"), ("tang", "Tặng, mời thử"), ("nham", "Bán nhầm món"), ("chua_ro", "Chưa rõ"))
# Đơn Pancake hay sổ đơn ERP: 2 đã gửi, 3 đã nhận. Chỉ dùng khi đơn chưa có vận đơn.
GIAO_HONG = "Không giao được"
VD_HUY = "Huỷ"
TT_DA_DI = (2, 3)
RE_SIZE = re.compile(r"^(.*?)[,\s]*\bsize\b\s*(\d+(?:[.,]\d+)?)\s*cm\b\s*(.*)$", re.IGNORECASE)


def _i(v):
	try:
		return int(float(v or 0))
	except (TypeError, ValueError):
		return 0


def tach_size(ten):
	"""("Bánh Ổ A", "12cm") từ "Bánh Ổ A, size 12cm"; tên không ghi cỡ thì cỡ trống."""
	t = str(ten or "").strip()
	m = RE_SIZE.match(t)
	if not m or not m.group(1):
		return t, ""
	return (m.group(1) + " " + m.group(3)).strip(), m.group(2) + "cm"


def doc_so(v):
	"""Số người đếm gõ. Trống trả None (chưa đếm), 0 là đếm được không cái nào. Sai thì ValueError."""
	if v is None or isinstance(v, bool):
		return None
	s = str(v).strip()
	if not s:
		return None
	if not re.fullmatch(r"\d{1,4}", s):
		raise ValueError(s)
	return int(s)


# ------------------------------------------------------------ đếm ở quầy

def ban_sau_dem(ban_nay, ban_luc_dem):
	"""Số rời tủ sau lúc đếm. Bill huỷ sau khi đếm thì số nay nhỏ hơn lúc đếm: coi là không có."""
	return max(0, _i(ban_nay) - _i(ban_luc_dem))


def dem_da_cu(tang, lech):
	"""Bánh vào tủ vừa TĂNG (tang) sau lúc đếm mà số đếm thành thiếu (lech, tính theo số mới): lúc đếm chưa có số
	bánh đó, số đếm cũ không dùng để chốt được nữa, phải đếm lại. Đang dư mà ghi bù cho đủ thì giữ số đếm."""
	return _i(tang) > 0 and _i(lech) < 0


# -------------------------------------------------------- đếm ở tủ Sales

def don_cua_ngay(dons, ma_can, bo_qua):
	"""[[mã đơn, mã món, số lượng, trạng thái]] của các đơn đã chốt trong ngày, chỉ món đang theo dõi.
	Không mang tên hay số điện thoại khách."""
	ra = []
	for o in dons or []:
		if o.get("status") in bo_qua:
			continue
		theo = {}
		for it in o.get("items") or []:
			vi = it.get("variation_info") or {}
			ma = str(vi.get("display_id") or it.get("variation_id") or "").strip()
			if ma and ma_can(ma):
				theo[ma] = theo.get(ma, 0) + _i(it.get("quantity"))
		ra += [[str(o.get("id") or ""), ma, sl, _i(o.get("status"))] for ma, sl in theo.items() if sl > 0]
	return ra


def don_mua(dons, dong_phieu, tien_to, bo_qua):
	"""v1268: bánh mùa của các đơn giao trong ngày, cho khối chỉ xem ở Kiểm bánh ngày. THUẦN.
	dons: đơn Pancake và sổ đơn; dong_phieu: dòng phiếu đặt tại quầy đã tính số còn phải giao [{ma, sl, don}].
	[{ma, ten, hinh, so, cho, don: [[mã đơn, số, chờ chốt]]}], xếp theo mã. Không mang tên hay số điện thoại khách."""
	ra = {}

	def cong(ma, sl, don, cho):
		if sl <= 0 or not ma.startswith(tien_to):
			return None
		m = ra.setdefault(ma, {"ma": ma, "ten": "", "hinh": "", "so": 0, "cho": 0, "don": []})
		m["so"] += sl
		m["cho"] += sl if cho else 0
		cu = next((x for x in m["don"] if x[0] == don), None)
		if cu:
			cu[1] += sl
		else:
			m["don"].append([don, sl, cho])
		return m

	for o in dons or []:
		if o.get("status") in bo_qua:
			continue
		for it in o.get("items") or []:
			vi = it.get("variation_info") or {}
			m = cong(str(vi.get("display_id") or it.get("variation_id") or "").strip().upper(), _i(it.get("quantity")),
				str(o.get("id") or ""), 1 if o.get("status") == 0 else 0)
			if m:
				anh = vi.get("images") or []
				m["ten"] = m["ten"] or str(vi.get("name") or "")
				m["hinh"] = m["hinh"] or str((anh[0] if anh else "") or "")
	for d in dong_phieu or []:
		cong(str(d.get("ma") or "").strip().upper(), _i(d.get("sl")), str(d.get("don") or ""), 0)
	return [ra[ma] for ma in sorted(ra)]


def doc_mua(v):
	try:
		ds = json.loads(v or "[]")
	except (TypeError, ValueError):
		return []
	return [x for x in ds if isinstance(x, dict) and x.get("ma")] if isinstance(ds, list) else []


def doc_don(v):
	try:
		ds = json.loads(v or "[]")
	except (TypeError, ValueError):
		return []
	return [x for x in ds if isinstance(x, list) and len(x) == 4] if isinstance(ds, list) else []


def chon_van_don(ds):
	"""{mã đơn: vận đơn dùng để hỏi bánh đi chưa}. ds xếp cũ trước mới sau. Vận đơn còn hiệu lực thắng vận đơn huỷ.
	Vận đơn huỷ chỉ được xét khi bánh đã đi (có roi_bep_luc): huỷ trên máy không làm bánh tự về tủ."""
	ra = {}
	for v in ds or []:
		ma, huy = str(v.get("pancake_id")), v.get("trang_thai") == VD_HUY
		cu = ra.get(ma)
		if huy and (not v.get("roi_bep_luc") or (cu and cu.get("trang_thai") != VD_HUY)):
			continue
		ra[ma] = v
	return ra


def da_roi_tu(vd, tt_don, dang_giao):
	"""Bánh của đơn này đã rời tủ chưa. vd: vận đơn hoặc None; dang_giao: phép chung của trang đơn khách
	(người của tiệm bấm Bắt đầu giao, hoặc hãng xe nhận chuyến). Mới phân công thì bánh còn trong tủ.
	Không giao được sau khi đã đi: bánh vẫn là đã rời tủ, máy không tự coi là đã mang về."""
	if not vd:
		return _i(tt_don) in TT_DA_DI
	if vd.get("trang_thai") == "Đã giao" or vd.get("roi_bep_luc"):
		return True
	return bool(dang_giao(dict(vd, trang_thai="Đang giao") if vd.get("trang_thai") == GIAO_HONG else vd))


def chua_roi(don, vd, dang_giao):
	"""{mã món: số bánh của đơn hôm nay CÒN trong tủ}."""
	ra = {}
	for pid, ma, sl, tt in don or []:
		if not da_roi_tu((vd or {}).get(pid), tt, dang_giao):
			ra[ma] = ra.get(ma, 0) + _i(sl)
	return ra


def roi_tong(d):
	"""Mọi thứ đã trừ vào bảng Sales: đơn hôm nay, kênh khác, huỷ, bán sau chốt. KHÔNG gồm Giữ chỗ và Chờ chốt:
	bánh đó chưa rời tủ."""
	return sum(max(0, _i(d.get(k))) for k in ("da_dat", "phat_sinh", "don_khac", "huy", "sau_chot_pc", "sau_chot_khac"))


def con_giu(d):
	"""Phần của đơn hôm nay còn trong tủ, không quá số đơn đã trừ vào bảng."""
	return min(max(0, _i(d.get("chua_roi"))), max(0, _i(d.get("da_dat"))) + max(0, _i(d.get("phat_sinh"))))


def da_di(d):
	"""Số bánh đã thật sự rời tủ hôm nay."""
	return roi_tong(d) - con_giu(d)


def vao_tu(d):
	return sum(_i(d.get(x[0])) for x in LO)


def lech_sales(d):
	"""Tổng đếm trừ số máy tại lúc đếm (bánh vào tủ trừ phần đã rời tủ lúc đếm)."""
	if not _i(d.get("da_dem")):
		return 0
	return sum(_i(d.get(o)) for o in O_DEM) - (vao_tu(d) - min(_i(d.get("dem_roi")), da_di(d)))


def lo_chuyen(d, ngay):
	"""Bốn cặp [số, ngày làm] để chuyển sang ngày mai: đã đếm thì theo số đếm từng ngày làm."""
	cot = 1 if _i(d.get("da_dem")) else 0
	return [[_i(d.get(x[cot])), d.get(x[2]) if x[2] else ngay] for x in LO]


def tru_khi_chuyen(d, roi):
	"""Số phải trừ vào các lô khi chuyển sang ngày mai. roi: tổng đã trừ vào bảng (kể cả bán sau chốt).
	Chưa đếm thì trừ hết như cũ. Đã đếm thì phần đi trước lúc đếm không còn trong số đếm: chỉ trừ phần đi sau đó,
	cộng bánh của đơn hôm nay còn nằm trong tủ (đã bán, mai không bán lại được)."""
	if not _i(d.get("da_dem")):
		return _i(roi)
	giu = con_giu(d)
	return max(0, _i(roi) - giu - _i(d.get("dem_roi"))) + giu


def cac_lo(d, ngay, chu_ngay):
	"""Các ô phải đếm của một món tủ Sales: [{o, nhan}]. Một ngày làm thì một ô, nhiều ngày làm thì mỗi ngày một ô."""
	co = [x for x in LO if _i(d.get(x[0])) > 0]
	if not co:
		co = [LO[3]]
	if len(co) == 1:
		return [{"o": co[0][1], "nhan": ""}]
	ra = []
	for ton, o, nsx in co:
		moc = ngay if ton == "sx" else d.get(nsx)
		ra.append({"o": o, "nhan": "Làm ngày " + chu_ngay(moc) if moc else "Làm trước đó"})
	return ra


# ------------------------------------------------- nối Nhận bánh vào đợt

def doc_noi(v):
	"""{"o": {ô đợt: [số đợt bên Nhận bánh]}, "bo": [đợt không theo nữa], "rieng": [ô gõ tay đã xác nhận là chuyến riêng]}"""
	try:
		n = json.loads(v or "{}")
	except (TypeError, ValueError):
		n = {}
	n = n if isinstance(n, dict) else {}
	o = n.get("o") if isinstance(n.get("o"), dict) else {}
	return {"o": {k: [_i(x) for x in v2] for k, v2 in o.items() if isinstance(v2, list)},
		"bo": [_i(x) for x in n.get("bo") or []], "rieng": [str(x) for x in n.get("rieng") or []]}


def noi_dot(so, noi, nhan, cac_o):
	"""Đưa số bên Nhận bánh vào các đợt của MỘT món.

	so: {ô: số đang ghi}; noi: doc_noi; nhan: {số đợt: số lượng} bên Nhận bánh; cac_o: tên các ô đợt theo thứ tự.
	Trả (so mới, noi mới, [đợt đang chờ người trả lời cùng chuyến hay chuyến khác]).
	Ô đã nối luôn ghi SỐ TUYỆT ĐỐI nên sửa, xoá bên Nhận bánh thì ô đổi theo, chạy lại không cộng thêm. Ô quầy đã
	gõ tay thì máy hỏi, không đoán theo số bằng nhau."""
	so = {k: _i(so.get(k)) for k in cac_o}
	noi = {"o": {k: list(v) for k, v in noi["o"].items() if k in so}, "bo": list(noi["bo"]), "rieng": list(noi["rieng"])}
	nhan = {_i(k): _i(v) for k, v in (nhan or {}).items() if _i(v) > 0}
	for k in list(noi["o"]):
		noi["o"][k] = [x for x in noi["o"][k] if x in nhan]
		so[k] = sum(nhan[x] for x in noi["o"][k])
		if not noi["o"][k]:
			del noi["o"][k]
	da = {x for v in noi["o"].values() for x in v} | set(noi["bo"])
	hoi = []
	for dot in sorted(x for x in nhan if x not in da):
		if [k for k in cac_o if so[k] and k not in noi["o"] and k not in noi["rieng"]]:
			hoi.append(dot)
			continue
		trong = next((k for k in cac_o if not so[k] and k not in noi["o"] and k not in noi["rieng"]), None)
		if trong is None:
			# Hết sáu ô: gộp vào ô đã nối cuối cùng. Cả sáu ô đều gõ tay thì để người quyết.
			trong = next((k for k in reversed(cac_o) if k in noi["o"]), None)
			if trong is None:
				hoi.append(dot)
				continue
		noi["o"].setdefault(trong, []).append(dot)
		so[trong] += nhan[dot]
	return so, noi, hoi


def tra_loi_chuyen(so, noi, dot, cung_o, cac_o):
	"""Người trả lời câu hỏi của noi_dot. cung_o: ô gõ tay là cùng chuyến với đợt nhận; trống là chuyến khác."""
	noi = {"o": dict(noi["o"]), "bo": list(noi["bo"]), "rieng": list(noi["rieng"])}
	if cung_o:
		noi["o"][cung_o] = [_i(dot)]
		noi["rieng"] = [k for k in noi["rieng"] if k != cung_o]
		return noi
	noi["rieng"] = sorted(set(noi["rieng"]) | {k for k in cac_o if _i(so.get(k)) and k not in noi["o"]})
	if len(noi["rieng"]) >= len(cac_o):
		# Không còn ô trống để đưa chuyến này vào: thôi hỏi, quầy đã tự gõ đủ.
		noi["bo"].append(_i(dot))
	return noi


def go_noi(noi, o):
	"""Quầy tự sửa một ô đang nối: từ đó theo số tay, không kéo lại số bên Nhận bánh."""
	noi = {"o": dict(noi["o"]), "bo": list(noi["bo"]), "rieng": list(noi["rieng"])}
	if o in noi["o"]:
		noi["bo"] += noi["o"].pop(o)
		noi["rieng"].append(o)
	return noi


# ------------------------------------------------------- chỉ chỗ lệch

def nham_size(ma, dong):
	"""Các món cùng tên khác cỡ đang lệch NGƯỢC chiều với món này: dấu hiệu bấm nhầm cỡ.
	dong: [{ma, ten, lech, da_dem}]. Trả [{ma, size, lech}], khớp đúng số thì đứng trước."""
	nay = next((x for x in dong if x["ma"] == ma), None)
	if not nay or not _i(nay.get("lech")):
		return []
	goc, _s = tach_size(nay["ten"])
	ra = []
	for x in dong:
		g, s = tach_size(x["ten"])
		if x["ma"] != ma and g.lower() == goc.lower() and s and _i(x.get("da_dem")) and _i(x.get("lech")) * _i(nay["lech"]) < 0:
			ra.append({"ma": x["ma"], "size": s, "lech": _i(x["lech"])})
	return sorted(ra, key=lambda x: (abs(x["lech"] + _i(nay["lech"])), x["ma"]))


def tom_tat(cac_noi):
	"""Một dòng cho màn Hôm nay. cac_noi: [{ten, chot, can, dem, lech}] (lech: món lệch chưa ghi lý do).
	Trả {so, chu, mau}; không nơi nào có bảng thì None."""
	ds = [x for x in cac_noi or [] if _i(x.get("can"))]
	if not ds:
		return None
	lech, can = sum(_i(x["lech"]) for x in ds), sum(_i(x["can"]) for x in ds)
	dem, chot = sum(min(_i(x["dem"]), _i(x["can"])) for x in ds), len([x for x in ds if x.get("chot")])
	return {"so": lech, "chu": "%d món lệch" % lech if lech else "Chưa đếm" if not dem else "Không lệch" if dem >= can else "Đếm chưa đủ",
		"chi_tiet": "đếm %d/%d món, %d/%d nơi đã chốt" % (dem, can, chot, len(ds)), "mau": "g" if not lech and dem >= can and chot == len(ds) else "y"}


# -------------------------------------------------------- đọc ảnh phiếu

def ghep_anh(o_dem, v):
	"""Câu trả lời của máy đọc ảnh thành số điền sẵn. o_dem: [(mã, ô)] theo đúng số thứ tự đã hỏi.
	Trả ({mã: {ô: số}}, [dòng viết thêm không khớp món nào]). Hai dòng cùng trỏ một ô mà khác số thì bỏ trống ô đó."""
	ra, la, trung = {}, [], set()
	for d in (v or {}).get("dong") or [] if isinstance(v, dict) else []:
		if not isinstance(d, dict):
			continue
		try:
			so = doc_so(d.get("so"))
		except ValueError:
			so = None
		stt = d.get("stt")
		stt = int(stt) if isinstance(stt, str) and stt.strip().isdigit() else stt
		if isinstance(stt, bool) or not isinstance(stt, int) or not 1 <= stt <= len(o_dem):
			ten = " ".join(str(d.get("ten") or "").split())[:80]
			if ten:
				la.append({"ten": ten, "so": so})
			continue
		if so is None:
			continue
		ma, o = o_dem[stt - 1]
		if (ma, o) in trung or ra.get(ma, {}).get(o, so) != so:
			trung.add((ma, o))
			ra.get(ma, {}).pop(o, None)
			continue
		ra.setdefault(ma, {})[o] = so
	return {m: x for m, x in ra.items() if x}, la[:10]
