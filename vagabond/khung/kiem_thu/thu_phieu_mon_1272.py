"""v1272: mỗi lượt gọi chỉ in món của lượt đó, món đã ra phiếu không tự in lại.

Anh Việt 31/12/2026: khách vào sau quét QR gọi thêm mà quầy bar nhận lại phiếu của
món đã ra. Phép tính phần chưa in chạy trên hàm thật của phieu_mon; chuỗi bấm nút ở
hanh_vi/phieu_mon_1272.js; khoá và bảng thật ở kiem_that/thu_phieu_mon_1272.py.
"""
import contextlib
import json
import pathlib
import re
import subprocess
import sys
import types
from unittest.mock import patch

from vagabond import goi_mon_ban as g
from vagabond import phieu_mon as p
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_goi_mon_ban_638 import BH

GOC = pathlib.Path(__file__).resolve().parents[3]
mo_ta_dong = BH.mo_ta_dong

NHOM = {"NUTR01": "Trà", "NUCF01": "Cà phê", "KEM01": "Ice Cream - Kem", "BAWC01": "Bánh lạnh"}


def _dong(ma, sl, tc="", gc="", cb=""):
	return {"item_code": ma, "item_name": ma, "qty": sl, "description": mo_ta_dong(ma, cb, tc, gc) or ma}


class So:
	"""Bill và sổ phiếu giả, chạy trên hàm THẬT của phieu_mon (lay, khong_ra, ghi_luot,
	ghi_sua). Dòng bill đổi tên mỗi lần sửa như ERPNext; `giu_giay` là lần in chưa biết
	giấy có ra không."""

	def __init__(self):
		self.bill, self.so, self.dem, self.huy, self.luot = [], {}, 0, 0, {}

	def _ten(self, dau):
		self.dem += 1
		return "%s%d" % (dau, self.dem)

	def get_all(self, dt, filters=None, **k):
		if dt == "Sales Invoice Item":
			return [dict(d) for d in self.bill]
		if dt == "Item":
			return [{"name": m, "item_group": NHOM.get(m, "")} for m in filters["name"][1]]
		if dt == g.DT:
			return [dict(name=t, mon=json.dumps(m), nhan_luc="2026-12-31 09:00:00") for t, m in reversed(list(self.luot.items()))]
		return [dict(r) for r in self.so.values()]

	def get_value(self, dt, ten, truong=None, as_dict=False):
		if dt == g.DT:
			return {"trang_thai": g.TT_NHAN, "hoa_don": "HD1"} if ten in self.luot else None
		if dt == "Sales Invoice":
			return {"vgb_quay": "TCV", "vgb_so_ban": "5"}
		r = next((r for t, r in self.so.items() if (r["luot"] == ten["luot"] if isinstance(ten, dict) else t == ten)), None)
		return r and r[truong]

	def set_value(self, dt, ten, truong, gt):
		self.so[ten][truong] = gt

	def get_doc(self, d):
		def insert(**k):
			d["name"] = self._ten("lo")
			self.so[d["name"]] = d
		return types.SimpleNamespace(insert=insert, name="lo%d" % (self.dem + 1))

	# Thao tác của người dùng
	def them(self, *dong):
		self.bill += [dict(d, name=self._ten("d")) for d in dong]
		return [d["name"] for d in self.bill]

	def nhan(self, ma, mon, ghi=True):
		self.luot[ma] = mon
		for d in g.dong_phieu_pha(mon) if any(x.get("thanh_phan") for x in mon) else g.dong_hoa_don(mon):
			combo = "KMCB01 - Bộ" if "nhom" in d else ""
			self.them(_dong(d["item_code"], d["qty"], d.get("tuy_chon") or "", "", combo))
		if ghi:
			p.ghi_luot("HD1", ma, mon)

	def sua(self, *moi):
		"""moi: [(tên dòng cũ hay "", dòng)], lập lại mọi dòng với tên mới như pos_sua_don."""
		cu = [t for t, _d in moi]
		p.neo_luot_cu("HD1")
		self.bill = [dict(d, name=self._ten("d")) for _t, d in moi]
		p.ghi_sua("HD1", p.cap_sua([(t, d["name"], d["qty"]) for t, d in zip(cu, self.bill) if t]))
		return [d["name"] for d in self.bill]

	def lay(self):
		r = p.lay("HD1")
		return r, [(m["item_code"], ", ".join(m["tc"]), m["gc"], m["qty"]) for m in r["mon"]]


