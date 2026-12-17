# -*- coding: utf-8 -*-
"""v886 (anh Việt 17/12/2026): tin Zalo "Mời khách thêm ngày sinh".

Khách chưa có ngày sinh thì không bao giờ nhận tin chúc mừng sinh nhật kèm voucher.
Kịch bản này mời họ vào trang thành viên thêm ngày sinh. Luật anh chốt:
  - chỉ khách đã đồng ý nhận tin Zalo, chưa có ngày sinh, ngoài Danh sách không quảng cáo;
  - mỗi khách tối đa một tin trong 180 ngày, có trần số tin mỗi ngày;
  - ngay trước khi gửi xem lại, khách đã thêm ngày sinh thì bỏ qua;
  - xem trước số khách sẽ nhận; mặc định tắt.

Mỗi ca chốt một đường lỗi có thật:
  - xếp hàng nghìn dòng chờ một lần: dòng quá 48 giờ bị bỏ, khách mất lượt;
  - khách thêm ngày sinh giữa lúc quét và lúc gửi vẫn nhận lời mời;
  - khách rút đồng ý hay vào Danh sách không quảng cáo vẫn nhận tin (tin chăm sóc
    như báo điểm không xét đồng ý, kịch bản này phải xét);
  - số xem trước đếm theo điều kiện khác với điều kiện quét;
  - ô không gửi lại gõ 0 bị hiểu thành 180 (luật "is None", không "or mặc định").
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng. Nút và tấm
Xem trước kiểm bằng màn thật ở hanh_vi/zalo_kb_621.js (bấm qua trình xử lý của màn).
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _gop  # noqa: E402

D8 = dt.date
fr = zk.frappe

# Bộ tham số dự kiến của mẫu mời thêm ngày sinh (Marketing đăng ký sau PR này).
TS_MOI = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "ma_khach")]


# ------------------------------------------------------------ phần thuần

@ca("v886 kịch bản: tin chăm sóc không voucher, không tính trần tuần, 180 ngày, quét theo ngày, có xem trước, xếp sau cùng")
def _kich_ban():
	kb = zk.kich_ban("moi_sinh_nhat")
	la("tin chăm sóc", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"]), (0, "", 0, 0))
	la("không gửi lại 180 ngày", kb["nhac_lai"], 180)
	la("chưa gắn mẫu (dòng mới luôn tắt)", kb["mau"], "")
	la("quét theo ngày", zk.QUET_THEO_NGAY.get("moi_sinh_nhat"), "quet_moi_sinh_nhat")
	dung("có xem trước", kb.get("xem_truoc"))
	dung("chỉ kịch bản này có xem trước", [k["ma"] for k in zk.KICH_BAN if k.get("xem_truoc")] == ["moi_sinh_nhat"])
	la("xếp sau cùng (ưu tiên thấp nhất)", zk.KICH_BAN[-1]["ma"], "moi_sinh_nhat")
	dung("ô số ngày gửi không hiện (không dùng)", not kb.get("nhan_ngay"))
	dung("ô không gửi lại có nhãn", "KHÔNG GỬI LẠI" in kb["nhan_nhac"])
	dung("giải thích nói Danh sách không quảng cáo và xem lại trước khi gửi",
		"không quảng cáo" in kb["giai_thich"] and "đã thêm ngày sinh thì bỏ qua" in kb["giai_thich"])


@ca("v886 ô không gửi lại: trống, chữ, số âm về 180; gõ 0 là 0, không bị đổi thành 180")
def _nhac_lai():
	for v in ("", None, "abc", "-3"):
		la("về 180: %r" % (v,), zk.nhac_lai_moi_sn(v), 180)
	la("gõ 0", zk.nhac_lai_moi_sn("0"), 0)
	la("gõ 90", zk.nhac_lai_moi_sn(90), 90)


@ca("v886 câu xem trước: trừ khách đã mời, tính số ngày gửi hết theo trần, trần 0 nói rõ, số liệu hỏng không làm vỡ")
def _xem_truoc():
	r = zk.cau_xem_truoc_moi_sn({"du": 2450, "da_moi": 450, "dang_cho": 12}, 300, 180)
	la("sẽ nhận", r["se_nhan"], 2000)
	la("số ngày gửi hết (làm tròn lên)", r["so_ngay"], 7)
	dung("câu đủ điều kiện", "2.450 khách đã đồng ý nhận tin Zalo mà chưa có ngày sinh" in r["dong"][0])
	dung("câu đã mời", "450 khách đã nhận lời mời trong 180 ngày qua" in r["dong"][1])
	dung("câu trần", any("trần 300 tin mỗi ngày, gửi hết trong khoảng 7 ngày" in d for d in r["dong"]))
	dung("câu đang chờ là một phần của số sẽ nhận", any("Trong số sẽ nhận, đã xếp chờ gửi: 12 tin" in d for d in r["dong"]))
	r = zk.cau_xem_truoc_moi_sn({"du": 10, "da_moi": 0}, "0", 180)
	la("trần 0: không có số ngày", (r["se_nhan"], r["so_ngay"]), (10, 0))
	dung("trần 0 nói rõ", any("Trần số tin mỗi ngày đang là 0" in d for d in r["dong"]))
	r = zk.cau_xem_truoc_moi_sn({"du": 5, "da_moi": 9}, 300, 180)
	la("đã mời không vượt đủ điều kiện", r["se_nhan"], 0)
	r = zk.cau_xem_truoc_moi_sn(None, "", 180)
	la("số hỏng về 0, trần trống về 300", (r["se_nhan"], r["so_ngay"]), (0, 0))
	for d in zk.cau_xem_truoc_moi_sn({"du": 3}, 300, 180)["dong"]:
		dung("không em dash: " + d, "\u2014" not in d and "\u2013" not in d)


@ca("v886 câu hỏi khi bật: nói khách cũ, chưa có ngày sinh, trần ngày, nhắc Xem trước; không nói theo đơn")
def _cau_bat():
	cau = zk.cau_bat_kich_ban(zk.kich_ban("moi_sinh_nhat"), {"ma": "moi_sinh_nhat", "tran_ngay": 1000})
	dung("khách cũ", "kể cả khách cũ" in cau)
	dung("chưa có ngày sinh", "chưa có ngày sinh" in cau)
	dung("trần ngày", "tối đa 1.000 tin mỗi ngày" in cau)
	dung("nhắc Xem trước", "Xem trước" in cau)
	dung("không nói theo đơn", "mỗi đơn" not in cau)


# ------------------------------------------------------------ phần chạm hệ

def _quet(cau_hinh, dang_cho, tra_sql, hom_nay=D8(2026, 12, 17)):
	ghi, sql = [], []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return list(tra_sql)

	luc = dt.datetime.combine(hom_nay, dt.time(9, 0))

	def _count(dt_, loc=None, *a, **k):
		# Lớp giả đếm dòng chờ: số nguyên là mọi dòng còn chờ mới; danh sách là ngày tạo từng dòng.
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
		n = zk.quet_moi_sinh_nhat(hom_nay)
	return n, ghi, sql


@ca("v886 Codex #844: dòng chờ quá 48 giờ (sẽ bị bỏ ngay sau bước quét) không chiếm chỗ; lượt chạy lại sau gián đoạn vẫn xếp khách mới trong ngày")
def _quet_qua_han():
	c = {"bat": 1, "nhac_lai_ngay": 180, "tran_ngay": 300}
	cu = [dt.datetime(2026, 12, 14, 9, 0)] * 300  # 72 giờ trước: quá hạn chờ
	n, ghi, sql = _quet(c, cu, [("K%03d" % i,) for i in range(400)])
	la("300 dòng quá hạn không chặn: xếp đủ 300 chỗ", n, 300)
	moi = [dt.datetime(2026, 12, 16, 12, 0)] * 280 + cu  # 21 giờ trước: còn hạn
	n, ghi, sql = _quet(c, moi, [("K%03d" % i,) for i in range(400)])
	la("chỉ dòng còn hạn chiếm chỗ", n, 20)


@ca("v886 quét: tắt thì không đọc gì; chỉ xếp đủ chỗ còn lại của trần ngày; đúng điều kiện khách; khoá theo khách và ngày")
def _quet_tran():
	uv = [("K%03d" % i,) for i in range(70)]
	n, ghi, sql = _quet({"bat": 0}, 0, uv)
	la("tắt thì không làm gì", (n, ghi, sql), (0, [], []))
	c = {"bat": 1, "nhac_lai_ngay": 180, "tran_ngay": 300}
	n, ghi, sql = _quet(c, 300, uv)
	la("đủ dòng chờ cho trần thì không đọc khách", (n, sql), (0, []))
	n, ghi, sql = _quet(c, 280, uv + [("Khách lẻ Online",), ("",)])
	la("chỉ xếp 20 chỗ còn lại", n, 20)
	la("khoá theo khách và ngày", ghi[0], ("moi_sinh_nhat", "moi_sinh_nhat:K000:2026-12-17", "K000"))
	q, ts = sql[0]
	la("tham số câu đọc: 180 ngày, bỏ dòng quá hạn chờ, đọc dư", ts, (D8(2026, 6, 20), zk.TT_BO, zk.LY_DO_QUA_HAN, 70))
	dung("chưa có ngày sinh", "c.vgb_sinh_nhat is null" in q)
	dung("đã đồng ý Zalo", "h.dy_zalo, '') = 'Đồng ý'" in q)
	dung("loại Danh sách không quảng cáo", "khong_quang_cao, 0) = 0" in q)
	dung("loại khách gộp", "la_gop, 0) = 0" in q)
	dung("loại khách không có số", "ifnull(h.sdt, '') != '' or ifnull(c.mobile_no, '') != ''" in q)
	dung("not in an toàn với giá trị rỗng", "t.khach is not null" in q)
	dung("chặn khách đã mời trong khoảng", "not c.name in (select t.khach" in q and "kich_ban = 'moi_sinh_nhat'" in q)
	dung("khách mua gần nhất trước", "order by h.lan_cuoi desc" in q)
	n, ghi, sql = _quet({"bat": 1, "nhac_lai_ngay": "", "tran_ngay": ""}, 0, [("KA",), ("Khách lẻ Online",), ("KB",)])
	la("trống: 180 ngày, trần 300", (sql[0][1][0], sql[0][1][3]), (D8(2026, 6, 20), 350))
	la("bỏ khách gộp", [g[2] for g in ghi], ["KA", "KB"])
	n, ghi, sql = _quet({"bat": 1, "nhac_lai_ngay": "0", "tran_ngay": 300}, 0, [("KA",)])
	la("gõ 0 thì không chặn theo ngày (mốc là hôm nay)", sql[0][1][0], D8(2026, 12, 17))


@ca("v886 xem trước dùng ĐÚNG điều kiện quét (một nguồn TU_MOI_SN, DA_MOI_SN), đếm theo cài đặt đã lưu, không gửi gì")
def _xem_truoc_he():
	sql = []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return [[120]] if " and c.name in" in q else [[1000]]

	with um.patch.object(zk, "_quyen", lambda *a, **k: None), \
			um.patch.object(zk, "_dam_bao", lambda: None), \
			um.patch.object(zk, "_bay_gio", lambda: dt.datetime(2026, 12, 17, 9, 0)), \
			um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 0, "nhac_lai_ngay": 180, "tran_ngay": 200}), \
			um.patch.object(fr.db, "count", lambda *a, **k: 0, create=True), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_gui_mau", lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được gửi"))):
		r = zk.xem_truoc_kich_ban("moi_sinh_nhat")
	la("sẽ nhận", r["se_nhan"], 880)
	la("số ngày gửi hết với trần 200", r["so_ngay"], 5)
	la("tên và trạng thái", (r["ten"], r["bat"]), ("Mời khách thêm ngày sinh", 0))
	dung("đếm đủ điều kiện bằng đúng điều kiện quét", sql[0][0] == "select count(*)" + zk.TU_MOI_SN)
	dung("đếm đã nhận trên đúng điều kiện quét", sql[1][0] == "select count(*)" + zk.TU_MOI_SN + " and" + zk.DA_NHAN_MOI_SN)
	la("tham số: dòng Chờ gửi không tính là đã nhận (Codex #844 P2)", sql[1][1], (D8(2026, 6, 20), zk.TT_CHO, zk.TT_BO, zk.LY_DO_QUA_HAN))
	dung("đã nhận bỏ dòng còn chờ", "t.trang_thai != %s" in zk.DA_NHAN_MOI_SN)
	dung("chặn xếp trùng vẫn tính cả dòng chờ", "t.trang_thai != %s" not in zk.DA_MOI_SN)
	dung("hai điều kiện cùng khung khách và mốc", zk.DA_MOI_SN.startswith(zk._DONG_MOI_SN) and zk.DA_NHAN_MOI_SN.startswith(zk._DONG_MOI_SN))
	try:
		with um.patch.object(zk, "_quyen", lambda *a, **k: None):
			zk.xem_truoc_kich_ban("bao_diem")
		dung("kịch bản không có xem trước phải báo lỗi", False)
	except Exception as e:
		dung("kịch bản khác báo câu dễ hiểu", "chưa có phần xem trước" in str(e))


def _hs(sinh_nhat=None, dong_y=True, kqc=0, ten="Lan Anh"):
	return {"ten": ten, "sdt84": "84900000001", "dong_y": dong_y and not kqc, "kqc": kqc, "diem": 25400, "hang": "EXPLORER",
		"sinh_nhat": sinh_nhat}


@ca("v886 gửi: xem lại hồ sơ ngay trước khi gửi; đã thêm ngày sinh, rút đồng ý, vào Danh sách không quảng cáo thì bỏ; không voucher")
def _gui():
	c = _cau("moi_sinh_nhat", ma_mau="700886", mau_tham_so=json.dumps(TS_MOI), ctkm="")
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="moi_sinh_nhat:K%d:2026-12-17" % i, trang_thai="Chờ gửi") for i in range(1, 5)]
	m = Moi(c, rows, {"K1": _hs(), "K2": _hs(sinh_nhat=D8(1992, 3, 8)), "K3": _hs(dong_y=False), "K4": _hs(kqc=1)}, [])
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["moi_sinh_nhat:K1:2026-12-17"])
	la("tham số", m.goi[0][2], {"ten_khach": "Lan Anh", "ma_khach": "K1"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua", "T4": "Bỏ qua"})
	ly = {n: v.get("loi") for d, n, v in m.sv if d == zk.DT_TIN and v.get("trang_thai") == "Bỏ qua"}
	dung("lý do đã thêm ngày sinh", "đã thêm ngày sinh" in ly["T2"])
	dung("lý do rút đồng ý", "không còn đồng ý" in ly["T3"])
	dung("lý do không quảng cáo", "không quảng cáo" in ly["T4"])
	la("không phát voucher", m.voucher_moi(), [])
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS_MOI)
	la("gửi thử đủ tham số", thieu, [])


# ------------------------------------------------------------ v886 Nhắc sinh nhật sắp tới

TS_NHAC_SN = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "hang", "tong_diem")]


@ca("v886 nhắc sinh nhật: tin chăm sóc không voucher, mặc định 7 ngày sửa được, quét theo ngày, chạy riêng với tin chúc mừng kèm voucher")
def _nhac_sn_kb():
	kb = zk.kich_ban("nhac_sinh_nhat")
	la("tin chăm sóc, không voucher, không tính trần tuần", (kb["km"], kb["kieu"], kb["tran_tuan"], kb["doi_chung"]), (0, "", 0, 0))
	la("mặc định 7 ngày", kb["so_ngay"], 7)
	dung("ô số ngày có nhãn để sửa", "TRƯỚC SINH NHẬT" in kb["nhan_ngay"])
	la("quét theo ngày", zk.QUET_THEO_NGAY.get("nhac_sinh_nhat"), "quet_nhac_sinh_nhat")
	la("chưa gắn mẫu (dòng mới luôn tắt)", kb["mau"], "")
	la("tin chúc mừng kèm voucher giữ nguyên", (zk.kich_ban("sinh_nhat")["km"], zk.kich_ban("sinh_nhat")["so_ngay"]), (1, 3))
	cau = zk.cau_bat_kich_ban(kb, {"ma": "nhac_sinh_nhat", "so_ngay": 10, "tran_ngay": 300})
	dung("câu bật nói không voucher, số ngày, mỗi năm, trần", all(x in cau for x in ("không kèm voucher", "10 ngày", "mỗi năm", "tối đa 300 tin")))


def _quet_sn(ma, cau_hinh, tra_sql, hom_nay=D8(2026, 12, 17)):
	ghi, sql = [], []

	def _sql(q, ts=None, *a, **k):
		sql.append((q, ts))
		return [D(khach=k) for k in tra_sql]

	with um.patch.object(zk, "_cau_hinh", lambda m: dict(cau_hinh, ma=m) if m == ma else {"bat": 0}), \
			um.patch.object(fr.db, "sql", _sql), \
			um.patch.object(zk, "_ghi_cho", lambda m, khoa, kh, **k: ghi.append((m, khoa, kh)) or True):
		n = zk.QUET_THEO_NGAY[ma] and getattr(zk, zk.QUET_THEO_NGAY[ma])(hom_nay)
	return n, ghi, sql


@ca("v886 quét nhắc sinh nhật: đúng 7 ngày nữa (trống về 7, sửa được), khoá riêng theo kịch bản và năm, chỉ khách đồng ý và ngoài Danh sách không quảng cáo; tin voucher không bị đụng")
def _nhac_sn_quet():
	n, ghi, sql = _quet_sn("nhac_sinh_nhat", {"bat": 1, "so_ngay": ""}, ["K1"])
	la("trống về 7 ngày: sinh nhật 24/12", sql[0][1], [12, 24])
	la("khoá riêng theo kịch bản và năm", ghi, [("nhac_sinh_nhat", "nhac_sinh_nhat:K1:2026", "K1")])
	q = sql[0][0]
	dung("chỉ khách đồng ý Zalo", "h.dy_zalo, '') = 'Đồng ý'" in q)
	dung("loại Danh sách không quảng cáo", "khong_quang_cao, 0) = 0" in q)
	n, ghi, sql = _quet_sn("nhac_sinh_nhat", {"bat": 1, "so_ngay": 20}, ["K2"])
	la("sửa 20 ngày: sinh nhật 06/01 năm sau, khoá năm sau", (sql[0][1], ghi[0][1]), ([1, 6], "nhac_sinh_nhat:K2:2027"))
	n, ghi, sql = _quet_sn("nhac_sinh_nhat", {"bat": 0, "so_ngay": 7}, ["K1"])
	la("tắt thì không đọc gì", (n, ghi, sql), (0, [], []))
	n, ghi, sql = _quet_sn("sinh_nhat", {"bat": 1, "so_ngay": ""}, ["K1"])
	la("tin chúc mừng kèm voucher giữ mặc định 3 ngày và khoá cũ", (sql[0][1], ghi[0][:2]), ([12, 20], ("sinh_nhat", "sinh_nhat:K1:2026")))


@ca("v886 gửi nhắc sinh nhật: đúng ba tham số mẫu, không voucher; rút đồng ý, vào Danh sách không quảng cáo, sinh nhật đã qua thì bỏ")
def _nhac_sn_gui():
	c = _cau("nhac_sinh_nhat", ma_mau="700887", mau_tham_so=json.dumps(TS_NHAC_SN), ctkm="", so_ngay=7)
	sn = D8(1990, 11, 5)  # BAY_GIO của bộ giả là 29/10/2026: sinh nhật 05/11 còn 7 ngày.
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="nhac_sinh_nhat:K%d:2026" % i, trang_thai="Chờ gửi") for i in range(1, 5)]
	m = Moi(c, rows, {"K1": _hs(sinh_nhat=sn), "K2": _hs(sinh_nhat=sn, dong_y=False), "K3": _hs(sinh_nhat=sn, kqc=1),
		"K4": _hs(sinh_nhat=D8(1990, 10, 20))}, [])
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho K1", [g[3] for g in m.goi], ["nhac_sinh_nhat:K1:2026"])
	la("ba tham số mẫu", m.goi[0][2], {"ten_khach": "Lan Anh", "hang": "EXPLORER", "tong_diem": "25.400"})
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua", "T3": "Bỏ qua", "T4": "Bỏ qua"})
	ly = {n: v.get("loi") for d, n, v in m.sv if d == zk.DT_TIN and v.get("trang_thai") == "Bỏ qua"}
	dung("lý do rút đồng ý", "không còn đồng ý" in ly["T2"])
	dung("lý do không quảng cáo", "không quảng cáo" in ly["T3"])
	dung("lý do đã qua sinh nhật", "đã qua sinh nhật" in ly["T4"])
	la("không phát voucher", m.voucher_moi(), [])
	_, thieu = zk.du_lieu_mau(zk.MAU_THU, TS_NHAC_SN)
	la("gửi thử đủ tham số", thieu, [])
