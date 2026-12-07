# -*- coding: utf-8 -*-
"""v728 (anh Việt 07/12/2026): Blog chuẩn SEO, Marketing tự viết và đăng trong Biên tập web.

Ca chốt phần thuần của vagabond/blog.py:
  - slug tự sinh không dấu, sửa được, trùng thì báo; đổi slug của bài đã đăng thì giữ slug cũ để chuyển 301;
  - thân bài chỉ nhận KHỐI, máy chủ dựng HTML và thoát mọi chữ; không nhận HTML thô, link javascript:;
  - mục lục từ H2, phút đọc tự tính, nháp và hẹn giờ chưa tới giờ khách không thấy;
  - JSON-LD BlogPosting, BreadcrumbList, FAQPage; trang danh sách CollectionPage có ItemList, canonical,
    rel next/prev; sơ đồ trang có ngày sửa riêng của từng bài.
Dữ liệu trong ca là dữ liệu GIẢ."""
import datetime
import json
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import blog as b  # noqa: E402
from vagabond import noi_dung_web, so_do_web  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
BAY = datetime.datetime(2026, 12, 7, 10, 0)
CD = [{"name": "cd1", "ten": "Bánh Giáng sinh", "slug": "banh-giang-sinh", "mo_ta": "", "thu_tu": 0},
	{"name": "cd2", "ten": "Nguyên liệu", "slug": "nguyen-lieu", "mo_ta": "Bơ, bột, vani.", "thu_tu": 1},
	{"name": "cd3", "ten": "Chủ đề trống", "slug": "chu-de-trong", "mo_ta": "", "thu_tu": 2}]


def _bai(i, cd="cd1", **k):
	x = {"name": "b%d" % i, "slug": "bai-thu-%d" % i, "tieu_de": "Bài thử số %d" % i, "sapo": "Sapo thử %d." % i, "chu_de": cd,
		"anh": "/files/thu-%d.jpg" % i, "anh_alt": "Ảnh thử %d" % i, "anh_chu_thich": "", "anh_rong": 1600, "anh_cao": 1000, "khoi": [{"loai": "doan", "chu": "Chữ thử."}],
		"mon": [], "hoi_dap": [], "tag": [], "trang_thai": b.DANG, "ngay_dang": "2026-12-0%d 09:00:00" % (1 + i % 6), "ngay_sua": "2026-12-07 09:00:00", "noi_bat": 0, "tac_gia": ""}
	x.update(k)
	return x


@ca("v728 Blog: slug tự sinh không dấu, cắt ở ranh giới từ; slug hợp lệ; trùng slug, slug cũ của bài khác thì báo")
def _slug():
	la("tiêu đề có dấu", b.slug_tu("Bûche de Noël là gì? Đặt ở đâu"), "buche-de-noel-la-gi-dat-o-dau")
	la("chữ đ", b.slug_tu("Đặt bánh Giáng sinh"), "dat-banh-giang-sinh")
	dai = b.slug_tu("Một tiêu đề rất dài " * 10)
	dung("cắt ở ranh giới từ, tối đa 80", len(dai) <= 80 and not dai.endswith("-") and dai.endswith("dai"))
	for v, ok in (("buche-de-noel", True), ("Buche", False), ("a", False), ("co--hai", False), ("chu-de", False), ("trang", False), ("-dau", False), ("co dau cach", False)):
		la("slug hợp lệ: " + v, b.slug_hop_le(v), ok)
	nem("trùng slug bài khác", lambda: b.chuan_bai({"tieu_de": "Bài thử", "slug": "bai-thu"}, {"bai-thu"}), ValueError)
	la("để trống slug thì sinh từ tiêu đề", b.chuan_bai({"tieu_de": "Vani Tahiti"})["slug"], "vani-tahiti")
	nem("slug có chữ hoa và dấu cách", lambda: b.chuan_bai({"tieu_de": "X y z", "slug": "Co Dau"}), ValueError)


