# -*- coding: utf-8 -*-
"""v1413 (anh Việt 02/01/2027 "Đọc luôn từ cái hộp thư gốc"): máy đọc thẳng Gmail của tiệm.

Shinhan gửi báo cáo vào Gmail, bản chuyển tiếp sang doisoat@ có ngày bị từ chối.
Các ca chạy THẬT doc_tat_ca, doc_hop_thu, _xu_ly; chỉ thay IMAP và CSDL. Địa chỉ giả.
"""
import datetime
import imaplib
import json
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import doi_soat_dkim as D
from vagabond import doi_soat_thu as T
from vagabond import doi_soat_vendor as V
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_doi_soat_643 import CH, _dns, _thu
from vagabond.khung.kiem_thu.thu_doi_soat_may_tu_lo_1378 import LAM_LAI, _chay_grab

NG = [dict(ten="Shinhan", mien=["shinhan.com.vn"], bat_buoc=1), dict(ten="Grab", mien=["grab.com"], bat_buoc=1)]
CHUNG = dict(bat=1, dia_chi="doisoat@x.vn", thu_muc="INBOX", nguoi_gui=NG)


@ca("v1413 Gmail: chỉ đọc khi đã khai mật khẩu ứng dụng và việc đọc thư đang bật; bỏ dấu cách Google hiện trong mật khẩu")
def _():
	la("chưa khai", T.cau_hinh_gmail(CHUNG, "a@gmail.com", " "), None)
	la("đang tắt", T.cau_hinh_gmail(dict(CHUNG, bat=0), "a@gmail.com", "x"), None)
	g = T.cau_hinh_gmail(CHUNG, "", "ab cd ef gh")
	la("máy chủ, mật khẩu, địa chỉ mặc định", (g["may_chu"], g["cong"], g["mat_khau"], g["dia_chi"], g["gmail"]),
		("imap.gmail.com", 993, "abcdefgh", T.GMAIL_MAC_DINH, 1))
	la("cấu hình doisoat@ giữ nguyên", CHUNG["dia_chi"], "doisoat@x.vn")


@ca("v1413 Gmail: tìm thư mục Tất cả thư theo cờ, không theo tên; câu tìm chỉ gồm tên miền đối tác")
def _():
	ds = [b'(\\HasNoChildren) "/" "INBOX"', b'(\\All \\HasNoChildren) "/" "[Gmail]/T&HqU-t c&HqM- th&AbA-"']
	la("tên tiếng Việt", T.thu_muc_tat_ca(ds), "[Gmail]/T&HqU-t c&HqM- th&AbA-")
	la("không có cờ", T.thu_muc_tat_ca(ds[:1]), "INBOX")
	la("rỗng", T.thu_muc_tat_ca(None), "INBOX")
	xau = NG + [dict(ten="Hỏng", mien=['x" OR ALL'], bat_buoc=1)]
	la("câu tìm", T.cau_tim_gmail(7, datetime.date(2026, 2, 5), xau), [
		("UID", "8:*", "SINCE", "05-Feb-2026", "FROM", '"shinhan.com.vn"'),
		("UID", "8:*", "SINCE", "05-Feb-2026", "FROM", '"grab.com"')])


class _Hop:
	"""Hộp IMAP giả. thu: {tên miền hoặc None: [uid]}."""
	def __init__(self, thu, hong=None, tu=None):
		self.thu, self.hong, self.lenh, self.tu, self.lay = thu, hong, [], tu or {}, []
		self.dut = None

	def list(self):
		return "OK", [b'(\\All) "/" "[Gmail]/All Mail"']

	def uid(self, lenh, *a):
		if lenh == "search":
			self.lenh.append(a[1:])
			m = a[-1].strip('"') if "FROM" in a else None
			if self.hong and m == self.hong:
				return "NO", [b"loi"]
			return "OK", [b" ".join(str(u).encode() for u in self.thu.get(m, []))]
		self.lay.append((int(a[0]), a[1]))
		if self.dut == a[1]:
			raise imaplib.IMAP4.abort("socket error: EOF")
		if a[1] == T.LAY_FROM:
			tu = self.tu.get(int(a[0]), b"From: bao cao <bc@grab.com>\r\n\r\n")
			return ("OK", [(b"x", tu)]) if tu else ("NO", [None])
		return "OK", [(b"x", b"thu-%s" % a[0].encode())]

	def logout(self):
		pass


