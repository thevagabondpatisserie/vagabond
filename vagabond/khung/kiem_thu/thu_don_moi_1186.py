"""v1186 (anh Việt giao 29/12/2026): đơn mới không bị sót ở màn Đơn hàng, tìm nhiều mã một lần.
Dữ liệu giả, không đụng site."""

import os
import subprocess

from vagabond import chong_nham as c
from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, la


@ca("v1186 tách nhiều mã: dấu cách, dấu phẩy, xuống dòng; không nhầm với tên khách, số điện thoại viết rời; có trần")
def _tach():
	la("cách nhau kiểu nào cũng được", [t.tach_ma(x) for x in ("101495 101496", "101495,101496;VGB2611E0001", "101495\n101496\n")],
		[["101495", "101496"], ["101495", "101496", "VGB2611E0001"], ["101495", "101496"]])
	la("mã lặp chỉ tính một", t.tach_ma("DW-2611-00001 dw261100001 101495"), ["DW-2611-00001", "101495"])
	la("không phải nhiều mã", [t.tach_ma(x) for x in ("", None, "101495", "Khách Lan", "0900 000 123", "+84 900 000 123", "banh 101495", "101495 12")], [[]] * 8)
	la("tối đa 20 mã", len(t.tach_ma(" ".join(str(100000 + i) for i in range(50)))), t.MA_TOI_DA)


@ca("v1186 đơn nào là Chưa xem: chưa ai mở, chưa ai xử lý, khách tự đặt; đơn trước mốc, đơn Sales tự lên, đơn đã có người giao thì không")
def _moi():
	goc = {"nguon": "web", "xem": ["web:DW-1"], "dat": "2026-12-29 10:25", "nhom": "gan"}
	moi = lambda da=None, tu="2026-12-29 00:00", **o: t.la_moi(dict(goc, **o), da or [], tu)
	la("đơn web vừa vào", [moi(nhom=n) for n in ("xu", "tra", "gan", "lay", "dang", "xong", "huy")], [True] * 4 + [False] * 3)
	la("đã có người mở", moi(da=[{"viewed_by": "a"}]), False)
	la("lên trước mốc, đúng mốc", [moi(dat="2026-12-28 23:59"), moi(dat="2026-12-29 00:00")], [False, True])
	la("không biết lúc đặt, không có chứng từ để ghi", [moi(dat=""), moi(xem=[])], [False, False])
	la("đơn Sales tự lên thì người lên đã biết; đơn web có tên Sales vẫn Chưa xem", [moi(nguon="chat", sales="Sales Giả"), moi(nguon="tay", sales="Sales Giả"), moi(sales="Sales Giả"), moi(nguon="tay")],
		[False, False, True, True])
	la("đã có người giao, đã đặt xe", [moi(vdo={"shipper": "a@vi-du.test"}), moi(vdo={"booking_id": "X1"}), moi(vdo={"name": "VD1"})], [False, False, True])


@ca("v1186 đơn đã mở không thành Mới lần nữa khi vào sổ ERP, khi có vận đơn: hỏi đủ mọi chứng từ của đơn, ghi ở chứng từ gốc")
def _khoa():
	web = {"nguon": "web", "mo": "DW-1"}
	la("web qua ba bước", [t.khoa_xem(dict(web, **o)) for o in ({}, {"don_erp": "VGB1"}, {"don_erp": "VGB1", "vd": "VD-1"})],
		[["web:DW-1"], ["web:DW-1", "so:VGB1"], ["web:DW-1", "so:VGB1", "vd:VD-1"]])
	la("sỉ, đơn thiết kế riêng, Pancake cũ", [t.khoa_xem(x) for x in ({"nguon": "si", "mo": "DBH-1", "vd": "VD-2"}, {"nguon": "dat_truoc", "mo": "DBH-2"}, {"nguon": "pancake", "mo": "VD-3", "vd": "VD-3"}, {"nguon": "la"})],
		[["dat:DBH-1", "vd:VD-2"], ["dat:DBH-2"], ["vd:VD-3"], []])
	la("mọi loại chứng từ đều có nơi ghi", sorted({k.split(":")[0] for k in t.khoa_xem({"nguon": "web", "mo": "a", "don_erp": "b", "vd": "c"}) + ["dat:x"]} - set(t.XEM_DT)), [])


