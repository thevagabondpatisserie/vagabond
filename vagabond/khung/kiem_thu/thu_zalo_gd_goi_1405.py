# -*- coding: utf-8 -*-
"""v1406 (anh Việt 02/01/2027, thẻ "Làm luôn, có tin là gọi em"): có tin nhân viên máy chưa trả lời được thì gọi người soạn ngay.
Ca khẳng định việc KHÔNG được xảy ra: lộ nội dung tin hay mã, gọi hai lần cho một tin, gọi dồn khi hỏng, gọi ngoài giờ, lỗi gọi làm hỏng lượt quét.
Địa chỉ, mã, tên, tin đều bịa."""

import contextlib
import datetime as dt
import json
import time
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_zalo_gd_1192 import CHU, KHAC, NAY, TR, _cuoc, _thu, _tin
from vagabond.khung.kiem_thu.thu_zalo_gd_hen_1222 import DU, HOI, MAY, KhoHen, _chon, _g, _vgb
from vagabond import zalo_gd as Z, zalo_gd_goi as G, zalo_gd_hen as H, zalo_gd_thuan as T

DC = "https://api.anthropic.com/v1/claude_code/routines/trig_GiaGia123/fire"
MA = "ma-ket-noi-gia-0123456789"


class Mang(Exception):
	pass


class ChoNoi(Mang):
	pass


class Cua:
	"""Cửa mạng giả: nhớ từng lời gọi và trạng thái đã lưu lúc gọi."""

	def __init__(self, kho, *tra):
		self.kho, self.tra, self.goi = kho, list(tra), []
		self.exceptions = types.SimpleNamespace(ConnectTimeout=ChoNoi)

	def post(self, dia_chi, **k):
		self.goi.append((dia_chi, k))
		self.da_luu = self.kho.viec[-1:] == ["commit"] and bool(self.kho.cd.get("goi_tt"))
		x = self.tra.pop(0) if self.tra else 200
		x = x() if callable(x) and not isinstance(x, type) else x
		if isinstance(x, type):
			raise x("loi co kem " + MA)
		ma, dau = x if isinstance(x, tuple) else (x, {})
		return types.SimpleNamespace(status_code=ma, headers=dau)


@contextlib.contextmanager
def _gia(kho, cua, phut=0, nguoi=CHU, vai=("Giám đốc",)):
	kho.nay = NAY + dt.timedelta(minutes=phut, hours=getattr(kho, "lui_gio", 0))
	that = time.time() + phut * 60
	with _g(kho, nguoi, vai), um.patch.object(G, "frappe", Z.frappe), um.patch.object(G, "now_datetime", lambda: kho.nay), \
			um.patch.object(G, "time", types.SimpleNamespace(time=lambda: that)), um.patch.dict("sys.modules", {"requests": cua}), \
			um.patch("vagabond.lib.key", lambda c, o: kho.cd.get(o) or "", create=True):  # Frappe thật đọc ô khoá từ bảng, không từ bản đã mở
		yield


def _bat(kho, cua):
	with _gia(kho, cua):
		return Z.luu(goi_dia_chi=DC, goi_ma=MA)


def _quet(kho, cua, phut=0):
	with _gia(kho, cua, phut):
		Z.quet()
	return len(cua.goi)


def _co(tin=None, *tra):
	kho = KhoHen()
	cua = Cua(kho, *tra)
	_bat(kho, cua)
	_vgb(kho, tin or [_tin("a1", "Anh xem giúp em mẻ bánh này")])
	return kho, cua


