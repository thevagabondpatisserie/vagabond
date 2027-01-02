"""v1117 (anh Việt 27/12/2026) khách tự dùng điểm trên link của đơn chat, tầng khung. Dữ liệu giả.

Chạy thật cua_don.sua và diem_don trên một đơn giả: số điểm trong sổ luôn bằng số điểm đơn đang giữ, dù khách bấm hai lần,
chuyển theo số cũ, Sales bớt món hay huỷ đơn. Trên ERPNext thật: kiem_that/thu_diem_don_1117."""

import datetime
import json
import subprocess
import sys
import types
import unittest.mock as um
from contextlib import ExitStack

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import _mo_dun_gia, frappe
from vagabond.khung.kiem_thu.thu_so_don_erp_965 import SP, THE

if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda *a, **k: (lambda f: f)

from vagabond import cua_don as C  # noqa: E402
from vagabond import diem_don as D  # noqa: E402
from vagabond import diem_don_thuan as T  # noqa: E402
from vagabond import diem_otp  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402
from vagabond import trang_don_thuan as TT  # noqa: E402
from vagabond.thu_ho_quay import con_sau_quay  # noqa: E402

SDT2 = "0900000118"
MA, SDT, LINK = "VGB2612E0042", "0900000117", "vgb2612e0042-k7m2xq9p"
CD = {"quy_doi": 1.0, "tran_pt": 50.0, "bill_toi_thieu": 10000.0}


def _o(**k):
	return S.ap_than({}, dict({"bill_full_name": "Khách Giả", "bill_phone_number": SDT, "items": [{"variation_id": "A", "quantity": 4}],
		"shipping_address": {"address": "1 Đường Bịa"}, "shipping_fee": 30000}, **k), SP, THE)


@ca("v1117 số điểm dùng được: tối đa 50% tiền bánh sau giảm giá, không tính phí giao; không quá số dư, không quá số còn phải trả; phần còn lại đủ mức trả thẻ")
def _duoc_dung():
	o = _o(total_discount=100000)
	la("tiền bánh", T.tien_banh(o), 300000)
	for ten, so_du, con, mong in (("dư điểm", 900000, 330000, 150000), ("ít điểm", 40000, 330000, 40000), ("đã cọc gần đủ", 900000, 100000, 100000),
			("còn lẻ dưới 10.000", 145000, 150000, 140000), ("đã trả đủ", 900000, 0, 0), ("không có điểm", 0, 330000, 0)):
		la(ten, T.duoc_dung(o, so_du, con, CD), (mong, mong))
	la("bill nhỏ: tiền bánh còn lại từ 10.000", T.duoc_dung(_o(items=[{"variation_id": "A", "quantity": 1}], total_discount=88000), 900000, 42000, CD), (2000, 2000))
	la("đổi 2 điểm được 1 đồng", T.duoc_dung(o, 900000, 330000, dict(CD, quy_doi=0.5)), (300000, 150000))
	la("ba số cuối", [T.duoi_so(x) for x in (SDT, "", "123")], ["117", "", ""])


@ca("v1117 đơn giữ điểm: tổng trừ đúng, nơi đọc đơn thấy phần điểm trong giảm giá, tính lại từ bản đã đọc không trừ hai lần; bên ngoài không gửi được ô điểm")
def _tong():
	o = T.dat(_o(total_discount=100000), 150000, 150000, "KH")
	la("tổng", (o["total_price_after_sub_discount"], o["con_thu"], o["total_discount"]), (180000, 180000, 100000))
	h = S.hien(MA, o, datetime.datetime(2026, 12, 27), datetime.datetime(2026, 12, 27))
	la("đơn đọc ra", (h["total_discount"], h["tien_diem"], "giam_diem" in h, h["total_price_after_sub_discount"]), (250000, 150000, False, 180000))
	la("tính lại từ bản đọc ra", S.tinh_tien(dict(h))["total_price_after_sub_discount"], 180000)
	la("sửa giảm giá không xoá điểm", S.ap_than(o, {"total_discount": 0}, SP, THE)["total_price_after_sub_discount"], 280000)
	la("ô điểm không nhận từ ngoài", C._than({"giam_diem": 1, "diem_tru": 1, "diem_khach": "X", "note": "a"}), {"note": "a"})


