# -*- coding: utf-8 -*-
"""v1251 (anh Việt 30/12/2026): hình designer nộp thì mọi người nhận tin qua app, thôi Zalo; giám đốc duyệt mọi hình trong chat.

Bẫy chốt:
- người đã nối Zalo riêng cũng chỉ nhận thông báo app cho tin brief, đúng một dòng chuông của mình;
- câu trả lời chỉ ghi được khi bản đó còn chờ; bản mạng xã hội Marketing duyệt trước thì còn trả lại được khi chưa tạo bài;
- có tài khoản máy đưa hình thì giám đốc khỏi nhận thêm thông báo app; chưa có thì vẫn nhận như cũ.
Tên, tài khoản là dữ liệu giả."""

import contextlib
import json
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as fr  # noqa: E402

if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda p="": "https://vi-du.vn" + (p or "")

from vagabond import brief_thiet_ke as B, dat_in, duyet_hinh_chat as D, kenh_zalo as kz, nguoi_giu, vai_cua_hang  # noqa: E402

A = "a@vi-du.vn"


class _Phieu(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v

	def as_dict(self):
		return dict(self)


@ca("v1251 còn ghi được câu trả lời của giám đốc hay không, theo bước và loại")
def _ghi_duoc():
	def g(tt, viec, loai=B.L_MXH, **k):
		return D.ghi_duoc(dict({"trang_thai": tt, "loai": loai}, **k), viec)
	la("đang chờ thì duyệt và sửa đều được", [g(t, v) for t in (B.TT_DUYET, B.TT_GD) for v in ("duyet", "sua")], [True] * 4)
	la("Marketing duyệt trước: trả lại được, không duyệt lần hai", [g(B.TT_XONG, "sua"), g(B.TT_XONG, "duyet")], [True, False])
	la("đã tạo bài đăng thì thôi", g(B.TT_XONG, "sua", bai_dang="BD-GIA"), False)
	la("giám đốc đã chốt thì không ghi đè", D.ghi_duoc({"trang_thai": B.TT_XONG, "loai": B.L_MXH}, "sua", True), False)
	la("in ấn đã sang báo giá thì thôi", g(B.TT_XONG, "sua", B.L_IN), False)
	la("bước của designer, đã huỷ: không ghi", [g(t, v) for t in B.TT_CUA_NGUOI_LAM + (B.TT_HUY,) for v in ("duyet", "sua")], [False] * 8)
	nk = json.dumps([{"chu": "x", "dua": 2}])
	la("đánh dấu theo đúng bản", [D.da_dua(nk, 2), D.da_dua(nk, 3), D.da_dua("", 1), D.da_dua("hỏng", 1), D.da_dua(None, 0)], [True, False, False, False, False])


@ca("v1251 tin brief chỉ qua app: đã nối Zalo riêng vẫn không có dòng Zalo nào, đúng một dòng chuông đích danh; tin khác vẫn vào Zalo")
def _chi_app():
	rieng = {"bat": 1, "chat_id": "z1", "ten_nhom": "Riêng: A", "tin_nhan": "v21_mkt", "rieng": 1, "user": A, "tin_ca_nhan": ("mkt_brief", "v21_mkt")}
	nhom = {"bat": 1, "chat_id": "n", "ten_nhom": "Marketing", "tin_nhan": "v21_mkt"}

	@contextlib.contextmanager
	def so():
		ghi, sau, rung = [], [], []
		db = types.SimpleNamespace(savepoint=lambda sp: None, rollback=lambda **k: None, after_commit=types.SimpleNamespace(add=sau.append))
		with um.patch.object(kz, "_cac_nhom", lambda: [nhom, rieng]), um.patch.object(fr, "db", db, create=True), \
			um.patch.object(fr, "get_doc", lambda d: types.SimpleNamespace(insert=lambda **k: ghi.append(d)), create=True), \
			um.patch.object(fr, "generate_hash", lambda **k: "x", create=True), um.patch.object(kz, "now_datetime", lambda: "2026-12-30 09:00:00"), \
			um.patch.object(nguoi_giu, "bao_chuong", lambda us, *a: rung.extend(us)):
			yield ghi, sau, rung
	tin = {"loai": "viec", "chu_de": "don_web", "tieu_de": "T", "ma_tin": "mkt_brief", "khoa": "k", "bac": [[A]]}
	with so() as (ghi, sau, rung):
		ra = kz._ghi_hop_thu(dict(tin, chi_app=1))
		for f in sau:
			f()
	la("không gửi Zalo", (ra, [d["chat_id"] for d in ghi if d["chat_id"]]), ([], []))
	la("một dòng chuông đích danh", [(d["trang_thai"], d["nguoi_giu"]) for d in ghi], [(kz.TRONG_APP, A)])
	la("điện thoại rung một lần", rung, [A])
	with so() as (ghi, sau, rung):
		kz._ghi_hop_thu(dict(tin))
	la("không khai chi_app thì như cũ", sorted(d["chat_id"] for d in ghi if d["chat_id"]), ["n", "z1"])


@ca("v1251 mọi tin của brief và bước in cho designer khai chỉ qua app; Thu mua duyệt giá giữ như cũ")
def _noi_phat():
	goi = []
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: goi.append((k["ma_tin"], k.get("chi_app", 0)))), um.patch.object(B, "_link", lambda ma: ma), \
		um.patch.object(fr, "session", types.SimpleNamespace(user="x@vi-du.vn"), create=True):
		p = _Phieu(name="BTK-GIA", ten="Giả", loai=B.L_MXH, trang_thai=B.TT_LAM, in_tt="", ban_luu=1)
		B._bao(p, "tra", [A])
		B._bao(_Phieu(p, trang_thai=B.TT_GD), "nhac", [A])
		dat_in._bao(p, "duyet", [A])
		dat_in._bao(p, "xin", [A])
	la("chỉ qua app", goi, [("mkt_brief", 1), ("bgd_brief_cho_duyet", 1), ("mkt_brief", 1), ("tm_gia_in", 0)])


