# -*- coding: utf-8 -*-
"""v870 (anh Việt chọn 16/12/2026, hướng A + B): tin việc nội bộ gửi Zalo RIÊNG từng người.

Anh Việt: "Phần tin nhắc qua zalo anh phải tự thao tác nhiều quá (tạo bot, add bot,...)".
Mỗi bot Zalo chỉ vào được khoảng hai nhóm, nên bot nhắn riêng từng người. Ca chạy hàm THẬT
(zalo_rieng.*, kenh_zalo.nhan, kenh_zalo._cac_nhom, kenh_zalo._sau_gui_rieng, chon_nhom), chỉ
thay tầng Frappe bằng bản giả. Tên, mã chat là dữ liệu giả cùng dạng.

Bẫy chốt:
- người nối riêng chỉ nhận tin của bộ phận mình (không nhận cả hệ như chuông app của giám đốc);
- ô Tin nhận của người không được trống (chon_nhom coi trống là "nhận tất");
- chỉ tin CHAT RIÊNG gửi đúng mã mới nối được người, tin nhóm thì không;
- mã dùng một lần, sai hoặc hết hạn thì không nối, một mã chat chỉ thuộc một người;
- đọc người nối lỗi thì tin nhóm vẫn đi;
- Zalo từ chối tin riêng thì bắn chuông app (hướng B); tin nhóm không bắn.
"""
import json
import os
import subprocess
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import zalo_rieng as zr  # noqa: E402

TG = kz.TIN_GOP


def _nguoi(user, pb, chat="u-chat-1", tat="", bot="1"):
	return {"user": user, "ten": "Người " + user[:3], "phong_ban": pb, "chat_id": chat, "tat_ma": tat, "bot": bot}


@ca("v870 phòng ban ra bộ phận nhận riêng: mỗi người chỉ đúng bộ phận mình, giám đốc chỉ việc giám đốc")
def _bo_phan():
	la("Bếp Pastry - TV", zr.bo_phan_nhan("Bếp Pastry - TV"), ("Bếp",))
	la("Kho", zr.bo_phan_nhan("Kho - TV"), ("Kho",))
	la("Thu mua không kèm Kho (khác chuông app)", zr.bo_phan_nhan("Thu mua - TV"), ("Thu mua",))
	la("Marketing nhận việc Marketing", zr.bo_phan_nhan("Marketing - TV"), ("Marketing",))
	la("Ban Giám đốc chỉ việc giám đốc", zr.bo_phan_nhan("Ban Giám đốc - TV"), ("Ban giám đốc",))
	# v913: ba bộ phận có trên site mà trước đây báo "chưa gắn bộ phận" dù người đã được gắn.
	la("Giám đốc (tên trên site) nhận việc giám đốc", zr.bo_phan_nhan("Giám đốc - TV"), ("Ban giám đốc",))
	la("Phục vụ nhận việc cửa hàng", zr.bo_phan_nhan("Phục vụ - TV"), ("Bán hàng, cửa hàng",))
	la("Giao hàng nhận việc cửa hàng", zr.bo_phan_nhan("Giao hàng - TV"), ("Bán hàng, cửa hàng",))
	la("Quản lý cửa hàng nhận việc cửa hàng và Kho (30/12/2026)", zr.bo_phan_nhan("Quản lý cửa hàng - TV"), ("Bán hàng, cửa hàng", "Kho"))
	la("chưa gắn", zr.bo_phan_nhan(""), ())
	la("phòng lạ", zr.bo_phan_nhan("Phòng lạ"), ())
	for pb, bp in zr.BO_PHAN_NHAN.items():
		for b in bp:
			dung("bộ phận của %s có trong kenh_zalo.BO_PHAN" % pb, b in kz.BO_PHAN)


