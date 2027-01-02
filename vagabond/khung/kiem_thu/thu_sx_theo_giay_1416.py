# -*- coding: utf-8 -*-
"""Ca kiểm v1416: máy ghi kho bánh Pastry theo Sổ lệnh bếp chụp. Tên, số đều giả."""

from datetime import date, datetime

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import may_ghi_sx as M  # noqa: E402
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


@ca("v1416 tờ ghi làm 7, giao D1 5, Sales 1: đọc đúng theo ngày LÀM, không theo ngày cần bánh")
def _doc():
	x = T.gop([_luot([_to([_dong(7, {"D1": 5, "SALES": 1})])])], D)
	la("dòng rõ", (x["BATH00001"]["so"], x["BATH00001"]["giao"], x["BATH00001"]["nhac"]), (7, {"D1": 5, "SALES": 1}, []))
	la("ngày cần bánh không phải ngày làm", T.gop([_luot([_to([_dong(7, {"D1": 5})])])], date(2027, 1, 6)), {})


@ca("v1416 dòng chưa chắc thì không được ghi: chưa ghi giao, số giao mờ, nơi lạ, số làm mờ, tên khác bánh")
def _mo():
	for ten, d in {"tờ cũ không có ô giao": _dong(7), "giao mờ": _dong(7, {"D1": None}), "một nơi rõ, một nơi mờ": _dong(7, {"D1": None, "SALES": 1}), "nơi lạ": _dong(7, {"Q7": 3}), "giao không phải bảng": _dong(7, [3]),
			"số làm mờ": _dong(None, {"D1": 5}), "hỏng mờ": _dong(7, {"D1": 5}, hong=None), "tên khác": _dong(7, {"D1": 5}, ten="Bánh Ổ Sen Vàng size 12")}.items():
		x = T.gop([_luot([_to([d])])], D)
		dung("%s: %r" % (ten, x), x["BATH00001"]["nhac"])
	la("giao 0 ghi rõ là rõ", T.gop([_luot([_to([_dong(7, {"D1": 0})])])], D)["BATH00001"]["nhac"], [])


@ca("v1416 chụp lại tờ đã ghi thêm: lấy lần sau. Số nhỏ đi hoặc nơi khác: để người xem, và giữ nguyên nghi vấn ở lần thứ ba")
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


@ca("v1416 tờ không ghi ngày: gửi chiều là của hôm đó, gửi sáng thì không đoán; ngày chưa tới, tờ quá muộn đều nêu ra")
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


@ca("v1416 chỉ ghi phần sổ còn thiếu: phiếu tay, phiếu máy đã có trong ngày thì bớt ra, không bao giờ âm")
def _khong_hai_lan():
	la("chưa có gì", T.con_lam(12, 0), 12)
	la("đã có 5", T.con_lam(12, 5), 7)
	la("đủ", T.con_lam(12, 12), 0)
	la("dư", T.con_lam(12, 15), 0)
	la("D1 đã nhận 3 trong 5", T.chia_giao({"D1": 5, "SALES": 4}, {"D1": 3}, 7), ({"D1": 2, "SALES": 4}, {}))
	la("kho bếp chỉ còn 3", T.chia_giao({"D1": 5, "SALES": 4}, {"D1": 3}, 3), ({"D1": 2, "SALES": 1}, {"SALES": 3}))
	la("kho bếp âm", T.chia_giao({"D1": 5}, {}, -2), ({}, {"D1": 5}))


@ca("v1416 dòng lệch: giao nhiều hơn làm, sổ nhiều hơn tờ, nơi nhận nhiều hơn tờ; khớp thì không có dòng nào")
def _lech():
	x = {"so": 7, "giao": {"D1": 5, "SALES": 2}}
	la("khớp", T.lech_giay(x, 7, {"D1": 5}), [])
	la("giao 9 làm 7", [s for s, _ in T.lech_giay({"so": 7, "giao": {"D1": 9}}, 0, {})], [2])
	la("sổ 10 tờ 7", [s for s, _ in T.lech_giay(x, 10, {})], [3])
	la("D1 sổ 6 tờ 5", T.lech_giay(x, 7, {"D1": 6}), [(1, "D1 đã nhận 6 trên sổ, tờ ghi giao 5")])


