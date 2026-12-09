# -*- coding: utf-8 -*-
"""v767 khách CHỌN nhận mã qua Zalo hay WhatsApp (anh Việt chốt 09/12/2026).

Thay luật 12/11/2026 "Zalo hỏng mới tự gửi WhatsApp" cho mã xác thực. Ca chốt
(chạy hàm thật, giả lập ZNS và Graph):
  - chuan_kenh: chỉ "whatsapp" là WhatsApp, còn lại (kể cả rỗng, lạ) là Zalo;
  - kenh_mo theo đúng ô đã khai, có mẫu ZNS riêng cho mã trừ điểm;
  - trang Thành viên và Khách sỉ: kênh chưa mở thì báo chưa mở, không gửi kênh
    khác; kênh mở thì truyền đúng kênh xuống dang_nhap.gui_ma; san_sang trả kenh_ma;
  - mã trừ điểm ở quầy: kênh thu ngân chọn đi tới kenh_khach.gui_otp, Zalo hỏng
    không gọi WhatsApp, trả kênh đã thử;
  - tin ưu đãi kịch bản Zalo GIỮ đường phụ WhatsApp (không có chỗ khách chọn).
"""

import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

fr = gia_lap()

from vagabond import kenh_khach as kk  # noqa: E402
from vagabond import whatsapp as wa  # noqa: E402
from vagabond.khung.kiem_thu import thu_whatsapp_653 as t653  # noqa: E402

CFG = dict(t653.CFG)


@ca("v767 THUẦN kênh nhận mã: chỉ 'whatsapp' là WhatsApp; rỗng, None, chữ hoa, giá trị lạ về Zalo")
def _chuan():
	for v, mong in (("whatsapp", "whatsapp"), (" WhatsApp ", "whatsapp"), ("zalo", "zalo"), ("", "zalo"), (None, "zalo"),
			("sms", "zalo"), ("wa", "zalo")):
		la("kênh %r" % (v,), kk.chuan_kenh(v), mong)


@ca("v767 kênh mở theo ô đã khai: thiếu mẫu ZNS thì tắt Zalo; thiếu token hay mẫu WhatsApp thì tắt WhatsApp; mã trừ điểm dùng mẫu ZNS riêng")
def _kenh_mo():
	with um.patch.object(wa, "key", t653._key), um.patch("vagabond.lib.key", t653._key), um.patch.object(kk, "_wa", lambda: wa):
		la("đủ cả hai", kk.kenh_mo(dict(CFG)), {"zalo": 1, "whatsapp": 1})
		la("chưa có mẫu ZNS", kk.kenh_mo(dict(CFG, zns_template_otp="")), {"zalo": 0, "whatsapp": 1})
		la("chưa có mẫu WhatsApp", kk.kenh_mo(dict(CFG, wa_template_otp="")), {"zalo": 1, "whatsapp": 0})
		la("mẫu ZNS riêng (trừ điểm)", kk.kenh_mo(dict(CFG, zns_template_otp=""), mau_zalo="623902"), {"zalo": 1, "whatsapp": 1})
	with um.patch("vagabond.lib.key", lambda c, k: None), um.patch.object(kk, "_wa", lambda: wa):
		la("chưa có token WhatsApp", kk.kenh_mo(dict(CFG))["whatsapp"], 0)


def _tv(cfg, kenh):
	"""Chạy THẬT thanh_vien.gui_ma với dang_nhap giả ghi lại kênh."""
	from vagabond import thanh_vien as tv

	goi = []
	dn = types.SimpleNamespace(gui_ma=lambda s, k=None: goi.append((s, k)) or {"ok": 1, "song_giay": 300, "kenh": k, "so": ""})
	with um.patch.object(tv, "_dn", lambda: dn), um.patch.object(tv, "cfg", lambda: cfg), \
			um.patch.object(wa, "key", t653._key), um.patch("vagabond.lib.key", t653._key), um.patch.object(kk, "_wa", lambda: wa):
		return tv.gui_ma("0903000111", kenh), goi


@ca("v767 trang Thành viên: kênh khách bấm đi đúng xuống dang_nhap; kênh chưa mở thì báo chưa mở, không gửi kênh kia")
def _thanh_vien():
	r, goi = _tv(dict(CFG), "whatsapp")
	la("WhatsApp", (r["ok"], r["kenh"], goi), (1, "whatsapp", [("0903000111", "whatsapp")]))
	r, goi = _tv(dict(CFG), None)
	la("máy cũ không gửi kênh: Zalo", goi, [("0903000111", "zalo")])
	r, goi = _tv(dict(CFG, wa_template_otp=""), "whatsapp")
	la("WhatsApp chưa mở: không gửi gì", (r, goi), ({"ok": 0, "ly_do": "chua_mo", "kenh": "whatsapp"}, []))
	r, goi = _tv(dict(CFG, zns_template_otp=""), "whatsapp")
	la("Zalo chưa khai mẫu vẫn nhận mã qua WhatsApp", (r["ok"], goi), (1, [("0903000111", "whatsapp")]))
	r, goi = _tv(dict(CFG, zns_template_otp=""), "zalo")
	la("Zalo chưa mở: không rơi sang WhatsApp", (r["ly_do"], goi), ("chua_mo", []))


