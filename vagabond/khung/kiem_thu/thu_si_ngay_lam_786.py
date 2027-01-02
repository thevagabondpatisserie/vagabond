# -*- coding: utf-8 -*-
"""v786 (#704 đợt 3): tách ngày giao (Sales chốt) và ngày làm (Bếp xếp) của đơn sỉ.

Anh Việt 11/12/2026: Kiểm bánh đang gom đơn sỉ theo ngày giao. Đơn giao thứ
Sáu mà Bếp phải làm thứ Năm vẫn hiện ở thứ Sáu. Ca nghiệm thu: đơn giao thứ
Sáu, làm thứ Năm: Sales thấy lịch giao thứ Sáu, Bếp thấy đúng số bánh cần làm
thứ Năm. Các ca chốt:
  1. ngày làm mặc định trước ngày giao 1 ngày, Bếp đổi được trong khoảng
     [hôm nay, ngày giao] và không sớm quá 7 ngày;
  2. nhóm Đơn sỉ và suất Refill theo ngày làm; cột Giữ chỗ (Bán được) giữ từ
     ngày làm tới lúc giao (Codex #730: bánh làm thứ Năm còn trong tủ, chuyển
     sang tồn thứ Sáu); giao xong nhả Giữ chỗ, Kênh khác ngày giao trừ;
  3. chuỗi chốt ngày làm, giao, chốt ngày giao: tồn không còn bánh ảo;
  4. Sales đổi ngày giao thì ngày làm Bếp xếp theo ngày cũ hết hiệu lực;
  5. Bếp xếp ngày làm chạy thật trên Frappe giả: quyền, khoá đơn, đo lại.
Dữ liệu giả hết, không tên quán thật.
"""

import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402

# 17/12/2026 là thứ Năm, 18/12/2026 là thứ Sáu.
THU_NAM, THU_SAU, HOM_NAY = "2026-12-17", "2026-12-18", "2026-12-11"
CRO = "BAWC00001"


# ------------------------------------------------------------ phần thuần

@ca("v786 ngày làm mặc định: trước ngày giao 1 ngày; Bếp đã xếp thì theo Bếp; ngày xếp sau ngày giao bị bỏ; chưa có ngày giao thì không có")
def _mac_dinh():
	la("giao thứ Sáu, chưa xếp: làm thứ Năm", str(bs.ngay_lam_tinh(None, THU_SAU)), THU_NAM)
	la("Bếp xếp thứ Tư", str(bs.ngay_lam_tinh("2026-12-16", THU_SAU)), "2026-12-16")
	la("Bếp xếp đúng ngày giao", str(bs.ngay_lam_tinh(THU_SAU, THU_SAU)), THU_SAU)
	la("ngày xếp sau ngày giao (ngày giao vừa dời sớm hơn): về mặc định", str(bs.ngay_lam_tinh("2026-12-20", THU_SAU)), THU_NAM)
	la("chưa có ngày giao", bs.ngay_lam_tinh("2026-12-16", None), None)


@ca("v786 ngày làm lưu khi ngày giao đổi: giao xa để trống (mặc định); giao hôm nay thì làm hôm nay; giao ngày mai để trống")
def _mac_dinh_luu():
	la("giao xa", bs.ngay_lam_mac_dinh(THU_SAU, HOM_NAY), None)
	la("giao ngày mai: mặc định là hôm nay, để trống", bs.ngay_lam_mac_dinh("2026-12-12", HOM_NAY), None)
	la("giao hôm nay: làm hôm nay", str(bs.ngay_lam_mac_dinh(HOM_NAY, HOM_NAY)), HOM_NAY)


