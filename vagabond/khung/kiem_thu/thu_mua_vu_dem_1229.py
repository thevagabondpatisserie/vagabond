# -*- coding: utf-8 -*-
"""v1229 Đếm bánh mùa cuối ngày: số đếm trừ đúng đơn chưa giao, không trừ hai lần, đơn đổi thì tính lại.

Bẫy đã gặp ở bản thiết kế: trừ luôn đơn ngày mai vào số đếm thì lịch theo ngày trừ thêm lần nữa; lưu sẵn kết
quả đã trừ thì khách huỷ hay dời ngày là số sai mà không ai biết. Dữ liệu giả."""

import copy
import json

from vagabond import mua_vu as M, mua_vu_dem_thuan as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

D, MAI, MOT = "2026-12-20", "2026-12-21", "2026-12-22"
MOC, DEM = "2026-12-20 20:55:00", "2026-12-20 21:00:00"
DM = [{"ma_hop": "HOP", "ma_banh": "LE", "so_luong": 2}]


def _don(ma, ngay, sl, tao="2026-12-10 09:00:00", tt=1, bill=0, mon="B"):
	return {"id": ma, "tao": tao, "tt": tt, "ngay": ngay, "mon": {mon: sl} if isinstance(mon, str) else mon, "bill": bill}


def _con(dem, don, giu, ma="B", dm=(), doi=(), them=None):
	"""Số còn bán cả mùa: tồn đầu ngày mai rồi cuốn hết mùa, đúng đường bản ghi mùa đi."""
	dm, doi = list(dm), list(doi)
	dau = T.ton_sang_mai(dem, D, ma, don, giu, MOC, DEM, dm, doi)
	cam = {}
	for x in don:
		for m, sl in x["mon"].items():
			o = cam.setdefault((m, x["ngay"]), {"da_dat": 0})
			o["da_dat"] += sl
	return M.cuon_ton_theo_ngay([D, MAI, MOT], {ma: 999}, them or {}, cam, dm, {(ma, MAI): dau}, doi)[MOT][ma]["co_the_ban"]


@ca("v1229 đếm 100, 10 cái quá hẹn chưa giao, 20 cái giao mai: còn bán 70, và mọi cách đơn đổi sau đó đều ra đúng")
def _():
	cu, mai = _don("CU", "2026-12-19", 10), _don("MAI", MAI, 20)
	giu = {"CU", "MAI"}
	la("trừ đúng một lần", _con(100, [cu, mai], giu), 70)
	la("đơn 20 dời sang ngày sau nữa", _con(100, [cu, dict(mai, ngay=MOT)], giu), 70)
	la("đơn 20 dời về hôm nay", _con(100, [cu, dict(mai, ngay=D)], giu), 70)
	la("khách huỷ đơn 20", _con(100, [cu], giu), 90)
	la("đơn quá hẹn dời sang mai", _con(100, [dict(cu, ngay=MAI), mai], giu), 70)
	la("huỷ riêng đơn quá hẹn", _con(100, [mai], giu), 80)
	la("đơn quá hẹn giao xong sau lúc đếm", _con(100, [dict(cu, tt=3), mai], giu), 70)
	la("tính lại lần hai không đổi", _con(100, [cu, mai], giu), 70)


@ca("v1229 đơn mới, giao sớm, đơn đã giao trước lúc đếm")
def _():
	da_di = _don("DI", D, 5, tt=3)
	la("đã giao trước lúc đếm thì không trừ", _con(100, [da_di], set()), 100)
	la("khách đặt thêm sau lúc đếm, lấy luôn hôm nay", _con(100, [_don("MOI", D, 4, tao="2026-12-20 21:10:00")], set()), 96)
	la("khách đặt mới sau lúc đếm, lấy mai", _con(100, [_don("MOI", MAI, 4, tao="2026-12-20 21:10:00")], set()), 96)
	la("đơn hẹn mai mà đã giao sớm trước lúc đếm: bánh không còn trong số đếm, không trừ nữa", _con(80, [_don("SOM", MAI, 20, tt=3)], set()), 80)
	la("bill quầy lập giữa lần đọc đơn và lúc đếm: bánh đã đi rồi", _con(100, [_don("HD1", D, 3, tao="2026-12-20 20:58:00", bill=1)], set()), 100)
	la("bill quầy sau lúc đếm", _con(100, [_don("HD2", D, 3, tao="2026-12-20 21:05:00", bill=1)], set()), 97)
	la("bếp làm thêm ngày mai thì cộng", _con(100, [], set(), them={("B", MAI): 30}), 130)
	la("đếm được 0 là 0", _con(0, [], set()), 0)


