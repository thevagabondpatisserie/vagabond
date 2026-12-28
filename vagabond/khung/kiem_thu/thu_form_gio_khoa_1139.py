# -*- coding: utf-8 -*-
"""v1139 (anh Việt duyệt 28/12/2026, thay quyết định 2B ngày 09/12): form đặt bánh giỏ khoá.

Bánh do Sales chọn sẵn trong chat. Khách mở link chỉ điền thông tin nhận bánh rồi bấm Gửi thông tin:
máy ghi vào bản nháp thẻ Tạo đơn (KHÔNG lên đơn web), khách sang link của đơn /don-hang/<mã> đang chờ
xác nhận; Sales bấm Tạo đơn thì cùng link đó thành trang thanh toán.

Ca chốt:
  - phần thuần: ghép phần khách điền vào bản nháp (bánh, giá, phí giao Sales đặt giữ nguyên, món trình
    duyệt gửi bị bỏ), chữ mặc định cũ đổi sang chữ mới, trang chờ xác nhận không mời trả tiền;
  - bản nháp giữ dấu khách đã gửi qua mọi lần Sales lưu;
  - máy chủ với Frappe giả: gửi thông tin dưới khoá, gửi lại trả đúng link cũ không ghi lần hai, link hết
    hạn và nháp đã lên đơn bị chặn; Gửi form không có bánh bị chặn; link của nháp chỉ hiện khi khách đã gửi,
    không phát số tài khoản; mở lại link form đã gửi thì dẫn sang link của đơn.

Mọi tên, số điện thoại, địa chỉ, mã trong ca là dữ liệu giả.
"""

import datetime
import json
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import form_khach_thuan as F  # noqa: E402
from vagabond import trang_don_thuan as T  # noqa: E402

NAY = datetime.datetime(2026, 12, 28, 12, 0)
CU = {"ten": "Anh Nguyễn Giả", "sdt": "0900000111", "mon": [{"ma": "BAWC00139", "ten": "Candle 12cm", "sl": 2, "gia": 650000}],
	"cua_hang": "CH-A", "phi_giao": 35000, "giam": 0, "sales": "sales@vi-du.test", "ghi_chu": "Hộp quà", "thanh_toan": ""}
KH = {"ten": "Nguyễn Giả", "sdt": "0900 000 111", "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912000678"}, "tu_lay": False,
	"dia_chi": "9 Đường Mẫu, Phường Bến Thành", "lat": 10.77, "lng": 106.69, "ma_dia_chi": "DC-1", "ngay_nhan": "2026-12-30T14:00",
	"chiec": [{"co": True, "loi_chuc": "Happy Birthday", "thiep": "khong"}, {"co": False, "loi_chuc": "", "thiep": "thuong", "loi_thiep": "Chúc mừng"}],
	"ghi_chu": "Gọi trước khi giao", "hoa_don": {"tax_code": "0300000000", "name": "Công ty Giả", "address": "1 Đường Giả", "email": "hd@vi-du.test"},
	"mon": [{"ma": "MON-LA", "sl": 9}]}


