# -*- coding: utf-8 -*-
"""v1306 (anh Việt chọn 31/12/2026): nhãn dọc và hai chip lọc Vagabond, Sonneto trong Madeleine. Dữ liệu giả."""

import json
import os
import subprocess

from vagabond import hop_thu_thuan as t, kenh_sonneto as SO
from vagabond.bo_loc_thuan import khop_loc, tri_sach
from vagabond.khung.kiem_thu.nen import ca, la


@ca("v1306 Madeleine: mỗi khách một nhãn dọc đúng hiệu, hai chip đầu hàng lọc đúng kênh, bấm lại thì bỏ, danh sách rỗng vẫn còn chip")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "chip_hieu_1289.js")
	k = json.loads(subprocess.run(["node", tep], capture_output=True, timeout=60).stdout.decode("utf-8") or "{}")
	la("không lỗi khi vẽ", k.get("loi"), None)
	la("nhãn dọc", k.get("nhan_doc"), ["Vagabond", "Sonneto", "Vagabond", "Sonneto"])
	la("tên hiệu chỉ hiện một lần trên dòng", k.get("mot_nhan_moi_dong"), 1)
	la("số lấy của máy chủ, không tự trừ", k.get("so_dem"), ["4", "2"])
	la("đứng đầu hàng lọc", k.get("dung_dau_hang"), True)
	la("rỗng vẫn còn chip", k.get("rong_van_con_chip"), True)
	so, vgb = SO.LOC_HIEU["so"], SO.LOC_HIEU["vgb"]
	la("bấm Sonneto, Vagabond, bấm lại", (k.get("bam_so"), k.get("bam_vgb"), k.get("bam_lai")), ([so, so], [vgb, vgb], ["", ""]))
	la("chip sáng", k.get("bat"), [[False, False], [False, True], [False, True], [True, False], [False, False], [False, False]])
	la("bộ lọc Kênh nói đúng hiệu, giữ đúng giá trị, có Bỏ lọc", k.get("chip_kenh"), [True, True, True])
	la("màn Bình luận không bị thụt lề", k.get("le_chi_dong_co_nhan"), True)
	la("màn và máy chủ cùng một phép lọc", k.get("loc_hieu"), [["vgb", vgb], ["so", so]])


@ca("v1306 hai hiệu chia hết các kênh, không kênh nào thuộc cả hai hay lọt ngoài")
def _chia():
	for x in t.KENH:
		la(x, [khop_loc(SO.LOC_HIEU[m], x) for m in ("vgb", "so")], [not SO.la(x), SO.la(x)])
	la("máy chủ nhận nguyên chuỗi lọc", [tri_sach(v, t.KENH) for v in SO.LOC_HIEU.values()], list(SO.LOC_HIEU.values()))
