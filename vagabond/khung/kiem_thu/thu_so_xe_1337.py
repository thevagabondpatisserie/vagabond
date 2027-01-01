# -*- coding: utf-8 -*-
"""Ca kiểm v1344: sổ xe giao hàng (so_xe.py), các ô xe ở bao_tri.py. Phần thuần, dữ liệu giả."""

import datetime
import json
import os
import subprocess

from vagabond import bao_tri as bt
from vagabond import so_xe as sx
from vagabond.khung.kiem_thu.nen import ca, dung, la

HN = "2027-06-30"


def _xe(**k):
	x = {"name": "TB-GIA", "loai": sx.XE_GA, "km_dau": 10000, "km_nhot": 2000, "dung_tich_binh": 5.0, "ngay_khai": "2027-01-01", "gia_tri": 0}
	x.update(k)
	return x


def _xang(ngay, km, lit=4.0, tien=100000, **k):
	e = {"ngay": ngay, "km": km, "lit": lit, "tien": tien, "loai": sx.XANG, "hang_muc": [], "nguoi": "a@vi-du.invalid"}
	e.update(k)
	return e


def _nhot(ngay, km, **k):
	e = {"ngay": ngay, "km": km, "tien": 120000, "loai": "Bảo trì xe", "hang_muc": [sx.HM_NHOT], "sua": True}
	e.update(k)
	return e


def _han(xe, ds, hn=HN):
	moc = sx.danh_dau_km(ds, xe["km_dau"], xe["ngay_khai"])
	return {m["k"]: m for m in sx.tinh_han(xe, ds, moc, hn)}


@ca("v1344 số km: gõ nhầm lùi hay nhảy vọt thì không dùng để tính, lần sau vẫn tính đúng")
def _km():
	ds = [_xang("2027-06-01", 12000), _xang("2027-06-05", 1250), _xang("2027-06-06", 125000), _xang("2027-06-10", 12500)]
	moc = sx.danh_dau_km(ds, 10000, "2027-01-01")
	la("dòng tin được", [e["km_ok"] for e in ds], [True, False, False, True])
	la("mốc", [x[1] for x in moc], [10000, 12000, 12500])
	la("không có dòng nào thì vẫn có mốc lúc khai", sx.danh_dau_km([], 10000, "2027-01-01"), [(datetime.date(2027, 1, 1), 10000)])
	la("chưa khai km thì trống", sx.danh_dau_km([], None, "2027-01-01"), [])
	la("đổ cùng ngày khai xe", len(sx.danh_dau_km([_xang("2027-01-01", 10050)], 10000, "2027-01-01")), 2)


@ca("v1344 hạn nhớt: theo km hoặc ngày, cái nào tới trước; sau khi thay thì tính lại từ lần thay")
def _nhot_han():
	ds = [_nhot("2027-06-01", 20000), _xang("2027-06-15", 21000), _xang("2027-06-30", 22300)]
	h = _han(_xe(km_dau=19000, ngay_khai="2027-05-20"), ds)
	la("chạy 2.300 km sau khi thay là trễ", (h["nhot"]["tt"], h["nhot"]["cau"]), (sx.QUA, "Thay nhớt trễ khoảng 300 km"))
	ds.append(_nhot("2027-06-30", 22310))
	la("thay xong thì hết trễ", _han(_xe(km_dau=19000, ngay_khai="2027-05-20"), ds)["nhot"]["tt"], sx.DUNG)
	ds = [_nhot("2027-06-01", 20000), _xang("2027-06-30", 21800)]
	la("còn dưới 300 km là sắp tới hạn", _han(_xe(km_dau=19000, ngay_khai="2027-05-20"), ds)["nhot"]["tt"], sx.SAP)
	la("xe ít chạy thì theo 180 ngày", _han(_xe(km_dau=None), [_nhot("2026-12-20", None)])["nhot"]["tt"], sx.QUA)
	la("không có km vẫn ra hạn theo ngày", _han(_xe(km_dau=None, ngay_khai="2027-06-29"), [])["nhot"]["con_ngay"], 179)
	# Codex PR 1413: xe mới 0 km là mốc thật, không phải "chưa biết".
	ds = [_xang("2027-05-30", 500), _xang("2027-06-29", 2000)]
	la("xe mới 0 km, chạy 2.000 km là tới hạn nhớt đầu tiên", _han(_xe(km_dau=0, ngay_khai="2027-05-20"), ds)["nhot"]["tt"], sx.QUA)
	la("chưa biết số km thì tính từ lần ghi đầu", _han(_xe(km_dau=None, ngay_khai="2027-05-20"), ds)["nhot"]["tt"], sx.DUNG)
	la("lần thay nhớt ghi 0 km vẫn là mốc", _han(_xe(km_dau=None, ngay_khai="2027-05-20"), [_nhot("2027-05-20", 0)] + ds)["nhot"]["lan_cuoi"]["km"], 0)
	la("xe điện không có nhớt, hộp số", sorted(_han(_xe(loai=sx.XE_DIEN), [])), ["kiem_tra"])
	la("xe số không có dầu hộp số", sorted(_han(_xe(loai=sx.XE_SO), [])), ["kiem_tra", "nhot"])


