"""v1309 chống nhầm đơn đợt 2 (anh Việt 31/12/2026: "còn những chỗ nào dễ nhầm nữa em làm luôn"): phần thuần và màn.

Dữ liệu giả. Ghi thật trên ERPNext, qua một nhịp đồng bộ: kiem_that/thu_giao_lai_1309.py."""

import datetime
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import chong_nham as c  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402

DON = {"ngay_giao": "2026-11-20", "tag_gio": "9h - 11h", "dia_chi": "1 Đường Giả", "tien_thu_ho": 100000, "khach": "Khách Đặt", "sdt": "0900000001"}


@ca("v1309 đổi người nhận sau khi phân công thì hiện cũ và mới; bản chụp trước v1309 chưa có người nhận thì không báo nhầm; điền đúng người đặt không phải là đổi")
def _nguoi_nhan():
	bc = c.ghi_chup("", "gan", c.chup(DON, []))
	x = c.doi(bc, c.chup(dict(DON, nguoi_nhan="Khách Nhận", sdt_nhan="0900000002"), []))
	la("đổi", [(d["nhan"], d["cu"], d["moi"]) for d in x["ds"]], [("Người nhận", "Khách Đặt · 0900000001", "Khách Nhận · 0900000002")])
	la("điền chính người đặt", c.doi(bc, c.chup(dict(DON, nguoi_nhan="Khách Đặt", sdt_nhan="0900000001"), [])), None)
	cu = json.loads(bc)
	del cu["gan"]["anh"]["nhan"]
	la("bản chụp cũ", c.doi(json.dumps(cu), c.chup(dict(DON, nguoi_nhan="Khách Nhận"), [])), None)


@ca("v1309 ngày giờ hẹn giao lại: ngày đã qua, khung lạ, khung hôm nay đã hết thì nói rõ; khung hôm nay còn dùng được")
def _hen():
	luc, k = datetime.datetime(2026, 11, 20, 11, 0), S.THE_GIO.values()
	f = lambda n, g: c.loi_hen_lai(n, g, luc, k)  # noqa: E731
	la("được", [f("2026-11-20", "10h - 12h"), f("2026-11-21", "7h - 9h")], ["", ""])
	dung("chặn", all([f("2026-11-19", "9h - 11h"), f("", "9h - 11h"), f("2026-11-21", "9 giờ"), f("2026-11-21", ""), f("2026-11-20", "9h - 11h")]))


@ca("v1309 nhờ kiểm tiền: chờ Sales, số đổi, số đúng; phân công lại không mất; chưa ai nhờ thì không hiện")
def _tien():
	bc = c.nho_tien(c.ghi_chup("", "gan", c.chup(DON, [])), "2026-11-20 09:15:00", "Người Giao", 500000)
	tt = lambda b, so: (c.tien(b, so) or {}).get("tt")  # noqa: E731
	la("ba trạng thái", [tt(bc, 500000), tt(bc, 0), tt(c.xong_tien(bc), 500000), tt("", 500000)], ["cho", "doi", "dung", None])
	la("giữ bản phân công", c.doi(bc, c.chup(DON, [])), None)
	la("phân công lại vẫn còn", tt(c.ghi_chup(bc, "gan", None), 500000), "cho")


P = {"ten": "Khách", "sdt": "0900000001", "nguoi_nhan_la_nguoi_dat": 1, "ngay": "2027-01-05", "khung_gio": "9h - 11h", "mon": [], "phi_giao": 30000, "thanh_toan": "chuyen_khoan", "the": []}


