# -*- coding: utf-8 -*-
"""v1144 (anh Việt 28/12/2026): Zalo riêng của một nhân viên vào Chat tư vấn khách, CHỈ chính người đó xem được trên tài khoản của
mình. Ca khẳng định việc KHÔNG được xảy ra: người khác, quản trị, trợ lý, câu mẫu, tin tự động, nhật ký lỗi đều không chạm được.
Mã trang, tên, tin nhắn trong ca đều bịa."""

import ast
import json
import os
import re
import sqlite3
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import chat_rieng as R  # noqa: E402
from vagabond import gop_kenh, hop_thu_khach as H, hop_thu_thuan as t, pancake_tin_thuan as P, tep_khach  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.abspath(os.path.join(DAY, "..", ".."))
CHU, KHAC, QT = "chu@vi-du.test", "sales@vi-du.test", "quantri@vi-du.test"
BI_MAT = "chuyện riêng giả 123"
TR = "pzl_800000000000000001"


class Chan(Exception):
	http_status_code = 403


class LoiThuong(Exception):
	http_status_code = 417


def _nem(chu, loai=None, **k):
	raise (Chan if loai is Chan else LoiThuong)(chu)


class Kho:
	"""Bảng hội thoại, tin giả trong bộ nhớ."""

	def __init__(self, ht=None, tin=None):
		self.ht = {"R1": {"name": "R1", "kenh": P.RIENG, "chu_rieng": CHU, "khach": "KH-1", "cho_tra_loi": 1}, "R0": {"name": "R0", "kenh": P.RIENG, "chu_rieng": ""},
			"C1": {"name": "C1", "kenh": "zalo", "chu_rieng": None, "khach": "KH-1"}, **(ht or {})}
		self.tin = tin or {"TR1": {"name": "TR1", "hoi_thoai": "R1"}, "TC1": {"name": "TC1", "hoi_thoai": "C1"}}
		self.khoa_user, self.ghi = set(), []

	def get_value(self, dt, ten, cot=None, as_dict=False, **k):
		if dt == "User":
			return 0 if ten in self.khoa_user else 1
		d = (self.ht if dt == R.DT_HT else self.tin).get(ten) if isinstance(ten, str) else None
		if d is None:
			return None
		if cot == "*":
			return Doi(d)
		return Doi({c: d.get(c) for c in cot}) if isinstance(cot, (list, tuple)) else d.get(cot)

	def exists(self, dt, loc):
		if dt == "User":
			return loc["name"] not in self.khoa_user
		return next((n for n, d in self.ht.items() if all(d.get(a) == b for a, b in loc.items())), None) if isinstance(loc, dict) else loc in self.ht


def _gia(kho=None, nguoi=CHU, ho=None, vai=("Sales User",)):
	"""Đăng nhập là `nguoi` trên kho giả; khoá site giả là đảo ngược chuỗi."""
	kho = kho or Kho()
	mat = types.SimpleNamespace(encrypt=lambda s: s[::-1], decrypt=lambda s: s[::-1])
	db = types.SimpleNamespace(get_value=kho.get_value, exists=kho.exists, escape=lambda s: "'%s'" % s, rollback=lambda *a, **k: None, commit=lambda: None,
		get_single_value=lambda dt, o: CHU, set_value=lambda *a, **k: kho.ghi.append(a), sql=lambda *a, **k: [])
	va = [um.patch.object(frappe, "db", db), um.patch.dict(sys.modules, {"frappe.utils.password": mat}), um.patch.object(frappe, "throw", _nem),
		um.patch.object(frappe, "PermissionError", Chan, create=True), um.patch.object(frappe, "clear_messages", lambda: None, create=True),
		um.patch.object(frappe, "session", types.SimpleNamespace(user=nguoi, data=Doi(impersonated_by=ho) if ho else None)),
		um.patch.object(frappe, "get_roles", lambda *a: list(vai))]

	class M:
		def __enter__(self):
			[v.start() for v in va]
			return kho

		def __exit__(self, *a):
			[v.stop() for v in reversed(va)]
	return M()


def _thu(ham, *a, **k):
	try:
		ham(*a, **k)
		return "qua"
	except Chan:
		return "chan"
	except LoiThuong:
		return "loi"


