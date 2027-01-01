# -*- coding: utf-8 -*-
"""Combo trên thẻ Tạo đơn (anh Việt chọn 01/01/2027: "Mở ở quầy, thêm vào Tạo đơn").

Bánh bán gộp không có mã riêng (ma_theo_set.py): Sales chọn combo đã khai ở Khuyến mãi, đơn vẫn ghi từng bánh đơn vị
nên bếp, kho, hoá đơn không đổi gì. Bản nháp giữ p["combo"] = [{ma, so_bo, chon}]; tiền giảm do máy chủ tính lại mỗi lần
xem tổng, lưu nháp, lên đơn, không nhận số từ màn hình. Luật của combo (ngày, giờ, điểm bán, nhóm chọn, giá) đọc từ
khuyen_mai, cùng một nguồn với quầy.

Đơn đang sửa: combo đã có trong đơn giữ số giảm lúc lên đơn dù chương trình đã hết hạn, như giá món (sua_don_thuan.giu_gia_cu).
"""

import json

import frappe
from frappe.utils import cint, flt

QUAY = "SALES"
KENH = "Pancake"  # tên kênh của đơn Sales lên, như qua_tang_don._kenh
TRAN_BO = 99


# ---------------------------------------------------------------- phần thuần

def sach(ds):
	"""THUẦN. Combo màn hình gửi lên: chỉ nhận mã, số bộ, món khách chọn."""
	ra = []
	for x in ds if isinstance(ds, list) else []:
		if not isinstance(x, dict) or not str(x.get("ma") or "").strip():
			continue
		try:
			so_bo = int(x.get("so_bo") or 0)
		except (TypeError, ValueError):
			so_bo = 0
		if so_bo <= 0:
			continue
		ra.append({"ma": str(x["ma"]).strip()[:140], "so_bo": min(so_bo, TRAN_BO),
			"chon": [{"nhom": str(c.get("nhom") or "").strip()[:140], "item_code": str(c.get("item_code") or "").strip()[:140]}
				for c in (x.get("chon") if isinstance(x.get("chon"), list) else []) if isinstance(c, dict)][:50]})
	return ra[:20]


def khoa(c):
	"""THUẦN. Hai dòng cùng combo cùng món chọn là một."""
	return (c.get("ma"), tuple(sorted((x.get("nhom") or "", x.get("item_code") or "") for x in c.get("chon") or [])))


def tinh(ds, mon, doc, giu=None):
	"""THUẦN. Tiền giảm của từng combo theo món đang có trong đơn.

	mon: [{ma, sl, gia, ten}] giá máy chủ. doc(ma, tong_so_bo, chon) -> ({ten, mon: [{ma, ten, sl}], giam(goc)}, lỗi).
	giu: combo của đơn đang sửa. Món đã tính cho combo trước thì combo sau không tính lại."""
	con, gia = {}, {}
	for m in mon or []:
		if cint(m.get("qua")) or flt(m.get("gia")) <= 0:
			continue
		con[m["ma"]] = con.get(m["ma"], 0) + cint(m.get("sl"))
		gia[m["ma"]] = cint(m.get("gia"))
	si = any(cint(m.get("gia_si")) for m in mon or [])
	cu = {khoa(x): x for x in giu or [] if cint(x.get("giam")) > 0}
	tong_bo = {}
	for c in ds or []:
		tong_bo[c["ma"]] = tong_bo.get(c["ma"], 0) + cint(c["so_bo"])
	ra = []
	for c in ds or []:
		x = {"ma": c["ma"], "ten": c.get("ten") or "", "so_bo": cint(c["so_bo"]), "chon": c.get("chon") or [], "mon": c.get("mon") or [], "giam": 0, "loi": ""}
		ra.append(x)
		o = cu.pop(khoa(c), None)
		if o and cint(o["so_bo"]) >= x["so_bo"]:
			mot_bo = cint(o["giam"]) // cint(o["so_bo"])
			cb, loi = {"ten": o.get("ten"), "mon": o.get("mon") or [], "giam": lambda goc, n=mot_bo: n}, ""
		elif si:
			cb, loi = None, "khách sỉ đã có giá sỉ, không cộng thêm combo"
		else:
			cb, loi = doc(c["ma"], tong_bo[c["ma"]], x["chon"])
		if cb:
			x["ten"], x["mon"] = cb["ten"], cb["mon"]
		if loi:
			x["loi"] = loi
			continue
		can = {}
		for m in cb["mon"]:
			can[m["ma"]] = can.get(m["ma"], 0) + cint(m["sl"]) * x["so_bo"]
		thieu = ["%d %s" % (n - con.get(ma, 0), next(m["ten"] for m in cb["mon"] if m["ma"] == ma)) for ma, n in can.items() if con.get(ma, 0) < n]
		if thieu:
			x["loi"] = "đơn còn thiếu " + ", ".join(thieu)
			continue
		goc = sum(gia[ma] * n for ma, n in can.items()) // x["so_bo"]
		giam = min(int(round(cb["giam"](goc))), goc)
		if giam <= 0:
			x["loi"] = "mua lẻ hiện không đắt hơn giá combo"
			continue
		for ma, n in can.items():
			con[ma] -= n
		x["giam"] = giam * x["so_bo"]
	return ra