@ca("v786 Bếp chọn ngày làm: được từ hôm nay tới ngày giao, sớm nhất 7 ngày trước ngày giao; ngày đã qua, sau ngày giao, trống bị chặn")
def _kiem():
	la("thứ Năm", str(bs.kiem_ngay_lam(THU_NAM, THU_SAU, HOM_NAY)), THU_NAM)
	la("đúng ngày giao", str(bs.kiem_ngay_lam(THU_SAU, THU_SAU, HOM_NAY)), THU_SAU)
	la("đúng 7 ngày trước", str(bs.kiem_ngay_lam(HOM_NAY, THU_SAU, HOM_NAY)), HOM_NAY)
	nem("sau ngày giao", lambda: bs.kiem_ngay_lam("2026-12-19", THU_SAU, HOM_NAY), ValueError)
	nem("ngày đã qua", lambda: bs.kiem_ngay_lam("2026-12-10", THU_SAU, "2026-12-11"), ValueError)
	nem("sớm quá 7 ngày", lambda: bs.kiem_ngay_lam("2026-12-12", "2026-12-20", HOM_NAY), ValueError)
	nem("trống", lambda: bs.kiem_ngay_lam("", THU_SAU, HOM_NAY), ValueError)
	nem("đơn chưa có ngày giao", lambda: bs.kiem_ngay_lam(THU_NAM, None, HOM_NAY), ValueError)


def _don(ma, hen, lam=None, tt="cho_giao", sl=30):
	return {"ma": ma, "khach": "Quán Giả " + ma, "lich": "da_chot", "lich_nhan": "Đã chốt", "trang_thai": tt,
		"ngay_hen": hen, "ngay_lam": lam, "ngay_muon": hen, "ngay_xn": hen,
		"dong": [{"ma": CRO, "ten": "Croissant", "sl": sl, "anh": ""}]}


@ca("v786 nghiệm thu #704: đơn giao thứ Sáu, làm thứ Năm: Kiểm bánh thứ Năm có đơn và số 30, thứ Sáu trống; Sales vẫn thấy ngày giao thứ Sáu")
def _thu_sau_lam_thu_nam():
	d = _don("BSI26120001", THU_SAU, str(bs.ngay_lam_tinh(None, THU_SAU)))
	nam, sau = bs.nhom_bep([d], THU_NAM), bs.nhom_bep([d], THU_SAU)
	la("thứ Năm: một đơn đã chốt", [r["ma"] for r in nam["da_chot"]], ["BSI26120001"])
	la("thứ Năm: Bếp làm 30 Croissant", [(x["ma"], x["sl"]) for x in nam["tong"]], [(CRO, 30.0)])
	la("thứ Sáu: không đơn phải làm, không số", (sau["da_chot"], sau["cho_xep"], sau["tong"]), ([], [], []))
	la("thứ Sáu: đơn ở mục Giao ngày này, đã làm hôm trước", [r["ma"] for r in sau["giao_hom_nay"]], ["BSI26120001"])
	la("thứ Năm: không ở mục giao", nam["giao_hom_nay"], [])
	la("chờ tiền về: không ở mục giao", bs.nhom_bep([_don("Y", THU_SAU, THU_NAM, tt="cho_tt")], THU_SAU)["giao_hom_nay"], [])
	la("Sales: ngày giao vẫn thứ Sáu", nam["da_chot"][0]["ngay_hen"], THU_SAU)
	# Bếp dời sang thứ Tư: thứ Năm trống, thứ Tư có số.
	d2 = _don("BSI26120001", THU_SAU, "2026-12-16")
	la("Bếp dời thứ Tư: thứ Năm trống", bs.nhom_bep([d2], THU_NAM)["tong"], [])
	la("Bếp dời thứ Tư: thứ Tư 30", bs.nhom_bep([d2], "2026-12-16")["tong"][0]["sl"], 30.0)
	# Đơn chưa có ngày làm trong dữ liệu (bản cũ): tự suy trước ngày giao 1 ngày.
	la("đơn thiếu ô ngày làm: suy thứ Năm", len(bs.nhom_bep([_don("X", THU_SAU)], THU_NAM)["da_chot"]), 1)


