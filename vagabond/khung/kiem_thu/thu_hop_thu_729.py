"""v729 Chat tư vấn khách đa kênh (anh Việt duyệt bản vẽ 07/12/2026).

Ca kiểm tầng khung:
  - phép thuần (hop_thu_thuan): chặn số tài khoản, cửa sổ nhắn, bộ lọc,
    đọc sự kiện ba kênh, trợ lý ba chế độ, bản nháp đơn, thân đơn Pancake;
  - đường chạm hệ trên kho giả trong bộ nhớ: tin trùng, kênh tắt, cửa gửi
    chặn số tài khoản và hết giờ, bấm Gửi hai lần, gửi lại sau khi kênh từ
    chối, lên đơn bấm lại không ra đơn thứ hai, trợ lý bỏ câu có số tài khoản.

Dữ liệu giả cùng dạng (tên, số điện thoại, mã khách kênh bịa), không đụng site.
"""

import contextlib
import datetime as dt
import itertools
import json
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402

BAY_GIO = dt.datetime(2026, 8, 15, 9, 0, 0)


# ================================================================ phép thuần


def _cau_qr(ma_don, so_tien, link):
	"""v757: câu QR gửi khách lấy từ chữ mẫu mặc định của tin Gửi mã QR (tin_tu_dong_thuan, một nguồn)."""
	from vagabond import tin_tu_dong_thuan as T

	return T.dien(T.mau("qr")[7], {"[Mã đơn]": ma_don, "[Số tiền]": T.so_tien(so_tien), "[Link QR]": link})

@ca("v729 chặn số tài khoản: dãy 8 tới 19 số, từ khoá tk/stk/ck kèm 6 số, link ảnh VietQR; tha số tiền, số điện thoại, ngày, link trang QR của đơn")
def _so_tai_khoan():
	chan = ["stk 0123456789 Vietcombank", "chuyển vào 1903 4567 8901 23 giúp em", "tk 123456", "ck vào 99887766 nhé",
		"https://img.vietqr.io/image/970422-0123456789-compact.png", "số 190345678901"]
	for c in chan:
		dung("chặn: %s" % c, t.so_tai_khoan_trong(c))
	tha = ["Panettone 780.000 đ, phí giao 62k", "gọi em 0901234567 nhé", "giao ngày 2026-12-24 khung 13h - 15h",
		"Mình mở link https://order.thevagabondpatisserie.com/tt?m=ab12cd34ef56 để quét mã QR", "đơn 1.250.000 đ",
		"Mã đơn 91429", "12 triệu cho 20 hộp"]
	for c in tha:
		la("tha: %s" % c, t.so_tai_khoan_trong(c), "")


@ca("v729 cửa sổ nhắn: Messenger, Instagram, WhatsApp 24 giờ, Zalo 7 ngày (48 giờ đầu miễn phí); khách chưa nhắn thì đóng")
def _cua_so():
	g = 1800000000
	la("FB còn 23 giờ", t.cua_so("facebook", g - 3600, g)["chu"], "Còn 23 giờ")
	la("FB quá 24 giờ", t.cua_so("facebook", g - 24 * 3600 - 1, g)["mo"], 0)
	la("Zalo 3 ngày vẫn mở, có phí", (t.cua_so("zalo", g - 72 * 3600, g)["mo"], t.cua_so("zalo", g - 72 * 3600, g)["mien_phi"]), (1, 0))
	la("Zalo 30 giờ miễn phí", t.cua_so("zalo", g - 30 * 3600, g)["mien_phi"], 1)
	la("Zalo quá 7 ngày", t.cua_so("zalo", g - 169 * 3600, g)["mo"], 0)
	la("chưa nhắn", t.cua_so("whatsapp", 0, g)["mo"], 0)


@ca("v729 bộ lọc danh sách: mọi chip chạy trong SQL, giai đoạn và kênh lạ bị từ chối")
def _bo_loc():
	w, p = t.dk_loc("chua_tra_loi", "zalo", 7, "Thu Hà", "sales@x", "2026-08-15 09:00:00", "Tư vấn")
	dung("có lưu trữ", "luu_tru" in w)
	dung("có kênh", "h.kenh = %s" in w and "zalo" in p)
	dung("có giai đoạn", "h.giai_doan = %s" in w and "Tư vấn" in p)
	dung("chưa trả lời tính cả hạn nhắn", "h.han_nhan > %s" in w)
	la("tìm hai từ thành hai điều kiện", w.count("h.ten_hien like %s"), 2)
	w2, p2 = t.dk_loc("", "", 0, "0901 234 567", "", "2026-08-15 09:00:00")
	dung("tìm theo số", "h.sdt like %s" in w2 and "%901234567%" in p2)
	nem("kênh lạ", lambda: t.dk_loc("", "telegram", 1, "", "", "x"), ValueError)
	nem("giai đoạn lạ", lambda: t.dk_loc("", "", 1, "", "", "x", "Đã chốt"), ValueError)
	nem("bộ lọc lạ", lambda: t.dk_loc("la", "", 1, "", "", "x"), ValueError)
	for ma in t.LOC_TT:
		dung("chip %r có tên" % ma, t.TEN_LOC_TT.get(ma))


@ca("v729 đọc sự kiện: Messenger (tin, vọng, ảnh), WhatsApp (chữ, nút), Zalo (khách nhắn, OA nhắn); sự kiện đã xem bỏ qua")
def _doc_su_kien():
	goi = {"object": "page", "entry": [{"id": "PAGE1", "messaging": [
		{"sender": {"id": "U1"}, "recipient": {"id": "PAGE1"}, "timestamp": 1, "message": {"mid": "m1", "text": "Giá bánh?"}},
		{"sender": {"id": "PAGE1"}, "recipient": {"id": "U1"}, "timestamp": 2, "message": {"mid": "m2", "text": "Dạ", "is_echo": True}},
		{"sender": {"id": "U1"}, "recipient": {"id": "PAGE1"}, "timestamp": 3, "message": {"mid": "m3", "attachments": [{"type": "image", "payload": {"url": "https://x/a.jpg"}}]}},
		{"sender": {"id": "U1"}, "recipient": {"id": "PAGE1"}, "timestamp": 4, "read": {"watermark": 4}}]}]}
	ds = t.doc_meta(goi)
	la("ba tin", [(x["ma_tin"], x["chieu"], x["ma_khach"], x["loai"]) for x in ds],
		[("m1", "Vào", "U1", "Chữ"), ("m2", "Ra", "U1", "Chữ"), ("m3", "Vào", "U1", "Ảnh")])
	la("ảnh giữ link", ds[2]["tep"], "https://x/a.jpg")
	la("Instagram", t.doc_meta(dict(goi, object="instagram"))[0]["kenh"], "instagram")
	la("vật lạ", t.doc_meta({"object": "user"}), [])


@ca("v1070 cuộc chat Pancake đang giữ: tin Instagram về ở standby vẫn đọc đủ, đúng chiều; về cả hai ngả thì cùng một mã tin")
def _standby():
	khach = {"sender": {"id": "K1"}, "recipient": {"id": "IG1"}, "timestamp": 1000, "message": {"mid": "m1", "text": "giao đúng giờ giúp mình"}}
	tiem = {"sender": {"id": "IG1"}, "recipient": {"id": "K1"}, "timestamp": 2000, "message": {"mid": "m2", "text": "dạ", "is_echo": True, "app_id": 9}}
	xem = {"sender": {"id": "K1"}, "recipient": {"id": "IG1"}, "timestamp": 3000, "read": {"mid": "m2"}}
	ds = t.doc_meta({"object": "instagram", "entry": [{"id": "IG1", "standby": [khach, tiem, xem]}]})
	la("hai tin", [(x["kenh"], x["ma_kenh"], x["ma_khach"], x["ma_tin"], x["chieu"], x["noi_dung"]) for x in ds],
		[("instagram", "IG1", "K1", "m1", "Vào", "giao đúng giờ giúp mình"), ("instagram", "IG1", "K1", "m2", "Ra", "dạ")])
	la("hai ngả một mã", {x["ma_tin"] for x in t.doc_meta({"object": "instagram", "entry": [{"id": "IG1", "messaging": [khach], "standby": [khach]}]})}, {"m1"})
	dung("Trang xin cả standby", "standby" in t.TRUONG_TRANG.split(","))


