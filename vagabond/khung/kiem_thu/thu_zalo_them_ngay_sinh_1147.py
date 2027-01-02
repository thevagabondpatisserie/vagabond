# -*- coding: utf-8 -*-
"""v1147 (anh Việt 28/12/2026): tin Zalo "Mời thêm ngày sinh nhận quà".

Luật anh chọn: khách từ hạng VOYAGER chưa có ngày sinh, mỗi khách một tin, ai lên
hạng sau này mà thiếu ngày sinh thì tự gửi. Mặc định tắt, không voucher.

Mỗi ca chốt một việc KHÔNG được xảy ra:
  - mời khách hạng EXPLORER, OWNER hay chưa có hạng (không có quà sinh nhật);
  - mời khách đã có ngày sinh, kể cả khách vừa thêm lúc tin còn chờ;
  - gửi khách trong Danh sách không quảng cáo;
  - gửi lần hai cho một khách, kể cả sang năm sau;
  - khách bị bỏ vì quá hạn chờ mất luôn lượt mời.
"""

import datetime as dt
import json
import sqlite3
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _gop  # noqa: E402

fr = zk.frappe
MA = "them_ngay_sinh"
NAY = dt.date(2026, 12, 29)
LUC = dt.datetime(2026, 12, 29, 9, 0)
TS = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "ma_khach", "hang", "tong_diem")]

