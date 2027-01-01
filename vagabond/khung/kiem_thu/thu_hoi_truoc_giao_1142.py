"""Xác nhận trước khi giao (anh Việt chọn 28/12/2026).

Giữ các điều: trang và tin không có giá; chỉ hỏi đúng đơn, đúng giờ; đơn đổi thì câu
trả lời cũ hết hiệu lực; yêu cầu đổi của khách không bị rơi; hai lượt không nhắn hai
tin; khách trả lời giữa lúc máy đang gửi không bị ghi đè; bánh rời tiệm thì khoá.
Dữ liệu giả, không đụng site.
"""

import datetime as dt
import json
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu import thu_tin_tu_dong_757 as td757  # noqa: F401  (dựng frappe.rate_limiter giả)
from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond import hoi_truoc_giao as G  # noqa: E402
from vagabond import hoi_truoc_giao_thuan as H  # noqa: E402
from vagabond import theo_doi_giao_thuan as TD  # noqa: E402
from vagabond import tin_tu_dong_thuan as T  # noqa: E402

LUC_HOI = dt.datetime(2026, 12, 29, 12, 35)
MAI = dt.date(2026, 12, 29)
MA = "k7m2xq9pab"


class D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__


def _vd(**k):
	return D({"name": "VD-1", "trang_thai": "Chờ giao", "kenh": "Shipper nội bộ", "ma_don": "VGB2612E0042", "ngay_giao": MAI,
		"tag_gio": "14h - 16h", "dia_chi": "12 Đường Mẫu, Phường Thử", "creation": dt.datetime(2026, 12, 27, 9), "sdt": "0900000001", "sdt_dat": "0900000001",
		"khach": "Khách Thử", "ma_theo_doi": MA}, **k)


def _tl(vd, tt, **k):
	return D(vd, xn_tt=tt, xn_dau=H.dau(vd), **k)


@ca("hỏi trước giao: chỉ hỏi trong ngày giao, trước khung giờ của từng đơn 90 phút, sớm nhất 6h45; đơn phân công sẵn vẫn được hỏi trước lượt tin đang giao; tối đa 3 lần, khách vừa đặt chưa hỏi")
def _gio():
	def dau_tien(tag, buoc=1, le=0, **k):
		"""Lượt đầu tiên máy hỏi, quét từ sáng hôm trước tới hết ngày giao, mỗi `buoc` phút."""
		dau, x = dt.datetime(2026, 12, 28), _vd(tag_gio=tag, **k)
		return next((str(dau + dt.timedelta(minutes=p))[5:16] for p in range(le, 48 * 60, buoc) if H.can_hoi(x, dau + dt.timedelta(minutes=p))), None)

	xep = {"trang_thai": "Đang giao", "shipper": "a@x"}
	for tag, luc in (("14h - 16h", "12-29 12:30"), ("20h - 22h", "12-29 18:30"), ("9h - 11h", "12-29 07:30"),
			("8h - 10h", "12-29 06:45"), ("7h - 9h", None)):
		la("khung %r hỏi lúc" % tag, (dau_tien(tag), dau_tien(tag, **xep)), (luc, luc))
		la("lịch 5 phút, trễ 4 phút, khung %r" % tag, bool(dau_tien(tag, 5, 4, **xep)), bool(luc))
	# Tin đang giao chưa đọc được khung có phút lẻ (coi là 8h tới 21h) nên đơn này phân công rồi thì không hỏi.
	la("khung phút lẻ", [dau_tien("9h30 - 11h"), dau_tien("9h30 - 11h", **xep)], ["12-29 08:00", None])
	la("không có khung thì 8h", [dau_tien(x) for x in ("", "Trong ngày")], ["12-29 08:00"] * 2)
	v = _vd()
	for gio, nen in (((8, 0), 0), ((12, 29), 0), ((12, 30), 1), ((13, 15), 1), ((13, 16), 0)):
		la("ngày giao %02d:%02d" % gio, H.can_hoi(v, dt.datetime(2026, 12, 29, *gio)), bool(nen))
	la("không có khung, trưa thì thôi", [H.can_hoi(_vd(tag_gio=""), dt.datetime(2026, 12, 29, g)) for g in (11, 12)], [True, False])
	la("vừa đặt 1 tiếng", H.can_hoi(_vd(creation=LUC_HOI - dt.timedelta(hours=1)), LUC_HOI), False)
	la("đủ 3 lần", H.can_hoi(_vd(xn_so_lan=3), LUC_HOI), False)
	la("đã hỏi rồi", H.can_hoi(_tl(v, H.DA_HOI), LUC_HOI), False)


@ca("hỏi trước giao: không hỏi đơn điều chuyển, khách tự lấy, đơn sỉ, đã huỷ, đã giao, đã rời tiệm, xe hãng đã gọi; đã phân công nhân viên tiệm thì VẪN hỏi")
def _loai():
	for ten, k in (("điều chuyển", {"la_dieu_chuyen": 1}), ("điểm lấy", {"diem_pickup": "Q1"}), ("hẹn tự lấy", {"cach_nhan": "Tự lấy"}),
			("kênh tự lấy", {"kenh": "Khách tự lấy"}), ("sỉ", {"don_si": "SO-1"}), ("huỷ", {"trang_thai": "Huỷ"}), ("đã giao", {"trang_thai": "Đã giao"}),
			("đã rời", {"trang_thai": "Đang giao", "roi_bep_luc": LUC_HOI}), ("Ahamove", {"kenh": "Ahamove", "booking_id": "A1"}),
			("BE đặt ngoài", {"kenh": "BE", "trang_thai": "Đang giao"}), ("thiếu địa chỉ", {"dia_chi": " "})):
		la(ten, H.can_hoi(_vd(**k), LUC_HOI), False)
	la("đã phân công", H.can_hoi(_vd(trang_thai="Đang giao", shipper="a@x"), LUC_HOI), True)


