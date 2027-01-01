# -*- coding: utf-8 -*-
"""v928 (anh Việt 21/12/2026): tin Zalo "Đặt sớm hộp Tết Eau de Mùi".

Mời khách đặt sớm hộp Tết. Luật:
  - chỉ khách đã đồng ý nhận tin Zalo, không nằm trong Danh sách không quảng cáo;
  - mặc định chỉ khách có mua trong 365 ngày (sửa được, 0 là mọi khách), khách mua
    gần nhất gửi trước;
  - mỗi khách một tin trong cả mùa Tết, có trần số tin mỗi ngày;
  - tự ngừng từ mùng 1 Tết; mặc định tắt; không voucher.

Mỗi ca chốt một đường lỗi có thật:
  - xếp hàng nghìn dòng chờ một lần: dòng quá 48 giờ bị bỏ, khách mất lượt;
  - dòng chờ quá hạn vẫn chiếm chỗ: lượt chạy lại sau gián đoạn không xếp ai cả ngày
    (Codex #844 với kịch bản cùng kiểu);
  - dòng bị bỏ vì quá hạn chờ chặn khách hết mùa;
  - dòng chờ kẹt qua mùng 1 vẫn gửi lời mời đặt sớm;
  - tin chăm sóc không xét đồng ý lúc gửi (như báo điểm), kịch bản này phải xét;
  - ô số ngày gõ 0 bị hiểu thành 365 (luật "is None", không "or mặc định").
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng.
"""

import datetime as dt
import json
import sqlite3
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _gop  # noqa: E402

D8 = dt.date
fr = zk.frappe
TS = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "hang", "tong_diem")]
BANG = {2027: (D8(2026, 11, 1), D8(2027, 2, 6))}


# ------------------------------------------------------------ phần thuần