@ca("v1251 Marketing duyệt bao bì: có máy đưa hình thì giám đốc không bị rung thêm, chưa có thì vẫn báo giám đốc")
def _khoi_rung():
	for co, mong in ((True, []), (False, ["gd"])):
		p, goi = _Phieu(name="BTK-GIA", loai=B.L_BAO_BI, trang_thai=B.TT_DUYET, vong=1, ban_luu=3, nguoi_lam="ds", nguoi_giao=A), []
		with um.patch.object(B, "_doc_khoa", lambda ma: p), um.patch.object(B, "_kiem", lambda *a: None), um.patch.object(B, "_bac", lambda *a: (1, 1, False)), \
			um.patch.object(B, "_luu", lambda d, chu="", tt=None: d.update(trang_thai=tt)), um.patch.object(B, "_nguoi_gd", lambda: ["gd"]), \
			um.patch.object(B, "_bao", lambda d, viec, *a: goi.append(viec)), um.patch.object(B, "_cho_man", lambda d, **k: d), \
			um.patch.object(fr, "session", types.SimpleNamespace(user=A), create=True), um.patch.object(D, "dang_chay", lambda: co):
			B.duyet("BTK-GIA", 3)
		la("sang chờ giám đốc, máy đưa hình %s" % co, (p.trang_thai, goi), (B.TT_GD, mong))


@ca("v1251 vai của tài khoản máy được dựng, không vào Desk; người không có vai bị chặn ở mọi cửa")
def _vai():
	la("vai", [m.get("desk") for m in vai_cua_hang.BANG_VAI if m["vai"] == D.VAI_DUA], [0])

	def nem(cau, *a):
		raise PermissionError(cau)
	with um.patch.object(fr, "get_roles", lambda *a: ["Giám đốc", "Marketing", "System Manager"], create=True), um.patch.object(fr, "throw", nem, create=True), \
		um.patch.object(fr, "PermissionError", PermissionError, create=True), \
		um.patch.object(fr, "session", types.SimpleNamespace(user=A), create=True):
		for ham in (D.cho_xem, D.hinh, D.da_gui, D.tra_loi):
			try:
				ham()
				chan = False
			except PermissionError:
				chan = True
			dung("chặn %s" % ham.__name__, chan)


@ca("v1251 CỔNG CHẶN: câu trả lời cho bản cũ, hay brief đã đổi bước, không ghi gì và không báo ai")
def _dung_ban():
	def thu(vong, viec, **k):
		p, ghi = _Phieu(dict({"name": "BTK-GIA", "loai": B.L_MXH, "trang_thai": B.TT_DUYET, "vong": 2, "nguoi_lam": "ds", "nguoi_giao": A}, **k)), []
		with um.patch.object(D, "_kiem", lambda: None), um.patch.object(D, "_gd_chot", lambda u: u in ("gd", "may")), um.patch.object(B, "_doc_khoa", lambda ma: p), um.patch.object(B, "_bao", lambda d, v, *a: ghi.append(v)), \
			um.patch.object(B, "_luu", lambda d, chu="", tt=None: (ghi.append("luu"), d.update(trang_thai=tt))), um.patch.object(B, "_bay_gio", lambda: "x"), \
			um.patch.object(fr, "session", types.SimpleNamespace(user="may"), create=True):
			ra = D.tra_loi("BTK-GIA", vong, viec, "sửa chữ")
		return ra.get("xung_dot", 0), p.trang_thai, ghi
	la("đúng bản: duyệt", thu(2, "duyet"), (0, B.TT_XONG, ["luu", "xong"]))
	la("đúng bản: sửa", thu("2", "sua"), (0, B.TT_SUA, ["luu", "tra"]))
	la("bản cũ", thu(1, "duyet"), (1, B.TT_DUYET, []))
	la("đang sửa", thu(2, "duyet", trang_thai=B.TT_SUA), (1, B.TT_SUA, []))
	la("đã huỷ", thu(2, "sua", trang_thai=B.TT_HUY), (1, B.TT_HUY, []))
	for ai in ("gd", "may"):
		la("giám đốc đã duyệt (%s) thì câu sau không lật lại" % ai, thu(2, "sua", trang_thai=B.TT_XONG, nguoi_duyet=ai), (1, B.TT_XONG, []))
	la("Marketing duyệt trước thì trả lại được", thu(2, "sua", trang_thai=B.TT_XONG, nguoi_duyet="mkt"), (0, B.TT_SUA, ["luu", "tra"]))
