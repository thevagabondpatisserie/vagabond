"""Trang /blog và /blog/chu-de/<slug> (v728, luật định tuyến trong hooks.py trỏ về đây). Máy chủ in sẵn
toàn bộ chữ, ảnh, liên kết; phép dựng trang ở blog.trang_ds."""
import frappe

from vagabond import blog
from vagabond.www import vgb_blog_bai as chung

no_cache = 1
base_template_path = "www/vgb-blog.html"


def get_context(context):
	frappe.local.no_cache = 1
	context.no_cache = 1
	slug_cd = str(frappe.form_dict.get("vgb_chu_de") or "").strip()
	try:
		trang = int(frappe.form_dict.get("trang") or 1)
	except (TypeError, ValueError):
		raise frappe.PageDoesNotExistError
	chu_de = blog.chu_de_ds()
	cd = None
	if slug_cd:
		cd = next((c for c in chu_de if c.slug == slug_cd), None)
		if not cd:
			raise frappe.PageDoesNotExistError
	ds = blog.bai_cong_khai()
	if cd and not any(x.get("chu_de") == cd.name for x in ds):
		raise frappe.PageDoesNotExistError
	tr = blog.trang_ds(ds, chu_de, cd, trang, chung.nhan())
	if tr is None:
		raise frappe.PageDoesNotExistError
	chung.gan(context, tr, "website")
	return context
