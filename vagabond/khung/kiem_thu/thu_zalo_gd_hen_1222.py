# -*- coding: utf-8 -*-
"""v1222 (anh Việt 30/12/2026): Zalo của giám đốc tự trả lời nhân viên, gửi tin soạn sẵn. Ca khẳng định việc KHÔNG được xảy ra: tự gửi cho người
ngoài danh sách, tự gửi việc tiền hay nhân sự, gửi hai lần, gửi sai người, tài khoản soạn đọc được cuộc khác. Mã trang, tên, tin trong ca đều bịa."""

import contextlib
import datetime as dt
import json
import os
import subprocess
import time
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import BI_MAT, CHU, DAY, KHAC, NAY, TR, Kho, _chep_cau, _cuoc, _gia, _la_nv, _thu, _tin
from vagabond import pancake_tin as PT, pancake_tin_thuan as P, vai_cua_hang, zalo_gd as Z, zalo_gd_hen as H, zalo_gd_thuan as T

MAY = "may-soan@vi-du.test"
GIO = "2026-12-29 16:00"


class KhoHen(Kho):
	"""Thêm bảng tin hẹn, tách khỏi bảng cuộc chat."""

	def __init__(self, **cd):
		super().__init__(**dict({"danh_ba": "", "nhan_vien": "", "nhat_ky": ""}, **cd))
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
		for xau in (("", "b", GIO), ("A", "", GIO), ("A", {"x": 1}, GIO), ("A", "b", "hôm nay"), ("A", "b" * 2001, GIO), ("A", "\n\n".join("b" * 16), GIO)):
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
		la("không rung điện thoại gọi vào duyệt (v1310)", kho.chuong, [])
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


# ---------------------------------------------------------------- tự gửi

HOI = '{"muc": "tra_loi", "tom_tat": "Hỏi cách làm", "hoi_app": "%s"}'
DU = '{"du": true, "tra_loi": "%s"}'
_DU_HOI = '{"cau_hoi": "có cần đếm nữa không", "du": true, "tra_loi": "%s"}'
_HOI_DEM = [{"ma": "h", "ra": 0, "ai": "Người Giả", "chu": "Em có cần đếm nữa không anh", "ms": 1}]


def _chon(kho, *ten):
	"""Coi như chủ đã chọn từ trước khi các tin của ca này tới; ca chọn SAU khi tin tới gọi thẳng H.luu_nhan_vien."""
	with _g(kho):
		r = H.luu_nhan_vien(json.dumps([x["k"] for x in H.khung(1)["ds"] if x["ten"] in ten]))
		_chon_tu_truoc(kho)
	return r


def _chon_tu_truoc(kho):
	nv = Z._mo(kho.cd["nhan_vien"], CHU)
	kho.cd["nhan_vien"] = Z._dong({k: dict(x, tu=0) for k, x in nv.items()}, CHU) if nv else ""


def _thanh_nhom(kho):
	"""Đổi cuộc riêng vừa dựng thành một nhóm chat, giữ nguyên tin."""
	kho.tin["pzl_g_5"] = kho.tin.pop(kho.ht[0]["id"])
	kho.ht = [dict(kho.ht[0], id="pzl_g_5", **{"from": {"id": "pzl_g_5", "name": "Nhóm Giả", "is_group": True}})]
	return T.ten_dong(CHU, "pzl_g_5")


def _nv(chu="Đếm bánh ở màn nào vậy anh", ai=None, chon=True, nhom=False):
	"""Một cuộc của Người Giả, đã chọn làm chat nhân viên (tên cuộc trùng mã khung)."""
	kho = KhoHen()
	ten = _cuoc(kho, [_tin("m1", chu)])
	if nhom:
		ten = _thanh_nhom(kho)
	if chon:
		_chon(kho, "Nhóm Giả" if nhom else "Người Giả")
	kho.ai = list(ai if ai is not None else [HOI % "", DU % "Em mở màn Kiểm bánh"])
	return kho, ten


@ca("v1222 nhân viên nhắn: máy tự trả lời đúng một lần, ghi Đang gửi và lưu trước khi gọi Pancake, chủ xem lại được, xong xoá nội dung")
def _():
	kho, ten = _nv()
	kho.viec = []
	_quet(kho, 0)
	la("một tin", [g[1] for g in kho.gui], ["Em mở màn Kiểm bánh"])
	i = kho.viec.index(("POST", "tok-gia"))
	dung("lưu trước", T.DANG_GUI in kho.viec[:i] and "commit" in kho.viec[kho.viec.index(T.DANG_GUI):i])
	la("xong hết nội dung", (kho.dong[ten]["trang_thai"], kho.dong[ten]["kin"]), (T.XONG, ""))
	_quet(kho, 1)
	la("lượt sau không gửi lại", len(kho.gui), 1)
	with _g(kho):
		m = Z.cho_man()
	la("chủ xem lại", ([(x["ten"], x["chu"]) for x in m["da_gui"]], m["nv"], m["ds"]), ([("Người Giả", "Em mở màn Kiểm bánh")], 1, []))
	dung("nhật ký là bản mã", "Kiểm bánh" not in kho.cd["nhat_ky"] and "Người" not in kho.cd["nhan_vien"])
	la("không rung điện thoại", kho.chuong, [])


@ca("v1222 KHÔNG tự gửi: chưa chọn làm chat nhân viên; việc cần quyết; tin chạm tiền, lương, nghỉ, duyệt; có ảnh; mô hình không chắc hay trả lạ; câu soạn ra chạm tiền")
def _():
	soan = "Để anh xem rồi nhắn em"
	for mo, kw, ai in (("cần quyết", {}, ['{"muc": "quyet", "tom_tat": "x"}', soan]),
			("lương", {"chu": "Lương tháng này của em sao anh"}, [HOI % "", soan]), ("gõ không dấu", {"chu": "thang nay luong em sao a"}, [HOI % "", soan]),
			("xin nghỉ", {"chu": "Mai em xin nghỉ một buổi"}, [HOI % "", soan]), ("duyệt", {"chu": "Anh duyệt phiếu này giúp em"}, [HOI % "", soan]),
			("số tiền", {"chu": "Mua thêm 500k giấy được không anh"}, [HOI % "", soan]), ("ảnh", {"chu": "[Ảnh]"}, [HOI % "", soan]),
			("không chắc", {}, [HOI % "", '{"du": false, "tra_loi": "x"}', soan]), ("trả lạ", {}, [HOI % "", "Em mở màn Kho", soan]), ("du là chữ", {}, [HOI % "", '{"du": "true", "tra_loi": "x"}', soan]),
			("câu ra có tiền", {}, [HOI % "", DU % "Em mua đi, 500.000 đồng", soan]), ("câu ra đồng ý", {}, [HOI % "", DU % "Anh đồng ý", soan])):
		kho, ten = _nv(ai=ai, **kw)
		for i in (0, 1, 2):
			_quet(kho, i)
		with _g(kho):
			ds = Z.cho_man()["ds"]
		la(mo, (kho.gui, [(x["soan"], x["tu"]) for x in ds], kho.ai), ([], [(soan, 0)], []))


@ca("v1222 hỏi cách dùng app: tra sổ tay rồi trả lời; sổ tay chưa có, việc giám đốc quyết, trợ lý tắt thì không có tư liệu; câu chạm tiền không đưa sang trợ lý")
def _():
	# Không nạp tro_ly thật: CI không có requests.
	import vagabond
	hoi = []

	def tra(kq):
		def ham(cau, **k):
			hoi.append(cau)
			la("Zalo riêng: không ghi nội dung vào nhật ký dùng chung", k.get("rieng"), 1)
			if isinstance(kq, Exception):
				raise kq
			return kq
		return ham
	for kq, co in (({"loai": "so_tay", "tra_loi": "Mở [[Kiểm bánh]]"}, True), ({"loai": "thieu", "tra_loi": "chưa có"}, False), ({"loai": "goi_y", "tra_loi": "đoán"}, False),
			({"loai": "so_tay", "tra_loi": "Việc này do giám đốc quyết."}, False), (ValueError("tắt"), False)):
		nd = []
		kho, ten = _nv(ai=[HOI % "Đếm bánh ở màn nào"])
		with _g(kho), um.patch.object(vagabond, "tro_ly", types.SimpleNamespace(tra_cuu=tra(kq)), create=True), um.patch("vagabond.lien_ket_app.goc_app", lambda: "https://vi-du.test"), \
				um.patch.object(Z, "_ai", lambda mo, luat, n, dai: nd.append((luat, n)) or _chep_cau(luat, n, kho.ai.pop(0) if kho.ai else "")):
			Z.quet()
		n = [x[1] for x in nd if x[0] == T.LUAT_TU_GUI]
		la("tư liệu %s" % (kq,), (len(n), "<tu_lieu>" in n[0], 'Mở "Kiểm bánh"' in n[0]), (1, co, co))
	la("câu hỏi đưa sang trợ lý", set(hoi), {"Đếm bánh ở màn nào"})
	with _g(kho), um.patch.object(vagabond, "tro_ly", types.SimpleNamespace(tra_cuu=tra({"loai": "so_tay", "tra_loi": "x"})), create=True):
		la("chạm tiền thì thôi", (Z._tu_lieu("Lương xem ở đâu"), len(hoi)), ("", 5))


@ca("v1222 tự trả lời: ngoài giờ thì chờ sáng; bỏ chọn giữa chừng, hết lượt ngày thì về chờ chủ; có tin mới hay chủ đã trả lời thì không gửi; mất phản hồi thì Chưa rõ, không gửi lại")
def _():
	kho, ten = _nv()
	_quet(kho, 8 * 60)
	la("23 giờ: chưa gửi, chưa gọi AI (v1310)", (kho.gui, kho.dong[ten]["trang_thai"], len(kho.ai)), ([], T.CHO_SOAN, 2))
	_quet(kho, 16 * 60)
	la("7 giờ sáng: gửi", len(kho.gui), 1)
	kho, ten = _nv()
	_quet(kho, 8 * 60)
	_chon(kho)
	_quet(kho, 16 * 60)
	with _g(kho):
		la("đã bỏ chọn", (kho.gui, [x["tu"] for x in Z.cho_man()["ds"]], len(kho.ai)), ([], [0], 2))
	kho, ten = _nv()
	for i in range(T.TRAN_TU_GUI + 1):
		_cuoc(kho, [_tin("n%d" % i, "hỏi %d" % i)], doi=str(i))
		kho.ai = [HOI % "", DU % ("đáp %d" % i)]
		_quet(kho, i)
	la("trần một ngày", (len(kho.gui), kho.dong[ten]["trang_thai"]), (T.TRAN_TU_GUI, T.CHO_DUYET))
	for them in (_tin("m2", "à em biết rồi", 5), _tin("m2", "Anh trả lời rồi", 5, ra=1)):
		kho, ten = _nv()

		def chen(k, them=them):
			k.tin[k.ht[0]["id"]].append(them)
			return DU % "Em mở màn Kiểm bánh"
		kho.ai = [HOI % "", chen]
		_quet(kho, 0)
		la("không gửi đè", kho.gui, [])
	for loi, tt in ((PT.LoiMang("mất"), T.CHUA_RO), (PT.LoiPancakeTin("từ chối"), T.CHO_DUYET)):
		kho, ten = _nv()
		kho.hong_o = {1: loi}
		for i in (0, 1, 2):
			_quet(kho, i)
		la("gọi một lần", (len(kho.gui), kho.dong[ten]["trang_thai"]), (1, tt))


