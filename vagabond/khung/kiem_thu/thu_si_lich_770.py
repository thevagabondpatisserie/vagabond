# -*- coding: utf-8 -*-
"""v770 (#704 đợt 2): một đơn sỉ hai mốc ngày, nhóm Đơn sỉ theo ngày trên Kiểm bánh.

Anh Việt chọn 10/12/2026: thêm hai ô ngày ngay trên đơn sỉ (Ngày muốn nhận,
Ngày giao xác nhận), Kiểm bánh đọc thẳng từ đơn. Các ca chốt:
  1. trạng thái lịch tách khỏi trạng thái tiền; khác ngày khách muốn thì chờ
     khách đồng ý, Sales dời lần nữa thì lời đồng ý cũ hết hiệu lực;
  2. chỉ đơn đã chốt VÀ đủ điều kiện tiền mới cộng vào Bếp và trừ vào Bán
     được (cột Giữ chỗ); đơn chờ xếp lịch, chờ tiền, đã giao, đã huỷ không cộng;
  3. ca nghiệm thu #704: khách muốn thứ Sáu, Bếp chỉ làm được thứ Hai;
  4. Sales chốt, khách đồng ý chạy thật trên Frappe giả: đổi đúng ngày giao
     trên phiếu đặt và mọi dòng, đo lại Giữ chỗ cả ngày cũ lẫn ngày mới;
  5. Bếp xem đơn không có giá, tiền, số điện thoại; chưa chốt thì chưa giao.
"""

import json
import re
import sys
import types
from pathlib import Path
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
THU_SAU, THU_HAI = "2026-12-18", "2026-12-21"


# ------------------------------------------------------------ phần thuần

@ca("v770 lịch đơn sỉ: đơn cũ đã chốt; chưa có ngày Sales là Chờ xếp lịch; trùng ngày muốn là Đã chốt; khác ngày chờ khách")
def _xet_lich():
	la("đơn cũ không có ngày muốn", bs.xet_lich(None, None, None)[0], "da_chot")
	la("chưa xếp", bs.xet_lich(THU_SAU, None, None), ("cho_xep", "Chờ xếp lịch"))
	la("Sales chốt đúng ngày muốn", bs.xet_lich(THU_SAU, THU_SAU, None)[0], "da_chot")
	la("Sales đề xuất ngày khác", bs.xet_lich(THU_SAU, THU_HAI, None), ("cho_khach", "Chờ khách đồng ý"))
	la("khách đồng ý đúng ngày đề xuất", bs.xet_lich(THU_SAU, THU_HAI, THU_HAI)[0], "da_chot")
	la("Sales dời lần nữa: lời đồng ý cũ hết", bs.xet_lich(THU_SAU, "2026-12-22", THU_HAI)[0], "cho_khach")
	la("ngày sai dạng coi như chưa có", bs.xet_lich(THU_SAU, "22/12", None)[0], "cho_xep")
	la("chữ trang khách đủ ba trạng thái", sorted(bs.LICH_KHACH), sorted(k for k, _ in bs.LICH))


@ca("v770 ngày đang hẹn: đơn cũ theo ngày giao trên phiếu; đơn mới theo ngày Sales chốt hay đề xuất, chưa có thì ngày khách muốn")
def _ngay_hen():
	la("đơn cũ", str(bs.ngay_dang_hen(None, None, "2026-12-15")), "2026-12-15")
	la("chưa xếp", str(bs.ngay_dang_hen(THU_SAU, None, THU_SAU)), THU_SAU)
	la("đã đề xuất", str(bs.ngay_dang_hen(THU_SAU, THU_HAI, THU_SAU)), THU_HAI)