@ca("v1229 hộp đang giữ thì trừ luôn ruột bên trong một lần, đúng ruột đã khai đổi")
def _():
	cu, mai = _don("CU", "2026-12-19", 3, mon="HOP"), _don("MAI", MAI, 5, mon="HOP")
	giu = {"CU", "MAI"}
	la("ruột: 100 trừ 3 hộp cũ và 5 hộp mai, mỗi hộp 2 cái", _con(100, [cu, mai], giu, ma="LE", dm=DM), 84)
	la("hộp: trừ theo số hộp", _con(50, [cu, mai], giu, ma="HOP", dm=DM), 42)
	doi = [{"ngay": "2026-12-19", "ma_hop": "HOP", "so_hop": 9, "ma_banh_bot": "LE", "sl_bot": 1, "ma_banh_them": "KH", "sl_them": 1}]
	la("ngày 19 khai đổi 9 hộp mà chỉ còn giữ 3 hộp: chỉ chỉnh 3 hộp", _con(100, [cu, mai], giu, ma="LE", dm=DM, doi=doi), 87)
	la("ruột thay vào bị trừ", _con(40, [cu, mai], giu, ma="KH", dm=DM, doi=doi), 37)
	la("hộp dời sang mai", _con(100, [dict(cu, ngay=MAI), mai], giu, ma="LE", dm=DM), 84)


@ca("v1229 đơn nào còn giữ bánh lúc đếm: đã nhận, quá hẹn lâu, chưa có vận đơn, bill quầy")
def _():
	don = [_don("CHUA", D, 1), _don("NHAN", D, 1, tt=3), _don("GUI", D, 1, tt=2), _don("LAU", "2026-12-10", 1), _don("QUA", "2026-12-18", 1), _don("MAI", MAI, 1),
		_don("HD", D, 1, bill=1), _don("HDM", MAI, 1, bill=1), _don("CHO", D, 1, tt=0)]
	vd = {"MAI": {"roi": 1}}
	giu = T.chua_roi(don, vd, D, "2026-12-17", lambda v, tt: bool(v) or tt in (2, 3))
	la("còn giữ", sorted(giu), ["CHO", "CHUA", "HDM", "QUA"])
	la("trong tủ phải có thêm chừng này của khách", T.so_giu(don, giu, [], []), {"B": 4})
	ds = json.dumps([T.don_goi(x) for x in don])
	la("cất rồi đọc lại y nguyên", T.don_mo(ds), don)
	la("cất hỏng là chưa biết, không phải không có đơn", (T.don_mo(""), T.don_mo("{"), T.don_mo("[]")), (None, None, []))
	la("dòng chốt tay kiểu cũ không có danh sách", (T.doc_giu(None), T.doc_giu("[]")), (None, set()))


@ca("v1229 báo đang thừa chỉ khi đủ 7 ngày thật sự mở bán, chia đúng những ngày đó")
def _():
	mo = ["2026-12-%02d" % n for n in range(10, 17)]
	dat = {n: 4 for n in mo}
	la("nhịp", T.nhip_ban(dat, mo), 4.0)
	la("mới 6 ngày mở bán thì chưa biết", T.nhip_ban(dat, mo[:6]), None)
	la("ngày hết hàng không kéo nhịp xuống", T.nhip_ban(dict(dat, **{"2026-12-17": 0}), mo), 4.0)
	la("còn 100, bán 4 cái một ngày, còn 5 ngày: thừa 80", T.du_kien_thua(100, 4.0, 5), 80)
	la("còn ít thì không báo", T.du_kien_thua(25, 4.0, 5), 0)
	la("thừa dưới một phần năm thì không báo", T.du_kien_thua(200, 34.0, 5), 0)
	la("chưa đủ dữ liệu thì không báo", T.du_kien_thua(100, None, 5), 0)


