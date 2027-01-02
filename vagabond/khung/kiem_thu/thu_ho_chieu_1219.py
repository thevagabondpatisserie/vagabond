# -*- coding: utf-8 -*-
"""v1219 (#760 mục 2): Hộ chiếu bánh, Le Passeport Vagabond. Phần thuần và màn thật chạy trong node.

Ca chốt các bẫy: phần lẻ của từng đơn bị rơi mất, tiền hoàn không trừ dấu, đi vòng mới mà đếm lẫn dấu vòng cũ, cấp lại vòng đã thưởng.
Phần chạm hệ ở kiem_that/thu_ho_chieu_1219.py. Dữ liệu GIẢ."""
import itertools
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import ho_chieu_thuan as H  # noqa: E402
from vagabond import qua_qr_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _km(**k):
	return dict({"hc_che_do": "Tu chay", "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan", "hc_moc": 10, "hc_moi_dau": 100000, "qr_ngan_sach": 1000000,
		"qr_doi_chung": 0, "dong_mon": [{"vai_tro": "Uu dai", "item_code": "KHAN", "so_luong": 1}]}, **k)


def _d(tien, hd="HD1", ngay="2026-12-01"):
	return {"hd": hd, "tien": tien, "ngay": ngay}


@ca("v1219 khai chương trình: khai đủ thì chạy, tắt thì không đòi gì, từng chỗ sai đều có câu báo")
def _():
	la("đủ, mô phỏng, tắt, bản ghi cũ", [H.loi_khai(x) for x in (_km(), _km(hc_che_do="Mo phong"), {"hc_che_do": "Tat"}, {})], ["", "", "", ""])
	for k in ({"cach_thuc": "Mua X tang Y"}, {"cach_ma": "Khong can ma"}, {"qr_che_do": "Mo phong"}, {"vi_phat": 1}, {"tu_them": 1}, {"can_otp": 1}, {"doi_tuong": "Sinh nhat"},
			{"hc_moc": 0}, {"hc_moc": 31}, {"hc_moi_dau": 0}, {"hc_moi_dau": 999}, {"qr_ngan_sach": 0}, {"qr_doi_chung": 51}, {"dong_mon": [{"vai_tro": "Dieu kien", "item_code": "HOP"}]},
			{"dong_mon": [{"vai_tro": "Uu dai", "item_code": "M%d" % i} for i in range(7)]}, {"dong_mon": [{"vai_tro": "Uu dai", "item_code": "M1"}] * 2}):
		dung("báo khi %s" % k, bool(H.loi_khai(_km(**k))))


@ca("v1219 dấu: cứ mỗi 100.000 đ một dấu, phần lẻ cộng dồn sang đơn sau, dấu mang ngày của đơn làm tròn đủ tiền, thứ tự đọc nào cũng ra cùng kết quả")
def _():
	dem = lambda *t: len(H.cac_dau([_d(x, "HD%d" % i) for i, x in enumerate(t)], 100000))  # noqa: E731
	la("mép", [dem(99999), dem(100000), dem(199999), dem(1000000), dem(), dem(0), dem(-50000)], [0, 1, 1, 10, 0, 0, 0])
	la("cộng dồn", [dem(60000, 60000), dem(150000, 150000), dem(99999, 1)], [1, 3, 1])
	la("đơn hoàn quá tay không ăn lẹm dấu của đơn khác", (dem(100000, -50000), dem(50000, -50000, 50000)), (1, 1))
	ds = [_d(60000, "HD1", "2026-12-03"), _d(250000, "HD2", "2026-12-01"), _d(90000, "HD3", "2026-12-06")]
	la("ngày từng dấu, mọi thứ tự", {tuple(H.cac_dau(p, 100000)) for p in itertools.permutations(ds)}, {("2026-12-01", "2026-12-01", "2026-12-03", "2026-12-06")})
	la("chưa khai số tiền", H.cac_dau(ds, None), [])


