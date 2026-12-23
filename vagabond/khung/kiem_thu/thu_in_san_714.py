# -*- coding: utf-8 -*-
"""v714 (anh Việt 04/12/2026): in sẵn nội dung màn In season trong HTML máy chủ trả về,
để máy tìm kiếm và trợ lý AI không chạy JS đọc được tên mùa, bánh, giá, ảnh, đường link.

Ca chốt:
  - nội dung in sẵn là ĐÚNG nội dung khách thấy: cùng nguồn dữ liệu, cùng câu chữ, cùng
    khoá nhãn và câu mặc định với trang (đối chiếu thẳng mã nguồn trang);
  - có công tắc ở Cài đặt, mặc định tắt; tắt hoặc hỏng thì trang chạy như cũ;
  - chỉ trang /in-season in sẵn; đã in sẵn thì không in thêm H1 ẩn;
  - dữ liệu mồi cho trang không làm vỡ thẻ script.
"""
import datetime
import json
import re
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import in_san_web as s  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402
from vagabond import web_vue  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
BAY = datetime.datetime(2026, 12, 4, 10, 0)
MUA = {"co": 1, "ten_mua": "Giáng sinh 2026", "den_ngay": "2026-12-31",
	"luat": {"panettone": {"truoc": 3, "thu": [2, 4, 6]}, "buche": {"truoc": 2, "thu": None}},
	"nhom": [
		{"khoa": "classic-panettone", "ten": "Classic Panettone", "gop": 1, "loai": "panettone", "anh": "/files/a.jpg", "het": 0, "gia_tu": 320000,
			"sizes": [{"ma": "GIA001", "nhan": "Bánh lớn 680gr", "gia": 680000, "con": 30, "het": 0},
				{"ma": "GIA002", "nhan": "Bánh Mini 250gr", "gia": 320000, "con": 0, "het": 1}]},
		{"khoa": "GIA003", "ten": "Bûche <Thử>", "gop": 0, "loai": "buche", "anh": "", "het": 0, "gia_tu": 1600000, "ruot": "",
			"sizes": [{"ma": "GIA003", "nhan": "", "gia": 1600000, "con": 4, "het": 0}]},
		{"khoa": "GIA004", "ten": "Hộp quà", "gop": 0, "loai": "", "anh": "/files/h.jpg", "het": 1, "gia_tu": 450000, "ruot": "2 x Bánh A",
			"sizes": [{"ma": "GIA004", "nhan": "", "gia": 450000, "con": 0, "het": 1}]}]}


@ca("v714 phép thuần: tiền, hạn đặt, lịch nhận, nhãn tồn y như trang đang tính")
def _thuan():
	la("tiền", [s.tien_vn(x) for x in (1250000, 0, None, "320000", 999.6)], ["1.250.000 đ", "0 đ", "0 đ", "320.000 đ", "1.000 đ"])
	t = s._chu({})
	la("hạn đặt còn ngày", s.han_mua(MUA, BAY, t), "Nhận đặt tới hết 31/12 · còn 27 ngày")
	la("đúng nửa đêm ngày cuối thì hết đếm", s.han_mua(MUA, datetime.datetime(2026, 12, 31, 0, 0), t), "Nhận đặt tới hết 31/12")
	la("chưa có ngày kết thúc", s.han_mua({}, BAY, t), "")
	la("lịch nhận", s.luat_tab_mua(MUA, t), "Panettone: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày · Bûche: đặt trước ít nhất 2 ngày")
	la("mùa không có Panettone thì không nhắc", s.luat_tab_mua(dict(MUA, nhom=MUA["nhom"][1:]), t), "Bûche: đặt trước ít nhất 2 ngày")
	la("Chủ nhật và nhận trong ngày", s.chu_luat_loai({"luat": {"buche": {"truoc": 0, "thu": [8]}}}, "buche", t), "nhận Chủ nhật, nhận được trong ngày")
	la("nhãn tồn", [s.nhan_ton(x, "phần", t) for x in (None, "", "x", 0, 3, 10, 11)], ["", "", "", "Tạm hết", "Chỉ còn 3 phần", "Chỉ còn 10 phần", "Còn hàng"])
	x = s.the_mua(MUA["nhom"][0], {}, t)
	la("thẻ gộp size: có chữ từ, không dòng Gồm, size hết ghi Tạm hết", (x["tu"], x["gia"], x["mo_ta"], x["chips"]),
		(True, "320.000 đ", "", [{"has": True, "chu": "Bánh lớn 680gr"}, {"has": False, "chu": "Bánh Mini 250gr · Tạm hết"}]))
	la("thẻ một size: nhãn tồn theo bánh", s.the_mua(MUA["nhom"][1], {}, t)["chips"], [{"has": True, "chu": "Chỉ còn 4 bánh"}])
	la("dữ liệu cũ chưa có nhóm: mỗi món một thẻ", [g["khoa"] for g in s.nhom_mua({"mon": [{"ma": "A", "ten": "a", "gia": 1}, {"ma": "B"}]})], ["A", "B"])


