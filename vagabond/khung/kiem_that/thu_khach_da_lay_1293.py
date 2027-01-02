"""v1298 ca TÍCH HỢP: quầy bấm Khách đã lấy ở thẻ Thu tại quầy, màn Đơn hàng của Sales thấy ngay.

Đơn, vận đơn GIẢ ở một ngày xa, mã đơn giả riêng của ca. Không đọc đơn thật, mọi thứ lùi về điểm lưu.
"""

import frappe
from frappe.utils import add_days, nowdate

from vagabond import so_don, thu_ho_quay, van_don
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _don, _la_nguoi, _nguoi

NGAY_XA = 3730


@ca("v1298 thật: quầy ghi Khách đã lấy thì vận đơn đóng, thẻ quầy và màn Đơn hàng Madeleine cùng thấy; bấm lần hai bị chặn")
def _khach_da_lay():
	ngay = str(add_days(nowdate(), NGAY_XA))
	ma = "KT1293" + frappe.generate_hash(length=8).upper()
	chung = {"kenh": "Khách tự lấy", "cach_nhan": "Tự lấy", "trang_thai": "Chờ khách lấy"}
	huy = _don("Q1", ngay, pancake_id=ma, **dict(chung, trang_thai="Huỷ"))
	vd = _don("Q2", ngay, pancake_id=ma, **chung)
	khac = _don("Q3", ngay, pancake_id=ma + "X", **chung)

	def the():
		x = [{"ma": "DW-GIA"}]
		khong_nem("đọc vận đơn của thẻ", lambda: thu_ho_quay._gan_trao_banh(x, {"DW-GIA": ma}))
		return x[0].get("lay")

	def quay():
		la("có nút, đúng vận đơn còn hiệu lực, chưa tới ngày", the(), {"vd": vd, "da": 0, "toi": 0})
		# Mã giả không có trên Pancake: gỡ trước khi ghi đã giao để ca không gọi ra ngoài, xong gắn lại.
		frappe.db.set_value("Van Don", vd, "pancake_id", "", update_modified=False)
		giao = {"cach_nhan": "Giao tận nơi", "kenh": "Grab", "trang_thai": "Chờ giao"}
		frappe.db.set_value("Van Don", vd, giao, update_modified=False)
		try:
			van_don.giao_xong(vd, khach_lay=1)
		except frappe.ValidationError:
			frappe.local.message_log = []
		else:
			dung("đơn vừa đổi sang giao tận nơi phải bị chặn", False)
		la("vẫn chờ giao", frappe.db.get_value("Van Don", vd, "trang_thai"), "Chờ giao")
		frappe.db.set_value("Van Don", vd, chung, update_modified=False)
		khong_nem("quầy ghi khách đã lấy", lambda: van_don.giao_xong(vd, khach_lay=1))
		frappe.db.set_value("Van Don", vd, "pancake_id", ma, update_modified=False)
		k = the() or {}
		la("thẻ quầy ghi đã lấy", (k.get("vd"), k.get("da")), (vd, 1))
		dung("có giờ lấy", len(k.get("luc") or "") == 16)
		frappe.db.set_value("Van Don", khac, "pancake_id", ma, update_modified=False)
		la("đơn còn vận đơn khác chờ lấy thì vẫn có nút", the(), {"vd": khac, "da": 0, "toi": 0})
		frappe.db.set_value("Van Don", khac, "pancake_id", ma + "X", update_modified=False)
		try:
			van_don.giao_xong(vd, khach_lay=1)
		except frappe.ValidationError:
			frappe.local.message_log = []
		else:
			dung("bấm lần hai phải bị chặn", False)
		theo = {r["vd"]: r["nhom"] for r in so_don.danh_sach(ngay, ngay)["rows"] if r.get("vd")}
		la("màn Đơn hàng Madeleine của Sales", {k: theo.get(k) for k in (vd, khac)}, {vd: "xong", khac: "lay"})

	_la_nguoi(_nguoi("Sales User"), quay)
	la("vận đơn khác giữ nguyên", frappe.db.get_value("Van Don", [["name", "=", khac]], "trang_thai"), "Chờ khách lấy")
	la("vận đơn đã huỷ giữ nguyên", frappe.db.get_value("Van Don", huy, "trang_thai"), "Huỷ")
