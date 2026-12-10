# -*- coding: utf-8 -*-
"""v771: màn Hoá đơn chưa trừ kho đếm chip và Xuất Excel trên tập ĐỦ (Khải 10/12/2026).

Trước v771, `_tap` cắt 500 tờ mới nhất TRƯỚC khi đếm chip và lọc chặng: một
tháng hơn 500 tờ thì chip "Chưa trừ kho" chỉ là số trong 500 tờ đó, màn báo
"Máy chỉ đọc 500 hoá đơn" và kế toán phải xuất từng vài ngày rồi ghép. Sổ mẫu
lỗi loại 2 (đọc thiếu, lọc sau khi cắt).

Ca dựng 1.234 tờ giả qua bản giả cơ sở dữ liệu trả lời đúng các câu đọc theo
lô, rồi gọi THẬT ds_chua_tru_kho và xuat_ds. Dữ liệu giả cùng dạng.
"""
from unittest.mock import patch

from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la

KHO = "Kho Thử - TV"
N = 1234


def _to(i):
	"""Tờ thứ i: chẵn còn chờ (Chưa trừ kho), lẻ đã trừ bù đủ; mới nhất trước."""
	cho = i % 2 == 0
	return Doi(name="HDB-THU-%05d" % i, posting_date="2026-12-%02d" % (1 + i % 28), posting_time="10:00:00",
		customer_name="Khách lẻ", grand_total=50000, vgb_quay="", vgb_chua_tru_kho=1 if cho else 0,
		vgb_ly_do_chua_tru_kho="", vgb_tru_bu="" if cho else "Đủ", vgb_tru_kho_ban=1, update_stock=0, docstatus=1)


class Gia:
	"""Bản giả cơ sở dữ liệu: trả lời đúng các câu đọc theo lô, đếm số câu."""

	def __init__(self, n):
		self.to = [_to(i) for i in range(n)]
		self.cau = []
		self.get_doc = 0

	def sql(self, q, a=None, as_dict=False, **k):
		self.cau.append(q)
		ten = (a or {}).get("ten", ()) if isinstance(a, dict) else ()
		if "tabSales Invoice Item" in q:
			return [Doi(parent=t, item_code="BANU-THU", stock_qty=2) for t in ten]
		if "tabPacked Item" in q:
			return []
		if "Stock Ledger Entry" in q:
			return []
		if "Stock Entry Detail" in q:
			# Tờ lẻ đã trừ bù đủ 2 cái bằng phiếu xuất dùng.
			return [(t, "BANU-THU", KHO, 2.0) for t in ten if int(t[-5:]) % 2]
		return []

	def get_all(self, dt, **k):
		if dt == "Sales Invoice":
			return list(self.to)
		if dt == "Stock Entry":
			lo = k["filters"]["vgb_hd_tru_bu"][1]
			return [Doi(name="PXD-" + t[-5:], vgb_hd_tru_bu=t) for t in lo if int(t[-5:]) % 2]
		return []


def _chay(ham, n=N, **kw):
	g = Gia(n)
	import frappe
	db = Doi(sql=g.sql)

	def _doc(*a, **k):
		g.get_doc += 1
		return Doi()
	with patch.object(frappe, "db", db), \
			patch.object(frappe, "get_all", g.get_all), \
			patch.object(frappe, "get_doc", _doc), \
			patch.object(frappe, "get_cached_value", lambda dt, ma, o: 1 if o == "is_stock_item" else ma, create=True), \
			patch.object(tb, "_kiem_xem", lambda: None), \
			patch.object(tb, "_vai", lambda: {"Accounts User"}), \
			patch.object(tb, "_kho_diem_ban", lambda r: KHO), \
			patch.object(tb, "_ton", lambda cap, khoa=False: {k: 0.0 for k in cap}), \
			patch("vagabond.diem_ban.ten_diem", lambda: {"SALES": "Sales Online"}), \
			patch("vagabond.diem_ban.ma_theo_quay", lambda q: "SALES"), \
			patch("vagabond.diem_ban.ds", lambda: []), \
			patch("vagabond.hach_toan_kho._moc", lambda o: ""), \
			patch("vagabond.khung.cong_cu_ds.khoang_ky", lambda ky, hn, tu=None, den=None: ("2026-12-01", "2026-12-31")):
		return ham(**kw), g