@ca("v1139 ghép phần khách điền vào bản nháp: bánh, giá, phí giao, cửa hàng, Sales giữ nguyên; món trình duyệt gửi bị bỏ; giờ, người nhận, lời chúc, thiệp, hoá đơn vào đúng ô")
def _ghep():
	p = F.nhap_tu_form(CU, KH)
	la("bánh Sales chọn", p["mon"], CU["mon"])
	la("phí giao, cửa hàng, Sales", (p["phi_giao"], p["cua_hang"], p["sales"]), (35000, "CH-A", "sales@vi-du.test"))
	la("tên, số khách điền", (p["ten"], p["sdt"]), ("Nguyễn Giả", "0900000111"))
	la("người nhận", (p["nguoi_nhan_la_nguoi_dat"], p["ten_nhan"], p["sdt_nhan"]), (0, "Lê Thử", "0912000678"))
	la("giao tận nơi, toạ độ, mã sổ", (p["tai_quay"], p["dia_chi"], p["lat"], p["ma_dia_chi"]), (0, "9 Đường Mẫu, Phường Bến Thành", 10.77, "DC-1"))
	la("ngày, khung giờ", (p["ngay"], p["khung_gio"]), ("2026-12-30", "14h - 16h"))
	la("lời chúc chỉ của chiếc cần cờ", p["loi_chuc"], "Happy Birthday")
	la("ghi chú giữ của Sales, thêm của khách và thiệp", p["ghi_chu"], "Hộp quà / Gọi trước khi giao / Thiệp: Chúc mừng")
	la("hoá đơn", (p["vat"], p["mst"], p["ten_cty"]), (1, "0300000000", "Công ty Giả"))
	la("chưa chọn cách trả thì máy điền chuyển khoản", p["thanh_toan"], "chuyen_khoan")
	la("dấu khách đã gửi", p["khach_da_gui"], 1)
	la("không đụng bản nháp gốc", CU.get("khach_da_gui"), None)
	q = F.nhap_tu_form(dict(CU, thanh_toan="tien_mat"), dict(KH, nguoi_nhan=None, tu_lay=True, cua_hang_lay="CH-B", hoa_don=None))
	la("tự lấy: cửa hàng khách chọn, không địa chỉ, không toạ độ", (q["tai_quay"], q["cua_hang"], q["dia_chi"], "lat" in q, "ma_dia_chi" in q), (1, "CH-B", "", False, False))
	la("người nhận là người đặt", (q["nguoi_nhan_la_nguoi_dat"], q["ten_nhan"]), (1, ""))
	la("Sales đã chọn tiền mặt thì giữ", q["thanh_toan"], "tien_mat")
	dung("không hoá đơn", not q.get("vat"))
	la("khách để trống tên thì giữ tên Sales đã có", F.nhap_tu_form(CU, dict(KH, ten=""))["ten"], "Anh Nguyễn Giả")


@ca("v1139 chữ trên form: cấu hình đã lưu nguyên chữ mặc định cũ (Gửi đơn, trang sau có mã thanh toán) thì đổi sang chữ mới; chữ Sales tự viết giữ nguyên")
def _chu():
	ch = F.doc_cau_hinh(json.dumps(dict(F.CHU_CU, han_gio=24)))
	la("đổi chữ cũ", (ch["tieu_de"], ch["loi_dan"]), (F.MAC_DINH["tieu_de"], F.MAC_DINH["loi_dan"]))
	dung("chữ mới không còn mời gửi đơn", "Gửi đơn" not in ch["loi_dan"] and "thanh toán" in ch["loi_dan"])
	la("chữ tự viết", F.doc_cau_hinh({"tieu_de": "Bánh Noel", "loi_dan": "Điền giúp"})["loi_dan"], "Điền giúp")
	la("gói trang mở có cờ giỏ khoá", F.goi_mo(F.doc_cau_hinh(""), {"khoa_gio": 1, "mon": []}, [], "")["khoa_gio"], 1)
	la("form cũ không cờ", F.goi_mo(F.doc_cau_hinh(""), {"mon": []}, [], "")["khoa_gio"], 0)


@ca("v1139 link của đơn khi khách vừa gửi thông tin: Đang chờ xác nhận, bước Nhận đơn đang làm, không mời trả; Sales lên đơn thì thành trang thanh toán")
def _cho():
	don = {"tong": 1300000, "thanh_toan": "chuyen_khoan", "tam": 1, "khach_da_gui": 1, "ngay": "2026-12-30", "khung_gio": "14h - 16h",
		"ma_don": "", "con_ma_qr": 0, "link_the": "https://x.vi-du.test/the"}
	r = T.dung_hanh(don, None, NAY)
	la("chờ xác nhận", (r["man"], r["tieu"], r["con_tra"], r["tra_the"]), ("hanh", "Đang chờ xác nhận", 0, None))
	la("bước", [b["kieu"] for b in r["buoc"]], ["dang", "cho", "cho", "cho"])
	dung("câu nói sẽ chuyển sang thanh toán", "thanh toán" in r["cau"])
	la("đơn Tạm không qua form giữ câu cũ", T.dung_hanh(dict(don, khach_da_gui=0), None, NAY)["tieu"], "Đơn hàng đang được giữ")
	r = T.dung_hanh(dict(don, tam=0, ma_don="VGB2712D0001", con_ma_qr=1), None, NAY)
	la("Sales lên đơn: trang thanh toán", (r["man"], r["con_tra"]), ("tra", 1))


