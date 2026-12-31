# -*- coding: utf-8 -*-
"""v1059: công ty hay xuất hoá đơn của khách (anh Việt 25/12/2026: "Trong phần thông tin của khách hàng anh cũng muốn
là phải lưu luôn cả thông tin mà khách hay xuất hóa đơn, đó là thông tin công ty của khách").

Hai nguồn, gộp theo mã số thuế; cơ quan nhà nước, trường, hội, khách nước ngoài không có mã (v1121) thì gộp theo tên:
- hoá đơn bán của khách ở MỌI kênh (quầy, web, chat): đọc thẳng ô người mua trên hoá đơn, nên khách cũ có ngay,
  không ai phải nhập lại; số lần và lần cuối luôn đếm từ đây;
- sổ Vagabond Cong Ty Khach: Sales thêm, sửa tay, và đơn lên từ Chat tư vấn khách có xuất hoá đơn. Sổ thắng hoá đơn cũ.
Chỉ đọc hoá đơn, không ghi gì lên hoá đơn.
"""

import json
import re

import frappe
from frappe.utils import cint

DT = "Vagabond Cong Ty Khach"
DO_DAI_MST = (10, 12, 13)
O = ("ten_cty", "dia_chi", "email")


# ------------------------------------------------------------------ THUẦN

def so_mst(s):
	return re.sub(r"\D", "", str(s or ""))


def khoa_cua(mst, ten):
	"""THUẦN: khoá của một công ty trong danh sách: mã số thuế, không có mã thì tên viết hoa không dấu."""
	from vagabond.hoa_don_vat import _got

	k = so_mst(mst)
	return k if k.strip("0") else ("TEN:" + _got(ten) if _got(ten) else "")


def gop(hoa_don, so):
	"""THUẦN: danh sách công ty của khách. hoa_don: dòng hoá đơn MỚI NHẤT TRƯỚC (mst, ten_cty, dia_chi, email, ngay).
	so: dòng trong sổ. Mặc định trước, rồi công ty xuất nhiều lần, rồi lần xuất gần nhất."""
	ra = {}
	# Hoá đơn không có mã số thuế phần lớn là tên cá nhân: chỉ đếm khi Sales đã ghi đúng tên đó vào sổ.
	co_so = {khoa_cua(r.get("mst"), r.get("ten_cty")) for r in so}
	for r in hoa_don:
		k = khoa_cua(r.get("mst"), r.get("ten_cty"))
		if len(k) not in DO_DAI_MST if not k.startswith("TEN:") else k not in co_so:
			continue
		x = ra.setdefault(k, {"mst": "" if k.startswith("TEN:") else k, "ten_cty": "", "dia_chi": "", "email": "", "mac_dinh": 0, "so_lan": 0, "lan_cuoi": "", "ma": ""})
		x["so_lan"] += 1
		x["lan_cuoi"] = max(x["lan_cuoi"], str(r.get("ngay") or "")[:10])
		for o in O:
			x[o] = x[o] or str(r.get(o) or "").strip()
	for r in so:
		k = khoa_cua(r.get("mst"), r.get("ten_cty"))
		if cint(r.get("an")):
			ra.pop(k, None)
			continue
		x = ra.setdefault(k, {"mst": "" if k.startswith("TEN:") else k, "so_lan": 0, "lan_cuoi": ""})
		# Ô Sales để trống trong sổ là chủ ý (ví dụ khách bỏ email cũ): giữ trống, không lấy lại của hoá đơn cũ.
		x.update({o: str(r.get(o) or "").strip() for o in O})
		x.update({"mac_dinh": cint(r.get("mac_dinh")), "ma": r.get("name") or ""})
	ds = sorted(ra.values(), key=lambda x: x["lan_cuoi"], reverse=True)
	return sorted(ds, key=lambda x: (-x["mac_dinh"], -x["so_lan"]))


def xuat_cho(so, co_mst):
	"""THUẦN: công ty đứng tên hoá đơn khi máy tự lập (đơn sỉ, v1287), từ các dòng sổ đang dùng của khách: dòng Mặc định;
	hồ sơ khách không có mã số thuế mà sổ có đúng một dòng thì dòng đó. None: theo hồ sơ khách."""
	so = [r for r in so if not cint(r.get("an"))]
	md = [r for r in so if cint(r.get("mac_dinh"))]
	return md[0] if md else (so[0] if len(so) == 1 and not co_mst else None)


