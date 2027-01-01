"""v1053 (anh Việt chọn trên thẻ 25/12/2026: "Trọn cụm, Thu mua duyệt phần dư").

Bốn việc của cụm mua hàng: giao dư quá mức thì tách phần dư chờ duyệt (nhan_du.py), máy
chọn và tự nối phiếu nhập cho hoá đơn (chon_phieu_nhap.py), đọc ảnh phiếu giao điền sẵn
số (doc_phieu_giao.py), báo đúng món lệch (lech_phieu_giao.py).

Ca ở đây chốt phép thuần và chạy màn THẬT trong node. Ghi sổ, tồn kho, hai lần bấm nằm ở
khung/kiem_that/thu_nhan_du_1053.py trên ERPNext thật. Dữ liệu giả.
"""

import json
import os
import subprocess

from vagabond import chon_phieu_nhap as cp, doc_phieu_giao as pg, lech_phieu_giao as lg, nhan_du as nd
from vagabond.khung.kiem_thu.nen import ca, dung, la

NGAY = "2026-12-20"


def _p(ten, ngay, **con):
	return {"name": ten, "ngay": ngay, "con": con}


@ca("v1053 giao dư: trong mức thì vào phiếu hết, quá mức thì phiếu lấy đúng phần đặt, không lấy thêm phần cho phép")
def _chia():
	c = lambda *a: nd.chia(*a)[:2]  # noqa: E731
	la("đủ", c(100, 0, 100, 10), (100.0, 0.0))
	la("thiếu", c(100, 0, 40, 10), (40.0, 0.0))
	la("dư đúng 10%", c(100, 0, 110, 10), (110.0, 0.0))
	la("dư quá 10%", c(100, 0, 130, 10), (100.0, 30.0))
	la("đợt hai, còn 40, giao 90", c(100, 60, 90, 10), (40.0, 50.0))
	la("đợt hai dư trong 10% của số đặt", c(100, 60, 48, 10), (48.0, 0.0))
	la("đơn đã nhận đủ, giao thêm 20", c(100, 100, 20, 10), (0.0, 20.0))
	la("mức cho phép 0", c(100, 0, 101, 0), (100.0, 1.0))
	la("đã nhận dư 5, giao thêm 20: phần đặt không âm", c(100, 105, 20, 10), (0.0, 20.0))


@ca("v1053 chọn phiếu: ghép nhiều đợt giao đúng số từng món, phiếu cũ hơn 60 ngày vẫn được ghép")
def _ghep_dot():
	ds = [_p("A", "2026-10-09", X=300), _p("B", "2026-10-18", X=200, Y=50), _p("C", "2026-12-19", X=500, Z=9)]
	r = cp.chon_to_hop({"X": 500, "Y": 50}, ds, NGAY)
	la("ghép A và B", (sorted(r["phieu"]), r["kieu"], r["chac"]), (["A", "B"], "khop", 1))
	r = cp.chon_to_hop({"X": 600, "Y": 50}, ds[:2], NGAY)
	la("thiếu số thì gom hết phiếu liên quan, không nói khớp", (sorted(r["phieu"]), r["kieu"], r["chac"]), (["A", "B"], "thieu", 0))
	r = cp.chon_to_hop({"X": 450}, ds[2:], NGAY)
	la("phiếu còn dư", (r["phieu"], r["kieu"], r["chac"]), (["C"], "du", 0))
	la("không có gì để chọn", cp.chon_to_hop({}, ds, NGAY)["phieu"], [])
	la("không phiếu nào trùng món", cp.chon_to_hop({"K": 1}, ds, NGAY), {"phieu": [], "kieu": "", "chac": 0})


