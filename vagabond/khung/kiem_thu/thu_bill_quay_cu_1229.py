# -*- coding: utf-8 -*-
"""v1229: máy tự ghi bù cả bill quầy ngày cũ đã đủ điều kiện (anh Việt đồng ý 30/12/2026, sau một bill
quầy đủ tiền nằm nháp 9 ngày). Ghi sổ thật: kiem_that/thu_bill_quay_cu_1229.py.

Bẫy: dời ngày bill mà cửa ghi sổ sẽ chê (chuyển khoản chưa thấy tiền dù đã có mã, thẻ thiếu mã, sai
phương thức); tiền mặt của bill đổi ngày bị đòi nộp quỹ hai lần."""
import json
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

import frappe
from vagabond import chiem_sao_ke, ghi_so_dieu_kien, pt_ck
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_don_hom_truoc_1132 import NAY, _don, _g, _ngay, nap
from vagabond.khung.kiem_thu.thu_su_co_290 import D

QUA = "2026-12-27"


def _bill(ten="Q", pt="Tiền mặt", **kw):
	return _don(ten, ly_do=kw.pop("ly_do", "san_sang"), ngay=kw.pop("ngay", QUA), vgb_quay=kw.pop("quay", "QKT"),
		vgb_pt_thanh_toan=pt, docstatus=0, custom_nguon="Tại chỗ", **kw)


def _nem(cau, *a, **k):
	raise ValueError(cau)


def _cua(kho, nhan=None, can=None, sai_nh=(), chiem=(), het_so_du=(), lech=(), sao_ke=None):
	"""Bảng tên hàm để chạy THẬT _soat_bill_quay_cu, _hoi_cua_ghi_so, _chuan_bi_ghi_so, _duoc_tu_keo. Chỉ giả biên:
	sao kê (nhan: {bill: tiền, hoặc (tiền, [dòng]), hoặc lỗi}), ngân hàng sai, dòng đã có chủ, số dư, dòng tiền lệch."""
	nhan, kho = nhan or {}, {r.name: r for r in kho}
	vet = NS(hoi=[], loi=[], lui=0, luu=0)

	def sepay(r):
		vet.hoi.append(r.name)
		v = nhan.get(r.name) or 0
		if isinstance(v, Exception):
			raise v
		return {"nhan": v[0], "gd": v[1]} if isinstance(v, tuple) else {"nhan": v, "gd": []}

	def giu(si, gd):
		if si.name in chiem:
			_nem("giao dịch đã gạch cho bill khác")
		si.vgb_gd_sepay = "\n".join(gd)

	def doc_sao_ke(dt, filters=None, **kw):
		la("đọc đúng bảng", dt, "Bank Transaction")
		mac = {"description": "QR TCVAAAAA", "reference_number": "FT0"}
		return [D(mac | (sao_ke or {}).get(t, {})) for t in filters["name"][1]]

	def lay(dt, ten):
		r = D(kho[ten])
		r.setdefault("items", [])
		r["save"] = lambda: setattr(vet, "luu", vet.luu + 1)
		return r

	def lui(save_point=None):
		la("lùi đúng điểm lưu", save_point, "hoi_cua_ghi_so")
		vet.lui += 1

	def ma(pt, m):
		if pt == "Thẻ" and not m:
			_nem("Phương thức Thẻ bắt buộc phải có mã")
		return m or ""
	import traceback
	g = _g()
	g.update(frappe=NS(get_traceback=traceback.format_exc, throw=_nem, get_doc=lay, get_all=doc_sao_ke, local=NS(message_log=["x"]),
			db=NS(savepoint=lambda t: None, rollback=lui)),
		flt=lambda x: float(x or 0), pt_ck=pt_ck, chiem_sao_ke=chiem_sao_ke, giau_khoa=lambda x: x, KHACH_LE="LE", XHD_MAC_DINH="Khách lẻ",
		_nan_pt_theo_nguon=lambda si: si.vgb_pt_thanh_toan if si.vgb_pt_thanh_toan != "Ví giả" else _nem("sai nguồn"),
		_sepay_cho_bill=sepay, _can_ck=lambda r: (can or {}).get(r.name, r.grand_total), _tien=str, _chuan_ma_tham_chieu=ma,
		_kiem_tk_ck=lambda si, pt, gd: _nem("tiền về tài khoản khác") if si.name in sai_nh else None, _chiem_gd_bill=giu,
		_kiem_trung_ma=lambda *a, **k: None, _soat_sepay=lambda si, sepay: None,
		loi_gian=NS(ghi=lambda t, n, fr=None: vet.loi.append((t, n))))
	nap("_chuan_bi_ghi_so", g)
	hoi_that = nap("_hoi_cua_ghi_so", g)

	def hoi(ten):
		tn = NS(kiem_truoc_ghi_so=lambda si: _nem("dòng thanh toán lệch") if si.name in lech else None)
		tt = NS(can_tru_khi_ghi_so=lambda si: _nem("thiếu số dư") if si.name in het_so_du else None)
		import vagabond
		with patch.dict(sys.modules, {"vagabond.thanh_toan_nhieu": tn, "vagabond.tra_truoc_khach": tt}), \
				patch.object(vagabond, "thanh_toan_nhieu", tn, create=True), patch.object(vagabond, "tra_truoc_khach", tt, create=True):
			return hoi_that(ten)
	g["_hoi_cua_ghi_so"] = hoi
	nap("_soat_bill_quay_cu", g)
	return g, vet


