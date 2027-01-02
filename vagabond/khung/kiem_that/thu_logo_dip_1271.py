"""v1271 bench: /manifest.json và /sw.js phát qua Frappe thật, trong dịp và ngoài dịp.

Chỉ đọc trang, không ghi gì. Ngày của dịp được thay trong ca, không phụ thuộc ngày chạy."""
import json
from unittest.mock import patch

from vagabond import logo_dip
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_blog_728 import _goi


def _luc(ngay):
	return patch.object(logo_dip, "dip_hom_nay", lambda: logo_dip.dip_ngay(ngay))


@ca("v1271 thật: /manifest.json trong dịp trỏ ảnh dịp, hết dịp về ảnh thường, đọc lịch dịp hỏng cũng về ảnh thường")
def _manifest():
	def anh():
		ma, h, _l = _goi("manifest.json")
		la("mã trả về", ma, 200)
		d = json.loads(h)
		la("tên và nơi mở", (d["name"], d["start_url"], len(d["icons"])), ("ERP The Vagabond", "/bep", 4))
		return sorted({i["src"].rsplit("/", 1)[0] for i in d["icons"]})
	thuong, tet = ["/assets/vagabond/pwa"], ["/assets/vagabond/pwa/dip/tet-2027"]
	# Trong rồi ngoài rồi trong: bản đệm của Frappe không được giữ lại bộ ảnh lượt trước.
	for ngay, mong in (("2027-02-20", tet), ("2027-02-21", thuong), ("2026-12-31", tet), ("2026-12-30", thuong)):
		with _luc(ngay):
			la("ngày " + ngay, anh(), mong)

	def _hong():
		raise ValueError("giả lập hỏng")
	with patch.object(logo_dip, "dip_hom_nay", _hong):
		la("hỏng thì ảnh thường", anh(), thuong)
	dung("hàm ngày thật chạy được", logo_dip.dip_hom_nay() is None or logo_dip.dip_hom_nay() in logo_dip.DIP)


@ca("v1271 thật: /sw.js qua Frappe còn nguyên phần nhận thông báo và phần đặt số ở góc")
def _sw():
	ma, h, _l = _goi("sw.js")
	la("mã trả về", ma, 200)
	for chu in ("showNotification", "setAppBadge", "/api/method/vagabond.chuong.dem"):
		dung("sw.js có " + chu, chu in h)
