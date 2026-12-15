# -*- coding: utf-8 -*-
"""v821 (anh Việt chọn C + A 15/12/2026): mời khách thêm ngày sinh, tích nhận tin Zalo để
nhận quà sinh nhật The Vagabond Club.

C: giỏ hàng có ô ngày, tháng sinh người đặt (không bắt buộc). Máy chủ ghi vào hồ sơ khách
   theo số người đặt SAU khi đơn đã lưu, chỉ khi hồ sơ chưa có ngày sinh (số người đặt
   chưa xác minh như trang thành viên nên không ghi đè), lỗi không làm hỏng đơn.
A: banner kiểu "Mời vào Club" (chữ, không ảnh) ở trình biên tập; bấm mở /thanh-vien#ho-so.

Ca dưới chạy THẬT noi_dung_web.chuan_hoa, in_san_web._khoi_vi_tri, thanh_vien.sinh_nhat_tu_don,
thanh_vien.ghi_sinh_nhat_tu_don (Frappe giả) và don_hang.tao_don (môi trường giả của bộ ca
v367). Phần vẽ trên trang chạy bằng node: hanh_vi/moi_club_821.mjs. Dữ liệu đều giả.
"""
import copy
import datetime
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
# thanh_vien nạp frappe.rate_limiter ở đầu tệp: Frappe giả không có, đặt bản rỗng như thu_club_658.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda *a, **k: (lambda f: f)

from vagabond import noi_dung_web as nw  # noqa: E402
from vagabond import thanh_vien as tv  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HN = datetime.date(2026, 12, 15)


def _nd(*khoi):
	nd = copy.deepcopy(nw.MAC_DINH)
	nd["khoi"].extend(copy.deepcopy(list(khoi)))
	return nd


def _mc(**k):
	m = {"id": "moi-club", "loai": "banner", "kieu": "moi_club", "vi_tri": "dau_trang", "hien": True, "tieu_de": "Mời thêm ngày sinh",
		"nhan": "The Vagabond Club", "noi_dung": "Thêm ngày sinh, nhận quà sinh nhật theo hạng", "nut": "Nhận quà",
		"lien_ket": "/thanh-vien#ho-so", "bat_dau": "", "ket_thuc": ""}
	m.update(k)
	return m


def _loi(nd):
	try:
		nw.chuan_hoa(nd)
	except (ValueError, TypeError) as e:
		return str(e)
	return ""


@ca("v821 lời mời Club: không cần ảnh; bật hiện phải có câu mời; chỉ Đầu trang, Giỏ hàng (Codex #784: biên nhận Đặt xong không vẽ lời mời); kiểu lạ bị chặn")
def _kiem_moi_club():
	for cho in ("dau_trang", "gio_hang"):
		la("nhận chỗ " + cho, _loi(_nd(_mc(vi_tri=cho))), "")
	dung("chặn trang thành viên", "lời mời Club" in _loi(_nd(_mc(vi_tri="club"))))
	dung("chặn Đặt xong (biên nhận chỉ vẽ banner ảnh)", "lời mời Club" in _loi(_nd(_mc(vi_tri="dat_xong"))))
	dung("chặn chỗ lạ", "lời mời Club" in _loi(_nd(_mc(vi_tri="today"))))
	la("bật mà câu mời trống thì chặn", _loi(_nd(_mc(noi_dung="  "))), "Viết câu mời trước khi bật hiện trên web.")
	la("đang ẩn thì chưa cần câu mời (lưu nháp)", _loi(_nd(_mc(noi_dung="", hien=False))), "")
	dung("kiểu lạ bị chặn", "Kiểu banner không đúng" in _loi(_nd(_mc(kieu="video"))))
	dung("kiểu sai loại dữ liệu bị chặn", _loi(_nd(_mc(kieu=1))) != "")
	dung("link ngoài không an toàn bị chặn như banner ảnh", _loi(_nd(_mc(lien_ket="javascript:alert(1)"))) != "")
	dung("kiểu chỉ dùng cho banner", "Kiểu chỉ dùng cho banner" in _loi(_nd({"id": "tb", "loai": "thong_bao", "kieu": "moi_club",
		"hien": True, "vi_tri": "dau_trang", "tieu_de": "x"})))


