# -*- coding: utf-8 -*-
"""v1085 (anh Việt 27/12/2026) một link cho cả đơn chat: trang đổi theo trạng thái, delivery mở đúng trang đó, link cũ
vẫn chạy, đường dẫn trong tin đứng riêng một dòng; khung chat: link bấm được, tin vừa gửi hiện ngay."""

import datetime
import json
import subprocess
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond import ten_mien, theo_doi_giao_thuan as G, tin_tu_dong as td, tin_tu_dong_thuan as T, trang_don as TD, trang_don_thuan as t

NAY = datetime.datetime(2026, 12, 31, 12, 0)
MA = "101450-k7m2xq9p"


def _don(**k):
	return dict({"tong": 593000, "thanh_toan": "chuyen_khoan", "da_tra": 0, "huy": 0, "tam": 0, "tai_quay": 0, "ngay": "2026-12-31",
		"khung_gio": "11:00-13:00", "ma_don": "101450", "con_ma_qr": 1, "link_the": ""}, **k)


def _vd(**k):
	return Doi(dict({"name": "VD-1", "trang_thai": "Đang giao", "kenh": "Ahamove", "tracking_url": "https://hang.vi-du.test/x", "roi_bep_luc": None,
		"giao_luc": None, "anh_giao": "", "ma_theo_doi": "abcdefghjk", "shipper": "", "diem_pickup": ""}, **k))


def _kieu(r):
	return [b["kieu"] for b in r["buoc"]]


@ca("v1085 trang một link: chờ trả là trang thanh toán; trả xong, gọi xe, giao xong thì tự thành trạng thái đúng bước")
def _chuyen():
	r = t.dung_hanh(_don(), None, NAY)
	la("chờ trả", (r["man"], r["con_tra"], _kieu(r)), ("tra", 1, ["roi", "dang", "cho", "cho"]))
	r = t.dung_hanh(_don(da_tra=1, con_ma_qr=0), None, NAY)
	la("đã trả", (r["man"], r["da_tra"], r["tieu"], _kieu(r)), ("hanh", 1, "Đã thanh toán thành công", ["roi", "roi", "cho", "cho"]))
	la("không có câu xám bên dưới", r["cau"], "")
	dung("trả lúc nhận thì vẫn nói giờ hẹn", "11h - 13h ngày 31/12" in t.dung_hanh(_don(thanh_toan="tien_mat", con_ma_qr=0), None, NAY)["cau"])
	r = t.dung_hanh(_don(da_tra=1, con_ma_qr=0), _vd(), NAY)
	la("gọi xe", (r["the"]["link"], r["the"]["nut"], _kieu(r)), ("https://hang.vi-du.test/x", "Theo dõi tài xế", ["roi", "roi", "dang", "cho"]))
	r = t.dung_hanh(_don(da_tra=1, con_ma_qr=0), _vd(trang_thai="Chờ giao"), NAY)
	la("hãng xe huỷ, vận đơn về Chờ giao: không còn nút tài xế cũ", (r["the"], _kieu(r)[2]), (None, "cho"))
	r = t.dung_hanh(_don(da_tra=1, con_ma_qr=0), _vd(trang_thai="Đã giao", giao_luc=datetime.datetime(2026, 12, 31, 11, 52), anh_giao="/private/files/a.jpg"), NAY)
	la("giao xong", (r["the"]["anh"], r["xong"], _kieu(r)), ("/theo-doi/abcdefghjk/anh", 1, ["roi"] * 4))
	r = t.dung_hanh(_don(da_tra=1, con_ma_qr=0), _vd(trang_thai="Đã giao", giao_luc=datetime.datetime(2026, 12, 30, 11, 52), anh_giao="/private/files/a.jpg"), NAY)
	la("quá 24 giờ: không phát ảnh giao nữa", (r["the"], r["tieu"]), (None, "Đơn hàng đã được giao"))


