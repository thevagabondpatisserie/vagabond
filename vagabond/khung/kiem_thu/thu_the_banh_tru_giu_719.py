# -*- coding: utf-8 -*-
"""v719 (Sales báo 04/12/2026, giám đốc chốt hướng B): thẻ bánh trên web trừ cùng
các đơn web đang giữ như bước gửi đơn; đơn web đi theo đúng đơn Pancake của nó
(huỷ, xoá: Đã huỷ và nhả bánh; sửa món, dời ngày: chỗ giữ đổi theo).

Tái hiện đúng ca Sales báo: Obon 10cm ngày 06/12 thẻ ghi còn 1, bấm gửi đơn bị
chặn vì bánh cuối đã có đơn web giữ. Các ca chạy hàm THẬT, chỉ thay tầng Frappe.
"""
import datetime
import json
import types
from unittest.mock import patch

import frappe

from vagabond import doi_chieu_don_web as dc
from vagabond import giu_ton_web as g
from vagabond import kiem_banh as kb
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_len_web_606 import NGAY, _chay, _dong

D = types.SimpleNamespace
MA = "BAWC00089"
NAY = datetime.date(2026, 12, 4)


def _don(ngay, dong, da_dem=False, ngay_nguon=None, ten="DW-1", pid="P1", rf=None):
	b = {"dong": dong, "da_dem": da_dem}
	if ngay_nguon:
		b["ngay_nguon"] = ngay_nguon
	snap = {g.O: b} if dong else {}
	if rf:
		snap[g.O_RF] = rf
	return D(name=ten, ngay_nhan=ngay, pancake_id=pid, snapshot=json.dumps(snap))


@ca("v719 phép chung gop_giu, giu_cho_ngay: đơn chưa đếm cộng theo ngày nguồn; đơn đã đếm không trừ lần hai; ngày kia và ngày thứ ba trừ đơn của cả ba ngày tới")
def _phep_chung():
	rows = [_don("2026-12-05 10:00:00", {"A": 1}), _don("2026-12-06", {"A": 2, "B": 1}, ten="DW-2"),
		_don("2026-12-06", {"A": 5}, da_dem=True, ten="DW-3"), _don("2026-12-08", {"A": 7}, ten="DW-4"),
		_don("2026-12-05", {"A": 1}, ngay_nguon="2026-12-07", ten="DW-5"), D(name="DW-6", ngay_nhan="2026-12-06", pancake_id="", snapshot="{}"),
		_don("2026-12-04", {"A": 3}, ten="DW-7")]
	theo = g.gop_giu(rows)
	la("theo ngày nguồn, bỏ đơn đã đếm", theo, {"2026-12-05": {"A": 1}, "2026-12-06": {"A": 2, "B": 1}, "2026-12-08": {"A": 7},
		"2026-12-07": {"A": 1}, "2026-12-04": {"A": 3}})
	la("hôm nay: đúng ngày", g.giu_cho_ngay(theo, NAY, NAY), {"A": 3})
	la("ngày mai: đúng ngày", g.giu_cho_ngay(theo, NAY + datetime.timedelta(days=1), NAY), {"A": 1})
	for i in (2, 3):
		la("ngày +%d: cả ba ngày tới, không gồm hôm nay và ngày thứ tư" % i, g.giu_cho_ngay(theo, NAY + datetime.timedelta(days=i), NAY), {"A": 4, "B": 1})
	la("trừ, không chặn ở 0", g.tru_giu({"A": 3, "B": 1, "C": 2}, {"A": 4, "B": 1}), {"A": -1, "B": 0, "C": 2})
	la("rỗng", (g.gop_giu(None), g.giu_cho_ngay(None, NAY, NAY)), ({}, {}))


@ca("v719 con_dat_truoc_mai, con_sau_giu: trừ sau khi cộng dòng; hết thì mã rời bảng; một mã nhiều dòng trừ dần")
def _phep_the():
	dong = [D(ma_hang="A", co_the_ban=3), D(ma_hang="A", co_the_ban=1), D(ma_hang="B", co_the_ban=1), D(ma_hang="C", co_the_ban=2)]
	la("ngày mai", kb.con_dat_truoc_mai(dong, giu={"A": 3, "B": 1, "Z": 9}), {"A": 1, "C": 2})
	la("không truyền giữ: như trước v719", kb.con_dat_truoc_mai(dong), {"A": 4, "B": 1, "C": 2})
	la("hôm nay từng dòng", kb.con_sau_giu(dong, {"A": 3, "B": 5}), [0, 1, 0, 2])
	la("không giữ gì", kb.con_sau_giu(dong, {}), [3, 1, 1, 2])
	la("dòng âm coi là 0", kb.con_sau_giu([D(ma_hang="A", co_the_ban=-2)], {"A": 1}), [0])


def _so_the(kq):
	return [(s["ma"], s["con_mai"], s["con_xa"]) for gr in kq["nhom"] for s in gr["sizes"]]


