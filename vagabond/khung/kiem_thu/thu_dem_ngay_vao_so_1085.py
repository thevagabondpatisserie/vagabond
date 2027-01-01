# -*- coding: utf-8 -*-
"""v1085: anh Việt 26/12/2026, phiếu Đếm hôm nay của bếp chốt là vào sổ kho luôn,
không chờ kế toán duyệt. Phiếu kiểm kê lập tay vẫn phải qua người ghi sổ.

Dữ liệu trong ca là giả. Đường ghi sổ thật chạy ở kiem_that/thu_dem_ngay_vao_so_1085.
"""
import subprocess
import unittest.mock as um
from pathlib import Path
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

if not hasattr(_fr.utils, "get_url"):
	_fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import giao_viec, kiem_ke as kk, tin_kho  # noqa: E402

GOI = Path(__file__).resolve().parents[2]
KHO = "Pastry - Nguyên liệu - TV"
NGAY = "2026-12-26"
TONG = "Kho tổng 307 - TV"


class Phieu(NS):
	def get(self, k, d=None):
		return getattr(self, k, d)

	__getitem__ = get

	def check_permission(self, *a):
		pass

	def save(self):
		self.da_luu.append(self.trang_thai)


def _phieu(**k):
	o = dict(name="KK-1", kho=KHO, ghi_chu=kk.GHI_CHU_LICH % NGAY, trang_thai="Đang kiểm", ngay_kiem=NGAY, da_luu=[], vgb_may_chia=1,
		stock_reconciliation=None, items=[Phieu(item_code="NVLT-90001", item_name="Bơ mẫu", dvt="Gram", da_dem=1, so_luong=900, ton_he_thong=1000)])
	o.update(k)
	return Phieu(**o)


def _chot(doc, ghi, **k):
	"""Chạy chot_dem_hang_ngay với phần ghi sổ thay bằng `ghi`. Trả (kết quả, nhật ký)."""
	nk = []
	db = NS(commit=lambda: nk.append("commit"), rollback=lambda **k: nk.append("rollback"))
	fr_utils = um.patch.object(_fr.utils, "strip_html", lambda s: s, create=True)
	with um.patch.object(_fr, "db", db), um.patch.object(_fr, "get_doc", lambda *a, **k: doc), fr_utils, \
			um.patch.object(_fr, "message_log", ["cũ"], create=True) as ml, \
			um.patch.object(_fr, "log_error", lambda *a, **k: nk.append("log")), \
			um.patch.object(_fr, "get_traceback", lambda: "", create=True), \
			um.patch.object(kk, "_duoc_dem", lambda: None), um.patch.object(kk, "_vao_tu_dong", lambda kho: {}), \
			um.patch.object(kk, "_ghi_so", lambda ten, vao, tu_dong=False: ghi(ten, tu_dong, nk)), \
			um.patch.object(tin_kho, "bao_dem_chua_vao_so", lambda d, ly: nk.append("báo:" + ly)):
		try:
			kq = kk.chot_dem_hang_ngay(doc.name, **k)
		except _fr.ValidationError as e:
			kq = "chặn: %s" % e
		la("không để lời nhắc của kế toán bật lên máy bếp", list(ml), ["cũ"])
	return kq, nk


def _ghi_duoc(ten, tu_dong, nk):
	nk.append(("ghi", ten, tu_dong))
	_fr.message_log.append("hàng sai kho")
	return {"name": "PKK-1", "khong_doi": False}


