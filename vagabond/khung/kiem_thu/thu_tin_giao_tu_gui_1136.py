# -*- coding: utf-8 -*-
"""v1136 Tin giao hàng tự gửi theo trạng thái Vận đơn (anh Việt 28/12/2026: "đã bật rồi nhưng mà không tự gửi").

Trước bản này tin kèm link chỉ gửi khi nhân viên giao hàng bấm Bắt đầu giao, còn đơn đi BE không có tin nào. Ca giữ:
phân công xong là khách nhận tin, đúng một lần, không quá sớm, không gửi khi đơn đã huỷ hay bánh chỉ đi ra quầy.
Dữ liệu giả cùng dạng, không đụng site."""

import datetime as dt
from unittest import mock as um

import frappe

from vagabond import theo_doi_giao_thuan as G
from vagabond import tin_tu_dong_thuan as T
from vagabond import trang_don_thuan as TD
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_tin_tu_dong_757 import BAY_GIO, MoiTd, _don, _kho


def _vd(**k):
	d = {"name": "VD-1", "ngay_giao": dt.date(2026, 12, 22), "trang_thai": "Đang giao", "kenh": "Shipper nội bộ", "shipper": "giao@thu.vn",
		"diem_pickup": "", "la_dieu_chuyen": 0}
	d.update(k)
	return d


def _luc(h, p=0):
	return dt.datetime(2026, 12, 22, h, p)


@ca("v1136 lúc nào gửi tin gì: phân công người của tiệm hay chọn BE thì từ một tiếng trước khung giờ; khách tự lấy đúng khung giờ; ngoài các lúc đó thì không")
def _luc_gui():
	f, k = T.tin_giao_can_gui, "9h - 11h"
	la("người của tiệm, chưa ai bấm Bắt đầu giao", f(_vd(), k, _luc(8)), "dang_giao")
	la("sớm hơn một tiếng thì chờ", f(_vd(), k, _luc(7, 59)), "")
	la("quá khung chưa tới một tiếng vẫn gửi", f(_vd(), k, _luc(12)), "dang_giao")
	la("quá khung hơn một tiếng thì thôi", f(_vd(), k, _luc(12, 1)), "")
	for x in ("BE", "Grab", "Lalamove", "Ahamove", "GreenSM"):
		la("xe hãng " + x, f(_vd(kenh=x, shipper=None), k, _luc(9)), "goi_xe")
	la("chưa có người giao", f(_vd(shipper=None), k, _luc(9)), "")
	la("Chờ giao", f(_vd(trang_thai="Chờ giao"), k, _luc(9)), "")
	la("đã giao", f(_vd(trang_thai="Đã giao"), k, _luc(9)), "")
	la("xe chở ra quầy", f(_vd(diem_pickup="Q3"), k, _luc(9)), "")
	la("điều chuyển kho", f(_vd(la_dieu_chuyen=1), k, _luc(9)), "")
	la("ngày khác", f(_vd(ngay_giao=dt.date(2026, 12, 23)), k, _luc(9)), "")
	lay = _vd(trang_thai="Chờ khách lấy", kenh="Khách tự lấy", shipper=None, diem_pickup="Q3")
	la("tự lấy, gắn điểm từ sớm thì chờ tới khung giờ", (f(lay, k, _luc(8, 59)), f(lay, k, _luc(9))), ("", "san_sang"))
	la("không đọc được khung giờ thì từ 7 giờ", (f(_vd(), "", _luc(6, 59)), f(_vd(), None, _luc(7))), ("", "dang_giao"))


