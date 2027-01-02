# -*- coding: utf-8 -*-
"""v1249 Máy đọc giấy bếp, điền Bếp làm và BTP sẵn (anh Việt chọn 30/12/2026). Dữ liệu giả.

Phép ghép ở giay_bep_so_banh_thuan.py; ghi trên bảng giả chạy hàm THẬT của kiem_banh, btp; bấm trên màn ở
hanh_vi/giay_bep_1249.js; ghi trên ERPNext thật ở kiem_that/thu_giay_bep_so_banh_1249.py.
"""

import json
import subprocess
import unittest.mock as um
from datetime import date, timedelta
from pathlib import Path

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import btp, giay_bep_so_banh as G, giay_bep_so_banh_thuan as T  # noqa: E402
from vagabond.khung.kiem_thu.btp_gia import BangBTP  # noqa: E402
from vagabond.khung.kiem_thu.thu_cot_huy_kiem_banh import CuaGia, DongGia, _tao_dong  # noqa: E402
from vagabond.khung.kiem_thu.thu_tru_vo_btp_649 import BangLuu  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
A, B, C = "BAWC90001", "BAWC90002", "BAWC90003"
BANH = [{"ma": A, "ten": "Bánh Ổ Hoa Trà, size 12cm"}, {"ma": B, "ten": "Bánh Ổ Hoa Trà, size 18cm"}, {"ma": C, "ten": "Bánh Ổ Mây, size 16cm"}]
NAY = date(2026, 12, 30)
K1, K2 = "giay:" + "a" * 16, "giay:" + "b" * 16


def _g(*to, khoa=(K1, K2), ngay=NAY):
	return T.ghep({"to": list(to)}, BANH, list(khoa), ngay, NAY)


def _lenh(*dong, **k):
	return dict({"loai": "so_lenh", "ngay": "29/12", "can_cho": "30/12", "anh": 1, "dong": list(dong)}, **k)


def _me(*dong, **k):
	return dict({"loai": "can_me", "ngay": "30/12", "ten": "Hoa Trà Mousse", "anh": 2, "dong": list(dong)}, **k)


@ca("v1249 đọc số, ngày: số lẻ, âm, chữ thì bỏ; dd/mm qua giao thừa lấy năm gần nhất")
def _so():
	la("số", [T.doc_so(x) for x in (0, "12", 3.0, 999)], [0, 12, 3, 999])
	la("không phải số cái", [T.doc_so(x) for x in (None, "", "1,5", 1.5, -1, 1000, True, float("nan"), "²")], [None] * 9)
	la("ngày", [T.doc_ngay("30/12", NAY), T.doc_ngay("2/1/20", NAY), T.doc_ngay("31-12", date(2027, 1, 1))], [NAY, date(2027, 1, 2), date(2026, 12, 31)])
	la("ngày hỏng", [T.doc_ngay(x, NAY) for x in (None, "", "45/12", "31/02", "hôm nay")], [None] * 5)
	la("cỡ", [T.co_banh(x["ten"]) for x in BANH] + [T.co_banh("Croissant")], ["12", "18", "16", ""])


