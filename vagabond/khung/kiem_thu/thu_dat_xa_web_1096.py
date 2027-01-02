# -*- coding: utf-8 -*-
"""v1096 (anh Việt chọn 27/12/2026): web nhận bánh ổ đặt trước tới ngày cuối của cài đặt
(mặc định 31/01/2027), từ ngày thứ tư mỗi cỡ tối đa một số bánh mỗi ngày.

Trước bản này web chỉ nhận ba ngày tới nên khách không đặt được cho tháng 1. Các ca chạy hàm
THẬT (dat_xa_web, ton_don_web.kiem, giu_ton_web.kiem_va_giu, thẻ web, bản in sẵn), chỉ thay
tầng Frappe. Trang khách: hanh_vi/dat_xa_web_1096.mjs. Màn Kiểm bánh: hanh_vi/kiem_banh_web_xa_1096.js.
Hai khách đặt cùng lúc trên cơ sở dữ liệu thật: kiem_that/thu_dat_xa_web_1096.py.
"""
import ast
import datetime
import json
import subprocess
from datetime import date
from pathlib import Path
from types import SimpleNamespace as D
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()
import frappe  # noqa: E402

from vagabond import dat_xa_web as x  # noqa: E402
from vagabond import giu_ton_web as g  # noqa: E402
from vagabond import in_san_web as s  # noqa: E402
from vagabond import kiem_banh as kb  # noqa: E402
from vagabond import ton_don_web as ton  # noqa: E402
from vagabond.khung.kiem_thu.thu_len_web_606 import NGAY, _chay, _dong  # noqa: E402

GOC = Path(__file__).parents[3]
NAY = date(2026, 12, 27)
CH = '{"den": "2027-01-31", "tran": 5}'


def _vo(ma, ten, so_btp):
	return Doi(ma_hang=ma, ten_banh=ten, so_btp=so_btp, so_decor=0, so_refill=0, refill_tu=None, refill_den=None, refill_dot=None, hinh="")


# Kem 12cm hết vỏ mà 16cm còn (vẫn làm); Cũ hết vỏ cả hai cỡ (đã thôi làm); NOEL là mã mùa vụ.
BTP = [_vo("K12", "Bánh Kem, size 12cm", 0), _vo("K16", "Bánh Kem, size 16cm", 3), _vo("C12", "Bánh Cũ, size 12cm", 0), _vo("C16", "Bánh Cũ, size 16cm", 0),
	_vo("NOEL", "Bánh Noel, size 16cm", 9), _vo("BAWS01", "Bánh Sỉ", 9)]


def _don(ngay, so, ma="K12", dem=False, ten="DW"):
	return D(name=ten, ngay_nhan=ngay, snapshot=json.dumps({g.O: {"dong": {ma: so}, "da_dem": dem, "ngay_nguon": ngay}}))


class _May:
	"""Cơ sở dữ liệu giả: ghi vết mọi câu đọc theo thứ tự; `cd` là chuỗi cài đặt hoặc hàm trả chuỗi."""

	def __init__(self, cd=CH, don=(), btp=BTP):
		self.cd, self.don, self.btp, self.vet = cd, list(don), btp, []

	def sql(self, q, args=None, **kw):
		if "vgb" not in q and "tabSingles" not in q and "tabBTP" not in q and "Mua Vu" not in q and "Kiem Banh" not in q:
			raise AssertionError(q)
		if "tabSingles" in q:
			la_cd = args and x.O_CAI_DAT in tuple(args)
			self.vet.append(("cai_dat_khoa" if "for update" in q else "cai_dat") if la_cd else "khoa")
			if not la_cd:
				return [("pancake_shop_id",)]
			v = self.cd(self.vet, "for update" in q) if callable(self.cd) else self.cd
			return [(v,)] if v is not None else []
		if "Mua Vu" in q:
			return [("NOEL",)]
		if "tabBTP Banh O Dong" in q:
			self.vet.append("btp_khoa" if "for update" in q else "btp")
			return self.btp
		if "tabVagabond Don Web" in q:
			self.vet.append("don_khoa" if "for update" in q else "don")
			dung("đếm theo ngày nguồn trong khoảng", "vgb_ngay_nguon_ton >= %s and vgb_ngay_nguon_ton < %s" in q)
			tu, den = (str(a)[:10] for a in args)
			return [d for d in self.don if tu <= d.ngay_nhan < den]
		return []

	def chay(self, ham, *a):
		get_all = lambda dt, **k: [Doi(item_code=d.ma_hang, item_name=d.ten_banh) for d in self.btp] if dt == "Item" else []
		with patch.object(frappe.db, "sql", self.sql, create=True), patch.object(frappe, "get_all", get_all, create=True), \
				patch.object(g, "hom_nay", lambda: NAY), patch.object(ton, "hom_nay", lambda: NAY), \
				patch.object(frappe, "get_single", lambda dt: D(dong=self.btp), create=True), \
				patch.object(frappe.db, "exists", lambda *a, **k: False, create=True):
			return ham(*a)


