"""v1220 Nhắc sinh nhật nhiều mốc và gợi ý bánh (#760 mục 3), phần thuần. Phần chạm hệ: kiem_that/thu_nhac_sinh_nhat_1220."""
import datetime as dt
import os
import subprocess

from vagabond import nhac_sinh_nhat_thuan as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = dt.date


@ca("v1220 mốc nhắc: đọc ô người gõ, lỡ ngày thì bù tối đa 2 ngày, không bù sang mốc sau, mốc đúng ngày chỉ đúng ngày")
def _moc():
	la("gõ lộn xộn, trùng", T.doc_moc(" 3, 14;7 0,7"), ([14, 7, 3, 0], ""))
	for x in ("", None, "abc", "7, -1", "31", "1.5", "1,2,3,4,5,6,7"):
		dung("từ chối %r" % x, T.doc_moc(x)[1] and not T.doc_moc(x)[0])
	m = [14, 7, 3, 0]
	la("từng ngày", {c: T.moc_cua(c, m) for c in range(-1, 16)}, {-1: None, 0: 0, 1: 3, 2: 3, 3: 3, 4: None, 5: 7, 6: 7, 7: 7, 8: None, 9: None, 10: None, 11: None,
		12: 14, 13: 14, 14: 14, 15: None})
	la("không khai mốc 0 thì đúng ngày không nhắc bù", T.moc_cua(0, [2]), None)
	la("ngày cần quét", T.cac_con(m), [0, 1, 2, 3, 5, 6, 7, 12, 13, 14])


@ca("v1220 vì sao không nhắc: đủ từng lý do, một phép cho quét, mô phỏng và lúc gửi")
def _ly_do():
	ok = {"dong_y": True}
	la("nhắc được, chưa chọn kênh là Zalo", T.vi_sao_khong(ok, 3, "", [1]), "")
	for ten, x, chu in (("không quảng cáo", (dict(ok, kqc=1), 3, "", [1]), "không quảng cáo"), ("ngừng nhắc", (dict(ok, kenh_nhac="Không nhắc"), 3, "", [1]), "không nhắc sinh nhật"),
			("chỉ trang", (dict(ok, kenh_nhac="Trang thành viên"), 3, "", [1]), "trang thành viên"), ("rút đồng ý", ({}, 3, "", [1]), "không còn đồng ý"),
			("đã qua", (ok, -1, "", [1]), "đã qua sinh nhật"), ("xoá ngày", (ok, None, "", [1]), "không còn ngày sinh"),
			("đã đặt", (ok, 3, "đơn web, nhận 01/01/2027", [1]), "đã đặt bánh"), ("hết bánh", (ok, 3, "", []), "Chưa có bánh"), ("có tin quà", (ok, 3, "", [1], True), "kèm voucher")):
		dung(ten, chu in T.vi_sao_khong(*x))
	n = sum(T.doi_chung("KH%05d" % i, 10) for i in range(4000))
	dung("đối chứng khoảng 10%%: %d" % n, 330 < n < 470)
	la("0 phần trăm là không giữ ai", any(T.doi_chung("KH%d" % i, 0) for i in range(500)), False)


def _b(banh, ma, gia, nguoi, con=3):
	return {"banh": banh, "ma": ma, "gia": gia, "nguoi": nguoi, "con": con}


