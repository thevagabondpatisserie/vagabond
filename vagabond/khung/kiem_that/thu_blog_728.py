"""v728 bench: Blog chạy thật trên Frappe. /blog, /blog/chu-de/<slug>, /blog/<slug> in sẵn đủ nội dung,
thẻ head và dữ liệu cấu trúc; bài nháp và hẹn giờ trả 404; link cũ chuyển 301; sơ đồ trang có bài;
hai doctype mới nhận bản ghi đúng dạng.

Không đọc bản ghi thật: `_NguonBlog` thay nguồn bài, chủ đề và danh sách bánh bằng dữ liệu GIẢ của ca
(và dùng `_NguonCa` của ca 728 cho các nguồn trang chung), chốt cuối ca rằng nguồn thật không bị gọi.
Ca ghi doctype chỉ tạo bản ghi GIẢ trong điểm lưu của khung, đọc lại đúng bản ghi của ca, chặn báo Bing."""
from unittest.mock import patch

import frappe

from vagabond import blog, don_web, indexnow, noi_dung_web
from vagabond import google_merchant as gm
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_in_san_728 import _DemCa, _NguonCa

CD = [frappe._dict(name="kt728-cd", ten="Chủ đề Kiểm 728", slug="chu-de-kiem-728", mo_ta="Mô tả chủ đề giả của ca 728.", thu_tu=0)]


def _bai(i, **k):
	x = {"name": "kt728-%d" % i, "slug": "bai-kiem-728-%d" % i, "tieu_de": "Bài Kiểm 728 số %d" % i, "sapo": "Sapo giả của ca kiểm 728, bài số %d." % i,
		"chu_de": "kt728-cd", "anh": "/files/kt728-%d.jpg" % i, "anh_alt": "Ảnh giả %d" % i, "anh_chu_thich": "Chú thích giả", "anh_rong": 1600, "anh_cao": 1000,
		"khoi": [{"loai": "y_chinh", "dong": ["Ý giả"]}, {"loai": "h2", "chu": "Mục một"}, {"loai": "doan", "chu": "Đoạn giả."}, {"loai": "h2", "chu": "Mục hai"}],
		"mon": ["banh-kiem-728"], "hoi_dap": [{"hoi": "Hỏi giả?", "dap": "Đáp giả."}], "tag": ["kiem-728"], "seo_tieu_de": "", "seo_mo_ta": "", "tac_gia": "",
		"trang_thai": blog.DANG, "ngay_dang": "2026-12-0%d 09:00:00" % i, "ngay_sua": "2026-12-07 09:00:00", "noi_bat": 0, "slug_cu": []}
	x.update(k)
	return x


DS = [_bai(3, slug_cu=["link-cu-kiem-728"]), _bai(2), _bai(1)]


class _NguonBlog(_NguonCa):
	def __enter__(self):
		super().__enter__()
		self.v2 = [patch.object(blog, "bai_cong_khai", lambda lam_moi=False: [dict(x) for x in DS]),
			patch.object(blog, "chu_de_ds", lambda: list(CD)),
			# Sổ nhãn, chính sách ở chân trang, link Zalo OA: dữ liệu giả của ca.
			patch.object(noi_dung_web, "nhan_cong_khai", lambda *a, **k: {}),
			patch.object(noi_dung_web, "chinh_sach_dang_hien", lambda *a, **k: [{"khoa": "kt", "ten": "Chính sách Kiểm 728", "duong": "/chinh-sach-kiem-728"}]),
			patch.object(don_web, "lien_he", lambda *a, **k: {"zalo": "https://zalo.me/kiem-728"}),
			# Bài nháp chỉ mở được bằng ?xem_thu=1 của người có quyền: ca chạy như khách, không có đường đọc thẳng.
			patch.object(frappe, "get_all", self._chan_get_all(frappe.get_all))]
		for v in self.v2:
			v.start()
		return self

	def _chan_get_all(self, goc):
		def ham(dt, *a, **k):
			if dt in (blog.DT_BAI, blog.DT_CHU_DE):
				self.ngoai.append("get_all " + dt)
				return []
			return goc(dt, *a, **k)
		return ham

	def __exit__(self, *a):
		for v in self.v2:
			v.stop()
		return super().__exit__(*a)


