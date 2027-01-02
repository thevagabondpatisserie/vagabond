"""Nạp ảnh, mô tả, giá bán cho món từ một tệp CSV. Danh mục trong ERP là gốc (anh Việt 01/08/2026 và 01/01/2027)."""

import csv
import io
import re

import frappe
import requests

from frappe.utils import flt

from vagabond.lib import TIMEOUT

QUYEN = {"System Manager", "Sales Manager", "Sales User"}  # 01/10: gỡ Bộ phận đặt hàng (vai thu mua)

HAU_TO_SIZE = re.compile(r"(MINI|[SML])\d{1,2}CM$", re.IGNORECASE)


def _quyen():
	if not QUYEN & set(frappe.get_roles()):
		frappe.throw("Không có quyền đối soát mã")


def _item_theo_ma(ma):
	"""Item khop ma, co lop bo hau to size Pancake/Fabi tu sinh."""
	ma = (ma or "").strip().upper()
	if not ma:
		return ""
	if frappe.db.exists("Item", ma):
		return ma
	goc = HAU_TO_SIZE.sub("", ma).strip()
	if goc and goc != ma and frappe.db.exists("Item", goc):
		return goc
	return ""


def _gan_anh_url(ma, url):
	"""Tai anh tu url ve, tao File cong khai roi gan vao Item.image."""
	r = requests.get(url, timeout=TIMEOUT)
	r.raise_for_status()
	kieu = (r.headers.get("Content-Type") or "").lower()
	duoi = "png" if "png" in kieu else ("webp" if "webp" in kieu else "jpg")
	tep = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": "sp-%s.%s" % (ma.lower(), duoi),
			"content": r.content,
			"is_private": 0,
			"attached_to_doctype": "Item",
			"attached_to_name": ma,
		}
	)
	tep.flags.ignore_permissions = True
	tep.insert(ignore_permissions=True)
	frappe.db.set_value("Item", ma, "image", tep.file_url)
	return tep.file_url


@frappe.whitelist()
def nap_anh_mo_ta_tu_file(file_url, ghi_de_anh=0, ghi_de_mo_ta=0, gioi_han=500):
	"""Nap anh + mo ta mon tu file CSV da upload len Next.

	File CSV ba cot: ma, anh, mo_ta. Dung cho ban xuat menu cua Fabi
	(cot Hinh anh tro ve CDN image.foodbook.vn, cot Mo ta la thanh phan banh).
	Fabi phu anh day hon Pancake nhieu nen day la nguon chinh de bu anh mon
	(anh Viet gui file 02/08/2026).

	Chay lai bao nhieu lan cung duoc: ma nao da co anh (hay da co mo ta) thi
	bo qua, tru khi bat ghi_de tuong ung.
	"""
	_quyen()
	ghi_de_anh = int(ghi_de_anh or 0)
	ghi_de_mo_ta = int(ghi_de_mo_ta or 0)
	gioi_han = int(gioi_han or 500)

	tep = frappe.get_doc("File", {"file_url": file_url})
	noi_dung = tep.get_content()
	if isinstance(noi_dung, bytes):
		noi_dung = noi_dung.decode("utf-8-sig")
	doc = csv.DictReader(io.StringIO(noi_dung))

	kq = {"anh": 0, "mo_ta": 0, "khong_co_ma": [], "loi": [], "xet": 0}
	for dong in doc:
		if kq["anh"] >= gioi_han:
			break
		kq["xet"] += 1
		ma = _item_theo_ma(dong.get("ma"))
		if not ma:
			kq["khong_co_ma"].append((dong.get("ma") or "").strip())
			continue
		hien = frappe.db.get_value("Item", ma, ["image", "description"], as_dict=True) or {}
		url = (dong.get("anh") or "").strip()
		if url.startswith("http") and (ghi_de_anh or not (hien.get("image") or "").strip()):
			try:
				_gan_anh_url(ma, url)
				kq["anh"] += 1
			except Exception:
				frappe.log_error(frappe.get_traceback(), "doi_soat: nap anh %s" % ma)
				kq["loi"].append(ma)
		mo_ta = (dong.get("mo_ta") or "").strip()
		cu = re.sub(r"<[^>]+>", "", hien.get("description") or "").strip()
		# ERPNext tu dien description bang chinh ten mon - do khong tinh la co.
		if mo_ta and (ghi_de_mo_ta or not cu or cu == ma or cu.lower() == (frappe.db.get_value("Item", ma, "item_name") or "").lower()):
			frappe.db.set_value("Item", ma, "description", mo_ta)
			kq["mo_ta"] += 1
	frappe.db.commit()
	kq["so_ma_khong_thay"] = len(kq["khong_co_ma"])
	kq["khong_co_ma"] = kq["khong_co_ma"][:150]
	return kq