@ca("v1070 Meta từ chối vì ứng dụng khác giữ cuộc chat: câu lỗi chỉ sang Pancake; lỗi khác giữ câu cũ")
def _giu_chat():
	import sys
	import types
	import unittest.mock as um

	from vagabond import hop_thu_khach as H

	def loi(chu):
		r = types.SimpleNamespace(status_code=400, content=b"x", json=lambda: {"error": {"code": 100, "message": chu}})
		rq = types.SimpleNamespace(request=lambda *a, **k: r, exceptions=types.SimpleNamespace(ConnectTimeout=TimeoutError))
		with um.patch.dict(sys.modules, {"requests": rq}):
			try:
				H._graph("POST", "me/messages", "tok", than={})
			except H.LoiGui as e:
				return str(e)
	dung("chỉ chỗ trả lời", "Trả lời khách này trên Pancake" in loi("(#100) Invalid operation: not the thread owner"))
	dung("lỗi khác", "Facebook từ chối" in loi("Lỗi lạ"))
	wa = {"entry": [{"changes": [{"value": {"metadata": {"phone_number_id": "P1"}, "contacts": [{"wa_id": "84900000001", "profile": {"name": "Khách Thử"}}],
		"messages": [{"from": "84900000001", "id": "w1", "timestamp": "5", "type": "text", "text": {"body": "Hello"}},
			{"from": "84900000001", "id": "w2", "timestamp": "6", "type": "button", "button": {"text": "Đặt bánh"}}],
		"statuses": [{"id": "w0", "status": "read"}]}}]}]}
	la("WhatsApp hai tin", [(x["ma_tin"], x["noi_dung"], x["ten"]) for x in t.doc_whatsapp(wa)], [("w1", "Hello", "Khách Thử"), ("w2", "Đặt bánh", "Khách Thử")])
	z1 = t.doc_zalo({"event_name": "user_send_text", "sender": {"id": "ZU1"}, "recipient": {"id": "OA1"}, "timestamp": "7", "message": {"msg_id": "z1", "text": "Chào shop"}})
	la("Zalo khách nhắn", [(x["chieu"], x["ma_khach"], x["ma_kenh"]) for x in z1], [("Vào", "ZU1", "OA1")])
	z2 = t.doc_zalo({"event_name": "oa_send_text", "sender": {"id": "OA1"}, "recipient": {"id": "ZU1"}, "timestamp": "8", "message": {"msg_id": "z2", "text": "Dạ"}})
	la("Zalo OA nhắn", [(x["chieu"], x["ma_khach"]) for x in z2], [("Ra", "ZU1")])
	la("Zalo quan tâm bỏ qua", t.doc_zalo({"event_name": "follow"}), [])


@ca("v729 trợ lý ba chế độ: Duyệt từng tin luôn chờ; kênh chưa bật tự gửi luôn chờ; Giảm giá luôn là tin quan trọng; ngoài giờ gửi câu hẹn")
def _quyet_gui():
	la("duyệt từng tin", t.quyet_gui("duyet_tung_tin", True, [], [], 0, "hoi_gia", True), "cho_duyet")
	la("kênh chưa bật tự gửi", t.quyet_gui("tu_dong", False, [], [], 0, "hoi_gia", True), "cho_duyet")
	la("tự động, câu thường", t.quyet_gui("tu_dong", True, [], [], 0, "khac", True), "tu_gui")
	la("tự động nhưng cần người", t.quyet_gui("tu_dong", True, [], [], 1, "khac", True), "cho_duyet")
	la("giảm giá luôn chờ dù đã bỏ khỏi danh sách", t.quyet_gui("tu_dong", True, ["giam_gia"], [], 0, "khac", True), "cho_duyet")
	la("nhận đơn đang bật", t.quyet_gui("tu_dong", True, ["nhan_don"], ["nhan_don"], 0, "khac", True), "cho_duyet")
	la("duyệt quan trọng: hỏi giá tự gửi", t.quyet_gui("duyet_quan_trong", True, [], [], 0, "hoi_gia", True), "tu_gui")
	la("duyệt quan trọng: chủ đề khác chờ", t.quyet_gui("duyet_quan_trong", True, [], [], 0, "khac", True), "cho_duyet")
	la("ngoài giờ", t.quyet_gui("tu_dong", True, [], [], 0, "hoi_gia", False), "hen")
	la("chế độ lạ", t.quyet_gui("bay", True, [], [], 0, "hoi_gia", True), "cho_duyet")
	dung("tiếng Anh là nhóm quan trọng", "tieng_anh" in t.nhom_quan_trong("Do you deliver to Thao Dien on Dec 25?", "Yes"))
	dung("đơn trên 3 triệu", "don_lon" in t.nhom_quan_trong("lấy 5 hộp", "Tổng 3.900.000 đ ạ"))
	la("JSON hỏng thì cần người", t.doc_tra_loi_tro_ly("không phải json")["can_nguoi"], 1)
	for ma in t.CHE_DO:
		dung("chế độ %s có tên và giải thích" % ma, t.TEN_CHE_DO.get(ma) and t.GIAI_THICH_CHE_DO.get(ma))
	for ma, ten, gt in t.NHOM_QUAN_TRONG:
		dung("nhóm %s có tên và giải thích" % ma, ten and gt)


@ca("v729 bản nháp đơn: mã món lạ, Sales lạ, cửa hàng lạ bị bỏ kèm lỗi; giá từ màn hình KHÔNG được nhận; toạ độ rác thành None")
def _chuan_nhap():
	d = {"ten": " Chị Thử ", "sdt": "0900 000 123", "mon": [{"ma": "M1", "sl": 2, "gia": 1}, {"ma": "LA", "sl": 1}, {"ma": "M2", "sl": 0}],
		"sales": "la@x", "cua_hang": "KHO_LA", "thanh_toan": "bitcoin", "lat": "abc", "lng": "106.7", "giam": "-5", "the": ["Quà tặng", ""]}
	p, loi = t.chuan_nhap(d, {"M1", "M2"}, {"sales@x"}, {"D1"})
	la("món: chỉ M1, không mang giá", p["mon"], [{"ma": "M1", "sl": 2}])
	la("ba lỗi", len(loi), 3)
	la("Sales lạ bỏ", p["sales"], "")
	la("cửa hàng lạ bỏ", p["cua_hang"], "")
	la("cách trả lạ bỏ", p["thanh_toan"], "")
	la("toạ độ", (p["lat"], p["lng"]), (None, 106.7))
	la("giảm âm thành 0", p["giam"], 0)
	la("sđt chỉ số", p["sdt"], "0900000123")
	la("thẻ rỗng bỏ", p["the"], ["Quà tặng"])
	p2, loi2 = t.chuan_nhap(dict(d, vat=1, mst="123"), {"M1"}, {"sales@x"})
	dung("MST sai độ dài", any("Mã số thuế" in x for x in loi2))
	thieu = t.thieu_de_len_don({"ten": "", "sdt": "12", "mon": [], "tai_quay": 0, "dia_chi": "", "nguoi_nhan_la_nguoi_dat": 0,
		"ngay": "", "khung_gio": "", "thanh_toan": "", "giam": 5000, "ly_do_giam": "", "sales": "", "cua_hang": ""})
	la("liệt kê đủ chỗ thiếu một lượt", len(thieu), 12)


@ca("v729 tổng tiền MỘT nơi tính: miễn phí giao, giảm không vượt tiền món; màn hình không tự cộng tiền")
def _tinh_tong():
	mon = [{"gia": 780000, "sl": 2}, {"gia": 17000, "sl": 1}]
	la("có phí", t.tinh_tong(mon, 62000)["tong"], 1639000)
	la("miễn phí giao", t.tinh_tong(mon, 62000, 1)["tong"], 1577000)
	la("giảm vượt tiền món", t.tinh_tong(mon, 0, 0, 9999999)["giam"], 1577000)
	import os
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	js = open(os.path.join(goc, "public", "js", "bep", "97-hop-thu.js"), encoding="utf-8").read()
	dung("màn Tạo đơn hỏi máy chủ xem_tong", "hop_thu_don.' + 'xem_tong" in js.replace("HTK_D + 'xem_tong", "hop_thu_don.' + 'xem_tong"))
	dung("màn không nhân giá với số lượng", ".gia * " not in js and "gia*" not in js and "* m.gia" not in js)