@ca("v719 tái hiện Sales 04/12 (Obon ngày kia): BTP sẵn còn 1, một đơn web đang giữ 1; trước bản sửa thẻ ghi còn 1, nay thẻ hết và bước gửi đơn cùng chặn")
def _tai_hien():
	decor = [_dong(ma_hang=MA, ten_banh="Very Berry", so_btp=1, so_decor=0, hinh="", so_refill=0, refill_tu=None, refill_den=None)]
	mai = [_dong(ma_hang=MA, ten_banh="Very Berry", co_the_ban=2, hinh="")]
	kia = (NGAY + datetime.timedelta(days=2)).isoformat()
	ngay_mai = (NGAY + datetime.timedelta(days=1)).isoformat()
	giu = {"v": {}}
	with patch.object(kb, "_giu_web_chua_dem", lambda ngay: giu["v"]):
		la("chưa ai giữ: ngày mai 2, ngày kia 1", _so_the(_chay(kb._dat_truoc_theo_decor, decor=decor, kiem_mai=mai)), [(MA, 2, 1)])
		giu["v"] = g.gop_giu([_don(kia, {MA: 1})])
		la("đơn web ngày kia giữ bánh cuối: ngày kia hết ngay trên thẻ, ngày mai còn 2", _so_the(_chay(kb._dat_truoc_theo_decor, decor=decor, kiem_mai=mai)), [(MA, 2, 0)])
		giu["v"] = g.gop_giu([_don(kia, {MA: 1}, da_dem=True)])
		la("nhịp đếm đã tính đơn đó: không trừ lần hai", _so_the(_chay(kb._dat_truoc_theo_decor, decor=decor, kiem_mai=mai)), [(MA, 2, 1)])
		giu["v"] = g.gop_giu([_don(ngay_mai, {MA: 2}), _don(kia, {MA: 1}, ten="DW-2")])
		la("ngày mai và ngày kia đều hết: cỡ bánh rời tab", _chay(kb._dat_truoc_theo_decor, decor=decor, kiem_mai=mai)["nhom"], [])
	# Bước gửi đơn dùng CÙNG phép: cùng dữ liệu thì cùng chặn.
	don = [_don(kia, {MA: 1})]

	def sql(q, args=None, **kw):
		if "tabSingles" in q:
			return [("pancake_shop_id",)]
		if "tabKiem Banh Dong" in q:
			return []
		if "tabBTP Banh O Dong" in q:
			return [D(ma_hang=MA, ten_banh="Very Berry", so_btp=1, so_decor=0, decor_da_lam=0, so_refill=0, refill_tu=None, refill_den=None, refill_dot=None)]
		if "tabVagabond Don Web" in q:
			return don
		raise AssertionError(q)
	with patch.object(g, "frappe", D(db=D(sql=sql))), patch.object(g, "hom_nay", lambda: NGAY):
		nhac, _giu = g.kiem_va_giu([{"variation_id": MA, "quantity": 1}], kia)
		dung("bước gửi đơn chặn, cùng số 0 với thẻ", bool(nhac) and "chỉ còn 0 cái" in nhac[0])
		la("chua_dem đọc không khoá, cùng kết quả gop_giu", g.chua_dem(NGAY), {kia: {MA: 1}})


@ca("v719 tab Có sẵn hôm nay: thẻ trừ đơn web hôm nay đang giữ; hết thì bánh rời tab")
def _hom_nay():
	nay = [_dong(ma_hang=MA, ten_banh="Very Berry", co_the_ban=2, hinh="")]
	giu = {"v": {}}
	with patch.object(kb, "_giu_web_chua_dem", lambda ngay: giu["v"]), patch.object(kb, "_web_chi_hien", lambda: None), \
			patch.object(kb, "_mon_dac_biet", lambda: []), patch.object(kb, "_anh_noi_dung_web", lambda ds: [dict(x, anh="a") for x in ds]), \
			patch.object(kb, "chon_anh", lambda *a, **k: ("a",)):
		kq = _chay(kb._co_the_ban_hom_nay_tinh, kiem_hom_nay=nay)
		la("chưa ai giữ", (kq["banh"], [m["con"] for m in kq["mon"]]), ({MA: 2}, [2]))
		giu["v"] = {NGAY.isoformat(): {MA: 1}}
		kq = _chay(kb._co_the_ban_hom_nay_tinh, kiem_hom_nay=nay)
		la("một đơn web giữ 1", (kq["banh"], [m["con"] for m in kq["mon"]], [s["con"] for gr in kq["nhom"] for s in gr["sizes"]]), ({MA: 1}, [1], [1]))
		giu["v"] = {NGAY.isoformat(): {MA: 2}}
		la("giữ hết: rời tab", _chay(kb._co_the_ban_hom_nay_tinh, kiem_hom_nay=nay)["banh"], {})
		giu["v"] = {(NGAY + datetime.timedelta(days=1)).isoformat(): {MA: 2}}
		la("đơn web ngày mai không trừ vào hôm nay", _chay(kb._co_the_ban_hom_nay_tinh, kiem_hom_nay=nay)["banh"], {MA: 2})