@ca("v728 Blog: đổi slug bài đã đăng thì slug cũ vào danh sách chuyển 301; bài nháp đổi slug thì không; slug quay lại thì bỏ khỏi danh sách")
def _slug_cu():
	cu = {"slug": "cu", "trang_thai": b.DANG, "slug_cu": []}
	la("đã đăng đổi slug", json.loads(b.chuan_bai({"tieu_de": "Mới", "slug": "moi-ne"}, (), cu)["slug_cu"]), ["cu"])
	la("nháp đổi slug", json.loads(b.chuan_bai({"tieu_de": "Mới", "slug": "moi-ne"}, (), dict(cu, trang_thai=b.NHAP))["slug_cu"]), [])
	# Codex #668 P2: đăng, chuyển về nháp, đổi link rồi đăng lại: link đã chia sẻ vẫn chuyển 301.
	b1 = b.chuan_bai({"tieu_de": "Bài", "slug": "link-dau", "trang_thai": b.DANG, "ngay_dang": "2026-12-01 09:00", "khoi": [{"loai": "doan", "chu": "x"}]})
	la("đăng thì ghi dấu đã từng đăng", b1["da_tung_dang"], 1)
	b2 = b.chuan_bai({"tieu_de": "Bài", "slug": "link-dau"}, (), dict(b1, slug_cu=[], trang_thai=b.DANG))
	la("chuyển về nháp vẫn giữ dấu", (b2["trang_thai"], b2["da_tung_dang"]), (b.NHAP, 1))
	b3 = b.chuan_bai({"tieu_de": "Bài", "slug": "link-moi"}, (), dict(b2, slug_cu=[]))
	la("nháp từng đăng đổi link: link cũ vào danh sách chuyển", json.loads(b3["slug_cu"]), ["link-dau"])
	la("bài chưa đăng lần nào", b.chuan_bai({"tieu_de": "Bài"})["da_tung_dang"], 0)
	la("quay về slug cũ", json.loads(b.chuan_bai({"tieu_de": "Mới", "slug": "cu-a"}, (), {"slug": "moi-ne", "trang_thai": b.DANG, "slug_cu": ["cu-a"]})["slug_cu"]), ["moi-ne"])


@ca("v728 Blog: thân bài theo khối; chỉ nhận đúng loại và đúng ô; khối rỗng bỏ; ảnh phải tải lên và có alt; HTML thô bị thoát; link javascript: không thành link")
def _khoi():
	k = b.chuan_khoi([{"loai": "doan", "chu": "  Hai   chữ  ", "la": "bo-di"}, {"loai": "h2", "chu": ""}, {"loai": "ds", "dong": "a\n\n b ", "kieu": "so"},
		{"loai": "anh", "url": ""}, {"loai": "trich", "chu": "Câu", "nguon": "Ai"}, {"loai": "y_chinh", "dong": ["Ý 1", " "]}])
	la("lọc khối", k, [{"loai": "doan", "chu": "Hai chữ"}, {"loai": "ds", "dong": ["a", "b"], "kieu": "so"}, {"loai": "trich", "chu": "Câu", "nguon": "Ai"}, {"loai": "y_chinh", "dong": ["Ý 1"]}])
	nem("loại lạ", lambda: b.chuan_khoi([{"loai": "html", "chu": "<b>x</b>"}]), ValueError)
	nem("ảnh ngoài", lambda: b.chuan_khoi([{"loai": "anh", "url": "https://x.com/a.jpg", "alt": "a"}]), ValueError)
	nem("ảnh không alt", lambda: b.chuan_khoi([{"loai": "anh", "url": "/files/a.jpg", "alt": ""}]), ValueError)
	nem("ảnh svg", lambda: b.chuan_khoi([{"loai": "anh", "url": "/files/a.svg", "alt": "a"}]), ValueError)
	nem("không phải danh sách", lambda: b.chuan_khoi({"loai": "doan"}), ValueError)
	h = b.dong_chu('<script>alert(1)</script> **đậm** [trong](/mon/a) [ngoài](https://vi.wikipedia.org/wiki/Panettone) [xấu](javascript:alert(1)) [hai](//x.com)')
	dung("HTML thô bị thoát", "<script>" not in h and "&lt;script&gt;" in h)
	dung("chữ đậm", "<strong>đậm</strong>" in h)
	dung("link trong web", '<a href="/mon/a">trong</a>' in h)
	dung("link ngoài mở tab mới", 'href="https://vi.wikipedia.org/wiki/Panettone" target="_blank" rel="noopener"' in h)
	dung("javascript: và // không thành link", "javascript" not in re.findall(r'href="([^"]*)"', h).__str__() and 'href="//' not in h)
	nem("hỏi đáp thiếu trả lời", lambda: b.chuan_hoi_dap([{"hoi": "Hỏi?", "dap": ""}]), ValueError)
	la("tag bỏ # và trùng", b.chuan_tag("#panettone, Panettone, giang-sinh"), ["panettone", "giang-sinh"])


