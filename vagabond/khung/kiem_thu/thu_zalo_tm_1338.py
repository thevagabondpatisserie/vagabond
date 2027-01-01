# -*- coding: utf-8 -*-
"""v1338 (anh Việt chọn 01/01/2027 "Nối qua Pancake", "Gửi từ Zalo Uyên đang dùng"): hệ thống đọc chat nhà cung cấp đã chọn, soạn sẵn việc, người bấm mới gửi.
Ca khẳng định việc KHÔNG được xảy ra: đọc chat không chọn, đọc tin trước lúc chọn, tự gửi, gửi hai lần, người khác đọc được, nội dung nằm trần.
Mã trang, tên, tin, số trong ca đều bịa."""

import ast
import contextlib
import datetime as dt
import json
import os
import subprocess
import time
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import chat_rieng as R, pancake_tin as PT, zalo_gd_hen as H, zalo_gd_thuan as G, zalo_tm as Z, zalo_tm_thuan as T  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import Chan, Loi, _nem  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
CHU, GD, KHAC = "thumua@vi-du.test", "giamdoc@vi-du.test", "sales@vi-du.test"
TR, BI_MAT, NAY = "pzl_800000000000000019", "chuyện giá giả 789", dt.datetime(2027, 1, 4, 10, 0, 0)
VAI = {CHU: ["Purchase Manager"], GD: ["Giám đốc"], KHAC: ["Sales User"]}


class Kho:
	"""Hai bảng của phần này trong bộ nhớ, nhớ thứ tự lưu và gọi Pancake."""

	def __init__(self, **cd):
		self.cd = Doi(dict({"bat": 1, "chu": CHU, "trang": TR, "ma": "tok-gia", "tu": int(time.time()) - 3600, "moc": 0}, **cd))
		self.bang, self.viec, self.nk, self.cache = {Z.DT_CHAT: {}, Z.DT_VIEC: {}}, [], [], {}
		self.ht, self.tin, self.ai, self.hoi, self.gui, self.loi_gui = [], {}, [], [], [], []

	def get_value(self, bang, ten, cot, **k):
		return 1 if bang == "User" else (self.bang.get(bang, {}).get(ten) or {}).get(cot)

	def get_single_value(self, bang, cot, **k):
		return self.cd.get(cot) if bang == Z.DT else None

	def set_single_value(self, bang, cot, v, **k):
		self.cd[cot] = v

	def set_value(self, bang, ten, cap, **k):
		self.bang[bang][ten].update(cap)
		if "gui_tt" in cap:
			self.viec.append(cap["gui_tt"])

	def sql(self, cau, ts=(), as_dict=False):
		if "get_lock" in cau:
			return [[1]]
		if cau.startswith("select *"):
			d = self.bang[cau.split("`tab")[1].split("`")[0]].get(ts[0])
			return [Doi(d)] if d and d["chu"] == ts[1] else []
		return []

	def count(self, bang, loc):
		return len(self.get_all(bang, loc))

	def exists(self, bang, ten):
		return ten if ten in self.bang.get(bang, {}) else None

	def delete(self, bang, loc):
		self.bang[bang] = {k: v for k, v in self.bang[bang].items() if v["chu"] != loc["chu"]}

	def commit(self):
		self.viec.append("commit")

	def rollback(self):
		self.viec.append("rollback")

	def get_all(self, bang, filters=None, fields=None, pluck=None, **k):
		def khop(d, a, b):
			v = d.get(a)
			if isinstance(b, (list, tuple)):
				return v in b[1] if b[0] == "in" else v != b[1] if b[0] == "!=" else bool(v) and (str(v) <= str(b[1]) if b[0] == "<=" else v < b[1])
			return (v or 0) == b if isinstance(b, int) else v == b
		ds = [Doi(d) for d in self.bang.get(bang, {}).values() if all(khop(d, a, b) for a, b in (filters or {}).items())]
		return [d["name"] for d in ds] if pluck else ds

	def get_doc(self, x):
		if x == Z.DT:
			d = Doi(self.cd)
			d.flags = types.SimpleNamespace()
			d.save = lambda **k: self.cd.update({a: getattr(d, a) for a in ("bat", "chu", "trang", "ma", "tu", "moc")})
			return d
		if isinstance(x, str):
			return Doi({"pc_zcn_trang": "pzl_811111111111111111"})
		d = Doi(x)
		d.flags = types.SimpleNamespace()
		d.insert = lambda **k: self.bang[x["doctype"]].__setitem__(k["set_name"], dict({"name": k["set_name"], "creation": NAY, "nhac_ngay": None, "gui_tt": "", "gui_luc": None, "doi": "", "lan_loi": 0, "thu_lai": None}, **{a: b for a, b in x.items() if a != "doctype"}))
		return d

	def goi(self, pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		self.viec.append(pt)
		if pt == "POST":
			if self.loi_gui and self.loi_gui[0]:
				raise self.loi_gui.pop(0)
			self.loi_gui = self.loi_gui[1:]
			self.gui.append(("tep", tep["file"][0]) if tep else than)
			return {"id": "T%d" % len(self.gui)}
		if duong.endswith("/conversations"):
			return {"conversations": list(self.ht)}
		ma = duong.split("/conversations/")[1].split("/")[0]
		self.hoi.append(ma)
		return {"messages": list(self.tin.get(ma, []))}


@contextlib.contextmanager
def _gia(kho, nguoi=CHU, ho=None):
	mat = types.SimpleNamespace(encrypt=lambda s: s[::-1], decrypt=lambda s: s[::-1])
	ca_ = types.SimpleNamespace(get_value=kho.cache.get, set_value=lambda k, v, **x: kho.cache.__setitem__(k, v))
	fr = types.SimpleNamespace(db=kho, get_all=kho.get_all, get_doc=kho.get_doc, throw=_nem, PermissionError=Chan, ValidationError=Loi, DuplicateEntryError=KeyError, cache=lambda: ca_, flags={},
		local=types.SimpleNamespace(site="gia"), get_roles=lambda u: VAI.get(u, []), log_error=lambda *a, **k: kho.nk.append(str(a) + str(k)),
		session=types.SimpleNamespace(user=nguoi, data={"impersonated_by": ho} if ho else {}))

	def ai(mo, luat, nd, dai):
		kho.ai.append(nd)
		return kho.tra
	with um.patch.object(Z, "frappe", fr), um.patch.object(R, "frappe", fr), um.patch.object(H, "frappe", fr), um.patch.object(H.Z, "frappe", fr), um.patch.object(PT, "_goi", kho.goi), \
			um.patch.object(Z, "now_datetime", lambda: NAY), um.patch.object(Z, "nowdate", lambda: str(NAY)[:10]), um.patch.object(Z, "add_to_date", lambda d, **k: d + dt.timedelta(**k)), \
			um.patch.object(Z, "get_datetime", lambda d: d), um.patch.object(Z, "_ai", ai), um.patch.object(Z, "_ten_ncc", lambda cac: {x: "Nhà Giả " + x for x in cac if x}), \
			um.patch.dict("sys.modules", {"frappe.utils.password": mat}), um.patch("vagabond.lib.key", lambda c, f: c.get(f) or "", create=True), \
			um.patch("vagabond.loi_gian.ghi", lambda td, nd, **k: kho.nk.append(td + nd)):
		yield


def _giay(g):
	return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))