@ca("v1117 đơn đổi khi đang giữ điểm: huỷ trả hết, bớt món về 50%, khách chuyển theo số cũ trả đúng phần thừa, đổi cài đặt điểm không làm đơn đã trả đủ thành thiếu")
def _con_giu():
	cu = T.dat(_o(), 200000, 200000, "KH")
	la("gốc", cu["total_price_after_sub_discount"], 230000)

	def sau(c=CD, **than):
		return T.con_giu(cu, S.ap_than(cu, than, SP, THE), c)

	la("không đổi", sau(note="a"), (200000, 200000))
	la("huỷ, xoá", [sau(status=6), sau(status=7)], [(0, 0), (0, 0)])
	la("bớt món", sau(items=[{"variation_id": "A", "quantity": 3}]), (150000, 150000))
	la("thêm giảm giá", sau(total_discount=300000), (50000, 50000))
	la("thêm món thì giữ", sau(items=[{"variation_id": "A", "quantity": 5}]), (200000, 200000))
	la("chuyển đúng số mới", sau(bank_payments={"G": 230000}), (200000, 200000))
	la("chuyển theo số cũ", sau(bank_payments={"G": 430000}), (0, 0))
	la("chuyển dư một phần", sau(bank_payments={"G": 300000}), (130000, 130000))
	la("trả đủ rồi mới đổi cài đặt", sau(dict(CD, tran_pt=10.0), bank_payments={"G": 230000}), (200000, 200000))
	la("chưa trả thì đủ tiền sau khi bớt", T.sau_sua(cu, {"tien_mon": 200000, "giam": 0, "phi_khach": 30000}, CD), 100000)
	hai = T.dat(_o(), 400000, 200000, "KH")
	la("2 điểm 1 đồng", T.con_giu(hai, S.ap_than(hai, {"items": [{"variation_id": "A", "quantity": 2}]}, SP, THE), dict(CD, quy_doi=0.5)), (200000, 100000))


