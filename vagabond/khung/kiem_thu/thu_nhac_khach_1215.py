# -*- coding: utf-8 -*-
"""v1219: nhắn lại khách hỏi dở, máy soạn, Sales bấm gửi (anh Việt chọn 29/12/2026).

Ca chốt các cái bẫy: nhắn nhầm người đã mua hay đã nói thôi, hỏi lại điều khách đã nói, soạn trong đêm hay
sau khi hết giờ nhắn, quá hai tin, hứa còn bánh khi chưa biết số, và máy tự gửi. Tên, mã trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import nhac_khach_thuan as N  # noqa: E402
from vagabond import tin_tu_dong_thuan as T  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _g(ngay, gio, phut=0):
	return datetime.datetime(2026, 12, ngay, gio, phut)


def _tin(khach="Bánh này giá sao em", tiem="Dạ bánh 780.000 đ ạ"):
	return [{"chieu": "Vào", "noi_dung": khach, "luc": _g(10, 9)}, {"chieu": "Ra", "noi_dung": tiem, "luc": _g(10, 9, 30)}]


def _d(**k):
	d = {"kenh": "facebook", "khach_luc": _g(10, 9), "tiem_luc": _g(10, 9, 30), "han": _g(11, 9), "loai": "Hỏi mua", "giai_doan": "Tư vấn",
		"tin": _tin(), "moi": True, "dien": {}, "ten_mon": {"M1": "Bánh Thử 16cm"}, "con": lambda t, n: None}
	d.update(k)
	return d


def _k(bat=1):
	k = N.doc_cai("")
	for x in k["nhom"].values():
		x["bat"] = bat
	return k


def _chon(**k):
	r = N.chon(_d(**k), "2026-12-10")
	return (r["viec"], r.get("nhom"), r.get("lan")) if r["viec"] == "soan" else r["viec"]


MON = {"mon": [{"ma": "M1", "sl": 1}]}


@ca("v1219 chỗ khách dừng: mỗi tình huống ra đúng nhóm, không hỏi lại điều khách đã nói")
def _nhom():
	la("hỏi giá", _chon(), ("soan", "hoi_gia", 1))
	la("đã nói ngày thì không hỏi ngày, chờ tin 2", _chon(dien={"ngay": "2026-12-20"}), ("soan", "hoi_gia", 2))
	la("đã gửi trang bánh thì thôi", _chon(dien={"ngay": "2026-12-20"}, da_gui=1), "thoi")
	la("chưa size", _chon(goi_y_mon=[{"ten": "Panettone", "sl": 1}]), ("soan", "chua_size", 1))
	la("chưa ngày", _chon(dien=MON), ("soan", "chua_ngay", 1))
	la("thiếu địa chỉ: Sales", _chon(dien=dict(MON, ngay="2026-12-20")), "sales")
	la("đủ mà chưa có đơn: Sales", _chon(dien=dict(MON, ngay="2026-12-20", tai_quay=1)), "sales")
	la("phí giao", _chon(tin=_tin(tiem="Dạ phí giao 45.000 đ ạ"), dien=MON), ("soan", "phi_giao", 1))
	la("phí giao chỉ một tin", _chon(tin=_tin(tiem="Dạ phí giao 45.000 đ ạ"), da_gui=1), "thoi")
	la("lấy tại quầy thì không mời ghé lấy", _chon(tin=_tin(tiem="Phí ship 45k ạ"), dien=dict(MON, tai_quay=1)), ("soan", "chua_ngay", 1))
	la("mở phiếu", _chon(form=True, loai=""), ("soan", "mo_phieu", 1))
	la("đơn chưa trả", _chon(don={"ma": "VGB1", "tien": "cho_tra", "ngay": "2026-12-12"}), ("soan", "chua_tra", 1))
	la("tin 2 của đơn chưa trả", _chon(don={"ma": "VGB1", "tien": "cho_tra", "ngay": "2026-12-12"}, da_gui=1), ("soan", "chua_tra", 2))


@ca("v1219 điểm dừng: đã mua, đã trả, khiếu nại, nói thôi, đặt nơi khác, dị ứng, ngày đã qua, đủ hai tin thì không soạn")
def _dung():
	for ten, k in {
		"đã mua": {"da_mua": True}, "đơn đã trả": {"don": {"ma": "V", "tien": "da_tra"}}, "trả lúc nhận": {"don": {"ma": "V", "tien": "khi_nhan"}},
		"đơn giữ tạm": {"don": {"ma": "V", "tien": "tam"}}, "ngày nhận đơn đã qua": {"don": {"ma": "V", "tien": "cho_tra", "ngay": "2026-12-09"}},
		"khiếu nại": {"khieu_nai": True}, "loại khiếu nại": {"loai": "Khiếu nại"}, "đơn xong": {"giai_doan": "Đã nhận"}, "đã hứa": {"hua": 1},
		"từ chối nhận tin": {"tu_choi": "khách không muốn nhận tin"}, "Sales bỏ": {"da_bo": True}, "đủ hai tin": {"da_gui": 2}, "đủ trần tuần": {"lien_he": 2},
		"ngày cần đã qua": {"dien": dict(MON, ngay="2026-12-09")}, "hỏi thông tin": {"loai": "Hỏi thông tin"}, "trợ lý chưa đọc tin cuối": {"moi": False},
	}.items():
		la(ten, _chon(**k), "thoi")
	for cau in ("Chị đặt trên web rồi em", "Anh vừa đặt xong nha", "Chị mua chỗ khác rồi", "Thôi khỏi em nhé", "Chị không lấy nữa", "Đừng nhắn nữa",
			"Để dịp khác nha", "Bé nhà chị dị ứng hạt"):
		la(cau, _chon(tin=_tin(khach=cau)), "thoi")
	la("chưa đặt thì vẫn là khách hỏi dở", _chon(tin=_tin(khach="Chị chưa đặt đâu, giá sao em")), ("soan", "hoi_gia", 1))
	la("khách nhắn sau cùng: tới lượt Sales trả lời", _chon(tin=_tin()[:1]), "thoi")


@ca("v1219 giao Sales: tiệm còn nợ câu trả lời, khách công ty, số lượng lớn, bánh hết thì không soạn cho khách")
def _sales():
	for cau in ("Dạ để em hỏi bếp rồi báo chị nha", "Dạ chị chờ em xíu, em báo lại ngay ạ", "Cho em xin ít phút ạ"):
		la(cau, _chon(tin=_tin(tiem=cau)), "sales")
	la("công ty", _chon(tin=_tin(khach="Bên chị là công ty, cần báo giá")), "sales")
	la("20 bánh", _chon(dien={"mon": [{"ma": "M1", "sl": 20}]}), "sales")
	la("hết bánh", _chon(dien=dict(MON, ngay="2026-12-20"), con=lambda t, n: 0), "sales")
	xl = _tin(khach="Để chị hỏi chồng chị đã nha")
	la("để xem lại, còn bánh", _chon(tin=xl, dien=dict(MON, ngay="2026-12-20"), con=lambda t, n: 5), ("soan", "xem_lai", 1))
	la("để xem lại, chưa rõ số: không hứa còn bánh", _chon(tin=xl, dien=dict(MON, ngay="2026-12-20")), "thoi")


@ca("v1219 giờ soạn: tin 1 sau 3 giờ, tin 2 trước hạn 2 giờ, đêm sang 8 giờ sáng, quá hạn thì thôi")
def _gio():
	k = _k()
	la("2 giờ 59 phút: chờ", N.quyet(_d(), k, _g(10, 12, 29))["viec"], "cho")
	la("đủ 3 giờ", N.quyet(_d(), k, _g(10, 12, 30))["viec"], "soan")
	la("Facebook tin 2 giờ thứ 22 rơi 7 giờ sáng: 8 giờ", N.den_gio("hoi_gia", 2, "facebook", _g(10, 9), _g(10, 13), _g(11, 9)), _g(11, 8))
	la("Zalo OA tin 2 trước giờ 48", N.den_gio("hoi_gia", 2, "zalo", _g(10, 15), _g(10, 18), _g(17, 15)), _g(12, 13))
	la("Zalo cá nhân tin 2 sáng hôm sau", N.den_gio("hoi_gia", 2, "zalo_cn", _g(10, 15), _g(10, 18), _g(30, 15)), _g(11, 8))
	la("đêm dời mà đã hết hạn", N.den_gio("hoi_gia", 1, "facebook", _g(10, 7), _g(10, 20), _g(11, 7)), None)
	la("đúng 21 giờ là đêm", N.vao_gio(_g(31, 21)), datetime.datetime(2027, 1, 1, 8))
	la("lượt quét trong đêm không soạn", N.quyet(_d(tiem_luc=_g(10, 17), khach_luc=_g(10, 16), han=_g(11, 16)), k, _g(10, 23))["viec"], "cho")
	la("hết hạn", N.quyet(_d(), k, _g(11, 9))["viec"], "thoi")
	la("nhóm tắt", N.quyet(_d(), _k(0), _g(10, 13))["viec"], "thoi")


@ca("v1219 chữ mẫu: không gọi khách là mình, không xưng tôi, không gạch dài; điền xong không còn ngoặc vuông hay anh/chị")
def _chu():
	n = 0
	for ma, _t, _k2, _o, chu in N.NHOM_NHAC_KHACH:
		for lan, c in enumerate(chu, 1):
			if not c:
				continue
			n += 1
			dung("chữ hợp lệ " + ma, not N.kiem_chu(ma, lan, c))
			dung("giọng " + c, not re.search(r"\bmình\b|\btôi\b|[\u2013\u2014]", c.lower()))
			for x in ("chị", "anh/chị"):
				d = T.dien(c, N.MAU_THU, x)
				dung("sạch: " + d, "[" not in d and "anh/chị" not in d)
	la("số câu", n, 11)
	la("ô lạ bị chặn", len(N.kiem_chu("hoi_gia", 1, "Dạ [Tên bánh] ạ")), 1)
	la("tách mã", [N.tach_ma(x) for x in ("nl:hoi_gia:2", "nl:phi_giao:2", "nl:la:1", "qr")], [("hoi_gia", 2), (None, 0), (None, 0), (None, 0)])


@ca("v1219 cài đặt: mặc định tắt hết, bật thì ghi mốc và bật lại dời mốc, lưu lại không đổi mốc, chữ mặc định không chép")
def _cai():
	k = N.doc_cai(None)
	la("mặc định tắt", (k["bat"], sum(x["bat"] for x in k["nhom"].values())), (0, 0))
	s, loi = N.kiem_luu(k, {"bat": 1, "nhom": {"hoi_gia": {"bat": 1, "chu": {"1": "Dạ [anh/chị] cần bánh ngày nào ạ?"}}}}, _g(10, 9))
	la("không lỗi", loi, [])
	k = N.doc_cai(s)
	la("đã lưu", (k["bat"], k["tu"], k["nhom"]["hoi_gia"]["bat"], k["nhom"]["chua_size"]["bat"]), (1, "2026-12-10 09:00:00", 1, 0))
	la("chỉ lưu chữ khác mặc định", json.loads(s)["nhom"]["hoi_gia"]["chu"], {"1": "Dạ [anh/chị] cần bánh ngày nào ạ?"})
	la("lưu lại giữ mốc", N.doc_cai(N.kiem_luu(k, {"bat": 1}, _g(12, 9))[0])["tu"], "2026-12-10 09:00:00")
	tat = N.doc_cai(N.kiem_luu(k, {"bat": 0}, _g(12, 9))[0])
	la("bật lại dời mốc", N.doc_cai(N.kiem_luu(tat, {"bat": 1}, _g(13, 9))[0])["tu"], "2026-12-13 09:00:00")
	la("chữ trống", len(N.kiem_luu(k, {"nhom": {"hoi_gia": {"chu": {"1": " "}}}}, _g(12, 9))[1]), 1)
	la("ô hỏng về tắt", N.doc_cai("{hong")["bat"], 0)


@ca("v1219 số còn nhận: chỉ tin khi khớp chắc một dòng, không thì coi như chưa rõ")
def _so():
	ds = [{"ten": "Bánh Thử", "co": "16cm", "so": 3}, {"ten": "Bánh Thử", "co": "20cm", "so": 0}, {"ten": "Bánh Mẫu", "co": "", "so": 4, "chua_ro": True}]
	la("đúng size", (N.so_con(ds, "Bánh Thử 16cm"), N.so_con(ds, "Bánh Thử 20cm")), (3, 0))
	la("không rõ size, chưa rõ số, món lạ, ngày không mở", [N.so_con(ds, "Bánh Thử"), N.so_con(ds, "Bánh Mẫu"), N.so_con(ds, "Khác"), N.so_con(None, "Bánh Thử")], [None] * 4)


@ca("v1219 Codex #1234: đơn chưa trả mà khách nói mua chỗ khác thì thôi, tiệm còn nợ câu trả lời thì giao Sales; nói đã đặt chính đơn đó thì vẫn nhắc")
def _don_va_loi_khach():
	don = {"ma": "VGB1", "tien": "cho_tra", "ngay": "2026-12-12"}
	for cau in ("Chị mua chỗ khác rồi em", "Anh đặt bên khác rồi", "Chị mua tiệm khác nha"):
		la(cau, _chon(don=don, tin=_tin(khach=cau)), "thoi")
	la("khách nói đã đặt đơn này", _chon(don=don, tin=_tin(khach="Chị vừa đặt rồi đó")), ("soan", "chua_tra", 1))
	la("tiệm hẹn báo lại", _chon(don=don, tin=_tin(tiem="Dạ để em hỏi bếp rồi báo chị nha")), "sales")
	la("đã trả thì không giao Sales", _chon(don=dict(don, tien="da_tra"), tin=_tin(tiem="Dạ để em hỏi bếp rồi báo chị nha")), "thoi")


@ca("v1219 Codex #1234: ô link viết thường hay hoa đều lấy link; không có link thì không soạn")
def _o_link():
	import types
	import unittest.mock as um

	import frappe

	from vagabond import hop_thu_don, nhac_khach, tin_tu_dong

	for o, link, mong in (("[link thanh toán]", "https://vd.thu/d", "Dạ link đơn VGB1:\nhttps://vd.thu/d"),
			("[LINK THANH TOÁN]", "https://vd.thu/d", "Dạ link đơn VGB1:\nhttps://vd.thu/d"), ("[Link thanh toán]", "", "")):
		k = _k()
		k["nhom"]["chua_tra"]["chu"][1] = "Dạ link đơn [Mã đơn]: " + o
		with um.patch.object(frappe, "get_doc", lambda *a: types.SimpleNamespace(), create=True), um.patch.object(hop_thu_don, "_du_lieu", lambda d: {}), \
				um.patch.object(hop_thu_don, "link_tra", lambda d, p: link), um.patch.object(tin_tu_dong, "xung_cua", lambda ht: "chị"):
			la(o + link, nhac_khach._soan_chu("HT", {"nhom": "chua_tra", "lan": 1, "gia_tri": {N.O_DON: "VGB1"}}, {"ten": "D"}, k), mong)


@ca("v1219 Codex #1234: Sales trả lời trên Pancake hay trong app đều tắt Hứa nhắn lại do hệ thống bật, kể cả khi khách đã nhắn thêm; lời hứa Sales tự đặt thì giữ")
def _hua():
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import t as thuan

	gio = datetime.timedelta(hours=1)

	def dung_kho(hen):
		kho = Kho(CD_BAT)
		_ht_mo(kho, 2)
		# Hệ thống bật lời hứa một giờ trước; sau đó khách nhắn thêm nên mốc khách nhắn đã đổi.
		kho.bang["Vagabond Hoi Thoai"]["HT-1"].update({"khoa": "facebook:PAGE1:U1", "hua_nhan_lai": 1, "hen_luc": hen,
			"khach_nhan_cuoi": BAY_GIO - gio / 2, "tin_cuoi_luc": BAY_GIO - gio / 2})
		kho.bang["Vagabond Tin Nhan"]["G1"] = {"name": "G1", "hoi_thoai": "HT-1", "chieu": "Nội bộ", "khoa_gui": "nhac_sales:HT-1:20261210090000",
			"luc": BAY_GIO - gio, "ma_tin": "noi:1", "trang_thai": "Đã nhận"}
		return kho

	def pancake(hk, chieu="Ra"):
		dung("ghi được tin", hk.ghi_tin(thuan._tin("facebook", "PAGE1", "U1", "mid-9", chieu,
			int((BAY_GIO - datetime.timedelta(hours=7)).replace(tzinfo=datetime.timezone.utc).timestamp() * 1000), "Dạ còn bánh ạ")))

	def app(hk):
		import unittest.mock as um

		with um.patch.object(hk, "_gui_kenh", lambda h, c: "mid-8"):
			la("gửi được", hk.gui_trong_khoa("HT-1", "Dạ còn bánh ạ", "Sales", "s@x", "k9")["ok"], 1)

	for ten, hen, lam, mong in (("Pancake, máy hứa", BAY_GIO - gio, pancake, 0), ("app, máy hứa", BAY_GIO - gio, app, 0),
			("Pancake, Sales hứa giờ khác", BAY_GIO + gio, pancake, 1), ("Pancake, Sales hứa không giờ", None, pancake, 1),
			("app, Sales hứa giờ khác", BAY_GIO + gio, app, 1), ("khách nhắn, máy hứa", BAY_GIO - gio, lambda hk: pancake(hk, "Vào"), 1)):
		kho = dung_kho(hen)
		with Moi(kho) as hk:
			lam(hk)
		la(ten, kho.bang["Vagabond Hoi Thoai"]["HT-1"]["hua_nhan_lai"], mong)


@ca("v1219 Codex #1234: mua xong rồi hỏi mua thêm trong cùng lượt chat thì vẫn soạn; chưa hỏi thêm, đơn tạm giữ, hay có nhắc dị ứng từ lần trước thì không")
def _mua_them():
	import types
	import unittest.mock as um

	import frappe

	from vagabond import chat_rieng, co_hoi, gop_kenh, kenh_sonneto, nhac_khach

	class D(dict):
		__getattr__ = dict.get

	def tin(*ds):
		return [D(name="T%d" % i, chieu=c, nguon="Khách" if c == "Vào" else "Sales", trang_thai="Đã gửi", noi_dung=x, luc=l) for i, (c, x, l) in enumerate(ds)]

	hoi = [("Vào", "Bánh này giá sao em", _g(10, 8)), ("Ra", "Dạ bánh 780.000 đ ạ", _g(10, 8, 5))]
	xong = hoi + [("Vào", "Chị đặt rồi nha", _g(10, 8, 55)), ("Ra", "Dạ tiệm đã nhận được thanh toán ạ", _g(10, 9, 5))]
	them = [("Vào", "Chị muốn đặt thêm bánh nữa, giá sao em", _g(10, 11, 55)), ("Ra", "Dạ bánh 650.000 đ ạ", _g(10, 12))]
	hoa_don = []

	def xet(ds, tien, luc=_g(10, 9), kenh="facebook"):
		ds = tin(*ds)
		vao = [x for x in ds if x.chieu == "Vào"][-1]
		h = D(name="HT", kenh=kenh, khach="KH", tin_cuoi_chieu="Ra", tin_cuoi_luc=ds[-1].luc, khach_nhan_cuoi=vao.luc,
			han_nhan=vao.luc + datetime.timedelta(hours=24), loai_chat="Hỏi mua", giai_doan="Tư vấn", goi_y=json.dumps({"tin": vao.name, "dien": {}}))
		don = {"ten": "D", "ma": "VGB1", "tien": tien, "ngay": "2026-12-12", "luc": luc} if tien else None
		db = types.SimpleNamespace(exists=lambda *a, **k: None)
		with um.patch.multiple(nhac_khach, _tin=lambda ht: ds, _don=lambda a, b: don, _tu_choi=lambda k: ""), \
				um.patch.multiple(co_hoi, _da_mua=lambda ch, sau: any(x > sau for x in hoa_don), _cho_tien=lambda ch, sau: False,
					_khieu_nai=lambda *a: False, _so_lien_he=lambda *a: 0), \
				um.patch.object(gop_kenh, "nhom", lambda *a: ["HT"]), um.patch.object(chat_rieng, "la_rieng", lambda h: False), \
				um.patch.object(frappe, "db", db, create=True), um.patch.object(frappe, "get_all", lambda *a, **k: [], create=True):
			r, d = nhac_khach.xet(h, _k(), ds[-1].luc + datetime.timedelta(hours=4))
		return r["viec"], r.get("nhom"), bool(d)

	for tien in ("da_tra", "khi_nhan"):
		la("hỏi mua thêm, đơn " + tien, xet(xong + them, tien), ("soan", "hoi_gia", False))
		la("chưa hỏi thêm, đơn " + tien, xet(xong, tien)[0], "thoi")
	la("chat Facebook, Instagram của Sonneto: không soạn câu của The Vagabond",
		[xet(hoi, "", kenh=k)[0] for k in ("facebook",) + kenh_sonneto.KENH], ["soan", "thoi", "thoi"])
	hoa_don.append(_g(10, 9, 1))
	la("hoá đơn của lần trước, đơn ở Pancake", xet(xong + them, ""), ("soan", "hoi_gia", False))
	hoa_don.append(_g(10, 13))
	la("có hoá đơn sau khi hỏi thêm", xet(xong + them, "da_tra")[0], "thoi")
	hoa_don.clear()
	la("tiền đơn mới cũng đã nhận", xet(xong + them + [("Ra", "Dạ tiệm đã nhận được thanh toán ạ", _g(10, 12, 30))], "da_tra")[0], "thoi")
	la("đơn tạm giữ: Sales đang lo", xet(xong + them, "tam")[0], "thoi")
	la("đơn mới chưa trả thì nhắc đơn đó", xet(xong + them, "cho_tra", _g(10, 12))[:2], ("soan", "chua_tra"))
	la("đơn trước chưa trả mà hỏi thêm: vẫn nhắc đơn đó", xet(hoi + them, "cho_tra")[:2], ("soan", "chua_tra"))
	la("biết đã trả từ đơn, chat không có câu báo tiền", xet(hoi + them, "da_tra"), ("soan", "hoi_gia", False))
	la("tiệm xin tiền lần nữa, khách không hỏi mua thêm", xet(xong + [("Ra", "Tiệm gửi link thông tin thanh toán", _g(10, 12)),
		("Vào", "Ok em nha", _g(10, 12, 5)), ("Ra", "Dạ vâng ạ", _g(10, 12, 6))], "da_tra")[0], "thoi")
	la("dị ứng nhắc ở lần trước vẫn chặn", xet([("Vào", "Bé bị dị ứng hạt", _g(10, 7, 50))] + xong + them, "da_tra")[0], "thoi")


@ca("v1219 máy không tự gửi: phần nhắn lại không gọi cửa gửi khách nào")
def _khong_gui():
	s = open(os.path.join(GOC, "nhac_khach.py"), encoding="utf-8").read()
	la("cửa gửi trong tệp", re.findall(r"gui_trong_khoa\(|gui_the\(|_tu_gui\(|_gui_kenh\(|hop_thu\.gui\(|gui_su_kien\(", s), [])


@ca("v1219 màn thật trong node: mục cài đặt, công tắc nhóm khoá khi tắt chung, gói gửi máy chủ")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhac_khach_1215.js"),
		json.dumps(N.cho_man(_k()), ensure_ascii=False)], capture_output=True, text=True, timeout=60)
	la("node chạy được", (r.returncode, r.stderr[-400:]), (0, ""))
	for ten, (duoc, mong) in json.loads(r.stdout).items():
		la(ten, duoc, mong)