def _soat(ds, nhan=None, can=None, **kw):
	g, vet = _cua(ds, nhan, can, **kw)
	g["_soat_bill_quay_cu"](ds, NAY)
	return [r.name for r in ds if g["_duoc_tu_keo"](r, NAY, "LE")], vet


@ca("v1229 bill quầy ngày cũ: đủ điều kiện thì máy tự chuyển, thiếu gì mà cửa ghi sổ sẽ chê thì đứng yên")
def _chon():
	ck = dict(pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229")
	for nhan, r, tien, mong in (
		("tiền mặt", _bill(), None, True),
		("số dư trả trước", _bill(pt="Số dư trả trước"), None, True),
		("thẻ có mã", _bill(pt="Thẻ", vgb_ma_tham_chieu="KT1229"), None, True),
		("thẻ thiếu mã", _bill(pt="Thẻ"), None, False),
		("phương thức không thuộc nguồn", _bill(pt="Ví giả"), None, False),
		("chưa có phương thức", _bill(pt="", ly_do="chua_pt"), None, False),
		("chuyển khoản đủ tiền", _bill(**ck), 100000, True),
		("chuyển khoản đủ tiền, chưa có mã", _bill(pt="Chuyển khoản", ly_do="chua_ve_tien"), 100000, True),
		("lệch 1 đồng như cửa ghi sổ", _bill(**ck), 99999, True),
		("có mã nhưng thiếu tiền", _bill(**ck), 99998, False),
		("có mã nhưng chưa thấy tiền", _bill(pt="Chuyển khoản - Shinhan", vgb_ma_tham_chieu="KT1229"), 0, False),
		("đọc sao kê hỏng", _bill(**ck), ValueError("hỏng"), False),
		("hàng tặng chờ duyệt", _bill(pt="Hàng tặng", ly_do="tang_cho_duyet"), None, False),
		("hàng tặng chưa khai xong dù đã duyệt", _bill(pt="Hàng tặng", ly_do="tang_chua_khai", vgb_tang_duyet="Đã duyệt"), None, False),
		("công nợ khách lẻ", _bill(pt="Công nợ") | {"customer": "LE"}, None, False),
		("tạm tính", _bill(vgb_tam_tinh=1), None, False),
		("quá 14 ngày", _bill(ngay="2026-12-13"), None, False),
		("bill hôm nay để chuỗi 23h", _bill(ngay=NAY), None, False),
	):
		r = r if isinstance(r, D) else D(r)
		la(nhan, _soat([r], {r.name: tien})[0], [r.name] if mong else [])


@ca("Codex #1256: tiền đủ mà về sai ngân hàng, hay cửa ghi sổ chê vì lý do tiền khác, thì không đổi ngày và tin tối nói được lý do")
def _cua_che():
	for nhan, kw, cau in (("sai ngân hàng", "sai_nh", "tiền về tài khoản khác"), ("khoản tiền đã có chủ", "chiem", "đã gạch cho bill khác"),
			("số dư trả trước không đủ", "het_so_du", "thiếu số dư"), ("dòng thanh toán lệch tổng", "lech", "dòng thanh toán lệch")):
		keo, vet = _soat([_bill("HONG", pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229"), _bill("TM")], {"HONG": 100000}, **{kw: ("HONG",)})
		la(nhan, keo, ["TM"])
		la(nhan + ": ghi đúng tiêu đề tin tối đọc", [t for t, _ in vet.loi], ["ban_hang tu ghi so: HONG"])
		dung(nhan + ": dòng cuối là câu cho người đọc", cau in vet.loi[0][1].strip().splitlines()[-1])
	keo, vet = _soat([_bill("CHO", pt="Chuyển khoản", ly_do="chua_ve_tien")])
	la("bill màn đã nói chưa về tiền thì không ghi thêm lỗi", (keo, vet.loi), ([], []))


@ca("Codex #1256 vòng 2: khoản chuyển ghi hai mã thì máy không tự chuyển bill, kể cả khi phần rõ đã đủ, trừ khi đã gắn tay số ngân hàng")
def _hai_ma():
	hai = {"description": "QR TCVAAAAA TCVCCCCC", "reference_number": "FT 9A"}
	don = {"description": "QR TCVAAAAA VGB2612E0001"}
	for nhan, ma, gd, sao_ke, mong in (
		("hai mã bill", "TCVAAAAA", ["G1"], {"G1": hai}, False),
		("mã bill và mã đơn đặt trước", "TCVAAAAA", ["G1"], {"G1": don}, False),
		("một mã lặp hai lần", "TCVAAAAA", ["G1"], {"G1": {"description": "QR TCVAAAAA TCVAAAAA"}}, True),
		("đã gắn tay số ngân hàng", "FT9A", ["G1"], {"G1": hai}, True),
		("gắn tay số của khoản khác", "FT9B", ["G1"], {"G1": hai}, False),
		("chưa có mã, số ngân hàng trống", "", ["G1"], {"G1": hai | {"reference_number": ""}}, False),
		("có thêm khoản hai mã bên cạnh khoản rõ (vòng 3)", "TCVAAAAA", ["G1", "G2"], {"G2": hai}, False),
		("hai khoản đều rõ", "TCVAAAAA", ["G1", "G2"], {}, True),
	):
		keo, vet = _soat([_bill("HAI", pt="Chuyển khoản", vgb_ma_tham_chieu=ma)], {"HAI": (100000, gd)}, sao_ke=sao_ke)
		la(nhan, keo, ["HAI"] if mong else [])
		la(nhan + ": có lý do khi đứng yên", [t for t, _ in vet.loi], [] if mong else ["ban_hang tu ghi so: HAI"])


@ca("v1229 hai bill cùng nhận một khoản tiền: chỉ bill đầu được chuyển, bill sau có lý do")
def _chung_tien():
	ds = [_bill(t, pt="Chuyển khoản", vgb_ma_tham_chieu="KT1229") for t in ("A", "B", "C")]
	keo, vet = _soat(ds, {"A": (100000, ["GD1"]), "B": (100000, ["GD1"]), "C": (100000, ["GD2"])})
	la("bill đầu và bill có khoản riêng", keo, ["A", "C"])
	la("bill sau nêu đúng bill đang giữ", vet.loi, [("ban_hang tu ghi so: B", "Khoản tiền GD1 đang được bill A nhận. Kiểm lại mã tham chiếu của hai bill.")])


@ca("v1229 hỏi cửa ghi sổ không để lại gì: luôn lùi điểm lưu, không lưu đơn combo; chỉ hỏi bill quầy ngày cũ")
def _hoi():
	combo = _bill("COMBO", items=[D(item_code="KMCB-GIA")])
	ds = [_bill("CHIA", pt="Chuyển khoản"), combo, _bill("NAY", pt="Chuyển khoản", ngay=NAY), _don("SALES", vgb_pt_thanh_toan="Chuyển khoản"),
		_bill("HONG", pt="Chuyển khoản")]
	keo, vet = _soat(ds, {"CHIA": 40000, "HONG": ValueError("x")}, {"CHIA": 40000})
	la("trả nhiều cách chỉ đòi phần chuyển khoản, bill hỏng không chặn bill khác", keo, ["CHIA", "COMBO", "SALES"])
	la("hỏi sao kê đúng bill", vet.hoi, ["CHIA", "HONG"])
	la("mỗi lần hỏi lùi một lần, không lưu", (vet.lui, vet.luu), (3, 0))


@ca("v1229 phép soát chạy trước khi chọn đơn trong lượt lịch thật")
def _noi():
	from vagabond.khung.kiem_thu import thu_don_hom_truoc_1132 as t
	da, goc = [], t._g

	def g_quay():
		g = goc()
		g.update(loi_gian=NS(ghi=lambda *a, **k: None), giau_khoa=str)
		g["_hoi_cua_ghi_so"] = lambda ten: da.append(ten) or ("chê" if ten == "THE" else "", [])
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
	la("máy không tự chuyển", _soat([_don("K", ly_do="don_0_dong")])[0], [])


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
