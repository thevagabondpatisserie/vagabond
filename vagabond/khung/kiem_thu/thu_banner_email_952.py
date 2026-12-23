# -*- coding: utf-8 -*-
"""v952: mỗi loại thư gửi đi có banner chủ đề riêng (anh Việt duyệt 22/12/2026).

Giữ bốn điều:
  1. Mọi chỗ dựng thư đều truyền một mã banner có thật. Thêm loại thư mới mà
     quên banner thì ca này đỏ, không đợi khách mở thư ra mới thấy.
  2. Sổ banner và tệp ảnh trong repo khớp nhau hai chiều.
  3. Thư gửi bằng nút Email của ERPNext: chỉ đụng đúng loại khai trong sổ,
     không gắn hai lần, lỗi thì thư vẫn đi (sự cố 16/08/2026).
  4. Thư đi ngoài không gọi "anh chị" chung chung (anh Việt 21/12/2026).
"""

import ast
import io
import os
import struct
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import thu_banner as bn
from vagabond import thu_khung as tk

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANH = os.path.join(GOI, "public", "images", "thu")
HAM_KHUNG = ("khung", "khung_thuan", "_khung_thu")


def _tep_py():
	for goc, tm, tep in os.walk(GOI):
		tm[:] = [t for t in tm if t not in ("khung", "node_modules", "__pycache__")]
		for t in tep:
			if t.endswith(".py"):
				yield os.path.join(goc, t)


def _loi_goi():
	"""Mọi lời gọi khuôn thư trong app: (tệp, dòng, mã banner hoặc None)."""
	ra = []
	for duong in _tep_py():
		with io.open(duong, encoding="utf-8") as f:
			ma = f.read()
		if "thu_khung" not in ma or os.path.basename(duong) == "thu_khung.py":
			continue
		for nut in ast.walk(ast.parse(ma)):
			if not isinstance(nut, ast.Call) or not isinstance(nut.func, ast.Attribute):
				continue
			if nut.func.attr not in HAM_KHUNG:
				continue
			ds = {k.arg: k.value for k in nut.keywords}
			b = ds.get("banner")
			ra.append((os.path.basename(duong), nut.lineno,
				b.value if isinstance(b, ast.Constant) else ("(biến)" if b is not None else None)))
	return ra


@ca("v952 banner: mọi chỗ dựng thư đều truyền mã banner có thật")
def _():
	ds = _loi_goi()
	dung("quét thấy đủ các chỗ dựng thư", len(ds) >= 18)
	for tep, dong, ma in ds:
		if tep == "nhan_su.py" and ma == "(biến)":
			continue  # _khung_thu chuyển tiếp, mặc định Thông báo nội bộ
		dung("%s:%s có banner" % (tep, dong), ma in bn.BANNER)
	da_dung = {m for _t, _d, m in ds} | set(bn.THEO_CHUNG_TU.values())
	la("banner không loại thư nào dùng (chỉ còn loại do công cụ phát hành dùng)",
		sorted(set(bn.BANNER) - da_dung), ["thong_bao_noi_bo"])


@ca("v952 banner: sổ và tệp ảnh khớp hai chiều, đúng cỡ, không quá nặng")
def _():
	co = {t for t in os.listdir(ANH) if t.startswith("banner-")}
	la("đủ ảnh, không thừa ảnh", co, {bn.tep(m) for m in bn.BANNER})
	for t in co:
		with io.open(os.path.join(ANH, t), "rb") as f:
			dau = f.read(24)
		la("%s cỡ 1200x524" % t, struct.unpack(">II", dau[16:24]), (1200, 524))
		dung("%s dưới 120 KB" % t, os.path.getsize(os.path.join(ANH, t)) < 120 * 1024)
	try:
		bn.tep("khong_co")
	except ValueError:
		pass
	else:
		dung("mã lạ phải báo lỗi", False)


@ca("v952 banner: thư có banner thay dải logo và tiêu đề lớn, tiêu đề còn ở dòng xem trước")
def _():
	for ma in bn.BANNER:
		t = tk.khung_thuan("Tiêu đề <thử>", tk.doan("Thân"), goc_anh="https://app.x", banner=ma)
		dung("%s đúng ảnh" % ma, 'src="https://app.x/assets/vagabond/images/thu/banner-%s.png"' % ma in t)
		dung("%s có chữ thay ảnh" % ma, 'alt="%s - The Vagabond' % bn.BANNER[ma][1] in t)
		dung("%s có màu dự phòng" % ma, 'bgcolor="%s"><img' % bn.mau(ma)[0] in t)
		dung("%s bỏ dải logo cũ" % ma, "dau.png" not in t)
		la("%s tiêu đề chỉ ở dòng xem trước" % ma, t.count("Tiêu đề &lt;thử&gt;"), 1)
		dung("%s dòng xem trước ẩn" % ma, 'mso-hide:all">Tiêu đề &lt;thử&gt;' in t)


