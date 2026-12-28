# -*- coding: utf-8 -*-
"""v1162: gợi ý sẵn người giao hoặc hãng xe cho từng đơn ở ô Cần phân công (anh Việt 28/12/2026 16:59: "Ok. Làm luôn các ý này").

Đứng đầu bảng Phân công giao hàng, kèm lý do, Sales bấm mới ghi. Không tự phân công, không chặn.

Thử lại trên đơn đã giao của tiệm (45 ngày trước để đoán 20 ngày sau): người hoặc hãng Sales đã chọn nằm trong hai gợi ý
ở khoảng 6 trên 10 đơn, riêng gợi ý đầu khoảng 4 trên 10. Vì vậy luôn đưa HAI gợi ý và để Sales bấm, không gán sẵn.

Dấu hiệu, từ mạnh tới yếu: nhân viên đang giữ đơn cùng phường hay phường hay đi chung, cùng khoảng giờ; phường nhân viên hay
giao; khung giờ và phường tiệm thường đặt hãng xe. Chỉ gợi ý nhân viên giao hàng đang trong ca, chỉ cho đơn giao hôm nay.
"""

import math
import re

from vagabond.so_don_thuan import phut_gio

HANG = ("BE", "Grab", "Ahamove", "GreenSM", "Lalamove")
LICH_SU_NGAY = 45
# Ít đơn cũ hơn chừng này thì chưa đủ để nói tiệm thường đặt hãng xe.
IT_NHAT = 50
# Một người giữ từng này đơn quanh cùng khung giờ thì thôi gợi ý thêm.
TOI_DA_KHUNG = 5
GAN = 0.15
SAT_GIO = 60


# ------------------------------------------------------------------ THUẦN

def lay_phuong(phuong, dia_chi=""):
	"""Phường của đơn; ô phường trống thì đọc trong địa chỉ."""
	p = str(phuong or "").strip()
	if not p:
		m = re.search(r"(?:^|,)\s*((?:Phường|Xã)\s+[^,]+)", str(dia_chi or ""))
		p = m.group(1).strip() if m else ""
	return p


def khung(gio):
	"""Giờ bắt đầu (0 tới 23), None khi không đọc được."""
	p = phut_gio(gio)
	return None if p == 9999 else p // 60


def ai_cho(kenh, shipper):
	"""Ai chở: tên hãng xe, tài khoản nhân viên, hoặc rỗng."""
	return kenh if kenh in HANG else (shipper or "")


def _sat(a, b):
	return a is not None and b is not None and abs(a - b) <= 1


def mo_hinh(ds):
	"""Học từ đơn đã giao. ds: [(ngày, phường, giờ bắt đầu, ai chở)]. Trả về dict chỉ gồm số và chữ để cất bộ nhớ đệm."""
	ra = {"n": 0, "hang": 0, "gio": {}, "phuong": {}, "nguoi": {}, "gan": {}, "dem": {}, "hang_quen": ""}
	dem_hang, chuyen = {}, {}
	for ngay, phuong, gio, ai in ds:
		if not ai:
			continue
		la_hang = 1 if ai in HANG else 0
		ra["n"] += 1
		ra["hang"] += la_hang
		for o, k in (("gio", gio), ("phuong", phuong)):
			if k not in (None, ""):
				x = ra[o].setdefault(str(k), [0, 0])
				x[0] += la_hang
				x[1] += 1
		if la_hang:
			dem_hang[ai] = dem_hang.get(ai, 0) + 1
			continue
		n = ra["nguoi"].setdefault(ai, {"n": 0, "phuong": {}})
		n["n"] += 1
		if phuong:
			n["phuong"][phuong] = n["phuong"].get(phuong, 0) + 1
			ra["dem"][phuong] = ra["dem"].get(phuong, 0) + 1
			if gio is not None:
				chuyen.setdefault((str(ngay), ai), []).append((phuong, gio))
	for don in chuyen.values():
		for i, (a, ga) in enumerate(don):
			for j, (b, gb) in enumerate(don):
				if i != j and a != b and _sat(ga, gb):
					ra["gan"][a + "|" + b] = ra["gan"].get(a + "|" + b, 0) + 1
	if dem_hang:
		ra["hang_quen"] = max(sorted(dem_hang), key=lambda k: dem_hang[k])
	return ra


