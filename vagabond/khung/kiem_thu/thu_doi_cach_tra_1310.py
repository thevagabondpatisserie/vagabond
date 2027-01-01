"""v1310 đổi cách trả của đơn đã lên, không phải huỷ đơn lên lại (anh Việt 31/12/2026). Phần thuần, dữ liệu giả.

Màn: hanh_vi/don_erp_965.js. Ghi thật trên ERPNext: kiem_that/thu_doi_cach_tra_1310.py."""

import datetime

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import don_erp_thuan as F  # noqa: E402
from vagabond import sua_don_thuan as SD  # noqa: E402

GIO = datetime.datetime(2026, 11, 20, 0, 5)


def _gd(phut, tt="cho"):
	return {"ma": "A-1", "trang_thai": tt, "tao_luc": str(GIO - datetime.timedelta(minutes=phut))}


@ca("v1310 khách đang ở cổng thẻ: trong 15 phút thì chờ, kể cả vắt qua nửa đêm; quá giờ, đã có kết quả thì thôi")
def _cong():
	la("bảng", [F.dang_o_cong(x, GIO)[11:16] for x in ([_gd(10)], [_gd(15)], [_gd(16)], [_gd(1, "that_bai")], [_gd(1, "da_ghi")], [_gd(40), _gd(2), _gd(9)], [], None)],
		["23:55", "23:50", "", "", "", "00:03", "", ""])


@ca("v1310 khi nào đổi được cách trả: chưa có tiền, chưa giao, hoá đơn máy điền; còn lại nói rõ vì sao")
def _khoa():
	f = lambda tt="tien_mat", khoa="", tra=0, cong="", hd=None: F.khoa_doi_cach(tt, khoa, tra, cong, hd)  # noqa: E731
	la("được", [f(), f(""), f("the"), f(hd={"pt": "", "do_may": 0}), f(hd={"pt": "Tiền mặt", "do_may": 1})], [""] * 5)
	la("đã giao, đã huỷ nói đúng lý do cũ", f(khoa="Đơn đã giao."), "Đơn đã giao.")
	dung("đã trả một phần", "50.000" in f(tra=50000))
	dung("đang trả thẻ", "09:30" in f("the", cong="2026-11-20 09:30:00"))
	dung("Hàng tặng và hoá đơn chọn tay: ở Doanh số", all("Doanh số" in x for x in (f("hang_tang"), f(hd={"pt": "Tiền mặt", "do_may": 0}))))


@ca("v1310 thẻ Sửa đơn vẫn không đổi cách trả: đơn ERP chỉ đúng chỗ đổi, đơn Pancake như cũ")
def _the_sua():
	c = lambda erp: SD.doi_khong_duoc({"thanh_toan": "the"}, {"thanh_toan": "tien_mat"}, "Pancake", so_erp=erp)  # noqa: E731
	dung("ERP", len(c(True)) == 1 and "mục Thanh toán" in c(True)[0])
	dung("Pancake", len(c(False)) == 1 and "huỷ đơn" in c(False)[0])