@ca("v1406 có tin chờ: gọi đúng một lần, lưu dấu TRƯỚC khi gọi; lời gọi không có nội dung, tên, mã trang; phút sau, giờ sau không gọi lại tin cũ")
def _():
	kho, cua = _co()
	la("gọi một", _quet(kho, cua), 1)
	dung("đã lưu dấu trước khi gọi", cua.da_luu)
	dc, k = cua.goi[0]
	la("địa chỉ, thân", (dc, k["json"], k["allow_redirects"], k["timeout"]), (DC, {"text": G.CAU}, False, (5, 10)))
	la("đầu thư", k["headers"]["Authorization"], "Bearer " + MA)
	for chu in ("mẻ bánh", "Đối tác giả", TR, "Người Giả"):
		dung("không lộ %s" % chu, chu not in json.dumps([dc, k], ensure_ascii=False, default=str))
	la("không gọi lại", [_quet(kho, cua, p) for p in (1, 6, 61, 200)], [1] * 4)
	_vgb(kho, [_tin("a1", "Anh xem giúp em mẻ bánh này"), _tin("a2", "Anh ơi", -6 * 60)], doi="2")
	la("tin mới, đang gõ thì đợi; ngừng hai phút thì gọi", [_quet(kho, cua, p) for p in (7, 9)], [1, 2])


@ca("v1406 không gọi: chỉ câu dạ, tin bot, chat riêng chưa chọn, giám đốc đã đáp, chat không đọc, ngoài giờ, đang tắt, chưa có mã")
def _():
	for ten, tin in (("dạ", [_tin("a1", "Dạ anh")]), ("giám đốc đã đáp", [_tin("a1", "Anh ơi"), _tin("a2", "Ok em", 200, ra=1)])):
		kho, cua = _co(tin)
		la(ten, _quet(kho, cua, 11), 0)
	kho, cua = _co()
	kho.ht, kho.tin = [], {}
	_cuoc(kho, [_tin("b1", "Chuyện nhà")], khach="93")
	la("chat riêng chưa chọn", _quet(kho, cua, 11), 0)
	kho, cua = _co()
	with um.patch.object(T, "la_may", lambda t: True):
		la("tin bot", _quet(kho, cua), 0)
	kho, cua = _co()
	la("19 giờ", _quet(kho, cua, 4 * 60), 0)
	la("7 giờ sáng hôm sau thì gọi", _quet(kho, cua, 16 * 60), 1)
	for cap in ({"bat": 0}, {"goi_ma": ""}, {"goi_dia_chi": ""}, {"goi_dia_chi": "https://vi-du.test/fire"}):
		kho, cua = _co()
		kho.cd.update(cap)
		la(str(cap), _quet(kho, cua), 0)
	kho, cua = _co()
	_quet(kho, Cua(kho, 401))
	kho.cd["goi_tt"] = ""
	for d in kho.dong.values():
		d["khong_doc"] = 1
	la("chat không đọc", _quet(kho, cua, 1), 0)


@ca("v1406 máy trả lời được thì không gọi; máy còn đang soạn thì đợi, kẹt quá mười phút thì gọi")
def _():
	kho = KhoHen()
	cua = Cua(kho)
	_bat(kho, cua)
	_cuoc(kho, [_tin("m1", "Đếm bánh ở màn nào vậy anh")])
	_chon(kho, "Người Giả")
	kho.ai = [HOI % "", DU % "Em mở màn Kiểm bánh"]
	la("máy đáp", (_quet(kho, cua), len(kho.gui)), (0, 1))
	nay = 10_000_000
	x = lambda truoc, may=0: [{"k": "K", "ms": [nay - g * 1000 for g in truoc], "may": may}]  # noqa: E731
	la("nhịp gom", [bool(T.den_luot_goi(x(*a), {}, nay)) for a in (([119],), ([120],), ([599, 5],), ([600, 5],), ([300], 1), ([600], 1))], [False, True, False, True, False, True])
	la("không có gì mới thì giữ nguyên dấu", T.den_luot_goi(x([500]), {"K": nay - 500_000, "L": 3}, nay), {"K": nay - 500_000, "L": 3})