@ca("v870 dòng nơi nhận của người: chỉ mã gom của bộ phận mình, bỏ loại đã tắt, không bao giờ trống")
def _dong():
	r = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho - TV", tat="v12_kho"), TG)
	ma = zr.tach_ds(r["tin_nhan"])
	dung("có mã", len(ma) > 2)
	dung("mọi mã đều của Kho", all(TG[m][0] == "Kho" for m in ma))
	dung("đã tắt v12_kho", "v12_kho" not in ma)
	dung("còn v11_kho", "v11_kho" in ma)
	la("giờ im mặc định", (r["im_tu"], r["im_den"]), ("22:00", "06:00"))
	la("đánh dấu riêng và người", (r["rieng"], r["user"], r["bot"]), (1, "kho1@vi-du.vn", "1"))
	# v930 (nguoi_giu.py): người chưa gắn bộ phận, hay tắt hết loại của bộ phận, vẫn có dòng để nhận tin
	# gửi ĐÍCH DANH; ô Tin nhận mang mã đặc biệt không khớp tin nào, nên KHÔNG nhận tin theo bộ phận.
	for nhan, r0 in (("chưa gắn bộ phận", zr.dong_noi_nhan(_nguoi("a@vi-du.vn", ""), TG)),
			("tắt hết loại của Kho", zr.dong_noi_nhan(_nguoi("a@vi-du.vn", "Kho",
				tat=", ".join(zr.loai_cua_bo_phan(("Kho",), TG))), TG))):
		la(nhan + ": ô Tin nhận không trống (trống là nhận tất)", r0["tin_nhan"], zr.KHONG_NHAN_BO_PHAN)
		la(nhan + ": không nhận tin nào theo bộ phận", [m for m in kz.TIN if kz.chon_nhom([r0], None, None, m)], [])
	tat_moi = ", ".join(TG)
	la("tắt mọi loại thì không có dòng", zr.dong_noi_nhan(_nguoi("a@vi-du.vn", "Kho", tat=tat_moi), TG), None)
	la("thiếu mã chat thì không có dòng", zr.dong_noi_nhan(_nguoi("a@vi-du.vn", "Kho", chat=" "), TG), None)


@ca("v870 chon_nhom với dòng người: nhận tin bộ phận mình, không nhận tin bộ phận khác, tin chỉ-khi-tích chỉ tới giám đốc")
def _chon():
	kho = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)
	bgd = zr.dong_noi_nhan(_nguoi("gd@vi-du.vn", "Ban Giám đốc", chat="u-gd"), TG)
	bep = zr.dong_noi_nhan(_nguoi("bep@vi-du.vn", "Bếp Baker", chat="u-bep"), TG)
	ds = [kho, bgd, bep]
	chat = lambda ma: sorted(r["chat_id"] for r in kz.chon_nhom(ds, "viec", "kho", ma))
	la("tin kho chuyển chưa nhận", chat("kho_chuyen_chua_nhan"), ["u-kho"])
	la("tin không mã thì không người nào", chat(None), [])
	ma_kt = next(m for m, v in kz.TIN.items() if v[0] == "Hoá đơn, kế toán" and kz.GOP.get(m))
	la("tin kế toán không tới ai trong ba người", chat(ma_kt), [])
	# v1382: nhật ký cuối ngày cũng chỉ-khi-tích (chặn nhóm để trống), nhưng người nối riêng vẫn nhận theo bộ phận.
	for m in kz.CHI_KHI_TICH - set(kz.tin_gop.NHAT_KY):
		la("tin chỉ-khi-tích %s chỉ tới giám đốc" % m, chat(m), ["u-gd"] if kz.GOP.get(m) in zr.tach_ds(bgd["tin_nhan"]) else [])


