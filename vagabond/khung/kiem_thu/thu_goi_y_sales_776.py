# -*- coding: utf-8 -*-
"""v776: Gợi ý cho Sales, loại chat và tự điền nháp đơn trong Chat tư vấn khách (anh Việt 10/12/2026).

Ca chốt:
  - phần thuần: ánh xạ chủ đề cũ sang loại chat, đọc phần Sales trong JSON mô hình (chỉ việc
    trong danh sách cho phép, mã món có thật, câu mẫu có thật, bỏ câu có số tài khoản), việc
    cuối cùng hiện cho Sales, trần lượt tự đọc chừa lượt bấm tay, kết quả về muộn không đè;
  - cửa máy chủ (nguồn giả): giành lượt dưới khoá chỉ một lần, kết quả cũ không đè kết quả mới,
    loại Sales chọn tay giữ nguyên, Khiếu nại chặn tự gửi, nháp lưu chồng hai máy báo xung đột;
  - màn hình chạy thật trong node (hanh_vi/goi_y_sales_776.js).

Mọi tên, số, mã món trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import goi_y_sales_thuan as G  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402


def _tra(**k):
	d = {"ten": "", "sdt": "", "mon": [], "loai": "", "tom_tat": "", "viec": []}
	d.update(k)
	return "Kết quả:\n" + json.dumps(d, ensure_ascii=False)


@ca("v776 loại chat: năm loại, ánh xạ rõ từ chủ đề cũ của trợ lý soạn câu, chủ đề lạ là Khác")
def _loai():
	la("năm loại", list(G.LOAI_CHAT), ["Hỏi mua", "Chốt đơn", "Khiếu nại", "Hỏi thông tin", "Khác"])
	la("ánh xạ chủ đề", {c: G.loai_tu_chu_de(c) for c in ("hoi_gia", "hoi_vi", "gio_giao", "chao_hoi", "dat_don", "khieu_nai", "khac")},
		{"hoi_gia": "Hỏi mua", "hoi_vi": "Hỏi mua", "gio_giao": "Hỏi thông tin", "chao_hoi": "Khác", "dat_don": "Chốt đơn",
			"khieu_nai": "Khiếu nại", "khac": "Khác"})
	la("chủ đề lạ hay rỗng", [G.loai_tu_chu_de("xyz"), G.loai_tu_chu_de(None)], ["Khác", "Khác"])
	la("mã mô hình và tên loại", [G.chu_loai("khieu_nai"), G.chu_loai("Chốt đơn"), G.chu_loai("HOI_MUA"), G.chu_loai("lạ")],
		["Khiếu nại", "Chốt đơn", "Hỏi mua", ""])
	la("mỗi loại có giải thích và màu", sorted(set(G.GIAI_THICH_LOAI) & set(G.MAU_LOAI)), sorted(G.LOAI_CHAT))
	la("Khiếu nại màu đỏ", G.MAU_LOAI["Khiếu nại"], "do")


@ca("v776 đọc phần Sales: chỉ việc cho phép, món có thật, câu mẫu có thật, không số tài khoản, tối đa 3 việc")
def _doc():
	gy = G.doc_goi_y(_tra(loai="chot_don", tom_tat="  Chị đặt 2 bánh,\n giao 24/12.  ", viec=[
		{"ma": "gui_mon", "mon": ["M1", "M9"]}, {"ma": "mo_tao_don"}, {"ma": "xoa_don"}, {"ma": "hoi_thieu", "cau": "Dạ chị cho em xin địa chỉ ạ."},
		{"ma": "gui_mon", "mon": ["M2"]}, {"ma": "cau_mau", "ten": "Chào khách"}, {"ma": "gui_qr"}]),
		{"M1", "M2"}, ["Chào khách"], t.so_tai_khoan_trong)
	la("loại", gy["loai"], "Chốt đơn")
	la("tóm tắt gọn khoảng trắng", gy["tom_tat"], "Chị đặt 2 bánh, giao 24/12.")
	la("việc: bỏ mo_tao_don do mô hình đưa, bỏ việc lạ, mỗi loại một lần, món lạ bỏ, tối đa 3",
		gy["viec"], [{"ma": "gui_mon", "mon": ["M1"]}, {"ma": "hoi_thieu", "cau": "Dạ chị cho em xin địa chỉ ạ."},
			{"ma": "cau_mau", "ten": "Chào khách"}])
	gy = G.doc_goi_y(_tra(viec=[{"ma": "cau_mau", "ten": "Câu không có"}, {"ma": "gui_mon", "mon": ["M9"]}, {"ma": "hoi_thieu", "cau": "Hả"}]),
		{"M1"}, ["Chào khách"], t.so_tai_khoan_trong)
	la("câu mẫu không có, món không có, câu quá ngắn: bỏ hết", gy["viec"], [])
	gy = G.doc_goi_y(_tra(tom_tat="Khách chuyển khoản vào 1234567890123", viec=[{"ma": "hoi_thieu", "cau": "Chị chuyển vào 1234567890123 giúp em"}]),
		{"M1"}, [], t.so_tai_khoan_trong)
	la("có dãy số tài khoản: bỏ tóm tắt và câu", (gy["tom_tat"], gy["viec"]), ("", []))
	la("không phải JSON", G.doc_goi_y("xin lỗi", {"M1"}, []), {"loai": "", "tom_tat": "", "viec": []})
	la("JSON hỏng", G.doc_goi_y("{loai: ", {"M1"}, []), {"loai": "", "tom_tat": "", "viec": []})
	la("viec không phải danh sách việc", G.doc_goi_y(_tra(viec=["gui_qr", 5]), set(), [])["viec"], [])
	la("tóm tắt dài cắt", len(G.doc_goi_y(_tra(tom_tat="a" * 999), set(), [])["tom_tat"]), G.DAI_TOM_TAT)
	dung("luật: chỉ Sales đọc, không gửi khách", "không gửi khách" in G.LUAT_GOI_Y_THEM)


@ca("v776 việc cuối: khách nói đủ (hay nháp đủ ô) thì Mở Tạo đơn đứng đầu, bỏ Hỏi phần thiếu và Gửi form")
def _viec():
	gy = {"viec": [{"ma": "hoi_thieu", "cau": "Dạ chị cho em xin số ạ"}, {"ma": "gui_form"}, {"ma": "gui_qr"}]}
	du = {"ten": "Chị Thử", "sdt": "0900000001", "mon": [{"ma": "M1", "sl": 1}], "ngay": "2026-12-24", "tai_quay": 1}
	la("chưa đủ: giữ nguyên", [v["ma"] for v in G.viec_cuoi(gy, {"ten": "Chị Thử"})], ["hoi_thieu", "gui_form", "gui_qr"])
	la("khách nói đủ", [v["ma"] for v in G.viec_cuoi(gy, du)], ["mo_tao_don", "gui_qr"])
	la("giao tận nơi thiếu địa chỉ: chưa đủ", G.du_thong_tin(dict(du, tai_quay=None)), False)
	la("giao tận nơi có địa chỉ: đủ", G.du_thong_tin(dict(du, tai_quay=None, dia_chi="5 Đường Thử")), True)
	la("nháp đủ ô", [v["ma"] for v in G.viec_cuoi(gy, {}, co_nhap_du=True)], ["mo_tao_don", "gui_qr"])
	la("việc lạ trong dữ liệu lưu cũ: bỏ", G.viec_cuoi({"viec": [{"ma": "hoan_tien"}, "x"]}, {}), [])
	la("tối đa 3", len(G.viec_cuoi({"viec": [{"ma": m} for m in G.VIEC]}, {})), 3)
	la("chữ nút gửi món một món", G.chu_nut({"ma": "gui_mon", "mon": ["M1"]}, {"M1": "Bánh Thử"}), "Gửi món Bánh Thử")
	la("chữ nút gửi nhiều món", G.chu_nut({"ma": "gui_mon", "mon": ["M1", "M2"]}, {"M1": "A", "M2": "B"}), "Gửi 2 món")
	la("chữ nút câu mẫu", G.chu_nut({"ma": "cau_mau", "ten": "Chào khách"}), "Câu mẫu: Chào khách")
	dung("mọi việc có chữ nút", all(G.CHU_VIEC.get(m) for m in G.VIEC))


@ca("v776 lượt tự đọc chừa lượt bấm tay; kết quả về muộn không đè; hẹn gom tin rời; đơn đã lên không chép sang nháp mới")
def _luot():
	la("còn lượt", G.con_luot_tu_dong(239, 300, 60), True)
	la("chạm phần để dành: dừng tự đọc", G.con_luot_tu_dong(240, 300, 60), False)
	la("chưa dùng", G.con_luot_tu_dong(None, 300, 60), True)
	la("để dành lớn hơn trần: không tự đọc", G.con_luot_tu_dong(0, 50, 60), False)
	la("mới hơn", G.moi_hon("2026-12-10 10:00:05", "2026-12-10 10:00:00"), True)
	la("cùng mốc (chạy lại): ghi", G.moi_hon("2026-12-10 10:00:00", "2026-12-10 10:00:00"), True)
	la("về muộn của tin cũ: không ghi", G.moi_hon("2026-12-10 09:59:00", "2026-12-10 10:00:00"), False)
	la("chưa có cũ", G.moi_hon("2026-12-10 09:59:00", None), True)
	la("mốc mới hỏng", G.moi_hon("x", None), False)
	la("qua nửa đêm", G.moi_hon("2026-12-11 00:00:01", "2026-12-10 23:59:59"), True)
	la("hẹn", G.hen_doc(datetime.datetime(2026, 12, 31, 23, 59, 50), 20), datetime.datetime(2027, 1, 1, 0, 0, 10))
	la("không tin sau đơn", G.dien_sau_don({"ten": "A"}, False), {})
	la("có tin sau đơn", G.dien_sau_don({"ten": "A"}, True), {"ten": "A"})
	la("đọc lưu hỏng", [G.doc_luu("x"), G.doc_luu("[1]"), G.doc_luu(None), G.doc_luu('{"a": 1}')], [{}, {}, {}, {"a": 1}])


@ca("v776 lọc danh sách theo loại chat chạy trong SQL; loại lạ bị từ chối")
def _loc():
	w, ts = t.dk_loc("", "", 0, "", "", "NOW()", loai="Khiếu nại")
	dung("có điều kiện loại", "h.loai_chat = %s" in w and "Khiếu nại" in ts)
	w2, ts2 = t.dk_loc("", "", 0, "", "", "NOW()")
	dung("không lọc: không có điều kiện", "loai_chat" not in w2)
	try:
		t.dk_loc("", "", 0, "", "", "NOW()", loai="'; drop")
		dung("loại lạ bị từ chối", False)
	except ValueError:
		dung("loại lạ bị từ chối", True)


@ca("v776 nháp giữ ô Sales đã sửa, tin đã áp và thay đổi Sales đã bỏ; mã ô lạ bỏ")
def _nhap():
	s, _ = t.chuan_nhap({"sales_sua": ["ten", "la", 3, "ngay"], "ai_tin": "TIN-1", "ai_bo": ["ngay=2026-12-25", "", 5] + ["x%d" % i for i in range(40)]},
		{"M1"}, {"sales@vd"})
	la("ô Sales sửa theo thứ tự O_AI", s["sales_sua"], [k for k in t.O_AI if k in ("ten", "ngay")])
	la("tin đã áp", s["ai_tin"], "TIN-1")
	la("bỏ: giữ 30 cuối", (len(s["ai_bo"]), s["ai_bo"][-1]), (30, "x39"))
	s, _ = t.chuan_nhap({}, {"M1"}, {"sales@vd"})
	la("thiếu", (s["sales_sua"], s["ai_tin"], s["ai_bo"]), ([], "", []))


class _Db:
	"""Bảng hội thoại giả một hàng: đủ để thử khoá, đọc và ghi của hop_thu_goi_y."""

	def __init__(self, **hang):
		self.h = {"goi_y": None, "loai_chat": "", "loai_chat_tay": 0, "loai_chat_luc": None, "goi_y_cho": None}
		self.h.update(hang)
		self.ghi = []
		self.commit_n = 0

	def sql(self, q, ts=None, *a, **k):
		cot = q.split("select", 1)[1].split("from", 1)[0]
		cot = [c.strip() for c in cot.split(",")]
		if "for update" not in q:
			return []
		return [tuple(self.h.get(c) for c in cot)]

	def set_value(self, dt, ten, k, v=None, update_modified=True):
		cap = k if isinstance(k, dict) else {k: v}
		self.h.update(cap)
		self.ghi.append(dict(cap))

	def commit(self):
		self.commit_n += 1


def _vao(db, ham):
	from vagabond import hop_thu_goi_y as M

	va = [um.patch.object(frappe.db, "sql", db.sql, create=True), um.patch.object(frappe.db, "set_value", db.set_value, create=True),
		um.patch.object(frappe.db, "commit", db.commit, create=True),
		um.patch.object(frappe, "publish_realtime", lambda *a, **k: None, create=True),
		um.patch.object(M.hop_thu, "_kiem", lambda: None),
		# Bản giả get_datetime luôn trả một ngày: dùng bản đọc thật để so mốc.
		um.patch.object(M, "get_datetime", lambda v: v if isinstance(v, datetime.datetime) else datetime.datetime.fromisoformat(str(v))),
		um.patch.object(frappe, "throw", lambda m, *a, **k: (_ for _ in ()).throw(frappe.ValidationError(m)))]
	for v in va:
		v.start()
	try:
		return ham(M)
	finally:
		for v in reversed(va):
			v.stop()


@ca("v776 giành lượt đọc dưới khoá: hai lượt quét cùng mốc chỉ một lượt nhận; tin mới dời hẹn thì lượt cũ bỏ")
def _gianh():
	moc = datetime.datetime(2026, 12, 10, 10, 0, 20)
	db = _Db(goi_y_cho=moc)
	la("lượt đầu nhận", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), True)
	la("hẹn đã xoá", db.h["goi_y_cho"], None)
	la("lượt thứ hai (webhook lặp, quét chồng) không nhận", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), False)
	db = _Db(goi_y_cho=moc + datetime.timedelta(seconds=15))
	la("tin mới vừa dời hẹn: không nhận theo mốc cũ", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), False)
	la("hẹn mới giữ nguyên", db.h["goi_y_cho"], moc + datetime.timedelta(seconds=15))


@ca("v776 ghi kết quả: kết quả về muộn không đè kết quả mới; loại Sales chọn tay giữ; trợ lý chỉ đổi loại theo tin mới hơn")
def _ghi():
	db = _Db()
	la("ghi lần đầu", _vao(db, lambda M: M.ghi("HT-1", {"luc": "2026-12-10 10:00:00", "loai": "Hỏi mua", "tin": "T1"})), True)
	la("loại theo trợ lý", (db.h["loai_chat"], db.h["loai_chat_luc"]), ("Hỏi mua", "2026-12-10 10:00:00"))
	la("về muộn của tin cũ: bỏ", _vao(db, lambda M: M.ghi("HT-1", {"luc": "2026-12-10 09:00:00", "loai": "Khác", "tin": "T0"})), False)
	la("vẫn là kết quả mới", (json.loads(db.h["goi_y"])["tin"], db.h["loai_chat"]), ("T1", "Hỏi mua"))
	db.h["loai_chat"], db.h["loai_chat_tay"] = "Khiếu nại", 1
	la("Sales chọn tay: kết quả mới vẫn lưu", _vao(db, lambda M: M.ghi("HT-1", {"luc": "2026-12-10 11:00:00", "loai": "Hỏi mua", "tin": "T2"})), True)
	la("loại Sales chọn giữ nguyên", db.h["loai_chat"], "Khiếu nại")
	la("loại trợ lý đoán lưu kèm", json.loads(db.h["goi_y"])["loai"], "Hỏi mua")
	db = _Db(loai_chat_tay=1, loai_chat="Khiếu nại")
	la("chủ đề trợ lý soạn câu không đổi loại Sales chọn", (_vao(db, lambda M: M.ghi_loai_tu_chu_de("HT-1", "hoi_gia", "2026-12-10 10:00:00")),
		db.h["loai_chat"]), (False, "Khiếu nại"))
	db = _Db(loai_chat="Chốt đơn", loai_chat_luc="2026-12-10 10:05:00")
	la("chủ đề theo tin cũ hơn loại đang có: giữ", _vao(db, lambda M: M.ghi_loai_tu_chu_de("HT-1", "khac", "2026-12-10 10:00:00")), False)
	la("chủ đề theo tin mới: đổi theo ánh xạ", (_vao(db, lambda M: M.ghi_loai_tu_chu_de("HT-1", "khieu_nai", "2026-12-10 10:06:00")),
		db.h["loai_chat"]), (True, "Khiếu nại"))


@ca("v776 Sales đổi loại: loại lạ bị từ chối; chọn tay đánh dấu; Để trợ lý tự xếp trả về loại trợ lý đoán")
def _doi():
	db = _Db(goi_y=json.dumps({"loai": "Chốt đơn"}))
	la("chọn tay", _vao(db, lambda M: M.doi_loai("HT-1", "Khiếu nại")), {"ok": 1, "loai": "Khiếu nại", "tay": 1})
	la("trả về trợ lý", _vao(db, lambda M: M.doi_loai("HT-1", "")), {"ok": 1, "loai": "Chốt đơn", "tay": 0})
	try:
		_vao(db, lambda M: M.doi_loai("HT-1", "Đơn hoàn"))
		dung("loại lạ bị từ chối", False)
	except frappe.ValidationError:
		dung("loại lạ bị từ chối", True)


@ca("v776 Khiếu nại chặn tự gửi: hội thoại đang là Khiếu nại thì câu trợ lý soạn luôn chờ Sales duyệt")
def _khieu_nai():
	from vagabond import hop_thu_goi_y, hop_thu_tro_ly as tl

	def chay(loai):
		ghi = {}
		h = Doi(name="HT-1", cho_tra_loi=1, kenh="zalo", loai_chat=loai)
		tin = [Doi(name="T1", chieu="Vào", noi_dung="Bánh hôm qua bị móp", luc="2026-12-10 10:00:00")]

		class _D:
			def __init__(s, d):
				ghi["doc"] = d

			def insert(s, **k):
				return s

			def __getattr__(s, k):
				return ghi["doc"].get(k)

		va = [um.patch.object(tl.hop_thu, "cd", lambda: Doi(tro_ly_bat=1, so_tay="", che_do="tu_dong")),
			um.patch.object(frappe.db, "get_value", lambda *a, **k: h, create=True),
			um.patch.object(frappe, "get_all", lambda *a, **k: tin), um.patch.object(frappe.db, "exists", lambda *a, **k: False, create=True),
			um.patch.object(tl, "_dem_hom_nay", lambda: 0), um.patch.object(tl, "_mon_dang_ban", lambda: ""),
			um.patch.object(tl, "_goi", lambda *a, **k: json.dumps({"tra_loi": "Dạ em xin lỗi chị ạ", "chu_de": "hoi_gia"})),
			um.patch("vagabond.lib.cfg", lambda: Doi()), um.patch("vagabond.tin_tu_dong.xung_cua", lambda ht: "chi"),
			um.patch.object(hop_thu_goi_y, "ghi_loai_tu_chu_de", lambda *a: None),
			um.patch.object(t, "quyet_gui", lambda *a, **k: ghi.__setitem__("can_nguoi", a[4] if len(a) > 4 else k.get("can_nguoi")) or "cho_duyet"),
			um.patch.object(frappe, "get_doc", lambda d: _D(d)),
			um.patch.object(frappe, "publish_realtime", lambda *a, **k: None, create=True),
			um.patch.object(frappe.db, "set_value", lambda *a, **k: None, create=True),
			um.patch.object(frappe.db, "commit", lambda *a, **k: None, create=True)]
		for v in va:
			v.start()
		try:
			try:
				tl.soan("HT-1")
			except Exception as e:  # phần sau soan (gửi, ghi) không thuộc ca này
				ghi.setdefault("loi", str(e))
		finally:
			for v in reversed(va):
				v.stop()
		if "can_nguoi" not in ghi:
			raise AssertionError(ghi.get("loi"))
		return ghi.get("can_nguoi")

	la("Khiếu nại: cần người", bool(chay("Khiếu nại")), True)
	la("loại khác: theo trợ lý (hỏi giá không cần người)", bool(chay("Hỏi mua")), False)


@ca("v776 màn hình chạy thật trong node: chip loại có đếm, bong bóng chỉ việc cho phép, tự điền một lần, cũ mới Áp dụng Bỏ, lưu chồng hai máy gộp")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "goi_y_sales_776.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-1200:]}
	la("không lỗi", kq.get("loi"), None)
	for k, v in sorted((kq.get("kq") or {}).items()):
		la(k, v[0], v[1])
	dung("có ca hành vi", len(kq.get("kq") or {}) >= 12)