@ca("v1344 giấy tờ: trước hạn 15 ngày là sắp, đúng ngày hết hạn chưa trễ, qua một ngày là trễ")
def _giay():
	for han, tt in (("2027-07-16", sx.DUNG), ("2027-07-15", sx.SAP), (HN, sx.SAP), ("2027-06-29", sx.QUA)):
		la("bảo hiểm %s" % han, _han(_xe(han_bao_hiem=han), [])["bao_hiem"]["tt"], tt)
	dung("không điền ngày thì không nhắc", "bao_hiem" not in _han(_xe(), []))


def _doi_xang(n, buoc=200, lit=4.0):
	goc = datetime.date(2027, 4, 1)
	return [_xang((goc + datetime.timedelta(days=4 * i)).isoformat(), 10200 + buoc * i, lit) for i in range(n)]


@ca("v1344 xăng nhiều: so với mức quen của chính xe, chưa đủ lịch sử thì so trần loại xe")
def _tieu_hao():
	deu = [(e["km"], e["lit"]) for e in _doi_xang(10)]
	t = sx.tieu_hao(deu, sx.XE_GA)
	la("đều 2 lít thì không báo", (round(t["gan"], 1), round(t["quen"], 1), t["vuot"]), (2.0, 2.0, 0))
	t = sx.tieu_hao(deu[:-3] + [(k, 6.0) for k, _l in deu[-3:]], sx.XE_GA)
	la("ba lần gần nhất gấp rưỡi", t["vuot"], 50)
	la("dưới 4 lần thì chưa nói gì", sx.tieu_hao(deu[:3], sx.XE_GA), {"gan": None, "quen": None, "vuot": 0})
	dung("4 lần, 5 lít trên 100 km là vượt trần xe ga", sx.tieu_hao([(0, 9), (100, 5), (200, 5), (300, 5)], sx.XE_GA)["vuot"] > 0)


def _xet(ds, xe=None, **k):
	xe = xe or _xe()
	sx.danh_dau_km(ds, xe["km_dau"], xe["ngay_khai"])
	return sx.xet_khoan(ds[-1], ds[:-1], xe, k.get("gia"), k.get("giu"))


@ca("v1344 điều cần nhìn lại trên khoản khai: mỗi dấu hiệu ra đúng một câu, khoản bình thường không có câu nào")
def _xet_khoan():
	ds = _doi_xang(4)
	la("bình thường", _xet(list(ds), gia=25000, giu={"user": "a@vi-du.invalid", "ten": "A"}), [])
	dung("quá bình", "bình xe chỉ 5,0 lít" in _xet(ds[:1] + [_xang("2027-04-09", 10500, 8.0, 200000)], gia=25000)[0])
	dung("hai lần một ngày", "đã đổ xăng một lần" in _xet(ds[:1] + [_xang("2027-04-01", 10300)], gia=25000)[0])
	dung("giá lạ", "25.000 đ" in _xet(ds[:1] + [_xang("2027-04-09", 10500, 2.0, 100000)], gia=25000)[0])
	dung("km lùi", "không khớp lần trước (10.200 km)" in _xet(ds[:1] + [_xang("2027-04-09", 9000)], gia=25000)[0])
	dung("người khác khai", "giao cho B giữ" in _xet(list(ds), gia=25000, giu={"user": "b@vi-du.invalid", "ten": "B"})[0])
	dung("thay nhớt sớm", "500 km" in _xet([_nhot("2027-04-01", 10200), _nhot("2027-04-09", 10700)])[0])


