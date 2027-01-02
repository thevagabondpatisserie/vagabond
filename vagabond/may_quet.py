"""v1146: máy quét của Facebook mở dồn một trang khách thì trả bản đã dựng (28/12/2026).

Link của tiệm vừa lên Facebook là khoảng 50 máy quét của họ mở cùng một trang trong một phút.
Mỗi lượt dựng lại cả trang, lúc trùng việc nền đầu giờ thì cả app chậm 2 tới 5 giây.

Lượt đầu dựng như thường rồi nhớ lại 10 phút, các lượt sau trả thẳng bản đó. Chỉ áp cho máy quét
của Meta, chỉ trang bánh công khai; khách và nhân viên luôn nhận trang mới dựng. Bản nhớ bỏ mã
phiên. Hai hàm móc chạy ở MỌI lượt gọi nên xét rẻ trước, hỏng thì bỏ qua, trang dựng như cũ.
"""
import ipaddress
import re

SONG_GIAY = 600
TIEN_TO = "vgb:quet:"
TEN_MAY = re.compile(r"facebookexternalhit|facebookcatalog|meta-external(agent|fetcher|ads)|meta-webindexer", re.I)
# Dải địa chỉ của Meta (AS32934). Nhật ký Frappe Cloud chỉ ghi địa chỉ, và có máy quét không xưng tên.
DAI_META = tuple(ipaddress.ip_network(x) for x in (
	"31.13.24.0/21", "31.13.64.0/18", "57.141.0.0/16", "57.144.0.0/14", "66.220.144.0/20", "69.63.176.0/20",
	"69.171.224.0/19", "129.134.0.0/16", "157.240.0.0/16", "173.252.64.0/18", "2a03:2880::/32"))
# Tham số theo dõi quảng cáo không đổi trang máy chủ dựng ra.
THAM_SO_BO_QUA = re.compile(r"^(fbclid|utm_[a-z_]+)$")
_MA_PHIEN = re.compile(rb'(<meta name="csrf-token" content=")[^"]*(")')


def la_may_quet(ten_may, dia_chi):
	"""THUẦN: lượt gọi này là máy quét của Meta."""
	if TEN_MAY.search(str(ten_may or "")):
		return True
	try:
		ip = ipaddress.ip_address(str(dia_chi or "").strip())
	except ValueError:
		return False
	return any(ip.version == d.version and ip in d for d in DAI_META)


def trang_duoc_nho(mien, duong, phuong_thuc, tham_so):
	"""THUẦN: khoá nhớ của trang, "" là không nhớ. Chỉ các màn trang đặt bánh và trang từng bánh /mon:
	trang đơn hàng, biên nhận, tài khoản mang chuyện riêng của khách thì không bao giờ."""
	from vagabond import ten_mien

	if str(phuong_thuc or "").upper() != "GET" or not all(THAM_SO_BO_QUA.match(str(k)) for k in tham_so or ()):
		return ""
	d = str(duong or "").rstrip("/") or "/"
	p = d.strip("/").split("/")
	if ten_mien._mien(mien) != ten_mien.MIEN_CHINH or p[0] == "gio-hang":
		return ""
	if not (ten_mien.la_duong_spa(d) or (p[0] == "mon" and len(p) == 2)):
		return ""
	return TIEN_TO + d


def _khoa(req):
	import frappe

	if not req or not la_may_quet(req.headers.get("User-Agent"), getattr(frappe.local, "request_ip", "")):
		return ""
	if frappe.session.user != "Guest":
		return ""
	return trang_duoc_nho(req.host, req.path, req.method, list(req.args or ()))


def truoc_request():
	"""Hook before_request, đứng SAU hook tên miền để chuyển hướng vẫn như cũ."""
	import frappe

	try:
		khoa = _khoa(getattr(frappe.local, "request", None))
		trang = frappe.cache().get_value(khoa) if khoa else None
		if not trang:
			return
		from werkzeug.exceptions import HTTPException
		from werkzeug.wrappers import Response

		tra = HTTPException(response=Response(trang, status=200, content_type="text/html; charset=utf-8",
			headers={"X-From-Cache": "True"}))
	except Exception:
		return
	raise tra


def sau_request(response=None, request=None):
	"""Hook after_request: nhớ trang vừa dựng xong cho máy quét."""
	import frappe

	try:
		khoa = _khoa(request)
		if not khoa or response is None or response.status_code != 200 or response.mimetype != "text/html" \
				or response.headers.get("X-From-Cache") == "True":
			return
		frappe.cache().set_value(khoa, _MA_PHIEN.sub(rb"\1\2", response.get_data()), expires_in_sec=SONG_GIAY)
	except Exception:
		return