@ca("v729 thân đơn Pancake: ghi chú mang mã nháp, cửa hàng, thẻ; không gửi ô tags; nhận tại quầy lấy địa chỉ cửa hàng, không phí giao")
def _than_don():
	p = {"ten": "Chị Thử", "sdt": "0900000123", "nguoi_nhan_la_nguoi_dat": 0, "ten_nhan": "Cô Lan", "sdt_nhan": "0900000789",
		"dia_chi": "5 Hẻm Minh Hoạ", "mon": [{"gia": 780000, "sl": 2}], "phi_giao": 62000, "thanh_toan": "chuyen_khoan",
		"the": ["Quà tặng"], "loi_chuc": "Merry Christmas", "tai_quay": 0}
	b = t.than_don_pancake(p, [{"variation_id": "U1", "quantity": 2}], "67", "DHT-00001", "Sales Thử", "Facebook",
		cua_hang={"nhan": "Cửa hàng D1", "dia_chi": "1 Đường Mẫu"})
	dung("dòng đầu là mã nháp", b["note"].splitlines()[0] == "Mã nháp chat tư vấn: DHT-00001")
	dung("ghi cửa hàng", "Cửa hàng làm và giao: Cửa hàng D1" in b["note"])
	dung("thẻ trong ghi chú", "Thẻ: Quà tặng" in b["note"])
	dung("không gửi tags", "tags" not in b)
	la("người nhận riêng", (b["shipping_address"]["full_name"], b["shipping_address"]["phone_number"]), ("Cô Lan", "0900000789"))
	la("phí khách", b["shipping_fee"], 62000)
	q = t.than_don_pancake(dict(p, tai_quay=1), [], "67", "DHT-2", cua_hang={"nhan": "Cửa hàng D1", "dia_chi": "1 Đường Mẫu"})
	la("tại quầy: địa chỉ cửa hàng, không phí", (q["shipping_address"]["address"], q["shipping_fee"], q["received_at_shop"]), ("1 Đường Mẫu", 0, True))
	dung("tại quầy ghi chú", "Nhận tại quầy: Cửa hàng D1" in q["note"])
	ds = [{"id": "A", "display_id": "9001", "status": 6, "note": "Mã nháp chat tư vấn: DHT-00001"},
		{"id": "B", "display_id": "9002", "status": 0, "note": "Mã nháp chat tư vấn: DHT-000011"},
		{"id": "C", "display_id": "9003", "status": 1, "note": "x\nMã nháp chat tư vấn: DHT-00001\ny"}]
	la("tìm đúng đơn của nháp, bỏ đơn huỷ và mã gần giống", t.tim_don_cua_nhap(ds, "DHT-00001"), ("C", "9003"))
	dung("câu QR không có số tài khoản", not t.so_tai_khoan_trong(_cau_qr("9003", 1639000, "https://order.thevagabondpatisserie.com/tt?m=ab12cd")))


# ================================================================ kho giả

class LoiTrung(Exception):
	pass


class Kho:
	"""Kho giả trong bộ nhớ cho ba doctype của Chat tư vấn khách. Đủ phép lọc bằng, in,
	not in, !=, >=, like đầu chuỗi mà mã nghiệp vụ dùng."""

	def __init__(self, cd=None):
		self.bang = {"Vagabond Hoi Thoai": {}, "Vagabond Tin Nhan": {}, "Vagabond Don Hop Thu": {}}
		self.cd = Doi(cd or {})
		self.so = itertools.count(1)
		self.commit = 0
		self.hang_doi = []

	@staticmethod
	def _khop(r, loc):
		if isinstance(loc, str):
			return r.get("name") == loc
		for k, v in (loc or {}).items():
			x = r.get(k)
			if isinstance(v, (list, tuple)):
				op, gt = v[0], v[1]
				if op == "in" and x not in gt:
					return False
				if op == "not in" and x in gt:
					return False
				if op == "!=" and x == gt:
					return False
				if op == ">=" and not (x is not None and x >= gt):
					return False
				if op == "like" and not str(x or "").startswith(gt.rstrip("%")):
					return False
				if op == "<" and not (x is not None and x < gt):
					return False
			elif x != v:
				return False
		return True

	def tim(self, dtp, loc):
		return [r for r in self.bang.get(dtp, {}).values() if self._khop(r, loc)]

	# frappe.db
	def exists(self, dtp, loc=None):
		r = self.tim(dtp, loc)
		return r[0]["name"] if r else None

	def get_value(self, dtp, loc, cot="name", as_dict=False, for_update=False, **k):
		r = self.tim(dtp, loc)
		if not r:
			return None
		r = r[0]
		if cot == "*":
			return Doi(r)
		if isinstance(cot, (list, tuple)):
			d = Doi({c: r.get(c) for c in cot})
			return d if as_dict else tuple(d.values())
		return r.get(cot)

	def set_value(self, dtp, ten, o, gt=None, update_modified=True):
		r = self.bang[dtp][ten]
		r.update(o if isinstance(o, dict) else {o: gt})

	def sql(self, cau="", *a, **k):
		return [(1,)] if "get_lock" in str(cau) else []

	def lam_commit(self, *a, **k):
		self.commit += 1

	# frappe.get_doc
	def get_doc(self, a, ten=None):
		if isinstance(a, dict):
			return Ban(self, Doi(a))
		if a == "Vagabond Cai Dat Hop Thu":
			return self.cd
		return Ban(self, Doi(self.bang[a][ten]), co=True)

	def get_all(self, dtp, filters=None, fields=None, order_by=None, limit_page_length=None, pluck=None, **k):
		ds = loc_hoac([Doi(r) for r in self.tim(dtp, filters)], k.get("or_filters"))
		if order_by and order_by.startswith("luc desc"):
			ds.sort(key=lambda r: r.get("luc") or dt.datetime.min, reverse=True)
		if pluck:
			return [r.get(pluck) for r in ds]
		return ds[:limit_page_length] if limit_page_length else ds


def loc_hoac(ds, hoac):
	"""or_filters giả cho hai phép app đang dùng: ô trống, không bắt đầu bằng."""
	def dat(r, o, phep, v):
		x = r.get(o)
		return not x if (phep, v) == ("is", "not set") else bool(x) and not str(x).startswith(v.rstrip("%")) if phep == "not like" else 1 / 0
	return [r for r in ds if any(dat(r, *d) for d in hoac)] if hoac else ds


class Ban(Doi):
	def __init__(self, kho, d, co=False):
		super().__init__(d)
		object.__setattr__(self, "_kho", kho)
		object.__setattr__(self, "_co", co)

	def insert(self, **k):
		kho = self._kho
		bang = kho.bang[self["doctype"]]
		for o in ("ma_tin", "khoa"):
			if self.get(o) and any(r.get(o) == self[o] for r in bang.values()):
				raise frappe.DuplicateEntryError(o)
		self["name"] = self.get("name") or "%s-%d" % (self["doctype"].split()[-1], next(kho.so))
		bang[self["name"]] = dict(self)
		return self

	def save(self, **k):
		self._kho.bang[self["doctype"]][self["name"]].update(dict(self))

	def update(self, d):
		dict.update(self, d)

	def __setattr__(self, k, v):
		self[k] = v


def _dung_kho(kho, vai=("Sales User",)):
	db = types.SimpleNamespace(exists=kho.exists, get_value=kho.get_value, set_value=kho.set_value, sql=kho.sql,
		commit=kho.lam_commit, after_commit=types.SimpleNamespace(add=lambda f: f()), rollback=lambda *a, **k: None)
	return [
		um.patch.object(frappe, "db", db, create=True),
		um.patch.object(frappe, "get_doc", kho.get_doc, create=True),
		um.patch.object(frappe, "get_all", kho.get_all, create=True),
		um.patch.object(frappe, "get_roles", lambda *a, **k: list(vai), create=True),
		um.patch.object(frappe, "enqueue", lambda *a, **k: kho.hang_doi.append((a, k)), create=True),
		um.patch.object(frappe, "publish_realtime", lambda *a, **k: None, create=True),
		um.patch.object(frappe, "DuplicateEntryError", LoiTrung, create=True),
		um.patch.object(frappe, "PermissionError", type("PermissionError", (Exception,), {}), create=True),
		um.patch.object(frappe.utils, "get_datetime", lambda v=None: v if isinstance(v, dt.datetime) else (
			dt.datetime.strptime(str(v)[:19], "%Y-%m-%d %H:%M:%S") if v else BAY_GIO), create=True),
		um.patch.object(frappe.utils, "convert_utc_to_system_timezone", lambda d: d + dt.timedelta(hours=7), create=True),
	]


class Moi:
	def __init__(self, kho, vai=("Sales User",)):
		self.va = _dung_kho(kho, vai)

	def __enter__(self):
		for v in self.va:
			v.start()
		from vagabond import hop_thu_khach as hk
		# get_datetime, now_datetime đã import vào mô đun lúc nạp: vá thẳng ở đó.
		self.va2 = [um.patch.object(hk, "get_datetime", frappe.utils.get_datetime), um.patch.object(hk, "now_datetime", lambda: BAY_GIO)]
		for v in self.va2:
			v.start()
		return hk

	def __exit__(self, *a):
		for v in self.va2 + self.va:
			v.stop()


CD_BAT = {"bat": 1, "fb_nhan": 1, "fb_gui": 1, "zl_nhan": 1, "zl_gui": 0, "ig_nhan": 0, "wa_nhan": 0, "tro_ly_bat": 0}


def _tin_vao(ma="m1", chu="Giá bánh bao nhiêu?", kenh="facebook"):
	return t._tin(kenh, "PAGE1", "U1", ma, "Vào", int((BAY_GIO - dt.timedelta(hours=7)).timestamp() * 1000) - 60000, chu)


# ================================================================ đường chạm hệ