@ca("v728 Blog: mục lục từ H2 (H3 không vào), id trùng thì đánh số, trùng với id trong thân bài; phút đọc 200 chữ một phút, ít nhất 1")
def _muc_luc():
	khoi = [{"loai": "h2", "chu": "Men **tự nhiên**"}, {"loai": "h3", "chu": "Nhỏ"}, {"loai": "h2", "chu": "Men tự nhiên"}, {"loai": "doan", "chu": "x"}]
	ml = b.muc_luc(khoi)
	la("mục lục", ml, [("men-tu-nhien", "Men tự nhiên"), ("men-tu-nhien-2", "Men tự nhiên")])
	h = b.html_than(khoi, b._chu({}))
	dung("id trong thân khớp mục lục", 'id="men-tu-nhien"' in h and 'id="men-tu-nhien-2"' in h and "<h3" in h)
	la("ít chữ vẫn 1 phút", b.phut_doc({"tieu_de": "a", "khoi": []}), 1)
	la("401 chữ là 3 phút", b.phut_doc({"tieu_de": "", "khoi": [{"loai": "doan", "chu": "chữ " * 401}]}), 3)


@ca("v728 Blog: nháp và hẹn giờ chưa tới giờ khách không thấy; hẹn giờ tới giờ thì hiện; bài nổi bật đứng đầu, còn lại mới nhất trước")
def _trang_thai():
	la("nháp", b.trang_thai({"trang_thai": b.NHAP, "ngay_dang": "2026-01-01"}, BAY), b.TT_NHAP)
	la("hẹn giờ", b.trang_thai({"trang_thai": b.DANG, "ngay_dang": "2026-12-07 10:01:00"}, BAY), b.TT_HEN_GIO)
	la("tới giờ", b.trang_thai({"trang_thai": b.DANG, "ngay_dang": "2026-12-07 10:00:00"}, BAY), b.TT_DA_DANG)
	dung("khách không thấy hẹn giờ", not b.khach_xem_duoc({"trang_thai": b.DANG, "ngay_dang": "2026-12-08"}, BAY))
	nem("đăng mà không có ngày", lambda: b.chuan_bai({"tieu_de": "Bài", "trang_thai": b.DANG, "khoi": [{"loai": "doan", "chu": "x"}]}), ValueError)
	nem("đăng bài rỗng", lambda: b.chuan_bai({"tieu_de": "Bài", "trang_thai": b.DANG, "ngay_dang": "2026-12-07 09:00"}), ValueError)
	nem("ảnh đại diện thiếu alt", lambda: b.chuan_bai({"tieu_de": "Bài", "anh": "/files/a.jpg"}), ValueError)