@ca("hỏi trước giao (Codex #1131): không phút nào trong ngày giao vừa hỏi khách vừa tới lượt tin đang giao, kể cả đơn không đọc được khung giờ, khung có phút lẻ, khung chat khác khung Vận đơn")
def _khong_hai_tin():
	from vagabond import tin_giao_web as W

	hai, co_hoi, co_giao = [], 0, 0
	for tag in ("", "Trong ngày", "14h - 16h", "8h - 10h", "9h - 11h", "9h30 - 11h", "14:30 - 16:30", "10h - 12h"):
		for k in ({"trang_thai": "Chờ giao"}, {"trang_thai": "Đang giao", "shipper": "a@x"}, {"trang_thai": "Đang giao"}, {"trang_thai": "Đang giao", "kenh": "BE"}):
			v = _vd(tag_gio=tag, **k)
			for phut in range(0, 24 * 60):
				luc = dt.datetime(2026, 12, 29, phut // 60, phut % 60)
				hoi, giao = H.can_hoi(v, luc), bool(T.tin_giao_can_gui(v, tag, luc)) or W.can_gui(v, luc)
				co_hoi, co_giao = co_hoi + hoi, co_giao + giao
				if hoi and giao:
					hai.append((tag, k, phut))
	la("không trùng phút nào", hai[:3], [])
	dung("cả hai tin vẫn có lúc được gửi", co_hoi and co_giao)
	xep = {"trang_thai": "Đang giao", "shipper": "a@x"}
	luc = dt.datetime(2026, 12, 29, 8, 5)
	la("không khung: chưa phân công thì hỏi, đã phân công thì thôi", [H.can_hoi(_vd(tag_gio="", **k), luc) for k in ({}, xep)], [True, False])
	luc = LUC_HOI
	la("có khung chiều, đã phân công: trước lượt tin đang giao vẫn hỏi", H.can_hoi(_vd(**xep), luc), True)
	for khung, nen in (("13h - 15h", ("thoi", 0)), ("14h - 16h", ("gui", 1)), ("", ("gui", 1))):
		with Moi(_vd(**xep)) as m:
			m.du_lieu = json.dumps({"khung_gio": khung})
			la("khung của đơn chat %r" % khung, (G.gui("VD-1", luc, True, ""), len(m.gui_chat)), nen)


@ca("hỏi trước giao (Codex #1151): đơn quà chỉ có số người nhận thì KHÔNG nhắn Zalo cho người được tặng, vào Cần gọi khách kèm dấu nhắc; số người đặt chỉ lấy từ đơn gốc")
def _don_qua():
	from vagabond import van_don as V

	def tu_don(dat, nhan, ten="", cu=None):
		# CI không có requests nên không nạp được xep_tuyen thật; ô buổi không thuộc ca này.
		xt = types.SimpleNamespace(buoi_tu_khung=lambda g: "Chiều")
		with um.patch.dict(sys.modules, {"vagabond.xep_tuyen": xt}), um.patch.object(V, "_tach_the", lambda o: ("14h - 16h", [])), \
				um.patch.object(V, "_phuong", lambda sa: ""):
			return _vd(**dict(cu or {}, **V._tu_pancake({"bill_full_name": ten, "bill_phone_number": dat,
				"shipping_address": {"full_name": "Người Được Tặng", "phone_number": nhan}})))

	NHAN, DAT = "0900000002", "0900000001"
	for ten, v in (("đơn gốc trống số người đặt", tu_don("", NHAN)), ("đơn gốc không có ô số người đặt", tu_don(None, NHAN)),
			("vận đơn gõ tay, không rõ số của ai", _vd(sdt=NHAN, sdt_dat=None)), ("vận đơn có từ trước, chưa đọc lại đơn gốc", _vd(sdt=NHAN, sdt_nhan=NHAN, sdt_dat=None))):
		with Moi(v, chat=None) as m:
			la(ten, (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo, H.kem_xn(m.vd)["k"]), ("khong_kenh", [], "khong_nhan"))
		with Moi(v, kq="tu_choi") as m:
			G.gui("VD-1", LUC_HOI, True, "M1")
			la(ten + ", chat từ chối", m.gui_zalo, [])
	for ten, v in (("hai người", tu_don(DAT, NHAN, "Khách Thử")), ("một người", tu_don(DAT, DAT, "Khách Thử")), ("không có số người nhận", tu_don(DAT, ""))):
		with Moi(v, chat=None) as m:
			la(ten + ": nhắn đúng người đặt", (G.gui("VD-1", LUC_HOI, True, "M1"), [x[0] for x in m.gui_zalo]), ("gui", ["84900000001"]))
	v = tu_don("", NHAN)
	la("dấu nhắc ở mọi lúc còn phải gọi", [H.kem_xn(x).get("thieu_dat") for x in (v, _tl(v, H.DA_HOI), _tl(v, H.KHONG_NHAN), _tl(v, H.DUNG_GIO))], [1, 1, 1, None])
	la("đủ số người đặt thì không có dấu", [H.kem_xn(x) for x in (tu_don(DAT, NHAN), tu_don(DAT, DAT), tu_don(DAT, ""))], [None] * 3)
	la("gõ tay một số thì không đoán là quà", H.kem_xn(_vd(sdt_dat=None)), None)
	la("gõ tay hai số khác nhau cũng không đoán", H.kem_xn(_vd(sdt_dat=None, sdt_nhan=NHAN)), None)
	la("dặn chuyển link khi không chắc là một người", [H.khac_nguoi_nhan(x) for x in (v, tu_don(DAT, NHAN), tu_don(DAT, "84900000001"), tu_don(DAT, ""))], [True, True, False, False])
	la("không gọi người đặt bằng tên người nhận", [H.gia_tri_zalo(x, MA)["ten_khach"] for x in (tu_don(DAT, NHAN), tu_don(DAT, NHAN, "Khách Thử"))], ["Quý khách", "Khách Thử"])
	la("đơn gốc xoá số người đặt thì xoá theo, phản hồi thiếu ô thì giữ", ["sdt_dat" in V._giu_truong_thieu(o, {"sdt_dat": ""}, False) for o in ({"bill_phone_number": ""}, {})], [True, False])


@ca("hỏi trước giao (anh Việt 31/12/2026): đơn tặng để số người đặt ở ô người nhận, người nhận gõ trong ô địa chỉ thì vận đơn lấy đúng người nhận; tin vẫn chỉ tới người đặt; đơn không rõ thì giữ nguyên")
def _nhan_trong_dia_chi():
	from vagabond import van_don as V

	DAT, NHAN = "0900000001", "0900000002"
	NHOM = "Chị Mẫu Hãng Thử x Vagabond"

	def tu_don(dia_chi, dat=DAT, ten_nhan=NHOM, nhan=DAT):
		xt = types.SimpleNamespace(buoi_tu_khung=lambda g: "Chiều")
		with um.patch.dict(sys.modules, {"vagabond.xep_tuyen": xt}), um.patch.object(V, "_tach_the", lambda o: ("14h - 16h", [])), \
				um.patch.object(V, "_phuong", lambda sa: ""):
			return _vd(**dict(V._tu_pancake({"bill_full_name": NHOM, "bill_phone_number": dat,
				"shipping_address": {"full_name": ten_nhan, "phone_number": nhan, "full_address": dia_chi}}), dia_chi=dia_chi))

	def nhan(*a, **k):
		v = tu_don(*a, **k)
		return v.nguoi_nhan, v.sdt_nhan

	for dc, nen in (("Người nhận: Thử Duyên - 0900000002, Số nhà 9 Đường Mẫu", ("Thử Duyên", NHAN)),
			("9 Đường Mẫu, người nhận Thử Duyên (SĐT: 0900 000 002)", ("Thử Duyên", NHAN)),
			("9 Đường Mẫu, Phường Thử +84 900.000.002", (NHOM, NHAN)),
			("NN: Thử Duyên 0900000002, gọi lại 0900000002", ("Thử Duyên", NHAN)),
			("9 Đường Mẫu, Phường Thử", (NHOM, DAT)), ("", (NHOM, DAT)), (None, (NHOM, DAT)),
			("9 Đường Mẫu, gọi 0900000001", (NHOM, DAT)),
			("9 Đường Mẫu 0900000002 hoặc 0900000003", (NHOM, DAT)),
			("Căn hộ 09000000021234, Đường Mẫu", (NHOM, DAT))):
		la("địa chỉ %r" % dc, nhan(dc), nen)
	la("ô người nhận đã có số riêng thì giữ", nhan("9 Đường Mẫu 0900000003", nhan=NHAN, ten_nhan="Thử Duyên"), ("Thử Duyên", NHAN))
	la("ô số người nhận trống thì lấy", nhan("Người nhận: Thử Duyên 0900000002", nhan=""), ("Thử Duyên", NHAN))
	v = tu_don("9 Đường Mẫu 0900000002", dat="", nhan="")
	la("đơn không ghi số người đặt thì không đoán", (v.sdt, v.sdt_dat, v.sdt_nhan), ("", "", ""))
	v = tu_don("Người nhận: Thử Duyên - 0900000002, 9 Đường Mẫu")
	with Moi(v, chat=None) as m:
		la("chỉ nhắn số người đặt", (G.gui("VD-1", LUC_HOI, True, "M1"), [x[0] for x in m.gui_zalo]), ("gui", ["84900000001"]))
	la("dặn người đặt chuyển link", H.khac_nguoi_nhan(v), True)

	# Codex #1347: Sales đã tự chọn "Người nhận là người đặt" thì vận đơn không đoán lại theo số trong ô địa chỉ.
	hoi = []

	def chon(luu, co_ma=True, **sa):
		o = {"bill_full_name": "Khách Thử", "bill_phone_number": DAT,
			"shipping_address": dict({"full_name": "Khách Thử", "phone_number": DAT, "full_address": "9 Đường Mẫu, bảo vệ 0900000002"}, **sa)}
		if co_ma:
			o["id"] = 101
		with um.patch.object(V.frappe.db, "get_value", lambda dt_, loc, cot: hoi.append(loc) or luu, create=True):
			return V._nguoi_nhan(o)
	CHON, GIU, DOAN = ["nguoi_nhan_la_nguoi_dat"], ("Khách Thử", DAT), ("Khách Thử", NHAN)
	la("Sales tự chọn trên thẻ thì giữ người đặt", chon(json.dumps({"nguoi_nhan_la_nguoi_dat": 1, "sales_chon": CHON})), GIU)
	la("tìm đúng đơn", hoi, [{"don_pancake": "101"}])
	la("dấu trên sổ đơn ERP thì giữ, không tìm thẻ", (chon(None, nhan_chac=1), len(hoi)), (GIU, 1))
	for ten, luu in (("chưa tự chọn", {"nguoi_nhan_la_nguoi_dat": 1, "sales_chon": []}), ("chọn mục khác", {"nguoi_nhan_la_nguoi_dat": 1, "sales_chon": ["tai_quay"]}),
			("chọn người nhận riêng", {"nguoi_nhan_la_nguoi_dat": 0, "sales_chon": CHON})):
		la(ten + ": vẫn lấy người trong địa chỉ", chon(json.dumps(luu)), DOAN)
	la("đơn không lên từ thẻ, thẻ hỏng, đơn chưa có mã", [chon(None), chon("{hỏng"), chon("", co_ma=False)], [DOAN] * 3)
	n = len(hoi)
	la("địa chỉ không có số lạ thì không phải tìm thẻ", (chon(None, full_address="9 Đường Mẫu"), len(hoi)), (GIU, n))


@ca("Tạo đơn (anh Việt chọn 31/12/2026): dán địa chỉ có tên, số khác thì chuyển sang ô người nhận; thẻ Quà tặng tự mở ô người nhận; lựa chọn Sales đã bấm và người nhận đã điền thì giữ (hanh_vi/nguoi_nhan_1292.js)")
def _tao_don_nhan():
	D9 = "9 Đường Mẫu, Phường Thử"
	bo = (("Người nhận: Thử Duyên - 0900000002, " + D9, {}, [0, "Thử Duyên", "0900000002", D9]),
		(D9 + ", người nhận Thử Duyên (SĐT: 0900 000 002)", {}, [0, "Thử Duyên", "0900000002", D9]),
		(D9 + " +84 900.000.002", {}, [0, "", "0900000002", D9 + " +84 900.000.002"]),
		("Người nhận: Thử Duyên - 0900000002, " + D9, {"sdt": ""}, [0, "Thử Duyên", "0900000002", D9]),
		(D9 + " 0900000002", {"sdt": ""}, [1, "", "", D9 + " 0900000002"]),
		(D9 + " 0900000001", {}, [1, "", "", D9 + " 0900000001"]),
		(D9 + " 0900000002 hoặc 0900000003", {}, [1, "", "", D9 + " 0900000002 hoặc 0900000003"]),
		(D9, {}, [1, "", "", D9]),
		(D9 + " 0900000003", {"nguoi_nhan_la_nguoi_dat": 0, "ten_nhan": "Có Sẵn", "sdt_nhan": "0900000002"}, [0, "Có Sẵn", "0900000002", D9 + " 0900000003"]),
		(D9 + " 0900000002", {"sales_chon": ["nguoi_nhan_la_nguoi_dat"]}, [1, "", "", D9 + " 0900000002"]),
		(D9 + " 0900000002", {"tai_quay": 1}, [1, "", "", D9 + " 0900000002"]))
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nguoi_nhan_1292.js")
	r = subprocess.run(["node", tep, json.dumps([x[:2] for x in bo])], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("chạy được", r.stderr[-400:], "")
	for (dc, co, nen), ra in zip(bo, kq["dc"]):
		la("%r, sẵn có %r" % (dc, co), ra, nen)
	la("thẻ Quà tặng: gắn, gắn rồi bỏ, bỏ khi đã điền, Sales đã chọn, nhận tại quầy", kq["qua"], [0, 1, 0, 1, 1])
	la("Điền từ chat cũng tách; trợ lý đọc được người nhận thì theo trợ lý", kq["ai"], [["dia_chi", "ten_nhan", "sdt_nhan"],
		[0, "Thử Duyên", "0900000002", "9 Đường Mẫu"], [0, "Anh Nhận", "0900000003", "9 Đường Mẫu 0900000003"]])


@ca("tên khách trong tin (anh Việt 31/12/2026): tên nhóm chat có Vagabond không dùng để gọi khách, ở mọi tin Zalo; tên người thì giữ")
def _ten_nhom():
	from vagabond import tin_giao_web as W
	from vagabond import zalo_kich_ban as Z

	for ten, nhom in (("Chị Mẫu Hãng Thử x Vagabond", 1), ("VGB - Công ty Thử", 1), ("the vagabond hỗ trợ", 1), ("Chị Mẫu", 0), ("Công ty Thử", 0), ("Avgbert", 0)):
		la(ten, [H.gia_tri_zalo(_vd(khach=ten), MA)["ten_khach"], W._o_mau(ten, "1", _vd(), MA)["ten_khach"], Z.ten_goi(ten)],
			["Quý khách", "thân mến", "Quý khách"] if nhom else [ten] * 3)


@ca("hỏi trước giao (Codex #1151): đơn khách tự điền mà Sales chưa xác nhận thì chưa hỏi, kể cả khi đơn chưa ghi được vào khung chat; xác nhận rồi thì hỏi")
def _cho_sales():
	from vagabond.thanh_toan_web_thuan import CHO_XN, DA_XN

	for ten, chat in (("chưa vào khung chat", None), ("đã vào khung chat", "HT-1")):
		for o, nen in ((CHO_XN, "huy"), (DA_XN, "gui"), ("", "gui"), (None, "gui")):
			with Moi(_vd(pancake_id="900001"), chat=chat) as m:
				m.web = {"900001": o}
				la("%s, ô %r" % (ten, o), (G.gui("VD-1", LUC_HOI, True, "M1"), len(m.gui_zalo) + len(m.gui_chat)), (nen, 0 if nen == "huy" else 1))


@ca("hỏi trước giao, WhatsApp (anh Việt 28/12/2026): Zalo từ chối riêng số đó thì gửi WhatsApp đúng số người đặt, không giá; Zalo chưa rõ thì KHÔNG gửi; cả tài khoản Zalo hỏng thì thử lại 10 phút rồi mới gửi (anh Việt 31/12/2026)")
def _whatsapp():
	from vagabond import kenh_khach as kk

	goi = []

	muon = LUC_HOI + dt.timedelta(minutes=8)

	def dang_cho(luc=LUC_HOI, **k):
		"""Đơn mà lượt lúc `luc` đã thử Zalo hỏng."""
		v = _vd(xn_loi="Zalo hỏng", xn_hoi_luc=luc, **k)
		v.xn_dau = H.dau(v)
		return v

	def chay(zalo_ma, wa=(True, ""), v=None, luc=LUC_HOI, khai=True, **k):
		goi.clear()
		with Moi(v or _vd(), chat=None, zalo=zalo_ma, **k) as m, \
				um.patch.object(kk, "gui_du_phong", lambda c, so, loai, gt: goi.append((so, loai, gt)) or wa), \
				um.patch.object(kk, "wa_khai", lambda c: khai):
			kq = G.gui("VD-1", luc, True, "M1")
			return kq, len(goi), m.vd.xn_tt, G.gui("VD-1", luc, True, "M1") if kq != "cho" else "", len(goi), m.vd.xn_loi or "", m.vd.xn_kenh or ""

	for ma in (-108, -114, -118, -119, -139, -141):
		r = chay(ma)
		la("Zalo mã %s: gửi WhatsApp một lần" % ma, (r[:5], r[6]), (("gui", 1, H.DA_HOI, "thoi", 1), "WhatsApp"))
	la("đúng số người đặt, đúng mẫu", goi[0][:2], ("84900000001", "hoi_giao"))
	r = chay(-118, wa=(False, "Mẫu chưa duyệt"))
	la("WhatsApp cũng hỏng: Chưa nhắn được, ghi đủ lý do", (r[:5], "Mẫu chưa duyệt" in r[5]), (("loi", 1, H.KHONG_NHAN, "thoi", 1), True))
	for luc in (LUC_HOI, muon):
		la("Zalo chưa rõ đã gửi chưa: không gửi thêm", chay(-1, luc=luc)[:3], ("loi", 0, H.KHONG_NHAN))
	for ma in (-115, -131, -144, -1122):
		la("Zalo hỏng cả lượt mã %s: lượt đầu chờ Zalo" % ma, chay(ma)[:2], ("cho", 0))
		r = chay(ma, luc=muon, v=dang_cho())
		la("mã %s sau 10 phút: WhatsApp một lần" % ma, (r[:5], r[6]), (("gui", 1, H.DA_HOI, "thoi", 1), "WhatsApp"))
		la("mã %s, WhatsApp chưa khai: vẫn chờ Zalo" % ma, chay(ma, luc=muon, v=dang_cho(), khai=False)[:2], ("cho", 0))
	la("chưa đọc được mẫu Zalo, sau 10 phút", chay(0, luc=muon, v=dang_cho(), mau_ok=0)[:2], ("gui", 1))
	la("số bị Zalo từ chối mà WhatsApp chưa khai: gọi khách, không thử lại mãi", chay(-118, wa=(False, "WhatsApp chưa khai"), khai=False)[:3], ("loi", 1, H.KHONG_NHAN))
	# Codex #1319: đơn chỉ đủ điều kiện hỏi muộn (đặt lúc 9h45) thì lượt đầu vẫn phải chờ Zalo, đủ 8 phút tính từ lượt đó.
	la("lượt đầu muộn", chay(-115, luc=muon + dt.timedelta(minutes=5))[:2], ("cho", 0))
	kq = []
	with Moi(_vd(), chat=None, zalo=-115), um.patch.object(kk, "gui_du_phong", lambda *a: (True, "")), um.patch.object(kk, "wa_khai", lambda c: True):
		for p in (10, 14, 18, 22):
			kq.append(G.gui("VD-1", LUC_HOI + dt.timedelta(minutes=p), True, "M1"))
	la("lịch bốn phút một lượt: lượt thứ ba sang WhatsApp, một lần", kq, ["cho", "cho", "gui", "thoi"])
	v = dang_cho()
	v.tag_gio = "14h - 17h"
	la("đơn đổi giờ thì chờ Zalo lại từ đầu", chay(-115, luc=muon, v=v)[:2], ("cho", 0))
	v = dang_cho()
	v.xn_loi = H.KHONG_KENH
	la("trước đó không có kênh thì chưa tính là đã chờ Zalo", chay(-115, luc=muon, v=v)[:2], ("cho", 0))
	som = dt.datetime(2026, 12, 29, 6, 49)
	v = dang_cho(som, tag_gio="8h - 10h", trang_thai="Đang giao", shipper="a@x")
	la("khung 8h đã phân công: kịp sang WhatsApp trước lượt tin đang giao", chay(-115, luc=som + dt.timedelta(minutes=8), v=v)[:2], ("gui", 1))
	r = chay(0)
	la("Zalo gửi được thì thôi", (r[:2], r[6]), (("gui", 0), "Zalo"))
	la("app không nhận tên kênh", H.kem_xn(_vd(xn_tt=H.DUNG_GIO, xn_dau=H.dau(_vd()), xn_kenh="Zalo")), {"k": "dung_gio", "thieu_sdt": 0})
	la("đơn chỉ có số người nhận", chay(-118, v=_vd(sdt="0900000002", sdt_nhan="0900000002", sdt_dat=""))[:2], ("khong_kenh", 0))

	ten, comp = kk.tham_so_wa("hoi_giao", H.gia_tri_zalo(_vd(tien_thu_ho=780000), MA))
	la("mẫu, thân", (ten, [p["text"] for p in comp[0]["parameters"]]), ("vgb_hoi_giao", ["Khách Thử", "VGB2612E0042", "29/12/2026", "14h - 16h"]))
	la("nút mở trang theo dõi", comp[1]["parameters"][0]["text"], MA)
	la("thiếu mã trang thì không gửi", kk.tham_so_wa("hoi_giao", H.gia_tri_zalo(_vd(), ""))[0], "")


@ca("hỏi trước giao: đọc khung giờ nhiều cách ghi; dấu không đổi vì viết hoa, dấu câu, nhưng đổi khi khác giờ, ngày, địa chỉ")
def _dau():
	la("khung", [H.khung({"tag_gio": x}) for x in ("14h - 16h", "14:00-16:30", "9h30-11h", "15h", "", "16h - 14h")],
		[(840, 960), (840, 990), (570, 660), None, None, None])
	a = H.dau(_vd())
	la("cùng một nơi", [H.dau(_vd(dia_chi="12 đường mẫu,  phường thử")), H.dau(_vd(tag_gio="14:00-16:00"))], [a, a])
	la("khác thì đổi dấu", [H.dau(_vd(**k)) != a for k in ({"tag_gio": "15h - 17h"}, {"ngay_giao": dt.date(2026, 12, 30)}, {"dia_chi": "13 Đường Mẫu"})], [True] * 3)


@ca("hỏi trước giao: đơn đổi giờ thì câu trả lời cũ hết hiệu lực và máy hỏi lại; RIÊNG khách xin đổi thì giữ tới khi Sales bấm Đã báo lại khách")
def _hieu_luc():
	v = _tl(_vd(), H.DUNG_GIO)
	la("còn hiệu lực", H.tinh_trang(v), "dung_gio")
	v2 = D(v, tag_gio="14h - 17h")
	la("đổi giờ", (H.tinh_trang(v2), H.can_hoi(v2, LUC_HOI)), ("", True))
	x = D(_tl(_vd(), H.XIN_DOI, xn_noi_dung="Giao sau 17h"), tag_gio="14h - 17h")
	la("xin đổi còn nguyên", (H.tinh_trang(x), H.can_hoi(x, LUC_HOI), H.kem_xn(x)["nd"]), ("xin_doi", False, "Giao sau 17h"))


@ca("hỏi trước giao: trang khách và tin không có giá; ghi chú món không ra trang; tin dùng link theo dõi, không dùng link đơn hàng")
def _khong_gia():
	v = _vd(tien_thu_ho=780000)
	d = TD.dung_trang(v, [{"ten": "Bánh Thử", "so_luong": 1, "ghi_chu": "Chữ trên bánh: Chúc mừng; thu 780.000đ", "gia": 780000}], LUC_HOI)
	d["xn"] = H.khoi_trang(v, LUC_HOI)
	s = json.dumps(d, ensure_ascii=False)
	dung("không lộ tiền", "780" not in s and "Chúc mừng" not in s)
	gt = H.gia_tri_tin(_vd(sdt_nhan="0900000002"), "VGB2612E0042", TD.link(MA))
	chu = T.dien(T.mau("hoi_giao")[7], gt, "chị")
	la("tin cho người đặt", chu, "Đơn hàng VGB2612E0042 của chị dự kiến giao khung giờ 14h - 16h, Thứ 3, 29/12. Vui lòng xác nhận thời gian và địa chỉ nhận bánh tại:\n"
		"https://delivery.thevagabondpatisserie.com/%s\n%s" % (MA, H.CHU_CHUYEN_LINK))
	la("tự nhận thì không dặn", T.dien(T.mau("hoi_giao")[7], H.gia_tri_tin(_vd(sdt_nhan="84900000001"), "A", "L"), "chị").count("\n"), 0)
	la("mẫu Zalo không có ô tiền", sorted(H.gia_tri_zalo(v, MA)), ["khung_gio", "ma_don", "ma_theo_doi", "ngay_giao", "ten_khach"])
	la("tin mặc định tắt", T.mau("hoi_giao")[4], 0)


@ca("hỏi trước giao: khách trả lời từ hôm trước tới khi khung giờ bắt đầu; rời tiệm là khoá; câu xin đổi trống, số sai thì báo khách")
def _tra_loi():
	v = _vd()
	la("mốc", [H.duoc_tra_loi(v, x) for x in (dt.datetime(2026, 12, 27, 23, 59), dt.datetime(2026, 12, 28, 0, 0), dt.datetime(2026, 12, 29, 13, 59),
		dt.datetime(2026, 12, 29, 14, 0))], [False, True, True, False])
	dung("không cắt đôi Trân trọng", "Trân\u00a0trọng" in H.CHU_DA["dung_gio"])
	la("rời tiệm", H.khoi_trang(_vd(roi_bep_luc=LUC_HOI), LUC_HOI), None)
	la("trống", bool(H.kiem_tra_loi("xin_doi", "  ")[1]), True)
	la("việc lạ", H.kiem_tra_loi("xoa")[0], None)
	la("số sai", [bool(H.kiem_tra_loi("nguoi_khac", ten="Nguyễn Mẫu", sdt=s)[1]) for s in ("123", "", "0900 000 009", "+84900000009")], [True, True, False, False])
	la("chuẩn số", H.kiem_tra_loi("nguoi_khac", ten="Nguyễn Mẫu", sdt="+84 900 000 009")[0]["xn_sdt"], "0900000009")
	la("cắt dài", len(H.kiem_tra_loi("xin_doi", "a" * 999)[0]["xn_noi_dung"]), H.TRAN_NOI_DUNG)


@ca("v1342 (anh Việt 01/01/2027): nhãn nói đúng thứ khách xin đổi: giờ giao, địa chỉ, cả hai hay yêu cầu khác; khách gõ gì cũng không giả được đầu dòng")
def _chu_doi():
	ghi = lambda **o: H.kiem_tra_loi("xin_doi", **o)[0]["xn_noi_dung"]  # noqa: E731
	la("giờ", (ghi(gio=" sau 17h "), H.chu_doi(ghi(gio="sau 17h"))), ("Giờ giao mới: sau 17h", "Khách xin đổi giờ giao"))
	la("địa chỉ", H.chu_doi(ghi(dia_chi="1 Đường Giả")), "Khách xin đổi địa chỉ")
	la("cả hai", H.chu_doi(ghi(gio="17h", dia_chi="1 Đường Giả", khac="để lễ tân")), "Khách xin đổi giờ, địa chỉ")
	la("yêu cầu khác", H.chu_doi(ghi(khac="để lễ tân\nĐịa chỉ mới: giả")), "Khách có yêu cầu khác")
	la("trang mở từ trước, một ô chung: không đoán", H.chu_doi(ghi(noi_dung="Giao sau 17h")), "Khách xin đổi giao")
	dung("ba ô trống thì báo khách", H.kiem_tra_loi("xin_doi", gio=" ", dia_chi="", khac=None)[1])
	dung("ba ô đầy không quá trần", len(ghi(gio="a" * 999, dia_chi="b" * 999, khac="c" * 999)) <= H.TRAN_NOI_DUNG)
	gop = H.giu_xin_doi({"xn_tt": H.XIN_DOI, "xn_noi_dung": ghi(gio="17h")}, {"xn_tt": H.NGUOI_KHAC, "xn_ten": "Mẫu", "xn_sdt": "0900000009"})
	la("thêm người nhận hộ vẫn là xin đổi giờ", H.chu_doi(gop["xn_noi_dung"]), "Khách xin đổi giờ giao")


@ca("hỏi trước giao: app nhận một ô xn máy chủ tính; đơn xong không hiện; thiếu số điện thoại thì báo")
def _app():
	la("đã giao", H.kem_xn(_vd(trang_thai="Đã giao", sdt="")), None)
	la("chưa hỏi, đủ số", H.kem_xn(_vd()), None)
	la("thiếu số", H.kem_xn(_vd(sdt="")), {"k": "", "thieu_sdt": 1})
	la("nhận hộ", H.kem_xn(_tl(_vd(), H.NGUOI_KHAC, xn_ten="Mẫu", xn_sdt="0900000009")), {"k": "nguoi_khac", "thieu_sdt": 0, "ten": "Mẫu", "sdt": "0900000009"})
	la("hỏi đủ ba lần mà đơn lại đổi", H.kem_xn(_vd(xn_so_lan=3, xn_tt=H.DUNG_GIO, xn_dau="cu"))["k"], "khong_nhan")
	la("đơn đổi sau khi nhắn lỗi thì chờ máy hỏi lại", H.kem_xn(_vd(xn_loi="x", xn_dau="cu")), None)
	la("gắn danh sách, bỏ ô thô", sorted(k for k in G.gan([_tl(_vd(), H.DA_HOI)])[0] if k.startswith("xn")), ["xn"])


# ---------------------------------------------------------------- đường chạm hệ

class Moi:
	"""Một Vận đơn giả; ghi lại lượt khoá, lượt ghi, lượt gửi."""

	def __init__(self, vd, chat="HT-1", kq="gui", zalo=0, mau_ok=1, giua=None, tin=None, them=()):
		self.ds = {v.name: v for v in (vd,) + tuple(them)}
		self.tin, self.gio, self.token_hong = dict(tin or {}), LUC_HOI, 0
		self.vd, self.chat, self.kq, self.zalo, self.mau_ok, self.giua = vd, chat, kq, zalo, mau_ok, giua
		self.gui_chat, self.gui_zalo, self.viec, self.khoa = [], [], [], 0
		self.cho_luu, self.gui_khi_chua_luu, self.du_lieu = False, 0, "{}"
		self.web = {}  # mã Pancake của đơn web: ô chờ Sales xác nhận

	def __enter__(self):
		from vagabond import hop_thu_don, hop_thu_khach, lib, theo_doi_giao, tin_tu_dong, zalo

		def gv(dtp, ten, cot, as_dict=False, for_update=False, **k):
			if dtp == hop_thu_khach.DT_TIN:
				return self.tin.get(ten["khoa_gui"])
			if dtp == "Vagabond Don Web":
				return self.web.get(ten["pancake_id"])
			if dtp == hop_thu_khach.DT_HT:
				return "zalo_cn"
			if dtp != "Van Don":
				return D(ma_don="VGB2612E0042")
			self.khoa += 1 if for_update else 0
			return D(self.ds[ten])

		def sv(dtp, ten, gt, *a, **k):
			if dtp == hop_thu_khach.DT_TIN:  # nhả khoá gửi
				self.tin = {x: y for x, y in self.tin.items() if y.name != ten}
				return
			self.ds[ten].update(gt)
			self.cho_luu = True

		def luu():
			self.cho_luu = False

		db = types.SimpleNamespace(get_value=gv, set_value=sv, commit=luu, rollback=lambda: None)
		gia = types.SimpleNamespace(db=db, get_all=lambda *a, **k: [D({o: v.get(o) for o in k["fields"]}) for v in self.ds.values()], utils=types.SimpleNamespace(add_days=lambda d, n: d + dt.timedelta(days=n)), log_error=lambda **k: self.viec.append("loi"), get_traceback=lambda: "",
			enqueue=lambda m, **k: self.viec.append((m, k["name"])), throw=td757.frappe.throw)

		def chat(ma, ht, gt, khoa):
			self.gui_chat.append((ma, ht, khoa, self.vd.xn_tt))
			self.gui_khi_chua_luu += 1 if self.cho_luu else 0
			if self.giua:
				self.giua(self.vd)
			# Giống gui_su_kien thật: khoá đã có dòng thì da_co; kênh từ chối và chưa rõ đều trả "loi".
			if khoa in self.tin:
				return "da_co"
			chieu, tt, tra = {"gui": ("Ra", "Đã gửi", "gui"), "chan": ("Nội bộ", "Đã nhận", "chan"), "tu_choi": ("Ra", "Lỗi", "loi"),
				"loi": ("Ra", "Chưa rõ", "loi")}[self.kq]
			self.tin[khoa] = D(name="T%d" % len(self.gui_chat), chieu=chieu, trang_thai=tt, loi="", luc=self.gio)
			return tra

		def gz(c, so, mau, data, vet):
			self.gui_zalo.append((so, data))
			return {"error": self.zalo}

		ts = [{"name": x, "type": "STRING", "maxLength": 60, "require": True} for x in ("ma_don", "khung_gio", "ma_theo_doi")]
		self.dong = ""
		self.p = [um.patch.object(G, "frappe", gia), um.patch.object(G, "_chat_dong", lambda h, c: self.dong), um.patch.object(G, "now_datetime", lambda: self.gio), um.patch.object(G, "get_datetime", lambda x: x),
			um.patch.object(tin_tu_dong, "don_cua_van_don", lambda v: D(name="DN-1", hoi_thoai=self.chat, ma_don="VGB2612E0042", du_lieu=self.du_lieu) if self.chat else None),
			um.patch.object(hop_thu_don, "da_huy", lambda x: False), um.patch.object(tin_tu_dong, "gui_su_kien", chat),
			um.patch.object(zalo, "doc_mau", lambda m: {"ok": self.mau_ok, "tham_so": ts, "loi": "hỏng"}), um.patch.object(zalo, "gui_mau", gz), um.patch.object(zalo, "token", lambda c: 1 / (0 if self.token_hong else 1)),
			um.patch.object(lib, "cfg", lambda: {}), um.patch.object(theo_doi_giao, "_tim", lambda m: D(self.vd) if m == MA else None),
			um.patch.object(theo_doi_giao, "du_lieu", lambda m: {"xn": H.khoi_trang(self.vd, LUC_HOI)})]
		for x in self.p:
			x.start()
		return self

	def __exit__(self, *a):
		for x in reversed(self.p):
			x.stop()


@ca("hỏi trước giao, gửi: ghi Đã hỏi TRƯỚC khi gọi kênh nên lượt thứ hai không gửi; khoá gửi riêng từng lần hỏi")
def _gui_chat():
	with Moi(_vd()) as m:
		la("gửi", G.gui("VD-1", LUC_HOI, True, ""), "gui")
		la("lượt hai", G.gui("VD-1", LUC_HOI, True, ""), "thoi")
		la("ghi kênh khung chat", m.vd.xn_kenh, "Zalo")
		la("một tin, đã ghi trước khi gửi", m.gui_chat, [("hoi_giao", "HT-1", "td:hg:VD-1:1", H.DA_HOI)])
		m.vd.tag_gio = "14h - 17h"
		la("đổi giờ thì hỏi lại", (G.gui("VD-1", LUC_HOI, True, ""), m.gui_chat[-1][2]), ("gui", "td:hg:VD-1:2"))
		dung("đọc dưới khoá", m.khoa >= 3)
		la("lưu xuống sổ rồi mới gọi kênh", m.gui_khi_chua_luu, 0)


@ca("hỏi trước giao, gửi: khung chat không nhận thì sang Zalo; kênh chat báo lỗi không rõ thì KHÔNG nhắn thêm; không kênh nào thì không đổi gì")
def _gui_kenh():
	with Moi(_vd(), kq="chan") as m:
		la("sang Zalo", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo[0][0], m.vd.xn_tt), ("gui", "84900000001", H.DA_HOI))
	with Moi(_vd(), kq="loi") as m:
		la("không rõ thì thôi", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo, m.vd.xn_tt), ("loi", [], H.KHONG_NHAN))
	with Moi(_vd(), kq="chan") as m:
		la("chat chặn, chưa có mẫu", (G.gui("VD-1", LUC_HOI, True, ""), m.vd.xn_tt, H.kem_xn(m.vd)["k"]), ("chan", "", "khong_nhan"))
		la("sau đó có mẫu thì hỏi được", (G.gui("VD-1", LUC_HOI, True, "M1"), H.kem_xn(m.vd)["k"]), ("gui", "da_hoi"))
	with Moi(_vd(), chat=None) as m:
		la("không kênh thì vào Cần gọi khách", (G.gui("VD-1", LUC_HOI, True, ""), H.kem_xn(m.vd)["k"], m.gui_chat), ("khong_kenh", "khong_nhan", []))
		la("có mẫu Zalo thì hỏi ngay", (G.gui("VD-1", LUC_HOI, True, "M1"), H.kem_xn(m.vd)["k"], m.vd.xn_so_lan), ("gui", "da_hoi", 1))
	with Moi(_tl(_vd(), H.DUNG_GIO), chat=None) as m:
		m.vd.tag_gio = "14h - 17h"
		la("đơn đổi mà không còn kênh: không sống lại câu trả lời cũ", (G.gui("VD-1", LUC_HOI, True, ""), H.kem_xn(m.vd)["k"]), ("khong_kenh", "khong_nhan"))
	with Moi(_vd(), kq="chan", zalo=0, mau_ok=0) as m:
		la("chat chặn, Zalo chờ: vào Cần gọi khách", (G.gui("VD-1", LUC_HOI, True, "M1"), H.kem_xn(m.vd)["k"]), ("cho", "khong_nhan"))
		la("vẫn chưa gửi được thì không coi là đã hỏi", (G.gui("VD-1", LUC_HOI, True, "M1"), m.vd.xn_so_lan), ("cho", 0))
		m.mau_ok = 1
		la("Zalo sống lại thì gửi Zalo", (G.gui("VD-1", LUC_HOI, True, "M1"), len(m.gui_zalo), H.kem_xn(m.vd)["k"]), ("gui", 1, "da_hoi"))
	with Moi(_vd()) as m:
		m.dong = "Đã quá thời gian được nhắn"
		la("khung chat đóng: không gọi gửi, vào Cần gọi khách", (G.gui("VD-1", LUC_HOI, True, ""), m.gui_chat, H.kem_xn(m.vd)["k"], m.vd.xn_loi), ("chan", [], "khong_nhan", m.dong))
		m.dong = ""
		la("khách nhắn lại, khung chat mở: hỏi được", (G.gui("VD-1", LUC_HOI, True, ""), len(m.gui_chat)), ("gui", 1))
	with Moi(_vd(), kq="tu_choi") as m:
		la("kênh chat từ chối, chưa có Zalo", (G.gui("VD-1", LUC_HOI, True, ""), H.kem_xn(m.vd)["k"], len(m.gui_chat)), ("chan", "khong_nhan", 1))
		m.kq = "gui"
		la("5 phút sau chưa thử lại chat", (G.gui("VD-1", LUC_HOI, True, ""), len(m.gui_chat)), ("chan", 1))
		m.gio = LUC_HOI + dt.timedelta(minutes=61)
		la("một giờ sau thử lại được", (G.gui("VD-1", LUC_HOI, True, ""), len(m.gui_chat), H.kem_xn(m.vd)["k"]), ("gui", 2, "da_hoi"))
	with Moi(_vd(), kq="tu_choi") as m:
		la("kênh chat từ chối thì sang Zalo ngay", (G.gui("VD-1", LUC_HOI, True, "M1"), len(m.gui_zalo)), ("gui", 1))
	with Moi(_vd(), chat=None) as m:
		m.token_hong = 1
		la("không lấy được khoá Zalo: chưa gửi, thử lại", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo, m.vd.xn_tt), ("cho", [], ""))
	with Moi(_vd(), tin={"td:hg:VD-1:1": D(name="T", chieu="Ra", trang_thai="Đang gửi")}) as m:
		la("tin cũ còn Đang gửi: chưa rõ, không gửi thêm", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo, m.vd.xn_tt), ("loi", [], H.KHONG_NHAN))
	with Moi(_vd(), tin={"td:hg:VD-1:1": D(name="T", chieu="Ra", trang_thai="Đã gửi")}) as m:
		la("tin đã ra khách thật thì không gửi Zalo", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo), ("gui", []))
	with Moi(_vd(), chat=None, mau_ok=0) as m:
		la("chưa đọc được mẫu thì lượt sau thử lại", (G.gui("VD-1", LUC_HOI, True, "M1"), m.vd.xn_tt, m.vd.xn_so_lan), ("cho", "", 0))
	with Moi(_vd(), chat=None) as m, um.patch("vagabond.zalo.doc_mau", lambda x: {"ok": 1, "tham_so": [{"name": "tong_tien", "type": "STRING", "maxLength": 20, "require": True}]}):
		la("mẫu khai sai tham số: không gửi, chờ sửa mẫu rồi thử lại", (G.gui("VD-1", LUC_HOI, True, "M1"), m.gui_zalo, H.kem_xn(m.vd)["k"]), ("cho", [], "khong_nhan"))
	with Moi(_vd(), chat=None, zalo=-1) as m:
		la("mạng đứt giữa chừng, không gửi lại", (G.gui("VD-1", LUC_HOI, True, "M1"), m.vd.xn_tt), ("loi", H.KHONG_NHAN))