def sach(d):
	"""THUẦN: (ô đã làm sạch, câu lỗi). Mã số thuế gõ thì phải đúng dạng, không có thì để trống; tên bắt buộc để in được hoá đơn."""
	from vagabond import hoa_don_vat

	mst, loi_mst = hoa_don_vat.doc_mst(d.get("mst"))
	x = {"mst": so_mst(d.get("mst") if loi_mst else mst), "ten_cty": str(d.get("ten_cty") or "").strip()[:140],
		"dia_chi": re.sub(r"\s+", " ", str(d.get("dia_chi") or "")).strip()[:500], "email": str(d.get("email") or "").strip()[:140],
		"mac_dinh": 1 if cint(d.get("mac_dinh")) else 0}
	if loi_mst:
		return x, loi_mst
	if not x["ten_cty"]:
		return x, "Chưa có tên công ty. Bấm Tra để lấy theo mã số thuế, hoặc gõ tay."
	if not x["mst"] and hoa_don_vat.thieu_ten_rieng(x["ten_cty"]):
		return x, hoa_don_vat.LOI_TEN_CUT
	if x["email"] and not re.match(r"^[^@\s,;]+@[^@\s,;]+\.[^@\s,;.]+$", x["email"]):
		return x, "Email nhận hoá đơn chưa đúng. Ghi một địa chỉ, ví dụ ketoan@congty.vn, hoặc để trống."
	return x, ""


# ------------------------------------------------------------- phần chạm Frappe

def cua_so(khach):
	"""Các dòng trong sổ của khách, sửa gần nhất trước."""
	return frappe.get_all(DT, filters={"khach": khach}, fields=["name", "mst", "ten_cty", "dia_chi", "email", "mac_dinh", "an"],
		order_by="modified desc", limit_page_length=0)


def _kiem_sua(khach):
	"""Ai sửa sổ công ty: người dùng Madeleine; khách sỉ thì cả vai quản khách sỉ (màn Giá khách sỉ mở cùng sheet này)."""
	from vagabond import banh_si, hop_thu_khach

	if khach and set(banh_si.QUYEN_SALES_SI) & set(frappe.get_roles()) and cint(frappe.db.get_value("Customer", khach, "vgb_si_web")):
		return
	hop_thu_khach._kiem()


def _hoa_don(khach):
	"""Người mua là công ty trên các hoá đơn bán của khách, mới nhất trước. Mã khách lẻ dùng chung thì không đọc:
	hoá đơn dưới mã đó là của nhiều người."""
	from vagabond.ban_hang import XHD_MAC_DINH
	from vagabond.khach_hang import la_khach_gop

	if la_khach_gop(khach):
		return []
	cot = "name, vgb_xhd_mst mst, vgb_xhd_ten ten_cty, vgb_xhd_dia_chi dia_chi, vgb_xhd_email email, posting_date ngay, creation"
	dk = "docstatus < 2 and ifnull(vgb_huy, 0) = 0 and ifnull(is_return, 0) = 0 and (ifnull(vgb_xhd_mst, '') != '' or ifnull(vgb_xhd_ten, '') not in ('', %(md)s))"
	return frappe.db.sql("""select %s from `tabSales Invoice` where customer = %%(k)s and %s
		union select %s from `tabSales Invoice` where vgb_khach_no = %%(k)s and %s
		order by ngay desc, creation desc limit 500""" % (cot, dk, cot, dk), {"k": khach, "md": XHD_MAC_DINH}, as_dict=True)


def cua(khach):
	"""Công ty hay xuất hoá đơn của một khách. Nguồn duy nhất cho thẻ Thông tin và thẻ Tạo đơn."""
	if not khach:
		return []
	return gop(_hoa_don(khach), cua_so(khach))


def _khoa(khach):
	"""Khoá hồ sơ khách: hai Sales cùng lưu một mã số thuế không ra hai dòng."""
	if not khach or not frappe.db.sql("select name from `tabCustomer` where name = %s for update", khach):
		frappe.throw("Chưa nối hồ sơ khách nên chưa lưu được thông tin công ty.")


