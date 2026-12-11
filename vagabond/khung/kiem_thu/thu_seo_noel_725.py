# -*- coding: utf-8 -*-
"""v725 (06/12/2026, SEO bánh Giáng sinh): trang bánh /mon/<mã> có chữ thật và liên kết nội bộ.

Bộ tự kiểm và kiểm tay 06/12/2026 thấy: trang /mon chỉ có câu mẫu "Bánh X, bánh của The
Vagabond Pâtisserie, 9 Trần Cao Vân..." (khoảng 220 chữ máy đọc), câu mô tả anh Việt soạn
riêng chỉ nằm trong thẻ meta; không trang nào trỏ tới trang /mon.

Ca chốt:
  - bánh không có mô tả trong ERP: thân trang, dữ liệu Product và tệp Merchant dùng câu cho
    Google (ô Marketing, rồi câu soạn sẵn của đúng mã), MỘT nguồn với thẻ meta; size phụ lấy
    câu của chính nó; bánh có ruột hộp giữ nguyên;
  - trang /mon có đường dẫn mục (BreadcrumbList) và mục bánh cùng nhóm trỏ trang chính của
    các bánh khác, bỏ size phụ, bỏ chính nó, có trần;
  - trang /in-season có khối ItemList trỏ trang /mon của từng bánh theo mùa; trang khác không;
    đọc danh sách hỏng thì trang vẫn chạy.
"""
import json
import sys
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import google_merchant as gm  # noqa: E402
from vagabond import web_vue  # noqa: E402
from vagabond.trang_khach import _e  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _b(ma, ten, gia, nguon=gm.NGUON_MUA, **k):
	return dict({"ma": ma, "ten": ten, "mo_ta": "", "anh": "/files/%s.jpg" % ma, "gia": gia, "con": gm.CON, "nguon": nguon}, **k)


def _ds():
	"""Mùa giả: một thẻ hai size có câu soạn sẵn (mã thật của mùa 2026 chỉ để tra câu),
	một bánh có ruột hộp, một bánh không có gì, một bánh đặc biệt tuần."""
	seo = {"BASS00061": {"the": "panettone", "tieu_de": "", "mo_ta": "", "duong": "panettone-thu"},
		"BASS00062": {"the": "panettone", "tieu_de": "", "mo_ta": "", "duong": "panettone-thu"},
		"BASS-THU-9": {"the": "thu9", "tieu_de": "", "mo_ta": "Câu Marketing ghi cho bánh chín", "duong": ""}}
	mua = [_b("BASS00061", "Bánh Panettone Thử", 780000), _b("BASS00062", "Bánh Mini Panettone Thử", 320000),
		_b("BASS-THU-7", "Bánh Buche Thử", 990000, mo_ta="Ruột hộp riêng"), _b("BASS-THU-8", "Bánh Trơn Thử", 500000),
		_b("BASS-THU-9", "Bánh Chín Thử", 600000)]
	return gm.gop_mon([gm.gan_the(mua, seo), [_b("BADB-THU-1", "Bánh Tuần Thử", 400000, nguon=gm.NGUON_DAC_BIET)]])


@ca("v725 mô tả trống: thân trang, Product, tệp Merchant dùng câu cho Google; một nguồn với thẻ meta")
def _mo_ta():
	ds = _ds()
	lon, mini, ruot, tron, chin = (gm.tim(ds, x) for x in ("BASS00061", "BASS00062", "BASS-THU-7", "BASS-THU-8", "BASS-THU-9"))
	la("size lớn: câu soạn sẵn của mã đó", lon["mo_ta"], gm.MO_TA_GG_SOAN_SAN["BASS00061"])
	la("size phụ: câu soạn sẵn của chính size đó, không lấy của size lớn", mini["mo_ta"], gm.MO_TA_GG_SOAN_SAN["BASS00062"])
	la("có ruột hộp: giữ ruột hộp", ruot["mo_ta"], "Ruột hộp riêng")
	dung("không có gì: vẫn câu mẫu", tron["mo_ta"].startswith("Bánh Trơn Thử, bánh của The Vagabond Pâtisserie"))
	la("ô Marketing thắng câu mẫu", chin["mo_ta"], "Câu Marketing ghi cho bánh chín")
	for m in (lon, mini, tron, chin):
		la("thẻ meta và thân trang cùng một câu: " + m["ma"], gm.mo_ta_trang(m), m["mo_ta"][:len(gm.mo_ta_trang(m))])
	d = json.loads(gm.json_ld(lon))
	la("dữ liệu Product mang câu đó", d["description"], gm.MO_TA_GG_SOAN_SAN["BASS00061"])
	tep = gm.xml_tep(ds)
	dung("tệp Merchant mang câu đó", "<description>%s</description>" % gm.MO_TA_GG_SOAN_SAN["BASS00061"] in tep)
	dung("tệp Merchant không còn câu mẫu cho bánh có câu soạn sẵn", "Bánh Panettone Thử, bánh của" not in tep)


