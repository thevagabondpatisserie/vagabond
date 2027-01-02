# -*- coding: utf-8 -*-
"""v1229: máy tự ghi bù cả bill quầy ngày cũ (anh Việt đồng ý 30/12/2026, sau một bill quầy đủ tiền nằm nháp 9 ngày).
Ghi sổ thật: kiem_that/thu_bill_quay_cu_1229.py. Phép soát trước khi dời ngày đã bỏ ở v1391: không phép kiểm nào được
giữ hoá đơn lại; ca của đường mới ở thu_xuat_khong_chan_1391.

Bẫy: tiền mặt của bill đổi ngày bị đòi nộp quỹ hai lần."""
import json
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

import frappe
from vagabond import chiem_sao_ke, ghi_so_dieu_kien
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_don_hom_truoc_1132 import NAY, _don, _g, _ngay, nap
from vagabond.khung.kiem_thu.thu_su_co_290 import D

QUA = "2026-12-27"


def _nop(diem_loc, kho, tu, den):
	"""Chạy thật nop_quy._bill_tien_mat trên bảng giả hiểu đúng các phép lọc hàm dùng."""
	import vagabond
	from vagabond import nop_quy

	def hop(r, loc):
		for k, v in loc.items():
			x = r.get(k)
			if isinstance(v, list):
				phep, muc = v
				if phep == "between":
					ok = x is not None and str(muc[0]) <= str(x) <= str(muc[1])
				elif phep == "in":
					ok = x in muc
				else:
					ok = {"<": lambda: x < muc if isinstance(muc, int) else str(x) < str(muc), ">=": lambda: str(x) >= str(muc)}[phep]()
			else:
				ok = x == v
			if not ok:
				return False
		return True

	def get_all(dt, filters=None, or_filters=None, fields=None, **kw):
		return [D(r) for r in kho if hop(r, filters) and (not or_filters or any(hop(r, {k: v}) for k, v in or_filters.items()))]
	bh = NS(_loc_diem_ban=lambda d: diem_loc)
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(nop_quy, "frappe", NS(get_all=get_all, throw=None)), patch.object(frappe, "get_all", get_all, create=True):
		return nop_quy.gom_tien_mat(nop_quy._bill_tien_mat("QKT", tu, den), "Tiền mặt")


@ca("v1229 nộp quỹ: tiền mặt bill quầy đổi ngày vẫn thuộc ngày bán, ngày ghi sổ không đòi thêm; Sales giữ nguyên")
def _nop_quy():
	def b(ten, ngay, ban=None, quay="QKT", tien=100000, ds=1):
		return D(name=ten, posting_date=_ngay(ngay), vgb_ngay_ban=_ngay(ban) if ban else None, vgb_quay=quay, docstatus=ds,
			grand_total=tien, vgb_pt_thanh_toan="Tiền mặt", vgb_tam_tinh=0, vgb_huy=0)
	kho = [b("THUONG", QUA), b("DOI", NAY, QUA, tien=70000), b("NAY", NAY, tien=30000), b("HUY", QUA, ds=2), b("KHAC", QUA, quay="Q2"),
		b("CU", QUA, "2026-12-20", tien=9000)]
	# Codex #1321: kế toán đổi lùi ngày hoá đơn, tiền mặt vẫn thuộc ngày bán.
	lui = b("LUI", "2026-12-10", QUA, tien=5000)
	lui["creation"] = _ngay(QUA)
	loc = {"vgb_quay": "QKT"}
	la("ngày bán: có bill đã đổi ngày", _nop(loc, kho, QUA, QUA), ([{"ngay": QUA, "tien": 170000.0, "so_bill": 2}], 170000.0))
	la("ngày ghi sổ: chỉ bill của ngày đó", _nop(loc, kho, NAY, NAY), ([{"ngay": NAY, "tien": 30000.0, "so_bill": 1}], 30000.0))
	la("cả khoảng: mỗi bill đúng một lần, xếp theo ngày bán", _nop(loc, kho, "2026-12-20", NAY)[0],
		[{"ngay": "2026-12-20", "tien": 9000.0, "so_bill": 1}, {"ngay": QUA, "tien": 170000.0, "so_bill": 2}, {"ngay": NAY, "tien": 30000.0, "so_bill": 1}])
	la("bill đổi lùi ngày", (_nop(loc, kho + [lui], QUA, QUA)[1], _nop(loc, kho + [lui], "2026-12-10", "2026-12-10")[1]), (175000.0, 0))
	sales = [b("S", NAY, QUA, quay="")]
	loc = {"vgb_quay": ["in", ["", None]]}
	la("Sales theo ngày hoá đơn như màn Chốt ca", (_nop(loc, sales, QUA, QUA)[1], _nop(loc, sales, NAY, NAY)[1]), (0, 100000.0))


