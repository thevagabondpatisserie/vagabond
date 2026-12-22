"""v942 ca TÍCH HỢP: nhân viên giao hàng chỉ đọc và bấm được vận đơn của mình.

Dựng ba người dùng và bốn vận đơn GIẢ ở một ngày xa, đăng nhập từng người rồi gọi đúng các cửa
app gọi (danh_sach, bo_loc, frappe.client.get, get_list, các nút). Không đụng vận đơn thật,
mọi thứ lùi về điểm lưu.
"""

import uuid

import frappe
from frappe.utils import add_days, nowdate

from vagabond import cham_cong, theo_doi_giao, van_don
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la

NGAY_XA = 3700


def _nguoi(vai):
	from vagabond.khung.kiem_that import nen

	if not frappe.db.exists("Role", vai):
		frappe.get_doc({"doctype": "Role", "role_name": vai, "desk_access": 0}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("Role", vai))
	email = "vd942%s@example.com" % uuid.uuid4().hex[:8]
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử giao", "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	u.add_roles(vai)
	return email


def _don(ma, ngay, **k):
	d = {"doctype": "Van Don", "ngay_giao": ngay, "ma_don": "KT942-" + ma, "khach": "Khách giả", "sdt": "0900000942",
		"dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "trang_thai": "Đang giao"}
	d.update(k)
	return frappe.get_doc(d).insert(ignore_permissions=True).name


def _bi_chan(nhan, ham):
	try:
		ham()
	except frappe.PermissionError:
		frappe.local.message_log = []
		return dung(nhan, True)
	dung(nhan + ": phải bị chặn", False)


def _la_nguoi(email, ham):
	try:
		frappe.set_user(email)
		return ham()
	finally:
		frappe.set_user("Administrator")


@ca("v942 thật: shipper chỉ thấy, mở, bấm được đơn của mình; Sales vẫn thấy đủ")
def _shipper():
	from frappe.client import get as mo, get_list

	ngay = str(add_days(nowdate(), NGAY_XA))
	a, b, sales = _nguoi("Shipper"), _nguoi("Shipper"), _nguoi("Sales User")
	cua_a = _don("A", ngay, shipper=a)
	cua_b = _don("B", ngay, shipper=b)
	trong = _don("C", ngay, trang_thai="Chờ giao")
	hang_xe = _don("D", ngay, kenh="Ahamove")

	def xem_a():
		la("danh sách", [d["name"] for d in van_don.danh_sach(ngay)], [cua_a])
		la("bộ lọc đếm đơn của mình", van_don.bo_loc(ngay)["tong"], 1)
		la("get_list", [d["name"] for d in get_list("Van Don", filters={"ngay_giao": ngay})], [cua_a])
		la("mở đơn mình", khong_nem("mở", lambda: mo("Van Don", cua_a))["name"], cua_a)
		la("mở đơn chưa ai nhận", khong_nem("mở", lambda: mo("Van Don", trong))["name"], trong)
		_bi_chan("mở đơn người khác", lambda: mo("Van Don", cua_b))
		_bi_chan("mở đơn hãng xe", lambda: mo("Van Don", hang_xe))
		_bi_chan("nhận đơn người khác", lambda: van_don.nhan_don(cua_b))
		_bi_chan("báo giao xong đơn người khác", lambda: van_don.giao_xong(cua_b))
		_bi_chan("báo không giao được", lambda: van_don.giao_loi(cua_b, "thử"))
		_bi_chan("chữ ký", lambda: van_don.luu_chu_ky(cua_b, "data:image/png;base64,AA"))
		_bi_chan("khách không ký", lambda: van_don.khach_khong_ky(cua_b, "thử"))
		_bi_chan("gỡ ảnh", lambda: van_don.go_anh(cua_b, "anh_giao"))
		_bi_chan("gắn ảnh", lambda: van_don.gan_anh("Van Don", cua_b, "anh_giao", "/files/thu.jpg"))
		_bi_chan("xem món", lambda: van_don.mon_van_don(cua_b))
		_bi_chan("in phiếu", lambda: van_don.phieu_in([cua_b]))
		_bi_chan("link theo dõi", lambda: theo_doi_giao.lay_link(cua_b))
		khong_nem("nhận đơn chưa ai nhận", lambda: van_don.nhan_don(trong))

	_la_nguoi(a, xem_a)
	la("đơn người khác còn nguyên", frappe.db.get_value("Van Don", cua_b, ["shipper", "trang_thai"]), (b, "Đang giao"))
	la("đơn vừa nhận về đúng người", frappe.db.get_value("Van Don", trong, "shipper"), a)
	_la_nguoi(b, lambda: _bi_chan("người sau nhận đơn đã có chủ", lambda: van_don.nhan_don(trong)))

	def xem_sales():
		la("Sales thấy đủ", {d["name"] for d in van_don.danh_sach(ngay)}, {cua_a, cua_b, trong, hang_xe})
		la("Sales mở đơn", khong_nem("mở", lambda: mo("Van Don", cua_b))["name"], cua_b)

	_la_nguoi(sales, xem_sales)


@ca("v942 thật: tài khoản chưa nối hồ sơ thì Chấm công trả đúng tài khoản và bước hồ sơ")
def _cham_cong():
	ai = _nguoi("Shipper")
	r = _la_nguoi(ai, lambda: khong_nem("mở Chấm công", cham_cong.cua_toi))
	la("chưa có hồ sơ", (r["co_ho_so"], r["ten_tk"], r["tk"], r["hs_tt"]), (0, "Người thử giao", ai, ""))
	hs = frappe.new_doc("Vagabond Ho So Nhan Su")
	hs.update({"ho_ten": "Người thử giao", "nguoi_dung": ai, "trang_thai": "Chưa gửi"})
	hs.flags.vgb_ho_so = True
	hs.insert(ignore_permissions=True)
	la("kẹt ở bước điền", _la_nguoi(ai, cham_cong.cua_toi)["hs_tt"], "Chưa gửi")
