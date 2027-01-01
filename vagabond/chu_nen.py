# -*- coding: utf-8 -*-
"""v1337 Chữ chìm khổ lớn dưới nền giấy bếp để nhìn xa biết loại giấy (anh Việt 01/01/2027: "chữ thử món to
thật to, ẩn ở dưới nền opacity thấp. Để phân loại"; "mấy cái form mẫu mà bên bếp đang làm cũng thế"). THUẦN.

Là thẻ ảnh SVG, không phải màu nền: trình duyệt bỏ màu nền khi in. Đặt svg thẳng vào trang thì từ tờ thứ hai
Chrome bỏ mất góc xoay, nên phải là thẻ ảnh. Mực đen pha loãng nằm trên cùng nên ô
có nền trắng không che mất, chữ in đen vẫn đen nguyên."""
import html as _html
from urllib.parse import quote

DAM = 0.08
NHAN = {"thu_mon": "THỬ MÓN", "can_me": "BTP", "can_me_in_san": "BTP", "so_lenh": "SỔ LỆNH", "so_kho": "SỔ KHO",
	"xuat_event": "EVENT", "huong_dan": "HƯỚNG DẪN", "huong_dan_trong": "HƯỚNG DẪN", "bo_banh": "BỘ BÁNH"}
TP = "THÀNH PHẨM"


def _hinh(chu, ngang=False, trang=False):
	rong, cao, goc, dai = (277, 190, -32, 265) if ngang else (190, 277, -56, 275)
	co = min(84, dai / (len(chu) * 0.7))
	vi_tri = "position:absolute;left:0;top:0;width:100%;height:250mm" if trang else "position:fixed;left:0;top:0;width:100%;height:100%"
	svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><text x="%s" y="%s" text-anchor="middle" dominant-baseline="central" '
		'transform="rotate(%d %s %s)" fill="#000" fill-opacity="%s" font-family="Be Vietnam Pro,Noto Sans,Arial,sans-serif" font-weight="800" '
		'font-size="%.1f">%s</text></svg>') % (rong, cao, rong / 2, cao / 2, goc, rong / 2, cao / 2, DAM, co, _html.escape(chu))
	return '<img class="chim" alt="" src="data:image/svg+xml,%s" style="%s;object-fit:contain;pointer-events:none;z-index:9">' % (quote(svg), vi_tri)


def chim(ht, loai):
	"""Gắn chữ chìm vào một tệp in. Tệp cân mẻ trộn bán thành phẩm với thành phẩm thì mỗi tờ một chữ."""
	if loai not in NHAN:
		return ht
	if '<div class="trang' not in ht or loai not in ("can_me", "can_me_in_san"):
		return ht.replace("<body>", "<body>" + _hinh(NHAN[loai], ngang=loai == "so_lenh"), 1)
	for mo, chu in (('<div class="trang">', NHAN[loai]), ('<div class="trang tp">', TP), ('<div style="page-break-before:always">', NHAN[loai])):
		ht = ht.replace(mo, mo + _hinh(chu, trang=True))
	return ht.replace("</style>", ".trang,[style*='page-break-before']{position:relative}</style>", 1)