@ca("v1144 cửa kiểm: chỉ đúng chủ qua; Sales khác, quản trị, quản trị đăng nhập hộ, chưa đăng nhập đều bị chặn; chat chung như cũ")
def _cua():
	for nguoi, ho, mong in ((CHU, None, "qua"), (KHAC, None, "chan"), (QT, None, "chan"), ("Administrator", None, "chan"), (CHU, QT, "chan"), ("Guest", None, "chan"), ("", None, "chan")):
		with _gia(nguoi=nguoi, ho=ho, vai=("System Manager", "Sales Manager", "Sales User", "Giám đốc")):
			la("%r hộ %r" % (nguoi, ho), [_thu(f, x) for f, x in ((R.kiem, "R1"), (H._kiem, "R1"), (R.kiem_tin, "TR1"))], [mong] * 3)
			la("chat chung", [_thu(f, x) for f, x in ((R.kiem, "C1"), (H._kiem, "C1"), (R.kiem_tin, "TC1"), (H._kiem, None))], ["qua"] * 4)
			la("chat riêng mất chủ: không ai xem được", _thu(R.kiem, "R0"), "chan")
			la("gửi bộ lọc thay cho mã", [_thu(R.kiem, x) for x in ({"name": "R1"}, ["R1"])] + [_thu(R.kiem_tin, {"name": "TR1"})], ["loi"] * 3)
	with _gia(vai=("Stock User",)):
		la("chủ mà không có vai Sales", _thu(H._kiem, "R1"), "chan")


@ca("v1144 mọi cửa gọi được từ trình duyệt mà nhận mã hội thoại hay mã tin đều kiểm chủ trước khi làm gì")
def _moi_cua():
	thieu, dem = [], 0
	for tep in ("hop_thu_khach", "hop_thu_don", "hop_thu_goi_y", "hop_thu_tro_ly", "form_khach", "co_hoi", "gop_kenh", "khach_cho", "tro_ly_hoc", "tep_khach",
			"tin_tu_dong", "sua_don", "chuong_chat", "da_xem", "don_chat_erp", "trich_tin", "pancake_tin", "dem_nhom"):
		for f in ast.parse(open(os.path.join(GOC, tep + ".py"), encoding="utf-8").read()).body:
			if not isinstance(f, ast.FunctionDef) or not any("whitelist" in ast.unparse(d) for d in f.decorator_list):
				continue
			ds = {a.arg for a in f.args.args}
			goi = [ast.unparse(n) for n in ast.walk(f) if isinstance(n, ast.Call)]
			for ten, mau in (("ht", r"^(\w+\.)?_?kiem\(ht\)$"), ("tin", r"^chat_rieng\.kiem_tin\(tin\)$"), ("du_thao", r"^chat_rieng\.kiem_tin\(du_thao\)$")):
				if ten in ds:
					dem += 1
					if not any(re.match(mau, g) for g in goi):
						thieu.append("%s.%s(%s)" % (tep, f.name, ten))
	la("thiếu kiểm", thieu, [])
	dung("có quét thật: %d" % dem, dem >= 35)


@ca("v1144 chữ lưu xuống là bản mã buộc vào tên chủ: đọc thẳng bảng, đổi ô chủ sang tên khác đều không ra nội dung; ô nào của tin cũng kín")
def _ma_hoa():
	with _gia():
		d = Doi(hoi_thoai="R1", noi_dung=BI_MAT, tep="https://vi-du.test/a.jpg", trich=json.dumps({"chu": BI_MAT}), the_mon=json.dumps([BI_MAT]), ban_tro_ly=BI_MAT)
		d.set = d.__setitem__
		R.dong_tin(d)
		la("chủ ghi theo hội thoại", d.chu_rieng, CHU)
		dung("mọi ô kín", all(str(d[o]).startswith(R.DAU) and BI_MAT not in d[o] and "vi-du.test/a" not in d[o] for o in R.O_KIN))
		la("chủ đọc lại nguyên", R.mo_dong([Doi(d)])[0].noi_dung, BI_MAT)
		la("sai chủ", (R.mo_chu(d.noi_dung, KHAC), R.mo_chu(d.noi_dung, ""), R.mo_chu(d.noi_dung, None)), (R.CHU_KHONG_DOC,) * 3)
		x = R.mo_dong([Doi(d)], KHAC)[0]
		la("sai chủ: tệp, trích, thẻ để trống", (x.noi_dung, x.tep, x.trich, x.the_mon), (R.CHU_KHONG_DOC, "", "", ""))
		la("câu xem trước", (lambda c: (c["tin_cuoi"], c["tin_cuoi_kin"].startswith(R.DAU), R.mo_chu(c["tin_cuoi_kin"], CHU)))(R.cap_tin_cuoi({"tin_cuoi": BI_MAT}, CHU)), ("", True, BI_MAT))
		la("chat chung giữ nguyên", R.cap_tin_cuoi({"tin_cuoi": "chào"}, None), {"tin_cuoi": "chào"})
		c = Doi(hoi_thoai="C1", noi_dung="chào", chu_rieng=CHU)
		c.set = c.__setitem__
		R.dong_tin(c)
		la("tin chat chung không mã hoá", (c.noi_dung, c.chu_rieng), ("chào", None))


