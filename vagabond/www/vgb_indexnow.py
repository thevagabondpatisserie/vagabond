"""Tệp khoá IndexNow (v715, anh Việt 04/12/2026): /<khoá>.txt trả đúng khoá đang lưu ở Cài đặt
Vagabond để Bing đối chiếu chủ tên miền. Luật định tuyến trong hooks.py trỏ mọi /<chữ>.txt ở
gốc về đây; tên tệp không trùng khoá thì trả 404 như trang không tồn tại. Khoá là công khai
theo chuẩn IndexNow, không phải mật khẩu. Xem vagabond/indexnow.py."""
import frappe

from vagabond import indexnow

no_cache = 1
base_template_path = "www/vgb-indexnow.txt"


def get_context(context):
	context.no_cache = 1
	ten = str(frappe.form_dict.get("vgb_khoa") or "")
	khoa = indexnow._cai_dat()["khoa"]
	if not khoa or not indexnow.khoa_hop_le(khoa) or ten != khoa:
		raise frappe.PageDoesNotExistError
	context.khoa = khoa
