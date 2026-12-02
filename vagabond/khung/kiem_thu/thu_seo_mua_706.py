# -*- coding: utf-8 -*-
"""v706 (anh Việt 02/12/2026, SEO mùa Giáng sinh): chỉ sửa phần Google đọc, không đổi
giao diện hay nội dung khách thấy.

Ca chốt:
  - trang /in-season: title, description, og lấy từ hai ô "Tiêu đề trên Google", "Mô tả
    trên Google" của mùa đang chạy; ô trống thì tự ghép từ tên mùa và các loại bánh; không
    có mùa thì câu chung; các trang khác của trang đặt bánh giữ nguyên;
  - /sitemap.xml có /in-season; /robots.txt giữ mọi dòng đang có và thêm dòng Sitemap;
  - trang /mon/<mã>: title sửa "Buche" thành "Bûche", description lấy ô riêng của dòng Mùa
    vụ nếu đã điền; mô tả mặc định ghi Phường Sài Gòn; tên bánh khách thấy (h1) giữ nguyên.
"""
import json
import re
import sys
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import google_merchant as gm  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402
from vagabond import so_do_web, ten_mien, web_vue  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
TD = "Bánh Giáng sinh 2026: Panettone, Bûche de Noël · The Vagabond Pâtisserie"
MT = "Panettone ủ men tự nhiên 48 giờ và Bûche de Noël làm thủ công tại The Vagabond Pâtisserie."


@ca("v706 /in-season: hai ô của Mùa vụ thắng; ô trống tự ghép; không có mùa thì câu chung")
def _seo_mua():
	la("hai ô đã điền dùng nguyên văn", w.seo_mua("Giáng sinh 2026", ["Panettone", "Bûche"], [], TD, MT), {"title": TD, "description": MT})
	tu = w.seo_mua("Giáng sinh 2026", ["Panettone", "Panettone", "", "Bûche", "Khác"], ["Classic Panettone"])
	la("ô trống: ghép tên mùa và các loại bánh, không lặp, bỏ Khác", tu["title"], "Bánh Giáng sinh 2026: Panettone, Bûche · The Vagabond Pâtisserie")
	dung("mô tả tự ghép có tên mùa, loại bánh và địa chỉ tiệm", all(x in tu["description"] for x in ("Bánh Giáng sinh 2026", "Panettone, Bûche", "9 Trần Cao Vân")))
	la("mùa không dùng ô Loại: lấy tối đa ba tên Nhóm trên web", w.seo_mua("Tết 2027", ["", ""], ["Bánh A", "Bánh B", "Bánh A", "Bánh C", "Bánh D"])["title"],
		"Bánh Tết 2027: Bánh A, Bánh B, Bánh C · The Vagabond Pâtisserie")
	la("mùa chưa có dòng nào: chỉ còn tên mùa", w.seo_mua("Tết 2027")["title"], "Bánh Tết 2027 · The Vagabond Pâtisserie")
	la("tên mùa đã có chữ Bánh thì không lặp", w.seo_mua("Bánh Trung thu 2027", ["Khác"])["title"], "Bánh Trung thu 2027 · The Vagabond Pâtisserie")
	la("chỉ điền tiêu đề: mô tả vẫn tự ghép", w.seo_mua("Tết 2027", tieu_de="  Bánh   Tết · X ")["title"], "Bánh Tết · X")
	la("không có mùa: câu chung, mô tả rỗng để dùng mô tả của tiệm", w.seo_khong_mua(), {"title": "Bánh theo mùa · The Vagabond Pâtisserie", "description": ""})
	dung("tiêu đề, mô tả có trần", len(w.seo_mua("x", tieu_de="a" * 500, mo_ta="b" * 900)["title"]) == 140 and len(w.seo_mua("x", mo_ta="b" * 900)["description"]) == 300)
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_mua_vu/vagabond_mua_vu.json").read_text())
	ten = {f["fieldname"]: f for f in dt["fields"]}
	la("doctype Mùa vụ có hai ô, đúng nhãn", [(ten[k]["fieldtype"], ten[k]["label"]) for k in ("seo_tieu_de", "seo_mo_ta")],
		[("Data", "Tiêu đề trên Google"), ("Small Text", "Mô tả trên Google")])
	i = dt["field_order"].index
	dung("hai ô nằm trong mục Trang web của Mùa vụ", i("sec_web") < i("seo_tieu_de") < i("seo_mo_ta") < i("sec_khac"))
	src = (GOC / "vagabond/mua_vu_web.py").read_text()
	dung("mã đọc đúng hai ô đó", 'doc.get("seo_tieu_de")' in src and 'doc.get("seo_mo_ta")' in src)


