# -*- coding: utf-8 -*-
"""v646 (bếp Pastry báo 09/11/2026): "Đếm hôm nay" chia 10 món giống hệt nhau
nhiều ngày liền.

Site thật: KK-26-00072 (05/11) tới KK-26-00080 (09/11) của kho Pastry - Nguyên
liệu cùng đúng 10 mã. Bếp đếm và bấm Chốt phiếu mỗi sáng, phiếu sang "Chờ
duyệt" và nằm đó chờ quản lý ghi sổ; lịch xoay vòng chỉ coi "Đã chốt" và "Đã
ghi sổ" là đã đếm, nên sáng hôm sau 10 món vừa cân lại "chưa đếm bao giờ" và
lên đầu danh sách.

Ca chạy CÂU SQL THẬT của kiem_ke trên sqlite (khuôn Kho của
thu_zalo_645_sql), dựng đúng chuỗi thao tác của bếp: sáng 1 máy chia, bếp
đếm, chốt (Chờ duyệt), sáng 2 máy chia lại.
"""

import datetime as dt
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import kiem_ke as kk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_645_sql import Kho  # noqa: E402

KHO = "Pastry - Nguyên liệu - TV"
KHO_TONG = "Kho tổng 307 - TV"


class KhoKK(Kho):
	BANG = {
		"tabBin": ["item_code", "warehouse", "actual_qty", "stock_value"],
		"tabItem": ["name", "item_name", "item_group", "stock_uom", "disabled"],
		"tabPhieu Kiem Ke": ["name", "kho", "ngay_kiem", "trang_thai"],
		"tabChi Tiet Kiem Ke": ["name", "parent", "item_code", "da_dem"],
		"tabStock Ledger Entry": ["item_code", "warehouse", "actual_qty", "voucher_type", "is_cancelled", "posting_date"],
	}


def _dung_kho(so_mon=40):
	k = KhoKK()
	for i in range(so_mon):
		ma = "NVL%03d" % i
		k.them("tabItem", name=ma, item_name="Món %d" % i, item_group="Nguyên vật liệu", stock_uom="Gram", disabled=0)
		# giá trị giảm dần: món 0 đắt nhất
		k.them("tabBin", item_code=ma, warehouse=KHO, actual_qty=10, stock_value=1000000 - i * 1000)
	return k


def _lich(k, ngay, kho=KHO):
	with um.patch.object(kk.frappe.db, "sql", k.sql), um.patch.object(kk, "nowdate", lambda: ngay), \
			um.patch.object(kk, "getdate", lambda v: dt.date.fromisoformat(str(v)[:10])), \
			um.patch.object(kk, "add_days", lambda d, n: dt.date.fromisoformat(str(d)[:10]) + dt.timedelta(days=n)), \
			um.patch.object(kk, "duoc_duyet", lambda: False):
		return kk.lich_kho(kho, kk.MOI_NGAY_BEP)


def _bep_dem(k, ten, ngay, ma_ds, trang_thai):
	k.them("tabPhieu Kiem Ke", name=ten, kho=KHO, ngay_kiem=ngay, trang_thai=trang_thai)
	for i, ma in enumerate(ma_ds):
		k.them("tabChi Tiet Kiem Ke", name="%s-%d" % (ten, i), parent=ten, item_code=ma, da_dem=1)


@ca("v646 Đếm hôm nay: bếp đã đếm và chốt (Chờ duyệt, quản lý chưa ghi sổ) thì sáng hôm sau máy chia 10 món KHÁC, không lặp lại")
def _cho_duyet_khong_lap():
	k = _dung_kho()
	sang1 = [d["ma_hang"] for d in _lich(k, "2026-11-05")["dong"]]
	la("sáng 1 chia đủ 10 món", len(sang1), 10)
	_bep_dem(k, "KK-1", "2026-11-05", sang1, "Chờ duyệt")
	sang2 = [d["ma_hang"] for d in _lich(k, "2026-11-06")["dong"]]
	la("sáng 2 vẫn đủ 10 món", len(sang2), 10)
	la("sáng 2 không trùng món nào của sáng 1", sorted(set(sang1) & set(sang2)), [])
	_bep_dem(k, "KK-2", "2026-11-06", sang2, "Chờ duyệt")
	sang3 = [d["ma_hang"] for d in _lich(k, "2026-11-07")["dong"]]
	la("sáng 3 không trùng hai sáng trước", sorted(set(sang3) & (set(sang1) | set(sang2))), [])


@ca("v646 Đếm hôm nay: phiếu bị huỷ hay còn đang đếm dở thì món đó vẫn được chia lại; đã chốt, đã ghi sổ thì không")
def _trang_thai_khac():
	k = _dung_kho()
	sang1 = [d["ma_hang"] for d in _lich(k, "2026-11-05")["dong"]]
	_bep_dem(k, "KK-H", "2026-11-05", sang1[:3], "Đã huỷ")
	_bep_dem(k, "KK-D", "2026-11-05", sang1[3:6], "Đang kiểm")
	_bep_dem(k, "KK-C", "2026-11-05", sang1[6:8], "Đã chốt")
	_bep_dem(k, "KK-G", "2026-11-05", sang1[8:], "Đã ghi sổ")
	sang2 = set(d["ma_hang"] for d in _lich(k, "2026-11-06")["dong"])
	dung("huỷ: chia lại", set(sang1[:3]) <= sang2)
	dung("đang đếm dở: chia lại", set(sang1[3:6]) <= sang2)
	la("đã chốt, đã ghi sổ: không chia lại", sorted(set(sang1[6:]) & sang2), [])