@ca("v1222 tin soạn sẵn: tới chat nhân viên đã chọn thì tự gửi, ngoài giờ thì 7 giờ sáng; tên trùng hai khung, không có trong danh sách, chạm tiền thì chờ duyệt; bỏ chọn trước giờ gửi thì về chờ duyệt")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A", "Người Giả B", "Trùng", "trùng")
	_chon(kho, "Người Giả A", "Trùng", "trùng")
	for ten, chu, tt in (("người  giả a", "App mới lên, em thử màn Kho", T.DA_DUYET), ("Người Giả B", "x", T.CHO_DUYET), ("Trùng", "x", T.CHO_DUYET), ("Lạ", "x", T.CHO_DUYET),
			("Người Giả A", "Tháng này thưởng cho em", T.CHO_DUYET)):
		la("%s: %s" % (ten, chu), kho.hen[_them(kho, ten, chu, None)]["trang_thai"], tt)
	_quet(kho, 1)
	_quet(kho, 2)
	la("chỉ một tin đi", kho.gui, [("pzl_u_%s_70" % TR[4:], "App mới lên, em thử màn Kho")])
	with _g(kho):
		la("chủ xem lại", [x["ten"] for x in Z.cho_man()["da_gui"]], ["Người Giả A"])
	kho.nay = NAY.replace(hour=23)
	ma = _them(kho, "Người Giả A", "tin đêm", None)
	la("thêm lại y nguyên", (_them(kho, "Người Giả A", "tin đêm", None), str(kho.hen[ma]["hen"])), (ma, "2026-12-30 07:00:00"))
	_quet(kho, 8 * 60 + 5)
	la("đêm chưa gửi", len(kho.gui), 1)
	_chon(kho)
	_quet(kho, 16 * 60)
	la("bỏ chọn: chờ duyệt", (len(kho.gui), kho.hen[ma]["trang_thai"]), (1, T.CHO_DUYET))
	la("giờ hỏng", _thu(_them, kho, "Người Giả A", "x", "mai")[0], "loi")


@ca("v1222 tài khoản soạn: chỉ đọc câu nhân viên hỏi mà máy chưa trả lời được, chỉ tin chưa đáp; trả lời thì lượt sau mới gửi; quản trị, người thường đều chặn")
def _():
	CU = "chuyện đã trả lời rồi"
	kho = KhoHen()
	ten = _cuoc(kho, [_tin("a1", CU, 900), _tin("a2", "ừ", 800, ra=1), _tin("a3", "Túi giấy còn không anh")])
	khac = _cuoc(kho, [_tin("b1", BI_MAT)], khach="88")
	luong = _cuoc(kho, [_tin("c1", "lương em sao anh")], khach="89")
	_chon(kho, "Người Giả")
	with _g(kho):
		H.luu_nhan_vien(json.dumps([ten, luong]))
		_chon_tu_truoc(kho)
	kho.ai = [HOI % "", '{"du": false}', "s"] + [HOI % "", "s"]
	_quet(kho, 0)
	la("chưa gửi gì", (kho.gui, kho.ai), ([], []))
	with _g(kho, MAY, (H.VAI_SOAN,)):
		ds = H.cau_hoi()
		la("một câu, chỉ tin chưa đáp", [(x["ma"], [t["chu"] for t in x["tin"]]) for x in ds], [(ten, ["Túi giấy còn không anh"])])
		dung("không lọt", not any(x in str(ds) for x in (CU, BI_MAT, "lương", "pzl_")))
		dau = ds[0]["dau"]
		for mo, ts in (("cuộc riêng", (khac, kho.dong[khac]["tin_cuoi"], "x")), ("cuộc lương", (luong, kho.dong[luong]["tin_cuoi"], "x")), ("dấu cũ", (ten, "cu", "x")), ("câu tiền", (ten, dau, "còn 500k")),
				("câu trống", (ten, dau, " ")), ("bộ lọc", ({"name": ten}, dau, "x"))):
			la(mo, _thu(H.tra_loi, *ts)[0], "loi")
		kho.dong[ten]["muc"] = T.QUYET
		la("cuộc cần giám đốc quyết: không đọc, không trả lời", (H.cau_hoi(), _thu(H.tra_loi, ten, dau, "x")[0]), ([], "loi"))
		kho.dong[ten]["muc"] = T.TRA_LOI
		la("xếp gửi", (H.tra_loi(ten, dau, "Còn, em lấy ở Kho tổng")["ok"], kho.gui), (1, []))
		la("đã trả lời thì hết", H.cau_hoi(), [])
		la("chọn nhân viên", _thu(H.luu_nhan_vien, "[]")[0], "chan")
	for ng, vai in ((KHAC, ("System Manager",)), (KHAC, ("Giám đốc",)), (KHAC, ("Sales User",))):
		with _g(kho, ng, vai):
			la(str(vai), [_thu(f, *a)[0] for f, a in ((H.cau_hoi, ()), (H.tra_loi, (ten, dau, "x")), (H.luu_nhan_vien, ("[]",)))], ["chan"] * 3)
	_quet(kho, 1)
	la("lượt sau gửi", [g[1] for g in kho.gui], ["Còn, em lấy ở Kho tổng"])


@ca("v1310 bản tổng hợp mỗi giờ: đủ tin máy đã gửi từ mốc, câu còn chờ; từ v1351 chat được đọc có nguyên văn tin chưa đáp; chat chưa chọn chỉ có số đếm; quản trị, người thường bị chặn")
def _():
	kho = KhoHen()
	hoi = _cuoc(kho, [_tin("a1", "Túi giấy còn không anh")])
	luong = _cuoc(kho, [_tin("b1", "lương em sao anh")], khach="88")
	anh = _cuoc(kho, [_tin("c1", "[Ảnh]")], khach="89")
	dap = _cuoc(kho, [_tin("d1", "Đếm bánh ở màn nào")], khach="90")
	_cuoc(kho, [_tin("e1", BI_MAT)], khach="91")
	_la_nv(kho, hoi, luong, anh, dap)

	def ai(mo, luat, n, dai):
		if luat == T.LUAT_CHON:
			return HOI % ""
		return _chep_cau(luat, n, DU % "Em mở màn Kiểm bánh") if luat == T.LUAT_TU_GUI and "Đếm bánh" in n else '{"du": false}' if luat == T.LUAT_TU_GUI else "x"
	with _g(kho), um.patch.object(Z, "_ai", ai):
		Z.quet()
	kho.hen["H1"] = {"name": "H1", "chu": CHU, "trang_thai": T.CHUA_RO, "hen": NAY, "kin": "", "gui_luc": None}
	with _g(kho, MAY, (H.VAI_SOAN,)):
		r = H.tong_hop()
		la("máy đã gửi", r["da_gui"], [{"luc": "2026-12-29 15:00:00", "ten": "Người Giả", "chu": "Em mở màn Kiểm bánh"}])
		la("còn chờ", [x["ma"] for x in r["cho"]], [hoi])
		la("giám đốc quyết", sorted(x["co"] for x in r["giam_doc"]), ["có ảnh hoặc tệp", "cần giám đốc quyết"])
		la("chưa chọn, tin hẹn", (r["ngoai"], r["hen"], r["luc"]), (1, [{"ma": "H1", "tt": T.CHUA_RO}], "2026-12-29 15:00:00"))
		dung("chat chưa chọn không lọt nội dung, không lộ mã", not any(x in str(r) for x in (BI_MAT, "pzl_")) and "lương" not in str(r["giam_doc"]))
		la("nguyên văn tin chưa đáp", sorted(t["chu"] for x in r["chua_tra_loi"] for t in x["tin"]), ["Túi giấy còn không anh", "[Ảnh]", "lương em sao anh"])
		la("từ mốc sau thì hết tin đã gửi, câu chờ vẫn còn", [(len(y["da_gui"]), len(y["cho"])) for y in (H.tong_hop("2026-12-29 15:00:01"), H.tong_hop("2026-12-29T15:00:00"))], [(0, 1), (1, 1)])
		la("mốc hỏng", _thu(H.tong_hop, "hôm nay")[0], "loi")
	_la_nv(kho, hoi)
	with _g(kho, MAY, (H.VAI_SOAN,)):
		r = H.tong_hop()
		la("bỏ chọn chat thì thôi thấy tin của chat đó", (r["da_gui"], r["giam_doc"], r["ngoai"], len(r["chua_tra_loi"])), ([], [], 3, 1))
	for ng, vai in ((KHAC, ("System Manager",)), (KHAC, ("Giám đốc",)), (KHAC, ("Sales User",))):
		with _g(kho, ng, vai):
			la(str(vai), _thu(H.tong_hop)[0], "chan")
	kho.cd["bat"] = 0
	with _g(kho, MAY, (H.VAI_SOAN,)):
		la("đang tắt", (H.tong_hop()["bat"], H.tong_hop()["cho"]), (0, []))
	with _g(kho, KHAC, ("Sales User",)):
		la("đang tắt vẫn chặn", _thu(H.tong_hop)[0], "chan")
	kho = KhoHen()
	ten = _cuoc(kho, [_tin("a1", "Tối nay mấy giờ ăn cơm")])
	_quet(kho, 0)
	_la_nv(kho, ten)
	with _g(kho, MAY, (H.VAI_SOAN,)):
		la("chọn chat sau khi tin đã tới: tài khoản soạn không đọc được tin cũ", (H.cau_hoi(), [x["co"] for x in H.tong_hop()["giam_doc"]]), ([], ["cần giám đốc quyết"]))