@ca("v1345 giờ hẹn trong ghi chú: đọc đúng cách Sales hay gõ, chỉ nhận giờ nằm trong khung, bỏ trọng lượng, ngày, hạn chót, thời lượng")
def _doc_gio_hen():
	def g(chu, khung="14h - 16h", o="ghi_chu"):
		p = T.gio_hen({o: chu}, khung)
		return None if p is None else "%d:%02d" % divmod(p, 60)
	for chu, muon in (("Khách nhận 16h", "16:00"), ("15g30 giao", "15:30"), ("15h30\r", "15:30"), ("hẹn 15:45 nha", "15:45"), ("15 giờ 15", "15:15"),
			("Giờ nhận:16h", "16:00"), ("15h-16h", "15:00"), ("15-16h", "15:00"), ("4g chiều", "16:00"), ("29/12 15h", "15:00"),
			("15h30 nhận, 16h tiệc", "15:30"), ("14h - 16h", "14:00"), ("Giao 16H", "16:00")):
		la(chu, g(chu), muon)
	la("ghi chú in", g("16h", o="ghi_chu_in"), "16:00")
	for chu in ("", None, "250gr", "bánh 15gr", "21h", "18h30", "15/1", "1.5h", "giao trước 16h", "Khách đặt trước · Trễ nhất 15:30", "chậm nhất là 15h30", "trễ nhất lúc 15h", "Giao trước: 15h", "Giao chậm nhất là lúc 16h", "Giao trước khoảng 16h", "muộn nhất vào khoảng 15h30", "không quá 16h", "hạn chót là 15h", "trong vòng khoảng 2h", "16h là trễ nhất", "giao từ 15h trở lại", "dùng trong 2h", "đường 15, hẻm 16", "0900015016", "Lầu 15: bảo vệ"):
		la("không có giờ hẹn: %s" % chu, g(chu), None)
	la("không có khung", g("16h", ""), None)


@ca("v1345 nhân viên tiệm giao, khách hẹn 16h trong khung 14h - 16h: 13h và 14h59 chưa gửi, 15h mới gửi; xe hãng, đơn không ghi giờ và khách tự lấy giữ như cũ")
def _cho_gio_hen():
	f, k = T.tin_giao_can_gui, "14h - 16h"
	v = _vd(ghi_chu="Khách nhận 16h")
	la("nhân viên tiệm", [f(v, k, _luc(*x)) for x in ((13, 0), (14, 59), (15, 0), (17, 0), (17, 1))], ["", "", "dang_giao", "dang_giao", ""])
	la("xe hãng", f(_vd(ghi_chu="Khách nhận 16h", kenh="BE", shipper=None), k, _luc(13)), "goi_xe")
	la("không ghi giờ", f(_vd(ghi_chu="Ít ngọt"), k, _luc(13)), "dang_giao")
	la("giờ ngoài khung", f(_vd(ghi_chu="21h tiệc"), k, _luc(13)), "dang_giao")
	la("tự lấy", f(_vd(ghi_chu="16h", trang_thai="Chờ khách lấy", kenh="Khách tự lấy", shipper=None, diem_pickup="Q3"), k, _luc(14)), "san_sang")


def _kho_giao(tin=None):
	k = _kho(tin or {"goi_xe": {"bat": 1}, "san_sang": {"bat": 1}})
	k.bang["Van Don"] = {}
	return k


def _them(k, so, don=None, p=None, **vd):
	ma = "CHT2612D010%d" % so
	khung = "%dh - %dh" % (BAY_GIO.hour, BAY_GIO.hour + 2)
	_don(k, "DON-%d" % so, "P-%d" % so, ma, dict({"cua_hang": "Q3", "khung_gio": khung}, **(p or {})))
	k.bang["Vagabond Don Hop Thu"]["DON-%d" % so].update(don or {})
	k.bang["Van Don"]["VD-%d" % so] = dict(_vd(name="VD-%d" % so, ngay_giao=BAY_GIO.strftime("%Y-%m-%d"), pancake_id="P-%d" % so,
		ma_don=ma, booking_id="", tag_gio="", tracking_url="", ma_theo_doi=""), **vd)


def dung_cot(goc):
	"""get_all chỉ trả đúng cột được hỏi như SQL thật: nơi gọi quên xin cột thì ca phải đỏ."""
	def lay(dt_, *a, fields=None, **x):
		ds = goc(dt_, *a, fields=fields, **x)
		return [type(v)({o: v.get(o) for o in fields}) for v in ds] if dt_ == "Van Don" and fields else ds
	return lay