@ca("v1139 bản nháp giữ dấu khách đã gửi khi Sales lưu thẻ Tạo đơn: qua phép làm sạch, và cả khi màn cũ gửi lên thiếu ô")
def _sach():
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_thuan as t

	p, loi = t.chuan_nhap(dict(CU, khach_da_gui=1, thanh_toan="chuyen_khoan"), {"BAWC00139"}, ["sales@vi-du.test"])
	la("làm sạch giữ dấu", (p["khach_da_gui"], loi), (1, []))
	la("nháp thường không có dấu", t.chuan_nhap(CU, {"BAWC00139"}, ["sales@vi-du.test"])[0]["khach_da_gui"], 0)
	luu = {}
	d = Doi(name="HTD-1", hoi_thoai="HT-1", owner="x", trang_thai="Nháp", modified="2026-12-28 12:00:00", khach=None,
		du_lieu=json.dumps(dict(CU, khach_da_gui=1, thanh_toan="chuyen_khoan")))
	d.update = lambda k: d.__setitem__("du_lieu", k["du_lieu"]) or luu.update(k)
	d.save = lambda **k: None
	moc = [um.patch.object(hd.hop_thu, "_kiem", lambda: None), um.patch.object(hd, "_ht", lambda ht, cot: Doi(name=ht, khach=None)),
		um.patch.object(hd, "_sach", lambda du, kh=None: (t.chuan_nhap(json.loads(du), {"BAWC00139"}, ["sales@vi-du.test"])[0], [])),
		um.patch.object(frappe.db, "sql", lambda *a, **k: [], create=True), um.patch.object(frappe, "get_doc", lambda *a, **k: d),
		um.patch.object(frappe.db, "commit", lambda: None, create=True), um.patch.object(hd, "_thieu_nhap", lambda p, *a, **k: []),
		um.patch.object(hd, "_du_lieu", lambda x: json.loads(x.get("du_lieu") or "{}"))]
	for m in moc:
		m.start()
	try:
		hd.luu_nhap("HT-1", "HTD-1", json.dumps(dict(CU, thanh_toan="chuyen_khoan", phi_giao=40000)))
	finally:
		for m in moc:
			m.stop()
	q = json.loads(luu["du_lieu"])
	la("màn cũ lưu phí mới, dấu vẫn còn", (q["phi_giao"], q["khach_da_gui"]), (40000, 1))


class _Ban(Doi):
	"""Bản ghi giả: gán thuộc tính là ghi vào ô, như tài liệu Frappe thật."""

	def __setattr__(self, k, v):
		self[k] = v


class _Kho:
	"""Frappe giả cho form_khach.nop_thong_tin: một form, một bản nháp thẻ Tạo đơn."""

	def __init__(self, trang_thai=F.TRANG_THAI_CHO, nhap="Nháp"):
		self.form = {"ten": "FKH-1", "trang_thai": trang_thai, "het_han": datetime.datetime(2026, 12, 29, 12, 0), "nhap": "HTD-1",
			"sales": "sales@vi-du.test", "du_lieu": json.dumps({"khoa_gio": 1})}
		self.nhap = _Ban(name="HTD-1", hoi_thoai="HT-1", trang_thai=nhap, khach=None, ma_don="", ma_link="", tong=0,
			du_lieu=json.dumps(dict(CU)))
		self.nhap.save = lambda **k: self.luu.append(json.loads(self.nhap.du_lieu))
		self.luu, self.noi_bo, self.khoa = [], [], []

	def sql(self, q, a=None, as_dict=False, **k):
		if "for update" in q:
			self.khoa.append(q.split("`")[1])
		if "Vagabond Form Khach" in q:
			return [Doi(self.form)]
		if "Vagabond Don Hop Thu" in q:
			return [("HTD-1",)]
		raise AssertionError("SQL lạ: " + q[:80])

	def set_value(self, dt, name, k, v=None, **kw):
		d = k if isinstance(k, dict) else {k: v}
		if dt == "Vagabond Form Khach":
			self.form.update(d)
		elif dt.endswith("Don Hop Thu"):
			self.nhap.update(d)

	def get_value(self, dt, f, fields=None, **k):
		if dt == "Vagabond Form Khach":
			return self.form.get(fields) if isinstance(fields, str) else self.form.get("du_lieu")
		if dt.endswith("Don Hop Thu"):
			return Doi({o: self.nhap.get(o) for o in fields}) if isinstance(fields, list) else self.nhap.get(fields)
		return "Tư vấn"

	def exists(self, dt, name=None):
		return dt.endswith("Don Hop Thu") and name == "HTD-1"