@ca("hỏi trước giao, quét nhiều đơn (Codex #1131): Zalo lỗi tạm ở đơn đầu thì MỌI đơn sau vẫn hiện Cần gọi khách và lượt sau được gửi; đơn không rõ đã gửi chưa thì thôi")
def _quet_nhieu():
	from vagabond import van_don

	for chat in ("HT-1", None):
		with Moi(_vd(), chat=chat, kq="chan", mau_ok=0, them=[_vd(name="VD-%d" % i) for i in range(2, 6)]) as m, \
				um.patch.object(van_don, "loc_don_khach", lambda x: x), um.patch.object(G, "_tin_bat", lambda: bool(chat)), um.patch.object(G, "_mau", lambda: "M1"):
			la("Zalo lỗi", (G.quet(None, LUC_HOI), m.gui_zalo), (0, []))
			la("mọi đơn vào Cần gọi khách", [H.kem_xn(v)["k"] for v in m.ds.values()], ["khong_nhan"] * 5)
			m.mau_ok = 1
			la("Zalo chạy lại: đủ năm đơn", (G.quet(None, LUC_HOI), len(m.gui_zalo)), (5, 5))
			la("lượt sau không gửi thêm", (G.quet(None, LUC_HOI), len(m.gui_zalo)), (0, 5))
	with Moi(_vd(), kq="loi") as m, um.patch.object(van_don, "loc_don_khach", lambda x: x), um.patch.object(G, "_tin_bat", lambda: True), um.patch.object(G, "_mau", lambda: "M1"):
		la("không rõ thì chỉ thử một lần", (G.quet(None, LUC_HOI), G.quet(None, LUC_HOI), len(m.gui_chat)), (0, 0, 1))
	# Khung 14h - 16h, 13h10: tin đang giao đã tới lượt nên thôi hỏi; khách hẹn 16h thì tin đó chờ tới 15h, vẫn hỏi.
	for ghi, mong in (("", 0), ("Nhận 16h", 1)):
		with Moi(_vd(trang_thai="Đang giao", shipper="giao@thu.vn", ghi_chu=ghi)) as m, um.patch.object(van_don, "loc_don_khach", lambda x: x), \
				um.patch.object(G, "_tin_bat", lambda: True), um.patch.object(G, "_mau", lambda: ""):
			la("13h10, ghi chú %r" % ghi, G.quet(None, LUC_HOI.replace(hour=13, minute=10)), mong)


