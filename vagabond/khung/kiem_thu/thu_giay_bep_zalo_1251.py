# -*- coding: utf-8 -*-
"""v1251 Lấy ảnh giấy bếp từ nhóm Zalo bếp (anh Việt chọn 30/12/2026). Ca khẳng định việc KHÔNG được xảy ra: đọc chat ngoài nhóm đã chọn, giữ ảnh
không phải giấy bếp, cộng hai lần cùng tờ, Sales tự gửi BTP không có tờ nào chứng. Dữ liệu giả."""

import contextlib
import datetime as dt
import json
import time
import types
import unittest.mock as um
from datetime import date

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import giay_bep_so_banh as G, giay_bep_so_banh_thuan as T, giay_bep_zalo as Q, pancake_tin as PT, zalo_gd as Z, zalo_gd_hen as H  # noqa: E402
from vagabond.khung.kiem_thu.thu_giay_bep_so_banh_1249 import A, B, BANH, C, K1, K2, NAY, _ghi, _kho, _lenh, _me, _o  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import CHU, KHAC, TR, Kho, _gia, _thu, _tin  # noqa: E402

HQ = date(2026, 12, 29)


def _luot(ten, *to, luc=NAY, khoa=(K1, K2), xong=(), hong=0):
	return {"ten": ten, "luc": luc, "hong": hong, "banh": BANH, "to": list(to), "khoa": list(khoa), "xong": list(xong)}


def _gop(*cac, ngay=NAY):
	return T.gop_giay(list(cac), ngay, NAY)


def _dong(stt, so, **k):
	return dict({"stt": stt, "ten": {1: "Hoa Trà 12", 3: "Mây 16"}[stt], "so": so, "hong": 0}, **k)


@ca("v1251 gộp Sổ lệnh: tờ gửi sau thay tờ trước chứ không cộng, khác số thì nhắc; đã ghi thì thôi hiện, tờ mới khác số thì hiện lại")
def _so_lenh():
	r = _gop(_luot("L1", _lenh(_dong(1, 4))), _luot("L2", _lenh(_dong(1, 6), _dong(3, 2))))["dong"]
	la("6 chứ không 10", [(x["ma"], x["so"], x["phieu"]) for x in r], [(A, 6, ["L1", "L2"]), (C, 2, ["L2"])])
	dung("nhắc hai lần khác nhau, xem được cả hai tờ", "trước 4, sau 6" in " ".join(r[0]["nhac"]) and r[0]["anh"] == ["L1/1", "L2/1"])
	la("gửi lại y nguyên: không nhắc", _gop(_luot("L1", _lenh(_dong(1, 4))), _luot("L2", _lenh(_dong(1, 4))))["dong"][0]["nhac"], [])
	k = "sx|%s|" % A
	la("đã ghi", _gop(_luot("L1", _lenh(_dong(1, 4)), xong=[k]))["dong"], [])
	la("đã ghi rồi bếp gửi lại y nguyên", _gop(_luot("L1", _lenh(_dong(1, 4)), xong=[k]), _luot("L2", _lenh(_dong(1, 4))))["dong"], [])
	la("đã ghi rồi bếp gửi số mới", [x["so"] for x in _gop(_luot("L1", _lenh(_dong(1, 4)), xong=[k]), _luot("L2", _lenh(_dong(1, 9))))["dong"]], [9])
	la("tờ của ngày khác không lẫn vào", _gop(_luot("L1", _lenh(_dong(1, 4), can_cho="29/12")))["dong"], [])
	la("xem bảng hôm qua thì thấy tờ hôm qua", len(_gop(_luot("L1", _lenh(_dong(1, 4), can_cho="29/12"), luc=HQ), ngay=HQ)["dong"]), 1)


@ca("v1251 gộp phiếu cân mẻ: chỉ ở bảng hôm nay, giấy hai ngày; hai phiếu giống hệt thì nhắc; ảnh hỏng được đếm")
def _phieu():
	x = _me(_dong(1, 19))
	la("hôm nay", [(y["ma"], y["so"], y["khoa"], y["anh"]) for y in _gop(_luot("L1", x))["dong"]], [(A, 19, K2, ["L1/2"])])
	la("bảng ngày khác không hiện BTP", _gop(_luot("L1", x), ngay=date(2026, 12, 31))["dong"], [])
	la("giấy ba hôm trước không hiện", _gop(_luot("L1", x, luc=date(2026, 12, 27)))["dong"], [])
	r = _gop(_luot("L1", x), _luot("L2", x, khoa=("giay:" + "c" * 16, "giay:" + "d" * 16)))["dong"]
	la("hai phiếu giống nhau: phiếu sau bị nhắc", [any("Giống phiếu" in n for n in y["nhac"]) for y in r], [False, True])
	la("đã ghi", _gop(_luot("L1", x, xong=["btp|%s|%s" % (A, K2)]))["dong"], [])
	la("ảnh hỏng hôm nay đếm, cũ thì thôi", [_gop(_luot("L1", hong=2, luc=d))["hong"] for d in (NAY, date(2026, 12, 27))], [2, 0])