@ca("v725 bánh cùng nhóm: chỉ trang chính, bỏ chính nó và size lớn của nó, cùng nguồn, có trần")
def _cung_nhom():
	ds = _ds()
	lon, mini = gm.tim(ds, "BASS00061"), gm.tim(ds, "BASS00062")
	ten = lambda m: [x["ten"] for x in gm.cung_nhom(ds, m)]
	la("từ size lớn: ba bánh khác của mùa, không có size Mini", ten(lon), ["Bánh Bûche Thử", "Bánh Trơn Thử", "Bánh Chín Thử"])
	la("từ size Mini: không trỏ về size lớn của chính nó", ten(mini), ["Bánh Bûche Thử", "Bánh Trơn Thử", "Bánh Chín Thử"])
	la("bánh đặc biệt tuần không lẫn bánh mùa", ten(gm.tim(ds, "BADB-THU-1")), [])
	la("link theo link riêng hoặc theo mã, cùng nguồn với canonical", [x["duong"] for x in gm.cung_nhom(ds, gm.tim(ds, "BASS-THU-8"))],
		["/mon/panettone-thu", "/mon/BASS-THU-7", "/mon/BASS-THU-9"])
	nhieu = gm.gop_mon([[_b("BASS-N-%02d" % i, "Bánh Nhiều %02d" % i, 100000 + i) for i in range(25)]])
	r = gm.cung_nhom(nhieu, nhieu[0])
	la("25 bánh: chỉ hiện trần", len(r), gm.TRAN_CUNG_NHOM)
	dung("25 bánh: không có chính nó", all(x["ten"] != "Bánh Nhiều 00" for x in r))


@ca("v725 đường dẫn mục BreadcrumbList và ItemList của /in-season")
def _ld():
	ds = _ds()
	b = json.loads(gm.json_ld_duong_dan(gm.tim(ds, "BASS-THU-7")))
	la("bánh mùa: Trang chủ > Bánh theo mùa > tên bánh", [(x["position"], x["name"], x["item"]) for x in b["itemListElement"]],
		[(1, "Trang chủ", gm.GOC + "/"), (2, "Bánh theo mùa", gm.GOC + "/in-season"), (3, "Bánh Bûche Thử", gm.GOC + "/mon/BASS-THU-7")])
	t = json.loads(gm.json_ld_duong_dan(gm.tim(ds, "BADB-THU-1")))
	la("bánh đặc biệt tuần: Trang chủ > tên bánh", [x["name"] for x in t["itemListElement"]], ["Trang chủ", "Bánh Tuần Thử"])
	dung("chặn </script> trong tên", "</" not in gm.json_ld_duong_dan(dict(gm.tim(ds, "BASS-THU-8"), ten="A</script>")))
	l = gm.ds_mua_ld(ds)
	la("ItemList: trang chính của bánh mùa, bỏ size phụ và bánh tuần", [x["url"] for x in l["itemListElement"]],
		[gm.GOC + "/mon/panettone-thu", gm.GOC + "/mon/BASS-THU-7", gm.GOC + "/mon/BASS-THU-8", gm.GOC + "/mon/BASS-THU-9"])
	la("không có bánh mùa thì không in khối", gm.ds_mua_ld([gm.tim(ds, "BADB-THU-1")]), None)


def _seo_banh(duong, ds=None, hong=False):
	gia = types.ModuleType("vagabond.noi_dung_web")
	gia.cong_khai = lambda: {"nhan": {}}
	from vagabond import in_san_web, mua_vu_web
	cu = (web_vue.noi_dung_web, mua_vu_web.seo_trang_mua, gm.mon_dua_google, in_san_web.trang)
	web_vue.noi_dung_web = gia
	mua_vu_web.seo_trang_mua = lambda: {"title": "T", "description": "M", "h1": "H"}
	in_san_web.trang = lambda d: ""

	def doc():
		if hong:
			raise RuntimeError("hỏng")
		return ds or []
	gm.mon_dua_google = doc
	try:
		return web_vue.seo_banh("thevagabondpatisserie.com", duong)
	finally:
		web_vue.noi_dung_web, mua_vu_web.seo_trang_mua, gm.mon_dua_google, in_san_web.trang = cu


