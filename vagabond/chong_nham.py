# -*- coding: utf-8 -*-
"""v1097 Chống nhầm đơn ở màn Đơn hàng, phần THUẦN (không chạm Frappe).

Anh Việt 27/12/2026 chọn làm cả 8 việc trong docs/nghiep-vu/chong-nham-don-hang-27-12-2026.md.
Luật giữ: chỉ nhắc, không chặn người đang làm.

  - lech, mo_ta_giu: người bấm đang thấy đơn thế nào, đơn thật đang thế nào (T1);
  - chup, ghi_chup, doi: bản chụp đơn lúc phân công, in phiếu, kiểm hộp rồi so với bây giờ (T4, T8);
  - dau_khach: một khách nhiều đơn cùng ngày, hai khách trùng tên (T3);
  - con_phut: đơn sắp tới giờ mà chưa có người giao (T6);
  - quen_giao: đơn sắp hết khung giờ mà chưa ai nhận giao, có thể quên (v1186).
"""

import datetime
import hashlib
import json
import re

from vagabond.so_don_thuan import bo_dau, gio_tu_datetime, phut_gio

# Các ô nói ai đang giữ đơn. Không so ngày sửa: đồng bộ Pancake ghi lại vận đơn suốt ngày.
# Có mã chuyến: hai người cùng gộp cho một người giao mà khác chuyến thì các ô kia y nhau.
O_THAY = ("shipper", "kenh", "diem_pickup", "trang_thai", "chuyen", "booking_id")
# Đơn hôm nay còn từng này phút là tới giờ mà chưa có người giao thì lên đầu danh sách.
GAP_PHUT = 90
# Có thể quên giao: còn từng này phút là hết khung giờ mà chưa ai nhận. Đo tuần 22 tới 28/12/2026 trên 486 đơn giao: báo ngay đầu
# khung thì 96 đơn dính, phần lớn là xe hãng đã chở đi mà Sales ghi sau; báo lúc này còn khoảng 3 đơn mỗi ngày.
QUEN_TRUOC_HET = 30
KHUNG_PHUT = 120  # giờ nhận không có giờ kết thúc thì coi như khung hai tiếng
KHONG_GIO_TU = 20 * 60  # đơn không ghi giờ nhận thì tính từ 20h
# Kênh chưa nói lên ai chở. Kênh khác là đã chọn hãng xe.
KENH_CHUA_CHON = ("", "Shipper nội bộ", "Khách tự lấy")
NGUON_GIAO = ("chat", "web", "tay", "pancake", "event")
TEN_CHUNG = {"", "khach", "khach le", "khach hang", "khach tai quay"}
XUNG = {"anh", "chi", "co", "chu", "ong", "ba", "bac", "mr", "ms", "mrs"}


def _gon(v):
	return "" if v in (None, 0, "0") else str(v).strip()


def thay_cua(d):
	"""Sáu ô nói ai đang giữ đơn, để màn gửi lại lúc phân công."""
	return {k: _gon(d.get(k)) for k in O_THAY}


def lech(nay, thay):
	"""Các ô khác nhau giữa đơn thật và cái người bấm đang thấy. thay None là màn cũ không gửi: không so."""
	if thay is None:
		return []
	return [k for k in O_THAY if _gon(nay.get(k)) != _gon(thay.get(k))]


def doc_thay(v):
	"""Bộ giá trị màn gửi lên (chuỗi JSON hoặc dict); không đọc được thì coi như không gửi."""
	if isinstance(v, str):
		try:
			v = json.loads(v) if v.strip() else None
		except ValueError:
			v = None
	return v if isinstance(v, dict) else None


def mo_ta_giu(nay, ten_giao="", chup_gan=None):
	"""Một câu: đơn đang ở tay ai, ai vừa phân công. chup_gan: bản chụp lúc phân công."""
	giao = ten_giao or _gon(nay.get("shipper"))
	if not giao and _gon(nay.get("kenh")) not in KENH_CHUA_CHON:
		giao = _gon(nay.get("kenh")) + (", đã gọi xe" if _gon(nay.get("booking_id")) else "")
	tt = _gon(nay.get("trang_thai"))
	if tt in ("Đã giao", "Huỷ", "Không giao được"):
		return "Đơn đang ở trạng thái %s%s" % (tt, ", người giao %s" % giao if giao else "")
	if not giao:
		return "Đơn hiện để khách ra điểm lấy" if _gon(nay.get("diem_pickup")) else "Đơn hiện chưa có người giao"
	cau = "Đang giao cho %s" % giao + (", chuyến %s" % _gon(nay.get("chuyen")) if _gon(nay.get("chuyen")) else "")
	c = chup_gan or {}
	if c.get("boi") and c.get("cho") == (_gon(nay.get("shipper")) or _gon(nay.get("kenh"))):
		cau += " (%s phân công%s)" % (c["boi"], " lúc %s" % c["luc"][11:16] if len(c.get("luc") or "") >= 16 else "")
	return cau