@ca("v1229 tin 23:55 không chép lỗi cũ: chỉ đọc lỗi ghi sổ trong 24 giờ, lỗi đêm 21/12 không hiện lại ngày 29/12")
def _loi_cu():
	from datetime import datetime, timedelta

	from vagabond import loi_gian
	gio = datetime(2026, 12, 29, 23, 55)
	kho = [("CU", datetime(2026, 12, 21, 23, 20), "ValidationError: Bánh giả chỉ còn 3 cái, thêm đợt hàng mới"),
		("MOI", datetime(2026, 12, 29, 21, 35), "ValidationError: Kho đang khoá")]

	def get_all(dt, filters=None, **kw):
		phep, tu = filters.get("creation") or (">=", datetime.min)
		la("phép so giờ", phep, ">=")
		return [D(error="vet\nfrappe.exceptions." + e) for t, l, e in kho if filters["method"].endswith(" " + t) and l >= tu]
	import re
	g = dict(frappe=NS(get_all=get_all), loi_gian=loi_gian, re=re, giau_khoa=lambda x: x, now_datetime=lambda: gio,
		add_to_date=lambda t, hours: t + timedelta(hours=hours))
	g["_cau_loi_cuoi"] = nap("_cau_loi_cuoi", g)
	la("chỉ lỗi mới", nap("_loi_ghi_so_gan_nhat", g)(["CU", "MOI"]), {"MOI": "Kho đang khoá"})


@ca("v1229 đơn 0 đồng của Sales có lý do riêng, đơn có tiền hay chưa đọc được tiền vẫn là máy chưa nhận ra tiền")
def _khong_dong():
	from vagabond import hddt_bu
	f = nap("_ly_do_treo", dict(ghi_so_dieu_kien=ghi_so_dieu_kien))
	la("theo số tiền", [f(D(grand_total=t), {}) for t in (0, 0.0, 1000, None)],
		["don_0_dong", "don_0_dong", "chua_thay_tien", "chua_thay_tien"])
	la("đơn 0 đồng đã chọn Hàng tặng đi luồng tặng", f(D(grand_total=0, vgb_pt_thanh_toan="Hàng tặng"), {}), "tang_cho_duyet")
	dung("nhịp rải bỏ qua như đơn chờ người khác", hddt_bu.rai_bo_qua("don_0_dong"))
	dung("máy không tự chuyển", not _g()["_duoc_tu_keo"](_don("K", ly_do="don_0_dong"), NAY))


