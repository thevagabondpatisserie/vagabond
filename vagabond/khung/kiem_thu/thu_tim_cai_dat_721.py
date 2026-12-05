"""v721: ô tìm trong màn Cài đặt (anh Việt 05/12/2026).

"Mục cài đặt thì không có ô search, em làm ô search cho màn cài đặt nhé."

Ca nạp NGUYÊN app vào node (hanh_vi/tim_cai_dat_721.js), mở màn phân hệ Cài đặt và gõ vào ô tìm như
người dùng: không dò chuỗi trong mã nguồn.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _node():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tim_cai_dat_721.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v721: màn Cài đặt có ô tìm; gõ không dấu ra đúng ô, khớp cả dòng mô tả, nhiều từ thì lọc hẹp, bấm dòng mở đúng màn")
def _tim():
	k = _node()
	la("có ô tìm, gợi ý nói tìm trong Cài đặt", (k["co_o"], k["goi_y"].startswith("Tìm trong Cài đặt")), (True, True))
	la("lúc đầu hiện đủ danh sách theo nhóm, chưa hiện kết quả", (k["luc_dau"]["kq_hien"], k["luc_dau"]["ds_dong"]), (False, 6))
	la("gõ 'may in' không dấu ra Máy in, ẩn danh sách nhóm",
		(k["may_in"]["dong"], k["may_in"]["kq_hien"], k["may_in"]["ds_hien"]), (["CDMI"], True, False))
	la("từ chỉ có trong dòng mô tả: 'zalo' ra Cài đặt lõi và API, 'ma qr' ra Tài khoản nhận tiền",
		(k["khong_dau_zalo"]["dong"], k["mo_ta"]["dong"]), (["CDLOI"], ["CDTK"]))
	la("nhiều từ thì mọi từ đều phải khớp", k["hai_tu"]["dong"], ["CDTK"])
	la("không khớp: câu chỉ cách làm tiếp", (k["khong_co"]["dong"], k["khong_co"]["chu"].startswith("Không có mục nào khớp.")), ([], True))
	la("một chữ: chưa tìm, giữ danh sách", (k["mot_chu"]["kq_hien"], k["mot_chu"]["ds_hien"]), (False, True))
	la("bấm X xoá chữ: danh sách nhóm hiện lại", (k["bam_x"]["kq_hien"], k["bam_x"]["ds_hien"]), (False, True))
	la("bấm dòng kết quả mở đúng màn", k["bam_dong"], ["CDMI"])
	la("ô tài khoản không có quyền không lọt vào kết quả", k["khong_quyen"]["dong"], [])
	la("phân hệ khác chưa có ô tìm riêng", k["dm_co_o"], 0)