# ---------------------------------------------------------------- bản chụp

def _chu(v):
	return " ".join(str(v or "").split())


def _so(v):
	try:
		v = float(v or 0)
	except (TypeError, ValueError):
		return 0
	return int(v) if v == int(v) else v


def chup(d, mon):
	"""Những điều người giao và tờ phiếu dựa vào. mon: [{ma, ten, sl}]."""
	# Người nhận trống thì chính người đặt nhận: điền thêm đúng người đó không phải là đổi người nhận.
	return {
		"nhan": " · ".join(x for x in (_chu(d.get("nguoi_nhan")) or _chu(d.get("khach")), _chu(d.get("sdt_nhan")) or _chu(d.get("sdt"))) if x),
		"ngay": str(d.get("ngay_giao") or "")[:10],
		"gio": _chu(d.get("tag_gio")) or gio_tu_datetime(d.get("gio_giao")) or _chu(d.get("gio_giao")),
		"dia_chi": _chu(d.get("dia_chi")),
		"mon": sorted([_chu(m.get("ma")) or _chu(m.get("ten")), _chu(m.get("ten")) or _chu(m.get("ma")), _so(m.get("sl"))] for m in mon or []),
		"thu": _so(d.get("tien_thu_ho")),
		"loi_chuc": _chu(d.get("ghi_chu_in")),
	}