@ca("v719 đọc chỗ giữ hỏng thì thẻ hiện số của phiếu như trước, không làm sập trang đặt bánh")
def _doc_hong():
	def no(*a, **k):
		raise RuntimeError("mất kết nối")
	ghi = []
	with patch.object(g, "chua_dem", no), patch.object(frappe, "logger", lambda *a, **k: D(error=ghi.append), create=True):
		la("trả rỗng", kb._giu_web_chua_dem(NGAY), {})
	la("có ghi lại một dòng", len(ghi), 1)


# ------------------------------------------------------------- đối chiếu theo đúng đơn Pancake

def _pc(pid="P1", status=1, ngay="2026-12-06T03:00:00", **hang):
	return {"id": pid, "status": status, "estimate_delivery_date": ngay,
		"items": [{"variation_info": {"display_id": m}, "quantity": n} for m, n in hang.items()]}


@ca("v719 ket_luan, hang_cua_don: đúng mã đơn mới kết luận; trạng thái 6 huỷ, 7 xoá là huỷ; cộng dòng cùng mã")
def _ket_luan():
	la("đơn còn", dc.ket_luan(_pc(A=1), "P1"), "con")
	la("huỷ, xoá", [dc.ket_luan(_pc(status=s), "P1") for s in (6, 7)], ["huy", "huy"])
	la("khác mã đơn, thiếu đơn, đơn web chưa có mã: bỏ qua", [dc.ket_luan(_pc(pid="P2", status=7), "P1"), dc.ket_luan(None, "P1"), dc.ket_luan(_pc(status=7), "")],
		["bo_qua"] * 3)
	don = {"items": [{"variation_info": {"display_id": "A"}, "quantity": 1}, {"variation_id": "A", "quantity": 2}, {"variation_info": {}, "quantity": 9},
		{"variation_info": {"display_id": "B"}, "quantity": 1}]}
	la("cộng dòng cùng mã, bỏ dòng không mã", dc.hang_cua_don(don), {"A": 3, "B": 1})


@ca("v719 giu_theo_pancake: sửa số, bỏ món, dời ngày, chuyển giữa phiếu và mẻ refill; không đổi thì giữ nguyên từng chữ")
def _giu_theo_pancake():
	n6, n7, n10 = datetime.date(2026, 12, 6), datetime.date(2026, 12, 7), datetime.date(2026, 12, 10)
	khong_rf = lambda ma, ng: False
	cu = {"dong": {"A": 1, "B": 2}, "da_dem": True}
	la("không đổi gì: trả nguyên khối cũ, không ghi", dc.giu_theo_pancake(cu, None, "2026-12-06 10:00:00", {"A": 1, "B": 2, "NEN": 3}, n6, NAY, khong_rf), (cu, None, False))
	la("sửa số, bỏ một món; cùng ngày thì giữ dấu đã đếm; món Sales thêm tay (C) không vào chỗ giữ",
		dc.giu_theo_pancake(cu, None, "2026-12-06", {"A": 3, "C": 1}, n6, NAY, khong_rf), ({"dong": {"A": 3}, "da_dem": True, "ngay_nguon": "2026-12-06"}, None, True))
	la("dời ngày: sang ngày mới, coi như chưa đếm", dc.giu_theo_pancake(cu, None, "2026-12-06", {"A": 1, "B": 2}, n7, NAY, khong_rf),
		({"dong": {"A": 1, "B": 2}, "da_dem": False, "ngay_nguon": "2026-12-07"}, None, True))
	la("bỏ hết bánh khỏi đơn: không còn giữ", dc.giu_theo_pancake(cu, None, "2026-12-06", {"NEN": 1}, n6, NAY, khong_rf), (None, None, True))
	la("ngày nguồn đã ghi thắng ngày nhận", dc.giu_theo_pancake({"dong": {"A": 1}, "da_dem": False, "ngay_nguon": "2026-12-07"}, None, "2026-12-06", {"A": 1}, n7, NAY, khong_rf)[2], False)
	la("Pancake không có ngày giao: giữ ngày cũ, vẫn theo số món", dc.giu_theo_pancake(cu, None, "2026-12-06", {"A": 2, "B": 2}, None, NAY, khong_rf),
		({"dong": {"A": 2, "B": 2}, "da_dem": True, "ngay_nguon": "2026-12-06"}, None, True))
	la_rf = lambda ma, ng: ma == "A" and ng == n10
	la("dời sang ngày thuộc mẻ refill: mã đó giữ theo mẻ, mã khác giữ theo phiếu", dc.giu_theo_pancake(cu, None, "2026-12-06", {"A": 1, "B": 2}, n10, NAY, la_rf),
		({"dong": {"B": 2}, "da_dem": False, "ngay_nguon": "2026-12-10"}, {"dong": {"A": 1}, "ngay": "2026-12-10"}, True))
	rf = {"dong": {"A": 2}, "ngay": "2026-12-10"}
	la("đơn giữ theo mẻ không đổi", dc.giu_theo_pancake(None, rf, "2026-12-10", {"A": 2}, n10, NAY, la_rf), (rf, None, False)[::-1] and (None, rf, False))
	la("đơn giữ theo mẻ dời về ngày thường: sang giữ theo phiếu", dc.giu_theo_pancake(None, rf, "2026-12-10", {"A": 2}, n6, NAY, la_rf),
		({"dong": {"A": 2}, "da_dem": False, "ngay_nguon": "2026-12-06"}, None, True))
	# v720 (Codex #658 vòng 3): dời ngày đúng lúc chưa đếm được mẻ thì hoãn cả đơn, không ghi ngày mới.
	la("chưa đếm được mẻ (la_refill None), đơn dời ngày: hoãn, không ghi gì", dc.giu_theo_pancake(cu, rf_c := {"dong": {"R": 1}, "ngay": "2026-12-06"}, "2026-12-06", {"A": 1, "B": 2, "R": 3}, n7, NAY, None),
		(cu, rf_c, None))
	la("chưa đếm được mẻ, cùng ngày, đổi số: vẫn đổi, mã ở khối cũ", dc.giu_theo_pancake(cu, rf_c, "2026-12-06", {"A": 1, "B": 2, "R": 3}, n6, NAY, None),
		({"dong": {"A": 1, "B": 2}, "da_dem": True, "ngay_nguon": "2026-12-06"}, {"dong": {"R": 3}, "ngay": "2026-12-06"}, True))
	dung("rf_c không bị sửa tại chỗ", rf_c == {"dong": {"R": 1}, "ngay": "2026-12-06"} and cu == {"dong": {"A": 1, "B": 2}, "da_dem": True})
	la("đơn không giữ gì: không tạo chỗ giữ mới", dc.giu_theo_pancake(None, None, "2026-12-06", {"A": 5}, n6, NAY, khong_rf), (None, None, False))
	la("ngày mẻ không sau hôm nay thì giữ theo phiếu", dc.giu_theo_pancake(cu, None, "2026-12-06", {"A": 1, "B": 2}, NAY, NAY, lambda ma, ng: True)[1], None)