@ca("v1229 số đếm đã cũ: chưa đếm, bếp ghi thêm, hay quá hai ngày")
def _():
	la("chưa đếm", T.dem_cu("", 0, 0, D, 0), "chưa đếm lần nào")
	dung("bếp ghi thêm", "30 cái" in T.dem_cu(D, 100, 130, D, 0))
	la("một ngày còn tốt", T.dem_cu(D, 100, 100, MAI, 1), "")
	dung("hai ngày", "2 ngày" in T.dem_cu(D, 100, 100, MOT, 2))


@ca("v1229 nhắc bán lố đi theo số đếm: phần chỉnh cộng vào, không tính lại từ sản lượng")
def _():
	dong = [{"ma_hang": "B", "san_xuat": 100, "da_dat": 60, "bu_dem": -35}]
	la("còn 5, bán thêm 6 là lố 1", M.con_sau_khi_them(dong, [], "B", 6), (-1, [("B", -1)]))
	la("bán thêm 5 thì vừa hết", M.con_sau_khi_them(dong, [], "B", 5), (0, []))


class _Dong(dict):
	"""Dòng bảng con: gán bằng dấu chấm rồi đọc bằng .get() phải ra số vừa gán, như Document thật."""
	def __getattr__(self, k):
		try:
			return self[k]
		except KeyError:
			raise AttributeError(k)

	def __setattr__(self, k, v):
		self[k] = v


class _Mua(dict):
	"""Bản ghi mùa giả, đủ cho mua_vu_dem.luu: một món, máy đang còn bán 70, khách đang giữ 30."""
	goc = 70

	def __init__(self):
		import frappe
		super().__init__(don_mua=json.dumps({"don": [T.don_goi(_don("CU", "2026-12-19", 10)), T.don_goi(_don("MAI", MAI, 20))]}), don_doc_luc=MOC, chot_ton=[])
		self.name, self.flags, self.tu_ngay, self.den_ngay = "MUA", frappe._dict(), "2026-12-01", "2026-12-24"
		self.don_doc_luc, self.dong = MOC, [_Dong(ma_hang="B", ten_banh="Bánh B", san_xuat=100, nha_in_giao=0, co_the_ban=70, don_khac=0)]

	chot_ton = property(lambda self: self["chot_ton"])

	def append(self, bang, dong):
		self[bang].append(_Dong(dict({"ghi_chu": "", "chot_boi": "", "dem_ngay": "", "dem_tu": 0, "dem_quay": 0, "cho_chot": 0}, **dong)))

	def remove(self, x):
		self["chot_ton"][:] = [y for y in self["chot_ton"] if y is not x]

	def save(self, **k):
		hl = [x for x in self["chot_ton"] if not x.cho_chot and x.ap_mua]
		assert len(hl) < 2, "hai dòng cùng có hiệu lực"
		self.dong[0].co_the_ban = hl[0].so_luong - 20 if hl else self.goc

	@property
	def web(self):
		return self.dong[0].co_the_ban