def _ma_so(khach, mst, ten):
	"""Dòng trong sổ của một công ty: theo mã số thuế, không có mã thì theo tên. Gọi sau _khoa."""
	if mst:
		return frappe.db.get_value(DT, {"khach": khach, "mst": mst}, "name", for_update=True)
	k = khoa_cua("", ten)
	ds = frappe.db.sql("select name, ten_cty from `tab%s` where khach = %%s and ifnull(mst, '') = '' order by modified desc for update" % DT, khach, as_dict=True)
	return next((r.name for r in ds if khoa_cua("", r.ten_cty) == k), None)


def _ghi(khach, x, nguon):
	"""Ghi một công ty vào sổ, một dòng cho mỗi mã số thuế (không có mã: mỗi tên). Gọi sau _khoa."""
	ma = _ma_so(khach, x["mst"], x["ten_cty"])
	d = frappe.get_doc(DT, ma) if ma else frappe.get_doc({"doctype": DT, "khach": khach, "nguon": nguon})
	d.update(dict(x, an=0))
	d.save(ignore_permissions=True)
	if x.get("mac_dinh"):
		frappe.db.sql("update `tab%s` set mac_dinh = 0 where khach = %%s and name != %%s" % DT, (khach, d.name))
	return d.name


def ghi_tu_don(khach, p):
	"""Sau khi lên đơn chat có xuất hoá đơn: nhớ công ty cho lần sau. Ô khách không cho lại thì giữ ô đã có."""
	if not khach or not cint((p or {}).get("vat")):
		return
	x, loi = sach({"mst": p.get("mst"), "ten_cty": p.get("ten_cty"), "dia_chi": p.get("dia_chi_cty"), "email": p.get("email_hd")})
	if loi:
		return
	_khoa(khach)
	x.pop("mac_dinh")
	k = khoa_cua(x["mst"], x["ten_cty"])
	cu = next((c for c in cua(khach) if khoa_cua(c["mst"], c["ten_cty"]) == k), None) or {}
	for o in O:
		x[o] = x[o] or cu.get(o) or ""
	if cu.get("ma") and all(x[o] == cu.get(o) for o in O):
		return
	_ghi(khach, x, "Đơn chat tư vấn")


@frappe.whitelist(methods=["POST"])
def luu(khach=None, du_lieu=None, mst_cu=None, ten_cu=None):
	"""Sales thêm hoặc sửa một công ty. mst_cu, ten_cu: mã số thuế và tên của dòng đang sửa; đổi mã (dòng không
	có mã thì đổi tên) thì dòng cũ rời danh sách."""
	_kiem_sua(khach)
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	x, loi = sach(d)
	if loi:
		frappe.throw(loi)
	_khoa(khach)
	mst_cu = so_mst(mst_cu)
	k_cu = khoa_cua(mst_cu, ten_cu)
	if k_cu and k_cu != khoa_cua(x["mst"], x["ten_cty"]):
		_an(khach, mst_cu, ten_cu)
	_ghi(khach, x, "Chat tư vấn khách")
	frappe.db.commit()
	return {"ok": 1, "ds": cua(khach)}


def _an(khach, mst, ten=None):
	ma = _ma_so(khach, mst, ten)
	d = frappe.get_doc(DT, ma) if ma else frappe.get_doc({"doctype": DT, "khach": khach, "mst": mst, "ten_cty": str(ten or "").strip()[:140], "nguon": "Chat tư vấn khách"})
	d.update({"an": 1, "mac_dinh": 0})
	d.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def bo(khach=None, mst=None, ten=None):
	"""Bỏ một công ty khỏi danh sách của khách. Hoá đơn cũ giữ nguyên; thêm lại cùng mã số thuế (không có mã: cùng tên) thì hiện lại."""
	_kiem_sua(khach)
	mst = so_mst(mst)
	if len(mst) not in DO_DAI_MST if mst else not khoa_cua("", ten):
		frappe.throw("Không tìm thấy công ty này trong danh sách của khách.")
	_khoa(khach)
	_an(khach, mst, ten)
	frappe.db.commit()
	return {"ok": 1, "ds": cua(khach)}