@ca("v1085: chỉ phiếu máy chia của kho nguyên liệu bếp được vào sổ thẳng; phiếu lập tay, kho khác, kho thành phẩm vẫn chờ người ghi sổ")
def _pham_vi():
	la("đếm hôm nay của bếp", [kk.tu_ghi_so_duoc(_phieu(kho=k)) for k in (KHO, "Baker - Nguyên liệu - TV", "Kho Lab - TV", TONG)], [True] * 4)
	for ten, p in (("lập tay gõ ghi chú giống phiếu máy chia", _phieu(vgb_may_chia=0)), ("lập tay", _phieu(ghi_chu="Kiểm kê cuối tháng")), ("không ghi chú", _phieu(ghi_chu=None)),
			("Kho D1", _phieu(kho="Kho D1 - TV")), ("thành phẩm", _phieu(kho="Pastry - Thành phẩm - TV"))):
		la(ten, bool(kk.tu_ghi_so_duoc(p)), False)
		kq, nk = _chot(p, _ghi_duoc)
		dung(ten + " bị từ chối", str(kq).startswith("chặn"))
		la(ten + " không ghi, không đổi trạng thái", (nk, p.trang_thai), ([], "Đang kiểm"))


@ca("v1085: dấu máy chia chỉ máy chủ đặt; gửi kèm dấu, đổi kho, đổi ngày đều không giữ được dấu")
def _dau_may_chia():
	def luu(cu, **moi):
		d = _phieu(**moi)
		d.get_doc_before_save = lambda: cu
		kk.giu_dau_may_chia(d)
		return d.vgb_may_chia
	la("phiếu mới tự gửi dấu", luu(None), 0)
	la("phiếu lập tay sửa thêm dấu", luu(_phieu(vgb_may_chia=0)), 0)
	la("phiếu máy chia lưu lại, màn cũ không gửi dấu", luu(_phieu(), vgb_may_chia=None), 1)
	la("đổi kho", luu(_phieu(), kho="Baker - Nguyên liệu - TV"), 0)
	la("đổi ngày", luu(_phieu(), ngay_kiem="2026-12-27"), 0)
	from vagabond import hooks
	dung("nối vào hook lưu", "vagabond.kiem_ke.giu_dau_may_chia" in hooks.doc_events["Phieu Kiem Ke"]["before_validate"])


def _la_ai(phong="", giu=(), duyet=False):
	from vagabond import viec_can_lam as vcl
	return um.patch.multiple(vcl, _bo_phan=lambda *a: phong, _kho_cua=lambda *a: list(giu)), um.patch.object(kk, "duoc_duyet", lambda: duyet)


@ca("v1085: Kho tổng 307 có phiếu 10 món mỗi sáng; chỉ bộ phận Kho, người giữ kho, quản lý kho thấy thẻ và chốt được; bếp không")
def _kho_tong():
	from vagabond import cham_cong
	# v1332: hồ sơ nhân sự cũng được xét; ca này không có hồ sơ, xem _quyen_dem ở thu_dem_chan_ra_ca_1146.
	with um.patch.object(cham_cong, "toi", lambda: None):
		_kho_tong_ai()


def _kho_tong_ai():
	def thu(**ai):
		a, b = _la_ai(**ai)
		with a, b, um.patch.object(kk, "_duoc_dem", lambda: None), um.patch.object(kk, "nowdate", lambda: NGAY), \
				um.patch.object(kk, "_tao_phieu_lich", lambda k, n, may_chia: {"name": "KK-TAO"}), \
				um.patch.object(_fr, "db", NS(commit=lambda: None, sql=lambda *a: None)), \
				um.patch.object(kk, "_phieu_hom_nay", lambda k, n: None), um.patch.object(kk, "lich_kho", lambda k, n: {"tong_den_han": 50}), \
				um.patch.object(_fr, "get_all", lambda *a, **k: [KHO, "Kho D1 - TV", TONG, "Pastry - Thành phẩm - TV"]):
			the = [(x["ten"], x["so_mon"]) for x in kk.ds_dem_hom_nay()["kho"]]
			try:
				mo = kk.mo_phieu_hom_nay(TONG)["name"] == "KK-TAO"
			except _fr.ValidationError:
				mo = "chặn"
			p = _phieu(kho=TONG)
			chot = _chot(p, _ghi_duoc)[0]
			p.get_doc_before_save = lambda: _phieu(kho=TONG)
			kk.giu_dau_may_chia(p)
		return the, mo, isinstance(chot, dict) and chot["da_ghi"], p.vgb_may_chia
	co = ([("Bếp Pastry", 10), ("Kho tổng 307", 10)], True, 1, 1)
	la("bộ phận Kho", thu(phong="Kho - TV"), co)
	la("người được gắn giữ Kho tổng", thu(giu=(TONG,)), co)
	la("quản lý kho", thu(duyet=True), co)
	for ten, ai in (("bếp", {"phong": "Bếp Pastry - TV"}), ("người giữ kho khác", {"giu": ("Kho D1 - TV",)}), ("chưa gắn bộ phận", {})):
		a, b = _la_ai(**ai)
		with a, b:
			la(ten + " vẫn đếm được kho bếp", kk.duoc_dem_kho(KHO), True)
			dung(ten + " không mở được Kho tổng", not kk.duoc_dem_kho(TONG))
		the, mo, chot, dau = thu(**ai)
		la(ten + ": không thẻ, không chốt, tự lưu phiếu thì mất dấu", (the, mo, chot, dau), ([("Bếp Pastry", 10)], "chặn", False, 0))