@ca("v728 Blog: JSON-LD bài: BlogPosting đủ headline, image, datePublished, dateModified, author, publisher có logo; BreadcrumbList 4 bậc; FAQPage khi có hỏi đáp; chữ </script> không đóng thẻ sớm")
def _json_ld():
	x = _bai(1, hoi_dap=[{"hoi": "Hỏi?", "dap": "Đáp **đậm**."}], tag=["panettone"], tieu_de="Bài </script><b>")
	ld = b.json_ld_bai(x, CD[0])
	la("ba khối", [k["@type"] for k in ld], ["BlogPosting", "BreadcrumbList", "FAQPage"])
	bp = ld[0]
	for o in ("headline", "image", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage"):
		dung("BlogPosting có " + o, bp.get(o))
	la("ngày đăng giờ VN", bp["datePublished"], "2026-12-02T09:00:00+07:00")
	la("tác giả mặc định là tiệm", bp["author"], {"@type": "Organization", "name": b.TAC_GIA_MAC_DINH})
	la("tác giả là người", b.json_ld_bai(_bai(2, tac_gia="Bếp trưởng Thử"))[0]["author"]["@type"], "Person")
	dung("logo tuyệt đối", bp["publisher"]["logo"]["url"].startswith("https://"))
	la("ảnh tuyệt đối", bp["image"], ["https://thevagabondpatisserie.com/files/thu-1.jpg"])
	la("đường dẫn", [i["name"] for i in ld[1]["itemListElement"]], ["Trang chủ", "Blog", "Bánh Giáng sinh", "Bài </script><b>"])
	la("FAQ chữ trơn", ld[2]["mainEntity"][0]["acceptedAnswer"]["text"], "Đáp đậm.")
	dung("không đóng thẻ script", "</script>" not in b.ld_script(ld))
	la("không hỏi đáp thì không FAQPage", len(b.json_ld_bai(_bai(3))), 2)


@ca("v728 Blog: trang /blog: H1 BLOG, chip chủ đề có đếm (chủ đề chưa có bài không hiện), bài nổi bật đứng riêng, 9 bài một trang, nút Xem thêm và rel next/prev, CollectionPage có ItemList, canonical")
def _trang_ds():
	ds = b.xep_bai([_bai(i, "cd1" if i % 2 else "cd2") for i in range(1, 13)] + [_bai(20, noi_bat=1, ngay_dang="2026-11-01 08:00:00")])
	t1 = b.trang_ds(ds, CD, None, 1, {})
	h = t1["html"]
	dung("bài đánh dấu nổi bật đứng riêng ở đầu dù cũ hơn", re.search(r'<a class="noi-bat" href="/blog/bai-thu-20">', h) and h.index('class="noi-bat"') < h.index('class="the"'))
	la("một H1", len(re.findall(r"<h1", h)), 1)
	dung("H1 Blog chữ Latin dùng Vagabond Sans (chu-to)", '<h1 class="chu-to">Blog</h1>' in h)
	dung("chip có đếm", ">Tất cả <b>13</b>" in h and ">Bánh Giáng sinh <b>" in h and 'href="/blog/chu-de/nguyen-lieu"' in h)
	dung("chủ đề chưa có bài không hiện", "chu-de-trong" not in h)
	dung("lọc bằng đường riêng, không dùng #", 'href="#' not in h)
	la("nổi bật và 9 bài", (h.count('class="noi-bat"'), h.count('class="the"')), (1, 9))
	la("canonical và next", (t1["canonical"], t1["next"], t1["prev"]), ("https://thevagabondpatisserie.com/blog", "https://thevagabondpatisserie.com/blog?trang=2", ""))
	dung("nút Xem thêm", 'href="/blog?trang=2" rel="next"' in h)
	ld = json.loads(t1["ld"])
	la("CollectionPage và ItemList 10 bài", (ld[0]["@type"], len(ld[0]["mainEntity"]["itemListElement"])), ("CollectionPage", 10))
	t2 = b.trang_ds(ds, CD, None, 2, {})
	la("trang 2", (t2["canonical"][-8:], t2["prev"][-5:], t2["next"], t2["html"].count('class="the"')), ("?trang=2", "/blog", "", 3))
	dung("trang ngoài khoảng là 404", b.trang_ds(ds, CD, None, 3, {}) is None)
	tc = b.trang_ds(ds, CD, CD[1], 1, {})
	dung("trang chủ đề: H1 là tên chủ đề, mô tả chủ đề, không có bài nổi bật", "<h1 class=\"chu-to chu-viet\">Nguyên liệu</h1>" in tc["html"] and "Bơ, bột, vani." in tc["html"] and "noi-bat" not in tc["html"])
	la("canonical trang chủ đề", tc["canonical"], "https://thevagabondpatisserie.com/blog/chu-de/nguyen-lieu")
	dung("title vừa 65 ký tự", len(tc["title"]) <= 65 and len(t1["title"]) <= 65)
	dung("mô tả vừa 155 ký tự", 70 <= len(t1["description"]) <= 155)
	dung("ảnh đầu tải ngay, còn lại lazy, đủ width height", 'fetchpriority="high"' in h and h.count('loading="lazy"') == 9 and h.count('width="1600" height="1000"') == 10)
	dung("blog rỗng vẫn có trang", 'class="rong"' in b.trang_ds([], CD, None, 1, {})["html"])


@ca("v728 Blog: trang một bài: đường dẫn, nhãn chủ đề, H1, sapo, tác giả mặc định, ngày, phút đọc, ảnh đầu tải ngay có chú thích, Ý chính, mục lục, bánh nhắc tới /mon có giá thật, FAQ mở đóng, #tag, Chia sẻ Zalo, Chép liên kết, khung cuối có Zalo OA không số điện thoại, Đọc tiếp")
def _trang_bai():
	x = _bai(1, anh_chu_thich="Chú thích <thử>", tag=["panettone"], hoi_dap=[{"hoi": "Hỏi?", "dap": "Đáp."}], khoi=[
		{"loai": "y_chinh", "dong": ["Ý A", "Ý B"]}, {"loai": "h2", "chu": "Phần một"}, {"loai": "doan", "chu": "x"}, {"loai": "h2", "chu": "Phần hai"},
		{"loai": "anh", "url": "/files/giua.jpg", "alt": "Ảnh giữa", "chu_thich": "Ct", "rong": 1600, "cao": 1067}])
	mon = [{"ten": "Classic Panettone", "duong": "/mon/classic-panettone", "anh": "/files/p.jpg", "gia": "780.000 ₫"}]
	t = b.trang_bai(x, CD[0], mon, [_bai(2), _bai(3), _bai(4)], {c["name"]: c for c in CD}, {}, "https://zalo.me/kiem-thu")
	h = t["html"]
	la("một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", h), ["Bài thử số 1"])
	la("tiêu đề không nhảy cấp", [int(c) for c in re.findall(r"<h([1-6])", h)][:4], [1, 2, 2, 2])
	for chu in ('href="/blog/chu-de/banh-giang-sinh"', "Sapo thử 1.", b.TAC_GIA_MAC_DINH, '<time datetime="2026-12-02T09:00:00+07:00">02/12/2026</time>', "1 phút đọc",
			"Chú thích &lt;thử&gt;", '<section class="y-chinh"><h2>Ý chính</h2>', '<a href="#phan-mot">Phần một</a>', 'href="/mon/classic-panettone"', "780.000 ₫", "<details open><summary>Hỏi?</summary>", '<a href="#hoi-dap">Câu hỏi thường gặp</a>', '<section class="hoi-dap" id="hoi-dap">',
			"#panettone", "https://zalo.me/share?url=https%3A%2F%2Fthevagabondpatisserie.com%2Fblog%2Fbai-thu-1", "data-chep=", "https://zalo.me/kiem-thu", 'class="lien-quan"', '<header class="dau">', '<a class="chip" href="/blog">Blog</a>', '<div class="tron" aria-hidden="true">V</div>'):
		dung("bài có: " + chu, chu in h)
	dung("ảnh đầu tải ngay, ảnh giữa lazy", re.search(r'<figure class="anh-lon"><img [^>]*fetchpriority="high"', h) and 'src="/files/giua.jpg" alt="Ảnh giữa" width="1600" height="1067" loading="lazy"' in h)
	dung("không có số điện thoại", not re.search(r"(?:\+84|0)\d{9}", h))
	la("title và canonical", (t["title"], t["canonical"]), ("Bài thử số 1 · The Vagabond Pâtisserie", "https://thevagabondpatisserie.com/blog/bai-thu-1"))
	la("đọc tiếp: cùng chủ đề trước", [y["name"] for y in b.doc_tiep([_bai(5, "cd2"), _bai(6), _bai(1), _bai(7), _bai(8, "cd2")], x)], ["b6", "b7", "b5"])