@ca("v770 Sales chốt ngày: được sớm hơn mốc khách tự đặt, không chốt ngày đã qua, không quá 60 ngày, sai dạng bị chặn")
def _kiem_ngay():
	la("ngày mai được", str(bs.kiem_ngay_xep("2026-12-11", "2026-12-10")), "2026-12-11")
	la("hôm nay được", str(bs.kiem_ngay_xep("2026-12-10", "2026-12-10")), "2026-12-10")
	nem("ngày đã qua", lambda: bs.kiem_ngay_xep("2026-12-09", "2026-12-10"), ValueError)
	nem("quá xa", lambda: bs.kiem_ngay_xep("2027-02-09", "2026-12-10"), ValueError)
	nem("rỗng", lambda: bs.kiem_ngay_xep("", "2026-12-10"), ValueError)
	nem("sai dạng", lambda: bs.kiem_ngay_xep("21/12/2026", "2026-12-10"), ValueError)


@ca("v770 cộng vào Bếp: chỉ lịch đã chốt VÀ Chờ giao; chờ xếp, chờ khách, chờ chuyển khoản, đã giao, đã huỷ không cộng")
def _tinh():
	dung("đã chốt, đủ tiền", bs.tinh_vao_bep("da_chot", "cho_giao"))
	for lich, tt in (("cho_xep", "cho_giao"), ("cho_khach", "cho_giao"), ("da_chot", "cho_tt"), ("da_chot", "da_giao"),
			("da_chot", "da_huy")):
		dung("không cộng %s/%s" % (lich, tt), not bs.tinh_vao_bep(lich, tt))
	la("chưa chốt thì chưa giao", bs.loi_giao_lich("cho_xep") != "" and bs.loi_giao_lich("cho_khach") != "", True)
	la("đã chốt giao được", bs.loi_giao_lich("da_chot"), "")
	la("đơn cũ (không có lịch) giao như trước", bs.loi_giao_lich(None), "")


def _don(ma, lich, tt, hen, dong, muon=None, xn=None):
	# v786: nhóm theo ngày làm; các ca v770 giữ Bếp làm đúng ngày giao.
	return {"ma": ma, "khach": "Quán " + ma, "lich": lich, "lich_nhan": dict(bs.LICH)[lich], "trang_thai": tt,
		"ngay_hen": hen, "ngay_lam": hen, "ngay_muon": muon or hen, "ngay_xn": xn or "", "dong": dong}


@ca("v770 nhóm Đơn sỉ theo ngày: chờ xếp hiện riêng không cộng; đã chốt có cờ tính; tổng theo món chỉ đơn đủ điều kiện; khác ngày, đã huỷ không hiện")
def _nhom():
	m = lambda ma, sl: {"ma": ma, "ten": "Bánh " + ma, "sl": sl, "anh": ""}  # noqa: E731
	ds = [
		_don("A", "da_chot", "cho_giao", THU_HAI, [m("CRO", 40), m("PAC", 10)]),
		_don("B", "da_chot", "cho_giao", THU_HAI, [m("CRO", 20)]),
		_don("C", "da_chot", "cho_tt", THU_HAI, [m("CRO", 99)]),
		_don("D", "cho_xep", "cho_giao", THU_HAI, [m("CRO", 50)]),
		_don("E", "cho_khach", "cho_giao", THU_HAI, [m("CRO", 7)], muon=THU_SAU, xn=THU_HAI),
		_don("F", "da_chot", "da_huy", THU_HAI, [m("CRO", 5)]),
		_don("G", "da_chot", "cho_giao", THU_SAU, [m("CRO", 3)]),
	]
	k = bs.nhom_bep(ds, THU_HAI)
	la("chờ xếp: chờ xếp và chờ khách", [r["ma"] for r in k["cho_xep"]], ["D", "E"])
	la("đã chốt: A, B, C (C chờ tiền)", [(r["ma"], r["tinh"]) for r in k["da_chot"]], [("A", 1), ("B", 1), ("C", 0)])
	la("tổng chỉ đơn đủ điều kiện", [(x["ma"], x["sl"]) for x in k["tong"]], [("CRO", 60.0), ("PAC", 10.0)])
	la("ngày khác chỉ G", [r["ma"] for r in bs.nhom_bep(ds, THU_SAU)["da_chot"]], ["G"])
	la("ngày rỗng", bs.nhom_bep([], THU_HAI), {"cho_xep": [], "da_chot": [], "tong": [], "giao_hom_nay": [], "qua_lam": []})


