"""v1337 (anh Việt 01/01/2027): "sẽ không dùng số 0931224334 nữa".

Số hotline cho khách có MỘT nguồn: ô Số điện thoại ở thẻ Liên hệ của Biên tập web.
Chân thư, thư đặt bàn, tin tuyển dụng và dữ liệu gửi Google trước đây ghi cứng số cũ.
"""
import json
import os
import re
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la

if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SO_CU = re.compile(r"(?:0|84)931[ .]?224[ .]?334")
# Chỗ được giữ số cũ: so khớp câu cũ để đổi, chú thích ví dụ, bản vá đã chạy.
CHO_GIU = {"noi_dung_web.py": 2, "don_web.py": 3, "patches/don_web_367.py": 1}


def _dat(v):
	return mock.patch("vagabond.lib.cfg_o", lambda o: v if o == "web_dien_thoai" else None)


@ca("v1337: hotline đọc từ thẻ Liên hệ, ô trống hoặc sai dạng thì dùng số dự phòng")
def _():
	from vagabond import thu_khung as tk

	with _dat(" 0900 000 111 "):
		la("theo Cài đặt", tk.hotline(), "0900 000 111")
		la("dạng quốc tế", tk.hotline_quoc_te(), "+84900000111")
	for v in (None, "", "abc", "123"):
		with _dat(v):
			la("dự phòng khi %r" % v, tk.hotline(), tk.HOTLINE)
	for v, mong in (("+84 900 000 111", "+84900000111"), ("1900 1234", "19001234"), ("028 3800 0000", "+842838000000")):
		with _dat(v):
			la("quốc tế của " + v, tk.hotline_quoc_te(), mong)

	def hong(_o):
		raise RuntimeError("chưa có site")
	with mock.patch("vagabond.lib.cfg_o", hong):
		la("đọc lỗi thì vẫn có số", tk.hotline(), tk.HOTLINE)


@ca("v1337: chân thư khách, tin tuyển dụng, dữ liệu Google cùng một số")
def _():
	from vagabond import thu_khung as tk, tuyen_dung, web_vue

	with _dat("0900 000 111"):
		dung("chân thư khách", "0900 000 111" in tk._chan("khach", "", []))
		la("tin tuyển dụng", tuyen_dung.mau_tin_app()["hotline"], "0900 000 111")
		la("Google", json.loads(web_vue.du_lieu_cau_truc("https://x.example", "a"))[0]["telephone"], "+84900000111")


@ca("v1337: không còn chỗ nào trong mã chạy thật ghi cứng số hotline đã bỏ")
def _():
	con = {}
	for goc, thu_muc, tep in os.walk(GOC):
		thu_muc[:] = [t for t in thu_muc if t not in ("khung", "node_modules", "__pycache__")]
		for t in tep:
			if t.endswith((".py", ".js", ".html", ".md", ".json", ".mjs")):
				d = os.path.join(goc, t)
				with open(d, encoding="utf-8", errors="ignore") as f:
					n = len(SO_CU.findall(f.read()))
				if n:
					con[os.path.relpath(d, GOC).replace(os.sep, "/")] = n
	la("chỉ còn chỗ đã khai", con, CHO_GIU)


@ca("v1402: số đưa cho tài xế là hotline, KHÔNG phải số đăng nhập Ahamove; hotline 1900 hãng không nhận thì mới lùi về")
def _():
	from vagabond.giao_hang import so_lien_he

	c = Doi({"ahamove_mobile": "84900000222"})
	for v, mong in (("0900 000 111", "84900000111"), ("+84 900 000 111", "84900000111"), ("1900 1234", "84900000222"), ("", "84" + re.sub(r"\D", "", _hl())[1:])):
		with _dat(v):
			la("hotline %r" % v, so_lien_he(c), mong)
	with _dat("1900 1234"):
		la("không còn số nào", so_lien_he(Doi({})), "")


def _hl():
	from vagabond import thu_khung

	return thu_khung.HOTLINE