@frappe.whitelist()
def nap_gia_ban_tu_file(file_url, bang_gia=None, ghi_de=1):
	"""Nap gia ban tu file CSV hai cot: ma, gia.

	Anh Viet chot 02/08/2026: LAY GIA BEN FABI LAM CHUAN cho bo ma tren Next.
	Ham nay ghi vao ca hai cho:
	- Item.standard_rate (gia niem yet tren ho so hang)
	- Item Price cua bang gia ban mac dinh (Standard Selling), tao moi neu chua co

	Chay lai bao nhieu lan cung duoc. ghi_de = 0 thi chi dien cho ma chua co gia.
	"""
	_quyen()
	ghi_de = int(ghi_de or 0)
	bang_gia = (bang_gia or "").strip() or frappe.db.get_single_value(
		"Selling Settings", "selling_price_list"
	) or "Standard Selling"
	if not frappe.db.exists("Price List", bang_gia):
		frappe.throw("Không có bảng giá %s." % bang_gia)
	tien_te = frappe.db.get_value("Price List", bang_gia, "currency") or "VND"

	tep = frappe.get_doc("File", {"file_url": file_url})
	noi_dung = tep.get_content()
	if isinstance(noi_dung, bytes):
		noi_dung = noi_dung.decode("utf-8-sig")

	kq = {"sua_ho_so": 0, "sua_bang_gia": 0, "tao_bang_gia": 0, "khong_co_ma": [], "xet": 0}
	for dong in csv.DictReader(io.StringIO(noi_dung)):
		kq["xet"] += 1
		ma = _item_theo_ma(dong.get("ma"))
		if not ma:
			kq["khong_co_ma"].append((dong.get("ma") or "").strip())
			continue
		try:
			gia = float(dong.get("gia") or 0)
		except ValueError:
			continue
		if gia <= 0:
			continue

		cu = flt(frappe.db.get_value("Item", ma, "standard_rate"))
		if ghi_de or not cu:
			if cu != gia:
				frappe.db.set_value("Item", ma, "standard_rate", gia)
				kq["sua_ho_so"] += 1

		ten_gia = frappe.db.get_value(
			"Item Price", {"item_code": ma, "price_list": bang_gia}, "name"
		)
		if ten_gia:
			if ghi_de and flt(frappe.db.get_value("Item Price", ten_gia, "price_list_rate")) != gia:
				frappe.db.set_value("Item Price", ten_gia, "price_list_rate", gia)
				kq["sua_bang_gia"] += 1
		else:
			doc = frappe.get_doc(
				{
					"doctype": "Item Price",
					"item_code": ma,
					"price_list": bang_gia,
					"price_list_rate": gia,
					"currency": tien_te,
					"selling": 1,
				}
			)
			doc.flags.ignore_permissions = True
			doc.insert(ignore_permissions=True)
			kq["tao_bang_gia"] += 1
	frappe.db.commit()
	kq["so_ma_khong_thay"] = len(kq["khong_co_ma"])
	kq["khong_co_ma"] = kq["khong_co_ma"][:150]
	kq["bang_gia"] = bang_gia
	return kq
