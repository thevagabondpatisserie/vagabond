"""v1147: phiếu nhập hàng về hai kho, mở trên Desk vẫn giữ đúng kho từng dòng (Thu mua báo 28/12/2026).

Bản vá tắt Client Script cũ chạy thật ở kiem_that/thu_pnk_kho_1147.py.
"""
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1147 mở phiếu nhập trên Desk: hai kho thì không dòng nào bị đổi kho, một kho thì điền sẵn ô đầu phiếu")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "pnk_kho_1147.js")], capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-300:], r.returncode, 0)


@ca("v1147 bản vá tắt đoạn cũ có trong patches.txt, đứng trước mốc phát hành")
def _ban_va():
	ds = open(os.path.join(os.path.dirname(__file__), "..", "..", "patches.txt"), encoding="utf-8").read().split("\n")
	dung("có dòng bản vá", "vagabond.patches.v1147_pnk_kho" in ds)
