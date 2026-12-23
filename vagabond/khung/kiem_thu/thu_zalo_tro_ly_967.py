# -*- coding: utf-8 -*-
"""v967 bot Zalo hỗ trợ nhân viên (anh Việt 22/12/2026): đọc chữ và ảnh, trả lời theo sổ tay, chuyển giám đốc.

Chạy hàm THẬT của zalo_tro_ly và kenh_zalo.nhan; thay Frappe, Zalo và mô hình bằng bản giả. Cột nhật ký, khoá
dòng và quyền thật kiểm ở khung/kiem_that/thu_zalo_tro_ly_967.py. Tên, mã chat là dữ liệu giả.
"""
import json
import sys
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import vagabond  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import zalo_rieng as zr  # noqa: E402
from vagabond import zalo_tro_ly as Z  # noqa: E402
from vagabond import zalo_tro_ly_thuan as T  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_rieng_870 import _Cache  # noqa: E402

NV, GD = "nv@vi-du.vn", "gd@vi-du.vn"


class ExitStack(object):
	"""Mở nhiều patch một lượt, đóng ngược thứ tự."""

	def __enter__(self):
		self.ds = []
		return self

	def enter_context(self, p):
		p.start()
		self.ds.append(p)

	def __exit__(self, *a):
		for p in reversed(self.ds):
			p.stop()
		return False


ANH = "https://anh.vi-du.vn/a.jpg"


def _tin(chu=None, anh=None, loai="PRIVATE", chat="u-nv", tu="u-nv", ma=None, **k):
	m = dict({"chat": {"id": chat, "chat_type": loai}, "from": {"id": tu, "display_name": "Lan"}}, **k)
	if chu is not None:
		m["text"] = chu
	if anh:
		m["photo_url"] = anh
	if ma:
		m["message_id"] = ma
	return {"message": m}


@ca("v967 đọc tin Zalo: chữ, ảnh kèm chú thích, ảnh trong nhóm, ghi âm; bỏ tin của bot và tin không có chat")
def _doc():
	la("chữ", T.doc_tin(_tin("in tem ở đâu", ma="m1")), {"chat_id": "u-nv", "nhom": 0, "nguoi": "u-nv", "chu": "in tem ở đâu", "anh": [], "ma": "m1", "khac": 0})
	r = T.doc_tin(_tin(anh=ANH, caption="lỗi này là sao"))
	la("ảnh kèm chú thích", (r["chu"], r["anh"]), ("lỗi này là sao", [ANH]))
	la("ảnh dạng danh sách, bỏ trùng, tối đa 3", T.doc_tin(_tin(photo=[ANH, {"url": ANH}, "b", "c", "d"]))["anh"], [ANH, "b", "c"])
	r = T.doc_tin(_tin("@Bot hỏi", loai="GROUP", chat="g-1", tu="u-nv"))
	la("nhóm: người hỏi là người nhắn, không phải nhóm", (r["nhom"], r["chat_id"], r["nguoi"]), (1, "g-1", "u-nv"))
	la("ghi âm", T.doc_tin(_tin(voice_url="x"))["khac"], 1)
	la("dạng result", T.doc_tin({"result": _tin("a b")})["chu"], "a b")
	for x in (None, {}, {"message": "x"}, _tin("x", chat=""), {"message": {"chat": {"id": "u", "chat_type": "PRIVATE"}, "from": {"is_bot": True}, "text": "x"}}):
		la("bỏ %r" % (x,), T.doc_tin(x), None)


@ca("v967 câu đáp lời thì im; câu có nội dung thì không bị nuốt; báo sai; lệnh giám đốc phải có dấu #")
def _phan_loai():
	la("đáp lời", [T.la_xa_giao(x) for x in ("ok", "Dạ em cảm ơn ạ", "vâng anh", "👍")], [True] * 4)
	la("câu hỏi thật", [T.la_xa_giao(x) for x in ("in tem", "được không anh?", "ok nhưng nút Lưu mờ", "em biết rồi mà máy báo lỗi")], [False] * 4)
	la("báo sai", [T.la_bao_sai(x) for x in ("sai", "Sai rồi!", "chưa đúng", "sai ở nút nào")], [True, True, True, False])
	la("lệnh", [T.doc_lenh(x) for x in ("#12 ok", "# 12: cho nghỉ nhé", "#12", "12 đơn web ở đâu", "hỏi #12 là gì")],
		[(12, "ok"), (12, "cho nghỉ nhé"), (12, ""), None, None])
	la("đồng ý nháp", [T.la_dong_y_nhap(x) for x in ("OK", "gửi đi.", "ok nhưng mai")], [True, True, False])


