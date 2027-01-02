# -*- coding: utf-8 -*-
"""Ca kiểm v1412: máy ghi kho bánh Pastry theo Sổ lệnh bếp chụp. Tên, số đều giả."""

from datetime import date, datetime

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import sx_theo_giay_thuan as T  # noqa: E402
from vagabond import tin_hao_hut as th  # noqa: E402

BANH = [{"ma": "BATH00001", "ten": "Bánh Mơ Xanh"}, {"ma": "BATH00002", "ten": "Bánh Ổ Sen Vàng, size 12cm"}]
D = date(2027, 1, 5)


def _to(dong, ngay="05/01", **k):
	return dict({"loai": "so_lenh", "ngay": ngay, "can_cho": "06/01", "anh": 1, "dong": dong}, **k)


def _dong(so=7, giao=None, ma="BATH00001", ten="Bánh Mơ Xanh", hong=0, **k):
	d = dict({"stt": 1 if ma == "BATH00001" else 2, "ma": ma, "ten": ten, "so": so, "hong": hong}, **k)
	if giao is not None:
		d["giao"] = giao
	return d


def _luot(to, gio=18, ngay=5):
	return {"luc": datetime(2027, 1, ngay, gio), "to": to, "banh": BANH, "khoa": ["giay:%016d" % 1]}


@ca("v1412 tờ ghi làm 7, giao D1 5, Sales 1: đọc đúng theo ngày LÀM, không theo ngày cần bánh")
def _doc():
	x = T.gop([_luot([_to([_dong(7, {"D1": 5, "SALES": 1})])])], D)
	la("dòng rõ", (x["BATH00001"]["so"], x["BATH00001"]["giao"], x["BATH00001"]["nhac"]), (7, {"D1": 5, "SALES": 1}, []))
	la("ngày cần bánh không phải ngày làm", T.gop([_luot([_to([_dong(7, {"D1": 5})])])], date(2027, 1, 6)), {})


@ca("v1412 dòng chưa chắc thì không được ghi: chưa ghi giao, số giao mờ, nơi lạ, số làm mờ, tên khác bánh")
def _mo():
	for ten, d in {"tờ cũ không có ô giao": _dong(7), "giao mờ": _dong(7, {"D1": None}), "một nơi rõ, một nơi mờ": _dong(7, {"D1": None, "SALES": 1}), "nơi lạ": _dong(7, {"Q7": 3}), "giao không phải bảng": _dong(7, [3]),
			"số làm mờ": _dong(None, {"D1": 5}), "hỏng mờ": _dong(7, {"D1": 5}, hong=None), "tên khác": _dong(7, {"D1": 5}, ten="Bánh Ổ Sen Vàng size 12")}.items():
		x = T.gop([_luot([_to([d])])], D)
		dung("%s: %r" % (ten, x), x["BATH00001"]["nhac"])
	la("giao 0 ghi rõ là rõ", T.gop([_luot([_to([_dong(7, {"D1": 0})])])], D)["BATH00001"]["nhac"], [])


@ca("v1412 chụp lại tờ đã ghi thêm: lấy lần sau. Số nhỏ đi hoặc nơi khác: để người xem, và giữ nguyên nghi vấn ở lần thứ ba")
def _chup_lai():
	a, b = _luot([_to([_dong(7, {"D1": 5})])], 15), _luot([_to([_dong(9, {"D1": 5, "SALES": 2})])], 20)
	x = T.gop([a, b], D)["BATH00001"]
	la("lần sau thay lần trước, không cộng", (x["so"], x["giao"], x["nhac"]), (9, {"D1": 5, "SALES": 2}, []))
	dung("số nhỏ đi", T.gop([b, a], D)["BATH00001"]["nhac"])
	c = _luot([_to([_dong(10, {"SALES": 10})])], 21)
	dung("hai tờ hai nơi", T.gop([a, c], D)["BATH00001"]["nhac"])
	dung("làm như cũ mà giao ít đi", T.gop([a, _luot([_to([_dong(7, {"D1": 4, "SALES": 3})])], 21)], D)["BATH00001"]["nhac"])
	dung("giao như cũ mà làm ít đi", T.gop([a, _luot([_to([_dong(6, {"D1": 5})])], 21)], D)["BATH00001"]["nhac"])
	dung("lần ba", T.gop([b, a, b], D)["BATH00001"]["nhac"])
	mo = _luot([_to([_dong(7, {"D1": None})])], 14)
	la("lần đầu mờ, chụp lại rõ: dùng được", T.gop([mo, a], D)["BATH00001"]["nhac"], [])
	la("hai tờ trong cùng lượt thì cộng", T.gop([_luot([_to([_dong(7, {"D1": 5})]), _to([_dong(2, {"SALES": 2})])])], D)["BATH00001"]["giao"], {"D1": 5, "SALES": 2})
	la("cùng nơi cũng cộng", T.gop([_luot([_to([_dong(7, {"D1": 5})]), _to([_dong(2, {"D1": 2})])])], D)["BATH00001"]["giao"], {"D1": 7})


