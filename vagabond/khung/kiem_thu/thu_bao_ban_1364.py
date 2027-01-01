"""v1364: bàn gọi món, bàn cần trợ giúp báo điện thoại người trong ca trước; nhóm Zalo chỉ báo khi chờ quá số phút của điểm.
Dữ liệu giả, không gửi tin thật."""

import datetime as dt
import json
from unittest.mock import patch

import frappe as _fr

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_goi_mon_ban_638 import BAY, Kho  # dựng nền frappe.utils cho kenh_zalo, phải nạp trước

from vagabond import bao_ban as b
from vagabond import bao_tien_quay, diem_ban, kenh_zalo, thong_bao
from vagabond import goi_mon_ban as g

MON = json.dumps([{"ma": "A", "ten": "Trà Hoa Lài", "sl": 3, "gia": 45000}, {"ma": "B", "ten": "Bánh", "sl": 1, "gia": 90000}])


def _phut(n):
	return BAY + dt.timedelta(minutes=n)


@ca("v1364 chữ: bàn đứng đầu, tiêu đề không quá 20 chữ, không số tiền, nhóm chỉ một dòng")
def _chu():
	don = {"ban": "SFN12", "mon": MON, "luc": BAY}
	la("gọi món", b.chu_may(b.MON, don, "District 1"), ("Bàn SFN12 gọi 4 món", "District 1. Nhận đơn trong 10 phút."))
	la("nhóm", b.chu_nhom(b.MON, don, "District 1", _phut(3)), "Bàn SFN12 gọi 4 món · District 1, chờ 3 phút, chưa ai nhận")
	la("nhóm báo ngay", b.chu_nhom(b.GIUP, {"ban": "5", "ly_do": "Xin tính tiền", "luc": BAY}, "District 1", BAY), "Bàn 5 xin tính tiền · District 1, chưa ai tới bàn")
	la("khách nhắn", b.chu_may(b.GIUP, {"ban": "5", "ly_do": "Việc khác", "chi_tiet": "xin ghế em bé"}, "District 1"), ("Bàn 5 cần hỗ trợ", "District 1. Khách nhắn: xin ghế em bé"))
	for ly in g.LY_DO_GOI:
		t = b.viec(b.GIUP, {"ban": "12", "ly_do": ly})
		dung("%s: có chữ riêng, vừa tiêu đề iPhone" % ly, len(t) <= 22 and (ly in b.LY_DO_NGAN or ly == "Việc khác"))


@ca("v1364 số phút: 0 là lựa chọn thật, chưa khai hay lạ thì 3; lưu Cài đặt giữ đúng; app bản cũ lưu không làm mất")
def _so_phut():
	la("đọc", [diem_ban.phut_bao_nhom(x) for x in (None, "", "la", 0, "0", 3, "5", 9, -1)], [3, 3, 3, 0, 0, 3, 5, 3, 3])
	la("chuẩn hoá điểm", [diem_ban._chuan(x)["phut_bao_nhom"] for x in ({"ma": "TCV"}, {"ma": "TCV", "phut_bao_nhom": 0})], [3, 0])
	la("app cũ không gửi ô này", diem_ban.giu_truong_rieng([{"ma": "TCV"}], [{"ma": "TCV", "phut_bao_nhom": 0}])[0]["phut_bao_nhom"], 0)
	dung("mức lớn nhất vẫn kịp nhận trước khi đơn hết hạn", max(diem_ban.PHUT_BAO_NHOM) <= g.PHUT_HET_HAN - 5)