@ca("v767 san_sang Thành viên và Khách sỉ trả kenh_ma để màn ẩn nút kênh chưa mở; còn một kênh thì vẫn mở đăng nhập")
def _san_sang():
	from vagabond import banh_si as bs
	from vagabond import thanh_vien as tv

	with um.patch.object(tv, "cfg", lambda: dict(CFG, wa_template_otp="")), um.patch.object(tv, "_ctkm_qua", lambda: None), \
			um.patch("vagabond.lib.key", t653._key), um.patch.object(kk, "_wa", lambda: wa), \
			um.patch.object(fr, "log_error", lambda *a, **k: None):
		r = tv.san_sang()
	la("thành viên", (r["otp"], r["kenh_ma"]), (True, {"zalo": 1, "whatsapp": 0}))
	with um.patch("vagabond.lib.cfg", lambda: dict(CFG, zns_template_otp="")), um.patch("vagabond.lib.key", t653._key), \
			um.patch.object(kk, "_wa", lambda: wa):
		r = bs.san_sang()
	la("khách sỉ: chỉ WhatsApp mở vẫn đăng nhập được", (r["otp"], r["kenh_ma"]), (1, {"zalo": 0, "whatsapp": 1}))


@ca("v767 mã trừ điểm ở quầy: kênh thu ngân chọn đi tới gui_otp; Zalo hỏng không gọi WhatsApp; WhatsApp gửi đúng mẫu Xác thực")
def _tru_diem():
	from vagabond import diem_otp as do

	g = t653.Graph()
	zns = []
	cd = {"gia_lap": 0, "mau_zns": "623902"}
	vs = [um.patch.object(do, "_cd", lambda: cd), um.patch.object(do, "cfg", lambda: dict(CFG), create=True),
		um.patch.object(do.zalo, "gui_tin", lambda *a, **k: zns.append(a[1]) or (False, "-118 Zalo account not existed")),
		um.patch.object(fr, "log_error", lambda *a, **k: None)]
	for v in vs:
		v.start()
	try:
		ok = t653._chay(g, lambda: do._gui_zns("84903000111", "482913", "Lan", 100, 100000, "zalo"))
		la("Zalo hỏng: báo lỗi, không gọi WhatsApp", (ok[0], len(g.goi), zns), (False, 0, ["84903000111"]))
		ok = t653._chay(g, lambda: do._gui_zns("84903000111", "482913", "Lan", 100, 100000, "whatsapp"))
		la("WhatsApp: gửi được, không gọi Zalo thêm", (ok[0], len(zns)), (True, 1))
		than = g.goi[0][2]
		la("đúng mẫu, đúng mã", (than["template"]["name"], than["template"]["components"][0]["parameters"][0]["text"]),
			("vgb_otp_dang_nhap", "482913"))
	finally:
		for v in reversed(vs):
			v.stop()
	la("kênh trả về chuẩn hoá", [do._kenh(x) for x in ("whatsapp", None, "lạ")], ["whatsapp", "zalo", "zalo"])


@ca("v767 ưu đãi đơn đầu (Codex #703): chỉ khai WhatsApp vẫn mở xác thực, xet không trả chua_mo; trả kenh_ma cùng nguồn kenh_mo; chưa khai kênh nào thì chua_mo")
def _don_dau():
	from vagabond import don_dau_web as dd

	ch = dd.chuan({"bat": 1, "can_otp": 1})

	def chay(cfg):
		with um.patch("vagabond.lib.cfg", lambda: cfg), um.patch("vagabond.lib.key", t653._key), \
				um.patch.object(wa, "key", t653._key), um.patch.object(kk, "_wa", lambda: wa), \
				um.patch.object(dd, "da_dat_web", lambda s: False), um.patch.object(dd, "sdt_phien", lambda: ""):
			return dd.otp_mo(), dd.kenh_ma(), dd.xet("0903000111", 10_000_000, ch)

	mo, k, tt = chay(dict(CFG, zns_template_otp=""))
	la("chỉ WhatsApp: mở", (mo, k), (True, {"zalo": 0, "whatsapp": 1}))
	la("chỉ WhatsApp: mời xác thực, không chua_mo", tt != dd.CHUA_MO and tt == dd.CAN_XAC_THUC, True)
	mo, k, tt = chay(dict(CFG, wa_template_otp=""))
	la("chỉ Zalo: mở", (mo, k), (True, {"zalo": 1, "whatsapp": 0}))
	mo, k, tt = chay(dict(CFG, zns_template_otp="", wa_template_otp=""))
	la("chưa kênh nào: chua_mo", (mo, tt), (False, dd.CHUA_MO))
