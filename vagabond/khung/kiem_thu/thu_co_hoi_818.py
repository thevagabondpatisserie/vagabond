"""Ca kiểm v818 (#760 phần nền + M01 + M02): cơ hội bán hàng máy tự tìm và màn Hôm nay.

Anh Việt chọn 14/12/2026: một PR gồm phần nền (Tắt hay Mô phỏng từng quy tắc, dừng khẩn, nhật ký,
trần liên hệ, chống trùng), M01 chỉ dùng dữ liệu sẵn có, màn Hôm nay; chỉ mô phỏng, không gửi gì.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import json
import re
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()
from vagabond import co_hoi as C  # noqa: E402
from vagabond import co_hoi_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
BG = datetime.datetime(2026, 12, 14, 15, 0)
BAT = "2026-12-13 09:00:00"


def _ht(**k):
	d = {"name": "HT-MAU1", "kenh": "zalo", "ten_hien": "Khách Mẫu A", "khach": "KH-MAU", "sdt": "0900000818",
		"sales": "sales@vi-du.test", "giai_doan": "Thanh toán", "loai_chat": "", "luu_tru": 0,
		"tin_cuoi_luc": BG - datetime.timedelta(hours=6), "tin_cuoi_chieu": "Ra"}
	d.update(k)
	return d


@ca("v818 M01 chat: chỉ khách im sau khi tiệm nhắn ở Lên đơn, Thanh toán hay Chốt đơn; không suy từ chuyện khác")
def _chat():
	moc = T.moc_xet(BG, BAT)
	dk, luc = T.chat_chua_chot(_ht(), BG, 4, moc)
	dung("Thanh toán, tiệm nhắn sau cùng, im 6 giờ", dk and luc == BG - datetime.timedelta(hours=6))
	la("khách nhắn sau cùng (kể cả gửi ảnh chuyển khoản) là lượt Sales, không tính", T.chat_chua_chot(_ht(tin_cuoi_chieu="Vào"), BG, 4, moc)[0], False)
	la("im mới 2 giờ chưa tính", T.chat_chua_chot(_ht(tin_cuoi_luc=BG - datetime.timedelta(hours=2)), BG, 4, moc)[0], False)
	la("giờ im 0 là giá trị đã chọn: im 1 phút đã tính", T.chat_chua_chot(_ht(tin_cuoi_luc=BG - datetime.timedelta(minutes=1)), BG, 0, moc)[0], True)
	la("Tư vấn thường không tính", T.chat_chua_chot(_ht(giai_doan="Tư vấn"), BG, 4, moc)[0], False)
	la("Tư vấn mà trợ lý xếp Chốt đơn thì tính", T.chat_chua_chot(_ht(giai_doan="Tư vấn", loai_chat="Chốt đơn"), BG, 4, moc)[0], True)
	la("Đã nhận không tính", T.chat_chua_chot(_ht(giai_doan="Đã nhận", loai_chat="Chốt đơn"), BG, 4, moc)[0], False)
	la("khiếu nại không tính", T.chat_chua_chot(_ht(loai_chat="Khiếu nại"), BG, 4, moc)[0], False)
	la("lưu trữ không tính", T.chat_chua_chot(_ht(luu_tru=1), BG, 4, moc)[0], False)
	la("chưa bật quy tắc (không mốc) thì không tính", T.chat_chua_chot(_ht(), BG, 4, None)[0], False)


@ca("v818 dữ liệu cũ không kích hoạt: chỉ xét từ lúc bật quy tắc và trong 72 giờ; bật lại thì dời mốc")
def _moc():
	la("chưa bật thì không có mốc", T.moc_xet(BG, None), None)
	la("bật hôm qua: mốc là lúc bật", T.moc_xet(BG, BAT), datetime.datetime(2026, 12, 13, 9, 0))
	la("bật lâu rồi: mốc là 72 giờ trước", T.moc_xet(BG, "2026-11-01 08:00:00"), BG - datetime.timedelta(hours=72))
	moc = T.moc_xet(BG, BAT)
	la("chat im từ trước lúc bật không tạo cơ hội", T.chat_chua_chot(_ht(tin_cuoi_luc=datetime.datetime(2026, 12, 13, 8, 59)), BG, 4, moc)[0], False)
	m = T.doi_che_do({}, "m01_chat", "Tắt", "Mô phỏng", BG)
	la("Tắt sang Mô phỏng ghi mốc", m, {"m01_chat": "2026-12-14 15:00:00"})
	la("Mô phỏng giữ Mô phỏng không dời mốc", T.doi_che_do(m, "m01_chat", "Mô phỏng", "Mô phỏng", BG + datetime.timedelta(days=1)), m)
	m2 = T.doi_che_do(m, "m01_chat", "Tắt", "Mô phỏng", BG + datetime.timedelta(days=3))
	la("tắt rồi bật lại: mốc dời tới lúc bật lại", m2["m01_chat"], "2026-12-17 15:00:00")
	la("ô chưa có (None) coi như Tắt", T.doi_che_do({}, "m01_web", None, "Mô phỏng", BG), {"m01_web": "2026-12-14 15:00:00"})


@ca("v818 chế độ: chỉ Tắt và Mô phỏng; Tự chạy chưa mở, giá trị lạ về Tắt")
def _che_do():
	la("chế độ hợp lệ", T.CHE_DO, ("Tắt", "Mô phỏng"))
	la("Tự chạy bị coi là Tắt", T.che_do("Tự chạy"), "Tắt")
	la("trống là Tắt", T.che_do(None), "Tắt")
	j = json.load(open(GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_co_hoi" / "vagabond_co_hoi.json", encoding="utf-8"))
	o = [f for f in C.TRUONG_MOI["Vagabond Settings"] if f["fieldname"] in T.O_CHE_DO.values()]
	la("ba ô chế độ trên Cài đặt", len(o), 3)
	dung("ô Cài đặt chỉ có Tắt, Mô phỏng, mặc định Tắt, chỉ đọc trên Desk", all(f["options"] == "Tắt\nMô phỏng" and f["default"] == "Tắt" and f["read_only"] for f in o))
	dung("ô dừng khẩn và số chỉ đọc trên Desk (đổi ở màn Hôm nay)", all(f.get("read_only") for f in C.TRUONG_MOI["Vagabond Settings"] if f["fieldtype"] not in ("Section Break", "Column Break")))
	dung("khoá chống trùng unique trên doctype", any(f["fieldname"] == "khoa" and f.get("unique") for f in j["fields"]))
	dung("doctype không cho ai ghi tay", all(not p.get("write") and not p.get("create") and not p.get("delete") for p in j["permissions"]))


@ca("v818 form khách và đơn web: điều kiện, lý do chỉ từ mã ghi rõ, giá trị không bịa 0")
def _form_web():
	moc = T.moc_xet(BG, BAT)
	f = {"name": "FKH-MAU", "trang_thai": "Chờ khách điền", "mo_luc": "2026-12-14 09:00:00", "het_han": "2026-12-14 12:00:00"}
	la("form mở rồi hết hạn", T.form_bo_do(f, BG, moc), (True, datetime.datetime(2026, 12, 14, 12, 0)))
	la("form chưa mở không tính", T.form_bo_do(dict(f, mo_luc=None), BG, moc)[0], False)
	la("form chưa hết hạn không tính", T.form_bo_do(dict(f, het_han="2026-12-14 18:00:00"), BG, moc)[0], False)
	la("form đã gửi không tính", T.form_bo_do(dict(f, trang_thai="Đã gửi"), BG, moc)[0], False)
	w = {"name": "DW-MAU", "trang_thai": "Da huy", "ly_do": "pancake_tu_choi", "modified": "2026-12-14 10:00:00", "tien_banh": 450000}
	la("đơn web Pancake từ chối", T.web_bi_tu_choi(w, moc)[0], True)
	la("đơn web Sales huỷ tay (không mã) không tính", T.web_bi_tu_choi(dict(w, ly_do=""), moc)[0], False)
	la("đơn web còn hiệu lực không tính", T.web_bi_tu_choi(dict(w, trang_thai="Da nhan"), moc)[0], False)
	la("mã lỗi hệ thống", T.ly_do_web("pancake_loi_may_chu"), "loi")
	la("hết hàng", T.ly_do_web("het_hang"), "het_banh")
	la("ngoài vùng giao", T.ly_do_web("ngoai_vung_giao"), "phi")
	la("mã lạ là Chưa rõ", T.ly_do_web("doi_soat_tu_dong"), "chua_ro")
	c = T.tao_co_hoi("m01_web", w, datetime.datetime(2026, 12, 14, 10, 0), BG)
	la("giá trị ước tính từ tiền bánh", (c["gia_tri_uoc_tinh"], c["nguon_gia_tri"]), (450000.0, "Tiền bánh của đơn web"))
	la("đơn web Cao", c["muc_tin_cay"], "Cao")
	c0 = T.tao_co_hoi("m01_web", dict(w, tien_banh=0), datetime.datetime(2026, 12, 14, 10, 0), BG)
	la("tiền bánh 0 là số đã ghi, giữ 0", c0["gia_tri_uoc_tinh"], 0.0)
	ch = T.tao_co_hoi("m01_chat", _ht(), BG - datetime.timedelta(hours=6), BG)
	la("chat không có số tiền: để trống, không ghi 0", (ch["gia_tri_uoc_tinh"], ch["nguon_gia_tri"]), (None, ""))
	la("chat: lý do Chưa rõ (không suy từ im lặng)", ch["ly_do"], "chua_ro")
	la("chat Thanh toán tin cậy Cao, Lên đơn Vừa", (ch["muc_tin_cay"], T.muc_tin_cay("m01_chat", _ht(giai_doan="Lên đơn"))), ("Cao", "Vừa"))
	la("hội thoại gắn đúng bản ghi", ch["hoi_thoai"], "HT-MAU1")
	la("số điện thoại chuẩn hoá", T.chuan_sdt("+84 900 000 818"), "0900000818")
	la("số thiếu chữ số bỏ", T.chuan_sdt("0900"), "")


@ca("v818 chống trùng: cùng sự kiện cùng khoá; quét hai lần chỉ tạo một việc; lượt khác vừa tạo thì bỏ")
def _trung():
	k1 = T.khoa("m01_chat", "HT-MAU1", BG - datetime.timedelta(hours=6))
	la("khoá ổn định", k1, T.khoa("m01_chat", "HT-MAU1", (BG - datetime.timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")))
	dung("sự kiện khác thì khoá khác", k1 != T.khoa("m01_chat", "HT-MAU1", BG))
	co = set()
	them = []

	class Doc(dict):
		def __init__(self, d):
			super().__init__(d)
			self.flags = frappe._dict()

		def insert(self, **k):
			if self["khoa"] in co:
				raise frappe.DuplicateEntryError("trùng")
			co.add(self["khoa"])
			them.append(self)

	def ton_tai(dt, loc):
		if "khoa" in loc:
			return loc["khoa"] in co
		return any(d["doi_tuong"] == loc["doi_tuong"] and d["trang_thai"] == loc["trang_thai"] for d in them)

	cd = {"co_hoi_chat": "Mô phỏng", "co_hoi_tran": None}
	with um.patch.object(frappe, "DuplicateEntryError", type("DuplicateEntryError", (Exception,), {}), create=True), \
			um.patch.object(frappe, "get_doc", lambda d: Doc(d)), um.patch.object(frappe.db, "exists", ton_tai), \
			um.patch.object(C, "_da_mua", lambda ch, s: False), um.patch.object(C, "_cho_tien", lambda ch, s: False), \
			um.patch.object(C, "_xem_truoc", lambda ch, cd, bg: "Mô phỏng, chưa gửi: Nhắc trong chat"):
		la("lượt 1 tạo", C._tao("m01_chat", _ht(), BG - datetime.timedelta(hours=6), BG, cd), True)
		la("lượt 2 cùng sự kiện không tạo", C._tao("m01_chat", _ht(), BG - datetime.timedelta(hours=6), BG, cd), False)
		la("nguồn đang có việc mở: sự kiện mới cũng không tạo thêm", C._tao("m01_chat", _ht(), BG - datetime.timedelta(hours=5), BG, cd), False)
		la("một việc", len(them), 1)
		dung("nhật ký ghi máy tạo ở chế độ mô phỏng", "mô phỏng" in them[0]["nhat_ky"] and them[0]["che_do"] == "Mô phỏng")
		dung("hành động ghi rõ chưa gửi", them[0]["hanh_dong"].startswith("Mô phỏng, chưa gửi"))
		# việc đã đóng mà lượt sau còn thấy đúng sự kiện cũ: khoá có rồi thì không dựng bản mới
		them[0]["trang_thai"] = "Đã tự đóng"
		dung_ban = []
		with um.patch.object(frappe, "get_doc", lambda d: dung_ban.append(d) or Doc(d)):
			la("sự kiện cũ của việc đã đóng không mở lại", C._tao("m01_chat", _ht(), BG - datetime.timedelta(hours=6), BG, cd), False)
		la("không dựng bản ghi nào", dung_ban, [])
		them[0]["trang_thai"] = "Mở"
		# hai worker: lượt kia đã insert cùng khoá giữa lúc exists và insert
		with um.patch.object(frappe.db, "exists", lambda *a, **k: False):
			la("trùng khoá ở insert thì bỏ, không lỗi", C._tao("m01_chat", _ht(), BG - datetime.timedelta(hours=6), BG, cd), False)
	with um.patch.object(frappe, "get_doc", lambda d: (_ for _ in ()).throw(AssertionError("không được tạo"))), \
			um.patch.object(frappe.db, "exists", lambda *a, **k: False), um.patch.object(C, "_da_mua", lambda ch, s: True), \
			um.patch.object(C, "_cho_tien", lambda ch, s: False):
		la("khách đã mua sau sự kiện: không mở việc", C._tao("m01_chat", _ht(name="HT-MAU2"), BG - datetime.timedelta(hours=6), BG, cd), False)
	with um.patch.object(frappe, "get_doc", lambda d: (_ for _ in ()).throw(AssertionError("không được tạo"))), \
			um.patch.object(frappe.db, "exists", lambda *a, **k: False), um.patch.object(C, "_da_mua", lambda ch, s: False), \
			um.patch.object(C, "_cho_tien", lambda ch, s: True):
		la("đơn đang chờ xác minh tiền: không mở việc", C._tao("m01_chat", _ht(name="HT-MAU3"), BG - datetime.timedelta(hours=6), BG, cd), False)


@ca("v818 lượt quét: dừng khẩn không làm gì; quy tắc Tắt không đọc nguồn; lỗi một bản không dừng cả lượt")
def _quet():
	doc = []
	ghi = {}

	def ung_vien(qt, moc, bg, cd, gh):
		doc.append(qt)
		return [({"name": "HT-A"}, BG), ({"name": "HT-B"}, BG)]

	def tao(qt, x, luc, bg, cd):
		if x["name"] == "HT-A":
			raise RuntimeError("hỏng một bản")
		return True

	goc = dict(co_hoi_dung_khan=None, co_hoi_chat=None, co_hoi_form=None, co_hoi_web=None, co_hoi_moc=json.dumps({"m01_chat": BAT}))
	with um.patch.object(C, "_bay_gio", lambda: BG), um.patch.object(C, "_ung_vien", ung_vien), um.patch.object(C, "_tao", tao), \
			um.patch.object(C, "_bo_sung", lambda qt, x: x), um.patch.object(C, "_dong_het", lambda bg, cd, gh: 0), \
			um.patch.object(C, "_ghi_cai_dat", lambda o, v: ghi.__setitem__(o, v)):
		with um.patch.object(C, "_cai_dat", lambda: dict(goc, co_hoi_dung_khan="1", co_hoi_chat="Mô phỏng")):
			kq = C._quet({})
		la("dừng khẩn: không đọc nguồn", doc, [])
		dung("dừng khẩn vẫn ghi lượt quét (giám sát từ ngoài thấy máy còn chạy)", json.loads(ghi["co_hoi_lan_quet"])["dung_khan"] == 1 and kq["moi"] == 0)
		with um.patch.object(C, "_cai_dat", lambda: dict(goc)):
			C._quet({})
		la("mọi quy tắc Tắt: không đọc nguồn", doc, [])
		with um.patch.object(C, "_cai_dat", lambda: dict(goc, co_hoi_chat="Mô phỏng", co_hoi_web="Mô phỏng")):
			kq = C._quet({})
		la("web bật mà chưa có mốc bật: không đọc (dữ liệu cũ không kích hoạt)", doc, ["m01_chat"])
		la("một bản hỏng vẫn tạo bản kia", (kq["moi"], kq["loi"]), (1, 1))
		ghi.clear()
		with um.patch.object(C, "_cai_dat", lambda: dict(goc, co_hoi_chat="Mô phỏng")):
			C._quet({"hoi_thoai": ["HT-A"]})
		la("ca bench (gh) không ghi đè lượt quét thật", ghi, {})
	loc_doc = []
	with um.patch.object(C, "_doc_het", lambda dt, loc, cot, **k: loc_doc.append(loc) or []):
		C._dong_het(BG, {}, {"hoi_thoai": ["HT-A"], "form": []})
		C._dong_het(BG, {}, {})
	dung("ca bench không đưa danh sách cơ hội: chỉ đóng cơ hội của bản ghi nguồn của ca", ["doi_tuong", "in", ["HT-A"]] in loc_doc[0])
	la("lượt lịch thật xét mọi cơ hội đang mở", loc_doc[1], [["trang_thai", "=", "Mở"]])


@ca("v818 tự đóng: khách mua ở kênh nào cũng đóng; chờ xác minh tiền đóng; nguồn hết điều kiện đóng; đã đóng thì thôi")
def _dong():
	ch = {"trang_thai": "Mở", "su_kien_luc": "2026-12-14 09:00:00"}
	la("khách đã mua", T.xet_dong(ch, {"da_mua": True, "cho_tien": True}), ("Đã tự đóng", "Khách đã mua"))
	la("chờ xác minh tiền", T.xet_dong(ch, {"cho_tien": True}), ("Đã tự đóng", "Đơn đang chờ xác minh tiền"))
	la("nguồn đổi", T.xet_dong(ch, {"nguon_doi": "đơn đã nhận"}), ("Đã tự đóng", "Hết điều kiện: đơn đã nhận"))
	la("không có tín hiệu thì giữ", T.xet_dong(ch, {}), None)
	la("đã xử lý thì không đổi lại", T.xet_dong(dict(ch, trang_thai="Đã xử lý"), {"da_mua": True}), None)
	la("hội thoại có tin mới sau sự kiện", T.nguon_chat_doi(ch, {"tin_cuoi_luc": "2026-12-14 10:00:00"}), "hội thoại có tin mới")
	la("cùng tin, ô Datetime có phần triệu giây: không phải tin mới", T.nguon_chat_doi(ch, {"tin_cuoi_luc": datetime.datetime(2026, 12, 14, 9, 0, 0, 734512)}), "")
	la("cùng tin đọc dạng chuỗi có phần triệu giây", T.nguon_chat_doi(ch, {"tin_cuoi_luc": "2026-12-14 09:00:00.734512"}), "")
	la("tin sau một giây là tin mới", T.nguon_chat_doi(ch, {"tin_cuoi_luc": "2026-12-14 09:00:01"}), "hội thoại có tin mới")
	la("hội thoại sang Đã nhận", T.nguon_chat_doi(ch, {"giai_doan": "Đã nhận"}), "đơn đã nhận")
	la("hội thoại mất", T.nguon_chat_doi(ch, None), "không còn hội thoại")
	la("hội thoại không đổi", T.nguon_chat_doi(ch, {"giai_doan": "Thanh toán", "tin_cuoi_luc": "2026-12-14 09:00:00"}), "")
	# _doi_tt đọc SAU khoá: người thứ hai bấm khi máy vừa đóng thì không ghi đè
	cau = []

	def sql(q, *a, **k):
		cau.append(q)
		return [frappe._dict(trang_thai="Đã tự đóng", nhat_ky="[]")]

	with um.patch.object(frappe.db, "sql", sql), um.patch.object(frappe.db, "set_value", lambda *a, **k: (_ for _ in ()).throw(AssertionError("ghi đè"))):
		la("đã đóng thì người sau không ghi", C._doi_tt("CH-1", "Đã xử lý", "Đã chốt đơn", BG, "nv@vi-du.test"), False)
	dung("đọc trạng thái có for update", "for update" in cau[0])


@ca("v818 kiểm trước khi liên hệ: khách, đơn mới, khiếu nại, không nhận tin, từ chối, trần, cửa sổ chat, đồng ý, giờ")
def _gui():
	ch = {"quy_tac": "m01_web", "khach": "KH-MAU", "sdt": "0900000818"}
	dy = {"dy_zalo": "Đồng ý", "dy_goi": "Chưa hỏi", "khong_quang_cao": 0}

	def k(**x):
		a = dict(ch=ch, ho_so=dy, so=0, tran=2, kn=False, moi=False, gio=10, cs=False)
		a.update(x)
		return T.kiem_truoc_gui(a["ch"], a["ho_so"], a["so"], a["tran"], a["kn"], a["moi"], a["gio"], a["cs"])

	la("đủ điều kiện: tin Zalo", k(), {"duoc": True, "ly_do": "", "kenh": "Tin Zalo"})
	la("chưa biết khách", k(ch={"quy_tac": "m01_web"})["ly_do"], "Chưa biết khách là ai")
	la("đơn mới", k(moi=True)["ly_do"], "Khách đã có đơn mới")
	la("khiếu nại", k(kn=True)["ly_do"], "Khách đang khiếu nại")
	la("không nhận tin", k(ho_so=dict(dy, khong_quang_cao=1))["ly_do"], "Khách trong danh sách không nhận tin")
	la("từ chối gọi cũng chặn Zalo", k(ho_so=dict(dy, dy_goi="Từ chối"))["ly_do"], "Khách đã từ chối nhận tin")
	la("chạm trần 2", k(so=2)["duoc"], False)
	la("trần 0 là giá trị đã chọn: không liên hệ ai", k(so=0, tran=T.so_nguyen(0, 2))["duoc"], False)
	la("trần trống là mặc định 2", T.so_nguyen("", 2), 2)
	la("trần None là mặc định", T.so_nguyen(None, 2), 2)
	la("chưa đồng ý", k(ho_so={"dy_zalo": "Chưa hỏi"})["ly_do"], "Khách chưa đồng ý nhận tin")
	la("không có hồ sơ là chưa đồng ý", k(ho_so=None)["ly_do"], "Khách chưa đồng ý nhận tin")
	la("đồng ý gọi: Sales gọi", k(ho_so={"dy_goi": "Đồng ý"})["kenh"], "Sales gọi điện")
	cc = {"quy_tac": "m01_chat", "khach": "KH-MAU"}
	la("chat hết cửa sổ", k(ch=cc, cs=False)["ly_do"], "Hết cửa sổ trả lời của kênh chat")
	la("chat trong cửa sổ", k(ch=cc, cs=True, ho_so=None)["kenh"], "Nhắc trong chat")
	g = k(gio=22)
	dung("ngoài giờ: được nhưng chờ tới giờ", g["duoc"] and "Chờ tới giờ" in g["ly_do"])
	la("đúng 21:00 là ngoài giờ", k(gio=21)["ly_do"], "Chờ tới giờ liên hệ (8:00 tới 21:00)")
	la("mô phỏng ghi chưa gửi", T.hanh_dong(k(), "Mô phỏng"), "Mô phỏng, chưa gửi: Tin Zalo")
	la("bỏ qua ghi lý do", T.hanh_dong(k(kn=True), "Mô phỏng"), "Bỏ qua: Khách đang khiếu nại")


@ca("v818 màn Hôm nay: Cần xử lý trước, mức Cao trước; lọc; đếm đủ mục 0; số đo tự xử lý; báo lượt quét trễ")
def _man():
	r = [
		{"name": "1", "trang_thai": "Đã tự đóng", "nguon": "Chat", "muc_tin_cay": "Cao", "mo_luc": "2026-12-14 10:00:00", "ket_qua": "Khách đã mua", "ten_khach": "Khách Mẫu A"},
		{"name": "2", "trang_thai": "Mở", "nguon": "Chat", "muc_tin_cay": "Vừa", "mo_luc": "2026-12-14 11:00:00", "ten_khach": "Khách Mẫu B"},
		{"name": "3", "trang_thai": "Mở", "nguon": "Đơn web", "muc_tin_cay": "Cao", "mo_luc": "2026-12-14 09:00:00", "gia_tri_uoc_tinh": 300000, "ten_khach": "Khách Mẫu C"},
		{"name": "4", "trang_thai": "Bỏ qua", "nguon": "Form khách", "muc_tin_cay": "Vừa", "mo_luc": "2026-12-01 09:00:00", "ten_khach": "Khách Mẫu D"},
	]
	la("thứ tự", [x["name"] for x in T.loc_hom_nay(r, "", "", "30_ngay", "", BG)], ["3", "2", "1", "4"])
	la("7 ngày bỏ bản cũ", [x["name"] for x in T.loc_hom_nay(r, "", "", "7_ngay", "", BG)], ["3", "2", "1"])
	la("lọc trạng thái", [x["name"] for x in T.loc_hom_nay(r, "Mở", "", "7_ngay", "", BG)], ["3", "2"])
	la("lọc nguồn", [x["name"] for x in T.loc_hom_nay(r, "", "Đơn web", "7_ngay", "", BG)], ["3"])
	la("tìm không phân biệt hoa, cả cụm", [x["name"] for x in T.loc_hom_nay(r, "", "", "30_ngay", " mẫu  B", BG)], ["2"])
	la("đếm giữ mục 0", T.dem(r, "nguon", T.NGUON), [{"t": "Chat", "so": 2}, {"t": "Form khách", "so": 1}, {"t": "Đơn web", "so": 1}])
	tk = T.tong_ket(r)
	la("số đo", (tk["tong"], tk["tu_dong"], tk["nhan_vien"], tk["da_mua"], tk["cham_tren_100"]), (4, 1, 1, 1, 25.0))
	la("không có cơ hội: không chia cho 0", T.tong_ket([])["cham_tren_100"], None)
	la("chưa quét lần nào", T.quet_tre({}, BG), True)
	la("quét 10 phút trước", T.quet_tre({"luc": "2026-12-14 14:50:00"}, BG), False)
	la("quét 50 phút trước", T.quet_tre({"luc": "2026-12-14 14:10:00"}, BG), True)
	nk = ""
	for i in range(35):
		nk = T.them_nhat_ky(nk, BG, "việc %d" % i)
	la("nhật ký giữ 30 dòng cuối", (len(json.loads(nk)), json.loads(nk)[0]["viec"]), (30, "việc 5"))


@ca("v818 API màn Hôm nay: đọc cả số điện thoại để tìm; mọi cột màn có trên doctype; Sales không đọc thẳng doctype; ca bench giới hạn ngay ở truy vấn")
def _api_man():
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_co_hoi/vagabond_co_hoi.json").read_text(encoding="utf-8"))
	o = {f["fieldname"] for f in dt["fields"]} | {"name"}
	la("cột màn đều có trên doctype", [c for c in C.COT_MAN if c not in o], [])
	doc_duoc = sorted(x["role"] for x in dt["permissions"] if x.get("read"))
	la("vai đọc thẳng doctype (API chuẩn, Desk) chỉ là vai xem hết; Sales User chỉ xem qua màn có phạm vi",
		[v for v in doc_duoc if v not in C.XEM_HET], [])
	dung("Sales User vẫn mở được màn Hôm nay", "Sales User" in C.XEM)
	goi = []
	ban = [{"name": "CH-1", "trang_thai": "Mở", "nguon": "Chat", "muc_tin_cay": "Cao", "ten_khach": "Khách Mẫu A",
		"mo_luc": datetime.datetime(2026, 12, 14, 10, 0)}]

	def doc(dtp, loc, cot, sap="", hoac=None):
		goi.append((list(loc), list(cot)))
		return [dict(x, **({"sdt": "0900000818"} if "sdt" in cot else {})) for x in ban]

	with um.patch.object(C, "_doc_het", doc), um.patch.object(C, "_bay_gio", lambda: BG), um.patch.object(C, "_cai_dat", lambda: {}), \
			um.patch.object(C, "_co", lambda vai: True), um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc"]):
		la("tìm theo số điện thoại ra cơ hội", [r["name"] for r in C.hom_nay(khoang="hom_nay", tim="0900000818")["dong"]], ["CH-1"])
		la("số khác không ra", C.hom_nay(khoang="hom_nay", tim="0900000999")["dong"], [])
		la("API màn không giới hạn theo ca", [x for x in goi[-1][0] if x[0] == "name"], [])
		C._hom_nay(khoang="hom_nay", chi=["CH-1"])
		la("ca bench: lọc tên ngay trong truy vấn", [x for x in goi[-1][0] if x[0] == "name"], [["name", "in", ["CH-1"]]])
		C._hom_nay(khoang="hom_nay", chi=[])
		la("ca chưa có cơ hội: không đọc bản nào", [x for x in goi[-1][0] if x[0] == "name"], [["name", "in", ["__khong__"]]])


@ca("v818 quyền: Sales chỉ thấy việc của mình; đổi chế độ, dừng khẩn chỉ giám đốc; Tự chạy bị chặn ở cửa ghi")
def _quyen():
	pe = type("PermissionError", (Exception,), {})
	ghi = {}

	def nem_loi(msg, exc=None, *a, **k):
		raise (exc or frappe.ValidationError)(msg)

	with um.patch.object(frappe, "PermissionError", pe, create=True), um.patch.object(C, "_ghi_cai_dat", lambda o, v: ghi.__setitem__(o, v)), \
			um.patch.object(frappe, "throw", nem_loi):
		with um.patch.object(frappe, "get_roles", lambda *a: ["System Manager"]):
			nem("System Manager không đổi được chế độ", lambda: C.dat_che_do("m01_chat", "Mô phỏng"), pe)
			nem("System Manager không bật được dừng khẩn", lambda: C.dung_khan(1), pe)
		with um.patch.object(frappe, "get_roles", lambda *a: ["Giám đốc"]), um.patch.object(C, "_cai_dat", lambda: {"co_hoi_chat": "Tắt", "co_hoi_moc": None}), \
				um.patch.object(C, "_bay_gio", lambda: BG), um.patch.object(frappe.db, "sql", lambda *a, **k: [[1]]):
			nem("Tự chạy bị chặn", lambda: C.dat_che_do("m01_chat", "Tự chạy"), frappe.ValidationError)
			nem("quy tắc lạ bị chặn", lambda: C.dat_che_do("m09", "Mô phỏng"), frappe.ValidationError)
			C.dat_che_do("m01_chat", "Mô phỏng")
			la("ghi chế độ và mốc bật", (ghi["co_hoi_chat"], json.loads(ghi["co_hoi_moc"])), ("Mô phỏng", {"m01_chat": "2026-12-14 15:00:00"}))
		with um.patch.object(frappe, "get_roles", lambda *a: ["Sales User"]):
			la("Sales User: chỉ việc của mình hoặc chưa gán", C._pham_vi(), [["sales", "=", frappe.session.user], ["sales", "is", "not set"]])
			nem("Sales User không đổi chế độ", lambda: C.dat_che_do("m01_chat", "Mô phỏng"), pe)
			with um.patch.object(frappe.db, "get_value", lambda *a, **k: frappe._dict(name="CH-1", sales="khac@vi-du.test")):
				nem("không xử lý được việc của Sales khác", lambda: C.xu_ly("CH-1", "Đã chốt đơn"), pe)
			nem("kết quả lạ bị chặn", lambda: C.xu_ly("CH-1", "Gì đó"), frappe.ValidationError)
			nem("lý do bỏ qua lạ bị chặn", lambda: C.bo_qua("CH-1", "Gì đó"), frappe.ValidationError)
		with um.patch.object(frappe, "get_roles", lambda *a: ["Marketing"]):
			la("Marketing xem hết", C._pham_vi(), None)
			nem("Marketing chỉ xem, không xử lý", lambda: C.xu_ly("CH-1", "Đã chốt đơn"), pe)


@ca("v818 không gửi gì: mô đun cơ hội không gọi hàm gửi tin, gọi API ngoài nào")
def _khong_gui():
	for tep in ("co_hoi.py", "co_hoi_thuan.py"):
		ma = (GOC / "vagabond" / tep).read_text(encoding="utf-8")
		for cam in ("requests", "sendmail", "gui_tin", "send_message", "zalo", "kenh_zalo", "telegram", "enqueue"):
			dung("%s không có %s" % (tep, cam), not re.search(r"\b" + cam + r"\b", ma.split('"""', 2)[-1]))


@ca("v818 màn Hôm nay chạy thật (hanh_vi/hom_nay_818.js)")
def _js():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/hom_nay_818.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 5)
