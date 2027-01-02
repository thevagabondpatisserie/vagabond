"""v1060 một khách nhắn nhiều kênh chung một khung chat (anh Việt 25/12/2026).

Bẫy phải giữ:
  - danh sách một dòng mỗi khách nhưng lọc Chưa trả lời hay lọc một kênh KHÔNG được làm mất khách, số trên chip bằng số dòng;
  - khách lẻ dùng chung và hội thoại chưa nối hồ sơ không bao giờ gom với nhau;
  - trả lời đi đúng kênh đang chọn, tin vừa gửi không biến mất khi đổi kênh;
  - QR chỉ đi ra kênh của cùng khách với đơn.
Câu SQL thật chạy trên sqlite, màn chat chạy thật trong node. Dữ liệu giả.
"""

import json
import os
import re
import sqlite3
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, gia_lap, la

frappe = gia_lap()

from vagabond import gop_kenh as g  # noqa: E402
from vagabond import hop_thu_khach as hk  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
GOP = "Khách lẻ Online"

# name, khach, kenh, cho_tra_loi, tin_cuoi_luc
DONG = [
	("FB1", "KH-1", "facebook", 1, "2026-12-25 10:00:00"),
	("IG1", "KH-1", "instagram", 0, "2026-12-25 10:05:00"),
	("ZL1", "KH-1", "zalo", 1, "2026-12-25 10:05:00"),
	("FB2", None, "facebook", 1, "2026-12-25 09:00:00"),
	("FB3", "", "facebook", 0, "2026-12-25 09:01:00"),
	("FB4", GOP, "facebook", 1, "2026-12-25 08:00:00"),
	("ZL4", GOP, "zalo", 1, "2026-12-25 08:01:00"),
	("IG5", "KH-5", "instagram", 0, "2026-12-25 07:00:00"),
]


def _khach_hang_gia():
	"""khach_hang nạp ban_hang (cần requests, CI không có): thay cả mô đun (như ca v771)."""
	gia = types.ModuleType("vagabond.khach_hang")
	gia.la_khach_gop = lambda ma: not ma or ma == GOP
	return um.patch.dict(sys.modules, {"vagabond.khach_hang": gia})


def _db():
	db = sqlite3.connect(":memory:")
	db.execute("create table `tab%s` (name text, khach text, kenh text, cho_tra_loi int, tin_cuoi_luc text)" % hk.DT_HT)
	db.executemany("insert into `tab%s` values (?,?,?,?,?)" % hk.DT_HT, DONG)
	return db


def _chay(db, q, ts):
	"""Đổi %s của MariaDB sang ? của sqlite, bộ giá trị trải ra như pymysql."""
	ra, gt = [], []
	for manh, x in zip(re.split(r"%s", q), list(ts) + [None]):
		ra.append(manh)
		if x is None:
			break
		if isinstance(x, tuple):
			ra.append("(" + ",".join("?" * len(x)) + ")")
			gt.extend(x)
		else:
			ra.append("?")
			gt.append(x)
	return db.execute("".join(ra), gt).fetchall()


@ca("v1060 danh sách: mỗi khách một dòng, khách lẻ dùng chung và chat chưa nối giữ riêng, lọc không làm mất khách, số đếm bằng số dòng")
def _mot_dong():
	db = _db()
	mong = {
		"": (["ZL1", "FB3", "FB2", "ZL4", "FB4", "IG5"], ()),
		"h.cho_tra_loi = %s": (["ZL1", "FB2", "ZL4", "FB4"], (1,)),
		"h.kenh = %s": (["FB1", "FB3", "FB2", "FB4"], ("facebook",)),
		"h.cho_tra_loi = %s and h.kenh = %s": (["IG1", "IG5"], (0, "instagram")),
	}
	for w, (ds, p) in mong.items():
		w = w or "1 = 1"
		q = "select h.name from `tab%s` h where %s order by h.tin_cuoi_luc desc, h.name desc" % (hk.DT_HT, g.dk_mot_dong(w, hk.DT_HT))
		la("dòng: " + w, [r[0] for r in _chay(db, q, p + ((GOP,),) + p)], ds)
		dem = _chay(db, "select %s from `tab%s` h where %s" % (g.DEM, hk.DT_HT, w), ((GOP,),) + p)
		la("số đếm: " + w, dem[0][0], len(ds))


