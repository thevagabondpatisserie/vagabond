# -*- coding: utf-8 -*-
"""v1222 (anh Việt 30/12/2026): Zalo của giám đốc tự trả lời nhân viên, gửi tin soạn sẵn. Ca khẳng định việc KHÔNG được xảy ra: tự gửi cho người
ngoài danh sách, tự gửi việc tiền hay nhân sự, gửi hai lần, gửi sai người, tài khoản soạn đọc được cuộc khác. Mã trang, tên, tin trong ca đều bịa."""

import contextlib
import datetime as dt
import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import BI_MAT, CHU, DAY, KHAC, NAY, TR, Kho, _cuoc, _gia, _thu, _tin
from vagabond import pancake_tin as PT, vai_cua_hang, zalo_gd as Z, zalo_gd_hen as H, zalo_gd_thuan as T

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


# ---------------------------------------------------------------- tự gửi

HOI = '{"muc": "tra_loi", "tom_tat": "Hỏi cách làm", "hoi_app": "%s"}'
DU = '{"du": true, "tra_loi": "%s"}'


def _chon(kho, *ten):
	with _g(kho):
		return H.luu_nhan_vien(json.dumps([x["k"] for x in H.khung(1)["ds"] if x["ten"] in ten]))


def _nv(chu="Đếm bánh ở màn nào vậy anh", ai=None, chon=True, nhom=False):
	"""Một cuộc của Người Giả, đã chọn làm chat nhân viên (tên cuộc trùng mã khung)."""
	kho = KhoHen()
	ten = _cuoc(kho, [_tin("m1", chu)])
	if chon:
		_chon(kho, "Người Giả")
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
	for mo, kw, ai in (("chưa chọn", {"chon": False}, [HOI % "", soan]), ("cần quyết", {}, ['{"muc": "quyet", "tom_tat": "x"}', soan]),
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
				um.patch.object(Z, "_ai", lambda mo, luat, n, dai: nd.append((luat, n)) or (kho.ai.pop(0) if kho.ai else "")):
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
	la("23 giờ: chưa gửi", (kho.gui, kho.dong[ten]["trang_thai"]), ([], T.CHO_DUYET))
	with _g(kho):
		la("chủ thấy sắp tự gửi", [x["tu"] for x in Z.cho_man()["ds"]], [1])
	_quet(kho, 16 * 60)
	la("7 giờ sáng: gửi", len(kho.gui), 1)
	kho, ten = _nv()
	_quet(kho, 8 * 60)
	_chon(kho)
	_quet(kho, 16 * 60)
	with _g(kho):
		la("đã bỏ chọn", (kho.gui, [x["tu"] for x in Z.cho_man()["ds"]]), ([], [0]))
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
	kho.ai = [HOI % "", '{"du": false}', "s"] + [HOI % "", "s"] * 2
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
	la("giờ gửi", [str(T.gio_gui(NAY.replace(hour=g))) for g in (6, 7, 21, 22)], ["2026-12-29 07:00:00", "2026-12-29 07:00:00", "2026-12-29 21:00:00", "2026-12-30 07:00:00"])


@ca("v1222 Codex #1243: tin tự gửi thêm lúc 21:59, lượt chạy 22:01 thì chờ 7 giờ sáng, không gửi đêm, không bị coi là quá hạn; tin chủ đã duyệt thì theo giờ chủ chọn")
def _():
	kho = KhoHen()
	_khung(kho, "Người Giả A")
	_chon(kho, "Người Giả A")
	kho.nay = NAY.replace(hour=21, minute=59)
	ma = _them(kho, chu="tin muộn", hen=None)
	_quet(kho, 7 * 60 + 1)
	la("22:01 chưa gửi", (kho.gui, kho.hen[ma]["trang_thai"], str(kho.hen[ma]["hen"])), ([], T.DA_DUYET, "2026-12-30 07:00:00"))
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