@ca("v1085: tin kiểm kê sáng của Kho tổng vào nhóm Kho, tin bếp vẫn vào nhóm Bếp")
def _tin_sang():
	from vagabond import kenh_zalo as kz, tin_gop, tin_tai_chinh as ttc, viec_tu_dong as vtd
	gui = []
	lich = {"dong": [{"ten": "Bơ mẫu", "dvt": "Gram"}], "tong_den_han": 1}
	with um.patch.object(vtd, "bat", lambda ma: True), um.patch.object(kk, "kho_dem_ngay", lambda: [KHO, TONG]), \
			um.patch.object(_fr.utils, "nowdate", lambda: NGAY, create=True), um.patch.object(kk, "lich_kho", lambda k, n: lich), \
			um.patch.object(ttc, "_link", lambda d: d), um.patch.object(kz, "bao_hoac_ghi_loi", lambda *a, **k: gui.append((k["ma_tin"], a[2], a[3][-1]))):
		ttc.nhac_kiem_ke_sang()
	la("mã tin và tiêu đề", [g[:2] for g in gui], [("bep_kiem_ke_sang", "Kiểm kê sáng nay, bếp Pastry (1 món, khoảng 1 phút)"),
		("kho_kiem_ke_sang", "Kiểm kê sáng nay, Kho tổng 307 (1 món, khoảng 1 phút)")])
	dung("chỉ đúng thẻ", '"Đếm hôm nay" của Kho tổng 307' in gui[1][2])
	la("gom cùng giờ với tin bếp, bộ phận Kho", (tin_gop.GIO_GOM["kho_kiem_ke_sang"], kz.TIN["kho_kiem_ke_sang"][0]), (tin_gop.GIO_GOM["bep_kiem_ke_sang"], "Kho"))


@ca("v1085: chỉ bước lập phiếu điều chỉnh chạy quyền hệ thống, xong hay hỏng đều trả lại người đếm; quản lý ghi sổ vẫn bằng quyền mình")
def _nang_quyen():
	from vagabond import thu_tien as tt

	def thu(tu_dong, hong=False):
		phien, nk = NS(user="bep@vi-du.vn"), []

		def buoc(ten):
			def lam():
				nk.append((ten, phien.user))
				if hong and ten == "nộp":
					raise RuntimeError("hỏng")
			return lam
		sr = NS(doctype="Stock Reconciliation", name="PKK-1", owner="Administrator", insert=buoc("lập"), submit=buoc("nộp"))
		with um.patch.object(tt.frappe, "session", phien, create=True), um.patch.object(tt.frappe, "db", NS(set_value=lambda *a, **k: None)), \
				um.patch.object(tt.frappe, "set_user", lambda u: setattr(phien, "user", u), create=True):
			try:
				kk._nop_dieu_chinh(sr, tu_dong)
			except RuntimeError:
				nk.append("lỗi đi lên")
		return nk, phien.user, sr.owner
	hai = [("lập", "Administrator"), ("nộp", "Administrator")]
	la("tự động", thu(True), (hai, "bep@vi-du.vn", "bep@vi-du.vn"))
	la("tự động mà hỏng", thu(True, True), (hai + ["lỗi đi lên"], "bep@vi-du.vn", "bep@vi-du.vn"))
	la("quản lý bấm Ghi sổ", thu(False)[0], [("lập", "bep@vi-du.vn"), ("nộp", "bep@vi-du.vn")])


