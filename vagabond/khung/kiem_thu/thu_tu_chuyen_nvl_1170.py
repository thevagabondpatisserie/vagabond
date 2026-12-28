# -*- coding: utf-8 -*-
"""Ca kiểm v1170: lượt đêm tự chuyển nguyên liệu, Kho tổng đi nguyên chai, nguyên bao. Dữ liệu giả cùng dạng."""

import unittest.mock as um
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import may_ghi_sx as M  # noqa: E402
from vagabond import tin_hao_hut as th  # noqa: E402
from vagabond import tu_chuyen_nvl as T  # noqa: E402

GOC, LAB, BAKER, PASTRY = "Kho tổng thử", "Kho Lab thử", "Baker thử", "Pastry thử"
NGUON = [GOC, LAB, BAKER, PASTRY]


@ca("v1170 quy cách: theo đơn vị mua đã khai; mua thùng thì theo túi bên trong; chưa khai thì 0 để máy không tự chuyển")
def _quy_cach():
	def q(dvt, hs, kho="ML", qd=None):
		return T.quy_cach({"dvt": dvt, "he_so": hs}, kho, qd)
	la("chai 750", q("Chai", 750), 750.0)
	la("thùng 12.000, túi 2.500", q("Thùng", 12000, "Gram", {"Gram": 1, "Kg": 1000, "Túi": 2500, "Thùng": 12000}), 2500.0)
	la("thùng không khai túi", q("Thùng", 10000, "Gram", {"Gram": 1, "Kg": 1000, "Thùng": 10000}), 10000.0)
	la("mua cân theo Kg, có khai bao: theo bao", q("Kg", 1000, "Gram", {"Gram": 1, "Kg": 1000, "Bao": 25000}), 25000.0)
	la("mua cân theo Kg, chỉ khai thùng", q("Kg", 1000, "Gram", {"Kg": 1000, "Thùng": 10000}), 10000.0)
	la("mua cân theo Kg, có thùng và túi: theo túi", q("Kg", 1000, "Gram", {"Kg": 1000, "Thùng": 10000, "Túi": 2500}), 2500.0)
	la("kho và mua cùng Kg, khai bao 25", q("Kg", 1, "Kg", {"Kg": 1, "Bao": 25}), 25.0)
	la("kho và mua cùng Kg, túi nửa ký", q("Kg", 1, "Kg", {"Kg": 1, "Túi": 0.5}), 0.5)
	la("kho và mua cùng Kg, chưa khai bao", q("Kg", 1, "Kg", {"Kg": 1}), 0.0)
	la("thiếu 1 Kg, bao 25, tồn 50: đi 25", T.so_nguyen_goi(1, 50, 25), 25.0)
	la("chưa có gợi ý đơn vị mua nhưng có khai bao", T.quy_cach(None, "Gram", {"Gram": 1, "Bao": 25000}), 25000.0)
	la("Kg không phải bao gói", q("Kg", 1000, "Gram", {"Gram": 1, "Kg": 1000}), 0.0)
	la("gram, ml chưa khai gói", (q("ML", 1), q("Gram", 1, "Gram"), T.quy_cach(None, "Gram")), (0.0, 0.0, 0.0))
	la("đếm cái thì từng cái", q("Cái", 1, "Cái"), 1.0)


@ca("v1170 rượu chai 750: thiếu 5 ml vẫn đi cả chai, Kho tổng còn lại luôn chẵn chai; có phần lẻ đủ dùng thì đi hết phần lẻ")
def _nguyen_chai():
	n = T.so_nguyen_goi
	la("một chai", n(5, 2250, 750), 750.0)
	la("vừa đúng một chai", n(750, 2250, 750), 750.0)
	la("hơn một chai chút", n(750.5, 2250, 750), 1500.0)
	la("có 120 ml lẻ, cần 5: đi hết 120", n(5, 1620, 750), 120.0)
	la("có 120 ml lẻ, cần 200: đi một chai", n(200, 1620, 750), 750.0)
	la("chỉ còn 300", (n(5, 300, 750), n(400, 300, 750)), (300.0, 300.0))
	la("chưa khai quy cách, hết hàng, không thiếu", (n(5, 900, 0), n(5, 0, 750), n(0, 750, 750)), (0.0, 0.0, 0.0))
	# Không số nào làm Kho tổng lẻ thêm: phần còn lại chẵn chai, hoặc giữ đúng phần lẻ đã có.
	xau = [(t, c) for t in (0.2, 33, 749.9, 751, 1400, 4000) for c in (300, 750, 1620, 2250, 3000)
		if round((c - n(t, c, 750)) % 750, 3) not in (0, 750, round(c % 750, 3))]
	la("không làm lẻ thêm", xau, [])


def _x(ma, thieu, kho=PASTRY):
	return {"ma": ma, "kho": kho, "thieu": thieu}