@ca("v821 banner ảnh cũ giữ nguyên luật: không có kiểu hoặc kiểu trống vẫn bắt buộc ảnh; trang thành viên chỉ nhận banner ảnh")
def _banner_anh_giu():
	anh = {"id": "bn", "loai": "banner", "vi_tri": "club", "hien": True, "tieu_de": "Ảnh", "anh": "/files/a.png", "lien_ket": "/thanh-vien"}
	la("banner ảnh không có trường kiểu", _loi(_nd(anh)), "")
	la("banner ảnh kiểu trống", _loi(_nd(dict(anh, kieu=""))), "")
	la("banner ảnh thiếu ảnh vẫn chặn", _loi(_nd(dict(anh, anh=""))), "Tải ảnh banner trước khi bật hiện trên web.")
	nd = nw.chuan_hoa(_nd(dict(anh), _mc(id="mc-tv", vi_tri="dau_trang")))
	la("banner_hien ở trang thành viên chỉ trả banner ảnh", [b["id"] for b in nw.banner_hien(nd, "club", str(HN))], ["bn"])
	# Đổi kiểu từ Ảnh sang Mời vào Club trên trình biên tập còn sót ô ảnh cũ: vẫn không thành banner ảnh.
	nd2 = nw.chuan_hoa(_nd(_mc(id="mc-sot", anh="/files/cu.png")))
	la("lời mời còn sót ảnh cũ không vào banner_hien", nw.banner_hien(nd2, "dau_trang", str(HN)), [])


@ca("v821 in sẵn trang: lời mời Club không in sẵn (máy khách quyết ẩn), banner ảnh cùng chỗ vẫn in")
def _in_san():
	from vagabond import in_san_web as isw

	anh = {"id": "bn-dau", "loai": "banner", "vi_tri": "dau_trang", "hien": True, "tieu_de": "Ảnh", "anh": "/files/a.png", "lien_ket": "/thanh-vien"}
	nd = nw.chuan_hoa(_nd(_mc(), anh))
	ra = isw._khoi_vi_tri(nd, "dau_trang", datetime.datetime(2026, 12, 15, 9, 0))
	html = "".join(ra) if isinstance(ra, list) else str(ra)
	dung("có banner ảnh", 'data-khoi="bn-dau"' in html)
	dung("không có lời mời", 'data-khoi="moi-club"' not in html and "Thêm ngày sinh" not in html)
	nd2 = nw.chuan_hoa(_nd(_mc(id="mc-sot", anh="/files/cu.png")))
	html2 = "".join(isw._khoi_vi_tri(nd2, "dau_trang", datetime.datetime(2026, 12, 15, 9, 0)) or [])
	dung("lời mời còn sót ảnh cũ vẫn không in sẵn", 'data-khoi="mc-sot"' not in html2 and "cu.png" not in html2)


@ca("v821 ngày sinh từ giỏ hàng (phép thuần): đủ hai ô thì ghi; thiếu, sai, đã có ngày sinh thì không")
def _sinh_nhat_thuan():
	la("5/12", tv.sinh_nhat_tu_don("5", "12", None, HN), datetime.date(tv.NAM_AN, 12, 5))
	la("29/02 nhận (năm nhuận)", tv.sinh_nhat_tu_don("29", "2", None, HN), datetime.date(tv.NAM_AN, 2, 29))
	la("số nguyên cũng nhận", tv.sinh_nhat_tu_don(7, 3, None, HN), datetime.date(tv.NAM_AN, 3, 7))
	for ten, d, m in (("31/04", "31", "4"), ("thiếu tháng", "5", ""), ("thiếu ngày", "", "5"), ("tháng 13", "1", "13"),
			("chữ", "a", "1"), ("kiểu lạ", {"x": 1}, [1]), ("trống", "", "")):
		la("không ghi: " + ten, tv.sinh_nhat_tu_don(d, m, None, HN), None)
	la("hồ sơ đã có ngày sinh: không ghi đè", tv.sinh_nhat_tu_don("5", "12", datetime.date(1990, 1, 2), HN), None)
	la("hồ sơ có ngày sinh dạng chuỗi: không ghi đè", tv.sinh_nhat_tu_don("5", "12", "1990-01-02", HN), None)


class _Db:
	def __init__(self, cu):
		self.cu, self.doc, self.ghi = cu, [], []

	def get_value(self, dt, ten, truong, for_update=False, **k):
		self.doc.append((dt, ten, truong, for_update))
		return self.cu

	def set_value(self, dt, ten, truong, gia_tri=None, update_modified=True):
		self.ghi.append((dt, ten, truong, gia_tri))


def _ghi(cu, ngay="5", thang="12", ma="KH-GIA-1"):
	db = _Db(cu)
	goi = []
	with um.patch.object(tv.frappe, "db", db), um.patch.object(tv, "_hom_nay", lambda: HN), \
			um.patch("vagabond.nhap_khach.khach_cho_don", lambda sdt, ten="", nguon="": (goi.append((sdt, ten)), ma)[1]):
		kq = tv.ghi_sinh_nhat_tu_don("0900000001", "Khách Giả", ngay, thang, "DW-GIA-1")
	return kq, db, goi