def _thu_desk(**them):
	d = {"reference_doctype": "Purchase Order", "sent_or_received": "Sent", "communication_medium": "Email",
		"communication_type": "Communication", "content": "<p>Kính gửi</p>"}
	d.update(them)
	return d


@ca("v952 banner thư Desk: chỉ đụng loại khai trong sổ, thư gửi đi, qua email")
def _():
	la("đơn mua", bn.banner_cho(_thu_desk()), "don_mua_hang")
	la("yêu cầu báo giá", bn.banner_cho(_thu_desk(reference_doctype="Request for Quotation")), "yeu_cau_bao_gia")
	la("thư nhận về", bn.banner_cho(_thu_desk(sent_or_received="Received")), "")
	la("cuộc gọi", bn.banner_cho(_thu_desk(communication_medium="Phone")), "")
	la("ghi chú tự động", bn.banner_cho(_thu_desk(communication_type="Automated Message")), "")
	for dt in ("Supplier", "Sales Invoice", "User", "", None):
		la("không đụng %s" % dt, bn.banner_cho(_thu_desk(reference_doctype=dt)), "")


@ca("v952 banner thư Desk: giữ nguyên thân, chữ thường giữ xuống dòng, không gắn hai lần")
def _():
	mot = bn.gan_dau("<p>Kính gửi</p>", "don_mua_hang", "https://app.x")
	dung("thân còn nguyên ở cuối", mot.endswith("<p>Kính gửi</p>"))
	la("gắn lần hai không đổi", bn.gan_dau(mot, "don_mua_hang", "https://app.x"), mot)
	dung("chữ thường", bn.gan_dau("Dòng 1 & 2\nDòng 3", "don_mua_hang").endswith("Dòng 1 &amp; 2<br>Dòng 3"))
	dung("thân rỗng không vỡ", bn.gan_dau(None, "don_mua_hang").endswith("</table>"))


class _Doc(dict):
	"""Đủ giống Document: đọc bằng get, ghi bằng thuộc tính."""
	def __setattr__(self, ten, gia_tri):
		self[ten] = gia_tri


@ca("v952 banner thư Desk: lỗi hoặc thiếu địa chỉ ảnh thì thư vẫn đi nguyên bản")
def _():
	d = _Doc(_thu_desk())
	with um.patch.object(tk, "goc_anh", lambda: "https://app.x"):
		bn.gan_thu_desk(d)
	dung("đường thường có banner", "banner-don_mua_hang.png" in d["content"])
	d = _Doc(_thu_desk())
	with um.patch.object(tk, "goc_anh", lambda: ""):
		bn.gan_thu_desk(d)
	la("không có địa chỉ ảnh", d["content"], "<p>Kính gửi</p>")
	d = _Doc(_thu_desk())

	def hong(*a, **k):
		raise RuntimeError("giả lập")

	import frappe
	with um.patch.object(tk, "goc_anh", lambda: "https://app.x"), um.patch.object(bn, "gan_dau", hong), \
			um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), \
			um.patch.object(frappe, "get_traceback", lambda: "", create=True):
		bn.gan_thu_desk(d)
	la("lỗi thì thân nguyên", d["content"], "<p>Kính gửi</p>")


@ca("v952 khuôn thư và banner nạp được trên máy không có Frappe")
def _():
	import subprocess
	import sys
	k = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.modules['frappe'] = None\n"
		"from vagabond import thu_khung as t; print(len(t.khung_thuan('x', 'y', banner='hop_dong')) > 500)"],
		cwd=os.path.dirname(GOI), capture_output=True, text=True)
	la("dựng được thư", (k.stdout.strip(), k.stderr[-300:]), ("True", ""))


@ca("v952 thư mẫu: gửi thử được đủ mọi banner, không còn gọi anh chị chung chung")
def _():
	thay = set()
	for ma, _ten, _c in tk.MAU_THU:
		html = tk.khung_thuan("x", tk._than_mau(ma), banner=tk.BANNER_MAU.get(ma, "thong_bao_noi_bo"))
		thay |= {b for b in bn.BANNER if bn.tep(b) in html}
		dung("%s không ghi anh chị" % ma, "anh chị" not in html.lower())
	la("đủ mọi banner", thay, set(bn.BANNER))
	from vagabond import dat_ban_thu as db
	d = {"ten": "Lan", "ngay": "2026-12-24", "gio": "15:30", "so_khach": 4, "co_so": "D1", "dia_chi": "9 Trần Cao Vân"}
	for t in (db.thu_xac_nhan(d), db.thu_huy(d, "Kín bàn")):
		dung("thư đặt bàn không ghi anh chị", "anh chị" not in t.lower())
		dung("thư đặt bàn còn đủ giờ", "15:30" in t)
