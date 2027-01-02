# -*- coding: utf-8 -*-
"""v1010 (anh Việt 24/12/2026): đơn Pancake cứ báo "Chưa chọn phương thức thanh toán".

Đơn cà thẻ: Pancake không nói máy nào nên ERP để trống, dù Sales đã ghi mã chuẩn chi trong ghi chú. Đơn
miễn phí giao: Pancake còn để số ở ô phí giao thì ERP cộng vào hoá đơn. Ca chốt cả hai, và chốt các chỗ
máy KHÔNG được điền: điền nhầm là ghi sổ một khoản chưa thu. Dữ liệu trong ca là dữ liệu giả."""

import ast
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import gia_pancake as G, the_pancake as T  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
CK = "Chuyển khoản"


def _don(**k):
	o = {"charged_by_card": 320000, "cod": 0, "total_price_after_sub_discount": 320000,
		"payment_purchase_histories": [], "note": "khách nhận tại tiệm\nmcc 12AB34 d1", "note_print": ""}
	o.update(k)
	return o


@ca("v1010 mã chuẩn chi: đọc được các cách Sales hay ghi")
def _doc():
	for chu in ("mcc 12AB34", "MCC: 12ab34", "mcc12AB34 q1", "đã trả, Mcc - 12AB34."):
		la(chu, T.ma_chuan_chi(_don(note=chu)), "12AB34")
	la("giữ số 0 đứng đầu", T.ma_chuan_chi(_don(note="mcc 012345")), "012345")
	la("ở ghi chú in", T.ma_chuan_chi(_don(note="", note_print="mcc 12AB34")), "12AB34")
	la("ghi hai nơi cùng một mã", T.ma_chuan_chi(_don(note_print="mcc 12ab34")), "12AB34")


@ca("v1010 mơ hồ thì KHÔNG điền: thiếu mã, hai mã, sai dạng, trả nhiều đường, thẻ không đủ tiền")
def _khong():
	for ten, k in (("không mã", {"note": "đã cà thẻ"}), ("hai mã", {"note": "mcc 12AB34, mcc 56CD78"}),
			("số tham chiếu 12 số", {"note": "mcc 123456789012"}), ("chữ thường sau mcc", {"note": "mcc shinha"}),
			("một mã đúng một mã sai", {"note": "mcc 12AB34 mcc 999"}), ("dính chữ khác", {"note": "abmcc 12AB34"}),
			("còn thu", {"cod": 100000}), ("có tiền mặt", {"cash": 1000}), ("có chuyển khoản", {"transfer_money": 1000}),
			("thẻ thiếu tiền", {"charged_by_card": 200000}), ("thẻ dư tiền", {"charged_by_card": 400000}),
			("không cà thẻ", {"charged_by_card": 0}), ("có lịch sử giao dịch", {"payment_purchase_histories": [{"type": "x"}]}),
			("đơn ở sổ ERP", {"so_don_erp": 1})):
		la(ten, T.ma_chuan_chi(_don(**k)), "")
	la("không phải đơn", T.ma_chuan_chi(None), "")


@ca("v1010 máy không đè chữ người, và gỡ mã thẻ khi hết chắc")
def _chot():
	la("tờ trống thì điền", T.chot("", "", 0, "", "12AB34"), (T.PT_THE, "12AB34", 1))
	la("người đã chọn thì thôi", T.chot("Thẻ - Payoo", "777", 0, "", "12AB34"), None)
	la("người gõ mã khác ghi chú: để người chọn", T.chot("", "99ZZ99", 0, "", "12AB34"), None)
	la("người gõ mã trùng ghi chú: điền phương thức, tờ là của người", T.chot("", "12ab34", 0, "", "12AB34"), (T.PT_THE, "12ab34", 0))
	la("Sales sửa mã thì theo mã mới", T.chot(T.PT_THE, "12AB34", 1, "", "56CD78"), (T.PT_THE, "56CD78", 1))
	la("đổi sang chuyển khoản: gỡ mã thẻ", T.chot(T.PT_THE, "12AB34", 1, CK, ""), ("", "", 0))
	la("xoá mã khỏi ghi chú: trả về chưa chọn", T.chot(T.PT_THE, "12AB34", 1, "", ""), ("", "", 0))
	la("đơn chuyển khoản do máy điền: không đụng", T.chot(CK, "FT1", 1, CK, ""), None)
	la("hàng tặng còn sót cờ máy: không đụng", T.chot("Hàng tặng", "", 1, "", "12AB34"), None)
	la("web đã thu online thắng ghi chú thẻ", T.chot("", "", 0, "OnePay", "12AB34"), None)