@ca("v967 đọc bước hiểu tin: JSON hỏng thì None, câu rỗng giữ chữ người nhắn, câu soạn sẵn chỉ khi cần quyết")
def _hieu():
	la("đủ", T.doc_hieu('x {"loai":"hoi","cau_hoi":"In tem","anh":"màn Kho","soan_san":"đồng ý"} y', "a"),
		{"loai": "hoi", "cau_hoi": "In tem", "anh": "màn Kho", "soan_san": ""})
	la("câu rỗng", T.doc_hieu('{"loai":"can_quyet","cau_hoi":"","soan_san":"Nghỉ ngày nào?"}', "xin nghỉ")["cau_hoi"], "xin nghỉ")
	la("hỏng", [T.doc_hieu(x, "a") for x in ("", "[]", "{x}", '{"loai":"la"}', None)], [None] * 5)
	la("chỉ ảnh mà không ra câu hỏi", T.doc_hieu('{"loai":"hoi"}', ""), None)
	dung("ghép câu trước", "Câu hỏi trước: in tem" in T.loi_nguoi("rồi sao nữa", {"hoi": "in tem", "anh": ""}))


@ca("v967 câu gửi Zalo: nút, bảng, chữ đậm thành chữ trơn, địa chỉ màn thành link; tin dài cắt không mất chữ")
def _chu():
	t = T.thanh_chu("## Bước\n1. Bấm [[Lưu]] ở **Kho** (/kho), rồi [[desk:Submit]].\n| Nợ | Có |\n|---|---|\n| 632 | 155 |\nsáng/chiều", "https://app.vi-du.vn/")
	la("chữ trơn", t, 'Bước\n1. Bấm "Lưu" ở Kho (https://app.vi-du.vn/kho ), rồi "Submit".\n- Nợ: Có\n- 632: 155\nsáng/chiều')
	dai = "\n".join("dòng %d " % i + "x" * 90 for i in range(60)) + "\n" + "y" * 4500
	p = T.chia_tin(dai)
	dung("mỗi phần trong giới hạn", all(0 < len(x) <= 2000 for x in p))
	la("không mất chữ", "".join(p).replace("\n", ""), dai.replace("\n", ""))
	la("rỗng", T.chia_tin(""), [])
	dung("câu do giám đốc quyết phải chuyển", T.nen_chuyen("Việc này do Giám đốc quyết. Vui lòng hỏi trực tiếp."))


def _nhan_tin(c, goi, bat=1, ai=None):
	ai = {"u-nv": NV} if ai is None else ai
	c.make_key = lambda k: k

	def dat(k, v, nx=False, ex=None):
		if nx and k in c.d:
			return None
		c.d[k] = v
		return True
	c.set = dat
	with patch.object(Z.frappe, "cache", lambda: c), patch.object(Z, "dang_bat", lambda: bool(bat)), patch.object(Z, "nguoi_cua", ai.get):
		return Z.nhan_tin(goi, "1")