class _Kho:
	"""Một đơn, một khách, một sổ điểm. Khoá, đọc, ghi đi qua mã thật của cua_don.sua và diem_don."""

	def __init__(self, diem=500000, **than):
		self.o, self.so = _o(**than), [("KH", diem, "Dieu chinh", "")]
		self.doc = {"du_lieu": json.dumps(self.o), "trang_thai": 0}
		self.phien, self.hd, self.xe, self.vd, self.vet, self.yc, self.xong, self.zalo, self.khach, self.han = True, 0, 0, [], [], [], [], [], {"name": "KH", "vgb_hang": "GOLD"}, None
		self.tt_the = "chuyen_khoan"
		self.so_phien, self.giao = SDT, datetime.datetime(2026, 12, 20)
		self.quay, self.kenh = 0, {"zalo": 1, "whatsapp": 1}

	def so_du(self, *_a):
		return sum(x[1] for x in self.so)

	def giu(self):
		return -sum(x[1] for x in self.so if x[3])

	def raw(self):
		return json.loads(self.doc["du_lieu"])

	def don(self, ma=MA):
		return S.hien(MA, self.raw(), datetime.datetime(2026, 12, 27), datetime.datetime(2026, 12, 27))

	def chay(self, ham):
		k = self

		class Ban(dict):
			name, giao_luc, creation, modified, flags = MA, None, "2026-12-27", "2026-12-27", Doi()

			def __getattr__(s, t):
				return s.get(t)

			def is_new(s):
				return False

			def save(s):
				k.doc.update({a: s[a] for a in ("du_lieu", "trang_thai") if a in s})

		frappe_db = Doi(sql=lambda cau, ts=None, **kw: [[self.giao]] if "giao_luc" in cau else [[MA]] if "So Don" in cau or "Customer" in cau or "Hop Thu" in cau else [], commit=lambda: None, rollback=lambda: None,
			exists=lambda dt, loc=None: k.hd if dt == "Sales Invoice" else k.xe if dt == "Van Don" else 0, get_value=lambda dt, n, o, **kw: self.doc.get("phai_tra"), set_value=lambda *a, **kw: None)
		the = Doi(name="DHT-1", ma_don=MA, tam=0, han_tra=self.han, hoi_thoai="HT", du_lieu=json.dumps({"thanh_toan": self.tt_the}), tong=0)
		with ExitStack() as st:
			for p in (um.patch.object(frappe, "db", frappe_db, create=True), um.patch.object(C, "_dat_qua", lambda o, luc, ma=None: (o, [])), um.patch.object(frappe, "get_doc", lambda *a, **kw: Ban(du_lieu=self.doc["du_lieu"]), create=True), um.patch.object(frappe, "enqueue", lambda *a, **kw: None, create=True),
					um.patch.object(frappe, "get_all", lambda dt, **kw: list(self.vd) if dt == "Van Don" else list(self.yc), create=True), um.patch.object(C, "get_datetime", lambda x: datetime.datetime(2026, 12, 27) if x else None),
					um.patch.object(C, "_san_pham", lambda items: SP), um.patch.object(C, "_ten_the", lambda: THE), um.patch.object(C, "_keo_ngay", lambda g: None), um.patch.object(C, "doc", self.don), um.patch.object(C, "quet_tien", lambda ds: self.quet and self.quet()),
					um.patch.object(C, "xong_tien", lambda ma, bao=True: self.xong.append(ma)), um.patch.object(D, "_cd", lambda: CD), um.patch.object(D, "_the", lambda ma, *c, khoa=False: the), um.patch.object(D, "_han_bo", lambda: datetime.datetime(2026, 12, 24)), um.patch.object(D, "_ghi_vet", lambda ma, chu: self.vet.append(chu)),
					um.patch.object(D, "dong_bo_tong", lambda ma: None), um.patch.object(D, "_mo", lambda ma, o: not self.hd and not self.xe), um.patch.object(D, "now_datetime", lambda: datetime.datetime(2026, 12, 27)), um.patch.object(D, "get_datetime", lambda x: x),
					um.patch.object(D, "_khach_duoc", lambda sdt: self.khach if sdt == SDT else {"name": "KH2"} if sdt == SDT2 else None),
					_mo_dun_gia("khach_hang", _ghi_so_diem=lambda kh, d, loai, hd=None, gc="": self.so.append((kh, d, loai, gc))),
					_mo_dun_gia("diem_web", phien_dung_so=lambda sdt: self.phien and sdt == self.so_phien, _so_du_khoa=self.so_du), um.patch.object(diem_otp, "_so_du", self.so_du),
					_mo_dun_gia("the_so_don", con_phai_tra=lambda ma, o=None: con_sau_quay(o, {"so": self.quay}) if self.quay else o["con_thu"]), _mo_dun_gia("zalo_kich_ban", cho_hoan_diem=lambda *a: self.zalo.append(a)),
					_mo_dun_gia("kenh_khach", kenh_mo=lambda c: self.kenh), _mo_dun_gia("thanh_toan", chuan_bi_yeu_cau=lambda ma: self.yc.append(self.don()["con_thu"])),
					_mo_dun_gia("hop_thu_don", DT="Vagabond Don Hop Thu", _du_lieu=lambda d: json.loads(d["du_lieu"])),
					_mo_dun_gia("trang_don", tim=lambda m: the if m == LINK else None, quen_tien=lambda ma: None, xem=lambda m: {"ok": 1})):
				st.enter_context(p)
			return ham()

	quet = None

	def trang(self, da_tra=False, het_han=0):
		return self.chay(lambda: D._cho_trang(Doi(ma_don=MA, tam=0), da_tra, het_han))


def _khop(ten, k, giu):
	"""Điều phải luôn đúng: sổ điểm và đơn cùng một số."""
	o = k.raw()
	la(ten + ": sổ điểm và đơn khớp", (k.giu(), T.dang_dung(o)), (giu, (giu, giu)))