def _ht(kho, so, ten, nhom=0):
	ma = "pzl_g_9%d" % so if nhom else "pzl_u_%s_9%d" % (TR[4:], so)
	tu = {"id": ma if nhom else "pzl_u_9%d" % so, "name": ten, "is_group": bool(nhom)}
	kho.ht.append({"id": ma, "type": "INBOX", "updated_at": _giay(time.time() - 60), "customers": [], "from": tu})
	kho.tin.setdefault(ma, [])
	return ma


def _nhan(kho, ma, chu, truoc=180, ra=False, so=None):
	tu = {"id": TR if ra else "pzl_u_91", "name": "Người Giả"}
	kho.tin[ma].append({"id": "m%s" % (so or len(kho.tin[ma]) + 1) + ma[-3:], "type": "INBOX", "original_message": chu, "from": tu, "inserted_at": _giay(time.time() - truoc)})


def _chon(kho, ma, ten, ncc="N1", nhom=0, truoc=3000):
	k = G.ten_dong(CHU, ma)
	kho.bang[Z.DT_CHAT][k] = {"name": k, "chu": CHU, "bat": 1, "cho": 0, "doi": "", "tu": int(time.time()) - truoc, "da_toi": 0, "lan_loi": 0, "thu_lai": None, "creation": NAY,
		"kin": Z._dong({"ma": ma, "ten": ten, "nhom": nhom, "ncc": ncc}, CHU)}
	return k


def _thu(ham):
	try:
		ham()
		return "qua"
	except Chan:
		return "chan"
	except Loi as e:
		return str(e)


