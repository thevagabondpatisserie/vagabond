"""v1408: bàn gọi món, bàn cần trợ giúp báo điện thoại người trong ca, quá 3 phút báo lại; KHÔNG vào nhóm Zalo.
Dữ liệu giả, không gửi tin thật."""

import datetime as dt
import json
from unittest.mock import patch

import frappe as _fr

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_goi_mon_ban_638 import BAY, Kho  # dựng nền frappe.utils cho kenh_zalo, phải nạp trước

from vagabond import bao_ban as b
from vagabond import bao_tien_quay, chuong_chat, diem_ban, kenh_zalo, thong_bao
from vagabond import goi_mon_ban as g

MON = json.dumps([{"ma": "A", "ten": "Trà Hoa Lài", "sl": 3, "gia": 45000}, {"ma": "B", "ten": "Bánh", "sl": 1, "gia": 90000}])
TN, TN2, PC, PC2 = "thungan@vi-du.test", "thungan2@vi-du.test", "phache@vi-du.test", "phache2@vi-du.test"


def _phut(n):
	return BAY + dt.timedelta(minutes=n)


@ca("v1408 chữ: bàn đứng đầu, tiêu đề vừa iPhone, không số tiền; báo lại nói rõ đã chờ mấy phút")
def _chu():
	don = {"ban": "SFN12", "mon": MON, "luc": BAY}
	la("gọi món", b.chu_may(b.MON, don, "District 1"), ("Bàn SFN12 gọi 4 món", "District 1. Nhận đơn trong 10 phút"))
	la("báo lại", b.chu_may(b.MON, don, "District 1", 3), ("Bàn SFN12 gọi 4 món", "District 1. Chờ 3 phút, chưa ai nhận"))
	khac = {"ban": "5", "ly_do": "Việc khác", "chi_tiet": "xin ghế em bé"}
	la("khách nhắn", b.chu_may(b.GIUP, khac, "District 1"), ("Bàn 5 cần hỗ trợ", "District 1. Khách nhắn: xin ghế em bé"))
	la("báo lại, khách nhắn", b.chu_may(b.GIUP, khac, "District 1", 4)[1], "District 1. Chờ 4 phút, chưa ai tới bàn. Khách nhắn: xin ghế em bé")
	for ly in g.LY_DO_GOI:
		t = b.viec(b.GIUP, {"ban": "12", "ly_do": ly})
		dung("%s: có chữ riêng, vừa tiêu đề iPhone" % ly, len(t) <= 22 and (ly in b.LY_DO_NGAN or ly == "Việc khác"))
	dung("lý do tính tiền đúng chữ của trang bàn", b.XIN_TINH_TIEN in g.LY_DO_GOI)
	dung("báo lại khi đơn vẫn còn đủ giờ để nhận", b.PHUT_NHAC <= g.PHUT_HET_HAN - 5)