@ca("hỏi trước giao: khách trả lời đúng lúc máy đang gửi hỏng thì câu trả lời còn nguyên")
def _dua():
	def kich(v):
		v.xn_tt = H.DUNG_GIO

	with Moi(_vd(), kq="chan", giua=kich) as m:
		G.gui("VD-1", LUC_HOI, True, "")
		la("còn nguyên", m.vd.xn_tt, H.DUNG_GIO)


@ca("hỏi trước giao, khách bấm: xin đổi thì báo Sales một lần, bấm lại y hệt không báo nữa; trang cũ (đơn vừa đổi) thì không ghi; mã sai không ghi")
def _bam():
	with Moi(_vd()) as m:
		dau = H.dau(m.vd)
		kq = G.tra_loi(MA, "xin_doi", dau, "Giao sau 17h")
		la("ghi", (m.vd.xn_tt, m.vd.xn_noi_dung, kq["trang"]["xn"]["k"]), (H.XIN_DOI, "Giao sau 17h", "xin_doi"))
		G.tra_loi(MA, "xin_doi", dau, "Giao sau 17h")
		la("báo một lần", m.viec, [("vagabond.hoi_truoc_giao.bao_sales", "VD-1")])
		G.tra_loi(MA, "nguoi_khac", dau, ten="Nguyễn Mẫu", sdt="0900000009")
		G.tra_loi(MA, "nguoi_khac", dau, ten="Nguyễn Mẫu", sdt="0900000009")
		la("yêu cầu đổi không rơi, báo thêm một lần", (m.vd.xn_tt, m.vd.xn_noi_dung, len(m.viec)),
			(H.XIN_DOI, "Giao sau 17h\nNgười nhận: Nguyễn Mẫu, 0900000009", 2))
		G.tra_loi(MA, "dung_gio", dau)
		la("khách rút yêu cầu", (m.vd.xn_tt, m.vd.xn_noi_dung), (H.DUNG_GIO, ""))
		G.tra_loi(MA, "nguoi_khac", dau, ten="Nguyễn Mẫu", sdt="0900000009")
		la("đổi câu trả lời", (m.vd.xn_tt, m.vd.xn_noi_dung, m.vd.xn_sdt, len(m.viec)), (H.NGUOI_KHAC, "", "0900000009", 2))
		m.vd.dia_chi = "99 Đường Khác"
		kq = G.tra_loi(MA, "dung_gio", dau)
		la("trang cũ không ghi", (m.vd.xn_tt, "vừa được cập nhật" in kq["loi"], kq["trang"]["xn"]["dia_chi"]), (H.NGUOI_KHAC, True, "99 Đường Khác"))
		dung("mã sai", "loi" in G.tra_loi("saima", "dung_gio", dau))
	with Moi(_vd(roi_bep_luc=LUC_HOI)) as m:
		dung("đã rời tiệm", "trên đường giao" in G.tra_loi(MA, "dung_gio", H.dau(m.vd))["loi"])
		la("không ghi gì", m.vd.xn_tt, None)