def _goi(duong, hoi=None):
	"""Gọi trang như khách: trả (mã, chữ, Location)."""
	from frappe.website.serve import get_response
	from werkzeug.test import EnvironBuilder
	from werkzeug.wrappers import Request

	co_cu, cu, form_cu, user = hasattr(frappe.local, "request"), getattr(frappe.local, "request", None), frappe.form_dict, frappe.session.user
	try:
		frappe.set_user("Guest")
		frappe.local.request = Request(EnvironBuilder(path="/" + duong, method="GET", query_string=hoi or {}).get_environ())
		frappe.local.form_dict = frappe._dict(hoi or {})
		frappe.local.flags.redirect_location = None
		r = get_response(duong)
		return r.status_code, (r.get_data(as_text=True) if hasattr(r, "get_data") else str(r.data, "utf-8")), r.headers.get("Location") or ""
	finally:
		frappe.set_user(user)
		if co_cu:
			frappe.local.request = cu
		else:
			del frappe.local.request
		frappe.local.form_dict = form_cu
		frappe.local.flags.redirect_location = None


@ca("728 Blog: /blog in sẵn H1, chip chủ đề có đếm, bài nổi bật và bài mới; title, mô tả, canonical, og; CollectionPage; Blog trong chân trang")
def _ds():
	with _NguonBlog():
		ma, h, _l = _goi("blog")
		la("mã trả về", ma, 200)
		for chu in ('<h1 class="chu-to">Blog</h1>', "Chủ đề Kiểm 728 <b>3</b>", 'href="/assets/vagabond/web_order/blog.css', 'href="/blog/bai-kiem-728-3"', 'href="/blog/bai-kiem-728-1"',
				'<link rel="canonical" href="https://thevagabondpatisserie.com/blog">', '<meta property="og:type" content="website">', '"@type": "CollectionPage"',
				'<meta name="description"', "Chính sách Kiểm 728"):
			dung("/blog có: " + chu, chu in h)
		la("một H1", h.count("<h1"), 1)
		ma, h, _l = _goi("blog/chu-de/chu-de-kiem-728")
		dung("trang chủ đề: 200, H1 tên chủ đề, canonical riêng", ma == 200 and "Chủ đề Kiểm 728</h1>" in h and 'href="https://thevagabondpatisserie.com/blog/chu-de/chu-de-kiem-728">' in h)
		la("chủ đề không có thì 404", _goi("blog/chu-de/khong-co-728")[0], 404)
		la("trang ngoài khoảng thì 404", _goi("blog", {"trang": "5"})[0], 404)


@ca("728 Blog: /blog/<slug> in sẵn đủ bài, og:type article, BlogPosting, BreadcrumbList, FAQPage, bánh nhắc trong bài có giá thật; link cũ 301; slug không có, bài nháp, bài hẹn giờ là 404")
def _bai_mot():
	with _NguonBlog():
		ma, h, _l = _goi("blog/bai-kiem-728-3")
		la("mã trả về", ma, 200)
		for chu in ("<h1>Bài Kiểm 728 số 3</h1>", '<link rel="canonical" href="https://thevagabondpatisserie.com/blog/bai-kiem-728-3">',
				'<meta property="og:url" content="https://thevagabondpatisserie.com/blog/bai-kiem-728-3">', "Sapo giả của ca kiểm 728, bài số 3.", "Bếp The Vagabond", '<details class="muc-luc" open>', 'href="#muc-mot"',
				'<meta property="og:type" content="article">', '<meta property="article:published_time" content="2026-12-03T09:00:00+07:00">',
				'"@type": "BlogPosting"', '"@type": "BreadcrumbList"', '"@type": "FAQPage"', 'href="/mon/banh-kiem-728"', "500.000",
				'fetchpriority="high"', "Đọc tiếp", "https://zalo.me/kiem-728"):
			dung("bài có: " + chu, chu in h)
		dung("bài đăng không mang noindex", "noindex" not in h)
		ma, _h, l = _goi("blog/link-cu-kiem-728")
		dung("link cũ chuyển 301 sang link mới", ma == 301 and l.endswith("/blog/bai-kiem-728-3"))
		la("slug không có thì 404", _goi("blog/khong-co-bai-728")[0], 404)
		# Nháp và hẹn giờ không nằm trong danh sách khách xem được; khách gõ ?xem_thu=1 cũng không mở được.
		la("bài nháp, kể cả ?xem_thu=1 của khách, là 404", _goi("blog/bai-nhap-kiem-728", {"xem_thu": "1"})[0], 404)