def _la_ngay(x):
	return x if isinstance(x, date) else date.fromisoformat(str(x)[:10])


def _ke_hoach(nay, dem, dau=None, vao=None, to=None):
	"""Số máy sẽ ghi đêm `nay`, không hoá đơn. dau: dấu đã ghi theo tờ của các đêm trước; to: ghi theo tờ đêm nay."""
	from datetime import timedelta
	from unittest.mock import patch
	from vagabond import tru_kho_bu as tb
	with patch.object(M, "_hoa_don", lambda *a: []), patch.object(M, "_la_banh", lambda ds: set(ds)), patch.object(M, "_ton_moi_kho", lambda ds: {}), \
			patch.object(M, "_kho_kiem_banh", lambda: "S"), patch.object(tb, "tat_ca_kho_diem", lambda: {"S"}), patch.object(M, "nowdate", lambda: nay), \
			patch.object(M, "getdate", _la_ngay), patch.object(frappe.utils, "add_days", lambda n, so: _la_ngay(n) + timedelta(days=so), create=True), \
			patch.object(M, "_luc", lambda n, g: datetime.combine(_la_ngay(n), datetime.min.time())), patch.object(M, "_da_vao", lambda *a: vao or {}), \
			patch.object(M, "_da_ghi_theo_to", lambda ds, tu: {m: {n for n in v if n >= str(tu)} for m, v in (dau or {}).items()}):
		return M.ke_hoach("2027-01-01", chi_hd=[], dem=dem, theo_giay=to)["lam"]


@ca("v1416 tờ ngày 04 đã nhập 7, Kiểm bánh ghi 8 vì gồm bánh hỏng: đêm đó, đêm thứ ba và tới khi hết bảy ngày đều không nhập thêm; ngày thiếu tờ vẫn ghi đủ 9")
def _kiem_banh_theo_ngay():
	dau, vao = {"B": {"2027-01-04"}}, {"B": {"2027-01-04": 7}}
	la("đêm vừa ghi theo tờ", _ke_hoach("2027-01-04", {"B": {"2027-01-04": 8}}, {}, vao, dau), {})
	for nay in ("2027-01-05", "2027-01-06", "2027-01-10", "2027-01-11"):
		la("đêm %s" % nay, _ke_hoach(nay, {"B": {"2027-01-04": 8}}, dau, vao), {})
	la("hôm sau thiếu tờ", _ke_hoach("2027-01-05", {"B": {"2027-01-04": 8, "2027-01-05": 9}}, dau, vao), {("B", "S"): 9})
	la("tờ nhập nhiều hơn Kiểm bánh không lấn sang ngày sau", _ke_hoach("2027-01-05", {"B": {"2027-01-04": 5, "2027-01-05": 9}}, dau, vao), {("B", "S"): 9})
	la("không có tờ: như cũ", _ke_hoach("2027-01-06", {"B": {"2027-01-04": 8}}, {}, vao), {("B", "S"): 1})


def _chay_to(tu, ghi=lambda *a: "NK1", da_lam=None, lam=None, dem=None, chan="", giao=None):
	from types import SimpleNamespace as NS
	from unittest.mock import patch
	from vagabond import moc_dem, nhat_ky_dong_bo as nk, sx_theo_giay as G
	with patch.object(G.frappe, "db", NS(exists=lambda *a, **k: 1)), patch.object(G, "_da_ghi", lambda *a: (da_lam or {}, {})), patch.object(G, "_ton", lambda *a: 0), \
			patch.object(moc_dem, "cac_lan_dem", lambda *a: dem or {}), patch.object(G, "getdate", _la_ngay), patch.object(M, "_da_ghi_theo_to", lambda *a: {}), \
			patch.object(M, "_luc", lambda n, g: datetime(n.year, n.month, n.day)), patch.object(nk, "ghi", ghi), patch.object(M, "_lam_mot_banh", lam or (lambda *a: 1 / 0)), \
			patch.object(G.frappe, "flags", {}), patch.object(G, "_chan_thu", lambda *a: chan):
		return G.chay("2027-01-05", False, {"cac": [_luot([_to([_dong(7, {"D1": 0} if giao is None else giao)])])], "kho_bep": "K", "noi": {"D1": "K1"}, "tu": tu, "bep_cua": lambda m: "pastry"})