@ca("v714 HTML in sẵn: đủ tên mùa, bánh, giá, ảnh, link; chữ Marketing đã sửa thắng; không lọt HTML lạ")
def _html():
	h = s.html_mua(MUA, {}, BAY)
	la("không có mùa hoặc mùa rỗng thì không in gì", [s.html_mua(x, {}, BAY) for x in (None, {}, {"co": 0, "nhom": MUA["nhom"]}, {"co": 1, "nhom": [], "mon": []})], ["", "", "", ""])
	la("đúng một H1, là tên mùa", re.findall(r"<h1[^>]*>(.*?)</h1>", h), ["Giáng sinh 2026"])
	la("mỗi thẻ một link tới trang bánh", re.findall(r'<a class="card mua[^"]*" data-nhom="[^"]*" href="([^"]*)"', h), ["/in-season/classic-panettone", "/in-season/GIA003", "/in-season/GIA004"])
	la("bánh hết mang lớp het", re.findall(r'<a class="(card mua[^"]*)"', h), ["card mua", "card mua", "card mua het"])
	la("tên bánh", re.findall(r'<div class="c-name">(.*?)</div>', h), ["Classic Panettone", "Bûche &lt;Thử&gt;", "Hộp quà"])
	la("giá", re.findall(r'<div class="c-price">(.*?)</div>', h), ['<span class="c-tu">từ</span><b>320.000 đ</b>', "<b>1.600.000 đ</b>", "<b>450.000 đ</b>"])
	la("ảnh có tên bánh; hai ảnh đầu tải ngay; bánh chưa có ảnh thì không in thẻ ảnh", re.findall(r"<img( loading=\"lazy\")? src=\"(/files[^\"]*)\" alt=\"([^\"]*)\">", h),
		[("", "/files/a.jpg", "Classic Panettone"), (' loading="lazy"', "/files/h.jpg", "Hộp quà")])
	la("dòng Gồm chỉ ở thẻ không gộp có ruột", re.findall(r'<div class="ruot">(.*?)</div>', h), ["Gồm 2 x Bánh A"])
	dung("hạn đặt và lịch nhận", ">Nhận đặt tới hết 31/12 · còn 27 ngày<" in h and ">Panettone: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày · Bûche: đặt trước ít nhất 2 ngày<" in h)
	dung("ngày bán theo giờ tiệm", '<p class="ngay-ban" id="ngayBan">Thứ 6, 04/12</p>' in h)
	la("các mục có đường sạch, mục đang xem được đánh dấu", re.findall(r'<a class="mm-muc[^"]*" href="(/[a-z-]*)"( aria-current="page")?>', h.split('class="mm-ds"')[1].split("</nav>")[0]),
		[("/", ""), ("/dat-truoc", ""), ("/in-season", ' aria-current="page"'), ("/uu-dai", ""), ("/tuyen-dung", ""), ("/blog", "")])
	# v722 (anh Việt 05/12/2026): web không đưa số điện thoại; thanh Đang xem ghi đúng mục đang xem.
	dung("không có số điện thoại", "tel:" not in h and "0931" not in h)
	dung("thanh Đang xem ghi mục đang xem", '<span class="mm-dang-ten">Đặt bánh của mùa</span>' in h and "<span>Mục</span></button>" in h and 'id="mmTim"' in h)
	dung("không có chữ ẩn dành riêng cho máy", "display:none" not in h and "clip:rect" not in h and "visibility:hidden" not in h)
	nd = {"nhan": {"nhan_seasonal": "Mùa lễ", "mv_gia_tu": " ", "dat_banh_00b018c50": "Xem <b>"}, "lien_he": {"dien_thoai": "028 1234 567", "dien_thoai_so": "+84 28 1234 567"},
		"san_pham": {"GIA001": {"ten": "Panettone Cổ Điển", "mo_ta": "bỏ qua vì thẻ gộp"}, "GIA004": {"mo_ta": "1 x Bánh B"}}}
	h2 = s.html_mua(MUA, nd, BAY)
	dung("nhãn Marketing sửa thắng câu mặc định; nhãn chỉ có dấu cách thì dùng mặc định", h2.count(">Mùa lễ</i>") == 3 and '<span class="c-tu">từ</span>' in h2)
	dung("chữ Marketing gõ không thành thẻ HTML", "Xem &lt;b&gt;</div>" in h2 and "Xem <b>" not in h2.split("<script")[0])
	dung("tên, mô tả bánh Marketing ghi ở Nội dung bánh", ">Panettone Cổ Điển</div>" in h2 and "Gồm 1 x Bánh B" in h2 and "bỏ qua" not in h2.split("<script")[0])
	# v722: thẻ Liên hệ có số điện thoại thì bản in sẵn vẫn không in số ra web.
	dung("thẻ Liên hệ có số vẫn không in số ra phần khách thấy", "tel:" not in h2.split("<script")[0] and "028 1234 567" not in h2.split("<script")[0])


