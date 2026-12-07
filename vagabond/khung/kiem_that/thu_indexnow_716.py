"""v716 bench: trên Frappe thật, mục IndexNow có ở Cài đặt sau migrate và mặc định tắt; tệp khoá
/<khoá>.txt trả đúng khoá, tên khác thì 404, /robots.txt và /sitemap.xml vẫn mở; nhịp 10 phút và
ba loại chứng từ đã nối; site thử chỉ chạy thử, không gọi ra ngoài.

Ca không ghi gì xuống cơ sở dữ liệu: Cài đặt và chỗ ghi dòng "Lần gửi gần nhất" được thay bằng
bản của ca; khoá trong ca là khoá GIẢ.

Không đọc bản ghi thật (Codex #653, luật bench #592). Sơ đồ trang và hàm gửi đọc danh sách bánh
đưa lên Google (google_merchant.mon_dua_google), nguồn này đọc đợt bán, Mùa vụ, Item và thẻ Bánh
của site; robots.txt đọc ô robots.txt của Website Settings. `_NguonCa` thay chúng bằng hai bánh
và một robots.txt GIẢ của ca, chốt cuối ca rằng ba nguồn bánh thật (_dac_biet, _theo_mua,
banh_web.seo_theo_ma) không bị gọi lần nào, và chốt robots.txt trả đúng nội dung giả. Ca chạy thử giả lập ngữ cảnh
site thử (la_site_that trả False), không đòi chính site chạy bench phải là site thử."""
from unittest.mock import patch

import frappe

from vagabond import banh_web, blog, in_san_web, kiem_banh, mua_vu, noi_dung_web
from vagabond import google_merchant as gm
from vagabond import indexnow as n
from vagabond.khung.kiem_that.nen import ca, dung, la

KHOA = "khoa-kiem-716-0123456789abcdef"
ROBOTS_GIA = "User-agent: *\nDisallow: /app\n# robots-kiem-716"
BANH_GIA = [{"ma": "KT716-A", "the": "banh-kiem-716", "duong": "banh-kiem-716", "gia": 200000, "ten": "Bánh kiểm 716"},
	{"ma": "KT716-B", "the": "banh-kiem-716", "duong": "", "gia": 100000, "ten": "Bánh kiểm 716 Mini"}]


DUONG_CHI_TIET_GIA = ["/banh/banh-kiem-716-ct"]
BLOG_GIA = [("/blog", "2026-12-07"), ("/blog/bai-kiem-716", "2026-12-06")]


class _NguonCa(object):
	"""Danh sách bánh của ca thay cho nguồn thật; ghi lại mọi lần nguồn thật bị gọi."""

	def __init__(self):
		self.ngoai = []

	def _ghi(self, ten):
		def ham(*a, **k):
			self.ngoai.append(ten)
			return [] if ten != "banh_web.seo_theo_ma" else {}
		return ham

	def _gia_tri_don(self, doctype, ten, *a, **k):
		# Codex #653: robots.txt đọc ô robots.txt của Website Settings; ca trả nội dung GIẢ.
		if (doctype, ten) == ("Website Settings", "robots_txt"):
			return ROBOTS_GIA
		# Cài đặt khác (Frappe đọc khi dựng trang, công tắc tên miền) là cấu hình, không phải bản ghi
		# nghiệp vụ: cho đi qua, không ghi.
		return self._gia_tri_don_that(doctype, ten, *a, **k)

	def __enter__(self):
		self._gia_tri_don_that = frappe.db.get_single_value
		self.v = [patch.object(frappe.db, "get_single_value", self._gia_tri_don),
			patch.object(gm, "mon_dua_google", lambda lam_moi=False: [dict(x) for x in BANH_GIA]),
			patch.object(gm, "_dac_biet", self._ghi("google_merchant._dac_biet")),
			patch.object(gm, "_theo_mua", self._ghi("google_merchant._theo_mua")),
			patch.object(banh_web, "seo_theo_ma", self._ghi("banh_web.seo_theo_ma")),
			# Codex #668 P1 vòng 3: v728 thêm hai nguồn vào sơ đồ trang (trang chi tiết, Blog). Ca thay bằng
			# đường GIẢ, và chặn các nguồn nghiệp vụ thật phía sau chúng (tồn bánh, nội dung web, Mùa vụ, bài Blog).
			patch.object(in_san_web, "duong_chi_tiet_that", lambda: list(DUONG_CHI_TIET_GIA)),
			patch.object(blog, "duong_so_do", lambda: list(BLOG_GIA)),
			patch.object(kiem_banh, "co_the_ban_hom_nay", self._ghi("kiem_banh.co_the_ban_hom_nay")),
			patch.object(noi_dung_web, "cong_khai", self._ghi("noi_dung_web.cong_khai")),
			patch.object(mua_vu, "hang_theo_mua", self._ghi("mua_vu.hang_theo_mua")),
			patch.object(blog, "bai_cong_khai", self._ghi("blog.bai_cong_khai")),
			patch.object(blog, "chu_de_ds", self._ghi("blog.chu_de_ds"))]
		for v in self.v:
			v.start()
		return self

	def __exit__(self, loai, *a):
		for v in self.v:
			v.stop()
		if loai is None:
			la("không nguồn bánh thật nào bị đọc trong ca", self.ngoai, [])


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
		return r.status_code, (r.get_data(as_text=True) if hasattr(r, "get_data") else str(r.data, "utf-8"))
	finally:
		if co_cu:
			frappe.local.request = cu
		else:
			del frappe.local.request
		frappe.local.form_dict = form_cu
		frappe.local.flags.redirect_location = None


