"""v1378 (anh Việt 01/01/2027 "máy lo hết mấy này đi chứ em"): tin đối soát đối tác.

Hai tin Zalo anh gửi: "Lệch tiền về: GrabFood" và "Còn 4 thư đối soát chưa về". Máy tự
tìm lý do, tự khớp, tự đọc lại, tự xác nhận; chỉ nhắc việc đã quá hạn thật, mỗi việc một
lần. Mọi số tiền, mã máy thẻ, mã đơn dưới đây là SỐ GIẢ, chỉ cùng hình dạng với sao kê.
"""
import datetime
import json
from contextlib import ExitStack, nullcontext
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import doi_soat_khop as K
from vagabond import doi_soat_mau as M
from vagabond import doi_soat_thu as T
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_doi_soat_befood_765 import DON, _don, _tep
from vagabond.khung.kiem_thu.thu_doi_soat_grab_649 import NVHTN_DON, _nvhtn
from vagabond.khung.kiem_thu.thu_tien_ve_dung_ky_647 import Kho, _gd, _ngay, _nguon

SH = "Shinhan thanh toan cho MID %s ngay %s"
M1, M2 = "1000000001", "1000000002"


# ------------------------------------------------------------ Shinhan

def _sh(gd, can=3000000, mid=M1 + "," + M2, ngay="2026-12-31", tay="", da_dung=()):
	return K.khop_ngan_hang("shinhan_ngay", can, _ngay(ngay, -2), _ngay(ngay, 5), gd, da_dung, ly_do_tay=tay,
		ky=(ngay, ngay), ma_chuyen=mid, ngay_ve=ngay)


@ca("v1378 Shinhan: mỗi máy thẻ trả một khoản, cộng các khoản đúng ngày trả bằng báo cáo thì tự nhận đủ các khoản")
def _():
	hai = [_gd("BT-1", 1200000, SH % (M1, "31/12/2026"), ngay="2026-12-31"), _gd("BT-2", 1800000, SH % (M2, "31/12/2026"), ngay="2026-12-31")]
	la("nhận cả hai khoản", _sh(hai)[:2], ("Đã thấy tiền về", ["BT-1", "BT-2"]))
	la("mới về một máy thẻ: chờ, không báo lệch", _sh(hai[:1])[:2], ("Chưa thấy tiền về", []))
	sai = [hai[0], _gd("BT-3", 1700000, SH % (M2, "31/12/2026"), ngay="2026-12-31")]
	la("đủ máy thẻ mà khác số: lệch, nêu đủ khoản", _sh(sai)[:2], ("Lệch tiền về", ["BT-1", "BT-3"]))
	la("khoản nguồn khác đã giữ không cộng lại", _sh(hai, da_dung=("BT-1",))[:2], ("Chưa thấy tiền về", []))
	la("báo cáo không ghi máy thẻ: khác số chỉ là chờ", _sh(sai, mid="")[0], "Chưa thấy tiền về")
	la("có bản sửa của vendor: không tự nhận", _sh(hai, tay="có bản sửa")[:2], ("Cần chọn tiền về", []))


@ca("v1378 Shinhan: không nhận khoản của ngày trả khác, máy thẻ không có trong báo cáo, hay khách chuyển khoản trùng số")
def _():
	la("tổng trùng mà thiếu một máy thẻ: máy không tự nhận", _sh([_gd("BT-1", 3000000, SH % (M1, "31/12/2026"), ngay="2026-12-31")])[:2],
		("Cần chọn tiền về", []))
	la("ngày trả khác, trùng số", _sh([_gd("BT-1", 3000000, SH % (M1, "30/12/2026"), ngay="2026-12-31")], mid=M1)[:2], ("Chưa thấy tiền về", []))
	la("máy thẻ lạ, trùng số", _sh([_gd("BT-1", 3000000, SH % ("1000000009", "31/12/2026"), ngay="2026-12-31")], mid=M1)[:2], ("Chưa thấy tiền về", []))
	la("khách chuyển khoản trùng số", _sh([_gd("BT-1", 3000000, "NGUYEN VAN A chuyen khoan", ngay="2026-12-31")], mid=M1)[:2], ("Chưa thấy tiền về", []))
	la("đọc máy thẻ", (K.mid_noi_dung(SH % (M1, "31/12/2026")), K.mid_noi_dung("SHINHAN")), (M1, ""))