def _tra(*viec):
	return json.dumps({"viec": list(viec)}, ensure_ascii=False)


def _san(nhom=1, **v):
	"""Kho có một chat đã chọn và một việc mở."""
	kho = Kho()
	with _gia(kho):
		ma = _ht(kho, 1, "Nhóm Bơ Giả", nhom)
		k = _chon(kho, ma, "Nhóm Bơ Giả", nhom=nhom)
		kho.bang[Z.DT_VIEC]["V1"] = dict({"name": "V1", "chu": CHU, "chat": k, "loai": T.KHAC, "trang_thai": T.MOI, "luc": NAY, "nhac_ngay": None, "gui_tt": "", "gui_luc": None,
			"kin": Z._dong({"tom_tat": "Tóm giả", "tin": []}, CHU)}, **v)
	return kho, k, ma


# ---------------------------------------------------------------- phần thuần

@ca("1338 đọc giá viết tay: k, triệu, tr2, dấu chấm; chỉ ghi 185 thì không đoán")
def _():
	for s, m in (("185k", 185000), ("1tr2", 1200000), ("1tr250", 1250000), ("1,25 triệu", 1250000), ("1.250k", 1250000), ("185.000đ/kg", 185000), ("1.250.000", 1250000), ("185000", 185000), ("185", None), ("", None), ("liên hệ", None)):
		la(s, T.doc_gia(s), m)


@ca("1338 đọc trả lời của mô hình: số không có trong tin thì bỏ, ngày ngoài khoảng thì bỏ, hỏng thì None để đọc lại")
def _():
	tin = [{"ra": 0, "chu": "Kem tươi lên 154k nha em"}, {"ra": 1, "chu": "Dạ"}]
	doc = lambda s: T.doc_viec(s, tin, NAY)  # noqa: E731
	x = doc(_tra({"loai": "gia", "dong": 1, "tom_tat": "Báo giá", "so_hd": "000999", "ngay": "2020-01-01", "mon": [{"ten": "Kem", "gia": "154k"}, {"ten": "Bơ", "gia": "99k"}]}))[0]
	la("chỉ giữ giá có thật", [(m["ten"], m["gia"]) for m in x["mon"]], [("Kem", 154000)])
	la("số hoá đơn, ngày bịa bị bỏ", (x["so_hd"], x["ngay"]), ("", ""))
	la("trỏ vào câu của tiệm thì gắn về tin của họ", doc(_tra({"loai": "khac", "dong": 2, "tom_tat": "x"}))[0]["dong"], 0)
	la("loại lạ bỏ", doc(_tra({"loai": "mua_ngay", "dong": 1})), [])
	la("không có việc", doc('{"viec": []}'), [])
	la("hỏng", [doc(s) for s in ("", "xin lỗi", "{hỏng", '{"viec": 3}')], [None] * 4)
	la("trùng loại trùng dòng thì gộp", len(doc(_tra({"loai": "gia", "dong": 1}, {"loai": "gia", "dong": 1}))), 1)


@ca("1338 chọn sẵn đơn, hoá đơn: chỉ khi chắc; trùng hay nhiều thì để người chọn")
def _():
	d = lambda *m: [{"ma": x} for x in m]  # noqa: E731
	la("mã có trong tin", T.chon_don(d("PO-01", "PO-02"), "giao don po 02 mai"), "PO-02")
	la("mã dài thắng mã ngắn", T.chon_don(d("PO-02", "PO-02-1"), "PO-02-1"), "PO-02-1")
	la("một đơn", T.chon_don(d("PO-01"), "mai giao"), "PO-01")
	la("nhiều đơn không nhắc mã", T.chon_don(d("PO-01", "PO-02"), "mai giao"), "")
	h = [{"ma": "A", "so": "00000123"}, {"ma": "B", "so": "1123"}, {"ma": "C", "so": "77"}, {"ma": "D", "so": "0077"}]
	la("bỏ số 0 đầu, không khớp đuôi", (T.chon_hd(h, "123"), T.chon_hd(h, "0077"), T.chon_hd(h, "")), ("A", "", ""))


@ca("1338 so giá: cùng đơn vị kho, thiếu số thì không so")
def _():
	la("hộp 1000 g", T.so_sanh(154000, 1000, 145, 180000), {"moi_kho": 154.0, "cu_kho": 145, "pt": 6.2, "them_thang": 1620000})
	la("thiếu", [T.so_sanh(*x) for x in ((None, 1, 1, 1), (1, 0, 1, 1), (1, 1, 0, 1), (1, 1, None, 1))], [None] * 4)