def _hang(ma, so):
	return [{"variation_id": ma, "quantity": so}]


# ------------------------------------------------------------ phần thuần

@ca("v1096 cài đặt: mặc định trong mã là 31/01/2027 và 5 bánh; ô trống dùng mặc định; trần 0 hay bỏ trống ngày cuối là đóng ngày xa")
def _chuan():
	cay = ast.parse((GOC / "vagabond/dat_xa_web.py").read_text(encoding="utf-8"))
	goc = [ast.literal_eval(n.value) for n in cay.body if isinstance(n, ast.Assign) and n.targets[0].id == "MAC_DINH"]
	la("mặc định trong mã nguồn", goc, [{"den": "2027-01-31", "tran": 5}])
	with patch.object(x, "MAC_DINH", goc[0]):
		la("chưa lưu lần nào", (x.chuan("")["den"], x.chuan("")["tran"]), (date(2027, 1, 31), 5))
	la("trần 0 giữ là 0", x.chuan('{"den":"2027-01-31","tran":0}')["tran"], 0)
	la("trần 0: đóng", x.ngay_cuoi(x.chuan('{"den":"2027-01-31","tran":0}'), NAY), None)
	la("bỏ trống ngày cuối: đóng", x.ngay_cuoi(x.chuan('{"den":"","tran":5}'), NAY), None)
	la("ngày cuối đã qua: đóng", x.ngay_cuoi(x.chuan('{"den":"2026-12-20","tran":5}'), NAY), None)
	la("ngày cuối nằm trong ba ngày tới: không mở thêm", x.ngay_cuoi(x.chuan('{"den":"2026-12-30","tran":5}'), NAY), None)
	la("mở tới 31/01", x.ngay_cuoi(x.chuan(CH), NAY), date(2027, 1, 31))
	la("ngày cuối quá xa thì cắt theo lịch 62 ngày", x.ngay_cuoi(x.chuan('{"den":"2027-12-31","tran":5}'), NAY), date(2027, 2, 26))
	ch = x.chuan(CH)
	la("trong khoảng: ngày thứ tư tới hết ngày cuối", [x.trong_khoang(d, NAY, ch) for d in
		(date(2026, 12, 30), date(2026, 12, 31), date(2027, 1, 31), date(2027, 2, 1))], [False, True, True, False])


@ca("v1096 nhập ở màn Kiểm bánh: số từ 0 tới 50, ngày cuối từ hôm nay tới 61 ngày, để trống là đóng; sai thì báo, không lưu")
def _nhap():
	la("đúng", x.kiem_nhap("2027-01-31", "7", NAY), ("2027-01-31", 7))
	la("để trống ngày cuối", x.kiem_nhap("", 5, NAY), ("", 5))
	la("số 0 là lựa chọn", x.kiem_nhap("2027-01-31", 0, NAY), ("2027-01-31", 0))
	la("đúng ngày xa nhất", x.kiem_nhap("2027-02-26", 5, NAY)[0], "2027-02-26")
	for den, tran in (("2027-01-31", ""), ("2027-01-31", None), ("2027-01-31", "5.5"), ("2027-01-31", "-1"), ("2027-01-31", 51),
			("2026-12-26", 5), ("2027-02-27", 5), ("không phải ngày", 5)):
		nem("từ chối %r, %r" % (den, tran), lambda den=den, tran=tran: x.kiem_nhap(den, tran, NAY), x.LoiDatXa)


@ca("v1096 bánh được nhận xa: còn ít nhất một cỡ có BTP sẵn; bánh hết vỏ mọi cỡ, bánh sỉ, bánh mùa vụ thì không")
def _loc():
	la("chỉ hai cỡ của Bánh Kem", sorted(x.loc_ma(BTP, None, {"NOEL"})), ["K12", "K16"])
	la("số còn chỉ ghi ngày đã có đơn, không xuống dưới 0, bỏ mã lạ",
		x.bang_ngay({m: {"ten": "", "thang": {"2027-01": 5}} for m in ("K12", "K16")}, {"2027-01-05": {"K12": 2, "LA": 1}, "2027-01-06": {"K12": 9}}),
		{"K12": {"2027-01-05": 3, "2027-01-06": 0}, "K16": {}})


