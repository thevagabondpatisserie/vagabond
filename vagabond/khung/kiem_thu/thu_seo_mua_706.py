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
	la("tên bánh trên trang /mon và gửi Google cũng sửa thành Bûche (một nguồn)", m["ten"], "Bánh Ours Bûche")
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
	dung("mẫu: h1 và chữ thay ảnh là tên bánh", "<h1>{{ ten }}</h1>" in mau and 'alt="{{ ten }}"' in mau)
	la("địa chỉ trong mô tả Marketing gõ cũng sửa", gm.chu_google("tại 9 Trần Cao Vân, Quận 1, TP.HCM và 9 Trần Cao Vân Q.1; kho Quận 1 giữ nguyên"),
		"tại 9 Trần Cao Vân, Phường Sài Gòn, TP.HCM và 9 Trần Cao Vân Phường Sài Gòn; kho Quận 1 giữ nguyên")
	la("8 bánh Giáng sinh 2026 có câu soạn sẵn", sorted(gm.MO_TA_GG_SOAN_SAN), ["BASS0006%d" % i for i in range(1, 9)])
	san = _mon(ma="BASS00067")
	dung("chưa điền ô riêng thì dùng câu soạn sẵn của mã đó", gm.mo_ta_trang(san).startswith("Ours Bûche, khúc gỗ chocolate"))
	la("ô riêng đã điền thắng câu soạn sẵn", gm.mo_ta_trang(_mon(ma="BASS00067", mo_ta_gg="Câu mới")), "Câu mới")
	dung("câu soạn sẵn không quá trần của ô", all(len(v) <= gm.TRAN_MO_TA_GG for v in gm.MO_TA_GG_SOAN_SAN.values()))


HANG = {"mon": [
	{"ma": "BASS-THU-1", "ten": "Bánh Ours Buche", "gia": 780000, "anh": "/files/a.jpg", "het": 0, "ruot": "", "loai": "buche", "mo_ta_google": ""},
	{"ma": "BASS-THU-3", "ten": "Bánh Panettone Thử Mini", "gia": 280000, "anh": "/files/c.jpg", "het": 0, "ruot": "", "loai": "panettone"},
	{"ma": "BASS-THU-2", "ten": "Bánh Panettone Thử", "gia": 680000, "anh": "/files/b.jpg", "het": 1, "ruot": "Ruột hộp", "loai": "panettone"}],
	"nhom": [
	{"khoa": "BASS-THU-1", "ten": "Bánh Ours Buche", "loai": "buche", "mo_ta": "Khúc gỗ chocolate ôm gấu mẹ, nhận tại 9 Trần Cao Vân, Quận 1.",
		"tang": ["Ganache tiramisu", " ", "Crémeux Pistachio"], "di_ung": "Sữa, trứng, hạt", "bao_quan": "Giữ lạnh 2 đến 4 độ", "sizes": [{"ma": "BASS-THU-1"}]},
	{"khoa": "panettone-thu", "ten": "Panettone Thử", "loai": "panettone", "tang": ["Bơ AOP"], "sizes": [{"ma": "BASS-THU-2"}, {"ma": "BASS-THU-3"}]}]}