@ca("v1402: gọi xe và hỏi phí ở mọi đường đều gửi hotline làm số của The Vagabond, số khách giữ nguyên")
def _():
	from vagabond import don_quay, giao_hang as gh, greensm, pickup, van_don as vd

	c = Doi({"ahamove_mobile": "84900000222", "ahamove_base": "https://x.example", "ma_dich_vu": "SGN-BIKE", "dung_dich_vu_de_vo": 0,
		"kitchen_lat": 10.7, "kitchen_lng": 106.6, "kitchen_address": "1 Đường Giả"})
	diem = {"lat": 10.7, "lng": 106.6, "ten": "Bếp Giả", "dia_chi": "1 Đường Giả"}
	dc = types.ModuleType("vagabond.dia_chi")
	dc.geocode = lambda *_a: {"lat": 10.8, "lng": 106.7}
	gui = []

	class Mang:
		def post(self, url, json=None, **_k):
			gui.append(json)
			return mock.Mock(status_code=200, json=lambda: {"order_id": "GIA1"} if url.endswith("/orders") else [{"data": {"total_fee": 1}}])

	don = Doi({"name": "VD-GIA", "ma_don": "GIA", "dia_chi": "2 Đường Giả", "khach": "Khách Giả", "sdt": "0900000333", "tien_thu_ho": 0, "gio_giao": "", "tag_gio": ""})
	lay = Doi(dict(don, diem_pickup="Q1"))
	trang, hai_so = "84900000111", lambda ds: [x["phone_number"] for x in ds[:2]]
	with _dat("0900 000 111"), mock.patch.dict(sys.modules, {"vagabond.dia_chi": dc}), mock.patch.object(vd, "cfg", lambda: c), \
			mock.patch.object(vd, "key", lambda *_a: "k"), mock.patch.object(vd, "_diem_lay", lambda *_a: dict(diem)), \
			mock.patch.object(vd, "_mang", lambda: Mang()), mock.patch.object(gh, "_token", lambda _c: "t"), \
			mock.patch.object(gh, "requests", Mang()), mock.patch.object(pickup, "ds", lambda *_a: []), \
			mock.patch.object(pickup, "tim", lambda *_a: {"dia_chi": "3 Đường Giả", "ngan": "Q1"}), \
			mock.patch.object(don_quay, "toa_do_diem", lambda _d: dict(diem)), \
			mock.patch.object(don_quay, "_snap", lambda _r: {"weborder": {"lat": 10.8, "lng": 106.7}, "dia_chi": "2 Đường Giả"}), \
			mock.patch.object(greensm, "bao_gia", lambda _c, a, b, *_k: (gui.append([a, b]), ({"tong": 1, "km": 1}, None))[1]), \
			mock.patch.object(greensm, "dang_thu", lambda _c: False):
		la("GreenSM từ đơn", hai_so(vd._gsm_diem(c, don)), ["+" + trang, "+84900000333"])
		la("GreenSM chở ra quầy", hai_so(vd._gsm_diem(c, lay)), ["+" + trang, "+" + trang])
		la("GreenSM đơn quầy", hai_so(don_quay._gsm_diem(c, Doi({"dien_thoai": "0900000333"}), {})), ["+" + trang, "+84900000333"])
		greensm.phi_cho_web(c, diem, diem, 0)
		la("GreenSM phí web", hai_so(gui.pop()), ["+" + trang] * 2)
		vd._ahamove_dat_don(don)
		la("Ahamove đặt xe", [x["mobile"] for x in gui.pop()["path"]], [trang, "0900000333"])
		vd._ahamove_dat_don(Doi(dict(don, sdt="")))
		la("Ahamove, khách thiếu số", [x["mobile"] for x in gui.pop()["path"]], [trang, trang])
		gh._hoi_ahamove(c, diem, diem, 0)
		la("Ahamove hỏi phí", [x["mobile"] for x in gui.pop()["path"]], [trang] * 2)


@ca("v1402: ô ahamove_mobile chỉ còn dùng để đăng nhập Ahamove, không tệp nào khác tự lấy làm số liên hệ")
def _():
	con = {}
	for t in sorted(os.listdir(GOC)):
		if t.endswith(".py"):
			with open(os.path.join(GOC, t), encoding="utf-8") as f:
				n = len(re.findall(r"""c\.ahamove_mobile|get\(["']ahamove_mobile""", f.read()))
			if n:
				con[t] = n
	# giao_hang: lấy token, kiểm đã khai, đường lùi của so_lien_he. van_don: kiểm đã khai.
	la("chỗ còn đọc", con, {"giao_hang.py": 3, "van_don.py": 1})
