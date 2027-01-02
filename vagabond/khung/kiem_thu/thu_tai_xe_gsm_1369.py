"""v1371 (Loan Anh 01/01/2027): gọi xe GreenSM từ đơn thì hiện tên, số điện thoại tài xế; giao xong thì đơn tự Đã giao.

Đường lỗi bộ ca này chặn: chuyến kết thúc vì mang bánh VỀ mà máy ghi Đã giao; tài xế cũ bỏ chuyến mà số cũ còn hiện;
cuốc ghi tay bằng link dán (có thể là link của khách khác) mà máy tự đóng đơn. Dữ liệu giả cùng dạng tài liệu GreenSM."""

import datetime as dt
import json

from vagabond import cuoc_ngoai as cn, link_chuyen as lc, tai_xe_gsm as g
from vagabond.khung.kiem_thu.nen import ca, la

TX = {"name": "Tài Xế Giả", "phone_number": "+84900000001"}
XE = {"model": "Xe Giả", "license_plate": "59X1-000.00", "vehicle_color_name": "Xanh"}


def _v(tt, lay="COMPLETED", giao=("ARRIVING",), them=(), **k):
	duong = [{"type": "PICK UP", "status": lay, "complete_time": "1798790000"}] + [
		{"type": "DROP OFF", "status": s, "complete_time": str(1798790400 + 60 * i)} for i, s in enumerate(giao)] + list(them)
	return dict({"id": "GIA1", "status": tt, "driver": TX, "vehicle": XE, "path": duong}, **k)


