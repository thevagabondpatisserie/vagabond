"""v1307 ca TÍCH HỢP: hỏi chọn nhầm phương thức trên hoá đơn, sao kê thật của ERPNext; chỉ đọc, không đổi hoá đơn.

Bill, sao kê, tài khoản ngân hàng đều GIẢ, của riêng ca và lùi lại."""

import frappe
from frappe.utils import add_days, nowdate

from vagabond import ban_hang as bh
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_hai_ma_bill_1190 import _bill, _xem
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _la_nguoi, _nguoi

SI = "Sales Invoice"


def _loai(**k):
	return [x["loai"] for x in bh.soi_nham(**k)["nhac"]]


@ca("v1307 thật: tiền đã về mà chọn tiền mặt, mã sàn, mã trùng thì nhắc; bill đúng thì im; hoá đơn không đổi")
def _soi():
	ba, (a, ma_a), b = tai_khoan(), _bill(), _bill()[0]
	tong = frappe.db.get_value(SI, a, "grand_total")
	the = "KT" + frappe.generate_hash(length=8).upper()
	frappe.db.set_value(SI, b, {"vgb_pt_thanh_toan": "Thẻ - Payoo", "vgb_ma_tham_chieu": the, "posting_date": nowdate(), "vgb_huy": 0}, update_modified=False)
	truoc = [_xem(a), _xem(b)]
	la("chưa có tiền thì im", _loai(pt="Tiền mặt", name=a), [])
	_sao_ke(ba, tong, "QR " + ma_a)
	la("tiền đã về mà chọn tiền mặt", _loai(pt="Tiền mặt", name=a), ["tien_da_ve"])
	la("bill mới chưa lưu, dò theo mã bill", _loai(pt="Tiền mặt", nguon="Tại chỗ", bill=ma_a), ["tien_da_ve"])
	la("chọn chuyển khoản, tiền về đúng thì im", _loai(pt="Chuyển khoản", name=a), [])
	la("chọn nhầm chuyển khoản Shinhan", _loai(pt="Chuyển khoản - Shinhan", name=a), ["sai_ngan_hang"])
	la("mã thẻ đã nằm ở bill khác", _loai(pt="Thẻ - Payoo", ma=the, nguon="Tại chỗ"), ["ma_da_dung"])
	la("không tính chính bill đang mở", _loai(pt="Thẻ - Payoo", ma=the, name=b), [])
	c = _bill()[0]
	frappe.db.set_value(SI, c, "posting_date", add_days(nowdate(), -1), update_modified=False)
	la("bill ngày khác dùng lại mã thì không phải trùng", _loai(pt="Thẻ - Payoo", ma=the, name=c), [])
	frappe.db.set_value(SI, c, "posting_date", nowdate(), update_modified=False)
	la("cùng ngày thì nhắc", _loai(pt="Thẻ - Payoo", ma=the, name=c), ["ma_da_dung"])
	tien_b = frappe.db.get_value(SI, b, "grand_total")
	cau = bh.soi_nham(pt="Thẻ - Payoo", ma=the, nguon="Tại chỗ", tien=tien_b, chi_ma=1)["nhac"][0]["cau"]
	dung("cùng mã, cùng tiền thì nói nhiều khả năng đã lưu", "nhiều khả năng" in cau)
	la("mã bốn số ở đơn GrabFood", _loai(pt="GrabFood", ma="3621", nguon="GrabFood"), ["khac_so_chu_so"])
	la("hai hoá đơn còn nguyên", [_xem(a), _xem(b)], truoc)


@ca("v1307 thật: đang có bill tạm tính cùng món, cùng tiền thì nhắc; đã thu hoặc khác điểm thì im")
def _bill_cho():
	a = _bill()[0]
	diem = "KT" + frappe.generate_hash(length=6).upper()
	frappe.db.set_value(SI, a, {"vgb_tam_tinh": 1, "vgb_huy": 0, "vgb_quay": diem, "posting_date": nowdate()}, update_modified=False)
	truoc = _xem(a)
	mon = frappe.as_json([{"item_code": d.item_code, "qty": d.qty} for d in frappe.get_doc(SI, a).items])
	k = dict(pt="Tiền mặt", nguon="Tại chỗ", tien=frappe.db.get_value(SI, a, "grand_total"), mon=mon)
	la("cùng điểm", _loai(quay=diem, **k), ["bill_cho"])
	la("điểm khác", _loai(quay=diem + "X", **k), [])
	la("bill còn nguyên", _xem(a), truoc)
	frappe.db.set_value(SI, a, "vgb_tam_tinh", 0, update_modified=False)
	la("đã thu thì im", _loai(quay=diem, **k), [])


@ca("v1307 thật: người không bán hàng không hỏi được")
def _quyen():
	def hoi():
		try:
			bh.soi_nham(pt="Tiền mặt", ma="GF-1")
		except frappe.PermissionError:
			frappe.local.message_log = []
			return 1
		except frappe.ValidationError:
			frappe.local.message_log = []
			return 1
		return 0
	kq = []
	_la_nguoi(_nguoi("Employee"), lambda: kq.append(hoi()))
	dung("bị từ chối", kq == [1])