@ca("v1310 nhật ký giữ đủ một ngày, bỏ dòng cũ hơn; dòng ghi từ bản cũ không có mã chat thì không vào bản tổng hợp")
def _():
	d = lambda gio: {"luc": str(NAY - dt.timedelta(hours=gio))[:19], "ten": "A", "chu": "x"}  # noqa: E731
	la("một ngày", len(T.ghep_nhat_ky([d(1), d(23), d(25), {"luc": "2026-12-01 08:00"}], d(0), NAY)), 3)
	la("trần", len(T.ghep_nhat_ky([d(1)] * 900, d(0), NAY)), T.SO_NHAT_KY)
	kho = KhoHen()
	_la_nv(kho, "k1")
	with _g(kho, MAY, (H.VAI_SOAN,)):
		kho.cd["nhat_ky"] = Z._dong({"ds": [d(1), dict(d(2), k="k1")]}, CHU)
		la("chỉ dòng có mã", len(H.tong_hop()["da_gui"]), 1)


@ca("v1310 anh Việt 31/12/2026: câu máy tự gửi viết đủ chữ không, không đụng 50 k, vitamin K, tên mã; câu thành ra chạm việc duyệt vẫn bị chặn")
def _():
	for vao, ra in (("Cái đó k cần làm nữa", "Cái đó không cần làm nữa"), ("K cần em nhé", "Không cần em nhé"), ("Em ko phải bấm. Ko sao", "Em không phải bấm. Không sao"), ("làm k?", "làm không?"),
			("vitamin K có ở kho", "vitamin K có ở kho"), ("mã KEM-k 12", "mã KEM-k 12"), ("kem khô", "kem khô"), ("Kho nhận đi", "Kho nhận đi"), ("còn 50 k", "còn 50 k")):
		la(vao, T.du_chu_khong(vao), ra)
	la("đường tự gửi", T.doc_tu_gui(_DU_HOI % "Em k cần đếm nữa", T.XUNG_ANH, _HOI_DEM)[0], "Em không cần đếm nữa")
	la("số tiền vẫn chặn", T.doc_tu_gui(_DU_HOI % "Em trả 50 k", T.XUNG_ANH, _HOI_DEM)[0], "")


@ca("v1222 chọn chat nhân viên: chỉ nhận khung Pancake trả về; khung đã chọn mà Pancake không trả nữa vẫn hiện để bỏ; đang tắt thì không tự gửi; đổi số Zalo thì xoá")
def _():
	kho, ten = _nv()
	with _g(kho):
		for xau in ("", "{", "{}", "[1]", None, '["bịa"]'):
			la("hỏng", _thu(H.luu_nhan_vien, xau)[0], "loi")
		la("giữ nguyên", Z.cho_man()["nv"], 1)
		kho.ht, cu = [], kho.ht
		kho.cache.clear()
		la("vẫn hiện", [(x["ten"], x["nv"]) for x in H.khung(1)["ds"]], [("Người Giả", 1)])
		kho.ht = cu
	kho.cd["bat"] = 0
	_quet(kho, 0)
	la("tắt", kho.gui, [])


@ca("v1222 bộ lọc việc giám đốc quyết: có dấu, không dấu, số tiền; câu hỏi kho thường ngày không bị chặn oan")
def _():
	for x in ("Lương em sao", "luong em sao", "THƯỞNG tết", "em xin nghi mai", "2 triệu", "1.500.000đ", "50k", "gửi stk cho em", "hợp đồng khách", "công nợ bên kia", "cho em ứng tiền",
			"Anh dong y ung tien cho em mua bột", "đồng y nhé", "số lượng đủ rồi, con luong thì sao", "anh chuyen khoan rồi", "xin nghi một buổi"):
		dung("chặn: " + x, T.nhay_cam(x))
	for x in ("Số lượng bánh ở màn nào", "so luong banh o dau", "chất lượng bột kém", "Phiếu nhập 6 trang", "Bấm Duyệt không được", "kem 35 độ", "10kg bột", "phần mềm phát hành hôm qua", "Tuyến giao hàng số 2", "so luong bột còn ít", "bánh thường ngày"):
		la("không chặn: " + x, T.nhay_cam(x), False)
	la("giờ gửi", [str(T.gio_gui(NAY.replace(hour=g))) for g in (6, 7, 18, 19)], ["2026-12-29 07:00:00", "2026-12-29 07:00:00", "2026-12-29 18:00:00", "2026-12-30 07:00:00"])


@ca("v1222 Codex #1243: tin tự gửi thêm lúc 18:59, lượt chạy 19:01 thì chờ 7 giờ sáng, không gửi đêm, không bị coi là quá hạn; tin chủ đã duyệt thì theo giờ chủ chọn")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	_chon(kho, "Người Giả A")
	kho.nay = NAY.replace(hour=18, minute=59)
	ma = _them(kho, chu="tin muộn", hen=None)
	_quet(kho, 4 * 60 + 1)
	la("19:01 chưa gửi", (kho.gui, kho.hen[ma]["trang_thai"], str(kho.hen[ma]["hen"])), ([], T.DA_DUYET, "2026-12-30 07:00:00"))
	_quet(kho, 16 * 60)
	la("7 giờ gửi", [g[1] for g in kho.gui], ["tin muộn"])
	kho.nay = NAY
	ma = _them(kho, chu="Tháng này thưởng cho em", hen="2026-12-29 22:30")
	_duyet(kho, ma, hen="2026-12-29 22:30")
	_quet(kho, 7 * 60 + 31)
	la("chủ duyệt giờ nào gửi giờ đó", len(kho.gui), 2)


@ca("v1222 Codex #1243: lịch chạy dừng, tin tự gửi hẹn 15:00 tới 23:00 mới được xét thì về chờ duyệt, sáng hôm sau không tự gửi tin cũ")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	_chon(kho, "Người Giả A")
	kho.nay = NAY.replace(hour=15, minute=0)
	ma = _them(kho, chu="tin cũ", hen=None)
	hen = str(kho.hen[ma]["hen"])
	_quet(kho, 8 * 60)
	la("23:00 về chờ duyệt, giờ hẹn giữ nguyên", (kho.gui, kho.hen[ma]["trang_thai"], str(kho.hen[ma]["hen"])), ([], T.CHO_DUYET, hen))
	_quet(kho, 16 * 60)
	la("sáng không tự gửi", kho.gui, [])


@ca("v1222 Codex #1243: câu xác nhận, cam kết đã duyệt gõ kiểu nào cũng không tự gửi, cả lúc thêm lẫn trước khi gửi; câu chỉ bấm nút Duyệt vẫn đi")
def _():
	CAM = ("Anh đã duyệt phiếu cho em rồi", "anh da duyet phieu roi", "Phiếu đó duyệt rồi nhé", "Duyệt nhé em", "Anh vừa bấm Duyệt cho em", "Đã bấm duyệt phiếu chi", "Bấm duyệt phiếu đó rồi em",
		"Em xem lại, anh mới vào màn bấm Duyệt", "Phiếu được duyệt hôm qua", "phê duyệt xong", "Anh chấp nhận giá đó", "Anh chấp thuận", "Em cứ mua đi", "cứ làm đi em", "Anh chốt vậy", "Đã chốt với bên đó",
		"Anh từ chối phiếu này", "Cho em nghỉ mai", "Ok em", "anh ok rồi", "Anh hứa tuần sau có", "Em bấm Duyệt giá. Anh duyệt phiếu kia rồi")
	for x in CAM:
		dung("chặn: " + x, T.nhay_cam(x))
		la("mô hình soạn ra thì bỏ: " + x, T.doc_tu_gui(_DU_HOI % x, "", _HOI_DEM)[0], "")
	DI = ("Em mở phiếu, bấm Duyệt giá", "Bấm Duyệt không được thì tải lại màn", "Vào mục Chờ duyệt, bấm vào phiếu", 'Bấm nút "Duyệt giá", cao quá thì bấm "Chưa đồng bộ"', "Mở bằng trình duyệt Chrome",
		"Đếm xong bấm Chốt phiếu", "Anh chờ số của em", "App mới lên, em thử màn Kho")
	for x in DI:
		la("vẫn đi: " + x, T.nhay_cam(x), False)
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	_chon(kho, "Người Giả A")
	ma = _them(kho, "Người Giả A", CAM[0], None)
	cu = _them(kho, "Người Giả A", "câu thường", None)
	# Dòng đã nằm sẵn trong hàng đợi với câu cam kết (thêm từ bản lọc cũ): lúc gửi vẫn phải chặn.
	with um.patch.object(T, "nhay_cam", lambda chu: False), um.patch.object(H, "_ro_viec", lambda chu: None):
		san = _them(kho, "Người Giả A", CAM[2], None)
	la("lúc thêm", [kho.hen[x]["trang_thai"] for x in (ma, cu, san)], [T.CHO_DUYET, T.DA_DUYET, T.DA_DUYET])
	for i in (1, 2, 3):
		_quet(kho, i)
	la("chỉ câu thường đi", ([x[1] for x in kho.gui], kho.hen[san]["trang_thai"]), (["câu thường"], T.CHO_DUYET))


HOI_THIEU = ("Phần món nước em set bấm bill là trừ nguyên liệu của món đó, với những món không theo dõi tồn kho, em không thấy bảng kê bán ra của nhóm này anh",
	"Với những món có theo dõi tồn kho, nếu bán mà chưa có tồn thì nó hiện ở tab Hoá đơn chưa trừ kho rồi anh")
NGUOC = "Dạ em hiểu rồi. Phần món nước em kiểm tra thêm giúp anh: món nào không theo dõi tồn kho thì bấm bill là trừ nguyên liệu nên không có bảng kê bán ra là bình thường. Anh xem lại giúp em đúng chưa nhé."
BOT = {"id": "pzl_u_99", "name": "Bot Giả Lập"}
TIN_BOT = "✅ VIỆC CẦN LÀM: Yêu cầu hoàn tiền giả chờ chi\nPhụ trách: Kế toán"


def _ghi_ai(kho, nd):
	"""Nhớ lời đưa cho mô hình."""
	return um.patch.object(Z, "_ai", lambda mo, luat, n, dai: nd.append((luat, n)) or _chep_cau(luat, n, kho.ai.pop(0) if kho.ai else ""))