@contextlib.contextmanager
def _may(khoa=None):
	"""Tầng Frappe giả quanh phieu_mon. Khoá, commit thử riêng ở ca hai máy."""
	so = So()
	bh = types.SimpleNamespace(_kiem_quyen_ban=lambda: None, _pos_lay=lambda n: g.frappe._dict(name=n, vgb_huy=so.huy))
	db = types.SimpleNamespace(commit=lambda: None, get_value=so.get_value, set_value=so.set_value)
	import vagabond

	cu = vagabond.__dict__.get("ban_hang")
	vagabond.ban_hang = bh
	try:
		with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(p.frappe, "db", db), \
				patch.object(p.frappe, "get_all", so.get_all), patch.object(p.frappe, "get_doc", so.get_doc), \
				patch.object(p, "now_datetime", lambda: "2026-12-31 09:15:00"), \
				patch.object(g, "_lay_khoa", khoa or (lambda t, s: True)), patch.object(g, "_nha_khoa", lambda t: None):
			yield so
	finally:
		if cu is None:
			del vagabond.ban_hang
		else:
			vagabond.ban_hang = cu


IT, KO = _dong("NUTR01", 1, "Ít đá"), _dong("NUTR01", 1, "Không đá")
TRA_IT, TRA_KO = ("NUTR01", "Ít đá", "", 1.0), ("NUTR01", "Không đá", "", 1.0)


def _luot(ma, sl, tc=None, tp=None, bo=None):
	d = {"ma": ma, "ten": ma, "sl": sl, "gia": 1000, "tc": tc or [], "tp": tp or []}
	return dict(d, thanh_phan=bo) if bo else d


BO = [{"ma": "NUTR01", "ten": "Trà", "sl": 1, "nhom": "Trà"}, {"ma": "BAWC01", "ten": "Bánh", "sl": 1, "nhom": "Bánh lạnh"}]


@ca("1272 LỖI ANH BÁO: ba lượt QR đã nhận (trùng món, có topping, có combo) thì in hoá đơn không ra lại món nào; lượt nhận trước bản này cũng vậy; lượt không ra giấy thì in bù đúng lượt đó")
def _():
	for ghi in (True, False):
		with _may() as s:
			s.nhan("L1", [_luot("NUTR01", 2, ["Ít đá", "50% đường"]), _luot("BAWC01", 1)], ghi)
			s.nhan("L2", [_luot("NUTR01", 1, ["Ít đá", "50% đường"]), _luot("NUCF01", 1, [], [{"ma": "NUTP01", "ten": "Trân châu", "gia": 1}])], ghi)
			s.nhan("L3", [_luot("KMCB01", 2, bo=BO)], ghi)
			r, mon = s.lay()
			la("không ra lại, có giờ in, không ghi sổ", (mon, r["da_co"], r["lo"]), ([], 1, ""))
			p.khong_ra(luot="L3")
			la("in bù lượt ba", s.lay()[1], [("NUTR01", "", "", 2.0)])
			la("in bù một lần", s.lay()[1], [])


@ca("1272 bill quầy: lần đầu ra đủ món nước, bỏ bánh, có kem; thêm món chỉ ra phần thêm; giấy không ra thì in lại đủ; bill huỷ không in")
def _():
	with _may() as s:
		s.them(_dong("NUTR01", 2, "Ít đá"), _dong("BAWC01", 1), _dong("KEM01", 1))
		r, mon = s.lay()
		la("ra đủ, chưa có lần nào trước", (mon, r["da_co"]), ([("NUTR01", "Ít đá", "", 2.0), ("KEM01", "", "", 1.0)], 0))
		p.khong_ra(lo=r["lo"])
		la("giấy không ra: lấy lại đủ", len(s.lay()[1]), 2)
		s.sua(*[(d["name"], dict(d, qty=3) if d["item_code"] == "NUTR01" else d) for d in s.bill])
		ten = [d["name"] for d in s.bill]
		la("chip: số ly đã ra phiếu theo dòng, bánh không có", p.tinh_trang("HD1"), {ten[0]: 2.0, ten[2]: 1.0})
		s.sua(*[(d["name"], dict(d, qty=2) if d["item_code"] == "NUTR01" else d) for d in s.bill])
		s.them(_dong("NUTR01", 1, "Ít đá"), _dong("NUTR01", 1, "Không đá", "ly giấy"))
		la("chỉ phần thêm", s.lay()[1], [TRA_IT, ("NUTR01", "Không đá", "ly giấy", 1.0)])
		s.them(IT)
		s.huy = 1
		la("bill huỷ", (s.lay()[0]["huy"], s.lay()[1]), (1, []))


