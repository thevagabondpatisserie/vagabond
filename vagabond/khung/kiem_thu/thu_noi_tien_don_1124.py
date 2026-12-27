"""v1128 Nối tiền chuyển khoản không mang mã vào đơn ERP (anh Việt 27/12/2026, #1102), tầng khung.

Phép chọn cặp chắc chắn, phép nhận nội dung không mã, phép gỡ khoản. Ghi thật ở kiem_that/thu_noi_tien_don_1124.
Dữ liệu giả."""

import datetime

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import noi_tien_don as N  # noqa: E402

GOC = datetime.datetime(2027, 1, 3, 9)


def _d(ma, con, gio=0, tu=1):
	return {"ma": ma, "con": con, "luc": GOC + datetime.timedelta(hours=gio), "tu": tu}


def _g(ten, tien, gio):
	return {"name": ten, "tien": tien, "luc": GOC + datetime.timedelta(hours=gio), "co_gio": 1}


@ca("v1128 tự nối: đúng số, sau lúc lên đơn, một đơn một khoản")
def _chac():
	la("một một", N.chon([_d("A", 784000), _d("B", 870000, 5)], [_g("G1", 784000, 1), _g("G2", 870000, 5.1)]), {"G1": "A", "G2": "B"})
	la("lệch làm tròn 1 đồng", N.chon([_d("A", 784000)], [_g("G1", 783999, 1)]), {"G1": "A"})


@ca("v1128 KHÔNG tự nối khi phân vân: hai đơn cùng số, hai khoản cùng số, sai số tiền, tiền về trước lúc lên đơn, quá 48 giờ, đơn chọn cách trả khác")
def _khong():
	g = [_g("G1", 500000, 2)]
	la("hai đơn cùng số", N.chon([_d("A", 500000), _d("B", 500000, 1)], g), {})
	la("đơn thứ hai chọn tiền mặt vẫn làm phân vân", N.chon([_d("A", 500000), _d("B", 500000, 1, tu=0)], g), {})
	la("đơn thứ hai lên sau khi tiền về thì không tính", N.chon([_d("A", 500000), _d("B", 500000, 3)], g), {"G1": "A"})
	la("hai khoản cùng số", N.chon([_d("A", 500000)], g + [_g("G2", 500000, 3)]), {})
	la("sai số tiền", N.chon([_d("A", 500002)], g), {})
	la("tiền về trước", N.chon([_d("A", 500000, 3)], g), {})
	la("đúng 48 giờ và quá 48 giờ", (N.chon([_d("A", 500000, 2 - 48)], g), N.chon([_d("A", 500000, 2 - 48.1)], g)), ({"G1": "A"}, {}))
	la("đơn cũ năm ngày cùng số vẫn làm phân vân", N.chon([_d("A", 500000), _d("B", 500000, -120)], g), {})
	la("chọn cách trả khác", N.chon([_d("A", 500000, tu=0)], g), {})
	la("rỗng", (N.chon([], g), N.chon([_d("A", 1)], [])), ({}, {}))


@ca("v1128 nội dung mang mã chứng từ bất kỳ thì không phải khoản không mã; tên người, số tham chiếu ngân hàng thì phải")
def _ma():
	for x in ("Q00099 VAGABOND1 1 KHACH GIA chuyen tien", "MBVCB.1771.KHACH GIA tt- Ma GD ACSP/ XR703682", "NGOC NGUYEN CHUYEN TIEN", "TRAN CN NGUYEN 123", "LE VAN CNA ck banh", ""):
		dung("không mã: " + x, N.khong_ma(x))
	for x in ("VGB2701E0009", "vgb2701e0009", "CK VGBAC345 ban", "TCVAC345", "DW-2701-10425", "DW270110425", "WO27010100001", "WO-270101-00001", "BSI27010001", "PTHD270101", "THANH TOAN 50PT GIA TRI HOP DONG X", "WOO2749", "S1O99999T", "TKR2612001", "VAGABOND1 1 QR 25622", "CN-2701-001",
			"DNTT-27-01-00001", "DNTT270100001", "ck dntt 27 01 00001", "DNTT-KT1-X", "CNABCDEF", "tra CNAB12CD ck", "VGB-PQ-2027-0001", "VGB 2701 E0009", "BSI 27010001", "TKR-27010001", "HDB-270103-000001", "DW 2701 10425"):
		dung("có mã: " + x, not N.khong_ma(x))