@ca("v1117 trang chỉ báo số dư sau khi xác thực đúng số đặt bánh; đơn đã trả, hết hạn, đã gọi xe, ghi sổ hoá đơn hay khách không đủ điều kiện thì không hiện khối điểm")
def _trang():
	k = _Kho()
	k.phien = False
	x = k.trang()
	la("chưa xác thực", x, {"tt": "can_xac_thuc", "duoi": "117", "kenh": ["zalo", "whatsapp"]})
	k.kenh = {"zalo": 1, "whatsapp": 0}
	la("chỉ hiện kênh đã cài", k.trang()["kenh"], ["zalo"])
	k.phien = True
	la("đã xác thực", k.trang(), {"tt": "dung_duoc", "so_du": 500000, "diem": 200000, "tien": 200000})
	la("ẩn", [k.trang(da_tra=True), k.trang(het_han=1)], [None, None])
	for ten, o in (("hoá đơn ghi sổ", "hd"), ("đã gọi xe", "xe")):
		setattr(k, o, 1)
		la(ten, k.trang(), None)
		setattr(k, o, 0)
	k.khach = None
	la("khách không đủ điều kiện", k.trang(), None)
	la("quầy đã thu đủ", (setattr(k, "khach", {"name": "KH"}), setattr(k, "quay", 430000), k.trang())[2], None)
	la("không có điểm", _Kho(diem=0).trang(), None)


@ca("v1117 khách bấm Dùng điểm: trừ một lần dù bấm hai lần, mã QR lập lại theo số mới; bấm bỏ thì trả đủ; số trên trang đã cũ thì không trừ")
def _dung():
	k = _Kho()
	k.yc = ["YC-1"]
	r = k.chay(lambda: D.dung(LINK, "200000"))
	la("lần một", (r["ok"], k.don()["con_thu"], k.yc), (1, 230000, ["YC-1", 230000]))
	k.chay(lambda: D.dung(LINK, "200000"))
	_khop("bấm hai lần", k, 200000)
	la("trang", k.trang(), {"tt": "da_dung", "diem": 200000, "tien": 200000, "bo": 1})
	k.phien = False
	la("người khác mở link: thấy đã dùng, không bỏ được", (k.trang()["bo"], k.chay(lambda: D.bo(LINK))["ok"]), (0, 0))
	k.phien = True
	k.chay(lambda: D.bo(LINK))
	_khop("bỏ dùng", k, 0)
	la("số dư về đủ, mã QR về số cũ", (k.so_du(), k.yc[-1], len(k.vet)), (500000, 430000, 2))
	la("số cũ trên trang", (k.chay(lambda: D.dung(LINK, "150000"))["ok"], k.giu()), (0, 0))


@ca("v1117 không trừ điểm: chưa xác thực, link lạ, link hết hạn, đơn huỷ, đã gọi xe, hay tiền vừa về đủ")
def _khong_dung():
	for ten, dat in (("chưa xác thực", {"phien": False}), ("không đủ điều kiện", {"khach": None}), ("link hết hạn", {"han": datetime.datetime(2026, 12, 26)}), ("ghi sổ hoá đơn", {"hd": 1}), ("đã gọi xe", {"xe": 1}), ("quầy đã thu", {"quay": 430000})):
		k = _Kho()
		for a, b in dat.items():
			setattr(k, a, b)
		k.chay(lambda: D.dung(LINK, "200000"))
		_khop(ten, k, 0)
	k = _Kho(status=6)
	k.chay(lambda: D.dung(LINK, "200000"))
	_khop("đơn huỷ", k, 0)
	k = _Kho()
	la("link lạ", (k.chay(lambda: D.dung("khac", "200000"))["ok"], k.giu()), (0, 0))
	k.quet = lambda: C.sua(MA, {"bank_payments": {"G": 430000}})
	k.chay(lambda: D.dung(LINK, "200000"))
	_khop("tiền vừa về đủ", k, 0)


@ca("v1117 Codex #1098: Sales đổi số người đặt trong lúc yêu cầu của khách đang chờ khoá thì phiên của số cũ không trừ, không bỏ điểm; điểm của khách trước thì khách mới không bỏ được")
def _doi_so():
	k = _Kho()
	k.quet = lambda: C.sua(MA, {"bill_phone_number": SDT2})
	la("dùng điểm bị từ chối", k.chay(lambda: D.dung(LINK, "200000"))["ok"], 0)
	_khop("số cũ không trừ", k, 0)
	k = _Kho()
	k.chay(lambda: D.dung(LINK, "200000"))
	k.quet = lambda: C.sua(MA, {"bill_phone_number": SDT2})
	la("bỏ điểm bị từ chối", k.chay(lambda: D.bo(LINK))["ok"], 0)
	_khop("số cũ không bỏ", k, 200000)
	k.so_phien = SDT2
	la("khách mới không bỏ điểm của khách trước", (k.trang()["bo"], k.chay(lambda: D.bo(LINK))["ok"]), (0, 0))
	_khop("giữ nguyên", k, 200000)


