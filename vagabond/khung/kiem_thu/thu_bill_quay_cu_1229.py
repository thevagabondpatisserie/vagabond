# -*- coding: utf-8 -*-
"""v1229: máy tự ghi bù cả bill quầy ngày cũ đã đủ điều kiện (anh Việt đồng ý 30/12/2026, sau một bill
quầy đủ tiền nằm nháp 9 ngày). Ghi sổ thật: kiem_that/thu_bill_quay_cu_1229.py.

Bẫy: dời ngày bill mà cửa ghi sổ sẽ chê (chuyển khoản chưa thấy tiền dù đã có mã, thẻ thiếu mã, sai
phương thức); tiền mặt của bill đổi ngày bị đòi nộp quỹ hai lần."""
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import ghi_so_dieu_kien, pt_ck
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_don_hom_truoc_1132 import NAY, _don, _g, _ngay, nap
from vagabond.khung.kiem_thu.thu_su_co_290 import D

QUA = "2026-12-27"


def _bill(ten="Q", pt="Tiền mặt", **kw):
	return _don(ten, ly_do=kw.pop("ly_do", "san_sang"), ngay=kw.pop("ngay", QUA), vgb_quay=kw.pop("quay", "QKT"),
		vgb_pt_thanh_toan=pt, docstatus=0, custom_nguon="Tại chỗ", **kw)


def _soat(ds, nhan=None, can=None):
	"""Chạy thật _soat_bill_quay_cu, _gan_ly_do_treo, _duoc_tu_keo. nhan: {bill: tiền sao kê} hoặc lỗi."""
	nhan, hoi, loi = nhan or {}, [], []

	def sepay(r):
		hoi.append(r.name)
		v = nhan.get(r.name, 0)
		if isinstance(v, Exception):
			raise v
		return {"nhan": v}
	g = _g()
	g.update(frappe=NS(get_traceback=lambda: "vet", log_error=lambda *a: loi.append(a)), flt=lambda x: float(x or 0), pt_ck=pt_ck,
		ghi_so_dieu_kien=ghi_so_dieu_kien, _sepay_cho_bill=sepay, _can_ck=lambda r: (can or {}).get(r.name, r.grand_total),
		loi_gian=NS(ghi=lambda t, n, fr=None: loi.append(t)), _khach_le=lambda: "LE", _quay_tu_ghi_so=lambda: {"QKT"},
		pt_thanh_toan=NS(ds=lambda **kw: [{"ten": "Thẻ", "bat": 1}, {"ten": "Tiền mặt", "bat": 0}]),
		_pt_cho_nguon=lambda n: ["Tiền mặt", "Thẻ", "Chuyển khoản", "Số dư trả trước", "Công nợ", "Hàng tặng"])
	nap("_gan_ly_do_treo", g)
	nap("_soat_bill_quay_cu", g)(ds, NAY)
	return [r.name for r in ds if g["_duoc_tu_keo"](r, NAY, "LE")], hoi, loi


@ca("v1229 bill quầy ngày cũ: đủ điều kiện thì máy tự chuyển, thiếu gì mà cửa ghi sổ sẽ chê thì đứng yên")
def _chon():
	for nhan, r, tien, mong in (
		("tiền mặt", _bill(), None, True),
		("số dư trả trước", _bill(pt="Số dư trả trước"), None, True),
		("thẻ có mã", _bill(pt="Thẻ", vgb_ma_tham_chieu="KT1229"), None, True),
		("thẻ thiếu mã", _bill(pt="Thẻ"), None, False),
		("phương thức không thuộc nguồn", _bill(pt="Ví giả"), None, False),
		("chưa có phương thức", _bill(pt="", ly_do="chua_pt"), None, False),
		("chuyển khoản đủ tiền", _bill(pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), 100000, True),
		("chuyển khoản đủ tiền, chưa có mã", _bill(pt="Chuyển khoản", ly_do="chua_ve_tien"), 100000, True),
		("lệch 1 đồng như cửa ghi sổ", _bill(pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), 99999, True),
		("có mã nhưng thiếu tiền", _bill(pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), 99998, False),
		("có mã nhưng chưa thấy tiền", _bill(pt="Chuyển khoản - Shinhan", vgb_ma_tham_chieu="KT1229"), 0, False),
		("đọc sao kê hỏng", _bill(pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), ValueError("hỏng"), False),
		("hàng tặng chờ duyệt", _bill(pt="Hàng tặng", ly_do="tang_cho_duyet"), None, False),
		("hàng tặng chưa khai xong dù đã duyệt", _bill(pt="Hàng tặng", ly_do="tang_chua_khai", vgb_tang_duyet="Đã duyệt"), None, False),
		("công nợ khách lẻ", _bill(pt="Công nợ") | {"customer": "LE"}, None, False),
		("quầy không bật tự ghi sổ", _bill(quay="TAT"), None, False),
		("quá 14 ngày", _bill(ngay="2026-12-13"), None, False),
		("bill hôm nay để chuỗi 23h", _bill(ngay=NAY), None, False),
	):
		r = r if isinstance(r, D) else D(r)
		la(nhan, _soat([r], {r.name: tien})[0], [r.name] if mong else [])


