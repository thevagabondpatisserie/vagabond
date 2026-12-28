# -*- coding: utf-8 -*-
"""v1172: nền kho. Bấm lại không ra hai phiếu, món đã kiểm kê không trừ hay cộng lần nữa, và các
danh sách việc của kho không sót phiếu. Ghi sổ thật nằm ở kiem_that/thu_kho_nen_1172.py."""
import datetime
import types
from unittest.mock import patch

import frappe

from vagabond import chong_gui_hai as cg
from vagabond import moc_dem, nhan_du, xuat_kho
from vagabond import nhan_dieu_chuyen as ndc
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tru_kho_bu_550 import A, B, Hop

MA = "g123456789-abcdef"
LUC = datetime.datetime(2026, 12, 20, 9, 0)


class D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return str(e) or type(e).__name__
	return ""


class So:
	"""Bảng phiếu giả có ràng buộc duy nhất trên mã lần gửi."""

	def __init__(self):
		self.phieu, self.lui, self.goi = [], 0, 0

	def tim(self, dt, loc, cot, as_dict=False, **k):
		return next((p for p in self.phieu if p.dt == dt and p.get(cg.O_MA) == loc[cg.O_MA]), None)

	def chay(self, viec):
		db = types.SimpleNamespace(get_value=self.tim, rollback=self._lui)
		with patch.object(frappe, "db", db), patch.object(frappe, "flags", D()), patch.object(frappe, "message_log", [], create=True), \
				patch.object(frappe, "session", types.SimpleNamespace(user="kho@example.com")):
			return viec()

	def _lui(self, **k):
		self.lui += 1

	def cua(self, song_song=False, hong=None):
		@cg.mot_lan("Stock Entry", bu=lambda ten, vao: {"kho": vao.get("kho")})
		def lap(kho=None, dong=None):
			self.goi += 1
			doc = types.SimpleNamespace(doctype="Stock Entry", o={})
			doc.set = lambda k, v: doc.o.__setitem__(k, v)
			cg.dong_dau(doc)
			p = D(dt="Stock Entry", name="P%d" % (len(self.phieu) + 1), docstatus=1, owner="kho@example.com", **doc.o)
			if song_song:
				self.phieu.append(p)
				raise ValueError("trùng mã")
			if hong:
				raise ValueError(hong)
			self.phieu.append(p)
			return {"ok": 1, "name": p.name}
		return lap


@ca("v1172 gửi lại cùng mã: trả đúng phiếu cũ, không lập phiếu thứ hai; đổi nội dung thì nêu tên phiếu cũ")
def _gui_lai():
	s = So()
	lap = s.cua()
	la("lần đầu", s.chay(lambda: lap(kho="K", dong="[1]", ma_gui=MA))["name"], "P1")
	r = s.chay(lambda: lap(kho="K", dong="[1]", ma_gui=MA))
	la("lần hai", (r["name"], r["da_co"], r["trang_thai"], r["kho"], s.goi, len(s.phieu)), ("P1", 1, "Đã ghi sổ", "K", 1, 1))
	cau = _nem(lambda: s.chay(lambda: lap(kho="K", dong="[2]", ma_gui=MA)))
	dung("nội dung khác: nêu phiếu cũ", "P1" in cau)
	la("không lập thêm", len(s.phieu), 1)
	la("mã mới thì phiếu mới", s.chay(lambda: lap(kho="K", dong="[2]", ma_gui=MA + "2"))["name"], "P2")
	s.phieu[0]["docstatus"] = 2
	dung("phiếu cũ đã huỷ: báo rõ", "đã huỷ" in _nem(lambda: s.chay(lambda: lap(kho="K", dong="[1]", ma_gui=MA))))
	s.phieu[0].update(docstatus=1, owner="khac@example.com")
	dung("mã của người khác", "người khác" in _nem(lambda: s.chay(lambda: lap(kho="K", dong="[1]", ma_gui=MA))))


@ca("v1172 hai lần gửi cùng lúc: bên thua lùi hết rồi trả phiếu của bên thắng; lỗi thật vẫn báo ra")
def _song_song():
	s = So()
	r = s.chay(lambda: s.cua(song_song=True)(kho="K", ma_gui=MA))
	la("trả phiếu bên thắng", (r["name"], r["da_co"], s.lui), ("P1", 1, 1))
	s = So()
	la("lỗi thật giữ nguyên câu", _nem(lambda: s.chay(lambda: s.cua(hong="hụt tồn")(kho="K", ma_gui=MA))), "hụt tồn")
	la("app cũ không gửi mã: chạy như trước", s.chay(lambda: s.cua()(kho="K"))["name"], "P1")
	la("và phiếu không mang mã", s.phieu[0].get(cg.O_MA), None)
	dung("mã sai dạng", "sai dạng" in _nem(lambda: s.chay(lambda: s.cua()(ma_gui="x"))))