@ca("v706 trang /mon/<mã>: mô tả, các lớp bánh, dị ứng, bảo quản lấy từ thẻ Bánh của Biên tập web")
def _the_banh():
	ds = gm.gop_mon([gm.mon_theo_mua(HANG)])
	b, p, p3 = gm.tim(ds, "BASS-THU-1"), gm.tim(ds, "BASS-THU-2"), gm.tim(ds, "BASS-THU-3")
	la("mô tả là mô tả của thẻ Bánh, địa chỉ ghi phường mới", b["mo_ta"], "Khúc gỗ chocolate ôm gấu mẹ, nhận tại 9 Trần Cao Vân, Phường Sài Gòn.")
	la("các lớp bánh, bỏ dòng trống", b["tang"], ["Ganache tiramisu", "Crémeux Pistachio"])
	la("dị ứng, bảo quản", (b["di_ung"], b["bao_quan"]), ("Sữa, trứng, hạt", "Giữ lạnh 2 đến 4 độ"))
	la("Bûche gọi là Tầng hương lớp vị, bánh khác là Nguyên liệu chính", (gm.nhan_tang(b), gm.nhan_tang(p)), ("Tầng hương lớp vị", "Nguyên liệu chính"))
	la("thẻ chưa có mô tả: dùng ruột hộp như trước", p["mo_ta"], "Ruột hộp")
	dung("thẻ chưa có mô tả, không có ruột: câu mẫu chung", "Phường Sài Gòn" in p3["mo_ta"])
	la("hết hàng vẫn giữ đúng tình trạng", (b["con"], p["con"]), (gm.CON, gm.HET))
	la("mỗi size mang khoá thẻ của trang /in-season", (b["khoa_nhom"], p["khoa_nhom"], p3["khoa_nhom"]), ("BASS-THU-1", "panettone-thu", "panettone-thu"))
	la("mùa không có nhóm nào (dữ liệu cũ) vẫn ra danh sách", [m["ma"] for m in gm.mon_theo_mua({"mon": HANG["mon"]})], ["BASS-THU-1", "BASS-THU-3", "BASS-THU-2"])
	la("không có mùa", gm.mon_theo_mua({"co": 0, "mon": []}), [])
	dung("dữ liệu Product gửi Google dùng cùng mô tả", json.loads(gm.json_ld(b))["description"] == b["mo_ta"])
	mau = (GOC / "vagabond/www/mon.html").read_text()
	dung("mẫu có ba mục, mục trống thì không hiện", all(x in mau for x in ("{% if tang %}", "{{ nhan_tang }}", "{% if di_ung %}",
		"Thành phần dễ gây dị ứng", "{% if bao_quan %}", "Bảo quản và sử dụng")))
	py = (GOC / "vagabond/www/mon.py").read_text()
	dung("chữ đưa vào trang đều thoát HTML", all(x in py for x in ('[e(x) for x in m.get("tang") or []]', 'e(m.get("di_ung") or "")', 'e(m.get("bao_quan") or "")')))


@ca("v706 /in-season/<bánh>: title, description riêng theo bánh, canonical về /mon/<mã>")
def _trang_tung_banh():
	ds = gm.gop_mon([gm.mon_theo_mua(HANG)])
	mua = {"title": TD, "description": MT}
	cu = gm.mon_dua_google
	gm.mon_dua_google = lambda lam_moi=False: ds
	try:
		a, b = _seo_banh("/in-season/BASS-THU-1", mua), _seo_banh("/in-season/BASS-THU-2", mua)
		g, la_ = _seo_banh("/in-season/panettone-thu", mua), _seo_banh("/in-season/khong-co", mua)
		chung = _seo_banh("/in-season", mua)
	finally:
		gm.mon_dua_google = cu
	la("tiêu đề theo tên bánh", (a["title"], b["title"]), ("Bánh Ours Bûche · The Vagabond Pâtisserie", "Bánh Panettone Thử · The Vagabond Pâtisserie"))
	dung("hai trang không trùng tiêu đề, mô tả", a["title"] != b["title"] and a["description"] != b["description"])
	la("canonical về trang /mon của đúng mã", (a["url"], b["url"]), ("https://thevagabondpatisserie.com/mon/BASS-THU-1", "https://thevagabondpatisserie.com/mon/BASS-THU-2"))
	dung("ảnh xem trước là ảnh bánh", a["image"].endswith("/files/a.jpg"))
	la("thẻ gộp nhiều size: lấy size lớn dù bản mini đứng trước trong danh sách", (g["title"], g["url"]), ("Bánh Panettone Thử · The Vagabond Pâtisserie", "https://thevagabondpatisserie.com/mon/BASS-THU-2"))
	la("đường không ứng với bánh nào: giữ chữ của mùa và đường của chính trang", (la_["title"], la_["url"]), (TD, "https://thevagabondpatisserie.com/in-season/khong-co"))
	la("trang /in-season chung không đổi", (chung["title"], chung["url"]), (TD, "https://thevagabondpatisserie.com/in-season"))
	dung("dữ liệu tiệm (Bakery) vẫn dùng ảnh của tiệm", "og-banh.jpg" in a["ld_json"])