@ca("v870 đọc mã nối: chỉ chat riêng, đúng 4 chữ số (có hay không chữ VGB); tin nhóm không nối được")
def _doc_ma():
	cap = lambda loai, text, cid="u-1": {"message": {"chat": {"id": cid, "chat_type": loai}, "text": text}}
	la("VGB 4821", zr.doc_ma(cap("PRIVATE", "VGB 4821")), ("u-1", "4821"))
	la("vgb-4821", zr.doc_ma(cap("PRIVATE", " vgb-4821 ")), ("u-1", "4821"))
	la("4821", zr.doc_ma(cap("PRIVATE", "4821")), ("u-1", "4821"))
	la("nhóm không nối", zr.doc_ma(cap("GROUP", "4821", "g-1")), ("g-1", None))
	la("5 số", zr.doc_ma(cap("PRIVATE", "48215")), ("u-1", None))
	la("chữ khác", zr.doc_ma(cap("PRIVATE", "chào bot 4821")), ("u-1", None))
	la("không chữ", zr.doc_ma({"message": {"chat": {"id": "u-1", "chat_type": "PRIVATE"}}}), ("u-1", None))
	la("dạng result", zr.doc_ma({"result": {"message": {"chat": {"id": "u-2", "type": "private"}, "text": "1234"}}}), ("u-2", "1234"))


class _Cache(object):
	def __init__(self):
		self.d = {}

	def get_value(self, k):
		return self.d.get(k)

	def set_value(self, k, v, expires_in_sec=None):
		self.d[k] = v

	def delete_value(self, k):
		self.d.pop(k, None)


class _Bang(object):
	"""Bảng Vagabond Zalo Rieng giả: get_value, set_value, get_all, insert."""
	def __init__(self, dong=None):
		self.dong = [dict(x) for x in (dong or [])]

	def _khop(self, r, loc):
		for k, v in loc.items():
			if isinstance(v, list):
				if v[0] == "!=" and r.get(k) == v[1]:
					return False
			elif r.get(k) != v:
				return False
		return True

	def get_value(self, dt, loc, f=None, as_dict=False):
		if dt == "User":
			return "Người Giả"
		loc = loc if isinstance(loc, dict) else {"name": loc}
		for r in self.dong:
			if self._khop(r, loc):
				if isinstance(f, list):
					return {k: r.get(k) for k in f}
				return r.get(f)
		return None

	def set_value(self, dt, ten, gt, v=None):
		gt = gt if isinstance(gt, dict) else {gt: v}
		for r in self.dong:
			if r["name"] == ten:
				r.update(gt)

	def get_all(self, dt, filters=None, pluck=None, fields=None):
		ra = [r for r in self.dong if self._khop(r, filters or {})]
		return [r[pluck] for r in ra] if pluck else ra

	def insert(self, d):
		d = dict(d)
		d.setdefault("name", "ZR-%d" % (len(self.dong) + 1))
		self.dong.append(d)


def _gia(bang, cache):
	f = zr.frappe
	doc = lambda d: types.SimpleNamespace(insert=lambda **k: bang.insert(d))
	return [patch.object(f, "cache", lambda: cache), patch.object(f.db, "get_value", bang.get_value),
		patch.object(f.db, "set_value", bang.set_value), patch.object(f, "get_all", bang.get_all),
		patch.object(f, "get_doc", doc), patch.object(zr, "_co_bang", lambda: True),
		patch.object(zr, "now_datetime", lambda: "2026-12-16 09:12")]


def _voi(ps, ham):
	for p in ps:
		p.start()
	try:
		return ham()
	finally:
		for p in reversed(ps):
			p.stop()


@ca("v870 nối bằng mã: đúng mã thì nối đúng người đã lấy mã, mã dùng một lần, mã sai không nối, một mã chat chỉ thuộc một người")
def _noi():
	bang, c = _Bang([{"name": "ZR-1", "user": "cu@vi-du.vn", "chat_id": "u-may-chung", "bat": 1}]), _Cache()
	c.set_value("vgb_zr_ma:4821", "moi@vi-du.vn")
	c.set_value("vgb_zr_nguoi:moi@vi-du.vn", "4821")
	ps = _gia(bang, c)
	la("mã đúng", _voi(ps, lambda: zr.noi_bang_ma("u-may-chung", "4821", "2"))[0], "moi@vi-du.vn")
	moi = [r for r in bang.dong if r["user"] == "moi@vi-du.vn"][0]
	la("ghi mã chat, bot, bật", (moi["chat_id"], moi["bot"], moi["bat"]), ("u-may-chung", "2", 1))
	cu = [r for r in bang.dong if r["user"] == "cu@vi-du.vn"][0]
	la("người cũ dùng chung mã chat bị bỏ nối", (cu["chat_id"], cu["bat"]), ("", 0))
	la("mã đã dùng không nối lần hai", _voi(_gia(bang, c), lambda: zr.noi_bang_ma("u-khac", "4821", "1")), (None, None))
	la("mã sai", _voi(_gia(bang, c), lambda: zr.noi_bang_ma("u-khac", "0000", "1")), (None, None))
	la("người cũ nối lại thì sửa dòng cũ, không thêm dòng", (lambda: (c.set_value("vgb_zr_ma:1111", "cu@vi-du.vn"),
		_voi(_gia(bang, c), lambda: zr.noi_bang_ma("u-cu", "1111", "1")), len(bang.dong))[2])(), 2)