@ca("phiếu cân mẻ sửa số rồi gửi lại: cả hai phiếu bị nhắc nên không phiếu nào tích sẵn; khác ngày, khác bánh, cùng ảnh thì không nhắc")
def _phieu_sua():
	K = ("giay:" + "c" * 16, "giay:" + "d" * 16)
	x, y = _me(_dong(1, 19)), _me(_dong(1, 17))
	tich = lambda r: [T.soat_btp(z, 0, None, False, False, NAY)["chac"] for z in r]  # noqa: E731
	r = _gop(_luot("L1", x), _luot("L2", y, khoa=K))["dong"]
	la("không phiếu nào tích sẵn", ([z["so"] for z in r], tich(r)), ([19, 17], [0, 0]))
	dung("mỗi phiếu nói số của phiếu kia", "sau ghi 17" in r[0]["nhac"][0] and "trước ghi 19" in r[1]["nhac"][0])
	r = _gop(_luot("L1", x, xong=["btp|%s|%s" % (A, K2)]), _luot("L2", y, khoa=K))["dong"]
	la("phiếu trước đã cộng: chỉ còn phiếu sau, không tích sẵn", ([z["so"] for z in r], tich(r)), ([17], [0]))
	dung("nói đã cộng 19", "đã cộng, ghi 19" in r[0]["nhac"][0])
	la("một phiếu thì vẫn tích sẵn", tich(_gop(_luot("L1", x))["dong"]), [1])
	trung = lambda r: any("Phiếu" in c for z in r for c in z["nhac"])  # noqa: E731
	la("bánh khác, cùng ảnh: không nhắc", [trung(_gop(_luot("L1", x), _luot("L2", v, khoa=k))["dong"]) for v, k in ((_me(_dong(3, 17)), K), (y, (K1, K2)))], [False, False])
	la("mẻ hôm qua và mẻ hôm nay thì không nhắc", [z["nhac"] for z in _gop(_luot("L1", _me(_dong(1, 19), ngay="29/12"), luc=HQ), _luot("L2", y, khoa=K))["dong"]], [[], []])


@ca("chụp tay trong một lượt hai phiếu cùng bánh khác số: cũng nhắc cả hai, như giấy trong nhóm")
def _tay_hai_phieu():
	to, thay = [_me(_dong(1, 19), anh=1), _me(_dong(1, 17), anh=2)], []
	with um.patch.object(G, "_duoc", lambda: {"sx": 1, "btp": 1}), um.patch.object(G, "_bang", lambda ngay: Doi(dong=[Doi(ma_hang=b["ma"], ten_banh=b["ten"]) for b in BANH])), \
			um.patch.object(G.frappe, "get_single", lambda *a: Doi(dong=[])), um.patch.object(G, "getdate", lambda *a: NAY), \
			um.patch.object(G, "_anh", lambda ds: [(b"", "image/jpeg", K1), (b"", "image/jpeg", K2)]), um.patch.object(G, "_goi_ai", lambda tep, banh: {"to": to}), \
			um.patch.object(G, "_soat", lambda kq, *a: (thay.extend(kq["dong"]), 0)):
		G.doc("2026-12-30", "[]")
	la("cả hai phiếu bị nhắc", [(x["so"], "chỉ tích phiếu" in " ".join(x["nhac"])) for x in thay], [(19, True), (17, True)])
	la("không phiếu nào tích sẵn", [T.soat_btp(x, 0, None, False, False, NAY)["chac"] for x in thay], [0, 0])


