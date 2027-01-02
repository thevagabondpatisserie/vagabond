# -*- coding: utf-8 -*-
"""v1352 (Kế toán 01/01/2027: "xuất bảng chấm công phải theo ngày"): tệp Xuất Excel mỗi ngày một cột. Dữ liệu giả."""
import datetime
import io
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import bang_cong_ngay as b  # noqa: E402
from vagabond import tep_luong_mau as tm  # noqa: E402

D = datetime.date


@ca("v1352 dấu từng ngày: quên chấm thắng nghỉ không phép; PH chỉ cho người toàn thời gian đang làm, lễ đã tới, không có ca ở nơi nào, chưa có ô khác")
def _dau():
	la("dấu", b.dau_ngay([{"ngay": "2027-01-03", "k": "nghi_khong_phep"}, {"ngay": "2027-01-03", "k": "quen_ra"}, {"ngay": "2027-01-04", "k": "quen_vao"},
		{"ngay": "2027-01-04", "k": "nghi_khong_phep"}, {"ngay": "2027-01-05", "k": "nghi_khong_phep"}, {"ngay": "2027-01-06", "k": "di_muon"},
		{"ngay": "2027-01-07", "k": "phat_sinh"}, {"ngay": "2027-01-07", "k": "nghi_khong_phep"},
		{"ngay": "2027-01-08", "k": "dung_gio", "cho_xac_nhan": 1}, {"ngay": "2027-01-09", "k": "quen_ra", "cho_xac_nhan": 1}]),
		{3: "?", 4: "?", 5: "KP", 7: "CD", 8: "CD", 9: "?"})
	n, le, hn = {"loai": "Toàn thời gian", "ngay_vao": "2026-06-01", "ngay_nghi": ""}, [D(2027, 1, 1)], D(2027, 1, 1)
	la("được PH", b.o_le(n, {}, le, (), hn), {1: "PH"})
	la("không PH", [b.o_le(*x) for x in ((n, {1: 8}, le, (), hn), (n, {}, le, {"2027-01-01"}, hn), (n, {}, le, (), D(2026, 12, 31)),
		(dict(n, loai="Bán thời gian"), {}, le, (), hn), (dict(n, loai=""), {}, le, (), hn), (dict(n, ngay_vao="2027-01-02"), {}, le, (), hn),
		(dict(n, ngay_nghi="2026-12-31"), {}, le, (), hn))], [{}] * 7)


@ca("v1352 công thử việc và chính thức cộng lại đúng tổng công; chuyển giữa kỳ mà có Ca phát sinh thì để trống, không đoán")
def _tach():
	dong = [{"ngay": "2027-01-0%d" % i, "cong": 0.5 if i == 3 else 1} for i in (1, 2, 3, 4)]
	la("cả kỳ thử việc", b.tach_thu_viec(dong, 3.5, lambda d: True), (3.5, None))
	la("cả kỳ chính thức", b.tach_thu_viec(dong, 3.5, lambda d: False), (None, 3.5))
	la("chuyển từ ngày 3", b.tach_thu_viec(dong, 3.5, lambda d: d < "2027-01-03"), (2, 1.5))
	la("có Ca phát sinh", b.tach_thu_viec(dong + [{"ngay": "2027-01-05", "cong": 1, "phat_sinh": 1}], 4, lambda d: d < "2027-01-03"), (None, None))
	la("chưa có công", b.tach_thu_viec([], 0, lambda d: True), (None, None))


def _mo(ngay_ds, cham, dau=None, le=(), hom_nay=D(2027, 1, 20), **k):
	from openpyxl import Workbook, load_workbook
	n = dict({"nhan_vien": "NV1", "ma": "VG900", "ho_ten": "=Người Thử", "bo_phan": "Bếp", "chuc_vu": "Phụ bếp", "loai": "Toàn thời gian", "tinh_trang": "Chính thức",
		"cach_luong": "Lương theo giờ", "luong": 7654321, "cong": 2, "gio": 16, "cong_chinh_thuc": 2, "cong_chuan": 26, "so_cccd": "079000000900"}, **k)
	wb = Workbook()
	wb.remove(wb.active)
	tm.dung_cham(wb, {"thang": "2027-01", "nguoi": [n], "cham": {"NV1": cham}, "ngay_ds": ngay_ds, "dau": {"NV1": dau or {}}, "le": set(le), "hom_nay": hom_nay}, "Chưa khoá kỳ")
	f = io.BytesIO()
	wb.save(f)
	f.seek(0)
	return load_workbook(f)