def _chay(gmail, chinh=None, luu=None, loi_chinh=False, ghi_loi=None):
	"""doc_tat_ca thật một lượt. Trả (kết quả, [(hộp, uid)], {khoá: trạng thái}, thư mục đã mở)."""
	luu = {} if luu is None else luu
	doc, mo, nhan = [], [], []
	fr = NS(db=NS(sql=lambda *a, **k: [[1]], commit=lambda: None, rollback=lambda: None, get_global=lambda k: luu.get(k)),
		log_error=lambda *a, **k: None, utils=NS(now_datetime=lambda: "2027-01-02 10:00:00", nowdate=lambda: "2027-01-02",
			add_days=lambda d, n: "2026-11-18", getdate=lambda d: datetime.date.fromisoformat(d)))

	def ket_noi(ch):
		if not ch.get("gmail") and loi_chinh:
			raise RuntimeError("doisoat hỏng")
		return gmail if ch.get("gmail") else (chinh or _Hop({None: [5]}))
	from vagabond import ghi_moc, kenh_zalo
	with patch.object(T, "_frappe", lambda: fr), patch.object(T, "_ket_noi", ket_noi), \
			patch.object(T, "_chon_thu_muc", lambda m, tm: mo.append(tm) or 77), \
			patch.object(T, "_xu_ly", lambda tho, uid, ch: doc.append(("gmail" if ch.get("gmail") else "chinh", uid))), \
			patch.object(T, "_ghi_thu_loi", lambda tho, uid, ch, ly, dns=False: ghi_loi.append((uid, tho))), \
			patch.object(ghi_moc, "ghi", lambda k, v: luu.__setitem__(k, v)), \
			patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: nhan.append((a[2], k["khoa"]))), \
			patch.object(T, "_link", lambda *a: ""), \
			patch.object(T, "_ch_gmail", lambda ch=None: T.cau_hinh_gmail(CHUNG, "tiem@gmail.com", "mk")):
		kq = T.doc_tat_ca(CHUNG)
	return kq, doc, {k: json.loads(v) for k, v in luu.items()}, mo, nhan


@ca("v1413 Gmail: đọc sau doisoat@, hai mốc riêng, lượt sau không đọc lại; hộp này lỗi không chặn hộp kia")
def _():
	luu = {}
	h = _Hop({"shinhan.com.vn": [3, 9], "grab.com": [4, 9]})
	kq, doc, tt, mo, _n = _chay(h, luu=luu)
	la("đọc đủ, không trùng, theo thứ tự", doc, [("chinh", 5), ("gmail", 3), ("gmail", 4), ("gmail", 9)])
	la("số thư", kq, dict(so_thu=4))
	la("hai mốc riêng", (tt[T.KHOA_TRANG_THAI]["uid"], tt[T.KHOA_GMAIL]["uid"]), (5, 9))
	la("mở đúng thư mục", mo, ["INBOX", "[Gmail]/All Mail"])
	la("lượt sau không đọc lại", _chay(h, luu=luu)[1], [])
	kq, doc, tt, _mo, _n = _chay(h, loi_chinh=True)
	la("doisoat@ lỗi, Gmail vẫn đọc", ([x[0] for x in doc], "doisoat hỏng" in kq["loi"]), (["gmail"] * 3, True))


@ca("v1413 Gmail: một câu tìm hỏng thì không vượt mốc thư nào; lỗi ghi riêng cho Gmail, lần thứ hai nhắn đúng tên hộp")
def _():
	luu = {}
	h = _Hop({"shinhan.com.vn": [3], "grab.com": [9]}, hong="shinhan.com.vn")
	kq, doc, tt, _m, nhan = _chay(h, luu=luu)
	la("không đọc thư Gmail nào", [x for x in doc if x[0] == "gmail"], [])
	la("mốc Gmail đứng yên", tt[T.KHOA_GMAIL]["uid"], 0)
	dung("nói rõ Gmail", "Gmail của tiệm" in kq["loi"])
	la("doisoat@ vẫn lành, chưa nhắn", (tt[T.KHOA_TRANG_THAI]["loi"], nhan), ("", []))
	nhan = _chay(h, luu=luu)[4]
	la("lần hai nhắn một tin", len(nhan), 1)
	dung("tên hộp và khoá riêng", "Gmail tiem@gmail.com" in nhan[0][0] and nhan[0][1].startswith("ds_gmail_loi:"))


