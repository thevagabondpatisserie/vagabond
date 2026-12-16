# -*- coding: utf-8 -*-
"""v835 Đơn web ghi khách đến từ đâu, báo cáo BC19 (anh Việt 16/12/2026: đo được đơn từ Google).

Ca chốt:
  - phan_loai: srsltid ra Google Shopping, gclid ra Google Ads, utm_source, fbclid,
    trang trước; form Chat tư vấn; không dấu là Vào thẳng; không đọc được là Chưa rõ.
  - Dấu trình duyệt gửi là đầu vào không tin được: khoá lạ bỏ, chữ lạ lọc, độ dài cắt.
  - gom_bao_cao: bỏ đơn Đang gửi, đếm huỷ riêng, cộng tiền bánh, tỷ trọng.
  - BC19 có trong danh sách báo cáo, không lọc theo điểm bán; Vagabond Don Web có ô
    nguon_den và mốc modified đã đẩy; đơn web ghi ô này; trang đặt bánh gửi kèm.
  - Mọi trang khách nạp đoạn ghi nguồn, kể cả khi chưa khai GA; GA giữ srsltid.
  - Chạy thật đoạn ghi nguồn và docNguonDen (hanh_vi/nguon_den_835.mjs).
"""

import json
import os
import re
import subprocess
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _doc(p):
	with open(os.path.join(GOC, "vagabond", p), encoding="utf-8") as f:
		return f.read()


def _nd():
	from vagabond import nguon_den

	return nguon_den


@ca("v835 phân loại nguồn: Google Shopping, Google Ads, Google tìm kiếm, utm, fbclid, trang trước")
def _():
	n = _nd()
	la("srsltid", n.phan_loai({"s": 1, "r": "www.google.com"}), n.GOOGLE_SHOPPING)
	la("gclid thắng srsltid", n.phan_loai({"s": 1, "g": 1}), n.GOOGLE_ADS)
	la("google thường", n.phan_loai({"r": "www.google.com.vn"}), n.GOOGLE_TIM)
	la("utm google cpc", n.phan_loai({"us": "google", "um": "cpc"}), n.GOOGLE_ADS)
	la("utm google shopping", n.phan_loai({"us": "google", "um": "organic_shopping"}), n.GOOGLE_SHOPPING)
	la("utm zalo", n.phan_loai({"us": "zalo", "r": "www.google.com"}), n.ZALO)
	la("utm lạ", n.phan_loai({"us": "newsletter"}), "Khác: newsletter")
	la("fbclid", n.phan_loai({"f": 1}), n.FACEBOOK)
	la("l.facebook.com", n.phan_loai({"r": "l.facebook.com"}), n.FACEBOOK)
	la("instagram", n.phan_loai({"r": "instagram.com"}), n.FACEBOOK)
	la("tiktok", n.phan_loai({"r": "www.tiktok.com"}), n.TIKTOK)
	la("cốc cốc", n.phan_loai({"r": "coccoc.com"}), n.TIM_KHAC)
	la("trang khác", n.phan_loai({"r": "foody.vn"}), "Trang khác: foody.vn")
	la("tên miền giả google", n.phan_loai({"r": "notgoogle.com"}), "Trang khác: notgoogle.com")
	la("không dấu", n.phan_loai({}), n.VAO_THANG)
	la("chỉ có mốc t", n.phan_loai({"t": 123}), n.VAO_THANG)
	la("không đọc được", n.phan_loai(None), n.CHUA_RO)
	la("chuỗi hỏng", n.phan_loai("{hong"), n.CHUA_RO)
	la("form chat thắng mọi dấu", n.phan_loai({"s": 1}, form=True), n.FORM_CHAT)


@ca("v835 dấu khách gửi là đầu vào không tin được: khoá lạ bỏ, chữ lạ lọc, cắt độ dài")
def _():
	n = _nd()
	d = n.chuan_dau({"us": "Zalo<script>", "um": "x" * 200, "r": "EVIL.com/path?a=1", "la": "bo", "s": "1", "g": 0, "f": True})
	la("dấu sạch", d, {"s": 1, "f": 1, "us": "zaloscript", "um": "x" * 60, "r": "evil.compatha1"})
	la("kiểu lạ", n.chuan_dau({"us": ["a"], "s": [1]}), None)
	la("không phải dict", n.chuan_dau([1, 2]), None)
	la("tu_don không ném khi đơn lạ", n.tu_don("khong-phai-dict"), n.CHUA_RO)
	la("tu_don đọc ô nguon_den", n.tu_don({"nguon_den": {"s": 1}}), n.GOOGLE_SHOPPING)
	la("tu_don đơn form", n.tu_don({"nguon_den": {"s": 1}}, form="FORM-1"), n.FORM_CHAT)
	la("tu_don đơn không gửi ô", n.tu_don({}), n.CHUA_RO)