@ca("v1172 bảy cửa lập phiếu kho đều nhận mã lần gửi, app gửi đúng bảy cửa đó")
def _bay_cua():
	import inspect
	import io
	import os

	from vagabond import nhan_hang, tiec, tra_ncc, xuat_ban, xuat_noi_bo
	cac = {"xuat_kho.luu_xuat_huy": xuat_kho.luu_xuat_huy, "xuat_kho.luu_dieu_chuyen": xuat_kho.luu_dieu_chuyen,
		"xuat_noi_bo.luu": xuat_noi_bo.luu, "xuat_ban.luu": xuat_ban.luu, "tra_ncc.luu": tra_ncc.luu,
		"nhan_hang.tao_phieu": nhan_hang.tao_phieu, "tiec.xuat_nvl": tiec.xuat_nvl}
	js = io.open(os.path.join(os.path.dirname(xuat_kho.__file__), "public/js/bep/48-ban-soan-do.js"), encoding="utf-8").read()
	khai = js.split("var SD_GUI = {")[1].split("};")[0]
	for ten, ham in cac.items():
		dung(ten, "ma_gui" in inspect.signature(ham).parameters)
		dung("app: " + ten, "'vagabond.%s'" % ten in khai)
	la("không khai cửa chưa bọc", khai.count("'vagabond."), 7)


@ca("v1172 mốc đếm: đếm sau lúc hàng đi mới tính là đã gồm; giờ bán lấy theo ngày bán gốc")
def _moc():
	h = datetime.timedelta(hours=1)
	la("đếm trước: chưa gồm", moc_dem.da_nam_trong_dem(LUC, [LUC - h]), None)
	la("đếm đúng lúc đó: chưa gồm", moc_dem.da_nam_trong_dem(LUC, [LUC]), None)
	la("lấy lần đếm đầu tiên sau đó", moc_dem.da_nam_trong_dem(LUC, [LUC + 5 * h, LUC - h, LUC + h]), LUC + h)
	la("hoá đơn thường", moc_dem.luc_ban(D(posting_date="2026-12-20", posting_time=datetime.timedelta(hours=9))), LUC)
	doi = dict(posting_date="2026-12-24", posting_time="18:00:00", vgb_ngay_ban="2026-12-20")
	la("đổi ngày: lấy giờ lập đúng ngày bán", moc_dem.luc_ban(D(doi, creation="2026-12-20 09:00:00.123")), LUC)
	la("không rõ giờ: cuối ngày bán", moc_dem.luc_ban(D(doi, creation="2026-12-22 08:00:00")), datetime.datetime(2026, 12, 20, 23, 59, 59))


@ca("v1172 đọc lần đếm: gộp phiếu điều chỉnh với phiếu kiểm kê khớp sổ, bỏ trùng và bỏ món không hỏi")
def _doc_dem():
	h = datetime.timedelta(hours=1)
	cau = []

	def sql(q, gt=None, **k):
		cau.append(" ".join(q.split()))
		return [("A", "K", LUC + h), ("Z", "K", LUC + h)] if "Stock Ledger" in q else [("B", "K", str(LUC + 2 * h)), ("A", "K", LUC + h), ("C", "K", None)]
	with patch.object(frappe, "db", types.SimpleNamespace(sql=sql, exists=lambda *a: True)):
		la("món khớp sổ cũng có", moc_dem.cac_lan_dem([("A", "K"), ("B", "K"), ("C", "K")], LUC), {("A", "K"): [LUC + h], ("B", "K"): [LUC + 2 * h]})
		la("không món nào thì không đọc", (moc_dem.cac_lan_dem([], LUC), len(cau)), ({}, 2))
	dung("chỉ dòng đã đếm", "d.da_dem = 1" in cau[1])
	dung("phiếu điều chỉnh đã huỷ thì thôi", "ifnull(s.docstatus, 1) = 1" in cau[1])
	dung("sổ kho đã huỷ thì thôi", "is_cancelled = 0" in cau[0])