@ca("v1144 danh sách, tìm kiếm, số đếm chạy SQL thật: chat riêng chỉ ra với đúng chủ, không gộp vào dòng khách của kênh chung")
def _sql():
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, kenh text, chu_rieng text, khach text, luu_tru int, tin_cuoi_luc text, cho_tra_loi int, so_chua_doc int, han_nhan text, sales text, ten_hien text, tin_cuoi text, sdt text)")
	db.executemany("insert into h values (?,?,?,?,0,?,1,1,'2027-01-20 00:00:00',?,'Khách Giả','','0900000001')", [
		("R1", P.RIENG, CHU, "KH-1", "2026-12-28 10:00:00", KHAC), ("R0", P.RIENG, "", "KH-1", "2026-12-28 10:01:00", KHAC), ("R9", P.RIENG, None, "", "2026-12-28 10:01:00", KHAC),
		("C1", "zalo", None, "KH-1", "2026-12-28 09:00:00", KHAC), ("C2", "facebook", None, "KH-1", "2026-12-28 08:00:00", KHAC)])
	db.create_function("ifnull", 2, lambda a, b: b if a is None else a)

	def hoi(nguoi, tt="", kenh="", tim=""):
		w, p = t.dk_loc(tt, kenh, 0, tim, nguoi, "2026-12-28 11:00:00")
		moi, het = "select h.name from h where " + w, sorted(r[0] for r in db.execute(("select h.name from h where " + w).replace("%s", "?"), p))
		w2 = gop_kenh.dk_mot_dong(w, "h").replace("`tabh`", "h").replace("in %s", "in ('KHACH-LE')").replace("%s", "?")
		so = db.execute(("select " + gop_kenh.DEM.replace("in %s", "in ('KHACH-LE')") + " from h where " + w).replace("%s", "?"), p).fetchone()[0]
		dung("đủ câu", bool(moi))
		return het, sorted(r[0] for r in db.execute("select h.name from h where " + w2, p + p)), so
	for ten, k in (("mọi lọc", {}), ("chưa trả lời", {"tt": t.TT_CHUA_TRA_LOI}), ("tìm tên", {"tim": "Khách"}), ("tìm số", {"tim": "0900000001"})):
		la("người khác, " + ten, hoi(KHAC, **k), (["C1", "C2"], ["C1"], 1))
		la("đăng nhập hộ, " + ten, hoi("", **k), (["C1", "C2"], ["C1"], 1))
		la("chủ, " + ten, hoi(CHU, **k), (["C1", "C2", "R1"], ["C1", "R1"], 2))
	la("lọc thẳng kênh riêng", (hoi(KHAC, kenh=P.RIENG), hoi(CHU, kenh=P.RIENG)), (([], [], 0), (["R1"], ["R1"], 1)))
	la("Của tôi: người được ghi là Sales phụ trách vẫn không thấy", hoi(KHAC, tt="cua_toi")[0], ["C1", "C2"])


@ca("v1144 nút Khách chờ tiếp theo, Cần làm hôm nay (Codex #1132): chủ tới được chat riêng đang chờ của mình; người khác, đăng nhập hộ thì không")
def _khach_cho():
	import datetime

	from vagabond import khach_cho

	db = sqlite3.connect(":memory:")
	db.create_function("ifnull", 2, lambda a, b: b if a is None else a)
	db.execute("create table h (name text, kenh text, chu_rieng text, khach text, luu_tru int, tin_cuoi_luc text, cho_tra_loi int, so_chua_doc int, han_nhan text, hua_nhan_lai int, hen_luc text, giai_doan text, cho_nhac int)")
	db.executemany("insert into h values (?,?,?,?,0,'2026-12-28 10:00:00',1,1,'2027-01-20 00:00:00',0,null,'',0)", [("R1", P.RIENG, CHU, ""), ("R0", P.RIENG, "", ""), ("C1", "zalo", None, "")])

	def chay(w, p):
		"""Chạy điều kiện thật; `in %s` nhận một bộ giá trị như MariaDB."""
		p2 = []
		for x in p:
			if isinstance(x, tuple):
				w = w.replace("in %s", "in (" + ",".join("?" * len(x)) + ")", 1)
			p2.extend(x if isinstance(x, tuple) else [x])
		return sorted(r[0] for r in db.execute("select h.name from h where " + w.replace("%s", "?"), p2))
	bg = datetime.datetime(2026, 12, 28, 11, 0)
	c = Doi({"bat": 1, "zcr_chu": CHU, **{o: 1 for cap in H.O_KENH.values() for o in cap}})
	for ten, nguoi, ho, mong in (("chủ", CHU, None, ["C1", "R1"]), ("Sales khác", KHAC, None, ["C1"]), ("quản trị", QT, None, ["C1"]), ("đăng nhập hộ", CHU, QT, ["C1"])):
		hoi = []
		with _gia(nguoi=nguoi, ho=ho), um.patch.object(H, "cd", lambda: c), um.patch.object(H, "now_datetime", lambda: bg), \
				um.patch.object(frappe.db, "sql", lambda q, p=None, **k: hoi.append((q, p)) or ([(0,)] if "count(*)" in q and "group by" not in q else [])):
			la("Khách chờ tiếp theo, " + ten, chay(*khach_cho._loc(c, bg)), mong)
			ra = H.giai_doan()
			q, p = next(x for x in hoi if "limit 100" in x[0])
			la("Cần làm hôm nay, " + ten, chay(q.split(" h where ", 1)[1].split("order by")[0], p), mong)
			la("chip kênh riêng, " + ten, P.RIENG in [x["ma"] for x in ra["kenh"]], "R1" in mong)