@ca("v1053 chọn phiếu: hai chuyến giống hệt nhau thì không chắc; cùng chuyến giao hơn hẳn thì chắc")
def _nham_chuyen():
	r = cp.chon_to_hop({"X": 10}, [_p("A", "2026-12-10", X=10), _p("B", "2026-12-08", X=10)], NGAY)
	la("hai phiếu xa cùng số", (r["phieu"], r["chac"]), (["A"], 0))
	r = cp.chon_to_hop({"X": 10}, [_p("A", "2026-12-20", X=10), _p("B", "2026-12-08", X=10)], NGAY)
	la("phiếu cùng ngày thắng", (r["phieu"], r["chac"]), (["A"], 1))
	r = cp.chon_to_hop({"X": 10}, [_p("A", "2026-12-20", X=10), _p("B", "2026-12-20", X=10)], NGAY)
	la("hai phiếu cùng ngày", r["chac"], 0)
	# Quá nhiều phiếu, chưa xét hết thì không được nói chắc.
	nhieu = [_p("P%02d" % i, "2026-12-01", X=1 if i else 10) for i in range(30)]
	# Codex #1029: bộ đúng gồm 7 đợt, vượt giới hạn số đợt thử, thì phiếu cũ cùng số không phải cách duy nhất.
	bay = [_p("CU", "2026-12-01", X=7)] + [_p("D%d" % i, NGAY, X=1) for i in range(7)]
	la("bảy đợt nhỏ và một phiếu cũ cùng số", cp.chon_to_hop({"X": 7}, bay, NGAY)["chac"], 0)
	# Codex #1033: thêm một phiếu lớn cùng ngày, có hai cách ghép nhưng vẫn chưa xét bộ bảy đợt.
	la("bảy đợt nhỏ cùng ngày với một phiếu lớn", cp.chon_to_hop({"X": 7}, bay + [_p("A", NGAY, X=7)], NGAY)["chac"], 0)
	la("nhiều hơn số phiếu máy xét được", cp.chon_to_hop({"X": 10}, [_p("A", NGAY, X=10)] + nhieu, NGAY)["chac"], 0)
	sau = [_p("D%d" % i, NGAY, X=1) for i in range(6)] + [_p("LON", NGAY, X=50)]
	la("đúng sáu đợt vẫn chắc", cp.chon_to_hop({"X": 6}, sau, NGAY)["chac"], 1)
	la("chưa xét hết", cp.chon_to_hop({"X": 10}, nhieu, NGAY)["chac"], 0)


@ca("v1053 tự nối: phiếu cùng chuyến nối ngay, phiếu xa chờ hoá đơn đủ ba ngày; lệch tiền một món thì để người xem")
def _tu_noi():
	k = {"phieu": ["A"], "kieu": "khop", "chac": 1}
	gan, xa = [_p("A", "2026-12-17", X=1)], [_p("A", "2026-12-16", X=1)]
	la("cách 3 ngày", cp.duoc_tu_noi(k, gan, NGAY, NGAY), True)
	la("cách 4 ngày, hoá đơn mới", cp.duoc_tu_noi(k, xa, NGAY, "2026-12-22"), False)
	la("cách 4 ngày, hoá đơn 3 ngày tuổi", cp.duoc_tu_noi(k, xa, NGAY, "2026-12-23"), True)
	# v1337: đã có hoá đơn tháng 7 bị nối vào phiếu nhập tháng 12 vì cùng món, lượng, giá.
	la("cách 30 ngày", cp.duoc_tu_noi(k, [_p("A", "2026-11-20", X=1)], NGAY, "2026-12-30"), True)
	la("cách 31 ngày, phiếu trước", cp.duoc_tu_noi(k, [_p("A", "2026-11-19", X=1)], NGAY, "2026-12-30"), False)
	la("cách 31 ngày, phiếu sau", cp.duoc_tu_noi(k, [_p("A", "2027-01-20", X=1)], NGAY, "2027-02-01"), False)
	la("ghép hai phiếu mà một phiếu quá xa", cp.duoc_tu_noi(dict(k, phieu=["A", "B"]), gan + [_p("B", "2026-10-01", X=1)], NGAY, "2026-12-30"), False)
	la("không chắc", cp.duoc_tu_noi(dict(k, chac=0), gan, NGAY, NGAY), False)
	la("còn dư", cp.duoc_tu_noi(dict(k, kieu="du"), gan, NGAY, NGAY), False)
	la("tiền bù trừ giữa hai món vẫn là lệch", cp.khop_tien({"X": 100000, "Y": 50000}, {"X": 50000, "Y": 100000}, 1000), False)
	la("lệch làm tròn", cp.khop_tien({"X": 100000}, {"X": 100900}, 1000), True)
	la("món chỉ có một bên", cp.khop_tien({"X": 100000}, {"X": 100000, "Y": 5000}, 1000), False)


