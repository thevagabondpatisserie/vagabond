# -*- coding: utf-8 -*-
"""Tìm lại tin trong Madeleine (Sales đề nghị 01/01/2027): tìm chữ trong một cuộc chat, và ra cuộc chat theo mã đơn.

Hai lối đều nằm trong màn sẵn có: nút kính lúp ở đầu khung chat, và ô tìm ở danh sách hội thoại."""

import re
import unicodedata

KET_QUA = 50      # số tin trả về một lần tìm
DAI_DOAN = 110    # độ dài đoạn trích quanh chữ tìm thấy


# ------------------------------------------------------------- phép thuần

def gap(chu):
	"""THUẦN: chữ thường, bỏ dấu, đ thành d, GIỮ NGUYÊN số ký tự so với bản NFC để chỉ đúng chỗ tô đậm."""
	return "".join("d" if c in "đĐ" else (unicodedata.normalize("NFD", c)[0].lower()[:1] or c) for c in chu)


def _sach(chu):
	return unicodedata.normalize("NFC", str(chu or ""))


def _lien_so(chu):
	"""0912 345 678, 1.200.000 thành một dãy số liền: khách và Sales viết số mỗi người một kiểu."""
	return re.sub(r"(?<=\d)[ .\-](?=\d)", "", chu)


def tim_trong_ds(ds, tim):
	"""THUẦN: các dòng tin (giữ thứ tự) có ĐỦ mọi từ đang tìm, không phân biệt dấu, hoa thường."""
	tu = gap(_sach(tim)).split()
	lien = _lien_so(" ".join(tu))
	la_so = len(lien) >= 4 and lien.isdigit()
	ra = []
	for x in ds if tu else []:
		chu = gap(_sach(x.get("noi_dung")))
		if all(t in chu for t in tu) or (la_so and lien in _lien_so(chu)):
			ra.append(x)
	return ra


def khuc(noi_dung, tim):
	"""THUẦN: đoạn trích quanh chữ tìm thấy, cắt thành khúc [chữ, 1 nếu tô đậm]."""
	goc = re.sub(r"\s", " ", _sach(noi_dung))
	g, tu = gap(goc), sorted(set(gap(_sach(tim)).split()), key=len, reverse=True)
	vi_tri = [g.find(t) for t in tu if t in g]
	dau = max(0, min(vi_tri or [0]) - 30)
	if dau:
		cach = goc.find(" ", dau, dau + 15)
		dau = cach + 1 if cach >= 0 else dau
	doan, gd = goc[dau:dau + DAI_DOAN], g[dau:dau + DAI_DOAN]
	to = [0] * len(doan)
	for t in tu:
		i = gd.find(t)
		while i >= 0:
			to[i:i + len(t)] = [1] * len(t)
			i = gd.find(t, i + len(t))
	ra = []
	for c, d in zip(doan, to):
		if ra and ra[-1][1] == d:
			ra[-1][0] += c
		else:
			ra.append([c, d])
	if dau:
		ra.insert(0, ["...", 0])
	if dau + DAI_DOAN < len(goc):
		ra.append(["...", 0])
	return ra


def ma_don_go(tim):
	"""THUẦN: chữ gõ có thể là mã đơn (VGB2612E0123, vài số cuối E0123, đơn web DW-2612-00123, đơn quầy WO-261224-00123, mã Pancake 101234) thì trả mã viết hoa, không thì "".
	Dãy toàn số dài trên tám ký tự là số điện thoại, không phải mã đơn."""
	m = str(tim or "").strip().upper().lstrip("#")
	if not re.fullmatch(r"[A-Z0-9]+(-[A-Z0-9]+)*", m) or len(m) > 24 or len(re.findall(r"\d", m)) < 4:
		return ""
	if re.fullmatch(r"[\d-]+", m) and len(m) > 8 and not re.fullmatch(r"\d{4}(\d\d)?-\d{5}", m):
		return ""
	return m


# ------------------------------------------------------------- phần chạm Frappe

import frappe

from vagabond import chat_rieng


def ht_theo_don(tim):
	"""Mã các hội thoại của đơn đang tìm: đơn lên từ chat thì theo đúng cuộc chat, đơn lên chỗ khác thì theo số người đặt.
	Chỉ trả mã để ghép vào bộ lọc danh sách; quyền xem chat riêng vẫn do bộ lọc đó giữ."""
	ma = ma_don_go(tim)
	if not ma:
		return ()
	from vagabond import hop_thu_khach as H
	from vagabond.khach_hang import la_khach_gop
	from vagabond.lib import sdt_so

	duoi = "%" + ma
	don = frappe.db.sql("""select hoi_thoai, khach from `tabVagabond Don Hop Thu` where ma_don like %s or don_pancake like %s
		order by creation desc limit 20""", (duoi, duoi), as_dict=True)
	ht = {x.hoi_thoai for x in don if x.hoi_thoai}
	khach = {x.khach for x in don if not la_khach_gop(x.khach)}
	so = [x[0] for x in frappe.db.sql("select sdt from `tabVagabond So Don` where name like %s order by creation desc limit 20", (duoi,))]
	so += [x[0] for x in frappe.db.sql("""select dien_thoai from `tabVagabond Don Web` where name like %s or pancake_display_id like %s
		order by creation desc limit 20""", (duoi, duoi))]
	so = {s for s in (sdt_so(x) for x in so if x) if s}
	for s in so:
		khach.update(x.name for x in H.khach_trung_sdt(s))
	dang = [d for s in so for d in H.t.dang_so_luu(s)]
	if dang:
		ht.update(frappe.get_all(H.DT_HT, filters={"sdt": ["in", dang]}, pluck="name", limit_page_length=0))
	if khach:
		ht.update(frappe.get_all(H.DT_HT, filters={"khach": ["in", sorted(khach)]}, pluck="name", limit_page_length=0))
	return tuple(sorted(ht))


@frappe.whitelist()
@chat_rieng.kin
def trong_chat(ht=None, tim=None):
	"""Tìm chữ trong một khung chat, mọi kênh của khách đó, tin mới nhất trước. Cùng các tin mà màn chat hiện."""
	from vagabond import gop_kenh
	from vagabond import hop_thu_khach as H

	H._kiem(ht)
	tim = str(tim or "").strip()[:100]
	h = frappe.db.get_value(H.DT_HT, ht, ["name", "khach", "kenh", "ten_hien"], as_dict=True) if ht else None
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	if len(tim) < 2:
		return {"ds": [], "con_nua": 0}
	tin = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ["in", gop_kenh.nhom(ht, h.khach)], "trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ"]],
		"chieu": ["!=", "Nội bộ"], "noi_dung": ["is", "set"]}, fields=["name", "chieu", "noi_dung", "luc", "nguoi", "nguoi_gui"],
		order_by="luc desc, creation desc", limit_page_length=0)
	if chat_rieng.la_rieng(h):
		chat_rieng.mo_dong(tin)
	thay = tim_trong_ds(tin, tim)
	ten = H._ten_nguoi([x.nguoi for x in thay[:KET_QUA]])
	return {"con_nua": 1 if len(thay) > KET_QUA else 0, "ds": [{"name": x.name, "luc": str(x.luc or ""), "chieu": x.chieu,
		"ten": (ten.get(x.nguoi or "") or "The Vagabond") if x.chieu == "Ra" else (x.nguoi_gui or h.ten_hien or "Khách"),
		"khuc": khuc(x.noi_dung, tim)} for x in thay[:KET_QUA]]}