@ca("v1219 con đường: nhận quà xong thì chặng mới đếm từ dấu tiếp theo, chưa nhận thì con đường đầy, thiếu dấu sau khi trả hàng không ra số âm")
def _():
	n = list(range(1, 24))
	la("23 dấu", [H.con_duong(n, 10, x) for x in (0, 1, 2, 3)], [(10, n[:10]), (10, n[10:20]), (3, [21, 22, 23]), (0, [])])


@ca("v1409 dấu chờ xác nhận: cộng dồn cùng phần lẻ của bill đã ghi sổ, không quá vòng đang đi, không âm, không có bill chờ thì bằng 0")
def _():
	cho = lambda ghi, nhap, xong=0: H.so_cho([_d(x, "HD%d" % i) for i, x in enumerate(ghi)], [_d(x, "N%d" % i, "2026-12-02") for i, x in enumerate(nhap)], 100000, 10, xong)  # noqa: E731
	la("cộng dồn phần lẻ", [cho([60000], [50000]), cho([60000], [30000]), cho([], [250000]), cho([700000], [])], [1, 0, 2, 0])
	la("đủ vòng thì dừng ở mười", [cho([800000], [1000000]), cho([1000000], [500000])], [2, 0])
	la("đã đổi một quà thì tính ở vòng hai, trả hàng thiếu dấu không ra số âm", [cho([1100000], [200000], 1), cho([500000], [100000], 1)], [2, 0])


@ca("v1224 món khách chọn: chương trình thu về đúng một món, giữ dòng điều kiện, giữ số lượng; không chọn thì nguyên vẹn, bản gốc không đổi")
def _():
	from vagabond.khuyen_mai import chi_mon, doc_hua, ghi_hua

	km = _km(dong_mon=[{"vai_tro": "Dieu kien", "item_code": "HOP"}, {"vai_tro": "Uu dai", "item_code": "A", "so_luong": 1}, {"vai_tro": "Uu dai", "item_code": "B", "so_luong": 2}])
	rut = lambda *hua: [(m["item_code"], m.get("so_luong"), m["vai_tro"]) for m in chi_mon(km, hua)["dong_mon"]]  # noqa: E731
	la("số đã hứa đứng trên số của phiếu, kể cả khi món đã rút, nhiều món giữ đủ", (rut(("B", 3)), rut(("C", 2), ("A", 1))[1:]), ([("HOP", None, "Dieu kien"), ("B", 3, "Uu dai")], [("C", 2, "Uu dai"), ("A", 1, "Uu dai")]))
	la("ghi rồi đọc lại, ô trống", (doc_hua(ghi_hua([{"ma": "A", "sl": 1.5}, {"ma": "B", "sl": 2}])), doc_hua(None), doc_hua(ghi_hua([]))), ([("A", 1.5), ("B", 2)], [], []))
	la("nguyên vẹn", (chi_mon(km, None) is km, len(km["dong_mon"]), H.tu_chon([1]), H.tu_chon([1, 2])), (True, 3, False, True))


@ca("v1219 cấp lại: đã phát, đã dùng, hết hạn, đối chứng thì không bao giờ; thu hồi thì được; mô phỏng chỉ lên thật khi Tự chạy; khoá đọc ngược được")
def _():
	la("Tự chạy", [H.nen_cap(x, True) for x in (None, T.DA_NHAN, T.DA_DUNG, T.HET_HAN, T.DOI_CHUNG, T.THU_HOI, T.MO_PHONG)], [True, False, False, False, False, True, True])
	la("mô phỏng", [H.nen_cap(x, False) for x in (None, T.MO_PHONG)], [True, False])
	la("khoá", (H.tach_khoa(H.khoa("KM1", "Khách: A")), H.tach_khoa(H.khoa("KM1", "A", 12)), H.la_khoa("HD-0001"), H.la_khoa(H.khoa("KM1", "A"))), (("KM1", "Khách: A", 1), ("KM1", "A", 12), False, True))


@ca("v1219 màn thật: phiếu chương trình và bản đồ đóng dấu ở Trang chính")
def _():
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/ho_chieu_1219.js")], capture_output=True, text=True, timeout=120)
	dung(r.stdout[-3000:] + r.stderr[-2000:], r.returncode == 0)