def _seo_banh(duong, mua):
	"""Gọi web_vue.seo_banh với nhãn và mùa giả, không cần site."""
	gia = types.ModuleType("vagabond.noi_dung_web")
	gia.cong_khai = lambda: {"nhan": {}}
	cu = {k: sys.modules.get(k) for k in ("vagabond.noi_dung_web",)}
	cu_ndw, cu_ham = web_vue.noi_dung_web, w.seo_trang_mua
	web_vue.noi_dung_web = gia
	w.seo_trang_mua = lambda: mua
	try:
		return web_vue.seo_banh("thevagabondpatisserie.com", duong)
	finally:
		web_vue.noi_dung_web, w.seo_trang_mua = cu_ndw, cu_ham
		for k, v in cu.items():
			if v is not None:
				sys.modules[k] = v


@ca("v706 trang đặt bánh: chỉ /in-season đổi title, description theo mùa; trang khác giữ nguyên")
def _trang():
	mua = {"title": TD, "description": MT}
	s = _seo_banh("/in-season", mua)
	la("/in-season mang tiêu đề, mô tả của mùa", (s["title"], s["description"], s["url"]), (TD, MT, "https://thevagabondpatisserie.com/in-season"))
	la("trang một bánh của mùa cũng vậy", _seo_banh("/in-season/classic-panettone", mua)["title"], TD)
	for d in ("/", "/banh", "/dat-truoc", "/in-store", "/in-season-khac"):
		t = _seo_banh(d, mua)
		la("%s giữ tiêu đề cũ" % d, t["title"], "Đặt bánh · The Vagabond Pâtisserie")
		la("%s giữ mô tả cũ" % d, t["description"], web_vue.SEO_MO_TA[:300])
	k = _seo_banh("/in-season", w.seo_khong_mua())
	la("không có mùa: câu chung và mô tả của tiệm", (k["title"], k["description"]), ("Bánh theo mùa · The Vagabond Pâtisserie", web_vue.SEO_MO_TA[:300]))
	mau = (GOC / "vagabond/www/web_moi/banh.html").read_text()
	dung("mẫu trang in title, description, og:title, og:description từ cùng một nguồn", all(x in mau for x in (
		"<title>{{ seo.title | e }}</title>", '<meta name="description" content="{{ seo.description | e }}">',
		'<meta property="og:title" content="{{ seo.title | e }}">', '<meta property="og:description" content="{{ seo.description | e }}">')))
	dung("/in-season là một màn của trang đặt bánh", ten_mien.la_duong_spa("/in-season"))


@ca("v706 /sitemap.xml có /in-season; /robots.txt giữ mọi dòng cũ và thêm đúng một dòng Sitemap")
def _so_do():
	dung("sơ đồ có /in-season", "<loc>https://thevagabondpatisserie.com/in-season</loc>" in so_do_web.xml_so_do("2026-12-02"))
	cu = "User-agent: *\r\nDisallow: /app\r\nDisallow: /bep\r\n\r\n"
	la("giữ mọi dòng cũ, thêm dòng Sitemap cuối tệp", so_do_web.robots_txt(cu),
		"User-agent: *\nDisallow: /app\nDisallow: /bep\n\nSitemap: https://thevagabondpatisserie.com/sitemap.xml\n")
	da_co = "User-agent: *\nDisallow: /app\nsitemap: https://thevagabondpatisserie.com/sitemap.xml"
	la("đã có dòng Sitemap thì không thêm lần hai", so_do_web.robots_txt(da_co), da_co + "\n")
	la("chạy lại trên kết quả không đổi gì", so_do_web.robots_txt(so_do_web.robots_txt(cu)), so_do_web.robots_txt(cu))
	rong = so_do_web.robots_txt("")
	dung("Website Settings để trống: vẫn chặn khu nội bộ như site đang phát", all("Disallow: " + d in rong for d in ("/app", "/desk", "/bep", "/web_moi", "/login")))
	dung("và có dòng Sitemap", rong.endswith("Sitemap: https://thevagabondpatisserie.com/sitemap.xml\n"))
	dung("không chặn trang khách nào", not re.search(r"Disallow:\s*/(\s|$|in-season|mon|dat-truoc)", rong))
	hooks = (GOC / "vagabond/hooks.py").read_text()
	dung("hooks có luật /robots.txt", re.search(r'\{"from_route":\s*"/robots\.txt",\s*"to_route":\s*"vgb-robots\.txt"\}', hooks))
	la("mẫu chỉ in nội dung", (GOC / "vagabond/www/vgb-robots.txt").read_text().strip(), "{{ noi_dung }}")
	dung("/robots.txt đi qua mọi tên miền", "/robots.txt" in ten_mien.CHUA_RA)


