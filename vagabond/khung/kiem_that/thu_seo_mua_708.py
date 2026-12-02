"""v708 bench: trên Frappe thật, /robots.txt đi qua luật định tuyến về trang của
tiệm và có dòng Sitemap; trang /mon mở được bằng đường link Marketing đặt, link
theo mã của bánh đã có link riêng thì chuyển hẳn (301) sang link mới; Mùa vụ nhận
hai ô SEO và thẻ Bánh nhận ba ô SEO sau migrate.

Dữ liệu bánh trong ca là GIẢ: nguồn mon_dua_google được thay bằng danh sách của ca,
ca không ghi gì xuống cơ sở dữ liệu. Dựng request như thu_so_do_web_643 vì Frappe
chỉ áp luật định tuyến khi có request web."""
from unittest.mock import patch

import frappe

from vagabond import google_merchant as gm
from vagabond.khung.kiem_that.nen import ca, dung, la

DS = gm.gop_mon([gm.gan_the([
	{"ma": "BASS-KIEM-708-1", "ten": "Bánh Thử Buche 708", "anh": "/files/thu-708.jpg", "gia": 990000},
	{"ma": "BASS-KIEM-708-2", "ten": "Bánh Thử Hai 708", "anh": "/files/thu-708b.jpg", "gia": 320000}],
	{"BASS-KIEM-708-1": {"the": "the thu 708", "tieu_de": "Bánh Thử 708 trên Google", "mo_ta": "Mô tả thử 708 cho Google.", "duong": "banh-thu-708"}})])


def _lay(duong):
	from frappe.website.serve import get_response
	from werkzeug.test import EnvironBuilder
	from werkzeug.wrappers import Request

	co_cu, cu, form_cu = hasattr(frappe.local, "request"), getattr(frappe.local, "request", None), frappe.form_dict
	try:
		frappe.local.request = Request(EnvironBuilder(path="/" + duong, method="GET").get_environ())
		frappe.local.form_dict = frappe._dict()
		frappe.local.flags.redirect_location = None
		r = get_response(duong)
		return r.status_code, (r.get_data(as_text=True) if hasattr(r, "get_data") else str(r.data, "utf-8")), r.headers.get("Location") or ""
	finally:
		if co_cu:
			frappe.local.request = cu
		else:
			del frappe.local.request
		frappe.local.form_dict = form_cu
		frappe.local.flags.redirect_location = None


@ca("708 /robots.txt của tiệm có dòng Sitemap, vẫn chặn khu nội bộ")
def _robots():
	from frappe.website.path_resolver import resolve_path
	from werkzeug.test import EnvironBuilder
	from werkzeug.wrappers import Request

	co_cu, cu = hasattr(frappe.local, "request"), getattr(frappe.local, "request", None)
	try:
		frappe.local.request = Request(EnvironBuilder(path="/robots.txt", method="GET").get_environ())
		la("luật định tuyến", resolve_path("robots.txt"), "vgb-robots.txt")
	finally:
		if co_cu:
			frappe.local.request = cu
		else:
			del frappe.local.request
	ma, chu, _ = _lay("robots.txt")
	la("trả 200", ma, 200)
	dung("có đúng một dòng Sitemap về sơ đồ của tiệm", chu.lower().count("sitemap:") == 1 and "Sitemap: https://thevagabondpatisserie.com/sitemap.xml" in chu)
	dung("còn dòng User-agent", "User-agent" in chu)
	dung("không lộ mã mẫu", "{{" not in chu)


@ca("708 trang /mon: mở bằng đường link riêng, link theo mã chuyển 301 sang link mới, bánh chưa có link vẫn mở theo mã")
def _trang_mon():
	with patch.object(gm, "mon_dua_google", lambda lam_moi=False: DS):
		ma, chu, _ = _lay("mon/banh-thu-708")
		la("link riêng trả 200", ma, 200)
		dung("title và mô tả Google theo ô đã ghi", "<title>Bánh Thử 708 trên Google</title>" in chu and 'name="description" content="Mô tả thử 708 cho Google."' in chu)
		dung("canonical là link riêng", '<link rel="canonical" href="https://thevagabondpatisserie.com/mon/banh-thu-708">' in chu)
		dung("tên bánh trên trang sửa Bûche", "<h1>Bánh Thử Bûche 708</h1>" in chu)
		ma, _chu, den = _lay("mon/BASS-KIEM-708-1")
		la("link theo mã chuyển hẳn", ma, 301)
		dung("về đúng link riêng", den.endswith("/mon/banh-thu-708"))
		ma, chu, _ = _lay("mon/BASS-KIEM-708-2")
		la("bánh chưa có link riêng mở theo mã", ma, 200)
		dung("title mặc định là tên bánh kèm tên tiệm", "<title>Bánh Thử Hai 708 · The Vagabond Pâtisserie</title>" in chu)
		la("link không có thật trả 404", _lay("mon/khong-co-708")[0], 404)