@ca("1338 câu trả lời soạn sẵn: đủ số, đúng tiền tệ, không hứa ngày trả")
def _():
	hd = {"so": "123", "ngay": "2026-12-10", "tt": "xong", "con": 0, "tra": [{"ngay": "2026-12-29", "tien": 8640000}], "unc": 1}
	c = T.cau_tra_loi(T.TIEN, {"hd": hd})
	dung("đã trả", "29/12" in c and "8.640.000 đ" in c and "kèm uỷ nhiệm chi" in c)
	dung("không có tệp thì không nói gửi kèm", "kèm" not in T.cau_tra_loi(T.TIEN, {"hd": dict(hd, unc=0)}))
	c = T.cau_tra_loi(T.TIEN, {"hd": dict(hd, tt="chua", con=1250.5, te="USD")})
	dung("ngoại tệ", "1.250,50 USD" in c and " đ " not in c)
	la("mẫu đổi đơn đổi ngày", T.cau_tra_loi(T.GIAO, {"don": "@don", "ngay": "@ngay"}).count("@"), 2)
	c = T.cau_tra_loi(T.GIA, {"mon": [{"ten": "Kem", "ss": {"pt": 6.2, "them_thang": 5}, "sl_thang": 180, "dvt_kho": "Hộp", "khac": [{"ten": "Nhà Khác Giả"}]}]})
	dung("không lộ nhà khác cho nhà này", "6,2%" in c and "Nhà Khác Giả" not in c)


# ---------------------------------------------------------------- đọc tin

@ca("1338 một lượt: chỉ đọc chat đã chọn, chỉ tin sau lúc chọn, ghi bản mã, không gửi gì; lượt sau không đọc lại thành việc mới")
def _():
	for nhom in (0, 1):
		kho = Kho()
		with _gia(kho):
			a, b = _ht(kho, 1, "Bơ Giả", nhom), _ht(kho, 2, "Gia Đình Giả")
			_chon(kho, a, "Bơ Giả", nhom=nhom)
			_nhan(kho, a, "tin cũ trước lúc chọn", 3500)
			_nhan(kho, a, BI_MAT, 200)
			_nhan(kho, b, "tin riêng tư", 200)
			kho.tra = _tra({"loai": "giao", "dong": 1, "tom_tat": BI_MAT, "ngay": "2027-01-06"})
			la("đọc một chat", Z.quet() > 0, True)
			la("chỉ hỏi chat đã chọn", set(kho.hoi), {a})
			dung("AI chỉ thấy tin sau lúc chọn", len(kho.ai) == 1 and BI_MAT in kho.ai[0] and "tin cũ" not in kho.ai[0] and "riêng tư" not in kho.ai[0])
			ds = list(kho.bang[Z.DT_VIEC].values())
			la("một việc", [(x["loai"], x["trang_thai"]) for x in ds], [(T.GIAO, T.MOI)])
			tho = json.dumps(kho.bang, ensure_ascii=False, default=str) + "".join(kho.nk)
			dung("không nằm trần", BI_MAT not in tho and "Bơ Giả" not in tho)
			la("không gửi", (kho.gui, "POST" in kho.viec), ([], False))
			la("hiện trên màn", [(x["ten"], x["tom_tat"]) for x in Z.cho_man()["ds"]], [("Nhà Giả N1", BI_MAT)])
			kho.ht[0]["updated_at"] = _giay(time.time())
			Z.quet()
			la("lượt sau không hỏi AI lại, không thêm việc", (len(kho.ai), len(kho.bang[Z.DT_VIEC])), (1, 1))


@ca("1338 họ đang nhắn dở thì chờ; AI không trả lời ba lần thì vẫn hiện một việc để người mở Zalo")
def _():
	kho = Kho()
	with _gia(kho):
		a = _ht(kho, 1, "Bơ Giả")
		k = _chon(kho, a, "Bơ Giả")
		_nhan(kho, a, "đang gõ", 5)
		kho.tra = ""
		Z.quet()
		la("chưa hỏi AI", (kho.ai, kho.bang[Z.DT_CHAT][k]["cho"]), ([], 1))
		kho.tin[a] = []
		_nhan(kho, a, "hỏi gì đó", 300)
		for i in range(3):
			kho.bang[Z.DT_CHAT][k]["thu_lai"] = None
			Z.quet()
			la("lần %d" % (i + 1), len(kho.bang[Z.DT_VIEC]), 1 if i == 2 else 0)
		la("loại việc", [x["loai"] for x in kho.bang[Z.DT_VIEC].values()], [T.KHAC])