def _dem_gia(ham):
	"""Chạy luu thật trên mùa giả. ham(mùa, lưu, đặt vai, dòng đang xem). Lưu trả các món bị hỏi lại."""
	import datetime
	import sys
	import types
	import unittest.mock as um

	import frappe

	from vagabond import mua_vu_dem as MD

	doc, ql = _Mua(), [False]
	ngay = lambda v=None: datetime.date.fromisoformat(str(v)[:10]) if v else datetime.date.fromisoformat(D)

	def nem(cau, *a, **k):
		raise ValueError(cau)
	with um.patch.object(MD, "getdate", ngay), um.patch.object(MD, "now_datetime", lambda: datetime.datetime.fromisoformat(DEM)), um.patch.object(M, "mua_dang_chay", lambda *a: ["MUA"]), \
			um.patch.object(frappe, "get_doc", lambda *a, **k: doc, create=True), um.patch.object(frappe, "throw", nem, create=True), \
			um.patch.object(frappe, "session", frappe._dict(user="nguoi"), create=True), um.patch.object(MD, "_so_quay", lambda *a: ({}, {})), um.patch.object(MD, "_bill_nay", lambda d: []), \
			um.patch.object(MD, "_van_don", lambda ds: {}), um.patch.object(MD, "sx_toi", lambda d, n: {"B": d.dong[0].san_xuat}), um.patch.object(MD, "la_quan_ly", lambda: ql[0]), \
			um.patch.object(M, "_ban_ghi_mua", lambda m: doc), um.patch.object(M, "bang_ngay", lambda *a: {}), um.patch.object(M, "getdate", ngay), um.patch.object(M, "now_datetime", lambda: DEM), \
			um.patch.object(frappe, "PermissionError", ValueError, create=True), um.patch.dict(sys.modules, {"vagabond.ban_hang": types.SimpleNamespace(_kiem_quyen=lambda *a: None)}), um.patch.object(frappe, "db", um.Mock(), create=True):
		doc.mo = lambda so, go=0, ngay=MAI: M.dat_ton_dau("MUA", ngay, "B", so, go)
		ham(doc, lambda n, chac=(): [h["ma"] for h in MD.luu(D, {"B": n}, chac)[1]], lambda v: ql.__setitem__(0, v), lambda: MD._dong_dem(doc, "B", D))


@ca("v1368 lưu số đếm là vào số ngay dù lệch, không ai phải nhận; đếm lại thì thay lần trước và vẫn so với số máy gốc")
def _():
	def chay(doc, luu, vai, dang):
		la("đếm lệch, không bị hỏi", luu(90), [])
		la("web theo số đếm ngay", (doc.web, dang().dem_may, dang().cho_chot), (60, 100, 0))
		for n, web in ((110, 80), (105, 75), (105, 75)):
			luu(n)
			la("đếm lại %d: thay lần trước, số máy vẫn 100" % n, (doc.web, len(doc.chot_ton), dang().dem_tu, dang().dem_may), (web, 1, n, 100))
		luu(None)
		la("bỏ lần đếm thì về số máy", (doc.web, len(doc.chot_ton)), (70, 0))
	_dem_gia(chay)


@ca("v1368 lệch hẳn: chưa ghi, hỏi lại người đếm; đáp đúng thì vào luôn; không hỏi khi lệch thường hay lần đếm đầu")
def _():
	la("mốc", [T.lech_han(*x) for x in ((0, 425), (0, 10), (0, 9), (1, 10), (42, 425), (43, 425), (50, 5), (49, 5), (10, 0), (9, 0), (10, -30), (400, 425))],
		[True, True, False, False, True, False, True, False, True, False, True, False])

	def chay(doc, luu, vai, dang):
		la("đếm 0 mà máy còn 100: hỏi", luu(0), ["B"])
		la("chưa ghi gì", (doc.web, doc.chot_ton), (70, []))
		luu(90)
		la("gõ dư một số 0: hỏi", luu(1000), ["B"])
		la("số đếm trước còn nguyên", (doc.web, dang().dem_tu), (60, 90))
		la("đáp đúng thì vào luôn", (luu(0, ("B",)), doc.web, dang().dem_tu, dang().cho_chot), ([], -30, 0, 0))
		la("sửa lại số thường không bị hỏi nữa", (luu(95), doc.web, dang().dem_may), ([], 65, 100))
	_dem_gia(chay)


