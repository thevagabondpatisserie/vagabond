# -*- coding: utf-8 -*-
"""v727 (Felix 07/12/2026): hàng chip lọc lướt được bằng chuột và nút mũi tên.

Ảnh màn hoá đơn quầy chụp trên máy tính: hàng chip nguồn, cách trả tràn mép phải, thanh cuộn
đã giấu (v618) nên chuột không kéo được. Phần 95-cuon-ngang.js gắn nút ‹ ›, lăn chuột, kéo chuột
cho mọi hàng .cuon-ngang đang tràn. Các ca dưới chạy ĐÚNG ba phép thuần của phần đó bằng node.
Hành vi có CSS (nút dính mép, bấm, lăn, kéo không chọn nhầm chip) đo bằng Chromium ở
cong_cu/ui_b/kich_ban_727_cuon_ngang.cjs.

Toàn phép thuần, không Frappe, không requests.
"""

import io
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GOC = os.path.dirname(GOI)
TEP = os.path.join(GOI, "public", "js", "bep", "95-cuon-ngang.js")


def _ham_js(src, ten):
	i = src.index("\nfunction " + ten + "(")
	return src[i + 1:src.index("\n}\n", i) + 2]


def _chay(bieu_thuc):
	src = io.open(TEP, encoding="utf-8").read()
	ma = "".join(_ham_js(src, t) for t in ("cnTrangThai", "cnBuoc", "cnLanChuot"))
	r = subprocess.run(["node", "-e", ma + "console.log(JSON.stringify(" + bieu_thuc + "));"], capture_output=True, cwd=GOC)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v727 Felix: hàng tràn ở đầu chỉ hiện ›; giữa hàng hiện cả hai; cuối hàng chỉ ‹; hàng vừa khung hoặc lệch làm tròn 1-2 điểm thì không có mũi tên")
def _trang_thai_727():
	k = _chay("[cnTrangThai(0,1190,366),cnTrangThai(400,1190,366),cnTrangThai(824,1190,366),cnTrangThai(823.5,1190,366),"
		"cnTrangThai(0,366,366),cnTrangThai(0,367.5,366),cnTrangThai(3,1190,366)]")
	la("đầu hàng", k[0], {"tran": True, "trai": False, "phai": True})
	la("giữa hàng", k[1], {"tran": True, "trai": True, "phai": True})
	la("cuối hàng (824 + 366 = 1190)", k[2], {"tran": True, "trai": True, "phai": False})
	la("cuối hàng lệch nửa điểm do làm tròn vẫn là cuối", k[3], {"tran": True, "trai": True, "phai": False})
	la("vừa khung: không mũi tên", k[4], {"tran": False, "trai": False, "phai": False})
	la("rộng hơn khung 1,5 điểm (làm tròn) không tính là tràn", k[5], {"tran": False, "trai": False, "phai": False})
	la("lướt 3 điểm đã hiện ‹", k[6]["trai"], True)


@ca("v727 Felix: bấm mũi tên lướt khoảng 80% khung, không dưới 120 điểm cho hàng hẹp")
def _buoc_727():
	la("khung 366 lướt 293, khung 1440 lướt 1152, khung 100 vẫn lướt 120", _chay("[cnBuoc(366),cnBuoc(1440),cnBuoc(100)]"), [293, 1152, 120])


@ca("v727 Felix: lăn chuột dọc trên hàng tràn thì lướt ngang; hết hàng về phía đó, lăn ngang sẵn (touchpad) hay hàng không tràn thì để trang tự cuộn (trả 0)")
def _lan_chuot_727():
	k = _chay("[cnLanChuot(0,100,0,1190,366),cnLanChuot(0,-100,0,1190,366),cnLanChuot(0,-100,400,1190,366),"
		"cnLanChuot(0,100,824,1190,366),cnLanChuot(80,20,0,1190,366),cnLanChuot(0,100,0,300,366)]")
	la("đầu hàng lăn xuống: lướt sang phải 100", k[0], 100)
	la("đầu hàng lăn lên: trang cuộn", k[1], 0)
	la("giữa hàng lăn lên: lướt về trái 100", k[2], -100)
	la("cuối hàng lăn xuống: trang cuộn", k[3], 0)
	la("touchpad lăn ngang: để trình duyệt tự lướt", k[4], 0)
	la("hàng không tràn: trang cuộn", k[5], 0)