def _dien(to, don, pt_tt="", trung=False, nguon=(T.PT_THE,)):
	cay = ast.parse((GOC / "ban_hang.py").read_text(encoding="utf-8"))
	fn = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_dien_the_pancake")

	class To(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__
	si = To(name="HD-GIA", **to)
	g = dict(the_pancake=T, cint=lambda x: int(x or 0), nowdate=lambda: "2026-12-24", add_days=lambda d, n: d,
		_pt_cho_nguon=lambda n: list(nguon),
		frappe=types.SimpleNamespace(db=types.SimpleNamespace(exists=lambda dt, loc: dt == "Mode of Payment" or trung)))
	exec(compile(ast.Module(body=[fn], type_ignores=[]), "ban_hang.py", "exec"), g)
	g["_dien_the_pancake"](si, don, pt_tt)
	return si.get("vgb_pt_thanh_toan"), si.get("vgb_ma_tham_chieu"), si.get("vgb_pt_do_may")


@ca("v1010 nhịp đồng bộ điền phương thức và mã; mã đã nằm trên hoá đơn khác hay phương thức bị tắt thì KHÔNG")
def _nhip():
	la("điền", _dien({}, _don()), (T.PT_THE, "12AB34", 1))
	la("trùng mã", _dien({}, _don(), trung=True), (None, None, None))
	la("phương thức bị tắt", _dien({}, _don(), nguon=(CK,)), (None, None, None))
	may = {"vgb_pt_thanh_toan": T.PT_THE, "vgb_ma_tham_chieu": "12AB34", "vgb_pt_do_may": 1}
	la("đổi sang chuyển khoản", _dien(may, _don(charged_by_card=0, transfer_money=320000), CK), ("", "", 0))
	tay = dict(may, vgb_pt_do_may=0)
	la("người đã chốt", _dien(tay, _don(charged_by_card=0), CK), (T.PT_THE, "12AB34", 0))


@ca("v1010 mã người gõ trước còn nguyên qua nhiều nhịp đồng bộ liên tiếp")
def _nhieu_nhip():
	for go in ("99ZZ99", "12AB34"):
		to = {"vgb_ma_tham_chieu": go}
		for ghi_chu in ("mcc 12AB34", "mcc 12AB34", "mcc 56CD78", ""):
			pt, ma, may = _dien(to, _don(note=ghi_chu))
			la("mã %s sau nhịp %r" % (go, ghi_chu), ma, go)
			to = {"vgb_pt_thanh_toan": pt, "vgb_ma_tham_chieu": ma, "vgb_pt_do_may": may}
	quay = _dien({"vgb_ma_tham_chieu": "99ZZ99"}, _don(note=""), T.PT_THE)
	la("quầy quẹt thẻ, mã người gõ trước", quay, (T.PT_THE, "99ZZ99", 0))
	la("nhịp sau giữ nguyên", _dien(dict(zip(("vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "vgb_pt_do_may"), quay)), _don(note=""), T.PT_THE), quay)


@ca("v1010 miễn phí giao: phí còn sót bên Pancake không vào hoá đơn, mã QR hay phép đối chiếu tổng")
def _phi():
	mien = {"shipping_fee": 60000, "is_free_shipping": True}
	la("miễn phí", G.phi_thu_khach(mien), 0.0)
	la("có thu", G.phi_thu_khach({"shipping_fee": 60000, "is_free_shipping": False}), 60000.0)
	la("sổ đơn ERP tự cộng phí nên giữ", G.phi_thu_khach(dict(mien, so_don_erp=1)), 60000.0)
	la("trống", G.phi_thu_khach(None), 0.0)
	cay = ast.parse((GOC / "thanh_toan.py").read_text(encoding="utf-8"))
	fn = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_minh_tinh")
	g = {"gia_pancake": G}
	exec(compile(ast.Module(body=[fn], type_ignores=[]), "thanh_toan.py", "exec"), g)
	la("mã QR", g["_minh_tinh"](dict(mien, total_price=990000, prepaid=0))[0], 990000)
	la("mã QR có thu phí", g["_minh_tinh"]({"shipping_fee": 60000, "total_price": 990000})[0], 1050000)
	# v1350: mã QR nay dựng từ số này nên phải là tổng SAU giảm, trừ mọi khoản khách đã trả.
	giam = {"total_price": 500000, "total_price_after_sub_discount": 450000}
	la("đơn giảm giá", g["_minh_tinh"](giam), (450000, 450000, 0, 0))
	la("đơn giảm giá đã trả đủ", g["_minh_tinh"](dict(giam, prepaid=450000))[0], 0)
	la("trả bằng thẻ, ô đã trả còn trống", g["_minh_tinh"](dict(giam, charged_by_onepay=450000))[0], 0)
	la("giảm giá có phí giao, đã cọc", g["_minh_tinh"](dict(giam, total_price_after_sub_discount=510000, shipping_fee=60000, prepaid=100000)),
		(410000, 450000, 60000, 100000))
	la("giảm hết tiền", g["_minh_tinh"](dict(giam, total_price_after_sub_discount=0))[0], 0)
	la("đơn cũ thiếu ô tổng, phí ở ô bên giao", g["_minh_tinh"]({"total_price": 500000, "partner_fee": 40000, "prepaid": 40000})[0], 500000)


@ca("v1010 phí giao thu khách đọc một nguồn: ban_hang, thanh_toan không còn tự đọc ô phí của đơn Pancake")
def _mot_nguon():
	def doc_phi(tep):
		cay = ast.parse((GOC / tep).read_text(encoding="utf-8"))
		return sum(1 for n in ast.walk(cay) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
			and n.func.attr == "get" and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "shipping_fee")
	la("ban_hang", doc_phi("ban_hang.py"), 0)
	la("don_hang", doc_phi("don_hang.py"), 0)
	# Nhánh sổ đơn ERP ở _minh_tinh đọc thẳng, đúng chủ ý.
	la("thanh_toan", doc_phi("thanh_toan.py"), 1)
