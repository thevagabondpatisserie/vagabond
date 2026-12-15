# -*- coding: utf-8 -*-
"""Codex #782 (15/12/2026): mọi bản vá trong vagabond/patches/ phải có dòng trong patches.txt.

Nhánh gộp #782 lấy patches.txt của main rồi chỉ thêm dòng dong_bo_cau_truc, làm rơi
dòng `vagabond.patches.v817_gom_tin_zalo` của #779. Ca bench gọi thẳng execute()
vẫn xanh, nhưng lượt cập nhật site thật sẽ bỏ qua bản vá. Ca này chặn ngay ở máy.
"""

import os

from vagabond.khung.kiem_thu.nen import ca, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def chua_dang_ky(thu_muc, dong_patches):
	"""Thuần: tên mô đun bản vá (tệp .py trong thư mục) chưa có dòng trong patches.txt."""
	co = set()
	for d in dong_patches:
		d = d.split("#")[0].strip()
		if d.startswith("vagabond.patches."):
			co.add(d[len("vagabond.patches."):].split(".")[0])
	thieu = []
	for t in sorted(thu_muc):
		if not t.endswith(".py") or t.startswith("_"):
			continue
		m = t[:-3]
		if m not in co:
			thieu.append(m)
	return thieu


@ca("v820 Codex #782: mọi bản vá trong vagabond/patches/ đều có dòng trong patches.txt (gộp nhánh không làm rơi)")
def _():
	with open(os.path.join(GOI, "patches.txt"), encoding="utf-8") as f:
		dong = f.read().splitlines()
	la("không bản vá nào thiếu dòng đăng ký", chua_dang_ky(os.listdir(os.path.join(GOI, "patches")), dong), [])
	# Phép thuần: đúng ca #782 (thiếu dòng v817) phải bị bắt; dòng dong_bo_cau_truc có chú thích phiên bản vẫn tính.
	la("ca #782 bị bắt", chua_dang_ky(["v817_gom_tin_zalo.py", "dong_bo_cau_truc.py", "__init__.py"],
		["vagabond.patches.dong_bo_cau_truc #v820"]), ["v817_gom_tin_zalo"])
	la("đủ dòng thì sạch", chua_dang_ky(["v817_gom_tin_zalo.py", "dong_bo_cau_truc.py"],
		["vagabond.patches.dong_bo_cau_truc #v820", "vagabond.patches.v817_gom_tin_zalo"]), [])