@ca("v1128 cách trả đọc từ ghi chú đơn; đơn web không có dòng đó thì rỗng")
def _cach():
	la("đọc", (N.cach_tra("Mã nháp: 1\nThanh toán: Chuyển khoản QR\nKhách"), N.cach_tra("Thanh toán: Tiền mặt khi nhận"), N.cach_tra("Đơn web"), N.cach_tra(None)),
		("Chuyển khoản QR", "Tiền mặt khi nhận", "", ""))


@ca("v1128 gỡ khoản: bỏ đúng khoản, giữ khoản khác; đơn không có khoản đó thì không sửa gì; bản cũ không bị đổi")
def _go():
	o = {"bank_payments": {"G1": 100, "G2": 50}, "payment_purchase_histories": [{"transaction_id": "G1"}, {"transaction_id": "G2"}]}
	la("bỏ", N.bo_khoan(o, "G1"), {"bank_payments": {"G2": 50}, "payment_purchase_histories": [{"transaction_id": "G2"}]})
	la("bản cũ giữ nguyên", len(o["bank_payments"]), 2)
	la("không có", (N.bo_khoan(o, "G9"), N.bo_khoan({}, "G1")), (None, None))


@ca("v1128 đơn VGB khác từng phát mã QR đúng số này mà chưa trả số đó thì không tự nối; đơn của chính khoản, đơn đã trả, mã chứng từ khác thì không vướng")
def _qr_cu():
	from unittest.mock import patch

	from vagabond import cua_don

	class _O(dict):
		__getattr__ = dict.get

	g = _g("G1", 500000, 2)

	def hoi(ma_don, da_tra=0):
		bang = {"Vagabond Yeu Cau TT": [_O(ma_don=ma_don)], cua_don.DT: [_O(name=ma_don, da_tra=da_tra)]}
		with patch.object(N.frappe, "get_all", lambda dt, **k: bang[dt], create=True), patch.object(N, "add_to_date", lambda x, **k: x):
			return N._qr_cu_don_khac(g, "VGB2701E0001")
	la("đơn khác đã dùng điểm nên còn thu đổi", hoi("VGB2701E0002"), "mã QR cũ của đơn VGB2701E0002")
	la("đơn khác mới cọc một phần", hoi("VGB2701E0002", 100000), "mã QR cũ của đơn VGB2701E0002")
	la("đơn khác đã trả đúng số đó", hoi("VGB2701E0002", 500000), "")
	la("chính đơn đó", hoi("VGB2701E0001"), "")
	la("không phải đơn ERP", hoi("KT1124"), "")


@ca("v1128 giờ tiền về lấy theo ngân hàng, không theo lúc nạp sao kê; khoản cũ nạp bù không vào đơn mới cùng số tiền")
def _gio_that():
	from vagabond import sepay

	tao, cu = GOC + datetime.timedelta(hours=2), GOC - datetime.timedelta(days=20)
	la("có giờ ngân hàng", N.luc_ve(cu, cu.date(), tao), cu)
	la("đồng hồ ngân hàng chạy nhanh hơn", N.luc_ve(tao + datetime.timedelta(minutes=2), tao.date(), tao), tao)
	la("chỉ có ngày cũ", N.luc_ve(None, cu.date(), tao), datetime.datetime.combine(cu.date(), datetime.time(23, 59, 59)))
	la("chỉ có ngày, cùng ngày tạo", N.luc_ve(None, tao.date(), tao), tao)
	la("không có ngày", N.luc_ve(None, None, tao), tao)
	la("khoản cũ nạp bù không vào đơn mới", N.chon([_d("A", 500000)], [dict(_g("G1", 500000, 2), luc=N.luc_ve(None, cu.date(), tao), co_gio=0, ngay=cu.date())]), {})
	ngay = lambda n: dict(_g("G1", 500000, 24), co_gio=0, ngay=(GOC + datetime.timedelta(days=n)).date())  # noqa: E731
	la("sao kê chỉ có ngày: hôm trước, cùng ngày, hôm sau, không ngày", [N.chon([_d("A", 500000)], [g]) for g in (ngay(-1), ngay(0), ngay(1), dict(ngay(0), ngay=None))],
		[{}, {}, {"G1": "A"}, {}])
	la("khoản chỉ có ngày vẫn làm phân vân", N.chon([_d("A", 500000)], [_g("G2", 500000, 1), ngay(0)]), {})
	la("đọc giờ SePay", [sepay.gio_gd(x) for x in ("2027-01-03 09:15:00", "2027-01-03T09:15:00+07:00", "2027-01-03", "2027-01-03 00:00:00", "", None, "abc")],
		[datetime.datetime(2027, 1, 3, 9, 15)] * 2 + [None] * 5)