@ca("v1251 lọc tin: chỉ ảnh, không chữ, không tin trích, không tin đã gỡ, không trước mốc; gom lô theo người, chờ ngừng gửi")
def _loc():
	anh = lambda u="https://a.test/1.jpg": {"type": "photo", "url": u}  # noqa: E731
	ds = [_tin("m1", "chuyện riêng", 900, attachments=[anh(), anh("https://a.test/2.jpg")]), _tin("m2", "chỉ chữ", 800), _tin("m3", "", 700, attachments=[anh()], is_removed=True),
		_tin("m4", "", 7200, attachments=[anh()]), _tin("m5", "", 600, attachments=[{"type": "replied_message", "attachments": [anh()]}])]
	r = T.anh_trong_tin(ds, time.time() - 3600)
	la("hai ảnh của m1", [x["url"][-5:] for x in r], ["1.jpg", "2.jpg"])
	dung("không mang chữ, dấu khác nhau", "riêng" not in json.dumps(r, ensure_ascii=False) and r[0]["dau"] != r[1]["dau"])
	o = lambda ai, phut: {"ai": ai, "ms": -phut * 60000, "dau": "%s%s" % (ai, phut)}  # noqa: E731
	la("lô", [[y["dau"] for y in x] for x in T.chia_lo([o("a", 60), o("a", 55), o("b", 54), o("a", 53), o("a", 30), o("a", 2)], 0)], [["a60", "a55"], ["b54"], ["a53"], ["a30"]])
	la("quá sáu ảnh thì tách", [len(x) for x in T.chia_lo([o("a", 60 - i) for i in range(8)], 0)], [6, 2])
	tep = lambda u="https://a.test/x", **k: dict({"type": "file", "url": u}, **k)  # noqa: E731
	r = lambda *a: [x.get("tep") for x in T.anh_trong_tin([_tin("p1", "", 900, attachments=list(a))], 0)]  # noqa: E731
	la("tệp PDF theo tên, theo đường dẫn, không rõ đuôi", r(tep(name="Cân mẻ ngày 31.12.PDF"), tep("https://a.test/a.pdf?x=1.docx"), tep(type="document", mime_type="pdf"), tep()), [2, 2, 2, 1])
	la("Word, Excel, phim, tiếng thì thôi", r(tep(name="a.docx"), tep(mime_type="xlsx"), tep("https://a.test/a.xlsx"), tep(type="video"), tep(type="audio"), tep("")), [])
	la("PDF đứng một lô riêng", [[y["dau"] for y in x] for x in T.chia_lo([o("a", 60), dict(o("a", 59), tep=1), dict(o("a", 58), tep=1), o("a", 57)], 0)], [["a60"], ["a59"], ["a58"], ["a57"]])
	la("tờ khác loại bị bỏ, số ảnh bịa thì trống", [(x["loai"], x["anh"]) for x in T.to_giay_bep({"to": [_lenh(anh=9), {"loai": "khac", "anh": 1}, "rác", _me()]}, 2)], [("so_lenh", None), ("can_me", 2)])


@ca("v1251 địa chỉ ảnh: chỉ https ra máy chủ công khai, không cho kéo vào mạng trong")
def _dia_chi():
	def thu(url, ip="93.184.216.34"):
		with um.patch.object(Q.socket, "getaddrinfo", lambda *a, **k: [(2, 1, 6, "", (ip, 443))]):
			return Q._duong_sach(url)
	la("công khai", thu("https://a.test/1.jpg"), "https://a.test/1.jpg")
	for u, ip in (("http://a.test/1.jpg", None), ("https://a.test:8000/x", None), ("file:///etc/passwd", None), ("", None), ("https://a.test/x", "127.0.0.1"), ("https://a.test/x", "169.254.169.254"),
			("https://a.test/x", "10.0.0.5"), ("https://a.test/x", "::1")):
		nem("chặn %s %s" % (u, ip), lambda: thu(u, ip or "93.184.216.34"))


@contextlib.contextmanager
def _q(kho, nguoi=CHU):
	gio = lambda s: s if isinstance(s, dt.datetime) else dt.datetime.combine(s, dt.time()) if isinstance(s, date) else dt.datetime.fromisoformat(str(s))  # noqa: E731
	with _gia(kho, nguoi):
		with um.patch.object(H, "frappe", Z.frappe), um.patch.object(Q, "frappe", Z.frappe), um.patch.object(Q, "now_datetime", lambda: kho.nay), um.patch.object(Q, "get_datetime", gio), \
				um.patch.object(Q, "getdate", lambda *a: kho.nay.date()), um.patch.object(H, "now_datetime", lambda: kho.nay), um.patch.object(H, "get_datetime", gio), \
				um.patch.object(H, "add_to_date", lambda d, **k: d + dt.timedelta(**k)):
			yield