def do_gan(mh, a, b):
	"""Hai phường hay đi chung một người, cùng khoảng giờ: 1 là cùng phường, 0 là chưa từng."""
	if not a or not b:
		return 0
	if a == b:
		return 1
	return mh["gan"].get(a + "|" + b, 0) / (min(mh["dem"].get(a, 0), mh["dem"].get(b, 0)) + 4.0)


def kha_nang_hang(mh, phuong, gio):
	"""Khả năng tiệm đặt hãng xe cho đơn ở khung giờ, phường này. Chưa đủ đơn cũ thì None."""
	if mh["n"] < IT_NHAT or not mh["hang_quen"]:
		return None
	nen = min(0.98, max(0.02, mh["hang"] / float(mh["n"])))
	logit = lambda p: math.log(p / (1 - p))

	def ty_le(cap):
		return (sum(x[0] for x in cap) + nen * 8) / (sum(x[1] for x in cap) + 8.0)

	g = ty_le([x for k, x in mh["gio"].items() if _sat(int(k), gio)])
	p = ty_le([mh["phuong"][phuong]] if phuong in mh["phuong"] else [])
	return 1 / (1 + math.exp(-(logit(g) + logit(p) - logit(nen))))


def _xep_nguoi(mh, trong_ca, giu, phuong, gio):
	"""Nhân viên trong ca xếp theo mức hợp, kèm lý do. giu: [(ai, phường, giờ)] đơn hôm nay đã có người."""
	ra = []
	for u in sorted(trong_ca):
		quanh = [(p, g) for ai, p, g in giu if ai == u and _sat(g, gio)]
		if len(quanh) >= TOI_DA_KHUNG:
			continue
		gan = max([do_gan(mh, phuong, p) for p, _g in quanh] or [0])
		cu = mh["nguoi"].get(u) or {"n": 0, "phuong": {}}
		lan = cu["phuong"].get(phuong, 0) if phuong else 0
		if gan == 1:
			vi = "Đang giữ đơn cùng phường, cùng khoảng giờ"
		elif gan > GAN:
			vi = "Đang giữ đơn gần đó, cùng khoảng giờ"
		elif lan >= 3:
			vi = "Đã giao phường này %d lần gần đây" % lan
		else:
			vi = "Đang trong ca, quanh giờ này giữ %d đơn" % len(quanh) if quanh else "Đang trong ca, quanh giờ này chưa có đơn"
		ra.append((gan + (lan + 0.5) / (cu["n"] + 10.0) - 0.01 * len(quanh), u, vi))
	return [(u, vi) for _d, u, vi in sorted(ra, key=lambda x: (-x[0], x[1]))]


def goi_y(mh, trong_ca, giu, phuong, gio, con_phut):
	"""Tối đa hai gợi ý [(ai, lý do)] cho MỘT đơn, cái hợp hơn đứng trước. Chưa có căn cứ thì rỗng."""
	nv = _xep_nguoi(mh, trong_ca, giu, phuong, gio)
	h = kha_nang_hang(mh, phuong, gio)
	hang = mh["hang_quen"]
	if h is None:
		return nv[:2]
	if not nv:
		if trong_ca:
			return [(hang, "Nhân viên giao hàng đã nhiều đơn quanh giờ này")]
		if h > 0.5:
			return [(hang, "Khung giờ và phường này thường đi %s" % hang)]
		return [(hang, "Sắp tới giờ, chưa có nhân viên giao hàng trong ca")] if con_phut <= SAT_GIO else []
	if h > 0.5:
		return [(hang, "Khung giờ và phường này thường đi %s" % hang), nv[0]]
	if h > 0.35 or len(nv) < 2:
		return [nv[0], (hang, "Khi nhân viên giao hàng bận")]
	return nv[:2]


def can_goi_y(r, hom_nay):
	"""Đơn giao tận nơi hôm nay, đang ở ô Cần phân công, có vận đơn, chưa ai nhận và chưa chọn hãng xe."""
	v = r.get("vdo") or {}
	return ("gan" in (r.get("o") or []) and not r.get("tu_lay") and str(r.get("ngay") or "")[:10] == str(hom_nay)[:10]
		and bool(v.get("name")) and not ai_cho(v.get("kenh"), v.get("shipper")) and not v.get("booking_id"))