# ------------------------------------------------------------ cửa nhận đơn và cửa giữ hàng

@ca("v1096 cửa giữ hàng: tháng 1 nhận tới trần mỗi mã mỗi ngày, đếm cả đơn nhịp Kiểm bánh đã đếm, đơn ngày khác không tính; giữ cùng khối với ba ngày tới")
def _giu():
	m = _May(don=[_don("2027-01-05", 2), _don("2027-01-05", 1, dem=True, ten="DW2"), _don("2027-01-06", 5, ten="DW3")])
	la("còn 2, đặt 2: nhận và giữ", m.chay(g.kiem_va_giu, _hang("K12", 2), "2027-01-05"), ([], {"dong": {"K12": 2}, "da_dem": False}))
	nhac, giu = m.chay(g.kiem_va_giu, _hang("K12", 3), "2027-01-05")
	dung("có câu còn 2 cái", len(nhac) == 1 and "còn 2 cái" in nhac[0])
	dung("ngày 06/01 đã đủ 5: hết", "còn 0 cái" in m.chay(g.kiem_va_giu, _hang("K12", 1), "2027-01-06")[0][0])
	la("cỡ khác của cùng bánh có trần riêng", m.chay(g.kiem_va_giu, _hang("K16", 5), "2027-01-06")[0], [])
	dung("bánh đã thôi làm: không nhận xa", "còn 0 cái" in m.chay(g.kiem_va_giu, _hang("C12", 1), "2027-01-05")[0][0])
	la("nến, phụ kiện không có trên bảng BTP: không đụng", m.chay(g.kiem_va_giu, _hang("PKNEN01", 9), "2027-01-05"), ([], None))


@ca("v1096 hai khách cùng lấy chiếc cuối: khoá TRƯỚC, rồi đọc lại cài đặt, bảng BTP và đơn dưới khoá")
def _khoa():
	m = _May(don=[_don("2027-01-05", 4)])
	la("chiếc thứ năm", m.chay(g.kiem_va_giu, _hang("K12", 1), "2027-01-05")[0], [])
	i = m.vet.index("khoa")
	dung("sau khoá đọc lại cài đặt rồi mới đếm: %s" % m.vet, m.vet[i + 1:i + 4] == ["cai_dat_khoa", "btp_khoa", "don_khoa"])
	dung("không đếm đơn trước khoá", not {"don", "don_khoa"} & set(m.vet[:i]))
	# Codex #1078: như MariaDB REPEATABLE READ, câu đọc thường luôn trả ảnh chụp cũ (trần 5), chỉ câu có khoá thấy số vừa lưu.
	for ten, moi in (("hạ trần còn 1", '{"den":"2027-01-31","tran":1}'), ("đóng ngày xa", '{"den":"","tran":5}')):
		ha = _May(cd=lambda vet, khoa, moi=moi: moi if khoa else CH, don=[_don("2027-01-05", 1)])
		dung(ten + " trong lúc khách gửi đơn: theo số mới", "còn 0 cái" in "".join(ha.chay(g.kiem_va_giu, _hang("K12", 1), "2027-01-05")[0]))
	# Ngược lại: ảnh chụp đang đóng thì không được bỏ kiểm.
	dong = _May(cd='{"den":"","tran":5}')
	dung("đang đóng: hết chỗ, không phải nhận không giữ", "còn 0 cái" in "".join(dong.chay(g.kiem_va_giu, _hang("K12", 1), "2027-01-05")[0]))