@ca("v1085 trang một link: đơn huỷ, đơn Tạm không bao giờ mời thanh toán; xe đã chạy mà chưa trả thì xem được tài xế và còn nút trả")
def _khong_moi():
	for ten, k in (("huỷ", {"huy": 1}), ("tạm", {"tam": 1})):
		r = t.dung_hanh(_don(link_the="https://x.vn/tra-the/1", **k), _vd(), NAY)
		la(ten, (r["man"], r["con_tra"], r["the"], r["tra_the"]), ("hanh", 0, None, None))
	# Codex #1069: đơn trả thẻ còn nợ mà bánh đã đi, đã sẵn sàng hay đã giao thì vẫn còn nút trả thẻ, bên cạnh thẻ tài xế hoặc ảnh giao.
	no_the = {"thanh_toan": "the", "con_ma_qr": 0, "link_the": "https://x.vn/tra-the/1"}
	giao_xong = _vd(trang_thai="Đã giao", giao_luc=datetime.datetime(2026, 12, 31, 11, 52), anh_giao="/private/files/a.jpg")
	for ten, k, v, the in (("xe chạy", {}, _vd(), "Tài xế Ahamove"), ("đã giao có ảnh", {}, giao_xong, "Hình ảnh giao hàng"), ("chờ khách lấy", {"tai_quay": 1}, _vd(trang_thai="Chờ khách lấy", kenh="", tracking_url=""), None)):
		r = t.dung_hanh(_don(**dict(no_the, **k)), v, NAY)
		la("nợ thẻ, " + ten, (r["tra_the"]["link"], (r["the"] or {}).get("ten")), ("https://x.vn/tra-the/1", the))
		la("trả rồi, " + ten, t.dung_hanh(_don(da_tra=1, **dict(no_the, **k)), v, NAY)["tra_the"], None)
	r = t.dung_hanh(_don(), _vd(), NAY)
	la("xe chạy, chưa trả", (r["man"], r["con_tra"], r["the"]["nut"], _kieu(r)), ("hanh", 1, "Theo dõi tài xế", ["roi", "cho", "dang", "cho"]))
	r = t.dung_hanh(_don(con_ma_qr=0), None, NAY)
	dung("chưa có mã QR: không nói đã trả", not r["da_tra"] and r["tieu"] == "Đơn hàng đã được tiếp nhận")


@ca("v1085 trang một link: khách tự lấy, trả tiền mặt, trả thẻ, nhân viên của tiệm giao, giao hụt, đơn cũ qua ngày")
def _cac_kieu():
	r = t.dung_hanh(_don(tai_quay=1, da_tra=1), _vd(trang_thai="Chờ khách lấy", kenh="", tracking_url=""), NAY)
	la("tự lấy", (r["tieu"], [b["ten"] for b in r["buoc"]][2:], _kieu(r)), ("Đơn hàng đã sẵn sàng", ["Sẵn sàng", "Đã nhận bánh"], ["roi", "roi", "dang", "cho"]))
	r = t.dung_hanh(_don(thanh_toan="tien_mat", con_ma_qr=0), None, NAY)
	la("tiền mặt", (r["man"], r["buoc"][1]["ten"], "khi nhận hàng" in r["cau"]), ("hanh", "Chuẩn bị", True))
	r = t.dung_hanh(_don(thanh_toan="the", con_ma_qr=0, link_the="https://x.vn/tra-the/1"), None, NAY)
	la("thẻ", (r["tra_the"]["link"], _kieu(r)[1]), ("https://x.vn/tra-the/1", "dang"))
	nha = _vd(kenh="Shipper nội bộ", tracking_url="", roi_bep_luc=datetime.datetime(2026, 12, 31, 11, 20))
	r = t.dung_hanh(_don(da_tra=1), nha, NAY, "Người Giả Tên", True)
	la("người của tiệm, có bản đồ", (r["the"]["ten"], r["the"]["phu"], r["the"]["link"]), ("Người Giả Tên", "Nhân viên giao hàng nội bộ", G.link("abcdefghjk")))
	la("chưa tới lượt thì không có bản đồ", t.dung_hanh(_don(da_tra=1), nha, NAY, "Người Giả Tên", False)["the"]["link"], "")
	la("mới phân công, bánh chưa rời tiệm", t.dung_hanh(_don(da_tra=1), _vd(kenh="Shipper nội bộ", tracking_url=""), NAY)["tieu"], "Đã thanh toán thành công")
	la("giao hụt", t.dung_hanh(_don(da_tra=1), _vd(trang_thai="Không giao được"), NAY)["tieu"], "Đơn hàng chưa giao được")
	r = t.dung_hanh(_don(da_tra=1, ngay="2026-12-30"), None, NAY)
	la("qua ngày, không rõ đã giao chưa: không đoán", (r["tieu"], r["buoc"]), ("Cảm ơn Quý khách", []))
	chu = json.dumps([t.dung_hanh(_don(thanh_toan=a, tai_quay=b, da_tra=c), v, NAY, "A") for a in ("the", "tien_mat") for b in (0, 1) for c in (0, 1)
		for v in (None, _vd(), nha)], ensure_ascii=False).lower()
	dung("không gọi anh/chị, không dùng chữ shipper", "anh/chị" not in chu and "shipper" not in chu)