class _He:
	"""Kho giả + đồng hồ + máy điện thoại giả + sổ tin thật của kenh_zalo với nhóm Zalo ĐÃ tích cả hai loại tin."""

	def __init__(self, trong_ca=(TN, PC), may=(TN, TN2, PC, PC2), khai=(TN, TN2, PC, PC2)):
		self.kho, self.bay, self.may, self.trong_ca = Kho(), BAY, set(may), set(trong_ca)
		self.so, self.dt, self.loi = [], [], []
		self.diem = [{"ma": "TCV", "quay": "TCV", "ten": "9 Trần Cao Vân", "ten_ngan": "District 1", "nhan_vien": list(khai)}]

	def them(self, ten, loai=b.MON, **k):
		bang = self.kho.dong if loai == b.MON else self.kho.tg
		bang[ten] = dict({"name": ten, "diem": "TCV", "ban": "5", "trang_thai": b.LOAI[loai][1], "luc": self.bay, "nhac_lai_luc": None,
			"mon": MON, "ly_do": "Xin tính tiền", "chi_tiet": ""}, **k)

	def _get_all(self, doctype, filters=None, **k):
		if doctype == "User":
			return list(filters["name"][1])
		loc = {(c, p): v for c, p, v in filters}
		return [r["name"] for r in self.kho.get_all(doctype, filters={"trang_thai": loc[("trang_thai", "=")]})
			if not r["nhac_lai_luc"] and loc[("luc", ">")] < r["luc"] <= loc[("luc", "<=")]]

	def _them_dong(self, tin, noi_dung, n, ten, trang_thai, an_chuong=False):
		if ten in [x["khoa"] for x in self.so]:
			return None
		self.so.append({"khoa": ten, "tt": trang_thai, "nd": noi_dung, "ma_tin": tin["ma_tin"], "nguon": tin["nguon"]})
		return ten

	def _gui(self, u, *a, **k):
		self.dt.append((u,) + a)
		return {"gui": 1 if u in self.may else 0}

	def chay(self, ham, *a, **k):
		nhom = [{"ten_nhom": "Nhóm quầy giả", "chat_id": "nhom-gia", "bat": 1, "tin_nhan": "bh_goi_mon_tai_ban,bh_khach_can_tro_giup"}]
		with patch.object(_fr.db, "get_value", self.kho.get_value, create=True), patch.object(_fr.db, "set_value", self.kho.set_value, create=True), \
				patch.object(_fr.db, "commit", lambda: None, create=True), patch.object(_fr.db, "rollback", lambda: None, create=True), \
				patch.object(_fr, "get_all", self._get_all, create=True), patch.object(_fr, "log_error", lambda *x: self.loi.append(x), create=True), \
				patch.object(_fr, "get_traceback", lambda: "", create=True), patch.object(b, "now_datetime", lambda: self.bay), \
				patch.object(_fr.utils, "now_datetime", lambda: self.bay), \
				patch.object(diem_ban, "theo_ma", lambda m: next((d for d in self.diem if d["ma"] == m), None)), \
				patch.object(chuong_chat, "_dang_lam", lambda n: self.trong_ca), patch.object(bao_tien_quay, "qua_cua", lambda u: u.startswith("thungan")), \
				patch.object(thong_bao, "gui", self._gui), patch("vagabond.lien_ket_app.goc_app", return_value="https://app.vagabond.test"), \
				patch.object(kenh_zalo, "_cac_nhom", lambda: nhom), patch.object(kenh_zalo, "_bat", lambda: True), \
				patch.object(kenh_zalo, "_them_dong", self._them_dong):
			return ham(*a, **k)

	def ai(self):
		return [(x[0], x[1], x[3]) for x in self.dt]


@ca("v1408 luồng: gọi món, xin tính tiền báo thu ngân trong ca, mở màn quầy; xin nước báo cả ca; quá 3 phút báo lại cả ca đúng một lần; đã nhận thì im")
def _luong():
	h = _He()
	h.them("TQ-1")
	h.them("GNV-1", b.GIUP)
	h.them("GNV-2", b.GIUP, ly_do="Xin thêm nước lọc, đá")
	la("số máy", [h.chay(b.rung, l, t) for l, t in ((b.MON, "TQ-1"), (b.GIUP, "GNV-1"), (b.GIUP, "GNV-2"))], [1, 1, 2])
	la("đúng người, đúng màn", h.ai(), [(TN, "Bàn 5 gọi 4 món", "/ban-tai-quay"), (TN, "Bàn 5 xin tính tiền", "/ban-tai-quay"),
		(TN, "Bàn 5 xin nước, đá", "/bep"), (PC, "Bàn 5 xin nước, đá", "/bep")])
	h.dt = []
	h.bay = _phut(3) - dt.timedelta(seconds=1)
	la("chưa đủ 3 phút", (h.chay(b.quet), h.dt), (0, []))
	h.bay = _phut(3)
	la("đủ 3 phút: mỗi việc một lần", (h.chay(b.quet), h.chay(b.quet)), (3, 0))
	la("cả ca, người không đứng quầy không bị đưa vào màn bị chặn", h.ai()[:2], [(TN, "Bàn 5 gọi 4 món", "/ban-tai-quay"), (PC, "Bàn 5 gọi 4 món", "/bep")])
	la("mỗi người một lần mỗi việc", len(h.dt), 6)
	la("gọi thẳng lần nữa cũng thôi", h.chay(b.nhac, b.MON, "TQ-1"), False)
	h = _He()
	h.them("TQ-2", trang_thai=g.TT_NHAN)
	h.bay = _phut(4)
	la("đã nhận: im", (h.chay(b.rung, b.MON, "TQ-2"), h.chay(b.quet), h.chay(b.nhac, b.MON, "TQ-2"), h.dt, h.so), (0, 0, False, [], []))
	h = _He()
	h.them("TQ-3")
	h.bay = _phut(10)
	la("hết hạn: im", (h.chay(b.quet), h.chay(b.rung, b.MON, "TQ-3"), h.dt), (0, 0, []))


