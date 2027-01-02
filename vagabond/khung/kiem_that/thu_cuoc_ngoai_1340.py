"""v1360 ca TÍCH HỢP: ghi cuốc xe đặt ở app của hãng, chạy trên ERPNext thật.

Vận đơn GIẢ ở ngày xa, đăng nhập Sales rồi gọi đúng cửa app gọi. Không đụng vận đơn thật, không gọi hãng xe,
không gọi mô hình đọc ảnh, mọi thứ lùi về điểm lưu. Cuốc xe không ghi sổ: chỉ ghi ô cước trên vận đơn."""

import json

import frappe
from frappe.utils import add_days, nowdate

from vagabond import chong_nham, cuoc_ngoai, link_chuyen, van_don
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _bi_chan, _don, _la_nguoi, _nguoi

NGAY_XA = 3790


def _o(ten, *o):
	r = frappe.db.get_value("Van Don", ten, list(o), as_dict=True)
	return [r[k] or "" for k in o]


def _phi(*ten):
	return [int(frappe.db.get_value("Van Don", t, "phi_giao") or 0) for t in ten]


def _dau(ten):
	"""Dấu cuốc như màn vừa mở ra."""
	d = frappe.get_doc("Van Don", ten)
	return cuoc_ngoai.dau_cuoc(frappe.get_all("Van Don", filters={"cuoc_ngoai": d.cuoc_ngoai}, fields=list(cuoc_ngoai.O_DAU)) if d.cuoc_ngoai else [d])


def _luu(ten, don, thay=None, **du):
	du.setdefault("dau", _dau(ten))
	return cuoc_ngoai.luu(ten, json.dumps(dict({"kenh": "BE", "don": [{"name": n, "km": km} for n, km in don]}, **du)), json.dumps(thay) if thay else None)


def _nem(nhan, ham, chu):
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.local.message_log = []
		return dung("%s: %s" % (nhan, e), chu in str(e))
	dung(nhan + ": phải báo lỗi", False)