def dau(anh):
	"""Dấu của một bản chụp: bấm Đã báo gửi kèm dấu đang thấy, đơn vừa đổi tiếp thì dấu khác."""
	return hashlib.sha1(json.dumps(anh, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def dau_hop(anh):
	"""Dấu của phần phải đối chiếu khi mở hộp: món, số lượng, lời chúc. Khớp với cách so ở hop()."""
	return dau({"mon": [[m[0], m[2]] for m in anh.get("mon") or []], "loi_chuc": anh.get("loi_chuc") or ""})


def doc_chup(v):
	try:
		v = json.loads(v or "{}")
	except (TypeError, ValueError):
		return {}
	return v if isinstance(v, dict) else {}


def ghi_chup(cu, viec, anh, **them):
	"""Chuỗi bản chụp mới. viec: gan (phân công), in (in phiếu), hop (kiểm hộp). anh None là bỏ bản chụp đó."""
	ra = doc_chup(cu)
	if anh is None:
		ra.pop(viec, None)
	else:
		ra[viec] = dict(them, anh=anh)
	return json.dumps(ra, ensure_ascii=False) if ra else ""


def can_nhac(cu, hen, viec="nhac"):
	"""Đơn hẹn lúc này (ngày và giờ) đã nhắc Sales chưa. Dời giờ thì nhắc lại một lần.
	viec: nhac (chưa phân công) hay nhac_tra (khách chưa trả tiền), hai việc nhắc riêng."""
	return doc_chup(cu).get(viec) != hen


def ghi_nhac(cu, hen, viec="nhac"):
	"""Ghi đã nhắc, giữ nguyên các bản chụp khác."""
	return json.dumps(dict(doc_chup(cu), **{viec: hen}), ensure_ascii=False)


def bo_nhac(cu, hen, viec="nhac"):
	"""Chưa máy nào nhận được tin của giờ hẹn này: bỏ dấu để lượt sau nhắc lại. Dấu của giờ hẹn khác giữ nguyên."""
	ra = doc_chup(cu)
	if ra.get(viec) == hen:
		del ra[viec]
	return json.dumps(ra, ensure_ascii=False) if ra else ""


def da_bao(cu, nay):
	"""Đã báo người giao: phân công và in phiếu tính lại từ bây giờ. Kiểm hộp thì phải mở hộp kiểm lại."""
	ra = doc_chup(cu)
	for k in ("gan", "in"):
		if k in ra:
			ra[k]["anh"] = nay
	return json.dumps(ra, ensure_ascii=False) if ra else ""


def _tien(v):
	return "{:,.0f}đ".format(v or 0).replace(",", ".")


def _ngay(v):
	return "%s/%s" % (v[8:10], v[5:7]) if len(v or "") == 10 else (v or "")


def _ds_mon(v):
	return ", ".join("%s x%s" % (m[1], m[2]) for m in v or [])


O_CHUP = (("ngay", "Ngày giao", _ngay), ("gio", "Giờ giao", str), ("dia_chi", "Địa chỉ", str), ("nhan", "Người nhận", str), ("mon", "Món", _ds_mon),
	("loi_chuc", "Lời chúc", str), ("thu", "Thu khi giao", _tien))


def _khac_o(k, a, b):
	if k == "nhan" and a is None:
		return False  # bản chụp trước v1309 chưa có ô người nhận: không có gì để so, không báo đổi nhầm
	if k == "mon":
		# Món so theo mã và số lượng: đổi cách gọi tên không phải đổi bánh. Lúc chụp chưa có món thì chưa có gì để so.
		return bool(a) and [[m[0], m[2]] for m in a] != [[m[0], m[2]] for m in b or []]
	return (a or "") != (b or "")


def _so_anh(cu, nay):
	return [{"k": k, "nhan": nhan, "cu": ve(cu.get(k) or "") if k != "thu" else ve(cu.get(k)), "moi": ve(nay.get(k) or "") if k != "thu" else ve(nay.get(k))}
		for k, nhan, ve in O_CHUP if _khac_o(k, cu.get(k), nay.get(k))]


def doi(ban_chup, nay):
	"""Đơn đổi gì sau khi phân công hoặc in phiếu. None là không đổi.
	So GIÁ TRỊ chứ không so giờ sửa, nên đồng bộ ghi lại cùng giá trị thì không báo nhầm."""
	c = doc_chup(ban_chup)
	ds = _so_anh(c["gan"].get("anh") or {}, nay) if c.get("gan") else []
	viec = "phân công" if ds else "in phiếu"
	if c.get("in"):
		co = {x["k"] for x in ds}
		ds += [x for x in _so_anh(c["in"].get("anh") or {}, nay) if x["k"] not in co]
	return {"viec": viec, "ds": ds, "dau": dau(nay)} if ds else None


def hop(ban_chup, nay):
	"""Kiểm hộp: 0 chưa kiểm, 1 đã kiểm, 2 đã kiểm nhưng món hoặc lời chúc đổi sau đó."""
	c = doc_chup(ban_chup).get("hop")
	if not c:
		return 0
	a = c.get("anh") or {}
	return 2 if _khac_o("mon", a.get("mon"), nay.get("mon")) or _khac_o("loi_chuc", a.get("loi_chuc"), nay.get("loi_chuc")) else 1


def loi_hen_lai(ngay, khung, bay_gio, ds_khung):
	"""Ngày, khung giờ hẹn giao lại có dùng được không; rỗng là được."""
	try:
		d = datetime.date.fromisoformat(str(ngay or ""))
	except ValueError:
		return "Chọn ngày giao lại."
	if d < bay_gio.date():
		return "Ngày giao lại đã qua, chọn ngày khác."
	if khung not in ds_khung:
		return "Chọn khung giờ giao lại."
	if d == bay_gio.date() and phut_gio(khung.partition("-")[2].strip()) <= bay_gio.hour * 60 + bay_gio.minute:
		return "Khung giờ %s hôm nay đã qua, chọn khung khác." % khung
	return ""


# ---------------------------------------------------------------- nhờ Sales kiểm lại tiền (v1309)

def nho_tien(cu, luc, boi, thu):
	"""Người giao thấy số phải thu chưa đúng: ghi lúc nhờ, ai nhờ, số lúc đó."""
	return json.dumps(dict(doc_chup(cu), tien={"luc": str(luc)[:19], "boi": boi, "thu": _so(thu)}), ensure_ascii=False)


def xong_tien(cu):
	"""Sales đã trả lời: thôi nhắc Sales, người giao thấy câu trả lời."""
	ra = doc_chup(cu)
	if ra.get("tien"):
		ra["tien"]["xong"] = 1
	return json.dumps(ra, ensure_ascii=False) if ra else ""


def tien(cu, thu):
	"""Việc nhờ kiểm tiền đang tới đâu: cho (chờ Sales), doi (số đã đổi), dung (Sales báo số đúng). None là chưa ai nhờ."""
	x = doc_chup(cu).get("tien")
	if not x:
		return None
	khac = abs((x.get("thu") or 0) - _so(thu)) >= 1
	return {"tt": "doi" if khac else "dung" if x.get("xong") else "cho", "luc": x.get("luc") or "", "boi": x.get("boi") or "", "cu": x.get("thu") or 0, "xong": 1 if x.get("xong") else 0}


# ---------------------------------------------------------------- dấu trên dòng

def so_dt(v):
	"""Số điện thoại để so: chín số cuối, nên 0901..., +84901... là một."""
	s = re.sub(r"\D", "", str(v or ""))
	return s[-9:] if len(s) >= 9 else ""


def ten_khach(v):
	p = bo_dau(v).split()
	while len(p) > 1 and p[0] in XUNG:
		p = p[1:]
	t = " ".join(p)
	return "" if t in TEN_CHUNG else t


def dau_khach(rows):
	"""Hai dấu riêng, trong cùng ngày nhận: cung_so là một khách đặt nhiều đơn (trùng số điện thoại);
	trung_ten là trùng tên nhưng khác số hoặc thiếu số, chưa chắc một người. Kèm sdt4 để phân biệt."""
	theo_so, theo_ten = {}, {}
	xet = [r for r in rows or [] if r.get("nhom") != "huy"]
	for r in xet:
		so, ten = so_dt(r.get("sdt")), ten_khach(r.get("khach"))
		if so:
			theo_so.setdefault((r.get("ngay"), so), []).append(r)
		if ten:
			theo_ten.setdefault((r.get("ngay"), ten), []).append((so, r))
	for (_ngay_nhan, so), ds in theo_so.items():
		if len(ds) > 1:
			for r in ds:
				r["cung_so"], r["sdt4"] = len(ds), so[-4:]
	for ds in theo_ten.values():
		for i, (so, r) in enumerate(ds):
			if any(j != i and (not so or not s2 or s2 != so) for j, (s2, _r2) in enumerate(ds)):
				r["trung_ten"], r["sdt4"] = 1, so[-4:]
	return rows


def con_phut(r, hom_nay, phut_nay):
	"""Số phút còn lại tới giờ bắt đầu khung nhận (âm là đã quá giờ), chỉ cho đơn khách giao tận nơi hôm nay
	ở ô Cần phân công (kể cả đơn chưa trả tiền) mà chưa có người, chưa có chuyến xe. Không thuộc diện nhắc thì None."""
	v = r.get("vdo") or {}
	if "gan" not in (r.get("o") or [r.get("nhom")]) or r.get("nguon") not in NGUON_GIAO or str(r.get("ngay") or "")[:10] != str(hom_nay)[:10]:
		return None
	if v.get("shipper") or v.get("booking_id"):
		return None
	phut = phut_gio(r.get("gio"))
	if phut == 9999 or phut - phut_nay > GAP_PHUT:
		return None
	return phut - phut_nay


def quen_giao(r, hom_nay, phut_nay):
	"""Đơn CÓ THỂ QUÊN GIAO (anh Việt 29/12/2026): sắp hết khung giờ mà chưa ai nhận giao. Trả lý do, không phải thì "".
	"gio": hôm nay, còn QUEN_TRUOC_HET phút là hết khung nhận hoặc đã quá. "khong_gio": hôm nay, không ghi giờ, đã qua 20h.
	"hom_qua": đơn hôm qua đã trả tiền (hay thu khi giao) mà vẫn chưa ai nhận.
	Đơn đã có người giao, không giao được, khách tự lấy thì đã biết đang ở đâu, không tính. Cũ hơn hôm qua thì xem ở
	bộ lọc Đơn cũ chưa xong, không treo cảnh báo. THUẦN."""
	v = r.get("vdo") or {}
	if "gan" not in (r.get("o") or [r.get("nhom")]) or r.get("nguon") not in NGUON_GIAO or r.get("tu_lay"):
		return ""
	if v.get("shipper") or v.get("booking_id"):
		return ""
	if _gon(v.get("kenh")) not in KENH_CHUA_CHON:
		return ""
	cach = (_ngay(hom_nay) - _ngay(r.get("ngay"))).days if r.get("ngay") else -1
	if cach == 1:
		return "" if r.get("tt") == "cho_tt" else "hom_qua"
	if cach != 0:
		return ""
	phut = phut_gio(r.get("gio"))
	if phut == 9999:
		return "khong_gio" if phut_nay >= KHONG_GIO_TU else ""
	het = phut_gio(str(r.get("gio")).partition("-")[2])
	het = het if phut < het < 9999 else phut + KHUNG_PHUT
	return "gio" if phut_nay >= het - QUEN_TRUOC_HET else ""


def _ngay(x):
	return datetime.date.fromisoformat(str(x)[:10])


def con_phut_tra(r, hom_nay, phut_nay):
	"""Như con_phut, cho đơn khách giao tận nơi hôm nay mà tiền chưa về, đã phân công hay chưa (anh Việt 28/12/2026).
	Đơn tự lấy (quầy thu lúc khách tới) thì không nhắc; đơn tiền mặt không mang cho_tt. Đừng dựa vào r["thu"]: đơn chuyển khoản
	chưa trả thì vận đơn cũng ghi đủ số phải thu."""
	v = r.get("vdo") or {}
	if r.get("tt") != "cho_tt" or "tra" not in (r.get("o") or [r.get("nhom")]) or r.get("nguon") not in NGUON_GIAO:
		return None
	if str(r.get("ngay") or "")[:10] != str(hom_nay)[:10] or r.get("tu_lay") or v.get("diem_pickup"):
		return None
	phut = phut_gio(r.get("gio"))
	if phut == 9999 or phut - phut_nay > GAP_PHUT:
		return None
	return phut - phut_nay
