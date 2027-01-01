"""v1340: hai chỗ tốn giờ máy đo được ngày 31/12/2026.

Frappe dựng lại bảng hơn 400 đường cho từng lượt mở trang; màn Công nợ hỏi cơ sở dữ liệu cho từng phiếu thu nháp."""
import sys
import types
from unittest.mock import patch

import frappe

from vagabond import bo_sao_ke_thu as bst, dinh_tuyen_nhanh as dt
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la

LUAT = [{"from_route": "/bep/<man>", "to_route": "bep"}, {"from_route": "/robots.txt", "to_route": "vgb-robots.txt"}]


class _KhongThay(Exception):
	pass


class _ChuyenHuong(Exception):
	pass


def _gia(luat, dung_bang, local):
	"""werkzeug và Frappe rút gọn: đếm số lần dựng bảng."""
	class Map:
		def __init__(self, rules):
			dung_bang.append(len(rules))
			self.r = {r.d: r for r in rules}

		def update(self):
			pass

		def bind_to_environ(self, env):
			return self

		def match(self, p):
			if p == "/hai//gach":
				raise _ChuyenHuong(p)
			for d, r in self.r.items():
				if d == p:
					return r.endpoint, {}
				if d.endswith("<man>") and p.startswith(d[:-5]):
					return r.endpoint, {"man": p[len(d) - 5:]}
			raise _KhongThay(p)

	class Rule:
		def __init__(self, d, endpoint=None, defaults=None):
			self.d, self.endpoint = d, endpoint
	pr = types.ModuleType("frappe.website.path_resolver")
	pr.get_website_rules = lambda: luat
	pr.resolve_from_map = "ham goc"
	web = types.ModuleType("frappe.website")
	web.path_resolver = pr
	rt = types.ModuleType("werkzeug.routing")
	rt.Map, rt.Rule = Map, Rule
	ex = types.ModuleType("werkzeug.exceptions")
	ex.NotFound = _KhongThay
	return pr, [patch.dict(sys.modules, {"frappe.website": web, "frappe.website.path_resolver": pr, "werkzeug": types.ModuleType("werkzeug"),
		"werkzeug.routing": rt, "werkzeug.exceptions": ex}), patch.object(frappe, "local", local, create=True),
		patch.object(dt, "_BANG", {}), patch.object(dt, "_GOC", {})]


@ca("v1340 mở 50 trang chỉ dựng bảng đường dẫn một lần; đổi luật thì dựng bảng mới ngay, không tra bảng cũ")
def _mot_lan():
	luat, so, local = [dict(x) for x in LUAT], [], Doi(request=Doi(environ={"a": 1}), form_dict={}, no_cache=0)
	pr, ds = _gia(luat, so, local)
	for v in ds:
		v.start()
	try:
		la("50 lượt", {dt.tim_duong("robots.txt") for _ in range(50)}, {"vgb-robots.txt"})
		la("một lần dựng", so, [2])
		la("không có trong luật thì trả nguyên đường", dt.tim_duong("favicon.ico"), "favicon.ico")
		la("chưa có tham số thì vẫn cho nhớ trang", (local.no_cache, local.form_dict), (0, {}))
		la("đường có tham số", (dt.tim_duong("bep/don-hang"), local.no_cache, local.form_dict), ("bep", 1, {"man": "don-hang"}))
		luat[1]["to_route"] = "robots-moi.txt"
		la("đổi đích là theo ngay", dt.tim_duong("robots.txt"), "robots-moi.txt")
		luat.append({"from_route": "/moi", "to_route": "trang-moi", "defaults": {"x": 1}})
		la("thêm luật là theo ngay", dt.tim_duong("moi"), "trang-moi")
		luat[2]["defaults"] = {"x": 2}
		dt.tim_duong("moi")
		la("bốn bộ luật, bốn lần dựng, kể cả khi chỉ đổi tham số mặc định", so, [2, 2, 3, 3])
		try:
			dt.tim_duong("hai//gach")
			la("phải ném chuyển hướng", 0, 1)
		except _ChuyenHuong:
			pass
		local.request = None
		la("không có lượt gọi web thì như Frappe: trả nguyên đường", dt.tim_duong("robots.txt"), "robots.txt")
	finally:
		for v in reversed(ds):
			v.stop()


@ca("v1340 bảng giữ trong máy không phình: quá trần thì bỏ bản cũ")
def _tran():
	so, local = [], Doi(request=Doi(environ={"a": 1}), form_dict={}, no_cache=0)
	luat = [dict(x) for x in LUAT]
	pr, ds = _gia(luat, so, local)
	for v in ds:
		v.start()
	try:
		for i in range(dt.TOI_DA * 3):
			luat[0]["to_route"] = "bep%d" % i
			la("đúng bộ luật đang có", dt.tim_duong("bep/x"), "bep%d" % i)
			dung("không quá trần", len(dt._BANG) <= dt.TOI_DA)
	finally:
		for v in reversed(ds):
			v.stop()


@ca("v1340 thay hàm của Frappe một lần, giữ hàm gốc; lỗi thì nuốt để lượt gọi vẫn chạy")
def _gan():
	pr, ds = _gia(LUAT, [], Doi(request=None))
	for v in ds:
		v.start()
	try:
		dt.gan_vao_frappe()
		dt.gan_vao_frappe()
		la("đã thay", (pr.resolve_from_map, dt._GOC["ham"]), (dt.tim_duong, "ham goc"))
	finally:
		for v in reversed(ds):
			v.stop()
	with patch.dict(sys.modules, {"frappe.website": None}), patch.object(dt, "_GOC", {}):
		la("nuốt lỗi", dt.gan_vao_frappe(), None)
	from vagabond import hooks
	la("đã móc", ["vagabond.dinh_tuyen_nhanh.gan_vao_frappe" in hooks.before_request, "vagabond.dinh_tuyen_nhanh.sau_request" in hooks.after_request], [True, True])


@ca("v1340 chỉ biểu tượng trang được trình duyệt nhớ một ngày; trang khác, trang lỗi giữ nguyên")
def _bieu_tuong():
	def han(duong, ma=200):
		r = Doi(status_code=ma, headers={})
		dt.sau_request(response=r, request=Doi(path=duong))
		return r.headers.get("Cache-Control")
	la("biểu tượng", han("/favicon.ico"), "public,max-age=86400")
	la("còn lại", [han("/"), han("/sw.js"), han("/api/method/ping"), han("/favicon.ico", 404)], [None] * 4)
	la("không có trả lời", dt.sau_request(response=None, request=Doi(path="/favicon.ico")), None)


@ca("v1340 bộ sao kê của 1.200 phiếu thu nháp đọc theo lô, không hỏi từng phiếu, không cắt")
def _co_bo():
	hoi = []

	def get_all(dt_, filters=None, fields=None, limit_page_length=None, **k):
		hoi.append((dt_, len(filters["name"][1]), tuple(filters[bst.O_CHU]), fields[0], limit_page_length))
		return [Doi(name=t) for t in filters["name"][1] if t.endswith("7")]
	with patch.object(frappe, "get_all", get_all):
		ra = bst.co_bo(["PE%d" % i for i in range(1200)] + [None])
		la("rỗng thì không hỏi", (bst.co_bo([]), len(hoi)), (set(), 3))
	la("ba lô", hoi, [("Payment Entry", n, ("is", "set"), "name", 0) for n in (500, 500, 200)])
	la("đủ phiếu cả ba lô", (len(ra), "PE1197" in ra), (120, True))