@ca("v1378 Shinhan _tien_ve thật: kỳ lấy theo ngày trả tiền, mã máy thẻ lấy từ báo cáo, giữ đủ hai giao dịch")
def _():
	from vagabond import doi_soat_vendor as V
	n = _nguon("DSN-SH", "2026-12-30", 3000000, "Chưa thấy tiền về", mau="shinhan_ngay",
		du_lieu=json.dumps({"them": {"mid": [M1, M2]}}))
	k = Kho([n], [("BT-1", "2026-12-31", 1200000, SH % (M1, "31/12/2026")), ("BT-2", "2026-12-31", 1800000, SH % (M2, "31/12/2026"))])
	with patch.object(V.frappe.utils, "nowdate", lambda: "2027-01-01", create=True):
		k.chay(lambda: V._tien_ve(k._doc("DSN-SH")))
	la("giữ đủ", (k.nguon["DSN-SH"]["trang_thai_tien"], k.nguon["DSN-SH"]["giao_dich_ngan_hang"]), ("Đã thấy tiền về", "BT-1\nBT-2"))
	k.gd[1] = ("BT-3", "2026-12-31", 1700000, SH % (M2, "31/12/2026"))
	k.nguon["DSN-SH"]["giao_dich_ngan_hang"] = ""
	k.chay(lambda: V._tien_ve(k._doc("DSN-SH")))
	la("lệch ghi tổng các khoản", k.nguon["DSN-SH"]["_ghi"]["lech_tien"], {"gd": "BT-1, BT-3", "nhan": 2900000, "bao": 3000000})
	la("lệch thì không giữ giao dịch", k.nguon["DSN-SH"]["giao_dich_ngan_hang"], "")


@ca("v1378 Shinhan có bản sửa của vendor: kế toán chọn một lần cả tổ hợp khoản, giữ đủ giao dịch, sống qua lượt dò lại")
def _():
	from vagabond import doi_soat_khop as K2
	from vagabond import doi_soat_vendor as V
	from vagabond.khung.kiem_thu.thu_chon_tien_ve_673 import Kho as KhoChon
	n = _nguon("DSN-SH", "2026-12-30", 3000000, "Chưa thấy tiền về", mau="shinhan_ngay",
		du_lieu=json.dumps({"them": {"mid": [M1, M2]}}))
	k = KhoChon([n], [("BT-1", "2026-12-31", 1200000, SH % (M1, "31/12/2026")), ("BT-2", "2026-12-31", 1800000, SH % (M2, "31/12/2026"))])
	with patch.object(K2, "ly_do_khong_tu_nhan", lambda *a: "có dòng đã thay bằng bản sửa"):
		k.chay(lambda: V._tien_ve(k._doc("DSN-SH")))
		la("máy không tự nhận", k.nguon["DSN-SH"]["trang_thai_tien"], "Cần chọn tiền về")
		ds = k.chay(lambda: V.ung_vien_tien_ve(name="DSN-SH"))["ds"]
		la("một lựa chọn gồm hai khoản, cùng số", [(g["name"], g["tien"], g["cung_so"]) for g in ds], [("BT-1, BT-2", 3000000, True)])
		k.chay(lambda: V.chon_tien_ve(name="DSN-SH", gd="BT-1, BT-2"))
		for lan in ("chọn", "dò lại"):
			la(lan, (k.nguon["DSN-SH"]["trang_thai_tien"], k.nguon["DSN-SH"]["giao_dich_ngan_hang"]), ("Đã thấy tiền về", "BT-1\nBT-2"))
			k.chay(lambda: V._tien_ve(k._doc("DSN-SH")))
		k.gd = k.gd[:1]
		k.chay(lambda: V._tien_ve(k._doc("DSN-SH")))
		la("mất một khoản: bỏ lựa chọn, chờ lại", (k.nguon["DSN-SH"]["trang_thai_tien"], k.nguon["DSN-SH"]["giao_dich_ngan_hang"]), ("Chưa thấy tiền về", ""))
	la("khoản cộng không đúng báo cáo thì không có lựa chọn", K2.ung_vien_chon("shinhan_ngay", 3000000, "2026-12-29", "2027-01-05",
		[_gd("BT-1", 1200000, SH % (M1, "31/12/2026"), ngay="2026-12-31")], ky=("2026-12-31", "2026-12-31"), ma_chuyen=M1 + "," + M2), [])