def _quet_ghi(kho, phut=0):
	nd = []
	kho.nay = NAY + dt.timedelta(minutes=phut)
	with _g(kho), _ghi_ai(kho, nd):
		Z.quet()
		return nd, Z.cho_man()["ds"]


@ca("v1222 anh Việt 30/12: câu soạn xưng ngược vai, chép lại tin, nêu tiền hay nói thay chuyện duyệt thì soạn lại, vẫn sai thì dùng câu hẹn; không bao giờ tới chủ hay nhân viên")
def _():
	for xau in (NGUOC, "Dạ anh", "Để em xem lại", "Anh ơi, em sẽ sửa", " ".join(HOI_THIEU), "Yêu cầu hoàn tiền 510.000 đ anh chưa duyệt", "Anh đồng ý"):
		for sau, mong in (("Em chụp anh màn đang thiếu nhé", "Em chụp anh màn đang thiếu nhé"), (xau, "Để anh xem rồi nhắn em")):
			kho = KhoHen()
			_la_nv(kho, _cuoc(kho, [_tin("k%d" % i, x, 300 - i) for i, x in enumerate(HOI_THIEU)] + [_tin("k9", "[Ảnh]", 200)]))
			kho.ai = [HOI % "", xau, sau]
			nd, ds = _quet_ghi(kho)
			la("%s -> %s" % (xau[:30], sau[:20]), ([x["soan"] for x in ds], kho.gui), ([mong], []))
			dung("mô hình được dặn đúng vai", all(T.LOI_XUNG[T.XUNG_ANH] in n for luat, n in nd if luat == T.LUAT_SOAN_ZALO) and len(nd) == 3)
	# Đường tự gửi: câu ngược vai không được đi, kể cả mô hình nói chắc.
	for xau in ("Dạ em hiểu rồi", "Để em xem lại rồi báo", "Anh xem giúp em"):
		kho, ten = _nv(ai=[HOI % "", DU % xau, "Để anh xem"])
		for i in (0, 1, 2):
			_quet(kho, i)
		la("không tự gửi: " + xau, kho.gui, [])
	kho, ten = _nv(ai=[HOI % "", '{"du": false}', "Để anh xem"])
	_quet(kho, 0)
	with _g(kho, MAY, (H.VAI_SOAN,)):
		h = H.cau_hoi()[0]
		la("người soạn gõ ngược vai cũng chặn", _thu(H.tra_loi, h["ma"], h["dau"], "Dạ em xem lại rồi báo")[0], "loi")
		la("đúng vai thì nhận", _thu(H.tra_loi, h["ma"], h["dau"], "Em mở màn Kiểm bánh")[0], "qua")
	for tot in ("Em mở màn Kiểm bánh", "Bấm Lưu thì em sẽ thấy nút In", "Thấy lạ thì báo anh", "Em gửi anh mã phiếu"):
		la("đúng vai: " + tot, T.sai_xung(tot, T.XUNG_ANH), False)


@ca("v1222 người giám đốc gọi là chị: học từ câu giám đốc nhắn, nhớ sang cuộc sau và nhóm; nhắc tới chị khác thì không nhầm; đổi lại xưng anh thì bỏ; đổi số Zalo thì xoá; lưu bản mã")
def _():
	kho = KhoHen()
	_la_nv(kho, _cuoc(kho, [_tin("a1", "Em gửi chị phiếu nào", 900), _tin("a2", "Phiếu trả trước, chị gửi giúp em", 800, ra=1), _tin("a3", "Rồi còn phiếu kia thì sao", 300)]))
	kho.ai = [HOI % "", "Để anh xem", "Để em xem rồi báo chị"]
	nd, ds = _quet_ghi(kho)
	la("chị thì xưng em", [x["soan"] for x in ds], ["Để em xem rồi báo chị"])
	kho2 = KhoHen()
	_la_nv(kho2, _cuoc(kho2, [_tin("b1", "Chị xem lại phiếu đó giúp em", 800, ra=1), _tin("b2", "Phiếu nào", 300)]))
	kho2.ai = [HOI % "", "Để anh xem", "Để anh coi", "Để anh coi"]
	_nd, ds = _quet_ghi(kho2)
	la("soạn sai hai lần: câu hẹn đúng vai", [x["soan"] for x in ds], ["Để em xem rồi nhắn chị"])
	dung("lưu bản mã", kho2.cd["goi_chi"] and "Người Giả" not in kho2.cd["goi_chi"] and "người giả" not in kho2.cd["goi_chi"])
	_cuoc(kho2, [_tin("b3", "Còn phiếu kia nữa", 300)], doi="2")
	kho2.ai = [HOI % "", "Phiếu kia chị gửi em xem"]
	nd, ds = _quet_ghi(kho2, 1)
	dung("nhớ sang cuộc sau", T.LOI_XUNG[T.XUNG_CHI] in nd[-1][1])
	la("trong nhóm cũng nhớ theo tên", T.xung_ho([{"ra": 0, "ai": "Người  Giả", "chu": "x"}], "Nhóm", 1, {"người giả": 1}, 1), T.XUNG_CHI)
	_cuoc(kho2, [_tin("b4", "Gửi anh phiếu đó", 800, ra=1), _tin("b5", "Dạ anh, em gửi", 300)], doi="3")
	kho2.ai = [HOI % "", "Anh nhận rồi"]
	nd, _ds = _quet_ghi(kho2, 2)
	dung("đổi lại xưng anh", T.LOI_XUNG[T.XUNG_ANH] in nd[-1][1])
	kho2.cd["goi_chi"] = "x"
	with _g(kho2):
		Z.luu("pzl_800000000000000077", "ma-khac", 1)
	la("đổi số thì xoá", kho2.cd["goi_chi"], "")
	for chu, mong in (("Em hỏi chị kế toán nhé", None), ("Chị Mẫu Giả nói rồi đó", None), ("Báo anh nhé", 0), ("Nhờ chị kiểm phiếu", 1), ("Chị ơi", 1), ("Chị đã gửi chưa", 1), ("Em báo chị Ánh Giả nhé", None), ("ok", None)):
		la("học: " + chu, T.hoc_goi_chi([{"ra": 1, "chu": chu}]), mong)


@ca("v1222 anh Việt 30/12: tin bot trong nhóm không soạn, không tính chờ, không tự trả lời; bot chen sau câu người hỏi thì vẫn trả lời câu đó; bot nhắn dày không đẩy mất câu hỏi; dòng cũ chỉ có tin bot thì ẩn")
def _():
	for tin in ([_tin("t1", "Còn 4 đơn chưa ghi sổ", **{"from": BOT})], [_tin("t0", "Anh biết rồi", 900, ra=1), _tin("t1", TIN_BOT, **{"from": BOT})]):
		kho = KhoHen()
		_cuoc(kho, tin)
		_thanh_nhom(kho)
		_chon(kho, "Nhóm Giả")
		kho.ai = [HOI % "", DU % "ok"]
		nd, ds = _quet_ghi(kho)
		la("chỉ tin bot", (nd, ds, kho.gui), ([], [], []))
	kho, ten = _nv(nhom=True)
	kho.tin[kho.ht[0]["id"]] += [_tin("t%d" % i, TIN_BOT + str(i), 200 - i, **{"from": BOT}) for i in range(T.SO_TIN + 5)]
	nd, ds = _quet_ghi(kho)
	_quet(kho, 1)
	dung("mô hình vẫn đọc được câu hỏi, tin bot ghi rõ là máy", "Đếm bánh ở màn nào" in nd[0][1] and "Tin máy tự gửi: ✅" in nd[0][1] and nd[0][1].count("Tin máy tự gửi") == T.GIU_TIN_MAY)
	la("trả lời câu của người", [x[1] for x in kho.gui], ["Em mở màn Kiểm bánh"])
	kho = KhoHen()
	ten = _cuoc(kho, [_tin("n1", "câu thật")])
	kho.ai = [HOI % "", "Để anh xem"]
	_quet_ghi(kho)
	with _g(kho):
		nd = Z._mo(kho.dong[ten]["kin"], CHU)
		la("đang hiện", len(Z.cho_man()["ds"]), 1)
		kho.dong[ten]["kin"] = Z._dong(dict(nd, tin=[dict(nd["tin"][0], ai="Bot Giả Lập")]), CHU)
		la("dòng cũ của bot", Z.cho_man()["ds"], [])
	for ai, chu, mong in (("Bot Giả", "x", True), ("BOT", "x", True), ("Bột Mì", "x", False), ("Botania", "x", False), ("Người Giả", "Việc cần làm: đếm bánh", False), ("Người Giả", TIN_BOT, False), ("", TIN_BOT, True), ("Thành viên nhóm", TIN_BOT + "\nAnh ơi em không mở được màn này", False)):
		la("là máy: %s %s" % (ai, chu[:12]), T.la_may({"ra": 0, "ai": ai, "chu": chu}), mong)
	la("chủ chép lại khuôn bot thì vẫn là chủ", T.la_may({"ra": 1, "ai": "Bot", "chu": TIN_BOT}), False)


@ca("v1222 Codex vòng 5: nhân viên chép tin bot rồi hỏi thêm thì vẫn được trả lời; nhóm không trả tên người gửi thì mọi khuôn tin app phát đều nhận ra là máy")
def _():
	for chu in ("Khách đòi hoàn tiền anh ơi", "Tra lai tien cho khach nha anh", "Em xin tiền mua đồ nhé anh"):
		kho, ten = _nv(chu)
		_quet(kho, 0)
		la("chuyện tiền để giám đốc: " + chu, kho.gui, [])
	kho, ten = _nv("✅ VIỆC CẦN LÀM: Kiểm bánh giả\nAnh ơi em không mở được màn này")
	nd, _ds = _quet_ghi(kho)
	_quet(kho, 1)
	la("trả lời người hỏi", [x[1] for x in kho.gui], ["Em mở màn Kiểm bánh"])
	dung("mô hình đọc là lời nhân viên", "Người Giả: ✅" in nd[0][1])
	import sys
	if not hasattr(sys.modules["frappe"].utils, "get_url"):
		sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")
	from vagabond import kenh_zalo as KZ, pancake_tin_thuan as P
	kho, ten = _nv(KZ.soan_tin("viec", "Kiểm bánh giả"))
	kho.tin[kho.ht[0]["id"]][0]["from"] = {"id": "pzl_u_77"}
	_quet(kho, 0)
	la("chat riêng thiếu tên trên tin: lấy tên cuộc chat", len(kho.gui), 1)
	khuon = [KZ.soan_tin(x, "Kiểm bánh giả", ["Dòng một", "Dòng hai"], "https://vi-du.test/bep", "Bếp", "16:00") for x in KZ.LOAI]
	khuon += [KZ.soan_tin(x, "Kiểm bánh giả") for x in KZ.LOAI] + [KZ.soan_chao("ab12")]
	kho, _ten = _nv(nhom=True)
	nhom = kho.ht[0]
	dai = T.rut_tin(P.doc_tin(P.RIENG, TR, nhom, [_tin("g0", KZ.soan_tin("ban_tin", "a", ["b" * 90] * 40), **{"from": {}})], 0))
	la("bản tin dài bị cắt vẫn là máy", (len(dai[0]["chu"]), T.can_xem(dai, 0)), (T.DAI_TIN, False))
	for chu in khuon:
		for duoi, mong in (("", False), ("\nAnh ơi xem giúp em", True)):
			tin = T.rut_tin(P.doc_tin(P.RIENG, TR, nhom, [_tin("g1", chu + duoi, **{"from": {"id": "pzl_u_9"}})], 0))
			la("%s %s" % (chu[:22], bool(duoi)), T.can_xem(tin, 0), mong)


