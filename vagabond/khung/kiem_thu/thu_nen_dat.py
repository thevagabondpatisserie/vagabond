"""Nên đặt thêm bao nhiêu hộp, cup bánh mùa (anh Việt chọn 30/12/2026: đặt vượt chỉ nhắc, không chặn).

Số trong ca đều là giả. Chỗ dễ sai: trừ bánh đã bán hai lần khi kho vừa đếm, cộng hai lần đơn nằm ở hai mùa,
tin tồn trên sổ của kho bán (hộp không bị trừ khi bán), đặt hàng về sau khi hết mùa, lỗi tính làm kẹt đơn mua.
"""

import datetime as dt
import unittest.mock as um

from vagabond.khung.kiem_thu import thu_ma_trung_992  # noqa: F401
from vagabond import bao_bi, ke_hoach_mua, kiem_ke
from vagabond import nen_dat as nd
from vagabond.khung.kiem_thu.nen import ca, dung, la

NAY = dt.date(2026, 12, 20)
MUA = ("2026-12-01", "2026-12-31")
GOC = "Kho gốc giả"


def _n(i, chot=0, cho=0):
	return {NAY + dt.timedelta(days=i): {"chot": chot, "cho": cho}}


def _luc(i, gio=9):
	return dt.datetime.combine(NAY + dt.timedelta(days=i), dt.time(gio))


@ca("nên đặt: một ngày nằm trong hai mùa thì đơn không bị cộng hai lần, đơn quầy và đơn chờ chốt vẫn tính")
def _lich():
	d = {"ma_hang": "B", "ngay": "2026-12-25"}
	la("hai mùa", nd.gop_lich([dict(d, mua="Noel", so_luong=5, don_khac=2, cho_chot=1), dict(d, mua="Tet", so_luong=5, don_khac=0, cho_chot=1)]),
		{"B": {dt.date(2026, 12, 25): {"chot": 7, "cho": 1}}})
	la("bánh trong hộp quà", nd.cong_trong_hop({"B": _n(1, 3), ("B", "HOP"): _n(1, 8, 4)}, "B", ["HOP"]), _n(1, 11, 4))
	q = {"ma_hang": "QUA", "so_luong": 2, "don_khac": 1, "cho_chot": 1}
	hop = {"B": {"QUA": {"cũ": 6.0, "nay": 4.0}}, "C": {"QUA": {"cũ": 1.0}}}
	la("định mức theo mùa của chính dòng lịch", nd.gop_lich(nd.lich_ruot([dict(q, mua="cũ", ngay="2026-12-01"), dict(q, mua="nay", ngay="2026-12-25")], hop)),
		{("B", "QUA"): {dt.date(2026, 12, 1): {"chot": 18, "cho": 6}, dt.date(2026, 12, 25): {"chot": 12, "cho": 4}}, ("C", "QUA"): {dt.date(2026, 12, 1): {"chot": 3, "cho": 1}}})


@ca("nên đặt: đếm buổi sáng thì bánh giao trong ngày chưa đi, đếm buổi chiều thì đi rồi; đơn hôm nay nằm bên Cần")
def _giao():
	lich = dict(_n(-2, 10), **{})
	lich.update(_n(-1, 20)); lich.update(_n(0, 30)); lich.update(_n(1, 40))
	la("sáng, chiều, từ đầu", [nd.da_giao(lich, _luc(-1, 9), NAY), nd.da_giao(lich, _luc(-1, 14), NAY), nd.da_giao(lich, dt.date(2026, 12, 1), NAY)], [20, 0, 30])


@ca("nên đặt: cần tới hết mùa theo dự bán, nhịp bán, đơn đã đặt; chưa có gì thì không đoán")
def _can():
	deu = {}
	for i in range(-19, 0):
		deu.update(_n(i, 10))
	la("nửa sau mùa, nhịp 10 một ngày còn 12 ngày thấp hơn dự bán còn lại", nd.can_banh(deu, MUA, 500, NAY), {"so": 120.0, "dat": 0, "cach": "nhip"})
	la("dự bán còn ít hơn nhịp", nd.can_banh(deu, MUA, 250, NAY)["so"], 60.0)
	la("đã bán quá dự bán thì theo nhịp, không ra 0", nd.can_banh(deu, MUA, 190, NAY)["so"], 120.0)
	la("nửa đầu mùa tin dự bán", nd.can_banh(_n(-15, 5), MUA, 300, dt.date(2026, 12, 8))["so"], 295.0)
	la("khách đặt nhiều hơn dự kiến", nd.can_banh(dict(deu, **{}) | _n(3, 200, 10), MUA, 250, NAY), {"so": 210, "dat": 210, "cach": "du_ban"})
	la("chưa nhập dự bán", nd.can_banh(deu, MUA, None, NAY)["cach"], "nhip")
	la("chưa có gì", (nd.can_banh({}, MUA, None, NAY), nd.can_banh({}, MUA, 0, NAY)["so"]), (None, 0.0))
	la("chưa tới mùa", nd.can_banh({}, ("2027-01-10", "2027-02-10"), 80, NAY)["so"], 80.0)
	la("phần cần sau ngày hàng về", (nd.can_banh(deu, MUA, 500, NAY, "2026-12-29")["so"], nd.can_banh(deu, MUA, 500, NAY, "2027-01-02")["so"]), (30.0, 0.0))


