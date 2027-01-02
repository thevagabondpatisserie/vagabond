"""v1143: máy tự chọn đơn vị mua cho phiếu xin, nhắc khi số xin quá nhỏ (anh Việt 28/12/2026).

Dữ liệu trong ca là giả. Bench tạo phiếu và đơn thật ở kiem_that/thu_don_vi_mua_1143.py.
"""
import os
import subprocess

from vagabond import don_vi_mua as dv
from vagabond.khung.kiem_thu.nen import ca, dung, la

CHAI = {"dvt": "Chai", "he_so": 900.0}


@ca("v1143 đơn vị gợi ý: đã khai, hàng cân, mua nhiều lần nhất, quy cách duy nhất, rồi mới tới đơn vị kho")
def _chon():
	qd = {"ML": 1, "Chai": 900, "Thùng": 10800}
	la("đã khai thì lấy", dv.chon_don_vi("ML", "Thùng", 0, qd, [("Chai", 9, "2026-12-01")]), {"dvt": "Thùng", "he_so": 10800.0})
	la("khai mà thiếu quy đổi thì bỏ qua", dv.chon_don_vi("ML", "Xô", 0, qd, [("Chai", 2, "2026-12-01")]), CHAI)
	la("lần cuối ghi nhầm ML không thắng đơn vị hay mua", dv.chon_don_vi("ML", None, 0, qd, [("ML", 1, "2026-12-28"), ("Chai", 5, "2026-11-01")]), CHAI)
	la("bằng số lần thì lấy lần gần hơn", dv.chon_don_vi("ML", None, 0, qd, [("Thùng", 1, "2026-10-01"), ("Chai", 1, "2026-11-01")]), CHAI)
	la("hàng cân", dv.chon_don_vi("Gram", None, 1, {"Kg": 1000, "Thùng": 5000}, [("Thùng", 5, "2026-11-01")]), {"dvt": "Kg", "he_so": 1000.0})
	la("chưa mua lần nào, một quy cách", dv.chon_don_vi("ML", None, 0, {"ML": 1, "Lít": 1000, "Chai": 900}, []), CHAI)
	la("hai quy cách thì không đoán", dv.chon_don_vi("ML", None, 0, qd, []), {"dvt": "ML", "he_so": 1.0})
	la("không quy đổi nào", dv.chon_don_vi("Cái", None, 0, {}, None), {"dvt": "Cái", "he_so": 1.0})


# (số, hệ số dòng xin, hệ số đơn vị mua, có nhắc). Màn dùng chung bảng này: hanh_vi/don_vi_mua_1143.js.
NHAM = [(3, 1, 900, True), (89, 1, 900, True), (90, 1, 900, False), (2700, 1, 900, False), (3, 900, 900, False), (0, 1, 900, False), (1, 1, 1, False), (5, 10, 1000, True)]


@ca("v1143 nhắc khi xin dưới một phần mười đơn vị mua; đúng mốc thì thôi")
def _nham():
	la("bảng", [dv.nghi_nham(s, c, {"dvt": "X", "he_so": y}) for s, c, y, _k in NHAM], [x[3] for x in NHAM])
	la("không có gợi ý", dv.nghi_nham(3, 1, None), False)


@ca("v1143 đơn mua ghi đơn vị mua khi phiếu xin theo đơn vị kho ra số chẵn; lẻ hay đã theo quy cách thì giữ")
def _dat():
	la("2.700 ML là 3 Chai", dv.dvt_dat(2700, "ML", 1, CHAI), ("Chai", 900.0))
	la("1.000 ML không chẵn", dv.dvt_dat(1000, "ML", 1, CHAI), ("ML", 1.0))
	la("3 ML giữ nguyên, không tự thành 3 Chai", dv.dvt_dat(3, "ML", 1, CHAI), ("ML", 1.0))
	la("đã xin theo Thùng", dv.dvt_dat(10800, "Thùng", 10800, CHAI), ("Thùng", 10800.0))
	la("không gợi ý", dv.dvt_dat(2700, "ML", None, None), ("ML", 1.0))


@ca("v1143 Gom: 3 ML cạnh 3 Chai thì nhắc đúng phiếu 3 ML, nút tính ra 6 Chai; phiếu đúng thì không nhắc")
def _nhac():
	dong = [{"ten": "a", "uom": "ML", "cf": 1}, {"ten": "b", "uom": "Chai", "cf": 900}]
	def nhom():
		return [{"mon": [{"ma": "DAU", "dvt": "ML", "xin": 2703, "phieu": [{"phieu": "P1", "dong": "a", "xin": 3}, {"phieu": "P2", "dong": "b", "xin": 2700}]}]}]
	la("nhắc", dv.gan_nhac(nhom(), dong, {"DAU": CHAI})[0]["mon"][0]["don_vi_nho"],
		{"dvt": "Chai", "he_so": 900.0, "phieu": [{"phieu": "P1", "so": 3.0, "dvt": "ML"}], "nen": 5400.0})
	la("phần đúng nằm trên phiếu bị nhắc", [p.get("dung") for p in dv.gan_nhac(nhom(), dong, {"DAU": CHAI})[0]["mon"][0]["phieu"]], [2700.0, None])
	dung("không gợi ý thì không nhắc", "don_vi_nho" not in dv.gan_nhac(nhom(), dong, {})[0]["mon"][0])
	du = nhom()
	du[0]["mon"][0]["phieu"] = du[0]["mon"][0]["phieu"][1:]
	dung("phiếu 3 Chai không bị nhắc", "don_vi_nho" not in dv.gan_nhac(du, dong, {"DAU": CHAI})[0]["mon"][0])