@ca("v729 nhận tin: kênh tắt không ghi; cùng mã tin hai lần chỉ ghi một; hội thoại thành Chưa trả lời, mở cửa sổ 24 giờ, đọc số điện thoại trong tin")
def _nhan_tin():
	kho = Kho(dict(CD_BAT, fb_nhan=0))
	with Moi(kho) as hk:
		la("kênh tắt", hk.ghi_tin(_tin_vao()), "")
		la("không có tin", len(kho.bang["Vagabond Tin Nhan"]), 0)
	kho = Kho(CD_BAT)
	with Moi(kho) as hk:
		dung("ghi lần một", hk.ghi_tin(_tin_vao(chu="Giao cho chị số 0900 000 123 nhé")))
		la("lần hai cùng mã", hk.ghi_tin(_tin_vao(chu="Giao cho chị số 0900 000 123 nhé")), "")
		la("một tin", len(kho.bang["Vagabond Tin Nhan"]), 1)
		h = list(kho.bang["Vagabond Hoi Thoai"].values())[0]
		la("chờ trả lời", (h["cho_tra_loi"], h["so_chua_doc"], h["giai_doan"]), (1, 1, "Mới hỏi"))
		la("hạn nhắn 24 giờ sau tin khách", h["han_nhan"] - h["khach_nhan_cuoi"], dt.timedelta(hours=24))
		la("số điện thoại", h["sdt"], "0900000123")
		dung("xếp lượt lấy tên khách", any("lay_ten" in a[0][0] for a in kho.hang_doi))
		dung("trợ lý tắt thì không xếp soạn", not any("soan" in a[0][0] for a in kho.hang_doi))


def _ht_mo(kho, gio_truoc=1, kenh="facebook"):
	luc = BAY_GIO - dt.timedelta(hours=gio_truoc)
	kho.bang["Vagabond Hoi Thoai"]["HT-1"] = {"name": "HT-1", "kenh": kenh, "ma_khach_kenh": "U1", "khach_nhan_cuoi": luc,
		"giai_doan": "Mới hỏi", "sales": None, "cho_tra_loi": 1}


@ca("v729 cửa gửi: câu có số tài khoản bị chặn TRƯỚC khi ghi và trước khi gọi kênh; hết 24 giờ bị chặn; kênh chưa bật gửi bị chặn")
def _cua_gui_chan():
	for chu, gio, cd, nhan in (("stk 0123456789 Vietcombank ạ", 1, CD_BAT, "số tài khoản"),
			("Dạ vâng ạ", 25, CD_BAT, "Đã quá thời gian"), ("Dạ vâng ạ", 1, dict(CD_BAT, fb_gui=0), "chưa bật")):
		kho = Kho(cd)
		_ht_mo(kho, gio)
		goi = []
		with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"):
			try:
				hk.gui_trong_khoa("HT-1", chu, "Sales", "s@x", "k1")
				loi = ""
			except Exception as e:
				loi = str(e)
		dung("chặn: %s (%s)" % (nhan, loi[:60]), nhan in loi)
		la("không gọi kênh: " + nhan, goi, [])
		la("không ghi tin: " + nhan, len(kho.bang["Vagabond Tin Nhan"]), 0)


@ca("v729 bấm Gửi hai lần cùng khoá: kênh chỉ nhận một tin; kênh từ chối thì bấm lại gửi được (khoá nhả), dòng lỗi cũ còn trong lịch sử")
def _gui_hai_lan():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	goi = []
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid-%d" % len(goi)):
		a = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
		b = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
		la("lần hai trả dòng cũ", (a["ok"], b["ok"], b.get("lap"), a["tin"] == b["tin"]), (1, 1, 1, True))
		la("kênh nhận một lần", len(goi), 1)
		h = kho.bang["Vagabond Hoi Thoai"]["HT-1"]
		la("hội thoại: hết chờ, sang Tư vấn, nhận Sales", (h["cho_tra_loi"], h["giai_doan"], h["sales"]), (0, "Tư vấn", "s@x"))
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	lan = []

	def kenh(h, c):
		lan.append(c)
		if len(lan) == 1:
			raise hk.LoiGui("Meta từ chối")
		return "mid-2"
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", kenh):
		a = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k2")
		b = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k2")
	la("lần một lỗi, lần hai gửi được", (a["ok"], b["ok"], len(lan)), (0, 1, 2))
	la("hai dòng: một lỗi, một đã gửi", sorted(r["trang_thai"] for r in kho.bang["Vagabond Tin Nhan"].values()), ["Lỗi", "Đã gửi"])


@ca("v729 trợ lý: câu soạn có số tài khoản bị bỏ, không thành câu chờ duyệt; Duyệt từng tin không tự gửi")
def _tro_ly():
	from vagabond import hop_thu_tro_ly as tl

	for tra_loi, mong in (("Dạ mình chuyển vào stk 0123456789 Vietcombank ạ", 0), ("Dạ Panettone 780.000 đ ạ", 1)):
		kho = Kho(dict(CD_BAT, tro_ly_bat=1, che_do="Duyệt từng tin"))
		_ht_mo(kho)
		kho.bang["Vagabond Tin Nhan"]["T1"] = {"name": "T1", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Giá Panettone?",
			"luc": BAY_GIO - dt.timedelta(minutes=5), "trang_thai": "Đã nhận"}
		goi = []
		with Moi(kho) as hk, um.patch.object(tl, "now_datetime", lambda: BAY_GIO), um.patch.object(tl, "_dem_hom_nay", lambda: 0), \
				um.patch.object(tl, "_mon_tro_ly", lambda: []), um.patch.object(tl, "_goi", lambda *a: json.dumps({"tra_loi": tra_loi, "chu_de": "hoi_gia"})), \
				um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "x"):
			tl.soan("HT-1")
		cho = [r for r in kho.bang["Vagabond Tin Nhan"].values() if r.get("trang_thai") == "Chờ duyệt"]
		la("câu chờ duyệt: " + tra_loi[:30], len(cho), mong)
		la("không tự gửi: " + tra_loi[:30], goi, [])


@contextlib.contextmanager
def _mo_dun_gia(ten, **ham):
	"""Thay một mô đun nặng (don_hang, don_web...) bằng bản giả chỉ có các hàm ca cần.

	Các mô đun đó nạp frappe.rate_limiter và Frappe thật nên không nạp được trong
	bộ khung; len_don nạp chúng bên trong thân hàm nên thay ở sys.modules là đủ.
	"""
	import vagabond

	m = types.ModuleType("vagabond." + ten)
	for k, v in ham.items():
		setattr(m, k, v)
	with um.patch.dict(sys.modules, {"vagabond." + ten: m}), um.patch.object(vagabond, ten, m, create=True):
		yield m


@ca("v729 lên đơn: bấm lại khi đơn đã lên trả đúng đơn cũ; lần gửi trước treo thì tìm đơn trên Pancake theo mã nháp, KHÔNG gửi đơn thứ hai")
def _len_don_lai():
	from vagabond import hop_thu_don as hd

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	p = {"ten": "Chị Thử", "sdt": "0900000123", "mon": [{"ma": "M1", "sl": 1}], "cua_hang": "D1"}
	kho.bang["Vagabond Don Hop Thu"]["DHT-1"] = {"name": "DHT-1", "doctype": "Vagabond Don Hop Thu", "hoi_thoai": "HT-1",
		"trang_thai": "Đã lên đơn", "ma_don": "9003", "du_lieu": json.dumps(p), "tong": 780000}
	kho.bang["Vagabond Don Hop Thu"]["DHT-2"] = {"name": "DHT-2", "doctype": "Vagabond Don Hop Thu", "hoi_thoai": "HT-1",
		"trang_thai": "Đang gửi", "gui_luc": BAY_GIO - dt.timedelta(minutes=5), "du_lieu": json.dumps(p), "tong": 780000}
	gui = []
	gan = []
	c = Doi(pancake_shop_id="67")
	with Moi(kho), um.patch.object(hd, "now_datetime", lambda: BAY_GIO), um.patch.object(hd, "get_datetime", frappe.utils.get_datetime), \
			um.patch.object(hd, "_them_gia", lambda x, *a: x), um.patch("vagabond.lib.cfg", lambda: c, create=True), \
			um.patch("vagabond.lib.key", lambda *a: "khoa-gia", create=True), \
			um.patch.object(hd, "_tim_tren_pancake", lambda c, k, ma, sdt: ("PID-2", "9004") if ma == "DHT-2" else (None, None)), \
			um.patch.object(hd, "_gan_don", lambda d, ht, p, pid, did: gan.append((d.name, pid, did))), \
			_mo_dun_gia("don_hang", _gui_pancake=lambda *a: gui.append(a) or (200, {}, None)), \
			_mo_dun_gia("don_web", phan_loai_pancake=lambda *a: {"ok": 1}), \
			_mo_dun_gia("tang_qua_don", con_phai_cho=lambda s: s is not None and s < 60):
		r1 = hd.len_don("DHT-1")
		r2 = hd.len_don("DHT-2")
	la("đơn đã lên: trả đơn cũ", (r1["ma_don"], r1.get("lap")), ("9003", 1))
	la("đơn treo: gắn đơn tìm thấy", (r2["ma_don"], r2.get("tim_lai"), gan), ("9004", 1, [("DHT-2", "PID-2", "9004")]))
	la("không gửi Pancake lần nào", gui, [])


