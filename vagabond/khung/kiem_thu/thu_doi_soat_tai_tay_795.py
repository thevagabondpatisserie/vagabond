# -*- coding: utf-8 -*-
"""v795 (chị Dung báo, anh Việt chuyển 12/12/2026): Đối soát nhà cung cấp.

1. Bốn đối tác tháng (Thẻ tín dụng Shinhan, Grab for Business, Xanh SM doanh
   nghiệp, Be for Business) chưa từng gửi thẳng tới hộp thư đối soát. Kế toán
   tải tay, giám đốc đã duyệt, mà tin Zalo vẫn báo "Còn 4 thư đối soát chưa
   về" mỗi ngày vì doi_soat_thu.thu_thieu chỉ tính thư qua hộp thư. Nay tải tay
   giám đốc đã duyệt tính là đã có; tải tay còn chờ duyệt thì tin nói rõ đang
   chờ Giám đốc, không phải chờ kế toán.
2. Nguồn Chuyến đi tải đầu tháng chưa có hoá đơn mua của kỳ nên kẹt "0/454 dòng
   đã nối" mãi: lượt mỗi giờ chỉ đối chiếu lại Tiền bán. Nay đối chiếu lại cả
   Chuyến đi (60 ngày), và chỉ ghi dòng có đổi.
Dữ liệu trong ca là dữ liệu giả.
"""
from datetime import date

from vagabond import doi_soat_thu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

LICH_THANG = [dict(vendor=v, tan_suat="Hằng tháng", han_ngay=5) for v in
	("Thẻ tín dụng Shinhan", "Grab for Business", "Xanh SM doanh nghiệp", "Be for Business")]
LICH_NGAY = [dict(vendor="GrabFood", tan_suat="Hằng ngày", han_gio=12, ngay_lam_viec=0)]
HOM = date(2026, 12, 11)


def _src(vendor, tu, den, kenh="Tải tay", dv="Chờ duyệt", tk=""):
	return dict(vendor=vendor, tai_khoan=tk, tu_ngay=tu, den_ngay=den, kenh_nhan=kenh, duong_vao=dv)


def _thang():
	# Đúng bốn nguồn như ảnh chị Dung chụp (số liệu giả): ba đã duyệt, Grab chờ duyệt.
	return [_src("Thẻ tín dụng Shinhan", "2026-10-30", "2026-11-30", dv="Đã duyệt"),
		_src("Grab for Business", "2026-11-01", "2026-11-30", dv="Chờ duyệt"),
		_src("Xanh SM doanh nghiệp", "2026-10-26", "2026-11-25", dv="Đã duyệt"),
		_src("Be for Business", "2026-10-26", "2026-11-25", dv="Đã duyệt")]


@ca("v795 thư tháng: tải tay giám đốc đã duyệt tính là đã có; tải tay chờ duyệt còn trong danh sách, ghi chờ duyệt")
def _():
	ra = T.thu_thieu(LICH_THANG, HOM, 9, _thang(), "2026-11-01")
	la("chỉ còn Grab, đánh dấu chờ duyệt", [(x["vendor"], x["ngay"], x["cho_duyet"]) for x in ra],
		[("Grab for Business", "2026-11", 1)])
	ra = T.thu_thieu(LICH_THANG, HOM, 9, [], "2026-11-01")
	la("chưa tải gì: đủ bốn, không chờ duyệt", [(x["vendor"], x["cho_duyet"]) for x in ra],
		[(l["vendor"], 0) for l in LICH_THANG])
	cu = [_src("Be for Business", "2026-10-26", "2026-11-25", dv=None)]
	la("tải tay trước khi có duyệt (đường vào trống) vẫn chưa tính", [x["vendor"] for x in
		T.thu_thieu(LICH_THANG[3:], HOM, 9, cu, "2026-11-01")], ["Be for Business"])
	thu = [_src("Be for Business", "2026-10-26", "2026-11-25", kenh=T.KENH, dv="Từ thư")]
	la("thư qua hộp thư vẫn tính như cũ", T.thu_thieu(LICH_THANG[3:], HOM, 9, thu, "2026-11-01"), [])


@ca("v795 thư ngày: tải tay đã duyệt phủ ngày hôm qua thì không báo; chờ duyệt thì báo kèm chờ duyệt")
def _():
	hn = date(2026, 11, 11)
	la("đã duyệt", T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10", dv="Đã duyệt")],
		"2026-11-01"), [])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-10", "2026-11-10")], "2026-11-01")
	la("chờ duyệt", [(x["ngay"], x["cho_duyet"]) for x in ra], [("2026-11-10", 1)])
	ra = T.thu_thieu(LICH_NGAY, hn, 13, [_src("GrabFood", "2026-11-08", "2026-11-09")], "2026-11-01")
	la("chờ duyệt của ngày khác không tính cho hôm qua", [x["cho_duyet"] for x in ra], [0])