def giam_cua(p):
	"""THUẦN. Tổng tiền giảm theo combo của đơn. Hàng tặng xuất nguyên giá nên không có."""
	return 0 if (p or {}).get("thanh_toan") == "hang_tang" else sum(cint(c.get("giam")) for c in (p or {}).get("combo") or [])


def theo_mon(p):
	"""THUẦN. {mã: tiền giảm}: giảm của combo chỉ rải vào bánh trong combo, theo tiền, để hoá đơn không hạ giá món ngoài combo."""
	gia = {m["ma"]: cint(m.get("gia")) for m in (p or {}).get("mon") or [] if not cint(m.get("qua")) and flt(m.get("gia")) > 0}
	ra = {}
	if not giam_cua(p):
		return ra
	for c in p.get("combo") or []:
		con = cint(c.get("giam"))
		if con <= 0:
			continue
		tien = [(m["ma"], gia.get(m["ma"], 0) * cint(m["sl"]) * cint(c["so_bo"])) for m in c.get("mon") or []]
		tong = sum(n for _ma, n in tien)
		for ma, n in tien:
			phan = int(round(con * n / tong)) if tong > 0 else 0
			ra[ma] = ra.get(ma, 0) + phan
			con, tong = con - phan, tong - n
	return ra


def chia_dong(sl, gia, giam):
	"""THUẦN. [(số lượng, đơn giá)] của một dòng bánh sau khi trừ `giam` đồng: không chia hết thì tách dòng để tổng đúng từng đồng."""
	moi, du = divmod(giam, sl)
	return [(n, g) for n, g in ((sl - du, gia - moi), (du, gia - moi - 1)) if n]


def cau_loi(p):
	"""THUẦN. Combo chưa được giảm: Sales phải sửa món hoặc bỏ combo, vì khách đã được báo giá combo."""
	if (p or {}).get("thanh_toan") == "hang_tang":
		return []
	return ["Combo %s: %s. Sửa lại món hoặc bấm Bỏ combo." % (c.get("ten") or c.get("ma"), c["loi"]) for c in (p or {}).get("combo") or [] if c.get("loi")]


def dong_ghi_chu(p):
	"""THUẦN. Dòng ghi chú đơn để bếp, kế toán biết vì sao giá bánh thấp hơn niêm yết."""
	if not giam_cua(p):
		return []
	return ["Combo %s x%d: giảm %s đ" % (c.get("ten") or c["ma"], cint(c["so_bo"]), "{:,}".format(cint(c["giam"])).replace(",", "."))
		for c in p.get("combo") or [] if cint(c.get("giam"))]


# ---------------------------------------------------------------- chạm hệ

def _dung_duoc(cb):
	"""Lý do combo không bán được ở thẻ Tạo đơn, rỗng là được."""
	from vagabond import khuyen_mai as K

	if not cint(cb.get("bat")):
		return "đang tắt"
	ok, loi = K._hop_thoi_gian(cb)
	if ok:
		ok, loi = K._hop_kenh(cb, KENH, QUAY)
	if not ok:
		return loi
	return "phải có mã duyệt của quản lý, chỉ bán ở quầy" if cint(cb.get("can_otp")) else ""


def _doc(ma, tong_bo, chon):
	from vagabond import khuyen_mai as K

	if not frappe.db.exists("Vagabond Combo", ma):
		return None, "không còn trong danh mục"
	cb = K._doc_combo(ma)
	tra = {"ten": cb.get("ten") or ma, "mon": [], "giam": lambda goc: K._tiet_kiem_bo(cb, goc)}
	loi = _dung_duoc(cb)
	if not loi and cint(cb.get("gioi_han_bill")) and tong_bo > cint(cb["gioi_han_bill"]):
		loi = "mỗi đơn tối đa %d bộ" % cint(cb["gioi_han_bill"])
	if loi:
		return tra, loi
	dong, loi = K._chon_dong(cb, chon)
	if loi:
		return tra, loi
	tra["mon"] = [{"ma": d.get("item_code"), "ten": d.get("ten_mon") or K._ten_mon(d.get("item_code")), "sl": cint(d.get("so_luong"))}
		for d in K._dong_bat_buoc(cb) + dong]
	return tra, ""