@ca("v729 trợ lý tự gửi mà kênh từ chối: câu soạn trở về Chờ duyệt, nhả khoá gửi để Sales gửi tay; gửi được thì không đụng")
def _tu_gui_hong():
	from vagabond import hop_thu_tro_ly as tl

	for ok, mong in ((0, ("Chờ duyệt", "")), (1, ("Đã gửi", "k-1"))):
		kho = Kho(CD_BAT)
		_ht_mo(kho)
		kho.bang["Vagabond Tin Nhan"]["D1"] = {"name": "D1", "hoi_thoai": "HT-1", "chieu": "Ra",
			"noi_dung": "Dạ Panettone 780.000 đ ạ", "trang_thai": "Đã gửi" if ok else "Lỗi", "khoa_gui": "k-1"}
		with Moi(kho) as hk, um.patch.object(hk, "gui_trong_khoa", lambda *a: {"ok": ok, "tin": "D1"}), \
				um.patch.object(hk, "_tinh_du_thao", lambda ht: None):
			kq = tl._tu_gui("HT-1", "Dạ Panettone 780.000 đ ạ", "k-1", "D1")
		r = kho.bang["Vagabond Tin Nhan"]["D1"]
		la("kết quả tự gửi ok=%d" % ok, kq, ok)
		la("trạng thái câu soạn ok=%d" % ok, (r["trang_thai"], r["khoa_gui"]), mong)


@ca("v729 Codex #671: khách nhắn thêm TRONG lúc kênh đang nhận tin Sales gửi thì hội thoại vẫn Chưa trả lời, số chưa đọc và tin cuối của khách giữ nguyên")
def _khach_nhan_trong_luc_gui():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	moi = BAY_GIO + dt.timedelta(seconds=3)

	def kenh(h, c):
		# Cửa nhận (webhook) ghi tin mới của khách trong lúc mình chờ Meta trả lời.
		kho.bang["Vagabond Hoi Thoai"]["HT-1"].update({"khach_nhan_cuoi": moi, "tin_cuoi": "Huỷ đơn giúp em", "tin_cuoi_luc": moi,
			"tin_cuoi_chieu": "Vào", "cho_tra_loi": 1, "so_chua_doc": 1})
		return "mid-1"
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", kenh):
		kq = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
	h = kho.bang["Vagabond Hoi Thoai"]["HT-1"]
	la("gửi được", kq["ok"], 1)
	la("tin khách mới vẫn chờ trả lời", (h["cho_tra_loi"], h["so_chua_doc"], h["tin_cuoi"], h["tin_cuoi_luc"]),
		(1, 1, "Huỷ đơn giúp em", moi))
	la("vẫn sang Tư vấn và nhận Sales", (h["giai_doan"], h["sales"]), ("Tư vấn", "s@x"))
	# Mốc Meta ghi cho tin khách có thể SỚM hơn lúc mình bắt đầu gửi (khách gõ trước khi Sales bấm):
	# chỉ mốc khách nhắn cuối đổi mới cho biết khách đã nhắn thêm.
	som = BAY_GIO - dt.timedelta(seconds=2)
	la("tin khách mốc sớm hơn lúc gửi vẫn giữ chờ", t.cap_sau_gui(BAY_GIO - dt.timedelta(hours=1), {"khach_nhan_cuoi": som,
		"tin_cuoi_luc": som, "giai_doan": "Tư vấn", "sales": "a"}, "Dạ", BAY_GIO, "b"), {"may_dap": 0})
	la("không có tin khách mới: xoá chờ như cũ", t.cap_sau_gui(BAY_GIO, {"khach_nhan_cuoi": BAY_GIO, "tin_cuoi_luc": BAY_GIO,
		"giai_doan": "Tư vấn", "sales": "a"}, "Dạ", BAY_GIO, "b"), {"tin_cuoi": "Bạn: Dạ", "tin_cuoi_luc": BAY_GIO,
		"tin_cuoi_chieu": "Ra", "cho_tra_loi": 0, "so_chua_doc": 0, "may_dap": 0})


@ca("v729 Codex #671: mất phản hồi sau khi gửi (hết giờ chờ) thì dòng Chưa rõ, GIỮ khoá: bấm lại cùng câu không gửi lần hai; tin vọng cùng câu chuyển thành Đã gửi")
def _chua_ro():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	lan = []

	def kenh(h, c):
		lan.append(c)
		raise hk.LoiChuaRo(hk.CHU_CHUA_RO)
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", kenh):
		a = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
		b = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
		la("hai lần bấm, kênh chỉ được gọi một lần", (a["ok"], b["ok"], b.get("lap"), b.get("chua_ro"), len(lan)), (0, 0, 1, 1, 1))
		r = kho.bang["Vagabond Tin Nhan"][a["tin"]]
		la("dòng Chưa rõ giữ khoá", (r["trang_thai"], r["khoa_gui"]), ("Chưa rõ", "k1"))
		hk._xac_nhan_chua_ro("HT-1", {"noi_dung": "Dạ có ạ"}, "facebook:mid-9")
		la("tin vọng tới: Đã gửi, có mã tin", (r["trang_thai"], r["ma_tin"]), ("Đã gửi", "facebook:mid-9"))
	from vagabond import hop_thu_tro_ly as tl

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	kho.bang["Vagabond Tin Nhan"]["D1"] = {"name": "D1", "hoi_thoai": "HT-1", "chieu": "Ra", "noi_dung": "Dạ ạ",
		"trang_thai": "Chưa rõ", "khoa_gui": "k-1"}
	with Moi(kho) as hk, um.patch.object(hk, "gui_trong_khoa", lambda *a: {"ok": 0, "tin": "D1", "chua_ro": 1}), \
			um.patch.object(hk, "_tinh_du_thao", lambda ht: None):
		tl._tu_gui("HT-1", "Dạ ạ", "k-1", "D1")
	r = kho.bang["Vagabond Tin Nhan"]["D1"]
	la("trợ lý tự gửi chưa rõ: KHÔNG trả về Chờ duyệt", (r["trang_thai"], r["khoa_gui"]), ("Chưa rõ", "k-1"))


@ca("v729 Codex #671 vòng 3: tin vọng của Trang tới TRONG lúc chờ kênh trả lời thì dòng thành Đã gửi; mất phản hồi sau đó KHÔNG ghi đè thành Chưa rõ hay Lỗi")
def _vong_khi_dang_gui():
	for loi, ten in (("chua_ro", "mất phản hồi"), ("tu_choi", "kênh báo lỗi")):
		kho = Kho(CD_BAT)
		_ht_mo(kho)
		kho.bang["Vagabond Hoi Thoai"]["HT-1"]["khoa"] = "facebook:PAGE1:U1"
		ghi = []

		def kenh(h, c):
			# Cửa nhận ghi tin vọng (Trang gửi đi, cùng câu) khi dòng còn Đang gửi.
			ghi.append(hk.ghi_tin(t._tin("facebook", "PAGE1", "U1", "mid-7", "Ra",
				int((BAY_GIO - dt.timedelta(hours=7)).timestamp() * 1000), "Dạ có ạ")))
			raise (hk.LoiChuaRo if loi == "chua_ro" else hk.LoiGui)("hết giờ")
		with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", kenh):
			kq = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
			lap = hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
		r = kho.bang["Vagabond Tin Nhan"][kq["tin"]]
		la("%s: tin vọng không thành dòng mới" % ten, (ghi, len(kho.bang["Vagabond Tin Nhan"])), ([""], 1))
		la("%s: dòng giữ Đã gửi, có mã tin" % ten, (r["trang_thai"], r["ma_tin"]), ("Đã gửi", "facebook:mid-7"))
		la("%s: báo gửi được, bấm lại trả dòng cũ" % ten, (kq["ok"], kq.get("chua_ro"), lap["ok"], lap.get("lap")), (1, None, 1, 1))
		h = kho.bang["Vagabond Hoi Thoai"]["HT-1"]
		la("%s: hội thoại hết chờ trả lời" % ten, (h["cho_tra_loi"], h["giai_doan"]), (0, "Tư vấn"))


