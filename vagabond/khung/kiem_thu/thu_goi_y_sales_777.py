# -*- coding: utf-8 -*-
"""v777: Gợi ý cho Sales, loại chat và tự điền nháp đơn trong Chat tư vấn khách (anh Việt 10/12/2026).

Ca chốt:
  - phần thuần: ánh xạ chủ đề cũ sang loại chat, đọc phần Sales trong JSON mô hình (chỉ việc
    trong danh sách cho phép, mã món có thật, câu mẫu có thật, bỏ câu có số tài khoản), việc
    cuối cùng hiện cho Sales, trần lượt tự đọc chừa lượt bấm tay, kết quả về muộn không đè;
  - cửa máy chủ (nguồn giả): giành lượt dưới khoá chỉ một lần, kết quả cũ không đè kết quả mới,
    loại Sales chọn tay giữ nguyên, Khiếu nại chặn tự gửi, nháp lưu chồng hai máy báo xung đột;
  - màn hình chạy thật trong node (hanh_vi/goi_y_sales_777.js).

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


@ca("v777 loại chat: năm loại, ánh xạ rõ từ chủ đề cũ của trợ lý soạn câu, chủ đề lạ là Khác")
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


@ca("v777 đọc phần Sales: chỉ việc cho phép, món có thật, câu mẫu có thật, không số tài khoản, tối đa 3 việc")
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


@ca("v777 việc cuối: khách nói đủ (hay nháp đủ ô) thì Mở Tạo đơn đứng đầu, bỏ Hỏi phần thiếu và Gửi form")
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


@ca("v777 lượt tự đọc chừa lượt bấm tay; kết quả về muộn không đè; hẹn gom tin rời; đơn đã lên không chép sang nháp mới")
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


@ca("v777 lọc danh sách theo loại chat chạy trong SQL; loại lạ bị từ chối")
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


@ca("v777 nháp giữ ô Sales đã sửa, tin đã áp và thay đổi Sales đã bỏ; mã ô lạ bỏ")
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
		um.patch.object(M.hop_thu, "_kiem", lambda *a, **k: None),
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


@ca("v777 giành lượt đọc dưới khoá: hai lượt quét cùng mốc chỉ một lượt nhận; tin mới dời hẹn thì lượt cũ bỏ")
def _gianh():
	moc = datetime.datetime(2026, 12, 10, 10, 0, 20)
	db = _Db(goi_y_cho=moc)
	la("lượt đầu nhận", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), True)
	la("hẹn đã xoá", db.h["goi_y_cho"], None)
	la("lượt thứ hai (webhook lặp, quét chồng) không nhận", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), False)
	db = _Db(goi_y_cho=moc + datetime.timedelta(seconds=15))
	la("tin mới vừa dời hẹn: không nhận theo mốc cũ", _vao(db, lambda M: M.nhan_luot("HT-1", moc)), False)
	la("hẹn mới giữ nguyên", db.h["goi_y_cho"], moc + datetime.timedelta(seconds=15))


@ca("v777 ghi kết quả: kết quả về muộn không đè kết quả mới; loại Sales chọn tay giữ; trợ lý chỉ đổi loại theo tin mới hơn")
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


@ca("v777 Sales đổi loại: loại lạ bị từ chối; chọn tay đánh dấu; Để trợ lý tự xếp trả về loại trợ lý đoán")
def _doi():
	db = _Db(goi_y=json.dumps({"loai": "Chốt đơn"}))
	la("chọn tay", _vao(db, lambda M: M.doi_loai("HT-1", "Khiếu nại")), {"ok": 1, "loai": "Khiếu nại", "tay": 1})
	def bo(M, bat):
		with um.patch.object(M.hop_thu, "cd", lambda: {"goi_y_bat": bat}):
			return M.doi_loai("HT-1", "")
	la("trả về trợ lý", _vao(db, lambda M: bo(M, 1)), {"ok": 1, "loai": "Chốt đơn", "tay": 0})
	la("v1059 trợ lý tắt: bỏ xếp loại là bỏ thật", _vao(db, lambda M: bo(M, 0)), {"ok": 1, "loai": "", "tay": 0})
	try:
		_vao(db, lambda M: M.doi_loai("HT-1", "Đơn hoàn"))
		dung("loại lạ bị từ chối", False)
	except frappe.ValidationError:
		dung("loại lạ bị từ chối", True)


@ca("v777 Khiếu nại chặn tự gửi: hội thoại đang là Khiếu nại thì câu trợ lý soạn luôn chờ Sales duyệt")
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
			um.patch.object(tl, "_dem_hom_nay", lambda: 0), um.patch.object(tl, "_mon_tro_ly", lambda: []),
			um.patch.object(tl, "_goi", lambda *a, **k: json.dumps({"tra_loi": "Dạ em xin lỗi chị ạ", "chu_de": "hoi_gia"})),
			um.patch("vagabond.lib.cfg", lambda: Doi()), um.patch("vagabond.tin_tu_dong.xung_cua", lambda ht: "chi"),
			um.patch.object(hop_thu_goi_y, "ghi_loai_tu_chu_de", lambda *a: None),
			um.patch.object(t, "quyet_va_ly_do", lambda *a, **k: ghi.__setitem__("can_nguoi", a[4] if len(a) > 4 else k.get("can_nguoi")) or ("cho_duyet", "")),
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


MOC = datetime.datetime(2026, 12, 10, 10, 0, 0)
MON = [Doi(ma="OURS", ten="Bánh Ours", gia=500000), Doi(ma="GW", ten="Bánh Greenwood", gia=450000)]
TIN_CU = [
	Doi(name="T1", chieu="Vào", noi_dung="Cho chị 1 Ours giao 12 Đường Thử Một, Phường Thử, ngày 24/12, chị Lan 0900000001", luc="2026-12-10 09:00:00"),
	Doi(name="T2", chieu="Ra", noi_dung="Dạ em lên đơn ạ", luc="2026-12-10 09:05:00"),
	Doi(name="T3", chieu="Ra", noi_dung="Dạ tiệm xác nhận đơn VGB2612D0001: 1 Ours giao 12 Đường Thử Một, Phường Thử ngày 24/12", luc="2026-12-10 10:01:00"),
	Doi(name="T4", chieu="Vào", noi_dung="Cảm ơn em", luc="2026-12-10 10:02:00"),
]
# Kết quả trích GIẢ lặp lại đơn cũ (mô hình chép đơn cũ): máy chủ phải tự chặn, không tin mô hình.
AI_LAP_DON_CU = {"ten": "Chị Lan", "sdt": "0900000001", "tai_quay": False, "dia_chi": "12 Đường Thử Một, Phường Thử", "ngay": "2026-12-24",
	"gio": "", "mon": [{"ma": "OURS", "sl": 1}], "loi_chuc": "", "ghi_chu": "", "loai": "khac", "tom_tat": "Khách cảm ơn.", "viec": []}


def _doc_mot(tin, ai, moc=MOC):
	"""Chạy hop_thu_goi_y.doc_mot với nguồn giả: đơn trước lên lúc MOC; trả (kết quả ghi, câu gửi trợ lý)."""
	from vagabond import hop_thu_don as D
	from vagabond import hop_thu_goi_y as M
	from vagabond import hop_thu_tro_ly, lib
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import loc_hoac

	ghi = {}

	def goi(c, he, hoi, dai, **k):
		from vagabond import mo_hinh_ai

		ghi["hoi"] = mo_hinh_ai.chuoi_nguoi(hoi)  # v874: HaiPhan ghép lại thành chữ cũ
		return json.dumps(ai, ensure_ascii=False)

	va = [um.patch.object(M, "bat", lambda c: 1), um.patch.object(M.hop_thu, "cd", lambda: Doi(goi_y_bat=1, tu_dien_bat=1)),
		um.patch.object(lib, "cfg", lambda: Doi()), um.patch.object(lib, "key", lambda c, f: "khoa-gia"),
		um.patch.object(D, "so_dien_hom_nay", lambda: 0), um.patch.object(D, "_dem_dien", lambda: 1),
		um.patch.object(frappe, "get_all", lambda *a, **k: loc_hoac(list(reversed(tin)), k.get("or_filters"))[:k.get("limit_page_length") or None]),
		um.patch.object(M, "_moc_don", lambda ht: moc), um.patch.object(M.hop_thu, "cau_mau", lambda c: []),
		um.patch.object(D, "_mon_cho_ai", lambda: MON), um.patch.object(D, "_tim_mon", lambda ten, n: []),
		um.patch.object(D, "_gia_mon", lambda ds: {m: {"ten": {"OURS": "Bánh Ours", "GW": "Bánh Greenwood"}.get(m, m), "gia": 450000, "anh": ""} for m in ds}),
		um.patch.object(hop_thu_tro_ly, "_goi", goi), um.patch.object(frappe.utils, "nowdate", lambda: "2026-12-10", create=True),
		um.patch.object(M, "get_datetime", lambda v: v if isinstance(v, datetime.datetime) else datetime.datetime.fromisoformat(str(v))),
		um.patch.object(M, "ghi", lambda ht, luu: ghi.__setitem__("luu", luu) or True)]
	for v in va:
		v.start()
	try:
		M.doc_mot("HT-1")
	finally:
		for v in reversed(va):
			v.stop()
	return ghi.get("luu"), ghi.get("hoi", "")


@ca("v777 #716 (anh Việt): đơn trước đã lên, khách chỉ nhắn Cảm ơn em; kết quả trích lặp lại đơn cũ thì máy chủ không điền bánh, địa chỉ, tên, số vào nháp mới")
def _cam_on():
	luu, hoi = _doc_mot(TIN_CU, AI_LAP_DON_CU)
	la("không ô nào được điền", (luu["dien"], luu["goi_y_mon"], luu["chua_khop"], luu["lap_lai"]), ({}, [], [], 0))
	dung("tin cũ vẫn đưa trợ lý để tóm tắt, tách riêng PHẦN CŨ", "PHẦN CŨ" in hoi and "Cho chị 1 Ours" in hoi.split("PHẦN MỚI")[0])
	dung("PHẦN MỚI có tin sau đơn", "Cảm ơn em" in hoi.split("PHẦN MỚI")[1])
	la("tóm tắt vẫn lưu", luu["tom_tat"], "Khách cảm ơn.")


@ca("v777 #716: khách nhắn tiếp \"cho chị một Greenwood ngày 24/12\": gợi ý Greenwood số lượng 1 và ngày 24/12; địa chỉ, tên, số của đơn cũ vẫn trống; món cũ không lọt")
def _greenwood():
	tin = TIN_CU + [Doi(name="T5", chieu="Vào", noi_dung="cho chị một Greenwood ngày 24/12", luc="2026-12-10 10:30:00")]
	ai = dict(AI_LAP_DON_CU, mon=[{"ma": "GW", "sl": 1}, {"ma": "OURS", "sl": 1}])
	luu, _hoi = _doc_mot(tin, ai)
	la("chỉ Greenwood x1 và ngày", ([(m["ma"], m["sl"]) for m in luu["dien"].get("mon", [])], luu["dien"].get("ngay"),
		sorted(k for k in luu["dien"] if k not in ("mon", "ngay"))), ([("GW", 1)], "2026-12-24", []))


@ca("v777 #716: khách nói \"lấy như lần trước\" thì chỉ hiện nút Dùng lại đơn trước cho Sales bấm; không ô nào tự điền từ đơn cũ; nút chép không có ngày, lời chúc")
def _lap_lai():
	tin = TIN_CU + [Doi(name="T5", chieu="Vào", noi_dung="Mai chị lấy y như lần trước nha em", luc="2026-12-10 10:30:00")]
	luu, _hoi = _doc_mot(tin, AI_LAP_DON_CU)
	la("cờ lặp lại, không tự điền địa chỉ hay món cũ", (luu["lap_lai"], "dia_chi" in luu["dien"], "mon" in luu["dien"], "sdt" in luu["dien"]),
		(1, False, False, False))
	v = G.viec_cuoi({"viec": [{"ma": "gui_qr"}]}, luu["dien"], False, bool(luu["lap_lai"]))
	la("Dùng lại đơn trước đứng đầu, chữ nút rõ", (v[0]["ma"], G.chu_nut(v[0])), ("lap_lai", "Dùng lại đơn trước"))
	la("mô hình không tự thêm được việc lặp lại", G.doc_goi_y(_tra(viec=[{"ma": "lap_lai"}, {"ma": "gui_qr"}]))["viec"], [{"ma": "gui_qr"}])
	p = G.lay_lai_don({"ten": "Chị Lan", "sdt": "0900000001", "tai_quay": 0, "dia_chi": "12 Đường Thử Một", "ngay": "2026-12-24",
		"khung_gio": "13h - 15h", "loi_chuc": "Mừng", "ghi_chu": "Ít ngọt", "phi_giao": 30000, "nguoi_nhan_la_nguoi_dat": 1,
		"ten_nhan": "X", "mon": [{"ma": "OURS", "sl": 300, "gia": 1}, {"ma": ""}]})
	la("chép người đặt, địa chỉ, món; không ngày, khung giờ, lời chúc, ghi chú, phí, người nhận trùng",
		p, {"ten": "Chị Lan", "sdt": "0900000001", "tai_quay": 0, "dia_chi": "12 Đường Thử Một", "nguoi_nhan_la_nguoi_dat": 1,
			"mon": [{"ma": "OURS", "sl": 99}]})
	la("khách tự lấy: không chép địa chỉ", "dia_chi" in G.lay_lai_don({"tai_quay": 1, "dia_chi": "x"}), False)


@ca("v777 #716 kiểm căn cứ TỪNG ô ở máy chủ: một tin mới không xác nhận thay mọi ô; chưa có đơn trước thì cả hội thoại là căn cứ")
def _can_cu():
	chu = G.chu_can_cu([{"chieu": "Vào", "noi_dung": "Giao giúp chị tới 5 Đường Mới, Phường Hai nha", "luc": "2026-12-10 11:00:00"}], MOC)
	d, _gy, _ck = G.loc_can_cu({"dia_chi": "5 Đường Mới, Phường Hai", "tai_quay": 0, "sdt": "0900000001", "ten": "Chị Lan",
		"ngay": "2026-12-24", "khung_gio": "13h - 15h", "mon": [{"ma": "OURS", "sl": 1}], "loi_chuc": "Mừng sinh nhật"}, chu, {"OURS": "Bánh Ours"})
	la("chỉ địa chỉ và giao tận nơi có căn cứ", d, {"dia_chi": "5 Đường Mới, Phường Hai", "tai_quay": 0})
	la("tin tiệm sau đơn không phải căn cứ",
		G.chu_can_cu([{"chieu": "Ra", "noi_dung": "Xác nhận 1 Ours", "luc": "2026-12-10 11:00:00"}], MOC), "")
	la("chưa có đơn trước: tin tiệm cũng là căn cứ",
		G.chu_can_cu([{"chieu": "Ra", "noi_dung": "Em ghi số 0900000001", "luc": "2026-12-10 11:00:00"}], None), "Em ghi số 0900000001")
	d, _gy, _ck = G.loc_can_cu({"sdt": "0900000001", "ten": "Lan", "khung_gio": "13h - 15h", "tai_quay": 1},
		"Số chị +84 900 000 001, tên Lan, 2h chiều chị ghé lấy", {})
	la("số viết kiểu khác, tên, giờ, ghé lấy: có căn cứ", d, {"sdt": "0900000001", "ten": "Lan", "khung_gio": "13h - 15h", "tai_quay": 1})
	la("ô lạ bị bỏ", G.loc_can_cu({"o_la": "x"}, "x", {})[0], {})
	# Bỏ dấu là lẫn: "tới" thành "tối", "một" thành "mốt", ngày 24/12 không phải giờ 24:12.
	moc = {"ngay": "2026-12-24", "khung_gio": "13h - 15h"}
	for chu, mong in (("Giao giúp chị tới 5 Đường Mới", {}), ("cho chị một Greenwood ngày 24/12", {"ngay": 1}),
			("chi lay mot cai", {}), ("2h chiều chị ghé", {"khung_gio": 1}), ("14:30 nha", {"khung_gio": 1}),
			("toi lay 2 gio chieu", {"khung_gio": 1}), ("ngày mai nhé", {"ngay": 1}), ("thu 7 giao", {"ngay": 1})):
		la("căn cứ ngày giờ: " + chu, sorted(G.loc_can_cu(moc, chu, {})[0]), sorted(mong))
	_d, gy, ck = G.loc_can_cu({}, "chị lấy Panettone", {}, [{"ten": "Panettone", "ds": []}, {"ten": "Stollen", "ds": []}], ["Bánh Lạ", "Panettone Lớn"])
	la("gợi ý món chỉ món khách có nhắc", ([g["ten"] for g in gy], ck), (["Panettone"], ["Panettone Lớn"]))


@ca("v777 #716 nút Điền từ chat đi chung cửa kiểm căn cứ: đơn trước đã lên thì món, ngày đơn cũ không điền khi khách chưa nhắc lại")
def _dien_tay():
	from vagabond import hop_thu_don as hd
	from vagabond.khung.kiem_thu import thu_dien_tu_chat_754 as T754

	tin = [Doi(chieu="Vào", noi_dung="Cho em 2 bánh M1 giao 24/12 lúc 2 giờ chiều", luc="2026-12-09 10:00:00"),
		Doi(chieu="Vào", noi_dung="Cảm ơn em", luc="2026-12-10 11:00:00")]
	with um.patch.object(hd, "moc_don_cua", lambda ht: MOC):
		kq, g = T754._chay(tin=tin)
	la("không điền ô nào từ đơn cũ", kq["dien"], {})
	dung("câu gửi trợ lý tách PHẦN CŨ", "PHẦN CŨ" in g["goi"][0][1])
	with um.patch.object(hd, "moc_don_cua", lambda ht: None):
		kq, _g = T754._chay(tin=tin)
	la("chưa có đơn trước: điền như cũ", sorted(kq["dien"]), ["khung_gio", "mon", "ngay"])


@ca("v777 Codex #716 vòng 2: ngày, giờ trợ lý điền phải KHỚP điều khách viết, không chỉ có nhắc một mốc")
def _ngay_gio_khop():
	# Đúng ca Codex: khách nói lịch mới, trợ lý trả lịch đơn cũ thì bỏ cả hai ô.
	chu = "cho chị một Greenwood ngày 24/12, giao 15h"
	d, _gy, _ck = G.loc_can_cu({"ngay": "2026-12-20", "khung_gio": "9h - 11h"}, chu, {}, hom_nay="2026-12-10")
	la("lịch đơn cũ không lọt", d, {})
	d, _gy, _ck = G.loc_can_cu({"ngay": "2026-12-24", "khung_gio": "15h - 17h"}, chu, {}, hom_nay="2026-12-10")
	la("lịch khách vừa nói thì giữ", d, {"ngay": "2026-12-24", "khung_gio": "15h - 17h"})
	H = "2026-12-10"  # thứ năm
	for ngay, c, mong in (("2026-12-11", "mai nhé", True), ("2026-12-12", "mai nhé", False), ("2026-12-12", "thứ 7 giao", True),
			("2026-12-13", "thứ 7 giao", False), ("2026-12-12", "giao thứ bảy", True), ("2026-12-24", "noel giao", True),
			("2026-12-24", "ngày 24 nha", True), ("2026-12-25", "ngày 24 nha", False), ("2026-12-11", "mai giao 9-11h", True),
			("2026-12-09", "mai giao 9-11h", False), ("2026-12-11", "mai giao tầm 13-15", True), ("2026-12-11", "Giao giúp chị tới 5 Đường Mới", False),
			("2026-12-12", "chi lay mot cai", False), ("2026-12-24", "24/12/2026", True), ("2027-01-24", "cho chị một Greenwood ngày 24/12, giao 15h", False), ("2026-12-24", "ngày 24 tháng 12 nhé", True), ("2027-01-24", "ngày 24 tháng 12 nhé", False), ("2026-12-24", "ngày 24-12", True), ("2027-01-24", "ngày 24.12", False), ("2026-12-24", "14:30 nha", False)):
		la("ngày %s ~ %s" % (ngay, c), G.ngay_khop(ngay, c, H), mong)
	for khung, c, mong in (("13h - 15h", "2h chiều chị ghé", True), ("13h - 15h", "14:30 nha", True), ("9h - 11h", "giao 15h", False),
			("17h - 19h", "giao buổi tối", True), ("9h - 11h", "giao buổi tối", False), ("9h - 11h", "mai giao 9-11h", True),
			("13h - 15h", "Giao giúp chị tới 5 Đường Mới", False), ("9h - 11h", "sang mai giao", True), ("9h - 11h", "ngày 24/12", False),
			("19h - 21h", "9h tối giao", True), ("9h - 11h", "9h tối giao", False), ("9h - 11h", "9h sáng giao", True),
			("21h - 23h", "9h sáng giao", False), ("11h - 13h", "12h trưa", True), ("13h - 15h", "2 giờ chiều", True), ("13h - 15h", "2h sáng", False)):
		la("giờ %s ~ %s" % (khung, c), G.gio_khop(khung, c), mong)


@ca("v777 Codex #716 vòng 4: \"mai\" tính từ ngày KHÁCH GỬI tin, không từ ngày máy đọc (khách nhắn 23:59, trợ lý đọc sau nửa đêm)")
def _mai_theo_luc_gui():
	tin = [{"chieu": "Vào", "noi_dung": "Mai chị lấy một Greenwood nhé", "luc": "2026-12-09 23:59:00"}]
	tn = G.ngay_tin(tin, "2026-12-10")
	la("ngày gửi lấy từ lúc tin", tn, [("Mai chị lấy một Greenwood nhé", "2026-12-09")])
	la("tin không rõ lúc gửi thì lấy hôm nay", G.ngay_tin([{"noi_dung": "mai"}], "2026-12-10"), [("mai", "2026-12-10")])
	chu = G.chu_can_cu(tin, None)
	d, _gy, _ck = G.loc_can_cu({"ngay": "2026-12-10"}, chu, {}, hom_nay="2026-12-10", tin_ngay=tn)
	la("ngày 10/12 (mai của tin 09/12) giữ", d, {"ngay": "2026-12-10"})
	d, _gy, _ck = G.loc_can_cu({"ngay": "2026-12-11"}, chu, {}, hom_nay="2026-12-10", tin_ngay=tn)
	la("ngày 11/12 (mai tính theo máy) bỏ", d, {})
	# Đi qua đường máy chủ thật (doc_mot -> hop_thu_don.loc_dien), máy đọc ngày 10/12.
	tin2 = [Doi(name="T5", chieu="Vào", noi_dung="Mai chị lấy một Greenwood nhé", luc="2026-12-09 23:59:00")]
	luu, _hoi = _doc_mot(tin2, dict(AI_LAP_DON_CU, ngay="2026-12-10", mon=[{"ma": "GW", "sl": 1}]), moc=None)
	la("doc_mot giữ ngày 10/12", luu["dien"].get("ngay"), "2026-12-10")
	luu, _hoi = _doc_mot(tin2, dict(AI_LAP_DON_CU, ngay="2026-12-11", mon=[{"ma": "GW", "sl": 1}]), moc=None)
	la("doc_mot bỏ ngày 11/12", luu["dien"].get("ngay"), None)


@ca("v777 Codex #716 vòng 2: Lưu nháp trả phiên bản của CHÍNH lần lưu, không đọc lại sau khi nhả khoá (máy khác lưu chen)")
def _phien_ban_luu():
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_khach as ht_mod

	d = Doi(name="NH-1", hoi_thoai="HT-1", trang_thai="Nháp", modified="2026-12-10 22:00:00.000000", du_lieu="{}")

	def luu(**k):
		d.modified = "2026-12-10 22:00:01.000000"  # lần lưu của máy này
	d.update = lambda x: None
	d.save = luu
	ghi = {"commit": 0}

	def commit():
		ghi["commit"] += 1  # nhả khoá: máy khác lưu chen ngay sau đó

	def get_value(dt, name, f=None, *a, **k):
		if dt == ht_mod.DT_HT:
			return Doi(name="HT-1", khach="")
		return "2026-12-10 22:00:02.000000" if ghi["commit"] else d.modified
	p = {"mon": [], "phi_giao": 0, "mien_phi": 0, "giam": 0, "sales": ""}
	# get_datetime giả trả một mốc cố định: dùng chữ gốc để phân biệt ba lần lưu.
	va = [um.patch.object(hd, "get_datetime", lambda x: x), um.patch.object(ht_mod, "_kiem", lambda *a, **k: None), um.patch.object(hd, "_sach", lambda x, *a: (dict(p), [])),
		um.patch.object(frappe.db, "get_value", get_value, create=True), um.patch.object(frappe.db, "sql", lambda *a, **k: [], create=True),
		um.patch.object(frappe.db, "commit", commit, create=True), um.patch.object(frappe, "get_doc", lambda *a, **k: d, create=True)]
	for v in va:
		v.start()
	try:
		kq = hd.luu_nhap("HT-1", "NH-1", "{}", "2026-12-10 22:00:00.000000")
	finally:
		for v in reversed(va):
			v.stop()
	la("phiên bản trả về là của lần lưu này", kq["phien_ban"], "2026-12-10 22:00:01.000000")


@ca("v777 Codex #716: Sales đổi sang Khiếu nại trong lúc trợ lý đang soạn thì cửa gửi đọc loại HIỆN HÀNH dưới khoá, câu soạn không tự gửi; Sales gửi tay vẫn được")
def _khieu_nai_khoa():
	from vagabond import hop_thu_khach as hk

	h = {"name": "HT-1", "kenh": "zalo", "loai_chat": "Hỏi mua"}
	ghi = {"gui": 0}

	def get_value(dt, name, *a, **k):
		# Chỉ hội thoại có dòng; dò tin theo khoa_gui thì chưa có tin cũ.
		return Doi(**h) if dt == hk.DT_HT else None

	def chan(*a, **k):
		ghi["gui"] += 1
		return "DUNG_O_DAY"

	va = [um.patch.object(frappe.db, "sql", lambda *a, **k: [], create=True), um.patch.object(frappe.db, "get_value", get_value, create=True),
		um.patch.object(hk, "_tin_khach_cuoi", lambda ht: "TK-1"), um.patch.object(hk, "cd", lambda: Doi()),
		um.patch.object(hk, "kiem_truoc_gui", chan),
		um.patch.object(frappe, "throw", lambda m, *a, **k: (_ for _ in ()).throw(frappe.ValidationError(m)))]
	for v in va:
		v.start()
	try:
		# Trợ lý đang chờ mô hình thì Sales chọn Khiếu nại (doi_loai ghi xuống bảng).
		h["loai_chat"] = "Khiếu nại"
		kq = hk.gui_trong_khoa("HT-1", "Dạ em gửi chị ạ", "Trợ lý", None, "tl:D1", "D1", "TK-1")
		la("trợ lý tự gửi: bỏ qua, câu soạn chờ Sales", (kq["ok"], kq.get("bo_qua"), ghi["gui"]), (0, 1, 0))
		try:
			hk.gui_trong_khoa("HT-1", "Dạ em xin lỗi chị", "Sales", "sales@vd", "s:1")
		except frappe.ValidationError as e:
			ghi["tay"] = str(e)
		la("Sales gửi tay khi Khiếu nại: vẫn đi tiếp tới cửa kiểm gửi", (ghi["gui"], ghi.get("tay")), (1, "DUNG_O_DAY"))
		h["loai_chat"] = "Hỏi mua"
		try:
			hk.gui_trong_khoa("HT-1", "Dạ em gửi chị ạ", "Trợ lý", None, "tl:D2", "D2", "TK-1")
		except frappe.ValidationError:
			pass
		la("loại khác: trợ lý tự gửi đi tiếp", ghi["gui"], 2)
	finally:
		for v in reversed(va):
			v.stop()


@ca("v777 màn hình chạy thật trong node: chip loại có đếm, bong bóng chỉ việc cho phép, tự điền một lần, cũ mới Áp dụng Bỏ, lưu chồng hai máy gộp")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "goi_y_sales_777.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-1200:]}
	la("không lỗi", kq.get("loi"), None)
	for k, v in sorted((kq.get("kq") or {}).items()):
		la(k, v[0], v[1])
	dung("có ca hành vi", len(kq.get("kq") or {}) >= 12)