def _xu(ten, ch=None, co_san=(), tho=None):
	"""_xu_ly thật. co_san: bộ lọc thư đã có trả tên. Trả (kết quả, số tệp nhận, [việc ghi], tin Zalo)."""
	nhan, ghi, tin = [], [], []
	thu = NS(name="DST-1", nhan_luc="x", insert=lambda **k: ghi.append("insert"), db_set=lambda *a, **k: None)
	def lay(dt, loc=None, *a, **k):
		if isinstance(loc, dict) and "message_id" in loc:
			return "DST-0" if co_san and co_san(loc) else None
		return None
	fr = NS(db=NS(get_value=lay), get_doc=lambda *a, **k: thu, utils=NS(now_datetime=lambda: "2027-01-02 10:00:00"))
	from vagabond import kenh_zalo
	with patch.object(T, "_frappe", lambda: fr), patch.object(D, "lay_khoa_dns", _dns), patch.object(V, "_cong_ty", lambda: "A"), \
			patch.object(V, "_nhan_byte", lambda ten, byte, kenh, **k: nhan.append(ten) or [dict(name="DSN-1", ten_tep=ten)]), \
			patch.object(T, "_luu_tep_an_toan", lambda *a: "/x"), patch.object(T, "_link", lambda *a: ""), \
			patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(a[2])):
		return T._xu_ly(tho or _thu(ten), 5, ch or CH), len(nhan), ghi, tin


@ca("v1413 Gmail: thư đã nhận xong ở hộp kia thì bỏ qua; khác giờ gửi hoặc bản kia chưa xác thực thì vẫn nhận")
def _():
	G = dict(CH, gmail=1)
	t = T.doc_thu(_thu("relaxed.eml"))
	loc = []
	la("bản kia xong: không ghi gì", _xu("relaxed.eml", G, lambda l: loc.append(l) or True), (None, 0, [], []))
	la("so đủ bốn dấu", (loc[0]["message_id"], loc[0]["gui_luc"], loc[0]["ten_mien"], loc[0]["xong"], loc[0]["ket_qua"]),
		(t["message_id"], t["gui_luc"], t["mien"], 1, ["in", [T.KQ_XAC_THUC, T.KQ_KHONG_TEP]]))
	kq = _xu("relaxed.eml", G)
	la("chưa có: nhận tệp", (kq[0], kq[1] > 0, kq[2]), ("DST-1", True, ["insert"]))


@ca("v1413 Gmail: thư không phải đối tác hay thư quảng cáo của đối tác không lưu gì; thư giả mạo ghi sổ mà không nhắn nhóm")
def _():
	G = dict(CH, gmail=1)
	la("tên hiển thị giả tên miền, có tệp", _xu("", G, tho=_thu("relaxed.eml").replace(b"no-reply@onepay.vn", b"no-reply@lua.example")), (None, 0, [], []))
	la1 = b"From: shinhan.com.vn <la@lua.example>\r\nDate: Fri, 01 Jan 2027 10:00:00 +0700\r\nMessage-ID: <1@x>\r\nSubject: bao cao\r\n\r\nx\r\n"
	la("tên hiển thị giả tên miền", _xu("", G, tho=la1), (None, 0, [], []))
	qc = la1.replace(b"shinhan.com.vn <la@lua.example>", b"no-reply@greensm.com")
	la("quảng cáo không tệp", _xu("", G, tho=qc), (None, 0, [], []))
	gia = _thu("mien_khac.eml")
	la("giả mạo từ Gmail: ghi sổ, không nhắn", (_xu("", G, tho=gia)[1:3], _xu("", G, tho=gia)[3]), ((0, ["insert"]), []))
	la("giả mạo vào doisoat@: vẫn nhắn như cũ", len(_xu("", CH, tho=gia)[3]), 1)


