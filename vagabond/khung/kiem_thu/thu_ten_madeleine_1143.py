# -*- coding: utf-8 -*-
"""v1143 (anh Việt chốt 28/12/2026): ô Chat tư vấn khách tên là Madeleine.

Giữ ba điều: nhân viên thấy tên mới ở mọi chỗ và vẫn tìm được bằng tên cũ; link cũ còn mở; chữ đã lưu trong
dữ liệu (nguồn tiền, mã nháp trên đơn) không đổi theo; tên nội bộ không lọt vào tin gửi khách.
"""

import io
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CU, MOI = "Chat tư vấn khách", "Madeleine"


def _doc(*p):
	return io.open(os.path.join(GOI, *p), encoding="utf-8").read()


def _bo_chu_thich(s):
	return re.sub(r"/\*.*?\*/", "", s, flags=re.S)


@ca("v1143 danh bạ ô, đường link, thông báo cùng gọi Madeleine; link /chat-tu-van-khach giữ nguyên")
def _ten():
	from vagabond import chuong_chat, danh_ba_o, duong_app
	la("danh bạ", [o["ten"] for o in danh_ba_o.DANH_BA if o["ma"] == "HTK"], [MOI])
	la("link", [x[1:] for x in duong_app.MAN if x[0] == "HTK"], [(MOI, "chat-tu-van-khach")])
	la("thông báo", (chuong_chat.chu(2, 5)[0], chuong_chat.DUONG), (MOI, "/chat-tu-van-khach"))


@ca("v1143 app: ngoài dòng nhỏ ở ô và đầu màn, không chỗ nào còn gọi tên cũ")
def _app():
	con = []
	thu = os.path.join(GOI, "public", "js", "bep")
	for f in sorted(os.listdir(thu)):
		if f.endswith(".js"):
			con += [f] * _bo_chu_thich(_doc("public", "js", "bep", f)).count(CU)
	la("chỗ còn tên cũ: ô trang chủ, đầu màn điện thoại, đầu màn máy tính", con, ["02-trang-chu.js"] + ["97-hop-thu.js"] * 2)
	la("dòng nhỏ đầu màn", _doc("public", "js", "bep", "97-hop-thu.js").count("phu: '%s'" % CU), 2)


@ca("v1143 chữ đã lưu trong dữ liệu không đổi theo tên mới; tin gửi khách không có chữ Madeleine")
def _du_lieu():
	from vagabond import hop_thu_thuan, tin_tu_dong_thuan
	la("dấu mã nháp trên đơn", hop_thu_thuan.DAU_NHAP, "Mã nháp chat tư vấn: ")
	dung("nguồn tiền", 'NGUON_TK = "%s"' % CU in _doc("don_chat_erp.py"))
	mau = [x[-1] for x in tin_tu_dong_thuan.MAU]
	dung("đọc được chữ mẫu", len(mau) > 5 and all("The Vagabond" in x or "[" in x for x in mau))
	la("mẫu tin gửi khách có tên nội bộ", [x for x in mau if MOI in x], [])


@ca("v1143 ô tìm trang chủ chạy thật: gõ tên cũ hay tên mới đều ra ô Madeleine")
def _tim():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tim_madeleine_1143.js"),
		os.path.join(GOI, "public", "js", "bep", "02-trang-chu.js")], capture_output=True, text=True, timeout=30)
	dung("node chạy được: " + r.stderr[-300:], r.returncode == 0)
	la("kết quả", json.loads(r.stdout), {"cu": ["HTK"], "khong_dau": ["HTK"], "moi": ["HTK", "QLDT"], "ten": "Ô chưa có tên", "ic": "*"})