# ------------------------------------------------------------ GrabFood: voucher Dine-Out làm lại

def _v(ten, gio, nhan, bill=None, ma=None, trong=None):
	return dict(name=ten, ma=ma or "GD-" + ten, gio=gio, nhan=nhan, bill=bill, trong=(not bill) if trong is None else trong)


LAM_LAI = [_v("A", "12:00:00", 200000), _v("B", "12:04:00", 200000, "SI-1"), _v("C", "18:00:00", 300000, "SI-2")]


def _gr(tien, ngay="2026-12-31", ten="BT-G"):
	return _gd(ten, tien, "Grab TT 1", ngay=ngay)


@ca("v1378 GrabFood: tiền thiếu đúng bằng lượt voucher bị làm lại (lượt sau trong 15 phút đã có bill) thì máy tự hiểu")
def _():
	def gt(tien, dong, **k):
		kq = K.giai_thich_voucher(1000000, [_gr(tien, **k)], dong, "2026-12-31")
		return kq and (kq[0]["name"], [d["name"] for d in kq[1]])
	la("thiếu đúng lượt A", gt(800000, LAM_LAI), ("BT-G", ["A"]))
	la("thiếu số khác", gt(799999, LAM_LAI), None)
	la("tiền dư", gt(1200000, LAM_LAI), None)
	la("lượt thiếu có bill rồi", gt(700000, LAM_LAI), None)
	la("lượt sau cách 16 phút", gt(800000, [LAM_LAI[0], _v("B", "12:16:00", 200000, "SI-1")]), None)
	la("bill chỉ có ở lượt TRƯỚC thì không phải làm lại", gt(800000, [_v("A", "12:04:00", 200000), _v("B", "12:00:00", 200000, "SI-1")]), None)
	la("cùng phút, bill ở lượt trước vài giây", gt(800000, [_v("A", "12:04:50", 200000), _v("B", "12:04:10", 200000, "SI-1")]), None)
	la("không có lượt làm lại nào có bill", gt(800000, [LAM_LAI[0], _v("B", "12:04:00", 300000)]), None)
	la("không phải voucher (đơn giao GF-)", gt(800000, [_v("A", "12:00:00", 200000, ma="GF-101"), LAM_LAI[1]]), None)
	la("lượt đang chờ nối theo tiền thì chưa kết luận", gt(800000, [_v("A", "12:00:00", 200000, trong=False), LAM_LAI[1]]), None)
	la("giao dịch ngày khác", gt(800000, LAM_LAI, ngay="2026-12-30"), None)
	la("hai lượt giải thích được như nhau: để người xem", gt(800000, LAM_LAI + [_v("D", "12:02:00", 200000)]), None)
	la("hai giao dịch cùng giải thích được: để người xem", K.giai_thich_voucher(1000000, [_gr(800000), _gr(800000, ten="BT-H")],
		LAM_LAI, "2026-12-31"), None)


