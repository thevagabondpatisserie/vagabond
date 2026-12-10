# -*- coding: utf-8 -*-
"""v771 Chat tư vấn khách tự nối hồ sơ khi trùng số (anh Việt 10/12/2026).

Kênh cho biết chắc số của người nhắn (WhatsApp) và ĐÚNG MỘT hồ sơ khách trùng
số thì máy tự nối; hai hồ sơ trở lên thì để Sales chọn; số khách gõ trong tin
(có thể là số người nhận) không tự nối. Chạy THẬT ghi_tin với kho giả của v729.
Dữ liệu giả cùng dạng.
"""

import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, la
from vagabond.khung.kiem_thu import thu_hop_thu_729 as k729

from vagabond import hop_thu_thuan as t  # noqa: E402

CD = dict(k729.CD_BAT, wa_nhan=1)


class KhoKhach(k729.Kho):
	"""Kho v729 thêm bảng Customer; sql chỉ trả lời câu dò khách theo số."""

	def __init__(self, khach, cd=None):
		super().__init__(cd)
		self.bang["Customer"] = {x["name"]: dict(x, disabled=x.get("disabled", 0)) for x in khach}
		self.dem_sql = 0

	def sql(self, cau, ts=(), **k):
		if "tabCustomer" not in cau:
			return []
		self.dem_sql += 1
		duoi, gioi_han = ts[0].lstrip("%"), ts[1]
		ds = [k729.Doi({"name": r["name"], "customer_name": r["customer_name"]}) for r in self.bang["Customer"].values()
			if not r["disabled"] and str(r.get("mobile_no") or "").endswith(duoi)]
		return ds[:gioi_han]


def _gia_kh():
	"""khach_hang nạp ban_hang (cần requests, CI không có): thay cả mô đun ở
	sys.modules; tu_noi_theo_sdt nạp nó trong thân hàm nên vậy là đủ."""
	gia = types.ModuleType("vagabond.khach_hang")
	gia.la_khach_gop = lambda m: (not m) or m == "Khách lẻ"
	return um.patch.dict(sys.modules, {"vagabond.khach_hang": gia})


def _tin_wa(so="84900000777", ma="w1", chu="Chào tiệm"):
	return t._tin("whatsapp", "P1", so, ma, "Vào", int((k729.BAY_GIO.timestamp() - 60) * 1000), chu)


def _chay(khach, tin_list, cd=CD):
	kho = KhoKhach(khach, cd)
	with k729.Moi(kho) as hk, _gia_kh():
		for tin in tin_list:
			hk.ghi_tin(tin)
	return kho, list(kho.bang["Vagabond Hoi Thoai"].values())


@ca("v771 THUẦN chon_tu_noi: đúng một hồ sơ thì nối; không có, hai hồ sơ trở lên thì để Sales chọn; mã trùng lặp tính một")
def _chon():
	la("một", t.chon_tu_noi(["KH-1"]), "KH-1")
	la("không có", t.chon_tu_noi([]), "")
	la("hai hồ sơ", t.chon_tu_noi(["KH-1", "KH-2"]), "")
	la("trùng mã", t.chon_tu_noi(["KH-1", "KH-1"]), "KH-1")
	la("rỗng, None", t.chon_tu_noi([None, ""]), "")


@ca("v771 WhatsApp trùng số đúng một hồ sơ: tin đầu tự nối hồ sơ, tên hiện theo hồ sơ; hai hồ sơ cùng số thì không nối, vẫn ghi số để gợi ý")
def _whatsapp():
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị Thử", "mobile_no": "0900000777"}], [_tin_wa()])
	la("tự nối", (ds[0]["khach"], ds[0]["ten_hien"], ds[0]["sdt"]), ("KH-1", "Chị Thử", "0900000777"))
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900000777"},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "+84900000777"}], [_tin_wa()])
	la("hai hồ sơ: không nối, còn số", (ds[0].get("khach"), ds[0]["sdt"]), (None, "0900000777"))
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900000777", "disabled": 1},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "0900000777"}], [_tin_wa()])
	la("hồ sơ đã tắt không tính", ds[0].get("khach"), "KH-2")
	_k, ds = _chay([{"name": "Khách lẻ", "customer_name": "Khách lẻ", "mobile_no": "0900000777"}], [_tin_wa()])
	la("mã khách lẻ của quầy không nối", ds[0].get("khach"), None)
	_k, ds = _chay([], [_tin_wa()])
	la("không có hồ sơ", ds[0].get("khach"), None)


@ca("v771 hội thoại WhatsApp cũ chưa nối: tin kế tiếp tự nối; đã nối rồi thì không dò lại, không đổi hồ sơ Sales đã chọn")
def _cu():
	khach = [{"name": "KH-1", "customer_name": "Chị Thử", "mobile_no": "0900000777"}]
	kho = KhoKhach([], CD)
	with k729.Moi(kho) as hk, _gia_kh():
		hk.ghi_tin(_tin_wa(ma="w1"))
		h = list(kho.bang["Vagabond Hoi Thoai"].values())[0]
		la("chưa có hồ sơ: chưa nối", h.get("khach"), None)
		kho.bang["Customer"] = {"KH-1": dict(khach[0], disabled=0)}
		hk.ghi_tin(_tin_wa(ma="w2"))
		la("tin sau: tự nối", h.get("khach"), "KH-1")
		kho.bang["Customer"]["KH-9"] = {"name": "KH-9", "customer_name": "Người khác", "mobile_no": "0900000777", "disabled": 0}
		h["khach"] = "KH-9"
		n = kho.dem_sql
		hk.ghi_tin(_tin_wa(ma="w3"))
		la("đã nối: giữ hồ sơ Sales chọn, không dò", (h.get("khach"), kho.dem_sql), ("KH-9", n))


@ca("v771 không tự nối theo số khách gõ trong tin (có thể là số người nhận), kênh Facebook; Zalo vẫn theo người quan tâm OA như cũ")
def _go_trong_tin():
	khach = [{"name": "KH-1", "customer_name": "Chị Thử", "mobile_no": "0900000123"}]
	_k, ds = _chay(khach, [k729._tin_vao(chu="Giao cho chị số 0900 000 123 nhé")])
	la("Facebook: chỉ ghi số, không nối", (ds[0]["sdt"], ds[0].get("khach")), ("0900000123", None))
	_k, ds = _chay(khach, [t._tin("whatsapp", "P1", "84911111222", "w9", "Vào", 0, "Giao số 0900 000 123")])
	la("WhatsApp: số trong tin không dùng để nối", ds[0].get("khach"), None)