@ca("v1170 chia nguồn: Kho tổng trước (nguyên chai), rồi Lab, bếp kia đúng số thiếu; không đủ một món thì không chuyển món nào")
def _chia():
	def c(xin, ton, goi=None, cung=None):
		return T.chia_nguon(xin, NGUON, ton, goi or {"RUOU": 750, "WHIP": 1000}, GOC, cung)
	la("Kho tổng", c([_x("RUOU", 5)], {("RUOU", GOC): 1500, ("RUOU", LAB): 90}), {(GOC, PASTRY): {"RUOU": 750.0}})
	la("Lab đúng số", c([_x("RUOU", 5)], {("RUOU", LAB): 90}), {(LAB, PASTRY): {"RUOU": 5.0}})
	la("không lấy của chính kho nhận", c([_x("RUOU", 5)], {("RUOU", PASTRY): 90}), None)
	la("Kho tổng còn ít, Lab bù", c([_x("RUOU", 400)], {("RUOU", GOC): 300, ("RUOU", LAB): 900}),
		{(GOC, PASTRY): {"RUOU": 300.0}, (LAB, PASTRY): {"RUOU": 100.0}})
	la("chưa khai quy cách: Kho tổng không đi, Lab đi", c([_x("NUOCHOA", 3)], {("NUOCHOA", GOC): 300, ("NUOCHOA", LAB): 50}),
		{(LAB, PASTRY): {"NUOCHOA": 3.0}})
	la("một món không đủ thì thôi cả", c([_x("RUOU", 5), _x("MAU", 1)], {("RUOU", GOC): 1500}), None)
	la("mã theo hãng thay được", c([_x("WHIP", 100)], {("ELLE", GOC): 12000}, {"WHIP": 1000, "ELLE": 1000}, {"WHIP": ["WHIP", "ELLE"]}),
		{(GOC, PASTRY): {"ELLE": 1000.0}})
	la("hai dòng dùng chung chai vừa chuyển", c([_x("ELLE", 100), _x("WHIP", 300)], {("ELLE", GOC): 12000},
		{"WHIP": 1000, "ELLE": 1000}, {"WHIP": ["WHIP", "ELLE"]}), {(GOC, PASTRY): {"ELLE": 1000.0}})
	la("hai kho nhận không lấy trùng một chai", c([_x("RUOU", 5), _x("RUOU", 5, "Sales thử")], {("RUOU", GOC): 750}), None)


def _chay(xin, co_bom=(), het_han=(), ton=None, hang=None, dang_xin=()):
	"""Chạy bu() thật với kho giả; trả (kết quả, các phiếu đã lập)."""
	from vagabond import kho_san_xuat as ksx
	from vagabond import xuat_kho
	lap = []

	def phieu(tu, den, sach, ghi_chu, dong_yc=None, yeu_cau=None, cong_ty=None, them=None):
		lap.append((tu, den, sach, dong_yc, them))
		return "PDC-%d" % len(lap)
	with um.patch.object(ksx, "_dong_nguyen_lieu", lambda p: [dict(x, can=x["thieu"]) for x in xin]), \
			um.patch.object(ksx, "_phan_con_thieu", lambda s: list(xin)), um.patch.object(ksx, "KHO_GOC", GOC), \
			um.patch.object(ksx, "_ma_theo_hang", lambda m: hang or {}), um.patch.object(ksx, "_ma_het_han", lambda m: m in het_han), \
			um.patch.object(T, "_kho_nguon", lambda: NGUON), um.patch.object(T, "_quy_cach_cua", lambda m: {x: 750 for x in m}), \
			um.patch.object(T, "_ton_khoa", lambda ma, kho: {k: v for k, v in (ton or {("RUOU", GOC): 1500}).items() if k[0] in ma}), \
			um.patch.object(T, "_dong_yeu_cau", lambda ma, tu, den: ["YC"] if tu else [{"ma": m} for m in dang_xin]), \
			um.patch.object(T.frappe, "get_all", lambda dt, filters=None, **k: [m for m in filters["item"][1] if m in co_bom], create=True), \
			um.patch.object(T.frappe, "get_cached_value", lambda dt, m, o: "Tên " + m, create=True), \
			um.patch.object(T.frappe, "db", NS(get_value=lambda *a, **k: "Cty")), um.patch.object(xuat_kho, "lap_phieu_chuyen", phieu):
		return T.bu(NS(), "Máy."), lap


@ca("v1170 bán thành phẩm, món hết hạn dùng, kho không đủ: không lập phiếu nào; đủ thì phiếu mang dấu máy ghi và nối phiếu xin đang chờ")
def _bu():
	kq, lap = _chay([_x("RUOU", 5)])
	la("lập một phiếu", (kq, lap), (["PDC-1"], [(GOC, PASTRY, [{"ma": "RUOU", "sl": 750.0}], ["YC"], {"vgb_may_ghi_sx": 1})]))
	la("đủ rồi", _chay([]), ([], []))
	la("thiếu cả bán thành phẩm", _chay([_x("RUOU", 5), _x("KEM", 1)], co_bom=("KEM",), ton={("RUOU", GOC): 1500, ("KEM", LAB): 9}), ([], []))
	la("hết hạn dùng", _chay([_x("RUOU", 5)], het_han=("RUOU",)), ([], []))
	la("một món không đủ", _chay([_x("RUOU", 5), _x("MAU", 1)]), ([], []))