@ca("v1117 đơn đang giữ điểm mà khách chuyển theo số cũ, Sales bớt món hay huỷ: trả điểm ngay trong lượt ghi đơn, đơn thành đủ tiền; làm lại không trả thêm; hoá đơn đã ghi sổ thì không đổi tổng")
def _tra_lai():
	def co():
		k = _Kho()
		k.chay(lambda: D.dung(LINK, "200000"))
		return k

	k = co()
	for _i in range(2):
		k.chay(lambda: C.sua(MA, {"bank_payments": {"G": 430000}}))
	_khop("trả theo số cũ", k, 0)
	la("đủ tiền, không dư", (k.don()["con_thu"], k.don()["total_price_after_sub_discount"], k.don()["prepaid"], len(k.vet)), (0, 430000, 430000, 2))
	k = co()
	k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 3}]}))
	_khop("bớt món", k, 150000)
	k = co()
	for _i in range(2):
		k.chay(lambda: C.sua(MA, {"status": 6}, ly_do="Khách đổi ý"))
	_khop("huỷ", k, 0)
	la("báo khách đúng một lần", (k.zalo, k.so_du()), ([("KH", MA, 200000)], 500000))
	k = co()
	k.hd = 1
	k.chay(lambda: C.sua(MA, {"bank_payments": {"G": 430000}}))
	_khop("đã ghi sổ hoá đơn", k, 200000)


@ca("v1404 Sales sửa nhầm rồi sửa lại: điểm khách đã dùng về đúng như cũ, đơn đã trả đủ không thành thiếu tiền; sửa qua lại nhiều lần sổ điểm vẫn khớp")
def _sua_nham():
	# Đúng việc Loan Anh báo 02/01/2027: khách dùng ít điểm, trả thẻ đủ, Sales bỏ nhầm phí giao rồi đặt lại.
	k = _Kho(diem=11400)
	k.chay(lambda: D.dung(LINK, "11400"))
	k.chay(lambda: C.sua(MA, {"bank_payments": {"G": 418600}}))
	la("đã trả đủ", (k.don()["con_thu"], k.don()["total_price_after_sub_discount"]), (0, 418600))
	for _i in range(3):
		k.chay(lambda: C.sua(MA, {"shipping_fee": 0}))
		_khop("bỏ phí giao", k, 0)
		k.chay(lambda: C.sua(MA, {"note": "gọi trước"}))
		_khop("sửa ghi chú không đụng điểm", k, 0)
		k.chay(lambda: C.sua(MA, {"shipping_fee": 30000}))
		_khop("đặt lại phí giao", k, 11400)
		la("khách không thiếu, không dư", (k.don()["con_thu"], k.don()["total_price_after_sub_discount"], k.so_du(), "diem_cho_lai" in k.don()), (0, 418600, 0, False))
	dung("có vết", "giữ lại 11.400 điểm" in k.vet[-1])

	def sua_phi(k, *ds):
		for p in ds:
			k.chay(lambda: C.sua(MA, {"shipping_fee": p}))

	k = _Kho(diem=11400)
	k.chay(lambda: D.dung(LINK, "11400"))
	k.chay(lambda: C.sua(MA, {"bank_payments": {"G": 418600}}))
	sua_phi(k, 25000)
	_khop("trả một phần", k, 6400)
	sua_phi(k, 20000)
	_khop("trả thêm một phần", k, 1400)
	sua_phi(k, 30000)
	_khop("cộng dồn đủ hai lần trả", k, 11400)
	la("đủ tiền", k.don()["con_thu"], 0)

	k = _Kho()
	k.chay(lambda: D.dung(LINK, "200000"))
	for sl, giu in ((3, 150000), (4, 200000), (5, 200000)):
		k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": sl}]}))
		_khop("chưa trả tiền, %s món" % sl, k, giu)