def _nop(kho, kh=None, luc=NAY, don=None):
	from vagabond import don_quay, form_khach as fk, hop_thu_don as hd, hop_thu_khach, trang_don

	def ma_link(ten, ma_don):
		kho.nhap.ma_link = kho.nhap.ma_link or "DH-k7m2xq9p"
		return kho.nhap.ma_link
	moc = [um.patch.object(frappe.db, "sql", kho.sql, create=True), um.patch.object(frappe.db, "set_value", kho.set_value, create=True),
		um.patch.object(frappe.db, "get_value", kho.get_value, create=True), um.patch.object(frappe.db, "exists", kho.exists, create=True),
		um.patch.object(frappe.db, "commit", lambda: None, create=True), um.patch.object(frappe, "get_doc", lambda *a, **k: kho.nhap),
		um.patch.object(fk, "now_datetime", lambda: luc), um.patch.object(fk, "get_datetime", lambda x: x),
		um.patch.object(hd, "_them_gia", lambda p, kh=None: p), um.patch.object(hd, "_thieu_nhap", lambda p, *a, **k: []),
		um.patch.object(hd, "_du_lieu", lambda x: json.loads(x.get("du_lieu") or "{}")),
		um.patch.object(hd, "_ghi_noi_bo", lambda ht, chu, nguoi=None: kho.noi_bo.append(chu)),
		um.patch.object(hop_thu_khach, "bao_man", lambda ht: None, create=True), um.patch.object(trang_don, "ma_link", ma_link),
		um.patch.object(don_quay, "loi_hoa_don_web", lambda hd_: "")]
	for m in moc:
		m.start()
	try:
		return fk.nop_thong_tin("FKH-1", don or {}, kh or KH)
	finally:
		for m in moc:
			m.stop()


@ca("v1139 khách gửi thông tin: ghi vào bản nháp dưới khoá form rồi khoá nháp, form Đã gửi, không lên đơn, Sales được báo; trả link của đơn")
def _nop_lan_dau():
	kho = _Kho()
	r = _nop(kho)
	la("kết quả", r, {"ok": 1, "form_cho": 1, "duong_dan": "/don-hang/DH-k7m2xq9p"})
	la("khoá form trước, rồi khoá nháp", kho.khoa, ["tabVagabond Form Khach", "tabVagabond Don Hop Thu"])
	p = kho.luu[-1]
	la("nháp có thông tin khách, bánh giữ nguyên", (p["dia_chi"], p["ngay"], p["mon"], p["khach_da_gui"]),
		(KH["dia_chi"], "2026-12-30", CU["mon"], 1))
	la("tổng tính lại theo bánh và phí giao Sales đặt", kho.nhap.tong, 1335000)
	la("nháp chưa lên đơn", kho.nhap.trang_thai, "Nháp")
	la("form Đã gửi", kho.form["trang_thai"], F.TRANG_THAI_DA_GUI)
	dung("Sales được báo bấm Tạo đơn", kho.noi_bo and "Tạo đơn" in kho.noi_bo[0])


@ca("v1139 gửi lại (mạng chậm, hai thẻ trình duyệt): trả đúng link lần trước, không ghi nháp lần hai; link hết hạn, nháp đã lên đơn, hoá đơn sai bị chặn")
def _nop_lap():
	kho = _Kho()
	_nop(kho)
	n = len(kho.luu)
	la("lần hai cùng link", _nop(kho, dict(KH, dia_chi="Địa chỉ khác hẳn")), {"ok": 1, "form_cho": 1, "duong_dan": "/don-hang/DH-k7m2xq9p"})
	la("không ghi lần hai", (len(kho.luu), kho.luu[-1]["dia_chi"]), (n, KH["dia_chi"]))
	la("hết hạn", _nop(_Kho(), luc=datetime.datetime(2026, 12, 29, 12, 0)), {"ok": 0, "ly_do": "form_het_han"})
	k2 = _Kho(nhap="Đã lên đơn")
	la("Sales đã lên đơn trước khi khách gửi", _nop(k2), {"ok": 0, "ly_do": "form_da_gui"})
	la("đơn đã lên không bị sửa", k2.luu, [])
	from vagabond import don_quay

	with um.patch.object(don_quay, "loi_hoa_don_web", lambda x: "Mã số thuế sai"):
		k3 = _Kho()
		from vagabond import form_khach as fk

		with um.patch.object(fk, "now_datetime", lambda: NAY), um.patch.object(fk, "get_datetime", lambda x: x), \
				um.patch.object(frappe.db, "sql", k3.sql, create=True):
			la("hoá đơn sai", fk.nop_thong_tin("FKH-1", {"hoa_don": {"tax_code": "1"}}, KH),
				{"ok": 0, "ly_do": "hoa_don_cong_ty", "chi_tiet": "Mã số thuế sai"})
	la("form chưa đổi trạng thái", k3.form["trang_thai"], F.TRANG_THAI_CHO)