def _chay_grab(gd, dong, **nguon):
	from vagabond import doi_soat_vendor as V
	k = Kho([_nguon("DSN-GR", "2026-12-30", 1000000, "Chưa thấy tiền về", mau="grabfood", tai_khoan="GRABFOOD:5-GIA", **nguon)], gd)
	k.dong = [dict(name=d["name"], nguon="DSN-GR", ma_don=d["ma"], gio=d["gio"], thuc_nhan=d["nhan"], sales_invoice=d["bill"],
		trang_thai_khop="Đã nối" if d["bill"] else "Không thấy chứng từ") for d in dong]
	ghi = {}
	with patch.object(V.frappe.db, "set_value", lambda dt, n, v, *a, **kw: ghi.__setitem__(n, v), create=True), \
			patch.object(V, "_dem_noi", lambda n: ghi.__setitem__("dem", 1)):
		k.chay(lambda: V._tien_ve(k._doc("DSN-GR")))
	return k.nguon["DSN-GR"], ghi


@ca("v1378 GrabFood _tien_ve thật: voucher làm lại thì Đã thấy tiền về, lượt bỏ đi thành Không áp dụng kèm lý do; không giải thích được thì vẫn lệch")
def _():
	n, ghi = _chay_grab([("BT-G", "2026-12-31", 800000, "Grab TT 1")], LAM_LAI)
	la("đã thấy tiền", (n["trang_thai_tien"], n["giao_dich_ngan_hang"], n["_ghi"]["lech_tien"]), ("Đã thấy tiền về", "BT-G", None))
	la("chỉ đúng lượt A, chỉ đổi trạng thái và ghi chú", (sorted(ghi), ghi["A"]["trang_thai_khop"], sorted(ghi["A"])),
		(["A", "dem"], "Không áp dụng", ["ghi_chu_khop", "trang_thai_khop"]))
	n, ghi = _chay_grab([("BT-G", "2026-12-31", 790000, "Grab TT 1")], LAM_LAI)
	la("thiếu số không rõ: lệch, không đụng dòng nào", (n["trang_thai_tien"], n["giao_dich_ngan_hang"], ghi), ("Lệch tiền về", "", {}))
	la("đủ hai số cho tin sáng", n["_ghi"]["lech_tien"], {"gd": "BT-G", "nhan": 790000, "bao": 1000000})


@ca("v1378 GrabFood: tiền của ngày báo khác không bị lấy làm khoản gần nhất để báo lệch")
def _():
	def kq(gd):
		return K.khop_ngan_hang("grabfood", 1000000, "2026-12-29", "2027-01-05", gd, ngay_ve="2026-12-31")[:2]
	la("chỉ có tiền hôm trước: chờ", kq([_gr(900000, "2026-12-30")]), ("Chưa thấy tiền về", []))
	la("tiền đúng ngày khác số: lệch đúng khoản đó", kq([_gr(900000, "2026-12-30", "BT-X"), _gr(950000)]), ("Lệch tiền về", ["BT-G"]))
	la("đúng số về sớm hay muộn vẫn nhận", kq([_gr(1000000, "2027-01-02")]), ("Đã thấy tiền về", ["BT-G"]))


# ------------------------------------------------------------ bộ đọc tệp

DONG_591 = " 5:28 PM      GF-591       Trả thẻ / Ví        115.000      0        -    -17.250        -14.389             0    83.361\n"
TIEN_591 = "115.000      0        -    -17.250        -14.389             0    83.361"


