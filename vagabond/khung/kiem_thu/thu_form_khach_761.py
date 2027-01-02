# -*- coding: utf-8 -*-
"""v761: Form đặt bánh gửi khách tự điền từ Chat tư vấn khách (anh Việt chọn 09/12/2026:
link web 1A, khách gửi là máy lên đơn luôn 2B, link hạn 24 giờ không OTP 3A).

Ca chốt:
  - phần thuần: cấu hình form (giá trị người dùng chọn đọc bằng is None), mã link và mã băm,
    link hết hạn, đã gửi, đã huỷ, che số người nhận, gói dữ liệu trang khách mở, thay địa chỉ
    chọn trong sổ, bỏ ô Sales ẩn, đơn web ra bản nháp thẻ Tạo đơn;
  - tin "Gửi form đặt bánh" trong Tin tự động gửi khách, ô [Link form] bắt buộc;
  - máy chủ với Frappe giả: chốt form dưới khoá (gửi lần hai bị chặn), đọc form chỉ nhận địa
    chỉ của đúng khách, chip tiền đơn form đọc trạng thái thu của đơn web;
  - trang khách chạy thật trong node (hanh_vi/form_khach_761.js).

Mọi tên, số điện thoại, địa chỉ, mã trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

# form_khach.mo_form là cửa khách có rate_limit; bản Frappe giả không có mô đun này khi chạy riêng.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import form_khach_thuan as F  # noqa: E402


@ca("v761 cấu hình form: ô rỗng hay hỏng lấy mặc định; lời dặn rỗng người dùng chọn được giữ; hạn lạ về 24 giờ")
def _cau_hinh():
	la("ô rỗng", F.doc_cau_hinh(""), dict(F.MAC_DINH, o=dict(F.MAC_DINH["o"])))
	la("JSON hỏng", F.doc_cau_hinh("{hong")["han_gio"], 24)
	ch = F.doc_cau_hinh(json.dumps({"tieu_de": "Đặt bánh Noel", "loi_dan": "", "han_gio": 72, "o": {"hoa_don": "an", "ghi_chu": "la"}}))
	la("tiêu đề", ch["tieu_de"], "Đặt bánh Noel")
	la("lời dặn rỗng giữ rỗng (is None)", ch["loi_dan"], "")
	la("hạn 3 ngày", ch["han_gio"], 72)
	la("ô hoá đơn ẩn, ô giá trị lạ giữ mặc định", ch["o"], {"nguoi_nhan": "hien", "hoa_don": "an", "ghi_chu": "hien"})
	la("hạn lạ", F.doc_cau_hinh({"han_gio": 5})["han_gio"], 24)
	la("hạn 0 không bị nuốt thành mặc định rồi nhận: 0 không hợp lệ nên 24", F.doc_cau_hinh({"han_gio": 0})["han_gio"], 24)
	la("tiêu đề trống về mặc định", F.doc_cau_hinh({"tieu_de": "  "})["tieu_de"], F.MAC_DINH["tieu_de"])


@ca("v761 lưu cấu hình form: kiểm tiêu đề, độ dài, hạn, Hiện/Ẩn; câu lỗi cho người sửa")
def _luu():
	ok = F.chuan_cau_hinh_luu({"tieu_de": " Đặt bánh ", "loi_dan": "", "han_gio": "12", "o": {"nguoi_nhan": "an"}})
	la("chuẩn hoá", ok, {"tieu_de": "Đặt bánh", "loi_dan": "", "han_gio": 12, "o": {"nguoi_nhan": "an", "hoa_don": "hien", "ghi_chu": "hien"}})
	for nhan, d, chu in (
			("tiêu đề trống", {"tieu_de": "", "han_gio": 24}, "Tiêu đề"),
			("tiêu đề dài", {"tieu_de": "x" * 81, "han_gio": 24}, "tối đa 80"),
			("lời dặn dài", {"tieu_de": "a", "loi_dan": "x" * 301, "han_gio": 24}, "tối đa 300"),
			("hạn lạ", {"tieu_de": "a", "han_gio": 48}, "12 giờ, 24 giờ hoặc 3 ngày"),
			("ô lạ", {"tieu_de": "a", "han_gio": 24, "o": {"ghi_chu": "tat"}}, "Hiện hoặc Ẩn")):
		try:
			F.chuan_cau_hinh_luu(d)
			dung(nhan + ": phải báo lỗi", False)
		except ValueError as e:
			dung(nhan + ": " + str(e), chu in str(e))


@ca("v761 mã link: 8 ký tự ngẫu nhiên (v1082 rút gọn), máy chủ chỉ giữ mã băm; mã sai dạng không tra")
def _ma():
	ma, bam = F.tao_ma()
	la("độ dài", len(ma), 8)
	dung("dạng hợp lệ", F.ma_hop_le(ma))
	la("mã băm sha256", bam, F.bam(ma))
	dung("mã băm không chứa mã", ma not in bam)
	dung("hai lần khác nhau", F.tao_ma()[0] != ma)
	for x in ("", "ngan", "a" * 65, "abc def ghi jkl mno pqr", "<script>alert(1)</script>xxxx"):
		dung("sai dạng: %r" % x[:12], not F.ma_hop_le(x))


@ca("v761 link còn điền được: chờ và còn hạn; đúng mốc hết hạn là hết; đã gửi, đã huỷ, trạng thái lạ")
def _mo():
	het = datetime.datetime(2026, 12, 10, 16, 0)
	la("còn hạn", F.loi_mo(F.TRANG_THAI_CHO, het, het - datetime.timedelta(seconds=1)), None)
	la("đúng mốc", F.loi_mo(F.TRANG_THAI_CHO, het, het), "form_het_han")
	la("không có hạn", F.loi_mo(F.TRANG_THAI_CHO, None, het), "form_het_han")
	la("đã gửi thắng hết hạn", F.loi_mo(F.TRANG_THAI_DA_GUI, het, het + datetime.timedelta(days=9)), "form_da_gui")
	la("đã huỷ", F.loi_mo(F.TRANG_THAI_HUY, het, het), "form_da_huy")
	la("lạ", F.loi_mo("Gì đó", het, het), "form_khong_co")
	dung("mỗi lỗi có câu cho khách", all(F.LOI.get(k) for k in ("form_khong_co", "form_het_han", "form_da_gui", "form_da_huy", "form_dia_chi")))
	la("chữ hạn", [F.chu_han(g) for g in F.HAN_GIO], ["12 giờ", "24 giờ", "3 ngày"])


SO = [
	{"name": "DC-2", "ten_goi": "Công ty", "dia_chi": "5 Đường Giả, Phường Thử", "nguoi_nhan": "Lê Thử", "sdt_nhan": "0912000678",
		"lat": 10.7, "lng": 106.6, "mac_dinh": 0, "phuong": "Phường Thử", "so_lan": 3},
	{"name": "DC-1", "ten_goi": "Nhà", "dia_chi": "9 Đường Mẫu, Phường Mẫu", "nguoi_nhan": "", "sdt_nhan": "", "lat": None, "lng": None, "mac_dinh": 1},
	{"name": "DC-3", "dia_chi": "  ", "mac_dinh": 0},
]


@ca("v761 gói trang khách mở: số người nhận đã che, mặc định đứng đầu, bỏ dòng rỗng, món hợp lệ")
def _goi():
	g = F.goi_mo(F.doc_cau_hinh({"o": {"ghi_chu": "an"}}), {"ten": "Nguyễn Giả", "sdt": "0900 000 111",
		"mon": [{"ma": "BAWC00001", "sl": 2}, {"ma": "BAWC00002", "sl": 0}, {"ma": "", "sl": 1}, {"ma": "BAWC00003", "sl": "x"}]},
		SO, "2026-12-10 16:00:00")
	# v788 BL-15: món mang thêm tên để trang báo món chưa đặt được (không có tên thì dùng mã).
	la("món", g["mon"], [{"id": "BAWC00001", "qty": 2, "ten": "BAWC00001"}])
	la("số người đặt chỉ chữ số", g["sdt"], "0900000111")
	la("ô ẩn", g["an"], ["ghi_chu"])
	la("mặc định đứng đầu, bỏ dòng rỗng", [d["ma"] for d in g["dia_chi"]], ["DC-1", "DC-2"])
	la("số người nhận che", g["dia_chi"][1]["sdt_nhan"], "0912 *** 678")
	dung("không lộ số đầy đủ", "0912000678" not in json.dumps(g))
	dung("không lộ ô nội bộ", "so_lan" not in json.dumps(g) and "phuong" not in g["dia_chi"][1])
	la("số ngắn không che nửa vời", F.che_sdt("12345"), "")


@ca("v761 thay địa chỉ chọn trong sổ: lấy địa chỉ, toạ độ, số người nhận thật; số che mà không có sổ thì chặn; tự lấy giữ địa chỉ quầy")
def _thay():
	dong = Doi(SO[0])
	d = {"dia_chi": "khách gõ khác", "lat": None, "lng": None, "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912 *** 678"}}
	la("không lỗi", F.thay_dia_chi(d, dong), None)
	la("địa chỉ trong sổ", (d["dia_chi"], d["lat"], d["lng"]), ("5 Đường Giả, Phường Thử", 10.7, 106.6))
	la("số người nhận thật", d["nguoi_nhan"]["dien_thoai"], "0912000678")
	d2 = {"dia_chi": "x", "nguoi_nhan": {"ho_ten": "A", "dien_thoai": "0912 *** 678"}}
	la("số che, không có sổ", F.thay_dia_chi(d2, None), "form_dia_chi")
	d3 = {"dia_chi": "9 Trần Thử", "nguoi_nhan": {"ho_ten": "A", "dien_thoai": "0912345678"}}
	la("không chọn sổ, số gõ tay: để nguyên", (F.thay_dia_chi(d3, None), d3["nguoi_nhan"]["dien_thoai"]), (None, "0912345678"))
	d4 = {"tu_lay": True, "dia_chi": "", "nguoi_nhan": None}
	la("tự lấy không đổi địa chỉ", (F.thay_dia_chi(d4, dong), d4["dia_chi"]), (None, ""))
	d5 = {"dia_chi": "x", "nguoi_nhan": {"ho_ten": "A", "dien_thoai": "0912 *** 678"}}
	la("sổ không có số người nhận", F.thay_dia_chi(d5, Doi(SO[1])), "form_dia_chi")
	# Codex #697 vòng 2: người nhận lấy từ sổ nhưng khách đổi sang tự lấy hay sửa chữ địa chỉ:
	# mã sổ của người nhận tách khỏi mã thay địa chỉ, số thật vẫn được khôi phục.
	d6 = {"tu_lay": True, "dia_chi": "", "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912 *** 678"}}
	la("tự lấy, người nhận theo sổ", (F.thay_dia_chi(d6, None, dong), d6["dia_chi"], d6["nguoi_nhan"]["dien_thoai"]), (None, "", "0912000678"))
	d7 = {"dia_chi": "khách sửa chữ", "lat": None, "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912 *** 678"}}
	la("sửa địa chỉ, người nhận theo sổ: giữ chữ khách gõ", (F.thay_dia_chi(d7, None, dong), d7["dia_chi"], d7["nguoi_nhan"]["dien_thoai"]),
		(None, "khách sửa chữ", "0912000678"))


@ca("v761 bỏ ô Sales ẩn ở máy chủ (trang cũ, gọi thẳng): người nhận, hoá đơn, ghi chú")
def _an():
	don = {"nguoi_nhan": {"ho_ten": "A"}, "hoa_don": {"tax_code": "0300000000"}, "note": "ghi"}
	F.bo_o_an(don, F.doc_cau_hinh({"o": {"nguoi_nhan": "an", "hoa_don": "an", "ghi_chu": "an"}}))
	la("đã bỏ", (don.get("nguoi_nhan"), don.get("hoa_don"), don["note"]), (None, None, ""))
	don = {"nguoi_nhan": {"ho_ten": "A"}, "hoa_don": {"tax_code": "1"}, "note": "ghi"}
	F.bo_o_an(don, F.doc_cau_hinh(""))
	dung("mặc định hiện hết: giữ", don["nguoi_nhan"] and don["hoa_don"] and don["note"])


SNAP = {
	"mon": [{"ma": "BAWC00001", "ten": "Bánh Giả 16 cm", "sl": 1, "gia": 650000}, {"ma": "BAPK00009", "ten": "Nến Giả", "sl": 2, "gia": 17000}],
	"nguoi_dat": {"ho_ten": "Nguyễn Giả", "dien_thoai": "0900000111"},
	"nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912000678"},
	"tu_lay": False, "dia_chi": "5 Đường Giả, Phường Thử", "ngay_nhan": "2026-12-24T14:00",
	"ghi_chu": "Giao cổng sau", "thanh_toan": "card",
	"phi": {"phi_khach": 36000, "mien_phi": False}, "uu_dai": {"giam": 20000},
	"chiec": [{"ma": "BAWC00001", "loi_chuc": "Mừng Giáng sinh"}, {"ma": "BAWC00001", "loi_chuc": ""}],
}


@ca("v761 đơn web của form ra bản nháp thẻ Tạo đơn: món, giờ nhận, người nhận, thẻ, giảm, đơn web, sổ địa chỉ")
def _nhap():
	p = F.vao_nhap(SNAP, {"cua_hang": "KT2", "sales": "sales@vi.du"}, "KT1", "DW-0001", {"ma_dia_chi": "DC-2", "lat": 10.7, "lng": 106.6})
	la("đơn web", p["don_web"], "DW-0001")
	la("cửa hàng Sales đã chọn thắng", p["cua_hang"], "KT2")
	la("khung giờ đúng khung web", (p["ngay"], p["khung_gio"]), ("2026-12-24", "14h - 16h"))
	la("người nhận", (p["nguoi_nhan_la_nguoi_dat"], p["ten_nhan"], p["sdt_nhan"]), (0, "Lê Thử", "0912000678"))
	la("thẻ OnePay", p["thanh_toan"], "the")
	la("tiền", (p["phi_giao"], p["giam"], p["mien_phi"]), (36000, 20000, 0))
	la("lời chúc bỏ chiếc trống", p["loi_chuc"], "Mừng Giáng sinh")
	la("sổ địa chỉ", (p["ma_dia_chi"], p["lat"]), ("DC-2", 10.7))
	la("món giữ giá lúc đặt", [(m["ma"], m["sl"], m["gia"]) for m in p["mon"]], [("BAWC00001", 1, 650000), ("BAPK00009", 2, 17000)])
	from vagabond import hop_thu_thuan as t

	la("tổng một nguồn tinh_tong = tiền bánh - giảm + phí", t.tinh_tong(p["mon"], p["phi_giao"], p["mien_phi"], p["giam"])["tong"],
		650000 + 34000 - 20000 + 36000)
	q = F.vao_nhap(dict(SNAP, tu_lay=True, thanh_toan="bank", nguoi_nhan=None, diem_lay_ten="Quầy Giả"), {}, "KT1", "DW-0002",
		{"ma_dia_chi": "DC-2", "lat": 1, "lng": 2})
	la("tự lấy: tại quầy, không địa chỉ, không sổ", (q["tai_quay"], q["dia_chi"], "ma_dia_chi" in q, q["cua_hang"]), (1, "", False, "KT1"))
	la("chuyển khoản", q["thanh_toan"], "chuyen_khoan")
	la("người nhận là người đặt", q["nguoi_nhan_la_nguoi_dat"], 1)
	# Codex #697: khách tự lấy tại điểm khác cửa hàng trong Nháp của Sales thì ghi đúng điểm khách chọn.
	r = F.vao_nhap(dict(SNAP, tu_lay=True, nguoi_nhan=None), {"cua_hang": "KT2"}, "KT1", "DW-0003")
	la("tự lấy: điểm khách chọn thắng cửa hàng nháp", r["cua_hang"], "KT1")
	la("tự lấy, chưa khớp điểm nào: giữ cửa hàng nháp", F.vao_nhap(dict(SNAP, tu_lay=True), {"cua_hang": "KT2"}, "", "DW-0004")["cua_hang"], "KT2")


@ca("v761 tin Gửi form đặt bánh: có trong Tin tự động gửi khách, Sales bấm, chữ mặc định lưu được, bắt buộc ô [Link form]")
def _tin():
	from vagabond import tin_tu_dong_thuan as T

	m = T.mau("form")
	dung("có tin form", m is not None)
	la("Sales bấm", m[3], "sales")
	la("chữ mặc định lưu được", T.kiem_chu("form", m[7]), [])
	dung("bỏ ô link thì chặn", any("[Link form]" in x for x in T.kiem_chu("form", "Dạ tiệm gửi form ạ")))
	dung("mẫu thử có đủ ô", all(o in T.MAU_THU for o in m[6]))
	chu = T.dien(m[7], {"[Link form]": "https://order.thevagabondpatisserie.com/banh?f=" + "A" * 43, "[Hạn link]": "24 giờ"}, "chị")
	dung("điền đủ, không còn ô", "[" not in chu and "24 giờ" in chu and chu.startswith("The Vagabond xin gửi chị"))
	from vagabond import hop_thu_thuan as t

	la("link form không bị chặn như số tài khoản", t.so_tai_khoan_trong(chu), "")


class _Kho:
	"""Frappe giả cho form_khach: một bảng Form Khach, sổ địa chỉ, đơn web."""

	def __init__(self):
		self.form = {}
		self.dc = {}
		self.ghi = []

	def sql(self, q, a=None, as_dict=False, **k):
		if "Vagabond Form Khach" in q and "for update" in q:
			ten = a[0] if isinstance(a, (list, tuple)) else a
			f = self.form.get(ten)
			if "where name" in q:
				return [Doi(trang_thai=f["trang_thai"], het_han=f["het_han"])] if f else []
			return [(n,) for n, x in self.form.items() if x["ma_bam"] == ten]
		raise AssertionError("SQL lạ: " + q[:80])

	def set_value(self, dt, name, k, v=None, **kw):
		d = k if isinstance(k, dict) else {k: v}
		self.ghi.append((dt, name, d))
		if dt == "Vagabond Form Khach":
			self.form[name].update(d)

	def get_value(self, dt, f, fields=None, as_dict=False, **k):
		if dt == "Vagabond Form Khach":
			if isinstance(f, dict):
				for n, x in self.form.items():
					if x["ma_bam"] == f["ma_bam"]:
						return n
				return None
			x = self.form.get(f)
			return Doi({o: x[o] for o in fields}) if x else None
		if dt == "Vagabond Dia Chi Khach":
			x = self.dc.get(f["name"])
			if not x or x["khach"] != f["khach"]:
				return None
			return Doi({o: x.get(o) for o in fields})
		raise AssertionError("get_value lạ " + dt)

	def get_doc(self, dt, name=None):
		return Doi(self.form[name], name=name)


def _voi(kho, ham, *a, luc=datetime.datetime(2026, 12, 9, 15, 0)):
	from vagabond import form_khach as fk
	from vagabond import hop_thu_khach

	va = [um.patch.object(frappe.db, "sql", kho.sql, create=True), um.patch.object(frappe.db, "set_value", kho.set_value, create=True),
		um.patch.object(frappe.db, "get_value", kho.get_value, create=True), um.patch.object(frappe, "get_doc", kho.get_doc),
		um.patch.object(fk, "now_datetime", lambda: luc), um.patch.object(fk, "get_datetime", lambda x: x),
		um.patch.object(hop_thu_khach, "cd", lambda: Doi(form_khach=json.dumps({"o": {"hoa_don": "an"}})))]
	for p in va:
		p.start()
	try:
		return ham(*a)
	finally:
		for p in va:
			p.stop()


@ca("v761 chốt form dưới khoá: lần gửi đầu đánh dấu Đã gửi kèm đơn web; lần hai (thẻ trình duyệt khác) bị chặn; hết hạn bị chặn")
def _chot():
	from vagabond import form_khach as fk

	kho = _Kho()
	kho.form["FKH-1"] = {"ma_bam": F.bam("M" * 43), "trang_thai": F.TRANG_THAI_CHO, "het_han": datetime.datetime(2026, 12, 10, 15, 0),
		"khach": "KH-GIA", "du_lieu": "{}"}
	la("lần đầu", _voi(kho, fk.chot_form, "FKH-1", "DW-1"), None)
	la("đã gửi kèm đơn web", (kho.form["FKH-1"]["trang_thai"], kho.form["FKH-1"]["don_web"]), (F.TRANG_THAI_DA_GUI, "DW-1"))
	la("lần hai", _voi(kho, fk.chot_form, "FKH-1", "DW-2"), "form_da_gui")
	la("đơn web không bị đè", kho.form["FKH-1"]["don_web"], "DW-1")
	la("kiểm trước khoá cũng thấy đã gửi", _voi(kho, fk.kiem_form, "FKH-1"), "form_da_gui")
	with um.patch.object(frappe.db, "commit", lambda: None, create=True):
		_voi(kho, fk.tra_lai, "FKH-1")
	la("Pancake từ chối: form mở lại", (kho.form["FKH-1"]["trang_thai"], kho.form["FKH-1"]["don_web"]), (F.TRANG_THAI_CHO, None))
	la("hết hạn", _voi(kho, fk.chot_form, "FKH-1", "DW-3", luc=datetime.datetime(2026, 12, 10, 15, 0)), "form_het_han")
	la("form không có", _voi(kho, fk.chot_form, "FKH-9", "DW-3"), "form_khong_co")


@ca("v761 đọc form ở đầu tạo đơn: địa chỉ trong sổ chỉ lấy của đúng khách của form; ô Sales ẩn bị bỏ; mã sai báo form_khong_co")
def _doc():
	from vagabond import form_khach as fk

	kho = _Kho()
	ma = "Q" * 43
	kho.form["FKH-2"] = {"ma_bam": F.bam(ma), "trang_thai": F.TRANG_THAI_CHO, "het_han": datetime.datetime(2026, 12, 10, 15, 0),
		"khach": "KH-GIA", "du_lieu": "{}"}
	kho.dc["DC-2"] = dict(SO[0], khach="KH-GIA")
	kho.dc["DC-X"] = dict(SO[0], name="DC-X", khach="KH-KHAC", dia_chi="Nhà khách khác", sdt_nhan="0988000999")
	don = {"form": ma, "ma_dia_chi": "DC-2", "dia_chi": "5 Đường Giả, Phường Thử", "hoa_don": {"tax_code": "1"},
		"nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912 *** 678"}}
	la("đúng khách", _voi(kho, fk.doc_form, don), ("FKH-2", None))
	la("thay số thật, bỏ hoá đơn ẩn, giữ mã sổ riêng", (don["nguoi_nhan"]["dien_thoai"], don.get("hoa_don"), don["_so_dia_chi"]["ma_dia_chi"],
		"ma_dia_chi" in don), ("0912000678", None, "DC-2", False))
	don2 = {"form": ma, "ma_dia_chi": "DC-X", "dia_chi": "Nhà khách khác", "nguoi_nhan": {"ho_ten": "A", "dien_thoai": "0988 *** 999"}}
	la("địa chỉ của khách khác: chặn", _voi(kho, fk.doc_form, don2), ("FKH-2", "form_dia_chi"))
	dung("không lấy số của khách khác", "0988000999" not in json.dumps(don2))
	# Codex #697 vòng 2: tự lấy, người nhận theo sổ: mã người nhận riêng, chỉ của đúng khách.
	don3 = {"form": ma, "tu_lay": True, "dia_chi": "", "ma_nguoi_nhan": "DC-2", "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912 *** 678"}}
	la("tự lấy, người nhận theo sổ", (_voi(kho, fk.doc_form, don3), don3["nguoi_nhan"]["dien_thoai"], "ma_nguoi_nhan" in don3, "_so_dia_chi" in don3),
		(("FKH-2", None), "0912000678", False, False))
	don4 = {"form": ma, "tu_lay": True, "ma_nguoi_nhan": "DC-X", "nguoi_nhan": {"ho_ten": "A", "dien_thoai": "0988 *** 999"}}
	la("mã người nhận của khách khác: chặn", _voi(kho, fk.doc_form, don4), ("FKH-2", "form_dia_chi"))
	dung("không lấy số người nhận của khách khác", "0988000999" not in json.dumps(don4))
	la("mã sai", _voi(kho, fk.doc_form, {"form": "sai dang"}), (None, "form_khong_co"))
	la("không có form", _voi(kho, fk.doc_form, {}), (None, None))


@ca("v761 chip tiền đơn form: đọc trạng thái thu của đơn web, không hỏi yêu cầu QR Pancake; huỷ là Đã huỷ")
def _tien():
	from vagabond import hop_thu_don as hd

	hoi = []

	def get_all(dt, filters=None, fields=None, **k):
		hoi.append(dt)
		if dt == "Vagabond Don Web":
			return [Doi(name="DW-1", trang_thai="Da nhan", vgb_tt_trang_thai="Da thu"),
				Doi(name="DW-2", trang_thai="Da nhan", vgb_tt_trang_thai=""), Doi(name="DW-3", trang_thai="Da huy", vgb_tt_trang_thai="")]
		return []
	ds = [Doi(name="D%d" % i, ma_don="9000%d" % i, phieu_dat="", link_tt="https://x/banh/xong/t", _p={"don_web": "DW-%d" % i, "thanh_toan": "chuyen_khoan"})
		for i in (1, 2, 3)]
	with um.patch.object(frappe, "get_all", get_all):
		r = hd.tien_cac_don(ds)
	la("đã thu, chờ trả, huỷ", [r["D%d" % i]["ma"] for i in (1, 2, 3)], ["da_tra", "cho_tra", "da_huy"])
	la("không hỏi yêu cầu QR Pancake", hoi, ["Vagabond Don Web"])


@ca("v761 trang khách chạy thật trong node: link form điền sẵn giỏ, tên, số, sổ địa chỉ; gửi kèm mã form và mã sổ; link hết hạn báo khách")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "form_khach_761.mjs")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	dung("node: " + (r.stdout[-1500:] + r.stderr[-1500:]).strip(), r.returncode == 0)