@ca("716 mục IndexNow có ở Cài đặt sau migrate, mặc định tắt; lịch 10 phút và ba loại chứng từ đã nối")
def _cai_dat():
	meta = frappe.get_meta("Vagabond Settings")
	la("các ô", [(f, meta.get_field(f).fieldtype) for f in ("indexnow_bat", "indexnow_khoa", "indexnow_tao_khoa", "indexnow_gui_het", "indexnow_lan_gui")],
		[("indexnow_bat", "Check"), ("indexnow_khoa", "Data"), ("indexnow_tao_khoa", "Button"), ("indexnow_gui_het", "Button"), ("indexnow_lan_gui", "Data")])
	la("mặc định tắt, dòng lần gửi chỉ đọc", (str(meta.get_field("indexnow_bat").default), meta.get_field("indexnow_lan_gui").read_only), ("0", 1))
	dung("nhịp 10 phút", "vagabond.indexnow.gui_hang_cho" in (frappe.get_hooks("scheduler_events").get("cron") or {}).get("*/10 * * * *", []))
	su_kien = frappe.get_hooks("doc_events")
	for dt, ham in (("Vagabond Mua Vu", "khi_doi_mua"), ("Vagabond CTKM", "khi_doi_uu_dai"), ("Vagabond Vi Tri Tuyen", "khi_doi_tuyen_dung")):
		dung("loại chứng từ %s có thật" % dt, bool(frappe.db.exists("DocType", dt)))
		dung("%s nối on_update" % dt, "vagabond.indexnow." + ham in (su_kien.get(dt) or {}).get("on_update", []))


@ca("716 tệp khoá /<khoá>.txt trả đúng khoá; tên khác, chưa có khoá thì 404; robots.txt và sitemap.xml vẫn mở")
def _tep_khoa():
	with _NguonCa(), patch.object(n, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}):
		ma, chu = _lay(KHOA + ".txt")
		la("đúng khoá", (ma, chu.strip()), (200, KHOA))
		la("tên khác khoá", _lay("khoa-khac-0123456789.txt")[0], 404)
		ma, chu = _lay("robots.txt")
		la("robots.txt dựng từ nội dung giả của ca, thêm dòng Sitemap", (ma, "# robots-kiem-716" in chu, "Sitemap:" in chu), (200, True, True))
		ma, chu = _lay("sitemap.xml")
		la("sitemap.xml vẫn mở, có trang bánh của ca", (ma, "/mon/banh-kiem-716</loc>" in chu, "/mon/KT716-B</loc>" in chu), (200, True, True))
		la("sơ đồ trang lấy trang chi tiết và Blog từ đường giả của ca", ("/banh/banh-kiem-716-ct</loc>" in chu, "/blog/bai-kiem-716</loc>" in chu), (True, True))
	with patch.object(n, "_cai_dat", lambda: {"bat": 0, "khoa": ""}):
		la("chưa có khoá", _lay(KHOA + ".txt")[0], 404)


