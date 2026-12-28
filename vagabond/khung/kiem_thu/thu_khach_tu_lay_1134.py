"""v1134 (anh Việt 28/12/2026 09:04): đơn khách tự lấy qua bước phân công; khách đổi cách nhận thì đơn, tiền, vận đơn theo.
Dữ liệu giả, không đụng site."""

import datetime
import os
import subprocess

from vagabond import so_don_thuan as t
from vagabond import trang_don_thuan
from vagabond.khung.kiem_thu.nen import ca, la

GAN = {"cach_nhan": "Tự lấy", "kenh": "Khách tự lấy", "trang_thai": "Chờ khách lấy", "diem_pickup": "TCV"}


@ca("v1134 đơn gốc đổi cách nhận: vận đơn chưa ai chở thì đổi theo và về Cần phân công; đang có người chở thì không gỡ; vận đơn cũ không bị gỡ điểm")
def _doi():
	giao = {"cach_nhan": "Giao tận nơi", "kenh": "Shipper nội bộ", "trang_thai": "Chờ giao"}
	la("không đổi thì không ghi", [t.theo_cach_nhan(GAN, True), t.theo_cach_nhan(giao, False)], [{}, {}])
	la("tự lấy sang giao: gỡ điểm", t.theo_cach_nhan(GAN, False),
		{"cach_nhan": "Giao tận nơi", "kenh": "Shipper nội bộ", "diem_pickup": "", "trang_thai": "Chờ giao"})
	la("giao sang tự lấy", t.theo_cach_nhan(giao, True), {"cach_nhan": "Tự lấy", "kenh": "Khách tự lấy", "trang_thai": "Chờ giao"})
	la("giao sang tự lấy mà Sales vừa gắn điểm: giữ điểm", t.theo_cach_nhan(dict(giao, diem_pickup="TCV", trang_thai="Chờ khách lấy"), True), {"cach_nhan": "Tự lấy"})
	for ten, o in (("người giao", {"shipper": "a@vi-du.test"}), ("xe đã đặt", {"booking_id": "X1"}), ("đang giao", {"trang_thai": "Đang giao"})):
		la("đang chở (%s): chỉ ghi cách nhận" % ten, t.theo_cach_nhan(dict(GAN, **o), False), {"cach_nhan": "Giao tận nơi"})
	cu = dict(GAN, cach_nhan="")
	la("vận đơn cũ đã gắn điểm: chỉ ghi lần đầu", t.theo_cach_nhan(cu, False), {"cach_nhan": "Giao tận nơi"})
	la("vận đơn cũ chưa gắn gì, đúng cách nhận", t.theo_cach_nhan({"kenh": "Shipper nội bộ", "trang_thai": "Chờ giao"}, False), {"cach_nhan": "Giao tận nơi"})
	la("vận đơn cũ hẹn tự lấy, đơn nay giao", t.theo_cach_nhan({"kenh": "Khách tự lấy", "trang_thai": "Chờ giao"}, False)["kenh"], "Shipper nội bộ")


@ca("v1134 khách hẹn gì đọc theo đơn, không theo người chở; đơn web đổi cách nhận thì dòng theo vận đơn; tiền trả lại")
def _doc():
	la("theo đơn", [t.hen_tu_lay(x) for x in ({"cach_nhan": "Tự lấy", "kenh": "Shipper nội bộ"}, {"cach_nhan": "Giao tận nơi", "kenh": "Khách tự lấy"},
		{"kenh": "Khách tự lấy"}, {"kenh": "BE"})], [True, False, True, False])

	def gop(cach, tu_lay, dia_chi):
		goc = t.dong("web", "W1", "2026-12-28", "Khách Giả", [], diem="TCV", tu_lay=1, pancake_id="VGB2612E0001")
		vd = t.dong("tay", "W1", "2026-12-28", "Khách Giả", [], tu_lay=tu_lay, dia_chi=dia_chi, pancake_id="VGB2612E0001")
		vd["vdo"] = {"name": "VD1", "trang_thai": "Chờ giao", "cach_nhan": cach}
		r = t.gop_van_don([goc], [{"name": "VD1", "pancake_id": "VGB2612E0001", "trang_thai": "Chờ giao", "tien_thu_ho": 0, "dong": vd}])[0]
		return r["tu_lay"], r["dia_chi"], r["diem"]

	la("web tự lấy nay giao", gop("Giao tận nơi", 0, "1 Đường Giả"), (0, "1 Đường Giả", "TCV"))
	la("vận đơn cũ chưa ghi cách nhận thì theo đơn web", gop("", 0, "")[0], 1)
	la("tiền trả lại", [t.con_tra_lai(*x) for x in ((500000, 535000), (500000, 500000), (500000, 0), (0, None), (500000, 500000.4))], [35000, 0, 0, 0, 0])


@ca("v1134 trang của khách: gắn điểm lấy trước ngày nhận thì chưa báo bánh sẵn sàng")
def _trang():
	def buoc(ngay):
		r = trang_don_thuan.dung_hanh({"tong": 1, "thanh_toan": "chuyen_khoan", "da_tra": 1, "tai_quay": 1, "ngay": ngay, "khung_gio": "9h - 11h", "ma_don": "X"},
			{"trang_thai": "Chờ khách lấy"}, datetime.datetime(2026, 12, 28, 8, 0))
		return [b["kieu"] for b in r["buoc"]][2]

	la("hôm nay, ngày mai", [buoc("2026-12-28"), buoc("2026-12-29")], ["dang", "cho"])


@ca("v1134 nạp cả màn: hẹn tự lấy vẫn phân công, điểm khách hẹn đứng đầu, đổi tự lấy và giao có tính tiền, luôn có lối chỉ phân công (hanh_vi/khach_tu_lay_1134.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "khach_tu_lay_1134.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
