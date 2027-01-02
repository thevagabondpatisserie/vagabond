# -*- coding: utf-8 -*-
"""v1132: máy tự chuyển đơn Sales hôm trước đã đủ điều kiện sang hôm nay để ghi sổ
(anh Việt chọn "Máy tự làm" 28/12/2026). Từ v1394 đơn còn thiếu thông tin cũng đi. Ghi sổ thật: kiem_that/thu_don_hom_truoc_1132.py.

Bẫy: đơn cũ hỏng chiếm hết trần làm đơn sau không tới lượt; đơn hỏng bị chuyển ngày mãi; đơn năm
2026 chuyển sang 2027 thành thuế 10%; báo cho kế toán cả đơn chưa chuyển được."""
import contextlib
from datetime import date, datetime
from types import SimpleNamespace as NS

from vagabond import ghi_so_dieu_kien, ngay_ban
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_su_co_290 import D
from vagabond.khung.kiem_thu.thu_su_co_290 import nap as _nap

NAY = "2026-12-28"


def _ngay(v):
	return v if isinstance(v, date) else date.fromisoformat(str(v)[:10])


def nap(ten, g):
	return _nap("ban_hang.py", ten, g)


def _g():
	g = dict(getdate=_ngay, ghi_so_dieu_kien=ghi_so_dieu_kien, SO_NGAY_KEO=14, TRAN_KEO_HOM_TRUOC=40)
	nap("_duoc_tu_keo", g)
	return g


def _don(ten="HDB-1", ngay="2026-12-27", ly_do="san_sang", **kw):
	return D(name=ten, posting_date=ngay, ly_do=ly_do, grand_total=100000, customer="KH-1",
		custom_pancake_display_id=ten, **kw)


@ca("v1394 chọn đơn: mọi đơn ngày trước kể cả còn thiếu thông tin, trong 14 ngày tính theo ngày bán gốc, qua năm mới vẫn đi; chừa tạm tính, đơn tặng chưa duyệt, đơn 0 đồng")
def _chon():
	f = _g()["_duoc_tu_keo"]
	for nhan, r, nay, mong in (
		("hôm qua, đủ điều kiện", _don(), NAY, True),
		("ngày bán đúng 14 ngày trước", _don(ngay="2026-12-14"), NAY, True),
		("quá 14 ngày", _don(ngay="2026-12-13"), NAY, False),
		("chuyển nhiều lần vẫn hỏng: tính theo ngày bán gốc", _don(vgb_ngay_ban="2026-12-10"), NAY, False),
		("đơn của hôm nay để chuỗi 23h", _don(ngay=NAY), NAY, False),
		("chưa thấy tiền", _don(ly_do="chua_thay_tien"), NAY, True),
		("chuyển khoản chưa đủ", _don(ly_do="chua_ve_tien"), NAY, True),
		("chưa có phương thức", _don(ly_do="chua_pt"), NAY, True),
		("tạm tính, khách chưa trả", _don(ly_do="tam_tinh"), NAY, False),
		("đơn 0 đồng chưa có giá", _don(ly_do="don_0_dong"), NAY, False),
		("hàng tặng chưa khai lý do", _don(ly_do="tang_chua_khai"), NAY, False),
		("hàng tặng bị từ chối", _don(ly_do="tang_tu_choi"), NAY, False),
		("hàng tặng chờ duyệt", _don(ly_do="tang_cho_duyet"), NAY, False),
		("công nợ chưa chọn khách", _don(vgb_pt_thanh_toan="Công nợ"), NAY, True),
		("công nợ khách lẻ", _don(vgb_pt_thanh_toan="Công nợ") | {"customer": "LE"}, NAY, True),
		("đơn 31/12/2026 sang 01/01/2027: đi, thuế 10% theo ngày xuất", _don(ngay="2026-12-31"), "2027-01-01", True),
		("đơn năm cũ đã lỡ mang ngày năm mới", _don(ngay="2027-01-01", vgb_ngay_ban="2026-12-31"), "2027-01-02", True),
		("trong năm mới lại chạy", _don(ngay="2027-01-01"), "2027-01-02", True),
	):
		la(nhan, f(r, nay), mong)