@ca("v1418 hộp quà không nằm trong tấm đếm: ghi 0 hàng loạt cũng KHÔNG đóng web, không giữ Ra ca; bánh lẻ giữ luật cũ")
def _():
	import unittest.mock as um

	from vagabond import mua_vu_dem as MD

	def chay(doc, luu, vai, dang):
		la("bánh lẻ đếm 0 vẫn bị hỏi", MD.luu(D, {"B": 0})[1], [{"ma": "B", "ten": "Bánh B", "dem": 0}])
		la("bánh lẻ phải đếm", MD.ma_dem(doc, MD.cac_hop(doc)), {"B"})
		doc["dinh_muc"] = [_Dong(ma_hop="B", ma_banh="RUOT", so_luong=9)]
		doc["dinh_muc"][0].as_dict = lambda: {"ma_hop": "B", "ma_banh": "RUOT", "so_luong": 9}
		la("hộp không phải đếm", MD.ma_dem(doc, MD.cac_hop(doc)), set())
		with um.patch.object(MD, "mua_nay", lambda n: [doc]):
			la("không giữ Ra ca vì hộp, tấm đếm không có hộp", (MD.con_phai_dem(D), MD.phieu(D), MD.hop_nay(D)), (([], []), {}, {"B"}))
		la("màn cũ gửi lên số 0: không ghi, web giữ nguyên", (MD.luu(D, {"B": 0}, ("B",)), doc.web, doc.chot_ton), ((set(), []), 70, []))
		doc.append("chot_ton", {"ma_hang": "B", "ngay": D, "dem_ngay": "2026-12-19", "so_luong": 0, "ap_mua": 1, "cho_chot": 1})
		la("lần đếm cũ của hộp cũng không kéo hộp vào lại", MD.ma_dem(doc, MD.cac_hop(doc)), set())
	_dem_gia(chay)


@ca("v1418 hai mùa trùng ngày cùng có một hộp, chỉ một mùa khai là hộp: KHÔNG mùa nào đếm, giữ Ra ca hay ghi 0 cho hộp đó; bánh lẻ vẫn ghi (QA #1515)")
def _():
	import unittest.mock as um

	import frappe

	from vagabond import mua_vu_dem as MD

	def chay(a, luu, vai, dang):
		dm = _Dong(ma_hop="HOP", ma_banh="RUOT", so_luong=9)
		dm.as_dict = lambda: {"ma_hop": "HOP", "ma_banh": "RUOT", "so_luong": 9}
		hop = lambda n: _Dong(ma_hang="HOP", ten_banh="Hộp thử", san_xuat=n, nha_in_giao=0, co_the_ban=n, don_khac=0)
		b = _Mua()
		a.name, b.name, a["dinh_muc"], a.dong = "MUA-A", "MUA-B", [dm], [hop(400)]
		b.dong.append(hop(5))
		b.dong[0]["hinh"] = ""
		for thu_tu in (["MUA-A", "MUA-B"], ["MUA-B", "MUA-A"]):
			b["chot_ton"][:] = []
			with um.patch.object(M, "mua_dang_chay", lambda *x: thu_tu), um.patch.object(frappe, "get_doc", lambda dt, ten, **k: {"MUA-A": a, "MUA-B": b}[ten]), \
					um.patch.object(MD, "sx_toi", lambda d, n: {x.ma_hang: x.san_xuat for x in d.dong}):
				la("chỉ bánh lẻ phải đếm, thứ tự %s" % thu_tu, (MD.con_phai_dem(D), sorted(MD.phieu(D))), ((["B"], []), ["B"]))
				la("màn cũ gửi hộp 0 kèm bánh lẻ: chỉ bánh lẻ được ghi", MD.luu(D, {"HOP": 0, "B": 90}, ("HOP", "B")), ({"B"}, []))
				la("hộp không có dòng chốt tồn ở cả hai mùa", ([x.ma_hang for x in a.chot_ton], [x.ma_hang for x in b.chot_ton]), ([], ["B"]))
	_dem_gia(chay)


@ca("v1368 bản vá: số đang chờ nhận cho vào luôn, lệch hẳn thì để nguyên chờ đếm lại")
def _():
	from vagabond import mua_vu_dem as MD

	def chay(doc, luu, vai, dang):
		for n, nhan, web in ((90, ["B"], 60), (0, [], 70)):
			luu(n, ("B",))
			dang().cho_chot = 1
			doc.save()
			la("đang chờ thì web theo số máy", doc.web, 70)
			la("đếm %d" % n, (MD.nhan_so_cho(doc), doc.web, dang().cho_chot), (nhan, web, int(not nhan)))
			la("chạy lại không đổi", (MD.nhan_so_cho(doc), doc.web), ([], web))
		luu(80)
		la("đếm lại thay dòng cũ", (doc.web, len(doc.chot_ton), dang().cho_chot), (50, 1, 0))
	_dem_gia(chay)