@ca("v770 nghiệm thu #704: khách muốn thứ Sáu, Bếp làm thứ Hai; trước khi khách đồng ý không cộng; đồng ý xong đúng một dòng ở thứ Hai, thứ Sáu trống")
def _thu_sau_thu_hai():
	def don(xn, dy, tt="cho_giao"):
		lich = bs.xet_lich(THU_SAU, xn, dy)[0]
		return {"ma": "BSI26120001", "lich": lich, "lich_nhan": dict(bs.LICH)[lich], "trang_thai": tt,
			"ngay_hen": str(bs.ngay_dang_hen(THU_SAU, xn, THU_SAU)), "ngay_lam": str(bs.ngay_dang_hen(THU_SAU, xn, THU_SAU)),
			"dong": [{"ma": "CRO", "ten": "Croissant", "sl": 30}]}
	truoc = don(THU_HAI, None)
	la("Sales đề xuất: thứ Hai chỉ ở Chờ xếp lịch", [len(bs.nhom_bep([truoc], THU_HAI)[k]) for k in ("cho_xep", "da_chot")], [1, 0])
	la("Sales đề xuất: chưa cộng", bs.nhom_bep([truoc], THU_HAI)["tong"], [])
	la("thứ Sáu không còn dòng", [len(bs.nhom_bep([truoc], THU_SAU)[k]) for k in ("cho_xep", "da_chot")], [0, 0])
	sau = don(THU_HAI, THU_HAI)
	la("đồng ý: một dòng đã chốt thứ Hai", [len(bs.nhom_bep([sau], THU_HAI)[k]) for k in ("cho_xep", "da_chot")], [0, 1])
	la("đồng ý: cộng 30", bs.nhom_bep([sau], THU_HAI)["tong"][0]["sl"], 30.0)
	la("thứ Sáu vẫn trống", [len(bs.nhom_bep([sau], THU_SAU)[k]) for k in ("cho_xep", "da_chot")], [0, 0])
	la("đã giao (có hoá đơn): không cộng lần hai", bs.nhom_bep([don(THU_HAI, THU_HAI, "da_giao")], THU_HAI)["tong"], [])
	la("huỷ: không còn", bs.nhom_bep([don(THU_HAI, THU_HAI, "da_huy")], THU_HAI)["da_chot"], [])


@ca("v770 tin Zalo đơn sỉ: chưa chốt ghi Ngày khách muốn nhận; đã chốt ghi Ngày giao; không gạch dài")
def _tin():
	don = {"ma": "BSI26120001", "khach": "Quán Thử", "ngay": THU_SAU, "dong": [{"ten": "Croissant", "sl": 30}]}
	moi = bs.tin_don(don, "moi_no")
	dung("chưa chốt", "Ngày khách muốn nhận: 18/12/2026" in moi and "Ngày giao:" not in moi)
	chot = bs.tin_don(dict(don, ngay_giao=THU_HAI), "bep")
	dung("đã chốt", "Ngày giao: 21/12/2026" in chot and "muốn nhận" not in chot)
	dung("không gạch dài", not re.search("[\u2013\u2014]", moi + chot))


# ------------------------------------------------------- chạm Frappe giả