@ca("v1310 Codex: chọn chat SAU khi tin đã tới thì AI và tài khoản soạn không bao giờ đọc được tin cũ, giờ nào cũng vậy; tin gửi sau lúc chọn thì trả lời như thường")
def _():
	CU = "chuyện riêng gửi trước khi chọn"
	xem = lambda kho: _voi(kho, MAY, (H.VAI_SOAN,), lambda: (H.cau_hoi(), H.tong_hop()))  # noqa: E731
	for viec, phut, doc_truoc, ban_cu in (("ban đêm", 13 * 60, 1, 0), ("ban ngày", 0, 1, 0), ("tin chưa kịp đọc về", 0, 0, 0), ("dòng của bản cũ đã soạn sẵn", 0, 1, 1)):
		kho = KhoHen()
		ten = _cuoc(kho, [_tin("a1", CU)])
		nd = _quet_ghi(kho, phut)[0] if doc_truoc else []
		if ban_cu:
			kho.dong[ten].update(trang_thai=T.CHO_DUYET, muc=T.TRA_LOI)
		with _g(kho):
			H.luu_nhan_vien(json.dumps([ten]))
		for p in (phut + 1, 24 * 60, 24 * 60 + 5):
			nd += _quet_ghi(kho, p)[0]
			cho, th = xem(kho)
			la("%s: không đọc tin cũ" % viec, (nd, cho, CU in str(th), len(th["giam_doc"]), kho.gui), ([], [], False, 1, []))
		_cuoc(kho, [_tin("a1", CU), _tin("a2", "Đếm bánh ở màn nào", -60)], doi="2")
		kho.ai = [HOI % "", '{"du": false}', "Để anh xem"]
		nd = _quet_ghi(kho, 24 * 60 + 70)[0] + _quet_ghi(kho, 24 * 60 + 80)[0]
		cho, th = xem(kho)
		la("%s: tin mới thì đọc" % viec, (len(nd) > 0, CU in str(nd), [[x["chu"] for x in c["tin"]] for c in cho], CU in str(th)), (True, False, [["Đếm bánh ở màn nào"]], False))
		# Lưu lại danh sách khi khung vẫn được chọn thì giữ mốc cũ; bỏ rồi chọn lại thì mốc mới, câu đang chờ thành của giám đốc.
		moc = lambda: Z._mo(kho.cd["nhan_vien"], CHU)[ten]["tu"]  # noqa: E731
		with _g(kho):
			cu = moc()
			H.luu_nhan_vien(json.dumps([ten]))
			la("giữ mốc", (moc(), len(_voi(kho, MAY, (H.VAI_SOAN,), H.cau_hoi))), (cu, 1))
			H.luu_nhan_vien("[]")
			H.luu_nhan_vien(json.dumps([ten]))
			la("chọn lại: mốc mới", (moc() > cu, xem(kho)[0]), (True, []))


def _voi(kho, ai, vai, ham):
	with _g(kho, ai, vai):
		return ham()


@ca("v1310 máy KHÔNG trả lời lại câu hỏi cũ đã xong (gặp trên site 31/12/2026): chỉ đáp hai chữ về video thì không soạn câu tự gửi; mô hình chỉ vào câu cũ thì bỏ; câu mới thật thì vẫn trả lời")
def _():
	CU, DAP_CU = "Khai mã mới hay thêm kích thước vào mã cũ vậy anh", "Bước 1 mở màn Tạo mã"
	truoc = [_tin("a1", CU, 9000), _tin("a2", "Thêm vào mã cũ em nhé", 8900, ra=1), _tin("a3", "[Video]", 400, ra=1)]
	cau = '{"cau_hoi": "%s", "du": true, "tra_loi": "%s"}'
	for viec, tin, ai, gui in (
			("đáp hai chữ", ["dễ huông"], [HOI % "Tạo mã thế nào", "s"], []),
			("mặt cười", [":))"], [HOI % "", "s"], []),
			("dạ anh", ["dạ anh"], [HOI % "", "s"], []),
			("có câu mới mà mô hình trả lời câu cũ", ["Túi giấy còn không anh"], [HOI % "", cau % (CU, DAP_CU), "s"], []),
			("mô hình bịa câu hỏi", ["Túi giấy còn không anh"], [HOI % "", cau % ("Tạo mã ở đâu", DAP_CU), "s"], []),
			("mô hình không chép câu nào", ["Túi giấy còn không anh"], [HOI % "", cau % ("", DAP_CU), "s"], []),
			("mô hình chép chữ không phải câu hỏi", ["dễ huông", "Túi giấy còn không anh"], [HOI % "", cau % ("dễ huông", DAP_CU), "s"], []),
			("câu mới thật", ["dễ huông", "Đếm bánh ở màn nào vậy anh"], [HOI % "", cau % ("đếm bánh ở màn nào", "Em mở màn Kiểm bánh")], ["Em mở màn Kiểm bánh"])):
		kho = KhoHen()
		ten = _cuoc(kho, truoc + [_tin("b%d" % i, x, 300 - i) for i, x in enumerate(tin)])
		_la_nv(kho, ten)
		kho.ai = list(ai)
		nd, _ds = _quet_ghi(kho)
		nd += _quet_ghi(kho, 5)[0]
		la(viec, [x[1] for x in kho.gui], gui)
		if len(tin) == 1 and not T.co_hoi(tin[0]):
			la("%s: không gọi mô hình soạn câu tự gửi, không tra sổ tay" % viec, [x[0] == T.LUAT_TU_GUI for x in nd].count(True), 0)
		xong, cho = nd[0][1].split("<dang_cho>")
		la("%s: câu cũ nằm trong phần đã xong" % viec, (CU in xong, CU in cho, all(x in cho for x in tin)), (True, False, True))
	for chu, mong in (("Đếm bánh ở đâu", True), ("dem banh o dau", True), ("Anh ơi em không mở được màn này", True), ("chỉ em với", True), ("ok?", True), ("dạ anh", False), ("dễ huông", False), ("", False), ("Tuyệt vời", False)):
		la("đang hỏi: " + chu, T.co_hoi(chu), mong)
	la("chưa có câu nào của giám đốc thì cả cuộc là đang chờ", T.loi_nguoi("A", 0, [{"ra": 0, "ai": "B", "chu": "x"}]).split("<dang_cho>")[1].count("B: x"), 1)


GOC = "https://app.vi-du.test"
MA_DON = "DMH-261201-000001"
LINK_DON = GOC + "/don-mua-hang?mo=" + MA_DON
DAI_BA_CAU = "Em mở màn Kiểm bánh. Bấm Thêm món. Xong bấm Lưu."


def _goc():
	from vagabond import lien_ket_app
	return um.patch.multiple(lien_ket_app, goc_app=lambda: GOC, may_cua_site=lambda: {"app.vi-du.test"})


@ca("v1324 anh Việt 31/12/2026: câu nhắn thay phải nói đúng việc phải làm; được nói phiếu đang chờ người nhận duyệt, KHÔNG được duyệt thay; tin đến có chữ duyệt vẫn để giám đốc")
def _():
	for chu in ("Phiếu DMH-261201-000001 đang chờ chị duyệt", "Hồ sơ còn chờ kế toán duyệt", "Đơn này đang chờ duyệt", "Phiếu đợi em duyệt nhé"):
		la("gửi được: " + chu, (T.cau_nhay(chu), T.tu_quyet(chu), T.noi_chung(chu)), (False, False, False))
		la("tin đến thì vẫn để giám đốc: " + chu, T.nhay_cam(chu), True)
	for chu in ("Anh duyệt rồi", "Phiếu này duyệt nhé", "Phiếu không còn chờ duyệt", "Hết chờ duyệt rồi em", "Khỏi chờ chị duyệt", "Phiếu chờ duyệt xong rồi", "Khong can chờ duyệt", "cho em duyet", "cho em duyệt",
			"Phiếu đang chờ chị duyệt. Anh đồng ý", "Đang chờ chị duyệt lương", "Đang chờ chị duyệt 500.000 đ", "Đang chờ anh duyệt", "Chờ chị duyệt, anh đã duyệt phần anh"):
		la("vẫn chặn: " + chu, T.cau_nhay(chu), True)
	for chu, mong in (("Có phiếu đang chờ chị", True), ("Có phiếu đang chờ chị nhé", True), ("Hoá đơn này chờ em xử lý", True), ("Đơn DMH-261201-000001 đang chờ chị", True), ("Phiếu đang chờ chị duyệt", False),
			("Đơn chờ em nhận hàng", False), ("Anh chờ em ở quầy", False), ("Phiếu chờ em ghi sổ", False)):
		la("nói chung chung: " + chu, T.noi_chung(chu), mong)