@ca("v1144 Desk, API, báo cáo: câu lọc và quyền từng bản ghi chặn mọi người trừ chủ; đăng nhập hộ không thấy")
def _desk():
	db = sqlite3.connect(":memory:")
	db.execute("create table `tab%s` (name text, kenh text, chu_rieng text)" % R.DT_HT)
	db.executemany("insert into `tab%s` values (?,?,?)" % R.DT_HT, [("R1", P.RIENG, CHU), ("R0", P.RIENG, ""), ("C1", "zalo", None)])
	db.execute("create table `tab%s` (name text, chu_rieng text)" % R.DT_TIN)
	db.executemany("insert into `tab%s` values (?,?)" % R.DT_TIN, [("TR1", CHU), ("TC1", None)])
	for nguoi, ho, hts, tins in ((CHU, None, ["C1", "R1"], ["TC1", "TR1"]), (QT, None, ["C1"], ["TC1"]), (CHU, QT, ["C1"], ["TC1"]), ("Guest", None, ["C1"], ["TC1"])):
		with _gia(nguoi=nguoi, ho=ho):
			for u in (None, nguoi):
				la("%s hộ %s" % (nguoi, ho), [sorted(r[0] for r in db.execute("select name from `tab%s` where %s" % (dt, f(u)))) for dt, f in ((R.DT_HT, R.dieu_kien_ht), (R.DT_TIN, R.dieu_kien_tin))], [hts, tins])
				la("từng bản ghi", [R.co_quyen(Doi(x), "read", u) for x in ({"kenh": P.RIENG, "chu_rieng": CHU}, {"chu_rieng": CHU}, {"kenh": P.RIENG}, {"kenh": "zalo"})],
					[nguoi == CHU and not ho] * 2 + [False, True])
	hk = open(os.path.join(GOC, "hooks.py"), encoding="utf-8").read()
	la("đã gắn hook", [hk.count('"vagabond.chat_rieng.' + x) for x in ("dieu_kien_ht", "dieu_kien_tin", "co_quyen")], [1, 1, 2])


@ca("v1144 nhận tin: nhóm chat cũng vào, khuôn lạ thì bỏ; chưa chọn chủ thì không bật, không nhận; trùng số với Zalo tiệm thì báo")
def _nhan():
	hoi = {"id": "pzl_u_%s_900000000000000001" % TR[4:], "from": {"id": "pzl_u_900000000000000001", "is_group": False}, "customers": []}
	nhom = {"id": "pzl_g_%s_77777" % TR[4:], "from": {"id": "pzl_g_77777", "is_group": True}, "customers": []}
	la_ = dict(hoi, **{"from": {"id": "pzl_u_900000000000000001", "is_group": True}})
	for kenh in (P.RIENG, "zalo_cn"):
		la("%s: người vào, nhóm vào, không rõ người hay nhóm thì bỏ" % kenh, [P.bo_hoi_thoai(kenh, x, TR) for x in (hoi, nhom, la_)], [False, False, True])
	tin = P.doc_tin(P.RIENG, TR, nhom, [{"id": "n1", "type": "INBOX", "original_message": "chào cả nhà", "inserted_at": "2026-12-28T05:00:00", "from": {"id": "pzl_u_9", "name": "Bạn Giả"}}], 0)
	la("tin nhóm mang tên người nhắn, đúng kênh riêng", [(x["kenh"], x["ma_khach"], x["nguoi_gui"], x["chieu"]) for x in tin], [(P.RIENG, "pzl_g_77777", "Bạn Giả", "Vào")])
	o = {"zcr_nhan": 1, "pc_zcr_trang": TR, "pc_zcr_ma": "m"}
	la("thiếu chủ", len(P.kiem_nguon(o.get, {})), 1)
	la("đủ chủ", P.kiem_nguon(dict(o, zcr_chu=CHU).get, {}), [])
	la("trùng số", len(P.kiem_nguon(dict(o, zcr_chu=CHU, pc_zcn_trang=TR).get, {})), 1)
	c = Doi(bat=1, zcr_nhan=1, zcr_gui=1)
	la("chưa có chủ thì không nhận, không gửi", (H.nhan_bat(c, P.RIENG), H.gui_bat(c, P.RIENG)), (False, False))
	c["zcr_chu"] = CHU
	la("có chủ", (H.nhan_bat(c, P.RIENG), H.gui_bat(c, P.RIENG)), (True, True))
	with _gia():
		dung("đổi chủ thì khách cũ thành hội thoại mới", R.khoa_ht(P.RIENG, TR, "a", CHU) != R.khoa_ht(P.RIENG, TR, "a", KHAC))
		la("kênh khác giữ khoá cũ", R.khoa_ht("zalo_cn", TR, "a"), t.khoa_hoi_thoai("zalo_cn", TR, "a"))