@ca("v719 khoang_keo: có mốc thì lùi 10 phút; chưa có mốc, mốc ở tương lai hay quá 3 ngày thì nhìn lại 3 ngày")
def _khoang():
	b = 1_800_000_000
	la("có mốc", dc.khoang_keo(b - 300, b), (b - 900, b + 60))
	la("chưa có mốc", dc.khoang_keo(None, b), (b - 3 * 86400, b + 60))
	la("mốc quá cũ", dc.khoang_keo(b - 4 * 86400, b), (b - 3 * 86400, b + 60))
	la("mốc ở tương lai", dc.khoang_keo(b + 999, b), (b - 3 * 86400, b + 60))


class _He(object):
	"""Frappe giả cho ap_dung, doi_chieu: một bảng đơn web trong bộ nhớ, ghi lại mọi lần ghi."""

	def __init__(self, don):
		self.don = {d.name: d for d in don}
		self.ghi, self.luu, self.khoa, self.so_commit, self.so_rollback, self.loi = [], [], 0, 0, 0, []
		self.db = self
		self.flags = D()

	def sql(self, q, args=None, **kw):
		if "tabSingles" in q:
			self.khoa += 1
			return [("pancake_shop_id",)]
		if "tabVagabond Don Web" in q and "for update" in q:
			d = self.don.get(args[0])
			return [d] if d else []
		raise AssertionError(q)

	def commit(self):
		self.so_commit += 1

	def rollback(self):
		self.so_rollback += 1

	def set_value(self, dt, ten, gt, **kw):
		self.ghi.append((ten, dict(gt)))
		for k, v in gt.items():
			setattr(self.don[ten], k, v)

	def get_doc(self, dt, ten):
		d = self.don[ten]
		he = self

		class Doc(object):
			flags = D()

			def save(s, ignore_permissions=False):
				d.trang_thai, d.ly_do = s.trang_thai, s.ly_do
				he.luu.append((ten, s.trang_thai, s.ly_do, ignore_permissions, bool(s.flags.ignore_permissions)))
		x = Doc()
		x.trang_thai, x.ly_do = d.trang_thai, ""
		return x

	def get_all(self, dt, filters=None, fields=None, **kw):
		ids, tt = set(filters["pancake_id"][1]), set(filters["trang_thai"][1])
		chi = set(filters["name"][1]) if "name" in filters else None
		return [D(name=d.name, pancake_id=d.pancake_id) for d in self.don.values()
			if d.pancake_id in ids and d.trang_thai in tt and (chi is None or d.name in chi)]

	def log_error(self, title=None, message=None):
		self.loi.append(title)

	def get_traceback(self):
		return "tb"