@ca("v1378 GrabFood PDF: đơn bị cắt theo cột (giờ, mã, phương thức, tiền nằm khác dòng) vẫn đọc đủ, kể cả có đơn khác chen giữa")
def _():
	dung("dòng mẫu còn trong tệp", DONG_591 in NVHTN_DON)
	muon = sorted((d["ma_don"], d["thuc_nhan"]) for d in M.doc(_nvhtn())["dong"] if d["loai"] == "ban")
	con = NVHTN_DON.replace(DONG_591, "")
	dau, sau = con.split("\n", 1)
	for ten, manh in (
			("giờ và phương thức, rồi mã và tiền", "5:28 PM    Trả thẻ / Ví\nGF-591   %s\n" % TIEN_591),
			("giờ, mã và tiền, rồi phương thức", "5:28 PM    GF-591   %s\nTrả thẻ / Ví\n" % TIEN_591),
			("tiền tố, rồi giờ kèm đuôi mã", "GF-\n5:28 PM   591A   Trả thẻ / Ví   %s\n" % TIEN_591)):
		kq = M.doc(_nvhtn(don=manh + con))
		la(ten + ": không lỗi", (kq["dong_loi"], kq["loi"]), ([], []))
		la(ten + ": đủ đơn", sorted((d["ma_don"].replace("591A", "591"), d["thuc_nhan"]) for d in kq["dong"] if d["loai"] == "ban"), muon)
	kq = M.doc(_nvhtn(don="5:28 PM    Trả thẻ / Ví\n" + dau + "\nGF-591   %s\n" % TIEN_591 + sau))
	la("một đơn đủ chen giữa hai mảnh", (kq["dong_loi"], kq["loi"], sorted((d["ma_don"], d["thuc_nhan"]) for d in kq["dong"] if d["loai"] == "ban")), ([], [], muon))


@ca("v1378 GrabFood PDF: thiếu mảnh, mảnh của hai đơn, chữ lạ thì vẫn báo, không đoán")
def _():
	la("thiếu tiền", M.ghep_don_grab(["5:28 PM  Trả thẻ / Ví", "GF-591"]), None)
	nem("hai giờ", lambda: M.ghep_don_grab(["5:28 PM  Trả thẻ / Ví", "5:29 PM GF-591 " + TIEN_591]), M.LoiDong)
	nem("hai dãy tiền", lambda: M.ghep_don_grab(["GF-591 " + TIEN_591, "GF-592 " + TIEN_591]), M.LoiDong)
	la("chữ lạ không phải mảnh", M.manh_don_grab("Đơn hàng Delivery"), None)
	la("số trang không phải mảnh", M.loai_manh_grab("12"), "")
	con = NVHTN_DON.replace(DONG_591, "5:28 PM    Trả thẻ / Ví\n")
	kq = M.doc(_nvhtn(don=con))
	la("mất nửa đơn thì báo đúng một dòng lỗi", len(kq["dong_loi"]), 1)


@ca("v1378 GrabFood PDF: khoản bồi hoàn mã MC- được đọc và cộng vào tổng")
def _():
	mkt = """Điều chỉnh
 10 Th11, 6:16 PM      MC-001      GF-451     Customer Complaint          -47.292
                                                                          VND-47.292
Hướng dẫn đọc hiểu báo cáo
"""
	kq = M.doc(_nvhtn(mkt=mkt, tong="400.000"))
	la("không lỗi", (kq["dong_loi"], kq["loi"]), ([], []))
	la("một khoản điều chỉnh", [(d["ma_don"], d["thuc_nhan"]) for d in kq["dong"] if d["loai"] == "dieu_chinh"], [("GF-451", -47292)])


@ca("v1378 beFood: đơn thất bại có in thu nhập bị bỏ, nhưng tổng đơn thành công vẫn là cổng chặn cuối")
def _():
	hong = _don("20:00:00", "10000004", "90000", "90000", "90000", "0", "76500", tt="Thất bại")
	la("bỏ đơn, tổng đúng", (len(M.doc(_tep(DON + [hong]))["dong"]), M.doc(_tep(DON + [hong]))["loi"]), (3, []))
	dung("bỏ mà tổng tệp không khớp thì báo", bool(M.doc(_tep(DON[:-1] + [hong]))["loi"]))


# ------------------------------------------------------------ thư quá hạn

LICH = [dict(vendor=v, tan_suat=t, han_gio=g, han_ngay=n, ngay_lam_viec=l) for v, t, g, n, l in T.LICH_MAC_DINH]
LE = lambda d: d == datetime.date(2027, 1, 1)  # noqa: E731


def _bc(vendor, ngay, tk="", **k):
	return dict(dict(vendor=vendor, tai_khoan=tk, tu_ngay=ngay, den_ngay=ngay, kenh_nhan=T.KENH, duong_vao=T.DV_THU), **k)