@ca("v1229 bill trả nhiều cách chỉ đòi phần chuyển khoản; chỉ hỏi sao kê cho bill chuyển khoản ngày cũ của quầy")
def _hoi():
	ds = [_bill("CHIA", pt="Chuyển khoản"), _bill("TM"), _bill("NAY", pt="Chuyển khoản", ngay=NAY),
		_don("SALES", vgb_pt_thanh_toan="Chuyển khoản")]
	keo, hoi, loi = _soat(ds, {"CHIA": 40000}, {"CHIA": 40000})
	la("chuyển đúng bill", keo, ["CHIA", "TM", "SALES"])
	la("hỏi sao kê", (hoi, loi), (["CHIA"], []))
	keo, _, loi = _soat([_bill("HONG", pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), _bill("TM")], {"HONG": ValueError("x")})
	la("một bill đọc hỏng không chặn bill sau", keo, ["TM"])
	from vagabond import loi_gian
	dung("lỗi ghi giãn", len(loi) == 1 and loi_gian.la_dong_gian(loi[0]))


@ca("v1229 phép soát chạy trước khi chọn đơn trong lượt lịch thật")
def _noi():
	from vagabond.khung.kiem_thu import thu_don_hom_truoc_1132 as t
	da, goc = [], t._g

	# _chay nạp _g của tệp 1132; thay _gan_ly_do_treo để bill thứ hai bị chê như cửa ghi sổ.
	def g_quay():
		g = goc()
		g["pt_ck"] = pt_ck

		def gan(ds):
			for r in ds:
				da.append(r.name)
				r["ly_do_treo"] = "thieu_ma" if r.name == "THE" else ""
		g["_gan_ly_do_treo"] = gan
		nap("_soat_bill_quay_cu", g)
		return g
	with patch.object(t, "_g", g_quay):
		so = t._chay([_bill("TM"), _bill("THE", pt="Thẻ")])
	la("đã soát cả hai", da, ["TM", "THE"])
	la("chỉ chuyển bill đủ", [x[0] for x in so.doi], ["TM"])
	la("xếp ghi sổ và cho phát hành", so.xep, [(["TM"], NAY, True, "keo-tu-dong")])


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
					ok = {"<": lambda: x < muc, ">=": lambda: str(x) >= str(muc)}[phep]()
			else:
				ok = x == v
			if not ok:
				return False
		return True

	def get_all(dt, filters=None, or_filters=None, fields=None, **kw):
		return [D(r) for r in kho if hop(r, filters) and (not or_filters or any(hop(r, {k: v}) for k, v in or_filters.items()))]
	bh = NS(_loc_diem_ban=lambda d: diem_loc)
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(nop_quy, "frappe", NS(get_all=get_all, throw=None)):
		return nop_quy.gom_tien_mat(nop_quy._bill_tien_mat("QKT", tu, den), "Tiền mặt")


@ca("v1229 nộp quỹ: tiền mặt bill quầy đổi ngày vẫn thuộc ngày bán, ngày ghi sổ không đòi thêm; Sales giữ nguyên")
def _nop_quy():
	def b(ten, ngay, ban=None, quay="QKT", tien=100000, ds=1):
		return D(name=ten, posting_date=_ngay(ngay), vgb_ngay_ban=_ngay(ban) if ban else None, vgb_quay=quay, docstatus=ds,
			grand_total=tien, vgb_pt_thanh_toan="Tiền mặt", vgb_tam_tinh=0, vgb_huy=0)
	kho = [b("THUONG", QUA), b("DOI", NAY, QUA, tien=70000), b("NAY", NAY, tien=30000), b("HUY", QUA, ds=2), b("KHAC", QUA, quay="Q2"),
		b("CU", QUA, "2026-12-20", tien=9000)]
	loc = {"vgb_quay": "QKT"}
	la("ngày bán: có bill đã đổi ngày", _nop(loc, kho, QUA, QUA), ([{"ngay": QUA, "tien": 170000.0, "so_bill": 2}], 170000.0))
	la("ngày ghi sổ: chỉ bill của ngày đó", _nop(loc, kho, NAY, NAY), ([{"ngay": NAY, "tien": 30000.0, "so_bill": 1}], 30000.0))
	la("cả khoảng: mỗi bill đúng một lần, xếp theo ngày bán", _nop(loc, kho, "2026-12-20", NAY)[0],
		[{"ngay": "2026-12-20", "tien": 9000.0, "so_bill": 1}, {"ngay": QUA, "tien": 170000.0, "so_bill": 2}, {"ngay": NAY, "tien": 30000.0, "so_bill": 1}])
	sales = [b("S", NAY, QUA, quay="")]
	loc = {"vgb_quay": ["in", ["", None]]}
	la("Sales theo ngày hoá đơn như màn Chốt ca", (_nop(loc, sales, QUA, QUA)[1], _nop(loc, sales, NAY, NAY)[1]), (0, 100000.0))