def _mon(**them):
	return gm.gop_mon([[dict({"ma": "BASS-THU-1", "ten": "Bánh Ours Buche", "mo_ta": "", "anh": "/files/a.jpg", "gia": 780000, "con": gm.CON}, **them)]])[0]


@ca("v706 trang /mon/<mã>: title sửa Buche thành Bûche, description lấy ô riêng, địa chỉ Phường Sài Gòn")
def _trang_mon():
	m = _mon()
	la("title có dấu", gm.tieu_de_trang(m), "Bánh Ours Bûche · The Vagabond Pâtisserie")
	la("tên bánh khách thấy và tên gửi Google giữ nguyên", m["ten"], "Bánh Ours Buche")
	dung("mô tả mặc định ghi Phường Sài Gòn, không còn Quận 1", "Phường Sài Gòn" in m["mo_ta"] and "Quận 1" not in m["mo_ta"])
	la("chưa điền ô riêng: 160 ký tự đầu của mô tả, sửa Buche", gm.mo_ta_trang(m), gm.chu_google(m["mo_ta"][:160]))
	rieng = "Ours Buche, khúc gỗ chocolate ôm gấu mẹ và gấu con. " + "x" * 200
	co = _mon(mo_ta_gg="  " + rieng + "  ")
	la("đã điền ô riêng: dùng ô riêng, không cắt 160 ký tự", gm.mo_ta_trang(co), gm.chu_google(rieng))
	dung("ô riêng có trần 300 ký tự", len(_mon(mo_ta_gg="y" * 900)["mo_ta_gg"]) == 300)
	la("mô tả bánh khách thấy không đổi theo ô riêng", co["mo_ta"], m["mo_ta"])
	la("chỉ sửa nguyên chữ Buche", gm.chu_google("Buche Bucheron buche"), "Bûche Bucheron buche")
	la("bản ghi nhớ cũ chưa có ô riêng vẫn dựng được trang", gm.mo_ta_trang({"ten": "A", "mo_ta": "b" * 200}), "b" * 160)
	dong = {f["fieldname"]: f for f in json.loads((GOC / "vagabond/vagabond/doctype/vagabond_mua_vu_dong/vagabond_mua_vu_dong.json").read_text())["fields"]}
	la("dòng Mùa vụ có ô Mô tả trên Google", (dong["mo_ta_google"]["fieldtype"], dong["mo_ta_google"]["label"]), ("Small Text", "Mô tả trên Google"))
	dung("hang_theo_mua đưa ô đó ra", 'd.get("mo_ta_google")' in (GOC / "vagabond/mua_vu.py").read_text())
	dung("nguồn Theo mùa chuyển ô đó cho trang /mon", '"mo_ta_gg": m.get("mo_ta_google")' in (GOC / "vagabond/google_merchant.py").read_text())
	mau = (GOC / "vagabond/www/mon.html").read_text()
	dung("mẫu: title và og:title dùng tiêu đề đã sửa, có og:description", "<title>{{ tieu_de }}</title>" in mau
		and 'property="og:title" content="{{ tieu_de }}"' in mau and 'property="og:description" content="{{ mo_ta_ngan }}"' in mau)
	dung("mẫu: h1 và chữ thay ảnh vẫn là tên bánh như cũ", "<h1>{{ ten }}</h1>" in mau and 'alt="{{ ten }}"' in mau)
