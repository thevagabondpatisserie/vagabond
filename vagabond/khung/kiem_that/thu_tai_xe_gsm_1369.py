"""v1369 ca TÍCH HỢP: máy hỏi GreenSM rồi đổi vận đơn, trên ERPNext thật. Vận đơn GIẢ ở ngày xa, hãng giả, không gọi ra ngoài."""

import datetime

import frappe
from frappe.utils import add_days, get_datetime, now_datetime, nowdate

from vagabond import greensm, link_chuyen, tai_xe_gsm, tin_tu_dong, van_don
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _don

NGAY_XA = 3795


def _o(ten, *o):
	r = frappe.db.get_value("Van Don", ten, list(o), as_dict=True)
	return [r[k] or "" for k in o]


def _v(tt, giao="ARRIVING", phut=5, them=()):
	luc = str(int((now_datetime() - datetime.datetime(1970, 1, 1)).total_seconds()) - 7 * 3600 - phut * 60)
	return {"status": tt, "driver": {"name": "Tài Xế Giả", "phone_number": "+84900000001"}, "vehicle": {"license_plate": "59X1-000.00"},
		"path": [{"type": "PICK UP", "status": "COMPLETED"}, {"type": "DROP OFF", "status": giao, "complete_time": luc}] + list(them)}