@ca("nên đặt CỔNG CHẶN: bánh mùa vừa hết bán tiếp sang mùa sau thì không lấy nhịp dịp cao điểm nhân tới hết mùa; hết mùa thì không nên đặt thêm")
def _ca_keo_sang():
	import frappe

	D, NAY2 = frappe._dict, dt.date(2026, 12, 31)
	TET = ("2026-12-25", "2027-02-01")
	lich = {NAY2 - dt.timedelta(days=i): {"chot": 40, "cho": 0} for i in range(1, 8)} | {NAY2: {"chot": 2, "cho": 0}, dt.date(2027, 1, 5): {"chot": 0, "cho": 3}}
	la("chưa nhập dự bán, hay nhập 0: chỉ đơn đã đặt", [nd.can_banh(lich, TET, x, NAY2, None, True) for x in (None, 0)], [{"so": 5, "dat": 5, "cach": "keo_sang"}] * 2)
	la("sau ngày hàng về chỉ còn đơn sau ngày đó", nd.can_banh(lich, TET, None, NAY2, "2027-01-03", True)["so"], 3)
	la("nhập dự bán thì theo dự bán; bánh của chính mùa này vẫn theo nhịp", [nd.can_banh(lich, TET, *x)["cach"] for x in ((400, NAY2, None, True), (None, NAY2))], ["du_ban", "nhip"])

	noel = D(name="N", ten_mua="Giáng sinh 2026", den_ngay="2026-12-24")
	mua, dong = {"T": D(name="T", ten_mua="Tết 2027", tu_ngay=TET[0], den_ngay=TET[1])}, [D(parent="T", ma_hang="B")]
	r = D(name="CUP", item_name="Cup giả", stock_uom="Cái", lead_time_days=0)
	d = nd._mot_ma(r, {"banh": {"B": 1.0}, "nguon": "cong_thuc"}, {GOC: _kho(1, (dt.datetime(2026, 12, 30, 22), 1))}, {"B": lich}, {"B": {}}, dong, mua, {}, {}, [], NAY2, GOC, {"B": noel})
	la("cần đúng số khách đặt", (d["can"], d["nen"], d["keo_sang"]), (5.0, 4.0, "Giáng sinh 2026"))
	r["lead_time_days"] = 3
	la("hàng 3 ngày mới về thì chỉ đặt cho đơn sau ngày đó", nd._mot_ma(r, {"banh": {"B": 1.0}, "nguon": "khai"}, {GOC: _kho(1, (dt.datetime(2026, 12, 30, 22), 1))}, {"B": lich}, {"B": {}}, dong, mua, {}, {}, [], NAY2, GOC, {"B": noel})["nen"], 3.0)
	dung("nói rõ vì sao", "Bánh Giáng sinh 2026 bán tiếp chưa có dự bán nên chỉ tính đơn khách đã đặt." in d["giai"] and "nhịp" not in d["giai"])

	het = lambda banh, ten, nam=2026: (nd.mua_da_het(banh, ten, {"B": noel}, {("noel", 2026): noel}, nam) or {}).get("name")  # noqa: E731
	la("bánh của mùa vừa hết, đọc tên bánh, sang năm mới vẫn nhận", [het(["B"], ""), het([], "Hộp panettone nhỏ"), het([], "Túi Buche 2026"), het([], "Hộp Noel", 2027)], ["N"] * 4)
	la("còn bánh khác, tên mùa khác, dùng quanh năm", [het(["B", "C"], "Hộp panettone"), het([], "Hộp con Tết 2027"), het([], "Dây ruy băng"), het([], "Hộp panettone 2025")], [None] * 4)


def _kho(ton, dem=None, dong=()):
	return {"ton": ton, "dem": {"luc": dem[0], "so": dem[1]} if dem else None, "dong": list(dong)}


