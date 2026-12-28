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
	dung("không gợi ý thì không nhắc", "don_vi_nho" not in dv.gan_nhac(nhom(), dong, {})[0]["mon"][0])
	du = nhom()
	du[0]["mon"][0]["phieu"] = du[0]["mon"][0]["phieu"][1:]
	dung("phiếu 3 Chai không bị nhắc", "don_vi_nho" not in dv.gan_nhac(du, dong, {"DAU": CHAI})[0]["mon"][0])


@ca("v1143 màn: món mới tự ra đơn vị mua, khối nhắc và câu hỏi khi xin 3 ML, nút tính lại ở Gom")
def _man():
	import json

	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "don_vi_mua_1143.js"), json.dumps(NHAM)],
		capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % (r.stderr or "")[-400:], r.returncode, 0)