@ca("1272 sửa bill: đổi tuỳ chọn ly đã in không ra tờ mới; ly thêm giống ly cũ, ly thay thế, ly bớt rồi gọi lại đều ra phiếu đúng ly; sửa nhiều lần liền nhau")
def _():
	with _may() as s:
		a, = s.them(IT)
		s.lay()
		a, = s.sua((a, KO))
		la("chỉ đổi", s.lay()[1], [])
		a, _b = s.sua((a, KO), ("", IT))
		la("thêm ly giống ly cũ: ra ly mới", s.lay()[1], [TRA_IT])
	with _may() as s:
		a, = s.them(IT)
		s.lay()
		s.sua((a, KO), ("", IT))
		la("đổi và thêm trong một lần sửa", s.lay()[1], [TRA_IT])
	with _may() as s:
		s.them(IT)
		s.lay()
		s.sua(("", KO))
		la("bỏ ly cũ, bấm ly khác", s.lay()[1], [TRA_KO])
	with _may() as s:
		a, = s.them(_dong("NUTR01", 3, "Ít đá"))
		s.lay()
		a, = s.sua((a, IT))
		la("bớt: không ra tờ", s.lay()[1], [])
		a, = s.sua((a, _dong("NUTR01", 2, "Ít đá")))
		la("gọi lại: ra một", s.lay()[1], [TRA_IT])
		s.sua((a, _dong("NUTR01", 3, "Không đá")))
		la("đổi kèm thêm một", s.lay()[1], [TRA_KO])


@ca("1272 Codex PR #1322 vòng 2: ly quầy thêm chưa in nằm trên ly QR giống hệt đã in, đổi ly trên thì phiếu ra đúng ly trên, không ra lại ly QR")
def _():
	with _may() as s:
		tren, = s.them(IT)
		s.nhan("L1", [_luot("NUTR01", 1, ["Ít đá"])])
		duoi = s.bill[-1]["name"]
		s.sua((tren, KO), (duoi, IT))
		la("ra ly trên", s.lay()[1], [TRA_KO])


@ca("1272 Codex PR #1322 vòng 3: lượt QR nhận trước bản này, bớt ly rồi gọi lại, hay bỏ hẳn rồi bấm lại thì ly mới vẫn ra phiếu; chỉ đổi tuỳ chọn thì không; giờ in giữ giờ nhận đơn")
def _():
	for ghi in (True, False):
		with _may() as s:
			s.nhan("L1", [_luot("NUTR01", 2, ["Ít đá"])], ghi)
			a, = s.sua((s.bill[0]["name"], IT))
			la("bớt: không ra tờ", s.lay()[1], [])
			a, = s.sua((a, _dong("NUTR01", 2, "Ít đá")))
			la("gọi lại: ra một", s.lay()[1], [TRA_IT])
			a, = s.sua((a, _dong("NUTR01", 2, "Không đá")))
			la("chỉ đổi tuỳ chọn", s.lay()[1], [])
			s.sua(("", IT))
			la("bỏ hẳn, bấm lại", s.lay()[1], [TRA_IT])
	with _may() as s:
		s.nhan("L1", [_luot("NUTR01", 1, ["Ít đá"])], False)
		s.sua((s.bill[0]["name"], KO))
		la("giờ nhận đơn", s.lay()[0]["luc"], "09:00")


@ca("Tách ly (quầy bar báo 31/12): tách ly đã ra phiếu thì không in lại ly nào; dòng mới in một phần thì chỉ ly chưa in ra phiếu; tách rồi thêm ly thì ra đúng ly thêm")
def _():
	with _may() as s:
		a, = s.them(_dong("NUTR01", 2, "Ít đá"))
		s.lay()
		a, b = s.sua((a, IT), (a, KO))
		la("đã in cả hai", s.lay()[1], [])
		s.sua((a, IT), (b, _dong("NUTR01", 2, "Không đá")))
		la("thêm một ly vào dòng tách", s.lay()[1], [TRA_KO])
	with _may() as s:
		a, = s.them(IT)
		s.lay()
		a, = s.sua((a, _dong("NUTR01", 2, "Ít đá")))
		s.sua((a, IT), (a, KO))
		la("in một trong hai", s.lay()[1], [TRA_KO])
	with _may() as s:
		a, = s.them(_dong("NUTR01", 3, "Ít đá"))
		s.lay()
		s.sua((a, KO), (a, IT), (a, IT))
		la("tách làm ba", s.lay()[1], [])


