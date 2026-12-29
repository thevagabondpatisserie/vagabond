# -*- coding: utf-8 -*-
"""v1222 (anh Việt 30/12/2026): tin hẹn gửi từ Zalo của giám đốc. Ca khẳng định việc KHÔNG được xảy ra: tin chưa duyệt tự đi, gửi hai lần,
gửi sai người, tài khoản soạn đọc được Zalo. Mã trang, tên, tin trong ca đều bịa."""

import contextlib
import datetime as dt
import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import BI_MAT, CHU, DAY, KHAC, NAY, TR, Kho, _gia, _thu
from vagabond import pancake_tin as PT, vai_cua_hang, zalo_gd as Z, zalo_gd_hen as H, zalo_gd_thuan as T

MAY = "may-soan@vi-du.test"
GIO = "2026-12-29 16:00"


class KhoHen(Kho):
	"""Thêm bảng tin hẹn, tách khỏi bảng cuộc chat."""

	def __init__(self, **cd):
		super().__init__(**dict({"danh_ba": ""}, **cd))
		self.hen, self.gui, self.hong_o = {}, [], {}

	@contextlib.contextmanager
	def _o(self, bang):
		cu = self.dong
		if bang == H.DT:
			self.dong = self.hen
		try:
			yield
		finally:
			if bang == H.DT:
				self.hen, self.dong = self.dong, cu

	def get_value(self, bang, ten, cot, **k):
		with self._o(bang):
			return super().get_value(bang, ten, cot, **k)

	def set_value(self, bang, ten, cap, **k):
		with self._o(bang):
			super().set_value(bang, ten, cap, **k)

	def sql(self, cau, ts=(), as_dict=False):
		with self._o(H.DT if H.DT + "`" in cau else ""):
			return super().sql(cau, ts, as_dict)

	def delete(self, bang, loc):
		with self._o(bang):
			super().delete(bang, loc)

	def get_all(self, bang, filters=None, **k):
		loc = dict(filters or {})
		den = loc.pop("hen", None)
		with self._o(bang):
			ds = super().get_all(bang, filters=loc, **dict(k, pluck=None))
		if den:
			ds = [d for d in ds if d["hen"] <= den[1]]
		if bang == H.DT:
			ds.sort(key=lambda d: d["hen"])
		return [d["name"] for d in ds] if k.get("pluck") else ds

	def get_doc(self, x):
		d = super().get_doc(x)
		if isinstance(x, dict) and x.get("doctype") == H.DT:
			def them(**k):
				self.hen[k["set_name"]] = dict({a: b for a, b in x.items() if a != "doctype"}, name=k["set_name"], gui_luc=None)
			d.insert = them
		return d

	def goi(self, pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		if pt != "POST":
			return super().goi(pt, duong, tok, params, than, phien, tep)
		self.viec.append(("POST", tok))
		self.gui.append((duong.split("/conversations/")[1].split("/")[0], than["message"]))
		if len(self.gui) in self.hong_o:
			raise self.hong_o[len(self.gui)]
		return {"id": "r"}


def _khung(kho, *ten):
	for i, t in enumerate(ten):
		kho.ht.append({"id": "pzl_u_%s_%d" % (TR[4:], 70 + i), "type": "INBOX", "updated_at": "1", "customers": [], "from": {"id": "pzl_u_%d" % (70 + i), "name": t, "is_group": False}})


@contextlib.contextmanager
def _g(kho, nguoi=CHU, vai=("Giám đốc",)):
	gio = lambda s: s if isinstance(s, dt.datetime) else dt.datetime.fromisoformat(str(s))  # noqa: E731
	with _gia(kho, nguoi, vai):
		with um.patch.object(H, "frappe", Z.frappe), um.patch.object(H, "now_datetime", lambda: kho.nay), um.patch.object(H, "get_datetime", gio), \
				um.patch.object(H, "add_to_date", lambda d, **k: d + dt.timedelta(**k)):
			yield


def _them(kho, nguoi="Người Giả A", chu="Đoạn một\n\nĐoạn hai", hen=GIO):
	with _g(kho, MAY, (H.VAI_SOAN,)):
		return H.them(nguoi, chu, hen)["ma"]


def _duyet(kho, ma, **sua):
	with _g(kho):
		x = [y for y in Z.cho_man()["hen"] if y["ma"] == ma][0]
		k = [y["k"] for y in H.khung()["ds"] if y["ten"] == x["nguoi"]]
		return H.duyet(json.dumps([dict({"ma": ma, "k": k[0] if k else "", "chu": x["chu"], "hen": x["hen"]}, **sua)]))


def _quet(kho, phut=61):
	kho.nay = NAY + dt.timedelta(minutes=phut)
	with _g(kho):
		Z.quet()


@ca("v1222 tin chưa duyệt không bao giờ gửi; duyệt rồi thì tới giờ mới gửi, từng đoạn một, đúng khung chat, xong xoá nội dung")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A", "Người Giả B")
	ma = _them(kho)
	_quet(kho)
	la("chưa duyệt: không gửi", (kho.gui, kho.hen[ma]["trang_thai"]), ([], T.CHO_DUYET))
	kho.nay = NAY
	_duyet(kho, ma)
	_quet(kho, 59)
	la("chưa tới giờ", kho.gui, [])
	kho.viec = []
	_quet(kho)
	den = "pzl_u_%s_70" % TR[4:]
	la("đủ hai đoạn, đúng thứ tự", kho.gui, [(den, "Đoạn một"), (den, "Đoạn hai")])
	viec = [v for v in kho.viec if v != "GET"]
	i = viec.index(("POST", "tok-gia"))
	la("lưu Đang gửi trước lời gọi", viec[i - 2:i], [T.DANG_GUI, "commit"])
	la("xong thì hết nội dung", (kho.hen[ma]["trang_thai"], kho.hen[ma]["kin"]), (T.XONG, ""))
	_quet(kho, 65)
	la("lượt sau không gửi lại", len(kho.gui), 2)
	la("thêm lại y nguyên: vẫn là bản đã xong", (_them(kho), len(kho.hen)), (ma, 1))


@ca("v1222 tài khoản soạn chỉ thêm được bản chờ duyệt: mọi cửa khác đều chặn, câu trả về không có nội dung; người không có vai thì không thêm được")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	ma = _them(kho, chu=BI_MAT)
	with _g(kho, MAY, (H.VAI_SOAN,)):
		la("chỉ trạng thái", H.tinh_trang(ma), {"tt": T.CHO_DUYET})
		la("bộ lọc thay cho mã", H.tinh_trang({"name": ma}), {"tt": ""})
		la("màn trống", Z.cho_man(), None)
		la("cửa của chủ", [_thu(*c)[0] for c in ((H.khung,), (H.duyet, "[]"), (H.bo, ma), (Z.gui, ma, "x", "y"), (Z.thu,), (Z.luu, TR, "x", 1))], ["chan"] * 6)
	for nguoi, vai in ((KHAC, ("System Manager",)), (KHAC, ("Giám đốc",)), (KHAC, ())):
		with _g(kho, nguoi, vai):
			la("người khác %s" % (vai,), [_thu(*c)[0] for c in ((H.them, "A", "b", GIO), (H.tinh_trang, ma), (H.duyet, "[]"), (H.bo, ma), (H.khung,))], ["chan"] * 5)
	tho = json.dumps(kho.hen, ensure_ascii=False, default=str)
	la("bảng không có chữ trần", (BI_MAT in tho, "Người Giả" in tho), (False, False))
	with _g(kho, MAY, (H.VAI_SOAN,)):
		for xau in (("", "b", GIO), ("A", "", GIO), ("A", {"x": 1}, GIO), ("A", "b", "hôm nay"), ("A", "b", None), ("A", "b" * 2001, GIO), ("A", "\n\n".join("b" * 16), GIO)):
			la("đầu vào hỏng", _thu(H.them, *xau)[0], "loi")
		with um.patch.object(H, "TRAN_CHO_DUYET", 1):
			la("quá trần", _thu(H.them, "B", "c", GIO)[0], "loi")
	la("vai được dựng, không vào Desk", [m.get("desk") for m in vai_cua_hang.BANG_VAI if m["vai"] == H.VAI_SOAN], [0])


@ca("v1222 mất phản hồi giữa chừng: dừng ở Chưa rõ, không gửi lại; Pancake từ chối thì về Chờ duyệt, chỉ còn phần chưa gửi")
def _():
	for loi, tt in ((PT.LoiMang("mất"), T.CHUA_RO), (PT.LoiMayChu("502"), T.CHUA_RO), (PT.LoiPancakeTin("từ chối"), T.CHO_DUYET)):
		kho = KhoHen()
		_khung(kho, "Người Giả A")
		ma = _them(kho, chu="một\n\nhai\n\nba")
		_duyet(kho, ma)
		kho.hong_o = {2: loi}
		_quet(kho)
		_quet(kho, 70)
		with _g(kho):
			x = Z.cho_man()["hen"][0]
		la("dừng ngay đoạn hỏng", ([g[1] for g in kho.gui], x["tt"], x["chu"]), (["một", "hai"], tt, "hai\n\nba"))
		dung("nói rõ đã gửi mấy đoạn", "Đã gửi 1 trên 3 đoạn" in x["loi"])
		la("chuông: báo chủ, không có nội dung", (len(kho.chuong) >= 1, kho.chuong[-1][0][0], "hai" in str(kho.chuong), "Người Giả" in str(kho.chuong)), (True, CHU, False, False))
		if tt == T.CHUA_RO:
			la("Chưa rõ thì không duyệt lại được", _thu(_duyet, kho, ma)[0], "loi")
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	ma = _them(kho)
	_duyet(kho, ma)
	kho.hen[ma].update(trang_thai=T.DANG_GUI, gui_luc=NAY)
	_quet(kho)
	la("máy chủ chết lúc đang gửi: Chưa rõ, không gửi lại", (kho.hen[ma]["trang_thai"], kho.gui), (T.CHUA_RO, []))


@ca("v1222 rút tin, dời giờ, sửa chữ trước giờ gửi đều có hiệu lực; đang tắt hay quá giờ 3 tiếng thì không gửi tin cũ")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	ma = _them(kho)
	_duyet(kho, ma)
	with _g(kho):
		la("rút", H.bo(ma)["hen"], [])
	_quet(kho)
	la("đã rút không gửi", (kho.gui, kho.hen[ma]["kin"]), ([], ""))
	kho.nay = NAY
	ma = _them(kho, chu="cũ")
	_duyet(kho, ma)
	_duyet(kho, ma, chu="mới", hen="2026-12-29T16:30")
	_quet(kho, 61)
	la("dời giờ", kho.gui, [])
	_quet(kho, 91)
	la("chữ mới", [g[1] for g in kho.gui], ["mới"])
	kho.nay = NAY
	ma = _them(kho, chu="trễ")
	_duyet(kho, ma)
	kho.cd["bat"] = 0
	_quet(kho)
	la("đang tắt", len(kho.gui), 1)
	kho.nay = NAY
	la("đang tắt thì không duyệt được", _thu(_duyet, kho, ma)[0], "loi")
	kho.cd["bat"] = 1
	_quet(kho, 60 + 181)
	la("quá hạn về Chờ duyệt", (len(kho.gui), kho.hen[ma]["trang_thai"]), (1, T.CHO_DUYET))


@ca("v1222 người nhận: phải là khung chat Pancake trả về; một tin hỏng thì cả lượt không duyệt; lần sau nhớ người nhận; đổi số Zalo thì xoá hết")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A", "Người Giả B")
	a, b = _them(kho), _them(kho, nguoi="Tên lạ", chu="x")
	la("khung lạ", _thu(_duyet, kho, a, k="bịa")[0], "loi")
	with _g(kho):
		ks = {x["ten"]: x["k"] for x in H.khung()["ds"]}
		la("mã khung chat không ra màn", "pzl_" in json.dumps(H.khung()), False)
		hai = [{"ma": a, "k": ks["Người Giả A"], "chu": "x", "hen": GIO}, {"ma": b, "k": "", "chu": "x", "hen": GIO}]
		la("một tin thiếu người nhận", _thu(H.duyet, json.dumps(hai))[0], "loi")
	la("không tin nào được duyệt", [kho.hen[x]["trang_thai"] for x in (a, b)], [T.CHO_DUYET] * 2)
	for xau in ("", "[]", "{", "[1]", None, 5):
		with _g(kho):
			la("danh sách hỏng", _thu(H.duyet, xau)[0], "loi")
	_duyet(kho, b, k=ks["Người Giả B"])
	c = _them(kho, nguoi=" tên  LẠ ", chu="lần sau")
	with _g(kho):
		x = [y for y in Z.cho_man()["hen"] if y["ma"] == c][0]
	la("nhớ người nhận", (x["k"], x["ten"], x["tt"]), (ks["Người Giả B"], "Người Giả B", T.CHO_DUYET))
	dung("danh bạ là bản mã", "Người" not in kho.cd["danh_ba"] and kho.cd["danh_ba"])
	with um.patch.object(H, "_tim_khung", lambda *k: (_ for _ in ()).throw(PT.LoiPancakeTin("chậm"))):
		la("Pancake hỏng lúc duyệt", _thu(_duyet, kho, a)[0], "loi")
	with _g(kho):
		save = Z.frappe.get_doc

		def doc(x):
			d = save(x)
			if x == Z.DT:
				d.save = lambda **k: kho.cd.update({o: d.get(o) if o not in d.__dict__ else getattr(d, o) for o in ("bat", "chu", "trang", "ma", "tu", "moc", "danh_ba")})
			return d
		with um.patch.object(Z.frappe, "get_doc", doc):
			Z.luu("pzl_822222222222222222", "ma-moi", 1)
	la("đổi số: hết tin hẹn", kho.hen, {})
	la("đổi số: hết danh bạ", kho.cd["danh_ba"], "")


@ca("v1222 khung chat nhiều trang: lật tới hết, quá 60 khung không sót")
def _():
	kho = KhoHen()
	_khung(kho, *["Người %d" % i for i in range(130)])
	tat = list(kho.ht)

	def goi(pt, duong, tok, params=None, **k):
		cuoi = (params or {}).get("last_conversation_id")
		i = [h["id"] for h in tat].index(cuoi) + 1 if cuoi else 0
		return {"conversations": tat[i:i + 60]}
	with _g(kho), um.patch.object(PT, "_goi", goi):
		r = H.khung()
	la("đủ", (len(r["ds"]), r["du"]), (130, 1))


@ca("v1222 màn thật: duyệt đúng chữ, đúng giờ, đúng người đang thấy; tên trùng hai khung thì không tự chọn; tin đang gửi không sửa được")
def _():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "zalo_gd_hen_1222.js")], capture_output=True, text=True, timeout=60)
	dung("node: " + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