def _dw(ten, pid, tt="Da nhan", **k):
	d = _don(k.pop("ngay", "2026-12-06 10:00:00"), k.pop("dong", {"A": 1}), ten=ten, pid=pid, **k)
	d.trang_thai, d.ly_do = tt, ""
	return d


def _chay_dc(he, ham):
	with patch.object(dc, "frappe", he), patch.object(g, "frappe", he), patch.object(dc, "_la_refill", lambda nay: (lambda ma, ng: False)):
		return ham()


@ca("v719 hướng B: Pancake huỷ hoặc xoá đơn thì đơn web chuyển Đã huỷ (máy ghi, có lý do); đơn Đã ghi sổ không đổi trạng thái, chỉ nhả chỗ giữ")
def _huy():
	he = _He([_dw("DW-1", "P1"), _dw("DW-2", "P2", tt="Da ghi so"), _dw("DW-3", "P3", tt="Da huy"), _dw("DW-4", "P4", tt="Cho doi soat")])
	dons = [_pc("P1", 7, A=1), _pc("P2", 6, A=1), _pc("P3", 7, A=1), _pc("P4", 6, A=1), _pc("P9", 7, A=1)]
	kq = _chay_dc(he, lambda: dc.doi_chieu(dons, NAY))
	la("kết quả", kq, {"huy": 2, "nha": 1, "doi": 0, "hoan": 0, "loi": 0})
	la("đơn web Đã huỷ do máy, kèm lý do", he.luu, [("DW-1", "Da huy", dc.LY_DO_HUY, True, True), ("DW-4", "Da huy", dc.LY_DO_HUY, True, True)])
	la("đơn Đã ghi sổ giữ trạng thái, mất chỗ giữ và ngày nguồn", (he.don["DW-2"].trang_thai, json.loads(he.don["DW-2"].snapshot), getattr(he.don["DW-2"], g.O_NGAY)),
		("Da ghi so", {}, None))
	la("đơn đã huỷ sẵn không đụng", he.don["DW-3"].trang_thai, "Da huy")
	dung("mỗi đơn đọc lại dưới khoá chung và một commit riêng", he.khoa == 3 and he.so_commit == 3)
	kq = _chay_dc(he, lambda: dc.doi_chieu(dons, NAY))
	la("chạy lại không đổi gì thêm", (kq, len(he.luu)), ({"huy": 0, "nha": 0, "doi": 0, "hoan": 0, "loi": 0}, 2))


@ca("v719 sửa món, dời ngày bên Pancake: chỗ giữ và cột ngày nguồn đổi theo; đơn không đổi thì không ghi; chỉ xét bản ghi được chỉ định")
def _doi():
	he = _He([_dw("DW-1", "P1", dong={"A": 1, "B": 1}), _dw("DW-2", "P2", dong={"A": 2}, da_dem=True), _dw("DW-3", "P3", dong={"A": 1})])
	dons = [_pc("P1", 1, "2026-12-07T03:00:00", A=3), _pc("P2", 1, "2026-12-06T03:00:00", A=2), _pc("P3", 1, "2026-12-05T17:00:00", A=1)]
	kq = _chay_dc(he, lambda: dc.doi_chieu(dons, NAY, chi_don=["DW-1", "DW-2"]))
	la("chỉ DW-1 đổi", kq, {"huy": 0, "nha": 0, "doi": 1, "hoan": 0, "loi": 0})
	la("giữ theo món và ngày mới, chưa đếm", json.loads(he.don["DW-1"].snapshot)[g.O], {"dong": {"A": 3}, "da_dem": False, "ngay_nguon": "2026-12-07"})
	la("cột ngày nguồn có chỉ mục đổi theo", getattr(he.don["DW-1"], g.O_NGAY), "2026-12-07")
	la("một lần ghi", [t for t, _ in he.ghi], ["DW-1"])
	la("thẻ ngày 06/12 thôi trừ đơn đã dời, ngày 07/12 trừ 3", g.gop_giu(he.don.values()), {"2026-12-07": {"A": 3}, "2026-12-06": {"A": 1}})
	dung("giờ UTC 17:00 hôm 05/12 là ngày 06/12 giờ Việt Nam: DW-3 không bị coi là dời ngày",
		_chay_dc(he, lambda: dc.doi_chieu(dons, NAY, chi_don=["DW-3"])) == {"huy": 0, "nha": 0, "doi": 0, "hoan": 0, "loi": 0})


