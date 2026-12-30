# -*- coding: utf-8 -*-
"""v1218 (#760 mục 1): Quà trên mã QR, Le Petit Cadeau. Phần thuần và màn thật chạy trong node.

Ca chốt các bẫy: phát quá ngân sách khi chưa biết giá vốn, quà quay ngược trạng thái khi lượt quét chạy lại, đơn gốc huỷ sau khi
khách đã dùng quà mà không ai biết, kết luận lãi tăng thêm trên vài khách. Phần chạm hệ ở kiem_that/thu_qua_qr_1218.py. Dữ liệu GIẢ."""
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import qua_qr_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _km(**k):
	return dict({"qr_che_do": "Tu chay", "cach_thuc": "Tang mon", "cach_ma": "Ma dung mot lan", "qr_don_tu": 200000, "qr_ngan_sach": 1000000, "qr_doi_chung": 10,
		"dong_mon": [{"vai_tro": "Uu dai", "item_code": "KHAN", "so_luong": 1}]}, **k)


@ca("v1218 khai chương trình: khai đủ thì chạy, tắt thì không đòi gì, từng chỗ sai đều có câu báo")
def _():
	la("đủ, mô phỏng, tắt, bản ghi cũ chưa có ô", [T.loi_khai(x) for x in (_km(), _km(qr_che_do="Mo phong"), {"qr_che_do": "Tat"}, {})], ["", "", "", ""])
	for k in ({"cach_thuc": "Mua X tang Y"}, {"cach_ma": "Khong can ma"}, {"vi_phat": 1}, {"tu_them": 1}, {"can_otp": 1}, {"doi_tuong": "Sinh nhat"}, {"qr_don_tu": 0},
			{"qr_ngan_sach": 0}, {"qr_doi_chung": 51}, {"dong_mon": [{"vai_tro": "Dieu kien", "item_code": "HOP"}]}):
		dung("báo khi %s" % k, bool(T.loi_khai(_km(**k))))
	dung("0 phần trăm đối chứng là giá trị hợp lệ", not T.loi_khai(_km(qr_doi_chung=0)))


@ca("v1218 ngân sách và lượt: đúng tới đồng cuối, chưa biết giá vốn thì không phát, đếm theo số quyền đã hứa")
def _():
	la("ngân sách 100", [T.vua_ngan_sach(100, g, t) for g, t in ((60, 40), (61, 40), (0, 0), (0, -1))], [True, False, False, False])
	la("trần hai lượt, trần ba món mỗi phần hai món, không đặt trần", [T.con_luot(k, n, n * 2, 2) for k, n in (({"so_lan_toi_da": 2}, 1), ({"so_lan_toi_da": 2}, 2),
		({"so_qua_toi_da": 3}, 0), ({"so_qua_toi_da": 3}, 1), ({}, 999))], [True, False, True, False, True])
	la("món khác số lượng: đang giữ ba với một, trần bốn thì hết, trần năm còn", [T.con_luot({"so_qua_toi_da": t}, 2, 4, 1) for t in (4, 5)], [False, True])
	la("đơn gốc", [T.don_con_dat(*x) for x in ((200000, 200000, 0), (199000, 200000, 0), (500000, 200000, 1), (0, 0, 0))], [True, False, False, False])


@ca("v1218 nhóm đối chứng: cùng một khách luôn cùng nhóm, tỉ lệ gần đúng số đã khai, 0 là không ai")
def _():
	n = sum(T.la_doi_chung("KM1", "KH%s" % i, 10) for i in range(5000))
	dung("khoảng 10 phần trăm, được %s" % n, 400 < n < 600)
	la("cùng khách", {T.la_doi_chung("KM1", "KH7", 50) for _i in range(5)}.__len__(), 1)
	la("0 phần trăm", sum(T.la_doi_chung("KM1", "KH%s" % i, 0) for i in range(500)), 0)


@ca("v1218 bước tiếp của một quyền: đủ các ngả, chạy lại trên kết quả vừa ra thì đứng yên")
def _():
	nay, con, het = "2026-12-30", "2027-01-05", "2026-12-29"
	vc = lambda tt, han=con: {"trang_thai": tt, "han_dung": han}  # noqa: E731
	bang = [
		((T.CHO_NHAN, con, None, True), (T.CHO_NHAN, False, False)), ((T.CHO_NHAN, het, None, True), (T.HET_HAN, False, False)),
		((T.CHO_NHAN, nay, None, True), (T.CHO_NHAN, False, False)), ((T.CHO_NHAN, con, None, False), (T.THU_HOI, False, False)),
		((T.DA_NHAN, het, vc("Chua dung"), True), (T.DA_NHAN, False, False)), ((T.DA_NHAN, con, vc("Chua dung", het), True), (T.HET_HAN, False, False)),
		((T.DA_NHAN, con, vc("Chua dung"), False), (T.THU_HOI, True, False)), ((T.DA_NHAN, con, vc("Da dung"), True), (T.DA_DUNG, False, False)),
		((T.DA_NHAN, con, vc("Da dung"), False), (T.DA_DUNG, False, True)), ((T.DA_DUNG, con, vc("Da dung"), False), (T.DA_DUNG, False, True)),
		((T.DA_DUNG, con, vc("Chua dung"), True), (T.DA_NHAN, False, False)), ((T.DA_NHAN, con, vc("Da huy"), True), (T.THU_HOI, False, False)),
		((T.HET_HAN, het, vc("Da dung", het), True), (T.DA_DUNG, False, False)), ((T.THU_HOI, con, vc("Da huy"), False), (T.THU_HOI, False, False)),
	]
	for (tt, han, v, dat), mong in bang:
		r = T.buoc_tiep({"trang_thai": tt, "han_quet": han}, v, dat, nay)
		la("%s, mã %s, đơn gốc %s" % (tt, (v or {}).get("trang_thai"), dat), (r[0], r[1], bool(r[2])), mong)
		la("chạy lại đứng yên", T.buoc_tiep({"trang_thai": r[0], "han_quet": han}, dict(v, trang_thai="Da huy") if r[1] else v, dat, nay)[0], r[0])


