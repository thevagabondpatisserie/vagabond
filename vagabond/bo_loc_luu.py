# -*- coding: utf-8 -*-
"""Bộ lọc đã lưu của mọi màn danh sách (kiểu Pancake, anh Việt chọn "Cả hai đợt" và nhắc "mọi màn" 28/12/2026).

Hai loại: của riêng từng người, và dùng chung do quản lý lưu. Chỉ nhớ các chip đang chọn, không nhớ dữ liệu của màn,
nên áp bộ lọc của người khác không cho xem thêm gì: màn vẫn hỏi máy chủ bằng quyền của người đang xem.
Phần màn: khối Bộ lọc đã lưu trong 15-khuon-danh-sach.js.
"""

import json
import re

DT = "Vagabond Bo Loc Man"
# Ai lưu được bộ dùng chung.
QUAN_LY = ("System Manager", "Giám đốc", "Sales Manager", "VGB - Quản lý cửa hàng", "Accounts Manager", "HR Manager",
	"Stock Manager", "Purchase Manager", "Manufacturing Manager")
TOI_DA = 40


# ------------------------------------------------------------- phép thuần

def tri(v):
	"""THUẦN: (loại trừ, [giá trị]) của một bộ lọc chọn nhiều, cùng kiểu chuỗi với locTri của màn: 'a|b' hoặc '!a|b'."""
	v = str(v or "")
	tru = v.startswith("!")
	return tru, [x for x in (v[1:] if tru else v).split("|") if x]


def khop_loc(v, gia_tri):
	"""THUẦN: dòng mang gia_tri có qua bộ lọc v không, y như locKhop của màn."""
	tru, ds = tri(v)
	return not ds or ((str(gia_tri or "") in ds) != tru)


def chu_loc(v, ten=None):
	"""THUẦN: chữ ghi vào tệp xuất."""
	tru, ds = tri(v)
	return ("Trừ " if tru else "") + ", ".join((ten or {}).get(x, x) for x in ds)


def tri_sach(v, hop_le):
	"""THUẦN: bỏ giá trị lạ khỏi chuỗi lọc, giữ dấu loại trừ. Không còn giá trị nào thì rỗng."""
	tru, ds = tri(v)
	ds = [x for x in ds if x in hop_le]
	return ("!" if tru else "") + "|".join(ds) if ds else ""


def loc_sach(loc):
	"""THUẦN: {tên bộ lọc: [mã chip]} chỉ gồm chữ, có trần. Sai dạng thì ValueError."""
	loc = json.loads(loc) if isinstance(loc, str) else loc
	if not isinstance(loc, dict) or not loc or len(loc) > 20:
		raise ValueError("bộ lọc trống hoặc quá dài")
	ra = {}
	for k, ds in loc.items():
		if not isinstance(ds, list) or not ds or len(ds) > 40 or not all(isinstance(x, str) and 0 < len(x) <= 400 for x in ds):
			raise ValueError("bộ lọc sai dạng")
		ra[str(k)[:60]] = ds
	return ra


def man_sach(man):
	"""THUẦN: tên màn do app gửi lên."""
	man = str(man or "").strip()
	if not re.match(r"^[\w\-:/.]{1,140}$", man):
		raise ValueError("tên màn lạ")
	return man


def duoc_sua(r, nguoi, quan_ly):
	"""THUẦN: bộ của riêng chỉ chủ sửa; bộ dùng chung thì quản lý sửa."""
	return bool(quan_ly) if int(r.get("chung") or 0) else r.get("owner") == nguoi


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import cint


def _kiem():
	u = frappe.session.user
	if not u or u == "Guest" or frappe.db.get_value("User", u, "user_type") != "System User":
		frappe.throw("Bộ lọc đã lưu chỉ dành cho nhân viên.", frappe.PermissionError)
	return u, bool(set(QUAN_LY) & set(frappe.get_roles(u)))


def _thu(ham, *a):
	try:
		return ham(*a)
	except ValueError:
		frappe.throw("Bộ lọc chưa đọc được. Tải lại màn rồi lưu lại.")