@ca("v1229 đơn nháp quá 14 ngày: thứ Hai mới nhắc, đếm đúng khoảng 15 tới 90 ngày, ngày khác và không có thì im")
def _qua_lau():
	from datetime import date, timedelta

	from vagabond import don_chua_ghi as dcg
	from vagabond.khung.kiem_thu.thu_tin_zalo_604 import _fr, _zalo_gia
	loc = []
	g = dict(frappe=NS(db=NS(get_all=lambda dt, filters=None, **kw: loc.append(filters) or [D(grand_total=50000)])), flt=float,
		nowdate=lambda: "2026-12-28", add_days=lambda n, k: str(date.fromisoformat(n) + timedelta(days=k)), SO_NGAY_KEO=14,
		_quay_tu_ghi_so=lambda: {"QKT"})
	nap("_loc_nhap", g)
	la("đếm cả Sales lẫn quầy", nap("_nhap_qua_lau", g)(["A"]), (2, 100000.0))
	la("khoảng ngày, phạm vi của ca", {(tuple(x["posting_date"][1]), str(x["name"])) for x in loc}, {(("2026-09-29", "2026-12-13"), "['in', ['A']]")})

	def chay(nay, ds, cu):
		g = dict(frappe=_fr(), _quet_don_treo=lambda *a, **k: ds, LY_DO_TREO={"chua_pt": "Chưa chọn cách trả"}, nowdate=lambda: nay,
			getdate=_ngay, _job_dang_chay=lambda n: False, _loi_ghi_so_gan_nhat=lambda ten: {}, _nhac_don_tang=lambda nhom: None,
			_nhap_qua_lau=lambda chi: cu, json=json, cache_get=lambda k: None)
		with _zalo_gia() as goi:
			nap("canh_bao_don_treo", g)()
		return [(t["tieu_de"], t["dong"][-1]) for t in goi]
	cau = "Mở màn Đơn còn treo, chọn 90 ngày để xem. Máy không tự ghi các đơn này, Kế toán xem từng đơn."
	don = [D(name="X", ly_do="chua_pt", hom_nay=1, grand_total=1000)]
	la("thứ Hai, chỉ có đơn cũ", chay("2026-12-28", [], (3, 60000)), [("Còn 3 đơn nháp đã quá 14 ngày, 60.000 đ", cau)])
	la("thứ Hai, kèm đơn mới", chay("2026-12-28", don, (3, 60000)),
		[("Còn 1 đơn chưa ghi sổ, 1.000 đ", "Ngoài ra còn 3 đơn nháp đã quá 14 ngày, 60.000 đ. " + cau)])
	la("thứ Hai, không còn gì", chay("2026-12-28", [], (0, 0)), [])
	la("ngày khác", (chay("2026-12-29", [], (3, 60000)), len(chay("2026-12-29", don, (3, 60000)))), ([], 1))
	la("không truyền thì như cũ", dcg.soan_tin_toi(dcg.chia([]), {}), None)


@ca("v1229 dò tiền theo số tham chiếu tính 45 ngày từ ngày bán: bill cũ đã gắn khoản tiền thì vẫn thấy tiền")
def _do_tien_xa():
	f = nap("_so_ngay_do_tien", dict(getdate=_ngay))
	for nhan, r, mong in (("bill hôm nay", D(posting_date=NAY), 45), ("bill 01/10", D(posting_date="2026-10-01"), 133),
			("đã đổi ngày thì theo ngày bán gốc", D(posting_date=NAY, vgb_ngay_ban="2026-10-01"), 133),
			("ngày sau hôm nay", D(posting_date="2026-12-30"), 45), ("không có ngày", D(), 45)):
		la(nhan, f(r, NAY), mong)
	hoi = []
	g = dict(_sepay_bill=lambda m: {}, RE_MA_BILL=NS(fullmatch=lambda m: None), _so_ngay_do_tien=f, nowdate=lambda: NAY, chiem_sao_ke=chiem_sao_ke,
		flt=lambda x: float(x or 0), _sepay_theo_tham_chieu=lambda ma, so_ngay=45: hoi.append(so_ngay) or ({"nhan": 96000, "gd": ["GD"]} if so_ngay >= 88 else {}))
	kq = nap("_sepay_cho_bill", g)(D(name="B", vgb_ma_tham_chieu="FT00000000000001", posting_date="2026-10-01", grand_total=96000))
	la("thấy tiền của bill 88 ngày trước", (hoi, kq["nhan"], kq["duong"]), ([133], 96000, "tham_chieu_ngan_hang"))
	import inspect

	from vagabond import doi_soat_ck
	dung("màn Đối soát chuyển khoản dò cùng khoảng với cửa ghi sổ", "so_ngay=bh._so_ngay_do_tien(" in inspect.getsource(doi_soat_ck))