@ca("v1144 gửi: máy không tự gửi vào chat riêng; người khác không gửi được dù gọi thẳng; chủ hết là chủ số Zalo thì dừng")
def _gui():
	c = Doi(bat=1, zcr_nhan=1, zcr_gui=1, zcr_chu=CHU)
	toi = []
	for nguoi, tham, chu_so, mong in ((CHU, CHU, CHU, "toi"), (CHU, None, CHU, "bo"), (KHAC, KHAC, CHU, "chan"), (KHAC, CHU, CHU, "chan"), (CHU, KHAC, CHU, "chan"), (CHU, CHU, KHAC, "chan")):
		c["zcr_chu"] = chu_so
		del toi[:]
		with _gia(nguoi=nguoi), um.patch.object(H, "cd", lambda: c), um.patch.object(H, "kiem_truoc_gui", lambda *a, **k: toi.append(1) or "dừng ở đây"):
			try:
				r = H.gui_trong_khoa("R1", "chào", "Sales", tham, "k1")
				kq = "bo" if r.get("bo_qua") else "toi" if toi else "?"
			except Chan:
				kq = "chan"
			except LoiThuong:
				kq = "toi" if toi else "?"
		la("%s gửi thay %s, số của %s" % (nguoi, tham, chu_so), kq, mong)


@ca("v1144 trợ lý, gợi ý, tin tự động, câu mẫu, cơ hội không đọc chat riêng; hồ sơ khách không gộp chat riêng với kênh khác")
def _may():
	from vagabond import hop_thu_goi_y, hop_thu_tro_ly, tin_tu_dong, tro_ly_hoc

	goi = []
	with _gia(), um.patch.object(frappe, "get_all", lambda *a, **k: goi.append((a, k)) or [], create=True), um.patch.object(H, "cd", lambda: Doi(bat=1, goi_y_bat=1, tu_dien_bat=1, tro_ly_bat=1)), \
			um.patch.object(hop_thu_goi_y, "bat", lambda c: 1), um.patch.object(tin_tu_dong, "cai", lambda c=None: {"tin": {m: {"bat": 1} for m in tin_tu_dong.T.MA}}):
		la("tin tự động", tin_tu_dong.gui_su_kien(list(tin_tu_dong.T.MA)[0], "R1", {}, "k1"), "rieng")
		la("soạn", (hop_thu_tro_ly.soan("R1"), hop_thu_tro_ly.soan("R1", 1)), ("", ""))
		hop_thu_goi_y.doc_mot("R1")
		la("gợi ý không đọc tin", goi, [])
		la("nút Trợ lý soạn lại, Lưu làm câu mẫu", (_thu(hop_thu_tro_ly.soan_lai, "R1"), _thu(tro_ly_hoc.luu_cau_mau, "TR1")), ("loi", "loi"))
		la("nhóm kênh của chat riêng", gop_kenh.nhom("R1", "KH-1"), ["R1"])
		with um.patch.dict(sys.modules, {"vagabond.khach_hang": types.SimpleNamespace(la_khach_gop=lambda k: k == "KHACH-LE")}):
			gop_kenh.nhom("C1", "KH-1")
			la("nhóm kênh chung loại chat riêng", goi[-1][1]["filters"]["kenh"], ["!=", P.RIENG])
			d = Doi(hoi_thoai="C1")
			la("đơn dùng chung: gửi QR ở khung chủ đang mở, còn lại về kênh gốc", (gop_kenh.ht_gui(d, "R1"), gop_kenh.ht_gui(Doi(hoi_thoai="R1"), "C1")), ("R1", "C1"))