def _quet(k):
	from vagabond import tin_tu_dong as td

	k.hang_doi.clear()
	with MoiTd(k):
		goc = frappe.get_doc
		with um.patch.object(frappe, "get_doc", lambda d, n=None, **x: Doi(k.bang[d][n]) if d == "Van Don" else goc(d, n, **x)), \
				um.patch.object(frappe, "get_all", dung_cot(frappe.get_all)):
			so = td.quet_giao()
	return so, [(a[1]["ma"], a[1]["khoa"]) for a in k.hang_doi]


@ca("v1136 lưới mỗi 5 phút: đơn chat đã phân công, đi BE, chờ khách lấy đều được xếp tin; đơn không từ chat, đơn Tạm, đơn huỷ, tin tắt thì không; đã có tin thì không xếp lại")
def _luoi():
	k = _kho_giao()
	_them(k, 1)
	_them(k, 2, kenh="BE", shipper=None)
	_them(k, 3, trang_thai="Chờ khách lấy", kenh="Khách tự lấy", shipper=None, diem_pickup="Q3")
	_them(k, 4, don={"tam": 1})
	_them(k, 5, don={"huy_luc": "2026-12-22 08:00:00"})
	_them(k, 6)
	del k.bang["Vagabond Don Hop Thu"]["DON-6"]
	doi = [("dang_giao", "td:dg:VD-1"), ("goi_xe", "td:gx:VD-2:"), ("san_sang", "td:ss:VD-3")]
	_them(k, 7, ghi_chu="Nhận %dh" % (BAY_GIO.hour + 2))  # hẹn cuối khung: chưa tới lượt
	so, x = _quet(k)
	la("ba tin", (so, sorted(x)), (3, sorted(doi)))
	lk = {a[1]["khoa"]: a[1]["gia_tri"]["[Link theo dõi]"] for a in k.hang_doi}
	dung("tin giao có link trang đơn", "/CHT2612D0101-" in lk["td:dg:VD-1"] and "/CHT2612D0102-" in lk["td:gx:VD-2:"])
	k.bang["Vagabond Tin Nhan"]["T-1"] = {"name": "T-1", "hoi_thoai": "HT-1", "khoa_gui": "td:dg:VD-1"}
	la("VD-1 đã có tin (kể cả dòng Chưa gửi)", sorted(_quet(k)[1]), sorted(doi[1:]))
	k = _kho_giao({"goi_xe": {"bat": 0}, "san_sang": {"bat": 0}, "dang_giao": {"bat": 0}})
	_them(k, 1)
	la("mọi tin tắt", _quet(k), (0, []))
	k = _kho_giao({"goi_xe": {"bat": 1}, "dang_giao": {"bat": 0}})
	_them(k, 1)
	la("riêng tin này tắt", _quet(k), (0, []))


@ca("v1136 câu chữ: tin phân công không nói bánh đã rời tiệm, có khung giờ, thiếu giờ thì bỏ dòng; bánh ra quầy thì nút Gọi xe cũng không báo khách")
def _cau_chu():
	from vagabond import tin_tu_dong as td

	c = T.dien(T.mau("dang_giao")[7], {"[Mã đơn]": "VGB1", "[Giờ nhận]": "9h - 11h", "[Link theo dõi]": "https://thu.vn/a"}, "chị")
	la("tin đủ", c.split("\n"), ["Đơn hàng VGB1 đã được phân công cho nhân viên giao hàng của The Vagabond.", "Khung giờ giao: 9h - 11h",
		"Theo dõi đơn hàng tại:", "https://thu.vn/a"])
	dung("thiếu giờ thì bỏ dòng", "Khung giờ" not in T.dien(T.mau("dang_giao")[7], {"[Mã đơn]": "VGB1", "[Link theo dõi]": "https://thu.vn/a"}))
	k = _kho_giao()
	_them(k, 1, kenh="Ahamove", booking_id="AHA-1", tracking_url="https://ahamove.com/s/thu", diem_pickup="Q3")
	with MoiTd(k):
		la("xe chở ra quầy", td.sau_van_don(Doi(k.bang["Van Don"]["VD-1"]), "goi_xe"), 0)