@ca("v1186 đồ kèm: mã bếp không làm; cả khoảng ngày chỉ có đồ kèm vẫn nhận ra; đọc danh mục hỏng, món không mã thì không đoán")
def _kem():
	la("có bánh, có dĩa", [t.la_do_kem(x, {"BANH": 1}) for x in ("BANH", "DIA")], [False, True])
	la("chỉ có dĩa trong khoảng ngày", t.la_do_kem("DIA", {}), True)
	la("đọc hỏng, món không mã", [t.la_do_kem("DIA", None), t.la_do_kem("", {}), t.la_do_kem(None, {})], [False] * 3)


@ca("v1186 nạp cả màn: Khách mới đặt ra đơn của mọi ngày nhận, nhãn Chưa xem tắt đúng lúc, dán nhiều mã ra đủ đơn, dĩa không tính là bánh (hanh_vi/don_moi_1186.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "don_moi_1186.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)


@ca("v1186 phát sinh trong ngày: ngày đặt trùng ngày nhận; vắt qua nửa đêm, đặt từ hôm trước, không rõ lúc đặt thì không")
def _trong_ngay():
	la("đặt và nhận", [t.trong_ngay({"dat": d, "ngay": n}) for d, n in (("2026-11-20 08:05", "2026-11-20"), ("2026-11-20 00:00", "2026-11-20 09:00:00"),
		("2026-11-19 23:59", "2026-11-20"), ("2026-11-20 10:00", "2026-11-21"), ("", "2026-11-20"), ("", ""), (None, None))], [True, True] + [False] * 5)


@ca("v1186 có thể quên giao: sắp hết khung giờ mà chưa ai nhận giao thì báo; đơn đã có người giao, không giao được, tự lấy, đơn cũ hơn hôm qua thì không")
def _quen():
	def q(nay=11 * 60, **o):
		return c.quen_giao(dict({"ma": "A", "ngay": "2026-11-20", "gio": "9h - 11h", "nhom": "gan", "tt": "cho_giao", "nguon": "web", "vdo": {}}, **o), "2026-11-20", nay)
	la("hôm nay: đầu khung, còn hơn 30 phút, còn 30 phút, hết khung", [q(540), q(629), q(630), q(1200)], ["", "", "gio", "gio"])
	la("giờ không có lúc kết thúc, viết ngược: coi như khung hai tiếng", [q(n, gio=g) for g in ("10:15", "10h15 - 9h") for n in (704, 705)], ["", "gio"] * 2)
	la("không ghi giờ: trước 20h chưa báo, từ 20h thì báo", [q(1199, gio=""), q(1200, gio="")], ["", "khong_gio"])
	la("đã chọn hãng xe thì có người chở rồi; kênh mặc định thì chưa", [q(vdo={"kenh": k}) for k in ("BE", "Ahamove", "Shipper nội bộ", "")], ["", "", "gio", "gio"])
	la("hôm qua, kể cả vắt qua đầu tháng", [q(0, ngay="2026-11-19"), c.quen_giao({"ngay": "2026-11-30", "nhom": "gan", "tt": "cho_giao", "nguon": "pancake"}, "2026-12-01", 0)], ["hom_qua", "hom_qua"])
	la("đã có người hay hãng nhận giao", [q(vdo={"shipper": "a@vi-du.test"}), q(vdo={"booking_id": "X"}), q(nhom="dang", ngay="2026-11-19")], [""] * 3)
	la("đã biết kết cục hoặc không phải giao", [q(nhom=n, ngay=d) for n in ("xu", "lay", "xong", "huy") for d in ("2026-11-19", "2026-11-20")] + [q(tu_lay=1), q(nguon="si"), q(nguon="quay")], [""] * 11)
	la("cũ hơn hôm qua, ngày mai, thiếu ngày", [q(ngay="2026-11-18"), q(ngay="2026-11-21"), q(ngay="")], [""] * 3)
	la("chưa trả tiền: hôm nay còn nhắc, hôm qua coi như khách không đặt nữa", [q(tt="cho_tt", nhom="tra", o=["tra", "gan"]), q(tt="cho_tt", nhom="tra", o=["tra", "gan"], ngay="2026-11-19")], ["gio", ""])