@ca("v1085 delivery/<mã đơn> mở đúng trang một link; link theo dõi 10 ký tự cũ vẫn ở delivery; đường lạ về trang chủ; /don-hang là đường khách")
def _duong():
	c = lambda d: ten_mien.MIEN_GIAO and G.chuyen_mien_giao(ten_mien.MIEN_GIAO, d)
	la("mã đơn", [c("/" + MA), c("/don-hang/" + MA)], ["https://thevagabondpatisserie.com/don-hang/" + MA] * 2)
	la("mã cũ ở lại", c("/abcdefghjk"), "")
	la("đường lạ", [c(x) for x in ("/", "/app", "/101450", "/101450-k7m2xq9", "/101450-k7m2xq90", "//evil.test/" + MA)], ["https://thevagabondpatisserie.com"] * 6)
	la("tên miền khách cho qua", [ten_mien.dich_chuyen_huong(m, "/don-hang/" + MA) for m in (ten_mien.MIEN_CHINH, ten_mien.MIEN_KHACH)], ["", ""])
	la("tên miền ERP đưa về nhà", ten_mien.dich_chuyen_huong(ten_mien.MIEN_DESK, "/don-hang/" + MA), "/app")


@ca("v1085 đường dẫn trong tin đứng riêng một dòng, bỏ dấu chấm dính sau, cả với chữ Sales đã sửa; tin không có link giữ nguyên")
def _dong_rieng():
	la("cuối câu", T.dien("Trả đơn [Mã đơn] ạ: [Link QR]", {"[Mã đơn]": "1", "[Link QR]": "https://x.vn/a"}), "Trả đơn 1 ạ:\nhttps://x.vn/a")
	la("giữa câu", T.dien("Theo dõi: [Link]. [anh/chị] để ý máy.", {"[Link]": "https://x.vn/a"}, "chị"), "Theo dõi:\nhttps://x.vn/a\nChị để ý máy.")
	la("đã riêng dòng thì thôi", T.dien("Xem:\n[Link]\nCảm ơn", {"[Link]": "https://x.vn/a"}), "Xem:\nhttps://x.vn/a\nCảm ơn")
	la("không link", T.dien("Dạ vâng.\n\nCảm ơn", {}), "Dạ vâng.\n\nCảm ơn")


@ca("v1085 chữ mặc định của 13 tin gửi khách viết trang trọng (anh Việt 27/12): không còn tiệm, dạ, ạ, nha, giúp tiệm; hạn link chỉ hiện khi link có hạn")
def _trang_trong():
	import re

	la("đủ 15 tin (thêm Hỏi trước khi giao, Báo đơn đã huỷ)", len(T.MAU), 15)
	la("chữ suồng sã", [(m[0], x) for m in T.MAU for x in re.findall(r"(?i)\b(?:tiệm|dạ|ạ|nha|nhé|liền|là xong|ngon miệng)\b", m[7])], [])
	for ma, o in (("qr", "[Link QR]"), ("the", "[Link thẻ]")):
		gt = {"[Mã đơn]": "1", "[Số tiền]": "1.000", o: "https://x.vn/a"}
		dung(ma + " có hạn", T.dien(T.mau(ma)[7], dict(gt, **{"[Hạn link]": "24 tiếng"}), "chị").endswith("https://x.vn/a\nThời hạn của link: 24 tiếng"))
		dung(ma + " link đơn web không hạn", T.dien(T.mau(ma)[7], gt, "chị").endswith("https://x.vn/a"))