@ca("v714 dữ liệu mồi: đúng mùa vừa in, chỉ mang nhãn và chữ bánh có trên màn, không vỡ thẻ script")
def _moi():
	nd = {"nhan": {"nhan_seasonal": "Mùa </script><script>x", "nhan_khac_man": "không dùng ở màn này"}, "san_pham": {"GIA002": {"ten": "M"}, "KHAC": {"ten": "ngoài mùa"}},
		"lien_he": {"dien_thoai": "028 1234 567"}}
	h = s.html_mua(MUA, nd, BAY)
	m = re.search(r'<script type="application/json" id="vgb-in-san">(.*)</script>$', h)
	dung("thẻ mồi nằm cuối", bool(m))
	dung("trong thẻ script không còn dấu < > &", not re.search(r"[<>&]", m.group(1)))
	d = json.loads(m.group(1))
	la("mùa y nguyên", d["mua"], MUA)
	la("chỉ nhãn đã dùng", d["nhan"], {"nhan_seasonal": "Mùa </script><script>x"})
	la("chỉ chữ của bánh trong mùa", d["san_pham"], {"GIA002": {"ten": "M"}})
	la("liên hệ", d["lien_he"], {"dien_thoai": "028 1234 567"})
	js = (GOC / "vagabond/public/web_vue/kho/chu.js").read_text() + (GOC / "vagabond/public/web_vue/banh/app.js").read_text()
	dung("trang đọc đúng thẻ đó trước khi dựng, bỏ qua trong khung xem thử", "export const ID_MOI = '%s'" % s.ID_MOI in js
		and re.search(r"laXemThu\(window\) \? null : docMoi\(document\);\s*if \(moi\) \{ apMoi\(moi\); if \(moi\.mua && moi\.mua\.co\) S\.MUA = moi\.mua; "
			r"if \(moi\.ton\) kho\.apTonMoi\(moi\.ton, moi\.gio_ton\); \}\s*const vm = app\.mount\(goc\);", js) is not None)


@ca("v714 cùng chữ với trang: mọi khoá nhãn, câu mặc định, lớp CSS của bản in sẵn có trong mã trang")
def _khop_trang():
	py = (GOC / "vagabond/in_san_web.py").read_text()
	thu_muc = GOC / "vagabond/public/web_vue"
	js = "".join(p.read_text() for p in sorted(thu_muc.rglob("*.js")) if p.name != "anh.js")
	cap = re.findall(r'\bt\("([a-z0-9_]+)", "([^"]*)"', py) + [(k, m) for _d, k, m in s.MUC]
	dung("đủ nhiều nhãn để phép so có nghĩa", len(cap) >= 24)
	thieu = [(k, m) for k, m in cap if not re.search(r"t\('%s', ?'%s'" % (re.escape(k), re.escape(m)), js)]
	la("khoá và câu mặc định trùng trang", thieu, [])
	mau = (thu_muc / "banh/mau.js").read_text() + (thu_muc / "banh/menu-muc.js").read_text()
	lop = sorted(set(x for c in re.findall(r'class="([^"%]+)', s.html_mua(MUA, {}, BAY)) for x in c.split()))
	la("lớp CSS đều có trong khuôn của trang", [x for x in lop if not re.search(r"[\"' .]%s[\"' :]" % re.escape(x), mau)], [])
	la("id trùng khuôn", [x for x in ("ngayBan", "muaSo", "muaTen", "muaHan", "muaLuat", "muaLuoi") if 'id="%s"' % x not in mau], [])
	thuan = (thu_muc / "kho/thuan.js").read_text()
	dung("ngưỡng khoe số tồn trùng trang", "export const NGUONG_TON = %d;" % s.NGUONG_TON in thuan)
	dung("loại có lịch nhận trùng trang", "LOAI_MUA_CO_LUAT = ['panettone', 'buche']" in thuan and s.LOAI_MUA_CO_LUAT == ("panettone", "buche"))
	men = (thu_muc / "banh/menu-muc.js").read_text()
	la("đường các mục trùng bảng chọn mục (menu-muc.js DUONG_MUC)", [d for d, _k, _m in s.MUC if "'#%s'" % d not in men], [])
	# v728: trang riêng cuối nhóm Trải nghiệm trùng menu-muc.js MUC_NGOAI.
	la("trang riêng trùng bảng chọn mục", [d for d, k, m in s.MUC_NGOAI if "tab: '%s', khoa: '%s', ten: '%s', href: '%s', nhom: 'trai_nghiem'" % (d.strip("/"), k, m, d) not in men], [])
	la("nhóm Trải nghiệm trùng bảng chọn mục", [d for d in s.MUC_TRAI_NGHIEM if ("'%s'" % d.strip("/").replace("-", "_")) not in men.split("NHOM_TRAI_NGHIEM = ")[1].split(";")[0]], [])
	from vagabond import ten_mien
	la("link các mục là đường sạch của trang", [d for d, _k, _m in s.MUC if d != "/" and d.strip("/") not in ten_mien.DUONG_SPA], [])