@ca("v1344 khai hai lần: trùng hoá đơn và tiền, hoặc cùng người, ngày, loại, tiền; khoản từ chối không tính")
def _trung():
	g = {"shipper": "a", "ngay": "2027-04-01", "loai": sx.XANG, "so_tien": 100000, "so_hoa_don": "", "trang_thai": "Chờ duyệt"}
	r = lambda n, **k: dict(g, name=n, **k)  # noqa: E731
	la("cùng người ngày loại tiền", sx.khai_trung([r("1"), r("2")]), {"2": "1"})
	la("cùng hoá đơn khác người", sx.khai_trung([r("1", so_hoa_don="HD9"), r("2", shipper="b", so_hoa_don=" hd9 ")]), {"2": "1"})
	la("khác tiền", sx.khai_trung([r("1"), r("2", so_tien=90000)]), {})
	la("khoản trước bị từ chối", sx.khai_trung([r("1", trang_thai="Từ chối"), r("2")]), {})


@ca("v1344 tổng kết xe: xăng 30 ngày, tiền mỗi km, lời khuyên thay xe khi sửa quá 30% giá trị")
def _tong():
	xe = _xe(gia_tri=1000000)
	ds = [_xang("2027-01-10", 10000), _nhot("2027-03-01", 11000, tien=400000), _xang("2027-06-20", 12000)]
	moc = sx.danh_dau_km(ds, 0, None)
	t = sx.tong_ket(xe, ds, moc, HN)
	la("xăng 30 ngày", (t["xang_lan"], t["xang_tien"]), (1, 100000))
	la("đồng mỗi km = 600.000 / 2.000", t["dong_km"], 300)
	dung("khuyên cân nhắc thay xe", any("Cân nhắc thay xe" in c for c in t["khuyen"]))
	la("chưa khai giá trị thì không khuyên", sx.tong_ket(_xe(), ds, moc, HN)["khuyen"], [])


@ca("v1344 đọc ảnh: chỉ nhận số, ngày hợp lệ; rác và thẻ HTML bị bỏ")
def _doc():
	la("hoá đơn", sx.chuan_doc({"so_tien": "100000", "so_lit": "4.35", "so_hoa_don": "HD1", "nha_cung_cap": "<b>x</b>", "ngay": "2027-06-29"}, "hoa_don", HN),
		{"so_tien": 100000, "so_lit": 4.35, "so_hoa_don": "HD1", "ngay": "2027-06-29"})
	la("ngày tương lai bỏ", sx.chuan_doc({"ngay": "2027-07-29"}, "hoa_don", HN), {})
	la("đồng hồ", sx.chuan_doc('{"so_km": "12345"}', "dong_ho", HN), {"so_km": 12345})
	la("đồng hồ đọc ra chữ", sx.chuan_doc({"so_km": "không rõ"}, "dong_ho", HN), {})
	la("cà vẹt", sx.chuan_doc({"bien_so": "59X1 000.00", "chu_xe": "Chủ Giả", "so_seri": ""}, "ca_vet", HN), {"bien_so": "59X1 000.00", "chu_xe": "Chủ Giả"})
	la("giấy tờ", sx.chuan_doc({"han_bao_hiem": "2028-01-31", "han_kiem_dinh": "1999-01-01"}, "giay_to", HN), {"han_bao_hiem": "2028-01-31"})


@ca("v1344 ô khai: trống là trống, xe riêng thì bỏ km, không phải xăng thì bỏ lít")
def _khoan():
	s, loi = sx.chuan_khoan({"loai": sx.XANG, "xe": "TB-GIA", "so_km": "12500", "so_lit": "4,2", "hang_muc": ["Phanh"]})
	la("đủ ô", (s, loi), ({"so_km": 12500, "so_lit": 4.2, "hang_muc": "", "xe": "TB-GIA"}, []))
	s, loi = sx.chuan_khoan({"loai": "Bảo trì xe", "xe": "", "so_km": "5", "so_lit": "3", "hang_muc": ["Vỏ, ruột xe", "Phanh", "lạ"]})
	la("xe riêng", (s["so_km"], s["so_lit"], s["xe"], s["hang_muc"], loi), (None, None, None, "Phanh, Vỏ, ruột xe", []))
	la("đọc ngược hạng mục có dấu phẩy", sx.ds_hang_muc("Phanh, Vỏ, ruột xe"), ["Phanh", "Vỏ, ruột xe"])
	la("số sai thì có lỗi", len(sx.chuan_khoan({"loai": sx.XANG, "xe": "x", "so_km": "-5"})[1]), 1)
	la("0 km là số đã ghi, không phải để trống", [sx.chuan_khoan({"loai": sx.XANG, "xe": "x", "so_km": v})[0]["so_km"] for v in ("0", 0, "", None)], [0, 0, None, None])
	la("số km viết có dấu ngăn nghìn", [sx.doc_km(v) for v in ("12.500", "12,500", "112.500")], [12500, 12500, 112500])
	la("chữ lạ đã nằm trong sổ thì coi như chưa biết, không nổ", [sx.km_da_luu(v) for v in ("12.500 km", "-3", "0", None)], [None, None, 0, None])
	la("máy đọc đồng hồ ra 0", sx.chuan_doc({"so_km": "0"}, "dong_ho"), {"so_km": 0})