def _kho_nhom():
	kho = Kho(danh_ba="", nhan_vien="", nhat_ky="", giay_nhom="", giay_nho="")
	for i, (t, n) in enumerate((("Nhóm Bếp Giả", True), ("Nhóm Khác Giả", True), ("Người Riêng Giả", False))):
		loai = "g" if n else "u"
		ma = "pzl_%s_%s_%d" % (loai, TR[4:], 70 + i)
		kho.ht.append({"id": ma, "type": "INBOX", "updated_at": "1", "customers": [], "from": {"id": "pzl_%s_%d" % (loai, 70 + i), "name": t, "is_group": n}})
		kho.tin[ma] = [_tin("t%d" % i, "chữ %d" % i, 900, attachments=[{"type": "photo", "url": "https://a.test/%d.jpg" % i}])]
	return kho


@ca("v1251 chọn nhóm: chỉ chủ số Zalo, chỉ hiện nhóm, tên và mã lưu dạng mã hoá, đổi số Zalo thì xoá, bỏ hết thì thôi đọc")
def _chon():
	kho = _kho_nhom()
	with _q(kho, KHAC):
		la("người khác", [_thu(Q.khung)[0], _thu(Q.luu_nhom, "[]")[0]], ["chan", "chan"])
	with _q(kho):
		ds = Q.khung()["ds"]
		la("chỉ hai nhóm", sorted(x["ten"] for x in ds), ["Nhóm Bếp Giả", "Nhóm Khác Giả"])
		rieng = [x["k"] for x in H.khung()["ds"] if x["ten"] == "Người Riêng Giả"][0]
		la("chat riêng một người thì không nhận", (_thu(Q.luu_nhom, json.dumps([rieng]))[0], kho.cd["giay_nhom"]), ("loi", ""))
		k = [x["k"] for x in ds if x["ten"] == "Nhóm Bếp Giả"]
		la("lưu", Q.luu_nhom(json.dumps(k))["giay"], 1)
		dung("không nằm trần", "Nhóm Bếp" not in kho.cd["giay_nhom"] and "pzl_g_" not in kho.cd["giay_nhom"] and kho.cd["giay_nhom"])
		la("mở lại thấy đang chọn", [x["ten"] for x in Q.khung()["ds"] if x["chon"]], ["Nhóm Bếp Giả"])
		la("bỏ hết", (Q.luu_nhom("[]")["giay"], kho.cd["giay_nhom"]), (0, ""))
		Q.luu_nhom(json.dumps(k))
		kho.cd["giay_nho"] = "x"
		Z.luu("pzl_800000000000000010", "tok-2", 1)
		la("đổi số Zalo", (kho.cd["giay_nhom"], kho.cd["giay_nho"]), ("", ""))


DON = []


def _chay(kho, tra, tai=None):
	"""Một lượt quét: trả (các mã chat đã hỏi, dòng lưu, tệp lưu, số lần đọc AI)."""
	hoi, luu, tep, ai = [], [], [], []
	goc = PT._tin_cua

	def tin_cua(trang, tok, ma, tu):
		hoi.append(ma[-2:])
		return goc(trang, tok, ma, tu)

	def goi_ai(anh, banh):
		ai.append(len(anh))
		if isinstance(tra, Exception):
			raise tra
		return {"to": tra}

	def lay(x):
		d = Doi(x)
		d.flags = types.SimpleNamespace()
		d["name"] = "GB%d" % len(luu)
		d.insert = lambda **k: luu.append(x)
		d.save = lambda **k: tep.append(x["file_name"])
		return d
	with _q(kho), um.patch.object(PT, "_tin_cua", tin_cua), um.patch.object(Q, "_tai", tai or (lambda u: u.encode())), um.patch.object(Q, "_nho_lai", lambda b: (b, "image/jpeg")), \
			um.patch.object(Q, "_banh", lambda: BANH), um.patch.object(Q, "_don_cu", lambda: DON.append(1)), um.patch.object(G, "_goi_ai", goi_ai), um.patch.object(Q, "add_to_date", lambda d, **k: d):
		that = kho.get_doc
		with um.patch.object(Q.frappe, "get_doc", lambda x, *a: lay(x) if isinstance(x, dict) else that(x)), um.patch.object(kho, "set_value", lambda *a, **k: None):
			Q.quet()
	return hoi, luu, tep, ai