@ca("v1096 cửa nhận đơn: trong khoảng thì theo trần, sau ngày cuối thì nói rõ ngày cuối, bánh không nhận xa nhắc 3 ngày tới; cài đặt đóng hoặc đọc hỏng thì như trước")
def _cua():
	m = _May(don=[_don("2027-01-05", 4)])
	la("còn 1, đặt 1", m.chay(ton.kiem, _hang("K12", 1), "2027-01-05"), [])
	dung("còn 1, đặt 2", "còn 1 cái" in m.chay(ton.kiem, _hang("K12", 2), "2027-01-05")[0])
	la("đúng ngày cuối 31/01 nhận", m.chay(ton.kiem, _hang("K12", 5), "2027-01-31"), [])
	r = m.chay(ton.kiem, _hang("K12", 1), "2027-02-01")
	la("sau ngày cuối", r, ["Bánh Kem, size 12cm nhận đặt trước tới hết ngày 31/01/2027. Quý khách vui lòng chọn ngày nhận sớm hơn."])
	r = m.chay(ton.kiem, _hang("C12", 1), "2027-01-05")
	dung("bánh thôi làm: %s" % r, len(r) == 1 and "nhận trong 3 ngày tới" in r[0] and "05/01/2027" in r[0])

	def hong(vet, khoa):
		raise RuntimeError("giả lập đứt kết nối")
	for ten, cd in (("bỏ trống ngày cuối", '{"den":"","tran":5}'), ("trần 0", '{"den":"2027-01-31","tran":0}'), ("cài đặt hỏng", "{"), ("đọc lỗi", hong)):
		n = _May(cd=cd)
		r = n.chay(ton.kiem, _hang("K12", 1), "2027-01-05")
		dung("%s: chặn như trước (%s)" % (ten, r), len(r) == 1 and "nhận trong 3 ngày tới" in r[0] and "Zalo" not in r[0])
		dung(ten + ": cửa giữ hàng cũng chặn", "còn 0 cái" in "".join(n.chay(g.kiem_va_giu, _hang("K12", 1), "2027-01-05")[0]))


# ------------------------------------------------------------ thẻ web, màn Kiểm bánh, bản in sẵn

def _the(xa, **k):
	with patch.object(x, "cho_web", lambda dong, nay: xa):
		return _chay(kb._dat_truoc_theo_decor, **k)


@ca("v1096 thẻ web: bánh hết phiếu ngày mai và hết BTP vẫn lên tab khi còn ngày xa; mọi ngày xa đã đủ thì không lên; đóng thì trả như trước")
def _the_web():
	btp = [_dong(ma_hang="BAWC00089", ten_banh="Very Berry", so_btp=0, so_decor=0, hinh="", so_refill=0, refill_tu=None, refill_den=None)]
	xa = {"den": "2026-10-26", "tran": 5, "so_ngay": 2, "ma": {"BAWC00089": {"2026-10-25": 0}}, "thang": {"BAWC00089": {"2026-10": 5}}}
	r = _the(xa, decor=btp)
	la("còn một ngày trống: lên tab, kèm số từng ngày", [(z["ma"], z["con"], z["con_mai"], z["con_xa"], z["xa_ngay"]) for n in r["nhom"] for z in n["sizes"]],
		[("BAWC00089", 5, 0, 0, {"2026-10-25": 0})])
	la("ngày cuối và trần", r["xa"], {"den": "2026-10-26", "tran": 5})
	r = _the(dict(xa, ma={"BAWC00089": {"2026-10-25": 0, "2026-10-26": 0}}), decor=btp)
	la("cả hai ngày xa đã đủ: không lên", r["nhom"], [])
	r = _the(None, decor=[_dong(ma_hang="BAWC00089", ten_banh="Very Berry", so_btp=9, so_decor=0, hinh="", so_refill=0, refill_tu=None, refill_den=None)])
	la("đóng: không có số ngày xa", (r["xa"], ["xa_ngay" in z for n in r["nhom"] for z in n["sizes"]]), (None, [False]))


@ca("v1096 thẻ web và màn Kiểm bánh đọc cùng phép: mã nhận xa, số còn từng ngày; đếm đơn hỏng thì đóng ngày xa, tab vẫn lên")
def _cho_web():
	m = _May(don=[_don("2027-01-05", 2), _don("2026-12-29", 5, ten="DW9")])
	la("cho_web", m.chay(x.cho_web, BTP, NAY), {"den": "2027-01-31", "tran": 5, "so_ngay": 32, "ma": {"K12": {"2027-01-05": 3}, "K16": {}},
		"thang": {m: {"2026-12": 5, "2027-01": 5} for m in ("K12", "K16")}})
	w = m.chay(x.cho_man, BTP, NAY)
	la("cho_man", (w["den"], w["tran"], w["mo"], w["cuoi"], w["ma"], w["xa_nhat"]), ("2027-01-31", 5, 1, "2027-01-31", ["K12", "K16"], "2027-02-26"))
	hong = _May()
	goc = hong.sql
	hong.sql = lambda q, args=None, **k: (_ for _ in ()).throw(RuntimeError("giả lập")) if "Don Web" in q else goc(q, args, **k)
	la("đếm hỏng", hong.chay(x.cho_web, BTP, NAY), None)