class _So:
	"""Một phiếu đặt sỉ giả: ghi thẳng ô, đếm lệnh cập nhật dòng."""

	def __init__(self, muon=THU_SAU, xn=None, dy=None, giao=THU_SAU, tt="cho_giao"):
		self.o = {"vgb_si_ngay_muon": muon, "vgb_si_ngay_xn": xn, "vgb_si_ngay_dong_y": dy, "delivery_date": giao}
		self.tt, self.dong_sql, self.do, self.cmt = tt, [], [], []

	def t(self):
		lich, nhan = bs.xet_lich(self.o["vgb_si_ngay_muon"], self.o["vgb_si_ngay_xn"], self.o["vgb_si_ngay_dong_y"])
		return {"name": "SO-1", "ma": "BSI26120001", "trang_thai": self.tt, "nhan": dict(bs.TRANG_THAI)[self.tt],
			"lich": lich, "lich_nhan": nhan, "ngay_muon": str(self.o["vgb_si_ngay_muon"] or ""),
			"ngay_xn": str(self.o["vgb_si_ngay_xn"] or ""), "ngay": str(self.o["delivery_date"]),
			"ngay_hen": str(bs.ngay_dang_hen(self.o["vgb_si_ngay_muon"], self.o["vgb_si_ngay_xn"], self.o["delivery_date"]) or ""),
			"ngay_lam": str(bs.ngay_lam_tinh(self.o.get("vgb_si_ngay_lam"), bs.ngay_dang_hen(self.o["vgb_si_ngay_muon"],
				self.o["vgb_si_ngay_xn"], self.o["delivery_date"])) or ""),
			"tinh_bep": 1 if bs.tinh_vao_bep(lich, self.tt) else 0}

	def ps(self, vai=("Sales User",)):
		def set_value(dt, ten, k, v=None, update_modified=True):
			self.o[k] = v

		def sql(q, a=None, **k):
			if "update `tabSales Order Item`" in q:
				self.dong_sql.append(a)
			return []
		return [mock.patch.object(bs, "tom_tat", lambda n, khoa=False: self.t()),
			# v1102: vận đơn của đơn sỉ có ca riêng (thu_si_van_don_1102, cả bench).
			mock.patch.object(bs.si_van_don, "dong_bo_kem", lambda n: ""),
			mock.patch.object(bs, "_khoa_don", lambda n: None), mock.patch.object(bs, "_hom_nay", lambda: "2026-12-10"),
			mock.patch.object(bs, "_do_lai_giu_cho", lambda *n: self.do.append(sorted(str(x) for x in n if x))),
			mock.patch.object(_fr, "get_roles", lambda *a: list(vai)),
			mock.patch.object(_fr.db, "set_value", set_value), mock.patch.object(_fr.db, "sql", sql),
			mock.patch.object(_fr.db, "get_value", lambda dt, n, k=None, **kw: self.o.get(k) if isinstance(k, str) else None),
			mock.patch.object(_fr, "get_doc", lambda *a, **k: _fr._dict(add_comment=lambda *x: self.cmt.append(x[1]))),
			mock.patch.object(_fr.db, "commit", lambda: None)]


def _chay(so, ham, *a, vai=("Sales User",)):
	ps = so.ps(vai)
	for p in ps:
		p.start()
	try:
		return ham(*a)
	finally:
		for p in reversed(ps):
			p.stop()


@ca("v770 Sales chốt trùng ngày khách muốn chạy thật: đã chốt, ngày giao phiếu và mọi dòng đổi, đo lại Giữ chỗ")
def _xep_trung():
	so = _So(giao=THU_SAU)
	r = _chay(so, bs.xep_lich, "SO-1", THU_SAU)
	la("đã chốt", r["don"]["lich"], "da_chot")
	la("ngày xác nhận", so.o["vgb_si_ngay_xn"], THU_SAU)
	la("dòng hàng theo ngày chốt", so.dong_sql, [(THU_SAU, "SO-1")])
	# v786: đo cả ngày làm cũ và mới (trước ngày giao 1 ngày).
	la("đo lại giữ chỗ", so.do, [["2026-12-17", THU_SAU]])


