"""v728 bench: trên Frappe thật, /llms.txt mở được và không bị luật tệp khoá IndexNow nuốt mất;
sơ đồ trang có trang chi tiết; title riêng của trang chi tiết không làm ngã trang khi không tìm ra.

Codex #668 (P1): ca không đọc bản ghi thật. `_NguonCa` thay bốn nguồn mà các trang này đọc (bánh bán
hôm nay và đặt trước, nội dung web đã xuất bản, Mùa vụ, danh sách bánh gửi Google, ô Google của thẻ Bánh) bằng dữ liệu GIẢ
của ca, và chốt cuối ca rằng các nguồn thật không bị gọi lần nào. Ca không ghi gì xuống cơ sở dữ liệu;
bộ nhớ đệm của ca dùng khoá riêng và xoá khi xong."""
from unittest.mock import patch

import frappe

from vagabond import banh_web
from vagabond import google_merchant as gm
from vagabond import blog, in_san_web, indexnow, kiem_banh, mua_vu, noi_dung_web
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_indexnow_716 import _lay

KHOA = "khoa-kiem-728-0123456789abcdef"
TON_GIA = {"banh": {"KT728-A1": 3}, "chi_hien": 1, "dac_biet": [],
	"nhom": [{"ten": "Bánh Kiểm 728", "tu_web": 1, "mo_ta": "Bánh giả của ca kiểm 728, mousse sô cô la và cốt ca cao, dùng để chốt trang một bánh.",
		"tang": ["Mousse", "Cốt bánh"], "anh": "/files/kt728.jpg", "sizes": [{"cm": 12, "ma": "KT728-A1", "gia": 500000, "con": 3}]}],
	"dat_truoc": {"nhom": [{"ten": "Bánh Kiểm 728", "tu_web": 1, "mo_ta": "Bánh giả của ca kiểm 728, mousse sô cô la và cốt ca cao, dùng để chốt trang một bánh.",
		"sizes": [{"cm": 12, "ma": "KT728-A1", "gia": 500000, "con": 5}]}]}}
ND_GIA = {"nhan": {}, "san_pham": {}, "lien_he": {"facebook": "https://facebook.com/kiem728"},
	"thong_tin": {"cua_hang": [{"id": "ch728", "ten": "Cửa hàng Kiểm 728", "dia_chi": "1 Đường Kiểm", "gio_mo_cua": "7:00 - 22:00", "hien": True}]},
	"khoi": [{"id": "ud728", "loai": "uu_dai", "hien": True, "tieu_de": "Ưu đãi kiểm 728", "dieu_kien": "Giảm 5%"},
		{"id": "vt728", "loai": "tuyen_dung", "hien": True, "ma": "VT-KT-728", "tieu_de": "Vị trí kiểm 728"}]}
MUA_GIA = {"co": 0}
BANH_GOOGLE = [{"ma": "KT728-M", "the": "kt728", "duong": "banh-kiem-728", "gia": 500000, "ten": "Bánh Kiểm 728"}]
DUONG_CA = ["/banh/banh-kiem-728", "/uu-dai/ud728", "/tuyen-dung/VT-KT-728"]


class _DemCa(object):
	"""Codex #668 P1 vòng 2: bộ nhớ đệm riêng của ca. Mọi khoá của app (tiền tố "vgb_": llms.txt, trang in
	sẵn, Blog, danh sách bánh Google, hàng chờ IndexNow) đọc ghi trong từ điển của ca, không chạm khoá
	đang phục vụ khách trên Redis. Khoá của Frappe (phiên, trang web lõi) vẫn đi Redis thật."""

	def __init__(self, that):
		self.that, self.d = that, {}

	def __call__(self):
		return self

	def __getattr__(self, ten):
		return getattr(self.that, ten)

	@staticmethod
	def _cua_app(k):
		return isinstance(k, str) and k.startswith("vgb_")

	def get_value(self, k, *a, **kw):
		return self.d.get(k) if self._cua_app(k) else self.that.get_value(k, *a, **kw)

	def set_value(self, k, v, *a, **kw):
		if self._cua_app(k):
			self.d[k] = v
			return None
		return self.that.set_value(k, v, *a, **kw)

	def delete_value(self, k, *a, **kw):
		ds = k if isinstance(k, (list, tuple)) else [k]
		that = [x for x in ds if not self._cua_app(x)]
		for x in ds:
			if self._cua_app(x):
				self.d.pop(x, None)
		if that:
			self.that.delete_value(that if isinstance(k, (list, tuple)) else that[0], *a, **kw)

	def sadd(self, k, *v):
		if not self._cua_app(k):
			return self.that.sadd(k, *v)
		self.d.setdefault(k, set()).update(v)

	def smembers(self, k):
		return set(self.d.get(k) or ()) if self._cua_app(k) else self.that.smembers(k)

	def srem(self, k, *v):
		if not self._cua_app(k):
			return self.that.srem(k, *v)
		self.d.setdefault(k, set()).difference_update(v)


