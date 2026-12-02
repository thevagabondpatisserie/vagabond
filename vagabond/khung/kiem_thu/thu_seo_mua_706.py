# -*- coding: utf-8 -*-
"""v706 (anh Việt 02/12/2026, SEO mùa Giáng sinh; ba ô SEO của từng bánh nằm ở Biên tập web): chỉ sửa phần Google đọc, không đổi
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
	dong = {f["fieldname"] for f in json.loads((GOC / "vagabond/vagabond/doctype/vagabond_mua_vu_dong/vagabond_mua_vu_dong.json").read_text())["fields"]}
	dung("dòng Mùa vụ không có ô SEO (một nơi sửa là Biên tập web)", "mo_ta_google" not in dong)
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
	la("ô Tiêu đề trên Google thắng tên bánh", gm.tieu_de_trang(_mon(tieu_de_gg="Ours Buche  Giáng sinh | Vagabond")), "Ours Bûche Giáng sinh | Vagabond")
	dung("câu soạn sẵn không quá trần của ô", all(len(v) <= gm.TRAN_MO_TA_GG for v in gm.MO_TA_GG_SOAN_SAN.values()))


HANG = {"mon": [
	{"ma": "BASS-THU-1", "ten": "Bánh Ours Buche", "gia": 780000, "anh": "/files/a.jpg", "het": 0, "ruot": "", "loai": "buche"},
	{"ma": "BASS-THU-3", "ten": "Bánh Panettone Thử Mini", "gia": 280000, "anh": "/files/c.jpg", "het": 0, "ruot": "", "loai": "panettone"},
	{"ma": "BASS-THU-2", "ten": "Bánh Panettone Thử", "gia": 680000, "anh": "/files/b.jpg", "het": 1, "ruot": "Ruột hộp", "loai": "panettone"}],
	"nhom": [
	{"khoa": "BASS-THU-1", "ten": "Bánh Ours Buche", "loai": "buche", "mo_ta": "Khúc gỗ chocolate ôm gấu mẹ, nhận tại 9 Trần Cao Vân, Quận 1.",
		"tang": ["Ganache tiramisu", " ", "Crémeux Pistachio"], "di_ung": "Sữa, trứng, hạt", "bao_quan": "Giữ lạnh 2 đến 4 độ", "sizes": [{"ma": "BASS-THU-1"}]},
	{"khoa": "panettone-thu", "ten": "Panettone Thử", "loai": "panettone", "tang": ["Bơ AOP"], "sizes": [{"ma": "BASS-THU-2"}, {"ma": "BASS-THU-3"}]}]}


@ca("v706 trang /mon/<mã>: khách thấy như cũ, không thêm mục nội dung nào; mỗi bánh mang khoá thẻ của trang /in-season")
def _giu_trang_mon():
	ds = gm.gop_mon([gm.mon_theo_mua(HANG)])
	b, p, p3 = gm.tim(ds, "BASS-THU-1"), gm.tim(ds, "BASS-THU-2"), gm.tim(ds, "BASS-THU-3")
	la("mô tả như trước: ruột hộp", p["mo_ta"], "Ruột hộp")
	dung("không có ruột: câu mẫu chung, không lấy mô tả thẻ Bánh", b["mo_ta"].startswith("Bánh Ours Bûche, bánh của The Vagabond Pâtisserie"))
	la("hết hàng vẫn giữ đúng tình trạng", (b["con"], p["con"]), (gm.CON, gm.HET))
	la("mỗi size mang khoá thẻ của trang /in-season", (b["khoa_nhom"], p["khoa_nhom"], p3["khoa_nhom"]), ("BASS-THU-1", "panettone-thu", "panettone-thu"))
	la("mùa không có nhóm nào (dữ liệu cũ) vẫn ra danh sách", [m["ma"] for m in gm.mon_theo_mua({"mon": HANG["mon"]})], ["BASS-THU-1", "BASS-THU-3", "BASS-THU-2"])
	la("không có mùa", gm.mon_theo_mua({"co": 0, "mon": []}), [])
	mau = (GOC / "vagabond/www/mon.html").read_text()
	than = mau.split("<body", 1)[1]
	dung("không thêm mục nội dung mới vào thân trang", "<section" not in than and "<h2" not in than and than.count("<p ") == 2)
	dung("thân trang vẫn đủ tên, giá, tình trạng, mô tả, nút đặt", all(x in than for x in ("<h1>{{ ten }}</h1>", "{{ gia }}", "{{ tinh_trang }}", "{{ mo_ta }}", "Đặt bánh trên trang của tiệm")))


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


@ca("v706 Biên tập web, Nội dung bánh: ba ô SEO của từng bánh được lưu, đường link sai dạng hoặc trùng thì chặn")
def _bien_tap():
	from vagabond import noi_dung_web as nd
	from vagabond.khung.kiem_thu.nen import nem

	nd.kiem_san_pham({"BASS-THU-1": {"seo_tieu_de": "Ours Bûche", "seo_mo_ta": "Mô tả", "duong_link": "ours-buche"}, "BASS-THU-2": {"duong_link": ""}})
	for sai in ("Ours Buche", "ours_buche", "ab", "-ours", "ours-", "ours--buche", "bûche", "a" * 81, "mon/ours"):
		nem("đường link %r bị chặn kèm câu chỉ cách ghi" % sai, lambda sai=sai: nd.kiem_san_pham({"BASS-THU-1": {"duong_link": sai}}), ValueError)
	nem("hai bánh cùng đường link bị chặn, nêu cả hai mã", lambda: nd.kiem_san_pham({"BASS-THU-1": {"duong_link": "ours-buche"}, "BASS-THU-2": {"duong_link": "ours-buche"}}), ValueError)
	la("dạng đúng", [gm.chuan_duong(x) for x in ("classic-panettone", " ours-buche ", "banh-2026")], ["classic-panettone", "ours-buche", "banh-2026"])
	js = (GOC / "vagabond/public/web_order/bien-tap.js").read_text()
	dung("màn Nội dung bánh có đủ ba ô", all("['%s','" % k in js for k in ("seo_tieu_de", "seo_mo_ta", "duong_link")))
	src = (GOC / "vagabond/google_merchant.py").read_text()
	dung("trang /mon đọc ba ô từ bản đã xuất bản", all('x.get("%s")' % k in src for k in ("seo_tieu_de", "seo_mo_ta", "duong_link")))


@ca("v706 đường link riêng của bánh: một nguồn cho trang, tệp Google, sơ đồ trang; link theo mã chuyển sang link mới")
def _duong_link():
	ds = gm.gop_mon([[
		{"ma": "BASS-THU-1", "ten": "Bánh Ours Buche", "anh": "/files/a.jpg", "gia": 990000, "duong": "ours-buche", "tieu_de_gg": "Ours Bûche"},
		{"ma": "BASS-THU-2", "ten": "Bánh B", "anh": "/files/b.jpg", "gia": 5, "duong": "ours-buche"},
		{"ma": "BASS-THU-3", "ten": "Bánh C", "anh": "/files/c.jpg", "gia": 5, "duong": "Sai Dạng"}]])
	a, b, c = ds
	la("link của bánh", gm.duong_cua(a), "https://thevagabondpatisserie.com/mon/ours-buche")
	la("bánh ghi trùng link và bánh ghi sai dạng dùng link theo mã", (gm.duong_cua(b), gm.duong_cua(c)),
		("https://thevagabondpatisserie.com/mon/BASS-THU-2", "https://thevagabondpatisserie.com/mon/BASS-THU-3"))
	la("mở bằng link mới: ra bánh, không chuyển", gm.tim_trang(ds, "ours-buche"), (a, False))
	la("mở bằng mã của bánh đã có link riêng: chuyển sang link mới", gm.tim_trang(ds, "BASS-THU-1"), (a, True))
	la("bánh chưa có link riêng mở bằng mã như cũ", gm.tim_trang(ds, "BASS-THU-2"), (b, False))
	la("link không có thật", gm.tim_trang(ds, "khong-co"), (None, False))
	dung("tệp gửi Google dùng link mới", "<link>https://thevagabondpatisserie.com/mon/ours-buche</link>" in gm.xml_tep(ds))
	la("dữ liệu Product dùng link mới", json.loads(gm.json_ld(a))["offers"]["url"], "https://thevagabondpatisserie.com/mon/ours-buche")
	la("sơ đồ trang dùng link mới", [d for d, _ in so_do_web.trang_mon(ds)], ["/mon/ours-buche", "/mon/BASS-THU-2", "/mon/BASS-THU-3"])
	py = (GOC / "vagabond/www/mon.py").read_text()
	dung("trang chuyển hẳn bằng frappe.Redirect, canonical theo link của bánh", "raise frappe.Redirect" in py and "gm.duong_cua(m, goc=\"\")" in py and "e(gm.duong_cua(m))" in py)
	cu = gm.mon_dua_google
	gm.mon_dua_google = lambda lam_moi=False: ds
	try:
		s = _seo_banh("/in-season/BASS-THU-1", {"title": TD, "description": MT})
	finally:
		gm.mon_dua_google = cu
	la("trang /in-season/<bánh> chỉ Google về link mới, tiêu đề theo ô đã ghi", (s["url"], s["title"]), ("https://thevagabondpatisserie.com/mon/ours-buche", "Ours Bûche"))
