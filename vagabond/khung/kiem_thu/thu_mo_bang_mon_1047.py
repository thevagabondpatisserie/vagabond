# -*- coding: utf-8 -*-
"""v1047 tốc độ (hai chi nhánh báo 25/12/2026 "màn chọn món vẫn chậm").

Mỗi ca chốt một đường chậm có thật:
  - bảng Chọn món chỉ mở sau khi máy chủ trả xong số còn rồi tới combo, trong lúc chờ màn im lặng;
  - ảnh món 36 điểm tải ảnh gốc (282 ảnh, 86 MB);
  - bảng bánh ở Kiểm bánh cứ hết 5 phút nhớ là người mở phải chờ kéo Pancake 4-12 giây.
"""

import datetime as dt
import json
import os
import subprocess
import tempfile
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

GOC = Path(__file__).resolve().parents[3]


@ca("v1047 Chọn món: bấm Thêm món là bảng mở ngay, số còn và combo về lúc nào cập nhật lúc đó, lỗi mạng không làm chết bảng (chạy posThemMon, posSheetMon thật)")
def _mo_ngay():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/mo_bang_mon_1047.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("mở ngay khi máy chủ chưa trả lời, hỏi hai nguồn cùng lúc", k["mo_ngay"], {"dong": 2, "dang_cho": ["con_lai", "ds_combo"]})
	la("trong lúc chờ vẫn thêm được món thường; mã combo thì nói đang tải, không thêm sai",
		k["bam_khi_cho"], {"mon": ["BANH1:1"], "bao": ["Đang tải combo, bấm lại sau giây lát."]})
	la("số còn về trước thì hiện trước, không đợi combo", k["so_con_ve_truoc"], {"dong": 2, "co_chip": True, "combo_van_cho": 1})
	la("combo về sau thì thêm dòng combo", k["combo_ve_sau"], {"dong": 3})
	la("mở lần hai có đủ ngay và vẫn hỏi số mới", k["lan_hai"], {"dong": 3, "co_chip": True, "hoi_lai": 2})
	la("hỏi số mới bị lỗi: bảng còn, bỏ số cũ", k["hoi_hong"], {"dong": 3, "co_chip": False})
	la("đóng bảng rồi lời đáp mới về: không dựng lại bảng", k["ve_muon"], {"bang_con": 0})
	la("combo tải hỏng: nói đúng việc và tải lại", k["combo_hong"],
		{"bao": ["Chưa tải được combo, máy đang tải lại. Bấm lại sau giây lát."], "hoi_lai": 1, "mon": 0})
	la("tải sẵn: mỗi nguồn hỏi một lần, bấm Thêm món dùng chung lời gọi đang chờ", k["tai_san"],
		{"lan1": ["con_lai", "ds_combo", "getList Item"], "sau_bam": 3, "bao_dang_tai": [True], "dong": 1, "het_tai": False})


@ca("v1047 ảnh nhỏ: bản nhỏ đã bị dọn mà máy còn nhớ bảng cũ thì ảnh quay về bản gốc đúng một lần; hai chỗ vẽ dòng dùng chung một hàm")
def _ve_goc():
	from vagabond.khung.kiem_thu.thu_so_don_745 import _ham_js
	js = GOC / "vagabond" / "public" / "js" / "bep"
	nen_js = (js / "00-nen.js").read_text(encoding="utf-8")
	ma = "var ANH_NHO={'/files/a \\'b.jpg':'/files/vgb_nho/x.jpg'};\n" + "\n".join(_ham_js(nen_js, x) for x in ("h", "anhNho", "anhNhoThe")) + """
function mo(t){return t.replace(/&#39;/g,"'").replace(/&quot;/g,'"').replace(/&amp;/g,'&');}
function o(t,k){var m=new RegExp(' '+k+'="([^"]*)"').exec(t);return m?mo(m[1]):null;}
var t=anhNhoThe("/files/a 'b.jpg"),anh={src:o(t,'src'),getAttribute:function(k){return o(t,k);}},ra=[anh.src];
anh.onerror=new Function(o(t,'onerror')||'');anh.onerror();ra.push(anh.src,anh.onerror);
process.stdout.write(JSON.stringify({ra:ra,thuong:o(anhNhoThe('/files/c.jpg'),'onerror'),src:o(anhNhoThe('/files/c.jpg'),'src')}));"""
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	la("nhỏ hỏng thì về gốc, không lặp vô hạn", json.loads(r.stdout),
		{"ra": ["/files/vgb_nho/x.jpg", "/files/a 'b.jpg", None], "thuong": None, "src": "/files/c.jpg"})
	quay = (js / "09-tinh-tien-quay.js").read_text(encoding="utf-8")
	la("không còn chỗ tự ghép thẻ ảnh nhỏ", [(nen_js + quay).count("h(anhNho("), quay.count("anhNhoThe(it.img)")], [0, 1])