@ca("v1406 máy soạn xong câu, đang chờ gửi thì không tính; đúng những chat bản tổng hợp báo")
def _():
	kho, cua = _co()
	_quet(kho, Cua(kho))
	with _gia(kho, cua):
		c = Z._cd()
		la("một nguồn với tổng hợp", len(H.dang_cho(c)), 1)
		k = next(iter(kho.dong))
		kho.dong[k]["kin"] = Z._dong(dict(Z._mo(kho.dong[k]["kin"], CHU), tu=1), CHU)
		la("máy sắp gửi", H.dang_cho(c), [])
	with _gia(kho, cua, 0, MAY, (H.VAI_SOAN,)):
		r = H.tong_hop()
	la("bản tổng hợp cho biết lần gọi, không kèm địa chỉ, mã", (sorted(r["goi"]), MA in str(r), DC in str(r)), (["co", "loi", "luc"], False, False))


@ca("v1406 nhịp: hai lần gọi cách nhau năm phút, một ngày tối đa TRAN_GOI, sang ngày đếm lại")
def _():
	tt = {"luc": 1000, "ngay": "2027-01-02", "so": 3}
	la("cách nhau", [T.duoc_goi(tt, g, "2027-01-02") for g in (1299, 1300)], [False, True])
	la("trần ngày", [T.duoc_goi(dict(tt, so=s), 9999, n) for s, n in ((39, "2027-01-02"), (40, "2027-01-02"), (40, "2027-01-03"))], [True, False, True])
	la("hạn nghỉ", [T.duoc_goi({"nghi": 50}, g, "") for g in (49, 300)], [False, True])
	la("nghỉ bao lâu", [T.nghi_goi(*a) for a in ((401,), (400,), (429, "1800"), (429, "1"), (429, "999999"), (429, "chu"), (503,), (None,))], [21600, 21600, 1800, 300, 21600, 3600, 900, 900])
	kho, cua = _co()
	_quet(kho, cua)
	_vgb(kho, [_tin("c1", "Anh ơi", 130)], khach="95")
	la("chat khác tới trong năm phút thì gộp vào lần sau", [_quet(kho, cua, p) for p in (4, 5)], [1, 2])


@ca("v1406 gọi hỏng: lượt quét vẫn chạy, nghỉ rồi mới thử lại, một dòng nhật ký không có mã; không rõ đã tới chưa thì không gọi lại")
def _():
	for tra, phut, lai in ((401, 361, 2), ((429, {"Retry-After": "1200"}), 21, 2), (503, 16, 2), (ChoNoi, 16, 2), (Mang, 16, 1), (500, 16, 1)):
		kho, cua = _co(None, tra)
		# Giờ đồng hồ là 8 giờ sáng, để nghỉ sáu tiếng vẫn còn trong giờ làm.
		kho.lui_gio = -7
		la("gọi %s" % (tra,), _quet(kho, cua), 1)
		la("không gọi dồn %s" % (tra,), [_quet(kho, cua, p) for p in (1, 6, 14)], [1] * 3)
		la("một dòng nhật ký, không lộ mã", (len(kho.nk), MA in str(kho.nk) + str(kho.cache) + str(kho.cd.get("goi_tt"))[::-1]), (1, False))
		with _gia(kho, cua):
			dung("màn nói rõ lỗi", Z.cho_man()["goi"]["loi"] and MA not in str(Z.cho_man()))
		dung("vẫn đọc tin", kho.cache[Z.KHOA_TT]["ok"] == 1)
		la("thử lại %s" % (tra,), _quet(kho, cua, phut), lai)
		if lai == 2:
			with _gia(kho, cua):
				la("gọi được thì hết báo lỗi", Z.cho_man()["goi"]["loi"], "")