@ca("v1144 chat riêng đứng một mình: không đổi chủ, không gộp dòng với kênh chung, không vào câu mẫu, cơ hội, chuông, Điền từ chat")
def _dung_rieng():
	import datetime

	from vagabond import chuong_chat, co_hoi, hop_thu_don, tro_ly_hoc

	def ht(kenh, chu, cu=None):
		return types.SimpleNamespace(kenh=kenh, chu_rieng=chu, is_new=lambda: cu is None, get_doc_before_save=lambda: cu)

	def dong(k):
		"""Bảng giả có một chat riêng và một chat Zalo cùng khách; hiểu đúng bộ lọc "khác" của kênh và của mã."""
		loc = k.get("filters") or {}
		return [d for d in (Doi(name="R1", kenh=P.RIENG, khach="KH-1", so_chua_doc=5), Doi(name="C1", kenh="zalo", khach="KH-1", so_chua_doc=2)) if all(not isinstance(loc.get(o), list) or loc[o][0] != "!=" or d[o] != loc[o][1] for o in ("kenh", "name"))]

	cu = types.SimpleNamespace(kenh=P.RIENG, chu_rieng=CHU)
	chung = types.SimpleNamespace(kenh="zalo", chu_rieng=None)
	tao, hoi = [], []
	with _gia() as kho, um.patch.object(frappe, "get_all", lambda dt, **k: [d["name"] if k.get("pluck") else d for d in dong(k)], create=True), \
			um.patch.dict(sys.modules, {"vagabond.khach_hang": types.SimpleNamespace(la_khach_gop=lambda k: not k)}):
		la("đổi chủ, đổi kênh, chat chung thành chat riêng, chat riêng thiếu chủ", [_thu(R.giu_hoi_thoai, x) for x in (ht(P.RIENG, KHAC, cu), ht("zalo", None, cu), ht(P.RIENG, CHU, chung),
			ht(P.RIENG, ""))], ["chan", "chan", "chan", "loi"])
		la("giữ nguyên thì lưu được", [_thu(R.giu_hoi_thoai, x) for x in (ht(P.RIENG, CHU, cu), ht("zalo", None, chung), ht(P.RIENG, CHU))], ["qua"] * 3)
		la("ghi chú, kênh đọc chung: mở kênh chung không kéo chat riêng theo", (R.ht_cung_khach("C1", "KH-1", 10), R.ht_cung_khach("R1", "KH-1", 10)), (["C1"], ["R1", "C1"]))
		la("khung chat", (gop_kenh.nhom("C1", "KH-1"), gop_kenh.nhom("R1", "KH-1")), (["C1"], ["R1"]))
		ds = [Doi(name="R1", kenh=P.RIENG, khach="KH-1", so_chua_doc=5), Doi(name="C1", kenh="zalo", khach="KH-1", so_chua_doc=2)]
		gop_kenh.them_vao_dong(ds)
		la("dòng danh sách", [(d["nhom"], d["kenh_khac"], d["so_chua_doc"]) for d in ds], [(["R1"], [], 5), (["C1"], [], 2)])
		with um.patch.object(frappe, "get_doc", lambda d: tao.append(d) or types.SimpleNamespace(insert=lambda **k: None, name="CM"), create=True), \
				um.patch.object(tro_ly_hoc, "_khach_truoc", lambda x: ""), um.patch.object(kho, "exists", lambda *a: None), um.patch.object(frappe.db, "exists", lambda *a: None):
			cau = "Dạ bánh này giữ tủ mát được ba ngày, Quý khách yên tâm."
			tro_ly_hoc._tao(Doi(name="TR1", hoi_thoai="R1", chu_de="khac"), cau, "Sales gửi")
			la("câu mẫu từ chat riêng", tao, [])
			tro_ly_hoc._tao(Doi(name="TC1", hoi_thoai="C1", chu_de="khac"), cau, "Sales gửi")
			la("câu mẫu từ chat chung vẫn có", len(tao), 1)
		bg = datetime.datetime(2026, 12, 28, 15, 0)
		with um.patch.object(co_hoi, "_doc_het", lambda *a: dong({})), um.patch.object(co_hoi.T, "chat_chua_chot", lambda *a: (1, bg)):
			la("cơ hội", [x["name"] for x, _ in co_hoi._ung_vien("m01_chat", bg, bg, {}, {})], ["C1"])
		c = Doi({"bat": 1, "zcr_chu": CHU, **{o: 1 for o, _ in H.O_KENH.values()}})
		with um.patch.object(H, "cd", lambda: c), um.patch.object(frappe.db, "sql", lambda q, p=None, **k: hoi.append(p) or []):
			chuong_chat._cho_tu(bg)
		la("chuông bỏ đúng kênh riêng", set(H.O_KENH) - set(hoi[0]["kenh"]), {P.RIENG})
		loi = []
		with um.patch.object(frappe, "throw", lambda chu, *a, **k: loi.append(chu) or _nem(chu)):
			_thu(hop_thu_don.dien_tu_chat, "R1")
		dung("Điền từ chat: báo rõ trợ lý không đọc", "Trợ lý không đọc chat riêng" in loi[0])