@ca("v729 Codex #671: trợ lý tự gửi mà khách đã nhắn thêm sau tin câu soạn trả lời thì KHÔNG gửi, câu soạn nằm Chờ duyệt")
def _tu_gui_tin_moi():
	from vagabond import hop_thu_tro_ly as tl

	for them, mong_goi, mong_tt in ((0, 1, "Đã gửi"), (1, 0, "Chờ duyệt")):
		kho = Kho(CD_BAT)
		_ht_mo(kho)
		kho.bang["Vagabond Tin Nhan"]["T1"] = {"name": "T1", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Giá Panettone?",
			"luc": BAY_GIO - dt.timedelta(minutes=5), "trang_thai": "Đã nhận"}
		kho.bang["Vagabond Tin Nhan"]["D1"] = {"name": "D1", "doctype": "Vagabond Tin Nhan", "hoi_thoai": "HT-1", "chieu": "Ra",
			"noi_dung": "Dạ 780.000 đ ạ", "trang_thai": "Chờ duyệt", "tra_loi_tin": "T1", "luc": BAY_GIO - dt.timedelta(minutes=4)}
		if them:
			kho.bang["Vagabond Tin Nhan"]["T2"] = {"name": "T2", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Thôi huỷ đơn giúp em",
				"luc": BAY_GIO - dt.timedelta(minutes=1), "trang_thai": "Đã nhận"}
		goi = []
		with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "x"):
			tl._tu_gui("HT-1", "Dạ 780.000 đ ạ", "tl:D1", "D1", "T1")
		la("khách nhắn thêm=%d: số lần gọi kênh" % them, len(goi), mong_goi)
		la("khách nhắn thêm=%d: câu soạn" % them, kho.bang["Vagabond Tin Nhan"]["D1"]["trang_thai"], mong_tt)


@ca("v729 Codex #671: nhận tại quầy thì phí giao về 0 ở MỘT nơi chuẩn hoá: tổng màn hình, nháp và đơn Pancake bằng nhau")
def _phi_tai_quay():
	d = {"ten": "Chị Thử", "sdt": "0900000123", "mon": [{"ma": "M1", "sl": 1}], "tai_quay": 1, "phi_giao": 62000,
		"mien_phi": 1, "thanh_toan": "chuyen_khoan", "sales": "s@x", "cua_hang": "D1"}
	p, loi = t.chuan_nhap(d, {"M1"}, {"s@x"}, {"D1"})
	la("phí về 0", (p["phi_giao"], p["mien_phi"]), (0, 0))
	mon = [{"ma": "M1", "sl": 1, "gia": 780000}]
	la("tổng màn hình", t.tinh_tong(mon, p["phi_giao"], p["mien_phi"], p["giam"], 0)["tong"], 780000)
	d["tai_quay"] = 0
	p2, _ = t.chuan_nhap(d, {"M1"}, {"s@x"}, {"D1"})
	la("giao tận nơi giữ phí", p2["phi_giao"], 62000)


@ca("v729 Codex #671 vòng 5 (chạy thật thẻ Tạo đơn trên DOM giả): Tra phí hay Tra mã số thuế trả lời sau khi Sales đã chuyển thẻ rồi mở lại Tạo đơn thì KHÔNG ghi đè nháp mới, không thay thanh nút của lượt mới")
def _tao_don_tra_muon():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_don_729.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	for nut in ("tra_phi", "tra_mst"):
		la("%s trả muộn: nháp trên máy chủ giữ ghi chú vừa sửa, thanh nút giữ lượt mới" % nut, k.get(nut),
			{"may_ghi_chu": "mới", "ve_lai_the_cu": 0, "doi_thanh_nut": 0, "nhap_cho": None})
	la("Tra phí trả lời khi Sales đang ở thẻ Thông tin: thanh nút đáy giữ của Thông tin, không lưu nháp lại", k.get("o_thong_tin"),
		{"nut_day": "Thông tin", "luu_them": 0})
	la("đọc lại đơn để hỏi gửi QR mà Sales đã sang Thông tin: không hỏi gửi QR", k.get("qr_sau_doc_lai"), {"hoi_qr": [], "doc_lai": 1})
	la("bấm Tạo đơn khi Tra phí đang chờ: thẻ vẽ lại cùng khung, lời trả cũ không ghi đè nháp mới", k.get("tao_don_lai"),
		{"may_ghi_chu": "mới", "len_don": 1})

@ca("v729 Codex #671 (chạy thật 97-hop-thu.js trong node): đổi hội thoại trên màn máy tính thì bộ hẹn và lời trả muộn của hội thoại cũ không vẽ đè; rời thẻ Tạo đơn thì nháp lưu ngay trước khi nạp lại; hai lần lưu nối tiếp dùng đúng mã nháp")
def _luot_man_may():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_luot_729.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("sau khi chuyển sang B chỉ vẽ B", k.get("ve_sau_khi_chuyen"), ["B"])
	la("A, B rồi A: mỗi nhịp chỉ một lần hỏi lại", k.get("so_lan_hoi_mot_nhip"), 1)
	la("đang hỏi lại A thì chuyển B: lời trả của A không vẽ", k.get("ve_khi_dang_hoi"), [])
	la("lời trả muộn của A không đè B", k.get("tra_muon_khong_de"), "B")
	la("rời thẻ: lưu nháp trước khi vẽ thẻ mới", (k.get("thu_tu_khi_roi_the"), k.get("con_nhap_cho")), (["d.luu_nhap", "thong_tin"], 0))
	# Vòng 3: lượt vẽ cột khách chờ lưu nháp xong thì kiểm lại lượt, không vẽ đè lượt mới.
	la("chờ lưu nháp của A rồi chọn B: cột khách chỉ vẽ B", k.get("cot_khach_khi_doi_ht"), [["thong_tin", "B"]])
	la("chờ lưu nháp rồi bấm thẻ khác: chỉ vẽ thẻ bấm sau", k.get("cot_khach_khi_doi_the"), [["thong_tin", "A"]])
	la("chờ lưu nháp rồi rời màn Khách: không vẽ", k.get("man_da_roi"), [])
	# Vòng 4: mở lại Tạo đơn chờ lượt lưu đang chạy; xem tin cũ hơn theo lượt mở, không theo dữ liệu.
	la("mở lại Tạo đơn: đọc nháp SAU khi lượt lưu xong", k.get("mo_lai_sau_luu"), ["d.luu_nhap", "xong:d.luu_nhap", "tao_don"])
	la("xem tin cũ khi bộ hẹn vừa thay dữ liệu: vẫn ghép, nút mở lại", k.get("tai_cu"), {"tin": ["C-t0", "C-t1"], "nut_khoa": False})
	la("bộ hẹn sau đó không làm mất tin cũ, không vẽ lại", k.get("hen_giu_cu"), {"tin": ["C-t0", "C-t1"], "ve": 0})
	la("lưu nối tiếp: lần sau dùng mã nháp lần trước", k.get("luu_noi_tiep"), {"ket_qua": [True, True], "ma_gui": ["", "DHT-1"]})


@ca("v735 (anh Việt 07/12): thẻ Thông tin, ô Nhịp mua hiện chip đỏ Quá N ngày khi khách chưa quay lại lâu hơn nhịp, chip xanh Đúng nhịp khi chưa tới; chưa có nhịp hay chưa mua thì không hiện (chạy thật htkThongTin)")
def _nhip_mua_chua_quay_lai():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_nhip_735.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi khi vẽ", k.get("loi"), None)
	la("45 ngày chưa quay lại, nhịp 30: đỏ Quá 15 ngày", k.get("qua_nhip"), ["do", "Quá 15 ngày"])
	la("20 ngày, nhịp 30: xanh Đúng nhịp", k.get("dung_nhip"), ["xa", "Đúng nhịp"])
	la("đúng bằng nhịp vẫn là Đúng nhịp", k.get("bang_nhip"), ["xa", "Đúng nhịp"])
	la("mua một lần, chưa có nhịp: không chip", k.get("chua_co_nhip"), None)
	la("chưa mua: không chip", k.get("chua_mua"), None)
	la("phép thuần", k.get("thuan"), [{"mau": "do", "chu": "Quá 1 ngày"}, {"mau": "xa", "chu": "Đúng nhịp"}, None, None])