@ca("v1172 trừ bù: món đã kiểm kê sau lúc bán không bị trừ nữa, món chưa kiểm vẫn trừ")
def _tru_bu():
	h = Hop({A: 2, B: 1}, {A: 12, B: 5})
	h.dem = {A: datetime.datetime(2026, 10, 1, 21, 0)}
	r = h.chay()
	la("chỉ trừ B", (h.phieu, r["con_thieu"]), ([("PXD-1", {B: 1.0})], {}))
	la("tờ hết chờ", h.si["vgb_chua_tru_kho"], 0)
	dung("ghi rõ lý do", "BACF00001 (đếm 21:00 01/10)" in h.si["vgb_ly_do_chua_tru_kho"])
	h = Hop({A: 2}, {A: 12})
	h.dem = {A: datetime.datetime(2026, 10, 1, 21, 0)}
	h.chay()
	la("cả tờ đã kiểm: không phiếu, hết chờ, ô Trừ bù trống", (h.phieu, h.si["vgb_chua_tru_kho"], h.si["vgb_tru_bu"]), ([], 0, ""))
	h = Hop({A: 2}, {A: 12})
	h.dem, h.cho = {A: datetime.datetime(2026, 10, 1, 21, 0)}, True
	r = h.chay()
	la("còn chờ lượt máy ghi tối nay: không trừ, không kết luận", (h.phieu, h.si["vgb_chua_tru_kho"], list(r["con_thieu"].values())), ([], 1, [2]))
	h = Hop({A: 2}, {A: 2})
	h.dem, h.cho = {A: datetime.datetime(2026, 10, 1, 21, 0)}, True
	h.chay(vua_lam={A})
	la("bánh máy vừa nhập kho sau lần đếm thì vẫn trừ", h.phieu, [("PXD-1", {A: 2.0})])


@ca("v1172 xuất kho: hai dòng cùng món cộng lại mới so với tồn")
def _cong_dong():
	with patch.object(frappe, "db", types.SimpleNamespace(get_value=lambda *a, **k: 10)):
		dung("6 + 6 vượt tồn 10", _nem(lambda: xuat_kho._chan_qua_ton("K", [{"ma": "A", "sl": 6}, {"ma": "A", "sl": 6}])) != "")
		la("6 + 4 vừa đủ", _nem(lambda: xuat_kho._chan_qua_ton("K", [{"ma": "A", "sl": 6}, {"ma": "A", "sl": 4}])), "")
		la("số lẻ cộng lại không báo oan", _nem(lambda: xuat_kho._chan_qua_ton("K", [{"ma": "A", "sl": 0.1}] * 100)), "")


class Phieu:
	def __init__(self, dong, **o):
		self.items, self.flags, self.ghi_so = dong, types.SimpleNamespace(), 0
		self.o = dict({"purpose": "Material Issue", "docstatus": 0, "name": "PXH-1", "creation": LUC, "remarks": "Xuất huỷ - Hết hạn"}, **o)

	def __getattr__(self, k):
		if k in ("o", "items"):
			raise AttributeError(k)
		return self.o.get(k)

	def get(self, k, m=None):
		return self.o.get(k, m)

	def set(self, k, v):
		self.items = v

	def submit(self):
		self.ghi_so += 1


def _ghi_huy(doc, dem, **k):
	bo = []
	with patch.object(xuat_kho, "duoc_duyet", lambda: True), patch.object(frappe, "get_doc", lambda *a, **kk: doc), \
			patch.object(frappe, "db", types.SimpleNamespace(commit=lambda: None)), \
			patch.object(moc_dem, "dem_sau", lambda cap, luc: {x: y for x, y in dem.items() if x in cap}), \
			patch.object(xuat_kho.chung_tu, "danh_dau_huy", lambda d, ly: bo.append(ly)):
		return xuat_kho.ghi_so_xuat_huy("PXH-1", **k), bo


def _dong(ma, sl):
	return D(item_code=ma, item_name="Món " + ma, qty=sl, uom="Cái", s_warehouse="K")