@ca("v1324 anh Việt 01/01/2027: mỗi tin một hai câu, cho link khi cần; nhận đúng câu dài, link thừa, link giữa câu")
def _():
	for chu in ("Em mở màn Kiểm bánh", "Chụp tờ công thức bánh dâu TOCHIGI 5.0 nhé", "Đơn %s đang chờ em nhận hàng. Nhận xong nhắn anh nhé" % MA_DON, "Em bấm Lưu... rồi in lại", "Cân 1.5 kg bột, 2.000 g đường", "1. Mở màn A\n2. Bấm Lưu",
			"x" * 200, "Em nhận hàng nhé " + LINK_DON, "Em nhận hàng nhé. Xong nhắn anh.\n" + LINK_DON + ".", "x" * 200 + " " + LINK_DON):
		la("đúng khuôn: " + chu[:60], T.loi_ngan(chu), "")
	for chu, mong in (("Xem %s rồi nhận hàng" % LINK_DON, "có link không nằm ở cuối"), ("Xem %s %s" % (LINK_DON, LINK_DON), "có nhiều hơn một link"), (LINK_DON, "chỉ có link, chưa nói việc phải làm"),
			(DAI_BA_CAU, "dài quá 2 câu"), (DAI_BA_CAU + " " + LINK_DON, "dài quá 2 câu"), ("Mở màn A\nBấm Thêm\nBấm Lưu", "dài quá 2 câu"), ("Được! Em làm đi? Nhớ lưu\u2026", "dài quá 2 câu"), ("x" * 201, "dài quá 200 chữ cái")):
		la("sai khuôn: " + chu[:60], T.loi_ngan(chu), mong)
	for luat in (T.LUAT_TU_GUI, T.LUAT_SOAN_ZALO):
		la("lời dặn mô hình: ngắn, một link, bình tĩnh", [x in luat for x in ("nhiều nhất HAI câu", "Nhiều nhất MỘT link", "không dấu chấm than", "không tự quyết")], [True] * 4)


@ca("v1324 máy tự trả lời ngắn, link khi cần: link đúng phiếu thì gửi, không link vẫn gửi; dài hay link sai chỗ thì soạn lại một lần; link lạ, mã lạ, link phiếu khác, nói chung chung thì KHÔNG gửi")
def _():
	hoi = "Đơn %s giờ sao anh" % MA_DON
	ngan = "Đơn %s đang chờ em nhận hàng" % MA_DON
	tl = lambda x: json.dumps({"cau_hoi": hoi, "du": True, "tra_loi": x}, ensure_ascii=False)  # noqa: E731
	for viec, ai, gui, lan in (
			("không link vẫn gửi", [tl(ngan)], [ngan], 1),
			("link đúng phiếu, bỏ dấu chấm sau link", [tl(ngan + " " + LINK_DON + ".")], [ngan + " " + LINK_DON], 1),
			("link giữa câu rồi soạn lại", [tl("Xem %s rồi nhận hàng" % LINK_DON), tl(ngan)], [ngan], 2),
			("dài rồi soạn lại", [tl(DAI_BA_CAU), tl("Em mở màn Kiểm bánh")], ["Em mở màn Kiểm bánh"], 2),
			("hai lần đều dài", [tl(DAI_BA_CAU), tl(DAI_BA_CAU), "s"], [], 2),
			("soạn lại thì không chắc", [tl(DAI_BA_CAU), '{"du": false}', "s"], [], 2),
			("soạn lại lại duyệt thay", [tl(DAI_BA_CAU), tl("Anh duyệt rồi"), "s"], [], 2),
			("link tự ghép", [tl("Em nhận hàng nhé " + GOC + "/don-mua-hang?mo=DMH-261201-000009"), "s"], [], 1),
			("link ngoài", [tl(ngan + " https://vi-du-la.test/x"), "s"], [], 1),
			("phiếu không có trong cuộc chat", [tl("Đơn DMH-261201-000009 đang chờ em nhận hàng"), "s"], [], 1),
			("nói chung chung", [tl("Đơn %s đang chờ em" % MA_DON), "s"], [], 1)):
		kho = KhoHen()
		kho.phieu = {("Purchase Order", MA_DON)}
		_la_nv(kho, _cuoc(kho, [_tin("a1", hoi)]))
		kho.ai = [HOI % ""] + ai
		with _goc():
			nd = _quet_ghi(kho)[0] + _quet_ghi(kho, 5)[0]
		goi = [x[1] for x in nd if x[0] == T.LUAT_TU_GUI]
		la(viec, ([x[1] for x in kho.gui], len(goi)), (gui, lan))
		dung("mô hình nhận link đúng phiếu", "<lien_ket>\n%s: %s\n</lien_ket>" % (MA_DON, LINK_DON) in goi[0])
		if lan == 2:
			la("%s: lượt hai có lý do" % viec, ("bị loại vì" in goi[0], "bị loại vì" in goi[1]), (False, True))
	hai = "DMH-261201-000002"
	la("link của phiếu khác với phiếu đang nhắc", [T.loi_link("Em nhận đơn %s nhé %s" % (m, LINK_DON), {MA_DON: LINK_DON, hai: GOC + "/x"}, [MA_DON + " " + hai]) for m in (hai, MA_DON)], [True, False])
	for ma in ("VGB-PQ-270101-000099", "BD-26-12-10608", "YCNS-27-01-00001", "VGB2612E0099", "SINV_000099", "101001", "DMH-261201-000009", "DMH-261201-000001-1"):
		cau = "Em mở %s rồi bấm In nhé" % ma
		la("Codex #1387: mã không có trong nguồn thì không gửi, có thì gửi: " + ma, [T.loi_link(cau, {}, n) for n in (["Em gửi báo giá ở màn nào anh " + MA_DON], ["Mã %s." % ma.lower()], [GOC + "/x/" + ma])], [True, False, True])
		la("qua cả đường tự gửi: " + ma, T.doc_tu_gui(json.dumps({"cau_hoi": "In ở màn nào anh", "du": True, "tra_loi": cau}), "", [{"ra": 0, "ai": "A", "chu": "In ở màn nào anh"}]), ("", ""))
	for cau in ("Nộp trước 05/01/2027", "Cân 2.000 g bột, 250 g đường", "Mở màn v3 nhé", "10:30 ra lò"):
		la("số thường không bị chặn: " + cau, T.loi_link(cau, {}, [""]), False)
	lk2 = GOC + "/don-mua-hang?mo=" + hai
	cu = [{"ra": 0, "ai": "A", "chu": "Đơn kia đâu anh"}, {"ra": 1, "ai": "B", "chu": "Xem " + lk2}, {"ra": 0, "ai": "A", "chu": hoi}]
	for viec, cau, mong in (("nhắc A mà link B", ngan + " " + lk2, ""), ("không nhắc mã, link B", "Em nhận hàng nhé " + lk2, ""), ("link A", ngan + " " + LINK_DON, ngan + " " + LINK_DON), ("không nhắc mã, link A", "Em nhận hàng nhé " + LINK_DON, "Em nhận hàng nhé " + LINK_DON)):
		la("Codex #1387: link phiếu cũ trong cuộc chat, " + viec, T.doc_tu_gui(tl(cau), "", cu, {MA_DON: LINK_DON})[0], mong)
	la("link có trong sổ tay, trong cuộc chat thì được", T.loi_link("Em xem " + GOC + "/huong-dan", {}, ["", "Mở: " + GOC + "/huong-dan."]), False)
	la("link chỉ trùng phần đầu với nguồn thì không", T.loi_link("Em xem " + GOC + "/huong", {}, [GOC + "/huong-dan"]), True)


@ca("v1324 link phiếu: phiếu có thật, màn mở thẳng được mới có link; chưa có địa chỉ app thì không; mỗi màn trong bảng có thật và đọc ?mo=")
def _():
	import glob
	import os

	from vagabond import lien_ket_app
	kho = KhoHen()
	with _g(kho), _goc():
		la("phiếu không có thật, mã lạ thì không có link", Z._lien_ket([{"chu": MA_DON + " PXD-261201-000001"}]), {})
		kho.phieu = {("Purchase Order", MA_DON)}
		la("mã gõ thường, lặp lại", Z._lien_ket([{"chu": MA_DON.lower()}, {"chu": MA_DON}]), {MA_DON: LINK_DON})
	with _g(kho), um.patch.object(lien_ket_app, "goc_app", lambda: 1 / 0):
		la("không có địa chỉ app thì không có link", Z._lien_ket([{"chu": MA_DON}]), {})
	la("mã trong link không tính là nhắc phiếu", T.ma_phieu(LINK_DON), [])
	goc = os.path.dirname(lien_ket_app.__file__)
	ma = "\n".join(open(x, encoding="utf-8").read() for x in glob.glob(os.path.join(goc, "public/js/bep/*.js")))
	for tien_to, (_loai, man) in T.MAN_PHIEU.items():
		dung("%s: màn đọc ?mo=" % tien_to, "location.pathname, '%s')" % man in ma or "!== '%s') return null" % man in ma)


@ca("v1324 tài khoản soạn: tin dài, link thừa hay nói chung chung thì trả lại để viết lại, không thành bản chờ; đúng khuôn, có hay không có link, thì gửi; mỗi đoạn xét riêng")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	_chon(kho, "Người Giả A")
	for viec, chu, chua in (("hai link", "Em nhận hàng nhé %s %s" % (LINK_DON, LINK_DON), "một link"), ("ba câu", DAI_BA_CAU, "2 câu"), ("quá dài", "x" * 201, "200"), ("chung chung", "Đơn %s đang chờ em" % MA_DON, "việc phải làm"),
			("đoạn hai dài", "Em nhận hàng nhé\n\n" + DAI_BA_CAU, "2 câu")):
		r = _thu(_them, kho, "Người Giả A", chu, None)
		la("đưa tin vào, " + viec, (r[0], chua in r[1]), ("loi", True))
		if "\n\n" not in chu:
			with _g(kho, MAY, (H.VAI_SOAN,)):
				la("trả lời câu hỏi, " + viec, chua in _thu(H.tra_loi, "x", "y", chu)[1], True)
	la("không thành bản chờ", len(kho.hen), 0)
	for duoi in ("", " " + LINK_DON + "."):
		ma = _them(kho, "Người Giả A", "Đơn %s đang chờ em duyệt%s" % (MA_DON, duoi), None)
		la("đúng khuôn thì gửi thẳng", kho.hen[ma]["trang_thai"], T.DA_DUYET)
		_quet(kho, 1)
	la("đã gửi, sau link không có dấu chấm", [x[1] for x in kho.gui], ["Đơn %s đang chờ em duyệt" % MA_DON, "Đơn %s đang chờ em duyệt %s" % (MA_DON, LINK_DON)])