MON = [{"khoa": "r1", "ma": "BOT", "ten": "Bột giả", "hang": "", "dvt": "Kg", "con": 10, "can": 0},
	{"khoa": "r2", "ma": "HOP", "ten": "Hộp giả", "hang": "", "dvt": "Cái", "con": 100, "can": 0},
	{"khoa": "r3", "ma": "HOP", "ten": "Hộp giả", "hang": "", "dvt": "Cái", "con": 50, "can": 0},
	{"khoa": "r4", "ma": "DAU", "ten": "Dâu giả", "hang": "", "dvt": "Kg", "con": 3, "can": 1}]


@ca("v1053 đọc phiếu giao: cùng đơn vị mới điền, khác đơn vị chỉ để xem, hàng cân không điền, món lạ kể riêng")
def _doc():
	r = pg.ghep(MON, {"dong": [{"stt": 1, "sl": 12, "dvt": "kg"}, {"stt": 2, "sl": "180", "dvt": "cái"},
		{"stt": 4, "sl": 3.2, "dvt": "ký"}, {"stt": None, "ten": "Khay giả", "sl": 5, "dvt": "cái"}, {"stt": 99, "ten": "", "sl": 1}, "rác"]})
	la("bột", r["dong"]["r1"], {"sl": 12.0, "dvt": "Kg", "dien": 1})
	la("một món hai dòng: đầy dòng đầu, dư ở dòng cuối", (r["dong"]["r2"]["sl"], r["dong"]["r3"]["sl"]), (100.0, 80.0))
	la("món lạ", r["la"], [{"ten": "Khay giả", "sl": 5.0, "dvt": "cái"}])
	la("khác đơn vị", pg.ghep(MON, {"dong": [{"stt": 1, "sl": 2, "dvt": "thùng"}]})["dong"], {"r1": {"sl": 2.0, "dvt": "thùng", "dien": 0}})
	la("không ghi đơn vị thì không điền", pg.ghep(MON, {"dong": [{"stt": 1, "sl": 2, "dvt": ""}]})["dong"]["r1"]["dien"], 0)
	la("số không rõ thì bỏ cả món", pg.ghep(MON, {"dong": [{"stt": 1, "sl": None, "dvt": "kg"}, {"stt": 1, "sl": 5, "dvt": "kg"}]})["dong"], {})
	la("số 0 là số đọc được", pg.ghep(MON, {"dong": [{"stt": 1, "sl": 0, "dvt": "kg"}]})["dong"]["r1"]["sl"], 0.0)
	# Codex #1029: một mã hai hãng là hai dòng khác nhau, máy đọc đúng dòng nào thì giữ dòng đó.
	hai = [{"khoa": k, "ma": "BO", "ten": "Bơ giả", "hang": h, "dvt": "Kg", "con": 10, "can": 0} for k, h in (("a", "Hãng A"), ("b", "Hãng B"))]
	la("hai hãng không đổ lẫn", pg.ghep(hai, {"dong": [{"stt": 2, "sl": 10, "dvt": "kg"}]})["dong"], {"b": {"sl": 10.0, "dvt": "Kg", "dien": 1}})
	la("một mã hai đơn vị không đổ lẫn", list(pg.ghep([dict(hai[0], hang=""), dict(hai[1], hang="", dvt="Thùng")],
		{"dong": [{"stt": 1, "sl": 10, "dvt": "kg"}]})["dong"]), ["a"])
	la("câu trả lời hỏng", pg.ghep(MON, None), {"dong": {}, "la": []})
	la("hàng cân", pg.ghep(MON, {"dong": [{"stt": 4, "sl": 3.2, "dvt": "kg"}]})["dong"]["r4"]["dien"], 0)
	la("số có dấu ngăn nghìn mơ hồ", [pg._so(x) for x in ("1.500 kg", "-3", True, float("nan"), "12,5")], [None, None, None, None, 12.5])
	la("đơn vị", [pg.cung_dvt(*x) for x in (("Ký", "Kg"), ("PCS", "Cái"), ("Gram", "Kg"), ("", ""), ("Hộp", "Thùng"))],
		[True, True, False, False, False])
	la("đơn vị tiếng Anh trên phiếu giao", [pg.cung_dvt(*x) for x in (("BAG", "Túi"), ("Bags", "Bao"), ("TIN", "Lon"), ("Roll", "Cuộn"), ("Tray", "Khay"), ("Pail", "Xô"))], [True] * 6)
	la("túi với bao, thùng, gói vẫn là đơn vị khác", [pg.cung_dvt(*x) for x in (("Túi", "Bao"), ("BAG", "Thùng"), ("BAG", "Gói"), ("Lon", "Thùng"))], [False] * 4)
	tui = [{"khoa": "t", "ma": "SOC", "ten": "Socola giả", "hang": "", "dvt": "Túi", "con": 3, "can": 0}]
	la("phiếu giao ghi BAG thì điền sẵn", pg.ghep(tui, {"dong": [{"stt": 1, "sl": 3, "dvt": "BAG"}]})["dong"], {"t": {"sl": 3.0, "dvt": "Túi", "dien": 1}})
	la("món màn gửi hỏng", (pg.doc_mon("{"), pg.doc_mon([1, {"ten": "x"}])), ([], []))