@ca("v1172 ghi sổ xuất huỷ: món đã kiểm kê sau lúc lập phiếu thì hỏi trước, đồng ý rồi chỉ trừ món chưa kiểm")
def _xuat_huy():
	sau = {("A", "K"): LUC + datetime.timedelta(days=1)}
	d = Phieu([_dong("A", 3), _dong("B", 1)])
	r, _bo = _ghi_huy(d, sau, bo_mon_da_dem=0)
	la("lần đầu chỉ hỏi, chưa ghi", (r["hoi"], r["het"], len(r["mon"]), d.ghi_so, len(d.items)), (1, 0, 1, 0, 2))
	r, _bo = _ghi_huy(d, sau, bo_mon_da_dem=1)
	la("đồng ý: ghi phần còn lại", (r["ok"], d.ghi_so, [x.item_code for x in d.items]), (1, 1, ["B"]))
	d = Phieu([_dong("A", 3)])
	r, bo = _ghi_huy(d, sau, bo_mon_da_dem=1)
	la("cả phiếu đã kiểm: đóng, không ghi sổ", (r["trang_thai"], d.ghi_so, len(bo)), ("Đã bỏ", 0, 1))
	d = Phieu([_dong("A", 3)])
	la("chưa kiểm lại thì ghi như cũ", (_ghi_huy(d, {})[0]["ok"], d.ghi_so), (1, 1))
	for o in ({"vgb_muc_dich_xuat": "ccdc"}, {"vgb_hd_tru_bu": "HD-1"}):
		d = Phieu([_dong("A", 1)], **o)
		dung("không phải phiếu huỷ: %s" % list(o)[0], "không phải phiếu xuất huỷ" in _nem(lambda: _ghi_huy(d, {})) and not d.ghi_so)


@ca("v1172 phiếu chuyển trống kho đầu phiếu: lấy kho chung của các dòng, nhiều kho thì không chọn thay")
def _kho_dau():
	def doc(*nhan, **o):
		x = D(purpose="Material Transfer", items=[D(s_warehouse="DI", t_warehouse=n) for n in nhan], **o)
		return x
	la("một kho", ndc.kho_cua_phieu(doc("N", "N")), ("DI", "N"))
	la("hai kho nhận", ndc.kho_cua_phieu(doc("N", "M")), ("DI", ""))
	la("đầu phiếu có thì giữ", ndc.kho_cua_phieu(doc("N", to_warehouse="X")), ("DI", "X"))

	p = doc("N", "N")
	ndc.dien_kho_dau_phieu(p)
	la("hook điền", (p.from_warehouse, p.to_warehouse), ("DI", "N"))
	p = D(doc("N"), purpose="Manufacture")
	ndc.dien_kho_dau_phieu(p)
	la("phiếu khác loại không đụng", p.get("to_warehouse"), None)


@ca("v1172 phiếu nhập nháp: mọi dòng thuộc đơn đã đóng, đã huỷ mới thôi chờ nhận")
def _het_don():
	dong = [D(parent="P1", purchase_order="DONG"), D(parent="P2", purchase_order="DONG"), D(parent="P2", purchase_order="SONG"),
		D(parent="P3", purchase_order="HUY"), D(parent="P4", purchase_order=None)]
	don = [D(name="DONG", docstatus=1, status="Closed"), D(name="SONG", docstatus=1, status="To Receive and Bill"), D(name="HUY", docstatus=2, status="Cancelled")]
	with patch.object(frappe, "get_all", lambda dt, **k: dong if dt == "Purchase Receipt Item" else don):
		la("P1, P3 hết chờ", nhan_du.phieu_het_don(["P1", "P2", "P3", "P4"]), {"P1", "P3"})
	la("rỗng", nhan_du.phieu_het_don([]), set())


@ca("v1172 việc cần làm của Kho: hơn 60 phiếu nhập chờ vẫn hiện đủ, bỏ phiếu của đơn đã đóng")
def _viec_nhap():
	from vagabond import viec_can_lam as v
	ds = [D(name="P%03d" % i, supplier_name="NCC", posting_date="2026-12-20", set_warehouse="KHAC" if i < 70 else "K") for i in range(75)]
	bat = {}

	def get_all(dt, **k):
		bat.update(k)
		n = k.get("limit_page_length")
		return ds[:n] if n else ds
	with patch.object(frappe, "get_all", get_all), patch.object(nhan_du, "co_o", lambda *a: True), \
			patch.object(nhan_du, "phieu_het_don", lambda x: {"P071"}):
		ra = v._viec_nhap_kho({list(v.VAI_KHO)[0]}, ["K"])
	la("đủ phiếu của kho mình", [x["ma"] for x in ra], ["P070", "P072", "P073", "P074"])
	la("không lấy phiếu đã bỏ", bat["filters"].get("vgb_huy"), ["!=", 1])