# Khoá công khai mà ca từng ghi đè (Codex #668 P1 vòng 2): ca chốt chúng giữ nguyên trên Redis thật.
KHOA_THAT = ("vgb_llms_txt", "vgb_blog_cong_khai", "vgb_indexnow_cho")


class _NguonCa(object):
	"""Dữ liệu GIẢ thay cho bốn nguồn thật; ghi lại mọi lần nguồn thật bị gọi. Bộ nhớ đệm của app dùng
	_DemCa, không xoá, không ghi khoá thật."""

	def __init__(self):
		self.ngoai = []

	def _ghi(self, ten, tra):
		def ham(*a, **k):
			self.ngoai.append(ten)
			return tra
		return ham

	def __enter__(self):
		self.v = [patch.object(kiem_banh, "co_the_ban_hom_nay", lambda *a, **k: TON_GIA),
			patch.object(noi_dung_web, "cong_khai", lambda *a, **k: ND_GIA),
			patch.object(mua_vu, "hang_theo_mua", lambda *a, **k: MUA_GIA),
			patch.object(gm, "mon_dua_google", lambda lam_moi=False: [dict(x) for x in BANH_GOOGLE]),
			patch.object(gm, "_dac_biet", self._ghi("google_merchant._dac_biet", [])),
			patch.object(gm, "_theo_mua", self._ghi("google_merchant._theo_mua", [])),
			# Ô Google của thẻ Bánh (đọc bản ghi thẻ Bánh thật): ca không có thẻ nào.
			patch.object(banh_web, "seo_theo_ma", lambda *a, **k: {}),
			# Codex #668: sơ đồ trang và IndexNow nay đọc cả bài Blog; ca không có bài (ca Blog tự thay bằng bài giả).
			patch.object(blog, "bai_cong_khai", lambda lam_moi=False: []),
			patch.object(blog, "chu_de_ds", lambda: [])]
		that = frappe.cache()
		self.truoc = {k: (that.smembers(k) if k == "vgb_indexnow_cho" else that.get_value(k)) for k in KHOA_THAT}
		self.v.append(patch.object(frappe, "cache", _DemCa(that)))
		for v in self.v:
			v.start()
		return self

	def __exit__(self, loai, *a):
		for v in self.v:
			v.stop()
		if loai is None:
			la("không nguồn thật nào bị đọc trong ca", self.ngoai, [])
			# Khoá thật có hạn sống (60 tới 600 giây) nên có thể tự hết trong lúc ca chạy: chấp nhận giá trị cũ
			# hoặc rỗng, chỉ bắt khi Redis thật mang giá trị khác (ca đã ghi vào). Bench #668 đỏ vì so cứng.
			that = frappe.cache()
			sau = {k: (that.smembers(k) if k == "vgb_indexnow_cho" else that.get_value(k)) for k in KHOA_THAT}
			la("khoá đệm công khai trên Redis thật không mang giá trị do ca ghi", {k: v for k, v in sau.items() if v not in (self.truoc[k], None, set())}, {})


@ca("728 /llms.txt dựng từ dữ liệu giả của ca: tên tiệm, cửa hàng, bánh, các trang chính; tệp khoá IndexNow vẫn chạy riêng; sơ đồ trang có trang chi tiết")
def _llms():
	with _NguonCa():
		ma, chu = _lay("llms.txt")
		la("mã trả về", ma, 200)
		dung("có tên tiệm, cửa hàng và bánh của ca, các trang chính", chu.startswith("# The Vagabond Pâtisserie") and "Cửa hàng Kiểm 728: 1 Đường Kiểm. Giờ mở cửa: 7:00 - 22:00" in chu
			and "/banh/banh-kiem-728" in chu and "## Các trang chính" in chu)
		with patch.object(indexnow, "_cai_dat", lambda: {"bat": 1, "khoa": KHOA}):
			la("tệp khoá IndexNow vẫn trả khoá, /llms.txt không lẫn vào", (_lay(KHOA + ".txt")[1].strip(), _lay("llms.txt")[1][:1]), (KHOA, "#"))
		ma, chu = _lay("sitemap.xml")
		la("sơ đồ trang mở, có ba trang chi tiết của ca", (ma, all("https://thevagabondpatisserie.com%s</loc>" % d in chu for d in DUONG_CA)), (200, True))


@ca("728 trang chi tiết trên dữ liệu giả: đường đọc ra đủ, nằm trong sơ đồ trang gửi Bing; đường không có thì title riêng trả None, không ném lỗi")
def _chi_tiet():
	with _NguonCa():
		la("các đường chi tiết của ca", in_san_web.duong_chi_tiet_that(), DUONG_CA)
		so_do = indexnow.duong_so_do()
		dung("các đường đó nằm trong sơ đồ trang gửi Bing", all(d in so_do for d in DUONG_CA))
		la("title riêng của trang một bánh", (in_san_web.seo_trang("/banh/banh-kiem-728") or {}).get("h1"), "Bánh Kiểm 728")
		la("đường không có bánh, không có ưu đãi", [in_san_web.seo_trang(d) for d in ("/banh/khong-co-banh-nay-728", "/uu-dai/khong-co-728", "/dat-truoc")], [None, None, None])