def _chay(treo, bat=1, hong=(), chi_don=None, gio=7, sot=None):
	"""Chạy hàm thật tu_keo_don_hom_truoc với _keo_va_xep thật, chỉ giả cửa ngoài."""
	import sys
	so = NS(doi=[], xep=[], tin=[], loi=[], hoi=[])
	si = {r.name: D(name=r.name, docstatus=0, posting_date=r.posting_date, flags=NS()) for r in list(treo) + [D(name=t, posting_date="2026-09-01") for t in sot or {}]}

	def doi_ngay(s, ngay, ly_do, cach):
		if s.name in hong:
			raise ValueError("không lưu được")
		# v1394: kiem_truoc_khi_luu chỉ cho tờ thiếu thông tin lưu lại khi có cờ này.
		if getattr(s.flags, "vgb_thieu", None) != []:
			raise ValueError("Hoá đơn chưa chọn phương thức thanh toán")
		s.posting_date = ngay
		so.doi.append((s.name, ngay, cach))
	kz = NS(bao_hoac_ghi_loi=lambda *a, **kw: so.tin.append((a, kw)))
	f = NS(get_doc=lambda dt, t: si[t], local=NS(message_log=[]), log_error=lambda *a, **kw: so.loi.append(a),
		get_traceback=lambda: "vet", db=NS(commit=lambda: None, rollback=lambda: None), utils=NS(get_url=lambda d: "https://x" + d))
	g = _g()
	g.update(frappe=f, cint=lambda x: int(x or 0), flt=float, nowdate=lambda: NAY, now_datetime=lambda: datetime(2026, 12, 28, gio, 35),
		cfg=lambda: {"tu_ghi_so_bat": bat}, _khach_le=lambda: "LE", _quet_don_treo=lambda n, chi=None: [r for r in treo if chi is None or r.name in chi], giau_khoa=lambda x: x,
		_tien=lambda x: "%d" % x, loi_gian=NS(ghi=lambda t, n, fr=None: so.loi.append(t)),
		hddt_cho_xuat=NS(xuat_ngay_cu_truoc=lambda: True), _doi_ngay_ban_nhap=doi_ngay,
		_xep_ghi_so=lambda ds, ngay, cho_xuat=True, nguon="": so.xep.append((list(ds), ngay, cho_xuat, nguon)) or len(ds))
	nap("_keo_va_xep", g)
	import vagabond
	cu = (sys.modules.get("vagabond.kenh_zalo"), getattr(vagabond, "kenh_zalo", None))
	sys.modules["vagabond.kenh_zalo"] = vagabond.kenh_zalo = kz
	from unittest.mock import patch

	from vagabond import soat_tu_don
	try:
		with patch.object(soat_tu_don, "tu_xu", lambda n: so.hoi.append(n) or dict(sot or {})):
			so.ket = nap("tu_keo_don_hom_truoc", g)(chi_don=chi_don)
	finally:
		for dat, v in ((lambda x: sys.modules.__setitem__("vagabond.kenh_zalo", x), cu[0]), (lambda x: setattr(vagabond, "kenh_zalo", x), cu[1])):
			with contextlib.suppress(Exception):
				dat(v)
		if cu[0] is None:
			sys.modules.pop("vagabond.kenh_zalo", None)
		if cu[1] is None and "kenh_zalo" in vagabond.__dict__:
			# Trả gói về như chưa nạp, không thì ca sau `from vagabond import kenh_zalo` ra None.
			del vagabond.kenh_zalo
	return so


@ca("v1132 một lượt: đơn đủ điều kiện đổi ngày, xếp ghi sổ, báo kế toán đúng số đơn và số tiền; đơn tặng chờ duyệt đứng yên")
def _mot_luot():
	so = _chay([_don("A"), _don("B", ly_do="tang_cho_duyet"), _don("C")])
	la("đổi ngày", so.doi, [("A", NAY, "máy tự chuyển"), ("C", NAY, "máy tự chuyển")])
	la("xếp ghi sổ và cho phát hành", so.xep, [(["A", "C"], NAY, True, "keo-tu-dong")])
	(a, kw), = so.tin
	dung("câu báo đúng số", a[0] == "thong_bao" and "2 đơn" in a[2] and "200000 đ" in a[2] and "Không cần làm gì" in a[2])
	la("mã tin", kw["ma_tin"], "kt_don_hom_truoc")
	la("không lỗi", so.loi, [])


@ca("v1132 không có đơn nào, công tắc tự ghi sổ tắt, hay ngoài danh sách của ca: không làm gì, không báo")
def _im():
	for nhan, so in (("không đơn", _chay([])), ("đơn tặng chờ duyệt", _chay([_don(ly_do="tang_cho_duyet")])),
			("công tắc tắt", _chay([_don()], bat=0)), ("ngoài danh sách", _chay([_don()], chi_don=["KHAC"]))):
		la(nhan, (so.doi, so.xep, so.tin, so.loi), ([], [], [], []))