@ca("v1047 ảnh nhỏ: chỉ nhận tệp nằm thẳng trong /files, đổi ảnh là đổi tên bản nhỏ")
def _ten():
	from vagabond import anh_nho as an
	la("ảnh thường", an.ten_goc("/files/banh mau.PNG"), "banh mau.PNG")
	la("tên mã hoá", an.ten_goc("/files/banh%20mau.jpg?v=1"), "banh mau.jpg")
	for u in ("", None, "/private/files/a.jpg", "https://vi.du/a.jpg", "/files/../site_config.jpg", "/files/%2e%2e%2fa.jpg",
			"/files/con/a.jpg", "/files/a.svg", "/files/a.pdf", "/files/.an.jpg"):
		la("không nhận %r" % (u,), an.ten_goc(u), "")
	a = an.ten_nho("/files/a.jpg", 100, 5)
	dung("đổi mốc sửa, đổi cỡ, đổi ảnh đều ra tên khác", len({a, an.ten_nho("/files/a.jpg", 101, 5), an.ten_nho("/files/a.jpg", 100, 6),
		an.ten_nho("/files/b.jpg", 100, 5)}) == 4)


def _anh(kieu, co, che_do="RGB", mau=(200, 30, 30)):
	from io import BytesIO

	from PIL import Image
	ra = BytesIO()
	Image.new(che_do, co, mau).save(ra, kieu)
	return ra.getvalue()


@ca("v1047 ảnh nhỏ: làm bản thiếu một lần, bỏ qua ảnh hỏng, dọn bản thừa, ảnh gốc giữ nguyên; bảng trả cho app chỉ gồm ảnh đã có bản nhỏ")
def _tao():
	from importlib.util import find_spec
	if not find_spec("PIL"):
		return  # CI thuần không có Pillow; máy làm việc và bench có.
	from io import BytesIO

	from PIL import Image

	from vagabond import anh_nho as an
	with tempfile.TemporaryDirectory() as g:
		tep = os.path.join(g, "public", "files")
		os.makedirs(tep)
		goc = {"to.jpg": _anh("JPEG", (1600, 1200)), "trong.png": _anh("PNG", (900, 900), "RGBA", (0, 0, 0, 0)), "hong.jpg": b"khong phai anh"}
		for ten, b in goc.items():
			with open(os.path.join(tep, ten), "wb") as f:
				f.write(b)
		quyen = {"co": True}
		fr = types.SimpleNamespace(get_site_path=lambda *a: os.path.join(g, *a), has_permission=lambda *a: quyen["co"])
		urls = ["/files/to.jpg", "/files/trong.png", "/files/hong.jpg", "/files/mat.jpg", "/private/files/x.jpg"]
		with um.patch.object(an, "frappe", fr), um.patch.object(an, "_anh_mon", lambda: list(urls)):
			la("chưa có bản nào: bảng rỗng, app dùng ảnh gốc", an.ds(), {})
			la("làm hai, bỏ ảnh hỏng", an.tao_thieu(), (2, 1, 0))
			b = an.ds()
			la("bảng chỉ gồm hai ảnh làm được", sorted(b), ["/files/to.jpg", "/files/trong.png"])
			nho = {u: os.path.join(g, "public", v.lstrip("/")) for u, v in b.items()}
			with Image.open(nho["/files/to.jpg"]) as i:
				la("cạnh dài về 360, giữ tỉ lệ", i.size, (360, 270))
			with Image.open(nho["/files/trong.png"]) as i:
				dung("nền trong thành trắng", min(i.getpixel((5, 5))) > 250)
			la("chạy lại không làm lại", an.tao_thieu()[0], 0)
			del urls[1]
			la("món bỏ ảnh thì dọn bản nhỏ của nó", an.tao_thieu()[2], 1)
			la("còn một", list(an.ds()), ["/files/to.jpg"])
			quyen["co"] = False
			la("người không đọc được món thì không nhận bảng", an.ds(), {})
		for ten, b0 in goc.items():
			with open(os.path.join(tep, ten), "rb") as f:
				la("ảnh gốc %s nguyên" % ten, f.read() == b0, True)
		la("không sót tệp tạm", [t for t in os.listdir(os.path.join(tep, an.THU_MUC)) if t.endswith(".tam")], [])
	dung("thu nhỏ ra nhẹ hẳn", len(an.thu_nho(_anh("PNG", (2000, 2000)))) < 5000 and Image.open(BytesIO(an.thu_nho(_anh("PNG", (50, 40))))).size == (50, 40))