@ca("v1085 tin Xác nhận đơn: đơn trả lúc nhận hay đã trả đủ vẫn có link của đơn, không mời thanh toán; đơn huỷ thì không link")
def _tin():
	with um.patch.object(td, "cai", lambda c=None: {"tin": {"xac_nhan": {"chu": T.mau("xac_nhan")[7]}}}), um.patch.object(td, "xung_cua", lambda ht: "chị"):
		s = td.soan("xac_nhan", "HT", {"[Mã đơn]": "1", T.O_LINK_TT: "", T.O_LINK_DON: "https://x.vn/don-hang/" + MA})
		dung("có link, không mời trả", s.endswith("Theo dõi đơn hàng:\nhttps://x.vn/don-hang/" + MA) and "thanh toán" not in s)
		s = td.soan("xac_nhan", "HT", {"[Mã đơn]": "1", T.O_LINK_TT: "https://x.vn/don-hang/" + MA})
		la("một link thôi", s.count("https://"), 1)


@ca("v1085 mã của đơn tạo một lần rồi giữ nguyên, dù đơn xin mã QR mới; link delivery cùng mã; đơn web giữ biên nhận riêng")
def _mot_ma():
	luu = {}
	db = Doi(get_value=lambda d, n, o, for_update=False: luu.get(o), set_value=lambda d, n, o, v, **k: luu.update({o: v}))
	with um.patch.object(TD.frappe, "db", db), um.patch("vagabond.ten_mien.link_gui_khach", lambda d: "https://x.vn" + d):
		d = Doi(name="DHT-1", ma_don="101450")
		a = TD.link_don(d)
		la("giữ nguyên", TD.link_don(d), a)
		dung("đúng dạng", t.ma_hop_le(luu["ma_link"]) and a == "https://x.vn/don-hang/" + luu["ma_link"])
		for web, mong in (("", t.link_giao(luu["ma_link"])), ("DW-1", "")):
			with um.patch.object(td, "don_cua_van_don", lambda vd: Doi(name="DHT-1", ma_don="101450", du_lieu=json.dumps({"don_web": web}))), \
					um.patch("vagabond.hop_thu_don._du_lieu", lambda x: json.loads(x["du_lieu"])):
				la("delivery %s" % web, TD.link_giao_cua(Doi()), mong)
		with um.patch.object(td, "don_cua_van_don", lambda vd: None):
			la("đơn không từ chat", TD.link_giao_cua(Doi()), "")


def _xem(yc=None, han=None, huy=False, vua=False, tien="cho", vd=None, **k):
	"""Chạy thật TD.xem với kho giả: trả dữ liệu trang."""
	from vagabond import hop_thu_don as hd, thanh_toan as tt

	d = Doi(name="DHT-1", ma_don="101450", tong=593000, tam=0, phieu_dat="", don_pancake="101450", han_tra=han)
	p = dict({"thanh_toan": "chuyen_khoan", "ngay": "2026-12-31", "khung_gio": "11:00-13:00", "ten": "Khách Giả", "phuong": "Phường Mẫu", "tinh": "TP Mẫu",
		"dia_chi": "12 Đường Giả", "sdt": "0900001085", "mon": [{"ten": "Bánh Giả", "sl": 1}]}, **k)
	with um.patch.object(TD, "tim", lambda ma: d), um.patch.object(hd, "_du_lieu", lambda x: p), um.patch.object(hd, "da_huy", lambda x: huy), \
			um.patch.object(tt, "_tien_vua_ve", lambda y: vua), um.patch.object(TD, "_tien", lambda a, b: tien), um.patch.object(TD, "van_don_cua", lambda x: vd), um.patch.object(TD, "_nguoi_giao", lambda v: ("", False)), \
			um.patch.object(TD.frappe, "get_all", lambda *a, **kw: [Doi(yc)] if yc else [], create=True), um.patch.object(TD, "now_datetime", lambda: NAY), um.patch.object(TD, "get_datetime", lambda x: x), \
			um.patch.object(tt, "thong_tin_tra", lambda y: {"ok": 1, "ma_don": y["ma_don"], "so_tien": 593000, "ten_khach": "", "qr_text": "QR", "ngan_hang": {"stk": "000"}}):
		return TD.xem(MA)


