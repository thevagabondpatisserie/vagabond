"""Ca kiểm Điểm sáng trong tuần trên màn Hôm nay của giám đốc (anh Việt duyệt bản vẽ 30/12/2026). Dữ liệu giả."""

import datetime
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import danh_gia_google_thuan as G  # noqa: E402
from vagabond import diem_sang_tuan as D  # noqa: E402
from vagabond import diem_sang_tuan_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _raw(**k):
	r = {"hd": [("2099-02-06", 20e6), ("2099-02-07", 60e6), ("2099-02-07", 20e6), ("2099-02-12", 100e6)], "hd_cu": [("2099-01-30", 100e6)], "banh": [], "khach": 10, "khach_cu": 5,
		"quen": 4, "gg": 3, "gg_tra_loi": 3, "sao": 2, "sao_cu": 0, "giao": {"2099-02-06": 5, "2099-02-08": 9}, "giao_cu": 7, "tin": 1, "tin_cu": 0, "viec": []}
	return dict(r, **k)


@ca("điểm sáng tuần: tuần là thứ Sáu tới hết thứ Năm đã trọn; sáng thứ Sáu sang tuần mới, thứ Năm vẫn là tuần cũ; qua năm mới, 28/02 không lệch")
def _khoang():
	s = lambda hom: tuple(str(x) for x in T.khoang(hom))
	la("thứ Sáu 13/02/2099", s("2099-02-13"), ("2099-02-06", "2099-02-12"))
	la("thứ Năm 12/02: chưa trọn nên vẫn tuần trước", s("2099-02-12"), ("2099-01-30", "2099-02-05"))
	la("thứ Tư kế tiếp: vẫn tuần vừa rồi", s("2099-02-18"), ("2099-02-06", "2099-02-12"))
	la("qua năm mới", s(datetime.date(2099, 1, 2)), ("2098-12-26", "2099-01-01"))
	la("qua cuối tháng hai", s("2099-03-06"), ("2099-02-27", "2099-03-05"))
	la("nhận cả ngày giờ", s(datetime.datetime(2099, 2, 13, 0, 1)), ("2099-02-06", "2099-02-12"))
	la("tuần trước liền kề, không hở không chồng", tuple(str(x) for x in T.truoc("2099-02-06")), ("2099-01-30", "2099-02-05"))
	kieu, d = [], datetime.date(2099, 2, 12)
	for i in range(6):
		kieu.append(T.KIEU[T.tuan_so(d + datetime.timedelta(days=7 * i)) % 3])
	la("ba bìa xoay đủ, không tuần nào trùng tuần liền trước", (len(set(kieu[:3])), kieu[:3] == kieu[3:]), (3, True))


@ca("điểm sáng tuần: cộng đúng từng ngày, ngày cao nhất, giảm thì ghi giảm; tuần không bán gì thì không có báo cáo")
def _dung():
	d = T.dung("2099-02-06", "2099-02-12", _raw())
	la("tổng, so, bảy ngày", (d["dt"], d["so_voi"], [x["t"] for x in d["ngay"]]), ("200", "Tăng 100% so với tuần trước", [20.0, 80.0, 0.0, 0.0, 0.0, 0.0, 100.0]))
	la("nhãn ngày", ([x["thu"] for x in d["ngay"]], d["ngay"][0]["ngay"], d["dinh"]), (["T6", "T7", "CN", "T2", "T3", "T4", "T5"], "06/02", 6))
	la("câu nhìn lại", d["nhin"][0], "Bán nhiều nhất là thứ Năm 12/02, chiếm 50% cả tuần.")
	la("giao", (d["giao"], d["giao_dinh"], d["giao_ngay"]), (14, 9, "08/02"))
	la("khách quen, trả lời đủ đánh giá", (d["quen10"], d["gg_het"]), (4, 1))
	la("còn đánh giá chưa trả lời thì không khoe", T.dung("2099-02-06", "2099-02-12", _raw(gg_tra_loi=2))["gg_het"], 0)
	la("giảm nói giảm", T.so_voi(80, 100), "Giảm 20% so với tuần trước")
	la("bằng, và tuần trước chưa có số", (T.so_voi(100, 100), T.so_voi(5, 0)), ("Bằng tuần trước", ""))
	la("nghỉ cả tuần", T.dung("2099-02-06", "2099-02-12", _raw(hd=[])), None)
	x = T.dung("2099-02-06", "2099-02-12", _raw(hd=[("2099-02-06", 9e6), ("2099-02-07", -2e6)], giao={}))
	la("ngày trả hàng nhiều hơn bán: vẽ về 0, tổng vẫn trừ", (x["ngay"][1]["t"], x["dt"], x["giao"], x["giao_ngay"]), (0.0, "7", 0, ""))