@ca("v786 ngày giữ chỗ đơn sỉ: từ ngày làm tới hết ngày giao; làm đúng ngày giao là một ngày; thiếu ngày làm chỉ ngày giao")
def _ngay_giu():
	la("làm thứ Năm, giao thứ Sáu", bs.ngay_giu_si(THU_NAM, THU_SAU), [THU_NAM, THU_SAU])
	la("làm thứ Tư", bs.ngay_giu_si("2026-12-16", THU_SAU), ["2026-12-16", THU_NAM, THU_SAU])
	la("làm đúng ngày giao", bs.ngay_giu_si(THU_SAU, THU_SAU), [THU_SAU])
	la("thiếu ngày làm", bs.ngay_giu_si(None, THU_SAU), [THU_SAU])
	la("thiếu cả hai", bs.ngay_giu_si(None, None), [])
	from vagabond import dat_banh

	d = [{"parent": "SO-SI", "delivery_date": THU_SAU}, {"parent": "SO-LE", "delivery_date": THU_SAU}]
	lich = {"SO-SI": (bs.ngay_iso(THU_NAM), bs.ngay_iso(THU_SAU))}
	la("trải dòng sỉ mỗi ngày giữ", [(x["parent"], x["delivery_date"]) for x in dat_banh.trai_ngay_giu_si(d, lich)],
		[("SO-SI", THU_NAM), ("SO-SI", THU_SAU), ("SO-LE", THU_SAU)])
	la("thứ Năm: chỉ bản thứ Năm của dòng sỉ, phiếu thường để bên gọi lọc", [(x["parent"], x["delivery_date"])
		for x in dat_banh.trai_ngay_giu_si(d, lich, THU_NAM)], [("SO-SI", THU_NAM), ("SO-LE", THU_SAU)])


@ca("v786 đổi sang ngày làm (THUẦN): chỉ dòng đơn sỉ đổi ngày; lọc khoảng [tu, den) theo ngày đã đổi")
def _doi_loc():
	from vagabond import dat_banh

	dong = [{"parent": "SO-SI", "delivery_date": THU_SAU, "qty": 30}, {"parent": "SO-LE", "delivery_date": THU_SAU, "qty": 2}]
	doi = dat_banh.doi_sang_ngay_lam(dong, {"SO-SI": bs.ngay_iso(THU_NAM)})
	la("ngày giữ chỗ", [(d["parent"], d["delivery_date"]) for d in doi], [("SO-SI", THU_NAM), ("SO-LE", THU_SAU)])
	la("không sửa dòng gốc", dong[0]["delivery_date"], THU_SAU)
	la("khoảng [thứ Năm, thứ Sáu)", [d["parent"] for d in dat_banh.loc_theo_ngay(doi, THU_NAM, THU_SAU)], ["SO-SI"])
	la("đúng thứ Sáu", [d["parent"] for d in dat_banh.loc_theo_ngay(doi, THU_SAU)], ["SO-LE"])


# ------------------------------------------------------- chạm Frappe giả

def _get_all_so(ngay_lam=None, giao=THU_SAU, hang_si=30):
	"""Frappe giả cho dat_banh: một phiếu lẻ giao thứ Sáu 2 cái, một đơn sỉ đã chốt
	đủ tiền giao thứ Sáu 30 cái (Bếp chưa xếp hay đã xếp `ngay_lam`)."""
	def get_all(dt, filters=None, pluck=None, fields=None, **k):
		f = filters or {}
		if dt == "Sales Order" and pluck and "vgb_si_ma" in f:
			return [n for n in f["name"][1] if n == "SO-SI"]
		if dt == "Sales Order" and fields:
			return [_fr._dict(name="SO-SI", delivery_date=giao, vgb_si_ngay_muon=giao, vgb_si_ngay_xn=giao,
				vgb_si_ngay_lam=ngay_lam)] if "SO-SI" in f["name"][1] else []
		if dt == "Sales Order":
			return ["SO-LE", "SO-SI"]
		if dt == "Sales Order Item":
			ra = [_fr._dict(name="i-" + p, parent=p, item_code=CRO, delivery_date=giao, qty=q, delivered_qty=0)
				for p, q in (("SO-LE", 2), ("SO-SI", hang_si)) if p in f["parent"][1]]
			if "delivery_date" in f:
				ra = [r for r in ra if str(r.delivery_date) == f["delivery_date"]]
			return ra
		return []
	return get_all