@ca("v1085 dữ liệu trang: chỉ phát số tài khoản khi còn phải trả; đã trả, huỷ thì không; không lộ địa chỉ, số điện thoại")
def _du_lieu():
	yc = {"name": "Y1", "ma_don": "101450", "tinh_trang": "Cho thanh toan", "ten_khach": "Khách Giả"}
	r = _xem(yc)
	la("chờ trả", (r["hanh"]["man"], r["tinh_trang"], "qr_text" in r), ("tra", "Cho thanh toan", True))
	for ten, k in (("sao kê vừa về", {"vua": True}), ("quầy thu", {"tien": "da_tra"}), ("huỷ", {"huy": True})):
		r = _xem(yc, **k)
		la(ten, (r["hanh"]["man"], r["tinh_trang"], "qr_text" in r, "ngan_hang" in r), ("hanh", "Da thanh toan", False, False))
	r = _xem(None, thanh_toan="tien_mat")
	la("trả lúc nhận, chưa từng có mã QR", (r["ok"], r["hanh"]["man"], r["ten_khach"], r["don"]["noi_nhan"], r["don"]["khung_gio"]),
		(1, "hanh", "Khách Giả", "Phường Mẫu, TP Mẫu", "11h - 13h"))
	chu = json.dumps(_xem(yc), ensure_ascii=False, default=str)
	dung("không địa chỉ, số điện thoại", "Đường Giả" not in chu and "0900001085" not in chu)
	la("đơn web đi trang biên nhận", _xem(yc, don_web="DW-1"), None)


@ca("v1085 Sales huỷ đơn trong sổ đơn ERP thì trang khách và tin gửi khách biết ngay, không chờ nhịp đồng bộ ghi dấu huỷ")
def _huy_ngay():
	from vagabond import cua_don, hop_thu_don as hd

	so, hoi = {"VGB2612270001": 1}, []

	def get_value(dt, ma, o, **k):
		hoi.append((dt, bool(k.get("for_update"))))
		return so.get(ma)

	yc = {"name": "Y1", "ma_don": "VGB2612270001", "tinh_trang": "Cho thanh toan", "ten_khach": "Khách Giả"}
	that, d = hd.da_huy, Doi(huy_luc=None, phieu_dat="", ma_don="VGB2612270001")
	with um.patch.object(hd.frappe, "db", Doi(get_value=get_value)), um.patch.object(cua_don, "la_ma", lambda ma: str(ma).startswith("VGB")):
		la("còn hiệu lực", (that(d), _xem(yc, huy=that(d))["hanh"]["man"]), (False, "tra"))
		for tt in (6, 7):
			so["VGB2612270001"] = tt
			r = _xem(yc, huy=that(d))
			la("huỷ, trạng thái %s" % tt, (r["hanh"]["tieu"], r["hanh"]["con_tra"], "qr_text" in r), ("Đơn hàng đã huỷ", 0, False))
		hoi.clear()
		la("đọc có khoá khi nơi gọi đòi khoá", (that(d, khoa=True), hoi), (True, [(cua_don.DT, True)]))
		hoi.clear()
		la("đơn Pancake chỉ theo dấu huỷ", (that(Doi(huy_luc=None, phieu_dat="", ma_don="101450")), that(Doi(huy_luc="x", phieu_dat="", ma_don="101450")), hoi), (False, True, []))
		la("không có trong sổ thì không đoán là huỷ", that(Doi(huy_luc=None, phieu_dat="", ma_don="VGB2612279999")), False)
		# Hai đường tin tự gửi và Gửi xác nhận đọc cột riêng: phải kèm ma_don, thiếu là coi đơn huỷ còn sống.
		cot = []
		with um.patch.object(hd.frappe, "db", Doi(commit=lambda: None, get_value=lambda dt, ma, o, **k: cot.append(o))):
			hd.giu_luot_xac_nhan("DHT-1")
		dung("lượt gửi xác nhận đọc kèm mã đơn", "ma_don" in cot[0])


