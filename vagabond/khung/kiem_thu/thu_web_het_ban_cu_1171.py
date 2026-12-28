"""v1171 (anh Việt 28/12/2026, ảnh hộp Chọn cỡ bánh trên web khách): dấu vết giao diện cũ còn sót.

"cái ô đã hiểu sao lại có cái viền? bỏ cái câu kia ... Cái dấu X cũng là của bản cũ, chứng tỏ chưa sửa hoàn chỉnh."

Hình thật (góc vuông, chữ cam, dấu X là chữ, tam giác của trình duyệt) đo trên Chromium ở cong_cu/ra_nut_web.py
(JS_BAN_CU), CI chạy mỗi PR đụng trang khách. Ở đây chỉ giữ phần đọc được không cần trình duyệt.
"""
import json
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

APP = Path(__file__).resolve().parents[2]
TRANG_KHACH = ("public/web_vue", "public/web_order", "www", "trang")


def _tep(*duoi):
	for thu_muc in TRANG_KHACH:
		for p in sorted((APP / thu_muc).rglob("*")):
			if p.suffix in duoi and "/lib/" not in p.as_posix() and not p.name.startswith("bien-tap"):
				yield p


def nut_ky_tu(chu):
	"""THUẦN: các nút trong mã có ruột là đúng một ký tự X hay dấu hỏi thay vì nét vẽ."""
	return (re.findall(r"<(?:button|i)\b[^>]*>\s*[\u00d7\u2715\u2716?]\s*</(?:button|i)>", chu)
		+ re.findall(r"(?:\}|tao\('button'),\s*'[\u00d7\u2715\u2716]'", chu))


@ca("v1171 bộ dò nút ký tự nhận ra đúng các kiểu viết cũ và không báo nhầm nút đã vẽ nét")
def _bo_do():
	for cu in ('<button class="hs-x" @click="a">\u00d7</button>', '<i aria-hidden="true">?</i>',
			"h('button', {class: 'vsk-dong', onClick: dong}, '\u2715')", "tao('button','\u00d7','kenh-dong')"):
		la(cu[:40], len(nut_ky_tu(cu)), 1)
	la("nét vẽ, và dấu nhân trong câu chữ", nut_ky_tu('<button><svg class="dau-x"></svg></button> <b>2 \u00d7 3</b>'), [])


@ca("v1171 web khách: nút đóng, xoá, dấu hỏi là nét vẽ chung một kiểu, không còn ký tự chữ (bản cũ và mới lẫn nhau)")
def _khong_con_ky_tu():
	# kho-v2.html là trang nội bộ của Kho, không phải trang khách.
	sai = ["%s: %s" % (p.name, x[:80]) for p in _tep(".js", ".html") if p.name != "kho-v2.html" for x in nut_ky_tu(p.read_text(encoding="utf-8"))]
	la("nút còn ký tự chữ", sai, [])


@ca("v1171 anh Việt bỏ câu khuyên mua bánh ăn thay bữa: không còn ở trang mới, trang cũ, sổ nhãn; nhãn đã lưu trên site không đè lại")
def _bo_cau():
	from vagabond.noi_dung_web import NHAN_DA_GO
	con = [p.name for p in _tep(".js", ".html", ".json") if re.search("ăn thay bữa|huong_size_meo_980", p.read_text(encoding="utf-8"))]
	la("tệp còn câu", con, [])
	dung("khoá đã khai gỡ", "huong_size_meo_980" in NHAN_DA_GO)


@ca("v1171 chữ trên trang khách không dùng cam, vàng trên nền đen (anh Việt 28/12/2026: chữ dùng xanh Robin, cam chỉ làm nền)")
def _khong_chu_cam():
	mau = re.compile(r"(?<![-\w])color:\s*(?:var\(--amber\b|#(?:DB7E2A|FDB738|F4C26B)\b)", re.I)
	la("luật còn chữ cam", ["%s: %s" % (p.name, x) for p in _tep(".css") for x in mau.findall(p.read_text(encoding="utf-8"))], [])


@ca("v1171 dấu tích trên câu báo chỉ dành cho việc đã xong: câu nhắc chọn ngày, báo thiếu không được mang dấu tích")
def _dau_tich():
	ma = "".join((APP / "public/web_vue/banh" / t).read_text(encoding="utf-8") for t in ("kho-banh.js", "app.js", "kho-goi-ban.js"))
	xong = [d for d in ma.split("\n") if re.search(r"\), true\)|\}\), true\)", d) and "Đã" in d]
	dung("có các câu Đã thêm", len(xong) >= 5)
	la("câu không phải việc xong mà mang dấu tích", [d.strip()[:80] for d in ma.split("\n") if "toast(" in d and re.search(r"\), true\);", d) and "'Đã " not in d], [])


@ca("v1171 sổ nhãn vẫn đọc được sau khi gỡ khoá")
def _so_nhan():
	so = json.loads((APP / "public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	la("nút đóng hộp cỡ bánh", so["huong_size_ok"]["mac_dinh"], "Đã hiểu, chọn size")