@ca("v1053 báo lệch: chỉ món lệch, đủ ba số; chưa đọc đủ phiếu giao thì không nói số phiếu giao")
def _lech():
	d = lambda **k: dict({"item_code": "X", "hs": 1, "nhan": 100, "con_ngoai": 100, lg.O_SL_GIAO: 120}, **k)  # noqa: E731
	la("cộng hai đợt", lg.gom_giao([d(), d()]), {"X": 240.0})
	la("một đợt chưa đọc", lg.gom_giao([d(), d(**{lg.O_SL_GIAO: 0})]), {})
	la("hoá đơn khác đã lấy một phần", lg.gom_giao([d(con_ngoai=40)]), {})
	la("phiếu phần giao dư không tính hai lần", lg.gom_giao([d(), d(la_du=1, **{lg.O_SL_GIAO: 0})]), {"X": 120.0})
	ds = lg.mon_lech({"X": 120, "Y": 5}, {"X": 100, "Y": 5}, {"X": 120}, {"X": {"ten": "Hộp giả", "dvt": "Cái"}})
	la("một món", [x["ma"] for x in ds], ["X"])
	la("câu ba số", lg.cau_mon(ds[0]), "Hộp giả: hoá đơn 120, kho nhận 100, phiếu giao 120 Cái")
	cau = lg.cau_hoa_don({"ten_ncc": "NCC giả", "hd": "HDM-GIA", "mon": ds * 6, "cho_duyet": 1})
	dung("quá nhiều món thì gọn", "+2 món khác" in cau and "chờ Thu mua duyệt" in cau)


