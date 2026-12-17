# -*- coding: utf-8 -*-
"""v888 (anh Việt chọn 17/12/2026): nối Zalo riêng bằng LINK bot gửi, không chép mã.

Anh Việt: "có cách nào kết nối luôn trong app được không nhỉ, đừng bắt copy rồi nhắn vào zalo".
Zalo chưa nối nhắn bot một chữ bất kỳ thì bot gửi lại link một lần; mở link là màn app hỏi
"Nối Zalo này?" rồi nối cho người đang đăng nhập. Ca chạy hàm THẬT (zalo_rieng.*, kenh_zalo.nhan),
chỉ thay tầng Frappe bằng bản giả của thu_zalo_rieng_870. Tên, mã chat là dữ liệu giả cùng dạng.

Bẫy chốt:
- chỉ chat RIÊNG, tin KHÔNG phải mã, từ Zalo CHƯA nối mới được gửi link; tin nhóm không;
- nhắn liền nhiều tin thì chỉ một link trong 2 phút;
- link dùng một lần: bấm lần hai, hai người cùng mở, link sai dạng, hết hạn thì không nối;
- nối bằng link ghi đúng người ĐANG đăng nhập và đúng bot đã nhận tin, bỏ mã 4 số còn treo;
- lỗi ở phần mới không chặn điểm nhận (nhóm vẫn được trả lời mã nhóm).
"""
import json
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import zalo_rieng as zr  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_rieng_870 import _Bang, _Cache, _gia, _voi  # noqa: E402

MA_LINK = "Abc_def-1234567890xyz"


class _CacheRedis(_Cache):
	"""Có delete trả số khoá đã xoá như Redis, để kiểm _gianh đường thật."""
	def make_key(self, k):
		return "goc|" + k

	def delete(self, k):
		k = k.split("|", 1)[1]
		return 1 if self.d.pop(k, None) is not None else 0


@ca("v888 phép thuần: link nối, câu bot, mã link chỉ nhận đúng dạng máy sinh")
def _thuan():
	la("link", zr.link_noi("https://app.vi-du.vn/", MA_LINK), "https://app.vi-du.vn/nhan-tin-viec-qua-zalo?noi=" + MA_LINK)
	dung("câu bot có link và bước bấm", "https://x/y" in zr.soan_link_noi("https://x/y") and "Nối Zalo này" in zr.soan_link_noi("https://x/y"))
	la("mã đúng", zr.ma_link_hop_le(" %s " % MA_LINK), MA_LINK)
	for sai in ("", "ngan", "a" * 65, "abc def ghi jkl mnop", "abcdefghijklmnop/../", "<script>abcdefghijk"):
		la("mã sai %r" % sai, zr.ma_link_hop_le(sai), "")
	import secrets
	dung("token_urlsafe(18) đúng dạng", all(zr.ma_link_hop_le(secrets.token_urlsafe(18)) for _ in range(50)))
	dung("không có gạch dài trong câu bot", "\u2014" not in zr.soan_link_noi("x") and "\u2013" not in zr.soan_link_noi("x"))


@ca("v888 can_gui_link: Zalo chưa nối thì gửi; đã nối thì không; nhắn liền chỉ một link trong 2 phút")
def _can_gui():
	bang, c = _Bang([{"name": "ZR-1", "user": "a@vi-du.vn", "chat_id": "u-da-noi", "bat": 1},
		{"name": "ZR-2", "user": "b@vi-du.vn", "chat_id": "u-da-ngung", "bat": 0}]), _Cache()
	ps = lambda: _gia(bang, c)
	la("Zalo đã nối", _voi(ps(), lambda: zr.can_gui_link("u-da-noi")), False)
	la("Zalo mới", _voi(ps(), lambda: zr.can_gui_link("u-moi")), True)
	la("nhắn tin thứ hai liền sau", _voi(ps(), lambda: zr.can_gui_link("u-moi")), False)
	la("Zalo đã Ngừng nhận (bat 0) được gửi lại link", _voi(ps(), lambda: zr.can_gui_link("u-da-ngung")), True)
	la("mã chat rỗng", _voi(ps(), lambda: zr.can_gui_link(" ")), False)
	la("bảng chưa có", _voi(ps() + [patch.object(zr, "_co_bang", lambda: False)], lambda: zr.can_gui_link("u-khac")), False)