@ca("hỏi trước giao: Đã báo lại khách chỉ Sales bấm, đúng yêu cầu đang hiện; khách vừa gửi yêu cầu khác thì chưa ghi")
def _xep():
	from vagabond import van_don

	with Moi(_tl(_vd(), H.XIN_DOI, xn_luc=LUC_HOI, xn_noi_dung="x")) as m, um.patch.object(van_don, "_la_sales", lambda: True):
		la("yêu cầu cũ", (G.da_sap_xep("VD-1", "2026-12-28 10:00:00"), m.vd.xn_tt), ({"doi_tiep": 1}, H.XIN_DOI))
		m.vd.tag_gio = "14h - 17h"
		la("đúng yêu cầu", (G.da_sap_xep("VD-1", str(LUC_HOI)), H.tinh_trang(m.vd)), ({"ok": 1}, "da_xep"))
	with Moi(_tl(_vd(), H.XIN_DOI, xn_luc=LUC_HOI)) as m, um.patch.object(van_don, "_la_sales", lambda: False):
		try:
			G.da_sap_xep("VD-1", str(LUC_HOI))
			chan = False
		except Exception:
			chan = True
		la("không phải Sales", (chan, m.vd.xn_tt), (True, H.XIN_DOI))


@ca("hỏi trước giao: cả tin chat và mẫu Zalo đang tắt thì lịch không đọc Vận đơn nào")
def _tat():
	with um.patch.object(G, "_tin_bat", lambda: False), um.patch.object(G, "_mau", lambda: ""), um.patch.object(G, "frappe", None):
		la("thôi", G.quet(), 0)