@ca("v735 bản vẽ Blog: thẻ Bánh nhắc trong bài đứng trước tiêu đề mục cuối (bài có từ hai H2), không thì cuối thân bài; chữ có dấu không dùng Vagabond Sans; vòng tác giả lấy chữ đầu bỏ dấu")
def _ban_ve():
	banh = '<a class="banh-bai">B</a>'
	k = [{"loai": "h2", "chu": "Một"}, {"loai": "doan", "chu": "a"}, {"loai": "h2", "chu": "Hai"}, {"loai": "doan", "chu": "b"}, {"loai": "h2", "chu": "Ba"}]
	h = b.html_than(k, b._chu({}), banh)
	dung("trước H2 cuối", h.index(banh) < h.index(">Ba</h2>") and h.index(banh) > h.index(">Hai</h2>"))
	h = b.html_than(k[:2], b._chu({}), banh)
	dung("một H2 thì cuối thân bài", h.endswith(banh))
	la("không có bánh thì không chèn gì", b.html_than(k, b._chu({})).count("banh-bai"), 0)
	la("chữ Latin", [b.la_chu_latin(x) for x in ("Blog", "The Vagabond", "Bánh", "")], [True, True, False, False])
	la("chữ đầu tác giả", [b.chu_dau(x) for x in ("Đầu bếp Thử", "ánh", "")], ["D", "A", "V"])


