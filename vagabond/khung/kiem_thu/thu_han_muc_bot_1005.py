# -*- coding: utf-8 -*-
"""v1005 (24/12/2026): bot Zalo nội bộ vượt hạn mức tin của tháng (Zalo trả mã 429).

Bẫy chốt: tin nhóm bị từ chối trước đây ghi Lỗi rồi mất im lặng. Ca chạy hàm THẬT của han_muc_bot
và kenh_zalo._gui_mot, _gui_cac_phan, chỉ thay tầng Frappe. Dữ liệu trong ca là giả.
"""
import datetime
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import han_muc_bot as hm  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import thong_bao as tb  # noqa: E402
from vagabond import zalo_rieng as zr  # noqa: E402

LOI = kz.doc_ket_qua({"ok": False, "error_code": 429, "description": "Quota exceeded"})


@ca("v1005 nhận đúng mã 429 từ câu lỗi thật của doc_ket_qua; lỗi khác và Chưa rõ thì không")
def _nhan_ma():
	dung("429", hm.la_het(*LOI))
	for ma in (400, 410, 422, 4290, 42):
		dung("mã %s không phải hết hạn mức" % ma, not hm.la_het(*kz.doc_ket_qua({"ok": False, "error_code": ma, "description": "429"})))
	dung("Chưa rõ thì không", not hm.la_het("Chưa rõ", LOI[1]))
	dung("Đã gửi thì không", not hm.la_het("Đã gửi", ""))


@ca("v1005 đếm tin: mỗi lô gộp một tin, chia theo bot, mức báo 80 và 95")
def _dem():
	dong = [{"chat_id": "a", "trang_thai": "Đã gửi", "ma_lo": "x%d" % i, "ma_tin": "bh_dat_ban"} for i in range(3)]
	dong += [{"chat_id": "a", "trang_thai": "Đã gửi gộp", "ma_lo": "lo1", "ma_tin": "kho_da_nhap"} for _ in range(5)]
	dong += [{"chat_id": "b", "trang_thai": "Đã gửi gộp", "ma_lo": "lo2", "ma_tin": None}]
	la("đếm", hm.dem_tin(dong, lambda c: {"a": "1", "b": "2"}[c]),
		{"1": {"tong": 4, "loai": {"bh_dat_ban": 3, "kho_da_nhap": 1}}, "2": {"tong": 1, "loai": {"": 1}}})
	la("mức", [hm.muc_can_bao(n, 3000) for n in (0, 2399, 2400, 2849, 2850, 5000)], [0, 0, 80, 80, 95, 95])
	td, than = hm.cau_sap_het("Bot Zalo chính", 2450, 80, [("Đặt bàn mới", 900)])
	la("câu báo", (td, than), ("Bot Zalo chính đã dùng hơn 80% hạn mức tháng",
		"Tháng này đã gửi ít nhất 2.450 tin, mức miễn phí khoảng 3.000 tin. Nhiều nhất: Đặt bàn mới (900)."))


@ca("v1005 người nhận thông báo đẩy: đúng bộ phận của tin, tin Hệ thống về giám đốc, bỏ người đã có dòng tin riêng")
def _ai():
	ds = [{"name": "bep@vi-du.vn", "phong_ban": "Bếp Baker - TV"}, {"name": "kho@vi-du.vn", "phong_ban": "Kho - TV"},
		{"name": "gd@vi-du.vn", "phong_ban": "Giám đốc - TV"}, {"name": "la@vi-du.vn", "phong_ban": ""}]
	dm = {"k": ("Kho",), "h": ("Hệ thống",)}
	ai = lambda ma, bo=(): hm.nguoi_can_day(ds, hm.bo_phan_cua_tin(ma, dm), zr.bo_phan_nhan, bo)
	la("tin Kho", ai(["k"]), ["kho@vi-du.vn"])
	la("tin Hệ thống", ai(["h"]), ["gd@vi-du.vn"])
	la("lô hai loại", ai(["k", "h"]), ["gd@vi-du.vn", "kho@vi-du.vn"])
	la("người đã nối Zalo riêng", ai(["k"], {"kho@vi-du.vn"}), [])


class _Kho:
	"""Redis giả: set nx như thật."""
	def __init__(self):
		self.co = set()

	def make_key(self, k):
		return k

	def set(self, k, v, nx=False, ex=None):
		if k in self.co:
			return None
		self.co.add(k)
		return True


def _bao_het(luot, nguoi, noi=()):
	"""Chạy bao_het thật nhiều lượt. Trả (đẩy cho từng người, báo cho vai)."""
	day, vai, mac_dinh, kho = [], [], {}, _Kho()
	db = types.SimpleNamespace(commit=lambda: None, sql=lambda *a, **k: nguoi,
		get_default=lambda k, parent=None: mac_dinh.get((parent, k)),
		set_default=lambda k, v, parent=None: mac_dinh.update({(parent, k): v}))
	with patch.object(hm.frappe, "db", db, create=True), patch.object(hm.frappe, "cache", lambda: kho, create=True), \
			patch.object(hm, "now_datetime", lambda: datetime.datetime(2026, 12, 24, 8, 0)), \
			patch.object(kz, "_bot_chat", lambda c: "1"), patch.object(kz, "_bot_them", lambda: []), \
			patch.object(zr, "noi_nhan", lambda: list(noi)), patch.object(zr, "_cot_phong_ban", lambda *a: "''"), \
			patch.object(tb, "gui", lambda u, td, than, d, tag=None: day.append((u, td, d))), \
			patch.object(tb, "bao_cho_vai", lambda v, td, than, d, tag=None: vai.append(td)):
		for x in luot:
			hm.bao_het(**x)
			kho.co = {k for k in kho.co if ":tin:" in k}  # khoá 10 phút đã hết, mốc phải nằm ở cơ sở dữ liệu
	return day, vai