@ca("nên đặt: có thật ở mọi kho, không tin tồn ảo của kho bán, không trừ bánh đã bán hai lần")
def _co():
	giao = lambda ngay: (lambda tu: 100 if tu is None else ngay.get(tu, -1))  # noqa: E731
	# Nhận 300 ở kho gốc, chuyển 250 sang kho bán, bán 100 bánh: sổ kho bán vẫn 250.
	goc = [(_luc(-15), 300, ""), (_luc(-14), -250, "")]
	kho = {GOC: _kho(50, None, goc), "Bán": _kho(250, None, [(_luc(-14), 250, "")])}
	la("chưa đếm: đã nhận trừ đã bán", nd.co_trong_kho(kho, giao({}), GOC), (200.0, None))
	kho["Bán"]["dem"] = {"luc": _luc(-1), "so": 130}
	kho["Bán"]["dong"].append((_luc(0), 20, ""))
	kho[GOC]["ton"] = 30
	la("đếm hôm qua, sau đó chuyển thêm 20, bán thêm 8", nd.co_trong_kho(kho, giao({_luc(-1): 8}), GOC), (30 + 130 + 20 - 8, _luc(-1)))
	# Kho gốc đếm được 40 dù sổ ghi 30.
	kho[GOC]["dem"] = {"luc": _luc(-1), "so": 40}
	la("kho gốc cũng đếm", nd.co_trong_kho(kho, giao({_luc(-1): 8}), GOC)[0], 182.0)
	# Cup: bếp dùng cho bánh thì sổ bếp đã trừ. Kho bán đếm 0 rời, 20 đang đựng bánh.
	cup = {"Bếp": _kho(60, (_luc(-1), 70), [(_luc(-10), 200, ""), (_luc(-5), -130, "dung"), (_luc(0), -10, "dung")]), "Bán": _kho(0, (_luc(-1), 20))}
	la("cup: làm bánh không làm mất cup, giao bánh mới mất", nd.co_trong_kho(cup, giao({_luc(-1): 15}), GOC)[0], 75.0)
	cup["Bếp"]["dem"] = None
	la("còn một kho giữ hàng chưa đếm thì không ghép số đếm", nd.co_trong_kho(cup, giao({}), GOC), (100.0, None))
	cup["Bán"]["ton"] = 5
	la("kia đã đếm và còn hàng cũng không cứu được", nd.co_trong_kho(cup, giao({_luc(-1): 15}), GOC), (100.0, None))
	cup["Bếp"]["dem"] = {"luc": _luc(-15), "so": 200}
	la("hai lần đếm cách nhau quá lâu cũng vậy", nd.co_trong_kho(cup, giao({}), GOC)[1], None)
	la("chỉ kho gốc giữ và đã đếm", nd.co_trong_kho({GOC: _kho(90, (_luc(-1), 80))}, giao({_luc(-1): 5}), GOC), (75.0, _luc(-1)))
	la("điều chỉnh kiểm kê cũ không trừ thêm lần nữa", nd.co_trong_kho({"Bán": _kho(150, None, [(_luc(-14), 250, ""), (_luc(-9), 150, "dem")])}, giao({}), GOC)[0], 150.0)
	# Codex PR 1275: A đếm 100 hôm kia, B giao 20 rồi mới đếm 80 hôm qua. Trừ cả 20 là trừ hai lần; chia theo số đếm.
	hai = {"A": _kho(120, (_luc(-2), 100)), "B": _kho(120, (_luc(-1), 80))}
	la("hai kho đếm khác ngày", [round(nd.co_trong_kho(hai, giao(g), GOC)[0], 2) for g in ({_luc(-2): 20, _luc(-1): 0}, {_luc(-2): 27, _luc(-1): 9}, {_luc(-2): 0, _luc(-1): 0})], [168.89, 161.0, 180.0])
	hai["A"] = _kho(0, (_luc(-2), 0))
	la("kho đếm trước đã hết hộp thì bánh giao giữa hai lần đếm là của kho kia", nd.co_trong_kho(hai, giao({_luc(-2): 20, _luc(-1): 5}), GOC)[0], 75.0)
	# Kho đếm trước nhận thêm hàng rồi mới giao (góp ý PR 1275): phải tính cả nhập xuất giữa hai lần đếm.
	nhap = {"A": _kho(100, (_luc(-2), 0), [(_luc(-2, 11), 100, "")]), "B": _kho(0, (_luc(-1), 0))}
	la("đếm 0, nhập 100: đã giao hết 100, giao 30, chưa giao", [nd.co_trong_kho(nhap, giao({_luc(-2): x, _luc(-1): 0}), GOC)[0] for x in (100, 30, 0)], [0.0, 70.0, 100.0])
	chuyen = {"A": _kho(0, (_luc(-2), 100), [(_luc(-2, 11), -100, "")]), "B": _kho(100, (_luc(-1), 80))}
	la("kho đếm trước chuyển hết sang kho đếm sau", nd.co_trong_kho(chuyen, giao({_luc(-2): 20, _luc(-1): 0}), GOC)[0], 80.0)
	it = {"A": _kho(10, (_luc(-2), 10)), "B": _kho(90, (_luc(-1), 90))}
	la("không trừ quá số kho đếm trước có", nd.co_trong_kho(it, giao({_luc(-2): 300, _luc(-1): 0}), GOC)[0], 90.0)
	ba = {"A": _kho(10, (_luc(-3), 10)), "B": _kho(0, (_luc(-2), 0)), "C": _kho(40, (_luc(-1), 40))}
	la("ba lần đếm: phần đã trừ ở đoạn trước không còn để trừ ở đoạn sau", round(nd.co_trong_kho(ba, giao({_luc(-3): 20, _luc(-2): 10, _luc(-1): 0}), GOC)[0], 2), 46.33)
	la("có giao giữa hai lần đếm thì báo là số ước", [nd._da_di(k, giao({_luc(-2): x, _luc(-1): 0}), True, None)[1] for k, x in ((it, 5), (it, 0), (chuyen, 20))], [True, False, False])
	la("không ra số âm", nd.co_trong_kho({"Bán": _kho(5, None, [(_luc(-2), 5, "")])}, giao({}), GOC)[0], 0.0)


@ca("nên đặt: không quá phần dùng sau ngày hàng về; vượt tính theo mức nhà in đòi khi còn cần")
def _nen():
	la("thường, đủ, về trễ, về sau mùa, lẻ", [nd.tinh_nen_dat(*x) for x in ((100, 40, 10, 90), (100, 90, 30, 90), (100, 0, 0, 25), (100, 0, 0, 0), (10.2, 0, 0, 99))],
		[50.0, 0.0, 25.0, 0.0, 11.0])
	la("vượt", [nd.la_vuot(*x) for x in ((50, 50, 0), (51, 50, 0), (100, 50, 100), (101, 50, 100), (1, 0, 100), (0, 0, 0))], [False, True, False, True, True, False])
	d = {"dvt": "Cái", "can": 60.0, "het_mua": dt.date(2027, 1, 14), "khach_dat": 12, "co": 1130.0, "dem_luc": _luc(0), "dem_boi": "Người Đếm Giả", "dang_ve": 30, "ve": dt.date(2027, 1, 20), "cach": "nhip"}
	la("câu giải thích", nd.cau_giai(d), "Còn cần 60 cái tới 14/01 (khách đã đặt 12), đang có 1.130 (đếm 09:00 20/12, Người Đếm Giả), đang về 30. Đặt hôm nay thì 20/01 mới về, đã hết mùa.")
	dung("chưa đếm thì nói là theo sổ", "theo sổ" in nd.cau_giai(dict(d, dem_luc=None)))