@ca("v967 nhận tin: tắt thì không đọc; người chưa nối không được trả lời; Zalo gọi lại cùng tin chỉ xử một lần; ảnh và câu nhắn rời được ghép")
def _nhan():
	c = _Cache()
	la("tắt", (_nhan_tin(c, _tin("in tem ở đâu"), bat=0), c.d), (None, {}))
	la("chat riêng của người lạ", _nhan_tin(c, _tin("in tem ở đâu"), ai={}), None)
	r = _nhan_tin(c, _tin("in tem ở đâu", ma="m1"))
	la("câu hỏi", r, {"chat_id": "u-nv", "nguoi": "u-nv", "nhom": 0, "bot": "1", "user": NV, "viec": "hoi", "chu": "in tem ở đâu", "anh": []})
	la("gọi lại cùng tin", _nhan_tin(c, _tin("in tem ở đâu", ma="m1")), None)
	r = _nhan_tin(c, _tin(anh=ANH, ma="m2"))
	la("câu trước, ảnh sau", (r["viec"], r["chu"], r["anh"]), ("hoi", "in tem ở đâu", [ANH]))
	c = _Cache()
	la("ảnh trước thì hỏi lại", _nhan_tin(c, _tin(anh=ANH, ma="m3"))["viec"], "cho_hoi")
	la("ảnh thứ hai không hỏi lại nữa", _nhan_tin(c, _tin(anh=ANH + "2", ma="m4")), None)
	la("đáp lời không nuốt ảnh", _nhan_tin(c, _tin("dạ", ma="m5")), None)
	la("câu sau lấy đủ hai ảnh", _nhan_tin(c, _tin("lỗi này là sao", ma="m6"))["anh"], [ANH, ANH + "2"])
	la("câu kế không dính ảnh cũ", _nhan_tin(c, _tin("in tem ở đâu", ma="m7"))["anh"], [])
	la("ghi âm", (_nhan_tin(c, _tin(voice_url="x", ma="m8"))["viec"], _nhan_tin(c, _tin(voice_url="x", ma="m9"))), ("khong_doc_duoc", None))
	la("người lạ trong nhóm nhắc một lần", (_nhan_tin(c, _tin("@Bot a b", loai="GROUP", chat="g-1", tu="u-la"))["viec"],
		_nhan_tin(c, _tin("@Bot a b", loai="GROUP", chat="g-1", tu="u-la"))), ("chua_noi", None))


def _cua(cap, hoi, nhom=(), gui_link=False):
	"""Gọi thật kenh_zalo.nhan, trả các việc đã xếp."""
	f, xep = kz.frappe, []
	st = types.SimpleNamespace(get_password=lambda k, **kw: "a" * 20, get=lambda k: [types.SimpleNamespace(as_dict=lambda x=x: {"chat_id": x}) for x in nhom] if k == "zalo_nhom" else [])
	with ExitStack() as s:
		for o, t, v in ((f, "get_single", lambda *a: st), (f, "request", types.SimpleNamespace(data=json.dumps(cap).encode())),
				(f, "get_request_header", lambda k: "a" * 20), (f, "local", types.SimpleNamespace(response={})),
				(f.db, "sql", lambda q, *a, **k: [("[]",)] if "select value" in q else []), (f.db, "set_single_value", lambda *a: None),
				(f.db, "commit", lambda: None), (f, "enqueue", lambda m, **k: xep.append((m, k))), (f, "log_error", lambda *a, **k: None),
				(kz, "now_datetime", lambda: "2026-12-22 09:12"), (zr, "can_gui_link", lambda c: gui_link), (Z, "nhan_tin", hoi), (Z, "dang_bat", lambda: True),
				(zr, "noi_bang_ma", lambda c, m, b: (NV, "Lan"))):
			s.enter_context(patch.object(o, t, v, create=True))
		la("điểm nhận trả ok", kz.nhan(), {"ok": True})
	return [m.split(".", 1)[1] for m, _ in xep]


@ca("v967 điểm nhận: câu hỏi xếp cho bot trả lời; mã nối và link nối giữ nguyên; nhóm chưa khai vẫn trả mã nhóm; phần mới lỗi không chặn điểm nhận")
def _diem_nhan():
	hoi = lambda goi, bot: {"chat_id": "x"}
	la("chat riêng", _cua(_tin("in tem ở đâu"), hoi), ["zalo_tro_ly.tra_loi"])
	la("mã 4 số vẫn là mã nối", _cua(_tin("4821"), hoi), ["zalo_rieng.tra_loi"])
	la("chưa nối thì gửi link", _cua(_tin("hi"), hoi, gui_link=True), ["zalo_rieng.gui_link"])
	la("nhóm đã khai", _cua(_tin("@Bot in tem", loai="GROUP", chat="g-1"), hoi, nhom=("g-1",)), ["zalo_tro_ly.tra_loi"])
	la("nhóm chưa khai", _cua(_tin("@Bot in tem", loai="GROUP", chat="g-2"), hoi, nhom=("g-1",)), ["kenh_zalo.chao_nhom"])

	def hong(goi, bot):
		raise RuntimeError("hong")
	la("lỗi phần mới", (_cua(_tin("hi"), hong), _cua(_tin("@Bot a", loai="GROUP", chat="g-1"), hong, nhom=("g-1",))), ([], ["kenh_zalo.chao_nhom"]))