@ca("1338 chưa bật, hay ca kiểm chạy trên site thật: dừng ngay, không gọi ra ngoài")
def _():
	kho = Kho(bat=0)
	with _gia(kho):
		la("tắt", (Z.quet(), kho.viec), (0, []))
	kho = Kho()
	with _gia(kho):
		Z.frappe.flags["vagabond_kiem_that"] = 1
		la("ca thật", (Z.quet(), kho.viec), (0, []))


# ---------------------------------------------------------------- quyền

@ca("1338 chỉ chủ số Zalo đọc và gửi được; giám đốc chỉ thấy cài đặt; người đăng nhập hộ không thấy")
def _():
	kho, k, _ma = _san()
	viec = (("xem", lambda: Z.xem("V1")), ("gửi", lambda: Z.gui("V1", "chào")), ("danh sách gửi", Z.ds_gui), ("gửi tệp", lambda: Z.gui_tep("x")), ("làm", lambda: Z.lam("V1", "xong")), ("tệp", lambda: Z.tep_unc("V1", "H")),
		("khung", Z.khung), ("lưu chat", lambda: Z.luu_chat("[]")), ("so giá", lambda: Z.so_gia("V1", "[]")), ("lưu giá", lambda: Z.luu_gia("V1", "[]")))
	for nguoi, ho in ((GD, None), (KHAC, None), (CHU, KHAC)):
		with _gia(kho, nguoi, ho), um.patch.object(Z, "_nguoi_mua", lambda: []):
			for t, ham in viec:
				la("%s %s" % (nguoi, t), _thu(ham), "chan")
			m = Z.cho_man()
			dung("màn không có tin", m is None or ("ds" not in m and "Tóm giả" not in json.dumps(m)))
			la("giám đốc có Cài đặt", bool(m and m.get("gd")), nguoi == GD)
			la("việc cần làm", Z.viec_can_lam(nguoi) if nguoi != CHU else [], [])
	with _gia(kho, KHAC):
		la("người ngoài không khai được", _thu(lambda: Z.luu(TR, "x", 1)), "chan")
	la("không gửi gì", kho.gui, [])


@ca("1338 khai mã: mã cất dạng mã hoá; đổi tài khoản hay đổi số thì xoá chat, việc của người cũ; số đang nối chỗ khác thì từ chối")
def _():
	kho = Kho(bat=0, chu="", trang="", ma="")
	with _gia(kho):
		la("mời khai", Z.cho_man(), {"khai": 1})
		m = Z.luu(TR, "ma-bi-mat", 1)
		dung("màn không lộ mã", m["co_ma"] == 1 and "ma-bi-mat" not in json.dumps(m, default=str) and "ma-bi-mat" not in kho.cd["ma"])
		dung("trùng số chỗ khác", "đang nối" in _thu(lambda: Z.luu("pzl_811111111111111111", "x", 1)))
	kho, k, _ma = _san()
	with _gia(kho, GD), um.patch.object(Z, "_nguoi_mua", lambda: []):
		VAI["moi@vi-du.test"] = ["Purchase Manager"]
		Z.luu(TR, "", 1, "moi@vi-du.test")
		la("đổi người thì sạch", (kho.bang[Z.DT_CHAT], kho.bang[Z.DT_VIEC], kho.cd["chu"]), ({}, {}, "moi@vi-du.test"))


@ca("1338 chọn lại chat đã bỏ: chỉ đọc từ lúc chọn lại; chat không tích thì thôi đọc")
def _():
	kho, k, ma = _san()
	with _gia(kho):
		kho.bang[Z.DT_CHAT][k].update(tu=1, da_toi=5)
		Z.luu_chat("[]")
		la("thôi đọc", kho.bang[Z.DT_CHAT][k]["bat"], 0)
		Z.luu_chat(json.dumps([{"k": k, "ncc": ""}]))
		x = kho.bang[Z.DT_CHAT][k]
		la("đọc lại từ lúc này", (x["bat"], time.time() - x["tu"] < 5, x["da_toi"]), (1, True, 0))
		dung("mã lạ bị từ chối", "không còn trả về" in _thu(lambda: Z.luu_chat(json.dumps([{"k": "la", "ncc": ""}]))))