@ca("v1085: phiếu máy chia nộp bằng quyền hệ thống, nút Ghi sổ của quản lý thì không")
def _duong_nop():
	import sys
	import types
	loi = types.ModuleType("erpnext.stock.doctype.stock_reconciliation.stock_reconciliation")
	loi.EmptyStockReconciliationItemsError = type("KhongDoi", (Exception,), {})
	for tu_dong in (True, False):
		doc, nhan = _phieu(trang_thai="Chờ duyệt"), []
		doc.check_permission, doc.flags = lambda *a: None, NS()
		sr = NS(name="PKK-1", append=lambda *a: None)
		with um.patch.dict(sys.modules, {loi.__name__: loi}), um.patch.object(_fr, "get_doc", lambda *a, **k: doc), \
				um.patch.object(_fr, "new_doc", lambda *a: sr, create=True), um.patch.object(_fr, "parse_json", lambda x: x, create=True), \
				um.patch.object(_fr, "message_log", [], create=True), \
				um.patch.object(_fr, "db", NS(savepoint=lambda *a: None, rollback=lambda **k: None, get_value=lambda *a: "CTY")), \
				um.patch.object(kk, "moc_dem", lambda d: None), um.patch.object(kk, "_nop_dieu_chinh", lambda s, td: nhan.append(td)), \
				um.patch.object(tin_kho, "bao_kiem_ke_da_ghi_so", lambda *a: None), um.patch.object(tin_kho, "bao_ke_toan_kiem_ke_lech", lambda *a: None):
			kq = kk._ghi_so("KK", {"purpose": "Stock Reconciliation"}, tu_dong=tu_dong)
		la("nộp đúng quyền, nối phiếu", (nhan, kq["name"], doc.trang_thai), ([tu_dong], "PKK-1", "Đã ghi sổ"))


@ca("v1191: máy ghi hàng thiếu vào 1381, hàng thừa vào 3381; thiếu hay đã khoá một trong hai tài khoản thì phiếu chờ kế toán")
def _tai_khoan():
	from vagabond import but_toan

	def thu(co, khoa=()):
		db = NS(get_value=lambda dt, n, f: (n in khoa) if dt == "Account" else "TV")
		with um.patch.object(_fr, "db", db), um.patch.object(but_toan, "_tim_tk", lambda so, cty: {"name": so + " - TV"} if so in co else None):
			try:
				v = kk._vao_tu_dong(KHO)
				return v["expense_account"], v["tk_thua"]
			except _fr.ValidationError as e:
				return str(e)[:22]
	la("đủ hai tài khoản", thu(("1381", "3381")), ("1381 - TV", "3381 - TV"))
	la("thiếu 1381", thu(("3381",)), "Chưa có tài khoản 1381")
	la("3381 đã khoá", thu(("1381", "3381"), ("3381 - TV",)), "Chưa có tài khoản 3381")


@ca("v1191: chia từng dòng theo giá trị trên sổ kho: thừa sang tài khoản hàng thừa, thiếu và bằng 0 giữ nguyên")
def _chia_dong():
	from vagabond import hach_toan_kiem_ke as hk

	so = {"a": [{"stock_value_difference": -5}], "b": [{"stock_value_difference": 7}], "c": [{"stock_value_difference": 0}],
		"lô bù trừ còn thiếu": [{"stock_value_difference": 3}, {"stock_value_difference": -4}]}
	ra = hk.chia_dong([{"name": k, "expense_account": "T"} for k in list(so) + ["không có dòng sổ"]], so, "H")
	la("tài khoản từng dòng", [d["expense_account"] for d in ra], ["T", "H", "T", "T", "T"])