@ca("v1249 Sổ lệnh: số thành phẩm vào Bếp làm, cái hỏng cộng thêm, ghép theo mã in; mã và tên cãi nhau thì chưa chắc")
def _so_lenh():
	r = _g(_lenh({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 4, "hong": 1}, {"stt": None, "ma": C.lower(), "ten": "Mây", "so": "2", "hong": 0}))
	la("hai món", [(x["ma"], x["so"], x["hong"], x["nhac"]) for x in r["dong"]], [(A, 4, 1, []), (C, 2, 0, [])])
	la("ngày lấy theo bánh cần cho ngày, không theo ngày làm", r["dong"][0]["ngay"], NAY)
	la("cùng món làm hai lần thì cộng", [(x["so"], x["viet"]) for x in _g(_lenh({"stt": 1, "ten": "x", "so": 4}, {"stt": 1, "ten": "x", "so": 3}))["dong"]], [(7, "x")])
	def nhac(**k):
		return _g(_lenh(dict({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 4, "hong": 0}, **k)))["dong"][0]["nhac"]
	la("số hỏng: 0 rõ thì yên, null hay thiếu thì nhắc", [nhac(hong=x) for x in (0, None, "?", "")], [[]] + [["Số hỏng chưa đọc rõ"]] * 3)
	la("không có mã: đúng tên đúng cỡ thì chắc", nhac(ma=""), [])
	la("không có mã: thiếu tên, thiếu cỡ, sai cỡ thì nhắc", [len(nhac(ma="", ten=x)) for x in ("", "Hoa Trà", "Hoa Trà 18", "Mây 12")], [1] * 4)
	r0 = _g(_lenh({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 0, "hong": 0}))["dong"][0]
	la("giấy ghi rõ 0: bảng đang 5 thì đề nghị về 0, để người tích", (T.soat_sx(r0, 5)["moi"], T.soat_sx(r0, 5)["chac"], T.soat_sx(r0, 5)["mo"]), (0, 0, 0))
	la("giấy ghi rõ 0, bảng cũng 0: không hiện", T.soat_sx(r0, 0), None)
	xau = _g(_lenh({"stt": 2, "ma": A, "ten": "Hoa Trà", "so": 4, "hong": 0}))["dong"][0]
	la("mã in thắng số máy đoán, kèm nhắc", (xau["ma"], len(xau["nhac"])), (A, 1))
	la("mã lạ không tự ghép sang bánh máy đoán", _g(_lenh({"stt": 1, "ma": "BANU99999", "ten": "Lạ", "so": 4})), {"dong": [], "la": [{"ten": "Lạ", "so": 4}], "khac": 0})
	for ten, to in (("ngày khác bảng", _lenh({"stt": 1, "ma": A, "so": 4, "hong": 0}, can_cho="29/12")), ("không ngày", _lenh({"stt": 1, "ma": A, "so": 4, "hong": 0}, can_cho=None, ngay=None)),
			("số mờ", _lenh({"stt": 1, "ma": A, "so": None, "hong": 0})), ("một trong hai dòng mờ", _lenh({"stt": 1, "ma": A, "so": 4, "hong": 0}, {"stt": 1, "ma": A, "so": None, "hong": 0})), ("số hỏng mờ", _lenh({"stt": 1, "ma": A, "so": 4, "hong": "?"}))):
		la(ten + " thì không tích sẵn, đúng một lý do", (T.soat_sx(_g(to)["dong"][0], 0)["chac"], len(_g(to)["dong"][0]["nhac"])), (0, 1))
	x = _g(_lenh({"stt": 1, "ma": A, "so": 4, "hong": 1}))["dong"][0]
	la("bảng trống: tích sẵn, Bếp làm 5", (T.soat_sx(x, 0)["chac"], T.soat_sx(x, 0)["moi"]), (1, 5))
	la("bảng đã đúng cả Huỷ: không hiện", T.soat_sx(x, 5, 1), None)
	y = T.soat_sx(x, 5, 0)
	la("Bếp làm đúng mà Huỷ thiếu cái hỏng: hiện để sửa Huỷ, không cho ghi lại", (y["chac"], y["khoa_lai"], "ô Huỷ đang ghi 0" in y["nhac"][0]), (0, 1, True))
	la("bảng có số khác: để người xem", (T.soat_sx(x, 3)["chac"], T.soat_sx(x, 3)["hien"]), (0, 3))