@ca("v1394 lượt 21:35 kéo thêm đơn sót máy tự xử được, một tin chung; lượt sáng, trưa, lượt của ca kiểm và công tắc tắt thì không")
def _sot():
	sot = {"CU": D(grand_total=300000, custom_pancake_display_id="1"), "A": D(grand_total=1, custom_pancake_display_id="2")}
	so = _chay([_don("A")], gio=21, sot=sot)
	la("cả hai, không lặp", (so.xep[0][0], so.hoi), (["A", "CU"], [40]))
	dung("một tin, tiền lấy từ đơn", len(so.tin) == 1 and "2 đơn" in so.tin[0][0][2] and "400000 đ" in so.tin[0][0][2])
	la("không có đơn hôm trước vẫn xử đơn sót", _chay([], gio=21, sot=sot).xep[0][0], ["CU", "A"])
	for nhan, k in (("sáng", dict(gio=7)), ("trưa", dict(gio=13)), ("ca kiểm", dict(gio=21, chi_don=["A"])), ("tắt", dict(gio=21, bat=0))):
		la(nhan, _chay([_don("A")], sot=sot, **k).hoi, [])


@ca("v1132 trần 40 đơn mỗi lượt chỉ đếm đơn chuyển ĐƯỢC: 45 đơn cũ hỏng không chặn đơn sau")
def _tran():
	hong = ["H%02d" % i for i in range(45)]
	so = _chay([_don(t) for t in hong] + [_don("T%02d" % i) for i in range(50)], hong=hong)
	la("chuyển đủ 40 đơn tốt", [x[0] for x in so.doi], ["T%02d" % i for i in range(40)])
	la("ghi lỗi từng đơn hỏng", len(so.loi), 45)
	from vagabond import loi_gian
	dung("lỗi thuộc nhóm ghi giãn", all(loi_gian.la_dong_gian(t) for t in so.loi))
	dung("chỉ báo số đơn và số tiền chuyển được", "40 đơn" in so.tin[0][0][2] and ", 4000000 đ" in so.tin[0][0][2])
	so = _chay([_don("H")], hong=["H"])
	la("hỏng hết thì không báo đã chuyển", so.tin, [])


@ca("v1132 phạm vi đơn (Codex #1113): chi_don lọc ngay trong truy vấn, đơn ngoài không bị đọc cả SePay; lịch thật không giới hạn")
def _pham_vi():
	for chi, mong in ((None, None), (["A"], ["in", ["A"]]), ([], ["in", [""]])):
		loc, sepay = [], []

		def get_all(dt, filters=None, **kw):
			loc.append(filters)
			return [_don("A")]
		g = dict(frappe=NS(db=NS(get_all=get_all)), _loc_don_treo=lambda n, **k: [{"docstatus": 0}], _quay_tu_ghi_so=lambda: set(), ghi_so_dieu_kien=NS(HANG_TANG="Hàng tặng"), getdate=_ngay, nowdate=lambda: NAY, flt=lambda x: float(x or 0),
			cfg=lambda: NS(pancake_shop_id="1"), _sepay_theo_don=lambda s, ds: sepay.append(list(ds)) or {}, _gan_can_ck=lambda ds: None,
			_ly_do_treo=lambda r, s: "san_sang", LY_DO_TREO={}, )
		nap("_quet_don_treo", g)(14, chi)
		la("bộ lọc %r" % (chi,), (loc[0].get("name"), loc[0]["docstatus"], sepay), (mong, 0, [["A"]]))


@ca("v1132 lịch: chạy sau chuông 07:30, trước bản tin kế toán 22:00 và chuỗi 23:00; tin vào bản tin, không báo khẩn")
def _lich():
	from vagabond import hooks, kenh_zalo, tin_gop
	gio = [k for k, v in hooks.scheduler_events["cron"].items() if "vagabond.ban_hang.tu_keo_don_hom_truoc" in v]
	la("một lịch", gio, ["35 7,13,21 * * *"])
	la("bản tin 22:00", tin_gop.GIO_GOM["kt_don_hom_truoc"], ("22:00",))
	la("loại chỉ để biết", kenh_zalo.TIN["kt_don_hom_truoc"][3], "thong_bao")
	dung("ngày bán gốc vẫn là nguồn chung", ngay_ban.ngay_dem({"posting_date": NAY, "vgb_ngay_ban": "2026-12-27"}) == "2026-12-27")