@ca("v1085: chốt phiếu thì lưu số đếm trước, ghi sổ ngay sau, không qua Chờ duyệt của ai")
def _chot_la_vao_so():
	p = _phieu()
	kq, nk = _chot(p, _ghi_duoc)
	la("vào sổ", (kq["ok"], kq["da_ghi"], kq["name"]), (1, 1, "PKK-1"))
	la("chốt và commit trước khi ghi sổ", nk, ["commit", ("ghi", "KK-1", True), "commit"])
	la("lưu một lần", p.da_luu, ["Chờ duyệt"])


@ca("v1085: bấm lại sau khi đã vào sổ thì trả phiếu cũ, không ghi lần hai; phiếu đã huỷ thì báo mở lại")
def _bam_lai():
	kq, nk = _chot(_phieu(trang_thai="Đã ghi sổ", stock_reconciliation="PKK-0"), _ghi_duoc)
	la("trả phiếu cũ", (kq["name"], kq["da_ghi"], nk), ("PKK-0", 1, []))
	kq, nk = _chot(_phieu(trang_thai="Đã huỷ"), _ghi_duoc)
	la("đã huỷ không ghi", (str(kq)[:4], nk), ("chặn", []))
	kq, nk = _chot(_phieu(items=[Phieu(da_dem=0)]), _ghi_duoc)
	la("chưa đếm món nào không ghi", (str(kq)[:4], nk), ("chặn", []))


@ca("v1085: máy không ghi được (chưa có giá vốn) thì số đếm vẫn giữ, báo đúng lý do; lỗi hệ thống thì lùi giao dịch")
def _khong_ghi_duoc():
	def thieu_gia(ten, tu_dong, nk):
		_fr.message_log.append("lỗi")
		raise _fr.ValidationError("chưa có giá vốn")
	p = _phieu()
	kq, nk = _chot(p, thieu_gia)
	la("kết quả", kq, {"ok": 1, "da_ghi": 0, "ly_do": "chưa có giá vốn"})
	la("phiếu đã chốt, không mất số", (p.trang_thai, nk), ("Chờ duyệt", ["commit", "báo:chưa có giá vốn", "commit"]))

	def hong(ten, tu_dong, nk):
		raise RuntimeError("hỏng")
	kq, nk = _chot(_phieu(), hong)
	la("lỗi hệ thống", (kq["da_ghi"], nk[:3]), (0, ["commit", "rollback", "log"]))


@ca("v1085: số gõ gấp 10 lần hoặc dưới 1/10 tồn sổ thì hỏi lại một lần rồi vẫn cho chốt; đếm bằng 0 không hỏi")
def _hoi_lai():
	def d(sl, ton, da_dem=1):
		return Phieu(item_name="Món", dvt="Gram", da_dem=da_dem, so_luong=sl, ton_he_thong=ton)
	la("ngưỡng", [len(kk.so_dem_la([d(*x)])) for x in ((10, 100), (11, 100), (1000, 100), (999, 100), (0, 100), (5, 0), (1, 100, 0))],
		[1, 0, 1, 0, 0, 0, 0])
	p = _phieu(items=[d(10, 10000)])
	kq, nk = _chot(p, _ghi_duoc)
	la("hỏi, chưa đụng phiếu", (kq["ok"], kq["hoi"], nk, p.trang_thai), (0, [{"ten": "Món", "sl": 10, "dvt": "Gram"}], [], "Đang kiểm"))
	dung("không lộ tồn sổ cho người đếm mù", "10000" not in str(kq))
	kq, _nk = _chot(p, _ghi_duoc, da_xac_nhan=1)
	la("xác nhận thì vào sổ", kq["da_ghi"], 1)