@ca("v870 điểm nhận của bot: chat riêng gửi mã thì nối và xếp tin trả lời; tin nhóm không gọi nối")
def _nhan():
	f = kz.frappe
	goi, xep = [], []

	def chay(cap):
		del goi[:], xep[:]
		with patch.object(f, "get_single", lambda *a: types.SimpleNamespace(get_password=lambda k, **kw: "a" * 20, get=lambda k: []), create=True), \
				patch.object(f, "request", types.SimpleNamespace(data=json.dumps(cap).encode()), create=True), \
				patch.object(f, "get_request_header", lambda k: "a" * 20, create=True), \
				patch.object(f, "local", types.SimpleNamespace(response={}), create=True), \
				patch.object(f.db, "sql", lambda q, *a, **k: [("[]",)] if "select value" in q else [], create=True), \
				patch.object(f.db, "set_single_value", lambda *a: None, create=True), \
				patch.object(f.db, "commit", lambda: None, create=True), \
				patch.object(f, "enqueue", lambda m, **k: xep.append((m, k)), create=True), \
				patch.object(kz, "now_datetime", lambda: "2026-12-16 09:12"), \
				patch.object(zr, "noi_bang_ma", lambda c, m, b: goi.append((c, m, b)) or ("nv@vi-du.vn", "Người Giả")):
			return kz.nhan()
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "VGB 4821", "from": {"display_name": "A"}}})
	la("gọi nối đúng mã chat, mã, bot", goi, [("u-9", "4821", "1")])
	la("xếp tin trả lời", xep, [("vagabond.zalo_rieng.tra_loi", {"queue": "short", "chat_id": "u-9", "user": "nv@vi-du.vn", "bot": "1"})])
	chay({"message": {"chat": {"id": "g-9", "chat_type": "GROUP"}, "text": "4821", "from": {"display_name": "A"}}})
	la("tin nhóm không gọi nối", goi, [])
	dung("tin nhóm vẫn trả lời mã nhóm như cũ", [m for m, _ in xep] == ["vagabond.kenh_zalo.chao_nhom"])
	chay({"message": {"chat": {"id": "u-9", "chat_type": "PRIVATE"}, "text": "chào", "from": {"display_name": "A"}}})
	la("chat riêng không phải mã thì không nối, không trả lời", (goi, xep), ([], []))


@ca("v870 _cac_nhom gộp nhóm và người; đọc người nối lỗi thì nhóm vẫn còn; hộp chọn nhóm chỉ thấy nhóm")
def _gop():
	nhom = [{"chat_id": "g-1", "ten_nhom": "Kho", "bat": 1}]
	nguoi = [zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)]
	with patch.object(kz, "_chi_nhom", lambda: [dict(x) for x in nhom]), patch.object(zr, "noi_nhan", lambda: nguoi):
		la("gộp", [r["chat_id"] for r in kz._cac_nhom()], ["g-1", "u-kho"])

	def hong():
		raise RuntimeError("bảng hỏng")
	with patch.object(kz, "_chi_nhom", lambda: [dict(x) for x in nhom]), patch.object(zr, "noi_nhan", hong):
		la("lỗi phần người thì nhóm vẫn đi", [r["chat_id"] for r in kz._cac_nhom()], ["g-1"])
	nguon = open(kz.__file__, encoding="utf-8").read()
	dung("hộp chọn nhóm đọc _chi_nhom", "return ds_nhom_chon(cm, _chi_nhom())" in nguon)


