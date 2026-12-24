"""v1035 Thu mua chủ động trữ hàng: tồn tối thiểu, trần tiền, từ chối trong Gom yêu cầu mua, xin mua thành chuyển kho.

Anh Việt 24/12/2026. Mọi tên, số trong ca là giả.
"""

import json
import os
import subprocess
import unittest.mock as um

from vagabond import gom_mua as gm
from vagabond import ton_toi_thieu as tt
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAY = "2026-12-24"


def _xuat(*cap):
	return {"2026-12-%02d" % n: s for n, s in cap}


@ca("v1035 lượng dùng một ngày: lấy mức cao hơn giữa 28 ngày và 7 ngày; dưới 4 ngày xuất thì không đoán; không tính hôm nay và ngày quá cũ")
def _dung():
	la("đều cả tháng", tt.dung_mot_ngay(_xuat((1, 70), (5, 70), (9, 70), (13, 70)), NAY), 10.0)
	la("tuần này tăng", tt.dung_mot_ngay(_xuat((1, 70), (5, 70), (20, 70), (22, 70)), NAY), 20.0)
	la("ba ngày xuất: để bếp xin", tt.dung_mot_ngay(_xuat((1, 700), (5, 700), (20, 700)), NAY), 0.0)
	la("hôm nay chưa hết ngày, không đếm", tt.dung_mot_ngay(_xuat((1, 70), (5, 70), (9, 70), (24, 70)), NAY), 0.0)
	la("quá 28 ngày không đếm", tt.dung_mot_ngay(dict(_xuat((1, 70), (5, 70), (9, 70)), **{"2026-11-25": 70}), NAY), 0.0)
	la("số trả về kho không tính là dùng", tt.dung_mot_ngay(_xuat((1, 70), (5, 70), (9, 70), (13, -70)), NAY), 0.0)
	la("không có gì", tt.dung_mot_ngay(None, NAY), 0.0)


@ca("v1035 tồn tối thiểu và số cần mua: gồm số ngày chờ hàng; đủ mức thì thôi; bếp đang xin nhiều hơn tồn thì mua bù")
def _can():
	la("chờ hàng: trung vị, tối thiểu 1, tối đa 21, chưa có thì 5",
		[tt.ngay_cho_hang(x) for x in ([], None, [0, 0], [2, 9, 3], [90])], [5, 5, 1, 3, 21])
	la("dưới mức: mua đủ chờ 2 + đủ dùng 7 ngày", tt.can_mua(30, 10, 2, 3, 7), (50.0, 60.0))
	la("đúng mức thì chưa mua", tt.can_mua(50, 10, 2, 3, 7), (50.0, 0.0))
	la("còn 5, hết trước khi hàng về: chỉ mua đủ 7 ngày, không mua bù ngày trống", tt.can_mua(5, 10, 2, 3, 7), (50.0, 70.0))
	la("bếp đang xin 20 mà kho hết: 7 ngày cộng 20 giao trả", tt.can_mua(-20, 10, 2, 3, 7), (50.0, 90.0))
	la("món không dùng", tt.can_mua(-5, 0, 2, 3, 7), (0.0, 0.0))
	la("làm tròn lên theo đơn vị mua", [tt.chan_goi(*x) for x in ((2500, 1000), (2000, 1000), (0, 1000), (3, 0))], [3, 2, 0, 3])


@ca("v1035 hàng mau hỏng không trữ quá nửa hạn dùng; món chưa khai hạn giữ số chung")
def _han():
	la("theo hạn", [tt.theo_han(3, 7, h) for h in (0, None, 180, 21, 7, 4, 1)], [(3, 7), (3, 7), (3, 7), (3, 7), (1, 3), (1, 2), (1, 1)])
	for han in range(2, 60):
		for cho in (1, 5, 14):
			for co in (0, 4, 37, 90):
				mua = tt.can_mua(co, 10, cho, *tt.theo_han(3, 7, han))[1]
				if mua:
					dung("hạn %d, chờ %d, tồn %d: lúc hàng về không quá nửa hạn" % (han, cho, co), max(co - 10 * cho, 0) + mua <= 10 * han / 2.0 + 1e-6)