@ca("v1085 hạn 24 giờ: còn hạn thì đếm ngược, hết hạn thì không phát mã QR, link gửi trước bản này không có hạn; tiền về muộn vẫn báo đã trả; bánh đã đi thì không khoá trả")
def _han():
	gio = datetime.timedelta
	la("số giây", [t.con_giay(x, NAY) for x in (None, NAY + gio(hours=24), NAY, NAY - gio(days=3))], [None, 86400, 0, 0])
	r = t.dung_hanh(_don(con_giay=86400), None, NAY)
	la("còn hạn", (r["man"], r["tieu"], r["con_giay"], r["het_han"]), ("tra", "Đang chờ thanh toán", 86400, 0))
	la("link cũ không hạn", (t.dung_hanh(_don(), None, NAY)["man"], t.dung_hanh(_don(), None, NAY)["con_giay"]), ("tra", None))
	for ten, k in (("QR", {}), ("thẻ", {"thanh_toan": "the", "con_ma_qr": 0, "link_the": "https://x.vn/tra-the/1"})):
		r = t.dung_hanh(_don(con_giay=0, **k), None, NAY)
		la("hết hạn " + ten, (r["man"], r["con_tra"], r["tra_the"], r["het_han"], r["da_tra"]), ("hanh", 0, None, 1, 0))
	r = t.dung_hanh(_don(con_giay=0), _vd(), NAY)
	la("bánh đang đi mà chưa trả", (r["con_tra"], r["het_han"], r["con_giay"]), (1, 0, None))
	la("trả rồi thì hạn không còn nghĩa", t.dung_hanh(_don(con_giay=0, da_tra=1, con_ma_qr=0), None, NAY)["tieu"], "Đã thanh toán thành công")
	yc = {"name": "Y1", "ma_don": "101450", "tinh_trang": "Cho thanh toan", "ten_khach": "Khách Giả"}
	qua, con = NAY - gio(minutes=1), NAY + gio(hours=2)
	la("trang: còn hạn có QR, hết hạn không", [("qr_text" in _xem(yc, han=h), "ngan_hang" in _xem(yc, han=h)) for h in (con, qua)], [(True, True), (False, False)])
	la("tiền về sau hạn", _xem(yc, han=qua, vua=True)["hanh"]["tieu"], "Đã thanh toán thành công")


@ca("v1085 hạn 24 giờ mở lại mỗi lần gửi link để thanh toán; dựng link để xem trạng thái thì không đụng hạn")
def _mo_lai():
	luu = {"ma_link": MA}
	db = Doi(get_value=lambda d, n, o, for_update=False: luu.get(o), set_value=lambda d, n, o, v, **k: luu.update({o: v}))
	with um.patch.object(TD.frappe, "db", db), um.patch("vagabond.ten_mien.link_gui_khach", lambda d: "https://x.vn" + d), \
			um.patch.object(TD, "now_datetime", lambda: NAY), um.patch.object(TD, "add_to_date", lambda x, hours=0: x + datetime.timedelta(hours=hours)):
		d = Doi(name="DHT-1", ma_don="101450")
		TD.link_don(d)
		dung("xem trạng thái", "han_tra" not in luu)
		TD.link_don(d, de_tra=True)
		la("24 giờ", luu["han_tra"], NAY + datetime.timedelta(hours=24))


def _node(tep):
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/" + tep], capture_output=True, text=True, timeout=60)
	try:
		return json.loads(r.stdout or "{}")
	except ValueError:
		return {"loi": (r.stdout + r.stderr)[-600:]}


