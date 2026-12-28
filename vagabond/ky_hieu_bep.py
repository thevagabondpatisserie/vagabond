# -*- coding: utf-8 -*-
"""Ký hiệu viết tắt của Bếp (v916, anh Việt 19/12/2026).

Bếp viết sổ công thức bằng chữ tắt (Whip, Gel, White C, Mas). Anh Việt muốn một danh sách
ngay trong màn Đề xuất công thức: thích thì Bếp thêm, máy tự ghi nhớ và cập nhật mỗi khi
Bếp chọn mã cho một dòng sổ rồi gửi phiếu.

Một nguồn cho máy đọc sổ và ô gợi ý mã: bảng Vagabond Ky Hieu Bep cộng các chữ có sẵn
(de_xuat_cong_thuc.VIET_TAT). Mỗi dòng là một chữ viết (khoá đã bỏ dấu) với:
- tên đầy đủ để tìm (ten_day), hoặc
- một mã nguyên liệu (ma): Bếp thêm thì máy khớp luôn; Máy nhớ thì đếm số phiếu đã gửi chọn
  mã đó, đủ HOC_CHAC phiếu mới tự khớp.
Dòng sai thì Tắt (không xoá, QT-20). Mã ngoài nhóm nguyên liệu không bao giờ vào (QT-32).

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import hashlib
import json

from vagabond import de_xuat_cong_thuc as dx

# ------------------------------------------------------------ phần thuần

DT = "Vagabond Ky Hieu Bep"
NGUON_CO_SAN = "Có sẵn"
NGUON_BEP = "Bếp thêm"
NGUON_MAY = "Máy nhớ"
CAC_NGUON = (NGUON_CO_SAN, NGUON_BEP, NGUON_MAY)
HOC_CHAC = 2          # Máy nhớ: số phiếu đã gửi chọn cùng mã thì lần sau tự khớp
DAI_VIET = 40
DAI_TEN_DAY = 140


def khoa(viet):
	"""Khoá của một chữ viết: bỏ dấu, thường hoá, gộp khoảng trắng ("White-C" = "white c"). THUẦN."""
	return dx.chuan_hoa(viet)


def ten_ban_ghi(k, ma="", ten_day=""):
	"""Tên bản ghi cố định theo (chữ, mã, tên đầy đủ): hai người cùng thêm một cặp thì trùng
	tên, không sinh hai dòng (loại lỗi 1). THUẦN."""
	return "KH-" + hashlib.sha1(("%s|%s|%s" % (k, ma or "", dx.chuan_hoa(ten_day))).encode("utf-8")).hexdigest()[:12]


def kiem_them(viet, ma=None, ten_day=None):
	"""Đầu vào màn Thêm ký hiệu. Trả dict sạch; sai thì ValueError câu báo. THUẦN."""
	viet = viet.strip() if isinstance(viet, str) else ""
	ma = ma.strip() if isinstance(ma, str) else ""
	ten_day = ten_day.strip() if isinstance(ten_day, str) else ""
	if not khoa(viet):
		raise ValueError("Gõ chữ Bếp viết trên sổ (ví dụ Whip).")
	if len(viet) > DAI_VIET:
		raise ValueError("Chữ viết tắt dài quá %d ký tự." % DAI_VIET)
	if bool(ma) == bool(ten_day):
		raise ValueError("Chọn một mã nguyên liệu hoặc gõ tên đầy đủ để máy tìm, chỉ một trong hai.")
	if ten_day and not dx.tach_chu(ten_day):
		raise ValueError("Tên đầy đủ cần có chữ, ví dụ whipping cream.")
	if len(ten_day) > DAI_TEN_DAY:
		raise ValueError("Tên đầy đủ dài quá %d ký tự." % DAI_TEN_DAY)
	return {"viet": viet, "khoa": khoa(viet), "ma": ma, "ten_day": ten_day}


def cap_trong_phieu(du_lieu):
	"""Các cặp (khoá, chữ viết, mã) Bếp đã chọn trong một phiếu: dòng sổ có chữ viết và mã,
	không còn chờ chọn. Mỗi cặp một lần. THUẦN."""
	d = dx.doc_du_lieu(du_lieu)
	ra, co = [], set()
	for x in d.get("dong") or ():
		if not isinstance(x, dict):
			continue
		for y in [x] + list(((x.get("con") or {}).get("dong") or [])):
			if isinstance(y, dict) and y.get("viet") and y.get("ma") and not y.get("can_chon"):
				k = khoa(y["viet"])
				if k and (k, y["ma"]) not in co:
					co.add((k, y["ma"]))
					ra.append((k, str(y["viet"]).strip()[:DAI_VIET], y["ma"]))
	return ra


def them_phieu(phieu_json, ten_phieu):
	"""Danh sách phiếu của một dòng Máy nhớ sau khi thêm một phiếu: không đếm trùng khi
	phiếu bị trả lại rồi gửi lần nữa (loại lỗi 4). THUẦN."""
	try:
		ds = json.loads(phieu_json or "[]")
	except (TypeError, ValueError):
		ds = []
	ds = [str(p) for p in ds if p] if isinstance(ds, list) else []
	if ten_phieu and ten_phieu not in ds:
		ds.append(ten_phieu)
	return ds


def _g(r, k):
	return r.get(k) if isinstance(r, dict) else getattr(r, k, None)


def tu_dien(rows):
	"""Bảng tra cho máy: {"cach": {khoá: [tên đầy đủ]}, "ma": {khoá: {mã: điểm}}}. Cộng các
	chữ có sẵn trừ chữ đã tắt. Bếp thêm mã thì điểm HOC_CHAC (khớp luôn), Máy nhớ thì điểm
	là số phiếu. Dòng tắt không tính. THUẦN."""
	cach, ma, tat_san = {}, {}, set()
	for r in rows or ():
		k = _g(r, "khoa")
		if not k:
			continue
		if _g(r, "tat"):
			if _g(r, "nguon") == NGUON_CO_SAN:
				tat_san.add(k)
			continue
		if _g(r, "ma"):
			diem = HOC_CHAC if _g(r, "nguon") == NGUON_BEP else int(_g(r, "so_phieu") or 0)
			if diem > 0:
				ma.setdefault(k, {})[_g(r, "ma")] = max(diem, ma.get(k, {}).get(_g(r, "ma"), 0))
		elif _g(r, "ten_day"):
			ds = cach.setdefault(k, [])
			if _g(r, "ten_day") not in ds:
				ds.append(_g(r, "ten_day"))
	for k, ds in dx.VIET_TAT.items():
		if k in tat_san:
			continue
		hien = cach.setdefault(k, [])
		for t in ds:
			if t not in hien:
				hien.append(t)
	return {"cach": cach, "ma": ma}


def cach_cua(td, viet):
	"""Các cách gọi để tìm mã cho một chữ viết theo bảng tra. Không có thì chính chữ đó. THUẦN."""
	ds = (td or {}).get("cach", {}).get(khoa(viet))
	return list(ds) if ds else [viet]


def gop_man(rows, ten_ma=None):
	"""Danh sách cho màn: các dòng trong bảng cộng chữ có sẵn chưa có dòng (để Bếp thấy và
	tắt được). Mỗi dòng: name, khoa, viet, nguon, ma, ten_ma, ten_day, so_phieu, tat. THUẦN."""
	ten_ma = ten_ma or {}
	ra, co_san = [], set()
	for r in rows or ():
		if _g(r, "nguon") == NGUON_CO_SAN:
			co_san.add(_g(r, "khoa"))
		ra.append({"name": _g(r, "name"), "khoa": _g(r, "khoa"), "viet": _g(r, "viet") or _g(r, "khoa"),
			"nguon": _g(r, "nguon"), "ma": _g(r, "ma") or "", "ten_ma": ten_ma.get(_g(r, "ma")) or "",
			"ten_day": _g(r, "ten_day") or "", "so_phieu": int(_g(r, "so_phieu") or 0), "tat": int(_g(r, "tat") or 0)})
	for k, ds in sorted(dx.VIET_TAT.items()):
		if k in co_san:
			continue
		ra.append({"name": "", "khoa": k, "viet": viet_hien(k), "nguon": NGUON_CO_SAN, "ma": "", "ten_ma": "",
			"ten_day": ", ".join(ds), "so_phieu": 0, "tat": 0})
	ra.sort(key=lambda x: (x["tat"], x["khoa"], x["nguon"], x["ma"]))
	return ra


def viet_hien(k):
	"""Chữ có sẵn hiện trên màn: "white c" thành "White C", "cc" thành "CC". THUẦN."""
	return " ".join(t.upper() if len(t) <= 2 else t.capitalize() for t in str(k or "").split())


def loc_man(ds, nguon="", tim=""):
	"""Lọc danh sách màn theo chip nguồn ("tat" là đã tắt) và ô tìm; đếm từng chip trên
	danh sách đã lọc tìm. THUẦN."""
	from vagabond.bo_loc_thuan import qua, tri, tri_sach

	t = dx.chuan_hoa(tim)
	theo_tim = [x for x in ds if not t or t in dx.chuan_hoa("%s %s %s %s" % (x["viet"], x["ten_day"], x["ten_ma"], x["ma"]))]
	dem = {"tat_ca": sum(1 for x in theo_tim if not x["tat"]), "tat": sum(1 for x in theo_tim if x["tat"])}
	for n in CAC_NGUON:
		dem[n] = sum(1 for x in theo_tim if x["nguon"] == n and not x["tat"])
	nguon = tri_sach(nguon, ("tat",) + tuple(CAC_NGUON))
	hien = [x for x in theo_tim if qua(nguon, lambda k: x["tat"] if k == "tat" else x["nguon"] == k and not x["tat"])]
	# Dòng đã tắt chỉ hiện khi chọn đúng chip Đã tắt, loại trừ nguồn khác thì vẫn ẩn.
	if tri(nguon)[0] or not nguon:
		hien = [x for x in hien if not x["tat"]]
	return {"ds": hien, "dem": dem}


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402

TRUONG = ["name", "khoa", "viet", "nguon", "ma", "ten_day", "so_phieu", "tat"]


def bang():
	return frappe.get_all(DT, fields=TRUONG, limit_page_length=0)


def tu_dien_site():
	"""Bảng tra cho một lượt đọc sổ hay gợi ý mã."""
	return tu_dien(bang())


def _luu(name, gia_tri):
	# Quyết định thêm hay sửa theo bảng, không theo doc.is_new(): Document dựng từ dict có sẵn
	# name thì is_new() là False trên Frappe thật, save() đi đường sửa rồi báo không thấy.
	co = bool(frappe.db.exists(DT, name))
	if co:
		doc = frappe.get_doc(DT, name)
		doc.update(gia_tri)
	else:
		doc = frappe.new_doc(DT)
		doc.update(gia_tri)
		doc.name = name
	doc.flags.vgb_ky_hieu = True
	doc.flags.ignore_permissions = True
	if not co:
		try:
			doc.insert(ignore_permissions=True, set_name=name)
		except frappe.DuplicateEntryError:
			# Người khác vừa thêm đúng cặp này: đọc lại sau khoá rồi ghi đè phần mình.
			frappe.db.get_value(DT, name, "name", for_update=True)
			doc = frappe.get_doc(DT, name)
			doc.update(gia_tri)
			doc.flags.vgb_ky_hieu = True
			doc.save(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)
	return doc


def ghi_nho(doc):
	"""Phiếu vừa gửi Kế toán: ghi các cặp chữ viết, mã Bếp đã chọn vào bảng (Máy nhớ). Mã ngoài
	nhóm nguyên liệu bị bỏ (QT-32). Dòng Bếp đã tắt vẫn tắt, chỉ thêm phiếu."""
	cap = cap_trong_phieu(doc.du_lieu)
	if not cap:
		return 0
	hop_le = {u["ma"] for u in dx.ma_trong_nhom(list({m for _k, _v, m in cap}))}
	n = 0
	for k, viet, ma in cap:
		if ma not in hop_le:
			continue
		name = ten_ban_ghi(k, ma)
		cu = frappe.db.get_value(DT, name, ["phieu", "nguon"], as_dict=True, for_update=True)
		ds = them_phieu(cu.phieu if cu else None, doc.name)
		gt = {"phieu": json.dumps(ds), "so_phieu": len(ds)}
		if not cu:
			gt.update({"viet": viet, "khoa": k, "ma": ma, "nguon": NGUON_MAY, "tat": 0})
		_luu(name, gt)
		n += 1
	return n


def _ten_ma(cac_ma):
	cac_ma = [m for m in cac_ma if m]
	if not cac_ma:
		return {}
	return {r.name: r.item_name for r in frappe.get_all("Item", filters={"name": ["in", cac_ma]}, fields=["name", "item_name"])}


@frappe.whitelist()
def danh_sach(nguon=None, tim=None):
	"""Màn Ký hiệu viết tắt: danh sách có chip nguồn đếm số và ô tìm."""
	dx._kiem_lap()
	rows = bang()
	ds = gop_man(rows, _ten_ma([r.ma for r in rows]))
	kq = loc_man(ds, str(nguon or ""), str(tim or "")[:60])
	kq["sua"] = 1
	return kq


@frappe.whitelist()
def them(viet, ma=None, ten_day=None):
	"""Bếp thêm một ký hiệu: chữ viết với một mã nguyên liệu (khớp luôn) hoặc tên đầy đủ để tìm."""
	dx._kiem_lap()
	try:
		v = kiem_them(viet, ma, ten_day)
	except ValueError as e:
		frappe.throw(str(e))
	if v["ma"] and not dx.ma_trong_nhom([v["ma"]]):
		frappe.throw("Mã %s không phải nguyên liệu hay bán thành phẩm, không dùng cho công thức." % v["ma"])
	name = ten_ban_ghi(v["khoa"], v["ma"], v["ten_day"])
	frappe.db.get_value(DT, name, "name", for_update=True)
	_luu(name, dict(v, nguon=NGUON_BEP, tat=0, nguoi_them=frappe.session.user))
	return {"name": name}


@frappe.whitelist()
def doi_tat(tat, name=None, khoa_san=None):
	"""Tắt hay bật lại một ký hiệu. Chữ có sẵn chưa có dòng thì tạo dòng Có sẵn để ghi tắt."""
	dx._kiem_lap()
	tat = 1 if str(tat) in ("1", "true", "True") else 0
	if name:
		if not frappe.db.get_value(DT, name, "name", for_update=True):
			frappe.throw("Không thấy ký hiệu này. Mở lại màn Ký hiệu viết tắt.")
		_luu(name, {"tat": tat})
		return {"name": name}
	k = khoa(khoa_san)
	if k not in dx.VIET_TAT:
		frappe.throw("Không thấy ký hiệu có sẵn này. Mở lại màn Ký hiệu viết tắt.")
	name = ten_ban_ghi(k, "", "")
	frappe.db.get_value(DT, name, "name", for_update=True)
	_luu(name, {"khoa": k, "viet": viet_hien(k), "nguon": NGUON_CO_SAN, "tat": tat})
	return {"name": name}