def _tom_ok(n, khoa=False):
	return {"tinh_bep": 1}


@ca("v786 Giữ chỗ chạy thật qua dat_banh.dem_giu_cho: đơn sỉ giao thứ Sáu giữ 30 từ thứ Năm (ngày làm) tới thứ Sáu; trước ngày làm không giữ")
def _giu_cho():
	from vagabond import dat_banh

	with mock.patch.object(_fr, "get_all", _get_all_so()), mock.patch.object(bs, "tom_tat", _tom_ok), \
			mock.patch.object(dat_banh, "kem_da_xuat_hd", lambda ds: ds):
		tu, nam, sau = dat_banh.dem_giu_cho("2026-12-16"), dat_banh.dem_giu_cho(THU_NAM), dat_banh.dem_giu_cho(THU_SAU)
	la("thứ Tư (trước ngày làm): không giữ", tu, {})
	la("thứ Năm: 30 của đơn sỉ", nam, {CRO: 30})
	la("thứ Sáu trước khi giao: 30 sỉ + 2 lẻ", sau, {CRO: 32})
	with mock.patch.object(_fr, "get_all", _get_all_so(ngay_lam="2026-12-16")), mock.patch.object(bs, "tom_tat", _tom_ok), \
			mock.patch.object(dat_banh, "kem_da_xuat_hd", lambda ds: ds):
		la("Bếp xếp thứ Tư: thứ Tư 30", dat_banh.dem_giu_cho("2026-12-16"), {CRO: 30})
		la("Bếp xếp thứ Tư: thứ Năm vẫn giữ (bánh còn trong tủ)", dat_banh.dem_giu_cho(THU_NAM), {CRO: 30})
		la("Bếp xếp thứ Tư: thứ Ba không giữ", dat_banh.dem_giu_cho("2026-12-15"), {})


@ca("v786 Codex #730 chuỗi đủ: chốt ngày làm thứ Năm, giao thứ Sáu, chốt thứ Sáu: Bán được không lần nào cộng bánh sỉ, tồn sang thứ Bảy không còn bánh ảo")
def _chuoi_chot():
	from vagabond import dat_banh, kiem_banh

	def ban_duoc(ton, sx, don_khac, giu):
		# Đúng công thức co_the_ban của doctype Kiểm bánh ngày cho các cột dùng ở đây.
		return ton + sx - don_khac - giu
	xuat = {}

	def kem(ds):
		return [dict(d, da_xuat_hd=xuat.get(d["parent"], 0)) for d in ds]
	sis = [_fr._dict(name="SINV-SI", custom_nguon="Bán sỉ", custom_pancake_display_id=None)]
	hd = [_fr._dict(parent="SINV-SI", item_code=CRO, qty=30, sales_order="SO-SI")]

	def get_all(dt, filters=None, fields=None, **k):
		if dt == "Sales Invoice Item":
			return hd
		return _get_all_so(hang_si=30)(dt, filters=filters, fields=fields, **k)
	with mock.patch.object(_fr, "get_all", get_all), mock.patch.object(bs, "tom_tat", _tom_ok), \
			mock.patch.object(dat_banh, "kem_da_xuat_hd", kem):
		# Thứ Năm: Bếp làm 30 cho sỉ, chưa giao.
		giu_nam = dat_banh.dem_giu_cho(THU_NAM).get(CRO, 0)
		with mock.patch.object(_fr.db, "sql", lambda *a, **k: []):
			khac_nam = kiem_banh._dem_don_khac(THU_NAM)[0].get(CRO, 0)
		la("thứ Năm: Bán được 0 (30 làm cho sỉ)", ban_duoc(0, 30, khac_nam, giu_nam), 0)
		ton_sau = 30 - kiem_banh.so_roi_tu(0, 0, khac_nam, 0)
		la("chốt thứ Năm: 30 bánh còn trong tủ sang thứ Sáu", ton_sau, 30)
		# Thứ Sáu sáng, chưa giao: phiếu lẻ 2 cũng giữ.
		giu_sang = dat_banh.dem_giu_cho(THU_SAU).get(CRO, 0)
		la("thứ Sáu chưa giao: Bán được không cộng bánh sỉ", ban_duoc(ton_sau, 0, 0, giu_sang - 2), 0)
		# Giao xong: hoá đơn 30, Giữ chỗ nhả, Kênh khác trừ.
		xuat["SO-SI"] = 30
		giu_chieu = dat_banh.dem_giu_cho(THU_SAU).get(CRO, 0)
		with mock.patch.object(_fr.db, "sql", lambda *a, **k: sis):
			khac_sau = kiem_banh._dem_don_khac(THU_SAU)[0].get(CRO, 0)
	la("giao xong: Giữ chỗ thứ Sáu còn phiếu lẻ 2", giu_chieu, 2)
	la("giao xong: Kênh khác thứ Sáu 30", khac_sau, 30)
	la("giao xong: Bán được thứ Sáu vẫn 0 (không trừ hai lần)", ban_duoc(ton_sau, 0, khac_sau, giu_chieu - 2), 0)
	la("chốt thứ Sáu: tồn sang thứ Bảy 0, không bánh ảo", ton_sau - kiem_banh.so_roi_tu(0, 0, khac_sau, 0), 0)


