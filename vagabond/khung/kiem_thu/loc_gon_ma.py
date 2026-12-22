"""Mã THẬT của hàng chip gọn (v952, 15-khuon-danh-sach.js) cho ca Python chỉ trích vài hàm của một màn rồi chạy bằng node.

Bản cho ca node là hanh_vi/loc_gon_that.js: đọc cùng một khối, bỏ bộ nghe của trang.
"""

import os
import re

TEP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
	"public", "js", "bep", "15-khuon-danh-sach.js")


def ma():
	s = open(TEP, encoding="utf-8").read()
	khoi = s[s.index("var LCG_NHIEU"):s.index("function dsCongCu(")]
	return "\n" + re.sub(r"(?m)^if \(typeof document .*$", "", khoi) + "\n"