@ca("nên đặt: biết bao bì dùng cho bánh nào: người khai trước, rồi công thức, rồi phần cùng bộ; dùng quanh năm thì bỏ qua")
def _banh():
	khai = {"HOP": (["B1", "CU"], 0), "CUP": ([], 0), "DE": ([], 2), "LE": ([], 0), "TUI": ([], 0)}
	ct = {"CUP": {"B1": 1.0, "B2": 1.0}, "TUI": {"B1": 1.0, "QUANHNAM": 1.0}}
	ra = nd.xep_banh(["CUP", "DE", "HOP", "LE", "TUI"], khai, ct, {"CUP": "Bộ", "DE": "Bộ"}, {"B1", "B2"}, {"CUP": [], "TUI": ["QUANHNAM"]})
	la("ra", ra, {"HOP": {"banh": {"B1": 1.0}, "nguon": "khai"}, "CUP": {"banh": {"B1": 1.0, "B2": 1.0}, "nguon": "cong_thuc"},
		"DE": {"banh": {"B1": 2, "B2": 2}, "nguon": "bo", "trong_hop": ["B1", "B2"]}})
	theo_khai = nd.xep_banh(["DE", "HOP"], {"HOP": (["B1"], 0)}, {}, {"DE": "Bộ", "HOP": "Bộ"}, {"B1"}, {})
	la("phần gốc do người khai thì phần cùng bộ cũng chỉ bánh lẻ", theo_khai["DE"], {"banh": {"B1": 1.0}, "nguon": "bo", "trong_hop": []})


class _Don(dict):
	def __getattr__(self, k):
		return self.get(k)

	def set(self, k, v):
		self[k] = v


def _don(sl, ly_do=""):
	return _Don(name="DM-GIA", items=[_Don(item_code="H1", stock_qty=sl)], **{nd.O_LY_DO: ly_do})


def _kq(nen):
	return {"H1": {"ma": "H1", "ten": "Hộp <giả>", "dvt": "Cái", "chua_biet": 0, "nen": nen, "it_nhat": 0, "giai": "vì sao"}}


@ca("nên đặt: ghi sổ đơn mua giữ số, người đặt, lý do; vượt chỉ nhắc, tính hỏng thì đơn vẫn đi")
def _hook():
	tin, loi = [], []
	with um.patch.object(nd.frappe, "msgprint", lambda c, **k: tin.append(c), create=True), um.patch.object(nd.frappe, "log_error", lambda *a, **k: loi.append(a), create=True), \
			um.patch.object(nd.frappe, "get_traceback", lambda: "", create=True), um.patch.object(nd.frappe, "throw", um.Mock(side_effect=AssertionError("chặn đơn")), create=True), \
			um.patch.object(nd.frappe, "utils", um.Mock(get_fullname=lambda u: "Người Mua Giả", escape_html=lambda x: x.replace("<", "&lt;")), create=True):
		with um.patch.object(nd, "tinh", lambda *a, **k: _kq(20)):
			d = _don(78)
			nd.ghi_vet_don_mua(d)
			la("vượt, chưa lý do", (d[nd.O_AI], d["items"][0][nd.O_NEN], len(tin), "&lt;giả>" in tin[0]), ("Người Mua Giả", 20, 1, True))
			d = _don(78, "Để dành mùa sau")
			nd.ghi_vet_don_mua(d)
			la("có lý do thì không nhắc nữa", (d[nd.O_LY_DO], len(tin)), ("Để dành mùa sau", 1))
			d = _don(20, "lý do cũ còn sót")
			nd.ghi_vet_don_mua(d)
			la("sửa về đúng số thì xoá dấu vượt", (d[nd.O_LY_DO], d[nd.O_AI], len(tin)), ("", "", 1))
			d = _don(10)
			d["items"].append(_Don(item_code="H1", stock_qty=15))
			nd.ghi_vet_don_mua(d)
			la("hai dòng cùng mã thì cộng lại", (d[nd.O_AI], len(tin)), ("Người Mua Giả", 2))
		with um.patch.object(nd, "tinh", um.Mock(side_effect=RuntimeError("hỏng"))):
			nd.ghi_vet_don_mua(_don(78))
			la("tính hỏng thì ghi nhật ký, đơn vẫn đi", (len(loi), len(tin)), (1, 2))


@ca("nên đặt: chỉ mở phiếu đếm ở kho còn hàng, chưa đếm gần đây, chưa có phiếu mở")
def _dem():
	kho = {"H1": {"A": _kho(5), "B": _kho(0), "C": _kho(9, (_luc(-1), 9)), "D": _kho(9, (_luc(-2), 9)), "E": _kho(3)}, "H2": {"A": _kho(2)}}
	la("kho", nd.can_dem(kho, {("H1", "E")}, NAY), {"A": ["H1", "H2"], "D": ["H1"]})