def gan_goi_y(rows, mh, trong_ca, ten, phuong_cua, hom_nay, phut_nay):
	"""Ghi r["gy"] = [{v, ten, vi}] cho đơn cần phân công, đơn sớm trước. Đơn vừa được gợi ý tính luôn là gợi ý đó đang giữ,
	để mấy đơn gần nhau, cùng giờ về cùng một người và không dồn hết cho một người."""
	giu = []
	for r in rows:
		v = r.get("vdo") or {}
		ai = ai_cho(v.get("kenh"), v.get("shipper"))
		if ai and str(r.get("ngay") or "")[:10] == str(hom_nay)[:10] and r.get("nhom") not in ("huy", "xong"):
			giu.append((ai, phuong_cua.get(v.get("name")) or "", khung(r.get("gio"))))
	for r in sorted((x for x in rows if can_goi_y(x, hom_nay)), key=lambda x: (phut_gio(x.get("gio")), x.get("ma") or "")):
		p, g = phuong_cua.get(r["vdo"]["name"]) or "", khung(r.get("gio"))
		ds = goi_y(mh, trong_ca, giu, p, g, phut_gio(r.get("gio")) - phut_nay)
		if ds:
			r["gy"] = [{"v": ("app:" + a) if a in HANG else a, "ten": a if a in HANG else ten.get(a) or a, "vi": vi} for a, vi in ds]
			giu.append((ds[0][0], p, g))
	return rows


# ------------------------------------------------------------- phần chạm Frappe

import frappe


def _hoc(hom_nay):
	"""Mô hình của 45 ngày trước hôm nay. Mỗi ngày tính một lần, cất bộ nhớ đệm; bộ nhớ đệm bị xoá thì tính lại."""
	khoa = "vgb_goi_y_giao:%s" % hom_nay
	mh = frappe.cache.get_value(khoa)
	if mh:
		return mh
	from vagabond import van_don

	ds = frappe.get_all("Van Don", filters=van_don.loc_don_khach({"trang_thai": ["!=", "Huỷ"],
			"ngay_giao": ["between", [frappe.utils.add_days(hom_nay, -LICH_SU_NGAY), frappe.utils.add_days(hom_nay, -1)]]}),
		fields=["ngay_giao", "phuong", "dia_chi", "tag_gio", "kenh", "shipper", "diem_pickup"], limit_page_length=0, order_by="ngay_giao asc, name asc")
	mh = mo_hinh([(str(d.ngay_giao), lay_phuong(d.phuong, d.dia_chi), khung(d.tag_gio), ai_cho(d.kenh, d.shipper)) for d in ds if not d.diem_pickup])
	frappe.cache.set_value(khoa, mh, expires_in_sec=86400)
	return mh


def _nguoi_giao(chi=None):
	"""{tài khoản: tên} của người có vai Shipper đang mở tài khoản. chi: danh sách tài khoản (ca kiểm)."""
	return {r[0]: r[1] or r[0] for r in frappe.db.sql("""select distinct u.name, u.full_name from `tabUser` u
		join `tabHas Role` h on h.parent = u.name and h.parenttype = 'User' and h.role = 'Shipper'
		where u.enabled = 1 and u.name not in ('Administrator', 'Guest')"""
		+ (" and u.name in %(chi)s" if chi is not None else ""), {"chi": tuple(chi or [""])})}


def gan(rows, hom_nay, phut_nay):
	"""so_don.danh_sach gọi sau khi đã chốt ô của từng dòng. Không có đơn nào cần thì không đọc gì."""
	if not any(can_goi_y(r, hom_nay) for r in rows):
		return rows
	from vagabond import chuong_chat

	ten = _nguoi_giao()
	trong_ca = set(ten) & chuong_chat._dang_lam(frappe.utils.now_datetime())
	vd = [r["vdo"]["name"] for r in rows if (r.get("vdo") or {}).get("name") and str(r.get("ngay") or "")[:10] == str(hom_nay)[:10]]
	phuong = {d.name: lay_phuong(d.phuong, d.dia_chi) for d in frappe.get_all("Van Don", filters={"name": ["in", vd]},
		fields=["name", "phuong", "dia_chi"], limit_page_length=0)}
	return gan_goi_y(rows, _hoc(hom_nay), trong_ca, ten, phuong, hom_nay, phut_nay)