@ca("716 site thử (giả lập): gửi toàn bộ sơ đồ trang chỉ chạy thử, không gọi ra ngoài, không có trang nội bộ")
def _chay_thu():
	ghi = []
	with _NguonCa(), patch.object(n, "la_site_that", lambda: False), patch.object(n, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}), \
			patch.object(n, "_ghi_lan_gui", ghi.append), patch("requests.post", side_effect=AssertionError("site thử gọi ra ngoài")):
		so_do = n.duong_so_do()
		dung("sơ đồ trang có các trang khách cố định và hai trang bánh của ca", all(d in so_do for d in (
			"/", "/dat-truoc", "/in-season", "/uu-dai", "/tuyen-dung", "/mon/banh-kiem-716", "/mon/KT716-B")))
		kq = n.gui(so_do + ["/app/vagabond-settings", "/login", "/bep"])
	la("chạy thử", (kq["that"], "chạy thử" in kq["ket_qua"], kq["so"]), (0, True, len(so_do)))
	la("không có trang nội bộ", [u for u in kq["urls"] if any(x in u for x in ("/app", "/login", "/bep", "/desk"))], [])
	dung("mọi URL thuộc tên miền của tiệm", all(u.startswith("https://thevagabondpatisserie.com") for u in kq["urls"]))
	dung("dòng Lần gửi gần nhất nói rõ chạy thử", len(ghi) == 1 and "chạy thử" in ghi[0])


@ca("716 hàng chờ trên Redis thật (Codex #653): lưu bánh xếp khoá bánh, nhịp gửi đọc ra link /mon của mọi size, bỏ đúng mục đã đọc; mục xếp trong lúc gửi còn lại")
def _hang_cho_that():
	ghi, khoa_cho = [], "vgb_indexnow_cho_kiem_716_" + frappe.generate_hash(length=6)
	kho = frappe.cache()
	with _NguonCa(), patch.object(n, "KHOA_HANG_CHO", khoa_cho), patch.object(gm, "KHOA_DEM", khoa_cho + "_gm"), \
			patch.object(n, "la_site_that", lambda: False), patch.object(n, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}), \
			patch.object(n, "_ghi_lan_gui", ghi.append), patch("requests.post", side_effect=AssertionError("site thử gọi ra ngoài")):
		try:
			kho.set_value(khoa_cho + "_gm", "bo-nho-cu")
			la("lưu bánh xếp hai mục", n.bao_doi("banh", "banh-kiem-716"), 2)
			dung("lưu bánh bỏ bộ nhớ danh sách bánh", kho.get_value(khoa_cho + "_gm") is None)
			doc_cu = kho.smembers

			def smembers_roi_co_nguoi_luu(k):
				ra = doc_cu(k)
				kho.sadd(k, "/tuyen-dung")
				return ra
			with patch.object(type(kho), "smembers", lambda self, k: smembers_roi_co_nguoi_luu(k)):
				kq = n.gui_hang_cho()
			# Codex #668 P2: v728 gửi kèm trang một bánh (/banh/...) khi hàng chờ có khoá bánh; đường đó là đường giả của ca.
			la("đọc ra link mới của mọi size, trang một bánh và /in-season", kq["urls"], ["https://thevagabondpatisserie.com/banh/banh-kiem-716-ct",
				"https://thevagabondpatisserie.com/in-season",
				"https://thevagabondpatisserie.com/mon/KT716-B", "https://thevagabondpatisserie.com/mon/banh-kiem-716"])
			la("chỉ còn mục xếp trong lúc gửi", sorted(x.decode() if isinstance(x, bytes) else x for x in kho.smembers(khoa_cho)), ["/tuyen-dung"])
		finally:
			kho.delete_value(khoa_cho)
			kho.delete_value(khoa_cho + "_gm")