@ca("v1144 Thử kết nối Pancake (Codex #1132): quản trị khác chủ chỉ biết nối được, không biết số cuộc chat riêng; chủ thì biết; Sales khác bị chặn")
def _thu_noi():
	from vagabond import pancake_tin as pt

	c = Doi(bat=1, zcr_nhan=1, zcr_chu=CHU)
	for nguoi, ho, vai, mong in ((QT, None, ("System Manager", "Sales User"), {"ok": 1, "rieng": 1}), (CHU, QT, ("System Manager", "Sales User"), {"ok": 1, "rieng": 1}),
			(CHU, None, ("Sales User",), {"ok": 1, "so": 1, "du": 0}), (KHAC, None, ("Sales User",), "chan")):
		with _gia(nguoi=nguoi, ho=ho, vai=vai), um.patch.object(H, "cd", lambda: c), um.patch.object(pt, "_khai", lambda c_, k: (TR, "ma")), \
				um.patch.object(pt, "_goi", lambda *a, **k: {"conversations": [{"id": "x"}]}):
			try:
				r = pt.thu_ket_noi(P.RIENG)
			except Chan:
				r = "chan"
			la("%s hộ %s" % (nguoi, ho), r, mong)
	with _gia(nguoi=QT, vai=("System Manager", "Sales User")), um.patch.object(H, "cd", lambda: c), um.patch.object(pt, "_khai", lambda c_, k: (TR, "ma")), \
			um.patch.object(pt, "_goi", lambda *a, **k: {"conversations": [{"id": "x"}]}):
		la("kênh chung như cũ", pt.thu_ket_noi("zalo_cn"), {"ok": 1, "so": 1, "du": 0})


@ca("v1144 chuông Zalo riêng: chỉ rung máy của chủ, không đếm lẫn với chuông chung; chủ tắt, hết vai Sales, kênh tắt thì không rung")
def _chuong():
	import datetime

	from vagabond import chuong_chat as cc, thong_bao

	nay = datetime.datetime(2026, 12, 28, 10, 0)
	c = Doi({"bat": 1, "zcr_chu": CHU, **{o: 1 for o, _ in H.O_KENH.values()}})
	goi, hoi, kho, tat, sales = [], [], {}, set(), {CHU, KHAC}

	def sql(q, p=None, **k):
		"""Chat riêng của CHU chờ 5 phút; chat chung chờ 8 phút."""
		hoi.append((q, p))
		if P.RIENG not in p["kenh"]:
			return [[nay - datetime.timedelta(minutes=8)]]
		return [[nay - datetime.timedelta(minutes=5)]] if set(p["kenh"]) == {P.RIENG} and "h.chu_rieng = %(chu)s" in q and p["chu"] == CHU else []

	def quet():
		goi.clear(), kho.clear()
		cc.quet()
		return sorted((a[0], a[1], a[4]) for a in goi)

	cache = types.SimpleNamespace(get_value=kho.get, set_value=kho.__setitem__)
	with _gia(nguoi="Administrator") as bang, um.patch.object(frappe.db, "sql", sql), um.patch.object(H, "cd", lambda: c), um.patch.object(cc, "now_datetime", lambda: nay), \
			um.patch.object(cc, "get_datetime", lambda x: x if isinstance(x, datetime.datetime) else datetime.datetime.fromisoformat(str(x))), \
			um.patch.object(frappe, "cache", cache, create=True), um.patch.object(cc, "_sales", lambda chi=None: sorted(sales & set(chi or sales))), \
			um.patch.object(cc, "_dang_lam", lambda t: {KHAC}), um.patch.object(cc, "_da_tat", lambda u: u in tat), \
			um.patch.object(thong_bao, "gui", lambda *a: goi.append(a) or {"gui": 1}):
		chung, rieng = (KHAC, "Madeleine", "chat-khach"), (CHU, "Zalo riêng", "chat-rieng")
		la("chủ không trong ca vẫn nhận chuông riêng, Sales trong ca chỉ nhận chuông chung", quet(), sorted([chung, rieng]))
		la("chữ không có tên, nội dung", [a[2] for a in goi if a[0] == CHU], ["1 cuộc chat đang chờ trả lời, lâu nhất 5 phút."])
		goi.clear()
		cc.quet()
		la("trong 10 phút không rung lại", goi, [])
		dung("câu hỏi chung không có chat riêng", all(P.RIENG not in p["kenh"] for q, p in hoi if "h.chu_rieng" not in q))
		tat.add(CHU)
		la("chủ tắt công tắc", quet(), [chung])
		tat.clear(), sales.discard(CHU)
		for vai, mong in (("Sales Manager", sorted([chung, rieng])), ("Stock User", [chung])):
			with um.patch.object(frappe, "get_roles", lambda *a: [vai]):
				la("chủ chỉ có vai %s (Codex #1132)" % vai, quet(), mong)
				with um.patch.object(frappe, "session", types.SimpleNamespace(user=CHU, data=None)):
					la("công tắc của chủ", cc.cua_toi()["la_sales"], 1)
		with um.patch.object(frappe, "get_roles", lambda *a: ["Sales Manager"]), um.patch.object(frappe, "session", types.SimpleNamespace(user=QT, data=None)):
			la("quản lý không phải chủ thì không có công tắc", cc.cua_toi()["la_sales"], 0)
		bang.khoa_user.add(CHU)
		la("tài khoản chủ bị khoá", quet(), [chung])
		bang.khoa_user.clear()
		sales.add(CHU)
		c["zcr_nhan"] = 0
		la("kênh tắt nhận", quet(), [chung])
		c.update(zcr_nhan=1, zcr_chu="")
		la("chưa có chủ", quet(), [chung])