@ca("v1352 tệp: một trang, mỗi ngày một cột đúng ngày, giờ hai số lẻ, lễ và phép nền xanh, quên chấm nền đỏ; không có lương, giấy tờ; tuần vắt qua tháng đúng cột")
def _tep():
	try:
		import openpyxl  # noqa: F401
	except ImportError:   # máy CI tầng khung không có openpyxl: bench chạy tệp thật (thu_loc_chi_nhanh_1300)
		dung("không có cột hình thức trả lương", "cach_luong" not in tm.COT_XUAT.values() and "luong" not in tm.COT_XUAT.values())
		return
	wb = _mo([D(2027, 1, i) for i in range(1, 32)], {1: "PH", 4: 8, 5: "AL", 7: 4.5, 11: 4, 12: 6}, {6: "?", 7: "?", 8: "KP", 11: "KP", 12: "CD"}, [1])
	ws = wb.worksheets[0]
	la("trang", wb.sheetnames, ["01 2027"])
	la("ô ngày", [ws.cell(11, 10 + i).value for i in (1, 2, 4, 5, 6, 7, 8, 19, 20, 31)], ["PH", "-", 8, "AL", "?", 4.5, "KP", "-", None, None])
	la("ngày và thứ", (ws.cell(9, 41).value.day, ws.cell(10, 11).value, ws.cell(11, 14).number_format), (31, "T6", "0.00"))
	mau = lambda c: ws.cell(11, c).fill.fgColor.rgb[-6:]  # noqa: E731
	la("nền", [mau(10 + i) for i in (1, 2, 4, 5, 6, 7, 8, 11, 12)], [tm.MAU_O[k] if k else "000000" for k in ("nghi", "cuoi_tuan", "", "nghi", "quen", "quen", "khong_phep", "khong_phep", "cho_duyet")])
	la("Codex #1423: làm một ca, vắng một ca thì giữ số giờ, vẫn nền vàng", ws.cell(11, 21).value, 4)
	la("cột tổng", [ws.cell(11, c).value for c in (42, 43, 44, 45, 65)], [2, None, 2, 26, 16])
	chu = [str(c.value) for h in ws.iter_rows() for c in h if c.value is not None]
	la("không lộ", [x for x in chu if x in ("7654321", "079000000900", "Lương theo giờ")], [])
	la("không công thức", [c.coordinate for h in ws.iter_rows() for c in h if c.data_type == "f"], [])
	tuan = _mo([D(2026, 12, 28) + datetime.timedelta(days=i) for i in range(7)], {28: 8, 31: 7, 1: "PH", 3: 6}).worksheets[0]
	la("tuần", [tuan.cell(11, 11 + i).value for i in range(7)], [8, "-", "-", 7, "PH", "-", 6])
	la("tuần: cột ngày thừa ẩn", [c for c in range(11, 42) if not any(d.hidden and d.min <= c <= d.max for d in tuan.column_dimensions.values())], list(range(11, 18)))


@ca("v1352 số liệu: thêm người nghỉ cả kỳ chỉ khi xuất đủ; tuần không mang số phép của tháng; công chuẩn chỉ người toàn thời gian từ 01/2027")
def _so_lieu():
	from vagabond import bang_ns, cham_cong as cc, nghi_tuan_ns, yeu_cau_ns as yc
	hoi = []

	def du_lieu(thang, chi_nv=None, them_nv=(), bang=None, khoang=None):
		hoi.append((sorted(chi_nv), sorted(them_nv), khoang))
		return {"thang": thang, "nguoi": [{"nhan_vien": x, "ma": x, "ho_ten": x, "bo_phan": "B", "loai": "Toàn thời gian" if x != "C" else "Bán thời gian", "cong": 1,
			"ngay_vao": "", "ngay_nghi": "", "phep_thang": 1, "phep_con": 2} for x in sorted(chi_nv)], "cham": {x: {} for x in chi_nv}}
	nguoi = [{"nhan_vien": x, "dong": [{"ngay": "2027-01-05", "cong": 1, "k": "dung_gio"}]} for x in "AC"]
	with patch.object(bang_ns, "du_lieu", du_lieu), patch.object(b, "_nghi_ca_ky", lambda *a: {"A", "Z"}), patch.object(cc, "_hom_nay", lambda: D(2027, 1, 20)), \
			patch.object(cc, "_cd", lambda: {"ngay_le": [], "bo_le": []}), patch.object(cc, "dong_lich", lambda loc: []), \
			patch.object(nghi_tuan_ns, "cua", lambda nv: {"A": {"moc": {"2027-01": 2}}}), patch.object(yc, "dang_thu_viec", lambda *a: False):
		kq = {"che_do": "thang", "thang": "2027-01", "tu": "2027-01-01", "den": "2027-01-31", "nguoi": nguoi}
		t = b.so_lieu(kq, True)
		la("công chuẩn", {n["ma"]: n.get("cong_chuan") for n in t["nguoi"]}, {"A": 21, "C": None, "Z": 26})
		la("PH 01/01", {k: v.get(1) for k, v in t["cham"].items()}, {"A": "PH", "C": None, "Z": "PH"})
		w = b.so_lieu(dict(kq, che_do="tuan", tu="2026-12-28", den="2027-01-03", thang="2026-12"))
		la("người hỏi", [x[:2] for x in hoi], [(["A", "C", "Z"], ["A", "C"]), (["A", "C"], ["A", "C"])])
		la("tuần", ({(n["phep_thang"], n["phep_con"], n.get("cong_chuan")) for n in w["nguoi"]}, hoi[1][2]), ({(None, None, None)}, (D(2026, 12, 28), D(2027, 1, 3))))