@ca("v1139 link của bản nháp: khách đã gửi thì Đang chờ xác nhận, không phát số tài khoản, mã QR, mã đơn; nháp chưa có thông tin khách thì không có trang")
def _trang_nhap():
	from vagabond import thanh_toan, trang_don as TD

	d = Doi(name="HTD-1", trang_thai="Nháp", tong=1335000, ma_don="", du_lieu=json.dumps(F.nhap_tu_form(CU, KH)))
	with um.patch.object(TD, "tim", lambda m: d), um.patch.object(TD, "now_datetime", lambda: NAY), \
			um.patch.object(TD, "_noi_nhan", lambda p: "Phường Bến Thành"), um.patch.object(thanh_toan, "mon_cua", lambda p: {"mon": p["mon"]}):
		r = TD.xem("DH-k7m2xq9p")
		la("chờ xác nhận", (r["hanh"]["tieu"], r["hanh"]["con_tra"], r["ma_don"], r["so_tien"]), ("Đang chờ xác nhận", 0, "", 0))
		dung("không số tài khoản, mã QR, số điện thoại", not any(k in json.dumps(r, ensure_ascii=False) for k in ("so_tk", "qr", "0900000111", "0912000678")))
		d["du_lieu"] = json.dumps(CU)
		la("nháp Sales đang soạn", TD.xem("DH-k7m2xq9p"), None)


@ca("v1139 mở lại link form đã gửi thông tin thì dẫn sang link của đơn; form đã gửi theo đường cũ (đơn web) không dẫn")
def _mo_lai():
	from vagabond import form_khach as fk

	kho = _Kho(trang_thai=F.TRANG_THAI_DA_GUI)
	kho.nhap.ma_link = "DH-k7m2xq9p"
	kho.nhap.du_lieu = json.dumps(dict(CU, khach_da_gui=1))
	f = Doi(kho.form, het_han=kho.form["het_han"])
	with um.patch.object(fk, "_tim", lambda ma: f), um.patch.object(fk, "now_datetime", lambda: NAY), um.patch.object(fk, "get_datetime", lambda x: x), \
			um.patch.object(frappe.db, "get_value", kho.get_value, create=True), um.patch.object(frappe.db, "exists", kho.exists, create=True):
		r = fk.mo_form("DH-k7m2xq9p")
		la("dẫn sang đơn", (r["ok"], r["ly_do"], r["den"]), (0, "form_da_gui", "/don-hang/DH-k7m2xq9p"))
		kho.nhap.du_lieu = json.dumps(CU)
		dung("đường cũ không dẫn", "den" not in fk.mo_form("DH-k7m2xq9p"))


@ca("v1139 Gửi form khi thẻ Tạo đơn chưa có bánh: chặn, nói Sales chọn bánh trước (khách không tự chọn bánh nữa); có bánh thì qua")
def _gui_form_rong():
	from vagabond.khung.kiem_thu.thu_form_mon_si_788 import _tao_form

	kq = _tao_form([])
	dung("chặn với câu chọn bánh: " + kq, "Chọn bánh trong thẻ Tạo đơn" in kq)
	la("có bánh trên web thì qua bước kiểm", _tao_form(["WEB-DT-1"]), "qua")