@ca("v770 Sales đề xuất ngày khác chạy thật: chờ khách, ngày giao trên phiếu GIỮ NGUYÊN tới khi khách đồng ý")
def _xep_khac():
	so = _So(giao=THU_SAU)
	r = _chay(so, bs.xep_lich, "SO-1", THU_HAI)
	la("chờ khách", r["don"]["lich"], "cho_khach")
	la("chưa đổi dòng", so.dong_sql, [])
	la("phiếu vẫn ngày cũ", so.o["delivery_date"], THU_SAU)
	la("đo lại cả ngày cũ lẫn ngày đề xuất (kèm ngày làm)", so.do, [["2026-12-17", THU_SAU, "2026-12-20", THU_HAI]])
	dung("ghi vết đề xuất", any("đề xuất" in c for c in so.cmt))


@ca("v770 Sales chốt bị chặn: ngày đã qua, đơn đã giao, đơn đã huỷ, đơn cũ trước v770, vai Bếp không có quyền")
def _xep_chan():
	nem("ngày đã qua", lambda: _chay(_So(), bs.xep_lich, "SO-1", "2026-12-09"), Exception)
	nem("đã giao", lambda: _chay(_So(tt="da_giao"), bs.xep_lich, "SO-1", THU_SAU), Exception)
	nem("đã huỷ", lambda: _chay(_So(tt="da_huy"), bs.xep_lich, "SO-1", THU_SAU), Exception)
	nem("đơn cũ", lambda: _chay(_So(muon=None), bs.xep_lich, "SO-1", THU_SAU), Exception)
	so = _So()
	nem("vai Bếp", lambda: _chay(so, bs.xep_lich, "SO-1", THU_SAU, vai=("Manufacturing User",)), Exception)
	la("Bếp không ghi được gì", so.o["vgb_si_ngay_xn"], None)


@ca("v770 khách đồng ý chạy thật: chỉ đúng ngày đang đề xuất; đồng ý xong đã chốt, ngày giao đổi, đo lại Giữ chỗ; bấm lại không lỗi")
def _dong_y():
	kh = _fr._dict(name="SI00012")
	so = _So(xn=THU_HAI, giao=THU_SAU)
	with mock.patch.object(bs, "_khach_phien", lambda: (kh, "")), mock.patch.object(bs, "_khong_cache", lambda: None):
		def goi(ngay):
			ps = so.ps()
			ps.append(mock.patch.object(_fr.db, "get_value", lambda dt, n, k=None, **kw: "SO-1" if isinstance(n, dict) else so.o.get(k)))
			for p in ps:
				p.start()
			try:
				return bs.dong_y_lich("BSI26120001", ngay)
			finally:
				for p in reversed(ps):
					p.stop()
		nem("ngày cũ (Sales vừa dời)", lambda: goi(THU_SAU), Exception)
		la("chưa đổi gì", (so.o["vgb_si_ngay_dong_y"], so.dong_sql), (None, []))
		r = goi(THU_HAI)
		la("đã chốt", r["don"]["lich"], "da_chot")
		la("dòng hàng sang thứ Hai", so.dong_sql, [(THU_HAI, "SO-1")])
		la("đo lại cả hai ngày (kèm ngày làm)", so.do, [[THU_SAU, "2026-12-20", THU_HAI]])
		la("bấm lại: trả đơn đã chốt, không ghi thêm", (goi(THU_HAI)["don"]["lich"], len(so.dong_sql)), ("da_chot", 1))