@ca("v719 một đơn hỏng không chặn đơn sau; có lỗi thì nhịp không dời mốc; kéo Pancake hỏng thì không đối chiếu, không dời mốc")
def _nhip():
	from vagabond import kiem_banh, lib

	he = _He([_dw("DW-1", "P1"), _dw("DW-2", "P2")])
	he.don["DW-1"].snapshot = "{hỏng"
	kq = _chay_dc(he, lambda: dc.doi_chieu([_pc("P1", 1, A=2), _pc("P2", 7, A=1)], NAY))
	la("DW-1 lỗi, DW-2 vẫn huỷ", (kq, he.so_rollback, [x[0] for x in he.luu]), ({"huy": 1, "nha": 0, "doi": 0, "hoan": 0, "loi": 1}, 1, ["DW-2"]))
	kho, goi = {}, []
	he2 = _He([])
	he2.cache = lambda: D(get_value=kho.get, set_value=lambda k, v, **kw: kho.__setitem__(k, v))

	def keo(c, k, kieu, dau, cuoi):
		goi.append((kieu, cuoi - dau))
		return []
	for ket, mong in (({"huy": 0, "nha": 0, "doi": 0, "hoan": 0, "loi": 1}, False), ({"huy": 0, "nha": 0, "doi": 0, "hoan": 1, "loi": 0}, False),
			({"huy": 1, "nha": 0, "doi": 0, "hoan": 0, "loi": 0}, True)):
		kho.clear()
		with patch.object(dc, "frappe", he2), patch.object(kiem_banh, "_keo_don", keo), patch.object(lib, "cfg", lambda: D(pancake_shop_id="1")), \
				patch.object(lib, "key", lambda c, f: "k"), patch.object(dc, "doi_chieu", lambda dons: ket):
			dc.chay()
		la("có lỗi thì không dời mốc" if not mong else "sạch thì dời mốc", dc.KHOA_MOC in kho, mong)
	la("kéo theo giờ cập nhật, lần đầu nhìn lại 3 ngày", goi[0], ("updated_at", 3 * 86400 + 60))

	def keo_hong(*a):
		raise kiem_banh.LoiPancake("Pancake đang bận")
	kho.clear()
	da_goi = []
	with patch.object(dc, "frappe", he2), patch.object(kiem_banh, "_keo_don", keo_hong), patch.object(lib, "cfg", lambda: D(pancake_shop_id="1")), \
			patch.object(lib, "key", lambda c, f: "k"), patch.object(dc, "doi_chieu", lambda dons: da_goi.append(1)), \
			patch.object(frappe, "logger", lambda *a, **k: D(error=lambda *x: None), create=True):
		he2.logger = lambda *a, **k: D(error=lambda *x: None)
		dc.chay()
	la("Pancake hỏng: không đối chiếu, không dời mốc, không ném lỗi", (da_goi, kho), ([], {}))
	he2.flags = D(vagabond_kiem_that=True)
	with patch.object(dc, "frappe", he2), patch.object(kiem_banh, "_keo_don", lambda *a: da_goi.append("keo")):
		dc.chay()
	la("trong ca bench nhịp tự đứng yên", da_goi, [])


@ca("v719 một nguồn: bước gửi đơn, thẻ bánh, bảng BTP cùng gọi gop_giu, giu_cho_ngay; nhịp đối chiếu đứng trước nhịp đếm Kiểm bánh")
def _mot_nguon():
	from pathlib import Path

	goc = Path(__file__).resolve().parents[2]
	gt, kbt, btp, hk = [(goc / t).read_text() for t in ("giu_ton_web.py", "kiem_banh.py", "btp.py", "hooks.py")]
	dung("bước gửi đơn không còn tự cộng chỗ giữ", "giu = giu_cho_ngay(gop_giu(_don()), ng, nay)" in gt and "for d in _don():" not in gt)
	la("thẻ hôm nay, ngày mai, ngày kia và bảng BTP đều gọi giu_cho_ngay", (kbt.count("giu_ton_web.giu_cho_ngay("), btp.count("giu_ton_web.giu_cho_ngay(")), (3, 2))
	dung("đối chiếu chạy trước nhịp đếm trong cùng nhịp 5 phút", 0 < hk.index('"vagabond.doi_chieu_don_web.chay"') < hk.index('"vagabond.kiem_banh.dong_bo_tu_dong"'))