@ca("v870 hướng B: Zalo từ chối tin riêng thì bắn chuông app cho đúng người; gửi được thì xoá dấu lỗi; tin nhóm và Chưa rõ không bắn")
def _du_phong():
	ban, xoa = [], []
	with patch.object(zr, "bao_du_phong", lambda u, nd, loi: ban.append((u, nd, loi))), \
			patch.object(zr, "da_gui_duoc", lambda u: xoa.append(u)), patch.object(kz.frappe.db, "commit", lambda: None, create=True):
		nguoi = {"rieng": 1, "user": "nv@vi-du.vn"}
		kz._sau_gui_rieng(nguoi, "Lỗi", "Zalo báo lỗi -201", "✅ VIỆC CẦN LÀM\nMở: /x")
		kz._sau_gui_rieng(nguoi, "Chưa rõ", "hết giờ", "t")
		kz._sau_gui_rieng({"chat_id": "g-1"}, "Lỗi", "x", "t")
		kz._sau_gui_rieng(nguoi, "Đã gửi", "", "t")
	la("chỉ một lần bắn, đúng người", [b[0] for b in ban], ["nv@vi-du.vn"])
	la("gửi được thì xoá dấu lỗi", xoa, ["nv@vi-du.vn"])
	nguon = open(kz.__file__, encoding="utf-8").read()
	dung("_gui_mot gọi _sau_gui_rieng sau khi ghi kết quả", "_sau_gui_rieng(n, tt, loi, r.get(\"noi_dung\"))" in nguon)


def _ma_gd():
	"""Một mã tin nguồn chỉ tới Ban giám đốc (không tới Kho)."""
	gd = zr.dong_noi_nhan(_nguoi("gd@vi-du.vn", "Ban Giám đốc", chat="u-gd"), TG)
	kho = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)
	return next(m for m in kz.TIN if kz.chon_nhom([gd], None, None, m) and not kz.chon_nhom([kho], None, None, m))


@ca("v870 Codex #822: tin xếp hàng chỉ gửi người riêng nếu lúc gửi người đó còn nhận mã tin (tắt loại, đổi bộ phận thì bỏ)")
def _con_nhan():
	kho = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)
	dung("tin kho chuyển còn nhận", kz.rieng_con_nhan(kho, "kho_chuyen_chua_nhan"))
	dung("tin giám đốc không nhận", not kz.rieng_con_nhan(kho, _ma_gd()))
	dung("tin không mã không nhận", not kz.rieng_con_nhan(kho, ""))
	tat = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho", tat=kz.GOP["kho_chuyen_chua_nhan"]), TG)
	dung("đã tắt loại thì tin đang xếp không gửi", not kz.rieng_con_nhan(tat, "kho_chuyen_chua_nhan"))
	dung("dòng nhóm giữ luật cũ", kz.rieng_con_nhan({"chat_id": "g-1", "bat": 1}, _ma_gd()))


@ca("v870 Codex #822 P1: _gui_mot bỏ dòng Chờ gửi của mã tin người riêng không còn nhận, không gọi Zalo")
def _gui_mot_bo():
	kho = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)
	ghi, goi = [], []
	f = kz.frappe
	with patch.object(kz, "_nhan_mot", lambda t: {"name": t, "chat_id": "u-kho", "loai": "viec", "noi_dung": "x",
			"ma_tin": _ma_gd(), "ma_lo": "L"}), \
			patch.object(f.db, "set_value", lambda dt, t, gt, *a: ghi.append(gt), create=True), \
			patch.object(f.db, "commit", lambda: None, create=True), \
			patch.object(kz, "now_datetime", lambda: "2026-12-16 09:12"), \
			patch.object(kz, "_gui_zalo", lambda *a: goi.append(a) or ("Đã gửi", "")):
		kz._gui_mot("T-1", {"u-kho": kho}, "10:00")
	la("bỏ qua với lý do", [(g["trang_thai"], g.get("loi")) for g in ghi], [(kz.BO_QUA, kz.RIENG_THOI_NHAN)])
	la("không gọi Zalo", goi, [])