@ca("điểm sáng tuần: đơn rất lớn làm lệch phép so thì nói ra; không lệch đáng kể thì im")
def _don_lon():
	thuong = [1e6] * 100
	la("tuần trước có đơn lớn", T.cau_don_lon([1.2e6] * 100, thuong + [40e6, 30e6]), "Tuần trước có 2 đơn rất lớn, cộng 70 triệu. Không tính các đơn đó thì tuần này tăng 20%.")
	la("cả hai tuần", T.cau_don_lon(thuong + [90e6], thuong + [30e6]), "Tuần này có 1 đơn rất lớn, cộng 90 triệu; tuần trước có 1 đơn rất lớn, cộng 30 triệu. Không tính các đơn đó thì tuần này bằng tuần trước.")
	la("lệch ít thì im", T.cau_don_lon(thuong + [31e6], thuong + [30e6]), "")
	la("không có đơn lớn, không có tuần trước", (T.cau_don_lon(thuong, thuong), T.cau_don_lon([90e6], [])), ("", ""))


@ca("điểm sáng tuần: bánh xếp theo tiền tăng thêm, bỏ đồ uống, bỏ món không tăng; bộ phận chỉ nêu khi làm gần đủ việc")
def _banh():
	b = lambda ma, sl, tien, ten=None: {"ma": ma, "ten": ten or "Bánh " + ma, "sl": sl, "tien": tien}
	ds = T.banh_tang([b("A", 10, 1000), b("A", 5, 500), b("B", 90, 900), b("C", 1, 3000, "Mẫu Bûche"), b("TRA", 99, 9999), b("E", 1, 600)], [b("A", 3, 300), b("B", 95, 950), b("E", 1, 100)], {"TRA"})
	la("thứ tự, số, dáng vẽ", [(x["ma"], x["sl"], x["cu"], x["hinh"]) for x in ds], [("C", 1, 0, "khuc"), ("A", 15, 3, ""), ("E", 1, 1, "")])
	la("không món nào tăng", T.banh_tang([b("B", 1, 10)], [b("B", 9, 90)]), [])
	v = lambda t, x, n: {"bo_phan": t, "xong": x, "tong": n}
	la("việc ca", [x["bo_phan"] for x in T.viec_tot([v("Quầy", 47, 70), v("Pha chế", 57, 58), v("Phục vụ", 48, 48), v("Ít", 3, 3), v("", 90, 90)])], ["Phục vụ", "Pha chế"])


@ca("điểm sáng tuần: câu khen ngắn hợp với bong bóng nhỏ, thẻ Khách gửi lời khen ở Chấm công vẫn giữ mức dài cũ")
def _khen():
	la("ngắn: chỉ khi xin", (G.cau_khen("Bánh siêu ngon"), G.cau_khen("Bánh siêu ngon", D.KHEN_NGAN)), ("", "Bánh siêu ngon"))
	la("câu chê vẫn bỏ", G.cau_khen("Bánh ngon nhưng phục vụ quá tệ", D.KHEN_NGAN), "")


