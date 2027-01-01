# -*- coding: utf-8 -*-
"""v1226 thẻ xem trước của link gửi ra ngoài (anh Việt 30/12/2026): "dare to know là khẩu hiệu cho nhân viên nội bộ thôi,
ai lại đi quảng cáo ra ngoài". Dựng trang bằng hàm thật rồi đọc thẻ như Zalo, Messenger đọc."""

import os
import sys
import types
from html.parser import HTMLParser

from vagabond import xem_truoc_link as X
from vagabond.khung.kiem_thu.nen import ca, dung, la

# Frappe giả không có rate_limiter, cong_ncc nạp ở đầu tệp: đặt bản rỗng để chạy riêng ca này cũng được.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MAU = os.path.join(GOC, "vagabond", "templates")


class _Doc(HTMLParser):
	"""Gom thẻ meta nằm TRONG <head>."""

	def __init__(self):
		super().__init__()
		self.trong, self.the = False, {}

	def handle_starttag(self, tag, attrs):
		a = dict(attrs)
		if tag in ("head", "body"):
			self.trong = tag == "head"
		elif tag == "meta" and self.trong and (a.get("property") or a.get("name")):
			self.the.setdefault(a.get("property") or a.get("name"), []).append(a.get("content"))

	def handle_endtag(self, tag):
		if tag == "head":
			self.trong = False


def _doc(h):
	d = _Doc()
	d.feed(h)
	return d.the


def _cac_trang():
	import unittest.mock as um

	from vagabond import cong_ncc, theo_doi_giao, trang_doi_tac_ns, trang_nha_in_thuan
	with open(os.path.join(MAU, "theo_doi_giao.html"), encoding="utf-8") as f:
		mau = f.read()
	with um.patch.object(theo_doi_giao, "_doc_mau", lambda: mau):
		giao = theo_doi_giao.dung_html({}, "x")
	return {"ncc": cong_ncc.dung_html(), "nhan_su": trang_doi_tac_ns.dung_html(), "giao_hang": giao,
		"bao_gia_in": trang_nha_in_thuan.dung_html(None)}


@ca("v1226 bốn trang gửi người ngoài: đúng một ảnh, một tiêu đề, một mô tả của riêng loại link đó, không còn khẩu hiệu nội bộ")
def _trang():
	for loai, h in _cac_trang().items():
		t, (anh, tua, mt) = _doc(h), X.LOAI[loai]
		la(loai + " ảnh", t.get("og:image"), [X.GOC_ANH + anh])
		la(loai + " tiêu đề", t.get("og:title"), ["%s · %s" % (tua, X.TIEM)])
		la(loai + " mô tả", (t.get("og:description"), t.get("description")), ([mt], [mt]))
		dung(loai + " không sót chỗ thay", X.DAU not in h)
		dung(loai + " không lộ khẩu hiệu nội bộ", "dare to know" not in h.lower() and "og-vagabond-app" not in h)


@ca("v1226 mọi mẫu trang tự dựng trong templates đều có chỗ đặt thẻ xem trước: thêm trang gửi ngoài mà quên là đỏ")
def _mau():
	ds = sorted(x for x in os.listdir(MAU) if x.endswith(".html"))
	dung("có mẫu để quét", len(ds) >= 4)
	for x in ds:
		with open(os.path.join(MAU, x), encoding="utf-8") as f:
			la(x, f.read().split("</head>")[0].count(X.DAU), 1)


@ca("v1226 ảnh có thật, đúng 1200x630, dưới 300 KB; câu chữ mỗi loại khác nhau, không anh chị, không shipper")
def _anh():
	for loai, (anh, tua, mt) in X.LOAI.items():
		with open(os.path.join(GOC, "vagabond", "public", "images", "xem_truoc", "khach", anh), "rb") as f:
			b = f.read()
		dung(loai + " nhẹ", len(b) < 300 * 1024)
		la(loai + " khổ", _kho_png(b), (1200, 630))
		c = (tua + " " + mt).lower()
		dung(loai + " chữ", not any(x in c for x in ("anh/chị", "anh chị", "shipper", "nội bộ", "dare to know")))
	la("không loại nào trùng ảnh, tiêu đề", [len({v[i] for v in X.LOAI.values()}) for i in (0, 1, 2)], [len(X.LOAI)] * 3)