@ca("nên đặt: phiếu đếm bao bì không khoá nhập xuất, che tồn sổ, không tự ghi sổ")
def _phieu():
	gc = kiem_ke.GHI_CHU_BAO_BI % "30/12/2026"
	la("ghi chú", (kiem_ke.la_phieu_dem_hang_ngay(gc), kiem_ke.la_dem_bao_bi(gc), kiem_ke.la_dem_bao_bi(kiem_ke.GHI_CHU_LICH % "x"), kiem_ke.la_dem_bao_bi("")), (True, True, False, False))
	la("không có dấu máy chia thì không tự vào sổ", kiem_ke.tu_ghi_so_duoc({"vgb_may_chia": 0, "ghi_chu": gc, "kho": "Kho tổng 307 - TV"}), False)


@ca("ô Dùng cho bánh: đọc danh sách, bỏ trùng, mã lạ bị chặn, không gửi thì không đụng")
def _khai():
	co = lambda ds: {"B1", "B2"}  # noqa: E731
	la("đọc", bao_bi.doc_khai({"banh": "B1, B2,B1"}, set(), co), ({bao_bi.O_BANH: "B1,B2"}, ""))
	la("danh sách, rỗng, không gửi", [bao_bi.doc_khai(v, set(), co)[0] for v in ({"banh": ["B2"]}, {"banh": ""}, {})], [{bao_bi.O_BANH: "B2"}, {bao_bi.O_BANH: ""}, {}])
	dung("mã lạ", "LA" in bao_bi.doc_khai({"banh": "B1,LA"}, set(), co)[1])


@ca("kế hoạch mua hàng: bao bì trừ tồn mọi kho, bánh thiếu hộp trong công thức được nêu tên")
def _ke_hoach():
	bc = {"ton": 5, "ton_tat_ca": 60, "cho_ve": 0}
	la("tồn", (ke_hoach_mua.dong_mua("H", 100, ke_hoach_mua.ton_bao_bi(bc), {"dvt": "Cái"})["thieu"], ke_hoach_mua.dong_mua("H", 100, bc, {"dvt": "Cái"})["thieu"], bc["ton"]), (40.0, 95.0, 5))
	la("thiếu vỏ", ke_hoach_mua.thieu_vo(["B1", "B2", "B3", "B4"], {"B1": ["CUP", "BOT"], "B2": ["CUP", "HOP"], "B4": ["TUI"]}, {"CUP": "cup giay", "HOP": "hop gia lon", "TUI": "tui giay"}), ["B1"])


@ca("nên đặt: ghép từ đầu tới cuối cho một mã, hộp trong công thức tính cả bánh nằm trong hộp quà (Codex PR 1275)")
def _ca_ma():
	import frappe

	D = frappe._dict
	mua = {"M": D(name="M", ten_mua="Mùa giả", tu_ngay="2026-12-15", den_ngay="2026-12-31")}
	dong = [D(parent="M", ma_hang="B", du_ban=100), D(parent="M", ma_hang="QUA", du_ban=10)]
	giao = {"B": _n(-1, 20), "QUA": _n(-1, 2) | _n(1, 3), ("B", "QUA"): _n(-1, 8) | _n(1, 12)}
	kho = {GOC: _kho(200, None, [(_luc(-5), 200, "")])}
	r = D(name="HOP1", item_name="Hộp giả", stock_uom="Cái", lead_time_days=2)
	ve = [{"con_lai": 7, "hen": "2026-12-24"}, {"con_lai": 9, "hen": "2027-01-20"}]
	def tinh(nguon, **them):
		d = nd._mot_ma(r, dict({"banh": {"B": 1.0}, "nguon": nguon}, **them), kho, giao, {"B": {"QUA": {"M": 4, "MÙA CŨ": 6}}}, dong, mua, {("M", "B"): 100, ("M", "QUA"): 10}, {}, ve, NAY, GOC)
		return [d[k] for k in ("can", "co", "dang_ve", "khach_dat", "nen", "chua_biet")]
	la("người khai: chỉ bánh lẻ", tinh("khai"), [80.0, 180.0, 7.0, 0.0, 0.0, 0])
	la("cup trong công thức: cộng bánh trong hộp quà", tinh("cong_thuc"), [112.0, 172.0, 7.0, 12.0, 0.0, 0])
	la("đế cùng bộ với cup ra cùng số với cup; cùng bộ với hộp khai tay thì chỉ bánh lẻ", (tinh("bo", trong_hop=["B"]), tinh("bo", trong_hop=[])), (tinh("cong_thuc"), tinh("khai")))
	# Công thức của hộp quà bung ra đã có cup của bánh bên trong: không cộng hai lần. Đế cùng bộ tính theo bánh trong hộp.
	kho[GOC] = _kho(200, None, [(_luc(-5), 200, "")])
	ca_hai = {"banh": {"B": 1.0, "QUA": 4.0}}
	la("bánh và hộp quà đều có công thức", (tinh("cong_thuc", **ca_hai), tinh("bo", banh={"B": 1.0, "QUA": 1.0}, trong_hop=["B", "QUA"])), (tinh("cong_thuc"),) * 2)
	la("hộp quà mùa này không khai ruột thì vẫn tính theo hộp", nd.banh_va_hop({"banh": {"B": 1.0, "QUA": 1.0}, "nguon": "bo", "trong_hop": ["B", "QUA"]}, {"B": {"QUA": {"MÙA CŨ": 6}}}, mua),
		({"B": 1.0, "QUA": 1.0}, {"B": [], "QUA": []}))
	la("người khai cả hai thì tính đúng hai mã đó", nd.banh_va_hop({"banh": {"B": 1.0, "QUA": 1.0}, "nguon": "khai"}, {"B": {"QUA": {"M": 4}}}, mua)[1], {"B": [], "QUA": []})
	lech = {"A": _kho(50, (_luc(-2), 50)), "C": _kho(0, (_luc(-1), 0))}
	la("câu giải thích nói số ước khi các kho đếm khác ngày", ["các kho đếm khác lúc" in nd._mot_ma(r, {"banh": {"B": 1.0}, "nguon": "khai"}, lech, {"B": x}, {}, dong, mua, {("M", "B"): 100}, {}, [], NAY, GOC)["giai"]
		for x in (_n(-2, 20), _n(-1, 20))], [True, False])
	kho[GOC] = _kho(30, (_luc(-1, 15), 30))
	la("còn ít thì ra số nên đặt", tinh("khai"), [80.0, 30.0, 7.0, 0.0, 43.0, 0])