@ca("v1096 lưu cài đặt: ghi đúng ô, có tên người và giờ đổi, để lại vết; người không đủ vai bị từ chối, nhập sai không ghi gì")
def _luu():
	from vagabond import btp

	ghi, vet, xong = [], [], []

	class _Vet:
		def __init__(self, d):
			self.d = d

		def insert(self, **k):
			vet.append(self.d)
	m = _May()

	def goi(vai, den, tran):
		with patch.object(frappe, "get_roles", lambda *a: vai, create=True), patch.object(frappe.db, "set_single_value", lambda *a, **k: ghi.append(a), create=True), \
				patch.object(frappe, "get_doc", lambda d: _Vet(d), create=True), patch.object(frappe.db, "get_value", lambda *a, **k: "Người Thử", create=True), \
				patch.object(frappe.db, "commit", lambda: xong.append(1), create=True), patch.object(btp, "bang_btp", lambda: {"dong": []}), \
				patch.object(btp, "BEP_EMAILS", set()):
			return m.chay(btp.luu_web_nhan_xa, den, tran)
	nem("nhân viên bán hàng", lambda: goi(["Sales User"], "2027-01-20", 3), Exception)
	nem("nhập sai", lambda: goi(["Sales Manager"], "2027-01-20", "ba"), Exception)
	la("chưa ghi gì", (ghi, vet, xong), ([], [], []))
	for vai in ("Sales Manager", "Bếp trưởng", "Giám đốc"):
		goi([vai], "2027-01-20", 3)
	la("ba vai được đổi", len(ghi), 3)
	dung("lưu xếp hàng với cửa giữ hàng (đọc có khoá)", "cai_dat_khoa" in m.vet and "cai_dat" not in m.vet)
	la("đúng ô", ghi[0][:2], ("Vagabond Settings", x.O_CAI_DAT))
	d = json.loads(ghi[0][2])
	la("nội dung", (d["den"], d["tran"], d["nguoi"], bool(d["luc"])), ("2027-01-20", 3, "Người Thử", True))
	dung("vết ghi số cũ và số mới: " + vet[0]["content"], "2027-01-31" in vet[0]["content"] and "2027-01-20" in vet[0]["content"])


TON = {"banh": {}, "chi_hien": 1, "dat_truoc": {"xa": {"den": "2027-01-31", "tran": 5}, "nhom": [
	{"ten": "CANDLE", "sizes": [{"cm": 12, "ma": "BAWC00139", "gia": 650000, "con": 5, "con_mai": 0, "con_xa": 0, "xa_ngay": {"2026-12-31": 0, "2027-01-02": 2}}]}]}}


@ca("v1096 bản in sẵn cho Google cùng luật với trang khách: lịch tới 31/01, ngày đã đủ thì ẩn, số còn đúng ngày")
def _in_san():
	bay = datetime.datetime(2026, 12, 27, 10, 0)
	dm = s.danh_muc(TON)
	lich = s.lich_dat_truoc(dm, bay)
	la("lịch: ngày mai rồi từ 01/01 tới 31/01, bỏ 31/12 đã đủ", (lich["ngay"], lich["chon"]), ([1] + list(range(5, 36)), 1))
	la("số còn theo ngày", [s._so_dat_truoc(dm, "BAWC00139", i, bay) for i in (4, 5, 6, 35, 36)], [0, 5, 2, 5, 0])
	cu = s.danh_muc(dict(TON, dat_truoc={"nhom": [{"ten": "CANDLE", "sizes": [{"cm": 12, "ma": "BAWC00139", "gia": 650000, "con": 5, "con_mai": 0, "con_xa": 5}]}]}))
	la("chưa mở: ba ngày tới như trước", s.lich_dat_truoc(cu, bay)["ngay"], [1, 2, 3])


# ------------------------------------------------------------ chạy thật trong node

def _node(tep, cau):
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi" / tep)], capture_output=True, text=True, timeout=120)
	dung("chạy được: " + r.stdout[-1500:] + r.stderr[-600:], r.returncode == 0 and cau in r.stdout)


@ca("v1096 trang đặt bánh chạy thật trong node: lịch tới 31/01, ngày đã đủ thì khoá, giỏ đặt nhiều hơn số còn của ngày thì ngày đó khoá")
def _trang_khach():
	_node("dat_xa_web_1096.mjs", " 0 hong")


@ca("v1096 màn Kiểm bánh chạy thật trong node: dòng Web nhận đặt trước tới, nút Đổi theo quyền, lưu đúng cửa, lỗi thì tấm còn nguyên số vừa gõ")
def _man_kiem_banh():
	_node("kiem_banh_web_xa_1096.js", " 0 ca hong")


assert NGAY  # ngày cố định của _chay (thu_len_web_606), ca thẻ web dựng số ngày xa quanh ngày này