@ca("hỏi trước giao: trang khách trong node: bấm đổi giờ, gõ dở thì nhịp 30 giây không xoá chữ; gửi xong hiện câu ghi nhận; mạng hỏng giữ nguyên chữ (hanh_vi/hoi_truoc_giao_1142.js)")
def _trang_node():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hoi_truoc_giao_1142.js")
	v = _vd()
	d = TD.dung_trang(v, [], LUC_HOI)
	d["xn"] = H.khoi_trang(v, LUC_HOI)
	r = subprocess.run(["node", tep], input=json.dumps(d), capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or "")[-600:], r.returncode, 0)


@ca("hỏi trước giao: app vẽ đúng dấu theo ô xn, chữ khách gõ được thoát HTML, chỉ Sales có nút Đã báo lại khách")
def _dau_app():
	from vagabond.khung.kiem_thu import thu_ui_b_sua_707 as u

	src = u._doc(u.BEP, "12-van-don.js")
	dau = src[src.index("var VD_XN = {"):]
	ma = ("var h=function(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/\"/g,'&quot;')};" + dau[:dau.index("};") + 2]
		+ "".join(u._ham_js(src, x) for x in ("vdDauXn", "vdChipXn", "vdCanGoi", "vdKhoiXn")) +
		"process.stdout.write(JSON.stringify({chip:vdChipXn({k:'dung_gio'}),trong_chip:vdChipXn(null),chu:['dung_gio','nguoi_khac','da_xep','da_hoi','khong_nhan','xin_doi',''].map(function(k){return vdDauXn({k:k}).map(function(x){return x[1].replace(/^\\S+ /,'')}).join()}),"
		"thieu:vdDauXn({k:'',thieu_sdt:1}).length,qua:[vdDauXn({k:'khong_nhan',thieu_dat:1}).map(function(x){return x[1].replace(/^\\S+ /,'')}).join(),vdKhoiXn({k:'khong_nhan',thieu_dat:1},false),vdKhoiXn({k:'khong_nhan'},false)],trong:vdDauXn(null).length,goi:['da_hoi','khong_nhan','dung_gio','xin_doi'].map(function(k){return vdCanGoi({k:k})}),"
		"sales:vdKhoiXn({k:'xin_doi',nd:'<b>17h',luc:'L1'},true),giao:vdKhoiXn({k:'xin_doi',nd:'x',luc:'L1'},false),ho:vdKhoiXn({k:'nguoi_khac',ten:'Mẫu',sdt:'0900000009'})}))")
	k = u._node(ma)
	la("chữ trên dấu", k["chu"], ["Khách đồng ý giao", "Nhờ nhận hộ", "Đã báo lại khách", "Chưa trả lời", "Cần gọi khách", "Khách xin đổi", ""])
	la("chip không ghi kênh (anh Việt 28/12/2026 23:58)", ["Khách đồng ý giao<" in k["chip"], k["trong_chip"]], [True, ""])
	la("đơn chỉ có số người nhận", (k["qua"][0], "đừng gọi người nhận" in k["qua"][1], k["qua"][2]), ("Cần gọi khách,Chỉ có số nhận", True, ""))
	la("dài tối đa 16 ký tự", [x for x in k["chu"][1:] if len(x) > 16], [])
	la("thiếu số, trống, cần gọi", (k["thieu"], k["trong"], k["goi"]), (1, 0, [True, True, False, False]))
	dung("thoát HTML, có nút cho Sales", "&lt;b>17h" in k["sales"] and 'data-xnxong="L1"' in k["sales"])
	dung("nhân viên giao hàng không có nút", "data-xnxong" not in k["giao"])
	dung("số nhận hộ bấm gọi được", 'href="tel:0900000009"' in k["ho"])