@ca("v739 (anh Việt 08/12, nối tin Instagram): nút Đăng ký nhận tin Trang gọi POST /{trang}/subscribed_apps bằng token Trang; chỉ vai được sửa cài đặt bấm được; lỗi Meta ra câu nói việc cần làm, không lộ token")
def _dang_ky_trang():
	from vagabond import mxh

	ok, chu = t.ket_qua_dang_ky_trang({"success": True})
	la("thuần: Meta xác nhận", (ok, chu), (True, ""))
	la("thuần: success false không tính là đạt", t.ket_qua_dang_ky_trang({"success": False})[0], False)
	la("thuần: mất mạng", t.ket_qua_dang_ky_trang(None)[1].startswith("Chưa gọi được Meta"), True)
	la("thuần: token hỏng", "hết hạn" in t.ket_qua_dang_ky_trang({"error": {"code": 190}})[1], True)
	for ma in (200, 10, "3"):
		chu = t.ket_qua_dang_ky_trang({"error": {"code": ma, "message": "x"}})[1]
		la("thuần: thiếu quyền mã %s nói đủ quyền cần tích" % ma, ("thiếu quyền nhắn tin" in chu, "instagram_manage_messages" in chu), (True, True))
	la("thuần: lỗi khác giữ câu Meta", t.ket_qua_dang_ky_trang({"error": {"code": 1, "message": "Lỗi lạ"}})[1], "Meta chưa nhận đăng ký: Lỗi lạ")

	TOK = "TOKEN-TRANG-GIA"
	goi = []

	def dung_req(tra=None, nem_loi=False):
		def post(url, params=None, timeout=None, **k):
			goi.append((url, dict(params or {}), timeout))
			if nem_loi:
				raise IOError("mat mang")
			return types.SimpleNamespace(content=b"x", json=lambda: tra)
		return types.SimpleNamespace(post=post)

	trang = {"id": "PAGE1", "ten": "Trang Giả", "token": TOK, "ig": {"id": "IG1", "username": "tiem_gia"}}

	def chay(vai, tra=None, nem_loi=False, loi_trang=None):
		del goi[:]

		def trang_hieu(c, hieu):
			if loi_trang:
				raise mxh.LoiDang(loi_trang)
			return dict(trang)
		with Moi(Kho(), vai=vai) as hk, um.patch.dict(sys.modules, {"requests": dung_req(tra, nem_loi)}), \
				um.patch.object(mxh, "_cfg", lambda: {}), um.patch.object(mxh, "_trang_hieu", trang_hieu):
			return hk.dang_ky_trang()

	def loi_cua(f):
		try:
			f()
		except Exception as e:
			return type(e).__name__, str(e)
		return None, ""

	la("Sales thường không bấm được", loi_cua(lambda: chay(("Sales User",), {"success": True}))[1].startswith("Chỉ giám đốc, quản lý Sales"), True)
	la("Sales thường: không gọi Meta", goi, [])
	r = chay(("Sales Manager",), {"success": True})
	la("đạt: trả tên Trang và Instagram", r, {"ok": 1, "trang": "Trang Giả", "ig": "tiem_gia"})
	la("đạt: gọi đúng Trang, đúng trường, có giờ chờ", (goi[0][0], goi[0][1].get("subscribed_fields"), goi[0][2]),
		(mxh.GRAPH + "/PAGE1/subscribed_apps", t.TRUONG_TRANG, 20))
	la("đạt: token Trang chỉ đi trong lời gọi Meta, không trả ra màn", TOK in json.dumps(r), False)
	k, chu = loi_cua(lambda: chay(("System Manager",), {"error": {"code": 200, "message": "x"}}))
	la("thiếu quyền: báo lỗi, câu nói việc cần làm, không lộ token", (k, "thiếu quyền nhắn tin" in chu, TOK in chu), ("ValidationError", True, False))
	k, chu = loi_cua(lambda: chay(("Sales User", "Giám đốc"), nem_loi=True))
	la("mất mạng: câu bấm lại", (k, chu.startswith("Chưa gọi được Meta")), ("ValidationError", True))
	k, chu = loi_cua(lambda: chay(("Sales Manager",), loi_trang="Chưa có token Facebook, Instagram ở Cài đặt lõi và API. Đăng tay bài này."))
	la("chưa có token: không gọi Meta, nói chỗ khai", (k, goi, "Cài đặt lõi và API" in chu), ("ValidationError", [], True))


@ca("v739: màn Cài đặt trợ lý, mục Kết nối Meta có nút Đăng ký nhận tin Trang cho người được sửa; bấm thì khoá nút, báo tên Trang và Instagram, lỗi thì báo câu lỗi và mở lại nút (chạy thật htkVeCaiDat)")
def _nut_dang_ky_trang():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_dk_trang_739.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi khi vẽ", k.get("loi"), None)
	la("có nút và dòng giải thích", (k.get("co_nut"), k.get("co_giai_thich")), (True, True))
	la("người chỉ xem không thấy nút", k.get("xem_khong_nut"), True)
	la("đang bấm: khoá nút, đổi chữ", k.get("dang_bam"), [True, "Đang đăng ký..."])
	la("gọi đúng hàm", [g for g in k.get("goi") or [] if "cach_noi" not in g], ["vagabond.hop_thu_khach.dang_ky_trang"])
	la("báo đạt có tên Trang và Instagram", k.get("bao_dat"), ["Đã đăng ký nhận tin Trang Trang Giả, Instagram @tiem_gia."])
	la("Trang chưa nối Instagram thì nói rõ", k.get("chua_noi_ig"), ["Đã đăng ký nhận tin Trang Trang Giả, Trang chưa nối Instagram."])
	la("lỗi: báo câu lỗi của hệ thống", k.get("bao_loi"), ["Token Facebook thiếu quyền nhắn tin."])
	la("nút Sonneto gọi cùng hàm, kèm thương hiệu; nút The Vagabond không kèm", (k.get("sonneto") or {}).get("tham_so"), [{}, {"hieu": "sonneto"}])
	dung("nút Sonneto báo tên Trang, đổi nhãn Đã đăng ký, trả chữ nút", "Trang Sonneto Giả" in k["sonneto"]["bao"] and "Đã đăng ký" in k["sonneto"]["tt"]
		and k["sonneto"]["chu"] == "Đăng ký nhận tin Trang Sonneto")
	la("dòng khách Sonneto có nhãn, The Vagabond không", k.get("nhan"), [True, True, False, False])
	la("xong hay lỗi đều mở lại nút", (k.get("sau_bam"), k.get("sau_loi")), ([False, "Đăng ký nhận tin Trang"], [False, "Đăng ký nhận tin Trang"]))


class _CdKhoa(dict):
	"""Trang Cài đặt Chat tư vấn khách giả có ô khoá như Frappe: khoá lưu riêng, đọc qua
	get_password; save() với khoá rỗng là gỡ, khoá khác rỗng là ghi đè."""

	KHOA = ("meta_verify_token", "meta_app_secret")

	def __init__(self, d=None, mat=None):
		super().__init__(d or {})
		self.mat = dict(mat or {})
		self.luu = 0
		self.flags = types.SimpleNamespace()
		for k in self.KHOA:
			self[k] = "*****" if self.mat.get(k) else ""

	def set(self, k, v):
		self[k] = v

	def get_password(self, k, raise_exception=False):
		return self.mat.get(k) or ""

	def save(self, **k):
		self.luu += 1
		for o in self.KHOA:
			v = self.get(o)
			if not v:
				self.mat.pop(o, None)
			elif v != "*****":
				self.mat[o] = v
				self[o] = "*****"


