# -*- coding: utf-8 -*-
"""Phép lọc chọn nhiều và loại trừ của máy chủ, cùng một kiểu chuỗi với màn (locTri, locKhop, locQua trong
15-khuon-danh-sach.js): "a" là một giá trị, "a|b" là một trong hai, "!a|b" là trừ cả hai, rỗng là mọi dòng.

TẦNG THUẦN, không import frappe, để tầng khung và các mô đun *_thuan gọi được.
"""


def tri(v):
	"""THUẦN: (loại trừ, [giá trị]) của một bộ lọc chọn nhiều, cùng kiểu chuỗi với locTri của màn: 'a|b' hoặc '!a|b'."""
	v = str(v or "")
	tru = v.startswith("!")
	return tru, [x for x in (v[1:] if tru else v).split("|") if x]


def khop_loc(v, gia_tri):
	"""THUẦN: dòng mang gia_tri có qua bộ lọc v không, y như locKhop của màn."""
	tru, ds = tri(v)
	return not ds or ((str(gia_tri or "") in ds) != tru)


def qua(v, co):
	"""THUẦN: như khop_loc nhưng mỗi mã là một điều kiện, co(mã) trả đúng hay sai. Cùng luật với locQua của màn."""
	tru, ds = tri(v)
	return not ds or any(co(x) for x in ds) != tru


def dieu_kien(v):
	"""THUẦN: vế phải của filters trong frappe.get_all. Một giá trị thì giữ dấu bằng như trước."""
	tru, ds = tri(v)
	return ds[0] if len(ds) == 1 and not tru else ["not in" if tru else "in", ds]


def chu_loc(v, ten=None):
	"""THUẦN: chữ ghi vào tệp xuất."""
	tru, ds = tri(v)
	return ("Trừ " if tru else "") + ", ".join((ten or {}).get(x, x) for x in ds)


def tri_sach(v, hop_le):
	"""THUẦN: bỏ giá trị lạ khỏi chuỗi lọc, giữ dấu loại trừ. Không còn giá trị nào thì rỗng."""
	tru, ds = tri(v)
	ds = [x for x in ds if x in hop_le]
	return ("!" if tru else "") + "|".join(ds) if ds else ""


def dk_sql(cot, v, hop_le=None, ten=None):
	"""THUẦN: (mệnh đề, giá trị) cho câu SQL viết tay, chữ chọn luôn đi qua tham số. Ghi ten thì chỗ điền là %(ten)s,
	không thì %s. Loại trừ giữ cả dòng để trống ô đó. Không còn giá trị nào thì ("", None)."""
	tru, ds = tri(v if hop_le is None else tri_sach(v, hop_le))
	if not ds:
		return "", None
	cho = "%%(%s)s" % ten if ten else "%s"
	if len(ds) == 1 and not tru:
		return "%s = %s" % (cot, cho), ds[0]
	return ("ifnull(%s, '') not in %s" if tru else "%s in %s") % (cot, cho), tuple(ds)
