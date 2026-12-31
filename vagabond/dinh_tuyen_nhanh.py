"""Mở trang web nhanh hơn: không dựng lại bảng đường dẫn ở mỗi lượt mở trang (đo 31/12/2026).

App khai hơn 400 đường (mỗi màn một đường, hook website_route_rules). Lõi Frappe dựng lại cả bảng này cho
TỪNG lượt mở trang, kể cả /favicon.ico, /sw.js, /robots.txt: khoảng 0,1 giây máy chỉ để tra một đường, trong
khi gói máy chủ chỉ cho 4 giờ mỗi ngày. Ở đây bảng dựng một lần rồi giữ trong tiến trình.

Khoá của bảng là chính bộ luật đang có, nên đổi luật, đổi đường của DocType là dựng bảng mới ngay, không có
bản cũ. Phép tra vẫn là evaluate_dynamic_routes của Frappe từng bước một; chỉ khác chỗ bảng lấy từ đâu.
"""
import threading

TOI_DA = 8  # số bộ luật giữ trong một tiến trình: mỗi site một bộ, thừa cho lúc vừa đổi luật
DUONG_NHO_LAU = {"/favicon.ico": "public,max-age=86400"}

_BANG = {}
_KHOA = threading.Lock()
_GOC = {}


def khoa_luat(luat):
	"""THUẦN: bộ luật thành khoá so sánh được. Khác một chữ, khác thứ tự là khoá khác."""
	return tuple((r["from_route"], r["to_route"], repr(r.get("defaults"))) for r in luat)


def bang(luat):
	"""Bảng đường dẫn của bộ luật này, đã biên dịch xong. Dựng hỏng thì ném lỗi, không giữ bảng dở."""
	khoa = khoa_luat(luat)
	b = _BANG.get(khoa)
	if b is None:
		from werkzeug.routing import Map, Rule

		b = Map([Rule(r["from_route"], endpoint=r["to_route"], defaults=r.get("defaults")) for r in luat])
		b.update()
		with _KHOA:
			if len(_BANG) >= TOI_DA:
				_BANG.clear()
			_BANG[khoa] = b
	return b


def tim_duong(duong):
	"""Thay frappe.website.path_resolver.resolve_from_map: cùng đầu vào, cùng kết quả, cùng lỗi ném ra.

	RequestRedirect (đường thừa dấu gạch chéo) để nguyên cho Frappe xử như trước."""
	import frappe
	from frappe.website import path_resolver
	from werkzeug.exceptions import NotFound

	req = getattr(frappe.local, "request", None)
	if req is None or not req.environ:
		return duong
	try:
		dich, tham_so = bang(path_resolver.get_website_rules()).bind_to_environ(req.environ).match("/" + duong)
	except NotFound:
		return duong
	if tham_so:
		frappe.local.no_cache = 1
		frappe.local.form_dict.update(tham_so)
	return dich or duong


def gan_vao_frappe():
	"""Hook before_request. Nuốt mọi lỗi: hỏng ở đây là hỏng mọi lượt gọi. Không thay được thì Frappe chạy như cũ."""
	if _GOC:
		return
	try:
		from frappe.website import path_resolver

		_GOC["ham"] = path_resolver.resolve_from_map
		path_resolver.resolve_from_map = tim_duong
	except Exception:
		_GOC["ham"] = None


def sau_request(response=None, request=None):
	"""Hook after_request: biểu tượng trang cho trình duyệt nhớ một ngày, khỏi hỏi lại ở mỗi trang."""
	han = DUONG_NHO_LAU.get(getattr(request, "path", ""))
	if han and response is not None and response.status_code == 200:
		response.headers["Cache-Control"] = han