@ca("v1414 giấy so với Yêu cầu sản xuất: thiếu bánh giao luôn báo, hỏng giải thích được thì không đòi lý do, tờ cũ vẫn đọc")
def _so_yeu_cau():
	def r(**k):
		return _g(_lenh(dict({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 9, "hong": 0}, **k)))["dong"][0]
	la("lý do chỉ nhận đúng bốn chữ in trên giấy", [r(**k)["vi"] for k in ({}, {"thieu_vi": "dời ngày"}, {"thieu_vi": "bịa"}, {"thieu_vi": None})], ["", "Dời ngày", "", ""])
	def giao(*v):
		x = _g(_lenh(*[dict({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 9, "hong": 0}, **k) for k in v]))["dong"][0]
		return x["giao"], x.get("giao_mo", 0)
	la("ô Giao: tờ cũ rỗng, số 0 giữ, ô trống bỏ khoá, không rõ hay lạ thì mờ, hai dòng cộng", [giao(*v) for v in (
		[{}], [{"giao": {"D1": 5, "SALES": 0}}], [{"giao": {"D1": 5, "NVHTN": None}}], [{"giao": {"KHO": 2}}], [{"giao": {"D1": 5}}, {"giao": {"D1": 2, "NVHTN": 1}}])],
		[({}, 0), ({"D1": 5, "SALES": 0}, 0), ({"D1": 5}, 1), ({}, 1), ({"D1": 7, "NVHTN": 1}, 0)])
	x = _g(_lenh({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": None, "hong": 0, "giao": {"D1": 5}}))["dong"][0]
	la("trống LÀM XONG mà có số Giao: giữ dòng, chưa đọc rõ, không tích sẵn", (x["mo"], x["giao"], [(s["chac"], "Số trên giấy chưa đọc rõ" in s["nhac"]) for s in (T.soat_sx(x, 0), T.soat_sx(x, 5))]), (1, {"D1": 5}, [(0, True)] * 2))
	la("bảng đang có 5 thì không mời thay bằng 0", T.soat_sx(x, 5)["nhac"], ["Số trên giấy chưa đọc rõ", "Bảng đang ghi 5"])
	dung("dặn máy giữ dòng đó", "trừ khi có viết số ở ô Giao: vẫn chép, so là null" in T.HOI)
	from vagabond import giay_bep_thuan
	la("ô in trên giấy và ô máy đọc là một bộ", giay_bep_thuan.O_GIAO, T.NOI_GIAO)
	dung("dặn máy bỏ chữ cần 5 in sẵn trong ô", "giao" in T.HOI and 'không lấy số in sẵn nhỏ trong ô ("cần 5")' in T.HOI)
	la("lý do không làm dòng thành chưa chắc", (r(thieu_vi="Khác")["nhac"], T.soat_sx(r(thieu_vi="Khác"), 0)["chac"]), ([], 1))
	yc = [{"ma": A, "ten": "Hoa Trà", "can": 10, "bep": "P"}, {"ma": B, "ten": "Hoa Sen", "can": 3, "bep": "P"}, {"ma": C, "ten": "Mây", "can": 5, "bep": "Q"}]
	def t(**k):
		return T.so_yeu_cau(yc, {A: dict({"so": 9, "hong": 0, "vi": "", "mo": 0}, **k)})
	la("thiếu 1, không lý do; món cùng bếp chưa ghi; bếp chưa gửi tờ nào thì không kể", t(), {"thieu": ["Hoa Trà: cần 10, làm xong 9, chưa ghi lý do"], "chua": ["Hoa Sen"], "xem": []})
	la("làm 9 hỏng 1 vẫn thiếu bánh giao", t(hong=1)["thieu"], ["Hoa Trà: cần 10, làm xong 9, hỏng 1, vì hỏng"])
	la("hỏng ít hơn số thiếu thì chưa đủ lý do", t(so=7, hong=1)["thieu"], ["Hoa Trà: cần 10, làm xong 7, hỏng 1, chưa ghi lý do"])
	la("có tích lý do", t(vi="Dời ngày")["thieu"], ["Hoa Trà: cần 10, làm xong 9, vì dời ngày"])
	la("đủ, dư, chưa đọc rõ thì không báo", [t(**k)["thieu"] for k in ({"so": 10}, {"so": 12}, {"so": 0, "mo": 1})], [[], [], []])
	la("chưa có giấy thì im", T.so_yeu_cau(yc, {}), {"thieu": [], "chua": [], "xem": []})
	# Xuyên suốt từ giấy: lệch cỡ thì mời xem, đúng mã đúng cỡ ghi 0 thì vẫn báo thiếu. Tệp hai ngày: mỗi ngày tính riêng, cả hai thứ tự trang.
	yc = yc[:1]
	def tu_giay(ngay, *to):
		kq = T.gop_giay([{"ten": "P1", "luc": NAY, "hong": 0, "banh": BANH, "to": list(to), "khoa": [K1, K2], "xong": []}], ngay, NAY)
		return T.so_yeu_cau(yc, kq["giay_sx"]), [(x["so"], x["nhac"]) for x in kq["dong"]]
	def to(so, can_cho, ten="Hoa Trà 12", vi=None):
		return _lenh({"stt": None, "ma": A, "ten": ten, "so": so, "hong": 0, "thieu_vi": vi}, can_cho=can_cho)
	la("lệch cỡ: không kết luận thiếu", tu_giay(NAY, to(4, NAY.strftime("%d/%m"), "Hoa Trà 18"))[0], {"thieu": [], "chua": [], "xem": ["Hoa Trà: cần 10, giấy ghi 4"]})
	la("đúng mã, đúng cỡ, ghi 0: báo thiếu", tu_giay(NAY, to(0, NAY.strftime("%d/%m")))[0]["thieu"], ["Hoa Trà: cần 10, làm xong 0, chưa ghi lý do"])
	mai = NAY + timedelta(days=1)
	hai = [to(6, NAY.strftime("%d/%m"), vi="Dời ngày"), to(4, mai.strftime("%d/%m"))]
	for cap in (hai, hai[::-1]):
		la("tệp hai ngày", (tu_giay(NAY, *cap), tu_giay(mai, *cap)), (
			({"thieu": ["Hoa Trà: cần 10, làm xong 6, vì dời ngày"], "chua": [], "xem": []}, [(6, [])]),
			({"thieu": ["Hoa Trà: cần 10, làm xong 4, chưa ghi lý do"], "chua": [], "xem": []}, [(4, [])])))
	dung("máy đọc biết cả cột mới lẫn cột cũ", all(x in T.HOI for x in ("★ LÀM XONG", "SỐ THÀNH PHẨM", "Cân cho mấy bánh", "Làm bao nhiêu", "thieu_vi")))


@ca("v1302 Sổ lệnh: bếp ghi tên bánh vào cột Mã món thì vẫn lấy được dòng, tên và cỡ vẫn phải đúng mới tích sẵn")
def _ten_o_cot_ma():
	def r(**k):
		return _g(_lenh(dict({"stt": 1, "ma": "Hoa Trà", "ten": "Hoa Trà 12", "so": 4, "hong": 0}, **k)))
	la("tên ở cả hai cột", [(x["ma"], x["so"], x["nhac"]) for x in r()["dong"]], [(A, 4, [])])
	la("dấu lặp ở cột mã", [(x["ma"], x["nhac"]) for x in r(ma='"')["dong"]], [(A, [])])
	la("cột mã là chữ mà tên của bánh khác thì nhắc, không tích sẵn", [(x["ma"], len(x["nhac"])) for x in r(ma="Mây", ten="Mây 16")["dong"]], [(A, 1)])
	la("chỉ có chữ ở cột mã, thiếu cỡ thì nhắc và giữ chữ trên giấy", [(x["ma"], x["viet"], len(x["nhac"])) for x in r(ten="")["dong"]], [(A, "Hoa Trà", 1)])
	la("không biết là bánh nào thì để người xem", r(stt=None), {"dong": [], "la": [{"ten": "Hoa Trà 12", "so": 4}], "khac": 0})
	la("mã có số mà lạ thì vẫn không ghép", r(ma="BAWC99999")["dong"], [])


@ca("v1328 Sổ lệnh: mã máy đọc phải hợp tên và cỡ viết trên giấy, lệch thì không tích sẵn")
def _ma_lech_ten():
	def r(ten, ma=A):
		return _g(_lenh({"stt": None, "ma": ma, "ten": ten, "so": 4, "hong": 0}))["dong"][0]
	for ten in ("Hoa Sen 12", "Hoa Trà 18", "Mây 12"):
		x = r(ten)
		la(ten + ": nhắc, không tích sẵn", (x["ma"], len(x["nhac"]), T.soat_sx(x, 0)["chac"]), (A, 1, 0))
	for ten in ("Hoa Trà 12", "Hoa Trà", "hoa tra size 12cm", "", '"', "size 12"):
		la((ten or "không tên") + ": hợp mã thì vẫn chắc", (r(ten)["nhac"], T.soat_sx(r(ten), 0)["chac"]), ([], 1))
	dung("dặn máy không tự điền mã", "KHÔNG tự điền mã từ danh sách bánh" in T.HOI)


@ca("v1302 phiếu cân mẻ THÀNH PHẨM ghi vỏ lấy ra: không bao giờ cộng vào BTP sẵn, tờ khác trong lượt vẫn tính")
def _phieu_thanh_pham():
	d = {"stt": 1, "ma": A, "ten": "Vỏ Hoa Trà 12", "so": 3}
	la("máy đọc vẫn trả số thì cũng bỏ", _g(_me(d, thanh_pham=True)), {"dong": [], "la": [], "khac": 0})
	la("chữ true cũng hiểu", _g(_me(d, thanh_pham="true"))["dong"], [])
	la("máy đọc quên dấu mà đầu tờ là mã bánh thì cũng bỏ", _g(_me(d, ma_btp=A.lower()))["dong"], [])
	la("đầu tờ là mã BTP thì vẫn cộng", [y["so"] for y in _g(_me(d, ma_btp="NBTP99999"))["dong"]], [3])
	for x in (False, None, "false"):
		la("phiếu BTP thường vẫn cộng", [(y["ma"], y["so"]) for y in _g(_me(d, thanh_pham=x), _me(d, thanh_pham=True))["dong"]], [(A, 3)])
	la("Sổ lệnh không bị bỏ nhầm", [y["so"] for y in _g(_lenh({"stt": 1, "ma": A, "ten": "Hoa Trà 12", "so": 4, "hong": 0}, thanh_pham=True))["dong"]], [4])
	dung("câu dặn máy đọc giữ tờ này là can_me để vẫn đếm giấy đã nộp", 'vẫn là "can_me", thanh_pham là true' in T.HOI)


@ca("v1249 phiếu cân mẻ: mỗi size cộng vào đúng bánh; tên lạ, cỡ lệch, không biết ảnh nào thì không tích sẵn")
def _can_me():
	r = _g(_me({"stt": 1, "ten": "size 12", "so": 19}, {"stt": 2, "ten": "size 18", "so": 1}, {"stt": None, "ten": "hũ", "so": 12}))
	la("hai size, khoá của ảnh có số", [(x["o"], x["ma"], x["so"], x["khoa"], x["nhac"]) for x in r["dong"]], [("btp", A, 19, K2, []), ("btp", B, 1, K2, [])])
	la("hũ không có bánh nào", r["la"], [{"ten": "Hoa Trà Mousse hũ", "so": 12}])
	dung("cỡ lệch thì nhắc", _g(_me({"stt": 2, "ten": "size 12", "so": 19}))["dong"][0]["nhac"])
	dung("thạch của cùng bánh không phải vỏ", _g(_me({"stt": 1, "ten": "size 12", "so": 19}, ten="Thạch Hoa Trà"))["dong"][0]["nhac"])
	dung("giấy không ghi cỡ mà bánh có cỡ thì không tích sẵn", _g(_me({"stt": 1, "ten": "hũ", "so": 49}))["dong"][0]["nhac"])
	dung("chỉ chung một chữ với tên bánh thì không tích sẵn", _g(_me({"stt": 1, "ten": "size 12", "so": 7}, ten="Hoa Sen Mousse"))["dong"][0]["nhac"])
	la("đúng tên, đúng cỡ thì không nhắc", _g(_me({"stt": 1, "ten": "size 12", "so": 7}))["dong"][0]["nhac"], [])
	sen = [{"ma": A, "ten": "Bánh Ổ Hoa Trà, size 12cm"}, {"ma": B, "ten": "Bánh Ổ Hoa Sen, size 12cm"}]
	for ds in (sen, sen[::-1]):
		def lay(ten):
			return T.ghep({"to": [_me({"stt": 1, "ten": "size 12", "so": 7}, ten=ten)]}, ds, [K1, K2], NAY, NAY)["dong"][0]["nhac"]
		dung("tên rút gọn khớp hai bánh cùng cỡ thì không tích sẵn", "khớp nhiều bánh" in "".join(lay("Hoa Mousse")))
		la("tên đầy đủ thì chắc", lay(ds[0]["ten"].replace("Bánh Ổ ", "").split(",")[0] + " Mousse"), [])
	la("mã BTP in trên phiếu không phải mã bánh, vẫn ghép theo tên", [(x["ma"], x["nhac"]) for x in _g(_me({"stt": 1, "ma": "BTPB99999", "ten": "size 12", "so": 7}))["dong"]], [(A, [])])
	dung("mousse của bánh khác", _g(_me({"stt": 1, "ten": "size 12", "so": 19}, ten="Mây Mousse"))["dong"][0]["nhac"])
	la("không biết ảnh nào thì không cộng được", _g(_me({"stt": 1, "ten": "size 12", "so": 19}, anh=9))["dong"], [])
	la("một ảnh thì khỏi cần số ảnh", _g(_me({"stt": 1, "ten": "size 12", "so": 19}, anh=None), khoa=(K1,))["dong"][0]["khoa"], K1)
	x = r["dong"][0]
	la("chắc", (T.soat_btp(x, 3, None, False, False, NAY)["chac"], T.soat_btp(x, 3, None, False, False, NAY)["moi"]), (1, 22))
	for ten, y in (("đã cộng", T.soat_btp(x, 3, None, True, True, NAY)), ("Bếp đếm lại sau ngày trên phiếu", T.soat_btp(x, 3, NAY, False, False, NAY)),
			("vừa cộng đúng số đó", T.soat_btp(x, 3, None, False, True, NAY)), ("phiếu cũ", T.soat_btp(dict(x, ngay=date(2026, 12, 27)), 3, None, False, False, NAY)),
			("không ngày", T.soat_btp(dict(x, ngay=None), 3, None, False, False, NAY)), ("ngày chưa tới", T.soat_btp(dict(x, ngay=date(2026, 12, 31)), 3, None, False, False, NAY))):
		la(ten + " thì không tích sẵn", (y["chac"], len(y["nhac"])), (0, 1))
	la("đếm trước ngày trên phiếu thì vẫn chắc", T.soat_btp(x, 3, date(2026, 12, 29), False, False, NAY)["chac"], 1)


@ca("v1249 câu trả lời méo của máy đọc không làm ngã và không đẻ ra số")
def _meo():
	for v in (None, [], {}, {"to": "x"}, {"to": [None, 1]}, {"to": [_lenh(None, 5, {"stt": True, "so": 3}, {"stt": 99, "so": 3})]}, {"to": [_lenh(dong="x")]}):
		la("không dòng nào: %s" % json.dumps(v)[:40], T.ghep(v, BANH, [K1], NAY, NAY)["dong"], [])
	la("tờ khác được đếm để báo", _g({"loai": "khac", "dong": []}, _lenh({"stt": 1, "so": 2}))["khac"], 1)


def _hong(ds):
	try:
		T.doc_dong_ghi(ds)
	except ValueError:
		return True
	return False


@ca("v1249 danh sách gửi lên để ghi được kiểm lại từng số")
def _gui():
	s, m = {"o": "sx", "ma": A, "so": 4, "hong": 1, "hien": 0}, {"o": "btp", "ma": A, "so": 4, "khoa": K1}
	la("nhận", len(T.doc_dong_ghi([s, m, dict(m, khoa=K2)])), 3)
	sai = [None, [], ["x"], [dict(s, o="huy")], [dict(s, so=-1)], [dict(s, so=1.5)], [dict(m, so=0)], [dict(s, hien=None)], [dict(m, khoa="")], [dict(m, khoa="giay:x' or 1")], [s, s], [m, m], [dict(s, ma="")]]
	la("Bếp làm về 0 thì nhận", T.doc_dong_ghi([dict(s, so=0, hong=0, hien=5)])[0]["so"], 0)
	la("từ chối", [_hong(x) for x in sai], [True] * len(sai))


def _kho():
	ngay = "2026-08-15"
	nay = BangLuu(ngay=ngay, dong=[_tao_dong(ma_hang=A, sx=0), _tao_dong(ma_hang=B, sx=2)])
	nay.trong_csdl = Doi(dong=[DongGia(dict(d)) for d in nay.dong])
	cua = CuaGia(**{"KB-" + ngay: nay})
	cua.btp = Doi(dong=[DongGia(ma_hang=m, ten_banh=t, hinh="", so_btp=10, so_decor=10, decor_da_lam=0, so_refill=0, refill_tu=None, refill_den=None)
		for m, t in ((A, "Bánh A"), (B, "Bánh B"), (C, "Bánh C"))], cap_nhat_luc=None)
	return nay, cua


def _ghi(nay, cua, dong, sx=True, bep=True):
	with cua, BangBTP(cua.btp.dong) as b:
		b.nhat_ky = nay.__dict__.setdefault("nk_chung", [])
		co = lambda dt_, loc=None, *a, **k: loc in cua.bang  # noqa: E731

		def lay(dt_, loc=None, o=None, **k):
			if dt_ != btp.DT_NK:
				return None
			assert k.get("for_update"), "đọc nhật ký sau khoá phải đọc có khoá"
			ds = [i for i, r in enumerate(b.nhat_ky) if all(r.get(x) == y for x, y in loc.items())]
			return "nk-%d" % ds[-1] if ds else None
		with um.patch.object(btp, "_duoc_sua_btp", lambda: bep), um.patch.object(G.quyen_kiem_banh, "phien_sua_bep_lam", lambda: sx), \
				um.patch.object(frappe.db, "exists", co), um.patch.object(frappe.db, "get_value", lay):
			return G.ghi("2026-08-15", json.dumps(dong))


def _o(cua, ma):
	return [x["so_btp"] for x in cua.btp.dong if x["ma_hang"] == ma][0]


@ca("v1249 ghi: Bếp làm trừ vỏ, cái hỏng sang Huỷ; phiếu cân mẻ cộng BTP đúng một lần dù bấm lại")
def _ghi_that():
	nay, cua = _kho()
	ds = [{"o": "sx", "ma": A, "so": 4, "hong": 1, "hien": 0}, {"o": "btp", "ma": A, "so": 19, "khoa": K1}]
	la("ghi hai món", _ghi(nay, cua, ds), {"xong": 2, "bo": []})
	d = nay.dong[0]
	la("Bếp làm 5, Huỷ 1, bán được 4", (d.sx, d.huy, d.co_the_ban), (5, 1, 4))
	la("vỏ 10 trừ 5 cộng 19", _o(cua, A), 24)
	r = _ghi(nay, cua, ds)
	la("bấm lại: không món nào ghi thêm", (r["xong"], len(r["bo"]), _o(cua, A), d.sx, d.huy), (0, 2, 24, 5, 1))
	la("nhật ký mang khoá ảnh và lý do", [(x["chenh"], x["nguon"]) for x in nay.nk_chung if x["ly_do"] == "giay_bep"], [(19, K1)])
	la("phiếu khác vẫn cộng", (_ghi(nay, cua, [dict(ds[1], khoa=K2, so=1)])["xong"], _o(cua, A)), (1, 25))


@ca("v1249 ghi: Bếp đếm lại tủ giữa lúc xem và lúc ghi thì giữ số đếm, không cộng chồng; Bếp làm sửa về 0 được")
def _dem_lai():
	nay, cua = _kho()
	nay.__dict__["nk_chung"] = nk = [{"ma_hang": A, "truong": "so_btp", "ly_do": "nhap_tay", "nguon": None, "chenh": 0}]
	me = {"o": "btp", "ma": A, "so": 4, "khoa": K1, "moc": "nk-0"}
	cua.btp.dong[0]["so_btp"] = 14
	nk.append({"ma_hang": A, "truong": "so_btp", "ly_do": "nhap_tay", "nguon": None, "chenh": 4})
	r = _ghi(nay, cua, [me])
	la("đếm lại 14: bỏ qua, giữ 14", (r["xong"], len(r["bo"]), _o(cua, A)), (0, 1, 14))
	la("xem lại với mốc mới thì cộng", (_ghi(nay, cua, [dict(me, moc="nk-1")])["xong"], _o(cua, A)), (1, 18))
	la("Bếp làm 2 về 0, vỏ trả lại", (_ghi(nay, cua, [{"o": "sx", "ma": B, "so": 0, "hien": 2}])["xong"], nay.dong[1].sx, _o(cua, B)), (1, 0, 12))
	la("số 0 cho bánh chưa có dòng: không thêm dòng", (_ghi(nay, cua, [{"o": "sx", "ma": C, "so": 0, "hien": 0}])["xong"], len(nay.dong)), (0, 2))


@ca("v1251 ghi 4 cộng 1 hỏng, sửa về 0, ghi lại: Huỷ không cộng hai lần; quầy đã huỷ sẵn 1 thì giữ nguyên và nói rõ")
def _huy_mot_lan():
	nay, cua = _kho()
	d, s = nay.dong[0], {"o": "sx", "ma": A, "so": 4, "hong": 1, "hien": 0}
	for x in (s, dict(s, so=0, hong=0, hien=5)):
		_ghi(nay, cua, [x])
	la("về 0", (d.sx, d.huy), (0, 1))
	x = T.ghep({"to": [_lenh({"stt": 1, "ten": "Hoa Trà 12", "so": 4, "hong": 1})]}, BANH, [K1, K2], NAY, NAY)["dong"][0]
	y = T.soat_sx(x, 0, 1)
	la("xem lại: không tích sẵn, có nhắc", (y["chac"], len(y["nhac"]), y["huy"]), (0, 1, 1))
	r = _ghi(nay, cua, [s])
	la("ghi lại: Huỷ vẫn 1, bán được 4", (r["xong"], len(r["bo"]), d.sx, d.huy, d.co_the_ban), (1, 1, 5, 1, 4))
	nay.dong[1].huy, nay.dong[1].sx = 1, 0
	r = _ghi(nay, cua, [dict(s, ma=B)])
	la("quầy đã huỷ 1: giữ nguyên, báo xem lại", (nay.dong[1].sx, nay.dong[1].huy, "chưa cộng 1 cái hỏng" in r["bo"][0]["chu"]), (5, 1, True))


@ca("v1249 ghi: số vừa bị người khác đổi thì giữ; bánh chưa có dòng hôm nay thì tự thêm; thay số cũ không đụng Huỷ")
def _tranh():
	nay, cua = _kho()
	r = _ghi(nay, cua, [{"o": "sx", "ma": B, "so": 7, "hien": 0}, {"o": "sx", "ma": C, "so": 3, "hien": 0}, {"o": "sx", "ma": "BAWC99999", "so": 3, "hien": 0}])
	la("chỉ C được ghi", (r["xong"], [x["ma"] for x in r["bo"]], nay.dong[1].sx), (1, [B, "BAWC99999"], 2))
	la("dòng mới có tên và số", [(x.ma_hang, x.ten_banh, x.sx) for x in nay.dong[2:]], [(C, "Bánh C", 3)])
	la("vỏ của C bớt 3, B giữ nguyên", (_o(cua, C), _o(cua, B)), (7, 10))
	_ghi(nay, cua, [{"o": "sx", "ma": B, "so": 5, "hong": 1, "hien": 2}])
	la("thay 2 bằng 6, Huỷ giữ nguyên", (nay.dong[1].sx, nay.dong[1].huy or 0), (6, 0))


@ca("v1249 quyền từng ô như cũ: Bếp không ghi Bếp làm, Sales không ghi BTP sẵn, và bị chặn thì không số nào vào")
def _quyen():
	nay, cua = _kho()
	ds = [{"o": "sx", "ma": A, "so": 4, "hien": 0}, {"o": "btp", "ma": A, "so": 19, "khoa": K1}]
	nem("Bếp gửi kèm Bếp làm", lambda: _ghi(nay, cua, ds, sx=False))
	nem("Sales gửi kèm BTP", lambda: _ghi(nay, cua, ds, bep=False))
	la("không số nào đổi", (nay.dong[0].sx, _o(cua, A)), (0, 10))
	nay.tinh_trang = "Da chot"
	nem("đã chốt", lambda: _ghi(nay, cua, ds))
	la("bảng đã chốt giữ nguyên", (nay.dong[0].sx, _o(cua, A)), (0, 10))


@ca("v1249 màn: chụp, xem, tích, ghi chạy thật trong node")
def _man():
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/giay_bep_1249.js")], capture_output=True, text=True, timeout=60)
	dung("ca node đạt\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