class _The:
	"""Một lượt chạy tra_loi với mô hình, Zalo, nhật ký giả."""

	def __init__(self, hieu=None, tra=None, user=NV, gd=(GD, "u-gd", "1"), hong=(), bat=True, chu=None, vai=("Giám đốc",)):
		# chu: ai đang đứng tên từng Zalo lúc CHẠY NỀN (nhận tin xong có thể đã đổi).
		self.bat, self.chu, self.vai = bat, {"u-nv": NV, "u-gd": GD} if chu is None else chu, vai
		self.gui, self.nk, self.ghi, self.hoi, self.ai, self.c = [], [], [], [], [], _Cache()
		self.hieu, self.tra, self.user, self.gd, self.hong, self.dong = hieu, tra, user, gd, hong, []

	def _zalo(self, chat, chu, anh=None, bot=None):
		self.gui.append((chat, chu, anh))
		return ("Lỗi", "từ chối") if chat in self.hong or (anh and "anh" in self.hong) else ("Đã gửi", "")

	def _tra(self, cau, kenh=None):
		self.hoi.append((cau, kenh, self.dang))
		if isinstance(self.tra, Exception):
			raise self.tra
		return dict(self.tra, nhat_ky="NK-1")

	def chay(self, chu, anh=(), khoi=None, chat="u-nv", nhom=0, viec="hoi", tu=None):
		f = Z.frappe
		self.dang = "may"

		def dat(u):
			self.dang = u
			self.ai.append(u)
		tl = types.SimpleNamespace(NHAT_KY="NK", soat_han_muc=lambda c: None, tra_cuu=self._tra,
			ghi_nhat_ky_zalo=lambda *a: self.nk.append(a) or "NK-2")
		lib = types.SimpleNamespace(cfg=lambda: {}, key=lambda *a: "k")
		naming = types.SimpleNamespace(getseries=lambda k, n: "12")
		from vagabond import lien_ket_app
		db = types.SimpleNamespace(set_value=lambda dt, n, v, x=None: self.ghi.append((n, v if x is None else {v: x})), commit=lambda: None, rollback=lambda: None,
			sql=lambda *a, **k: [types.SimpleNamespace(**d) for d in self.dong],
			get_value=lambda dt, n, *a, **k: "Lan" if dt == "User" else types.SimpleNamespace(chat_id="u-nv", bot="1", get=lambda k: "u-nv"))
		with ExitStack() as s:
			s.enter_context(patch.dict(sys.modules, {"vagabond.tro_ly": tl, "vagabond.lib": lib, "frappe.model.naming": naming}))
			for o, t, v in ((vagabond, "tro_ly", tl), (vagabond, "lib", lib), (f, "db", db), (f, "cache", lambda: self.c), (f, "set_user", dat),
					(f, "session", types.SimpleNamespace(user="may")), (f, "log_error", lambda *a, **k: None), (f, "get_traceback", lambda: ""),
					(kz, "_gui_zalo", self._zalo), (kz, "_goi", lambda *a: None), (lien_ket_app, "goc_app", lambda: "https://a.vn"),
					(Z, "_tai_anh", lambda ds: khoi if khoi is not None else [{"type": "image"}] * len(ds)), (Z, "_hieu", lambda c, chu, k, tr: self.hieu),
					(Z, "nguoi_nhan", lambda: self.gd), (Z, "dang_bat", lambda: self.bat), (Z, "nguoi_cua", self.chu.get),
					(f, "get_roles", lambda *a: list(self.vai))):
				s.enter_context(patch.object(o, t, v, create=True))
			Z.tra_loi(chat, tu or ("u-gd" if self.user == GD else "u-nv"), nhom, "1", self.user, viec, chu, list(anh))
		return self


HOI = {"loai": "hoi", "cau_hoi": "In tem ở đâu", "anh": "màn Kho", "soan_san": ""}
QUYET = {"loai": "can_quyet", "cau_hoi": "Xin giảm giá cho khách quen", "anh": "", "soan_san": "Đơn nào, giảm vì lý do gì?"}


