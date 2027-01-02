# -*- coding: utf-8 -*-
"""v1077 (quầy báo 26/12/2026): bấm Thêm món mất 5 tới 6 giây mới sổ bảng.

Đo Chromium, máy chậm 6 lần, 538 món chưa có ảnh: mỗi lần số còn về bảng vẽ lại mất 27 giây, bản mới 0,2 giây.
Đo lại bằng cong_cu/ui_b/kich_ban_1077_bang_mon.cjs.
"""

import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, la

GOC = Path(__file__).resolve().parents[3]


@ca("v1077 bảng Chọn món: chỉ dựng 60 dòng đầu, cuộn thì dựng tiếp, tìm đủ danh mục; máy dò biểu tượng canh giữa một lượt cho cả đợt thêm (hanh_vi/bang_mon_1077.js)")
def _bang_mon():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/bang_mon_1077.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("năm dòng thêm vào: đọc kiểu hết rồi mới ghi, đủ năm ô được canh", k["canh_giua"], {"doc_het_roi_ghi": 1, "du_o": 5})
	la("mở bảng 150 món: dựng 60 dòng", k["mo"], 60)
	la("còn xa đáy thì thôi, gần đáy thì dựng tiếp tới hết, không dư", k["cuon"], [60, 120, 150, 150])
	la("đúng thứ tự danh mục", k["thu_tu"], 1)
	la("số còn về: giữ đủ các dòng đã cuộn tới", k["so_con_ve"], {"dong": 150, "co_chip": 1})
	la("bấm món ở cuối làm đổi số dòng khác: vẽ lại vẫn đủ dòng", k["bam_cuoi"], {"dong": 150, "so": 1})
	la("tìm ra món chưa dựng, về đầu bảng", k["tim"], {"dong": 1, "ve_dau": 0})
	la("xoá chữ tìm: lại 60 dòng", k["xoa_tim"], 60)