@ca("v1085: phiếu Đếm hôm nay không nhắn, không giao ai duyệt; phiếu lập tay vẫn nhắn và giao như cũ")
def _khong_nhac_duyet():
	def dem(p):
		tin = []
		with um.patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: tin.append(k.get("ma_tin"))):
			tin_kho.khi_doi_phieu_kiem_ke(p)
		return tin
	la("đếm hôm nay im", dem(_phieu(trang_thai="Chờ duyệt")), [])
	la("lập tay vẫn nhắn", dem(_phieu(trang_thai="Chờ duyệt", ghi_chu="Cuối tháng", items=[])), ["kho_kiem_ke_cho_duyet"])
	ham = next(getattr(giao_viec, n) for n in dir(giao_viec) if callable(getattr(giao_viec, n))
		and "phiếu kiểm kê chờ chốt sổ" in str(getattr(getattr(giao_viec, n), "__code__", NS(co_consts=())).co_consts))
	with um.patch.object(giao_viec, "_nguoi_theo_vai", lambda v: ["ke-toan@vi-du.vn"]):
		def giao(p):
			p.doctype = "Phieu Kiem Ke"
			return ham(p)[0]
		la("đếm hôm nay không giao", giao(_phieu(trang_thai="Chờ duyệt")), [])
		la("lập tay vẫn giao", giao(_phieu(trang_thai="Chờ duyệt", ghi_chu="Cuối tháng")), ["ke-toan@vi-du.vn"])


@ca("v1085: nhịp nền ghi nốt phiếu Đếm hôm nay của hôm nay và hôm qua, không đụng phiếu lập tay hay phiếu cũ hơn")
def _nhip_nen():
	hoi, ghi, cot = [], [], []

	def get_all(dt, filters=None, fields=None, **k):
		cot.append(fields)
		hoi.append(filters)
		return [_phieu(name="A"), _phieu(name="B", ghi_chu="Cuối tháng"), _phieu(name="C", kho="Kho D1 - TV"), _phieu(name="D", vgb_may_chia=0)]
	with um.patch.object(_fr, "get_all", get_all), um.patch.object(kk, "nowdate", lambda: NGAY), \
			um.patch.object(_fr.utils, "add_days", lambda n, d: (n, d), create=True), \
			um.patch.object(kk, "_thu_ghi_so", lambda ten, kho: ghi.append(ten)):
		kk.ghi_so_dem_con_lai()
	la("chỉ phiếu của bếp", ghi, ["A"])
	dung("đọc cả dấu máy chia", "vgb_may_chia" in cot[0])
	la("từ hôm qua", hoi[0]["ngay_kiem"], [">=", (NGAY, -1)])
	from vagabond import viec_tu_dong as vtd
	la("có trong nhịp 15 phút", [f.__name__ for m, f in vtd.HANH_DONG if m == "dem_hom_nay"], ["lam_ghi_so_dem"])


@ca("v1085 màn đếm chạy thật trong node: bấm Chốt phiếu")
def _hanh_vi():
	js = GOI / "khung" / "kiem_thu" / "hanh_vi" / "dem_ngay_vao_so_1085.js"
	r = subprocess.run(["node", str(js)], capture_output=True, text=True, timeout=60, cwd=str(GOI.parent))
	la(r.stdout + r.stderr, r.returncode, 0)
	dung("đủ 8 ca", "PASS 8 ca" in r.stdout)


@ca("v1185: thủ kho có vai quản lý vẫn không thấy tồn sổ khi đang đếm phiếu Đếm hôm nay; chốt xong thì thấy; phiếu lập tay như cũ")
def _che_voi_quan_ly():
	def mo(quan_ly, **k):
		d = _phieu(**k)
		d.as_dict = lambda: dict(vars(d), items=[dict(vars(r)) for r in d.items])
		with um.patch.object(kk, "_duoc_dem", lambda: None), um.patch.object(_fr, "get_doc", lambda *a, **k: d), \
				um.patch.object(kk, "_la_quan_ly", lambda: quan_ly), um.patch.object(kk, "moc_dem", lambda x: None):
			r = kk.mo_phieu("KK-1")
		return r["dem_mu"], r["items"][0]["ton_he_thong"]
	la("quản lý, đang đếm", mo(True, kho=TONG), (1, None))
	la("người đếm thường", mo(False, kho=TONG), (1, None))
	la("huỷ rồi mở lại được nên vẫn che", mo(True, kho=TONG, trang_thai="Đã huỷ"), (1, None))
	la("chốt xong quản lý thấy", mo(True, kho=TONG, trang_thai="Đã ghi sổ"), (0, 1000))
	la("phiếu lập tay, quản lý vẫn thấy hai cột", mo(True, vgb_may_chia=0, ghi_chu="Cuối tháng"), (0, 1000))