@ca("v771 chip đếm trên tập đủ 1.234 tờ, màn hiện 500 thẻ của ĐÚNG chặng đang chọn, báo còn bao nhiêu")
def _dem_du():
	kq, g = _chay(tb.ds_chua_tru_kho, chang="cho")
	la("chip Tất cả", kq["dem"][""], N)
	la("chip Chưa trừ kho", kq["dem"]["cho"], 617)
	la("chip Đã trừ bù", kq["dem"]["da_tru_bu"], 617)
	la("chip Kho chưa có hàng (tồn 0)", kq["dem"]["kho_het"], 617)
	la("tổng của chặng", kq["tong"], 617)
	la("thẻ hiện", len(kq["hd"]), 500)
	la("mọi thẻ đúng chặng", {o["tt_kho"] for o in kq["hd"]}, {"chua_tru"})
	la("số chưa hiện", kq["bi_cat"], 117)
	la("giới hạn", kq["gioi_han"], 500)


@ca("v771 nút Xem thêm: xin 1.000 thẻ thì hiện đủ 617 tờ của chặng, không còn báo cắt")
def _xem_them():
	kq, _ = _chay(tb.ds_chua_tru_kho, chang="cho", so=1000)
	la("hiện đủ", len(kq["hd"]), 617)
	la("không cắt", kq["bi_cat"], 0)
	kq, _ = _chay(tb.ds_chua_tru_kho, chang="", so="1000")
	la("chặng Tất cả xin 1000", (len(kq["hd"]), kq["bi_cat"], kq["tong"]), (1000, 234, N))


@ca("v771 Xuất Excel đủ 1.234 tờ (một dòng một món), không cắt 500")
def _excel():
	(ten, cot, dong), _ = _chay(tb.xuat_ds, chang="")
	la("đủ dòng", len(dong), N)
	la("đủ hoá đơn", len({d["hd"] for d in dong}), N)
	(ten, cot, dong), _ = _chay(tb.xuat_ds, chang="cho")
	la("chặng Chưa trừ kho đủ", len(dong), 617)
	da_bu = [d for d in dong if d["hd"] == "HDB-THU-00001"]
	la("tờ chờ không lẫn tờ đã trừ bù", da_bu, [])
	(ten, cot, dong), _ = _chay(tb.xuat_ds, chang="da_tru_bu")
	d = [x for x in dong if x["hd"] == "HDB-THU-00001"][0]
	la("tờ trừ bù: bán, đã trừ, phiếu", (d["can"], d["da_tru"], d["mon"], d["phieu"]), (2.0, 2.0, "Đã trừ", "PXD-00001"))


@ca("v771 đọc theo lô: không mở từng hoá đơn, số câu SQL không tăng theo từng tờ")
def _theo_lo():
	_, g = _chay(tb.ds_chua_tru_kho, chang="cho")
	la("không get_doc từng tờ", g.get_doc, 0)
	# 1.234 tờ, lô 400 tên: 4 lô x 4 câu (dòng hàng, thành phần, sổ kho, phiếu bù).
	dung("số câu SQL theo lô, không theo tờ (%d)" % len(g.cau), len(g.cau) <= 16)


@ca("v771 so_the: rỗng, chữ, số nhỏ đều về 500; không cho xin ít hơn một lượt")
def _so_the():
	la("rỗng", tb.so_the(None), 500)
	la("chữ", tb.so_the("abc"), 500)
	la("0", tb.so_the(0), 500)
	la("âm", tb.so_the(-5), 500)
	la("1000", tb.so_the("1000"), 1000)
	hien, tong, con = tb.cat_man([{"tt_kho": "chua_tru"}] * 3 + [{"tt_kho": "da_tru_bu"}] * 2, "da_tru_bu", 500)
	la("lọc chặng rồi mới cắt", (len(hien), tong, con), (2, 2, 0))


@ca("v771 một nguồn: da_tru_cua một tờ đi qua da_tru_nhieu, can_cua đi qua can_tu_dong")
def _mot_nguon():
	import inspect
	dung("da_tru_cua gọi da_tru_nhieu", "da_tru_nhieu(" in inspect.getsource(tb.da_tru_cua))
	dung("can_cua gọi can_tu_dong", "can_tu_dong(" in inspect.getsource(tb.can_cua))
	nguon = inspect.getsource(tb._dung)
	dung("_dung không mở từng hoá đơn", "get_doc" not in nguon and "da_tru_cua(" not in nguon)
