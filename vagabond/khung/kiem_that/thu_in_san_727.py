"""v727 bench: trên Frappe thật, /llms.txt mở được và không bị luật tệp khoá IndexNow nuốt mất;
sơ đồ trang vẫn mở khi thêm trang chi tiết; title riêng của trang chi tiết không làm ngã trang khi
không tìm ra bánh. Ca không ghi gì xuống cơ sở dữ liệu."""
from unittest.mock import patch

import frappe

from vagabond import in_san_web, indexnow
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_indexnow_716 import _lay


@ca("727 /llms.txt mở được, có tên tiệm và các trang chính; tệp khoá IndexNow vẫn chạy riêng; sơ đồ trang vẫn mở")
def _llms():
	frappe.cache().delete_value("vgb_llms_txt")
	ma, chu = _lay("llms.txt")
	la("mã trả về", ma, 200)
	dung("có tên tiệm, mục Tiệm và các trang chính", chu.startswith("# The Vagabond Pâtisserie") and "## Tiệm" in chu and "## Các trang chính" in chu
		and "https://thevagabondpatisserie.com/dat-truoc" in chu)
	with patch.object(indexnow, "_cai_dat", lambda: {"bat": 1, "khoa": "khoa-kiem-727-0123456789"}):
		la("tệp khoá IndexNow vẫn trả khoá, /llms.txt không lẫn vào", (_lay("khoa-kiem-727-0123456789.txt")[1].strip(), _lay("llms.txt")[1][:1]), ("khoa-kiem-727-0123456789", "#"))
	la("sơ đồ trang vẫn mở", _lay("sitemap.xml")[0], 200)
	frappe.cache().delete_value("vgb_llms_txt")


@ca("727 trang chi tiết: danh sách đường đọc được trên dữ liệu thật của site; đường không có bánh thì title riêng trả None, không ném lỗi")
def _chi_tiet():
	ds = in_san_web.duong_chi_tiet_that()
	dung("là danh sách đường /banh, /uu-dai, /tuyen-dung", isinstance(ds, list) and all(d.split("/")[1] in ("banh", "uu-dai", "tuyen-dung") for d in ds))
	so_do = indexnow.duong_so_do()
	dung("các đường đó nằm trong sơ đồ trang gửi Bing", all(d in so_do for d in ds))
	la("đường không có bánh, không có ưu đãi", [in_san_web.seo_trang(d) for d in ("/banh/khong-co-banh-nay-727", "/uu-dai/khong-co-727", "/dat-truoc")], [None, None, None])
	for d in ("/banh/khong-co-banh-nay-727", "/uu-dai/khong-co-727"):
		frappe.cache().delete_value(in_san_web.KHOA_DEM + "seo" + d)