@ca("v1344 sổ thiết bị: nhóm xe không nhắc vệ sinh, ô xe chỉ nhận ở nhóm xe, hỏng vẫn đứng trước hạn nhớt")
def _so():
	dung("nhóm xe có trong danh sách", sx.NHOM_XE in bt.NHOM_TEN)
	s, loi = bt.chuan_o_xe({"bien_so": " 59a1  000.00 ", "km_dau": "12500", "dung_tich_binh": "5.2", "han_bao_hiem": "2027-12-31"})
	la("ô xe", (s["bien_so"], s["km_dau"], s["dung_tich_binh"], s["han_bao_hiem"], s["km_nhot"], loi), ("59A1 000.00", "12500", 5.2, "2027-12-31", 0, []))
	la("ảnh giấy tờ ở chỗ công khai bị chặn", len(bt.chuan_o_xe({"anh_ca_vet": "/files/cv.jpg"})[1]), 1)
	la("số km lúc khai: 0 khác để trống", [bt.chuan_o_xe({"km_dau": v})[0]["km_dau"] for v in ("0", 0, "", None)], ["0", "0", "", ""])
	la("máy khác để trống", bt.chuan_o_xe({})[0]["bien_so"], "")
	muc = [{"tt": sx.QUA, "han": "2027-06-01", "goc": "2027-01-01", "con_ngay": -29, "cau": "Thay nhớt trễ 29 ngày"}]
	t = {"tt": bt.TT_DUNG, "han": None, "con_ngay": None, "moc": None}
	la("trễ nhớt thành Quá hạn", (bt.trang_thai_xe(t, muc, {}), t["tt"]), ("Thay nhớt trễ 29 ngày", bt.TT_QUA_HAN))
	t = {"tt": bt.TT_HONG}
	la("đang hỏng giữ nguyên", (bt.trang_thai_xe(t, muc, {}), t["tt"]), ("", bt.TT_HONG))
	for loai, d, n in ((sx.GHI_KM, {}, 1), (sx.GHI_KM, {"so_km": "12500"}, 0), (sx.GHI_KM, {"so_km": "0"}, 0), (sx.GHI_DUONG, {"so_km": "12500"}, 1), (sx.GHI_DUONG, {"hang_muc": [sx.HM_NHOT]}, 0)):
		la("%s %s" % (loai, d), len(bt.chuan_ghi(loai, d, HN)[1]), n)


@ca("v1344 màn app: form khai đứng trước bộ lọc, chụp rồi mới gửi, không đè số đã gõ, giấy tờ xe mở qua cửa kiểm quyền")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "so_xe_1337.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("màn", k.get("man"), {"han": True, "canh_bao": True, "form_truoc_loc": True, "xe_san": "TB-GIA-1", "khong_shipper": True})
	la("điền ô trống, giữ số đã gõ", k.get("dien"), {"o": ["số lít", "nơi chi"], "tien": "90000", "lit": "4.2"})
	la("hoá đơn thay nhớt thì đổi sang Bảo trì xe", k.get("hoa_don_nhot"), {"loai": "Bảo trì xe", "hm": ["Thay nhớt"]})
	la("chưa có ảnh thì chưa gửi", k.get("chua_gui"), 0)
	la("chụp xong app điền, không đọc lại danh sách", k.get("sau_chup"), {"anh": "/private/files/gia-1.jpg", "tien": "88200", "ve_lai_khong_doc_lai": True})
	la("gửi đủ ô", k.get("gui"), {"lan": 1, "xe": "TB-GIA-1", "km": "12500", "lit": "4.2", "anh": "/private/files/gia-1.jpg", "tien": 88200, "xong_xoa_form": True})
	la("người ngoài không thấy giấy tờ, chi phí", k.get("an"), True)
	la("giấy tờ", k.get("giay"), {"noi": True, "qua_cua": True, "khong_lo_duong": True})
	la("form sửa xe giữ mốc 0 km", k.get("km_form"), ["0", "", "12500"])
	la("không nổ ngầm", k.get("no_nen"), [])