@ca("v1060 kênh trả lời khi mở: kênh khách nhắn gần nhất còn nhắn được; hết giờ cả thì kênh gần nhất; chưa nhắn thì giữ nguyên")
def _chon():
	def k(ht, luc, mo=1, bat=1):
		return {"ht": ht, "khach_nhan_cuoi": luc, "mo": mo, "gui_bat": bat}
	la("gần nhất", g.chon_tra_loi([k("A", "2026-12-25 10:00"), k("B", "2026-12-25 11:00")], "A"), "B")
	la("gần nhất đã hết giờ", g.chon_tra_loi([k("A", "2026-12-25 10:00"), k("B", "2026-12-25 11:00", mo=0)], "B"), "A")
	la("gần nhất chưa bật gửi: vẫn đứng ở đó", g.chon_tra_loi([k("A", "2026-12-25 10:00"), k("B", "2026-12-25 11:00", bat=0)], "A"), "B")
	la("hết giờ: bỏ qua kênh chưa bật gửi", g.chon_tra_loi([k("A", "2026-12-25 09:00"), k("B", "2026-12-25 11:00", mo=0), k("C", "2026-12-25 10:00", bat=0)], "B"), "A")
	la("không kênh nào nhắn được", g.chon_tra_loi([k("A", "2026-12-25 10:00", mo=0), k("B", "2026-12-25 11:00", mo=0)], "A"), "B")
	la("khách chưa nhắn", g.chon_tra_loi([k("A", ""), k("B", "")], "A"), "A")


@ca("v1060 nhóm: khách lẻ dùng chung, chưa nối thì chỉ một mình; QR chỉ ra kênh của cùng khách với đơn")
def _nhom():
	theo = {"KH-1": ["FB1", "IG1"]}
	khach = {"FB1": "KH-1", "IG1": "KH-1", "FB4": GOP, "ZL4": GOP, "FB2": None}

	def get_all(dt, filters=None, **k):
		return [x for x in theo.get(filters["khach"], []) if x != filters["name"][1]]

	with _khach_hang_gia(), um.patch.object(frappe, "get_all", get_all, create=True), \
			um.patch.object(frappe, "db", Doi(get_value=lambda dt, ht, cot, **k: khach.get(ht) if isinstance(cot, str) else None), create=True):
		la("cùng khách", g.nhom_cua("IG1"), ["IG1", "FB1"])
		la("khách lẻ dùng chung", g.nhom_cua("FB4"), ["FB4"])
		la("chưa nối", g.nhom_cua("FB2"), ["FB2"])
		d = Doi(hoi_thoai="FB1")
		la("QR ra kênh đang trả lời", g.ht_gui(d, "IG1"), "IG1")
		la("QR không sang khách khác", g.ht_gui(d, "FB2"), "FB1")
		la("không gửi kênh", g.ht_gui(d, ""), "FB1")