@ca("v1143 phiếu mua nhiều đợt: 2.700 ML đã đặt 2.697 thì 3 ML còn lại là thật, không nhắc (Codex PR 1140)")
def _nhieu_dot():
	la("đã lên đơn một phần", dv.so_dung({"qty": 2700, "cf": 1, "xin": 3, "len_don": 2697}, CHAI), None)
	la("phiếu xin ít thật, đã lên đơn một phần", dv.so_dung({"qty": 80, "cf": 1, "xin": 3, "len_don": 77}, CHAI), None)
	la("duyệt bớt còn 3, số gốc lớn", dv.so_dung({"qty": 2700, "cf": 1, "xin": 3, "len_don": 0}, CHAI), None)
	la("gõ nhầm thật", dv.so_dung({"qty": 3, "cf": 1, "xin": 3, "len_don": 0}, CHAI), 2700.0)


@ca("v1143 chốt sau khi tính lại: 3 ML về kho A, phiếu kia về kho B thì mỗi kho nhận đúng phần (Codex PR 1140)")
def _chot_kho():
	import unittest.mock as um

	from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import _chot as chot
	from vagabond.khung.kiem_thu.thu_viec_tu_dong_646 import _Dong, _Phieu

	kho_lai = []

	# Phiếu 1 xin 5.000 ML về K1 mà đúng ra là 9.000, phiếu 2 xin đúng 1.000 ML về K2.
	def kho(hop=False, **k):
		with um.patch.object(dv, "cua_mon", lambda ma: {"KEM": {"dvt": "Bao", "he_so": 1800 if hop else 1.8}}), um.patch.object(dv, "so_dung", lambda d, y: 9000.0 if d["ten"] == "r1" else None), \
				um.patch.object(_Dong, "db_set", lambda s, v, **k: s.update(v), create=True), \
				um.patch.object(_Phieu, "update_requested_qty", lambda s, ten: kho_lai.append((s.name, ten)), create=True):
			r, don, phieu = chot([dict(ma="KEM", sl=10000, **k)], kho=("K1", "K2"), hop=hop)
		la("không lỗi", r.get("loi"), None)
		return ([(x.warehouse, x.qty * x.conversion_factor) for d in don for x in d.items], [phieu[p].items[0].sl_duyet for p in ("YC-1", "YC-2")],
			[(phieu[p].items[0].get("uom"), phieu[p].items[0].get("stock_qty")) for p in ("YC-1", "YC-2")], don[0].items[0].uom)
	la("tính lại: mỗi kho đúng phần, phiếu gõ sai được sửa đơn vị, giữ con số 5.000", kho(theo_dvt={"dvt": "Bao", "he_so": 1.8}), ([("K1", 9000.0), ("K2", 1000.0)], [5000, 1000], [("Bao", 9000.0), (None, None)], "Bao"))
	la("phiếu xin 5 Hộp đúng ra 5 Bao: đơn mua cũng ghi Bao", kho(hop=True, theo_dvt={"dvt": "Bao", "he_so": 1800})[1:], ([5, 1], [("Bao", 9000.0), (None, None)], "Bao"))
	for xem in ({"dvt": "Bao", "he_so": 2}, {"dvt": "Túi", "he_so": 1.8}, 1):
		with um.patch.object(dv, "cua_mon", lambda ma: {"KEM": {"dvt": "Bao", "he_so": 1.8}}):
			r, don, phieu = chot([dict(ma="KEM", sl=10000, theo_dvt=xem)], kho=("K1", "K2"))
		la("quy cách đổi sau khi bấm (%s): báo tải lại, không đơn, không duyệt (Codex PR 1145)" % xem, ("vừa đổi" in r.get("loi", ""), don, phieu["YC-1"].items[0].get("sl_duyet")), (True, [], None))
	la("số đang xin của kho tính lại đúng dòng vừa sửa", kho_lai, [("YC-1", ["r1"])] * 2)
	la("chỉ gõ tăng số: phần dôi vào phiếu cuối như cũ", kho(), ([("K1", 5000.0), ("K2", 5000.0)], [5000, 5000], [(None, None)] * 2, "ML"))


@ca("v1143 màn: món mới tự ra đơn vị mua, khối nhắc và câu hỏi khi xin 3 ML, nút tính lại ở Gom")
def _man():
	import json

	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "don_vi_mua_1143.js"), json.dumps(NHAM)],
		capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-400:], r.returncode, 0)


@ca("v1143 bấm nút thật trên cả hai màn: đổi đơn vị rồi gửi phiếu, tính lại rồi chốt đơn")
def _nut():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "gia_lap_trang.js"), "--don-vi-mua"],
		capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-400:], r.returncode, 0)
	la("đã chạy tới cuối", "don_vi_mua_nut_1143: đạt" in r.stdout, True)