@ca("v770 Codex #708: khách đồng ý MUỘN (ngày Sales đề xuất đã qua) bị chặn, không chốt, không đổi ngày giao, không đo lại")
def _dong_y_muon():
	la("thuần: ngày đã qua", bool(bs.loi_dong_y_muon("2026-12-11", "2026-12-12")), True)
	la("thuần: đúng hôm nay vẫn đồng ý được", bs.loi_dong_y_muon("2026-12-12", "2026-12-12"), "")
	la("thuần: ngày tới", bs.loi_dong_y_muon("2026-12-13", "2026-12-12"), "")
	kh = _fr._dict(name="SI00012")
	so = _So(xn="2026-12-09", giao=THU_SAU)
	with mock.patch.object(bs, "_khach_phien", lambda: (kh, "")), mock.patch.object(bs, "_khong_cache", lambda: None):
		ps = so.ps()
		ps.append(mock.patch.object(_fr.db, "get_value", lambda dt, n, k=None, **kw: "SO-1" if isinstance(n, dict) else so.o.get(k)))
		for p in ps:
			p.start()
		try:
			nem("đề xuất 09/12, khách đồng ý 10/12", lambda: bs.dong_y_lich("BSI26120001", "2026-12-09"), Exception)
		finally:
			for p in reversed(ps):
				p.stop()
	la("không chốt, không đổi ngày, không đo lại", (so.o["vgb_si_ngay_dong_y"], so.dong_sql, so.do, so.o["delivery_date"]),
		(None, [], [], THU_SAU))


@ca("v770 Codex #708: suất Refill không bị đơn sỉ chưa đủ điều kiện chiếm; phần đã giao của đơn đó vẫn tính; một nguồn don_khong_tinh")
def _refill_suat():
	from vagabond import dat_banh, refill

	tt = {"SO-SI-CHO": ("cho_xep", "cho_giao"), "SO-SI-TIEN": ("da_chot", "cho_tt"), "SO-SI-OK": ("da_chot", "cho_giao")}
	hang = [_fr._dict(name="i-" + p, parent=p, item_code="BAWC00001", delivery_date=THU_HAI, qty=5, delivered_qty=dg,
		trang_thai="To Deliver and Bill") for p, dg in (("SO-LE", 0), ("SO-SI-CHO", 0), ("SO-SI-TIEN", 2), ("SO-SI-OK", 0))]

	def get_all(dt, filters=None, pluck=None, **k):
		if dt == "Sales Order" and pluck and "vgb_si_ma" in (filters or {}):
			return [n for n in filters["name"][1] if n in tt]
		return []

	def tom(n, khoa=False):
		lich, t = tt[n]
		return {"tinh_bep": 1 if bs.tinh_vao_bep(lich, t) else 0}
	with mock.patch.object(_fr.db, "sql", lambda *a, **k: [dict(h) for h in hang]), mock.patch.object(_fr, "get_all", get_all), \
			mock.patch.object(bs, "tom_tat", tom), mock.patch.object(dat_banh, "kem_da_xuat_hd", lambda ds: ds):
		dong = dat_banh.dong_tieu_thu(THU_HAI, "2026-12-22")
	la("đánh dấu đúng đơn chưa đủ điều kiện", sorted(d["parent"] for d in dong if d.get("chua_giu")), ["SO-SI-CHO", "SO-SI-TIEN"])
	la("suất mẻ: lẻ 5 + sỉ đủ điều kiện 5 + phần đã giao 2", refill.tieu_thu_phieu_dat(dong, ("BAWC",)), {THU_HAI: {"BAWC00001": 12}})


@ca("v770 Kiểm bánh: đơn sỉ của Bếp chỉ có mã đơn, quán, món, số, ngày; không giá, tiền, số điện thoại, phiếu thu")
def _bep_khong_tien():
	t = {"name": "SO-1", "ma": "BSI26120001", "khach": "Quán Thử", "trang_thai": "cho_giao", "nhan": "Chờ giao",
		"lich": "da_chot", "lich_nhan": "Đã chốt", "ngay_muon": THU_SAU, "ngay_xn": THU_HAI, "ngay_hen": THU_HAI,
		"ghi_chu": "", "tong": 900000, "con_lai": 0, "vat": 1, "chua_vat": 1, "phieu": [{"so_tien": 1}], "sdt": "0900000000",
		"dong": [{"ma": "CRO", "ten": "Croissant", "sl": 30, "gia": 30000, "tien": 900000, "anh": ""}]}
	x = bs._an_cho_bep(t)
	la("khoá", sorted(x), sorted(["name", "ma", "khach", "trang_thai", "nhan", "lich", "lich_nhan", "ngay_muon", "ngay_xn",
		"ngay_hen", "ngay_lam", "lam_da_xep", "ghi_chu", "dong", "vao_bep"]))
	la("dòng không giá", sorted(x["dong"][0]), ["anh", "ma", "sl", "ten"])
	dung("không lọt số tiền", "900000" not in json.dumps(x) and "0900000000" not in json.dumps(x))