@ca("v928 kịch bản: tin chăm sóc không voucher, mặc định 365 ngày sửa được, quét theo ngày, xếp sau cùng")
def _kich_ban():
	kb = zk.kich_ban("dat_som_tet")
	la("tin chăm sóc", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"]), (0, "", 0, 0))
	la("mặc định 365 ngày", (kb["so_ngay"], zk.DAT_SOM_MUA_TRONG), (365, 365))
	dung("ô số ngày có nhãn và nói 0 là mọi khách", "MUA TRONG" in kb["nhan_ngay"] and "Để 0" in kb["goi_y_ngay"])
	la("quét theo ngày", zk.QUET_THEO_NGAY.get("dat_som_tet"), "quet_dat_som_tet")
	la("xếp sau cùng", zk.KICH_BAN[-1]["ma"], "dat_som_tet")
	la("chưa gắn mẫu (dòng mới luôn tắt)", kb["mau"], "")
	la("mùng 1 Tết Đinh Mùi", zk.MUA_TET[2027][1], D8(2027, 2, 6))


@ca("v928 mùa Tết: trong mùa trả năm và mốc; trước mùa, đúng mùng 1, sau Tết, ngày hỏng thì ngoài mùa")
def _mua():
	la("giữa mùa", zk.mua_tet(D8(2026, 12, 21), BANG), (2027, D8(2026, 11, 1), D8(2027, 2, 6)))
	la("ngày đầu mùa", zk.mua_tet(D8(2026, 11, 1), BANG)[0], 2027)
	la("đêm giao thừa vẫn trong mùa", zk.mua_tet(D8(2027, 2, 5), BANG)[0], 2027)
	la("mùng 1 thì ngừng", zk.mua_tet(D8(2027, 2, 6), BANG), None)
	la("trước mùa", zk.mua_tet(D8(2026, 10, 31), BANG), None)
	la("sau Tết", zk.mua_tet(D8(2027, 3, 1), BANG), None)
	la("ngày hỏng", zk.mua_tet(None, BANG), None)
	la("đọc bảng thật", zk.mua_tet(D8(2026, 12, 21))[0], 2027)


@ca("v928 câu hỏi khi bật: nói không voucher, đúng nhóm khách theo số ngày, mỗi khách một tin, ngừng từ mùng 1, trần ngày")
def _cau_bat():
	kb = zk.kich_ban("dat_som_tet")
	cau = zk.cau_bat_kich_ban(kb, {"ma": "dat_som_tet", "so_ngay": 365, "tran_ngay": 500})
	dung("đủ ý", all(x in cau for x in ("khăn bandana", "không kèm voucher", "có mua trong 365 ngày", "mỗi khách một tin", "mùng 1 Tết", "tối đa 500 tin")))
	dung("không nói theo đơn", "mỗi đơn" not in cau)
	cau = zk.cau_bat_kich_ban(kb, {"ma": "dat_som_tet", "so_ngay": 0, "tran_ngay": 300})
	dung("gõ 0 là mọi khách", "mọi khách đã đồng ý" in cau and "có mua trong" not in cau)


# ------------------------------------------------------------ phần chạm hệ

def _quet(cau_hinh, dang_cho, tra_sql, hom_nay=D8(2026, 12, 21)):
	ghi, sql = [], []
	luc = dt.datetime.combine(hom_nay, dt.time(9, 0))

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return list(tra_sql)

	def _count(dt_, loc=None, *a, **k):
		# Số nguyên: mọi dòng còn chờ mới. Danh sách: ngày tạo từng dòng chờ.
		if not isinstance(dang_cho, list):
			return dang_cho
		moc = (loc or {}).get("creation")
		return len([x for x in dang_cho if not moc or x >= moc[1]])

	with um.patch.object(zk, "_cau_hinh", lambda ma: dict(cau_hinh, ma=ma)), \
			um.patch.object(zk, "_bay_gio", lambda: luc), \
			um.patch.object(fr.db, "count", _count, create=True), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_la_khach_gop", _gop), \
			um.patch.object(zk, "_ghi_cho", lambda ma, khoa, kh, **k: ghi.append((ma, khoa, kh)) or True):
		n = zk.quet_dat_som_tet(hom_nay)
	return n, ghi, sql


@ca("v928 quét: tắt hay ngoài mùa thì không đọc gì; chỉ xếp đủ chỗ còn lại; đúng điều kiện khách; khoá theo khách và ngày")
def _quet_tran():
	uv = [("K%03d" % i,) for i in range(70)]
	c = {"bat": 1, "so_ngay": 365, "tran_ngay": 300}
	la("tắt thì không làm gì", _quet({"bat": 0}, 0, uv), (0, [], []))
	la("mùng 1 Tết thì không làm gì", _quet(c, 0, uv, D8(2027, 2, 6)), (0, [], []))
	n, ghi, sql = _quet(c, 300, uv)
	la("đủ dòng chờ cho trần thì không đọc khách", (n, sql), (0, []))
	n, ghi, sql = _quet(c, 280, uv + [("Khách lẻ Online",), ("",)])
	la("chỉ xếp 20 chỗ còn lại", n, 20)
	la("khoá theo khách và ngày", ghi[0], ("dat_som_tet", "dat_som_tet:K000:2026-12-21", "K000"))
	q, ts = sql[0]
	la("tham số: mốc mua 365 ngày, đầu mùa, bỏ dòng quá hạn chờ, đọc dư", ts,
		(D8(2025, 12, 21), D8(2026, 11, 1), zk.MOC_BU_TET, zk.TT_BO, zk.LY_DO_QUA_HAN, zk.TT_CHO, dt.datetime(2026, 12, 19, 9, 0), 70))
	dung("dòng Chờ gửi quá 48 giờ không chặn khách", "and not (t.trang_thai = %s and t.creation < %s)" in q)
	dung("đã đồng ý Zalo", "h.dy_zalo, '') = 'Đồng ý'" in q)
	dung("loại Danh sách không quảng cáo", "khong_quang_cao, 0) = 0" in q)
	dung("loại khách gộp và khách không có số", "la_gop, 0) = 0" in q and "ifnull(h.sdt, '') != '' or ifnull(c.mobile_no, '') != ''" in q)
	dung("lọc lần mua cuối", "h.lan_cuoi >= %s" in q)
	dung("một tin trong mùa: chặn theo kịch bản từ đầu mùa", "t.kich_ban = 'dat_som_tet'" in q and "t.creation >= %s" in q)
	dung("dòng quá hạn chờ không chặn", "not (t.trang_thai = %s and t.loi = %s)" in q)
	dung("not in an toàn với giá trị rỗng", "t.khach is not null" in q)
	dung("khách mua gần nhất trước", "order by h.lan_cuoi desc" in q)
	n, ghi, sql = _quet({"bat": 1, "so_ngay": "0", "tran_ngay": ""}, 0, [("KA",), ("Khách lẻ Online",), ("KB",)])
	dung("gõ 0: không lọc lần mua", "h.lan_cuoi >= %s" not in sql[0][0])
	la("gõ 0: tham số không có mốc mua; trần trống về 300", sql[0][1], (D8(2026, 11, 1), zk.MOC_BU_TET, zk.TT_BO, zk.LY_DO_QUA_HAN, zk.TT_CHO, dt.datetime(2026, 12, 19, 9, 0), 350))
	la("bỏ khách gộp", [g[2] for g in ghi], ["KA", "KB"])
	n, ghi, sql = _quet({"bat": 1, "so_ngay": "", "tran_ngay": 300}, 0, [("KA",)])
	la("trống về 365", sql[0][1][0], D8(2025, 12, 21))


@ca("v928 dòng chờ quá 48 giờ (bị bỏ ngay sau bước quét) không chiếm chỗ; lượt chạy lại sau gián đoạn vẫn xếp khách trong ngày")
def _qua_han():
	c = {"bat": 1, "so_ngay": 365, "tran_ngay": 300}
	cu = [dt.datetime(2026, 12, 18, 9, 0)] * 300
	n, ghi, sql = _quet(c, cu, [("K%03d" % i,) for i in range(400)])
	la("300 dòng quá hạn không chặn", n, 300)
	n, ghi, sql = _quet(c, [dt.datetime(2026, 12, 20, 12, 0)] * 280 + cu, [("K%03d" % i,) for i in range(400)])
	la("chỉ dòng còn hạn chiếm chỗ", n, 20)


# Dữ liệu giả cho ca chạy truy vấn thật (Codex #902): mỗi khách một lý do được hay bị loại.
# Ho So CRM: (name, dy_zalo, khong_quang_cao, la_gop, sdt, lan_cuoi)
HO_SO = [
	("KH-MOI", "Đồng ý", 0, 0, "0900000001", "2026-12-20"),     # được, mua gần nhất
	("KH-CU", "Đồng ý", 0, 0, "", "2026-03-01"),                # được, chỉ có số ở Customer
	("KH-XA", "Đồng ý", 0, 0, "0900000003", "2025-06-01"),      # mua quá 365 ngày
	("KH-CHUA", "", 0, 0, "0900000004", "2026-12-19"),           # chưa đồng ý Zalo
	("KH-KQC", "Đồng ý", 1, 0, "0900000005", "2026-12-18"),     # Danh sách không quảng cáo
	("KH-GOP", "Đồng ý", 0, 1, "0900000006", "2026-12-17"),     # khách gộp
	("KH-NGUNG", "Đồng ý", 0, 0, "0900000007", "2026-12-16"),   # Customer đã ngừng
	("KH-KHONGSO", "Đồng ý", 0, 0, "", "2026-12-15"),           # không có số điện thoại
	("KH-DAGUI", "Đồng ý", 0, 0, "0900000009", "2026-12-14"),   # đã nhận tin mùa này
	("KH-DANGCHO", "Đồng ý", 0, 0, "0900000010", "2026-12-13"), # đang chờ gửi, còn hạn
	("KH-LOI", "Đồng ý", 0, 0, "0900000011", "2026-12-12"),     # tin lỗi mùa này: không gửi lại
	("KH-118", "Đồng ý", 0, 0, "0900000015", "2026-12-12"),     # v1271: không dùng Zalo, chưa thử WhatsApp: mời lại một lần
	("KH-118WA", "Đồng ý", 0, 0, "0900000016", "2026-12-12"),   # v1271: đã thử cả WhatsApp: không gửi lại
	("KH-118GUI", "Đồng ý", 0, 0, "0900000017", "2026-12-12"),  # v1271: có lỗi cũ nhưng đã gửi được qua WhatsApp: không gửi lại
	("KH-118SAU", "Đồng ý", 0, 0, "0900000018", "2026-12-12"),  # v1283: lỗi sau lúc anh Việt chọn bù 9 khách: không bù
	("KH-BOQH", "Đồng ý", 0, 0, "0900000012", "2026-12-11"),    # bị bỏ vì quá hạn chờ: được
	("KH-KETQH", "Đồng ý", 0, 0, "0900000013", "2026-12-10"),   # Chờ gửi quá 48 giờ: được
	("KH-MUATRUOC", "Đồng ý", 0, 0, "0900000014", "2026-12-09"),# tin mùa trước: được
]
# Customer: (name, disabled, mobile_no)
KHACH = [(r[0], 1 if r[0] == "KH-NGUNG" else 0, "0900000002" if r[0] == "KH-CU" else "") for r in HO_SO]
# Tin Zalo Khach: (khach, kich_ban, trang_thai, loi, creation)
TIN = [
	("KH-DAGUI", "dat_som_tet", "Đã gửi", "", "2026-12-01 09:00:00"),
	("KH-DANGCHO", "dat_som_tet", "Chờ gửi", "", "2026-12-20 12:00:00"),
	("KH-LOI", "dat_som_tet", "Lỗi", "Zalo từ chối", "2026-12-02 09:00:00"),
	("KH-118", "dat_som_tet", "Lỗi", zk.y_nghia_loi({"error": -118})[1], "2026-12-02 09:00:00"),
	("KH-118WA", "dat_som_tet", "Lỗi", zk.y_nghia_loi({"error": -118})[1] + ". WhatsApp: hỏng", "2026-12-02 09:00:00"),
	("KH-118GUI", "dat_som_tet", "Lỗi", zk.y_nghia_loi({"error": -118})[1], "2026-12-02 09:00:00"),
	("KH-118GUI", "dat_som_tet", "Đã gửi", "Zalo không gửi được (x), đã gửi qua WhatsApp.", "2026-12-03 09:00:00"),
	("KH-118SAU", "dat_som_tet", "Lỗi", zk.y_nghia_loi({"error": -118})[1], "2026-12-31 07:40:01"),
	("KH-BOQH", "dat_som_tet", "Bỏ qua", zk.LY_DO_QUA_HAN, "2026-12-03 09:00:00"),
	("KH-KETQH", "dat_som_tet", "Chờ gửi", "", "2026-12-18 09:00:00"),
	("KH-MUATRUOC", "dat_som_tet", "Đã gửi", "", "2025-12-20 09:00:00"),
	("KH-MOI", "nhac_sinh_nhat", "Đã gửi", "", "2026-12-15 09:00:00"),  # kịch bản khác không chặn
]


def _sqlite_that():
	db = sqlite3.connect(":memory:")
	db.execute("create table `tabVagabond Ho So CRM` (name, dy_zalo, khong_quang_cao, la_gop, sdt, lan_cuoi)")
	db.execute("create table `tabCustomer` (name, disabled, mobile_no)")
	db.execute("create table `tabVagabond Tin Zalo Khach` (khach, kich_ban, trang_thai, loi, creation)")
	db.executemany("insert into `tabVagabond Ho So CRM` values (?, ?, ?, ?, ?, ?)", HO_SO)
	db.executemany("insert into `tabCustomer` values (?, ?, ?)", KHACH)
	db.executemany("insert into `tabVagabond Tin Zalo Khach` values (?, ?, ?, ?, ?)", TIN)

	def _chay(q, ts=None, *a, **k):
		doi = [x.strftime("%Y-%m-%d %H:%M:%S") if isinstance(x, dt.datetime)
			else x.isoformat() if isinstance(x, dt.date) else x for x in (ts or ())]
		return db.execute(q.replace("%s", "?"), doi).fetchall()
	return _chay


@ca("v928 quét chạy đúng câu truy vấn trên dữ liệu giả: xếp đúng tập khách, đúng thứ tự mua gần nhất trước")
def _quet_that():
	c = {"bat": 1, "so_ngay": 365, "tran_ngay": 300}
	luc = dt.datetime(2026, 12, 21, 9, 0)
	ghi = []
	with um.patch.object(zk, "_cau_hinh", lambda ma: dict(c, ma=ma)), \
			um.patch.object(zk, "_bay_gio", lambda: luc), \
			um.patch.object(fr.db, "count", lambda *a, **k: 0, create=True), \
			um.patch.object(fr.db, "sql", _sqlite_that()), \
			um.patch.object(zk, "_la_khach_gop", lambda kh: False), \
			um.patch.object(zk, "_ghi_cho", lambda ma, khoa, kh, **k: ghi.append(kh) or True):
		n = zk.quet_dat_som_tet(D8(2026, 12, 21))
		la("365 ngày: đúng tập và thứ tự", ghi, ["KH-MOI", "KH-118", "KH-BOQH", "KH-KETQH", "KH-MUATRUOC", "KH-CU"])
		la("số dòng xếp", n, 6)
		c["so_ngay"] = 0
		del ghi[:]
		zk.quet_dat_som_tet(D8(2026, 12, 21))
		la("gõ 0: thêm khách mua xa", ghi, ["KH-MOI", "KH-118", "KH-BOQH", "KH-KETQH", "KH-MUATRUOC", "KH-CU", "KH-XA"])


def _hs(dong_y=True, kqc=0, ten="Lan Anh"):
	return {"ten": ten, "sdt84": "84900000001", "dong_y": dong_y and not kqc, "kqc": kqc, "diem": 25400, "hang": "EXPLORER",
		"sinh_nhat": None}


@ca("v928 gửi: đúng ba tham số mẫu, không voucher; rút đồng ý, vào Danh sách không quảng cáo thì bỏ")
def _gui():
	c = _cau("dat_som_tet", ma_mau="700928", mau_tham_so=json.dumps(TS), ctkm="", so_ngay=365)
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="dat_som_tet:K%d:2026-12-21" % i, trang_thai="Chờ gửi") for i in range(1, 4)]
	m = Moi(c, rows, {"K1": _hs(), "K2": _hs(dong_y=False), "K3": _hs(kqc=1)}, [])
	m.dong_ho = lambda: dt.datetime(2026, 12, 21, 10, 0)
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["dat_som_tet:K1:2026-12-21"])
	la("ba tham số mẫu", m.goi[0][2], {"ten_khach": "Lan Anh", "hang": "EXPLORER", "tong_diem": "25.400"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua"})
	ly = {n: v.get("loi") for d, n, v in m.sv if d == zk.DT_TIN and v.get("trang_thai") == "Bỏ qua"}
	dung("lý do rút đồng ý", "không còn đồng ý" in ly["T2"])
	dung("lý do không quảng cáo", "không quảng cáo" in ly["T3"])
	la("không phát voucher", m.voucher_moi(), [])
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS)
	la("gửi thử đủ tham số", thieu, [])


@ca("v928 gửi: dòng chờ kẹt qua mùng 1 Tết thì bỏ, không gửi lời mời đặt sớm muộn")
def _qua_tet():
	row = D(name="T1", khach="K1", khoa="dat_som_tet:K1:2027-02-05")
	with um.patch.object(zk, "_bay_gio", lambda: dt.datetime(2027, 2, 6, 9, 0)):
		gt, loi = zk._gia_tri_dat_som_tet(row, _hs())
	la("không gửi", gt, None)
	dung("lý do hết mùa", "hết mùa đặt sớm" in loi)
	with um.patch.object(zk, "_bay_gio", lambda: dt.datetime(2027, 2, 5, 9, 0)):
		gt, loi = zk._gia_tri_dat_som_tet(row, _hs())
	la("đêm giao thừa vẫn gửi", loi, "")