@ca("v1144 lỗi lạ khi mở chat riêng: nhật ký lỗi chỉ có tên việc và loại lỗi, không có chữ trong tin; lỗi thường vẫn báo nguyên câu")
def _nhat_ky():
	log = []

	@R.kin
	def hong(ht=None):
		raise KeyError(BI_MAT)

	@R.kin
	def chan(ht=None):
		raise LoiThuong("câu báo")
	with _gia(), um.patch.object(frappe, "log_error", lambda **k: log.append(k)):
		la("lỗi lạ", _thu(hong, ht="R1", cmd="x"), "loi")
		la("nhật ký", (len(log), BI_MAT in json.dumps(log, ensure_ascii=False), log[0]["message"]), (1, False, "hong: KeyError"))
		la("lỗi thường", (_thu(chan, "R1"), len(log)), ("loi", 1))
	with _gia(Kho(ht={"R1": {"name": "R1", "kenh": "zalo"}}), nguoi=KHAC):
		try:
			hong("C1")
			ra = None
		except KeyError as e:
			ra = e
		dung("người không có chat riêng: giữ nguyên lỗi để kỹ thuật lần", ra is not None)
	boc = [f for f in (H.gui, H.gui_mon, H.danh_sach, H.mo, H.ghi_chu, H.thong_tin, tep_khach.gui) if not hasattr(f, "__wrapped__")]
	la("mọi cửa mở nội dung đều bọc", boc, [])
	from vagabond import pancake_tin
	with um.patch.object(frappe, "get_traceback", lambda *a, **k: BI_MAT):
		la("vết lỗi lúc quét", (pancake_tin._vet_loi(P.RIENG, KeyError(BI_MAT)), pancake_tin._vet_loi("zalo", KeyError("x"))), ("Loại lỗi: KeyError", BI_MAT))


@ca("v1144 Kết nối kênh: quản trị không giành được chat đang có chủ; chủ chỉ sửa phần của mình; đổi chủ thì chỉ nhận tin từ lúc đổi; mã truy cập kín")
def _cai():
	def doi(moi, truoc, **k):
		d = Doi(zcr_chu=moi, pc_zcr_tu=1, pc_zcr_moc=9, pc_zcr_ma="ma-gia", get_doc_before_save=lambda: Doi(zcr_chu=truoc))
		return _thu(R.giu_cai_dat, d), d
	with _gia(nguoi=QT):
		la("quản trị đổi chủ đang có chat", doi(QT, CHU)[0], "chan")
		la("quản trị gỡ chủ", doi("", CHU)[0], "chan")
		kq, d = doi(CHU, "")
		la("chọn chủ lần đầu", (kq, d.pc_zcr_tu > 1000, d.pc_zcr_moc), ("qua", True, 0))
		dung("mã truy cập kín", d.pc_zcr_ma.startswith(R.DAU) and "ma-gia" not in d.pc_zcr_ma)
		la("máy vẫn đọc được mã để hỏi Pancake", R.mo_chu(d.pc_zcr_ma, R.CHU_KHOA), "ma-gia")
		la("Administrator không làm chủ được", doi("Administrator", "")[0], "loi")
	with _gia(nguoi=CHU):
		la("chủ nhường", doi(KHAC, CHU)[0], "qua")
	kho = Kho()
	kho.khoa_user.add(CHU)
	with _gia(kho, nguoi=QT):
		la("chủ đã khoá tài khoản (nghỉ việc)", doi(KHAC, CHU)[0], "qua")
	for nguoi, vai, goi, mong in ((CHU, ("Sales User",), {"zcr_nhan": 1}, "toi"), (CHU, ("Sales User",), {"zcr_nhan": 1, "zl_nhan": 0}, "chan"), (CHU, ("Sales User",), {"xoa_khoa": ["meta_app_secret"]}, "chan"),
			(KHAC, ("Sales User",), {"zcr_nhan": 1}, "chan"), (QT, ("System Manager",), {"zcr_nhan": 1}, "toi")):
		toi = []
		with _gia(nguoi=nguoi, vai=vai), um.patch.object(H, "cd", lambda: Doi(zcr_chu=CHU)), um.patch.object(t, "kiem_ket_noi", lambda d: toi.append(1) or ({}, ["dừng"])):
			kq = _thu(H.luu_ket_noi, json.dumps(goi))
		la("%s lưu %s" % (nguoi, sorted(goi)), "toi" if toi else kq, mong)


@ca("v1144 màn: chỉ chủ và quản trị thấy phần Zalo riêng; chủ không phải quản trị lưu đúng ô của mình; chat riêng bỏ Trợ lý soạn lại, Sales phụ trách, Lưu câu mẫu")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "chat_rieng_1144.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.returncode, r.stderr[-300:]), (None, 0, ""))
	la("mọi điều", [k for k, v in kq.items() if v is not True], [])