def gan(p, giu=None):
	"""Tính lại p["combo"] theo món và giá đang có trong p. Gọi SAU khi món, giá đã chốt."""
	if p.get("combo"):
		p["combo"] = tinh(p["combo"], p.get("mon"), _doc, giu)
		if p.get("thanh_toan") == "hang_tang":
			for c in p["combo"]:
				c.update({"giam": 0, "loi": ""})
	return p


def tim(chu=None):
	"""Combo bán được ở thẻ Tạo đơn hôm nay, khớp tên combo hoặc tên bánh trong combo. Kèm nhóm chọn để mở đúng bảng chọn của quầy."""
	from vagabond import khuyen_mai as K
	from vagabond import tim_kiem

	ds = [c for c in K.doc_ds_combo(QUAY, KENH) if c["dung_duoc"] and not cint(c.get("can_otp"))]
	if not ds:
		return []
	from vagabond.hop_thu_don import _gia_mon

	gia = _gia_mon({d["item_code"] for c in ds for d in c["dong"]})
	ra = []
	for c in ds:
		# Bánh ngừng bán thì không chọn được; combo thiếu bánh bắt buộc hay không còn đủ bánh để chọn thì không hiện.
		c["bat_buoc"], du = [dict(d, gia=(gia.get(d["item_code"]) or {}).get("gia")) for d in c["bat_buoc"]], True
		for g in c["nhom_ds"]:
			g["mon"] = [dict(m, gia_goc=gia[m["item_code"]]["gia"], anh=gia[m["item_code"]]["anh"]) for m in g["mon"] if (gia.get(m["item_code"]) or {}).get("gia")]
			du = du and len(g["mon"]) >= cint(g["toi_thieu"])
		if not du or any(not d["gia"] for d in c["bat_buoc"]):
			continue
		if str(chu or "").strip() and not tim_kiem.khop([c["ten"], "combo"] + [d.get("ten_mon") for d in c["dong"]], chu):
			continue
		for d in c["bat_buoc"]:
			d.update({"gia_goc": d.pop("gia"), "anh": gia[d["item_code"]]["anh"]})
		anh = c.get("anh") or next((gia[d["item_code"]]["anh"] for d in c["dong"] if (gia.get(d["item_code"]) or {}).get("anh")), "")
		ra.append({"combo": 1, "name": c["name"], "ma_hang": c.get("ma_hang") or "", "ten": c["ten"], "anh": anh, "kieu": c.get("kieu") or "",
			"gia_combo": cint(c.get("gia_combo")), "tiet_kiem": cint(c.get("tiet_kiem")), "nhom_ds": c["nhom_ds"], "bat_buoc": c["bat_buoc"]})
	return ra


def khi_ghi_so_hoa_don(doc, method=None):
	"""Hook Sales Invoice on_submit: ghi lượt bán combo của đơn Sales lên, để báo cáo Khuyến mãi đếm chung với quầy. Ghi lúc
	hoá đơn vào sổ vì tới đó đơn mới hết sửa, hết huỷ. Không chặn ghi sổ, không commit: hook sau hỏng thì hoá đơn và lượt bán phải lùi cùng nhau."""
	try:
		ma = str(doc.get("custom_pancake_id") or "").strip()
		if not ma or doc.get("is_return"):
			return
		dl = frappe.db.get_value("Vagabond Don Hop Thu", {"don_pancake": ma, "trang_thai": "Đã lên đơn"}, "du_lieu")
		p = json.loads(dl or "{}") or {}
		ap = [{"loai": "combo", "ma": c["ma"], "ten": c.get("ten"), "giam": c["giam"]} for c in p.get("combo") or [] if cint(c.get("giam"))]
		if not ap or not giam_cua(p) or frappe.db.exists("Vagabond CTKM Su Dung", {"hoa_don": doc.name, "loai": "Combo"}):
			return
		from vagabond import khuyen_mai as K

		K.ghi_su_dung({"ap": ap}, doc.name, QUAY, KENH, p.get("ten"), p.get("sdt"), doc.posting_date, ghi_chu="Combo trên đơn %s" % ma, commit=False)
	except Exception:
		frappe.log_error(title="Vagabond: chưa ghi lượt combo của đơn đặt", message=frappe.get_traceback())