@ca("Tách ly: giá ly tách lấy từ dòng đã lưu trên máy chủ, không theo giá màn gửi hay giá vừa đổi; trỏ sai món, sai dòng, dòng combo thì là món thêm mới")
def _():
	from vagabond import diem_ban as db

	cu = {"D1": {"item_code": "TRA", "rate": 60000}, "D2": {"item_code": "KEM", "rate": 1, "vgb_combo_luong": 1}}
	it = [{"item_code": "TRA", "dong_goc": "D1", "rate": 60000}, {"item_code": "TRA", "tach_tu": "D1", "rate": 5},
		{"item_code": "BANH", "tach_tu": "D1", "rate": 7}, {"item_code": "KEM", "tach_tu": "D2", "rate": 7}, {"item_code": "TRA", "tach_tu": "X", "rate": 7}]
	it.append({"item_code": "TRA", "dong_goc": "D1", "tach_tu": "D1", "rate": 60000})
	db.gia_dong_tach(it, cu)
	la("dòng gốc không kèm dấu tách", it.pop().get("tach_tu"), None)
	la("giá", [x["rate"] for x in it], [60000, 60000, 7, 7, 7])
	la("dòng giữ giá", db.dong_giu_gia_sua(it, cu), {0, 1})
	la("bỏ dấu tách sai", [x.get("tach_tu") for x in it], [None, "D1", None, None, None])


@ca("Tách ly: hành vi màn Tính tiền và Sửa hoá đơn")
def _():
	r = subprocess.run(["node", str(pathlib.Path(__file__).parent / "hanh_vi" / "tach_ly.js")], capture_output=True, text=True, timeout=60)
	la("node", (r.returncode, "9 ca dat, 0 ca hong" in r.stdout), (0, True))


@ca("1272 Codex PR #1322 vòng 2: máy A đang in, máy B sửa bill, rồi máy A báo giấy không ra: ly đã đổi vẫn chưa ra phiếu nên phải in bù; giấy ra được thì không in lại")
def _():
	for ra_giay in (False, True):
		with _may() as s:
			a, = s.them(IT)
			r, _mon = s.lay()
			a, = s.sua((a, KO))
			s.sua((a, _dong("NUTR01", 1, "Không đá", "mang về")))
			if not ra_giay:
				p.khong_ra(lo=r["lo"])
			la("ra giấy %s" % ra_giay, s.lay()[1], [] if ra_giay else [("NUTR01", "Không đá", "mang về", 1.0)])
	with _may() as s:
		s.them(IT)
		cu = [dict(d) for d in s.bill]
		s.sua((cu[0]["name"], KO))
		s.so["muon"] = {"cach": p.CACH_BILL, "trang_thai": p.TT_DA_IN, "luc": "2026-12-31 09:15:00", "luot": "", "mon": json.dumps([[cu[0]["name"], 1]])}
		la("lần in đọc bill trước khi sửa, ghi sau khi sửa: vẫn tính cho đúng ly", s.lay()[1], [])


@ca("1272 Codex PR #1322 vòng 2: thẻ đơn QR báo combo có ly nước để quầy mở phiếu; combo chỉ có bánh, đơn chỉ có bánh thì không")
def _():
	def the(*mon):
		return g.the_quay({"name": "O2O-1", "ban": "5", "mon": json.dumps(list(mon)), "luc": None}, g.now_datetime())["pha"]

	with patch.object(g, "phut_cho", lambda *a: 0):
		la("cờ pha chế", [the(_luot("KMCB01", 1, bo=BO)), the(_luot("KMCB01", 1, bo=BO[1:])), the(_luot("BAWC01", 1)), the(_luot("NUTR01", 1))], [1, 0, 0, 1])


@ca("1272 luật món nước ở máy chủ trùng màn quầy: mã NU hoặc nhóm nước")
def _():
	la("mã NU, nhóm nước, bánh, topping", [p._la_nuoc("NUXX1", ""), p._la_nuoc("KEM1", "Ice Cream - Kem"), p._la_nuoc("BA1", "Bánh lạnh"), p._la_nuoc("TP1", "Topping")],
		[True, True, False, False])


@ca("1272 màn quầy (node, mã nguồn thật): gọi thêm chỉ in món mới, in hoá đơn không in lại món đã ra, bấm tay thì hỏi, kẹt giấy trả phần món")
def _():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/phieu_mon_1272.js"], cwd=GOC, capture_output=True, text=True, timeout=90)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ số ca", int(re.search(r"(\d+) ca dat, 0 ca hong", r.stdout).group(1)) >= 7)