@ca("v835 BC19 gom: bỏ Đang gửi, đếm huỷ riêng, cộng tiền bánh, tỷ trọng, xếp nhiều đơn trước")
def _():
	n = _nd()
	ds = [
		{"nguon_den": "Google Shopping", "trang_thai": "Da nhan", "tien_banh": 780000},
		{"nguon_den": "Google Shopping", "trang_thai": "Da ghi so", "tien_banh": 320000},
		{"nguon_den": "Google Shopping", "trang_thai": "Da huy", "tien_banh": 999},
		{"nguon_den": "Facebook, Instagram", "trang_thai": "Cho doi soat", "tien_banh": 1600000},
		{"nguon_den": "Zalo", "trang_thai": "Dang gui", "tien_banh": 5},
		{"nguon_den": "", "trang_thai": "Da nhan", "tien_banh": 100000},
	]
	kq = n.gom_bao_cao(ds)
	la("thứ tự", [o["nguon"] for o in kq], ["Google Shopping", "Facebook, Instagram", "Chưa rõ"])
	g = kq[0]
	la("Google", (g["so_don"], g["tien"], g["so_huy"], g["ty_le"]), (2, 1100000.0, 1, 50.0))
	la("không còn Zalo đang gửi", [o for o in kq if o["nguon"] == "Zalo"], [])
	la("rỗng", n.gom_bao_cao([]), [])


@ca("v835 BC19 có trong danh sách báo cáo, đọc Vagabond Don Web theo ngày gửi, không lọc điểm bán")
def _():
	s = _doc("bao_cao.py")
	m = re.search(r'\{"ma": "BC19".*?\},\n', s, re.S)
	dung("có BC19", m is not None)
	dung("BC19 không lọc", '"khong_loc": 1' in m.group(0))
	dung("BC19 gọi hàm", '"ham": _bc_nguon_khach_web' in m.group(0))
	h = s[s.index("def _bc_nguon_khach_web"):s.index("# co \"chot\": 1")]
	dung("đọc đơn web theo creation", '"Vagabond Don Web"' in h and '"creation"' in h and "limit_page_length=0" in h)
	dung("gom bằng nguon_den.gom_bao_cao", "nguon_den.gom_bao_cao(ds)" in h)
	from unittest.mock import MagicMock
	import sys
	gia = MagicMock()
	gia.get_all.return_value = [{"nguon_den": "Google Shopping", "trang_thai": "Da nhan", "tien_banh": 780000}]
	with mock.patch.dict(sys.modules, {"frappe": gia}):
		ns = {"frappe": gia, "_cot": lambda *bo: [{"k": b[0], "nhan": b[1], "kieu": b[2]} for b in bo]}
		exec(compile(h, "bc19", "exec"), ns)
		kq = ns["_bc_nguon_khach_web"]([], tu="2026-12-01", den="2026-12-16")
	loc = gia.get_all.call_args[1]["filters"]["creation"][1]
	la("khoảng ngày trọn ngày cuối", loc, ["2026-12-01 00:00:00", "2026-12-16 23:59:59.999999"])
	la("dòng", [(o["nguon"], o["so_don"]) for o in kq["dong"]], [("Google Shopping", 1)])


@ca("v835 ô Khách đến từ trên Vagabond Don Web, đơn web ghi ô này, trang đặt bánh gửi kèm")
def _():
	d = json.loads(_doc("vagabond/doctype/vagabond_don_web/vagabond_don_web.json"))
	f = {x["fieldname"]: x for x in d["fields"]}
	dung("có ô nguon_den", "nguon_den" in f and f["nguon_den"]["fieldtype"] == "Data")
	dung("ô có trong field_order", "nguon_den" in d["field_order"])
	dung("mốc modified đã đẩy", d["modified"] >= "2026-12-16")
	s = _doc("don_hang.py")
	dung("đơn web ghi nguon_den", '"nguon_den": nguon_den.tu_don(don, form=bool(form_ten))' in s)
	k = _doc("public/web_vue/banh/kho-banh.js")
	dung("trang đặt bánh gửi nguon_den", "nguon_den: T.docNguonDen(moiTruong.nguonDen ? moiTruong.nguonDen() : null" in k)
	a = _doc("public/web_vue/banh/app.js")
	dung("app.js đọc localStorage vgb_nguon", "localStorage.getItem('vgb_nguon')" in a)


@ca("v835 mọi trang khách nạp đoạn ghi nguồn (có hay chưa khai GA); GA giữ srsltid")
def _():
	from vagabond import do_luong_ga as g
	n = _nd()
	with mock.patch.object(g, "ga_id", lambda: ""):
		dung("chưa khai GA vẫn có", n.THE_GHI_NGUON in str(g.ngu_canh({})["vgb_ga_head"]))
	with mock.patch.object(g, "ga_id", lambda: "G-RMWD2XHNZ8"):
		c = str(g.ngu_canh({})["vgb_ga_head"])
	dung("có GA thì có cả hai", n.THE_GHI_NGUON in c and "G-RMWD2XHNZ8" in c)
	dung("GA giữ srsltid", "|srsltid)$/" in g.MAU_THE)
	dung("đoạn ghi nguồn khoá đúng", json.dumps(n.KHOA_LUU) in n.THE_GHI_NGUON)
	dung("mon.html có chỗ chèn", '{{ vgb_ga_head or "" }}' in _doc("www/mon.html"))


@ca("v835 chạy thật đoạn ghi nguồn và docNguonDen (hanh_vi/nguon_den_835.mjs)")
def _():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/nguon_den_835.mjs"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	m = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ 9 ca", bool(m) and int(m.group(1)) >= 9)