@ca("v967 trả lời: câu cách dùng app tra sổ tay bằng tài khoản người hỏi, kèm điều đọc được trên ảnh; gợi ý có nhãn; giám đốc không bị làm phiền")
def _tra():
	t = _The(HOI, {"loai": "so_tay", "tra_loi": "Bấm [[In tem]] (/kho)."}).chay("in sao", [ANH])
	la("tra đúng câu, đúng người", t.hoi, [("In tem ở đâu\nTrên ảnh: màn Kho", "Zalo", NV)])
	la("trả về chat hỏi", t.gui, [("u-nv", 'Bấm "In tem" (https://a.vn/kho ).' + T.CUOI_CAU, None)])
	la("trả lại tài khoản máy", t.ai, [NV, "may"])
	t = _The(HOI, {"loai": "goi_y", "tra_loi": "Nên mở thử:"}).chay("in sao")
	dung("gợi ý có nhãn", t.gui[0][1].startswith(T.NHAN_GOI_Y) and len(t.gui) == 1)
	la("không hiểu được tin thì tra nguyên chữ", _The(None, {"loai": "so_tay", "tra_loi": "a"}).chay("in sao").hoi[0][0], "in sao")
	la("ảnh hỏng thì nói rõ, không đoán", (lambda t: (t.gui, t.hoi))(_The(HOI).chay("lỗi gì", [ANH], khoi=[])), ([("u-nv", T.CAU_ANH_HONG, None)], []))
	t = _The(HOI, Z.frappe.ValidationError("Tài khoản Anthropic hết số dư, vào Billing")).chay("in sao")
	la("lỗi kỹ thuật không lộ cho nhân viên", t.gui, [("u-nv", T.CAU_BAN, None)])
	t = _The(HOI, RuntimeError("x")).chay("in sao")
	la("lỗi lạ: báo bận, vẫn trả lại tài khoản máy", (t.gui, t.ai[-1]), ([("u-nv", T.CAU_BAN, None)], "may"))


@ca("v967 chuyển giám đốc: việc cần quyết không gọi bước trả lời, tới đúng giám đốc kèm ảnh và câu soạn sẵn; gửi hỏng thì không nói là đã chuyển")
def _chuyen():
	t = _The(QUYET).chay("giảm giá được không", [ANH])
	la("không tra sổ tay", (t.hoi, t.nk), ([], [("Xin giảm giá cho khách quen", "", "chuyen")]))
	la("giám đốc nhận kèm ảnh, người hỏi được báo", [(x[0], x[2]) for x in t.gui], [("u-gd", ANH), ("u-nv", None)])
	dung("có tên, câu, câu soạn, số", all(x in t.gui[0][1] for x in ("Lan", "Xin giảm giá", "Đơn nào", "#12 ok")))
	la("báo đã chuyển", t.gui[1][1], T.cau_da_chuyen(12))
	la("lưu trước khi gửi", t.ghi[0], ("NK-2", {"so_chuyen": 12, "nguoi_giu": GD, "cau_soan": QUYET["soan_san"], "trang_thai_chuyen": "Chờ giám đốc"}))
	la("ảnh bị từ chối thì gửi chữ", [(x[0], x[2]) for x in _The(QUYET, hong=("anh",)).chay("a", [ANH]).gui], [("u-gd", ANH), ("u-gd", None), ("u-nv", None)])
	for ten, t in (("Zalo từ chối", _The(QUYET, hong=("u-gd",))), ("giám đốc chưa nối", _The(QUYET, gd=(GD, "", "")))):
		t.chay("a")
		la(ten, (t.gui[-1][1], t.ghi[-1][1]), (T.CAU_CHUA_CHUYEN, {"trang_thai_chuyen": "Chưa chuyển được"}))
	for r in ({"loai": "thieu", "tra_loi": "Sổ tay chưa có"}, {"loai": "so_tay", "tra_loi": "Việc này do giám đốc quyết."}):
		t = _The(HOI, r).chay("a b")
		la("chuyển: " + r["loai"], ([x[0] for x in t.gui], t.ghi[0][0], "Câu soạn sẵn" in t.gui[0][1]), (["u-gd", "u-nv"], "NK-1", False))
	t = _The(HOI, {"loai": "thieu", "tra_loi": "Sổ tay chưa có mục này."}, user=GD).chay("a b")
	la("giám đốc tự hỏi thì trả lời luôn, không tự chuyển cho mình", t.gui, [("u-nv", "Sổ tay chưa có mục này.", None)])
	la("ngoài phạm vi không chuyển", [x[0] for x in _The(HOI, {"loai": "ngoai", "tra_loi": "x"}).chay("a b").gui], ["u-nv"])


def _dong(**k):
	return dict({"name": "NK-9", "owner": NV, "cau_hoi": "Xin nghỉ\nTrên ảnh: x", "cau_soan": "Nghỉ ngày nào?", "trang_thai_chuyen": "Chờ giám đốc"}, **k)