@ca("v1251 quét: chỉ hỏi đúng nhóm đã chọn; ảnh giấy bếp thì lưu, ảnh khác thì không; ảnh đã xem không đọc lại; hỏng ba lần thì báo chưa đọc được")
def _quet():
	kho = _kho_nhom()
	la("chưa chọn nhóm: không hỏi gì", _chay(kho, [_lenh(_dong(1, 4))]), ([], [], [], []))
	with _q(kho):
		Q.luu_nhom(json.dumps([x["k"] for x in Q.khung()["ds"] if x["ten"] == "Nhóm Bếp Giả"]))
	hoi, luu, tep, ai = _chay(kho, [_lenh(_dong(1, 4))])
	la("chỉ nhóm 70, một dòng, một ảnh", (hoi, [x["trang_thai"] for x in luu], len(tep), ai), (["70"], [Q.XONG], 1, [1]))
	dung("dòng lưu không có tên nhóm, chữ trong nhóm", "Nhóm Bếp" not in json.dumps(luu, ensure_ascii=False, default=str) and "chữ 0" not in json.dumps(luu, ensure_ascii=False, default=str))
	la("lượt sau không đọc lại", _chay(kho, [_lenh(_dong(1, 4))])[1:], ([], [], []))
	kho.tin["pzl_g_%s_70" % TR[4:]].append(_tin("t9", "", 800, attachments=[{"type": "photo", "url": "https://a.test/0.jpg"}]))
	la("cùng ảnh gửi lại dưới tin khác: không tốn lượt đọc", _chay(kho, [_lenh(_dong(1, 4))])[3], [])
	kho.tin["pzl_g_%s_70" % TR[4:]].append(_tin("t10", "", 700, attachments=[{"type": "photo", "url": "https://a.test/meo.jpg"}]))
	la("ảnh không phải giấy bếp: không lưu", _chay(kho, [{"loai": "khac", "anh": 1}])[1:], ([], [], [1]))
	kho.tin["pzl_g_%s_70" % TR[4:]].append(_tin("t11", "", 650, attachments=[{"type": "photo", "url": "https://a.test/hong.jpg"}]))
	la("hỏng", [[x["trang_thai"] for x in _chay(kho, ValueError("rối"))[1]] for _i in range(4)], [[], [], [Q.HONG], []])
	kho.cd["bat"] = 0
	DON.clear()
	la("tắt Tin Zalo thì dừng, nhưng vẫn dọn ảnh quá hạn", (_chay(kho, [])[0], len(DON)), ([], 1))
	kho.cd.update(bat=1, giay_nhom="")
	DON.clear()
	la("bỏ chọn hết nhóm thì dừng, nhưng vẫn dọn ảnh quá hạn", (_chay(kho, [])[0], len(DON)), ([], 1))


@ca("v1355 tệp PDF trong nhóm: đọc đủ mọi trang qua nhiều lượt, trang trùng không đọc lại, không phải PDF thì thôi; một khúc hỏng thì báo, các trang sau vẫn đọc")
def _pdf():
	kho = _kho_nhom()
	with _q(kho):
		Q.luu_nhom(json.dumps([x["k"] for x in Q.khung()["ds"] if x["ten"] == "Nhóm Bếp Giả"]))
	nhom = kho.tin["pzl_g_%s_70" % TR[4:]]
	nhom[:] = [_tin("p1", "", 900, attachments=[{"type": "file", "name": "can me.pdf", "url": "https://a.test/17"}])]
	tran, HU = [], {"https://c.test/9": (0, 7), "https://d.test/8": tuple(range(6))}

	def trang(b, tu):
		n = int(b.decode().rsplit("/", 1)[1])
		hu = HU.get(b.decode(), ())
		ds = range(tu, min(n, tu + 6))
		return n, [b"%s-%d" % (b, 11 if i == 12 else i) for i in ds if i not in hu], len([i for i in ds if i in hu])

	def luot(tra=({"loai": "so_lenh", "anh": 1, "dong": []},)):
		with um.patch.object(Q, "_trang_pdf", trang):
			return _chay(kho, tra if isinstance(tra, Exception) else list(tra), lambda u, *a: tran.append(a) or u.encode())
	la("lượt đầu hai khúc, lượt sau khúc cuối, rồi thôi", [luot()[3] for _i in range(3)], [[6, 6], [4], []])
	dung("tệp được tải với trần riêng", tran and all(a == (Q.BYTE_TEP,) for a in tran))
	nhom.append(_tin("p2", "", 800, attachments=[{"type": "file", "name": "gui lai.pdf", "url": "https://a.test/17"}]))
	la("gửi lại đúng tệp đó: không tốn lượt đọc", [luot()[3] for _i in range(2)], [[], []])
	nhom.append(_tin("p3", "", 700, attachments=[{"type": "file", "url": "https://a.test/0"}]))
	la("không phải PDF: không lưu, không đọc, không báo hỏng", [luot()[1:] for _i in range(2)], [([], [], [])] * 2)
	nhom.append(_tin("p5", "", 690, attachments=[{"type": "document", "mime_type": "pdf", "url": "https://a.test/0"}]))
	la("PDF mà tải về rỗng: thử ba lượt rồi báo, không im lặng bỏ qua", [[x["trang_thai"] for x in luot()[1]] for _i in range(4)], [[], [], [Q.HONG], []])
	nhom.append(_tin("p4", "", 650, attachments=[{"type": "file", "name": "x.pdf", "url": "https://b.test/8"}]))
	hong = [[(x["trang_thai"], x["so_anh"]) for x in luot(ValueError("rối"))[1]] for _i in range(3)]
	la("khúc đầu hỏng ba lần: báo sáu trang", hong, [[], [], [(Q.HONG, 6)]])
	la("hai trang sau vẫn đọc", [luot()[3] for _i in range(2)], [[2], []])
	nhom.append(_tin("p6", "", 640, attachments=[{"type": "document", "mime_type": "pdf", "url": "https://c.test/9"}]))
	r = luot()
	la("trang 1 và trang 8 hỏng: bảy trang còn lại đọc ngay trong lượt, mỗi trang hỏng báo một", (r[3], [(x["trang_thai"], x["so_anh"]) for x in r[1] if x["trang_thai"] == Q.HONG]), ([5, 2], [(Q.HONG, 1)] * 2))
	nhom.append(_tin("p7", "", 630, attachments=[{"type": "document", "mime_type": "pdf", "url": "https://d.test/8"}]))
	r = luot()
	la("cả khúc đầu hỏng: vẫn sang khúc sau", (r[3], [x["so_anh"] for x in r[1] if x["trang_thai"] == Q.HONG]), ([2], [6]))
	la("xong thì không đọc lại", luot()[1:], ([], [], []))