@ca("v1404 không tự giữ lại điểm khi: khách đã trả đủ theo số cũ, đã tiêu điểm đó, đổi người đặt, đơn huỷ, khách tự bỏ điểm, quầy đã thu, hoá đơn đã ghi sổ")
def _khong_giu_lai():
	def co(tra=418600):
		k = _Kho(diem=11400)
		k.chay(lambda: D.dung(LINK, "11400"))
		if tra:
			k.chay(lambda: C.sua(MA, {"bank_payments": {"G": tra}}))
		return k

	k = co(430000)
	_khop("trả theo số cũ", k, 0)
	k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 5}]}))
	_khop("trả theo số cũ rồi thêm món", k, 0)

	def sau(ham, giu=0):
		k = co()
		k.chay(lambda: C.sua(MA, {"shipping_fee": 0}))
		ham(k)
		k.chay(lambda: C.sua(MA, {"shipping_fee": 30000}))
		_khop("giữ %s" % giu, k, giu)
		return k

	sau(lambda k: k.so.append(("KH", -11400, "Tru", "")))
	sau(lambda k: k.so.append(("KH", -5000, "Tru", "")), 1400)  # còn 6.400 điểm; phần khách trả thêm không dưới 10.000
	sau(lambda k: k.chay(lambda: C.sua(MA, {"bill_phone_number": SDT2})))
	sau(lambda k: setattr(k, "khach", None))
	sau(lambda k: setattr(k, "hd", 1))
	sau(lambda k: setattr(k, "quay", 11400))
	k = sau(lambda k: k.chay(lambda: C.sua(MA, {"status": 6}, ly_do="Khách đổi ý")))
	k.chay(lambda: C.sua(MA, {"status": 1, "shipping_fee": 40000}))
	_khop("mở lại đơn đã huỷ", k, 0)

	k = co(0)
	k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 1}], "total_discount": 88000}))
	_khop("bớt món chưa trả tiền", k, 2000)
	k.chay(lambda: D.bo(LINK))
	k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 4}], "total_discount": 0}))
	_khop("khách tự bỏ điểm thì thôi", k, 0)


@ca("v1404 Codex #1500: quầy thu hộ rồi Sales ghi lại đúng khoản đó vào ô tiền mặt thì chỉ tính một lần khi giữ lại điểm")
def _quay_ghi_lai():
	for ten, than in (("chưa ghi lại", {}), ("đã ghi lại", {"cash": 130000})):
		k = _Kho()
		k.chay(lambda: D.dung(LINK, "200000"))
		k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 2}]}))
		_khop(ten + ", bớt món", k, 100000)
		k.quay = 130000
		k.chay(lambda: C.sua(MA, dict(than, note="a")))
		k.chay(lambda: C.sua(MA, {"items": [{"variation_id": "A", "quantity": 4}]}))
		_khop(ten + ", đặt lại món", k, 200000)


@ca("v1404 thẻ Sửa đơn xem trước ra đúng tổng sẽ lưu, kể cả phần điểm trả lại và giữ lại; xem trước không ghi gì")
def _xem_truoc():
	def xem(k, sl, phi, sdt=SDT):
		p = {"mon": [{"ma": "A", "gia": 100000, "sl": sl}], "phi_giao": phi, "sdt": sdt}

		def ham():
			frappe.db.get_value = lambda *a, **kw: k.doc["du_lieu"]
			return D.tong_sua(MA, p)["tong"]

		return k.chay(ham)

	k = _Kho(diem=11400)
	k.chay(lambda: D.dung(LINK, "11400"))
	k.chay(lambda: C.sua(MA, {"bank_payments": {"G": 418600}}))
	for phi, mong in ((0, 400000), (30000, 418600), (50000, 438600)):
		la("xem trước phí %s" % phi, (xem(k, 4, phi), len(k.so)), (mong, len(k.so)))
		k.chay(lambda: C.sua(MA, {"shipping_fee": phi}))
		la("lưu phí %s" % phi, k.don()["total_price_after_sub_discount"], mong)
	# Codex #1500: vừa đặt lại phí giao vừa đổi người đặt thì điểm của người cũ không giữ lại, xem trước phải thấy trước.
	k.chay(lambda: C.sua(MA, {"shipping_fee": 0}))
	la("xem trước khi đổi người đặt", xem(k, 4, 30000, "0900 000 118"), 430000)
	k.chay(lambda: C.sua(MA, {"shipping_fee": 30000, "bill_phone_number": SDT2}))
	_khop("đổi người đặt", k, 0)
	la("lưu đúng số đã xem", k.don()["total_price_after_sub_discount"], 430000)


