"""v1369 (Loan Anh 01/01/2027): gọi xe GreenSM từ đơn thì hiện tên, số điện thoại tài xế; giao xong thì đơn tự Đã giao.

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


@ca("v1369 THUẦN: đọc tài xế, tình trạng từng chặng; số +84 thành số bấm gọi được")
def _():
	k = g.doc_chuyen(_v("IN PROCESS"))
	la("tài xế", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Tài xế đang giao", "Tài Xế Giả", "0900000001", "59X1-000.00", "Xe Giả xanh"])
	la("các chặng", [g.doc_chuyen(x)["tt"] for x in (_v("ASSIGNED", "ARRIVING", ("CREATED",)), _v("IN_PROCESS", "ARRIVED", ("CREATED",)), _v("IN PROCESS", giao=("NEARED_50M",)))],
		["Tài xế đang tới lấy bánh", "Tài xế đang tới lấy bánh", "Tài xế sắp tới nơi giao"])
	la("dữ liệu lạ", [g.doc_chuyen(x) for x in (None, [], {}, "x", {"status": ""})], [None] * 5)
	la("thiếu tài xế, số lạ", [g.doc_chuyen(_v("ASSIGNED", driver=d))["sdt"] for d in (None, {}, {"phone_number": "abc"}, {"phone_number": "123"})], [""] * 4)


@ca("v1369 THUẦN: tài xế cũ bỏ chuyến, hãng tìm lại xe thì KHÔNG còn hiện tên, số của người cũ")
def _():
	k = g.doc_chuyen(_v("FINDING", "CREATED", ("CREATED",)))
	la("sạch", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Đang tìm tài xế", "", "", "", ""])


@ca("v1369 THUẦN: chỉ Đã giao khi MỌI điểm giao xong; mang bánh về, giao hỏng, thiếu điểm giao thì KHÔNG bao giờ là đã giao")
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


@ca("v1369 THUẦN: đổi cuốc hay chỉ sửa link thì thông tin tài xế cũ tự hết hiệu lực, không cần ai xoá (Codex #1447)")
def _():
	vd = {"kenh": "GreenSM", "booking_id": "A1", "tracking_url": "https://x.example/1"}
	vd["tai_xe"] = g.o_luu(g.doc_chuyen(_v("ASSIGNED")), vd, dt.datetime(2027, 1, 1, 9, 5))
	la("cùng cuốc", (g.o_xem(vd)["sdt"], g.o_xem(vd)["luc"]), ("0900000001", "09:05"))
	la("cuốc khác, gỡ cuốc, hỏng", [g.o_xem(dict(vd, **k)) for k in ({"booking_id": "A2"}, {"booking_id": "", "tracking_url": ""}, {"tai_xe": "{hỏng"}, {"tai_xe": None}, {"tai_xe": json.dumps({"ten": "x"})})], [None] * 5)
	tay = {"kenh": "BE", "cuoc_ngoai": "CX", "booking_id": "A1", "tracking_url": "https://x.example/1"}
	tay["tai_xe"] = g.o_luu(g.doc_chuyen_be(_be(1798790400)), tay, dt.datetime(2027, 1, 1, 9, 5))
	moi = dict(tay, tracking_url="https://x.example/2", tai_xe_luc=dt.datetime(2027, 1, 1, 9, 5))
	la("giữ mã, sửa link: bỏ người cũ, hỏi link mới ngay", (bool(g.o_xem(tay)), g.o_xem(moi), g.den_luot(moi, dt.datetime(2027, 1, 1, 9, 6))), (True, None, True))


@ca("v1369 THUẦN: chỉ coi là việc mới khi máy vừa thấy chuyến còn chạy, để không nhắn khách muộn (Codex #1447)")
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


@ca("v1369 THUẦN: link Be ra mã cuốc, cước gốc, được giảm, thực trả, điểm giao; miền giả thì không đọc")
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


@ca("v1369 THUẦN: vị trí xe Be lấy điểm mới nhất, giờ Việt Nam; dòng hỏng thì bỏ")
def _():
	g1 = lambda lat, luc: {"source_latitude": lat, "source_longitude": 106.6, "log_on_unix": luc}  # noqa: E731
	la("mới nhất", lc.doc_vi_tri_be({"logs": [g1(10.5, "1798790000"), g1(10.7, "1798790020"), g1(10.6, "1798790010"), g1(None, "1798799999"), g1(10.9, "x"), "x"]}),
		{"lat": 10.7, "lng": 106.6, "luc": dt.datetime(2027, 1, 1, 14, 53, 40)})
	la("không có", [lc.doc_vi_tri_be(x) for x in (None, {}, {"logs": "x"}, {"logs": []})], [None] * 4)


@ca("v1369 THUẦN: tài xế Be có tên, số, biển số; đã giao, trả hàng, huỷ đọc đúng; link dán không được coi là chuyến gọi từ hệ thống")
def _():
	k = g.doc_chuyen_be(_be())
	la("đang giao", [k[x] for x in ("viec", "tt", "ten", "sdt", "bien", "xe")], ["", "Tài xế đang giao hàng", "Tài Xế Be Giả", "0900000002", "59X2-0000", "Honda Wave"])
	la("kết thúc", [g.doc_chuyen_be(x)["viec"] for x in (_be(1798790400), _be(tt="Đơn hàng đã hủy"), _be(1798790400, order_proof={"proof": {"deliveries": [{"unix_delivered_at": 1798790400}], "returned": {"address": "x"}}}),
		_be(order_proof={"proof": {"deliveries": [{"unix_delivered_at": 1798790400}, {"unix_delivered_at": None}]}}))], ["xong", "huy", "hong", ""])
	la("dữ liệu lạ", [g.doc_chuyen_be(x) for x in (None, [], {}, {"order": {}})], [None] * 4)
	la("qua link", [g.la_link(x) for x in ({"kenh": "GreenSM", "booking_id": "A"}, {"kenh": "GreenSM", "cuoc_ngoai": "CX"}, {"kenh": "BE", "booking_id": "A"})], [False, True, True])


@ca("v1369 THUẦN: chuyến qua link đã kết thúc thì thôi hỏi, link hết hạn thì mười phút mới hỏi lại")
def _():
	luc = dt.datetime(2027, 1, 1, 9, 5, 30)
	vd = {"kenh": "BE", "tracking_url": "B1", "tai_xe_luc": luc}
	dang = dict(vd, tai_xe=g.o_luu(g.doc_chuyen_be(_be()), vd, luc))
	xong = dict(vd, tai_xe=g.o_luu(g.doc_chuyen_be(_be(1798790400)), vd, luc))
	sau = lambda p: luc + dt.timedelta(minutes=p)  # noqa: E731
	la("chưa hỏi lần nào, đang chạy, đã xong", [g.den_luot(x, sau(1)) for x in ({"kenh": "BE", "tracking_url": "B1"}, dang, xong)], [True, True, False])
	la("lượt trước hỏng", [g.den_luot(dict(dang, tai_xe_luc=sau(3)), sau(p)) for p in (4, 14)], [False, True])
	la("chưa đọc được lần nào", [g.den_luot(dict(vd, tai_xe=g.o_hong(vd)), sau(p)) for p in (1, 10)], [False, True])