@ca("nên đặt: bánh giao đúng ngày đếm thì không biết đi trước hay sau lúc đếm, phải nói là số ước (góp ý PR 1275)")
def _ca_ngay_dem():
	import frappe

	D = frappe._dict
	mua = {"M": D(name="M", ten_mua="Mùa giả", tu_ngay="2026-12-01", den_ngay="2026-12-31")}
	dong = [D(parent="M", ma_hang="B", du_ban=0)]
	r = D(name="HOP1", item_name="Hộp giả", stock_uom="Cái", lead_time_days=0)

	def tinh(dem, *lich):
		giao = {}
		for x in lich:
			giao.update(x)
		return nd._mot_ma(r, {"banh": {"B": 1.0}, "nguon": "khai"}, {"Bán": _kho(dem[1], dem)}, {"B": giao}, {"B": {}}, dong, mua, {}, {}, [], NAY, GOC)
	con = _n(1, 100)
	cau = "Số đang có là ước: ngày 19/12 có 20 cái đi theo bánh, chưa rõ trước hay sau lúc đếm. Nên đếm lại sau lần giao cuối trong ngày."
	for gio, so in ((13, 100), (10, 80)):
		d = tinh((_luc(-1, gio), so), _n(-1, 20), con)
		dung("đếm %s giờ, giao cùng ngày: nói rõ là số ước" % gio, d["giai"].endswith(cau))
		dung("ngày giờ không gửi về màn", "ngay_dem" not in nd._ra_man(d))
	la("đếm sáng, giao 20 cùng ngày: số vẫn ra", [tinh((_luc(-1, 10), 100), _n(-1, 20), con)[k] for k in ("co", "nen")], [80.0, 20.0])
	la("đếm trước giờ giao, sau giờ giao, ngày đếm không giao bánh: số chắc", ["là ước" in tinh(d, x, con)["giai"] for d, x in
		(((_luc(-1, 7), 100), _n(-1, 20)), ((_luc(-1, 21), 80), _n(-1, 20)), ((_luc(-1, 13), 100), _n(-2, 20)))], [False] * 3)
	dung("đếm ngay hôm nay giữa giờ giao cũng là ước", "ngày 20/12 có 5 cái" in tinh((_luc(0, 14), 100), _n(0, 5), con)["giai"])
	la("hai kho đếm hai ngày, chỉ nêu ngày có giao", nd.giao_ngay_dem([_luc(-2, 9), _luc(-1, 9), _luc(-1, 15)], lambda ng: 4 if ng == _luc(-1).date() else 0), [(_luc(-1).date(), 4.0)])


# ---------------------------------------------------- hàng dùng quanh năm


def _deu(*cap):
	from datetime import timedelta
	return {str((_luc(0, 0) - timedelta(days=n)).date()): sl for n, sl in cap}


@ca("nên đặt mọi món: mức dùng thật, xuất ít ngày thì không đoán, hôm nay và quá 90 ngày không đếm")
def _ca_dung_cham():
	from vagabond import nen_dat_deu as nu

	la("90 ngày đều", round(nu.dung_cham(_deu((5, 30), (30, 30), (60, 30), (90, 30)), NAY), 3), round(120 / 90, 3))
	la("ba ngày xuất: chưa đủ", nu.dung_cham(_deu((5, 30), (30, 30), (60, 30)), NAY), 0.0)
	la("hôm nay và ngày 91 không đếm", nu.dung_cham(_deu((0, 30), (5, 30), (30, 30), (60, 30), (91, 30)), NAY), 0.0)
	la("món mới dùng 20 ngày không bị chia cho 90", nu.dung_cham(_deu((5, 10), (10, 10), (15, 10), (20, 10)), NAY), 2.0)
	la("mới dùng vài ngày thì chia ít nhất 14 ngày", nu.dung_cham(_deu((1, 7), (2, 7), (3, 7), (4, 7)), NAY), 2.0)
	la("bốn tuần gần đây tăng thì lấy mức gần", nu.dung_cham(_deu((5, 28), (10, 28), (60, 1), (90, 1)), NAY), 2.0)