@ca("v786 suất Refill chạy thật qua dat_banh.dong_tieu_thu: đơn sỉ giao thứ Sáu ăn suất thứ Năm; khoảng tới thứ Năm vẫn đọc được đơn giao sau khoảng")
def _refill():
	from vagabond import dat_banh, refill

	hang = [dict(name="i-SO-LE", parent="SO-LE", item_code=CRO, delivery_date=THU_SAU, qty=2, delivered_qty=0, trang_thai="To Deliver and Bill"),
		dict(name="i-SO-SI", parent="SO-SI", item_code=CRO, delivery_date=THU_SAU, qty=30, delivered_qty=0, trang_thai="To Deliver and Bill")]
	hoi = []

	def sql(q, a=None, **k):
		hoi.append(a)
		return [dict(h) for h in hang if a[0] <= h["delivery_date"] < a[1]]
	with mock.patch.object(_fr.db, "sql", sql), mock.patch.object(_fr, "get_all", _get_all_so()), \
			mock.patch.object(bs, "tom_tat", _tom_ok), mock.patch.object(dat_banh, "kem_da_xuat_hd", lambda ds: ds):
		dong = dat_banh.dong_tieu_thu(THU_NAM, THU_SAU)
		ca_hai = dat_banh.dong_tieu_thu(THU_NAM, "2026-12-19")
	la("đọc rộng thêm 7 ngày", hoi[0], (THU_NAM, "2026-12-25"))
	la("khoảng [thứ Năm, thứ Sáu): chỉ đơn sỉ, ở thứ Năm", refill.tieu_thu_phieu_dat(dong, ("BAWC",)), {THU_NAM: {CRO: 30}})
	la("tới hết thứ Sáu: sỉ thứ Năm, lẻ thứ Sáu", refill.tieu_thu_phieu_dat(ca_hai, ("BAWC",)), {THU_NAM: {CRO: 30}, THU_SAU: {CRO: 2}})