@ca("v1136 trang của khách khớp với tin: đơn đi BE hiện Đang giao dù không có link tài xế; Ahamove chưa gọi được xe thì chưa; người của tiệm chưa bấm rời tiệm thì chưa")
def _trang():
	la("trang đơn", [TD.dang_giao({"trang_thai": t, "kenh": x}) for t, x in (("Đang giao", "BE"), ("Chờ giao", "BE"), ("Đang giao", "Ahamove"),
		("Đang giao", "Shipper nội bộ"))], [True, False, False, False])
	d = G.dung_trang({"trang_thai": "Đang giao", "kenh": "BE", "ngay_giao": dt.date(2026, 12, 22), "creation": _luc(7)}, [], _luc(9))
	la("trang theo dõi cũ", (d["tieu_de"], d["the"]), ("Tài xế đang giao bánh", {"loai": "hang_xe", "hang": "BE", "link": ""}))


@ca("v1136 đổi ý trong lúc việc nền chờ (Codex #1121): huỷ đơn, chuyển về Tạm, rút phân công, đổi kênh, giao xong, đổi ra quầy thì không gửi; không đổi gì thì gửi đúng một tin")
def _doi_y():
	from vagabond import tin_tu_dong as td

	def chay(don=None, vd=None, **dau):
		k = _kho_giao()
		_them(k, 1, **dau)
		so, _x = _quet(k)
		la("lưới xếp một tin", so, 1)
		k.bang["Vagabond Don Hop Thu"]["DON-1"].update(don or {})
		k.bang["Van Don"]["VD-1"].update(vd or {})
		viec = {o: k.hang_doi[0][1][o] for o in ("ma", "ht", "gia_tri", "khoa", "vd", "don_giao")}
		gui = []
		with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: gui.append(c) or "mid"):
			return td.gui_su_kien(**viec), len(gui)
	be = {"kenh": "BE", "shipper": None}
	lay = {"trang_thai": "Chờ khách lấy", "kenh": "Khách tự lấy", "shipper": None, "diem_pickup": "Q3"}
	for ten, dau in (("người của tiệm", {}), ("xe BE", be), ("khách tự lấy", lay)):
		la(ten + ": giữ nguyên thì gửi", chay(**dau), ("gui", 1))
		la(ten + ": đơn huỷ", chay({"huy_luc": "2026-12-22 08:00:00"}, **dau), ("huy", 0))
		la(ten + ": đơn về Tạm", chay({"tam": 1}, **dau), ("huy", 0))
		la(ten + ": Vận đơn huỷ", chay(vd={"trang_thai": "Huỷ"}, **dau), ("huy", 0))
		la(ten + ": đã giao xong", chay(vd={"trang_thai": "Đã giao"}, **dau), ("huy", 0))
	la("rút phân công", chay(vd={"shipper": None, "trang_thai": "Chờ giao"}), ("huy", 0))
	la("bỏ người giao mà còn Đang giao", chay(vd={"shipper": None}), ("huy", 0))
	la("đổi sang BE", chay(vd={"kenh": "BE"}), ("huy", 0))
	la("đổi ra quầy", chay(vd={"diem_pickup": "Q3"}), ("huy", 0))
	la("gọi xe khác", chay(vd={"booking_id": "AHA-9"}, **be), ("huy", 0))
	la("BE đổi sang người của tiệm, vẫn Đang giao, chưa có mã xe", chay(vd={"kenh": "Shipper nội bộ", "shipper": "giao@thu.vn"}, **be), ("huy", 0))
	la("BE đổi sang Grab: tin không nói sai hãng", chay(vd={"kenh": "Grab"}, **be), ("huy", 0))
	la("khách tự lấy đổi điểm lấy: tin không chỉ sai cửa hàng", chay(vd={"diem_pickup": "Q1"}, **lay), ("huy", 0))
	la("khách tự lấy vừa gỡ điểm lấy vì bánh trễ", chay(vd={"diem_pickup": ""}, **lay), ("huy", 0))
	k = _kho_giao()
	_them(k, 1, **be)
	_quet(k)
	k.bang["Van Don"]["VD-1"]["kenh"] = "Grab"
	la("lượt quét sau xếp lại tin đúng hãng", (_quet(k)[0], k.hang_doi[0][1]["gia_tri"]["[Hãng xe]"]), (1, "Grab"))
