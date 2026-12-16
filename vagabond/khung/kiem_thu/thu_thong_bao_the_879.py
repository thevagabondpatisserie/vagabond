# -*- coding: utf-8 -*-
"""v879 (anh Việt chọn kiểu A, 16/12/2026): khối Thông báo trên trang đặt bánh vẽ thành thẻ
ảnh bánh + nút Đặt bánh có vệt sáng lướt qua (tắt khi máy bật Giảm chuyển động). Ảnh thay được ở
Biên tập web (khối Thông báo, ô Tải ảnh từ máy). Phần vẽ chạy THẬT bằng node với Vue thật:
hanh_vi/thong_bao_the_879.mjs. Dữ liệu đều giả."""
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


@ca("v879 chạy thật thẻ Thông báo trên trang đặt bánh (Vue) trong node")
def _vue():
	r = subprocess.run(["node", os.path.join(GOC, "vagabond", "khung", "kiem_thu", "hanh_vi", "thong_bao_the_879.mjs")],
		capture_output=True, text=True, timeout=120, cwd=GOC)
	la("thong_bao_the_879.mjs chạy xanh", (r.returncode, (r.stderr or "")[-600:]), (0, ""))


@ca("v879 kiểu thẻ: nút cao từ 44, chữ từ 13, chuyển động tắt khi Giảm chuyển động, không em dash")
def _kieu():
	css = open(os.path.join(GOC, "vagabond", "public", "web_vue", "banh", "banh.css"), encoding="utf-8").read()
	i = css.index("khối Thông báo kiểu thẻ ảnh")
	khoi = css[i:]
	m = re.search(r"\.tbt-nut\{[^}]*min-height:(\d+)px", khoi)
	dung("nút có min-height", m is not None and int(m.group(1)) >= 44)
	for ten in ("tbt-nhan", "tbt-doan"):
		m = re.search(r"\." + ten + r"\{[^}]*font:(?:600 )?(\d+)px", khoi)
		dung("chữ " + ten + " từ 13 điểm", m is not None and int(m.group(1)) >= 13)
	rm = re.search(r"@media \(prefers-reduced-motion:reduce\)\{([^@]*)\}", khoi)
	dung("có luật Giảm chuyển động", rm is not None and ".tbt-nut::after" in rm.group(1) and ".tbt-sao" in rm.group(1) and "animation:none" in rm.group(1))
	dung("không em dash, en dash", chr(0x2014) not in khoi and chr(0x2013) not in khoi)
