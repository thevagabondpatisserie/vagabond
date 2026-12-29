# -*- coding: utf-8 -*-
"""v1219 (#760 mục 2): Hộ chiếu bánh, Le Passeport Vagabond. Phần thuần và màn thật chạy trong node.

Ca chốt các bẫy: hai cỡ của một bánh ra hai dấu, trả hoá đơn này làm mất bánh mua ở hoá đơn khác, bánh được tặng lại đóng thêm dấu,
cấp lại mốc đã thưởng. Phần chạm hệ ở kiem_that/thu_ho_chieu_1219.py. Dữ liệu GIẢ."""
import itertools
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import ho_chieu_thuan as H  # noqa: E402
from vagabond import qua_qr_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _km(**k):
	return dict({"hc_che_do": "Tu chay", "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan", "hc_moc": 3, "hc_nhom": "Bánh lát\nBánh nướng", "qr_ngan_sach": 1000000,
		"qr_doi_chung": 0, "dong_mon": [{"vai_tro": "Uu dai", "item_code": "KHAN", "so_luong": 1}]}, **k)


def _d(ten, sl, hd="HD1", ngay="2026-12-01", tien=None, ma=None):
	return {"hd": hd, "ten": ten, "ma": ma or ten, "sl": sl, "tien": sl * 1000 if tien is None else tien, "ngay": ngay}


def _ten(ds, qua=None):
	return [d["ten"] for d in H.cac_dau(ds, qua)]


@ca("v1219 khai chương trình: khai đủ thì chạy, tắt thì không đòi gì, từng chỗ sai đều có câu báo")
def _():
	la("đủ, mô phỏng, tắt, bản ghi cũ", [H.loi_khai(x) for x in (_km(), _km(hc_che_do="Mo phong"), {"hc_che_do": "Tat"}, {})], ["", "", "", ""])
	for k in ({"cach_thuc": "Mua X tang Y"}, {"cach_ma": "Khong can ma"}, {"qr_che_do": "Mo phong"}, {"vi_phat": 1}, {"tu_them": 1}, {"can_otp": 1}, {"doi_tuong": "Sinh nhat"},
			{"hc_moc": 0}, {"hc_moc": 61}, {"hc_nhom": " \n"}, {"qr_ngan_sach": 0}, {"qr_doi_chung": 51}, {"dong_mon": [{"vai_tro": "Dieu kien", "item_code": "HOP"}]}):
		dung("báo khi %s" % k, bool(H.loi_khai(_km(**k))))


@ca("v1219 dấu: khác cỡ và mua lặp một dấu, món 0 đ không tính, trả một phần còn dấu, trả hết mất dấu, thứ tự sự kiện nào cũng ra cùng kết quả")
def _():
	la("hai cỡ, mua lặp", _ten([_d("Bánh A, size 12cm", 1), _d("Bánh A, size 16cm", 2, "HD2"), _d("bánh a", 1, "HD3")]), ["Bánh A"])
	la("quà 0 đ", _ten([_d("Bánh A", 1, tien=0)]), [])
	la("hoàn nửa tiền giữ bánh còn dấu, hoàn hết tiền thì mất", [_ten([_d("Bánh A", 1, tien=1000), _d("Bánh A", 0, tien=-n)]) for n in (500, 1000)], [["Bánh A"], []])
	la("trả một phần, trả hết", [_ten([_d("Bánh A", 3), _d("Bánh A", -n)]) for n in (1, 3)], [["Bánh A"], []])
	la("trả hoá đơn này, còn hoá đơn kia", _ten([_d("Bánh A", 1), _d("Bánh A", -1), _d("Bánh A", 1, "HD2")]), ["Bánh A"])
	ds = [_d("Bánh A", 1, ngay="2026-12-03"), _d("Bánh B", 2, "HD2", "2026-12-01"), _d("Bánh B", -2, "HD2", "2026-12-05"), _d("Bánh B", 1, "HD3", "2026-12-06"), _d("Bánh C", 1, "HD4", "2026-12-02")]
	la("mọi thứ tự", {tuple(_ten(p)) for p in itertools.permutations(ds)}, {("Bánh C", "Bánh A", "Bánh B")})


@ca("v1219 dấu: bánh được tặng ở quầy không đóng dấu, mua thêm chính món đó thì có, trả cả hoá đơn có quà không làm mất bánh mua chỗ khác")
def _():
	qua = {("HD1", "Bánh B"): 1}
	la("tặng", _ten([_d("Bánh A", 1), _d("Bánh B", 1)], qua), ["Bánh A"])
	la("mua một tặng một", _ten([_d("Bánh B", 2)], qua), ["Bánh B"])
	la("trả cả hoá đơn", _ten([_d("Bánh B", 1), _d("Bánh B", -1), _d("Bánh B", 1, "HD2")], qua), ["Bánh B"])


@ca("v1219 cấp lại: đã phát, đã dùng, hết hạn, đối chứng thì không bao giờ; thu hồi thì được; mô phỏng chỉ lên thật khi Tự chạy; khoá đọc ngược được")
def _():
	la("Tự chạy", [H.nen_cap(x, True) for x in (None, T.DA_NHAN, T.DA_DUNG, T.HET_HAN, T.DOI_CHUNG, T.THU_HOI, T.MO_PHONG)], [True, False, False, False, False, True, True])
	la("mô phỏng", [H.nen_cap(x, False) for x in (None, T.MO_PHONG)], [True, False])
	la("khoá", (H.tach_khoa(H.khoa("KM1", "Khách: A")), H.la_khoa("HD-0001"), H.la_khoa(H.khoa("KM1", "A"))), (("KM1", "Khách: A"), False, True))


@ca("v1219 màn thật: phiếu chương trình và trang Ví quà")
def _():
	r = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/ho_chieu_1219.js")], capture_output=True, text=True, timeout=120)
	dung(r.stdout[-3000:] + r.stderr[-2000:], r.returncode == 0)
