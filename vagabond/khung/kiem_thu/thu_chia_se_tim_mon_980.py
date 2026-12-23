"""v980 (anh Việt 23/12/2026): bấm chia sẻ của trình duyệt khi đang mở một bánh phải ra bánh đó;
kính lúp tìm món toàn trang; khung chọn bánh và bảng tìm không gắn nút nhắn tin (khuyến khích đặt qua web).

Thao tác thật trên Chromium: cong_cu/kiem_web_vue_dom.cjs ca F98.
"""

import json
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
APP = GOC / "vagabond"
VUE = APP / "public/web_vue/banh"


@ca("v980 chia sẻ, tìm món: bộ ca node hanh_vi/chia_se_tim_mon_980.mjs đều đạt")
def _node():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/chia_se_tim_mon_980.mjs"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la(r.stdout[-1500:] + r.stderr[-800:], r.returncode, 0)
	dung("đủ 5 ca", "5 ca dat, 0 ca hong" in r.stdout)


@ca("v980 luật anh Việt: hàng nút Thêm vào giỏ và bảng Tìm món không có nút hay câu mời nhắn tin")
def _khong_moi_nhan():
	mau = (VUE / "mau.js").read_text(encoding="utf-8")
	hang = re.findall(r'<div class="cta">(.*?)</div>', mau, re.S)
	dung("đọc được các hàng nút", len(hang) >= 2)
	la("hàng nút có link nhắn tin", [h[:80] for h in hang if re.search(r"zalo|messenger|<a ", h, re.I)], [])
	dung("bảng Tìm món", not re.search(r"zaloTiem|zalo\.me|messenger|m\.me", (VUE / "tim-mon.js").read_text(encoding="utf-8"), re.I))
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	la("câu mời nhắn", [k for k in so if (k.startswith(("tm_", "cs_")) or k in ("huong_size_meo_980", "quay_ghi_chu_980")) and re.search("zalo|messenger|nhắn", so[k]["mac_dinh"], re.I)], [])


@ca("v980 câu Google mặc định của trang trùng máy chủ (noi_dung_web.NHAN)")
def _cung_cau():
	from vagabond import noi_dung_web as nw

	cap = re.findall(r"t\('(seo_\w+)', '([^']+)'", (VUE / "the-trang.js").read_text(encoding="utf-8"))
	dung("đọc được câu mẫu", len(cap) >= 14)
	la("lệch câu", [k for k, v in cap if nw.NHAN[k]["mac_dinh"] != v], [])
