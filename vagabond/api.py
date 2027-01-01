"""Tra khach cu (so dia chi ERP) va tra ma so thue (VietQR).

Phi giao o vagabond/giao_hang.py, goi y dia chi o vagabond/dia_chi.py.
"""

import json
import re

import frappe
import requests
from frappe.rate_limiter import rate_limit

from vagabond import hoa_don_vat
from vagabond.lib import TIMEOUT, VIETQR, cache_get, cache_set


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=20, seconds=60)
def tra_khach(phone=None):
	"""Chỉ trả địa chỉ của số đã xác thực OTP. Che chữ ở UI không bảo vệ
	được dữ liệu trong response; biết số điện thoại không phải quyền đọc."""
	from vagabond import dang_nhap
	from vagabond.thanh_vien import COOKIE
	frappe.local.response_headers['Cache-Control'] = 'private, no-store'
	so_da_xac_thuc = dang_nhap._phien(frappe.request.cookies.get(COOKIE))
	if not so_da_xac_thuc or dang_nhap._chuan_sdt(phone) != so_da_xac_thuc:
		return {"addresses": [], "ly_do": "can_xac_thuc"}
	phone = "".join(ch for ch in (phone or "") if ch.isdigit())
	if len(phone) < 9:
		return {"addresses": []}

	# v1347: sổ địa chỉ trong ERP. Chỉ sổ của đúng khách mang số đã xác thực.
	from vagabond import so_dia_chi

	return {"addresses": [{"ho_ten": r["ho_ten"], "dia_chi": r["dia_chi"], "phone": phone,
		"dia_chi_che": re.sub(r"^\s*[0-9]+([/\-][0-9A-Za-z]+)*", "***", r["dia_chi"])} for r in so_dia_chi.cua_so(phone)]}


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=30, seconds=60)
def tra_mst(mst=None):
	"""Ten va dia chi cong ty theo ma so thue. VietQR mo cong khai, khong can khoa."""
	# MST chi nhanh 13 so phai giu DAU GACH NGANG (10 so - 3 so) theo Thong
	# tu 86/2024/TT-BTC. VietQR tra code 52 "Ma so thue khong chinh xac" neu
	# gui 13 so lien khong gach - da thu that 12/08/2026 voi 0311638525-027.
	# 12 so la so dinh danh ca nhan cua chu ho kinh doanh, hop le tu
	# 01/07/2025 theo dieu 5 Thong tu 86/2024/TT-BTC. VietQR tra cuu theo
	# dang ky doanh nghiep nen thuong KHONG tim thay ho kinh doanh; cu goi
	# roi de no tra "khong_tim_thay" thi app bao "dien tay giup em", con hon
	# chan ngay o day khien nguoi nhap tuong minh go sai so.
	so = "".join(ch for ch in (mst or "") if ch.isdigit())
	if len(so) in (10, 12):
		mst = so
	elif len(so) == 13:
		mst = so[:10] + "-" + so[10:]
	else:
		return {"ok": 0, "ly_do": "ma_so_thue_phai_10_12_hoac_13_so"}

	ck = "vgb:mst:" + mst
	hit = cache_get(ck)
	if hit:
		return json.loads(hit)

	try:
		r = requests.get("%s/%s" % (VIETQR, mst), timeout=TIMEOUT)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: VietQR khong goi duoc")
		return {"ok": 0, "ly_do": "khong_goi_duoc_cong_thong_tin"}

	j = r.json() if r.status_code == 200 else {}
	if j.get("code") != "00" or not j.get("data"):
		return {"ok": 0, "ly_do": "khong_tim_thay"}

	d = j["data"]
	ten = d.get("name")
	out = {
		"ok": 1,
		"ma_so_thue": mst,
		"ten": ten,
		"ten_ngan": d.get("shortName"),
		"dia_chi": d.get("address"),
	}

	# CHOT CHAN TEN CUT (them 24/08/2026 sau su co don 92409).
	#
	# Ngay 22/08/2026 cong thong tin tra ve dung ba chu "CÔNG TY CỔ PHẦN"
	# cho ma 0108903529. May luu y nguyen, ke toan xuat hoa don so 10901,
	# khach khieu nai, phai lap bien ban va xuat to thay the. Goi lai chinh
	# ma do ngay 24/08 thi no tra ve du ten - tuc ban ghi ben Cuc Thue da
	# doi giua hai ngay, khong phai ma cua tiem cat chuoi.
	#
	# Minh khong sua duoc nguon. Cai minh lam duoc la KHONG IM LANG nhan mot
	# cai ten chi co loai hinh phap ly. Van tra ve chuoi do de nguoi nhap
	# nhin thay va sua tay, nhung kem co bao dong.
	#
	# Va KHONG NHO ket qua nghi ngo. Nho lai la giu cai sai them bay ngay,
	# trong khi nguon co the da sua xong sau vai gio.
	if hoa_don_vat.thieu_ten_rieng(ten):
		out["nghi_thieu"] = 1
		out["canh_bao"] = hoa_don_vat.CANH_BAO_TEN_CUT
		return out

	cache_set(ck, json.dumps(out), 604800)
	return out