@ca("v1355 tệp không phải PDF thì không mở")
def _pdf_khac():
	la("tệp Word", Q._trang_pdf(b"PK\x03\x04 abc", 0), (0, [], 0))


@ca("v1251 ghi: Sales ghi BTP được khi dòng có thật trên tờ của nhóm, sai mã, sai ảnh hay không có tờ thì chặn; ghi xong đánh dấu đúng dòng")
def _ghi_phieu():
	bang = {"LUOT1": Doi(banh=json.dumps(BANH), kq=json.dumps([_me(_dong(1, 19))]), khoa=json.dumps([K1, K2]), luc=NAY)}
	danh = []
	fr = types.SimpleNamespace(get_all=lambda dt_, filters=None, **k: [bang[x] for x in filters["name"][1] if x in bang])
	with um.patch.object(Q, "frappe", fr), um.patch.object(Q, "danh_dau", lambda ds: danh.extend(T.khoa_dong(x) for x in ds)), um.patch.object(Q, "getdate", lambda x=None: x):
		me = {"o": "btp", "ma": A, "so": 19, "khoa": K2, "phieu": ["LUOT1"]}
		for ten, x in (("không có tờ", dict(me, phieu=[])), ("tờ không có", dict(me, phieu=["LUOT9"])), ("sai bánh", dict(me, ma=B)), ("sai ảnh", dict(me, khoa=K1))):
			nay, cua = _kho()
			nem("Sales, " + ten, lambda: _ghi(nay, cua, [x], bep=False))
			la(ten + ": giữ nguyên", _o(cua, A), 10)
		nay, cua = _kho()
		nem("không phải Sales, không phải Bếp", lambda: _ghi(nay, cua, [me], sx=False, bep=False))
		la("Sales ghi", (_ghi(nay, cua, [me, {"o": "sx", "ma": B, "so": 5, "hien": 2, "phieu": ["LUOT1"]}], bep=False)["xong"], _o(cua, A)), (2, 29))
		la("đánh dấu hai dòng", sorted(danh), ["btp|%s|%s" % (A, K2), "sx|%s|" % B])
		danh.clear()
		la("bấm lại: không cộng, vẫn thôi hiện", (_ghi(nay, cua, [me], bep=False)["xong"], _o(cua, A), len(danh)), (0, 29, 1))
	la("mã tờ lạ bị bỏ", T.doc_dong_ghi([dict(me, phieu=["a b", 5, "x" * 50, "L-12345"])])[0]["phieu"], ["L-12345"])