@ca("v888 gui_link: lưu mã link 30 phút với mã chat, bot, tên Zalo; tin gửi đúng chat có link màn nối")
def _gui():
	c, gui = _Cache(), []
	from vagabond import lien_ket_app
	with patch.object(zr.frappe, "cache", lambda: c), \
			patch.object(kz, "_gui_zalo", lambda cid, tin, bot=None: gui.append((cid, tin, bot)) or ("Đã gửi", "")), \
			patch.object(lien_ket_app, "goc_app", lambda: "https://app.vi-du.vn"), \
			patch("secrets.token_urlsafe", lambda n: MA_LINK):
		zr.gui_link("u-moi", "2", "Lan Kho")
	la("lưu", c.d.get("vgb_zr_link:" + MA_LINK), {"chat_id": "u-moi", "bot": "2", "ten": "Lan Kho"})
	la("gửi đúng chat, đúng bot đã nhận tin (Codex #854)", (gui[0][0], gui[0][2]), ("u-moi", "2"))
	dung("tin có link màn nối", "https://app.vi-du.vn/nhan-tin-viec-qua-zalo?noi=" + MA_LINK in gui[0][1])


def _noi_link(bang, c, user, ma, xep):
	f = zr.frappe
	with patch.object(f, "session", types.SimpleNamespace(user=user), create=True), \
			patch.object(f, "enqueue", lambda m, **k: xep.append((m, k)), create=True):
		return _voi(_gia(bang, c) + [patch.object(zr, "_chi_dang_nhap", lambda: None),
			patch.object(zr, "cua_toi", lambda: {"da_noi": 1}), patch.object(zr, "bo_tin_cho", lambda x: None)],
			lambda: zr.noi_bang_link(ma))


@ca("v888 Codex #854: chat chưa nối đã rời danh sách 20 chat mới: link, mã sai, mã nhóm vẫn gửi bằng ĐÚNG bot đã nhận tin, không đoán bot chính")
def _dung_bot():
	goi = []
	f = kz.frappe
	with patch.object(kz, "_goi", lambda m, b, bot="1", token=None: goi.append((b["chat_id"], bot)) or ("Đã gửi", "", {})), \
			patch.object(kz, "_bot_chat", lambda cid: "1"), \
			patch.object(f, "cache", lambda: _Cache()), \
			patch.object(f, "log_error", lambda *a, **k: None, create=True):
		from vagabond import lien_ket_app
		with patch.object(lien_ket_app, "goc_app", lambda: "https://app.vi-du.vn"), patch.object(zr, "_co_bang", lambda: True):
			zr.gui_link("u-ngoai-ds", "2", "Lan")
			zr.tra_loi("u-ngoai-ds", None, "3")
			kz.chao_nhom("g-ngoai-ds", "2")
			kz._gui_zalo("g-co-dong", "tin thường")
	la("bot đúng từng tin", goi, [("u-ngoai-ds", "2"), ("u-ngoai-ds", "3"), ("g-ngoai-ds", "2"), ("g-co-dong", "1")])


@ca("v888 noi_bang_link: nối người đang đăng nhập với Zalo của link, đúng bot; link dùng một lần; bỏ mã 4 số còn treo")
def _noi():
	for c in (_Cache(), _CacheRedis()):
		bang, xep = _Bang([]), []
		c.set_value("vgb_zr_link:" + MA_LINK, {"chat_id": "u-moi", "bot": "3", "ten": "Lan Kho"})
		c.set_value("vgb_zr_nguoi:kho@vi-du.vn", "4821")
		c.set_value("vgb_zr_ma:4821", "kho@vi-du.vn")
		la("trả màn đã nối", _noi_link(bang, c, "kho@vi-du.vn", MA_LINK, xep), {"da_noi": 1})
		la("ghi đúng người, Zalo, bot", [(r["user"], r["chat_id"], r["bot"], r["bat"]) for r in bang.dong], [("kho@vi-du.vn", "u-moi", "3", 1)])
		la("bot nhắn Đã nối", xep, [("vagabond.zalo_rieng.tra_loi", {"queue": "short", "chat_id": "u-moi", "user": "kho@vi-du.vn", "bot": "3"})])
		la("mã 4 số còn treo bị bỏ", (c.get_value("vgb_zr_ma:4821"), c.get_value("vgb_zr_nguoi:kho@vi-du.vn")), (None, None))
		try:
			_noi_link(bang, c, "khac@vi-du.vn", MA_LINK, [])
			dung("bấm lần hai phải báo lỗi", False)
		except Exception as e:
			dung("lần hai báo link đã dùng: %s" % e, "đã dùng" in str(e))
		la("người thứ hai không được nối", [r["user"] for r in bang.dong], ["kho@vi-du.vn"])
	for sai in ("", "ngan", "../" + MA_LINK, MA_LINK + "x"):
		try:
			_noi_link(_Bang([]), _Cache(), "kho@vi-du.vn", sai, [])
			dung("link sai %r phải báo lỗi" % sai, False)
		except Exception as e:
			dung("link sai báo lỗi", "đã dùng" in str(e))