@ca("v1172 nhận hàng nhập máy muộn: chỉ hỏi khi lần kiểm kê gần đây đã thấy dư đúng món đang nhận")
def _gio_ve():
	from vagabond import nhan_hang
	h = datetime.timedelta(hours=1)
	k = ("A", "K")
	la("dư đủ số nhận", moc_dem.lan_dem_thua({k: 10}, [("A", "K", LUC, 10)]), {k: LUC})
	la("dư quá nửa vẫn hỏi: bếp đã lấy bớt trước khi đếm", moc_dem.lan_dem_thua({k: 10}, [("A", "K", LUC, 6)]), {k: LUC})
	la("khớp sổ, thiếu, dư lẻ, kho khác thì không hỏi",
		moc_dem.lan_dem_thua({k: 10}, [("A", "K", LUC, 0), ("A", "K", LUC, -10), ("A", "K", LUC, 1), ("A", "KHAC", LUC, 10)]), {})
	la("hai lần dư: lấy lần đầu", moc_dem.lan_dem_thua({k: 10}, [("A", "K", LUC + h, 10), ("A", "K", LUC, 9)]), {k: LUC})
	r = D(doctype="Purchase Receipt Item", item_code="A", item_name="Bơ", warehouse="K", conversion_factor=1000, purchase_order="PO1", parent="PR1")
	nhan = []

	def thua(n, tu):
		nhan.append(n)
		return moc_dem.lan_dem_thua(n, [x for x in dem if str(x[2])[:10] >= str(tu)[:10]])

	dem = [("A", "K", LUC, 3000)]

	def goi(tl, ngay_dat="2026-12-18", dong=None):
		ngay = {"PO1": ngay_dat, "PO2": "2026-12-21"}
		with patch.object(moc_dem, "dem_thua_gan_day", thua), \
				patch.object(frappe, "get_all", lambda *a, **kk: [D(name=p, transaction_date=n) for p, n in ngay.items() if p in kk["filters"]["name"][1]]), \
				patch.object(nhan_hang, "nowdate", lambda: "2026-12-21"), patch.object(nhan_hang, "add_days", lambda a, b: "2026-12-14"):
			return nhan_hang._gio_ve(dong or [(r, 2), (r, 1)], tl)
	hoi, luc = goi("hoi")
	la("hỏi, chưa đặt giờ", (hoi["luc"], len(hoi["mon"]), luc), ("09:00 20/12", 1, None))
	la("số nhận quy về đơn vị kho, cộng hai dòng", nhan, [{k: 3000.0}])
	la("về trước: ghi trước lần đếm một phút", goi("truoc"), (None, LUC - datetime.timedelta(minutes=1)))
	la("về sau, app cũ không gửi: ghi như thường", (goi("sau"), goi(None)), ((None, None), (None, None)))
	la("đếm trước ngày đặt đơn thì dư vì lý do khác", goi("hoi", "2026-12-21"), (None, None))
	b = D(r, item_code="B", item_name="Kem", purchase_order="PO2")
	la("nhận gộp với món của đơn đặt sau lần đếm: vẫn hỏi món của đơn cũ", (goi("hoi", dong=[(r, 3), (b, 5)])[0] or {}).get("mon"), ["Bơ, kiểm kê 09:00 20/12 thấy dư"])
	a2 = D(r, purchase_order="PO2")
	la("cùng món ở hai đơn: so lần đếm với số của đơn cũ, không so với tổng", bool(goi("hoi", dong=[(r, 3), (a2, 30)])[0]), True)
	dem.insert(0, ("A", "K", LUC - datetime.timedelta(days=3), 3000))
	la("dư cả trước ngày đặt lẫn sau: lấy lần sau ngày đặt", (goi("hoi")[0] or {}).get("luc"), "09:00 20/12")


@ca("v1172 app bản cũ ghi sổ phiếu huỷ có món đã kiểm kê: báo lỗi rõ, không im lặng trả câu hỏi")
def _app_cu():
	sau = {("A", "K"): LUC + datetime.timedelta(days=1)}
	d = Phieu([_dong("A", 3)])
	dung("báo tải lại app", "Tải lại app" in _nem(lambda: _ghi_huy(d, sau)) and not d.ghi_so)


@ca("v1172 tab Chờ nhận và ô Nhập kho: bỏ phiếu đã huỷ, phiếu của đơn đã đóng, giữ phiếu còn lại")
def _cho_nhan():
	from vagabond import nhan_hang
	bat = {}

	def get_all(dt, **k):
		bat.update(k["filters"])
		return ["P1", "P2", "P3"]
	with patch.object(nhan_hang, "_kiem_quyen", lambda: None), patch.object(frappe, "get_all", get_all), \
			patch.object(nhan_du, "co_o", lambda *a: True), patch.object(nhan_du, "phieu_het_don", lambda x: {"P2"}):
		la("còn hai", nhan_hang.phieu_cho_nhan(), ["P1", "P3"])
	la("loại phiếu trả và phiếu đã huỷ", (bat["is_return"], bat["vgb_huy"]), (0, ["!=", 1]))
