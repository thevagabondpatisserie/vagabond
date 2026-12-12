"""v794 (anh Việt 12/12/2026): logo app ngân hàng lấy từ bộ logo OnePay.

Chạy thật mã trang đặt bánh (ngan-hang.js) và trang /tt trong node:
mọi app có logo có tệp ảnh webp thật, hai trang cùng một danh sách app
có logo, /tt vẽ ảnh cho app có logo và chữ viết tắt cho app không có.
"""

from vagabond.khung.kiem_thu.nen import ca, dung


@ca("v794 logo ngân hàng: mọi app có logo có tệp webp thật, /tt và trang đặt bánh cùng danh sách, /tt vẽ logo VPBank, HDBank và chữ viết tắt cho CAKE")
def _logo_node():
	import subprocess
	from pathlib import Path

	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/logo_nh_794.mjs"], cwd=str(goc), text=True, capture_output=True, timeout=60)
	dung("node: " + (r.stderr or r.stdout)[-400:], r.returncode == 0 and "LOGO794" in r.stdout)