@ca("v1309 trước khi tạo đơn nhắc năm chỗ hay nhầm: quà chưa có người nhận, quà mà thu tiền khi giao, phí giao 0, sai ngày khách nhắn, nhiều công ty; đơn đủ thì im")
def _nhac():
	luc = datetime.datetime(2027, 1, 3, 11, 0)
	f = lambda ct=None, ng=None, **k: t.nhac_don(dict(P, **k), luc, [], {}, ct, ng)  # noqa: E731
	co = lambda chu, *a, **k: len([x for x in f(*a, **k) if chu in x]) == 1 and len(f(*a, **k))  # noqa: E731
	qua = {"the": ["Quà tặng"]}
	nhan = {"nguoi_nhan_la_nguoi_dat": 0, "ten_nhan": "Người Nhận", "sdt_nhan": "0900000002"}
	la("im", [f(), f(**qua, **nhan), f(tai_quay=1, phi_giao=0, **qua), f(phi_giao=0, mien_phi=1), f(phi_giao=0, thanh_toan="hang_tang"), f(ng=["2027-01-04", "2027-01-05"]), f(vat=1, ct=[{}])], [[]] * 7)
	la("quà chưa có người nhận", [co("người nhận", **qua), co("người nhận", **dict(qua, **dict(nhan, sdt_nhan="")))], [1, 1])
	la("quà mà thu tiền", [co("Tiền mặt", thanh_toan="tien_mat", **qua, **nhan), co("Tiền mặt", thanh_toan="tien_mat", ghi_chu="Khách mua tặng sếp"), len(f(thanh_toan="tien_mat", ghi_chu="Tặng kèm nến"))], [1, 1, 0])
	la("phí 0", co("phí giao", phi_giao=0), 1)
	la("sai ngày", f(ng=["2027-01-06"]), ["Khách nhắn ngày 06/01, thẻ đang ghi nhận ngày 05/01. Kiểm lại ngày."])
	dung("nhiều công ty đọc lại đủ ba thứ", all(x in f(ct=[{}, {}], vat=1, ten_cty="Công ty Mẫu", mst="0100000000", email_hd="a@vi-du.test")[0] for x in ("Công ty Mẫu", "0100000000", "a@vi-du.test")))


@ca("v1309 đọc ngày khách nhắn theo lúc của chính tin đó; tên Mai, 1/2 cái, ngày xa không tính")
def _ngay():
	f = lambda s, luc="2026-12-31 10:00:00": t.ngay_khach_nhan([(s, luc)])  # noqa: E731
	la("có ngày", [f("sáng mai giao giúp"), f("giao 2/1 nhé"), f("05/01/27"), f("chiều nay"), f("ngày 1/2")], [["2027-01-01"], ["2027-01-02"], ["2027-01-05"], ["2026-12-31"], ["2027-02-01"]])
	la("không phải ngày nhận", [f("chị Mai nhận"), f("tôi Mai"), f("lấy 1/2 cái"), f("sinh nhật 10/6"), f("32/13"), t.ngay_khach_nhan([("mai", None)])], [[]] * 6)


@ca("v1309 màn vận đơn và Đơn hàng chạy thật: hẹn giao lại gửi đúng ngày, khung; thiếu khung thì chưa gửi; nhờ kiểm tiền, trả lời đúng người thấy (hanh_vi/giao_lai_1309.js)")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "giao_lai_1309.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	goi = lambda x: [["van_don." + x, {"name": "VD-B1"}]]  # noqa: E731
	la("kết quả", json.loads((r.stdout or "{}").strip().splitlines()[-1]), {"thieu_gio": ["Chọn khung giờ giao lại.", 0],
		"hen": [["van_don.hen_giao_lai", {"name": "VD-B1", "ngay": "2026-11-21", "khung_gio": "13h - 15h"}]], "dong": True, "don_khac": False, "giao_thay": [True, False],
		"nho": goi("nho_kiem_tien"), "dang_cho": [False, False, True], "dung": goi("da_kiem_tien"), "doi": True, "don_hang": [True, False, False, True, False], "mo_bang": True})


@ca("v1309 Codex #1367: hẹn giao lại thì mọi khoá tin gửi khách mang lượt mới, cả tin gọi xe trùng mã; lượt đầu giữ khoá cũ")
def _khoa_tin():
	import frappe

	from vagabond import tin_tu_dong as TD
	f = lambda n: [TD.khoa_van_don(m, frappe._dict(name="VD1", booking_id="XE1", giao_lai=n)) for m in ("dang_giao", "sap_toi", "giao_xong", "san_sang", "goi_xe")]  # noqa: E731
	la("lượt đầu", f(0), ["td:dg:VD1", "td:st:VD1", "td:gg:VD1", "td:ss:VD1", "td:gx:VD1:XE1"])
	la("lượt hai", f(1), ["td:dg:VD1:L1", "td:st:VD1:L1", "td:gg:VD1:L1", "td:ss:VD1:L1", "td:gx:VD1:L1:XE1"])