# ---------------------------------------------------------------- gửi

@ca("1338 gửi câu trả lời: ghi Đang gửi và lưu TRƯỚC khi gọi; đi đúng một tin; bấm liền lần hai không đi nữa")
def _():
	kho, k, ma = _san()
	with _gia(kho):
		la("gửi", Z.gui("V1", "Câu của người bấm")["tt"], T.DA_GUI)
		la("đúng câu đang thấy", [x["message"] for x in kho.gui], ["Câu của người bấm"])
		i = kho.viec.index("POST")
		la("thứ tự", kho.viec[i - 2:i], [T.DANG_GUI, "commit"])
		dung("bấm lại", _thu(lambda: Z.gui("V1", "Câu của người bấm")) != "qua" and len(kho.gui) == 1)


@ca("1338 chủ số Zalo thôi làm Thu mua thì hết xem, hết gửi; chat đã bỏ chọn thì không gửi được nữa")
def _():
	kho, k, ma = _san()
	with _gia(kho), um.patch.dict(VAI, {CHU: ["Sales User"]}):
		la("thôi vai", [_thu(lambda: Z.xem("V1")), _thu(lambda: Z.gui("V1", "chào"))], ["chan", "chan"])
	kho.bang[Z.DT_CHAT][k]["bat"] = 0
	with _gia(kho):
		dung("chat đã bỏ chọn", "không còn nối" in _thu(lambda: Z.gui("V1", "chào")))
	la("không gửi gì", kho.gui, [])


@ca("1338 mất phản hồi: dừng ở Chưa rõ, không gửi lại; bị từ chối thì bấm lại được")
def _():
	kho, k, ma = _san()
	with _gia(kho):
		kho.loi_gui = [PT.LoiMang("mất mạng")]
		la("chưa rõ", Z.gui("V1", "chào")["tt"], T.CHUA_RO)
		dung("không gửi lại", _thu(lambda: Z.gui("V1", "chào")) != "qua" and kho.gui == [])
	kho, k, ma = _san()
	with _gia(kho):
		kho.loi_gui = [PT.LoiTuChoi("từ chối")]
		la("từ chối", Z.gui("V1", "chào")["tt"], T.MOI)
		la("bấm lại", (Z.gui("V1", "chào")["tt"], len(kho.gui)), (T.DA_GUI, 1))


def _to(k, **them):
	return dict({"kieu": Z.DON, "ma": "PO-01", "ncc": "N1", "ngay": "2027-01-04", "chu": "Đơn PO-01", "tien": 1, "k": "G1", "chat": k, "ten": "x", "ten_chat": "y", "nhom": 1}, **them)


@ca("1338 gửi chứng từ: tệp rồi câu, đúng một lần; mất phản hồi thì Chưa rõ; tệp lên được mà tin bị từ chối thì bấm lại được; Đã gửi tay thì không gọi Pancake")
def _():
	def dat():
		kho, k, ma = _san()
		return kho, um.patch.multiple(Z, _cong_viec_gui=lambda c: [_to(k)], _dung_tep=lambda x: [("don.pdf", b"%PDF", "application/pdf")])
	kho, va = dat()
	with _gia(kho), va:
		la("gửi", Z.gui_tep("G1")["tt"], T.DA_GUI)
		la("tệp, tin tệp, tin chữ", (kho.gui[0], kho.gui[1].get("content_ids"), "PO-01" in kho.gui[2]["message"], len(kho.gui)), (("tep", "don.pdf"), ["T1"], True, 3))
		Z.gui_tep("G1")
		la("bấm lại không đi nữa", len(kho.gui), 3)
		la("không hiện lại", Z.ds_gui(), {"ds": []})
	kho, va = dat()
	with _gia(kho), va:
		kho.loi_gui = [None, PT.LoiMayChu("502")]
		la("mất phản hồi lúc gửi tệp", Z.gui_tep("G1")["tt"], T.CHUA_RO)
		dung("không gửi lại", _thu(lambda: Z.gui_tep("G1")) != "qua" and len(kho.gui) == 1)
		la("còn hiện để người kiểm", [x["gui"] for x in Z.ds_gui()["ds"]], [T.CHUA_RO])
		Z.gui_tep("G1", 1)
		la("đã gửi tay", (Z.ds_gui()["ds"], len(kho.gui)), ([], 1))
	kho, va = dat()
	with _gia(kho), va:
		kho.loi_gui = [None, PT.LoiTuChoi("không")]
		la("bị từ chối", Z.gui_tep("G1")["tt"], T.MOI)
		la("bấm lại được", Z.gui_tep("G1")["tt"], T.DA_GUI)
	kho, va = dat()
	with _gia(kho), va:
		kho.loi_gui = [None, None, PT.LoiTuChoi("không")]
		la("tệp đã tới thì tính là đã gửi, không gửi tệp hai lần", Z.gui_tep("G1")["tt"], T.DA_GUI)