@ca("v1085 trang một link chạy thật: hiện thanh toán rồi tự thành trạng thái, có nút tài xế, chỉ nhận link https; chưa trả mà xe chạy vẫn bấm trả được")
def _trang():
	la("trang", _node("mot_link_1085.js"), {"tra": True, "tu_doi": True, "tai_xe": True, "link_xau": True, "nut_tra": True, "ma_link": True,
		"dem": True, "dem_xuong": True, "het_han": True, "gui_lai": True, "doi_so_tien": True, "tra_khong_ve_lai": True, "han_moi": True, "no_the_khi_giao": True, "khong_ve_lai": True,
		"mo_ra_chuyen_khoan": True, "sang_the": True, "the_loi": True, "sang_onepay": True, "mo_ra_the": True, "the_atm": True, "chi_the": True, "chi_ck": True, "qua_chu_marketing": True,
		"ban_do_doi": True, "ban_do_trang_doi": True, "het_vi_tri": True})


@ca("v1117 hai dòng chọn cách trả trên link đơn dùng đúng kiểu mục Thanh toán của trang đặt bánh; trang không có ô nhận số thẻ")
def _mot_kieu_tra():
	import re

	def lay(tep):
		return [x for x in open(tep, encoding="utf-8").read().split("\n") if re.match(r"\.(pt-|chon1[^{]*\.pt-dong)", x)]

	goc, trang = lay("vagabond/public/web_vue/banh/banh.css"), open("vagabond/trang/tt.html", encoding="utf-8").read()
	dung("có đọc được", len(goc) > 10)
	la("trùng từng dòng", lay("vagabond/trang/tt.html"), goc)
	dung("không ô nhập", "<input" not in trang)


@ca("v1117 cách trả trên thẻ đơn theo tiền thật đã về; đơn trả khi nhận hay chưa có tiền thì giữ nguyên; ghi dưới khoá")
def _cach_that():
	from vagabond import cua_don

	la("theo kênh", [t.cach_da_tra(o) for o in ({"charged_by_onepay": 200000}, {"bank_payments": {"BT-1": 200000}}, {"transfer_money": 5000}, {"charged_by_onepay": 150000, "bank_payments": {"BT-1": 50000}},
		{"charged_by_onepay": 50000, "bank_payments": {"BT-1": 150000}}, {"cash": 200000}, {}, None)], ["the", "chuyen_khoan", "chuyen_khoan", "the", "chuyen_khoan", None, None, None])
	for chon, o, mong in (("chuyen_khoan", {"charged_by_onepay": 1000}, "the"), ("the", {"bank_payments": {"B": 1000}}, "chuyen_khoan"), ("the", {"charged_by_onepay": 1000}, ""), ("tien_mat", {"charged_by_onepay": 1000}, "")):
		luu, khoa = {"du_lieu": json.dumps({"thanh_toan": chon, "ten": "Khách Giả"})}, []
		db = Doi(get_value=lambda d, n, c, for_update=False: khoa.append(for_update) or luu[c], set_value=lambda d, n, c, v, **k: luu.update({c: v}))
		with um.patch.object(TD.frappe, "db", db), um.patch.object(cua_don, "doc", lambda ma: o), um.patch.object(TD, "don_cua_ma", lambda ma: Doi(name="DHT-1")):
			la("%s trả %s" % (chon, list(o)), TD.doi_cach_tra("VGB2612E0042"), mong)
		p = json.loads(luu["du_lieu"])
		la("ghi lại, giữ ô khác", (p["thanh_toan"], p["ten"], khoa), (mong or chon, "Khách Giả", [True]))