@ca("v1185: phiếu Đếm hôm nay lệch thì chuông app giám đốc đúng lúc chốt, mọi đường ghi sổ; khớp, phiếu lập tay, ghi sổ sau đó thì không báo thêm")
def _bao_lech():
	from vagabond import bao_cham_cong, hooks, thong_bao

	def chay(sl, cu="Đang kiểm", moi="Chờ duyệt", **k):
		gui, sau = [], []
		p = _phieu(kho=TONG, trang_thai=moi, items=[Phieu(item_code="A", item_name="Bột mẫu", dvt="Gram", da_dem=1, so_luong=9900 if sl != 150 else 10000,
			ton_he_thong=10000), Phieu(item_code="B", item_name="Khăn mẫu", dvt="Cái", da_dem=1, so_luong=sl, ton_he_thong=150)], **k)
		p.get_doc_before_save = lambda: _phieu(trang_thai=cu)
		with um.patch.object(bao_cham_cong, "_giam_doc", lambda: {"gd@vi-du.vn"}), um.patch.object(thong_bao, "gui", lambda *a, **k: gui.append(a)), \
				um.patch.object(_fr, "db", NS(after_commit=NS(add=sau.append))):
			kk.bao_lech_khi_chot(p)
			la("chưa commit thì chưa gửi", gui, [])
			for f in sau:
				f()
		return gui
	g = chay(120)
	la("một chuông cho giám đốc", [(x[0], x[1], x[3]) for x in g], [("gd@vi-du.vn", "Đếm lệch 2 món", "/kiem-ke")])
	dung("món lệch nặng đứng trước: %s" % g, g[0][2].startswith("Kho tổng 307. Khăn mẫu: máy 150, đếm 120, lệch -30 Cái; Bột mẫu"))
	la("khớp hết thì im", chay(150), [])
	la("phiếu huỷ mở thẳng sang chốt vẫn báo", len(chay(120, cu="Đã huỷ")), 1)
	la("ghi sổ sau khi đã chốt không báo lần hai", chay(120, cu="Chờ duyệt", moi="Đã ghi sổ"), [])
	la("đang đếm thì chưa báo", chay(120, moi="Đang kiểm"), [])
	la("phiếu lập tay đã có người duyệt", chay(120, vgb_may_chia=0), [])
	dung("nối vào hook lưu", "vagabond.kiem_ke.bao_lech_khi_chot" in hooks.doc_events["Phieu Kiem Ke"]["on_update"])


@ca("v1185: lưu thẳng trạng thái Đã ghi sổ thì bị chặn; chỉ đường ghi sổ thật đặt được; phiếu đã ghi sổ lưu lại bình thường")
def _chan_tu_dat_da_ghi_so():
	def luu(cu, co=None):
		d = _phieu(trang_thai="Đã ghi sổ", name="KK-1")
		d.get_doc_before_save = lambda: cu
		with um.patch.object(_fr, "flags", {"vgb_kk_dang_ghi_so": co}):
			try:
				kk.giu_dau_may_chia(d)
				return "qua"
			except _fr.ValidationError:
				return "chặn"
	la("từ Đang kiểm", luu(_phieu()), "chặn")
	la("từ Chờ duyệt", luu(_phieu(trang_thai="Chờ duyệt")), "chặn")
	la("phiếu mới", luu(None), "chặn")
	la("cờ của phiếu khác", luu(_phieu(trang_thai="Chờ duyệt"), "KK-2"), "chặn")
	la("đường ghi sổ", luu(_phieu(trang_thai="Chờ duyệt"), "KK-1"), "qua")
	la("đã ghi sổ từ trước", luu(_phieu(trang_thai="Đã ghi sổ")), "qua")