@ca("v1220 gợi ý bánh: đủ người, trong ngân sách, còn nhận; mỗi bánh một cỡ vừa nhất; chưa rõ khẩu phần thì không hứa đủ người")
def _goi_y():
	la("khẩu phần", [T.so_nguoi(*x) for x in (("6 - 8 người",), ("phù hợp 10-12 người",), ("4 tới 6 người", 20), ("", 16), ("", "18.0"), ("", 15), ("", None), (None, "x"))],
		[(6, 8), (10, 12), (4, 6), (6, 8), (8, 10), None, None, None])
	ds = [_b("A", "A12", 660000, (2, 4)), _b("A", "A16", 880000, (6, 8)), _b("A", "A18", 1060000, (8, 10)), _b("B", "B16", 850000, (6, 8), 0), _b("C", "C16", 900000, (6, 8)),
		_b("D", "D1", 300000, None), _b("E", "E0", 0, (6, 8))]
	ma = lambda *a: [x["ma"] for x in T.goi_y(ds, *a)]  # noqa: E731
	la("chưa chọn gì: mỗi bánh cỡ rẻ nhất còn nhận", ma(), ["D1", "A12", "C16"])
	la("8 người", ma(8), ["A16", "C16"])
	la("8 người, tới 880.000", ma(8, 880000), ["A16"])
	la("8 người, tới 700.000: không có thì nói không có", ma(8, 700000), [])
	la("tối đa bốn bánh", len(T.goi_y([_b(str(i), str(i), 100 + i, (2, 4)) for i in range(9)])), 4)
	la("số lạ từ trình duyệt", [T.chon_so(v, T.NGUOI) for v in ("8", 8, "9", None, "x", -1)], [8, 8, 0, 0, 0, 0])


@ca("v1225 ngày khách thêm: chỉ nhận ngày có thật, tên dịp một dòng gọn; ngày mua gom theo ngày tháng, năm mới trước; khoá tin đọc ngược được")
def _ngay_them():
	la("ngày", [T.doc_ngay(*x) for x in ((29, 2), ("31", "12"), (30, 2), (31, 4), (0, 1), (1, 0), (None, 1), ("a", 1))], [(29, 2), (31, 12), None, None, None, None, None, None])
	la("tên", [T.doc_ten_dip(x) for x in ("  Sinh nhật\n mẹ ", "", None, "<i>", "x" * 90)], ["Sinh nhật mẹ", "Ngày đáng nhớ", "Ngày đáng nhớ", "i", "x" * 40])
	la("gom", T.gom_ngay([(D(2025, 3, 8), "A"), (D(2026, 3, 8), "B"), (D(2026, 3, 8), "C"), (D(2026, 8, 3), "D")]),
		{(3, 8): {"nam": [2026], "banh": "D"}, (8, 3): {"nam": [2026, 2025], "banh": "B"}})
	la("khoá", [T.tach_khoa(x) for x in ("nhac_sinh_nhat:KH:0803-14:2027", "nhac_sinh_nhat:KH:14:2027", "MP:nhac_sinh_nhat:KH:2902-0:2028", "")], [(2027, (8, 3)), (2027, None), (2028, (29, 2)), (0, None)])


@ca("v1220 so sánh: dưới 30 khách mỗi nhóm không đưa số lãi; đủ thì tính trên số khách được nhắc")
def _so_sanh():
	la("chưa đủ", T.so_sanh({"khach": 40, "dat": 10, "lai": 1}, {"khach": 5, "dat": 1, "lai": 1})["lai_them"], None)
	la("đủ", T.so_sanh({"khach": 100, "dat": 30, "lai": 9000000}, {"khach": 50, "dat": 5, "lai": 1500000}),
		{"n_nhan": 100, "n_dc": 50, "tl_nhan": 30.0, "tl_dc": 10.0, "du": 1, "lai_them": 6000000})
	la("rỗng không chia cho 0", T.so_sanh({"khach": 0, "dat": 0, "lai": 0}, {"khach": 0, "dat": 0, "lai": 0})["tl_nhan"], 0.0)


@ca("v1220 màn: trang thành viên gợi ý, chọn kênh, trả lời muộn không đè lựa chọn mới; thẻ kịch bản có nút Mô phỏng (chạy thật mã trình duyệt)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhac_sinh_nhat_1220.js")], capture_output=True, text=True, timeout=120)
	la("mã trả về, " + (r.stdout + r.stderr)[-1500:] if r.returncode else "mã trả về", r.returncode, 0)
