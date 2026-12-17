# -*- coding: utf-8 -*-
"""v888 (anh Việt 17/12/2026): tin Zalo "Nhắc sinh nhật sắp tới".

Lời nhắc trước sinh nhật để khách đặt bánh sớm, chạy riêng với tin chúc mừng sinh
nhật kèm voucher. Luật anh chốt:
  - gửi trước sinh nhật 7 ngày, cho sửa số ngày;
  - mỗi khách một tin mỗi năm, không kèm voucher;
  - chỉ khách đã đồng ý nhận tin Zalo, không nằm trong Danh sách không quảng cáo;
  - tham số mẫu ten_khach, hang, tong_diem.

Mỗi ca chốt một đường lỗi có thật:
  - dùng chung hàm quét với tin chúc mừng mà ghi nhầm khoá của tin voucher: khách
    đã nhận lời nhắc thì mất tin voucher (hay ngược lại);
  - đổi mặc định số ngày của tin chúc mừng (3) khi thêm mặc định 7 cho lời nhắc;
  - tin chăm sóc không xét đồng ý lúc gửi (như báo điểm), kịch bản này phải xét;
  - dòng chờ kẹt quá ngày sinh nhật vẫn gửi lời nhắc muộn.
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau  # noqa: E402

D8 = dt.date
fr = zk.frappe


def _hs(sinh_nhat=None, dong_y=True, kqc=0, ten="Lan Anh"):
	return {"ten": ten, "sdt84": "84900000001", "dong_y": dong_y and not kqc, "kqc": kqc, "diem": 25400, "hang": "EXPLORER",
		"sinh_nhat": sinh_nhat}


# ------------------------------------------------------------ v888 Nhắc sinh nhật sắp tới

TS_NHAC_SN = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "hang", "tong_diem")]


@ca("v888 nhắc sinh nhật: tin chăm sóc không voucher, mặc định 7 ngày sửa được, quét theo ngày, chạy riêng với tin chúc mừng kèm voucher")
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


@ca("v888 quét nhắc sinh nhật: đúng 7 ngày nữa (trống về 7, sửa được), khoá riêng theo kịch bản và năm, chỉ khách đồng ý và ngoài Danh sách không quảng cáo; tin voucher không bị đụng")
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


@ca("v888 gửi nhắc sinh nhật: đúng ba tham số mẫu, không voucher; rút đồng ý, vào Danh sách không quảng cáo, sinh nhật đã qua thì bỏ")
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