@ca("v720 Codex #658 P2: mẻ refill vừa nhận đủ đơn mà đơn không đổi ngày thì suất vẫn ở mẻ, không chuyển sang trừ BTP thường (mẻ 10 đủ 10, BTP thường 4 vẫn 4)")
def _me_du_don_720():
	n10 = datetime.date(2026, 12, 10)
	me_day = lambda ma, ng: False  # bo_dot_du_don đã loại đợt vừa đủ đơn
	rf = {"dong": {"A": 1}, "ngay": "2026-12-10"}
	la("không đổi món, không đổi ngày: không ghi gì", dc.giu_theo_pancake(None, rf, "2026-12-10", {"A": 1}, n10, NAY, me_day), (None, rf, False))
	o2, rf2, doi = dc.giu_theo_pancake(None, rf, "2026-12-10", {"A": 2}, n10, NAY, me_day)
	la("Sales tăng số cùng ngày: vẫn ở mẻ", (o2, rf2, doi), (None, {"dong": {"A": 2}, "ngay": "2026-12-10"}, True))
	giu_web = g.gop_giu([types.SimpleNamespace(snapshot=json.dumps({g.O_RF: rf2}), ngay_nhan="2026-12-10 10:00:00")])
	la("BTP thường không bị trừ suất của mẻ", g.tru_giu({"A": 4}, g.giu_cho_ngay(giu_web, n10, NAY)), {"A": 4})
	la("dời sang ngày khác của mẻ đã đầy thì mới xét lại (sang phiếu)", dc.giu_theo_pancake(None, rf, "2026-12-10", {"A": 1}, datetime.date(2026, 12, 9), NAY, me_day)[:2],
		({"dong": {"A": 1}, "da_dem": False, "ngay_nguon": "2026-12-09"}, None))
	o = {"dong": {"B": 1}, "da_dem": False, "ngay_nguon": "2026-12-10"}
	la("mã giữ theo phiếu cùng ngày vẫn ở phiếu dù ngày đó nay thuộc mẻ", dc.giu_theo_pancake(o, None, "2026-12-10", {"B": 1}, n10, NAY, lambda m, n: True), (o, None, False))


@ca("v720 Codex #658 P2: Sales bỏ một món rồi thêm lại qua hai lượt đối chiếu thì suất món đó được giữ lại, đúng khối và ngày; goc nhớ cả mã đã về 0")
def _bo_roi_them_lai_720():
	n6, n7 = datetime.date(2026, 12, 6), datetime.date(2026, 12, 7)
	khong_rf = lambda ma, ng: False
	giu = {"dong": {"A": 1, "B": 1}, "da_dem": False, "ngay_nguon": "2026-12-06"}

	def luot(giu, rf, goc, hang, ng):
		g2, r2, doi = dc.giu_theo_pancake(giu, rf, "2026-12-06", hang, ng, NAY, khong_rf, goc)
		return (g2, r2, dc.goc_sau(goc, giu, rf, g2, r2), doi) if doi else (giu, rf, goc, doi)

	g1, r1, goc1, doi1 = luot(giu, None, None, {"B": 1}, n6)
	la("lượt 1 bỏ A", (g1, doi1), ({"dong": {"B": 1}, "da_dem": False, "ngay_nguon": "2026-12-06"}, True))
	la("goc nhớ A đã về 0, kèm khối và ngày riêng", goc1, {"ma": {"A": {"k": "o", "n": "2026-12-06"}, "B": {"k": "o", "n": "2026-12-06"}}})
	g2, r2, goc2, doi2 = luot(g1, r1, goc1, {"A": 1, "B": 1}, n6)
	la("lượt 2 thêm lại A: giữ lại", (g2, doi2), ({"dong": {"A": 1, "B": 1}, "da_dem": False, "ngay_nguon": "2026-12-06"}, True))
	g3, _r3, goc3, _ = luot(g2, r2, goc2, {"B": 1}, n6)
	g4, _r4, goc4, _ = luot(g3, None, goc3, {}, n6)
	la("bỏ hết: không còn giữ nhưng goc còn nhớ", (g4, sorted(goc4["ma"])), (None, ["A", "B"]))
	g5, _r5, _goc5, doi5 = luot(g4, None, goc4, {"A": 2}, n7)
	la("thêm lại sau khi bỏ hết và dời ngày: giữ theo ngày mới", (g5, doi5), ({"dong": {"A": 2}, "da_dem": False, "ngay_nguon": "2026-12-07"}, True))
	la("món chưa từng giữ (C) vẫn không vào", dc.giu_theo_pancake(None, None, "2026-12-06", {"C": 1}, n6, NAY, khong_rf, goc4)[:2], (None, None))
	rf = {"dong": {"R": 1}, "ngay": "2026-12-10"}
	gr = dc.goc_sau(None, None, rf, None, None)
	la("mã của mẻ nhớ khối mẻ và ngày", dc.giu_theo_pancake(None, None, "2026-12-10", {"R": 1}, datetime.date(2026, 12, 10), NAY, khong_rf, gr)[:2],
		(None, {"dong": {"R": 1}, "ngay": "2026-12-10"}))
	dung("bao_ve giữ cả khối goc khi lưu đè", "for k in (O, O_RF, O_GOC):" in open(g.__file__, encoding="utf-8").read())