@ca("v1413 GrabFood: kế toán đã chọn tay đúng giao dịch thì máy vẫn hiểu voucher làm lại; thiếu số khác thì giữ Lệch")
def _():
	chon = dict(du_lieu=json.dumps({"tien_ve_chon": {"gd": "BT-G", "boi": "kt@x", "luc": "2027-01-02 00:10:00"}}))
	n, ghi = _chay_grab([("BT-G", "2026-12-31", 800000, "Grab TT 1")], LAM_LAI, **chon)
	la("đã thấy tiền", (n["trang_thai_tien"], n["giao_dich_ngan_hang"], n["_ghi"]["lech_tien"]), ("Đã thấy tiền về", "BT-G", None))
	la("lượt bỏ đi", ghi["A"]["trang_thai_khop"], "Không áp dụng")
	n, ghi = _chay_grab([("BT-G", "2026-12-31", 790000, "Grab TT 1")], LAM_LAI, **chon)
	la("không giải thích được: lệch", (n["trang_thai_tien"], ghi), ("Lệch tiền về", {}))
	n, ghi = _chay_grab([("BT-G", "2026-12-31", 790000, "Grab TT 1"), ("BT-H", "2026-12-31", 800000, "Grab TT 1")], LAM_LAI, **chon)
	la("không lấy giao dịch khác thay lựa chọn của kế toán", (n["trang_thai_tien"], n["giao_dich_ngan_hang"], ghi),
		("Lệch tiền về", "BT-G", {}))


@ca("v1423 Gmail: xem người gửi trước; tên hiển thị giả tên miền hay không có địa chỉ thì không tải thân thư, không cất gì")
def _():
	h = _Hop({"grab.com": [3, 4, 5, 6]}, tu={3: b"From: grab.com <la@lua.example>\r\n\r\n", 4: b"\r\n",
		5: b"From: a@grab.com, b@lua.example\r\n\r\n"})
	chinh, loi = _Hop({None: [5]}), []
	_kq, doc, tt, _m, _n = _chay(h, chinh, ghi_loi=loi)
	la("lệnh lấy thư", h.lay, [(3, T.LAY_FROM), (4, T.LAY_FROM), (5, T.LAY_FROM), (6, T.LAY_FROM), (6, T.LAY_CA_THU)])
	la("chỉ xử lý thư đối tác, mốc đi tiếp", (doc, tt[T.KHOA_GMAIL]["uid"], loi), ([("chinh", 5), ("gmail", 6)], 6, []))
	la("không đánh dấu đã đọc", ["PEEK" in x for _u, x in h.lay], [True] * 5)
	la("doisoat@ vẫn lấy cả thư một lần", chinh.lay, [(5, T.LAY_CA_THU)])


@ca("v1423 Gmail: máy chủ không trả người gửi, hay đọc người gửi bị lỗi, thì thử lại rồi ghi sổ lỗi KHÔNG kèm nội dung thư")
def _():
	def hong(*a):
		raise ValueError("dia chi hong")
	for ten, tu, va in (("không trả", {3: b""}, T.la_thu_doi_tac), ("đọc lỗi", {}, hong)):
		luu, loi = {}, []
		h = _Hop({"grab.com": [3]}, tu=tu)
		with patch.object(T, "la_thu_doi_tac", va):
			for lan in range(T.SO_THU_LAI):
				la(ten + ": chưa vượt mốc trước lần cuối", loi, [])
				tt = _chay(h, luu=luu, ghi_loi=loi)[2]
		la(ten + ": không tải thân", {x for _u, x in h.lay}, {T.LAY_FROM})
		la(ten + ": sổ lỗi chỉ có dòng thay thế", (len(loi), loi[0][0], loi[0][1].startswith(b"X-Vagabond:")), (1, 3, True))
		la(ten + ": mốc đi tiếp", tt[T.KHOA_GMAIL]["uid"], 3)


@ca("v1423 Gmail: mất kết nối lúc lấy người gửi hay lúc tải thân thì giữ nguyên mốc dù bao nhiêu lượt; có mạng lại thì nhận đủ")
def _():
	for dut in (T.LAY_FROM, T.LAY_CA_THU):
		luu, loi = {}, []
		h = _Hop({"grab.com": [3]})
		h.dut = dut
		for _i in range(T.SO_THU_LAI + 2):
			kq, doc, tt, _m, _n = _chay(h, luu=luu, ghi_loi=loi)
			la(dut + ": mốc đứng yên, không ghi sổ lỗi thay thế", (tt[T.KHOA_GMAIL].get("uid"), loi), (0, []))
			dung(dut + ": báo lỗi cả lượt", "Gmail của tiệm" in kq.get("loi", ""))
		h.dut = None
		kq, doc, tt, _m, _n = _chay(h, luu=luu, ghi_loi=loi)
		la(dut + ": có mạng lại thì nhận", (("gmail", 3) in doc, tt[T.KHOA_GMAIL]["uid"], loi), (True, 3, []))