@ca("1338 (Codex #1416) Đã gửi tay ở tab này thì tab kia bấm gửi cũng không đi")
def _():
	kho, k, ma = _san()
	with _gia(kho), um.patch.multiple(Z, _cong_viec_gui=lambda c: [_to(k)], _dung_tep=lambda x: [("don.pdf", b"%PDF", "application/pdf")]):
		Z.gui_tep("G1", 1)
		la("không gửi", (Z.gui_tep("G1")["tt"], kho.gui), (T.BO, []))


@ca("1338 (Codex #1416) tin nhà cung cấp về muộn hơn tin đã đọc hai phút hay ba tiếng vẫn thành việc, đúng một lần; nhóm hơn 60 tin thì tin cũ không thành tin mới")
def _():
	for muon in (320, 10800):
		kho = Kho()
		with _gia(kho):
			a = _ht(kho, 1, "Bơ Giả")
			_chon(kho, a, "Bơ Giả", truoc=20000)
			for i in range(70):
				_nhan(kho, a, "câu %d" % i, 15000 + i)
			_nhan(kho, a, "tiệm nhắn", 200, ra=True)
			kho.tra = _tra()
			Z.quet()
			n = len(kho.ai)
			_nhan(kho, a, "thanh toán chưa em", muon)
			kho.ht[0]["updated_at"] = _giay(time.time())
			kho.tra = _tra({"loai": "tien", "dong": 1, "tom_tat": "hỏi tiền"})
			Z.quet()
			la("một việc", ([x["loai"] for x in kho.bang[Z.DT_VIEC].values()], len(kho.ai) - n), ([T.TIEN], 1))
			kho.ht[0]["updated_at"] = _giay(time.time() + 1)
			Z.quet()
			la("không đọc lại", (len(kho.bang[Z.DT_VIEC]), len(kho.ai) - n), (1, 1))


def _lan(hd, pe, tien, ngay="2027-01-03"):
	return {"hd": hd, "pe": pe, "ngay": ngay, "tien": tien, "so": "S" + hd, "te": "VND"}


@ca("1338 (Codex #1416) uỷ nhiệm chi gửi theo từng tệp: hai hoá đơn chung tệp đi một lần, hoá đơn thêm lần trả thì chỉ thêm tệp mới; không chắc số tiền thì không ghi")
def _():
	gon = lambda ds: [(m["tep"], m["hd"], m["tien"]) for m in ds]  # noqa: E731
	mot = T.gom_unc([_lan("H1", "P1", 10), _lan("H2", "P1", 20)], {"P1": ["U1"]}, [])
	la("một tệp hai hoá đơn", gon(mot), [("U1", ["H1", "H2"], 30)])
	hai = T.gom_unc([_lan("H1", "P1", 10), _lan("H2", "P1", 20), _lan("H1", "P2", 5)], {"P1": ["U1"], "P2": ["U2"]}, [])
	la("thêm lần trả", gon(hai), [("U1", ["H1", "H2"], 30), ("U2", ["H1"], 5)])
	la("phiếu chi hai tệp", gon(T.gom_unc([_lan("H1", "P1", 10)], {"P1": ["U1", "U2"]}, [])), [("U1", ["H1"], None), ("U2", ["H1"], None)])
	hs = {"hd": ["H1"], "tep": ["U9"], "ngay": "2026-12-20", "tien": [10, 10]}
	la("hồ sơ khớp số, giữ ngày của hồ sơ", [(m["tep"], m["tien"], m["ngay"]) for m in T.gom_unc([_lan("H1", "P1", 10)], {}, [hs])], [("U9", 10, "2026-12-20")])
	la("hồ sơ lệch số", gon(T.gom_unc([_lan("H1", "P1", 7)], {}, [hs])), [("U9", ["H1"], None)])
	la("phiếu chi đã có tệp riêng thì không tính cho hồ sơ", gon(T.gom_unc([_lan("H1", "P2", 5)], {"P2": ["U2"]}, [hs])), [("U2", ["H1"], 5)])
	la("câu kèm", ["số tiền" in Z._cau_kem({"kieu": Z.UNC, "chu": "Uỷ nhiệm chi", "tien": x, "te": "VND"}) for x in (10, None)], [True, False])