@ca("v888 _gianh: hai lượt lấy cùng một khoá thì chỉ lượt đầu được")
def _gianh():
	for c in (_Cache(), _CacheRedis()):
		c.set_value("k", {"x": 1})
		la("lượt đầu", zr._gianh(c, "k"), True)
		la("lượt hai", zr._gianh(c, "k"), False)


@ca("v888 xem_link: link còn dùng được trả tên Zalo và tên tài khoản, không nối; link hết hạn trả hop_le 0")
def _xem():
	c, bang = _Cache(), _Bang([])
	c.set_value("vgb_zr_link:" + MA_LINK, {"chat_id": "u-moi", "bot": "1", "ten": "Lan Kho"})
	f = zr.frappe
	with patch.object(f, "session", types.SimpleNamespace(user="kho@vi-du.vn"), create=True):
		ps = _gia(bang, c) + [patch.object(zr, "_chi_dang_nhap", lambda: None)]
		la("còn dùng", _voi(ps, lambda: zr.xem_link(MA_LINK)), {"hop_le": 1, "ten_zalo": "Lan Kho", "ten_ban": "Người Giả"})
		la("không nối", bang.dong, [])
		dung("vẫn còn link", c.get_value("vgb_zr_link:" + MA_LINK) is not None)
		la("hết hạn", _voi(_gia(bang, c) + [patch.object(zr, "_chi_dang_nhap", lambda: None)], lambda: zr.xem_link("Zzz_khong_co_1234567")), {"hop_le": 0})


@ca("v888 điểm nhận của bot: chat riêng không phải mã thì xếp gửi link (bot, tên Zalo); mã vẫn nối; nhóm không; lỗi phần mới không chặn nhóm")
def _nhan():
	f = kz.frappe
	goi, xep = [], []

	def chay(cap, can=lambda c: True):
		del goi[:], xep[:]
		with patch.object(f, "get_single", lambda *a: types.SimpleNamespace(get_password=lambda k, **kw: "a" * 20, get=lambda k: []), create=True), \
				patch.object(f, "request", types.SimpleNamespace(data=json.dumps(cap).encode()), create=True), \
				patch.object(f, "get_request_header", lambda k: "a" * 20, create=True), \
				patch.object(f, "local", types.SimpleNamespace(response={}), create=True), \
				patch.object(f.db, "sql", lambda q, *a, **k: [("[]",)] if "select value" in q else [], create=True), \
				patch.object(f.db, "set_single_value", lambda *a: None, create=True), \
				patch.object(f.db, "commit", lambda: None, create=True), \
				patch.object(f, "enqueue", lambda m, **k: xep.append((m, k)), create=True), \
				patch.object(f, "log_error", lambda *a, **k: None, create=True), \
				patch.object(kz, "now_datetime", lambda: "2026-12-17 09:12"), \
				patch.object(zr, "can_gui_link", can), \
				patch.object(zr, "noi_bang_ma", lambda c, m, b: goi.append((c, m, b)) or ("nv@vi-du.vn", "Người Giả")):
			return kz.nhan()
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "Hi", "from": {"display_name": "Lan Kho"}}})
	la("xếp gửi link", xep, [("vagabond.zalo_rieng.gui_link", {"queue": "short", "chat_id": "u-9", "bot": "1", "ten_zalo": "Lan Kho"})])
	la("không gọi nối bằng mã", goi, [])
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "Hi", "from": {"display_name": "A"}}}, can=lambda c: False)
	la("Zalo đã nối hay vừa nhận link: không gửi", xep, [])
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "VGB 4821", "from": {"display_name": "A"}}})
	la("mã vẫn nối, không gửi link", ([m for m, _ in xep], goi), (["vagabond.zalo_rieng.tra_loi"], [("u-9", "4821", "1")]))
	chay({"message": {"chat": {"id": "g-9", "chat_type": "GROUP"}, "text": "Hi", "from": {"display_name": "A"}}})
	la("tin nhóm không gửi link, vẫn trả lời mã nhóm", [m for m, _ in xep], ["vagabond.kenh_zalo.chao_nhom"])

	def hong(c):
		raise RuntimeError("bảng lỗi")
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "Hi", "from": {"display_name": "A"}}}, can=hong)
	la("phần mới lỗi: không gửi gì, điểm nhận vẫn trả ok", xep, [])