@ca("v1416 dấu đã ghi theo tờ: lưu trước khi ghi kho, lưu cả khi Khải đã bấm đủ; không lưu được, chạy thử, bánh đã kiểm kê thì không ghi và không nhận là đã ghi")
def _dau():
	viec = []
	ghi, lam = lambda *a: viec.append(a[:4]) or "NK1", lambda ma, kho, so, *a: viec.append(("lam", so)) or (so, "", {})
	r = _chay_to("2027-01-01", ghi, lam=lam)
	la("lưu dấu rồi mới ghi", (viec, r["lam"], r["ro"]), ([(M.NHIP, "2027-01-05", M.DAU_GIAY, "BATH00001"), ("lam", 7)], {"BATH00001": 7}, {"BATH00001": {"2027-01-05"}}))
	viec.clear()
	la("bấm tay đủ rồi", (_chay_to("2027-01-01", ghi, {"BATH00001": 7})["ro"], len(viec)), ({"BATH00001": {"2027-01-05"}}, 1))
	r = _chay_to("2027-01-01", lambda *a: None)
	la("không lưu được dấu", (r["lam"], r["ro"], len(r["lech"])), ({}, {}, 1))
	viec.clear()
	for tu in ("2027-01-07", None):
		r = _chay_to(tu, ghi)
		la("chạy thử, ngày bắt đầu %s" % tu, (r["lam"], r["phieu"], r["ro"], viec, r["lech"][("BATH00001", "")][1]),
			({}, [], {}, [], "chạy thử: theo tờ cần nhập thêm 7; chưa kiểm nguyên liệu có đủ không"))
	la("chạy thử có chỗ chặn", _chay_to(None, ghi, chan="thiếu công thức")["lech"][("BATH00001", "")][1], "chạy thử: theo tờ cần nhập thêm 7; sẽ chưa ghi được vì thiếu công thức")
	la("chạy thử, tờ chưa ghi giao", _chay_to(None, ghi, giao={})["lech"], {("", ""): (1, "chạy thử: %s" % T.LD_CHUA_GIAO)})
	la("câu chạy thử khi sổ đã có bánh, chỉ thiếu chuyển", T.cau_thu(0, {"D1": 3, "SALES": 0}), "chạy thử: theo tờ cần nhập thêm 0, chuyển D1 3; bánh đã có trên sổ")
	la("đã kiểm kê", (_chay_to("2027-01-01", ghi, dem={("BATH00001", "K"): ["x"]})["ro"], viec), ({}, []))


@ca("v1416 chỉ báo bán vượt khi hoá đơn của đúng ngày có tờ cần thêm bánh; làm thêm theo Kiểm bánh hay cho hoá đơn ngày khác thì không báo")
def _ban_vuot():
	from vagabond import sx_theo_giay as G
	a, b = (datetime(2027, 1, 4, 10), "HD1"), (datetime(2027, 1, 5, 10), "HD2")
	for ten, lam, mong in (("Kiểm bánh", {"": 9}, {}), ("hoá đơn hôm sau", {"HD2": 2}, {}), ("hoá đơn đúng ngày, hai kho", {"HD1": 2, "HD2": 1, "": 4}, {("B", ""): (3, "bán nhiều hơn số bếp ghi, máy nhập thêm 3 theo số bán")})):
		kq = {"ro": {"B": {"2027-01-04"}}, "lech": {}}
		G.them_lech_ban(kq, {("B", "S"): lam, ("B", "K1"): {"HD1": 1} if mong else {}}, {("B", "S"): [(a, 2), (b, 1), ((datetime(2027, 1, 4, 23), ""), 9)], ("B", "K1"): [(a, 1)]})
		la(ten, kq["lech"], mong)
	la("phần theo tờ hỏng", G.them_lech_ban({"lech": {}}, {("B", "S"): {"HD1": 1}}, {}), None)


@ca("v1416 BC18 và bản tin nêu dòng lệch của Sổ lệnh, bánh chuyển theo tờ không bị gọi là nguyên liệu")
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