@ca("v743 (anh Việt 08/12, không mở được Desk): mục Kết nối kênh trên màn Trợ lý trả lời khách bật tắt kênh, khai Verify token và App Secret Meta; chỉ quản trị hệ thống sửa; khoá để trống là giữ, không bao giờ trả chữ khoá ra màn")
def _ket_noi_kenh():
	from vagabond import lib

	ra, loi = t.kiem_ket_noi({"bat": 1, "fb_nhan": "1", "ig_gui": False, "meta_verify_token": "  ma-moi  ", "meta_app_secret": ""})
	la("thuần: công tắc ép 0/1, khoá cắt cách, khoá rỗng bỏ qua", (ra, loi), ({"bat": 1, "fb_nhan": 1, "ig_gui": 0, "meta_verify_token": "ma-moi"}, []))
	la("thuần: công tắc lạ báo lỗi", len(t.kiem_ket_noi({"bat": "co"})[1]), 1)
	la("thuần: ô lạ báo lỗi, không lặng lẽ ghi", t.kiem_ket_noi({"tro_ly_bat": 1}), ({}, ["Ô tro_ly_bat không sửa ở đây được."]))
	la("thuần: khoá có dấu cách bị chặn", len(t.kiem_ket_noi({"meta_verify_token": "ab cd"})[1]), 1)
	la("thuần: gỡ khoá", t.kiem_ket_noi({"xoa_khoa": ["meta_app_secret"]}), ({"meta_app_secret": ""}, []))
	la("thuần: vừa gõ vừa gỡ thì báo", len(t.kiem_ket_noi({"meta_app_secret": "x", "xoa_khoa": ["meta_app_secret"]})[1]), 1)
	la("thuần: không gỡ được ô không phải khoá", len(t.kiem_ket_noi({"xoa_khoa": ["bat"]})[1]), 1)

	BI_MAT = "BI-MAT-GIA-123"
	cfg_gia = _CdKhoa()
	cfg_gia.mat = {"wa_app_secret": "WA-GIA"}

	def chay(vai, ham, cd):
		kho = Kho()
		kho.cd = cd
		with Moi(kho, vai=vai) as hk, um.patch.object(lib, "cfg", lambda: cfg_gia):
			return ham(hk)

	def loi_cua(f):
		try:
			return None, f()
		except Exception as e:
			return str(e), None

	cd = _CdKhoa({"bat": 0, "fb_nhan": 0, "fb_gui": 0}, mat={"meta_app_secret": BI_MAT})
	r = chay(("Sales Manager",), lambda hk: hk.cai_dat(), cd)
	kn = r["ket_noi"]
	la("Sales Manager: thấy tình trạng, không sửa được", kn["sua"], 0)
	la("cờ khoá: App Secret đã khai, Verify token chưa, WhatsApp có", (kn["khoa"]["meta_app_secret"], kn["khoa"]["meta_verify_token"], kn["khoa"]["wa_app_secret"]), (1, 0, 1))
	la("không trả chữ khoá ra màn", BI_MAT in json.dumps(r) or "WA-GIA" in json.dumps(r), False)
	la("đủ chín kênh kèm tên ô", [(k["ma"], k["o_nhan"], k["o_gui"]) for k in kn["kenh"]],
		[("facebook", "fb_nhan", "fb_gui"), ("instagram", "ig_nhan", "ig_gui"), ("facebook_so", "fbso_nhan", "fbso_gui"), ("instagram_so", "igso_nhan", "igso_gui"), ("tiktok", "tt_nhan", "tt_gui"), ("zalo", "zl_nhan", "zl_gui"), ("zalo_cn", "zcn_nhan", "zcn_gui"), ("whatsapp", "wa_nhan", "wa_gui"), ("form_qc", "fqc_nhan", "")])
	goi = json.dumps({"bat": 1, "ig_nhan": 1, "meta_verify_token": "token-moi"})
	e, _ = loi_cua(lambda: chay(("Sales Manager",), lambda hk: hk.luu_ket_noi(goi), cd))
	la("Sales Manager không lưu được, không ghi gì", (e or "").startswith("Chỉ quản trị hệ thống"), True)
	la("Sales Manager: trang không bị lưu", cd.luu, 0)
	r = chay(("System Manager",), lambda hk: hk.luu_ket_noi(goi), cd)
	la("quản trị: ghi công tắc và Verify token", (cd["bat"], cd["ig_nhan"], cd.mat.get("meta_verify_token")), (1, 1, "token-moi"))
	la("quản trị: App Secret để trống vẫn giữ khoá cũ", cd.mat.get("meta_app_secret"), BI_MAT)
	la("trả lại mục kết nối mới, có cờ khoá, không có chữ khoá", (r["bat"], r["khoa"]["meta_verify_token"], "token-moi" in json.dumps(r), BI_MAT in json.dumps(r)), (1, 1, False, False))
	la("trả lại: kênh Instagram nhận bật", [k["nhan"] for k in r["kenh"] if k["ma"] == "instagram"], [1])
	e, _ = loi_cua(lambda: chay(("System Manager",), lambda hk: hk.luu_ket_noi(json.dumps({"bat": 1, "che_do": "x"})), cd))
	la("gói có ô lạ: báo lỗi, không lưu nửa chừng", (bool(e), cd.luu), (True, 1))
	chay(("System Manager",), lambda hk: hk.luu_ket_noi(json.dumps({"bat": 0})), cd)
	la("tắt Chat: công tắc khác và khoá giữ nguyên", (cd["bat"], cd["ig_nhan"], cd.mat.get("meta_verify_token"), cd.mat.get("meta_app_secret")), (0, 1, "token-moi", BI_MAT))


@ca("v743: mục Kết nối kênh trên màn chạy thật htkVeCaiDat: bấm công tắc đổi đúng ô, chữ khoá đang gõ không mất khi vẽ lại, Lưu kết nối gửi đúng gói, khoá trống không gửi, người không phải quản trị chỉ xem; lời trả muộn sau khi rời màn không vẽ; đang lưu thì khoá thao tác mục này; bấm Lưu cài đặt hay nút khác của màn không làm mất thay đổi chưa lưu của mục Kết nối kênh")
def _ket_noi_kenh_man():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_ket_noi_743.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi khi vẽ", k.get("loi"), None)
	la("quản trị: có công tắc bật được, ô khoá, nút Lưu kết nối", k.get("quan_tri"), {"cong_tac_mo": 9, "o_khoa": 2, "nut_luu": True})
	la("không phải quản trị: công tắc khoá, không ô khoá, không nút lưu", k.get("chi_xem"), {"cong_tac_mo": 0, "o_khoa": 0, "nut_luu": False, "bao": True})
	la("bấm Nhận Instagram: đổi đúng ô, chữ khoá đang gõ còn", k.get("bam_ig"), {"ig_nhan": 1, "ig_gui": 0, "go_con": "khoa-dang-go"})
	la("Lưu kết nối: gói gửi đi chỉ có ô vừa đổi (v1082)", k.get("goi"), {"ig_nhan": 1, "meta_verify_token": "khoa-dang-go"})
	la("v979 TikTok: không có lựa chọn nguồn, có ô mã trang và khoá; Lưu gửi đúng ô, không gửi ô nguồn trống", k.get("tiktok"),
		{"nguon": ["fb_nguon", "ig_nguon"], "nguon_goi": [], "trang": "ttm_giaGIA01", "ma": "ma-gia", "nhan": 1, "la": False})
	la("sau lưu: vẽ theo máy chủ, ô khoá trống, báo đã lưu", k.get("sau_luu"), {"chip": "Đã khai", "o_trong": True, "toast": "Đã lưu kết nối kênh.", "so_tay": "Câu hẹn đang gõ"})
	la("lời trả muộn sau khi rời màn: không vẽ, không báo", k.get("tra_muon"), {"ve": False, "toast": 0})
	la("Codex #680 vòng 3: rời màn lúc đang lưu rồi mở lại, màn mới không bị khoá trước và sau lời trả", k.get("mo_lai_khi_dang_luu"),
		{"mo_truoc": 9, "mo_sau": 9, "nut": "Lưu kết nối"})
	la("lưu lỗi: báo lỗi, mở lại nút", k.get("luu_loi"), {"toast": "Chỉ quản trị hệ thống bật kênh và khai khoá được.", "nut": [False, "Lưu kết nối"], "cong_tac_mo": 9})
	# v1025 (anh Việt 24/12): bấm Lưu cài đặt thì lưu luôn mục Kết nối kênh đang đổi (anh bật Trả lời
	# Instagram, bấm Lưu cài đặt, công tắc không được lưu).
	la("bấm công tắc Kết nối kênh rồi bấm Lưu cài đặt: lưu cài đặt rồi lưu kết nối, gói có ig_gui bật, màn vẽ theo máy chủ",
		k.get("luu_cd_con_doi"), {"ig_gui": "true", "toast": "Đã lưu kết nối kênh.", "goi_kn": 1, "ig_gui_goi": 1,
			"thu_tu": ["luu_cai_dat", "luu_ket_noi"]})
	la("gõ khoá rồi bấm Lưu cài đặt: khoá được gửi đi lưu, ô khoá trống sau lưu",
		k.get("luu_cd_dang_go"), {"o_trong": "", "toast": "Đã lưu kết nối kênh.", "khoa_goi": "bi-mat-dang-go"})
	la("Lưu kết nối lỗi sau Lưu cài đặt: báo lỗi, công tắc giữ trên màn để bấm lại",
		k.get("luu_cd_kn_loi"), {"ig_gui": "true", "toast": "Chỉ quản trị hệ thống bật kênh và khai khoá được."})
	la("Lưu cài đặt khi mục Kết nối kênh không đổi: báo như cũ", k.get("luu_cd_khong_doi"), {"toast": "Đã lưu cài đặt trợ lý."})
	la("Codex #680 vòng 2: đang chờ lưu thì công tắc, ô khoá, nút lưu khoá lại kể cả khi màn vẽ lại; bấm công tắc không đổi; lời trả vẽ trạng thái máy chủ, mở lại công tắc",
		k.get("dang_luu"), {"cong_tac_mo": 0, "o_khoa_khoa": True, "nut": [True, "Đang lưu..."], "sau_ve_lai_mo": 0, "ig_sau_bam": 0, "goi_luu": 1,
			"sau": {"cong_tac_mo": 9, "ig_nhan": "true", "tro_ly_bat": "true", "so_tay": "Gõ trong lúc chờ", "toast": "Đã lưu kết nối kênh."}})
	la("Codex #680: gõ khoá rồi bấm Bật trợ lý, chọn chế độ, nhóm tin, tự gửi: chữ khoá đang gõ còn", k.get("giu_khi_ve_lai"),
		{"trolybat": "bi-mat-trolybat", "chedo": "bi-mat-chedo", "quan_trong": "bi-mat-quan_trong", "tu_dong": "bi-mat-tu_dong"})