@ca("v1117 lưới định kỳ: đơn huỷ hay quá ngày nhận mà chưa trả thì trả điểm một lần; trả lúc nhận, đã trả một phần, bánh đã đi hoặc không có vận đơn thì giữ nguyên")
def _luoi():
	def thu(vd=("Chờ giao",), **dat):
		k = _Kho()
		k.chay(lambda: D.dung(LINK, "200000"))
		o = k.raw()
		o.update(dat.pop("don", {}))
		k.doc["du_lieu"] = json.dumps(S.tinh_tien(o))
		k.vd = list(vd)
		for a, b in dat.items():
			setattr(k, a, b)
		r = [k.chay(lambda: D.tra_neu_bo(MA)) for _i in range(2)]
		_khop("lưới %s %s" % (vd, sorted(dat)), k, 0 if r[0] else 200000)
		return r

	la("bỏ không trả", thu(), [True, False])
	la("huỷ mà còn giữ", thu(vd=(), don={"status": 6}), [True, False])
	la("giữ nguyên", [thu(tt_the="tien_mat")[0], thu(don={"cash": 50000})[0], thu(vd=("Đã giao",))[0], thu(vd=("Chờ khách lấy",))[0], thu(vd=())[0], thu(quay=1000)[0], thu(hd=1)[0], thu(giao=datetime.datetime(2026, 12, 30))[0], thu(giao=None)[0]], [False] * 9)
	# Codex #1098: khách đã chuyển đúng số được yêu cầu, sao kê có rồi mà nhịp 5 phút chưa ghi lên đơn.
	la("tiền vừa về", thu(quet=lambda: C.sua(MA, {"bank_payments": {"G": 230000}})), [False, False])


@ca("v1117 mã xác thực gửi về số đọc từ đơn, không nhận số từ trang, không trả số về trang")
def _ma():
	gui = []
	k = _Kho()
	with _mo_dun_gia("thanh_vien", gui_ma=lambda sdt, kenh=None: gui.append((sdt, kenh)) or {"ok": 1, "so": "xxx117"}, xac_thuc=lambda sdt, ma: gui.append((sdt, ma)) or {"ok": 1}):
		r = k.chay(lambda: D.gui_ma(LINK, "zalo"))
		k.chay(lambda: D.gui_ma(LINK, "whatsapp"))
		k.chay(lambda: D.xac_thuc(LINK, "123456"))
		la("đúng số trên đơn", (gui, r), ([(SDT, "zalo"), (SDT, "whatsapp"), (SDT, "123456")], {"ok": 1}))
		la("link lạ", (k.chay(lambda: D.gui_ma("khac", "zalo"))["ok"], k.chay(lambda: D.xac_thuc("khac", "1"))["ok"], len(gui)), (0, 0, 3))
		k.khach = None
		la("khách không đủ điều kiện thì không gửi tin", (k.chay(lambda: D.gui_ma(LINK, "zalo"))["ok"], len(gui)), (0, 3))


@ca("v1117 trang link và trang đăng nhập Club chạy thật: chưa đăng nhập không lộ số dư; Club hỏi mã qua Zalo hoặc WhatsApp cho đúng số trên đơn rồi quay về đơn; bật tắt Dùng điểm thì số tiền đổi theo")
def _js():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/diem_don_1117.js"], capture_output=True, text=True, timeout=60)
	la("mọi điều đều đúng", (r.stdout or r.stderr)[-600:], '["đủ 15"]')