@ca("nên đặt mọi món: nguyên liệu khớp phép tồn tối thiểu, hàng khác trữ dài hơn, hạn dùng ngắn thì mua ít lại")
def _ca_tinh_mon():
	from vagabond import nen_dat_deu as nu, ton_toi_thieu as tt

	x = _deu((1, 70), (9, 70), (13, 70), (17, 70))
	for co in (0, 30, 79, 80, 500, -20):
		la("nguyên liệu, có %s" % co, nu.tinh_mon(x, NAY, True, 5, co)["nen"], tt.can_mua(co, 10.0, 5, 3, 7)[1])
	d = nu.tinh_mon(x, NAY, True, 5, 30)
	la("trần là đủ ngày mua cộng dự phòng", (d["dung"], d["tran"]), (10.0, 120.0))
	la("còn nhiều thì chưa cần", [nu.tinh_mon(x, NAY, True, 5, 200)[k] for k in ("nen", "tran")], [0.0, 0.0])
	la("vừa trên mức tối thiểu: nên 0 mà mua trong trần không bị hỏi", [nu.tinh_mon(x, NAY, True, 5, 100)[k] for k in ("nen", "tran")], [0.0, 50.0])
	y = _deu((5, 30), (30, 30), (60, 30), (90, 30))
	la("bao bì trữ 30 ngày", round(nu.tinh_mon(y, NAY, False, 5, 0)["nen"], 2), 40.0)
	la("nguyên liệu xuất thưa cũng có số", nu.tinh_mon(y, NAY, True, 5, 0) is not None, True)
	dung("hạn 7 ngày mua ít hơn", nu.tinh_mon(x, NAY, True, 1, 0, 7)["nen"] < nu.tinh_mon(x, NAY, True, 1, 0)["nen"])
	la("không xuất", nu.tinh_mon({}, NAY, False, 5, 0), None)


@ca("nên đặt mọi món: ngưỡng hỏi lý do, số chữ, gộp nhiều kho")
def _ca_deu_chu():
	from vagabond import nen_dat_deu as nu

	la("trong trần không hỏi, quá trần hỏi", [nd.la_vuot(x, 50, 0, 80) for x in (50, 80, 81)], [False, False, True])
	la("nên 0, trần 40", [nd.la_vuot(x, 0, 100, 40) for x in (40, 41)], [False, True])
	la("chữ số", [nd.chu_so(*x) for x in ((1500, "Gram"), (999, "Gram"), (2500, "ml"), (12, "Cái"), (0.5, "Cuộn"), (0, "Gram"))], ["1,5 kg", "999 g", "2,5 lít", "12 cái", "0,5 cuộn", "0 g"])
	d = {"ten_kho": "Kho giả", "ton": 6000, "cho_ve": 5000, "xin": 500, "dung": 1500, "cho": 5, "dvt": "Gram"}
	la("câu", nu.cau(d), "Kho giả còn 6 kg, đang về 5 kg, bộ phận đang xin 500 g: đủ khoảng 7 ngày. Mỗi ngày dùng 1,5 kg, đặt 5 ngày thì về.")
	mot = {"nen": 5, "muc": 9, "giai": "A."}
	la("hai kho cộng lại", nu.gop_kho([mot, dict(mot, giai="B.")]), {"nen": 10, "muc": 18, "giai": "A. B."})
	la("một kho chưa đủ số liệu thì cả món chưa tính được", nu.gop_kho([mot, None]), None)


@ca("nên đặt: đếm thấy bao bì dùng ít hơn hẳn số bánh đã giao thì nói cho người đặt, không tự hạ số")
def _ca_dung_it():
	giao = lambda tu: 0 if tu else 100  # noqa: E731

	def kho(so, dem_ban=True, lech=1):
		return {GOC: _kho(60, (_luc(-1), so), [(_luc(-9), 160, ""), (_luc(-8), -100, "")]),
			"Bán": _kho(100, (_luc(-lech, 15), 20) if dem_ban else None, [(_luc(-8), 100, "")])}
	la("nhận 160, còn 110, 80, 60, giao 100", [nd.dung_it_hon(kho(x), giao) for x in (90, 60, 40)], [(50, 100.0), None, None])
	la("kho bán chưa đếm, đếm cách xa nhau, giao còn ít", [nd.dung_it_hon(kho(90, False), giao), nd.dung_it_hon(kho(90, True, 9), giao), nd.dung_it_hon(kho(90), lambda tu: 0 if tu else 20)], [None] * 3)
	d = {"can": 60, "co": 40, "dvt": "Cái", "het_mua": "2026-12-31", "ve": "2026-12-22", "dung_it": (50, 100)}
	dung("câu", "Tới lần đếm mới dùng 50, trong khi bánh đã giao cần 100: có thể đặt ít hơn." in nd.cau_giai(d))
	dung("không gửi ô thô về màn", "dung_it" not in nd._ra_man(d))


@ca("nên đặt CỔNG CHẶN: hai mã theo hãng của cùng một món phải cộng lại mới so, mỗi mã trong mức mà cả đơn vượt thì vẫn nhắc (Codex PR 1304)")
def _ca_cong_nhom():
	k = lambda ten, nhom, **t: dict({"ma": ten, "ten": ten, "dvt": "Cái", "chua_biet": 0, "nen": 100, "muc": 150, "it_nhat": 0, "giai": "A.", "nhom": nhom}, **t)  # noqa: E731
	ds = {"A": k("A", "C|K1"), "B": k("B", "C|K1", muc=160), "D": k("D", "D|K1"), "E": k("E", "C|K2"), "M": k("M", None, muc=0), "N": dict(k("N", "N|K1"), chua_biet=3)}
	rut = lambda dat: [(d["ten"], d["dat"], d["muc"]) for d in nd.tim_vuot(dat, ds)]  # noqa: E731
	la("cùng món, cùng kho: cộng lại, một dòng nhắc", rut({"A": 150, "B": 150}), [("A, B", 300.0, 160.0)])
	la("cộng lại vẫn trong mức thì không nhắc", rut({"A": 80, "B": 80}), [])
	la("khác món, khác kho thì so riêng", rut({"A": 150, "D": 150, "E": 150}), [])
	la("một mã vượt thì giữ tên và câu của nó", [(d["ten"], d["giai"]) for d in nd.tim_vuot({"D": 151}, ds)], [("D", "A.")])
	la("bao bì mùa không có nhóm; chưa đủ số liệu thì bỏ qua", rut({"M": 101, "N": 999, "X": 5}), [("M", 101.0, 0.0)])
	dung("mã nhóm không gửi về màn", "nhom" not in nd._ra_man(ds["A"]))