@ca("v1324 Codex #1387: tin tự gửi đã xếp từ bản cũ mà dài, link thừa hay nói chung chung thì không đoạn nào đi, về chờ soạn lại; đúng khuôn thì gửi đúng một lần; tin giám đốc đã duyệt vẫn đi")
def _():
	for viec, sai in (("ba câu", DAI_BA_CAU), ("hai link", "Xem %s %s" % (LINK_DON, LINK_DON)), ("chung chung", "Đơn %s đang chờ em" % MA_DON)):
		kho = KhoHen()
		_khung(kho, "Người Giả A")
		_chon(kho, "Người Giả A")
		with um.patch.object(H, "_ro_viec", lambda *a: None):
			ma = _them(kho, "Người Giả A", "Em nhận hàng nhé\n\n" + sai, None)
		_quet(kho, 1)
		_quet(kho, 5)
		with _g(kho):
			nd = Z._mo(kho.hen[ma]["kin"], CHU)
		la("tin hẹn, " + viec, (kho.gui, kho.hen[ma]["trang_thai"], nd["tu"], "Chưa gửi vì tin" in nd["loi"]), ([], T.CHO_DUYET, 0, True))
		with _g(kho):
			kho.hen[ma].update(trang_thai=T.DA_DUYET)
		_quet(kho, 6)
		la("giám đốc đã duyệt thì vẫn đi, " + viec, [x[1] for x in kho.gui], ["Em nhận hàng nhé", sai])
		kho = KhoHen()
		ten = _cuoc(kho, [_tin("a1", "Đơn này sao anh")])
		_la_nv(kho, ten)
		kho.ai = [HOI % "", '{"du": false}', "s"]
		_quet(kho, 1)
		_quet(kho, 3)
		for cau, gui in ((sai, []), ("Em nhận hàng nhé", ["Em nhận hàng nhé"])):
			with _g(kho):
				d = kho.dong[ten]
				d.update(trang_thai=T.CHO_DUYET, muc=T.TRA_LOI, kin=Z._dong(dict(Z._mo(d["kin"], CHU), soan=cau, tu=1), CHU))
			kho.ai = []
			_quet(kho, 5)
			_quet(kho, 6)
			la("câu trả lời, %s: %s" % (viec, cau[:20]), [x[1] for x in kho.gui], gui)


@ca("v1324 câu hỏi cũ đã đáp, qua nhiều lượt nói chuyện khác, nhân viên chỉ dạ một tiếng thì máy im và không gọi mô hình soạn câu tự gửi")
def _():
	hoi = "Khai mã mới hay thêm kích thước vào mã cũ vậy anh"
	for da in ("dạ", "Dạ anh", "dạ vâng ạ"):
		kho = KhoHen()
		_la_nv(kho, _cuoc(kho, [_tin("a1", hoi, 9000), _tin("a2", "Thêm vào mã cũ em nhé", 8900, ra=1), _tin("a3", "Dạ, còn túi giấy sao anh", 5000), _tin("a4", "Để anh hỏi kho", 4900, ra=1),
			_tin("a5", "[Video]", 3000, ra=1), _tin("a6", "dễ huông", 2900), _tin("a7", "Mai em ghé kho nhé", 600, ra=1), _tin("a8", da, 300)]))
		kho.ai = [HOI % "Tạo mã thế nào", json.dumps({"cau_hoi": hoi, "du": True, "tra_loi": "Bước 1"}, ensure_ascii=False), "s"]
		nd = _quet_ghi(kho)[0] + _quet_ghi(kho, 5)[0]
		la(da, (kho.gui, sum(x[0] == T.LUAT_TU_GUI for x in nd)), ([], 0))


# ---------------------------------------------------------------- v1351 quét hết tin chưa trả lời

def _vgb(kho, tin, ten="Đối tác giả _ vgb", khach="91", doi="1"):
	k = _cuoc(kho, tin, khach=khach, doi=doi)
	h = next(x for x in kho.ht if x["id"].endswith("_" + khach))
	h["from"] = dict(h["from"], name=ten)
	return k


def _chua(kho):
	with _g(kho, MAY, (H.VAI_SOAN,)):
		return H.tong_hop()


@ca("v1351 anh Việt 01/01/2027: chat có chữ VGB trong tên luôn được đọc dù chưa chọn, có người gửi, giờ, nguyên văn, ảnh; KHÔNG gọi AI, KHÔNG đường nào gửi vào")
def _():
	kho = KhoHen()
	k = _vgb(kho, [_tin("a1", "Đếm bánh ở màn nào vậy anh", 330), _tin("a2", "", 200, attachments=[{"type": "photo", "url": "https://vi-du.test/a.jpg"}])])
	_cuoc(kho, [_tin("b1", BI_MAT)], khach="92")
	kho.ai = [HOI % "", DU % "Em mở màn Kiểm bánh"]
	_quet(kho, 0)
	r = _chua(kho)
	la("không gọi AI, không gửi", (kho.viec.count("ai"), kho.gui), (0, []))
	la("một chat", [(x["ten"], x["nhom"], x["tu_dap"], x["may_sap_dap"], x["thieu"]) for x in r["chua_tra_loi"]], [("Đối tác giả _ vgb", 0, 0, 0, 0)])
	la("từng tin", [(t["ai"], t["chu"], t["anh"]) for t in r["chua_tra_loi"][0]["tin"]], [("Đối tác giả _ vgb", "Đếm bánh ở màn nào vậy anh", 0), ("Đối tác giả _ vgb", "[Ảnh]", 1)])
	la("giờ của tin", r["chua_tra_loi"][0]["tin"][0]["luc"], str(NAY - dt.timedelta(seconds=330))[:16])
	la("chat khác chỉ đếm", (r["ngoai"], BI_MAT in str(r), r["cho"], r["giam_doc"]), (1, False, [], []))
	with _g(kho, MAY, (H.VAI_SOAN,)):
		la("trả lời bị chặn", _thu(H.tra_loi, k, kho.dong[k]["tin_cuoi"], "Em mở màn Kiểm bánh")[0], "loi")
		la("đưa tin vào thì nằm chờ, không gửi", H.them("Đối tác giả _ vgb", "Em mở màn Kiểm bánh")["tt"], T.CHO_DUYET)
	# Dòng bị xếp nhầm là tự gửi vẫn không đi: cửa gửi hỏi Chat nhân viên, không hỏi chữ VGB.
	kho.dong[k].update(trang_thai=T.CHO_DUYET, muc=T.TRA_LOI, kin=Z_dong(dict(Z_mo(kho, k), tu=1, soan="Em mở màn Kiểm bánh", tin=Z_mo(kho, k)["tin"][:1])))
	_quet(kho, 1)
	la("cửa tự gửi vẫn chặn", kho.gui, [])
	with _g(kho, MAY, (H.VAI_SOAN,)):
		kho.dong[k]["kin"] = Z_dong(dict(Z_mo(kho, k), tu=0))
		la("xếp nhầm mức thì người soạn vẫn không trả lời vào được", (H.cau_hoi(), _thu(H.tra_loi, k, kho.dong[k]["tin_cuoi"], "Em mở màn Kiểm bánh")[0], Z_mo(kho, k)["tu"]), ([], "loi", 0))


def Z_mo(kho, k):
	with _g(kho):
		return Z._mo(kho.dong[k]["kin"], CHU)


def Z_dong(d):
	with _g(KhoHen()):
		return Z._dong(d, CHU)


@ca("v1351 danh sách theo chưa trả lời, không theo mốc: tin để biết vẫn còn tới khi giám đốc nhắn; câu chỉ dạ vâng, tin bot không tính; không đọc thì thôi")
def _():
	for chu, mong in (("Dạ", 1), ("Dạ anh", 1), ("dạ vâng ạ.", 1), ("Ok anh ạ 👍", 1), ("Dạ?", 0), ("Anh ơi", 0), ("Dạ rồi anh", 0), ("Dạ em gửi báo cáo", 0), ("", 0), ("[Ảnh]", 0)):
		la("chỉ dạ: %r" % chu, int(T.chi_da(chu)), mong)
	for ten, mong in (("VGB Người Giả", True), ("nhóm vgb x đối tác", True), ("ＶＧＢ giả", True), ("Người Giả", False), (None, False)):
		la("tên %r" % ten, T.chat_vgb(ten), mong)
	kho, k = _nv("Em gửi báo cáo tháng ạ", ai=['{"muc": "de_biet", "tom_tat": ""}'])
	_quet(kho, 0)
	la("để biết: máy không đáp mà vẫn báo còn chờ", (kho.gui, [[t["chu"] for t in x["tin"]] for x in _chua(kho)["chua_tra_loi"]]), ([], [["Em gửi báo cáo tháng ạ"]]))
	_cuoc(kho, [_tin("m1", "Em gửi báo cáo tháng ạ"), _tin("m2", "Dạ anh", 100)], doi="2")
	kho.ai = ['{"muc": "de_biet", "tom_tat": ""}']
	_quet(kho, 5)
	with _g(kho, MAY, (H.VAI_SOAN,)):
		r = H.tong_hop("2026-12-29 15:04:00")
	la("lượt sau, mốc mới: vẫn còn, bỏ câu dạ", [[t["chu"] for t in x["tin"]] for x in r["chua_tra_loi"]], [["Em gửi báo cáo tháng ạ"]])
	_cuoc(kho, [_tin("m1", "Em gửi báo cáo tháng ạ"), _tin("m3", "Ok em", 50, ra=1)], doi="3")
	_quet(kho, 6)
	la("giám đốc nhắn rồi thì hết, xoá nội dung", (_chua(kho)["chua_tra_loi"], kho.dong[k]["kin"]), ([], ""))
	kho = KhoHen()
	k = _vgb(kho, [_tin("a1", "Dạ anh")])
	_quet(kho, 0)
	la("chỉ dạ thì không báo", _chua(kho)["chua_tra_loi"], [])
	_vgb(kho, [_tin("a2", "Anh xem giúp em")], doi="2")
	_quet(kho, 1)
	kho.dong[k]["khong_doc"] = 1
	la("chủ bảo không đọc thì thôi", _chua(kho)["chua_tra_loi"], [])