@ca("v770 giữ chỗ bán lẻ: dat_banh bỏ đơn sỉ chưa đủ điều kiện, giữ đơn sỉ đủ điều kiện và phiếu đặt thường; một nguồn tinh_vao_bep")
def _giu_cho():
	from vagabond import dat_banh

	tt = {"SO-SI-CHO": ("cho_xep", "cho_giao"), "SO-SI-TIEN": ("da_chot", "cho_tt"), "SO-SI-OK": ("da_chot", "cho_giao")}

	def get_all(dt, filters=None, pluck=None, fields=None, **k):
		if dt == "Sales Order" and pluck and "vgb_si_ma" in (filters or {}):
			return [n for n in filters["name"][1] if n in tt]
		if dt == "Sales Order" and fields:  # v786 ngay_lam_cua_don: Bếp làm đúng ngày giao
			return [_fr._dict(name=n, delivery_date=THU_HAI, vgb_si_ngay_muon=None, vgb_si_ngay_xn=None, vgb_si_ngay_lam=THU_HAI)
				for n in filters["name"][1] if n in tt]
		if dt == "Sales Order":
			return ["SO-LE", "SO-SI-CHO", "SO-SI-TIEN", "SO-SI-OK"]
		if dt == "Sales Order Item":
			return [_fr._dict(name="i-" + p, parent=p, item_code="BAWC00001", delivery_date=THU_HAI, qty=1, delivered_qty=0)
				for p in filters["parent"][1]]
		return []

	def tom(n, khoa=False):
		lich, t = tt[n]
		return {"tinh_bep": 1 if bs.tinh_vao_bep(lich, t) else 0}
	with mock.patch.object(_fr, "get_all", get_all), mock.patch.object(bs, "tom_tat", tom), \
			mock.patch.object(dat_banh, "kem_da_xuat_hd", lambda ds: ds):
		dong = dat_banh.dong_phieu_dat(THU_HAI)
	la("còn phiếu lẻ và đơn sỉ đủ điều kiện", sorted(d.parent for d in dong), ["SO-LE", "SO-SI-OK"])
	nguon = (GOC / "vagabond" / "dat_banh.py").read_text(encoding="utf-8")
	dung("dat_banh hỏi banh_si, không tự xét lịch", "don_khong_tinh" in nguon and "xet_lich" not in nguon)