@ca("v1369 thật: GreenSM báo tài xế, giao xong, giao hỏng, huỷ thì vận đơn đổi đúng; cuốc ghi tay, chuyến đã đổi, hãng hỏng thì KHÔNG tự đóng đơn")
def _tai_xe():
	ngay, hang, tin, bao, loi = str(add_days(nowdate(), NGAY_XA)), {}, [], [], []
	be = {"order": {"engagement_id": 1000000001, "status_text": "Tài xế đã giao hàng"}, "driver": {"name": "Tài Xế Be Giả", "phone": "+84900000002"},
		"order_proof": {"proof": {"deliveries": [{"address": "1 Đường Thử", "unix_delivered_at": 1798790400}]}}}
	cu = (greensm.goi, greensm.co_khoa, greensm.dang_thu, link_chuyen._goi, tin_tu_dong.sau_van_don, van_don._bao_tai_xe_huy, tai_xe_gsm._ghi_loi, frappe.db.commit, van_don._chuong_sales)

	def goi(c, duong, body=None, phuong_thuc="POST"):
		v = hang[duong.split("/orders/")[1].split("?")[0]]
		if callable(v):
			v = v()
		if isinstance(v, Exception):
			raise v
		return {"data": v}

	def don(ma, **k):
		hang["GIA1369" + ma] = None
		return _don("T" + ma, ngay, kenh="GreenSM", booking_id="GIA1369" + ma, tracking_url="https://tracking.greensm.com/Gia" + ma, **k)

	greensm.goi, greensm.co_khoa, greensm.dang_thu = goi, lambda c: True, lambda c: False
	link_chuyen._goi = lambda duong, goc=None: be if goc else _v("COMPLETED", "COMPLETED")
	tin_tu_dong.sau_van_don = lambda d, ma: tin.append((d.name, ma))
	van_don._bao_tai_xe_huy = lambda d: bao.append(d.name)
	van_don._chuong_sales = lambda d, *a: bao.append("hong:" + d.name)
	tai_xe_gsm._ghi_loi = lambda ten, chu: loi.append(ten)
	frappe.db.commit = lambda *a, **k: None  # cả ca lùi về điểm lưu
	try:
		chay, xong, lau, hong, huy, quay, tay, mat, doi = don("A"), don("B"), don("C"), don("D"), don("E"), don("F", diem_pickup=van_don.pickup.ds()[0]["ma"]), don("G"), don("H"), don("I")
		huy_cu, khong_gio, khong_gio_moi = don("K"), don("L"), don("M")
		tu_be = _don("TBE", ngay, kenh="BE", booking_id="1000000001", tracking_url="https://tracking.be.com.vn/GiaThu123")
		frappe.db.set_value("Van Don", tay, {"cuoc_ngoai": "CX-GIA-1369"}, update_modified=False)
		ds = [chay, xong, lau, hong, huy, huy_cu, khong_gio, khong_gio_moi, quay, tay, doi, tu_be]
		hang.update({"GIA1369A": _v("IN PROCESS"), "GIA1369B": _v("COMPLETED", "COMPLETED"), "GIA1369C": _v("COMPLETED", "COMPLETED", 300), "GIA1369D": _v("COMPLETED", "FAILED", them=[{"type": "RETURN", "status": "COMPLETED"}]),
			"GIA1369E": _v("CANCELLED"), "GIA1369K": _v("CANCELLED"), "GIA1369F": _v("COMPLETED", "COMPLETED")})

		def doi_cuoc():
			# Sales đổi sang cuốc khác đúng lúc máy đang chờ hãng trả lời về cuốc cũ.
			frappe.db.set_value("Van Don", doi, "booking_id", "GIA-CUOC-MOI", update_modified=False)
			return _v("COMPLETED", "COMPLETED")
		hang["GIA1369I"] = doi_cuoc
		thieu = _v("COMPLETED", "COMPLETED")
		thieu["path"][1]["complete_time"] = ""
		hang.update({"GIA1369L": thieu, "GIA1369M": thieu})
		for x in (huy, khong_gio_moi):
			d = frappe.get_doc("Van Don", x)
			frappe.db.set_value("Van Don", x, "tai_xe", tai_xe_gsm.o_luu(tai_xe_gsm.doc_chuyen(_v("ASSIGNED")), d, now_datetime()), update_modified=False)
		la("hỏi đủ", tai_xe_gsm.quet(ds), 12)
		vd = frappe.get_doc("Van Don", chay)
		la("đang giao, có số tài xế", (vd.trang_thai, tai_xe_gsm.o_xem(vd)["sdt"], tai_xe_gsm.o_xem(vd)["ten"]), ("Đang giao", "0900000001", "Tài Xế Giả"))
		la("giao xong", (_o(xong, "trang_thai"), _o(lau, "trang_thai")), (["Đã giao"], ["Đã giao"]))
		la("thiếu giờ giao: vẫn đã giao", (_o(khong_gio, "trang_thai"), _o(khong_gio_moi, "trang_thai")), (["Đã giao"], ["Đã giao"]))
		dung("giờ giao là giờ thật của hãng", abs((now_datetime() - get_datetime(_o(lau, "giao_luc")[0])).total_seconds() - 18000) < 120)
		la("người giao không bị ghi là máy", _o(xong, "shipper"), [""])
		la("giao hỏng", _o(hong, "trang_thai", "ly_do_loi"), ["Không giao được", tai_xe_gsm.LY_DO_HONG])
		la("huỷ thì gỡ cuốc, về Chờ giao", _o(huy, "trang_thai", "booking_id", "tracking_url"), ["Chờ giao", "", ""])
		la("chở ra quầy: chờ khách lấy, chưa phải đã giao", _o(quay, "trang_thai", "giao_luc"), [van_don.pickup.TRANG_THAI, ""])
		la("cuốc ghi tay: chỉ hiện tài xế, không tự đóng", (_o(tay, "trang_thai"), tai_xe_gsm.o_xem(frappe.get_doc("Van Don", tay))["ten"]), (["Đang giao"], "Tài Xế Giả"))
		k = tai_xe_gsm.o_xem(frappe.get_doc("Van Don", tu_be))
		la("Be báo đã giao: có số tài xế, nhắc Sales, không tự đóng", (_o(tu_be, "trang_thai"), k["sdt"], k["viec"]), (["Đang giao"], "0900000002", "xong"))
		la("cuốc vừa đổi: không đụng", _o(doi, "trang_thai", "tai_xe"), ["Đang giao", ""])
		la("giao lâu rồi thì không nhắn khách nữa", sorted(tin), sorted([(xong, "giao_xong"), (khong_gio_moi, "giao_xong"), (huy, "tai_xe_huy"), (quay, "san_sang")]))
		la("báo Sales", sorted(bao), sorted([huy, huy_cu, "hong:" + hong]))
		# Sửa link, giữ mã cuốc: người cũ hết hiệu lực, link mới được hỏi ngay dù chuyến cũ đã kết thúc.
		frappe.db.set_value("Van Don", tu_be, "tracking_url", "https://tracking.be.com.vn/GiaThu456", update_modified=False)
		be["order"]["status_text"], be["order_proof"] = "Tài xế đang giao hàng", {}
		la("sửa link: hỏi lại", (tai_xe_gsm.quet([tu_be]), tai_xe_gsm.o_xem(frappe.get_doc("Van Don", tu_be))["viec"]), (1, ""))
		hang["GIA1369H"] = greensm.LoiGsm("hãng hỏng")
		la("hãng hỏng", (tai_xe_gsm.quet([mat]), loi, _o(mat, "trang_thai", "tai_xe")), (1, [mat], ["Đang giao", ""]))
		dung("vẫn ghi giờ hỏi để nhường lượt", bool(_o(mat, "tai_xe_luc")[0]))
		n = len(tin)
		la("quét lại: chỉ còn hai chuyến đang chạy, không nhắn thêm", (tai_xe_gsm.quet([chay, xong, lau, hong, huy, quay, tay, tu_be]), len(tin)), (2, n))
	finally:
		(greensm.goi, greensm.co_khoa, greensm.dang_thu, link_chuyen._goi, tin_tu_dong.sau_van_don, van_don._bao_tai_xe_huy, tai_xe_gsm._ghi_loi, frappe.db.commit, van_don._chuong_sales) = cu