@ca("v1360 thật: một cuốc ba đơn lưu đủ ô, tổng cước khớp; đơn chuyển cho nhân viên giao thì rời cuốc và cước dồn lại; bỏ đơn thì về Cần phân công")
def _nhieu_diem():
	ngay, sales, giao = str(add_days(nowdate(), NGAY_XA)), _nguoi("Sales User"), _nguoi("Shipper")
	a, b, c, d = [_don("C%d" % i, ngay, trang_thai="Chờ giao") for i in range(4)]
	gd = van_don.pickup.ds()[0]["ma"]

	def lam():
		kq = _luu(a, [(a, 1), (b, 2), (c, 3)], ma="#gia-1340a", ma_giam="THU10", tra=100001, giam=9000, diem_lay=gd, link="Xem https://gia.be.com.vn/t/" + "9" * 200)
		la("ba đơn", (kq.get("ok"), kq.get("so_don")), (1, 3))
		la("tổng đúng bằng cước thật", sum(_phi(a, b, c)), 100001)
		la("chia theo km", _phi(c)[0] in (50000, 50001), True)
		for x in (a, b, c):
			la("đủ ô " + x, _o(x, "booking_id", "kenh", "shipper", "trang_thai", "ma_giam_gia", "diem_lay", "cuoc_tong", "cuoc_giam"), ["GIA-1340A", "BE", "", "Đang giao", "THU10", gd, 100001, 9000])
			la("link dài không bị cắt " + x, len(_o(x, "tracking_url")[0]), 224)
		lk = _o(a, "tracking_url")[0]
		la("link đã gắn cuốc khác thì báo, cùng cuốc thì không", (len(cuoc_ngoai.doc_link(lk, d)["trung"]), cuoc_ngoai.doc_link(lk, b)["trung"]), (3, []))
		goi, cu = [], link_chuyen._goi
		diem = [{"type": t, "name": n, "address": o, "latitude": 10 + i, "longitude": 106} for i, (t, n, o) in enumerate((("PICK UP", "Bếp", "1 Bếp Giả"), ("DROP OFF", "Khách Giả", "9 Đường Không Có")))]
		link_chuyen._goi = lambda duong: goi.append(duong) or {"id": "GIA0000001", "path": diem, "distance": 4, "fee": {"total_pay": 29000}}
		try:
			lx = cuoc_ngoai.doc_link("https://tracking.greensm.com/Gia123", d)
			la("đọc link GreenSM ra cuốc, không ghi gì vào đơn", (lx["cuoc"]["ma"], lx["cuoc"]["tra"], lx["cuoc"]["diem"][0]["don"], _o(d, "booking_id", "tracking_url")), ("GIA0000001", 29000, [d], ["", ""]))
			la("link hãng khác thì không hỏi ra ngoài", (cuoc_ngoai.doc_link(lk, d)["cuoc"], len(goi)), (None, 1))
			link_chuyen._goi = lambda duong: None
			la("hãng không trả lời: vẫn có link", (cuoc_ngoai.doc_link("https://tracking.greensm.com/Gia123", d)["cuoc"], cuoc_ngoai.doc_link("https://tracking.greensm.com/Gia123", d)["hang"]), (None, "GreenSM"))
		finally:
			link_chuyen._goi = cu
		la("đơn không chọn giữ nguyên", _o(d, "booking_id", "kenh", "trang_thai"), ["", "Shipper nội bộ", "Chờ giao"])
		van_don.gan_shipper(b, giao)
		la("đơn rời cuốc sạch dấu", _o(b, "cuoc_ngoai", "booking_id", "cuoc_tong", "phi_giao", "shipper"), ["", "", "", "", giao])
		la("rời cuốc thì hết link tài xế", _o(b, "tracking_url"), [""])
		la("hai đơn còn lại gánh đủ", (sum(_phi(a, c)), _phi(a)[0] in (25000, 25001)), (100001, True))
		kq = _luu(a, [(a, 0)], ma="GIA-1340A", tra=80000)
		la("bỏ đơn C: một mình A gánh", (_phi(a, c), _o(c, "cuoc_ngoai", "booking_id", "kenh", "trang_thai")), ([80000, 0], ["", "", "Shipper nội bộ", "Chờ giao"]))
		m = cuoc_ngoai.mo(a)
		la("mở lại đúng cái đã lưu", (m["cuoc"]["ma"], m["cuoc"]["tra"], m["cuoc"]["don"]), ("GIA-1340A", 80000, [a]))
		dung("đơn cùng ngày để chọn đi chung", {b, c, d} <= {x["name"] for x in m["don"]})

	_la_nguoi(sales, lam)
	_la_nguoi(giao, lambda: _bi_chan("nhân viên giao hàng không ghi được cước", lambda: _luu(a, [(a, 0)], ma="X", tra=1)))
	_la_nguoi(giao, lambda: _bi_chan("nhân viên giao hàng không mở được", lambda: cuoc_ngoai.mo(a)))


