# -*- coding: utf-8 -*-
"""v771 Chat tư vấn khách tự nối hồ sơ khi trùng số (anh Việt 10/12/2026).

Kênh cho biết chắc số của người nhắn (WhatsApp) và ĐÚNG MỘT hồ sơ khách trùng
số thì máy tự nối; hai hồ sơ trở lên thì để Sales chọn; số khách gõ trong tin
(có thể là số người nhận) không tự nối. Chạy THẬT ghi_tin với kho giả của v729.
Dữ liệu giả cùng dạng.
"""

import re
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_hop_thu_729 as k729

from vagabond import hop_thu_thuan as t  # noqa: E402

CD = dict(k729.CD_BAT, wa_nhan=1)
GOP = ("Khách lẻ", "Khách lẻ Online", "Khách bán lẻ")


class KhoKhach(k729.Kho):
	"""Kho v729 thêm bảng Customer; sql chỉ trả lời câu dò khách theo số."""

	def __init__(self, khach, cd=None):
		super().__init__(cd)
		self.bang["Customer"] = {x["name"]: dict(x, disabled=x.get("disabled", 0)) for x in khach}
		self.dem_sql = 0
		self.khoa = []

	def sql(self, cau, ts=(), **k):
		if "tabVagabond Hoi Thoai" in cau and "for update" in cau:
			self.khoa.append(ts[0])
			r = self.bang["Vagabond Hoi Thoai"].get(ts[0])
			if r is None:
				return []
			if k.get("as_dict"):
				return [k729.Doi({"khach": r.get("khach"), "khong_tu_noi": r.get("khong_tu_noi")})]
			return [(r["name"],)]
		if "tabCustomer" not in cau:
			return []
		self.dem_sql += 1
		if len(ts) == 2:  # câu cũ trước Codex #710: đuôi số trên chuỗi gốc, giới hạn trước khi loại khách gộp
			duoi, gioi_han = ts[0].lstrip("%"), ts[1]
			hop = [r for r in self.bang["Customer"].values() if str(r.get("mobile_no") or "").endswith(duoi)]
		else:  # câu mới: bỏ ký tự trang trí của số, khớp đúng một trong các dạng, loại khách gộp TRONG câu
			gop, dang, gioi_han = ts
			# Bỏ đúng những ký tự câu SQL thật bỏ (đọc từ các replace(.., 'x', '') trong câu).
			bo = {ord(c): None for c in re.findall(r", '(.)', ''\)", cau)}
			hop = [r for r in self.bang["Customer"].values() if r["name"] not in gop
				and str(r.get("mobile_no") or "").translate(bo) in dang]
		ds = [k729.Doi({"name": r["name"], "customer_name": r["customer_name"]}) for r in hop if not r["disabled"]]
		return ds[:gioi_han]


def _gia_kh():
	"""khach_hang nạp ban_hang (cần requests, CI không có): thay cả mô đun ở
	sys.modules; tu_noi_theo_sdt nạp nó trong thân hàm nên vậy là đủ."""
	gia = types.ModuleType("vagabond.khach_hang")
	gia.la_khach_gop = lambda m: (not m) or m in GOP
	gia.ds_khach_gop = lambda: list(GOP)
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


@ca("v771 Codex #710: hai hồ sơ cùng số nhưng viết khác (có dấu cách, chấm, +84) vẫn tính là hai, không tự nối; số khác chỉ trùng đuôi không tính")
def _viet_khac():
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900000777"},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "0900 000 777"}], [_tin_wa()])
	la("dấu cách: không nối", ds[0].get("khach"), None)
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900.000.777"},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "+84 900-000-777"}], [_tin_wa()])
	la("dấu chấm, +84: không nối", ds[0].get("khach"), None)
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900 000 777"}], [_tin_wa()])
	la("một hồ sơ viết có dấu cách: vẫn tự nối", ds[0].get("khach"), "KH-1")
	_k, ds = _chay([{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900000777"},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "1900000777"}], [_tin_wa()])
	la("số khác chỉ trùng đuôi: không tính, vẫn nối KH-1", ds[0].get("khach"), "KH-1")


@ca("v771 Codex #710: khách gộp của quầy cùng số không chiếm chỗ trong giới hạn dò; còn hai hồ sơ thật thì không tự nối")
def _gop_chiem_cho():
	khach = [{"name": g, "customer_name": g, "mobile_no": "0900000777"} for g in GOP] + [
		{"name": "KH-1", "customer_name": "Chị A", "mobile_no": "0900000777"},
		{"name": "KH-2", "customer_name": "Chị B", "mobile_no": "0900000777"}]
	_k, ds = _chay(khach, [_tin_wa()])
	la("ba khách gộp + hai hồ sơ thật: không nối", ds[0].get("khach"), None)
	_k, ds = _chay(khach[:4], [_tin_wa()])
	la("ba khách gộp + một hồ sơ thật: nối hồ sơ thật", ds[0].get("khach"), "KH-1")


@ca("v771 Codex #710 (rà người): Sales bấm Bỏ nối thì tin WhatsApp sau KHÔNG tự nối lại; Sales nối tay đúng hồ sơ thì giữ; đọc cờ sau khoá dòng")
def _bo_noi():
	khach = [{"name": "KH-1", "customer_name": "Chị Thử", "mobile_no": "0900000777"},
		{"name": "KH-5", "customer_name": "Chị Đúng", "mobile_no": "0911000555"}]
	kho = KhoKhach(khach, CD)
	with k729.Moi(kho) as hk, _gia_kh():
		hk.ghi_tin(_tin_wa(ma="w1"))
		h = list(kho.bang["Vagabond Hoi Thoai"].values())[0]
		la("tin đầu: tự nối", h.get("khach"), "KH-1")
		hk.bo_noi_khach(ht=h["name"])
		la("bỏ nối: hết khách, bật cờ chặn", (h.get("khach"), h.get("khong_tu_noi")), (None, 1))
		hk.ghi_tin(_tin_wa(ma="w2"))
		la("tin sau bỏ nối: không tự nối lại", h.get("khach"), None)
		hk.noi_khach(ht=h["name"], khach="KH-5")
		la("Sales nối tay: đúng hồ sơ, gỡ cờ", (h.get("khach"), h.get("khong_tu_noi")), ("KH-5", 0))
		hk.ghi_tin(_tin_wa(ma="w3"))
		la("tin sau nối tay: giữ hồ sơ Sales chọn", h.get("khach"), "KH-5")
		dung("tự nối đọc cờ sau khoá dòng", h["name"] in kho.khoa)


@ca("v771 Codex #710 THUẦN duoc_tu_noi: chưa có khách và chưa bỏ nối mới tự nối; không có dòng thì không")
def _duoc():
	la("mới", t.duoc_tu_noi({"khach": None, "khong_tu_noi": 0}), True)
	la("đã có khách", t.duoc_tu_noi({"khach": "KH-1", "khong_tu_noi": 0}), False)
	la("Sales đã bỏ nối", t.duoc_tu_noi({"khach": None, "khong_tu_noi": 1}), False)
	la("cờ None (dòng cũ trước bản này)", t.duoc_tu_noi({"khach": "", "khong_tu_noi": None}), True)
	la("không có dòng", t.duoc_tu_noi(None), False)
