"""/robots.txt của tiệm (v708, luật định tuyến trong hooks.py trỏ về đây): giữ
nguyên nội dung đang ghi ở Website Settings, thêm dòng Sitemap chỉ tới sơ đồ
trang. Xem so_do_web.robots_txt."""
import frappe

from vagabond import so_do_web

no_cache = 1
base_template_path = "www/vgb-robots.txt"


def get_context(context):
	context.no_cache = 1
	# Cùng nguồn với trang robots.txt mặc định của Frappe. Đọc hỏng thì vẫn trả
	# bản mặc định của tiệm kèm dòng Sitemap, không để Google gặp trang lỗi.
	try:
		goc = frappe.db.get_single_value("Website Settings", "robots_txt") or ""
		tep = frappe.local.conf.get("robots_txt")
		if not goc and tep:
			goc = frappe.read_file(tep) or ""
	except Exception:
		frappe.log_error(title="robots.txt: không đọc được nội dung ở Website Settings", message=frappe.get_traceback())
		goc = ""
	context.noi_dung = so_do_web.robots_txt(goc).rstrip("\n")