@ca("v1035 trần tiền CỔNG CHẶN: món gấp luôn mua, món chưa gấp chỉ mua khi còn chỗ, món nhỏ vừa chỗ vẫn mua; trống là không trần")
def _tran():
	mon = [{"ma": "GAP", "tien": 50, "con_ngay": 1, "cho": 2}, {"ma": "SAP", "tien": 40, "con_ngay": 4, "cho": 2},
		{"ma": "XA", "tien": 10, "con_ngay": 5, "cho": 2}]
	mua, hoan, tong = tt.chia_tran(mon, 90, 120)
	la("đã quá trần: chỉ món gấp", ([m["ma"] for m in mua], [m["ma"] for m in hoan], tong), (["GAP"], ["SAP", "XA"], 140))
	mua, hoan, tong = tt.chia_tran(mon, 0, 70)
	la("SAP không vừa, XA vừa", ([m["ma"] for m in mua], [m["ma"] for m in hoan], tong), (["GAP", "XA"], ["SAP"], 60))
	la("vừa khít trần thì mua", [m["ma"] for m in tt.chia_tran(mon[1:2], 60, 100)[0]], ["SAP"])
	for t in (0, None):
		la("không đặt trần", len(tt.chia_tran(mon, 1000, t)[0]), 3)
	la("còn đủ tới sáng mai thôi cũng là gấp", [tt.chia_tran([{"ma": "A", "tien": 9, "con_ngay": c, "cho": 1}], 100, 1)[0] != [] for c in (1.6, 2, 2.1)],
		[True, True, False])


@ca("v1035 giá của mã chung CỔNG CHẶN: chưa có giá riêng thì lấy giá mã theo hãng, không coi là 0 đồng để lọt trần")
def _gia_nhom():
	g = {"C": {"gia": 0}, "HX": {"gia": 90}, "HY": {"gia": 120}}
	b = {"HX": {"actual_qty": 70, "stock_value": 7000, "valuation_rate": 100}, "HY": {"actual_qty": -5, "stock_value": 0, "valuation_rate": 40}}
	ba = ["C", "HX", "HY"]
	la("giá riêng của mã chung đứng đầu", tt.gia_nhom("C", ba, dict(g, C={"gia": 50}), b), 50.0)
	la("giá mua cao nhất của mã theo hãng", tt.gia_nhom("C", ba, g, b), 120.0)
	la("không có giá mua: bình quân tồn, bỏ mã tồn âm", tt.gia_nhom("C", ba, {}, b), 100.0)
	la("hết tồn: giá kho gần nhất", tt.gia_nhom("C", ba, {}, {"HX": {"actual_qty": 0, "stock_value": 0, "valuation_rate": 33}}), 33.0)
	la("cả nhóm không có giá", tt.gia_nhom("C", ba, {}, {}), 0)


def _dong(ten, phieu, ma="BO", nguoi="", luc=None, **k):
	return dict({"ten": ten, "phieu": phieu, "ma": ma, "xin": 3000, "cf": 1000, "dvt": "Gram", "nguoi_duyet": nguoi, "duyet_luc": luc}, **k)


def _goi_tu_choi(cac, *a, **k):
	ghi = []

	def _ds(ma=None):
		return [dict(d) for d in cac if not ma or d["ma"] in ma]
	with um.patch.object(gm, "_kiem_quyen", lambda: None), um.patch.object(gm, "dong_cho_gom", _ds), \
			um.patch.object(gm, "_ghi_duyet", lambda *x: ghi.append(x)), um.patch.object(gm.frappe.db, "commit", lambda *x: None, create=True):
		try:
			k.setdefault("cho", {d["ten"]: d["xin"] for d in cac if d["ma"] == a[0] and k.get("dong") in (None, d["ten"])})
			return gm.tu_choi(*a, **k), ghi
		except Exception as e:
			return str(e), ghi