def _du(hom, bo=(), vendor="GrabFood", tk=("GRABFOOD:5-GIA",)):
	h = datetime.date.fromisoformat(hom)
	return [_bc(vendor, str(h - datetime.timedelta(days=i)), t) for i in range(1, 20) for t in tk
		if (str(h - datetime.timedelta(days=i)), t) not in bo]


def _qh(hom, nguon, vendor="GrabFood", le=None, tien=(), bat="2026-11-01"):
	return [(x["vendor"], x["tai_khoan"], x["viec"]) for x in T.thu_qua_han([l for l in LICH if l["vendor"] == vendor], hom, nguon, bat, le, tien)]


@ca("v1378 thư quá hạn: GrabFood, ShopeeFood nhắc sau 3 ngày làm việc, không tính cuối tuần và ngày lễ; đúng cửa hàng nào thiếu")
def _():
	tk = ("GRABFOOD:5-A", "GRABFOOD:5-B")
	thieu = {("2026-12-31", tk[0])}
	# 31/12 thứ Năm, 01/01 lễ, 02-03/01 cuối tuần: ngày làm việc thứ ba là thứ Tư 06/01.
	for hom, co in (("2027-01-01", 0), ("2027-01-04", 0), ("2027-01-05", 0), ("2027-01-06", 1)):
		la("báo cáo 31/12 xét ngày %s" % hom, _qh(hom, _du(hom, thieu, tk=tk), le=LE),
			[("GrabFood", tk[0], "chưa có báo cáo ngày 31/12")] * co)
	la("không có lịch lễ thì sớm hơn một ngày", len(_qh("2027-01-05", _du("2027-01-05", thieu, tk=tk))), 1)
	cho = _du("2027-01-06", thieu, tk=tk) + [_bc("GrabFood", "2026-12-31", tk[0], kenh_nhan="Tải tay", duong_vao=T.DV_CHO)]
	la("đã tải tay, chờ giám đốc duyệt: không nhắc", _qh("2027-01-06", cho, le=LE), [])
	la("trước ngày bật hộp thư: không nhắc", _qh("2027-01-06", _du("2027-01-06", thieu, tk=tk), le=LE, bat="2027-01-01"), [])


@ca("v1378 thư quá hạn: OnePay, Shinhan không có giao dịch thì không nhắc; tiền đã về quá 2 ngày làm việc mà chưa có báo cáo mới nhắc, gộp theo ngày")
def _():
	la("không có tiền mở: không nhắc dù chưa có báo cáo nào", _qh("2027-01-06", [], "Shinhan POS"), [])
	tien = [dict(vendor="Shinhan POS", ngay="2026-12-31", tien=1200000), dict(vendor="Shinhan POS", ngay="2026-12-31", tien=1800000),
		dict(vendor="OnePay", ngay="2026-12-31", tien=5)]
	la("04/01 mới một ngày làm việc", _qh("2027-01-04", [], "Shinhan POS", LE, tien), [])
	la("05/01 nhắc, gộp hai khoản", _qh("2027-01-05", [], "Shinhan POS", LE, tien),
		[("Shinhan POS", "", "tiền về ngày 31/12 (3.000.000 đ) mà chưa có báo cáo")])