class _He:
	"""Kho giả + đồng hồ + máy điện thoại giả."""

	def __init__(self, phut=3, may=1, nguoi=("q1@vi-du.test", "q2@vi-du.test")):
		self.kho, self.bay, self.may, self.zalo, self.dt, self.loi = Kho(), BAY, may, [], [], []
		self.diem = [{"ma": "TCV", "ten": "9 Trần Cao Vân", "ten_ngan": "District 1", "phut_bao_nhom": phut, "nhan_vien": list(nguoi)}]
		self.nguoi, self.so_hong = list(nguoi), 0

	def them(self, ten, loai=b.MON, **k):
		bang = self.kho.dong if loai == b.MON else self.kho.tg
		bang[ten] = dict({"name": ten, "diem": "TCV", "ban": "5", "trang_thai": b.LOAI[loai][1], "luc": self.bay, "bao_nhom_luc": None,
			"mon": MON, "ly_do": "Xin tính tiền", "chi_tiet": ""}, **k)

	def _get_all(self, doctype, filters=None, **k):
		loc = dict(filters)
		loc.pop("bao_nhom_luc")
		muc = loc.pop("luc")[1]
		return [r for r in self.kho.get_all(doctype, filters=loc) if not r["bao_nhom_luc"] and r["luc"] > muc]

	def _bao(self, *a, **k):
		"""Như kenh_zalo.bao với tin vào chuông app: bật dấu chuông và trả rỗng dù ghi được hay không."""
		if k.get("vet") is not None:
			k["vet"]["chuong"] = 1
		if self.so_hong:
			self.so_hong -= 1
			return []
		self.zalo.append((a, k))
		return []

	def _co(self, doctype, loc):
		return any(k["nguon"] == loc["nguon"] and k["ma_tin"] == loc["ma_tin"] for _, k in self.zalo)

	def _gui(self, u, *a, **k):
		self.dt.append((u,) + a)
		return {"gui": self.may}

	def chay(self, ham, *a, **k):
		with patch.object(_fr.db, "get_value", self.kho.get_value, create=True), patch.object(_fr.db, "set_value", self.kho.set_value, create=True), \
				patch.object(_fr.db, "commit", lambda: None, create=True), patch.object(_fr.db, "rollback", lambda: None, create=True), \
				patch.object(_fr, "get_all", self._get_all, create=True), patch.object(_fr, "log_error", lambda *x: self.loi.append(x), create=True), \
				patch.object(_fr, "get_traceback", lambda: "", create=True), patch.object(b, "now_datetime", lambda: self.bay), \
				patch.object(diem_ban, "ds", lambda *x: self.diem), patch.object(diem_ban, "theo_ma", lambda m: next((d for d in self.diem if d["ma"] == m), None)), \
				patch.object(bao_tien_quay, "_nguoi", lambda d: self.nguoi), patch.object(thong_bao, "gui", self._gui), \
				patch.object(kenh_zalo, "bao", self._bao), patch.object(_fr.db, "exists", self._co, create=True):
			return ham(*a, **k)


@ca("v1364 luồng: điện thoại từng người trong ca báo ngay, nhóm chưa có tin; đủ 3 phút chưa ai nhận thì đúng một tin; có người nhận rồi thì không tin nào")
def _luong():
	h = _He()
	h.them("TQ-1")
	h.them("GNV-1", b.GIUP)
	la("số máy", (h.chay(b.rung, b.MON, "TQ-1"), h.chay(b.rung, b.GIUP, "GNV-1")), (2, 2))
	la("đúng người, mở màn quầy", [(x[0], x[1], x[3]) for x in h.dt], [(u, t, "/ban-tai-quay") for t in ("Bàn 5 gọi 4 món", "Bàn 5 xin tính tiền") for u in h.nguoi])
	h.bay = _phut(3) - dt.timedelta(seconds=1)
	la("chưa đủ 3 phút", (h.chay(b.quet), h.zalo), (0, []))
	h.bay = _phut(3)
	la("đủ 3 phút, quét hai lần vẫn một tin mỗi việc", (h.chay(b.quet), h.chay(b.quet), len(h.zalo)), (2, 0, 2))
	la("mã tin, kiểm lại, khoá", [(k["ma_tin"], k["kiem"], k["khoa"], k["nguon"]) for _, k in h.zalo],
		[("bh_goi_mon_tai_ban", "goi_mon_cho", "goi-mon:TQ-1", "TQ-1"), ("bh_khach_can_tro_giup", "tro_giup_cho", "tro-giup:GNV-1", "GNV-1")])
	dung("một dòng, không tiền", all(x[3] == [] and not kenh_zalo.MAU_TIEN.search(x[2]) for x, _ in h.zalo))
	h = _He()
	h.them("TQ-2", trang_thai=g.TT_NHAN)
	h.bay = _phut(4)
	la("đã nhận: im", (h.chay(b.rung, b.MON, "TQ-2"), h.chay(b.quet), h.chay(b.bao_nhom, b.MON, "TQ-2"), h.dt, h.zalo), (0, 0, False, [], []))