def _xa(ham, ten_nhan, n, dong):
	"""Chạy xa_gio_im / xa_tin_gom thật với một nơi nhận; trả (dòng đưa đi gửi, n truyền vào, dòng bỏ)."""
	f = kz.frappe
	gui, bo = [], []
	with patch.object(kz, "_bat", lambda: True), patch.object(kz, "_cac_nhom", lambda: [n]), \
			patch.object(kz, ten_nhan, lambda *a: [_Dong(d) for d in dong]), \
			patch.object(kz, "_bo_hoan_nhom_tat", lambda *a: None), patch.object(kz, "_con_can", lambda *a: True), \
			patch.object(kz, "_soan_lai", lambda t, r: r.get("noi_dung")), \
			patch.object(kz, "trong_gio_im", lambda *a: False), \
			patch.object(f, "generate_hash", lambda **k: "L", create=True), \
			patch.object(f.db, "set_value", lambda dt, t, gt, *a: bo.append(t), create=True), \
			patch.object(f.db, "commit", lambda: None, create=True), \
			patch.object(kz, "now_datetime", lambda: __import__("datetime").datetime(2026, 12, 16, 10, 0)), \
			patch.object(kz, "_gui_cac_phan", lambda chat, con, cp, ma, giu, nn=None: gui.append(([c.name for c in con], nn))):
		ham()
	return gui, bo


class _Dong(dict):
	def __getattr__(self, k):
		return self.get(k)


@ca("v870 Codex #822: xả giờ im và xả tin gom bỏ tin người riêng không còn nhận, và truyền nơi nhận để bắn chuông dự phòng")
def _xa_lo():
	kho = zr.dong_noi_nhan(_nguoi("kho1@vi-du.vn", "Kho", chat="u-kho"), TG)
	dong = [{"name": "T-kho", "noi_dung": "✅ VIỆC\nMở: /a", "ma_tin": "kho_chuyen_chua_nhan", "anh": ""},
		{"name": "T-gd", "noi_dung": "✅ VIỆC GĐ\nMở: /b", "ma_tin": _ma_gd(), "anh": ""}]
	for ham, nhan in ((kz.xa_gio_im, "_nhan_lo"), (kz.xa_tin_gom, "_nhan_lo_gom")):
		gui, bo = _xa(ham, nhan, kho, dong)
		la(ham.__name__ + ": chỉ gửi tin kho", [g[0] for g in gui], [["T-kho"]])
		la(ham.__name__ + ": truyền nơi nhận riêng", gui[0][1].get("user"), "kho1@vi-du.vn")
		la(ham.__name__ + ": tin giám đốc ghi bỏ", bo, ["T-gd"])


@ca("v870 Codex #822 P2: lô gộp (giờ im, gom) gửi riêng bị Zalo từ chối thì bắn chuông app; gửi được thì xoá lỗi; lô nhóm không bắn")
def _lo_du_phong():
	f = kz.frappe
	ban = []
	con = [_Dong({"name": "T-1"})]
	for nn, tt, mong in (({"rieng": 1, "user": "nv@vi-du.vn"}, "Lỗi", [("Lỗi", "nv@vi-du.vn")]),
			({"rieng": 1, "user": "nv@vi-du.vn"}, "Đã gửi", [("Đã gửi", "nv@vi-du.vn")]), ({"chat_id": "g-1"}, "Lỗi", [])):
		del ban[:]
		with patch.object(kz, "_moc_chua_ro", lambda *a: True), patch.object(kz, "_gui_zalo", lambda *a: (tt, "x")), \
				patch.object(f.db, "set_value", lambda *a: None, create=True), patch.object(f.db, "commit", lambda: None, create=True), \
				patch.object(kz, "now_datetime", lambda: "2026-12-16 09:12"), \
				patch.object(zr, "bao_du_phong", lambda u, nd, loi: ban.append(("Lỗi", u))), \
				patch.object(zr, "da_gui_duoc", lambda u: ban.append(("Đã gửi", u))):
			kz._gui_cac_phan("u-1", con, [("tin", [0], "")], "L", "Hoãn giờ im", nn)
		la("kết quả %s" % tt, ban, mong)