@ca("708 Mùa vụ có hai ô SEO của trang /in-season sau migrate; trang đọc được tiêu đề theo mùa")
def _o_mua_vu():
	from vagabond import mua_vu as mv
	from vagabond import mua_vu_web as mw

	m = frappe.get_meta(mv.DT)
	dung("hai ô của Mùa vụ", m.has_field("seo_tieu_de") and m.has_field("seo_mo_ta"))
	dung("dòng Mùa vụ không có ô SEO", not frappe.get_meta("Vagabond Mua Vu Dong").has_field("mo_ta_google"))
	from vagabond import banh_web as bw

	dung("thẻ Bánh có ba ô SEO sau migrate", all(frappe.get_meta(bw.DT).has_field(k) for k in bw.O_SEO))
	# Codex #641 P1 (luật bench: ca không đọc bản ghi thật). Hai phép tách riêng:
	# (1) cột của ba ô SEO có thật trên bảng: truy vấn đúng các cột đó nhưng lọc về một khoá thử không tồn tại,
	#     nên không dòng thẻ Bánh thật nào được đọc ra;
	# (2) seo_theo_ma() chạy trên dòng GIẢ của ca, nguồn đọc bảng được thay trong lúc gọi.
	la("truy vấn ba ô SEO chạy được trên bảng thật, lọc về khoá thử nên không ra dòng nào",
		frappe.get_all(bw.DT, filters={"khoa": "khoa-thu-708-khong-co"}, fields=["khoa", "ma_hang"] + bw.O_SEO, limit_page_length=0), [])
	goi = []

	def _nguon_gia(dt, **kw):
		goi.append((dt, sorted(kw.get("fields") or []), kw.get("filters")))
		return [frappe._dict(khoa="banh-thu-708", ma_hang="BASS-KIEM-708-1\nBASS-KIEM-708-3", seo_tieu_de="Bánh Thử 708 trên Google",
			seo_mo_ta="Mô tả thử 708 cho Google.", duong_link="banh-thu-708")]

	with patch.object(bw.frappe, "get_all", _nguon_gia):
		seo = bw.seo_theo_ma()
	la("seo_theo_ma đọc đúng bảng thẻ Bánh, đúng năm cột, một lần", goi, [(bw.DT, sorted(["khoa", "ma_hang"] + bw.O_SEO), None)])
	la("mỗi mã hàng của thẻ nhận ba ô SEO của thẻ", seo, {
		"BASS-KIEM-708-1": {"the": "banh-thu-708", "tieu_de": "Bánh Thử 708 trên Google", "mo_ta": "Mô tả thử 708 cho Google.", "duong": "banh-thu-708"},
		"BASS-KIEM-708-3": {"the": "banh-thu-708", "tieu_de": "Bánh Thử 708 trên Google", "mo_ta": "Mô tả thử 708 cho Google.", "duong": "banh-thu-708"}})
	# Gọi bản không qua bộ nhớ đệm: ca không được để chữ thử lọt vào đệm của site.
	gia = frappe._dict(ten_mua="Mùa Thử 708", dong=[], seo_tieu_de="Tiêu đề thử 708", seo_mo_ta="")
	with patch.object(mv, "mua_cho_web", lambda: gia):
		s = mw.seo_mua_dang_chay()
	la("tiêu đề lấy ô đã ghi", s["title"], "Tiêu đề thử 708")
	dung("mô tả để trống thì tự ghép theo tên mùa", "Bánh Mùa Thử 708" in s["description"])
	with patch.object(mv, "mua_cho_web", lambda: None):
		la("không có mùa đang chạy: câu chung", mw.seo_mua_dang_chay()["title"], "Bánh theo mùa · The Vagabond Pâtisserie")
