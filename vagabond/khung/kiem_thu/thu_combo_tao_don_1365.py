# -*- coding: utf-8 -*-
"""v1365: combo trên thẻ Tạo đơn (anh Việt chọn 01/01/2027 "Mở ở quầy, thêm vào Tạo đơn").

Chốt: đơn ghi từng bánh, tổng đúng giá combo; thiếu bánh, combo tắt, khách sỉ, hàng tặng thì không giảm; hai combo không dùng
chung một bánh; giảm chỉ rải vào bánh của combo; sửa đơn giữ số giảm lúc lên đơn. Dữ liệu giả."""

import json
import os
import re
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond.khung.kiem_thu.thu_su_co_290 import nap  # noqa: E402
from vagabond import combo_don as C, hop_thu_thuan as t, sua_don_thuan as S  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
A, B = {"ma": "A", "sl": 4, "gia": 160000, "ten": "Vị A"}, {"ma": "B", "sl": 4, "gia": 150000, "ten": "Vị B"}
CHON = [{"nhom": "Vị", "item_code": "A"}, {"nhom": "Vị", "item_code": "B"}]
BO = {"ma": "CB1", "so_bo": 1, "chon": CHON}


def _doc(loi=""):
	"""Combo giả trọn gói 1.100.000: 4 A + 4 B."""
	return lambda ma, n, chon: ({"ten": "Combo thử", "mon": [{"ma": "A", "ten": "Vị A", "sl": 4}, {"ma": "B", "ten": "Vị B", "sl": 4}],
		"giam": lambda goc: max(0, goc - 1100000)}, loi)


def _p(combo, mon=(A, B), **k):
	return dict({"mon": [dict(m) for m in mon], "combo": combo, "phi_giao": 30000, "mien_phi": 0, "giam": 0}, **k)


def _tinh(ds=(BO,), mon=(A, B), loi="", giu=None):
	return C.tinh([dict(x) for x in ds], [dict(m) for m in mon], _doc(loi), giu)


@ca("v1365 combo trong đơn: tổng đúng giá combo, bánh thêm lẻ giữ nguyên giá, phí giao và giảm tay tính riêng")
def _():
	x = _tinh()[0]
	la("giảm", (x["giam"], x["loi"], x["ten"]), (140000, "", "Combo thử"))
	la("tổng đơn", t.tong_don(_p([x])), {"tien_mon": 1240000, "phi_khach": 30000, "giam": 140000, "diem": 0, "tong": 1130000})
	la("thêm lẻ 2 bánh, giảm tay 10.000", t.tong_don(_p([x], (dict(A, sl=6), B), giam=10000))["tong"], 1100000 + 320000 + 30000 - 10000)
	la("hai bộ", _tinh([dict(BO, so_bo=2)], (dict(A, sl=8), dict(B, sl=8)))[0]["giam"], 280000)
	la("không combo thì như cũ", t.tong_don(_p([]))["tong"], 1270000)


@ca("v1365 combo KHÔNG được giảm: thiếu bánh, bánh là quà, combo tắt, khách sỉ, mua lẻ rẻ hơn; hai combo không dùng chung một bánh; thẻ báo phải sửa")
def _():
	def xem(**k):
		x = _tinh(**k)[-1]
		return x["giam"], x["loi"]

	la("thiếu", xem(mon=(A, dict(B, sl=3))), (0, "đơn còn thiếu 1 Vị B"))
	la("bánh là quà không tính", xem(mon=(A, dict(B, qua=1)))[0], 0)
	la("combo tắt", xem(loi="đang tắt"), (0, "đang tắt"))
	la("khách sỉ, dù giá sỉ cộng lại còn đắt hơn combo", xem(mon=(dict(A, gia=155000, gia_si=1), B)), (0, "khách sỉ đã có giá sỉ, không cộng thêm combo"))
	la("mua lẻ rẻ hơn", xem(mon=(dict(A, gia=100000), B))[0], 0)
	la("combo thứ hai hết bánh", [x["giam"] for x in _tinh([BO, dict(BO, ma="CB2")])], [140000, 0])
	p = _p(_tinh(mon=(A, dict(B, sl=3))))
	dung("còn lỗi thì chưa tạo được đơn", any(o == "mon" and "Bỏ combo" in c for o, c in t.o_thieu(p)))
	dung("đủ bánh thì không báo", not any("combo" in c.lower() for _o, c in t.o_thieu(_p(_tinh()))))
	la("hàng tặng xuất nguyên giá", t.tong_don(_p(_tinh(), thanh_toan="hang_tang"))["giam"], 0)