@ca("v1229 ô Tồn đầu mang số đếm: Sales không sửa, không gỡ được; ô khác Sales gõ thì chỉ đổi bảng ngày; quản lý sửa được; lưu ở Desk cũng bị chặn")
def _():
	def chay(doc, luu, vai, dang):
		def bi_chan(ham):
			try:
				ham()
			except ValueError as e:
				return "quản lý Sales" in str(e)
			return False
		luu(90)
		dung("không gỡ được", bi_chan(lambda: doc.mo(0, 1)))
		dung("không gõ đè được", bi_chan(lambda: doc.mo(999)))
		la("còn nguyên", (doc.web, len(doc.chot_ton)), (60, 1))
		doc.mo(999, ngay=MOT)
		la("ô chưa có số đếm: Sales gõ được, không vào số cả mùa", (doc.web, [x.ap_mua for x in doc.chot_ton]), (60, [1, 0]))
		doc.mo(0, 1, ngay=MOT)
		from vagabond import mua_vu_dem as MD
		cu = _Mua()
		cu["chot_ton"] = [copy.copy(x) for x in doc.chot_ton]
		doc.get_doc_before_save = lambda: cu
		doc.flags.vgb_dem = False
		MD.chan_sua_dem(doc)
		x = doc.chot_ton[0]
		for o, moi in (("so_luong", 999), ("cho_chot", 1), ("dem_tu", 5), ("giu", "[]"), ("ap_mua", 0), ("chot_boi", "x")):
			cu_o = getattr(x, o)
			setattr(x, o, moi)
			dung("Desk đổi riêng ô %s thì chặn" % o, bi_chan(lambda: MD.chan_sua_dem(doc)))
			setattr(x, o, cu_o)
		don = doc["don_mua"]
		doc["don_mua"] = "{}"
		dung("đổi bản đơn đã cất cũng chặn", bi_chan(lambda: MD.chan_sua_dem(doc)))
		doc["don_mua"] = don
		MD.chan_sua_dem(doc)
		giu = list(doc.chot_ton)
		doc["chot_ton"][:] = []
		dung("Desk xoá dòng thì chặn", bi_chan(lambda: MD.chan_sua_dem(doc)))
		doc.flags.vgb_dem = True
		MD.chan_sua_dem(doc)
		doc["chot_ton"][:] = giu
		vai(True)
		doc.mo(80)
		la("quản lý sửa được, vào số cả mùa", (doc.web, len(doc.chot_ton)), (60, 1))
		doc.mo(0, 1)
		la("quản lý gỡ thì về số máy", doc.web, 70)
	_dem_gia(chay)


@ca("v1270 món mùa trước chưa ai ghi số làm: lần đếm đầu là số bắt đầu, không so với số máy, không hỏi; khách huỷ hết thì vẫn còn trong tấm đếm")
def _():
	from vagabond import mua_vu_dem as MD

	def chay(doc, luu, vai, dang):
		d = doc.dong[0]
		doc.goc = d.co_the_ban = -30
		d.san_xuat, d.da_dat = 0, 30
		for n in (0, 35, 35):
			la("đếm %d không bị hỏi" % n, luu(n), [])
			k = MD._ket(dang())
			la("vào số ngay, không báo lệch", (MD._da_co_so(doc, "B"), k["lech"], k["cho"], k["dau"], len(doc.chot_ton), doc.web), (True, 0, 0, 1, 1, n - 30))
		dung("nói rõ vì sao", T.CAU_CHUA_SO in dang().dem_ghi)
		d.da_dat = 0
		la("khách huỷ hết mà còn bánh: vẫn phải đếm", (MD.ma_dem(doc, MD.cac_hop(doc)), MD._ban_het(doc, d)), ({"B"}, False))
		luu(34)
		la("vẫn lưu được lần đếm sau", dang().dem_tu, 34)
	_dem_gia(chay)
