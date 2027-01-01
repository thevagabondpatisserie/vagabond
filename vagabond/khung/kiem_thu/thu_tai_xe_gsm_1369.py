"""v1369 (Loan Anh 01/01/2027): gọi xe GreenSM từ đơn thì hiện tên, số điện thoại tài xế; giao xong thì đơn tự Đã giao.

Đường lỗi bộ ca này chặn: chuyến kết thúc vì mang bánh VỀ mà máy ghi Đã giao; tài xế cũ bỏ chuyến mà số cũ còn hiện;
cuốc ghi tay bằng link dán (có thể là link của khách khác) mà máy tự đóng đơn. Dữ liệu giả cùng dạng tài liệu GreenSM."""

import datetime as dt
import json

from vagabond import tai_xe_gsm as g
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


@ca("v1369 THUẦN: đổi cuốc thì thông tin tài xế cũ tự hết hiệu lực, không cần ai xoá")
def _():
	vd = {"booking_id": "A1", "tracking_url": "https://x.example/1"}
	vd["tai_xe"] = g.o_luu(g.doc_chuyen(_v("ASSIGNED")), vd, dt.datetime(2027, 1, 1, 9, 5))
	la("cùng cuốc", (g.o_xem(vd)["sdt"], g.o_xem(vd)["luc"]), ("0900000001", "09:05"))
	la("cuốc khác, gỡ cuốc, hỏng", [g.o_xem(dict(vd, **k)) for k in ({"booking_id": "A2"}, {"booking_id": "", "tracking_url": ""}, {"tai_xe": "{hỏng"}, {"tai_xe": None}, {"tai_xe": json.dumps({"ten": "x"})})], [None] * 5)