@ca("v1218 số liệu: can thiệp tính trên 100 quà đã phát, mô phỏng và đối chứng không tính là đã phát; dưới 30 khách mỗi nhóm thì không đưa số lãi")
def _():
	s = T.tom_tat({T.CHO_NHAN: 10, T.DA_NHAN: 20, T.DA_DUNG: 15, T.HET_HAN: 4, T.THU_HOI: 1, T.MO_PHONG: 7, T.DOI_CHUNG: 5}, 1)
	la("tóm tắt", (s["cap"], s["nhan"], s["doi"], s["can_thiep_100"], T.tom_tat({}, 0)["can_thiep_100"]), (50, 35, 15, 2.0, 0.0))
	a, b = {"khach": 100, "quay_lai": 40, "lai": 5000000}, {"khach": 50, "quay_lai": 10, "lai": 1000000}
	la("lãi thêm: 100 khách x (50.000 - 20.000), giá vốn quà đã nằm trong lãi nên không trừ lần nữa", T.so_sanh(a, b), {"tl_qua": 40.0, "tl_doi_chung": 20.0, "n_qua": 100, "n_doi_chung": 50, "du": 1, "lai_them": 3000000})
	la("ít khách, không có khách", (T.so_sanh(a, dict(b, khach=29))["lai_them"], T.so_sanh({"khach": 0, "quay_lai": 0, "lai": 0}, {"khach": 0, "quay_lai": 0, "lai": 0})["du"]), (None, 0))
	from vagabond import lai_khach

	d = lambda goc, sl, tien: {"goc": goc, "khach": goc[0], "luc": 1, "ngay": 1, "item_code": "M", "sl": sl, "tien": tien}  # noqa: E731
	ds = [d("A1", 3, 300), d("A1", -1, -100), d("B1", 2, 200), d("B1", -2, -200), d("C1", 2, 200), d("C1", 0, -200), d("D1", 1, 0), d("F1", 1, 0), d("F1", -1, 0), d("E1", 1, 100), dict(d("E1", 1, 50), item_code="?")]
	hoan = lambda goc, tien: [d(goc, 3, 300), dict(d(goc, -3, -tien), hoan_tien=1)]  # noqa: E731
	la("hoàn tiền: hoàn một phần thì khách giữ bánh, hoàn hết thì thôi", [(x["khach"], x["lai"]) for x in lai_khach.rong(hoan("G1", 150) + hoan("H1", 300), {"M": 40})], [("G", 30)])
	o = lambda ma, *ds: [x["banh_o"] for x in lai_khach.rong([dict(d("K1", sl, t), item_code=m) for m, sl, t in ((ma, 1, 100),) + ds], {})]  # noqa: E731
	la("bánh nguyên ổ: có, chỉ mua nước, bánh được tặng 0 đ, trả lại bánh mà giữ nước", (o("BAWC1"), o("NUOC"), o("NUOC", ("BAWC1", 1, 0)), o("NUOC", ("BAWC1", 1, 100), ("BAWC1", -1, -100))), ([True], [False], [False], [False]))
	la("bù trả hàng: trả một phần, trả hết, hoàn hết tiền, đơn 0 đ, đơn 0 đ trả lại, món chưa biết giá vốn", [(x["khach"], x["lai"]) for x in lai_khach.rong(ds, {"M": 40})], [("A", 120), ("D", -40), ("E", 60)])
	la("câu quà", T.cau_qua([{"ten": "Bánh Giả", "sl": 1}, {"ten": "Trà Giả", "sl": 2.0}]), "1 Bánh Giả, 2 Trà Giả")


@ca("v1218 màn thật trong node (hanh_vi/qua_qr_1218.js): quét QR là quà vào ví, bấm dùng một nút, thu ngân chỉ gắn khách; bỏ mã, đổi khách, hết hàng, mất mạng")
def _():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/qua_qr_1218.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("chạy đạt", (r.returncode, (r.stdout + r.stderr)[-900:] if r.returncode else ""), (0, ""))