@ca("v1351 nhớ nối tin qua nhiều ngày: lượt sau chỉ đọc phần mới mà không mất tin cũ; tin nhắn lại thu hồi thì bỏ; nhóm nhắn dày vẫn đủ và ghi rõ khi có thể còn thiếu")
def _():
	x = lambda ma, ms, ra=0: {"ma": ma, "ms": ms, "ra": ra, "ai": "A", "chu": ma}  # noqa: E731
	la("nối", [t["ma"] for t in T.gop_cho([x("a", 1), x("b", 5)], [x("c", 6)], 5)], ["a", "c"])
	la("đã đáp thì bỏ phần cũ", [t["ma"] for t in T.gop_cho([x("a", 1)], [x("b", 5, 1), x("c", 6)], 5)], ["c"])
	NGAY = 86400
	kho = KhoHen(tu=int(time.time()) - 20 * NGAY)
	goi = []

	def tin_cua(trang, tok, ma, tu):
		goi.append(round((time.time() - tu) / NGAY))
		if kho.hong and goi[-1] > 1:
			raise PT.LoiPancakeTin("lật không kịp")
		ds = kho.tin[ma]
		return [m for m in ds if P.giay_utc(m["inserted_at"]) >= tu], {}
	kho.hong = 0
	with um.patch.object(PT, "_tin_cua", tin_cua):
		_vgb(kho, [_tin("a0", "quá cũ", 9 * NGAY), _tin("a1", "hôm kia", 2 * NGAY), _tin("a2", "sáng nay", 3600)])
		_quet(kho, 0)
		la("lần đầu đọc lùi", ([t["chu"] for t in _chua(kho)["chua_tra_loi"][0]["tin"]], goi), (["hôm kia", "sáng nay"], [1, 7]))
		_vgb(kho, [_tin("a3", "mới", 60)], doi="2")
		kho.tin[next(iter(kho.tin))] = [_tin("a2", "sáng nay", 3600), _tin("a3", "mới", 60)]
		goi.clear()
		_quet(kho, 1)
		la("lượt sau chỉ đọc một ngày, vẫn đủ", ([t["chu"] for t in _chua(kho)["chua_tra_loi"][0]["tin"]], goi), (["hôm kia", "sáng nay", "mới"], [1]))
		kho = KhoHen(tu=int(time.time()) - 20 * NGAY)
		kho.hong = 0
		_vgb(kho, [_tin("b%d" % i, "câu %d" % i, 9000 - i) for i in range(80)])
		_quet(kho, 0)
		la("quá nhiều tin: cắt bớt thì ghi rõ", [(len(r["tin"]), r["thieu"]) for r in _chua(kho)["chua_tra_loi"]], [(T.SO_CHO, 1)])
		kho = KhoHen(tu=int(time.time()) - 20 * NGAY)
		kho.hong = 1
		_vgb(kho, [_tin("b%d" % i, "câu %d" % i, 9000 - i) for i in range(80)])
		_quet(kho, 0)
		r = _chua(kho)["chua_tra_loi"][0]
		la("nhóm dày: giữ phần gần nhất, báo có thể thiếu", (len(r["tin"]), r["tin"][-1]["chu"], r["thieu"]), (T.SO_CHO, "câu 79", 1))
		_vgb(kho, [_tin("c1", "Anh báo rồi", 50, ra=1), _tin("c2", "Còn việc này", 40)], doi="2")
		_quet(kho, 1)
		r = _chua(kho)["chua_tra_loi"][0]
		la("giám đốc nhắn rồi thì hết thiếu", ([t["chu"] for t in r["tin"]], r["thieu"]), (["Còn việc này"], 0))


@ca("v1351 đọc lại một lần sau khi lên app: tin bản cũ đã bỏ thì hiện là chưa trả lời, KHÔNG soạn, KHÔNG gửi; tin chủ bấm bỏ qua thì không hiện lại; câu quá một ngày máy không tự đáp")
def _():
	for muc, mong in (("", 1), (T.BO_QUA, 0)):
		kho, k = _nv("Đếm bánh ở màn nào vậy anh")
		with _g(kho):
			dau = T.dau("m1")
			kho.dong[k] = {"name": k, "chu": CHU, "trang_thai": T.XONG, "muc": muc, "tin_cuoi": dau, "khong_doc": 0, "kin": "", "la_nhom": 0, "luc": NAY, "cho_tu": NAY, "lan_loi": 0}
		_quet(kho, 0)
		la("dòng cũ %r" % muc, (len(_chua(kho)["chua_tra_loi"]), kho.gui, kho.viec.count("ai")), (mong, [], 0))
	kho, k = _nv("Đếm bánh ở màn nào vậy anh", chon=False)
	kho.cd["tu"] = int(time.time()) - 5 * 86400
	_cuoc(kho, [_tin("m1", "Đếm bánh ở màn nào vậy anh", 2 * 86400)])
	_chon(kho, "Người Giả")
	_quet(kho, 0)
	la("đọc lại không đổi dòng đang mở", _doi_moc(), T.CHO_DUYET)
	la("câu hai ngày trước", (len(_chua(kho)["chua_tra_loi"]), kho.gui, kho.viec.count("ai")), (1, [], 0))
	for co_vgb, mong in ((1, (1, 0)), (0, (0, 1))):
		kho = KhoHen(tu=int(time.time()) - 9 * 86400)
		tin = [_tin("m1", "Anh xem giúp", 5 * 86400)]
		_vgb(kho, tin) if co_vgb else _cuoc(kho, tin)
		_quet(kho, 0)
		r = _chua(kho)
		la("chờ năm ngày vẫn còn, có chữ VGB %s" % co_vgb, (len(r["chua_tra_loi"]), r["ngoai"]), mong)


def _doi_moc():
	"""Pancake báo cuộc vừa đổi mà không có tin mới (đã xem, đổi tên): dòng đang chờ giữ nguyên."""
	kho, k = _nv(ai=[HOI % "", '{"du": false}', "Để anh xem"])
	_quet(kho, 0)
	kho.ht[0]["updated_at"] = "9"
	_quet(kho, 1)
	return kho.dong[k]["trang_thai"]


@ca("v1351 Codex: đổi tên bỏ chữ VGB thì hết được đọc ngay dù không có tin mới; dòng bản cũ được bổ sung đủ tin; trạng thái soạn, gửi giữ nguyên")
def _():
	kho = KhoHen()
	tin = [_tin("a%d" % i, "riêng giả %d" % i, 3000 - i) for i in range(50)]
	k = _vgb(kho, tin)
	_quet(kho, 0)
	nd = Z_mo(kho, k)
	la("dòng mới đủ", (len(nd["cho"]), nd["thieu"]), (50, 0))
	kho.dong[k]["kin"] = Z_dong({a: b for a, b in nd.items() if a not in ("cho", "thieu")})
	_vgb(kho, tin, doi="2")
	_quet(kho, 1)
	r = _chua(kho)["chua_tra_loi"]
	la("dòng bản cũ được bổ sung, mức giữ nguyên", ([len(x["tin"]) for x in r], kho.dong[k]["trang_thai"], kho.dong[k]["muc"]), ([50], T.CHO_DUYET, T.QUYET))
	_vgb(kho, tin, ten="Tên riêng giả", doi="3")
	_quet(kho, 2)
	r = _chua(kho)
	la("đổi tên thì chỉ còn số đếm", (r["chua_tra_loi"], r["ngoai"], "riêng giả" in str(r), "cho" in Z_mo(kho, k)), ([], 1, False, False))


@ca("v1351 Codex: dừng đọc ở mốc bảy ngày khi trước đó có thể còn tin chưa đáp thì ghi là có thể thiếu; đọc tới đầu chat thì không; máy chủ nghỉ nhiều ngày không để hở")
def _():
	NGAY, goi = 86400, []
	kho = None

	def tin_cua(trang, tok, ma, tu):
		"""Lật từng trang hai tin, dừng khi trang chạm tin cũ hơn mốc, như _tin_cua thật."""
		goi.append(1)
		ds, ra = sorted(kho.tin[ma], key=lambda m: m["inserted_at"], reverse=True), []
		for i in range(0, len(ds), 2):
			ra += ds[i:i + 2]
			if P.giay_utc(ra[-1]["inserted_at"]) < tu:
				break
		return ra, {}
	with um.patch.object(PT, "_tin_cua", tin_cua):
		for ngay, tu, mong in (((9.5, 9, 8, 3, 0.1), 20, (["8", "3", "0.1"], 1)), ((6, 5, 0.1), 20, (["6", "5", "0.1"], 0)), ((9.5, 9, 8, 3, 0.1), 7.5, (["3", "0.1"], 0))):
			kho = KhoHen(tu=int(time.time() - tu * NGAY))
			_vgb(kho, [_tin("n%s" % n, str(n), int(n * NGAY)) for n in ngay])
			_quet(kho, 0)
			r = _chua(kho)["chua_tra_loi"][0]
			la("%s, bật %s ngày" % (ngay, tu), ([t["chu"] for t in r["tin"]][-len(mong[0]):], r["thieu"]), mong)
		kho = KhoHen(tu=int(time.time() - 20 * NGAY))
		k = _vgb(kho, [_tin("n5", "năm", 5 * NGAY)])
		_quet(kho, 0)
		_vgb(kho, [_tin("n%d" % i, "t%d" % i, i * NGAY // 2) for i in range(1, 10)] + [_tin("n5x", "năm", 5 * NGAY)], doi="2")
		kho.dong[k]["tin_cuoi"] = "khac"
		_quet(kho, 1)
		r = _chua(kho)["chua_tra_loi"][0]
		la("nghỉ bốn ngày vẫn đủ", ([t["chu"] for t in r["tin"]], r["thieu"]), (["năm"] + ["t%d" % i for i in range(9, 0, -1)], 0))


@ca("v1351 Codex: câu dạ vâng không chiếm chỗ của câu cần trả lời; đã ghi thiếu thì cảnh báo còn đó dù phần tin đang giữ bị lọc hết")
def _():
	kho = KhoHen()
	k = _vgb(kho, [_tin("h", "Anh duyệt giúp mẫu này", 3000)] + [_tin("d%d" % i, "Dạ anh", 2000 - i) for i in range(70)])
	_quet(kho, 0)
	la("còn câu cần xử lý", [([t["chu"] for t in x["tin"]], x["thieu"]) for x in _chua(kho)["chua_tra_loi"]], [(["Anh duyệt giúp mẫu này"], 0)])
	kho.dong[k]["kin"] = Z_dong(dict(Z_mo(kho, k), cho=[], thieu=1))
	la("chỉ còn cảnh báo thiếu", [(x["ten"], x["tin"], x["thieu"]) for x in _chua(kho)["chua_tra_loi"]], [("Đối tác giả _ vgb", [], 1)])
	kho, k = _nv("Dạ anh", ai=['{"muc": "de_biet", "tom_tat": ""}'])
	_quet(kho, 0)
	la("chỉ dạ: khép, không giữ nội dung", (kho.dong[k]["trang_thai"], kho.dong[k]["kin"]), (T.XONG, ""))
