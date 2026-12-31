# -*- coding: utf-8 -*-
"""v1272: đơn Sales giảm hết tiền vì tặng bánh thì máy nhận là Hàng tặng, điền sẵn lý do. Dữ liệu giả."""
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

import vagabond
from vagabond import gia_pancake, hop_thu_thuan, tang_tu_giam
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_su_co_290 import D, nap

GIU = "Mã nháp chat tư vấn: DHT-00001\nThanh toán: Chuyển khoản QR\n"


@ca("v1272 đọc lý do giảm: đơn giảm hết vì tặng thì ra đúng mã lý do; còn phải trả, đã trả, không có dòng giảm thì không nhận")
def _phep():
	f = tang_tu_giam.nhan
	for ly, ma, them in (
		("Bánh giveaway", "M2", "Bánh giveaway, Khách A"), ("KOL đánh giá", "M1", "KOL đánh giá, Khách A"),
		("Giao trễ đơn trước", "D1", "Khách A"), ("sinh nhật khách quen", "V1", "Khách A"),
		("Tặng theo lời hứa", "K2", "Tặng theo lời hứa"), ("tặng", "", "tặng"), ("Kolkata theo yêu cầu", "K2", "Kolkata theo yêu cầu"),
	):
		la(ly, f(GIU + "Giảm 780.000 đ: " + ly, 0, 0, "Khách A"), {"ma": ma, "them": them})
	co = GIU + "Giảm 100.000 đ: Bánh giveaway"
	la("còn phải trả", f(co, 680000), None)
	la("khách đã trả trước", f(co, 0, 50000), None)
	la("không có dòng giảm", f(GIU + "tặng khách giveaway", 0), None)
	la("đơn trống", f(None, 0), None)


@ca("v1272 dòng lý do giảm đọc đúng câu app thật ghi vào ghi chú đơn")
def _cung_cau():
	note = hop_thu_thuan.ghi_chu_don({"giam": 780000, "ly_do_giam": "Bánh giveaway"}, "DHT-00001", "", "", "")
	la("đọc lại", tang_tu_giam.ly_do_giam(note), (780000, "Bánh giveaway"))


@ca("v1272 lên đơn: chỉ đặt Hàng tặng khi chưa ai chọn phương thức, không duyệt thay, lý do lạ ngắn thì để người khai")
def _dat():
	ht = NS(PT_TANG="Hàng tặng", soan_ly_do=lambda ma, them: ("marketing", "Giveaway, minigame: " + them, ""))
	g = {"flt": lambda x: float(x or 0), "gia_pancake": gia_pancake}
	nap("ban_hang.py", "_nhan_don_tang", g)
	with patch.dict(sys.modules, {"vagabond.hang_tang": ht}), patch.object(vagabond, "hang_tang", ht, create=True):
		def lam(ly="Bánh giveaway", con=0, don=None, **kw):
			si = D(kw)
			g["_nhan_don_tang"](si, dict({"note": "Giảm 780.000 đ: " + ly}, **(don or {})), con, "Khách A")
			return si
		si = lam()
		la("đặt đủ", (si["vgb_pt_thanh_toan"], si["vgb_tang_ma_ly_do"], si["vgb_tang_loai"]), ("Hàng tặng", "M2", "marketing"))
		dung("không tự duyệt", not si.get("vgb_tang_duyet") and not si.get("vgb_tang_ql_tt"))
		la("đã chọn phương thức thì giữ", lam(vgb_pt_thanh_toan="Tiền mặt"), {"vgb_pt_thanh_toan": "Tiền mặt"})
		la("còn phải trả thì thôi", lam(con=1000), {})
		la("đơn còn phụ thu khách phải trả thì thôi (Codex #1326)", lam(don={"total_price_after_sub_discount": 20000}), {})
		la("khách đã chuyển khoản thì thôi", lam(don={"total_price_after_sub_discount": 0, "transfer_money": 20000}), {})
		la("tổng đơn bằng 0 thì nhận", lam(don={"total_price_after_sub_discount": 0})["vgb_tang_ma_ly_do"], "M2")
		si = lam("tặng")
		la("lý do quá ngắn", (si["vgb_pt_thanh_toan"], si.get("vgb_tang_ma_ly_do")), ("Hàng tặng", None))