@ca("v821 ghi ngày sinh từ đơn: tìm khách theo số người đặt, đọc ngày sinh SAU khoá dòng, chỉ ghi khi trống")
def _ghi_sinh_nhat():
	kq, db, goi = _ghi(None)
	la("kết quả", (kq["ok"], kq["khach"]), (1, "KH-GIA-1"))
	la("tìm đúng số, tên", goi, [("0900000001", "Khách Giả")])
	la("đọc có khoá dòng", db.doc, [("Customer", "KH-GIA-1", "vgb_sinh_nhat", True)])
	la("ghi đúng ô", db.ghi, [("Customer", "KH-GIA-1", "vgb_sinh_nhat", datetime.date(tv.NAM_AN, 12, 5))])
	kq, db, _ = _ghi(datetime.date(1990, 1, 2))
	la("đã có ngày sinh: không ghi", (kq["ok"], kq["ly_do"], db.ghi), (0, "da_co_ngay_sinh", []))
	kq, db, goi = _ghi(None, ngay="31", thang="4")
	la("ngày sai: không tìm khách, không ghi", (kq["ok"], goi, db.ghi), (0, [], []))
	kq, db, _ = _ghi(None, ma="")
	la("không gắn được khách: không ghi", (kq["ok"], kq["ly_do"], db.ghi), (0, "khong_gan_duoc_khach", []))


@ca("v821 đơn web: có ngày sinh thì ghi SAU khi đơn đã lưu; không gửi, gửi sai kiểu thì không gọi; lỗi ghi không hỏng đơn")
def _tao_don():
	from vagabond.khung.kiem_thu import thu_crm_dot2_617 as t617
	from vagabond.khung.kiem_thu import thu_don_web_367 as t367

	def chay(_loi=False, **them):
		vet, tao_don = t367._moi_truong_tao_don(lambda v: t367._Tra(200, {"data": {"id": "91500"}}))
		goi = []

		def ghi(sdt, ten, ngay, thang, ma):
			vet.su.append("sinh_nhat")
			goi.append((sdt, ten, ngay, thang, ma))
			if _loi:
				raise RuntimeError("hỏng sổ")
			return {"ok": 1}

		with t617._khach_ca(None), um.patch.object(tv, "ghi_sinh_nhat_tu_don", ghi):
			r = tao_don(t367._don(**them))
		return vet, goi, r

	vet, goi, r = chay(sinh_nhat={"ngay": "5", "thang": "12"})
	la("ghi đúng số, tên, ngày, tháng, mã đơn", goi, [("0931224334", "Nguyễn Văn An", "5", "12", "DW-2609-00001")])
	dung("ghi sau khi bản ghi đơn đã commit", vet.su.index("sinh_nhat") > vet.su.index("commit") > vet.su.index("ghi"))
	la("đơn vẫn có biên nhận", r.get("ok"), 1)
	for ten, them in (("không gửi", {}), ("null", {"sinh_nhat": None}), ("chuỗi", {"sinh_nhat": "5/12"}),
			("hai ô trống", {"sinh_nhat": {"ngay": "", "thang": ""}})):
		_, goi, r = chay(**them)
		la("không gọi ghi: " + ten, (goi, r.get("ok")), ([], 1))
	vet, goi, r = chay(_loi=True, sinh_nhat={"ngay": "5", "thang": "12"})
	la("lỗi ghi: đơn vẫn xong", r.get("ok"), 1)
	dung("lỗi ghi: lùi phần ghi, ghi Error Log", "rollback" in vet.su[vet.su.index("sinh_nhat"):] and
		"Vagabond: ghi ngày sinh từ đơn web" in vet.log)
	dung("vẫn gọi Pancake", "post" in vet.su)


@ca("v821 chạy thật lời mời Club trên trang đặt bánh (Vue) và phép kiểm ngày sinh ở giỏ hàng trong node")
def _vue():
	r = subprocess.run(["node", os.path.join(GOC, "vagabond", "khung", "kiem_thu", "hanh_vi", "moi_club_821.mjs")],
		capture_output=True, text=True, timeout=120, cwd=GOC)
	la("moi_club_821.mjs chạy xanh", (r.returncode, (r.stderr or "")[-600:]), (0, ""))


@ca("v821 Codex #784: chỗ đặt lời mời Club trên trình biên tập trùng máy chủ, không có Đặt xong (biên nhận chỉ vẽ banner ảnh)")
def _cho_moi_club_dong_bo():
	import os
	import re
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	js = open(os.path.join(goc, "public", "web_order", "bien-tap-moi.js"), encoding="utf-8").read()
	m = re.findall(r"const CHO_MOI_CLUB = \[([^\]]*)\];", js)
	la("đúng một khai báo CHO_MOI_CLUB", len(m), 1)
	la("trình biên tập trùng noi_dung_web.VI_TRI_MOI_CLUB", tuple(re.findall(r"'([a-z_]+)'", m[0])), nw.VI_TRI_MOI_CLUB)
	dung("không có dat_xong", "dat_xong" not in nw.VI_TRI_MOI_CLUB)