@ca("v1412 tờ không ghi ngày: gửi chiều là của hôm đó, gửi sáng thì không đoán; ngày chưa tới, tờ quá muộn đều nêu ra")
def _ngay():
	t = _to([_dong(7, {"D1": 5})], ngay=None)
	la("chiều", T.ngay_lam(t, datetime(2027, 1, 5, 18)), D)
	la("sáng", T.ngay_lam(t, datetime(2027, 1, 5, 9)), None)
	la("chữ không đọc ra ngày", T.ngay_lam(_to([], ngay="mai"), datetime(2027, 1, 5, 18)), None)
	la("ngày chưa tới", T.ngay_lam(_to([], ngay="06/01"), datetime(2027, 1, 5, 18)), None)
	la("qua giao thừa", T.ngay_lam(_to([], ngay="31/12"), datetime(2027, 1, 1, 9)), date(2026, 12, 31))
	la("tờ sáng", T.to_hong([_luot([t], 9)], D, date(2027, 1, 4)), [T.LD_NGAY])
	la("tờ ba ngày trước", T.to_hong([_luot([_to([_dong()], ngay="02/01")])], D, date(2027, 1, 4)), [T.LD_TRE % "02/01"])
	la("tờ của Baker không đi đường này", T.to_hong([_luot([dict(t, bep="Baker")], 9)], D, date(2027, 1, 4)), [])
	la("tờ hôm qua còn kịp", T.to_hong([_luot([_to([_dong()], ngay="04/01")])], D, date(2027, 1, 4)), [])


@ca("v1412 chỉ ghi phần sổ còn thiếu: phiếu tay, phiếu máy đã có trong ngày thì bớt ra, không bao giờ âm")
def _khong_hai_lan():
	la("chưa có gì", T.con_lam(12, 0), 12)
	la("đã có 5", T.con_lam(12, 5), 7)
	la("đủ", T.con_lam(12, 12), 0)
	la("dư", T.con_lam(12, 15), 0)
	la("D1 đã nhận 3 trong 5", T.chia_giao({"D1": 5, "SALES": 4}, {"D1": 3}, 7), ({"D1": 2, "SALES": 4}, {}))
	la("kho bếp chỉ còn 3", T.chia_giao({"D1": 5, "SALES": 4}, {"D1": 3}, 3), ({"D1": 2, "SALES": 1}, {"SALES": 3}))
	la("kho bếp âm", T.chia_giao({"D1": 5}, {}, -2), ({}, {"D1": 5}))


@ca("v1412 dòng lệch: giao nhiều hơn làm, sổ nhiều hơn tờ, nơi nhận nhiều hơn tờ; khớp thì không có dòng nào")
def _lech():
	x = {"so": 7, "giao": {"D1": 5, "SALES": 2}}
	la("khớp", T.lech_giay(x, 7, {"D1": 5}), [])
	la("giao 9 làm 7", [s for s, _ in T.lech_giay({"so": 7, "giao": {"D1": 9}}, 0, {})], [2])
	la("sổ 10 tờ 7", [s for s, _ in T.lech_giay(x, 10, {})], [3])
	la("D1 sổ 6 tờ 5", T.lech_giay(x, 7, {"D1": 6}), [(1, "D1 đã nhận 6 trên sổ, tờ ghi giao 5")])


@ca("v1412 BC18 và bản tin nêu dòng lệch của Sổ lệnh, bánh chuyển theo tờ không bị gọi là nguyên liệu")
def _bao_cao():
	may = {"da": [], "chua": [], "giay": [{"ma": "B1", "ten": "Bánh Mơ Xanh", "sl": 1, "dvt": "Cái", "ly_do": "bếp giao 7, Kho D1 đếm 6"},
			{"ma": "", "ten": "", "sl": 1, "dvt": "", "ly_do": T.LD_NGAY}],
		"chuyen": [{"ma": "B1", "ten": "Bánh Mơ Xanh", "sl": 7, "dvt": "Cái", "tu": "A", "den": "B", "phieu": 1, "banh": 1}]}
	d = th.dong_bao_cao({"may": may}, "2027-01-05")
	la("dòng lệch", [(x["chi_tiet"], x["so"]) for x in d if x["muc"] == th.MUC_GIAY], [("Bánh Mơ Xanh", 1.0), ("Cả tờ", None)])
	la("mục chuyển", [x["muc"] for x in d if x["so"] == 7.0], [th.MUC_GIAY_CHUYEN])
	tin = th.soan("2027-01-04", "2027-01-10", None, None, [], [], [], 0, 0, may=th.may_ghi_gon(may))
	dung("tin nêu lệch", "Sổ lệnh bếp Pastry có 2 dòng lệch" in tin)
	dung("không gọi bánh là nguyên liệu", "tự chuyển nguyên liệu" not in tin)