@ca("v720 Codex #658 vòng 2: mã đã bỏ giữ ngày nguồn riêng; đơn dời ngày theo mã khác rồi thêm lại mã cũ sang ngày mới thì xét lại mẻ cho đúng mã đó")
def _ngay_rieng_ma_bo_720():
	n6, n7 = datetime.date(2026, 12, 6), datetime.date(2026, 12, 7)
	# A có mẻ ngày 06; B có mẻ ngày 06 và 07.
	la_rf = lambda ma, ng: (ma == "A" and ng == n6) or (ma == "B" and ng in (n6, n7))
	rf = {"dong": {"A": 1, "B": 1}, "ngay": "2026-12-06"}

	def luot(giu, rf, goc, hang, ng):
		g2, r2, doi = dc.giu_theo_pancake(giu, rf, "2026-12-06", hang, ng, NAY, la_rf, goc)
		return (g2, r2, dc.goc_sau(goc, giu, rf, g2, r2)) if doi else (giu, rf, goc)

	g1, r1, goc1 = luot(None, rf, None, {"B": 1}, n7)
	la("bỏ A, dời B sang 07: B vẫn theo mẻ ngày 07", (g1, r1), (None, {"dong": {"B": 1}, "ngay": "2026-12-07"}))
	la("A nhớ ngày 06 của nó, B ngày 07", goc1["ma"], {"A": {"k": "rf", "n": "2026-12-06"}, "B": {"k": "rf", "n": "2026-12-07"}})
	g2, r2, _goc2 = luot(g1, r1, goc1, {"A": 1, "B": 1}, n7)
	la("thêm lại A ngày 07: A không có mẻ ngày đó nên giữ theo phiếu, B ở mẻ", (g2, r2),
		({"dong": {"A": 1}, "da_dem": False, "ngay_nguon": "2026-12-07"}, {"dong": {"B": 1}, "ngay": "2026-12-07"}))
	giu_web = g.gop_giu([types.SimpleNamespace(snapshot=json.dumps({g.O: g2, g.O_RF: r2}), ngay_nhan="2026-12-07 10:00:00")])
	la("suất A trừ vào BTP thường ngày 07", g.giu_cho_ngay(giu_web, n7, NAY), {"A": 1})
	g3, r3, _ = luot(g1, r1, goc1, {"A": 1, "B": 1}, n6)
	la("thêm lại A đúng ngày 06 cũ của nó: về lại mẻ, B dời về 06 theo mẻ", (g3, r3), (None, {"dong": {"A": 1, "B": 1}, "ngay": "2026-12-06"}))


@ca("v720 Codex #658 vòng 2 (bench bắt): đơn cũ có khối giữ không ghi ngày nguồn thì goc lấy ngày nhận của đơn, vẫn nhớ mã đã bỏ")
def _goc_khoi_khong_ngay_720():
	n6 = datetime.date(2026, 12, 6)
	khong_rf = lambda ma, ng: False
	giu = {"dong": {"A": 1, "B": 1}, "da_dem": False}
	g1, r1, doi = dc.giu_theo_pancake(giu, None, "2026-12-06 10:00:00", {"B": 1}, n6, NAY, khong_rf, None)
	goc1 = dc.goc_sau(None, giu, None, g1, r1, "2026-12-06 10:00:00")
	la("nhớ cả A theo ngày nhận", goc1["ma"], {"A": {"k": "o", "n": "2026-12-06"}, "B": {"k": "o", "n": "2026-12-06"}})
	la("thêm lại A", dc.giu_theo_pancake(g1, r1, "2026-12-06 10:00:00", {"A": 1, "B": 1}, n6, NAY, khong_rf, goc1)[0]["dong"], {"A": 1, "B": 1})
	dung("ap_dung truyền ngày nhận cho goc_sau", "giu2, rf2, r.ngay_nhan)" in open(dc.__file__, encoding="utf-8").read())


@ca("v720 Codex #658 vòng 3: dời ngày đúng lúc chưa đếm được mẻ thì ap_dung hoãn (không ghi ngày mới), lượt sau đếm được mẻ thì xét lại nguồn đúng")
def _hoan_khi_chua_dem_me_720():
	n6, n7 = datetime.date(2026, 12, 6), datetime.date(2026, 12, 7)
	rf = {"dong": {"A": 1}, "ngay": "2026-12-06"}
	la("lượt 1: đếm mẻ hỏng, A dời 06 sang 07: hoãn", dc.giu_theo_pancake(None, rf, "2026-12-06", {"A": 1}, n7, NAY, None), (None, rf, None))
	la("lượt 2: đếm được, 07 không có mẻ: A sang giữ theo phiếu ngày 07", dc.giu_theo_pancake(None, rf, "2026-12-06", {"A": 1}, n7, NAY, lambda m, n: n == n6),
		({"dong": {"A": 1}, "da_dem": False, "ngay_nguon": "2026-12-07"}, None, True))
	he = _He([_dw("DW-9", "P9", dong={}, rf=rf)])
	with patch.object(dc, "frappe", he), patch.object(g, "frappe", he), patch.object(dc, "_la_refill", lambda nay: None):
		kq = dc.doi_chieu([_pc("P9", 1, A=1, ngay="2026-12-07T03:00:00")], NAY)
	la("doi_chieu đếm hoãn, không lưu gì", (kq, he.luu), ({"huy": 0, "nha": 0, "doi": 0, "hoan": 1, "loi": 0}, []))
