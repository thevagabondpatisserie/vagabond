"""v715 bench: trên Frappe thật, mục IndexNow có ở Cài đặt sau migrate và mặc định tắt; tệp khoá
/<khoá>.txt trả đúng khoá, tên khác thì 404, /robots.txt và /sitemap.xml vẫn mở; nhịp 10 phút và
ba loại chứng từ đã nối; site thử chỉ chạy thử, không gọi ra ngoài.

Ca không ghi gì xuống cơ sở dữ liệu: Cài đặt và chỗ ghi dòng "Lần gửi gần nhất" được thay bằng
bản của ca; khoá trong ca là khoá GIẢ."""
from unittest.mock import patch

import frappe

from vagabond import indexnow as n
from vagabond.khung.kiem_that.nen import ca, dung, la

KHOA = "khoa-kiem-715-0123456789abcdef"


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


@ca("715 mục IndexNow có ở Cài đặt sau migrate, mặc định tắt; lịch 10 phút và ba loại chứng từ đã nối")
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


@ca("715 tệp khoá /<khoá>.txt trả đúng khoá; tên khác, chưa có khoá thì 404; robots.txt và sitemap.xml vẫn mở")
def _tep_khoa():
	with patch.object(n, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}):
		ma, chu = _lay(KHOA + ".txt")
		la("đúng khoá", (ma, chu.strip()), (200, KHOA))
		la("tên khác khoá", _lay("khoa-khac-0123456789.txt")[0], 404)
		la("robots.txt vẫn là của tiệm", (_lay("robots.txt")[0], "Sitemap:" in _lay("robots.txt")[1]), (200, True))
		la("sitemap.xml vẫn mở", _lay("sitemap.xml")[0], 200)
	with patch.object(n, "_cai_dat", lambda: {"bat": 0, "khoa": ""}):
		la("chưa có khoá", _lay(KHOA + ".txt")[0], 404)


@ca("715 site thử: gửi toàn bộ sơ đồ trang chỉ chạy thử, không gọi ra ngoài, không có trang nội bộ")
def _chay_thu():
	ghi = []
	dung("bench không phải site thật", n.la_site_that() is False)
	so_do = n.duong_so_do()
	dung("sơ đồ trang có các trang khách cố định", all(d in so_do for d in ("/", "/dat-truoc", "/in-season", "/uu-dai", "/tuyen-dung")))
	with patch.object(n, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}), patch.object(n, "_ghi_lan_gui", ghi.append), patch("requests.post", side_effect=AssertionError("site thử gọi ra ngoài")):
		kq = n.gui(so_do + ["/app/vagabond-settings", "/login", "/bep"])
	la("chạy thử", (kq["that"], "chạy thử" in kq["ket_qua"], kq["so"]), (0, True, len(so_do)))
	la("không có trang nội bộ", [u for u in kq["urls"] if any(x in u for x in ("/app", "/login", "/bep", "/desk"))], [])
	dung("mọi URL thuộc tên miền của tiệm", all(u.startswith("https://thevagabondpatisserie.com") for u in kq["urls"]))
	dung("dòng Lần gửi gần nhất nói rõ chạy thử", len(ghi) == 1 and "chạy thử" in ghi[0])
