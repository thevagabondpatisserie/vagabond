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


@ca("v1134 mã riêng của nguồn (anh Việt 28/12 09:31): mã web, số Pancake, phiếu tặng thành chip; trùng mã chính thì thôi; đọc có gạch hay không đều là một mã")
def _ma_nguon():
	web = {"ma": "VGB2612E0001", "ma_goc": [("Mã web", "DW-2612-00123")]}
	la("đơn web", t.ma_nguon(web), [{"nhan": "Mã web", "ma": "DW-2612-00123"}])
	la("đơn web cũ còn số Pancake", t.ma_nguon(dict(web, vdo={"ma_don": "101999"})),
		[{"nhan": "Mã web", "ma": "DW-2612-00123"}, {"nhan": "Pancake", "ma": "101999"}])
	la("mã web đang là mã chính", t.ma_nguon({"ma": "DW-2612-00123", "ma_goc": [("Mã web", "DW-2612-00123")]}), [])
	la("đơn Pancake: số Pancake là mã chính", t.ma_nguon({"ma": "101999", "vdo": {"ma_don": "101999"}}), [])
	la("đơn tặng", t.ma_nguon({"ma": "VGB2612E0002"}, "TQV-2026-00012"), [{"nhan": "Phiếu tặng", "ma": "TQV-2026-00012"}])
	goc = t.dong("web", "VGB2612E0001", "2026-12-28", "Khách Giả", [], pancake_id="VGB2612E0001")
	goc["ma_goc"] = [("Mã web", "DW-2612-00123")]
	la("bước gộp vận đơn không làm rơi mã của nguồn", [r["ma"] for r in t.ma_nguon(t.gop_van_don([goc], [])[0])], ["DW-2612-00123"])
	la("bỏ gạch, viết thường", [t.ma_tran(x) for x in ("dw-2612-00123", "DW261200123", " O2O 261228 00007 ", None)],
		["DW261200123", "DW261200123", "O2O26122800007", ""])
	la("chuỗi nào là mã", [t.giong_ma(x) for x in ("DW-2612-00123", "00123", "0900000123", "+84 900 000 123", "Lan", "croissant", "1042", "'; drop")],
		[True, True, False, False, False, False, False, False])


@ca("v1134 tìm ở mọi ngày: đơn gốc và vận đơn của nó là một dòng; dòng có ngày thắng dòng chưa có ngày")
def _gop_tim():
	x = lambda ma, khoa, ngay: {"ma": ma, "khoa": khoa, "ngay": ngay}
	la("gộp", [r["ma"] for r in t.gop_tim_ma([x("DW-1", "P1", "2026-11-02"), x("101", "P1", "2026-11-02"), x("O2O-1", "O2O-1", ""), x("TQV-1", "P2", ""), x("102", "P2", "2026-11-03")])],
		["DW-1", "O2O-1", "102"])


@ca("v1134 bánh đứng trước phụ thu giao hàng, dĩa, nĩa (cả chữ lẫn ảnh), mỗi nhóm giữ thứ tự trên đơn")
def _banh_truoc():
	mon = [{"ma": x} for x in ("PHU-THU", "DIA", "BANH-A", "NIA", "BANH-B")]
	xep, so = t.banh_truoc(mon, {"BANH-A": 1, "BANH-B": 1})
	la("thứ tự, số bánh", ([m["ma"] for m in xep], so), (["BANH-A", "BANH-B", "PHU-THU", "DIA", "NIA"], 2))
	la("đơn chỉ có đồ kèm thì giữ nguyên", t.banh_truoc(mon[:2], {}), (mon[:2], 0))


@ca("v1134 nạp cả màn: chip mã riêng trên thẻ và đơn, ô tìm nhận mọi mã, mã ngoài khoảng ngày thì tìm ở máy chủ rồi mở đúng ngày (hanh_vi/ma_nguon_don_1134.js)")
def _man_ma():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "ma_nguon_don_1134.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