@ca("v1360 thật: mã trùng thì hỏi rồi mới ghép; đơn đã đối soát, đã huỷ không ghi được và không bị đổi tiền; người sau bấm với màn cũ thì hỏi lại")
def _chan():
	ngay, sales = str(add_days(nowdate(), NGAY_XA + 1)), _nguoi("Sales User")
	a, b, c, h, d = [_don("E%d" % i, ngay, trang_thai="Huỷ" if i == 3 else "Chờ giao") for i in range(5)]

	def lam():
		_luu(a, [(a, 0)], ma="GIA1340B", tra=60000)
		kq = _luu(b, [(b, 0)], ma="gia-1340.b", tra=60000)
		la("hỏi trước khi ghép, chưa ghi", ([x["k"].split(":")[0] for x in kq["hoi"]], _o(b, "booking_id", "phi_giao")), (["gop"], ["", ""]))
		_luu(b, [(b, 0)], ma="gia-1340.b", tra=60000, dong_y=[x["k"] for x in kq["hoi"]])
		la("ghép: chia đều, không tính hai lần", _phi(a, b), [30000, 30000])
		la("một mã là một cuốc khi sao kê về", [(x["ma"], x["tong"], sorted(x["don"])) for x in cuoc_ngoai.cuoc_cho_sao_ke(ngay, ngay)], [("GIA-1340.B", 60000, sorted([a, b]))])
		x = frappe.get_doc("Van Don", d)
		x.update({"kenh": "Ahamove", "booking_id": "gia-1340-x"})
		x.flags.ignore_permissions = True
		x.save()
		_nem("mã của xe gọi từ hệ thống, gõ khác dấu gạch", lambda: _luu(c, [(c, 0)], ma="GIA1340X", tra=1000), "đã gọi từ hệ thống")
		_nem("đơn huỷ", lambda: _luu(h, [(h, 0)], ma="GIA1340C", tra=1000), "đã huỷ")
		cu = {c: chong_nham.thay_cua(frappe.db.get_value("Van Don", c, list(chong_nham.O_THAY), as_dict=True))}
		_luu(c, [(c, 0)], ma="GIA1340D", tra=10000)
		dung("màn cũ: hỏi lại", _luu(c, [(c, 0)], thay=cu, ma="GIA1340E", tra=20000).get("xung_dot"))
		la("chưa ghi đè", _o(c, "booking_id"), ["GIA1340D"])
		_nem("gọi xe chồng lên cuốc đã ghi", lambda: van_don.book_xe(c, "GreenSM"), "")

	_la_nguoi(sales, lam)
	frappe.db.set_value("Van Don", b, "da_doi_soat", 1)

	def khoa():
		_nem("bỏ đơn đã đối soát khỏi cuốc", lambda: _luu(a, [(a, 0)], ma="GIA1340B", tra=60000), "đã đối soát")
		_nem("ghi lên đơn đã đối soát", lambda: _luu(b, [(b, 0)], ma="GIA1340B", tra=99000), "đã đối soát")
		la("tiền giữ nguyên", _phi(a, b), [30000, 30000])

	_la_nguoi(sales, khoa)


@ca("v1360 thật: hai người cùng mở một cuốc, người trước thêm đơn thì màn cũ lưu phải hỏi, không tự gỡ đơn vừa thêm; đồng ý rồi mà cuốc lại đổi thì hỏi tiếp")
def _hai_nguoi():
	ngay, sales = str(add_days(nowdate(), NGAY_XA + 3)), _nguoi("Sales User")
	a, b, c, d = [_don("G%d" % i, ngay, trang_thai="Chờ giao") for i in range(4)]

	def lam():
		_luu(a, [(a, 0), (b, 0)], ma="GIA1340H", tra=60000)
		cu = cuoc_ngoai.mo(a)["dau"]
		la("dấu màn mở bằng dấu lúc lưu tính", cu, _dau(a))
		_luu(b, [(a, 0), (b, 0), (c, 0)], ma="GIA1340H", tra=90000)
		kq = _luu(a, [(a, 0), (b, 0)], dau=cu, ma="GIA1340H", tra=60000)
		la("hỏi, chưa ghi gì", ([x["k"].split(":")[0] for x in kq["hoi"]], _phi(a, b, c), _o(c, "booking_id", "trang_thai")), (["doi"], [30000, 30000, 30000], ["GIA1340H", "Đang giao"]))
		ok = [x["k"] for x in kq["hoi"]]
		_luu(b, [(a, 0), (b, 0), (c, 0), (d, 0)], ma="GIA1340H", tra=120000)
		la("lời đồng ý cũ không dùng cho lần đổi sau", [x["k"] in ok for x in _luu(a, [(a, 0), (b, 0)], dau=cu, ma="GIA1340H", tra=60000, dong_y=ok)["hoi"]], [False])
		kq = _luu(a, [(a, 0), (b, 0)], dau=cu, ma="GIA1340H", tra=60000)
		la("đồng ý đúng trạng thái thì ghi", _luu(a, [(a, 0), (b, 0)], dau=cu, ma="GIA1340H", tra=60000, dong_y=[x["k"] for x in kq["hoi"]]).get("ok"), 1)
		la("tiền khớp", (_phi(a, b, c, d), _o(c, "booking_id")), ([30000, 30000, 0, 0], [""]))

	_la_nguoi(sales, lam)