def _kho_png(b):
	"""Khổ ảnh đọc từ đầu tệp PNG (máy CI không có PIL)."""
	return (int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")) if b[:8] == b"\x89PNG\r\n\x1a\n" else None


def _hook(host, duong, tags=None, **them):
	"""Chạy hai hook thật theo đúng thứ tự trong hooks.py."""
	import unittest.mock as um

	import frappe

	from vagabond import lib
	hoi = them.pop("args", {})
	ctx = {"metatags": dict(tags or {}), **them}
	loc = types.SimpleNamespace(request=types.SimpleNamespace(host=host, path=duong, args=hoi))
	with um.patch.object(frappe, "local", loc), um.patch.object(lib.frappe, "local", loc):
		ra = X.ngu_canh(lib.og_theo_ten_mien(ctx))
		return ra["metatags"] if not them.get("lay") else ra


@ca("v1226 trang đơn của khách thay ảnh logo trắng bằng thẻ riêng ở mọi đường; trang khác của tên miền khách giữ nguyên")
def _don():
	cu = {"og:image": "logo.png", "og:title": "Thông tin thanh toán đơn hàng", "og:type": "website"}
	for d in ("/don-hang/ABC-1", "/thanh-toan-don/ABC", "/tt"):
		t = _hook("thevagabondpatisserie.com", d, cu)
		la(d, (t["og:image"], t["og:title"], t["twitter:image"]), (X.GOC_ANH + "don-hang.png", "Quản lý đơn đặt hàng · " + X.TIEM, X.GOC_ANH + "don-hang.png"))
	for d in ("/", "/banh", "/tt-khac", "/don-hangx", "/mon/A1"):
		la("giữ nguyên " + d, _hook("thevagabondpatisserie.com", d, cu), cu)


@ca("v1288 link app nội bộ: mỗi loại việc một hình, tiêu đề là đúng tên màn; đường lạ, đăng nhập thì hình chung")
def _app():
	for d, hinh, tua in (("/cong-no-phai-tra", "cong-no", "Công nợ phải trả"), ("/bep/cong-no-phai-tra", "cong-no", "Công nợ phải trả"),
			("/nhap-kho", "nhap-kho", "Nhập kho"), ("/kiem-ke", "kiem-ke", "Kiểm kê"), ("/kiem-banh", "kiem-banh", "Kiểm bánh"),
			("/hang-chuyen-ve-kho-toi", "chuyen-kho", "Hàng chuyển về kho tôi"), ("/phan-he-nhan-su", "nhan-su", "Nhân sự"),
			("/tra-cuu-kho-hang", "danh-muc", "Kho hàng"), ("/bep", "chung", X.TIEM), ("/login", "chung", X.TIEM), ("/duong-la", "chung", X.TIEM)):
		t = _hook("app.thevagabondpatisserie.com", d)
		la(d, (t["og:title"], t["twitter:title"]), (tua, tua))
		la(d + " hình", (t["og:image"], t["twitter:image"]), ("https://app.thevagabondpatisserie.com/assets/vagabond/images/xem_truoc/app/%s.png" % hinh,) * 2)
	t = _hook("app.thevagabondpatisserie.com", "/bep", args={"vd": "BIMAT-1"})
	la("link vận đơn cũ", (t["og:title"], t["og:image"].split("/")[-1]), ("Vận đơn", "giao-hang.png"))
	dung("mã phiếu trên link không lọt vào thẻ", "BIMAT" not in str(t) + str(_hook("app.thevagabondpatisserie.com", "/kiem-ke", args={"mo": "BIMAT-2"})))
	import io
	with io.open(os.path.join(GOC, "vagabond", "hooks.py"), encoding="utf-8") as f:
		s = f.read()
	dung("hook đăng ký sau hook tên miền", 0 < s.index('"vagabond.lib.og_theo_ten_mien"') < s.index('"vagabond.xem_truoc_link.ngu_canh"'))


@ca("v1288 mọi màn, phân hệ của app đều đã xếp vào đúng một hình, hình nào cũng có tệp 1200x630: thêm màn mới mà quên là đỏ")
def _du_man():
	from vagabond import hinh_link_app as H
	from vagabond.duong_app import DUONG, MAN, PHAN_HE
	khai = [k for ds in H.HINH.values() for k in ds]
	can = [k for k, _, _ in MAN] + ["PH:" + k for k, _ in PHAN_HE]
	la("màn chưa có hình (thêm khoá vào hinh_link_app.HINH)", sorted(set(can) - set(khai)), [])
	la("khoá không còn màn nào", sorted(set(khai) - set(can)), [])
	la("khoá khai hai lần", len(khai), len(set(khai)))
	dung("bốn họ đường đều ra tên", all(H.the_app("/" + s)[1] for s in DUONG))
	thu_muc = os.path.join(GOC, "vagabond", "public", "images", "xem_truoc", "app")
	la("tệp ảnh khớp bảng", sorted(os.listdir(thu_muc)), sorted(k + ".png" for k in list(H.HINH) + [H.CHUNG]))
	for x in os.listdir(thu_muc):
		with open(os.path.join(thu_muc, x), "rb") as f:
			b = f.read()
		la(x, (b[:8], int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big"), len(b) < 300 * 1024), (b"\x89PNG\r\n\x1a\n", 1200, 630, True))
	for hinh, _ in H.TRANG.values():
		dung("trang ngoài bảng có hình " + hinh, hinh in H.HINH or hinh == H.CHUNG)


@ca("v1288 trang khách nào cũng có thẻ riêng, cả khi mở trên tên miền app (mã QR cũ của /xhd); không trang nào dính hình nội bộ")
def _trang_khach():
	from vagabond.duong_app import DUONG
	for d, loai in X.DUONG_KHACH.items():
		dung(d + " không trùng màn app", d.strip("/") not in DUONG)
		for host in ("thevagabondpatisserie.com", "app.thevagabondpatisserie.com"):
			for duong in (d, d + "/MA-1"):
				r = _hook(host, duong, lay=1)
				la(host + duong, (r["metatags"]["og:image"], r["metatags"]["og:title"]), (X.the(loai)["og:image"], X.the(loai)["og:title"]))
				t = _doc("<head>%s</head>" % r["vgb_xem_truoc"])
				la("đoạn thẻ " + duong, (t.get("og:image"), t.get("description")), ([X.the(loai)["og:image"]], None))
	la("mỗi loại đều có trang dùng", sorted(set(X.LOAI) - set(X.DUONG_KHACH.values())), ["bao_gia_in", "giao_hang", "ncc", "nhan_su"])


@ca("v1288 trang khách trong www tự viết head thì có đúng một chỗ đặt thẻ, nằm trong head, và không tự viết og riêng")
def _mau_www():
	www = os.path.join(GOC, "vagabond", "www")
	for x in ("dat-ban", "thanh-vien", "ung-tuyen", "tra-the", "chinh-sach", "bang-gia-si", "banh/xong", "web_moi/banh-si", "web_moi/chinh-sach", "web_moi/xong"):
		with open(os.path.join(www, x + ".html"), encoding="utf-8") as f:
			dau = f.read().split("</head>")[0]
		la(x, (dau.count('{{ vgb_xem_truoc or "" }}'), dau.count("og:")), (1, 0))


@ca("v1288 mọi đường khai trong hooks dẫn tới trang www có chỗ đặt thẻ đều có loại (bản Vue của ba trang chính sách từng bị sót)")
def _duong_hooks():
	from vagabond import hooks
	www, thay = os.path.join(GOC, "vagabond", "www"), []
	for r in hooks.website_route_rules:
		tep = os.path.join(www, r["to_route"] + ".html")
		if not os.path.exists(tep):
			continue
		with open(tep, encoding="utf-8") as f:
			if "vgb_xem_truoc" not in f.read():
				continue
		d = r["from_route"].split("/<")[0]
		thay.append(d)
		dung(r["from_route"] + " có loại", X.loai_theo_duong(d) in X.LOAI)
	for d in ("dieu-khoan", "chinh-sach-bao-mat", "giao-hang-doi-tra"):
		la(d, [X.loai_theo_duong(g + d) for g in ("/", "/web_moi/")], ["chinh_sach"] * 2)
		dung("đọc được đường bản Vue từ hooks: " + d, "/web_moi/" + d in thay)


@ca("v1334 link ERP, màn quay ra khách, Biên tập website đều ra hình dare to know mới; trang khách không dính")
def _noi_bo():
	for host, d, tua in (("erp.thevagabondpatisserie.com", "/login", X.TIEM), ("erp.thevagabondpatisserie.com", "/desk", X.TIEM),
			("app.thevagabondpatisserie.com", "/man-hinh-khach", "Màn hình quay ra khách"), ("thevagabondpatisserie.com", "/man-hinh-khach", "Màn hình quay ra khách"),
			("app.thevagabondpatisserie.com", "/bien-tap-web", "Biên tập website"), ("thevagabondpatisserie.com", "/bien-tap-web/", "Biên tập website")):
		r = _hook(host, d, lay=1)
		t = _doc("<head>%s</head>" % r["vgb_xem_truoc"])
		la(host + d, (t["og:image"], t["og:title"], len(t["description"])), (["https://%s/assets/vagabond/images/xem_truoc/app/chung.png" % host], [tua], 1))
	la("trang khách không có thẻ nội bộ", _hook("thevagabondpatisserie.com", "/man-hinh-khach-x", lay=1).get("vgb_xem_truoc"), None)
	for x in ("man-hinh-khach", "bien-tap-web"):
		with open(os.path.join(GOC, "vagabond", "www", x + ".html"), encoding="utf-8") as f:
			dau = f.read().split("</head>")[0]
		la(x + " có chỗ đặt thẻ", (dau.count('{{ vgb_xem_truoc or "" }}'), dau.count("og:"), dau.count('name="description"')), (1, 0, 0))


@ca("v1334 địa chỉ hình cũ trong thẻ Zalo đã lưu nay mang hình mới: cất bản cũ một lần, chạy lại không đổi gì, thiếu tệp thì bỏ qua")
def _hinh_cu():
	import tempfile

	from vagabond.patches import v1334_hinh_xem_truoc_cu as V
	moi = os.path.join(GOC, "vagabond", "public", "images", "xem_truoc", "cu", "dare-to-know.jpg")
	dung("ảnh mới là JPEG, nhẹ", V._doc(moi)[:3] == b"\xff\xd8\xff" and len(V._doc(moi)) < 300 * 1024)
	with tempfile.TemporaryDirectory() as d:
		cu, cat = os.path.join(d, "og.jpg"), os.path.join(d, "cat.jpg")
		la("thiếu tệp", (V.thay_ruot(cu, moi, cat), os.listdir(d)), (False, []))
		with open(cu, "wb") as f:
			f.write(b"hinh cu")
		la("lần đầu có thay, lần hai không", [V.thay_ruot(cu, moi, cat) for _ in (1, 2)], [True, False])
		la("đúng ruột mới, bản cũ còn nguyên, không sót tệp tạm", (V._doc(cu) == V._doc(moi), V._doc(cat), sorted(os.listdir(d))), (True, b"hinh cu", ["cat.jpg", "og.jpg"]))


@ca("v1334 Codex #1404: lượt đầu đổi tệp xong mà ghi bản ghi lỗi thì chạy lại vẫn ghi đúng mã băm, cỡ tệp; bản cất là hình cũ")
def _hinh_cu_chay_lai():
	import hashlib
	import tempfile
	from types import SimpleNamespace as N
	from unittest.mock import patch

	from vagabond.patches import v1334_hinh_xem_truoc_cu as V
	moi = os.path.join(GOC, "vagabond", "public", "images", "xem_truoc", "cu", "dare-to-know.jpg")
	goi = []

	def ghi(_loai, ten, o, update_modified=True):
		goi.append((ten, o["content_hash"], o["file_size"], update_modified))
		if len(goi) == 1:
			raise RuntimeError("mất kết nối")
	with tempfile.TemporaryDirectory() as d:
		for t in ("public", "private"):
			os.makedirs(os.path.join(d, t, "files"))
		with open(os.path.join(d, "public", "files", V.TEP), "wb") as f:
			f.write(b"hinh cu")
		gia = N(get_app_path=lambda *a: moi, get_site_path=lambda *a: os.path.join(d, *a), get_all=lambda *a, **k: ["F1"], db=N(set_value=ghi))
		with patch.object(V, "frappe", gia):
			try:
				V.execute()
			except RuntimeError:
				pass
			V.execute()
			ruot = V._doc(moi)
			la("lượt hai ghi lại bản ghi", goi[1:], [("F1", hashlib.md5(ruot, usedforsecurity=False).hexdigest(), len(ruot), False)])
			la("bản cất là hình cũ", V._doc(os.path.join(d, "private", "files", "cu-v1334-" + V.TEP)), b"hinh cu")
			V.execute("khong-co.jpg")
			la("không có tệp thì không ghi gì", len(goi), 2)


@ca("v1288 trang 404 dùng chung một bản lưu đệm: link hỏng đầu tiên không được để lại hình của mình cho link hỏng khác")
def _404():
	cu = {"og:title": "404"}
	for host, d in (("thevagabondpatisserie.com", "/don-hang"), ("app.thevagabondpatisserie.com", "/khong-co"), ("app.thevagabondpatisserie.com", "/kiem-ke/x")):
		r = _hook(host, d, cu, path="404", lay=1)
		la(host + d, (r["metatags"], r.get("vgb_xem_truoc")), (cu, None))