@ca("v1378 nhắc một lần: việc đã nhắc không lên Zalo lại, việc mới vẫn lên; gửi lỗi thì sáng sau thử lại")
def _():
	nho, loi, gui = {}, [], []
	import sys

	import vagabond
	gm = NS(ghi=lambda k, v, cha=None: nho.__setitem__(k, v), MAC_DINH="__default")
	so, ghi_hong = [], []
	fr = NS(db=NS(get_default=lambda k: nho.get(k), exists=lambda dt, loc: (loc["ma_tin"], loc["dau"]) in so), utils=NS(nowdate=lambda: "2027-01-05", add_days=_ngay),
		log_error=lambda title=None, **k: loi.append(title))

	def gui_that(x, dau):
		gui.append([i["khoa"] for i in x])
		if not ghi_hong:
			so.append(("kt_thu", dau))

	def chay(ds, ham=None):
		with patch.dict(sys.modules, {"vagabond.ghi_moc": gm}), patch.object(vagabond, "ghi_moc", gm, create=True), \
				patch.object(T, "_frappe", lambda: fr):
			T._nhac("thử", lambda: [dict(khoa=k) for k in ds], ham or gui_that, "kt_thu")
	chay(["a", "b"], lambda x, dau: 1 / 0)
	la("gửi lỗi: ghi lỗi, chưa nhớ", (len(loi), nho), (1, {}))
	ghi_hong.append(1)
	chay(["a", "b"])
	la("ghi tin hỏng mà không ném lỗi: chưa nhớ, sáng sau gửi lại", (gui, nho), ([["a", "b"]], {}))
	ghi_hong.clear(), gui.clear()
	chay(["a", "b"]), chay(["a", "b"]), chay(["b", "c"]), chay([])
	la("mỗi việc một lần", gui, [["a", "b"], ["c"]])
	nho[T.KHOA_DA_NHAC] = json.dumps({"cu": "2026-01-01", "a": "2027-01-04"})
	chay(["d"])
	la("bỏ dấu cũ quá 120 ngày", sorted(json.loads(nho[T.KHOA_DA_NHAC])), ["a", "d"])
	nho[T.KHOA_DA_NHAC] = "hỏng"
	chay(["e"])
	la("dấu hỏng thì coi như chưa nhắc", gui[-1], ["e"])


# ------------------------------------------------------------ máy đọc lại, máy xác nhận

@ca("v1378 máy đọc lại: chỉ nguồn lỗi đọc bằng bộ đọc cũ, mỗi phiên bản một lần; nguồn hỏng không chặn nguồn sau")
def _():
	from vagabond import doi_soat_vendor as V
	kho = {n: Doi(name=n, trang_thai="Cần xử lý", phien_ban="v643") for n in ("N1", "N2", "N3")}
	loc, loi, viec = [], [], []

	def get_all(dt, filters=None, limit_page_length=0, **k):
		loc.append(filters)
		return [r for r in kho.values() if r.trang_thai in filters["trang_thai"][1] and r.phien_ban != filters["phien_ban"][1]
			and ("name" not in filters or r.name in filters["name"][1])][:limit_page_length]

	def doc(n):
		viec.append(n.name)
		if n.name == "N1":
			raise RuntimeError("tệp mất")
		if n.name == "N2":
			n["trang_thai"] = "Đã nhận"
	db = NS(get_value=lambda dt, n, f: kho[n][f], set_value=lambda dt, n, f, v, **k: kho[n].__setitem__(f, v),
		rollback=lambda: viec.append("lùi"), commit=lambda: None)
	with patch.object(V, "frappe", NS(get_all=get_all, db=db, get_traceback=lambda: "", log_error=lambda *a: loi.append(a))), \
			patch.object(V, "_doc_lai_tep_luu", doc):
		la("một đọc được", V.may_doc_lai(), dict(so=3, tot=1))
		la("lượt sau không đọc lại nữa", V.may_doc_lai(), dict(so=0, tot=0))
		kho["N3"]["phien_ban"] = kho["N1"]["phien_ban"] = "v643"
		la("trần mỗi lượt", V.may_doc_lai(toi_da=1)["so"], 1)
		la("danh sách riêng, rỗng thì không đụng gì", V.may_doc_lai(chi=[]), dict(so=0, tot=0))
	la("nguồn lỗi lùi rồi đi tiếp", viec[:4], ["N1", "lùi", "N2", "N3"])
	la("một lỗi vào sổ mỗi lần hỏng", len(loi), 2)
	la("bỏ nguồn bị giám đốc từ chối và nguồn không còn tệp", (loc[0]["duong_vao"], loc[0]["tep"]), (["!=", "Từ chối"], ["is", "set"]))