@ca("v1365 số giảm gửi từ màn hình không bao giờ được nhận; combo gửi lạ bị bỏ")
def _():
	p, _loi = t.chuan_nhap({"mon": [{"ma": "A", "sl": 1}], "combo": [dict(BO, giam=999999, mon=[{"ma": "A", "sl": 1}]), {"ma": "", "so_bo": 1}, {"ma": "X", "so_bo": -1}, "lạ"]}, {"A"}, set())
	la("chỉ giữ mã, số bộ, món chọn", p["combo"], [BO])
	la("nháp không combo thì không có ô combo", "combo" in t.chuan_nhap({"mon": []}, set(), set())[0], False)


@ca("v1365 sửa đơn: combo đã có giữ số giảm lúc lên dù hết hạn; thêm bộ hay đổi vị thì theo luật đang chạy; đổi giảm combo hiện trong thay đổi, phiếu ERP cũ không đổi được")
def _():
	cu = _tinh()
	la("hết hạn vẫn giữ", _tinh(loi="chương trình đã hết hạn", giu=cu)[0]["giam"], 140000)
	la("giá bánh tăng vẫn giữ số giảm", _tinh(mon=(dict(A, gia=200000), B), giu=cu)[0]["giam"], 140000)
	la("giữ mà thiếu bánh thì thôi", _tinh(mon=(A,), giu=cu)[0]["giam"], 0)
	la("thêm bộ theo luật mới", _tinh([dict(BO, so_bo=2)], (dict(A, sl=8), dict(B, sl=8)), "chương trình đã hết hạn", cu)[0]["giam"], 0)
	hai = _tinh([dict(BO, so_bo=2)], (dict(A, sl=8), dict(B, sl=8)))
	la("bớt một bộ", _tinh(loi="chương trình đã hết hạn", giu=hai)[0]["giam"], 140000)
	p, q = _p(cu), _p([])
	la("thay đổi", [x for x in S.thay_doi(p, q) if "combo" in x], ["Giảm theo combo: 140.000 đ thành 0 đ"])
	la("phiếu đặt ERP cũ", [len(S.doi_khong_duoc(p, x, "ERP")) for x in (q, p)], [1, 0])


@ca("v1365 giảm của combo chỉ nằm ở bánh trong combo, đủ từng đồng; giảm tay vẫn chia cả đơn; ghi chú đơn nói rõ")
def _():
	g = {}
	nap("don_hang.py", "_gan_giam_pancake", g)
	gan = g["_gan_giam_pancake"]
	p = _p(_tinh(), (dict(A, sl=5), B, {"ma": "C", "sl": 3, "gia": 70000}))
	la("rải theo tiền", C.theo_mon(p), {"A": 72258, "B": 67742})
	hang = [{"variation_id": m["ma"], "quantity": m["sl"]} for m in p["mon"]]
	gia = {m["ma"]: m["gia"] for m in p["mon"]}

	def tong(ra, ma):
		return sum(x["discount_each_product"] * x["quantity"] for x in ra if x["variation_id"] == ma)

	ra = gan([dict(x) for x in hang], hang, gia, 140000, C.theo_mon(p))
	la("món ngoài combo giữ giá", (tong(ra, "A"), tong(ra, "B"), tong(ra, "C")), (72258, 67742, 0))
	ra = gan([dict(x) for x in hang], hang, gia, 150001, C.theo_mon(p))
	la("thêm giảm tay: đủ tổng", sum(tong(ra, m) for m in "ABC"), 150001)
	dung("giảm tay tới cả món ngoài combo", tong(ra, "C") > 0)
	la("đủ số bánh", sum(x["quantity"] for x in ra), 12)
	dung("ghi chú", "Combo Combo thử x1: giảm 140.000 đ" in t.ghi_chu_don(p, "N1", "", ""))
	la("hàng tặng không ghi", C.dong_ghi_chu(dict(p, thanh_toan="hang_tang")), [])


@ca("v1365 một nguồn: không chỗ nào còn tự cộng giảm giá của đơn mà quên combo")
def _():
	for f in ("hop_thu_don", "sua_don", "diem_don", "don_chat_erp"):
		s = (GOC / "vagabond" / (f + ".py")).read_text(encoding="utf-8")
		la(f + " gọi tong_don", re.findall(r"\btinh_tong\(", s), [])
	for f in ("hop_thu_don", "sua_don"):
		s = (GOC / "vagabond" / (f + ".py")).read_text(encoding="utf-8")
		la(f + " gửi phần của combo", [("theo_mon" in x) for x in re.findall(r"_gan_giam_pancake\(.*", s)], [True])