@ca("1272 hai máy cùng bấm in một bill: máy sau chờ khoá, mở giao dịch mới rồi mới đọc sổ, không ra tờ thứ hai; khoá bận thì báo, không in; khoá bàn lấy trước khoá bill và nhả hết")
def _():
	vet, may = [], {}

	def khoa(ten, giay):
		vet.append(ten)
		if ten.startswith("vgb_phieu_mon") and may.pop("kia", None):
			s = may["s"]
			s.so["kia"] = {"cach": p.CACH_BILL, "trang_thai": p.TT_DA_IN, "luc": "2026-12-31 09:14:00", "luot": "", "mon": json.dumps([[s.bill[0]["name"], 1]])}
		return may.get("khoa", True)

	with _may(khoa) as s:
		s.them(IT)
		may.update(s=s, kia=1)
		# Ảnh chụp giao dịch chỉ mới lại ở commit, như REPEATABLE READ của MariaDB.
		anh, that = {"so": {}}, s.get_all
		p.frappe.db.commit = lambda: anh.update(so=dict(s.so))

		def get_all(dt, **k):
			return [dict(r) for r in anh["so"].values()] if dt == p.DT else that(dt, **k)

		with patch.object(p.frappe, "get_all", get_all), patch.object(g, "_nha_khoa", lambda t: vet.append("nhả " + t)):
			r, mon = s.lay()
			la("không ra tờ trùng", (mon, r["da_co"], r["luc"]), ([], 1, "09:14"))
			ban, bill = g.TEN_KHOA_BAN % ("TCV", "5"), "vgb_phieu_mon:HD1"
			la("thứ tự khoá", vet, [ban, bill, "nhả " + bill, "nhả " + ban])
			may["khoa"] = False
			s.them(IT)
			try:
				s.lay()
				dung("khoá bận phải báo", False)
			except Exception as e:
				dung("câu báo", "máy khác" in str(e))


@ca("Tách ly: nạp cả app, bấm nút thật ở Tính tiền và Sửa hoá đơn, lưu rồi mở lại, từng ly giữ đúng lời dặn")
def _():
	r = subprocess.run(["node", str(pathlib.Path(__file__).parent / "gia_lap_trang.js"), "--tach-ly"], capture_output=True, text=True, timeout=60)
	la("node %s" % r.stderr[-600:], (r.returncode, "tach_ly_trang: đạt" in r.stdout), (0, True))


@ca("Tách ly không đổi tiền giảm của chương trình: mọi cách giảm, một dòng hai ly hay hai dòng một ly đều ra một số")
def _():
	from vagabond import khuyen_mai as km

	def gio(*sl):
		return [{"i": i, "item_code": ma, "qty": n, "rate": g, "tien": n * g, "nhom": "Trà", "ten": ma} for i, (ma, n, g) in enumerate(sl)]
	mot, hai = gio(("TRA", 2, 50000), ("BANH", 1, 90000)), gio(("TRA", 1, 50000), ("TRA", 1, 50000), ("BANH", 1, 90000))
	ud = [{"vai_tro": "Uu dai", "item_code": "TRA", "so_luong": 1, "kieu_giam": "So tien", "gia_tri": 10000}]
	dk = [{"vai_tro": "Dieu kien", "item_code": "TRA", "so_luong": 1}]
	for ten, k, mong in (
		("giảm món theo số tiền", {"cach_thuc": "Giam gia mon", "pham_vi": "Mon chi dinh", "dong_mon": ud}, 10000),
		("giảm món theo phần trăm", {"cach_thuc": "Giam gia mon", "pham_vi": "Mon chi dinh", "dong_mon": [dict(ud[0], kieu_giam="Phan tram", gia_tri=10)]}, 10000),
		("giảm cả hoá đơn", {"cach_thuc": "Giam tong hoa don", "kieu_giam": "So tien", "gia_tri": 50000}, 50000),
		("đồng giá", {"cach_thuc": "Dong gia", "gia_dong": 45000, "pham_vi": "Mon chi dinh", "dong_mon": ud}, 10000),
		("mua một tặng một", {"cach_thuc": "Mua X tang Y", "dong_mon": dk + [{"vai_tro": "Uu dai", "item_code": "TRA", "so_luong": 1}]}, 50000),
	):
		with patch.object(km, "_ten_mon", lambda ma: ma):
			la(ten, [km._tinh_mot(k, g, 190000)["giam"] for g in (mot, hai)], [mong, mong])