@ca("v1371 THUẦN: đọc tài xế, tình trạng từng chặng; số +84 thành số bấm gọi được")
def _():
	k = g.doc_chuyen(_v("IN PROCESS"))
	la("tài xế", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Tài xế đang giao", "Tài Xế Giả", "0900000001", "59X1-000.00", "Xe Giả xanh"])
	la("các chặng", [g.doc_chuyen(x)["tt"] for x in (_v("ASSIGNED", "ARRIVING", ("CREATED",)), _v("IN_PROCESS", "ARRIVED", ("CREATED",)), _v("IN PROCESS", giao=("NEARED_50M",)))],
		["Tài xế đang tới lấy bánh", "Tài xế đang tới lấy bánh", "Tài xế sắp tới nơi giao"])
	la("dữ liệu lạ", [g.doc_chuyen(x) for x in (None, [], {}, "x", {"status": ""})], [None] * 5)
	la("thiếu tài xế, số lạ", [g.doc_chuyen(_v("ASSIGNED", driver=d))["sdt"] for d in (None, {}, {"phone_number": "abc"}, {"phone_number": "123"})], [""] * 4)


@ca("v1371 THUẦN: tài xế cũ bỏ chuyến, hãng tìm lại xe thì KHÔNG còn hiện tên, số của người cũ")
def _():
	k = g.doc_chuyen(_v("FINDING", "CREATED", ("CREATED",)))
	la("sạch", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Đang tìm tài xế", "", "", "", ""])


@ca("v1371 THUẦN: chỉ Đã giao khi MỌI điểm giao xong; mang bánh về, giao hỏng, thiếu điểm giao thì KHÔNG bao giờ là đã giao")
def _():
	k = g.doc_chuyen(_v("COMPLETED", giao=("COMPLETED", "COMPLETED")))
	la("xong, lấy giờ điểm cuối, giờ Việt Nam", (k["viec"], k["xong_luc"]), ("xong", dt.datetime(2027, 1, 1, 15, 1)))
	ve = {"type": "RETURN", "status": "COMPLETED"}
	la("hỏng", [g.doc_chuyen(x)["viec"] for x in (_v("COMPLETED", giao=("FAILED",), them=[ve]), _v("IN PROCESS", giao=("FAILED",)), _v("COMPLETED", giao=("COMPLETED",), them=[ve]),
		_v("COMPLETED", giao=("COMPLETED",), sub_status="RETURNED"), _v("COMPLETED", giao=("COMPLETED", "FAILED")))], ["hong"] * 5)
	la("chưa chắc thì không đổi đơn", [g.doc_chuyen(x)["viec"] for x in (_v("COMPLETED", giao=()), dict(_v("COMPLETED"), path=None), _v("COMPLETED", giao=("COMPLETED", "ARRIVED")))], [""] * 3)
	la("điểm giao xong mà chuyến chưa kết thúc", g.doc_chuyen(_v("IN PROCESS", giao=("COMPLETED",)))["viec"], "")
	la("huỷ", [g.doc_chuyen(_v(x))["viec"] for x in ("CANCELLED", "Canceled")], ["huy", "huy"])
	la("giờ lạ", [g._luc(x) for x in (None, "", "abc", "0", "-5", 1e30)], [None] * 6)


@ca("v1371 THUẦN: đổi cuốc hay chỉ sửa link thì thông tin tài xế cũ tự hết hiệu lực, không cần ai xoá (Codex #1447)")
def _():
	vd = {"kenh": "GreenSM", "booking_id": "A1", "tracking_url": "https://x.example/1"}
	vd["tai_xe"] = g.o_luu(g.doc_chuyen(_v("ASSIGNED")), vd, dt.datetime(2027, 1, 1, 9, 5))
	la("cùng cuốc", (g.o_xem(vd)["sdt"], g.o_xem(vd)["luc"]), ("0900000001", "09:05"))
	la("cuốc khác, gỡ cuốc, hỏng", [g.o_xem(dict(vd, **k)) for k in ({"booking_id": "A2"}, {"booking_id": "", "tracking_url": ""}, {"tai_xe": "{hỏng"}, {"tai_xe": None}, {"tai_xe": json.dumps({"ten": "x"})})], [None] * 5)
	tay = {"kenh": "BE", "cuoc_ngoai": "CX", "booking_id": "A1", "tracking_url": "https://x.example/1"}
	tay["tai_xe"] = g.o_luu(g.doc_chuyen_be(_be(1798790400)), tay, dt.datetime(2027, 1, 1, 9, 5))
	moi = dict(tay, tracking_url="https://x.example/2", tai_xe_luc=dt.datetime(2027, 1, 1, 9, 5))
	la("giữ mã, sửa link: bỏ người cũ, hỏi link mới ngay", (bool(g.o_xem(tay)), g.o_xem(moi), g.den_luot(moi, dt.datetime(2027, 1, 1, 9, 6))), (True, None, True))


@ca("v1371 THUẦN: chỉ coi là việc mới khi máy vừa thấy chuyến còn chạy, để không nhắn khách muộn (Codex #1447)")
def _():
	vd, luc = {"kenh": "GreenSM", "booking_id": "A1"}, dt.datetime(2027, 1, 1, 9, 5)
	co = lambda k: dict(vd, tai_xe=g.o_luu(k, vd, luc))  # noqa: E731
	sau = lambda p: luc + dt.timedelta(minutes=p)  # noqa: E731
	la("vừa thấy, thấy lâu rồi, chưa từng hỏi, đã kết thúc", [g.vua_thay_chay(a, sau(p)) for a, p in ((co(g.doc_chuyen(_v("ASSIGNED"))), 1), (co(g.doc_chuyen(_v("ASSIGNED"))), 46), (vd, 1), (co(g.doc_chuyen(_v("CANCELLED"))), 1))],
		[True, False, False, False])


def _be(giao=None, tt="Tài xế đang giao hàng", don=(), **k):
	"""Chuyến Be giả, cùng dạng trang theo dõi của Be trả."""
	diem = {"address": "9 Đường Giả, Phường Thử", "name": "Khách Giả", "phone_no": "+84900000009", "unix_delivered_at": giao, "images": []}
	return dict({"order": dict({"engagement_id": 1000000001, "order_id": 200000001, "total_fare": 38000, "discount": 7000, "customer_fare": 31000, "status_text": tt}, **dict(don)),
		"driver": {"name": "Tài Xế Be Giả", "phone": "+84900000002", "vehicle_no": "59X2-0000", "vehicle_info": {"brand": "HONDA", "model": "WAVE"}},
		"pickup": {"address": "1 Bếp Giả"}, "delivery": {"address": "9 Đường Giả", "name": "Khách Giả", "phone": "+84900000009", "cancel_reason": ""},
		"order_proof": {"proof": {"deliveries": [diem], "returned": {}}}}, **k)


@ca("v1371 THUẦN: link Be ra mã cuốc, cước gốc, được giảm, thực trả, điểm giao; miền giả thì không đọc")
def _():
	k = cn.doc_tra_loi(lc.doc_chuyen_be(_be()))
	la("cuốc", [k[x] for x in ("hang", "ma", "tra", "giam", "da_huy", "diem_lay")], ["BE", "1000000001", 31000, 7000, 0, "1 Bếp Giả"])
	la("điểm giao", [(d["ten"], d["dia_chi"], d["km"]) for d in k["diem"]], [("Khách Giả", "9 Đường Giả, Phường Thử", 0)])
	la("thiếu bảng điểm thì lấy nơi giao chính", cn.doc_tra_loi(lc.doc_chuyen_be(_be(order_proof=None)))["diem"][0]["dia_chi"], "9 Đường Giả")
	la("được miễn phí khác chưa có cước", [cn.doc_tra_loi(lc.doc_chuyen_be(_be(don={"customer_fare": a, "total_fare": b, "discount": c})))["tra"] for a, b, c in ((0, 7000, 7000), (None, None, None))], [0, None])
	la("dữ liệu lạ", [lc.doc_chuyen_be(x) for x in (None, [], {}, {"order": "x"}, _be(don={"engagement_id": "<b>"}), _be(order_proof=None, delivery=None))], [None] * 6)
	la("huỷ", [cn.doc_tra_loi(lc.doc_chuyen_be(x))["da_huy"] for x in (_be(tt="Đơn hàng đã hủy"), _be(delivery={"address": "x", "cancel_reason": "Khách đổi ý"}))], [1, 1])
	B = "https://tracking.be.com.vn/"
	la("đúng link", [lc.ma_be(x) for x in (B + "GiaThu123", B + "GiaThu123/?a=1")], ["GiaThu123"] * 2)
	goi, cu = [], lc._goi
	lc._goi = lambda *a: goi.append(a)
	try:
		for u in ("https://tracking.be.com.vn.gia.example/GiaThu123", "http://tracking.be.com.vn/GiaThu123", B + "a/../GiaThu123", B + "GiaThu123&x=1", B + "Gia%2F1234", B, "https://gia.be.com.vn/GiaThu123", None):
			la("không đọc %s" % u, (lc.chuyen(u), lc.vi_tri(u), lc.co_doc(u)), (None, None, False))
		la("không gọi ra ngoài", goi, [])
		lc.chuyen(B + "GiaThu123")
		la("gọi đúng địa chỉ cố định", goi, [("/order-detail?token=GiaThu123", "https://tracking.be.com.vn/api")])
	finally:
		lc._goi = cu


@ca("v1371 THUẦN: vị trí xe Be lấy điểm mới nhất, giờ Việt Nam; dòng hỏng thì bỏ")
def _():
	g1 = lambda lat, luc: {"source_latitude": lat, "source_longitude": 106.6, "log_on_unix": luc}  # noqa: E731
	la("mới nhất", lc.doc_vi_tri_be({"logs": [g1(10.5, "1798790000"), g1(10.7, "1798790020"), g1(10.6, "1798790010"), g1(None, "1798799999"), g1(10.9, "x"), "x"]}),
		{"lat": 10.7, "lng": 106.6, "luc": dt.datetime(2027, 1, 1, 14, 53, 40)})
	la("không có", [lc.doc_vi_tri_be(x) for x in (None, {}, {"logs": "x"}, {"logs": []})], [None] * 4)


@ca("v1371 THUẦN: tài xế Be có tên, số, biển số; đã giao, trả hàng, huỷ đọc đúng; link dán không được coi là chuyến gọi từ hệ thống")
def _():
	k = g.doc_chuyen_be(_be())
	la("đang giao", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Tài xế đang giao hàng", "Tài Xế Be Giả", "0900000002", "59X2-0000", "Honda Wave"])
	la("kết thúc", [g.doc_chuyen_be(x)["viec"] for x in (_be(1798790400), _be(tt="Đơn hàng đã hủy"), _be(1798790400, order_proof={"proof": {"deliveries": [{"unix_delivered_at": 1798790400}], "returned": {"address": "x"}}}),
		_be(order_proof={"proof": {"deliveries": [{"unix_delivered_at": 1798790400}, {"unix_delivered_at": None}]}}))], ["xong", "huy", "hong", ""])
	la("dữ liệu lạ", [g.doc_chuyen_be(x) for x in (None, [], {}, {"order": {}})], [None] * 4)
	la("qua link", [g.la_link(x) for x in ({"kenh": "GreenSM", "booking_id": "A"}, {"kenh": "GreenSM", "cuoc_ngoai": "CX"}, {"kenh": "BE", "booking_id": "A"})], [False, True, True])


@ca("v1371 THUẦN: chuyến qua link đã kết thúc thì thôi hỏi, link hết hạn thì mười phút mới hỏi lại")
def _():
	luc = dt.datetime(2027, 1, 1, 9, 5, 30)
	vd = {"kenh": "BE", "tracking_url": "B1", "tai_xe_luc": luc}
	dang = dict(vd, tai_xe=g.o_luu(g.doc_chuyen_be(_be()), vd, luc))
	xong = dict(vd, tai_xe=g.o_luu(g.doc_chuyen_be(_be(1798790400)), vd, luc))
	sau = lambda p: luc + dt.timedelta(minutes=p)  # noqa: E731
	la("chưa hỏi lần nào, đang chạy, đã xong", [g.den_luot(x, sau(1)) for x in ({"kenh": "BE", "tracking_url": "B1"}, dang, xong)], [True, True, False])
	la("lượt trước hỏng", [g.den_luot(dict(dang, tai_xe_luc=sau(3)), sau(p)) for p in (4, 14)], [False, True])
	la("chưa đọc được lần nào", [g.den_luot(dict(vd, tai_xe=g.o_hong(vd)), sau(p)) for p in (1, 10)], [False, True])


def _diem(dia_chi, tt="", ten="", sdt="", ghi_chu="", luc=None):
	return {"dia_chi": dia_chi, "tt": tt, "ten": ten, "sdt": sdt, "ghi_chu": ghi_chu, "luc": luc}


DON = {"ma_don": "VGB-GIA-001", "khach": "Khách Giả", "nguoi_nhan": "Người Nhận Giả", "sdt": "0900000009", "sdt_nhan": "", "dia_chi": "9 Đường Giả, Phường Thử"}


@ca("v1421 THUẦN: link dán đổi đơn theo ĐÚNG điểm giao của đơn đó; điểm khác xong, điểm khác hỏng, không ra đơn nào thì không tự đổi")
def _():
	k0 = g.doc_chuyen(_v("IN PROCESS"))
	viec = lambda diem, viec="", het=False: (lambda r: (r[0]["viec"], bool(r[1])))(g.theo_don(dict(k0, diem=diem, viec=viec, het=het), DON))  # noqa: E731
	cua, khac = "9 Đường Giả", "8 Đường Khác"
	la("một điểm", [viec([_diem(cua, x)], y) for x, y in (("", ""), ("xong", "xong"), ("hong", "hong"), ("", "huy"))], [("", True), ("xong", True), ("hong", True), ("huy", True)])
	la("link của khách khác: giữ việc để nhắc, không tự đổi", [viec([_diem(khac, x)], x) for x in ("xong", "hong")] + [viec([_diem(khac)], "huy"), viec([], "xong")], [("xong", False), ("hong", False), ("huy", False), ("xong", False)])
	la("nhiều điểm: điểm của đơn xong là xong, chưa xong thì chờ", [viec([_diem(cua, a), _diem(khac, b)]) for a, b in (("xong", ""), ("", "xong"))], [("xong", True), ("", True)])
	la("nhiều điểm, có điểm hỏng", [viec([_diem(cua, a), _diem(khac, b)], "hong") for a, b in (("xong", "hong"), ("hong", "xong"), ("", "hong"))], [("xong", True), ("hong", True), ("", False)])
	la("mang bánh về mà không rõ điểm nào: không phải đã giao", [viec([_diem(cua, "xong")], "hong"), viec([_diem(cua, "xong"), _diem(khac, "xong")], "hong"), viec([_diem(cua, "xong"), _diem(khac, "xong")], "hong", het=True)], [("hong", True), ("", False), ("hong", False)])
	la("hãng báo xong cả chuyến mà điểm của đơn chưa có dấu xong: chỉ nhắc", viec([_diem(cua)], "xong"), ("xong", False))
	la("huỷ sau khi điểm của đơn đã xong", viec([_diem(cua, "xong"), _diem(khac)], "huy"), ("xong", True))
	la("hai điểm cùng nơi phải cùng xong", viec([_diem(cua, "xong"), _diem(cua)]), ("", True))
	la("hai điểm cùng nơi mà kết quả trái nhau: không biết điểm nào của đơn, không tự đổi", [viec([_diem(cua, a), _diem(cua, b)], v, het=True) for a, b, v in (("xong", "hong", "hong"), ("", "hong", "hong"), ("xong", "", "huy"))], [("hong", False), ("hong", False), ("huy", False)])
	la("hai điểm cùng nơi cùng hỏng, cùng chưa giao mà huỷ: rõ rồi", [viec([_diem(cua, a)] * 2, v) for a, v in (("hong", "hong"), ("", "huy"))], [("hong", True), ("huy", True)])
	la("số khách hơn địa chỉ", viec([_diem(khac, "xong", sdt="+84900000009"), _diem(cua)]), ("xong", True))
	gan = "9 Giả Lớn, Thử"
	la("tên đường ghi khác: đúng cả tên khách mới nhận", [viec([_diem(gan, "xong", ten=t)], "xong") for t in ("Người nhận giả", "Ai Đó", "")], [("xong", True), ("xong", False), ("xong", False)])
	la("đúng tên mà khác hẳn nơi giao: không nhận", viec([_diem(khac, "xong", ten="Người nhận giả")], "xong"), ("xong", False))
	la("giờ giao là giờ của điểm đó", g.theo_don(dict(k0, diem=[_diem(cua, "xong", luc=dt.datetime(2027, 1, 1, 9)), _diem(khac, "xong", luc=dt.datetime(2027, 1, 1, 10))], viec="xong", xong_luc=1), DON)[0]["xong_luc"], dt.datetime(2027, 1, 1, 9))


@ca("v1421 THUẦN: đọc đúng từng điểm giao của GreenSM, Be; dán link lúc xe đã giao thì không có dấu đã thấy xe chạy")
def _():
	v = _v("IN PROCESS", giao=("COMPLETED", "FAILED", "ARRIVED"))
	v["path"][1].update(name="A", address="9 Đường Giả", address_note="VGB-GIA-001")
	d = g.doc_chuyen(v)["diem"]
	la("GreenSM", ([x["tt"] for x in d], d[0]["ten"], d[0]["dia_chi"], d[0]["ghi_chu"], d[0]["luc"]), (["xong", "hong", ""], "A", "9 Đường Giả", "VGB-GIA-001", dt.datetime(2027, 1, 1, 15, 0)))
	la("Be", [[(x["tt"], x["sdt"], x["dia_chi"]) for x in g.doc_chuyen_be(_be(u))["diem"]] for u in (None, 1798790400)], [[(t, "+84900000009", "9 Đường Giả, Phường Thử")] for t in ("", "xong")])
	vd, luc = {"kenh": "BE", "cuoc_ngoai": "CX", "tracking_url": "B1"}, dt.datetime(2027, 1, 1, 9, 5)
	co = lambda k, **o: g.da_thay_chay(dict(vd, tai_xe=g.o_luu(k, vd, luc), **o))  # noqa: E731
	la("đã thấy chạy", [co(g.doc_chuyen_be(_be())), co(g.doc_chuyen_be(_be(1798790400))), g.da_thay_chay(vd), g.da_thay_chay(dict(vd, tai_xe=g.o_hong(vd))), co(g.doc_chuyen(_v("COMPLETED")))], [True, False, False, False, False])
	la("đổi link thì dấu cũ không còn", g.da_thay_chay(dict(vd, tracking_url="B2", tai_xe=g.o_luu(g.doc_chuyen_be(_be()), vd, luc))), False)


@ca("v1421: cổng tự đổi đơn theo link dán: phải đã thấy xe chạy, đúng đơn, không có đơn khác hợp hơn; cước đã đối soát thì không tự huỷ")
def _():
	from vagabond import pickup

	class D(dict):
		__getattr__ = dict.get

	trong_ngay = []
	cu = (pickup.ds, cn._don_trong_ngay)
	pickup.ds, cn._don_trong_ngay = lambda *a, **k: [], lambda ngay, them=(): [D(x) for x in trong_ngay]
	try:
		k0 = g.doc_chuyen(_v("IN PROCESS"))
		lam = lambda viec, chay=True, ten="", sdt="", **o: g._viec_link(D(dict(DON, **o), name="VD1", cuoc_ngoai="CX1", ngay_giao="2027-01-01"), dict(k0, viec=viec, diem=[_diem("9 Đường Giả", viec if viec != "huy" else "", ten=ten, sdt=sdt)]), chay)[1]  # noqa: E731
		la("đã thấy chạy, chưa thấy", [lam("xong"), lam("xong", False), lam("huy", False), lam("")], ["xong", "", "", ""])
		la("đã đối soát: giao xong vẫn ghi, huỷ thì không", [lam(x, da_doi_soat=1) for x in ("xong", "huy")] + [lam("huy")], ["xong", "", "huy"])
		trong_ngay.append(dict(DON, name="VD2", cuoc_ngoai="", khach="Khách Hai", nguoi_nhan="Khách Hai", sdt="0900000010"))
		la("cùng nhà, link ghi tên khách của đơn kia", [lam("xong", ten="Khách Hai"), lam("xong", ten="Khách Giả"), lam("xong")], ["", "xong", "xong"])
		qua = {"nguoi_nhan": "Bạn Được Tặng", "sdt_nhan": "0900000020", "dia_chi": "30 Đường Quà"}
		la("đơn tặng: xe tới chỗ người đặt thì chưa phải đã giao", lam("xong", ten="Khách Giả", sdt="0900000009", **qua), "")
		trong_ngay[0].update(qua)
		la("đơn kia là đơn tặng nơi khác, chỉ trùng số người đặt: không tranh điểm này", lam("xong", sdt="0900000010"), "xong")
		trong_ngay[0].update(nguoi_nhan="Khách Hai", sdt_nhan="", dia_chi=DON["dia_chi"])
		trong_ngay[0]["cuoc_ngoai"] = "CX1"
		la("đơn kia đi chung cuốc thì không phải dán nhầm", lam("xong", ten="Khách Hai"), "xong")
	finally:
		pickup.ds, cn._don_trong_ngay = cu


@ca("v1421: điểm khác hỏng mà xe còn chạy thì vẫn hỏi tiếp, điểm của đơn này giao xong sau đó vẫn tự đổi được (Codex #1520)")
def _():
	def v(tt, cua):
		x = _v(tt, giao=("FAILED", cua))
		x["path"][1]["address"], x["path"][2]["address"] = "8 Đường Khác", "9 Đường Giả"
		return g.doc_chuyen(x)

	vd, luc = {"kenh": "GreenSM", "cuoc_ngoai": "CX", "tracking_url": "G1"}, dt.datetime(2027, 1, 1, 9, 5, 30)
	k = g.theo_don(v("IN PROCESS", "ARRIVING"), DON)[0]
	sau = dict(vd, tai_xe=g.o_luu(k, vd, luc), tai_xe_luc=luc)
	la("còn hỏi, còn dấu xe chạy", (k["viec"], g.den_luot(sau, luc + dt.timedelta(minutes=1)), g.da_thay_chay(sau)), ("", True, True))
	k, muc = g.theo_don(v("COMPLETED", "COMPLETED"), DON)
	la("rồi giao xong", (k["viec"], bool(muc)), ("xong", True))
	la("chuyến hết mà điểm này chưa xong: nhắc", [(a["viec"], b) for a, b in [g.theo_don(v("COMPLETED", "ARRIVING"), DON)]], [("hong", 0)])


@ca("v1421: Be chỉ trả nơi giao chính, chưa có bảng điểm, thì vẫn nhận ra đơn; xe huỷ là biết (Codex #1520)")
def _():
	for bang in (None, {"proof": {"deliveries": []}}, {"proof": {"deliveries": [{"unix_delivered_at": None}]}}):
		k, muc = g.theo_don(g.doc_chuyen_be(_be(tt="Đơn hàng đã hủy", order_proof=bang)), DON)
		la("nhận ra, đã huỷ", (k["viec"], muc >= 3), ("huy", True))
	la("một cách lấy điểm giao cho cả hai nơi đọc", [x["dia_chi"] for x in g.doc_chuyen_be(_be(order_proof=None))["diem"]], [x["dia_chi"] for x in lc.doc_chuyen_be(_be(order_proof=None))["diem_giao"]])


@ca("v1421: Be báo có bánh mang về mà không nói điểm nào thì KHÔNG tự ghi đã giao hay không giao được, kể cả khi điểm kia thiếu địa chỉ")
def _():
	a = {"address": "9 Đường Giả", "unix_delivered_at": 1798790400}
	b = {"address": "", "unix_delivered_at": None}
	for ten, diem in (("A rồi B", [a, b]), ("B rồi A", [b, a])):
		k, muc = g.theo_don(g.doc_chuyen_be(_be(delivery=None, order_proof={"proof": {"deliveries": diem, "returned": {"address": "x"}}})), DON)
		vd = {"kenh": "BE", "cuoc_ngoai": "CX", "tracking_url": "B1"}
		luu = json.loads(g.o_luu(k, vd, dt.datetime(2027, 1, 1, 9)))
		la(ten, (k["viec"], muc, luu["viec"], luu["kiem"]), ("", 0, "", 1))
	k, muc = g.theo_don(g.doc_chuyen_be(_be(order_proof={"proof": {"deliveries": [a], "returned": {"address": "x"}}})), DON)
	la("chỉ một điểm thì đúng là đơn này bị trả", (k["viec"], muc >= 3), ("hong", True))
	la("thường ngày không có dấu hỏi tài xế", json.loads(g.o_luu(g.doc_chuyen_be(_be()), {"kenh": "BE"}, dt.datetime(2027, 1, 1, 9)))["kiem"], 0)


@ca("v1421: Be hai điểm đều thiếu địa chỉ thì nhận theo số khách của từng điểm, không lấy giờ giao của khách kia")
def _():
	nha, som, tre = {"address": "9 Đường Giả", "phone": "+84900000009"}, 1798790400, 1798794000
	a = lambda u, **k: dict({"address": "", "phone_no": "+84900000009", "unix_delivered_at": u}, **k)  # noqa: E731
	b = lambda u: {"address": "", "phone_no": "+84900000010", "unix_delivered_at": u}  # noqa: E731
	doc = lambda diem, **k: g.theo_don(g.doc_chuyen_be(_be(delivery=nha, order_proof=dict({"proof": dict({"deliveries": diem}, **k)}))), DON)  # noqa: E731
	for diem in (lambda x, y: [a(x), b(y)], lambda x, y: [b(y), a(x)]):
		la("A giao trước, B còn đi: A xong ngay, giờ của A", [(k["viec"], k["xong_luc"], m >= 3) for k, m in [doc(diem(som, None))]], [("xong", dt.datetime(2027, 1, 1, 15, 0), True)])
		la("B giao trước: A chờ", [(k["viec"], m >= 3) for k, m in [doc(diem(None, som))]], [("", True)])
		la("cả hai xong: vẫn giờ của A", doc(diem(som, tre))[0]["xong_luc"], dt.datetime(2027, 1, 1, 15, 0))
	la("không số, không địa chỉ: không biết điểm nào là của đơn, không tự đổi", [(k["viec"], m) for k, m in [doc([a(som, phone_no=""), b(tre)])]], [("xong", 0)])
	la("trả hàng mà không nhận ra điểm: không tự đổi", [m for k, m in [doc([a(som, phone_no=""), b(None)], returned={"address": "x"})]], [0])
	la("lúc dán link vẫn đọc được nơi giao chính", [x["dia_chi"] for x in lc.doc_chuyen_be(_be(delivery=nha, order_proof={"proof": {"deliveries": [a(None), b(None)]}}))["diem_giao"]], ["9 Đường Giả"])


@ca("v1421: đơn tặng: điểm của NGƯỜI ĐẶT giao xong không làm đơn gửi người nhận thành Đã giao")
def _():
	som = 1798790400
	x = lambda u: {"address": "", "name": "Khách Giả", "phone_no": "+84900000009", "unix_delivered_at": u}  # noqa: E731
	y = lambda u: {"address": "", "phone_no": "+84900000020", "unix_delivered_at": u}  # noqa: E731
	qua = g.nguoi_nhan_cua(dict(DON, khach="Khách Giả", sdt="0900000009", nguoi_nhan="Bạn Được Tặng", sdt_nhan="0900000020", dia_chi="30 Đường Quà"))
	doc = lambda *diem: [(k["viec"], m >= 3) for k, m in [g.theo_don(g.doc_chuyen_be(_be(delivery=None, order_proof={"proof": {"deliveries": list(diem)}})), qua)]][0]  # noqa: E731
	la("người đặt đã nhận phần của mình, người được tặng chưa", [doc(x(som), y(None)), doc(y(None), x(som))], [("", True)] * 2)
	la("người được tặng nhận rồi", [doc(x(None), y(som)), doc(y(som), x(None))], [("xong", True)] * 2)
	la("nhìn từ người nhận", (qua["khach"], qua["sdt"]), ("Bạn Được Tặng", "0900000020"))
	la("không ghi người nhận riêng thì người đặt là người nhận", [g.nguoi_nhan_cua(dict(DON, nguoi_nhan=""))[o] for o in ("khach", "sdt")], ["Khách Giả", "0900000009"])


@ca("v1421: chưa nhận ra điểm của đơn mà hãng báo có bánh mang về thì vẫn hỏi tiếp; hãng bổ sung số khách là nhận ra")
def _():
	vd, luc = {"kenh": "BE", "cuoc_ngoai": "CX", "tracking_url": "B1"}, dt.datetime(2027, 1, 1, 9, 5, 30)
	diem = lambda sdt, u: {"address": "", "phone_no": sdt, "unix_delivered_at": u}  # noqa: E731
	doc = lambda *d: g.theo_don(g.doc_chuyen_be(_be(delivery=None, order_proof={"proof": {"deliveries": list(d), "returned": {"address": "x"}}})), DON)  # noqa: E731
	k, muc = doc(diem("", 1798790400), diem("", None))
	sau = dict(vd, tai_xe=g.o_luu(k, vd, luc), tai_xe_luc=luc)
	la("nhắc, hỏi tiếp, giữ dấu xe chạy", (k["viec"], muc, k.get("kiem"), g.den_luot(sau, luc + dt.timedelta(minutes=1)), g.da_thay_chay(sau)), ("", 0, 1, True, True))
	la("nhận ra rồi nhưng vẫn chưa rõ ai bị trả", [(a["viec"], b) for a, b in [doc(diem("+84900000009", 1798790400), diem("", None))]], [("", 0)])
	la("chỉ trùng địa chỉ mà còn điểm không rõ của ai: không tự đổi", [(a["viec"], b) for a, b in [g.theo_don(dict(g.doc_chuyen_be(_be()), diem=[_diem("9 Đường Giả", "xong"), _diem("")]), DON)]], [("", 0)])