@ca("v1053 ảnh nhận hàng: site có ô ảnh thì phần dư mang theo ảnh phiếu gốc, site chưa có ô thì không hỏi ô lạ")
def _anh_goc():
	import types
	from unittest import mock

	nen_bang = {"custom_hinh_nhan_hang_1": "/files/gia.jpg", "docstatus": 1}
	for co, mong in ((set(), {"docstatus": 1}), ({"custom_hinh_nhan_hang_1"}, dict(nen_bang))):
		def doc(dt, ten, o, as_dict=False, co=co):
			la_o = [x for x in o if x.startswith("custom_") and x not in co]
			if la_o:
				raise Exception("Unknown column %s" % la_o)
			return {x: nen_bang.get(x) for x in o}
		db = types.SimpleNamespace(has_column=lambda dt, o, co=co: o in co, get_value=doc)
		with mock.patch.object(nd.frappe, "db", db):
			la("đọc phiếu gốc", nd._o_phieu("PNK-GIA", ("docstatus",)), mong)


@ca("v1053 chạy màn thật: Nhập kho gõ dư không bị chặn, đọc phiếu giao không đè món đã đếm, Thu mua duyệt hoặc trả, Đối chiếu tích sẵn bộ phiếu")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhan_du_1053.js")],
		capture_output=True, text=True, timeout=110)
	la("node chạy được", (r.returncode, r.stderr[:500]), (0, ""))
	k = json.loads(r.stdout)
	la("gõ 15 trên 10 thì giữ 15", k["nhap"]["got"], 15)
	dung("câu báo dư ngay dưới món", "phần dư nhiều" in k["nhap"]["chu"] or "Giao dư" in k["nhap"]["chu"])
	la("gửi máy chủ đúng số đếm và số phiếu giao", k["nhap"]["gui"], [["PNK-GIA-A-R1", 15, 0], ["PNK-GIA-A-R2", 6, 6]])
	dung("sau khi ghi có câu để riêng phần dư", "Để riêng phần dư" in k["nhap"]["bao"])
	la("đọc phiếu giao: món đã đếm giữ nguyên, món chưa đếm được điền, không đánh dấu đã đếm",
		k["nhap"]["doc"], [[15, 1], [6, 0]])
	la("gửi kèm tên hàng theo hãng của phiếu nhập", k["nhap"]["hang_gui"], ["Hãng giả BOT", "Hãng giả DUONG"])
	la("gửi AI chỉ dòng đang nhận", k["nhap"]["mon_gui"], ["PNK-GIA-A-R1", "PNK-GIA-A-R2"])
	la("dòng không có đơn mua vẫn dừng ở số trên phiếu", k["khong_don"], 10)
	la("bốn mức câu dư", k["cau"], ["", "trong mức", "quá mức", "Dư ít"])
	la("duyệt", k["duyet"]["goi"], {"don": "DMH-GIA-DU", "ly_do_vuot": ""})
	la("trả kèm lý do", k["duyet"]["tra"], {"don": "DMH-GIA-DU", "ly_do": "Nhà cung cấp giao nhầm"})
	la("v1058: phần giao dư không có nút Xác nhận đơn mua, vì nút đó bỏ qua bước nhập kho", k["duyet"]["xac_nhan_rieng"], False)
	la("không phải Thu mua thì không thấy nút", k["duyet"]["nguoi_khac"], [False, True])
	la("đối chiếu tích sẵn bộ máy ghép", k["dcm"]["chon"], ["PNK-1", "PNK-9"])
	dung("nói rõ ghép mấy đợt", "ghép 2 đợt giao" in k["dcm"]["chu"])
	dung("phiếu máy chọn ở xa vẫn hiện, phiếu khác gấp lại", "PNK-9<" in k["dcm"]["chu"] and "Xem thêm 1 phiếu" in k["dcm"]["chu"])
	la("chỉ nhắc phần giao dư khi phiếu chưa khớp đủ", k["dcm"]["du"], [False, True])
	la("máy không ghép được thì vẫn so với phiếu gần nhất", k["dcm"]["khong_ghep"], ["PNK-1"])