@ca("v1342 (anh Việt 01/01/2027): ô đơn khách xin đổi nhấp nháy ở Đơn hàng Madeleine và Vận đơn, ghi luôn khách muốn gì; dòng đếm đầu màn bấm lọc, bấm lại bỏ; sắp xếp rồi thì thôi nháy (hanh_vi/o_don_nhap_nhay_1341.js)")
def _nhap_nhay():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "o_don_nhap_nhay_1341.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or "")[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("chỉ đơn xin đổi nháy", k["nhay"], ["web:X1"])
	dung("ghi khách muốn gì, thoát HTML", len(k["nd"]) == 1 and "10:30" in k["nd"][0])
	dung("nhãn nói rõ đổi giờ giao", k["chip"].endswith("Khách xin đổi giờ giao"))
	la("dòng đếm", ("1" in k["dong"] and "khách xin đổi giờ, địa chỉ" in k["dong"], k["du"]), (True, 4))
	la("bấm là lọc, không đọc lại máy chủ", (k["loc"][0], "Xem hết" in k["loc"][1], k["loc"][2]), (1, True, 0))
	la("bấm lại đủ đơn", k["bo"], 4)
	la("đang lọc trạng thái, cờ, gõ tìm: bấm Xem vẫn ra đủ đơn đã báo", k["lech"], [[False, True, 1]] * 3)
	la("lọc hết đơn vẫn có lối ra", k["het"], [0, True])
	la("đã sắp xếp: không nháy, không dòng đếm", k["xep"], [2, False, []])
	la("nhân viên giao hàng cũng thấy", k["giao"], [["V1"], 1, 2])