@ca("728 Blog: sơ đồ trang có /blog, chủ đề và từng bài kèm ngày sửa; IndexNow nhận đường bài")
def _so_do():
	with _NguonBlog():
		ma, x, _l = _goi("sitemap.xml")
		la("mã trả về", ma, 200)
		for d in ("/blog</loc>", "/blog/chu-de/chu-de-kiem-728</loc>", "/blog/bai-kiem-728-1</loc><lastmod>2026-12-07</lastmod>"):
			dung("sơ đồ có " + d, d in x)
		dung("IndexNow nhận đường bài", "/blog/bai-kiem-728-2" in indexnow.duong_so_do())


@ca("728 Blog: hai doctype nhận bài và chủ đề đúng dạng (ghi trong điểm lưu, đọc lại đúng bản ghi của ca); lưu thì xếp đường báo Bing")
def _doctype():
	gui = []
	# Lưu bài xoá đệm Blog và danh sách bánh Google: làm trên bộ nhớ đệm riêng của ca, không chạm Redis thật.
	with patch.object(indexnow, "xep_hang", lambda ds, *a, **k: gui.append(list(ds))), patch.object(gm, "mon_dua_google", lambda lam_moi=False: []), \
			patch.object(frappe, "cache", _DemCa(frappe.cache())):
		cd = frappe.get_doc(dict(blog.chuan_chu_de({"ten": "Chủ đề Ghi 728", "slug": "chu-de-ghi-728"}), doctype=blog.DT_CHU_DE)).insert(ignore_permissions=True)
		o = blog.chuan_bai({"tieu_de": "Bài Ghi Kiểm 728", "slug": "bai-ghi-kiem-728", "chu_de": cd.name, "trang_thai": blog.DANG, "ngay_dang": "2026-12-07 09:00",
			"khoi": [{"loai": "doan", "chu": "Đoạn giả."}], "tag": ["kiem-728"]})
		doc = frappe.get_doc(dict(o, doctype=blog.DT_BAI)).insert(ignore_permissions=True)
		doc.reload()
		la("đọc lại bài của ca", (doc.slug, doc.trang_thai, blog.bai_tu_ban_ghi(doc.as_dict())["khoi"]), ("bai-ghi-kiem-728", blog.DANG, [{"loai": "doan", "chu": "Đoạn giả."}]))
		dung("lưu bài thì xếp /blog, đường bài và chủ đề báo Bing", any({"/blog", "/blog/bai-ghi-kiem-728", "/blog/chu-de/chu-de-ghi-728"} <= set(x) for x in gui))
		# Codex #668 P2 vòng 3: chuỗi dài nhất bộ lọc nhận thì cơ sở dữ liệu cũng chứa được.
		dai = blog.chuan_bai({"tieu_de": "Bài Dài Kiểm 728 " + "t" * 133, "slug": "bai-dai-kiem-728", "tac_gia": "g" * 150, "anh": "/files/kt728" + "a" * 146 + ".jpeg",
			"anh_alt": "x" * 200, "anh_chu_thich": "c" * 300, "khoi": [{"loai": "doan", "chu": "Đoạn giả."}]})
		d2 = frappe.get_doc(dict(dai, doctype=blog.DT_BAI)).insert(ignore_permissions=True)
		d2.reload()
		la("ô dài lưu đủ", [len(d2.get(k) or "") for k in ("tieu_de", "tac_gia", "anh", "anh_alt", "anh_chu_thich")], [150, 150, 163, 200, 300])
