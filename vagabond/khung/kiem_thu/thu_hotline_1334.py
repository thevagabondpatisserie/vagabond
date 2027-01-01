"""v1337 (anh Việt 01/01/2027): "sẽ không dùng số 0931224334 nữa".

Số hotline cho khách có MỘT nguồn: ô Số điện thoại ở thẻ Liên hệ của Biên tập web.
Chân thư, thư đặt bàn, tin tuyển dụng và dữ liệu gửi Google trước đây ghi cứng số cũ.
"""
import json
import os
import re
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, la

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