@ca("v725 /in-season in khối ItemList; trang khác không; đọc hỏng thì trang vẫn chạy")
def _in_season():
	ds = _ds()
	kieu = lambda s: [x["@type"] for x in json.loads(s["ld_json"])]
	la("/in-season: thêm ItemList sau Bakery, WebSite", kieu(_seo_banh("/in-season", ds)), ["Bakery", "WebSite", "ItemList"])
	for d in ("/", "/dat-truoc", "/in-season/panettone-thu"):
		la("%s không có ItemList" % d, kieu(_seo_banh(d, ds)), ["Bakery", "WebSite"])
	la("đọc danh sách hỏng: trang vẫn có Bakery, WebSite", kieu(_seo_banh("/in-season", hong=True)), ["Bakery", "WebSite"])
	la("mùa chưa có bánh: không in khối rỗng", kieu(_seo_banh("/in-season", [])), ["Bakery", "WebSite"])


def _dung_trang(ma, ds, nhan=None):
	"""Gọi get_context của www/mon.py như Frappe gọi, với danh sách giả."""
	import importlib.util

	import frappe
	from vagabond import trang_khach
	spec = importlib.util.spec_from_file_location("vgb_www_mon_thu", GOC / "vagabond/www/mon.py")
	md = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(md)
	from vagabond import noi_dung_web
	cu = (gm.mon_dua_google, trang_khach.chan_trang_html, getattr(frappe, "form_dict", None), noi_dung_web.nhan_cong_khai)
	gm.mon_dua_google = lambda: ds
	trang_khach.chan_trang_html = lambda *a, **k: ""
	frappe.form_dict = {"ma": ma}
	noi_dung_web.nhan_cong_khai = lambda: noi_dung_web.nhan_day_du({"nhan": nhan or {}})
	if nhan == "hong":
		noi_dung_web.nhan_cong_khai = lambda: 1 / 0
	try:
		ctx = types.SimpleNamespace()
		md.get_context(ctx)
		return ctx
	finally:
		gm.mon_dua_google, trang_khach.chan_trang_html, frappe.form_dict, noi_dung_web.nhan_cong_khai = cu


@ca("v725 trang /mon: đường dẫn mục về trang mùa, mục bánh cùng nhóm, thân trang có câu mô tả thật")
def _trang():
	ds = _ds()
	c = _dung_trang("panettone-thu", ds)
	la("thân trang có câu soạn sẵn", c.mo_ta, _e(gm.MO_TA_GG_SOAN_SAN["BASS00061"]))
	la("đường dẫn mục về trang mùa", (c.ten_nhom_cha, c.duong_nhom_cha), ("Bánh theo mùa", "/in-season"))
	la("bánh cùng nhóm", [x["ten"] for x in c.cung_nhom], ["Bánh Bûche Thử", "Bánh Trơn Thử", "Bánh Chín Thử"])
	la("có khối BreadcrumbList", json.loads(c.json_ld_duong)["@type"], "BreadcrumbList")
	t = _dung_trang("BADB-THU-1", ds)
	la("bánh tuần: không có mục cha riêng, không có bánh cùng nhóm", (t.ten_nhom_cha, t.cung_nhom), ("", []))
	mau = (GOC / "vagabond/www/mon.html").read_text()
	dung("mẫu in khối BreadcrumbList", '<script type="application/ld+json">{{ json_ld_duong }}</script>' in mau)
	# v784 (anh Việt 11/12/2026) vẽ lại trang: bánh cùng nhóm thành thẻ ảnh vuông có giá (cả thẻ là link).
	dung("mẫu: đường dẫn mục cao từ 44 điểm, bánh cùng nhóm là thẻ ảnh vuông bấm cả thẻ",
		".mon-duong a{display:inline-flex;align-items:center;min-height:44px" in mau and ".mon-cung a{display:block" in mau
		and ".mon-cung img{display:block;width:100%;height:auto;aspect-ratio:1/1" in mau)
	try:
		import jinja2
	except ImportError:
		return  # Máy CI không có jinja2: phần dựng HTML chạy ở máy có jinja2.
	html = jinja2.Template(mau).render(**vars(c))
	dung("HTML: đường dẫn mục có link Trang chủ và Bánh theo mùa", '<a href="/">Trang chủ</a>' in html and '<a href="/in-season">Bánh theo mùa</a>' in html)
	dung("HTML: ba link bánh cùng mùa có ảnh", html.count('<li><a href="/mon/') == 3 and html.count('loading="lazy"') == 3)
	dung("HTML: đúng một H1, một H2", html.count("<h1") == 1 and html.count("<h2") == 1)
	h = jinja2.Template(mau).render(**vars(t))
	dung("HTML bánh tuần: không có mục bánh cùng nhóm, đường dẫn chỉ có Trang chủ", "mon-cung" not in h.split("<body", 1)[1].split("</style>")[-1] and "Bánh theo mùa" not in h)
	if "--anh" in sys.argv:
		Path("/tmp/vgb_mon_725.html").write_text(html)


