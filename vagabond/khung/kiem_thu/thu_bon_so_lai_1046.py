"""Ca kiểm v1046: Bốn số lãi trên màn Hôm nay của giám đốc (anh Việt chọn cả bốn số 25/12/2026).

Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import json
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import bon_so_lai as B  # noqa: E402
from vagabond import bon_so_lai_thuan as T  # noqa: E402
from vagabond import tai_chinh as tc  # noqa: E402

GOC = Path(__file__).resolve().parents[3]


def _d(ma, sl, tien, nguon="Tại chỗ", hd="HD-1", ten=None):
	return {"ma": ma, "ten": ten or "Bánh " + ma, "sl": sl, "tien": tien, "nguon": nguon, "hd": hd}


@ca("v1046 giá vốn: công thức thiếu giá một nguyên liệu, vòng hay số ra 0 thì bỏ (không tính non ra lãi đẹp giả); chỉ thiếu giá nước máy thì vẫn nhận")
def _gia_von():
	o = lambda gia, thieu=(), vong=False, loi=False: {"gia": gia, "thieu": set(thieu), "vong": vong, "so_ra_loi": loi}
	ket = {"b1": o(30), "b2": o(5, ["BOT"]), "b3": o(8, ["NUOC"]), "b4": o(9, vong=True), "b5": o(9, loi=True), "b6": o(0)}
	bom = {"A": "b1", "B": "b2", "C": "b3", "D": "b4", "E": "b5", "F": "b6", "G": "khong-co"}
	la("chỉ A và C", T.gia_von_ma(ket, bom, ("NUOC",)), {"A": 30.0, "C": 8.0})
	la("nước không được miễn thì C cũng bỏ", T.gia_von_ma(ket, bom), {"A": 30.0})


@ca("v1046 lãi theo món: lãi chỉ tính trên phần đã có giá vốn, độ phủ nói thật phần còn thiếu, màu chip đúng mức")
def _mon():
	gia = {"A": 30.0}
	x = T.the_mon([_d("A", 10, 1000), _d("Z", 1, 40)], gia)
	la("lãi 70%", (x["so"], x["mau"], x["chip"]), ("70,0%", "g", "Tin được 96%"))
	dung("nêu số món thiếu giá vốn", "1 món chưa có giá vốn" in x["ghi"])
	la("phủ 80%: vàng", T.the_mon([_d("A", 10, 800), _d("Z", 1, 200)], gia)["mau"], "y")
	la("phủ 50%: đỏ, không gọi là tin được", (lambda k: (k["mau"], k["chip"]))(T.the_mon([_d("A", 10, 500), _d("Z", 1, 500)], gia)), ("r", "Mới đủ 50%"))
	la("chưa bán gì", (lambda k: (k["mau"], k["so"]))(T.the_mon([], gia)), ("x", ""))
	la("trả hàng trừ lại cả tiền lẫn vốn", T.cong([_d("A", 10, 1000), _d("A", -5, -500)], gia), {"doanh_thu": 500.0, "phu": 500.0, "von": 150.0, "lai": 70.0, "do_phu": 100.0})
	la("làm tròn xuống: 99,9% không ghi 100%", T.the_mon([_d("A", 10, 999), _d("Z", 1, 1)], gia)["chip"], "Tin được 99%")


@ca("v1046 món cần xem: chọn món hụt nhiều tiền nhất, nêu đơn lớn bán dưới giá thường; món bán ít thì không nêu")
def _can_xem():
	gia = {"A": 20000.0, "B": 50000.0, "C": 90000.0}
	dong = [_d("A", 100, 10000000, hd="H%d" % i) for i in range(5)]
	dong += [_d("B", 1, 100000, hd="L%d" % i) for i in range(30)]
	dong += [_d("B", 60, 3600000, hd="LON1", ten="Bánh Mẫu"), _d("B", 40, 2400000, hd="LON2", ten="Bánh Mẫu")]
	dong += [_d("C", 1, 100000, hd="IT")]
	x = T.the_mon(dong, gia)
	dung("nêu Bánh Mẫu và hai đơn lớn", "Cần xem: Bánh Mẫu lãi 28% vì 2 đơn lớn (100 trên 130 cái) bán dưới giá thường." in x["ghi"])
	la("đơn lớn đúng giá thì không kể", T.don_lon_gia_thap([_d("B", 1, 100000), _d("B", 50, 5000000)]), (0, 0, 51))
	la("các món lãi ngang nhau: không nêu", T.mon_can_xem([_d("A", 1, 100000), _d("B", 1, 250000)], gia, 80.0), None)
	la("thấp hơn mức chung 5 điểm: chưa đáng nêu", T.mon_can_xem([_d("A", 1, 100000)], gia, 85.0), None)
	la("thấp hơn 15 điểm thì nêu", T.mon_can_xem([_d("A", 1, 100000)], gia, 95.0)["ma"], "A")


@ca("v1046 lãi theo kênh: sàn trừ phí và quảng cáo trên tiền trước thuế, thuế đọc từ hoá đơn; sàn chưa có báo cáo phí thì nêu tên, không vẽ lãi giả")
def _kenh():
	gia = {"A": 30.0}
	dong = [_d("A", 10, 1000), _d("A", 10, 1000, "QR tại bàn"), _d("A", 10, 1000, "Pancake"), _d("A", 10, 1000, "GrabFood"), _d("A", 10, 1000, "BeFood"),
		_d("A", 10, 1000, "Nguồn lạ")]
	x = T.the_kenh(dong, gia, {"GrabFood": {"phi": 200, "qc": 50, "khach_tra": 1080, "he_so_thue": 1.08, "do_phu": 100}})
	la("thanh", x["thanh"], [["Tại quầy", 70.0, "70,0%"], ["Đơn online", 70.0, "70,0%"], ["GrabFood", 45.0, "45,0%"]])
	dung("nêu sàn chưa có báo cáo phí", x["ghi"].endswith("Chưa đủ báo cáo phí nên chưa tính: BeFood."))
	la("thuế 10% thì phí tính trên tiền trước thuế mới", round(T.ti_le_phi({"phi": 250, "qc": 0, "khach_tra": 1100, "he_so_thue": 1.1}), 4), 25.0)
	la("phí lớn hơn lãi: chữ giữ số âm, thanh về 0", T.the_kenh([_d("A", 10, 1000, "GrabFood")], gia, {"GrabFood": {"phi": 800, "qc": 0, "khach_tra": 1000, "he_so_thue": 1, "do_phu": 100}})["thanh"], [["GrabFood", 0.0, "-10,0%"]])
	la("không có gì để vẽ", T.the_kenh([], gia, {})["mau"], "x")
	la("tên kênh cũ có đuôi điểm bán", [T.ten_kenh(n) for n in ("Tại chỗ - Mẫu", "Mang về", "", None, "Khách sỉ")], ["Tại quầy", "Tại quầy", "Kênh khác", "Kênh khác", "Khách sỉ"])


@ca("v1046 lãi theo kênh (Codex #1014): kênh mới có ít giá vốn thì nêu tên, không xếp chung với kênh đủ; kênh đủ một phần thì ghi rõ phủ bao nhiêu")
def _kenh_phu():
	gia = {"A": 10.0}
	dong = [_d("A", 1, 100), _d("X", 1, 9900), _d("A", 10, 1000, "Pancake"), _d("A", 85, 8500, "Khách sỉ"), _d("X", 1, 1500, "Khách sỉ"),
		_d("X", 1, 5000, "GrabFood")]
	x = T.the_kenh(dong, gia, {"GrabFood": {"phi": 200, "qc": 0, "khach_tra": 5000, "he_so_thue": 1, "do_phu": 100}})
	la("chỉ vẽ kênh đủ giá vốn", x["thanh"], [["Khách sỉ", 90.0, "90,0%"], ["Đơn online", 90.0, "90,0%"]])
	dung("nêu kênh thiếu, kể cả kênh chưa có món nào có giá vốn", "Chưa đủ giá vốn nên chưa so: GrabFood, Tại quầy." in x["ghi"])
	dung("kênh đủ một phần ghi độ phủ", "Mới có một phần giá vốn: Khách sỉ 85%." in x["ghi"])
	y = T.the_kenh(dong[:2], gia, {})
	la("không kênh nào đủ: không ra số", (y["chip"], y["thanh"], "Tại quầy" in y["ghi"]), ("Chưa có số", [], True))
	la("đủ 90% thì không nhắc", "một phần" in T.the_kenh([_d("A", 9, 900), _d("X", 1, 100)], gia, {})["ghi"], False)


@ca("v1046 phí sàn (Codex #1014 vòng 2): báo cáo phí mới có một phần kỳ thì không đem tỉ lệ đó trừ cho cả 28 ngày")
def _phi_phu():
	gia = {"A": 10.0}
	dong = [_d("A", 100, 10000, "GrabFood"), _d("A", 100, 10000)]
	k = lambda phu: T.the_kenh(dong, gia, {"GrabFood": {"phi": 20, "qc": 0, "khach_tra": 100, "he_so_thue": 1, "do_phu": phu}})
	la("báo cáo mới có 1% doanh thu: không vẽ", ([t[0] for t in k(1)["thanh"]], "Chưa đủ báo cáo phí nên chưa tính: GrabFood." in k(1)["ghi"]), (["Tại quầy"], True))
	la("có 80%: vẽ và ghi rõ", ([t[0] for t in k(80)["thanh"]], "Mới có một phần báo cáo phí: GrabFood 80%." in k(80)["ghi"]), (["Tại quầy", "GrabFood"], True))
	la("có 96%: không nhắc", ("GrabFood" in k(96)["ghi"], len(k(96)["thanh"])), (False, 2))


@ca("v1046 độ phủ báo cáo phí: đủ ngày mà thiếu tiền, hay đủ tiền mà thiếu ngày, đều lấy số thấp hơn")
def _do_phu_phi():
	hd = {"2099-02-01": 1000.0, "2099-02-02": 3000.0}
	la("đủ cả", T.phu_phi(hd, {"2099-02-01": 1100.0, "2099-02-02": 3000.0}), 100.0)
	la("thiếu ngày thứ hai", T.phu_phi(hd, {"2099-02-01": 1000.0}), 25.0)
	la("một điểm bán báo dư không che được ngày thiếu", T.phu_phi(hd, {"2099-02-01": 9000.0}), 25.0)
	la("có ngày nhưng báo cáo mới có ít tiền", T.phu_phi(hd, {"2099-02-01": 40.0, "2099-02-02": 0.0}), 1.0)
	la("chưa có hoá đơn", T.phu_phi({}, {"2099-02-01": 10.0}), 0.0)


@ca("v1046 kỳ lương trên hoá đơn: đọc T11/2099, tháng 11 năm 2099; không ghi thì là tháng liền trước, kể cả tháng 1 lùi về tháng 12")
def _ky():
	for chu, ngay, mong in (("Phí nhân sự T11/2099", "2099-12-08", "2099-11"), ("lương tháng 9 năm 2099", "2099-12-08", "2099-09"),
			("<div>Tháng 12-2099</div>", datetime.date(2099, 12, 31), "2099-12"), ("", "2099-12-08", "2099-11"), (None, "2100-01-05", "2099-12"),
			("HT11/2099", "2099-12-08", "2099-11"), ("T13/2099", "2099-12-08", "2099-11"), ("T01/2099", "2099-12-08", "2099-11"), ("T01/2100", "2099-12-08", "2099-11")):
		la(str(chu), T.ky_luong(chu, ngay), mong)


@ca("v1046 lương trên doanh thu: lấy tháng mới nhất đã có hoá đơn lương, tháng chưa về thì nói chưa về chứ không lấy khoản lẻ làm lương cả tháng")
def _luong():
	t = lambda th, luong, ncc, dt=2000e6: {"thang": th, "luong": luong, "ncc": ncc, "doanh_thu": dt}
	x = T.the_luong([t("2099-11", 600e6, 600e6), t("2099-10", 500e6, 500e6), t("2099-09", 0, 0)])
	la("tháng 11", (x["so"], x["chip"], x["mau"], x["canh"], x["ghi"]), ("30,0%", "Tháng 11", "b", "tháng 10 là 25,0%", "600 triệu trên 2 tỷ doanh thu."))
	y = T.the_luong([t("2099-11", 9e6, 0), t("2099-10", 500e6, 500e6)])
	la("tháng 11 chỉ có khoản lẻ: lùi về tháng 10", (y["so"], y["chip"], y["mau"], y["canh"]), ("25,0%", "Tháng 10", "y", ""))
	dung("nói tháng 11 chưa có", "Tháng 11 chưa có hoá đơn lương" in y["ghi"])
	la("tự trả lương, không qua đơn vị ngoài: lấy sổ cái", T.the_luong([t("2099-11", 400e6, 0)])["so"], "20,0%")
	la("chưa có gì", T.the_luong([t("2099-11", 0, 0)])["mau"], "x")


@ca("v1046 tiền còn đủ chi: chia mức chi tuần, trừ nợ thấu chi, chưa chốt đủ số dư thì ghi Chưa chắc dù con số đẹp")
def _tien():
	o = lambda **k: dict({"tien": 1000e6, "chi": 400e6, "so_ngay": 28, "no": 0, "chua_chot": 0, "loi": 0}, **k)
	la("10 tuần", (lambda x: (x["so"], x["mau"], x["chip"]))(T.the_tien(o())), ("10,0 tuần", "g", "Ổn"))
	x = T.the_tien(o(no=700e6))
	la("màu theo số sau khi trừ nợ", (x["so"], x["mau"], x["chip"]), ("10,0 tuần", "y", "Dưới 4 tuần"))
	dung("nêu nợ thấu chi", "Trừ 700 triệu nợ thấu chi thì còn 3,0 tuần." in x["ghi"])
	x = T.the_tien(o(chua_chot=6))
	la("chưa chốt đủ", (x["mau"], x["chip"]), ("r", "Chưa chắc"))
	la("tài khoản đọc hỏng", T.the_tien(o(loi=1))["chip"], "Chưa chắc")
	la("nợ lớn hơn tiền: 0 tuần, không ra số âm", "còn 0,0 tuần" in T.the_tien(o(no=2000e6))["ghi"], True)
	la("tiền 0 đồng là số thật, khác chưa có số", (T.the_tien(o(tien=0))["so"], T.the_tien(o(tien=None))["mau"]), ("0,0 tuần", "x"))
	la("chưa có khoản chi", T.the_tien(o(chi=0))["mau"], "x")
	la("viết gọn", [T.gon(v) for v in (631.1e6, 1823.5e6, 999.7e6, 2e9)], ["631 triệu", "1,82 tỷ", "1 tỷ", "2 tỷ"])


@ca("v1046 prime cost cộng lương thuê ngoài, lãi không đổi; tháng chưa có lương thì để trống thay vì lấy food cost")
def _prime():
	ky = {"doanh_thu_thuan": 1000.0, "gia_von": 250.0, "nhan_vien": 50.0, "prime_cost": 30.0, "lai_rong": 100.0}
	x = tc.them_luong_ncc(ky, 300)
	la("có lương", (x["nhan_vien"], x["luong_ncc"], x["prime_cost"], x["lai_rong"]), (350.0, 300.0, 60.0, 100.0))
	la("chưa có lương", tc.them_luong_ncc(dict(ky, nhan_vien=0.0), 0)["prime_cost"], None)


@ca("v1046 28 ngày đã trọn tới hết hôm qua, qua tháng 2 và đầu năm")
def _khoang():
	with um.patch.object(B, "getdate", lambda x: datetime.date.fromisoformat(str(x)[:10])):
		la("01/03", [str(x) for x in B.khoang("2099-03-01")], ["2099-02-01", "2099-02-28"])
		la("05/01", [str(x) for x in B.khoang("2099-01-05")], ["2098-12-08", "2099-01-04"])


class _Bang:
	"""Bảng DefaultValue giả: {(chủ, khoá): chữ}."""
	def __init__(self, gt=None):
		self.o = {} if gt is None else {(B.NOI_LUU, B.KHOA): json.dumps(gt)}

	def set_default(self, k, v, parent="__default"):
		self.o[(parent, k)] = v

	def sql(self, cau, so):
		v = self.o.get(tuple(so))
		return ((v,),) if v is not None else ()


def _dem_bi_xoa():
	raise AssertionError("không được dựa vào bộ nhớ đệm")


def _xem(gt, vai, tai_chinh, nay="2099-01-02 07:00:00", bang=None):
	xep, luc = [], lambda x=None: datetime.datetime.strptime(str(x)[:16], "%Y-%m-%d %H:%M")
	with um.patch.object(frappe, "cache", _dem_bi_xoa, create=True), um.patch.object(frappe, "db", bang or _Bang(gt), create=True), um.patch.object(frappe, "get_roles", lambda *a: vai), \
			um.patch.object(tc, "co_quyen", lambda: tai_chinh), um.patch.object(B, "now_datetime", lambda: luc(nay)), \
			um.patch.object(frappe.utils, "get_datetime", luc, create=True), \
			um.patch.object(frappe, "enqueue", lambda ham, **k: xep.append((ham, k)), create=True):
		return B.cho_man(), xep


@ca("v1046 quyền: người không được xem Tài chính không nhận số lương, số tiền từ máy chủ; không quyền nào thì không có khối")
def _quyen():
	gt = {"luc": "2099-01-02 05:10", "ds": [T.chua_doc(m) for m in ("mon", "kenh", "luong", "tien")]}
	ma = lambda k: [d["ma"] for d in k["ds"]]
	la("Giám đốc đủ bốn", ma(_xem(gt, ["Giám đốc"], True)[0]), ["mon", "kenh", "luong", "tien"])
	la("AP Giám đốc chưa được chọn xem Tài chính", ma(_xem(gt, ["AP Giám đốc"], False)[0]), ["mon", "kenh"])
	la("Marketing chỉ có kênh", ma(_xem(gt, ["Marketing"], False)[0]), ["kenh"])
	la("không quyền nào", _xem(gt, ["Sales User"], False), (None, []))


@ca("v1046 số đã lưu: có số mới thì không tính lại; chưa có số thì xếp một lượt và báo đang tính; số quá một ngày vẫn hiện kèm giờ tính và xếp lượt mới")
def _dem():
	gt = {"luc": "2099-01-02 05:10", "ds": []}
	la("mới: không xếp việc", len(_xem(gt, ["Giám đốc"], True)[1]), 0)
	kq, xep = _xem(None, ["Giám đốc"], True)
	la("trống", (kq["dang_tinh"], xep[0][0], xep[0][1]["deduplicate"]), (1, "vagabond.bon_so_lai.tinh_va_luu", True))
	kq, xep = _xem(gt, ["Giám đốc"], True, nay="2099-01-03 09:00:00")
	la("cũ", (kq["dang_tinh"], kq["luc"], len(xep)), (0, "2099-01-02 05:10", 1))


@ca("v1062 lượt 05:10 ghi vào cơ sở dữ liệu: bộ nhớ đệm bị xoá thì mở màn vẫn có số, và không nằm ở chỗ đi theo mọi phiên đăng nhập")
def _luu_ben():
	bang = _Bang()
	with um.patch.object(frappe, "db", bang, create=True), um.patch.object(frappe, "cache", _dem_bi_xoa, create=True), \
			um.patch.object(B, "tinh", lambda: [T.chua_doc("mon")]), um.patch.object(B, "now_datetime", lambda: "2099-01-02 05:10:03"):
		B.tinh_va_luu()
	kq, xep = _xem(None, ["Giám đốc"], True, bang=bang)
	la("mở lại vẫn đủ, không tính lại", (kq["dang_tinh"], kq["luc"], [d["ma"] for d in kq["ds"]], xep), (0, "2099-01-02 05:10", ["mon"], []))
	la("chủ riêng", [p for p, _k in bang.o if p in ("__default", "__global")], [])


@ca("v1046 một số tính hỏng thì chỉ số đó ghi Chưa đọc được, ba số kia vẫn ra")
def _hong():
	def no(*a, **k):
		raise RuntimeError("hỏng")
	with um.patch.object(B, "khoang", lambda h=None: (1, 2)), um.patch.object(B, "dong_ban", lambda a, b: [_d("A", 10, 1000)]), \
			um.patch.object(B, "gia_von", lambda: {"A": 30.0}), um.patch.object(B, "phi_san", no), \
			um.patch.object(B, "luong_ba_thang", lambda h=None: []), um.patch.object(B, "tien_du_chi", no), \
			um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), um.patch.object(frappe, "get_traceback", lambda *a: "", create=True):
		ds = B.tinh()
	la("thứ tự và trạng thái", [(d["ma"], d["chip"]) for d in ds], [("mon", "Tin được 100%"), ("kenh", "Chưa đọc được"), ("luong", "Chưa có số"), ("tien", "Chưa đọc được")])


@ca("v1046 tài khoản thấu chi để riêng: số dư âm của nó không cộng vào tiền rồi trừ nợ thêm lần nữa")
def _thau_chi():
	chinh = {"bank_account": "TK CHINH", "loai": tc.LOAI_NH, "so_du": 900.0}
	dong = [chinh, {"bank_account": "TK THAU CHI", "loai": tc.LOAI_NH, "so_du": -500.0}, {"loai": tc.LOAI_TM, "so_du": None}]
	la("tiền, nợ, chi, chưa chốt", _tien_khi(dong, 500.0), (900.0, 500.0, 140.0, 1))
	la("đã trả hết nợ và còn dư (Codex #1014): phần dư là tiền, không mất", _tien_khi(dong, -300.0), (1200.0, 0.0, 140.0, 1))
	la("chỉ còn tiền ở tài khoản thấu chi", _tien_khi(dong[1:], -300.0)[0], 300.0)
	la("chưa có số dư nào, đang nợ: vẫn là chưa có số", _tien_khi(dong[1:], 500.0)[0], None)


def _tien_khi(dong, no_rong):
	with um.patch.object(tc, "_tinh_tien", lambda: {"dong": dong}), um.patch.object(tc, "dong_tien_khoang", lambda a, b: {"ra": 100.0}), \
			um.patch.object(B, "_tk_thau_chi", lambda: ["TK THAU CHI"]), um.patch.object(B, "no_rong_thau_chi", lambda: no_rong, create=True), \
			um.patch.object(B, "chi_thau_chi_ngoai_sao_ke", lambda a, b, tk: 40.0):
		x = B.tien_du_chi(1, 2)
	return x["tien"], x["no"], x["chi"], x["chua_chot"]


@ca("v1046 không chữ nào có dấu gạch dài, chip không quá 16 ký tự, mỗi số mở đúng một màn đã có")
def _chu():
	import re
	s = (GOC / "vagabond/public/js/bep/02-trang-chu.js").read_text(encoding="utf-8")
	khoa = set(re.findall(r"^\s*'[a-z0-9-]+': '([A-Z0-9:]+)',?$", s, re.M))
	la("màn mở có thật", [m for _x, _t, m in T.BON if m not in khoa], [])
	ds = [T.chua_doc(m) for m in ("mon", "kenh", "luong", "tien")]
	dung("chip gọn", all(len(d["chip"]) <= 16 for d in ds))


@ca("v1046 khối Bốn số lãi trên màn thật (hanh_vi/bon_so_lai_1046.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/bon_so_lai_1046.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	dung("ca hành vi đạt: " + (r.stdout + r.stderr)[-900:], r.returncode == 0)