@ca("v1035 từ chối trong Gom yêu cầu mua: cả món hoặc đúng một phiếu, bắt buộc có lý do, chỉ ghi số duyệt 0, không đụng món khác")
def _tu_choi():
	ds = [_dong("r1", "P1"), _dong("r2", "P2", nguoi="a@b", luc="2026-12-20 08:00:00.123"), _dong("r3", "P1", ma="SUA")]
	r, ghi = _goi_tu_choi(ds, "BO", "  Kho tổng   còn đủ ")
	la("hai phiếu của món", (r["so_dong"], ghi[0][0]), (2, {"P1": {"r1": 0}, "P2": {"r2": 0}}))
	la("lý do gọn, kèm dấu duyệt lúc đọc", (ghi[0][3], ghi[0][4]), ("Kho tổng còn đủ", {"r1": "", "r2": "a@b|2026-12-20 08:00:00"}))
	r, ghi = _goi_tu_choi(ds, "BO", "Trùng", dong="r2")
	la("đúng một phiếu", ghi[0][0], {"P2": {"r2": 0}})
	for a, chu in ((("BO", "   "), "lý do"), (("KHAC", "Trùng"), "Tải lại màn")):
		r, ghi = _goi_tu_choi(ds, *a)
		dung("chặn: " + chu, chu in str(r) and not ghi)