@ca("v1408 CỔNG CHẶN: nhóm Zalo đã tích cả hai loại tin cũng không nhận dòng nào, kể cả không máy nào báo được và quá 3 phút; chuông app có đúng một dòng mỗi việc")
def _khong_zalo():
	for ten, h in (("bình thường", _He()), ("không máy nào nhận", _He(may=())), ("điểm chưa khai người", _He(khai=()))):
		h.them("TQ-1")
		h.them("GNV-1", b.GIUP, chi_tiet="xin ghế")
		h.chay(b.rung, b.MON, "TQ-1")
		h.chay(b.rung, b.GIUP, "GNV-1")
		h.bay = _phut(3)
		la(ten + ": nhắc", h.chay(b.quet), 2)
		la(ten + ": sổ tin", [(x["tt"], x["ma_tin"], x["nguon"]) for x in h.so],
			[(kenh_zalo.TRONG_APP, "bh_goi_mon_tai_ban", "TQ-1"), (kenh_zalo.TRONG_APP, "bh_khach_can_tro_giup", "GNV-1")])
		dung(ten + ": không tiền, có bàn, có đường mở", all("Bàn 5" in x["nd"] and "https://app.vagabond.test/ban-tai-quay" in x["nd"] and not kenh_zalo.MAU_TIEN.search(x["nd"]) for x in h.so))
		la(ten + ": không lỗi", h.loi, [])
	h = _He()
	h.chay(kenh_zalo.bao, "viec", "ban_hang", "Tin khác", ma_tin="bh_goi_mon_tai_ban", khoa="doi-chung")
	la("đối chứng: nhóm giả đúng là đang nhận loại tin này", [x["tt"] for x in h.so], [kenh_zalo.CHO_GUI])
	h = _He()
	h.them("TQ-1")
	h.bay = _phut(3)
	h.chay(b.quet)
	la("việc nền mất thì nhịp quét vẫn ghi chuông app", len(h.so), 1)


@ca("v1408 chọn người: ca không có thu ngân thì báo người trong ca, không gọi thu ngân đang nghỉ; thu ngân chưa bật thông báo thì báo người còn lại; tiền chuyển khoản cùng luật")
def _nguoi():
	h = _He(trong_ca=(PC,))
	h.them("TQ-1")
	la("không có thu ngân trong ca", (h.chay(b.rung, b.MON, "TQ-1"), h.ai()), (1, [(PC, "Bàn 5 gọi 4 món", "/bep")]))
	h = _He(may=(PC,))
	h.them("TQ-1")
	la("máy thu ngân không nhận", (h.chay(b.rung, b.MON, "TQ-1"), [x[0] for x in h.dt]), (1, [TN, PC]))
	h = _He(trong_ca=())
	la("không ai trong ca: thu ngân của điểm", h.chay(bao_tien_quay._nguoi, h.diem[0]), [TN, TN2])
	la("điểm không có quầy giữ nguyên", _He().chay(bao_tien_quay._nguoi, {"ma": "X", "quay": "", "nhan_vien": [TN, PC]}), [TN, PC])


@ca("v1408: một đơn lỗi không chặn đơn khác")
def _loi_le():
	h = _He()
	h.them("TQ-1")
	h.them("TQ-2")
	h.bay = _phut(3)
	goc = b.viec
	with patch.object(b, "viec", lambda loai, r: goc(loai, r) if r["name"] != "TQ-1" else 1 / 0):
		la("lỗi một đơn", (h.chay(b.quet), len(h.loi), [x["nguon"] for x in h.so]), (1, 1, ["TQ-2"]))


@ca("v1408 xếp việc (Codex PR #1438): chưa commit thì chưa xếp; hàng đợi hỏng lúc chạy sau commit thì ghi lỗi, không ném ra cho khách")
def _xep():
	for hong in (False, True):
		cho, goi, loi = [], [], []

		def enqueue(f, **k):
			if k.get("enqueue_after_commit"):  # như Frappe: chỉ đăng ký, lỗi ném ra lúc commit
				return cho.append(lambda: enqueue(f, **dict(k, enqueue_after_commit=False)))
			if hong:
				raise RuntimeError("hàng đợi hỏng")
			goi.append((f, k["queue"], k["loai"], k["ten"]))

		with patch.object(_fr.db, "after_commit", type("Cho", (), {"add": staticmethod(cho.append)}), create=True), patch.object(_fr, "enqueue", enqueue, create=True), \
				patch.object(_fr, "log_error", lambda *a: loi.append(a), create=True), patch.object(_fr, "get_traceback", lambda: "", create=True):
			b.xep(b.MON, "TQ-1")
			la("chưa commit", (len(cho), goi), (1, []))
			for viec in cho:
				viec()
		la("sau commit, hàng đợi hỏng=%s" % hong, (goi, len(loi)), ([], 1) if hong else ([("vagabond.bao_ban.rung", "short", "mon", "TQ-1")], 0))