@ca("v967 giám đốc trả lời: ok gửi câu soạn sẵn, chữ khác gửi nguyên chữ; trả lời rồi, gửi hỏng, không có câu soạn thì báo thật; trong nhóm không nhận lệnh")
def _gd():
	def thu(chu, dong, **k):
		t = _The(HOI, {"loai": "ngoai", "tra_loi": "câu thường"}, user=GD, **k)
		t.dong = dong
		return t.chay(chu, chat="u-gd")
	t = thu("#12 ok", [_dong()])
	la("gửi câu soạn", [(x[0], x[1]) for x in t.gui], [("u-nv", "Giám đốc trả lời câu: Xin nghỉ\n\nNghỉ ngày nào?"), ("u-gd", "Đã gửi cho Lan.")])
	la("ghi đã trả lời", t.ghi, [("NK-9", {"trang_thai_chuyen": "Đã trả lời", "gd_tra_loi": "Nghỉ ngày nào?"})])
	dung("chữ riêng", thu("#12 Được em", [_dong()]).gui[0][1].endswith("Được em"))
	for ten, chu, d, k, co in (("đã trả lời", "#12 ok", _dong(trang_thai_chuyen="Đã trả lời"), {}, "đã trả lời rồi"),
			("không có câu soạn", "#12 ok", _dong(cau_soan=""), {}, "chưa có câu soạn sẵn"), ("thiếu chữ", "#12", _dong(), {}, "chưa có câu soạn sẵn")):
		t = thu(chu, [d], **k)
		la(ten, (len(t.gui), t.gui[0][0], co in t.gui[0][1], t.ghi), (1, "u-gd", True, []))
	t = thu("#12 ok", [_dong()], hong=("u-nv",))
	la("Zalo từ chối: không ghi đã trả lời", ("Chưa gửi được" in t.gui[-1][1], t.ghi), (True, []))
	la("số không phải của mình thì là câu hỏi thường", thu("#12 ok", []).gui, [("u-gd", "câu thường", None)])
	t = _The(HOI, {"loai": "ngoai", "tra_loi": "x"}, user=GD)
	t.dong = [_dong()]
	la("trong nhóm không nhận lệnh", [x[0] for x in t.chay("#12 ok", chat="g-1", nhom=1).gui], ["g-1"])


@ca("v967 Codex #954: tin đã vào hàng đợi rồi mới tắt bot, tắt tài khoản hay đổi chủ Zalo thì không đọc, không gọi mô hình, không gửi")
def _kiem_lai():
	so = {"loai": "so_tay", "tra_loi": "a"}
	for ten, k in (("tắt bot", {"bat": False}), ("tắt tài khoản hoặc bỏ nối", {"chu": {}}), ("Zalo đổi chủ", {"chu": {"u-nv": "khac@vi-du.vn"}})):
		for viec in ("hoi", "khong_doc_duoc", "cho_hoi"):
			t = _The(HOI, so, **k).chay("in sao", [ANH], viec=viec)
			la("%s, %s" % (ten, viec), (t.gui, t.hoi, t.nk, t.ghi, t.ai), ([], [], [], [], []))
	la("câu nhắc người chưa nối: vẫn gửi", [x[1] for x in _The(user=None, chu={}).chay("", viec="chua_noi", tu="u-la").gui], [T.CAU_NHOM_CHUA_NOI])
	la("người chưa nối vừa nối xong: khỏi nhắc", _The(user=None, chu={"u-la": NV}).chay("", viec="chua_noi", tu="u-la").gui, [])
	la("đang bật, đúng chủ: trả lời", len(_The(HOI, so).chay("in sao").gui), 1)


@ca("v967 Codex #954: giám đốc trả lời câu của người đã nghỉ thì không gửi, không ghi đã trả lời; người không còn là giám đốc không trả lời thay được")
def _gd_kiem_lai():
	for ten, chu in (("đã nghỉ", {"u-gd": GD}), ("Zalo nay của người khác", {"u-gd": GD, "u-nv": "khac@vi-du.vn"})):
		t = _The(HOI, {"loai": "ngoai", "tra_loi": "x"}, user=GD, chu=chu)
		t.dong = [_dong()]
		t.chay("#12 ok", chat="u-gd")
		la(ten, ([x[0] for x in t.gui], "chưa gửi được" in t.gui[0][1], t.ghi), (["u-gd"], True, []))
	t = _The(HOI, {"loai": "ngoai", "tra_loi": "câu thường"}, user=GD, vai=("Sales User",))
	t.dong = [_dong()]
	la("hết vai giám đốc", (t.chay("#12 ok", chat="u-gd").gui, t.ghi), ([("u-gd", "câu thường", None)], []))