@ca("v1117 trang thanh toán chung: đơn chọn cách nào cũng đủ hai cách; thiếu một cách thì còn cách kia; thẻ tắt thì trang vẫn chạy; đơn trả khi nhận không mời thẻ")
def _hai_cach():
	from vagabond import cua_don, hop_thu_don as hd

	yc = {"name": "Y1", "ma_don": "VGB2612E0042", "tinh_trang": "Cho thanh toan", "ten_khach": "Khách Giả", "so_tien": 593000}
	xep = []

	def tat(d):
		raise TD.frappe.ValidationError("tắt")
	the = lambda d: (593000, "https://x.vn/tra-the/1")
	with um.patch.object(hd, "co_link_the", lambda d: True), um.patch.object(TD.frappe, "clear_messages", lambda: None, create=True), um.patch.object(cua_don, "la_ma", lambda ma: True), \
			um.patch.object(TD.frappe, "db", Doi(get_value=lambda *a, **k: 593000)), um.patch.object(cua_don, "doc", lambda ma: {"con_thu": 593000}), um.patch.object(TD.frappe, "enqueue", lambda *a, **k: xep.append(k["ma"]), create=True):
		for ten, y, link, chon, mong in (("QR", yc, the, "chuyen_khoan", ("tra", 1, True, True, "chuyen_khoan", 593000)), ("thẻ", yc, the, "the", ("tra", 1, True, True, "the", 593000)),
				("thẻ, chưa có QR", None, the, "the", ("tra", 1, False, True, "the", 593000)), ("thẻ tắt", yc, tat, "the", ("tra", 1, True, False, "chuyen_khoan", 593000)),
				("trả khi nhận", None, the, "tien_mat", ("hanh", 0, False, False, "chuyen_khoan", 0))):
			with um.patch.object(hd, "link_the_cua", link):
				r = _xem(y, thanh_toan=chon)
			la(ten, (r["hanh"]["man"], r["hanh"]["con_tra"], "qr_text" in r, bool(r["hanh"]["tra_the"]), r["cach"], r["so_tien"]), mong)
		la("số khớp thì không lập lại mã", xep, [])
		with um.patch.object(hd, "link_the_cua", the), um.patch.object(cua_don, "doc", lambda ma: {"con_thu": 393000}):
			_xem(yc)
		la("đã trả một phần: lập mã QR theo số mới", xep, ["101450"])


@ca("v1085 khung chat: link bấm được và không mở Lưu làm câu mẫu, chữ lạ không thành mã; gửi QR, gửi xác nhận, xác nhận đơn xong thì tin hiện ngay")
def _chat():
	la("chat", _node("chat_link_1085.js"), {"link": True, "an_toan": True, "dau_cau": True, "bam_link": True, "bam_tin": True, "qr": True, "xac_nhan": True, "chot": True,
		"hoi_thoai_khac": True, "loi_khong_tai": True})


@ca("v1120 khách trả đơn cả bằng thẻ lẫn chuyển khoản: kế toán nhận đúng số cần hoàn; trả đủ, không có thẻ, đơn đã huỷ thì không báo; đủ tiền thì xếp việc ghi lại cách trả")
def _bao_hoan():
	from vagabond import cua_don, tin_tu_dong

	bao, xep = [], []
	o = {"prepaid": 350000, "total_price_after_sub_discount": 200000, "charged_by_onepay": 150000, "transfer_money": 0, "bank_payments": {}, "status": 1}
	with um.patch.dict("sys.modules", {"vagabond.kenh_zalo": Doi(bao=lambda *a, **k: bao.append((a[2], k["khoa"], k["ma_tin"])))}), um.patch.object(cua_don.t, "tu_ngan_hang", lambda o: 200000):
		cua_don._bao_tra_hai_lan("VGB2612GIA1", o)
		la("một tin, đủ số tiền hoàn", (len(bao), "150.000" in bao[0][0] if bao else "", bao[0][1:] if bao else ""), (1, True, ("tra_hai_lan:VGB2612GIA1:200000", "kt_the_onepay")))
		bao.clear()
		for k in ({"prepaid": 200000}, {"charged_by_onepay": 0}, {"status": cua_don.t.DA_HUY[0]}):
			cua_don._bao_tra_hai_lan("VGB2612GIA1", dict(o, **k))
		la("không báo nhầm", bao, [])
	with um.patch.object(cua_don.frappe, "get_all", lambda *a, **k: [], create=True), um.patch.object(cua_don.frappe, "enqueue", lambda m, **k: xep.append((m, k.get("ma_don") or k.get("ma"), k["enqueue_after_commit"])), create=True), \
			um.patch.object(tin_tu_dong, "nhan_tien_ma", lambda ma: None):
		cua_don.xong_tien("VGB2612GIA1")
	la("ghi lại cách trả sau khi tiền đã lưu", [x for x in xep if "doi_cach_tra" in x[0]], [("vagabond.trang_don.doi_cach_tra", "VGB2612GIA1", True)])