# Dữ liệu giả: (khách, hạng, ngày sinh, ngừng dùng, số ở Customer,
#               hồ sơ CRM hoặc None: (đồng ý, không quảng cáo, gộp, số, lần mua cuối))
KHACH = [
	("KH-VOY", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000001", "2026-12-20")),
	("KH-VAG", "VAGABONDER", None, 0, "", ("", 0, 0, "0900000002", "2026-12-19")),        # chưa trả lời đồng ý: vẫn mời
	("KH-AMB", "AMBASSADOR", None, 0, "", ("", 0, 0, "0900000003", "2026-12-18")),
	("KH-FAM", "FAMILY", None, 0, "", ("", 0, 0, "0900000004", "2026-12-17")),
	("KH-KHONGHS", "VOYAGER", None, 0, "0900000005", None),                                 # chưa có hồ sơ CRM
	("KH-EXP", "EXPLORER", None, 0, "", ("Đồng ý", 0, 0, "0900000006", "2026-12-20")),
	("KH-OWN", "OWNER", None, 0, "", ("Đồng ý", 0, 0, "0900000007", "2026-12-20")),
	("KH-KHONGHANG", None, None, 0, "", ("Đồng ý", 0, 0, "0900000008", "2026-12-20")),
	("KH-COSN", "VOYAGER", "1990-05-01", 0, "", ("Đồng ý", 0, 0, "0900000009", "2026-12-20")),
	("KH-KQC", "VOYAGER", None, 0, "", ("Đồng ý", 1, 0, "0900000010", "2026-12-20")),
	("KH-GOP", "VOYAGER", None, 0, "", ("Đồng ý", 0, 1, "0900000011", "2026-12-20")),
	("KH-NGUNG", "VOYAGER", None, 1, "", ("Đồng ý", 0, 0, "0900000012", "2026-12-20")),
	("KH-KHONGSO", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "", "2026-12-20")),
	("KH-DAGUI", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000014", "2026-12-20")),
	("KH-LOI", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000015", "2026-12-20")),
	("KH-DANGCHO", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000016", "2026-12-20")),
	("KH-BOQH", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000017", "2026-12-10")),    # bỏ vì quá hạn chờ: mời lại
	("KH-KETQH", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000018", "2026-12-09")),   # chờ quá 48 giờ: mời lại
	("KH-KBKHAC", "VOYAGER", None, 0, "", ("Đồng ý", 0, 0, "0900000019", "2026-12-08")),  # chỉ nhận kịch bản khác: vẫn mời
]
TIN = [
	("KH-DAGUI", MA, "Đã gửi", "", "2025-06-01 09:00:00"),  # đã mời từ năm trước: không mời lại
	("KH-LOI", MA, "Lỗi", "Zalo từ chối", "2026-12-28 09:00:00"),
	("KH-DANGCHO", MA, "Chờ gửi", "", "2026-12-28 12:00:00"),
	("KH-BOQH", MA, "Bỏ qua", zk.LY_DO_QUA_HAN, "2026-12-20 09:00:00"),
	("KH-KETQH", MA, "Chờ gửi", "", "2026-12-26 09:00:00"),
	("KH-KBKHAC", "bao_diem", "Đã gửi", "", "2026-12-15 09:00:00"),
]


def _sqlite():
	db = sqlite3.connect(":memory:")
	db.execute("create table `tabCustomer` (name, vgb_hang, vgb_sinh_nhat, disabled, mobile_no)")
	db.execute("create table `tabVagabond Ho So CRM` (name, dy_zalo, khong_quang_cao, la_gop, sdt, lan_cuoi)")
	db.execute("create table `tabVagabond Tin Zalo Khach` (khach, kich_ban, trang_thai, loi, creation)")
	db.executemany("insert into `tabCustomer` values (?, ?, ?, ?, ?)", [k[:5] for k in KHACH])
	db.executemany("insert into `tabVagabond Ho So CRM` values (?, ?, ?, ?, ?, ?)", [(k[0],) + k[5] for k in KHACH if k[5]])
	db.executemany("insert into `tabVagabond Tin Zalo Khach` values (?, ?, ?, ?, ?)", TIN)

	def _chay(q, ts=None, *a, **k):
		doi = [x.strftime("%Y-%m-%d %H:%M:%S") if isinstance(x, dt.datetime) else x for x in (ts or ())]
		return db.execute(q.replace("%s", "?"), doi).fetchall()
	return _chay


def _quet(cau_hinh, sql, dang_cho=()):
	"""dang_cho: ngày tạo từng dòng đang chờ của kịch bản."""
	ghi = []

	def _count(dt_, loc=None, *a, **k):
		return len([x for x in dang_cho if x >= loc["creation"][1]])

	with um.patch.object(zk, "_cau_hinh", lambda ma: dict(cau_hinh, ma=ma)), \
			um.patch.object(zk, "_bay_gio", lambda: LUC), \
			um.patch.object(fr.db, "count", _count, create=True), \
			um.patch.object(fr.db, "sql", sql), \
			um.patch.object(zk, "_la_khach_gop", _gop), \
			um.patch.object(zk, "_ghi_cho", lambda ma, khoa, kh, **k: ghi.append((ma, khoa, kh)) or True):
		n = zk.quet_them_ngay_sinh(NAY)
	return n, ghi


@ca("v1147 kịch bản: tin chăm sóc không voucher, chưa gắn mẫu, quét theo ngày; câu hỏi khi bật nói đúng nhóm khách")
def _kich_ban():
	kb = zk.kich_ban(MA)
	la("tin chăm sóc", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"], kb["mau"]), (0, "", 0, 0, ""))
	la("quét theo ngày", zk.QUET_THEO_NGAY.get(MA), "quet_them_ngay_sinh")
	cau = zk.cau_bat_kich_ban(kb, {"ma": MA, "tran_ngay": 100})
	dung("đủ ý", all(x in cau for x in ("VOYAGER", "chưa có ngày sinh", "không kèm voucher", "kể cả khách cũ", "mỗi khách một tin", "tối đa 100 tin")))


@ca("v1147 quét trên dữ liệu giả: đúng khách hạng có quà, thiếu ngày sinh, chưa từng được mời; mua gần nhất trước")
def _quet_that():
	n, ghi = _quet({"bat": 1, "tran_ngay": 300}, _sqlite())
	la("đúng tập và thứ tự", [g[2] for g in ghi],
		["KH-VOY", "KH-VAG", "KH-AMB", "KH-FAM", "KH-BOQH", "KH-KETQH", "KH-KBKHAC", "KH-KHONGHS"])
	la("số dòng xếp", n, 8)
	la("khoá theo khách và ngày", ghi[0][:2], (MA, "them_ngay_sinh:KH-VOY:2026-12-29"))


@ca("v1147 quét: tắt thì không đọc gì; chỉ xếp đủ chỗ còn lại; dòng chờ quá 48 giờ không chiếm chỗ; bỏ khách gộp")
def _quet_tran():
	goi = []

	def _sql(q, ts=None, *a, **k):
		goi.append(ts)
		return [("Khách lẻ Online",), ("",)] + [("K%03d" % i,) for i in range(400)]

	la("tắt", _quet({"bat": 0}, _sql), (0, []))
	moi, cu = [dt.datetime(2026, 12, 28, 12, 0)], [dt.datetime(2026, 12, 26, 9, 0)]
	la("đủ dòng chờ cho trần thì không đọc khách", (_quet({"bat": 1, "tran_ngay": 100}, _sql, moi * 100), goi), ((0, []), []))
	n, ghi = _quet({"bat": 1, "tran_ngay": 100}, _sql, moi * 80 + cu * 100)
	la("chỉ xếp 20 chỗ, bỏ khách gộp", (n, ghi[0][2]), (20, "K000"))
	la("trần gõ 0 thì không xếp ai", _quet({"bat": 1, "tran_ngay": 0}, _sql), (0, []))


def _hs(**k):
	return dict({"ten": "Lan Anh", "sdt84": "84900000001", "dong_y": False, "kqc": 0, "diem": 25400, "hang": "VOYAGER", "sinh_nhat": None}, **k)


@ca("v1147 gửi: đúng bốn tham số mẫu, không voucher; vừa thêm ngày sinh, không quảng cáo, xuống hạng thì bỏ")
def _gui():
	c = _cau(MA, ma_mau="701147", mau_tham_so=json.dumps(TS), ctkm="", so_ngay=0)
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="them_ngay_sinh:K%d:2026-12-29" % i, trang_thai="Chờ gửi") for i in range(1, 6)]
	m = Moi(c, rows, {"K1": _hs(), "K2": _hs(sinh_nhat=dt.date(1990, 5, 1)), "K3": _hs(kqc=1), "K4": _hs(hang="EXPLORER"),
		"K5": _hs(hang="")}, [])
	m.dong_ho = lambda: dt.datetime(2026, 12, 29, 10, 0)
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["them_ngay_sinh:K1:2026-12-29"])
	la("bốn tham số mẫu", m.goi[0][2], {"ten_khach": "Lan Anh", "ma_khach": "K1", "hang": "VOYAGER", "tong_diem": "25.400"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua", "T4": "Bỏ qua", "T5": "Bỏ qua"})
	la("không phát voucher", m.voucher_moi(), [])
	la("gửi thử đủ tham số", zk.du_lieu_mau(zk.MAU_THU, TS)[1], [])