@ca("v967 báo sai: cắm cờ đúng câu vừa trả lời, không gọi mô hình")
def _sai():
	t = _The(HOI, {"loai": "so_tay", "tra_loi": "a"}).chay("in sao")
	t.gui, t.hoi = [], []
	t.chay("sai rồi")
	la("cờ", (t.ghi[-1], t.gui, t.hoi), (("NK-1", {"bao_loi": 1, "ly_do_bao_loi": "Báo sai trên Zalo"}), [("u-nv", T.CAU_GHI_SAI, None)], []))


@ca("v967 tải ảnh: chỉ link https tên miền, không theo chuyển hướng, đúng là ảnh, không quá cỡ")
def _anh():
	goi = []

	class R:
		def __init__(self, ma, b):
			self.status_code, self.b = ma, b

		def __enter__(self):
			return self

		def __exit__(self, *a):
			return False

		def iter_content(self, n):
			return iter([self.b])
	png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
	tra = {"tot": R(200, png), "chuyen": R(302, b""), "chu": R(200, b"<html>"), "to": R(200, png + b"0" * Z.ANH_TOI_DA)}

	def get(url, **k):
		goi.append((url, k["allow_redirects"]))
		return tra[url.rsplit("/", 1)[1]]
	rq = types.ModuleType("requests")
	rq.get = get
	with patch.dict(sys.modules, {"requests": rq}), patch.object(Z.frappe, "log_error", lambda *a, **k: None, create=True):
		r = Z._tai_anh(["https://anh.vi-du.vn/tot"])
		la("ảnh tốt", (len(r), r[0]["source"]["media_type"], goi), (1, "image/png", [("https://anh.vi-du.vn/tot", False)]))
		la("chuyển hướng, không phải ảnh, quá cỡ", [Z._tai_anh(["https://anh.vi-du.vn/" + x]) for x in ("chuyen", "chu", "to")], [[]] * 3)
		del goi[:]
		la("link lạ", Z._tai_anh(["http://anh.vi-du.vn/tot", "https://127.0.0.1/tot", "https://localhost/tot"]) + Z._tai_anh(["https://anh.vi-du.vn:8000/tot"]), [])
		la("không gọi link lạ", goi, [])


@ca("v967 công tắc: chỉ giám đốc đã nối Zalo bật được và là người nhận câu cần quyết; tắt thì ai sửa cấu hình cũng tắt được")
def _cong_tac():
	class D(dict):
		__setattr__ = dict.__setitem__

	def thu(d, bat, vai=("Giám đốc",), noi="ZR-1"):
		f = Z.frappe

		def nem(s, *a, **k):
			raise ValueError(s)
		with patch.object(f, "session", types.SimpleNamespace(user=GD), create=True), patch.object(f, "get_roles", lambda *a: list(vai), create=True), \
				patch.object(f.db, "get_value", lambda *a, **k: noi, create=True), patch.object(f, "throw", nem, create=True):
			try:
				Z.dat_cong_tac(d, bat)
			except ValueError as e:
				return str(e)
		return dict(d)
	la("bật", thu(D(tro_ly_bat=1), 1), {"tro_ly_bat": 1, "tro_ly_zalo_nguoi": GD, "tro_ly_zalo_bat": 1})
	dung("không phải giám đốc", "Chỉ giám đốc" in thu(D(tro_ly_bat=1), 1, vai=("System Manager",)))
	dung("chưa nối Zalo", "Nối Zalo" in thu(D(tro_ly_bat=1), 1, noi=None))
	dung("trợ lý đang tắt", "Bật trợ lý" in thu(D(), 1))
	la("tắt", thu(D(tro_ly_zalo_bat=1, tro_ly_zalo_nguoi="x"), 0, vai=())["tro_ly_zalo_bat"], 0)
	la("lưu lại khi đang bật không đổi người nhận", thu(D(tro_ly_zalo_bat=1, tro_ly_zalo_nguoi="x"), 1, vai=())["tro_ly_zalo_nguoi"], "x")