@ca("điểm sáng tuần: có số đúng tuần thì chỉ đọc; chưa có, sai tuần hay quá cũ thì xếp một lượt tính nền; tuần nghỉ thì không có khối")
def _cho_man():
	hang = []
	def chay(kq, luc="2099-02-13 07:00:00"):
		hang[:] = []
		with um.patch.object(D, "_doc", lambda: kq), um.patch.object(D, "nowdate", lambda: luc[:10]), um.patch.object(D, "khen", lambda a, b: "khen " + a), \
				um.patch.object(D, "now_datetime", lambda: datetime.datetime.strptime(luc, "%Y-%m-%d %H:%M:%S")), \
				um.patch.object(D, "get_datetime", lambda s: datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")), \
				um.patch.object(frappe, "enqueue", lambda m, **k: hang.append(m), create=True):
			return D.cho_man()
	d = {"tu": "2099-02-06", "den": "2099-02-12", "dt": "9"}
	ok = {"luc": "2099-02-13 05:20", "den": "2099-02-12", "d": d}
	la("đủ số", (chay(ok), hang), (dict(d, luc="2099-02-13 05:20", khen="khen 2099-02-06"), []))
	la("chưa có số", (chay(None), len(hang)), ({"dang_tinh": 1}, 1))
	la("sang tuần mới mà lịch chưa chạy: vẫn cho xem tuần cũ, tính nền", (chay(ok, "2099-02-20 05:00:00")["dt"], len(hang)), ("9", 1))
	la("quá 26 giờ", (bool(chay(ok, "2099-02-14 08:00:00")), len(hang)), (True, 1))
	la("tuần nghỉ", (chay(dict(ok, d=None)), hang), (None, []))


@ca("điểm sáng tuần: thứ Sáu gửi nhóm Ban giám đốc đúng số trên màn, mỗi tuần một khoá; số cũ thì tính lại; tuần nghỉ thì không gửi; phần không có số thì bỏ dòng")
def _gui_nhom():
	from vagabond import kenh_zalo
	d = T.dung("2099-02-06", "2099-02-12", _raw())
	tieu_de, dong = T.soan_nhom(d, "Bánh siêu ngon")
	la("tiêu đề", tieu_de, "Điểm sáng trong tuần, từ thứ Sáu 06/02 tới thứ Năm 12/02")
	dung("doanh thu đứng đầu", dong[0].startswith("Doanh thu %s triệu" % d["dt"]))
	dung("có lời khen, có cả câu nhìn lại", 'Khách viết trên Google: "Bánh siêu ngon"' in dong and d["nhin"][0] in dong)
	tin = kenh_zalo.soan_tin("ban_tin", tieu_de, dong, link="https://vi-du.test/hom-nay-giam-doc")
	dung("vừa một tin Zalo, còn nguyên link, không gạch dài", len(tin) < kenh_zalo.TOI_DA_KY_TU and tin.endswith("/hom-nay-giam-doc") and not (set(tin) & {chr(0x2013), chr(0x2014)}))
	trong = dict(d, banh=[], sao=0, khach=0, giao=0, tin=0, viec=[], so_voi="")
	la("không có số thì chỉ còn doanh thu và nhìn lại", T.soan_nhom(trong)[1], ["Doanh thu %s triệu" % d["dt"]] + d["nhin"])
	goi, tinh = [], []
	def chay(kq):
		goi[:], tinh[:] = [], []
		moi = {"luc": "2099-02-13 08:00", "den": "2099-02-12", "d": d}
		with um.patch.object(D, "_doc", lambda: kq), um.patch.object(D, "nowdate", lambda: "2099-02-13"), um.patch.object(D, "khen", lambda a, b: ""), \
				um.patch.object(D, "tinh_va_luu", lambda: tinh.append(1) or moi), um.patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: goi.append((a, k))):
			D.gui_nhom()
		return len(goi), len(tinh)
	la("đủ số: gửi một tin", chay({"den": "2099-02-12", "d": d}), (1, 0))
	la("khoá theo tuần, đúng mã tin", (goi[0][1]["khoa"], goi[0][1]["ma_tin"]), ("diem-sang-tuan:2099-02-12", "bgd_diem_sang_tuan"))
	la("số còn của tuần trước: tính lại rồi mới gửi", chay({"den": "2099-02-05", "d": d}), (1, 1))
	la("tuần nghỉ: không gửi", chay({"den": "2099-02-12", "d": None}), (0, 0))
	nhom = [{"bat": 1, "chat_id": "c1", "tin_nhan": "b5_bgd"}, {"bat": 1, "chat_id": "c2", "tin_nhan": "b5_kt, c1_kt"}]
	la("chỉ nhóm nhận bản tin tuần của giám đốc", [n["chat_id"] for n in kenh_zalo.chon_nhom(nhom, "ban_tin", "ban_hang", "bgd_diem_sang_tuan")], ["c1"])


@ca("điểm sáng tuần: khối trên màn thật, bấm mở, bấm thu (hanh_vi/diem_sang_tuan_1264.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/diem_sang_tuan_1264.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	dung("ca hành vi đạt: " + (r.stdout + r.stderr)[-1200:], r.returncode == 0)