@ca("v1035 chốt, từ chối CỔNG CHẶN: dòng đổi dấu duyệt sau khi đọc thì dừng, dòng duyệt ở màn cũ còn nguyên dấu thì cho đi")
def _dau():
	la("chưa ai duyệt", gm._dau_duyet("", None), "")
	la("cùng giây là một lần duyệt", gm._dau_duyet("a", "2026-12-20 08:00:00.5"), gm._dau_duyet("a", "2026-12-20 08:00:00"))

	class _D(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__

	def _ghi(nguoi, luc, doc):
		r = _D(name="r1", qty=3, ordered_qty=0, conversion_factor=1, item_code="BO", item_name="Bơ giả", nguoi_duyet_dong=nguoi, duyet_luc=luc, sl_duyet=3)
		d = um.Mock(items=[r])
		from vagabond import duyet_ycmh as dy
		with um.patch.object(gm.frappe, "get_doc", lambda *a, **k: d), um.patch.object(dy, "_ghi_vet", lambda *a: None):
			try:
				gm._ghi_duyet({"P1": {"r1": 0}}, "tm@x", "2026-12-24 09:00:00", "Trùng", {"r1": doc})
				return r.nguoi_duyet_dong, r.sl_duyet, r.ly_do_duyet
			except Exception as e:
				return str(e)[-40:]
	la("dấu khớp", _ghi("a", "2026-12-20 08:00:00", "a|2026-12-20 08:00:00"), ("tm@x", 0, "Trùng"))
	dung("vừa có người duyệt", "Tải lại" in str(_ghi("a", "2026-12-24 08:59:00", "")))
	dung("vừa có người gỡ duyệt", "Tải lại" in str(_ghi("", None, "a|2026-12-20 08:00:00")))
	dung("người khác duyệt lại", "Tải lại" in str(_ghi("a", "2026-12-24 08:59:00", "a|2026-12-20 08:00:00")))


@ca("v1035 mua nhiều đợt CỔNG CHẶN: phần còn lại trừ đúng lượng đã nằm trong đơn mua, kể cả nháp, đúng đơn vị; chốt thêm thì cộng dồn số duyệt")
def _nhieu_dot():
	def con(sl_duyet, len_don, nguoi="a@b", qty=10, cf=1000):
		return gm.con_cho_gom({"qty": qty, "sl_duyet": sl_duyet, "cf": cf, "nguoi_duyet": nguoi}, len_don)
	la("duyệt 10 Kg, đơn 4 Kg", con(10, 4000), 6000.0)
	la("chưa ai duyệt thì theo số xin", con(0, 4000, nguoi=""), 6000.0)
	la("duyệt 0 không phải là chưa duyệt", con(0, 0), 0.0)
	la("đủ, dư, lẻ do làm tròn", (con(10, 10000), con(10, 12000), con(1.234567, 1234)), (0.0, 0.0, 0.0))
	la("duyệt thêm quá số xin", con(12, 10000), 2000.0)

	class _D(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__

	def ghi(them, len_don, da_xac_nhan=0):
		r = _D(name="r1", qty=10, ordered_qty=da_xac_nhan, conversion_factor=1000, item_code="BO", item_name="Bơ giả", nguoi_duyet_dong="a", duyet_luc="2026-12-20 08:00:00", sl_duyet=10)
		d = um.Mock(items=[r])
		from vagabond import duyet_ycmh as dy
		with um.patch.object(gm.frappe, "get_doc", lambda *a, **k: d), um.patch.object(dy, "_ghi_vet", lambda *a: None):
			try:
				gm._ghi_duyet({"P1": {"r1": them}}, "tm@x", "2026-12-24 09:00:00", "Đủ rồi", {"r1": "a|2026-12-20 08:00:00"}, {"r1": len_don})
				return r.sl_duyet, r.ly_do_duyet, r.trang_thai_cung_ung
			except Exception as e:
				return str(e)
	la("đơn trước còn nháp 4 Kg, chốt thêm 6 Kg", ghi(6000, 4000), (10, None, None))
	la("đơn trước đã xác nhận, chốt thêm 5 Kg", ghi(5000, 4000, 4000), (9, None, None))
	la("từ chối phần còn lại: giữ phần đã mua, có lý do", ghi(0, 4000, 4000), (4, "Đủ rồi", None))
	dung("vừa có đơn mua khác xác nhận", "Tải lại" in str(ghi(6000, 0, 4000)))


@ca("v1035 dòng đã duyệt ở màn cũ CỔNG CHẶN: chỉ ẩn khi đơn lập tay cùng món, cùng kho, lập sau lúc duyệt, đủ lượng; một đơn không ẩn hai phiếu")
def _dat_tay():
	def dg(ten, luc, sl=2, cf=1000, kho="K1", ma="BO"):
		return {"ten": ten, "ma": ma, "kho": kho, "duyet_luc": "2026-12-%02d 08:00:00" % luc, "xin": sl * cf}

	def po(luc, sl, kho="K1", ma="BO"):
		return {"ma": ma, "kho": kho, "luc": "2026-12-%02d 09:00:00" % luc, "sl": sl}

	def con(dong, don):
		return [r["ten"] for r in gm.bo_da_dat_tay(dong, don)]
	hai = [dg("r2", 20), dg("r1", 18)]
	la("không có đơn tay", con(hai, []), ["r2", "r1"])
	la("một đơn chỉ đủ một phiếu: phiếu duyệt trước", con(hai, [po(21, 2000)]), ["r2"])
	la("đủ cả hai", con(hai, [po(21, 3000), po(22, 1000)]), [])
	la("thiếu một gram thì vẫn hiện", con([dg("r1", 18)], [po(21, 1999)]), ["r1"])
	la("đơn lập trước lúc duyệt", con([dg("r1", 18)], [po(17, 9000)]), ["r1"])
	la("kho khác, món khác", con([dg("r1", 18)], [po(21, 9000, kho="K2"), po(21, 9000, ma="SUA")]), ["r1"])
	la("phiếu lớn không đủ không nuốt phần của phiếu nhỏ", con([dg("to", 18, sl=9), dg("nho", 19)], [po(21, 2000)]), ["to"])


@ca("v1035 chạy thật trong node: xin mua thành chuyển kho, chip và từ chối ở Gom yêu cầu mua, dải trần tiền")
def _node():
	for tep in ("xin_mua_chuyen_kho_1019.js", "gom_tu_choi_1019.js"):
		r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", tep)], capture_output=True, text=True, timeout=60)
		la(tep, (r.returncode, r.stderr[-400:]), (0, ""))


@ca("v1035 màn duyệt cũ đã bỏ hẳn, chỉ còn một màn cho yêu cầu mua")
def _mot_man():
	js = open(os.path.join(GOC, "public", "js", "app_bep.js"), encoding="utf-8").read()
	for cu in ("scrDuyetYc", "vagabond.duyet_ycmh.duyet_dong", "vagabond.duyet_ycmh.duyet_het", "vagabond.duyet_ycmh.danh_sach"):
		dung("không còn " + cu, cu not in js)
	from vagabond import duong_app
	la("địa chỉ cũ mở Gom yêu cầu mua", duong_app.DUONG["duyet-yeu-cau"], "GOMMUA")


@ca("v1035 CỔNG CHẶN màn mở từ trước: người khác vừa đặt mua hay duyệt thì không chốt, không từ chối theo số cũ; phiếu xin tới sau thì để yên ở Gom")
def _man_cu():
	r1, r2 = _dong("r1", "P1"), _dong("r2", "P2")
	thay = {"r1": 3000, "r2": 3000}
	la("không ai đụng: đủ hai dòng", [d["ten"] for d in gm.dung_man([r1, r2], json.dumps(thay))[0]], ["r1", "r2"])
	dung("dòng 1 vừa bị đặt một phần", "Tải lại màn" in gm.dung_man([dict(r1, xin=1800), r2], thay)[1])
	dung("dòng 1 vừa đặt hết nên biến mất", "Tải lại màn" in gm.dung_man([r2], thay)[1])
	dung("người khác vừa duyệt tăng số", "Tải lại màn" in gm.dung_man([dict(r1, xin=5000), r2], thay)[1])
	la("lệch do làm tròn thì bỏ qua", gm.dung_man([dict(r1, xin=3000.4), r2], thay)[1], "")
	la("phiếu mới tới sau: không đụng", ([d["ten"] for d in gm.dung_man([r1, r2, _dong("r3", "P3")], thay)[0]]), ["r1", "r2"])
	for cu in (None, "", "{}", "hỏng", []):
		dung("app cũ không gửi số đã thấy", "bản cũ" in gm.dung_man([r1], cu)[1])
	kq, ghi = _goi_tu_choi([dict(r1, xin=1800)], "BO", "Hết mùa", cho={"r1": 3000})
	la("từ chối theo số cũ: không ghi gì", ("Tải lại màn" in kq, ghi), (True, []))
	kq, ghi = _goi_tu_choi([r1, r2], "BO", "Hết mùa", cho={"r1": 3000})
	la("từ chối cả món: phiếu chưa thấy không bị từ chối giùm", ghi[0][0], {"P1": {"r1": 0}})


@ca("v1035 CỔNG CHẶN chốt đơn từ màn cũ: 10 đã duyệt, người khác vừa đặt 4, bấm chốt 10 thì không lập đơn, không nâng số duyệt")
def _chot_man_cu():
	lap = []
	with um.patch.object(gm, "_kiem_quyen", lambda: None), um.patch.object(gm, "dong_cho_gom", lambda ma=None: [_dong("r1", "P1", xin=6000, len_don=4000)]), \
			um.patch.object(gm, "_ncc_cua", lambda m: ({"BO": "A"}, {})), um.patch.object(gm.frappe.db, "exists", lambda *a, **k: True), \
			um.patch.object(gm, "_ghi_duyet", lambda *a: lap.append("duyet")), um.patch.object(gm, "_lap_don", lambda *a, **k: lap.append("don")):
		try:
			gm.chot("A", json.dumps([{"ma": "BO", "sl": 10000}]), cho=json.dumps({"r1": 10000}))
			loi = ""
		except Exception as e:
			loi = str(e)
	la("báo tải lại, chưa ghi gì", ("Tải lại màn" in loi, lap), (True, []))