@ca("v1060 màn chat chạy thật trong node: chọn kênh, đổi kênh giữ chữ đang gõ, khách nhắn kênh khác thì theo, thanh Gộp")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "gop_kenh_1060.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.returncode), (None, 0))
	la("mở: kênh khách vừa nhắn, đủ tin ba kênh", kq["mo"], {"ht": "IG", "bao_man": ["IG"], "chip": 3, "bat": ["IG"], "tin": [1, 1, 1], "nhan": 3})
	la("đổi kênh giữ chữ", kq["doi"], {"ht": "ZL", "bat": ["ZL"], "chu": "Dạ em gửi"})
	la("gửi đúng kênh", kq["gui"], {"ht": ["ZL"], "hien": 1})
	la("khách nhắn kênh khác: chờ gửi xong mới theo", kq["theo_khach"], {"truoc": "ZL", "hien_truoc": 1, "sau": "FB", "bat": ["FB"], "bao": 1, "hien": 1, "nhip_sau": ["FB", 1]})
	la("Sales tự chọn thì giữ", kq["tu_chon"], ["ZL", "ZL"])
	la("kênh chưa nhắn được: chỉ báo một lần", kq["kenh_dong"], ["ZL", 1, 1])
	la("đổi kênh giữa lúc gửi: tin không mất", kq["dang_di"], {"ht": "FB", "giua": 1, "xong": 1})
	la("bấm hai kênh liền nhau", kq["bam_lien"], "ZL")
	la("Gộp", kq["gop"], {"ten": True, "chip": 0, "goi": ["gop", "mo"], "gui": {"ht": "A1", "khach": "KH-1"}, "con": False})
	la("Không phải", kq["khong_phai"], ["khong_gop", {"ht": "A2"}])
	la("dòng có biểu tượng kênh khác", kq["dong"], True)
	la("mỗi dòng: trạng thái và một nhãn", kq["nhan"], [["Chưa trả lời", "Trợ lý đã soạn"], ["Chưa trả lời", "Khiếu nại"], ["Chưa trả lời", "Hỏi mua"], ["Chưa trả lời"], ["Chưa trả lời", "Lên đơn"]])
	la("chấm số tin mới", kq["cham"], ["3", False, "99+"])
	la("hàng nút: máy tính, điện thoại, kênh chưa bật gửi", kq["nut"], ["mau mon menu form qr", "mau mon menu don form qr", "mau- mon- menu- don form- qr-"])
	la("gõ / ra câu mẫu", kq["cau"], {"tat_ca": 3, "loc": ["Phí giao*", "Giờ giao"], "xuong": ["Phí giao", "Giờ giao*"], "ve_lai": 2,
		"chen": ["Dạ tiệm giao tới 19h ạ.", 0, 0], "khong_khop": ["/xyz", 0], "esc": False, "gui_sau_esc": 1, "giua_cau": False})
	la("khách chờ tiếp theo", kq["cho"], {"chu": "Khách chờ tiếp theo (2)", "sang": ["B2"], "muon": ["B2"], "khong": False, "nhip": True, "het": [1, False]})


@ca("v1060 khách chờ tiếp theo: người chờ lâu nhất, một khách nhiều kênh tính một, chưa trả lời mà bấm thì sang người kế, hết hàng thì vòng lại")
def _khach_cho():
	from vagabond.khach_cho import chon

	def x(ht, tu, khach=""):
		return {"ht": ht, "khach": khach, "tu": "2026-12-25 " + tu}
	ds = [x("A", "10:00"), x("B", "09:00", "KH-1"), x("B2", "11:00", "KH-1"), x("C", "09:30"), x("D", "12:00")]
	la("đã trả lời xong khách đang mở", chon(ds, ["Z"]), "B")
	la("đang mở B, chưa trả lời", chon(ds, ["B2", "B"]), "C")
	la("đang mở A", chon(ds, ["A"]), "D")
	la("cuối hàng: vòng lại", chon(ds, ["D"]), "B")
	la("chỉ còn chính khách này", chon([x("B", "09:00", "KH-1"), x("B2", "11:00", "KH-1")], ["B"]), None)
	la("không còn ai", chon([], ["B"]), None)


@ca("v1060 khách chưa được trả lời còn giờ nhắn thì luôn trong danh sách, dù tin cuối quá khoảng ngày; đã trả lời hay hết giờ thì theo ngày")
def _khong_sot():
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, luu_tru int, tin_cuoi_luc text, cho_tra_loi int, han_nhan text, kenh text default 'zalo', chu_rieng text, cho_nhac int default 0)")
	db.executemany("insert into h (name, luu_tru, tin_cuoi_luc, cho_tra_loi, han_nhan) values (?,?,?,?,?)", [
		("moi", 0, "2026-12-25 09:00:00", 0, "2026-12-26 09:00:00"),
		("zalo_cho", 0, "2026-12-22 09:00:00", 1, "2026-12-29 09:00:00"),
		("zalo_xong", 0, "2026-12-22 09:00:00", 0, "2026-12-29 09:00:00"),
		("het_gio", 0, "2026-12-22 09:00:00", 1, "2026-12-23 09:00:00"),
		("da_cat", 1, "2026-12-22 09:00:00", 1, "2026-12-29 09:00:00")])
	w, p = hk.t.dk_loc("", "", 1, "", "", "2026-12-25 10:00:00")
	w = w.replace("date_sub(%s, interval %s day)", "datetime(%s, '-' || %s || ' day')").replace("ifnull(h.luu_tru, 0)", "h.luu_tru")
	la("Hôm nay", sorted(r[0] for r in _chay(db, "select h.name from h where " + w, tuple(p))), ["moi", "zalo_cho"])