def _seo_banh(duong, san, hong=False):
	gia = types.ModuleType("vagabond.noi_dung_web")
	gia.cong_khai = lambda: {"nhan": {}}
	cu = (web_vue.noi_dung_web, w.seo_trang_mua, s.trang)
	web_vue.noi_dung_web = gia
	w.seo_trang_mua = lambda: {"title": "T", "description": "M", "h1": "H1 của mùa"}

	def trang(d):
		if hong:
			raise RuntimeError("hỏng")
		return san if d == "/in-season" else ""
	s.trang = trang
	try:
		return web_vue.seo_banh("thevagabondpatisserie.com", duong)
	finally:
		web_vue.noi_dung_web, w.seo_trang_mua, s.trang = cu


@ca("v714 nối vào trang: chỉ /in-season; có bản in sẵn thì thay H1 ẩn; tắt hoặc hỏng thì như cũ")
def _noi():
	bat = _seo_banh("/in-season", "<main>SAN</main>")
	la("bật: #app mang bản in sẵn, không kèm H1 ẩn", (bat["h1_html"], bat["in_san"]), ("<main>SAN</main>", 1))
	la("tiêu đề, mô tả Google đọc không đổi", (bat["title"], bat["description"], bat["h1"]), ("T", "M", "H1 của mùa"))
	for ten, kq in (("tắt", _seo_banh("/in-season", "")), ("hỏng", _seo_banh("/in-season", "x", hong=True))):
		dung(ten + ": vẫn là H1 ẩn như v712", kq["in_san"] == 0 and kq["h1_html"].startswith("<h1 style=") and "H1 của mùa" in kq["h1_html"])
	for d in ("/", "/dat-truoc", "/in-season/classic-panettone", "/in-store"):
		dung(d + " không in sẵn", _seo_banh(d, "<main>SAN</main>")["in_san"] == 0)
	dung("không có site (thiếu frappe.db): công tắc coi như tắt, không ngã", s.dang_bat() is False and s.in_season() == "")
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_settings/vagabond_settings.json").read_text())
	f = {x["fieldname"]: x for x in dt["fields"]}["web_in_san"]
	la("công tắc ở Cài đặt, mặc định tắt", (f["fieldtype"], f["default"], f["label"]), ("Check", "0", "In sẵn nội dung trang bánh theo mùa"))
	i = dt["field_order"].index
	dung("nằm cạnh hai công tắc web khác", i("web_ten_mien_chinh") + 1 == i("web_in_san"))
	html = (GOC / "vagabond/www/web_moi/banh.html").read_text()
	dung("khuôn trang chỉ có một chỗ in, nằm trong #app", html.count('<div id="app">{{ seo.h1_html or "" }}</div>') == 1)
	src = (GOC / "vagabond/in_san_web.py").read_text()
	dung("dữ liệu lấy đúng hàm trang đang gọi", '"mua": mua_vu.hang_theo_mua' in src and '"nd": noi_dung_web.cong_khai' in src and '"ton": kiem_banh.co_the_ban_hom_nay' in src)