@ca("v1005 bao_het: tin nhóm đẩy đúng người một lần dù gửi hai nhóm; giám đốc được báo một lần mỗi tháng; tin riêng không đẩy lại")
def _het():
	ma = next(m for m, v in kz.TIN.items() if v[0] == "Kho" and m not in kz.CHI_KHI_TICH)
	nguoi = [{"name": "kho@vi-du.vn", "phong_ban": "Kho"}, {"name": "bep@vi-du.vn", "phong_ban": "Bếp Baker"}]
	tin = dict(rieng=0, noi_dung="✅ VIỆC CẦN LÀM: Nhận hàng\n- 1 phiếu\nMở: /nhan-hang?mo=PDC-1", ma_tin=[ma])
	day, vai = _bao_het([dict(tin, chat_id="g1"), dict(tin, chat_id="g2")], nguoi)
	la("đẩy một lần, mở thẳng phiếu", day, [("kho@vi-du.vn", "✅ VIỆC CẦN LÀM: Nhận hàng", "/nhan-hang?mo=PDC-1")])
	la("báo giám đốc một lần", vai, ["Bot Zalo chính đã hết hạn mức tin tháng này"])
	day, vai = _bao_het([dict(tin, chat_id="u1", rieng=1)], nguoi)
	la("tin riêng: không đẩy cho cả bộ phận, vẫn báo giám đốc", (day, len(vai)), ([], 1))
	noi = [zr.dong_noi_nhan({"user": "kho@vi-du.vn", "ten": "K", "phong_ban": "Kho", "chat_id": "u1", "tat_ma": "", "bot": "1"}, kz.TIN_GOP)]
	la("người nhận chính tin này qua Zalo riêng: không kêu hai lần", _bao_het([dict(tin, chat_id="g1")], nguoi, noi)[0], [])


def _db_so():
	return types.SimpleNamespace(sql=lambda *a, **k: None, commit=lambda: None, set_value=lambda *a, **k: None,
		get_value=lambda *a, **k: {"trang_thai": "Chưa rõ", "ma_lo": "m"})


@ca("v1005 đường gửi thật: _gui_mot và _gui_cac_phan gặp 429 thì xếp báo qua app, gửi được hay lỗi khác thì không; xếp hỏng không làm dừng lô")
def _duong_gui():
	import frappe
	xep, loi = [], []
	r = {"name": "ZL-1", "chat_id": "g1", "loai": "viec", "noi_dung": "tin", "kiem": "", "nguon": "", "ma_lo": "m", "anh": None, "ma_tin": "bh_dat_ban"}
	con = [types.SimpleNamespace(name="A", get={"ma_tin": "kho_da_nhap"}.get), types.SimpleNamespace(name="B", get={"ma_tin": "kho_da_huy"}.get)]

	def chay(kq, enq):
		xep[:] = []
		goi = []
		with patch.object(kz, "_nhan_mot", lambda t: dict(r)), patch.object(kz, "_soan_lai", lambda t, x: "tin"), \
				patch.object(kz, "_con_can", lambda *a: True), patch.object(kz, "_moc_chua_ro", lambda *a: True), \
				patch.object(kz, "_gui_zalo", lambda *a, **k: goi.append(1) or kq), patch.object(frappe, "db", _db_so(), create=True), \
				patch.object(frappe, "enqueue", enq, create=True), patch.object(frappe, "log_error", lambda *a, **k: loi.append(a), create=True):
			kz._gui_mot("ZL-1", {"g1": {"bat": 1, "chat_id": "g1"}}, "10:00")
			kz._gui_cac_phan("g1", con, [("p1", [0], None), ("p2", [1], None)], "m", "Hoãn gom", None)
		return len(goi)

	ghi = lambda ham, **k: xep.append((ham, k["chat_id"], k["rieng"], k["ma_tin"]))
	chay(LOI, ghi)
	h = "vagabond.han_muc_bot.bao_het"
	la("cả ba lần từ chối đều báo", xep, [(h, "g1", 0, ["bh_dat_ban"]), (h, "g1", 0, ["kho_da_nhap"]), (h, "g1", 0, ["kho_da_huy"])])
	for kq in (("Đã gửi", ""), ("Lỗi", "Zalo báo lỗi 410: x"), ("Chưa rõ", "hết giờ")):
		chay(kq, ghi)
		la("%s: không báo" % (kq,), xep, [])

	def hong(*a, **k):
		raise RuntimeError("hàng đợi hỏng")
	la("hàng đợi hỏng vẫn gửi hết lô", chay(LOI, hong), 3)
	dung("có ghi lại lỗi", loi)
