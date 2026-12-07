"""/llms.txt của tiệm (v727, luật định tuyến trong hooks.py trỏ về đây). Xem llms_web.py."""
import frappe

no_cache = 1
base_template_path = "www/vgb-llms.txt"
KHOA_DEM = "vgb_llms_txt"


def get_context(context):
	context.no_cache = 1
	try:
		c = frappe.cache().get_value(KHOA_DEM)
		if isinstance(c, str) and c:
			context.noi_dung = c
			return
	except Exception:
		pass
	try:
		from vagabond import in_san_web, kiem_banh, llms_web, mua_vu, noi_dung_web

		chu = llms_web.llms_txt(noi_dung_web.cong_khai(), kiem_banh.co_the_ban_hom_nay(), mua_vu.hang_theo_mua(), frappe.utils.now_datetime(),
			duong_mon=in_san_web._duong_mon)
	except Exception:
		frappe.log_error(title="llms.txt: không dựng được nội dung", message=frappe.get_traceback())
		raise frappe.PageDoesNotExistError
	try:
		frappe.cache().set_value(KHOA_DEM, chu, expires_in_sec=600)
	except Exception:
		pass
	context.noi_dung = chu.rstrip("\n")
