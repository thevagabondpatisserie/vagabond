"""v1090 ca TÍCH HỢP: màn Đơn hàng đọc đủ vận đơn thật trên ERPNext và chia đúng nhóm việc.

Dựng vận đơn GIẢ ở một ngày xa, đăng nhập Sales rồi nhân viên giao hàng, gọi đúng cửa app gọi
(so_don.danh_sach). Không đụng vận đơn thật, mọi thứ lùi về điểm lưu.
"""

import frappe
from frappe.utils import add_days, nowdate

from vagabond import so_don, van_don
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _bi_chan, _don, _la_nguoi, _nguoi

NGAY_XA = 3710


@ca("v1090 thật: màn Đơn hàng có đủ vận đơn, đúng nhóm việc, phân công ngay trên màn; nhân viên giao hàng không đọc được")
def _man_don_hang():
	ngay = str(add_days(nowdate(), NGAY_XA))
	giao, sales = _nguoi("Shipper"), _nguoi("Sales User")
	cho = _don("H1", ngay, trang_thai="Chờ giao", tien_thu_ho=100000)
	dang = _don("H2", ngay, shipper=giao)
	loi = _don("H3", ngay, trang_thai="Không giao được", ly_do_loi="Khách không nghe máy")
	lay = _don("H4", ngay, trang_thai="Chờ khách lấy", kenh="Khách tự lấy")
	xong = _don("H5", ngay, trang_thai="Đã giao", shipper=giao)
	kho = _don("H6", ngay, trang_thai="Chờ giao", la_dieu_chuyen=1, dia_chi_lay="2 Đường Thử")

	def doc():
		kq = khong_nem("mở màn", lambda: so_don.danh_sach(ngay, ngay))
		return {r["vd"]: r for r in kq["rows"] if r.get("vd")}

	def xem():
		theo = doc()
		la("đúng nhóm việc", {k: r["nhom"] for k, r in theo.items()},
			{cho: "gan", dang: "dang", loi: "xu", lay: "lay", xong: "xong", kho: "gan"})
		la("điều chuyển kho không có tiền thu của khách", (theo[kho]["nguon"], theo[kho]["thu"]), ("dieu_chuyen", None))
		la("lý do không giao được đi theo đơn", theo[loi]["vdo"]["ly_do_loi"], "Khách không nghe máy")
		la("người giao hiện tên, không hiện email", theo[dang]["nguoi_giao"], "Người thử giao")
		khong_nem("phân công", lambda: van_don.gan_shipper(cho, giao))
		la("phân công xong thì sang Đang giao", doc()[cho]["nhom"], "dang")

	_la_nguoi(sales, xem)
	la("ghi đúng người giao vào đúng vận đơn", frappe.db.get_value("Van Don", cho, "shipper"), giao)
	dung("vận đơn khác giữ nguyên", not frappe.db.get_value("Van Don", kho, "shipper"))
	_la_nguoi(giao, lambda: _bi_chan("nhân viên giao hàng mở màn Đơn hàng", lambda: so_don.danh_sach(ngay, ngay)))