class _So:
	"""Một đơn sỉ giả đã chốt giao thứ Sáu, đủ tiền."""

	def __init__(self, tt="cho_giao", lam=None, giao=THU_SAU):
		self.o = {"vgb_si_ngay_muon": giao, "vgb_si_ngay_xn": giao, "vgb_si_ngay_dong_y": None, "delivery_date": giao,
			"vgb_si_ngay_lam": lam}
		self.tt, self.do, self.cmt = tt, [], []

	def t(self, n=None, khoa=False):
		hen = bs.ngay_dang_hen(self.o["vgb_si_ngay_muon"], self.o["vgb_si_ngay_xn"], self.o["delivery_date"])
		lich, nhan = bs.xet_lich(self.o["vgb_si_ngay_muon"], self.o["vgb_si_ngay_xn"], self.o["vgb_si_ngay_dong_y"])
		return {"name": "SO-SI", "ma": "BSI26120001", "khach": "Quán Giả", "trang_thai": self.tt,
			"nhan": dict(bs.TRANG_THAI)[self.tt], "lich": lich, "lich_nhan": nhan, "ngay_muon": str(self.o["vgb_si_ngay_muon"]),
			"ngay_xn": str(self.o["vgb_si_ngay_xn"] or ""), "ngay_hen": str(hen), "ngay": str(self.o["delivery_date"]),
			"ngay_lam": str(bs.ngay_lam_tinh(self.o["vgb_si_ngay_lam"], hen) or ""),
			"lam_da_xep": 1 if self.o["vgb_si_ngay_lam"] else 0, "ghi_chu": "", "tinh_bep": 1, "dong": []}

	def chay(self, ham, *a, vai=("Manufacturing User",), them=()):
		def set_value(dt, ten, k, v=None, update_modified=True):
			self.o[k] = v
		ps = [mock.patch.object(bs, "tom_tat", self.t), mock.patch.object(bs, "_khoa_don", lambda n: None),
			# v1102: vận đơn của đơn sỉ có ca riêng (thu_si_van_don_1102, cả bench).
			mock.patch.object(bs.si_van_don, "dong_bo_kem", lambda n: ""),
			mock.patch.object(bs, "_hom_nay", lambda: HOM_NAY),
			mock.patch.object(bs, "_do_lai_giu_cho", lambda *n: self.do.append(sorted(str(x) for x in n if x))),
			mock.patch.object(_fr, "get_roles", lambda *x: list(vai)), mock.patch.object(_fr.db, "set_value", set_value),
			mock.patch.object(_fr.db, "sql", lambda *x, **k: []),
			mock.patch.object(_fr.db, "get_value", lambda dt, n, k=None, **kw: self.o.get(k) if isinstance(k, str) else None),
			mock.patch.object(_fr, "get_doc", lambda *x, **k: _fr._dict(add_comment=lambda *y: self.cmt.append(y[1]))),
			mock.patch.object(_fr.db, "commit", lambda: None)] + list(them)
		for p in ps:
			p.start()
		try:
			return ham(*a)
		finally:
			for p in reversed(ps):
				p.stop()


@ca("v786 Bếp xếp ngày làm chạy thật: lưu ô ngày làm, ngày giao giữ nguyên, đo lại Giữ chỗ cả ngày cũ lẫn mới, ghi vết; qua cửa Kiểm bánh cũng vậy")
def _xep():
	so = _So()
	r = so.chay(bs.xep_ngay_lam, "SO-SI", "2026-12-16")
	la("ô ngày làm", so.o["vgb_si_ngay_lam"], "2026-12-16")
	la("ngày giao giữ nguyên", (so.o["delivery_date"], so.o["vgb_si_ngay_xn"]), (THU_SAU, THU_SAU))
	la("đơn trả về cho Bếp", (r["don"]["ngay_lam"], r["don"]["lam_da_xep"], r["don"]["ngay_hen"]), ("2026-12-16", 1, THU_SAU))
	dung("không lọt tiền", "tong" not in r["don"] and "con_lai" not in r["don"])
	la("đo lại mọi ngày giữ cũ và mới", so.do, [["2026-12-16", THU_NAM, THU_SAU]])
	dung("ghi vết", any("Bếp xếp ngày làm 16/12/2026 (giao 18/12/2026)" in c for c in so.cmt))
	from vagabond import kiem_banh

	so2 = _So()
	so2.chay(kiem_banh.xep_ngay_lam_si, "SO-SI", THU_SAU, vai=("Sales User",))
	la("cửa Kiểm bánh, Sales xếp làm đúng ngày giao", so2.o["vgb_si_ngay_lam"], THU_SAU)
	la("dời ngày làm muộn hơn: đo lại cả thứ Năm để nhả số giữ cũ", so2.do, [[THU_NAM, THU_SAU]])