@ca("v1364 dự phòng: không máy nào nhận được, chưa khai người, hay chọn Báo ngay thì nhóm có tin ngay; đơn hết hạn thì thôi; một đơn lỗi không chặn đơn khác")
def _du_phong():
	for ten, h in (("chưa ai bật thông báo", _He(may=0)), ("chưa khai người", _He(nguoi=())), ("chọn Báo ngay", _He(phut=0))):
		h.them("TQ-1")
		h.chay(b.rung, b.MON, "TQ-1")
		la(ten + ": có tin ngay", len(h.zalo), 1)
		h.bay = _phut(5)
		h.chay(b.quet)
		la(ten + ": không tin thứ hai", (h.chay(b.bao_nhom, b.MON, "TQ-1"), len(h.zalo)), (False, 1))
	h = _He()
	h.them("TQ-1")
	h.bay = _phut(10)
	la("hết hạn", (h.chay(b.quet), h.chay(b.rung, b.MON, "TQ-1"), h.zalo), (0, 0, []))
	h = _He()
	h.them("TQ-1", mon=None)
	h.them("TQ-2")
	h.bay = _phut(3)
	goc = b.chu_nhom
	with patch.object(b, "chu_nhom", lambda loai, r, *a: goc(loai, r, *a) if r["name"] != "TQ-1" else 1 / 0):
		la("lỗi một đơn", (h.chay(b.quet), len(h.loi), [k["nguon"] for _, k in h.zalo]), (1, 1, ["TQ-2"]))


@ca("Codex PR #1438: ghi tin hỏng một lần, kể cả tin vào chuông app, thì không coi là đã báo, lượt quét sau báo lại và chỉ một tin")
def _ghi_hong():
	for loai, ten in ((b.MON, "TQ-1"), (b.GIUP, "GNV-1")):
		h = _He(may=0)
		h.them(ten, loai)
		h.so_hong = 1
		h.chay(b.rung, loai, ten)
		la(ten + ": ghi hỏng, chưa đánh dấu", (h.zalo, h.kho._bang(b.LOAI[loai][0])[ten]["bao_nhom_luc"]), ([], None))
		h.bay = _phut(3)
		la(ten + ": quét lại đúng một tin", (h.chay(b.quet), h.chay(b.quet), len(h.zalo)), (1, 0, 1))


@ca("v1364 xếp việc: sau commit, hàng đợi ngắn; hàng đợi hỏng thì khách vẫn gọi được món")
def _xep():
	goi = []
	with patch.object(_fr, "enqueue", lambda f, **k: goi.append((f, k["queue"], k["enqueue_after_commit"], k["loai"], k["ten"])), create=True):
		b.xep(b.MON, "TQ-1")
	la("xếp", goi, [("vagabond.bao_ban.rung", "short", True, "mon", "TQ-1")])
	loi = []
	with patch.object(_fr, "enqueue", side_effect=RuntimeError, create=True), patch.object(_fr, "log_error", lambda *a: loi.append(a), create=True), patch.object(_fr, "get_traceback", lambda: "", create=True):
		b.xep(b.MON, "TQ-1")
	la("ghi lỗi, không ném", len(loi), 1)