@ca("v725 Codex #663: mọi chữ khách thấy trên trang /mon lấy từ sổ nhãn, Marketing sửa được ở Biên tập web")
def _nhan_mon():
	from vagabond import noi_dung_web
	ds = _ds() + gm.gop_mon([[_b("BASS-THU-6", "Bánh Sắp Mở", 450000, con=gm.DAT_TRUOC, tu_luc="2026-12-20T08:00")]])
	moi = {k: v for k, v in json.loads((GOC / "vagabond/public/web_order/chu-mac-dinh.json").read_text()).items() if k.startswith("mon725_")}
	dung("đủ 11 khoá, nhóm Chi tiết bánh", len(moi) == 11 and all(v["nhom"] == "san_pham" for v in moi.values()))
	sua = {k: "SỬA " + k for k in moi}
	sua["mon725_mo_dat"] = "Mở lúc {gio}, {ngay}"
	c = _dung_trang("panettone-thu", ds, sua)
	la("đường dẫn, tiêu đề mục, nút, chip, tình trạng theo chữ Marketing sửa",
		(c.chu_trang_chu, c.ten_nhom_cha, c.ten_nhom, c.chu_nut_dat, c.chu_duong_dan, c.nhom, c.tinh_trang),
		("SỬA mon725_trang_chu", "SỬA mon725_nhom_mua", "SỬA mon725_nhom_mua", "SỬA mon725_nut_dat", "SỬA mon725_duong_dan", "SỬA mon725_chip_mua", "SỬA mon725_con"))
	la("BreadcrumbList cùng chữ với đường dẫn khách thấy", [x["name"] for x in json.loads(c.json_ld_duong)["itemListElement"]][:2],
		["SỬA mon725_trang_chu", "SỬA mon725_nhom_mua"])
	la("bánh tuần: tiêu đề mục và chip theo chữ sửa", (lambda t: (t.ten_nhom, t.nhom))(_dung_trang("BADB-THU-1", ds, sua)), ("SỬA mon725_nhom_tuan", "SỬA mon725_chip_tuan"))
	la("sắp mở đặt: chữ sửa, máy điền giờ và ngày", _dung_trang("BASS-THU-6", ds, sua).tinh_trang, "Mở lúc 08:00, 20/12")
	la("hết hàng: chữ sửa", gm.chu_tinh_trang(dict(gm.tim(ds, "BASS-THU-8"), con=gm.HET), noi_dung_web.nhan_day_du({"nhan": sua})), "SỬA mon725_het")
	r = _dung_trang("panettone-thu", ds, {"mon725_trang_chu": "   "})
	la("ô để trống: chữ mặc định", (r.chu_trang_chu, r.tinh_trang, r.nhom), ("Trang chủ", "Đang nhận đặt", "Theo mùa"))
	h = _dung_trang("BASS-THU-6", ds, "hong")
	la("sổ nhãn đọc hỏng: trang vẫn dựng bằng chữ mặc định", (h.chu_nut_dat, h.tinh_trang), ("Đặt bánh trên trang của The Vagabond", "Mở đặt từ 08:00 ngày 20/12"))
	mau = (GOC / "vagabond/www/mon.html").read_text()
	than = mau.split("<body", 1)[1]
	import re
	chu_tran = [x.strip() for x in re.findall(r">([^<>{}%]+)<", than) if x.strip() and x.strip() not in ("/",)]
	la("thân mẫu không còn chữ viết thẳng", chu_tran, [])
	dung("aria-label đi qua sổ nhãn", 'aria-label="{{ chu_duong_dan }}"' in than)