def _tao_don(don, diem=None):
	"""Chạy don_hang.tao_don thật tới nhánh form giỏ khoá; trả (kết quả, phần khách điền chuyển cho form_khach)."""
	from vagabond import don_hang as dh, don_web, form_khach as fk, mau_banh

	nhan = []
	va = [um.patch.object(fk, "doc_form", lambda d: ("FKH-1", None)), um.patch.object(fk, "la_gio_khoa", lambda ten: True),
		um.patch.object(fk, "nop_thong_tin", lambda ten, d, kh, loi=None: nhan.append((ten, kh, loi)) or {"ok": 1, "form_cho": 1}),
		um.patch.object(fk, "_cua_hang", lambda snap, cu: "CH-B" if snap.get("diem_lay_ten") == "Quầy B" else ""),
		um.patch.object(don_web, "nonce_hop_le", lambda n: True), um.patch.object(don_web, "khoa_chong_trung", lambda *a: "k"),
		um.patch.object(don_web, "tim_trung", lambda k: None), um.patch.object(mau_banh, "doc_bang_an_toan", lambda: {}),
		um.patch.object(mau_banh, "bo_dong_mau", lambda h, b: h), um.patch.object(mau_banh, "chot", lambda h, c, b: (h, c)),
		um.patch.object(dh, "_chot_dung_cu", lambda h: h), um.patch.object(dh, "_diem_lay", lambda ma, khoa=False: diem or (None, "diem_nhan_khong_con")),
		um.patch.object(dh, "cfg", lambda: (_ for _ in ()).throw(AssertionError("không được tới đường đơn web")))]
	for v in va:
		v.start()
	try:
		return dh.tao_don(json.dumps(don)), nhan
	finally:
		for v in reversed(va):
			v.stop()


@ca("v1139 tạo đơn nhận thông tin form giỏ khoá: không đi đường đơn web (Pancake), chuyển đủ phần khách điền; tự lấy lấy đúng cửa hàng; điểm nhận đã tắt thì chặn")
def _tao_don_nhanh():
	goc = {"nonce": "n" * 32, "dong_y": True, "form": "k7m2xq9p", "items": [{"variation_id": "BAWC00139", "quantity": 2}],
		"ho_ten": "Nguyễn Giả", "dien_thoai": "0900000111", "dia_chi": "9 Đường Mẫu, Phường Bến Thành", "ngay_nhan": "2026-12-30T14:00",
		"note": "Gọi trước", "nguoi_nhan": {"ho_ten": "Lê Thử", "dien_thoai": "0912000678"},
		"chiec": [{"ma": "BAWC00139", "co": True, "loi_chuc": "HPBD"}, {"ma": "BAWC00139", "co": False}]}
	r, nhan = _tao_don(goc)
	la("kết quả của form", r, {"ok": 1, "form_cho": 1})
	kh = nhan[0][1]
	la("phần khách điền", (kh["ten"], kh["sdt"], kh["dia_chi"], kh["ngay_nhan"], kh["ghi_chu"], kh["nguoi_nhan"]["ho_ten"], kh["tu_lay"]),
		("Nguyễn Giả", "0900000111", "9 Đường Mẫu, Phường Bến Thành", "2026-12-30T14:00", "Gọi trước", "Lê Thử", False))
	la("lời chúc từng chiếc", [c["loi_chuc"] for c in kh["chiec"]], ["HPBD", ""])
	r, nhan = _tao_don(dict(goc, tu_lay=True, dia_chi="", diem_lay_id="B"), diem=({"a": "2 Đường Quầy", "n": "Quầy B"}, None))
	la("tự lấy", (nhan[0][1]["tu_lay"], nhan[0][1]["cua_hang_lay"], nhan[0][1]["dia_chi"]), (True, "CH-B", "2 Đường Quầy"))
	r, nhan = _tao_don(dict(goc, tu_lay=True, dia_chi="", diem_lay_id="X"))
	la("điểm nhận tắt", (r, nhan), ({"ok": 0, "ly_do": "diem_nhan_khong_con"}, []))


@ca("v1139 mã link của bản nháp chưa có mã đơn vẫn đúng dạng link của đơn (trang /don-hang tìm được), tạo một lần rồi giữ")
def _ma_nhap():
	from vagabond import trang_don as TD

	o = {}
	with um.patch.object(frappe.db, "get_value", lambda dt, ten, cot, **k: o.get(cot), create=True), \
			um.patch.object(frappe.db, "set_value", lambda dt, ten, cot, v, **k: o.__setitem__(cot, v), create=True):
		ma = TD.ma_link("HTD-1", "")
		dung("đúng dạng: " + ma, T.ma_hop_le(ma) and ma.startswith("DH-"))
		la("gọi lại giữ nguyên", TD.ma_link("HTD-1", "VGB2712D0001"), ma)