@ca("v1365 luật combo cùng nguồn với quầy: tắt, hết hạn, sai điểm bán, cần mã duyệt, quá số bộ, chọn sai vị đều không giảm")
def _():
	from vagabond import khuyen_mai as K

	cb = {"name": "CB1", "ten": "Combo thử", "bat": 1, "kieu": "Gia tron goi", "gia_combo": 1100000, "quay": "SALES\nTCV", "gioi_han_bill": 2,
		"nhom": [{"ten": "Vị", "chon_toi_thieu": 2, "chon_toi_da": 2}],
		"dong": [{"item_code": m, "ten_mon": "Vị " + m, "so_luong": 4, "gia_goc": 160000, "nhom": "Vị"} for m in "ABD"]}

	def doc(chon=CHON, n=1, **k):
		with um.patch.object(C.frappe.db, "exists", lambda *a, **b: True, create=True), um.patch.object(K, "_doc_combo", lambda ma: dict(cb, **k)), \
				um.patch.object(K, "_ten_mon", lambda ma: ma):
			return C._doc("CB1", n, chon)

	r, loi = doc()
	la("được", (loi, [(m["ma"], m["sl"]) for m in r["mon"]], r["giam"](1240000)), ("", [("A", 4), ("B", 4)], 140000))
	for ten, k in (("tắt", {"bat": 0}), ("hết hạn", {"den_ngay": "2020-01-01"}), ("chỉ ở quầy khác", {"quay": "TCV"}), ("kênh khác", {"kenh": "GrabFood"}),
			("cần mã duyệt", {"can_otp": 1}), ("quá số bộ", {"n": 3}), ("chọn một vị", {"chon": CHON[:1]}), ("vị lạ", {"chon": [CHON[0], {"nhom": "Vị", "item_code": "Z"}]})):
		dung(ten, bool(doc(**k)[1]))


@ca("v1365 thẻ Tạo đơn: chọn combo thì thêm đủ bánh, thêm lần nữa thành hai bộ, Bỏ combo trả lại đúng bánh thêm lẻ, hiện số giảm máy chủ trả")
def _():
	js = os.path.join(os.path.dirname(__file__), "hanh_vi", "combo_tao_don_1365.js")
	r = subprocess.run(["node", js], capture_output=True, text=True, timeout=60)
	la("chạy được", r.stderr, "")
	k = json.loads(r.stdout)
	la("thêm", k["them"], [[["A", 5], ["B", 4]], [1]])
	la("hai bộ, vị khác đứng riêng", k["hai"], [[["A", 13], ["B", 8], ["D", 4]], [2, 1]])
	la("bỏ", k["bo"], [[["A", 5], ["D", 4]], [1]])
	la("chữ", k["chu"], ["Đang tính giá combo...", "Giảm 140.000 đ", "Chưa giảm: đơn còn thiếu 1 Vị B"])
	la("quà không bị gộp", k["qua"], [["A", 1, 1], ["A", 4, 0], ["B", 4, 0]])
	dung("thoát ký tự", "<img" not in k["html"] and "data-bocombo" in k["html"])
	dung("đơn khoá không có nút Bỏ", "data-bocombo" not in k["khoa"])
	la("bảng chọn vị: đúng nơi nhận món, có ảnh, chưa đủ vị thì chưa trả về", k["bang"], [[True, True, True, None, ["A", "D"]]] * 2)


@ca("v1365 thẻ Tạo đơn, bấm trên cả trang: Thêm món, combo, chọn vị, nhận tổng máy chủ, lưu nháp, Bỏ combo")
def _():
	trang = os.path.join(os.path.dirname(__file__), "gia_lap_trang.js")
	r = subprocess.run(["node", trang, "--combo-the-don"], capture_output=True, text=True, timeout=120)
	la("đi hết chuỗi bấm", (r.returncode, r.stdout.strip(), r.stderr[-600:]), (0, "combo-the-don: đạt", ""))