@ca("1338 uỷ nhiệm chi đã kèm câu trả lời thì nút gửi chứng từ không gửi lại; bị từ chối thì còn gửi được; đang chưa rõ thì không kèm")
def _():
	def dat():
		kho, k, ma = _san()
		c = Doi(kho.cd)
		return kho, um.patch.multiple(Z, _tep_cua_hd=lambda n, h: ["/files/u1"], _dung_tep=lambda x: [("u.pdf", b"1", "application/pdf")],
			_cong_viec_gui=lambda _c: [dict(_to(k, kieu=Z.UNC, tep=["/files/u1"], te="VND"), k=Z._khoa_gui(c, Z.UNC, "/files/u1"))])
	kho, va = dat()
	with _gia(kho), va:
		la("kèm câu trả lời", (Z.gui("V1", "chào", "HD1")["tt"], len(kho.gui)), (T.DA_GUI, 3))
		la("không còn trong danh sách", Z.ds_gui(), {"ds": []})
	kho, va = dat()
	with _gia(kho), va:
		kho.loi_gui = [None, PT.LoiTuChoi("không")]
		la("từ chối", (Z.gui("V1", "chào", "HD1")["tt"], [x["gui"] for x in Z.ds_gui()["ds"]]), (T.MOI, [""]))
	kho, va = dat()
	with _gia(kho), va:
		kho.loi_gui = [None, PT.LoiMang("mất")]
		ma_ = Z.ds_gui()["ds"][0]["k"]
		Z.gui_tep(ma_)
		dung("chưa rõ thì không kèm", "chưa rõ" in _thu(lambda: Z.gui("V1", "chào", "HD1")) and len(kho.gui) == 1)


@ca("1338 máy chủ chết giữa lúc gửi: lượt quét đổi thành Chưa rõ, không tự gửi")
def _():
	kho, k, ma = _san(gui_tt=T.DANG_GUI, gui_luc=NAY - dt.timedelta(minutes=9))
	with _gia(kho):
		Z.quet()
		la("chưa rõ", (kho.bang[Z.DT_VIEC]["V1"]["gui_tt"], kho.gui), (T.CHUA_RO, []))


@ca("1338 chỉ một chỗ gửi tin, và lượt quét nền không dẫn tới chỗ đó")
def _():
	cay = ast.parse(open(Z.__file__, encoding="utf-8").read())
	goi = {f.name: {n.func.id for n in ast.walk(f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} for f in cay.body if isinstance(f, ast.FunctionDef)}
	post = [f.name for f in cay.body if isinstance(f, ast.FunctionDef) and any(isinstance(n, ast.Constant) and n.value == "POST" and isinstance(getattr(n, "ctx", None), type(None)) for c in ast.walk(f)
		if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "_goi" for n in c.args)]
	la("hàm gọi POST", sorted(post), ["_dang", "_gui"])
	la("ai gọi _dang", sorted(f for f, g in goi.items() if "_dang" in g), ["_gui"])
	la("ai gọi _gui", sorted(f for f, g in goi.items() if "_gui" in g), ["gui", "gui_tep"])
	toi, cho = set(), ["quet"]
	while cho:
		f = cho.pop()
		if f not in toi:
			toi.add(f)
			cho += [x for x in goi.get(f, ()) if x in goi]
	dung("quét không gửi", "_mot_chat" in toi and not toi & {"_dang", "_gui", "gui", "gui_tep"})


@ca("1338 bảng không cấp quyền cho vai nào, không sửa tay được")
def _():
	goc = os.path.join(os.path.dirname(Z.__file__), "vagabond", "doctype")
	for t in (Z.DT, Z.DT_CHAT, Z.DT_VIEC):
		n = t.lower().replace(" ", "_")
		la(t, json.load(open(os.path.join(goc, n, n + ".json"), encoding="utf-8"))["permissions"], [])
		dung("khoá", "vgb_zalo_tm" in open(os.path.join(goc, n, n + ".py"), encoding="utf-8").read())


@ca("1338 màn (node): khối, chi tiết, gửi chứng từ, chọn chat")
def _():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "zalo_tm_1338.js")], capture_output=True, text=True, timeout=60)
	dung("node\n" + (r.stdout + r.stderr)[-3000:], r.returncode == 0)
