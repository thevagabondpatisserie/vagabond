"""v714 bench: trên Frappe thật, công tắc "In sẵn nội dung trang bánh theo mùa" có sau
migrate và mặc định tắt; tắt thì không in gì; xem thử bằng ?in_san=1 thì dựng được bản in
sẵn từ dữ liệu mùa vụ có kiểu số, kiểu ngày của Frappe; nguồn dữ liệu hỏng thì trả rỗng,
trang không ngã.

Dữ liệu mùa và nội dung trong ca là GIẢ (thay hàm nguồn bằng dữ liệu của ca). Ca không
ghi gì xuống cơ sở dữ liệu, không đổi công tắc thật; bộ nhớ đệm dùng khoá riêng của ca
và xoá ngay sau ca."""
import datetime
import json
import re
from decimal import Decimal
from unittest.mock import patch

import frappe

from vagabond import in_san_web as s
from vagabond.khung.kiem_that.nen import ca, dung, la

MUA = {"co": 1, "ten_mua": "Mùa Thử 714", "den_ngay": datetime.date(2099, 12, 31),
	"luat": {"buche": {"truoc": 2, "thu": None}},
	"nhom": [{"khoa": "banh-thu-714", "ten": "Bánh Thử 714", "gop": 0, "loai": "buche", "anh": "/files/thu-714.jpg", "het": 0,
		"gia_tu": Decimal("990000.0"), "sizes": [{"ma": "BASS-KIEM-714", "nhan": "", "gia": Decimal("990000.0"), "con": 5.0, "het": 0}]}]}
KHOA = "vgb_in_san_mua_kiem_714"


def _voi(form, ham):
	form_cu = frappe.form_dict
	try:
		frappe.local.form_dict = frappe._dict(form)
		with patch.object(s, "KHOA_DEM", KHOA), patch("vagabond.mua_vu.hang_theo_mua", ham), \
				patch("vagabond.noi_dung_web.cong_khai", lambda: {"nhan": {}, "san_pham": {}, "lien_he": None}):
			return s.in_season()
	finally:
		frappe.local.form_dict = form_cu
		# v715 (Codex #652): khoá nhớ nay là tiền tố cộng đường dẫn; xoá đúng khoá đó để lượt kiểm sau
		# gọi lại nguồn, không đọc lại HTML của lượt trước.
		frappe.cache().delete_value(KHOA + "/in-season")


@ca("714 công tắc In sẵn có sau migrate, mặc định tắt; tắt thì không in gì")
def _cong_tac():
	f = frappe.get_meta("Vagabond Settings").get_field("web_in_san")
	dung("ô có trong Cài đặt Vagabond", bool(f))
	la("kiểu và mặc định", (f.fieldtype, str(f.default)), ("Check", "0"))
	la("?in_san=0 ép tắt dù công tắc đang ở đâu", _voi({"in_san": "0"}, lambda: MUA), "")


@ca("715 công tắc các trang còn lại có sau migrate, mặc định tắt; xem thử ?in_san=1 dựng được trang chủ, đặt trước, ưu đãi từ kiểu số, kiểu ngày của Frappe")
def _cac_trang():
	f = frappe.get_meta("Vagabond Settings").get_field("web_in_san_khac")
	dung("ô có trong Cài đặt Vagabond", bool(f))
	la("kiểu và mặc định", (f.fieldtype, str(f.default)), ("Check", "0"))
	ton = {"banh": {"BAWC-KIEM-715": 3.0}, "chi_hien": 1, "nhom": [{"ten": "Bánh Thử 715", "anh": "/files/thu-715.jpg", "sizes": [{"cm": 16, "ma": "BAWC-KIEM-715", "gia": Decimal("720000.0")}]}],
		"dat_truoc": {"nhom": [{"ten": "Bánh Thử 715", "sizes": [{"cm": 16, "ma": "BAWC-KIEM-715", "gia": Decimal("720000.0"), "con": 5.0, "con_mai": 5.0, "con_xa": 0.0}]}]}, "dac_biet": []}
	nd = {"nhan": {}, "san_pham": {}, "lien_he": None, "khoi": [{"id": "ud-kiem-715", "loai": "uu_dai", "hien": 1, "nguon": "erp", "tieu_de": "Ưu đãi Thử 715",
		"bat_dau": datetime.date(2020, 1, 1), "ket_thuc": datetime.date(2099, 12, 31), "dieu_kien": "Giảm 10%"}]}
	form_cu = frappe.form_dict
	ra = {}
	try:
		frappe.local.form_dict = frappe._dict({"in_san": "1"})
		for d in ("/", "/dat-truoc", "/uu-dai", "/banh-si"):
			with patch.object(s, "KHOA_DEM", KHOA + "_"), patch("vagabond.kiem_banh.co_the_ban_hom_nay", lambda: ton), patch("vagabond.noi_dung_web.cong_khai", lambda: nd), \
					patch("vagabond.mua_vu.hang_theo_mua", lambda: MUA):
				ra[d] = s.trang(d)
			frappe.cache().delete_value(KHOA + "_" + d)
	finally:
		frappe.local.form_dict = form_cu
	dung("trang chủ: bánh, giá, link", ">Bánh Thử 715</div>" in ra["/"] and "<b>720.000 đ</b>" in ra["/"] and 'href="/banh/banh-thu-715"' in ra["/"])
	dung("đặt trước: bánh và giá từ", "<b>từ 720.000 đ</b>" in ra["/dat-truoc"] and 'id="rail"' in ra["/dat-truoc"])
	dung("ưu đãi: thẻ còn hạn với ngày kiểu date", "Ưu đãi Thử 715" in ra["/uu-dai"] and "01/01/2020 - 31/12/2099" in ra["/uu-dai"])
	dung("bánh sỉ: màn hợp tác", 'id="siDangKy"' in ra["/banh-si"])
	for d, h in ra.items():
		m = re.search(r'<script type="application/json" id="vgb-in-san">(.*)</script>$', h)
		dung("dữ liệu mồi của %s đọc lại được" % d, bool(m) and isinstance(json.loads(m.group(1)), dict))


@ca("714 xem thử ?in_san=1: dựng được bản in sẵn từ kiểu số, kiểu ngày của Frappe; nguồn hỏng thì rỗng")
def _dung():
	h = _voi({"in_san": "1"}, lambda: MUA)
	la("tên mùa là H1", re.findall(r"<h1[^>]*>(.*?)</h1>", h), ["Mùa Thử 714"])
	dung("bánh, giá, link", ">Bánh Thử 714</div>" in h and "<b>990.000 đ</b>" in h and 'href="/in-season/banh-thu-714"' in h)
	dung("hạn đặt đọc được ngày kiểu date", "Nhận đặt tới hết 31/12" in h)
	m = re.search(r'<script type="application/json" id="vgb-in-san">(.*)</script>$', h)
	d = json.loads(m.group(1)) if m else {}
	la("dữ liệu mồi đọc lại được, ngày thành chuỗi yyyy-mm-dd như API trả cho trang", (d.get("mua") or {}).get("den_ngay"), "2099-12-31")

	def hong():
		raise frappe.ValidationError("nguồn hỏng 714")
	la("nguồn mùa vụ hỏng: trả rỗng, không ném lỗi ra trang", _voi({"in_san": "1"}, hong), "")
	la("không có mùa: rỗng", _voi({"in_san": "1"}, lambda: {"co": 0, "mon": []}), "")