@ca("v1364 thật: đơn nhận một cuốc khác thì rời cuốc cũ, đơn đi chung vẫn ở cuốc cũ và gánh đủ cước; chưa đồng ý thì không ghi gì")
def _cuoc_moi():
	ngay, sales = str(add_days(nowdate(), NGAY_XA + 4)), _nguoi("Sales User")
	a, b, c = [_don("H%d" % i, ngay, trang_thai="Chờ giao") for i in range(3)]

	def lam():
		_luu(a, [(a, 0), (b, 0), (c, 0)], ma="GIA1340K", tra=90000)
		kq = _luu(b, [(b, 2)], ma="GIA1340L", tra=29000, cuoc_moi=1)
		la("hỏi, chưa ghi", ([x["k"].split(":")[0] for x in kq["hoi"]], _phi(a, b, c)), (["chuyen"], [30000, 30000, 30000]))
		la("đồng ý thì ghi", _luu(b, [(b, 2)], ma="GIA1340L", tra=29000, cuoc_moi=1, dong_y=[x["k"] for x in kq["hoi"]]).get("so_don"), 1)
		la("tiền từng cuốc khớp", _phi(a, b, c), [45000, 29000, 45000])
		la("đơn đi chung giữ cuốc cũ", [_o(x, "booking_id", "kenh", "trang_thai") for x in (a, c)], [["GIA1340K", "BE", "Đang giao"]] * 2)
		la("hai cuốc khi sao kê về", sorted((x["ma"], x["tong"], len(x["don"])) for x in cuoc_ngoai.cuoc_cho_sao_ke(ngay, ngay)), [("GIA1340K", 90000, 2), ("GIA1340L", 29000, 1)])
		la("cùng mã khác dấu gạch thì vẫn là một cuốc, không gỡ đơn đi chung", (_luu(a, [(a, 0)], ma="gia-1340k", tra=80000, cuoc_moi=1).get("so_don"), _phi(a, c)), (2, [40000, 40000]))

	_la_nguoi(sales, lam)


@ca("v1360 thật: sao kê hãng về khớp đúng cuốc theo mã và báo lệch cước; cước trống khác cước 0 đồng")
def _sao_ke():
	ngay, sales = str(add_days(nowdate(), NGAY_XA + 2)), _nguoi("Sales User")
	a, b = [_don("F%d" % i, ngay, trang_thai="Chờ giao") for i in range(2)]

	def lam():
		_luu(a, [(a, 0)], kenh="GreenSM", ma="GIA1340F", tra="")
		la("chưa có cước", _o(a, "cuoc_da_ghi"), [""])
		_luu(b, [(b, 0)], kenh="GreenSM", ma="GIA1340G", tra=0)
		la("cước 0 đồng là đã ghi", _o(b, "cuoc_da_ghi"), [1])
		_luu(a, [(a, 0)], kenh="GreenSM", ma="GIA1340F", tra=50000)

	_la_nguoi(sales, lam)
	ds = cuoc_ngoai.cuoc_cho_sao_ke(ngay, ngay)
	la("hai cuốc", sorted(x["ma"] for x in ds), ["GIA1340F", "GIA1340G"])
	x = [d for d in ds if d["ma"] == "GIA1340F"][0]
	dung("báo lệch", "LỆCH CƯỚC" in cuoc_ngoai.ghi_chu_cuoc({"loai": "chuyen", "thuc_nhan": 70000}, x, "ma"))
	dung("khớp thì không báo", "LỆCH" not in cuoc_ngoai.ghi_chu_cuoc({"loai": "chuyen", "thuc_nhan": 50000}, x, "ma"))