@ca("v786 Bếp xếp ngày làm bị chặn: sau ngày giao, ngày đã qua, đơn đã giao, đơn đã huỷ, vai không có quyền; không ghi gì")
def _xep_chan():
	for nhan, so, ngay, vai in (("sau ngày giao", _So(), "2026-12-19", None), ("ngày đã qua", _So(), "2026-12-10", None),
			("đã giao", _So(tt="da_giao"), THU_NAM, None), ("đã huỷ", _So(tt="da_huy"), THU_NAM, None),
			("vai khách web", _So(), THU_NAM, ("Website User",))):
		nem(nhan, lambda: so.chay(bs.xep_ngay_lam, "SO-SI", ngay, vai=vai or ("Manufacturing User",)), Exception)
		la(nhan + ": không ghi", (so.o["vgb_si_ngay_lam"], so.do), (None, []))


@ca("v786 Sales dời ngày giao: ngày làm Bếp xếp theo ngày cũ hết hiệu lực (về trước ngày giao mới 1 ngày); đo lại cả ngày làm cũ và mới")
def _sales_doi():
	so = _So(lam="2026-12-16")
	so.chay(bs.xep_lich, "SO-SI", "2026-12-22", vai=("Sales User",))
	la("ô ngày làm xoá", so.o["vgb_si_ngay_lam"], None)
	la("ngày làm mới là thứ Hai 21/12", so.t()["ngay_lam"], "2026-12-21")
	dung("đo lại ngày làm cũ 16/12 và mới 21/12", so.do and "2026-12-16" in so.do[0] and "2026-12-21" in so.do[0])
	so2 = _So(lam="2026-12-16")
	so2.chay(bs.xep_lich, "SO-SI", HOM_NAY, vai=("Sales User",))
	la("Sales chốt giao hôm nay: làm hôm nay", so2.o["vgb_si_ngay_lam"], HOM_NAY)


@ca("v786 hook phiếu đặt: lưu đơn sỉ thì đo lại cả ngày làm, không chỉ ngày giao; phiếu thường như cũ")
def _hook_ngay():
	from vagabond import dat_banh

	class _Doc(dict):
		pass
	si = _Doc(items=[{"item_code": CRO, "delivery_date": THU_SAU}], vgb_si_ma="BSI26120001", vgb_si_ngay_muon=THU_SAU,
		vgb_si_ngay_xn=THU_SAU, delivery_date=THU_SAU, vgb_si_ngay_lam=None)
	la("đơn sỉ: thứ Sáu và thứ Năm", sorted(dat_banh.ngay_nhan_cua(si)), [THU_NAM, THU_SAU])
	si["vgb_si_ngay_lam"] = "2026-12-16"
	la("Bếp xếp thứ Tư: đo cả thứ Tư, Năm, Sáu", sorted(dat_banh.ngay_nhan_cua(si)), ["2026-12-16", THU_NAM, THU_SAU])
	le = _Doc(items=[{"item_code": CRO, "delivery_date": THU_SAU}])
	la("phiếu thường: thứ Sáu", dat_banh.ngay_nhan_cua(le), [THU_SAU])


@ca("v786 Custom Field Ngày làm: có insert_after, chỉ đọc, không chép khi nhân bản")
def _truong():
	f = [x for x in bs.TRUONG_MOI["Sales Order"] if x["fieldname"] == "vgb_si_ngay_lam"]
	la("có một ô", len(f), 1)
	la("thuộc tính", (f[0]["fieldtype"], f[0]["insert_after"], f[0]["read_only"], f[0]["no_copy"]),
		("Date", "vgb_si_ngay_dong_y", 1, 1))