@ca("v1334 ảnh nhẹ trang khách: giữ nền trong, chỉ bày ảnh đã có bản, lỗi thì về ảnh gốc, chỉ dọn bản cũ quá hạn")
def _khach():
	from importlib.util import find_spec

	from vagabond import anh_nho as an
	if not find_spec("PIL"):
		return  # CI thuần không có Pillow; máy làm việc và bench có.
	from PIL import Image
	with tempfile.TemporaryDirectory() as g:
		tep = os.path.join(g, "public", "files")
		os.makedirs(tep)
		for ten, b in {"to.jpg": _anh("JPEG", (1600, 1200)), "trong.png": _anh("PNG", (900, 900), "RGBA", (0, 0, 0, 0)), "hong.jpg": b"x"}.items():
			with open(os.path.join(tep, ten), "wb") as f:
				f.write(b)
		nho, loi = {}, []
		kho = types.SimpleNamespace(get_value=nho.get, set_value=nho.__setitem__)
		fr = types.SimpleNamespace(get_site_path=lambda *a: os.path.join(g, *a), cache=kho, get_traceback=lambda: "",
			log_error=lambda *a, **k: loi.append(a))
		ngoai = "https://content.pancake.vn/a.jpg"
		with um.patch.object(an, "frappe", fr):
			la("chưa trang nào hỏi: không làm, không dọn", an.tao_khach(), (0, 0, 0))
			urls = ["/files/to.jpg", "/files/trong.png", "/files/hong.jpg", ngoai, "", None, "/files/to.jpg"]
			la("lần đầu chưa có bản nhẹ: bảng rỗng", an.cho_khach(urls), {})
			la("làm hai, bỏ ảnh hỏng", an.tao_khach(), (2, 1, 0))
			b = an.cho_khach(urls)
			la("bảng chỉ gồm ảnh đã có bản nhẹ", sorted(b), ["/files/to.jpg", "/files/trong.png"])
			duong = {u: os.path.join(g, "public", v.lstrip("/")) for u, v in b.items()}
			with Image.open(duong["/files/to.jpg"]) as i:
				la("WebP cạnh 800", [i.format, i.size], ["WEBP", (800, 600)])
			with Image.open(duong["/files/trong.png"]) as i:
				la("nền trong còn trong, không thành miếng trắng", i.convert("RGBA").getpixel((5, 5))[3], 0)
			an.cho_khach(["/files/to.jpg"])
			la("món vừa hết bày: chưa dọn", an.tao_khach(), (0, 0, 0))
			cu = os.stat(duong["/files/trong.png"]).st_mtime - an.NGAY_GIU_KHACH * 86400 - 60
			for d in duong.values():
				os.utime(d, (cu, cu))
			la("quá hạn: dọn bản không còn bày, giữ bản đang bày", [an.tao_khach(), os.path.exists(duong["/files/to.jpg"])], [(0, 0, 1), True])
			kho.set_value = lambda *a: (_ for _ in ()).throw(RuntimeError("redis"))
			la("kho nhớ hỏng: bảng rỗng, có ghi lỗi", [an.cho_khach(urls), len(loi)], [{}, 1])


@ca("v1334 trang khách: ảnh nhẹ trước, hỏng về ảnh gốc rồi ảnh nền; khối gợi ý cũng vậy")
def _khach_js():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "anh_nhe_1334.mjs")], capture_output=True, text=True, timeout=60)
	la("node đạt " + (r.stdout + r.stderr)[-600:], r.returncode, 0)