@ca("v770 giao hàng: đơn chưa chốt ngày bị chặn trước khi lập phiếu giao")
def _giao_chan_lich():
	lap = []
	t = {"name": "SO-1", "ma": "BSI26120001", "trang_thai": "cho_giao", "lich": "cho_xep", "tra_truoc": 0, "con_lai": 0,
		"phieu": [], "dong": [], "khach": "Quán", "ghi_chu": ""}
	# Mô đun ERPNext giả để giao_hang chạy tới chỗ chặn thật, không ngã vì thiếu
	# erpnext (ngã như vậy thì ca đạt mà không kiểm gì).
	sel = types.ModuleType("erpnext.selling.doctype.sales_order.sales_order")
	sel.make_delivery_note = lambda name: lap.append("dn")
	dnm = types.ModuleType("erpnext.stock.doctype.delivery_note.delivery_note")
	dnm.make_sales_invoice = lambda name: lap.append("si")
	mods = {k: types.ModuleType(k) for k in ("erpnext", "erpnext.selling", "erpnext.selling.doctype", "erpnext.selling.doctype.sales_order",
		"erpnext.stock", "erpnext.stock.doctype", "erpnext.stock.doctype.delivery_note")}
	mods.update({sel.__name__: sel, dnm.__name__: dnm})
	# Nạp trước khi vá sys.modules: mô đun nạp lần đầu BÊN TRONG patch.dict bị gỡ khi
	# ra, ca sau nạp bản khác và vá nhầm bản.
	from vagabond import thu_tien, ung_truoc_don, xuat_ban, xuat_kho  # noqa: F401

	loi = []
	with mock.patch.dict(sys.modules, mods), mock.patch.object(bs, "tom_tat", lambda n, khoa=False: dict(t)), \
			mock.patch.object(bs, "_khoa_don", lambda n: None), mock.patch.object(bs, "_cong_ty", lambda: "Vagabond"), \
			mock.patch.object(bs, "_kiem_quyen_giao", lambda: None), mock.patch.object(bs, "_phieu_giao_cua", lambda n, khoa=False: ()), \
			mock.patch.object(xuat_kho, "_kho_that", lambda ct: [_fr._dict(name="Kho")]), \
			mock.patch.object(_fr, "get_doc", lambda *a, **k: lap.append(1) or _fr._dict(customer="SI1")):
		for lich in ("cho_xep", "cho_khach"):
			t["lich"] = lich
			try:
				bs.giao_hang("SO-1", "Kho")
				loi.append("không chặn")
			except Exception as e:
				loi.append(str(e))
	la("câu chặn đúng lịch", loi, [bs.loi_giao_lich("cho_xep"), bs.loi_giao_lich("cho_khach")])
	la("không lập gì", lap, [])


@ca("v770 sổ nhãn: bốn khoá cũ đã gỡ, khoá mới có trong sổ và trang dùng đúng khoá, trang không còn gọi khoá đã gỡ")
def _nhan():
	from vagabond import noi_dung_web

	chu = json.loads((GOC / "vagabond/public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	cu = ("bsi_ngay_giao", "bsi_giao", "bsi_dat_don", "bsi_giao_ngay")
	la("khoá cũ đã gỡ", [k for k in cu if k in chu or k not in noi_dung_web.NHAN_DA_GO], [])
	js = (GOC / "vagabond/public/web_vue/si/app.js").read_text(encoding="utf-8") + \
		(GOC / "vagabond/public/web_vue/si/kho-si.js").read_text(encoding="utf-8")
	dung_ = set(re.findall(r"t\('(bsi770_[a-z_]+)'", js))
	moi = {k for k in chu if k.startswith("bsi770_")}
	la("khoá mới trang dùng đều có trong sổ", sorted(dung_ - moi), [])
	la("khoá mới trong sổ đều được dùng", sorted(moi - dung_), [])
	la("trang không gọi khoá đã gỡ", [k for k in cu if "'%s'" % k in js], [])


@ca("v770 màn Sales mới (chip lịch, khối nhận bánh, sheet chốt ngày, tiêu đề ngày): mọi cỡ chữ từ 13 điểm (sổ mẫu loại 9)")
def _chu_13():
	nguon = (GOC / "vagabond/public/js/bep/64-banh-si.js").read_text(encoding="utf-8")

	def ham(ten):
		i = nguon.index("function %s(" % ten)
		return nguon[i:nguon.index("\nfunction ", i + 1)]
	phan = [ham(t) for t in ("bsiChipLich", "bsiKhoiNhan", "bsiSheetLich")]
	phan += [x for x in nguon.splitlines() if "bsiNhanNgay(ngayCu" in x]
	dung("đủ bốn phần", len(phan) == 4)
	co = [float(x) for p in phan for x in re.findall(r"font-size:([0-9.]+)px", p)]
	dung("có cỡ chữ để đo", len(co) >= 5)
	dung("mọi cỡ chữ từ 13 điểm: %r" % (sorted(set(co)),), co and min(co) >= 13)