@frappe.whitelist()
def ds(man=None):
	"""Bộ lọc của một màn: của mình và dùng chung, dùng chung đứng trước."""
	u, ql = _kiem()
	man = _thu(man_sach, man)
	rows = frappe.db.sql("""select name, ten, loc, chung, owner from `tab%s` where man = %%s and an = 0 and (chung = 1 or owner = %%s)
		order by chung desc, ten asc, name asc""" % DT, (man, u), as_dict=True)
	ra = []
	for r in rows:
		loc = json.loads(r.loc or "{}")
		ra.append({"name": r.name, "ten": r.ten, "loc": loc, "chung": cint(r.chung), "mo_ta": ", ".join(loc),
			"sua": 1 if duoc_sua(r, u, ql) else 0})
	return {"ds": ra, "duoc_chung": 1 if ql else 0}


@frappe.whitelist(methods=["POST"])
def luu(man=None, ten=None, loc=None, chung=0, name=None):
	"""Lưu mới hoặc sửa. Lưu mới trùng tên trong cùng loại thì thay bộ cũ, không sinh hai dòng giống nhau."""
	u, ql = _kiem()
	man, loc = _thu(man_sach, man), _thu(loc_sach, loc)
	ten = " ".join(str(ten or "").split())[:40]
	chung = 1 if cint(chung) else 0
	if not ten:
		frappe.throw("Đặt tên cho bộ lọc trước khi lưu.")
	if chung and not ql:
		frappe.throw("Chỉ quản lý lưu được bộ lọc dùng chung.", frappe.PermissionError)
	# Hai lần bấm Lưu chồng nhau: khoá dòng người dùng rồi mới tìm tên trùng.
	frappe.db.sql("select name from `tabUser` where name = %s for update", (u,))
	if name:
		d = _cua(name, u, ql)
		if d.man != man:
			frappe.throw("Bộ lọc này thuộc màn khác.")
	else:
		cu = frappe.db.sql("select name from `tab%s` where man = %%s and an = 0 and ten = %%s and chung = %%s and (chung = 1 or owner = %%s) limit 1 for update" % DT,
			(man, ten, chung, u))
		if cu:
			d = frappe.get_doc(DT, cu[0][0])
		else:
			if frappe.db.count(DT, {"man": man, "an": 0, "owner": u}) >= TOI_DA:
				frappe.throw("Màn này đã có %d bộ lọc bạn lưu. Xoá bớt bộ không dùng rồi lưu tiếp." % TOI_DA)
			d = frappe.new_doc(DT)
	d.update({"man": man, "ten": ten, "chung": chung, "loc": json.dumps(loc, ensure_ascii=False)})
	d.save(ignore_permissions=True)
	return {"name": d.name}


@frappe.whitelist(methods=["POST"])
def an(name=None):
	"""Xoá khỏi danh sách: ẩn dòng, không xoá bản ghi."""
	u, ql = _kiem()
	d = _cua(name, u, ql)
	d.an = 1
	d.save(ignore_permissions=True)
	return {"ok": 1}


def _cua(name, u, ql):
	if not name or not frappe.db.exists(DT, {"name": name, "an": 0}):
		frappe.throw("Bộ lọc này không còn. Mở lại danh sách Đã lưu.")
	d = frappe.get_doc(DT, name, for_update=True)
	if not duoc_sua(d.as_dict(), u, ql):
		frappe.throw("Bạn không sửa được bộ lọc này.", frappe.PermissionError)
	return d


def gieo_don_hang(cac_diem):
	"""Bộ dùng chung có sẵn cho màn Đơn hàng, theo cách tiệm đang lưu trên Pancake: mỗi điểm bán ba bộ giao sáng, giao chiều,
	tự lấy. Tên đã có (kể cả đã xoá) thì thôi. cac_diem: [(mã, tên gọn)]. Trả số bộ vừa tạo."""
	n = 0
	for ma, ten in cac_diem:
		for duoi, loc in (("giao sáng", {"Khung giờ": ["dscc=gio|buoi:sang"], "Cách nhận": ["dscc=nhan|giao"]}),
				("giao chiều", {"Khung giờ": ["dscc=gio|buoi:chieu"], "Cách nhận": ["dscc=nhan|giao"]}),
				("tự lấy", {"Cách nhận": ["dscc=nhan|lay"]})):
			t = ("%s %s" % (ten, duoi))[:40]
			if frappe.db.exists(DT, {"man": "cc-sdd", "chung": 1, "ten": t}):
				continue
			frappe.get_doc({"doctype": DT, "man": "cc-sdd", "ten": t, "chung": 1,
				"loc": json.dumps(dict({"Điểm": ["dscc=diem|" + ma]}, **loc), ensure_ascii=False)}).insert(ignore_permissions=True)
			n += 1
	return n