@ca("v1365 lượt bán combo: hoá đơn ghi sổ thì ghi một lượt; phiếu trả hàng, đã ghi rồi, đơn không combo, hàng tặng thì không")
def _():
	from vagabond import khuyen_mai as K

	class HD(dict):
		name, posting_date = "HD-THU", "2027-01-02"

	def chay(p, co=False, **k):
		ghi = []
		with um.patch.object(C.frappe.db, "get_value", lambda *a, **b: json.dumps(p), create=True), um.patch.object(C.frappe.db, "exists", lambda *a, **b: co, create=True), \
				um.patch.object(K, "ghi_su_dung", lambda kq, *a, **b: ghi.append([(x["ma"], x["giam"]) for x in kq["ap"]])):
			C.khi_ghi_so_hoa_don(HD(custom_pancake_id="VGB-THU", **k))
		return ghi

	p = _p(_tinh())
	la("ghi", chay(p), [[("CB1", 140000)]])
	la("không ghi", [chay(p, is_return=1), chay(p, co=True), chay(_p([])), chay(dict(p, thanh_toan="hang_tang"))], [[], [], [], []])


@ca("v1365 phiếu đặt ERP: giảm combo hạ đơn giá bánh trong combo, món lẻ và phí giao giữ giá; giảm thêm vẫn là giảm chung; lẻ đồng thì tách dòng")
def _():
	from vagabond import don_chat_erp as dce

	def xem(p):
		d, tien = dce.dong_phieu_dat(dict(p, ngay="2027-01-05"), "PHI"), {}
		for x in d["dong"]:
			tien[x["item_code"]] = tien.get(x["item_code"], 0) + x["qty"] * x["rate"]
		la("cộng dòng trừ giảm chung bằng tổng thẻ", sum(tien.values()) - d["giam"], d["tong"])
		return d, tien

	le = {"ma": "LE", "sl": 2, "gia": 70000, "ten": "Lẻ"}
	c = _tinh()
	goc = xem(_p([], (A, B, le)))[1]
	d, tien = xem(_p(c, (A, B, le), giam=20000))
	la("chỉ còn giảm Sales gõ", d["giam"], 20000)
	la("món lẻ, phí giao giữ giá", (tien["LE"], tien["PHI"]), (140000, 30000))
	la("giảm đúng vào bánh trong combo", {m: goc[m] - tien[m] for m in (A["ma"], B["ma"])}, C.theo_mon(_p(c, (A, B, le))))
	dung("giá gốc còn nguyên để đối chiếu", {x["item_code"]: x["price_list_rate"] for x in d["dong"]}[A["ma"]] == A["gia"])
	d, tien = xem(_p([dict(c[0], giam=100001)], (A, B, le)))
	dung("lẻ đồng: giá nguyên, tách dòng, tổng đúng", d["giam"] == 0 and all(isinstance(x["rate"], int) for x in d["dong"]) and len(d["dong"]) > 4)


@ca("v1365 ghi lượt combo từ hook ghi sổ: không commit giữa chừng; quầy gọi như cũ thì vẫn commit")
def _():
	from vagabond import khuyen_mai as K

	class Doc:
		def insert(self, **k):
			return self

	class HD(dict):
		name, posting_date = "HD-THU", "2027-01-02"

	dem, ghi = [], []
	with um.patch.object(C.frappe.db, "get_value", lambda dt, *a, **b: json.dumps(_p(_tinh())) if dt == "Vagabond Don Hop Thu" else 0, create=True), \
			um.patch.object(C.frappe.db, "exists", lambda *a, **b: False, create=True), um.patch.object(C.frappe.db, "set_value", lambda *a, **b: None, create=True), \
			um.patch.object(C.frappe.db, "commit", lambda *a, **b: dem.append(1), create=True), \
			um.patch.object(C.frappe, "get_doc", lambda d, *a: ghi.append(d["combo"]) or Doc(), create=True), \
			um.patch.object(K, "now_datetime", lambda: "2027-01-02 10:00:00"), um.patch.object(K, "getdate", lambda d: d), \
			um.patch.object(C.frappe, "session", um.Mock(user="kt@thu.vn"), create=True):
		C.khi_ghi_so_hoa_don(HD(custom_pancake_id="VGB-THU"))
		la("hook: ghi lượt, không commit", (ghi, dem), (["CB1"], []))
		K.ghi_su_dung({"ap": [{"loai": "combo", "ma": "CB2", "giam": 1}]}, "HD2", ngay="2027-01-02")
		la("quầy: ghi lượt, có commit", (ghi, dem), (["CB1", "CB2"], [1]))
