"""v1329 trên Frappe thật: tra đường dẫn bằng bảng giữ sẵn phải ra ĐÚNG như hàm gốc của Frappe.

Chỉ đọc bộ luật, không đọc bản ghi nào."""
import frappe
from frappe.utils import set_request

from vagabond import dinh_tuyen_nhanh as dt
from vagabond.khung.kiem_that.nen import ca, dung, la


def _hoi(ham, duong):
	"""Kết quả đủ của một lượt tra: đích, tham số nhận được, cờ không nhớ trang, lỗi chuyển hướng."""
	set_request(method="GET", path="/" + duong)
	frappe.local.form_dict = frappe._dict()
	frappe.local.no_cache = 0
	try:
		dich = ham(duong)
	except Exception as e:
		dich = (type(e).__name__, getattr(e, "new_url", ""))
	return dich, dict(frappe.local.form_dict), frappe.local.no_cache


@ca("v1329: mọi luật định tuyến của site tra ra đúng như Frappe, kể cả đường không có, đường thừa dấu gạch")
def _nhu_goc():
	from frappe.website import path_resolver as pr

	goc = dt._GOC.get("ham") or pr.resolve_from_map
	dung("hàm gốc là của Frappe", goc.__module__ == "frappe.website.path_resolver")
	giu = {k: getattr(frappe.local, k) for k in ("request", "form_dict", "no_cache", "http_request") if hasattr(frappe.local, k)}
	try:
		luat = pr.get_website_rules()
		dung("site có nhiều luật", len(luat) > 300)
		import re
		duong = [re.sub(r"<(?:[a-z]+:)?\w+>", "thu-1329", r["from_route"]).strip("/") for r in luat]
		# Hàm gốc dựng lại bảng mỗi lượt nên ca lấy cách quãng, đủ mọi loại đường mà không chạy cả phút.
		mau = duong[::7] + [re.sub(r"<(?:[a-z]+:)?\w+>", "thu-1329", r["from_route"]).strip("/") for r in luat if "<" in r["from_route"]][:40]
		mau += ["favicon.ico", "sw.js", "robots.txt", "khong-co-1329", "khong//co-1329", "bep//1329", "a b/ơ-1329", "sitemap.xml"]
		lech = [(d, a, b) for d in mau for a, b in [(_hoi(goc, d), _hoi(dt.tim_duong, d))] if a != b]
		la("không đường nào lệch", lech[:5], [])
		set_request(method="GET", path="/robots.txt")
		so = len(dt._BANG)
		for _i in range(20):
			dt.tim_duong("robots.txt")
		la("không dựng thêm bảng", len(dt._BANG), so)
	finally:
		for k in ("request", "form_dict", "no_cache", "http_request"):
			if k in giu:
				setattr(frappe.local, k, giu[k])
			elif hasattr(frappe.local, k):
				delattr(frappe.local, k)


@ca("v1329: hook gắn đúng chỗ, Frappe phục vụ /robots.txt của tiệm qua bảng giữ sẵn")
def _phuc_vu():
	from frappe.website import path_resolver as pr
	from frappe.website.serve import get_response

	giu = {k: getattr(frappe.local, k) for k in ("request", "form_dict", "no_cache", "http_request") if hasattr(frappe.local, k)}
	cu = pr.resolve_from_map
	try:
		frappe.call(frappe.get_attr("vagabond.dinh_tuyen_nhanh.gan_vao_frappe"))
		la("đã thay hàm", pr.resolve_from_map.__module__, "vagabond.dinh_tuyen_nhanh")
		set_request(method="GET", path="/robots.txt")
		frappe.local.form_dict = frappe._dict()
		r = get_response("robots.txt")
		la("trả 200", r.status_code, 200)
		dung("bản của tiệm có dòng Sitemap", "Sitemap:" in r.get_data(as_text=True))
	finally:
		pr.resolve_from_map = cu
		if cu is not dt.tim_duong:
			dt._GOC.clear()
		for k in ("request", "form_dict", "no_cache", "http_request"):
			if k in giu:
				setattr(frappe.local, k, giu[k])
			elif hasattr(frappe.local, k):
				delattr(frappe.local, k)