@ca("v1406 khai mã: chỉ chủ số; mã lưu dạng mã hoá, không ra màn; sai dạng thì chặn; đổi địa chỉ phải kèm mã; đổi số Zalo hay Ngừng thì xoá; dán mã mới thì thử lại ngay")
def _():
	kho = KhoHen()
	cua = Cua(kho, 401)
	m = _bat(kho, cua)
	la("màn", (m["goi"], MA in str(m)), ({"co": 1, "dia_chi": DC, "luc": "", "loi": ""}, False))
	dung("lưu bản mã", MA not in str(kho.cd) and kho.cd["goi_ma"])
	with _gia(kho, cua, 0, KHAC):
		la("người khác", _thu(Z.luu, goi_bo=1)[0], "chan")
	cu = dict(kho.cd)
	with _gia(kho, cua):
		for k in ({"goi_dia_chi": "http://api.anthropic.com/v1/claude_code/routines/trig_Gia123/fire", "goi_ma": MA}, {"goi_dia_chi": DC + "?a=1", "goi_ma": MA},
				{"goi_dia_chi": "https://api.anthropic.com.vi-du.test/v1/claude_code/routines/trig_Gia123/fire", "goi_ma": MA}, {"goi_ma": "co dau cach 0123456789"}, {"goi_ma": "ngan"},
				{"goi_dia_chi": DC.replace("GiaGia", "Khac")}):
			la("chặn %s" % k, (_thu(Z.luu, **k)[0], kho.cd["goi_ma"], kho.cd["goi_dia_chi"]), ("loi", cu["goi_ma"], DC))
		Z.luu(TR, "", 1)
		la("lưu phần khác thì giữ", (kho.cd["goi_ma"], kho.cd["goi_dia_chi"]), (cu["goi_ma"], DC))
	_vgb(kho, [_tin("a1", "Anh ơi")])
	la("mã hỏng", (_quet(kho, cua), _quet(kho, cua, 6)), (1, 1))
	with _gia(kho, cua, 6):
		Z.luu(goi_ma=MA + "9")
	la("dán mã mới", (_quet(kho, cua, 7), cua.goi[1][1]["headers"]["Authorization"]), (2, "Bearer " + MA + "9"))
	with _gia(kho, cua):
		la("ngừng", (Z.luu(goi_bo=1)["goi"]["co"], kho.cd["goi_ma"], kho.cd["goi_dia_chi"], kho.cd["goi_tt"]), (0, "", "", ""))
	kho = KhoHen()
	_bat(kho, cua)
	with _gia(kho, cua), um.patch.object(Z, "_khong_trung_chat_khach", lambda t: None):
		Z.luu("pzl_800000000000000077", "ma-khac-gia", 1)
	la("đổi số Zalo thì xoá", (kho.cd["goi_ma"], kho.cd["goi_dia_chi"]), ("", ""))


@ca("v1406 chủ đổi mã hay ngừng trong lúc đang gọi thì kết quả của mã cũ không ghi đè phần vừa khai")
def _():
	kho, cua = _co()

	def ngung():
		kho.cd.update(goi_ma="", goi_dia_chi="", goi_tt="")
		return 401
	cua.tra = [ngung]
	_quet(kho, cua)
	la("vẫn trống", (kho.cd["goi_tt"], kho.cd["goi_dia_chi"]), ("", ""))


@ca("v1406 dán mã mới cùng địa chỉ trong lúc mã cũ đang gọi: lỗi, hạn nghỉ của mã cũ không dính sang; tin đó được gọi lại bằng mã mới")
def _():
	kho, cua = _co()

	def dan():
		Z.luu(goi_ma=MA + "9")
		return 401
	cua.tra = [dan]
	_quet(kho, cua)
	with _gia(kho, cua):
		la("màn không báo mã mới hỏng", (Z.cho_man()["goi"]["co"], Z.cho_man()["goi"]["loi"]), (1, ""))
	la("gọi lại bằng mã mới", ([_quet(kho, cua, p) for p in (1, 5)], cua.goi[-1][1]["headers"]["Authorization"]), ([1, 2], "Bearer " + MA + "9"))