class _Kho:
	"""Redis giả: hạn nhớ theo đồng hồ của ca, khoá nx."""

	def __init__(self, moc):
		self.d, self.moc, self.khoa = {}, moc, set()

	def get_value(self, k, *a, **kw):
		v = self.d.get(k)
		return v[0] if v and v[1] > self.moc[0] else None

	def set_value(self, k, v, expires_in_sec=10 ** 9, **kw):
		self.d[k] = (v, self.moc[0] + expires_in_sec)

	def make_key(self, k):
		return k

	def set(self, k, v, nx=False, ex=None):
		if nx and k in self.khoa:
			return None
		self.khoa.add(k)
		return True


@ca("v1047 Kiểm bánh: bản đếm đơn quá 3,5 phút thì trả ngay và xếp MỘT việc nền đếm lại; Pancake hỏng ở việc nền không làm mất số đang đúng; lượt kéo cũ không đè bản mới")
def _dem_nen():
	import frappe

	from vagabond import dat_banh, kiem_banh, lib
	from vagabond import refill as rf
	moc, keo, xep = [1000.0], [], []
	kho, hn = _Kho(moc), dt.date(2026, 12, 25)
	hong = {"co": False}

	def keo_don(c, k, truong, dau, cuoi):
		keo.append(moc[0])
		if hong["co"]:
			raise RuntimeError("Pancake 403")
		return [{"id": "P-%d" % len(keo)}]
	ngu = types.SimpleNamespace(time=lambda: moc[0])
	with um.patch.object(kiem_banh, "_khoang_unix", lambda d: (d, d), create=True), um.patch.object(kiem_banh, "_keo_don", keo_don, create=True), \
			um.patch.object(dat_banh, "dong_tieu_thu", lambda a, b: [], create=True), um.patch.object(lib, "cfg", lambda: {}, create=True), \
			um.patch.object(lib, "key", lambda c, n: "k", create=True), um.patch.object(frappe, "cache", lambda: kho, create=True), \
			um.patch.object(frappe, "enqueue", lambda ham, **kw: xep.append((ham, kw)), create=True), um.patch.object(rf, "time", ngu):
		la("lượt đầu tự đếm", rf.dem_va_id(hn)[1], ["P-1"])
		moc[0] += rf.TUOI_DEM_LAI
		rf.dem_va_id(hn)
		la("còn mới: không xếp", len(xep), 0)
		moc[0] += 1
		la("quá tuổi: trả ngay bản đang có", [rf.dem_va_id(hn)[1] for _ in range(3)], [["P-1"]] * 3)
		la("không ai phải chờ Pancake", len(keo), 1)
		la("ba lượt đọc chỉ xếp một việc", [(h, k["hn"], k["bd"]) for h, k in xep], [("vagabond.refill.dem_nen", "2026-12-25", "2026-12-25")])
		hong["co"] = True
		rf.dem_nen("2026-12-25", "2026-12-25")
		la("việc nền hỏng: số cũ còn dùng được", rf.dem_va_id(hn)[1], ["P-1"])
		la("và không dựng cờ lỗi làm mất số trên bảng", kho.get_value("vgb_refill_loi"), None)
		hong["co"] = False
		rf.dem_nen("2026-12-25", "2026-12-25")
		la("việc nền xong: bản mới", rf.dem_va_id(hn)[1], ["P-3"])
		moc[0] += rf.GIU_GIAY - 1
		la("bản mới có hạn 5 phút của riêng nó", rf.dem_va_id(hn)[1], ["P-3"])

		# Lượt kéo bắt đầu trước, xong sau một lượt đếm mới hơn: không đè.
		def keo_cham(c, k, truong, dau, cuoi):
			moc[0] += 5
			kho.set_value("vgb_refill_dem:2026-12-25:2026-12-25", {"dem": {}, "ids": ["MOI"], "luc": moc[0]}, expires_in_sec=300)
			return [{"id": "CU"}]
		with um.patch.object(kiem_banh, "_keo_don", keo_cham, create=True):
			rf.dem_nen("2026-12-25", "2026-12-25")
		la("bản mới hơn còn nguyên", rf.dem_va_id(hn)[1], ["MOI"])


@ca("v1047 Kiểm bánh: tab ẩn thì ba vòng hỏi máy chủ đều nghỉ, mở lại thì tải ngay (chạy boot thật)")
def _tab_an():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/kiem_banh_an_1047.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	la("đang xem thì hỏi, ẩn thì thôi, mở lại thì hỏi ngay, đang gõ thì không", json.loads(r.stdout),
		{"hien": ["taiBTP", "taiLai", "dong_bo"], "an": [], "mo_lai": ["taiBTP", "taiLai"], "dang_go": []})