@ca("nên đặt: phần kế hoạch đang thiếu tính cả khi chưa đủ số liệu xuất (góp ý PR 1275)")
def _ca_ke_hoach_thieu():
	from vagabond import nen_dat_deu as nu

	k = {"nen": 50, "muc": 80, "giai": "A."}
	la("chưa có lịch sử xuất mà kế hoạch thiếu 100", nu.them_ke_hoach(None, 100, "Gram"), {"nen": 100.0, "muc": 100.0, "giai": "Kế hoạch sản xuất đang thiếu 100 g."})
	la("không có kế hoạch thì giữ nguyên", [nu.them_ke_hoach(x, 0, "Gram") for x in (None, k)], [None, k])
	la("kế hoạch cần nhiều hơn, ít hơn", [nu.them_ke_hoach(k, x, "Gram")["nen"] for x in (100, 40)], [100.0, 50])
	la("kế hoạch nằm trong mức đủ dùng thì mức giữ nguyên", nu.them_ke_hoach(k, 60, "Gram")["muc"], 80)


@ca("nên đặt: phần kế hoạch thiếu đọc từ dòng đang chờ ở Gom, đúng kho, bỏ phiếu người xin và phiếu cũ (góp ý PR 1275)")
def _ca_ke_hoach_doc():
	from vagabond import gom_mua, nen_dat_deu as nu, ton_toi_thieu as tt

	goi, d = [], {"ma": "BOT", "kho": "A", "xin": 40, "bo_phan": tt.BO_PHAN_KE_HOACH, "tao": "2026-12-20 08:00:00"}
	ds = [d, dict(d, xin=5), dict(d, kho="B", xin=7), dict(d, xin=900, bo_phan="Bếp"), dict(d, xin=900, tao="2026-12-01 08:00:00")]
	with um.patch.object(gom_mua, "dong_con_thieu", lambda ma, bo_qua_don="": goi.append(bo_qua_don) or ds), um.patch.object(nu, "nowdate", lambda: "2026-12-20"):
		la("cộng theo kho", nu._ke_hoach_xin(["BOT"], "DM-1"), {("BOT", "A"): 45.0, ("BOT", "B"): 7.0})
	la("đơn đang xác nhận được bỏ qua", goi, ["DM-1"])


@ca("nên đặt: đơn lập tay lo được một phần thì chỉ còn thiếu phần kia, một đơn không trừ hai lần (góp ý PR 1275)")
def _ca_don_tay_mot_phan():
	from vagabond import gom_mua as gm

	def dg(ten, xin, duyet="2026-12-20 08:00:00", **k):
		return dict({"ten": ten, "ma": "BOT", "kho": "A", "xin": xin, "tao": "2026-12-19 08:00:00", "duyet_luc": duyet}, **k)

	def po(sl, luc="2026-12-20 09:00:00", kho="A"):
		return {"ma": "BOT", "kho": kho, "luc": luc, "sl": sl}

	la("cần 100, đơn tay 60", gm.chia_don_tay([dg("a", 100)], [po(60)]), {"a": 40.0})
	la("kho khác, lập trước lúc duyệt", [gm.chia_don_tay([dg("a", 100)], [x])["a"] for x in (po(60, kho="B"), po(60, "2026-12-20 07:00:00"))], [100.0] * 2)
	la("chưa duyệt thì tính từ lúc xin", gm.chia_don_tay([dg("a", 100, None)], [po(60, "2026-12-19 09:00:00"), po(9, "2026-12-18 09:00:00")]), {"a": 40.0})
	la("dòng được lo đủ trừ trước, phần dư mới trừ dòng kia", gm.chia_don_tay([dg("a", 100), dg("b", 20)], [po(60)]), {"a": 60.0, "b": 0.0})
	with um.patch.object(gm, "_dong_chua_duyet", lambda *a: [dg("b", 20, None)]), um.patch.object(gm, "_dong_da_duyet", lambda *a: [dg("a", 100)]), \
			um.patch.object(gm, "_don_tay", lambda ma, bo="": [] if bo == "DM-1" else [po(60)]):
		la("phần thật còn thiếu", {d["ten"]: d["xin"] for d in gm.dong_con_thieu(["BOT"])}, {"a": 60.0})
		la("bỏ qua chính đơn tay đó", {d["ten"]: d["xin"] for d in gm.dong_con_thieu(["BOT"], "DM-1")}, {"a": 100.0, "b": 20.0})
		la("Gom vẫn hiện nguyên dòng chưa đủ", [d["xin"] for d in gm._da_duyet_chua_dat(["BOT"])], [100])
