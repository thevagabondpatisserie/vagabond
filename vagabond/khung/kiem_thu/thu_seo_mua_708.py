# -*- coding: utf-8 -*-
"""v708 (anh Việt 02/12/2026, SEO mùa Giáng sinh; ba ô SEO của từng bánh nằm ở thẻ Bánh của Biên tập web): chỉ sửa phần Google đọc, không đổi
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


@ca("v708 /in-season: hai ô của Mùa vụ thắng; ô trống tự ghép; không có mùa thì câu chung")
def _seo_mua():
	la("hai ô đã điền dùng nguyên văn", {k: v for k, v in w.seo_mua("Giáng sinh 2026", ["Panettone", "Bûche"], [], TD, MT).items() if k != "h1"}, {"title": TD, "description": MT})
	tu = w.seo_mua("Giáng sinh 2026", ["Panettone", "Panettone", "", "Bûche", "Khác"], ["Classic Panettone"])
	la("ô trống: ghép tên mùa và các loại bánh, không lặp, bỏ Khác", tu["title"], "Bánh Giáng sinh 2026: Panettone, Bûche · The Vagabond Pâtisserie")
	dung("mô tả tự ghép có tên mùa, loại bánh và địa chỉ tiệm", all(x in tu["description"] for x in ("Bánh Giáng sinh 2026", "Panettone, Bûche", "9 Trần Cao Vân")))
	la("mùa không dùng ô Loại: lấy tối đa ba tên Nhóm trên web", w.seo_mua("Tết 2027", ["", ""], ["Bánh A", "Bánh B", "Bánh A", "Bánh C", "Bánh D"])["title"],
		"Bánh Tết 2027: Bánh A, Bánh B, Bánh C · The Vagabond Pâtisserie")
	la("mùa chưa có dòng nào: chỉ còn tên mùa", w.seo_mua("Tết 2027")["title"], "Bánh Tết 2027 · The Vagabond Pâtisserie")
	la("tên mùa đã có chữ Bánh thì không lặp", w.seo_mua("Bánh Trung thu 2027", ["Khác"])["title"], "Bánh Trung thu 2027 · The Vagabond Pâtisserie")
	la("chỉ điền tiêu đề: mô tả vẫn tự ghép", w.seo_mua("Tết 2027", tieu_de="  Bánh   Tết · X ")["title"], "Bánh Tết · X")
	la("không có mùa: câu chung, mô tả rỗng để dùng mô tả của tiệm", {k: v for k, v in w.seo_khong_mua().items() if k != "h1"}, {"title": "Bánh theo mùa · The Vagabond Pâtisserie", "description": ""})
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


@ca("v708 trang đặt bánh: chỉ /in-season đổi title, description theo mùa; trang khác giữ nguyên")
def _trang():
	mua = {"title": TD, "description": MT}
	s = _seo_banh("/in-season", mua)
	la("/in-season mang tiêu đề, mô tả của mùa", (s["title"], s["description"], s["url"]), (TD, MT, "https://thevagabondpatisserie.com/in-season"))
	la("trang một bánh của mùa cũng vậy", _seo_banh("/in-season/classic-panettone", mua)["title"], TD)
	# v715: trang chủ, /dat-truoc, /uu-dai, /tuyen-dung có title, description riêng (ca thu_in_san_715).
	for d in ("/in-store", "/gio-hang", "/in-season-khac"):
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


@ca("v708 /sitemap.xml có /in-season; /robots.txt giữ mọi dòng cũ và thêm đúng một dòng Sitemap")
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


@ca("v708 trang /mon/<mã>: title sửa Buche thành Bûche, description lấy ô riêng, địa chỉ Phường Sài Gòn")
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
	# v725 (06/12/2026) đổi luật này: bánh không có mô tả trong ERP thì thân trang dùng câu cho Google.
	la("v725: mô tả trống thì thân trang dùng ô riêng thay câu mẫu", co["mo_ta"], gm.chu_google(rieng))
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


@ca("v708 trang /mon/<mã>: khách thấy như cũ, không thêm mục nội dung nào; mỗi bánh mang khoá thẻ của trang /in-season")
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
	# v725 (06/12/2026) đổi luật này: thêm đúng hai mục, đường dẫn mục và bánh cùng nhóm (xem thu_seo_noel_725).
	# v784 (anh Việt 11/12/2026) đổi tiếp: đầu trang có hàng nút Đặt bàn, Khách sỉ, Thành viên (nav thứ hai),
	# bánh nhiều size có hàng chip chọn cỡ (h2 thứ hai, chỉ hiện khi có từ hai size).
	dung("v725, v784: đường dẫn mục, bánh cùng nhóm, nút dịch vụ đầu trang, chip chọn cỡ; không thêm đoạn chữ nào",
		than.count("<section") == 1 and 'class="mon-cung"' in than and than.count("<nav") == 2 and 'class="mon-duong"' in than
		and 'class="mon-dv"' in than and than.count("<h2") == 2 and 'class="mon-co"' in than and than.count("<p ") == 2)
	dung("thân trang vẫn đủ tên, giá, tình trạng, mô tả, nút đặt", all(x in than for x in ("<h1>{{ ten }}</h1>", "{{ gia }}", "{{ tinh_trang }}", "{{ mo_ta }}", "{{ chu_nut_dat }}")))


@ca("v708 /in-season/<bánh>: title, description riêng theo bánh, canonical về /mon/<mã>")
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


@ca("v708 thẻ Bánh của Biên tập web: ba ô SEO được kiểm trước khi lưu; đường link sai dạng hoặc trùng thì chặn kèm cách sửa")
def _the_banh_seo():
	from vagabond import banh_web as bw
	from vagabond.khung.kiem_thu.nen import nem

	la("ba ô hợp lệ, gọn khoảng trắng", bw.kiem_seo("  Ours   Bûche ", " Mô tả ", " ours-buche "), {"seo_tieu_de": "Ours Bûche", "seo_mo_ta": "Mô tả", "duong_link": "ours-buche"})
	la("màn cũ không gửi (None) thì không đụng ô nào", bw.kiem_seo(None, None, None), {})
	la("gửi chuỗi rỗng là xoá", bw.kiem_seo("", "", ""), {"seo_tieu_de": "", "seo_mo_ta": "", "duong_link": ""})
	for sai in ("Ours Buche", "ours_buche", "ab", "-ours", "ours-", "ours--buche", "bûche", "a" * 81, "mon/ours"):
		nem("đường link %r bị chặn" % sai, lambda sai=sai: bw.kiem_seo(None, None, sai), ValueError)
	try:
		bw.kiem_seo(None, None, "Sai Dạng")
	except ValueError as e:
		dung("câu báo chỉ cách ghi", "chữ thường không dấu" in str(e) and "classic-panettone" in str(e))
	try:
		bw.kiem_seo(None, None, "ours-buche", [{"ten": "Greenwood Bûche", "duong_link": "ours-buche"}])
		dung("trùng link phải bị chặn", False)
	except ValueError as e:
		dung("câu báo nêu bánh đang giữ link", "Greenwood Bûche" in str(e))
	la("thẻ khác chưa có link thì không coi là trùng", bw.kiem_seo(None, None, "", [{"ten": "A", "duong_link": ""}]), {"duong_link": ""})
	nem("tiêu đề quá dài", lambda: bw.kiem_seo("a" * 141, None, None), ValueError)
	nem("mô tả quá dài", lambda: bw.kiem_seo(None, "a" * 301, None), ValueError)
	la("dạng đúng", [gm.chuan_duong(x) for x in ("classic-panettone", " ours-buche ", "banh-2026")], ["classic-panettone", "ours-buche", "banh-2026"])
	la("thẻ Bánh thành bảng theo mã hàng", bw.seo_theo_ma_tu([
		{"khoa": "classic panettone", "ma_hang": "BASS-THU-2\nBASS-THU-3", "seo_tieu_de": "T", "seo_mo_ta": "M", "duong_link": "panettone-thu"},
		{"khoa": "khac", "ma_hang": "BASS-THU-3", "duong_link": "khac"}]),
		{"BASS-THU-2": {"the": "classic panettone", "tieu_de": "T", "mo_ta": "M", "duong": "panettone-thu"},
		 "BASS-THU-3": {"the": "classic panettone", "tieu_de": "T", "mo_ta": "M", "duong": "panettone-thu"}})
	dt = {f["fieldname"]: f for f in json.loads((GOC / "vagabond/vagabond/doctype/vagabond_banh_web/vagabond_banh_web.json").read_text())["fields"]}
	la("thẻ Bánh có ba ô, đúng nhãn", [dt[k]["label"] for k in bw.O_SEO], ["Tiêu đề trên Google", "Mô tả trên Google", "Đường link trang bánh"])
	san = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_mua_vu_dong/vagabond_mua_vu_dong.json").read_text())
	dung("một nơi sửa: dòng Mùa vụ không có ô SEO của bánh", "mo_ta_google" not in {f["fieldname"] for f in san["fields"]})


@ca("v708 trình biên tập, thẻ Bánh: gõ ba ô SEO, Lưu, mở lại bằng node (hanh_vi/bien_tap_seo_708.js, Codex #641 P1)")
def _the_banh_node():
	import subprocess

	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/bien_tap_seo_708.js")], capture_output=True, text=True, timeout=120)
	la("bộ ca node đạt: " + (r.stdout + r.stderr)[-1500:], r.returncode, 0)
	dung("đủ 4 ca", "4 ca dat, 0 ca hong" in r.stdout)


def _ds_the():
	seo = {"BASS-THU-2": {"the": "panettone thu", "tieu_de": "Panettone Thử trên Google", "mo_ta": "Mô tả thẻ", "duong": "panettone-thu"},
		"BASS-THU-3": {"the": "panettone thu", "tieu_de": "Panettone Thử trên Google", "mo_ta": "Mô tả thẻ", "duong": "panettone-thu"},
		"BASS-THU-1": {"the": "ours buche", "tieu_de": "", "mo_ta": "", "duong": "Sai Dạng"},
		"BASS-THU-4": {"the": "trung", "tieu_de": "", "mo_ta": "", "duong": "panettone-thu"}}
	mon = gm.mon_theo_mua(HANG) + [{"ma": "BASS-THU-4", "ten": "Bánh D", "anh": "/files/d.jpg", "gia": 5, "con": gm.CON}]
	return gm.gop_mon([gm.gan_the(mon, seo)])


@ca("v708 bánh nhiều size: ba ô của thẻ Bánh áp cho trang của size lớn; bản Mini giữ tên và canonical của mình; v728 bản Mini mang đường dẫn chữ từ tên, mã cũ chuyển 301")
def _trang_chinh():
	ds = _ds_the()
	b, mini, lon, d = (gm.tim(ds, "BASS-THU-%d" % i) for i in (1, 3, 2, 4))
	la("size lớn mang tiêu đề, mô tả, link của thẻ", (gm.tieu_de_trang(lon), gm.mo_ta_trang(lon), gm.duong_cua(lon)),
		("Panettone Thử trên Google", "Mô tả thẻ", "https://thevagabondpatisserie.com/mon/panettone-thu"))
	la("bản Mini: tên của mình, đường dẫn chữ từ tên (v728)", (gm.tieu_de_trang(mini), gm.duong_cua(mini), mini["chinh"]),
		("Bánh Panettone Thử Mini · The Vagabond Pâtisserie", "https://thevagabondpatisserie.com/mon/panettone-thu-mini", "BASS-THU-2"))
	la("v728 đường dẫn chữ từ tên: bỏ chữ Bánh và quy cách sau dấu phẩy", [gm.duong_tu_ten(x) for x in ("Bánh Mini Classic Panettone, 250 gr/bánh", "Bánh Mini Saigonettone, 250 gr/bánh", "Bûche Rừng Thông", "Bánh", "")],
		["mini-classic-panettone", "mini-saigonettone", "buche-rung-thong", "banh", ""])
	phu = [{"ma": "L1", "ten": "Bánh A", "gia": 9, "the": "t", "duong": "", "tieu_de_gg": "", "mo_ta_gg": "", "chinh": ""}, {"ma": "L2", "ten": "Bánh A Mini", "gia": 3, "the": "t", "duong": "", "tieu_de_gg": "", "mo_ta_gg": "", "chinh": ""},
		{"ma": "L3", "ten": "Bánh B", "gia": 9, "the": "u", "duong": "banh-b", "tieu_de_gg": "", "mo_ta_gg": "", "chinh": ""}, {"ma": "L4", "ten": "Bánh B", "gia": 3, "the": "u", "duong": "banh-b", "tieu_de_gg": "", "mo_ta_gg": "", "chinh": ""}]
	gm.chon_trang_chinh(phu)
	la("v728 thẻ chưa có đường link thì bản Mini giữ link theo mã; tên trùng đường của size lớn thì cũng giữ mã", [m["duong"] for m in phu], ["", "", "banh-b", ""])
	la("thẻ ghi sai dạng và thẻ đứng sau ghi trùng link dùng link theo mã", (gm.duong_cua(b), gm.duong_cua(d)),
		("https://thevagabondpatisserie.com/mon/BASS-THU-1", "https://thevagabondpatisserie.com/mon/BASS-THU-4"))
	la("mở bằng link mới: ra size lớn, không chuyển", gm.tim_trang(ds, "panettone-thu"), (lon, False))
	la("mở bằng mã của size lớn: chuyển sang link mới", gm.tim_trang(ds, "BASS-THU-2"), (lon, True))
	la("v728 mở bằng mã của bản Mini: chuyển sang đường dẫn chữ", gm.tim_trang(ds, "BASS-THU-3"), (mini, True))
	la("v728 mở bằng đường dẫn chữ của bản Mini: ra đúng bản Mini, không chuyển", gm.tim_trang(ds, "panettone-thu-mini"), (mini, False))
	la("link không có thật", gm.tim_trang(ds, "khong-co"), (None, False))
	dung("tệp gửi Google: size lớn và bản Mini đều theo đường dẫn chữ", "<link>https://thevagabondpatisserie.com/mon/panettone-thu</link>" in gm.xml_tep(ds)
		and "<link>https://thevagabondpatisserie.com/mon/panettone-thu-mini</link>" in gm.xml_tep(ds))
	la("dữ liệu Product của từng size chỉ về trang của chính nó", [json.loads(gm.json_ld(m))["offers"]["url"].rsplit("/", 1)[1] for m in (lon, mini)], ["panettone-thu", "panettone-thu-mini"])
	la("sơ đồ trang có đủ trang, size lớn và bản Mini theo đường dẫn chữ", sorted(x for x, _ in so_do_web.trang_mon(ds)), ["/mon/BASS-THU-1", "/mon/BASS-THU-4", "/mon/panettone-thu", "/mon/panettone-thu-mini"])
	py = (GOC / "vagabond/www/mon.py").read_text()
	dung("trang chuyển hẳn bằng frappe.Redirect, canonical theo link của chính bánh", "raise frappe.Redirect" in py and "gm.duong_cua(m, goc=\"\")" in py and "e(gm.duong_cua(m))" in py)
	cu = gm.mon_dua_google
	gm.mon_dua_google = lambda lam_moi=False: ds
	try:
		s = _seo_banh("/in-season/panettone-thu", {"title": TD, "description": MT})
	finally:
		gm.mon_dua_google = cu
	la("trang /in-season/<thẻ gộp> chỉ Google về trang size lớn, tiêu đề theo ô đã ghi", (s["url"], s["title"]), ("https://thevagabondpatisserie.com/mon/panettone-thu", "Panettone Thử trên Google"))
	dung("nguồn bánh đọc ô SEO từ thẻ Bánh", "banh_web.seo_theo_ma()" in (GOC / "vagabond/google_merchant.py").read_text())


@ca("v712 Bing báo thiếu H1: trang chủ, /in-season, /dat-truoc có dòng H1 in sẵn trong HTML máy chủ; giao diện không đổi")
def _h1():
	mua = w.seo_mua("Giáng sinh 2026", ["Panettone", "Bûche"], [], TD, MT)
	la("H1 của mùa tự ghép, loại bánh ghi tên đầy đủ", mua["h1"], "Bánh Giáng sinh 2026: Panettone và Bûche de Noël")
	la("ba loại trở lên", w.seo_mua("Tết 2027", [], ["A", "B", "C"])["h1"], "Bánh Tết 2027: A, B và C")
	la("một loại", w.seo_mua("Mùa X", ["Panettone"])["h1"], "Bánh Mùa X: Panettone")
	la("mùa chưa có dòng nào", w.seo_mua("Tết 2027")["h1"], "Bánh Tết 2027")
	la("không có mùa", w.seo_khong_mua()["h1"], "Bánh theo mùa tại The Vagabond Pâtisserie")
	la("trang chủ", _seo_banh("/", mua)["h1"], "The Vagabond Pâtisserie, tiệm bánh ngọt thủ công tại Sài Gòn")
	la("/banh cũ là trang chủ", _seo_banh("/banh", mua)["h1"], "The Vagabond Pâtisserie, tiệm bánh ngọt thủ công tại Sài Gòn")
	la("/dat-truoc", _seo_banh("/dat-truoc", mua)["h1"], "Đặt bánh trước tại The Vagabond Pâtisserie")
	la("/in-season theo mùa đang chạy", _seo_banh("/in-season", mua)["h1"], "Bánh Giáng sinh 2026: Panettone và Bûche de Noël")
	la("bản ghi nhớ dựng trước v712 chưa có h1: trang vẫn mở, không in H1", _seo_banh("/in-season", {"title": TD, "description": MT})["h1"], "")
	la("các màn khác chưa in H1 sẵn", [_seo_banh(d, mua)["h1"] for d in ("/in-store", "/gio-hang", "/thanh-vien")], ["", "", ""])
	ds = gm.gop_mon([gm.mon_theo_mua(HANG)])
	cu = gm.mon_dua_google
	gm.mon_dua_google = lambda lam_moi=False: ds
	try:
		la("trang một bánh của mùa: H1 là tên bánh", _seo_banh("/in-season/BASS-THU-1", mua)["h1"], "Bánh Ours Bûche")
	finally:
		gm.mon_dua_google = cu
	mau = (GOC / "vagabond/www/web_moi/banh.html").read_text()
	dung("H1 in sẵn nằm TRONG #app để Vue thay bằng tiêu đề của màn khi dựng xong", '<div id="app">{{ seo.h1_html or "" }}</div>' in mau)
	dung("mẫu không tự viết thẻ H1 nào khác", "<h1" not in mau)
	the = _seo_banh("/dat-truoc", mua)["h1_html"]
	dung("thẻ H1 dựng sẵn đi kèm trong seo", the.endswith(">Đặt bánh trước tại The Vagabond Pâtisserie</h1>") and the.count("<h1") == 1)
	la("màn không có H1 in sẵn thì không in thẻ nào", _seo_banh("/in-store", mua)["h1_html"], "")
	ds2 = gm.gop_mon([[{"ma": "BASS-THU-9", "ten": "Bánh <b>A</b> & B", "anh": "/files/a.jpg", "gia": 5}]])
	gm.mon_dua_google = lambda lam_moi=False: ds2
	try:
		dung("chữ trong thẻ được thoát HTML", _seo_banh("/in-season/BASS-THU-9", mua)["h1_html"].endswith(">Bánh &lt;b&gt;A&lt;/b&gt; &amp; B</h1>"))
	finally:
		gm.mon_dua_google = cu
	kieu = re.search(r'<h1 style="([^"]*)"', the).group(1)
	dung("ẩn khỏi mắt kiểu máy đọc màn hình vẫn đọc: không display:none, không visibility:hidden", "clip:rect(0 0 0 0)" in kieu
		and "position:absolute" in kieu and "display:none" not in kieu and "visibility" not in kieu)
	dung("trang thử thay dòng H1 bằng rỗng để ca DOM không thấy chữ mẫu thô", "seo.h1_html or" in (GOC / "cong_cu/xem_thu_web_vue.py").read_text())