@ca("Codex #668 P2 vòng 3: mọi ô Data của hai doctype Blog chứa được chuỗi dài nhất mà bộ lọc máy chủ nhận (Data không khai length chỉ chứa 140)")
def _suc_chua():
	import json as js
	TRAN_O = {"Vagabond Bai Blog": {"tieu_de": b.TRAN["tieu_de"], "tac_gia": b.TRAN["tieu_de"], "anh_alt": b.TRAN["alt"], "anh_chu_thich": b.TRAN["chu_thich"],
			"seo_tieu_de": b.TRAN["seo_td"], "slug": 80, "anh": len("/files/") + 151 + len(".jpeg")},
		"Vagabond Chu De Blog": {"ten": 60, "slug": 80}}
	for tep, dt in (("vagabond_bai_blog", "Vagabond Bai Blog"), ("vagabond_chu_de_blog", "Vagabond Chu De Blog")):
		d = js.loads((GOC / "vagabond/vagabond/doctype" / tep / (tep + ".json")).read_text(encoding="utf-8"))
		data = {x["fieldname"]: x.get("length") or 140 for x in d["fields"] if x["fieldtype"] == "Data"}
		la(dt + ": ô Data nào cũng có giới hạn đầu vào", sorted(set(data) - set(TRAN_O[dt])), [])
		la(dt + ": sức chứa đủ cho đầu vào dài nhất", {k: (TRAN_O[dt][k], v) for k, v in data.items() if TRAN_O[dt][k] > v}, {})
	dai = b.chuan_bai({"tieu_de": "t" * 150, "tac_gia": "g" * 150, "anh": "/files/" + "a" * 151 + ".jpeg", "anh_alt": "x" * 200, "anh_chu_thich": "c" * 300})
	la("chuỗi dài nhất qua bộ lọc", [len(dai[k]) for k in ("tieu_de", "tac_gia", "anh", "anh_alt", "anh_chu_thich")], [150, 150, 163, 200, 300])
	nem("mô tả ảnh đại diện quá 200 ký tự", lambda: b.chuan_bai({"tieu_de": "Bài", "anh": "/files/a.jpg", "anh_alt": "x" * 201}), ValueError)


@ca("v728 Blog: sơ đồ trang ghi ngày sửa riêng của bài; /blog, chủ đề, bài đúng ưu tiên; đường lạ bỏ qua")
def _so_do():
	tr = so_do_web.trang_blog([("/blog", "2026-12-07"), ("/blog/chu-de/nguyen-lieu", "2026-12-05"), ("/blog/bai-a", "2026-12-01"), ("/khac", "2026-12-01")])
	la("ba trang", [x[0] for x in tr], ["/blog", "/blog/chu-de/nguyen-lieu", "/blog/bai-a"])
	x = so_do_web.xml_so_do("2026-12-07", trang=(("/", "1.0"),) + tr)
	dung("ngày sửa của bài", "<loc>https://thevagabondpatisserie.com/blog/bai-a</loc><lastmod>2026-12-01</lastmod>" in x)
	dung("trang thường vẫn ngày hôm nay", "<loc>https://thevagabondpatisserie.com/</loc><lastmod>2026-12-07</lastmod>" in x)


@ca("v728 Blog: mọi nhãn trên hai trang nằm trong sổ nhãn Trang và chữ (nhóm Trang Blog), Marketing sửa được; đường, tuyến, nhịp hẹn giờ và lọc rác đã đăng ký")
def _ket_noi():
	thieu = [k for k in b.CHU_MAC_DINH if k not in noi_dung_web.NHAN]
	la("nhãn Blog trong sổ nhãn", thieu, [])
	la("nhóm Trang Blog", {noi_dung_web.NHAN[k]["nhom"] for k in b.CHU_MAC_DINH}, {"blog"})
	nguon = "\n".join((GOC / "vagabond/blog.py").read_text(encoding="utf-8").split("\n"))
	dung("dùng nhãn nào cũng có trong CHU_MAC_DINH", set(re.findall(r't\("(blog_[a-z_]+)"', nguon)) <= set(b.CHU_MAC_DINH))
	hooks = (GOC / "vagabond/hooks.py").read_text(encoding="utf-8")
	for d in ('"/blog"', '"/blog/chu-de/<vgb_chu_de>"', '"/blog/<vgb_slug>"', "vagabond.blog.bao_bai_toi_gio"):
		dung("hooks có " + d, d in hooks)
	dung("luật chủ đề đứng trước luật một bài", hooks.index('"/blog/chu-de/<vgb_chu_de>"') < hooks.index('"/blog/<vgb_slug>"'))
	bt = (GOC / "vagabond/www/bien-tap-web.html").read_text(encoding="utf-8")
	dung("Biên tập web tải thẻ Blog trước khung", bt.index("bien-tap-blog.js") < bt.index("bien-tap-moi.js"))