@ca("v646 Đếm hôm nay: món đã đếm (chờ duyệt) quay lại đúng chu kỳ, món đắt (hạng A) sau 7 ngày")
def _quay_lai_dung_chu_ky():
	k = _dung_kho(12)
	sang1 = [d["ma_hang"] for d in _lich(k, "2026-11-01")["dong"]]
	_bep_dem(k, "KK-1", "2026-11-01", sang1, "Chờ duyệt")
	sau6 = set(d["ma_hang"] for d in _lich(k, "2026-11-07")["dong"])
	dung("món 0 (hạng A) chưa tới hạn sau 6 ngày", "NVL000" not in sau6)
	sau7 = set(d["ma_hang"] for d in _lich(k, "2026-11-08")["dong"])
	dung("món 0 (hạng A) tới hạn sau 7 ngày", "NVL000" in sau7)


def _nhan(k, ma, sl, ngay="2026-12-20", kho=KHO, loai="Stock Entry", huy=0):
	k.them("tabStock Ledger Entry", item_code=ma, warehouse=kho, actual_qty=sl, voucher_type=loai, is_cancelled=huy, posting_date=ngay)


def _ma(k, ngay, **q):
	return [d["ma_hang"] for d in _lich(k, ngay, **q)["dong"]]


@ca("v1284 Đếm hôm nay: món tồn sổ cao hơn lượng nhận 30 ngày lên trước món chưa đếm, dù rẻ hơn và vẫn 10 món")
def _so_vo_ly_len_truoc():
	k = _dung_kho()
	_bep_dem(k, "KK-CU", "2026-11-01", ["NVL030", "NVL020", "NVL025"], "Đã ghi sổ")
	_nhan(k, "NVL030", 4)
	_nhan(k, "NVL030", 5)
	_nhan(k, "NVL020", 3)
	_nhan(k, "NVL025", 6)
	_nhan(k, "NVL025", 6)
	ra = _lich(k, "2026-12-31")
	ds = [d["ma_hang"] for d in ra["dong"]]
	la("hai món vô lý đứng đầu, món đắt trước; NVL025 nhận 12, còn 10 là hợp lý nên không lên", ds[:3], ["NVL020", "NVL030", "NVL000"])
	la("vẫn 10 món", len(ds), 10)
	dung("không lộ cho người đếm món nào bị nghi", not any("vo_ly" in d for d in ra["dong"]))


@ca("v1284 Đếm hôm nay: đếm xong thì món đó nhường chỗ, hôm sau tới món vô lý kế tiếp, sau 7 ngày không chiếm đầu lại")
def _dem_xong_nhuong_cho():
	k = _dung_kho()
	for i in range(10, 25):
		_nhan(k, "NVL%03d" % i, 2)
	ngay1 = _ma(k, "2026-12-20")
	la("ngày 1 toàn món vô lý", ngay1, ["NVL%03d" % i for i in range(10, 20)])
	_bep_dem(k, "KK-1", "2026-12-20", ngay1, "Đã ghi sổ")
	ngay2 = _ma(k, "2026-12-21")
	la("ngày 2: 5 món vô lý còn lại rồi tới món chưa đếm", ngay2, ["NVL%03d" % i for i in list(range(20, 25)) + list(range(0, 5))])
	_bep_dem(k, "KK-2", "2026-12-21", ngay2, "Đã ghi sổ")
	la("sau 7 ngày món chưa đếm vẫn trước món vừa đếm", _ma(k, "2026-12-28"),
		["NVL%03d" % i for i in list(range(5, 10)) + list(range(25, 30))])


@ca("v1284 Đếm hôm nay: phiếu kiểm kê, phiếu huỷ, hàng về quá 30 ngày, kho khác không tính là hàng nhận; Kho tổng giữ cách cũ")
def _khong_nham():
	k = _dung_kho()
	_nhan(k, "NVL030", 4, loai="Stock Reconciliation")
	_nhan(k, "NVL031", 4, huy=1)
	_nhan(k, "NVL032", 4, ngay="2026-11-30")
	_nhan(k, "NVL033", 4, kho="Baker - Nguyên liệu - TV")
	_nhan(k, "NVL034", -4)
	la("không món nào bị đẩy lên", _ma(k, "2026-12-31"), ["NVL%03d" % i for i in range(10)])
	_nhan(k, "NVL035", 4, ngay="2026-12-01")
	la("đúng 30 ngày thì tính", _ma(k, "2026-12-31")[0], "NVL035")
	k.db.execute("update `tabBin` set warehouse = ?", [KHO_TONG])
	k.db.execute("update `tabStock Ledger Entry` set warehouse = ?", [KHO_TONG])
	la("Kho tổng dự trữ: không áp", _ma(k, "2026-12-31", kho=KHO_TONG), ["NVL%03d" % i for i in range(10)])
	la("mốc 30 ngày: đếm 29 ngày trước thì thôi, 30 ngày thì xét", [kk.ton_vo_ly(9, 3, n) for n in (29, 30, None)], [False, True, True])