@ca("v786 góp ý #730: Sales lưu lại ĐÚNG ngày giao cũ thì giữ ngày Bếp đã xếp (thứ Tư), lưu hai lần vẫn vậy; ngày giao đổi thật thì mới đặt lại")
def _sales_luu_lai():
	so = _So(lam="2026-12-16")
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",))
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",))
	la("giữ thứ Tư", (so.o["vgb_si_ngay_lam"], so.t()["ngay_lam"]), ("2026-12-16", "2026-12-16"))
	la("không chuyển số giữ sang thứ Năm: mọi lần đo vẫn gồm thứ Tư", [("2026-12-16" in d) for d in so.do], [True, True])
	so.chay(bs.xep_lich, "SO-SI", "2026-12-22", vai=("Sales User",))
	la("đổi thật: đặt lại", so.o["vgb_si_ngay_lam"], None)


def _dong_y(so, ngay):
	"""Khách bấm Đồng ý trong tài khoản: đúng chuỗi dong_y_lich, phiếu đặt giả."""
	kh = _fr._dict(name="SI00012")

	def gv(dt, n, k=None, **kw):
		return "SO-SI" if isinstance(n, dict) else so.o.get(k)
	return so.chay(bs.dong_y_lich, "BSI26120001", ngay, vai=("Website User",), them=(
		mock.patch.object(bs, "_khach_phien", lambda: (kh, "")), mock.patch.object(bs, "_khong_cache", lambda: None),
		mock.patch.object(bs, "_doi_ngay_giao", lambda n, d: so.o.__setitem__("delivery_date", str(d))),
		mock.patch.object(_fr.db, "get_value", gv)))


@ca("v786 góp ý #730: Bếp xếp ngày làm cho chính ngày Sales đề xuất; khách đồng ý thì giữ ngày đó; trước khi đồng ý chưa tính giữ chỗ")
def _dong_y_giu():
	so = _So(giao=THU_SAU)
	so.chay(bs.xep_lich, "SO-SI", "2026-12-21", vai=("Sales User",))
	la("Sales đề xuất 21/12: chờ khách, ngày làm mặc định 20/12", (so.t()["lich"], so.t()["ngay_lam"]), ("cho_khach", "2026-12-20"))
	so.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU)
	la("Bếp xếp 18/12 cho đề xuất 21/12", so.o["vgb_si_ngay_lam"], THU_SAU)
	la("trước khi đồng ý: không tính vào Bếp", bs.tinh_vao_bep(so.t()["lich"], so.tt), False)
	_dong_y(so, "2026-12-21")
	la("đồng ý: đã chốt, giữ ngày Bếp xếp", (so.t()["lich"], so.o["vgb_si_ngay_lam"], so.t()["ngay_hen"]), ("da_chot", THU_SAU, "2026-12-21"))


@ca("v786 góp ý #730: Sales đề xuất ngày khác rồi quay lại ngày khách muốn: ngày làm đặt lại, lời đồng ý cũ không dùng lại")
def _de_xuat_quay_lai():
	so = _So(lam="2026-12-16")
	so.chay(bs.xep_lich, "SO-SI", "2026-12-21", vai=("Sales User",))
	la("đề xuất ngày khác: đặt lại", so.o["vgb_si_ngay_lam"], None)
	so.chay(bs.xep_ngay_lam, "SO-SI", "2026-12-19")
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",))
	la("quay lại ngày khách muốn: đã chốt, ngày làm theo ngày giao mới", (so.t()["lich"], so.o["vgb_si_ngay_lam"], so.t()["ngay_lam"]),
		("da_chot", None, THU_NAM))
	so.chay(bs.xep_lich, "SO-SI", "2026-12-21", vai=("Sales User",))
	la("đề xuất lại 21/12: chờ khách đồng ý lần nữa", so.t()["lich"], "cho_khach")