@ca("v795 tin Zalo: chỉ còn tệp chờ duyệt thì không báo 'chưa về', nói rõ chờ Giám đốc; lẫn thì đếm đúng số thật thiếu")
def _():
	ra = T.thu_thieu(LICH_THANG, HOM, 9, _thang(), "2026-11-01")
	t, d = T.tin_thieu_thu(ra, 2)
	la("tiêu đề", t, "1 tệp đối soát tải tay chờ Giám đốc duyệt")
	dung("dòng nói rõ chờ duyệt", "Grab for Business, tháng 11/2026: đã tải tay, chờ Giám đốc duyệt" in d)
	dung("không bảo kế toán tải tay lại", not any("hỏi đối tác" in x for x in d))
	ng = _thang()[:2]
	t, d = T.tin_thieu_thu(T.thu_thieu(LICH_THANG, HOM, 9, ng, "2026-11-01"), 2)
	la("hai thiếu thật, một chờ duyệt", t, "Còn 2 thư đối soát chưa về")


@ca("v795 một nguồn: tin nhắc, khối Hộp thư và thẻ Chưa về cùng đọc qua _thieu_hien; câu đọc nguồn có đường vào")
def _():
	import inspect
	src = inspect.getsource(T)
	dung("_nguon_gan_day đọc duong_vao", '"kenh_nhan", "duong_vao"]' in inspect.getsource(T._nguon_gan_day))
	dung("thu_thieu dùng da_co_tep", "da_co_tep(x)" in inspect.getsource(T.thu_thieu))
	la("không chỗ nào khác tự lọc kenh_nhan == KENH để tính thư đã về",
		src.count('x.get("kenh_nhan") == KENH'), 0)


@ca("v795 lượt mỗi giờ: Chuyến đi trong 60 ngày được đối chiếu lại; Tiền bán giữ 30 ngày; nhóm khác không")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_onepay_655 import KhoNoiLai, _n
	k = KhoNoiLai([_n("DSN-XANH", "2026-11-25", 454, nhom="Chuyến đi"), _n("DSN-GRAB-CU", "2026-09-10", 3, nhom="Chuyến đi"),
		_n("DSN-BAN-CU", "2026-10-10", 2), _n("DSN-BAN", "2026-11-12", 2), _n("DSN-THE", "2026-11-30", 14, nhom="Thẻ tín dụng")])
	k.chay()
	la("đối chiếu đúng nguồn", sorted(x[1] for x in k.nhat if x[0] == "doi_chieu"), ["DSN-BAN", "DSN-XANH"])
	from vagabond import doi_soat_vendor as V
	la("cửa sổ theo nhóm", [V.con_trong_cua_so(dict(nhom=n, den_ngay=d), "2026-11-13") for n, d in (
		("Chuyến đi", "2026-09-14"), ("Chuyến đi", "2026-09-13"), ("Tiền bán", "2026-10-14"), ("Tiền bán", "2026-10-13"),
		("Thẻ tín dụng", "2026-11-12"), ("Chuyến đi", ""))], [True, False, True, False, False, False])
	la("bản vá một lần dùng một mốc cho mọi nhóm", V.con_trong_cua_so(dict(nhom="Tiền bán", den_ngay="2026-10-01"),
		"2026-11-13", "2026-10-01"), True)


@ca("v795 nối chuyến chạy lại: dòng không đổi thì không ghi; hoá đơn mua kỳ mới có thì dòng thành Đã nối")
def _():
	from vagabond.khung.kiem_thu.thu_doi_soat_khop_579 import _noi_chuyen_that
	dong = [dict(name="R1", loai="chuyen", ma_su_kien="B1", ma_don="", giao_hang=0, hoa_don_nguon="",
		van_don=None, purchase_invoice=None, trang_thai_khop="Không thấy chứng từ", ghi_chu_khop="thiếu hoá đơn mua cả kỳ.")]
	bat = _noi_chuyen_that(["NCC-XANH"], [], dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("chưa có hoá đơn kỳ, dòng không đổi: không ghi", bat["ghi"], {})
	pi = [dict(name="PI-XANH-11", supplier="NCC-XANH", grand_total=1000)]
	bat = _noi_chuyen_that(["NCC-XANH"], pi, dong, mau="xanh_taxi", thuc_nhan=1000, den_ngay="2026-11-25")
	la("hoá đơn kỳ về sau: ghi Đã nối", bat["ghi"]["R1"]["trang_thai_khop"], "Đã nối")