@ca("v1170 đang có phiếu xin mã nào thì chỉ chuyển mã đó: chuyển mã hãng khác thì phiếu xin treo, Kho tổng giao hai lần (Codex #1167)")
def _phieu_xin_ma_khac():
	la("không xin gì: cả nhóm", T.ma_duoc_lay("A", ["B", "C"], set()), ["A", "B", "C"])
	la("xin mã chung", T.ma_duoc_lay("A", ["B"], {"A", "KHAC"}), ["A"])
	la("xin đích danh mã hãng", T.ma_duoc_lay("A", ["B"], {"B"}), ["B"])
	la("xin cả hai mã: để kho giao", T.ma_duoc_lay("A", ["B"], {"A", "B"}), [])
	ton, hang = {("B", LAB): 100}, {"A": ["B"]}
	la("không có phiếu xin: lấy mã hãng ở Lab", _chay([_x("A", 100)], ton=ton, hang=hang)[1][0][:3], (LAB, PASTRY, [{"ma": "B", "sl": 100.0}]))
	la("đang xin đích danh B: vẫn lấy B", len(_chay([_x("A", 100)], ton=ton, hang=hang, dang_xin=("B",))[1]), 1)
	try:
		_chay([_x("A", 100)], ton=ton, hang=hang, dang_xin=("A",))
	except Exception as e:
		dung("nêu lý do: %s" % e, "chưa đủ nguyên liệu: Tên A đang có phiếu xin" in str(e))
	else:
		raise AssertionError("đang xin A mà vẫn chuyển B")


@ca("v1170 chia bánh theo ngày bán: bánh có sẵn phục vụ ngày cũ trước; ngày nào sau lần đếm nào thì ghi vào mốc đó")
def _theo_ngay():
	n = {"2027-01-05": 3, "2027-01-06": 2}
	la("phải làm đủ 5", M.chia_ngay(5, n, "2027-01-07"), [("2027-01-05", 3), ("2027-01-06", 2)])
	la("đã có 3 cho ngày cũ", M.chia_ngay(2, n, "2027-01-07"), [("2027-01-06", 2)])
	la("dư hơn số đếm: vào ngày cũ nhất", M.chia_ngay(6, n, "2027-01-07"), [("2027-01-05", 4), ("2027-01-06", 2)])
	la("không rõ ngày: hôm nay", M.chia_ngay(1, None, "2027-01-07"), [("2027-01-07", 1)])
	p = [("2027-01-05", 3), ("2027-01-06", 2)]
	la("cùng mốc thì một phiếu", M.gop_moc(p, lambda d: {}), [({}, 5)])
	la("khác mốc thì tách", M.gop_moc(p, lambda d: {"d": 1} if d == "2027-01-05" else {}), [({"d": 1}, 3), ({}, 2)])


@ca("v1170 tồn cho phiếu ghi trước lần đếm: chỉ xét tới phiếu kiểm kê đầu tiên, không lấy số sau khi đếm")
def _toi_lan_dem():
	from vagabond.lo_hang import toi_lan_dem
	sr, se = "Stock Reconciliation", "Stock Entry"
	la("dừng ở lần đếm", toi_lan_dem([{"actual_qty": -5, "voucher_type": se}, {"actual_qty": -300, "voucher_type": sr},
		{"actual_qty": -9, "voucher_type": se}]), ([-5.0], True))
	la("không có lần đếm", toi_lan_dem([{"actual_qty": -5, "voucher_type": se}]), ([-5.0], False))


@ca("v1170 báo cáo nêu nguyên liệu máy đã chuyển, từ kho nào sang kho nào")
def _bao_cao():
	may = {"da": [], "chua": [], "chuyen": [{"ma": "RUOU", "ten": "Rượu thử", "sl": 750, "dvt": "ML", "tu": GOC, "den": PASTRY, "phieu": 1}]}
	tin = th.soan("2026-12-21", "2026-12-27", None, None, [], [], [], 0, 0, may=th.may_ghi_gon(may))
	dung("tin: %s" % tin, "Máy đã tự chuyển nguyên liệu về kho còn thiếu" in tin and "Rượu thử 750" in tin)
	d = {"ban": [], "da_lam": set(), "kho_bep": [], "lan_cuoi": {}, "may": may}
	la("BC18", [(x["muc"], x["so"], x["ghi_chu"]) for x in th.dong_bao_cao(d, "2026-12-27")],
		[(th.MUC_MAY_CHUYEN, 750.0, "%s sang %s, 1 phiếu" % (GOC, PASTRY))])