@ca("v870 Codex #822 P1: Zalo đổi chủ thì bỏ tin chưa gửi của mã chat đó; cùng người nối lại đúng Zalo thì giữ; Ngừng nhận cũng bỏ")
def _doi_chu():
	bo = []
	def chay(bang, ma, user, chat):
		c = _Cache()
		c.set_value("vgb_zr_ma:" + ma, user)
		_voi(_gia(bang, c) + [patch.object(zr, "bo_tin_cho", lambda x: bo.append(x))], lambda: zr.noi_bang_ma(chat, ma, "1"))
	bang = _Bang([{"name": "ZR-1", "user": "gd@vi-du.vn", "chat_id": "u-chung", "bat": 1}])
	chay(bang, "4821", "kho1@vi-du.vn", "u-chung")
	la("người khác nối Zalo của giám đốc: bỏ tin của mã chat đó", bo, ["u-chung"])
	del bo[:]
	chay(bang, "1111", "kho1@vi-du.vn", "u-chung")
	la("cùng người nối lại đúng Zalo đang nhận: giữ", bo, [])
	del bo[:]
	chay(bang, "2222", "kho1@vi-du.vn", "u-moi")
	la("chuyển sang Zalo khác: bỏ tin ở Zalo mới (chưa của ai) và Zalo cũ", sorted(bo), ["u-chung", "u-moi"])
	del bo[:]
	bang2 = _Bang([{"name": "ZR-9", "user": "nv@vi-du.vn", "chat_id": "u-9", "bat": 1}])
	f = zr.frappe
	with patch.object(f, "session", types.SimpleNamespace(user="nv@vi-du.vn"), create=True):
		_voi(_gia(bang2, _Cache()) + [patch.object(zr, "bo_tin_cho", lambda x: bo.append(x)),
			patch.object(zr, "_chi_dang_nhap", lambda: None),
			patch.object(zr, "_ban_ghi", lambda u: dict(bang2.dong[0]))], zr.ngung)
	la("Ngừng nhận: bỏ tin của Zalo đó", bo, ["u-9"])
	la("Ngừng nhận: bỏ mã chat", (bang2.dong[0]["chat_id"], bang2.dong[0]["bat"]), ("", 0))


@ca("v870 đếm màn Ai đã nhận tin Zalo; trạng thái từng người")
def _dem():
	ds = [{"tt": "noi", "bo_phan": ["Kho"]}, {"tt": "chua", "bo_phan": ["Kho"]}, {"tt": "loi", "bo_phan": ["Bếp"]},
		{"tt": "chua", "bo_phan": []}]
	la("đếm", zr.tong_hop(ds), {"tt": {"tat_ca": 4, "noi": 1, "chua": 2, "loi": 1},
		"bp": {"Kho": 2, "Bếp": 1, "Chưa gắn bộ phận": 1}})
	la("trạng thái", [zr.trang_thai_nguoi(a, b) for a, b in ((0, ""), (1, ""), (1, "Zalo báo lỗi"), (0, "x"))], ["chua", "noi", "loi", "chua"])
	m = zr.sinh_ma({"%04d" % i for i in range(1000, 9999)})
	dung("sinh mã tránh mã đang dùng", m in (None, "9999"))


@ca("v870 màn app Nhận tin việc qua Zalo và Ai đã nhận tin Zalo chạy thật trong DOM giả (hanh_vi/zalo_rieng_870.js)")
def _man():
	js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "zalo_rieng_870.js")
	try:
		r = subprocess.run(["node", js], capture_output=True, text=True, timeout=120)
	except FileNotFoundError:
		dung("máy không có node: bỏ qua ca hành vi", True)
		return
	dung("node chạy xanh:\n" + (r.stdout + r.stderr)[-3000:], r.returncode == 0)