DU = dict(kenh_nhan=T.KENH, duong_vao=T.DV_THU, trang_thai="Đã nhận", nhom="Tiền bán", trang_thai_tien="Đã thấy tiền về",
	so_chua_noi=0, so_da_noi=3, kiem_so_du="", phi_vuot=0, xac_nhan_luc=None, xac_nhan_boi=None)


@ca("v1378 máy xác nhận: chỉ nguồn đủ năm bước, đọc lại trong khoá; còn kẹt bước nào thì để nguyên")
def _():
	from vagabond import doi_soat_vendor as V
	kho = {"DU": Doi(DU, name="DU"), "LECH": Doi(DU, name="LECH", trang_thai_tien="Lệch tiền về"),
		"CHO": Doi(DU, name="CHO", kenh_nhan="Tải tay", duong_vao=T.DV_CHO), "VUA": Doi(DU, name="VUA"), "NGOAI": Doi(DU, name="NGOAI")}
	trong_khoa = []

	def khoa():
		trong_khoa.append(1)
		if len(trong_khoa) == 2:
			kho["VUA"]["trang_thai_tien"] = "Lệch tiền về"  # lượt khác vừa đổi trong lúc chờ khoá
		return nullcontext()
	fr = NS(get_all=lambda dt, filters=None, **k: [Doi(r) for r in kho.values() if r.name in filters["name"][1]],
		db=NS(get_value=lambda dt, n, f, as_dict=False: Doi(kho[n]), set_value=lambda dt, n, v, **k: kho[n].update(v)),
		utils=NS(now_datetime=lambda: "2027-01-02 08:00:00"))
	with patch.object(T, "_frappe", lambda: fr), patch.object(V, "khoa_doi_chieu", khoa), patch.object(T, "_dau_hien", lambda n: "dau-" + n):
		la("một nguồn", T.may_xac_nhan(chi=["DU", "LECH", "CHO", "VUA"]), 1)
	la("ghi tên máy", (kho["DU"]["xac_nhan_boi"], kho["DU"]["xac_nhan_dau"]), (T.MAY, "dau-DU"))
	la("các nguồn khác giữ nguyên", [kho[n]["xac_nhan_luc"] for n in ("LECH", "CHO", "VUA", "NGOAI")], [None] * 4)
	la("màn nói máy đã xác nhận", T.buoc_nguon(kho["DU"])["nhan"][5], "Máy đã xác nhận, đủ năm bước")
	la("kế toán bấm thì vẫn ghi kế toán", T.buoc_nguon(Doi(DU, xac_nhan_luc="x", xac_nhan_boi="ketoan@vi-du.vn"))["nhan"][5], "Kế toán đã xác nhận")


@ca("v1378 lượt mỗi giờ: đọc lại tệp trước, dò tiền, nối chứng từ, xác nhận sau cùng; một bước hỏng không chặn bước sau")
def _():
	from vagabond import doi_soat_vendor as V
	viec, loi = [], []

	def buoc(ten):
		def f(*a):
			viec.append(ten)
			if ten in ("doc", "noi"):
				raise RuntimeError(ten)
		return f
	with ExitStack() as st:
		for m, ten, nhan in ((V, "quet_email", "thu"), (V, "may_doc_lai", "doc"), (V, "do_lai_tien_ve", "tien"),
				(V, "doi_chieu_lai_dong", "noi"), (T, "may_xac_nhan", "xac nhan")):
			st.enter_context(patch.object(m, ten, buoc(nhan)))
		for ten, f in (("set_user", lambda u: None), ("log_error", lambda *a: loi.append(a)), ("get_traceback", lambda: "")):
			st.enter_context(patch.object(V.frappe, ten, f, create=True))
		V.quet_moi_gio()
	la("thứ tự", viec, ["thu", "doc", "tien", "noi", "xac nhan"])
	la("hai lỗi vào sổ", len(loi), 2)