@ca("v1117 thẻ Điểm thành viên trên link đơn dùng đúng kiểu thẻ Thành viên của trang đặt bánh, không vẽ kiểu riêng")
def _mot_kieu():
	import re

	def lay(tep):
		return [x.strip() for x in open(tep, encoding="utf-8") if re.match(r"\s*html body \.(tv-the|tv-dau|tv-dia|tv-tieu|tv-phu|tv-nut|tv-xac|tv-cong-tac|tv-ct-chu)\b", x)]

	goc = lay("vagabond/public/web_vue/banh/banh.css")
	dung("có đọc được", len(goc) > 10)
	la("trùng từng dòng", lay("vagabond/trang/tt.html"), goc)


@ca("v1117 lịch trả điểm có chạy; chữ trên trang viết trang trọng")
def _lich():
	h = open("vagabond/hooks.py", encoding="utf-8").read()
	dung("lịch", '"vagabond.diem_don.quet_tra_diem"' in h)
	dung("chữ", not [x for x in ("tiệm", "nhé", " ạ") if x in " ".join(T.CAU.values()).lower()])
	dung("hạn link dùng chung một phép", TT.con_giay(None, None) is None)


@ca("v1120 cùng loại góp ý Codex #1098: quầy đã thu hộ một phần thì khách không đổi điểm trên link nữa; chưa thu thì đổi được")
def _quay_da_thu():
	for ten, thu, khoa, xe, mong in (("chưa thu", {}, "", 0, True), ("quầy đã thu", {MA: {"so": 50000}}, "", 0, False), ("đơn khoá", {}, "Đơn đã giao.", 0, False), ("đã gọi xe", {}, "", 1, False)):
		with _mo_dun_gia("don_erp", _ly_do_khoa=lambda o: khoa), _mo_dun_gia("thu_ho_quay", da_thu_theo_don=lambda ds: thu), um.patch.object(frappe, "db", Doi(exists=lambda *a: xe), create=True):
			la(ten, D._mo(MA, _o()), mong)


@ca("v1120 Codex #1098: đơn đủ tiền nhờ điểm vẫn được dò sao kê; đơn đủ tiền không giữ điểm, không trả thẻ thì thôi dò")
def _do_khi_giu_diem():
	don = [Doi(name=n, phai_tra=p, da_tra=d, onepay_gd=g) for n, p, d, g in (("VGB1", 200, 150, ""), ("VGB2", 150, 150, ""), ("VGB3", 150, 150, ""), ("VGB4", 150, 150, '[{"trang_thai": "da_ghi"}]'))]
	for ten, giu, mong in (("có điểm", ["VGB2"], ["VGB1", "VGB2", "VGB4"]), ("không điểm", [], ["VGB1", "VGB4"])):
		do, quen = [], []
		with _mo_dun_gia("ban_hang", _sepay_theo_don=lambda shop, ds: do.extend(ds) or {"VGB1": {"gd": ["BT"]}, "VGB4": {"gd": []}}), _mo_dun_gia("trang_don", quen_tien=quen.append), \
				um.patch.object(C, "_ghi_tien", lambda ma, gd: len(gd)), um.patch.object(frappe, "db", Doi(commit=lambda: None), create=True), um.patch.object(frappe, "get_all", lambda *a, **k: don, create=True), um.patch.object(D, "ma_dang_giu", lambda chi=None: giu), \
				um.patch.object(C, "doc_pancake", lambda: False), um.patch("vagabond.lib.cfg", lambda: Doi(pancake_shop_id="1")), um.patch.object(C, "add_days", lambda *a: "2026-12-01"), um.patch.object(C, "nowdate", lambda: "2026-12-27"):
			C.quet_tien()
		la(ten, do, mong)
		la("đơn vừa ghi tiền thì trang của khách đọc lại ngay", quen, ["VGB1"])
	hoi = []
	with um.patch.object(frappe, "db", Doi(sql=lambda cau, ts: hoi.append((" in %s" in cau.split("and")[0], ts[0])) or [["Đơn đặt trước VGB2"]]), create=True):
		la("chỉ hỏi đúng mã cần", (D.ma_dang_giu(["VGB2"]), D.ma_dang_giu([]), D.ma_dang_giu()), (["VGB2"], [], ["VGB2"]))
	la("câu hỏi sổ điểm", hoi, [(True, ("Đơn đặt trước VGB2",)), (False, "Đơn đặt trước VGB%")])
