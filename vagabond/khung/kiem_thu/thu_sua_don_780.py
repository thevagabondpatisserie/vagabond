# -*- coding: utf-8 -*-
"""v780: Sửa đơn đã lên ngay trong Chat tư vấn khách (Loan Anh hỏi, anh Việt chọn 1A, 10/12/2026).

Bấm Sửa đơn trên bảng xem lại đơn: thẻ Tạo đơn mở với dữ liệu của đúng đơn đó, bấm Cập nhật đơn
thì sửa đơn gốc cùng mã. Tổng tăng thì gửi QR phần thiếu, tổng giảm mà khách đã trả dư thì ghi
để kế toán hoàn. Đơn đã gọi xe, đã giao, đã huỷ thì khoá. Ca chốt:
  - phần thuần (sua_don_thuan): lý do khoá, thay đổi cấm, giữ giá cũ, chênh lệch tiền, các dòng
    thay đổi, lịch sử sửa, dòng Update Items, tiền đã trả đơn Pancake, đọc lại đơn Pancake;
  - cửa máy chủ (sua_don) với frappe giả: mở thẻ sửa, khoá theo vận đơn, phiếu đặt đã xuất hoá
    đơn, lệnh sản xuất, công tắc Pancake; cập nhật ERP qua Update Items; cập nhật Pancake rồi
    đọc lại; hai máy sửa cùng lúc; dọn mã QR chờ; tiền đơn Pancake đã sửa;
  - màn hình chạy thật trong node (hanh_vi/sua_don_780.js).

Mọi tên, số điện thoại, địa chỉ, mã đơn trong ca là dữ liệu giả.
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

from vagabond import sua_don_thuan as S  # noqa: E402


def _p(**k):
	p = {"ten": "Chị Thử", "sdt": "0900000001", "ngay": "2026-12-24", "khung_gio": "13h - 15h", "tai_quay": 0,
		"cua_hang": "D1", "dia_chi": "5 Đường Thử", "nguoi_nhan_la_nguoi_dat": 1, "phi_giao": 20000, "giam": 0,
		"thanh_toan": "chuyen_khoan", "sales": "sales@thu", "loi_chuc": "", "ghi_chu": "",
		"mon": [{"ma": "M1", "sl": 2, "ten": "Bánh Thử", "gia": 400000}]}
	p.update(k)
	return p


# ---------------------------------------------------------------- phần thuần


@ca("v780 khoá sửa đơn: chưa lên xong, huỷ, đơn web, đã có vận đơn, phiếu đặt đóng, đã giao, đã xuất hoá đơn, đã có lệnh sản xuất, Pancake qua bước xác nhận")
def _khoa():
	ok = {"trang_thai": "Đã lên đơn", "van_don": ""}
	la("ERP còn sửa được", S.ly_do_khoa("ERP", ok), "")
	la("Pancake Mới, Đã xác nhận sửa được", [S.ly_do_khoa("Pancake", dict(ok, pancake_tt=0)), S.ly_do_khoa("Pancake", dict(ok, pancake_tt="1"))], ["", ""])
	khoa = {
		"nháp": ("ERP", {"trang_thai": "Nháp"}),
		"huỷ": ("ERP", dict(ok, huy=True)),
		"đơn web": ("ERP", dict(ok, don_web=1)),
		"vận đơn": ("ERP", dict(ok, van_don="Đang giao")),
		"phiếu đóng": ("ERP", dict(ok, so_status="Closed")),
		"đã giao một phần": ("ERP", dict(ok, per_delivered=50)),
		"đã xuất hoá đơn": ("ERP", dict(ok, per_billed=100)),
		"lệnh sản xuất": ("ERP", dict(ok, co_san_xuat=True)),
		"Sổ đơn chưa đọc": ("Pancake", ok),
		"Sổ đơn đang gửi": ("Pancake", dict(ok, pancake_tt=2)),
		"sổ đơn đã huỷ": ("Pancake", dict(ok, pancake_tt=6)),
		"Pancake trạng thái lạ": ("Pancake", dict(ok, pancake_tt="x")),
		"Sổ đơn có vận đơn": ("Pancake", dict(ok, pancake_tt=0, van_don="Đã gọi xe")),
	}
	for nhan, (n, tt) in khoa.items():
		dung("khoá: " + nhan, S.ly_do_khoa(n, tt))
	dung("câu vận đơn nêu trạng thái vận đơn", "Đã gọi xe" in S.ly_do_khoa("Pancake", dict(ok, pancake_tt=0, van_don="Đã gọi xe")))


@ca("v780 thay đổi không cho phép: đổi cách thanh toán; đơn ERP đổi giảm giá. Món cũ giữ giá lúc lên đơn, món mới giá hiện hành")
def _cam():
	la("giữ nguyên: được", S.doi_khong_duoc(_p(), _p(ghi_chu="khác"), "ERP"), [])
	la("đổi cách trả: chặn", len(S.doi_khong_duoc(_p(), _p(thanh_toan="tien_mat"), "Pancake")), 1)
	la("ERP đổi giảm giá: chặn", len(S.doi_khong_duoc(_p(), _p(giam=50000), "ERP")), 1)
	la("Pancake đổi giảm giá: được", S.doi_khong_duoc(_p(), _p(giam=50000), "Pancake"), [])
	moi = [{"ma": "M1", "sl": 3, "gia": 450000}, {"ma": "M2", "sl": 1, "gia": 90000}, "rác"]
	la("giữ giá cũ", [(m["ma"], m["gia"]) for m in S.giu_gia_cu(moi, _p()["mon"])], [("M1", 400000), ("M2", 90000)])
	la("giá 0 đã lưu vẫn là 0", S.giu_gia_cu([{"ma": "M1", "sl": 1, "gia": 5}], [{"ma": "M1", "gia": 0}])[0]["gia"], 0)


@ca("v780 tiền sau khi sửa: thu thêm, trả dư, đủ, chưa trả; lệch 1 đồng là đủ; câu cho Sales; gửi QR ngay chỉ đơn chuyển khoản, Pancake chỉ khi chưa trả")
def _tien():
	la("thu thêm", S.chenh_lech(1000000, 820000), {"loai": "thu_them", "so": 180000})
	la("trả dư", S.chenh_lech(600000, 820000), {"loai": "tra_du", "so": 220000})
	la("đủ (lệch 1 đồng)", S.chenh_lech(820001, 820000), {"loai": "du", "so": 0})
	la("chưa trả", S.chenh_lech(820000, 0), {"loai": "chua_tra", "so": 820000})
	dung("trả dư: câu kế toán hoàn, số có dấu chấm", "220.000 đ" in S.cau_tien({"loai": "tra_du", "so": 220000}, "chuyen_khoan") and "kế toán" in S.cau_tien({"loai": "tra_du", "so": 1}, "x"))
	dung("thu thêm ERP: bấm Gửi QR", "Gửi QR" in S.cau_tien({"loai": "thu_them", "so": 1}, "chuyen_khoan", "ERP"))
	dung("thu thêm đơn cũ: kiểm tiền trong sổ đơn trước", "trong sổ đơn" in S.cau_tien({"loai": "thu_them", "so": 1}, "chuyen_khoan", "Pancake"))
	dung("tiền mặt: trả khi nhận", "khi nhận" in S.cau_tien({"loai": "thu_them", "so": 1}, "tien_mat"))
	qr = lambda loai, tt, n: S.goi_qr_ngay({"loai": loai}, tt, n)  # noqa: E731
	la("gửi QR ngay", [qr("thu_them", "chuyen_khoan", "ERP"), qr("chua_tra", "chuyen_khoan", "Pancake"),
		qr("thu_them", "chuyen_khoan", "Pancake"), qr("thu_them", "tien_mat", "ERP"), qr("tra_du", "chuyen_khoan", "ERP"),
		qr("du", "chuyen_khoan", "ERP"), qr("thu_them", "the", "ERP")], [True, True, False, False, False, False, False])


@ca("v780 các dòng thay đổi: thêm, bỏ, đổi số lượng món; ngày, khung giờ, cách nhận, cửa hàng (tên ngắn), địa chỉ, người nhận, phí giao, lời chúc, Sales, thẻ, lý do giảm, phường, VAT; không đổi thì rỗng")
def _thay():
	la("không đổi", S.thay_doi(_p(), _p()), [])
	moi = _p(mon=[{"ma": "M1", "sl": 1, "ten": "Bánh Thử"}, {"ma": "M2", "sl": 2, "ten": "Bánh Mới"}], ngay="2026-12-25",
		khung_gio="15h - 17h", cua_hang="D2", dia_chi="9 Đường Khác", nguoi_nhan_la_nguoi_dat=0, ten_nhan="Anh Nhận",
		sdt_nhan="0900000003", phi_giao=30000, loi_chuc="Mừng Noel")
	la("đủ dòng, tên cửa hàng ngắn", S.thay_doi(_p(), moi, {"D1": "9TCV", "D2": "Q3"}), [
		"Bánh Thử: 2 thành 1", "Thêm Bánh Mới x2", "Ngày nhận: 2026-12-24 thành 2026-12-25", "Khung giờ: 13h - 15h thành 15h - 17h",
		"Cửa hàng: 9TCV thành Q3", "Địa chỉ giao: 5 Đường Thử thành 9 Đường Khác",
		"Người nhận: người đặt thành Anh Nhận 0900000003", "Phí giao: 20.000 đ thành 30.000 đ", "Lời chúc: trống thành Mừng Noel"])
	la("chuyển sang nhận tại quầy: không nêu địa chỉ, phí giao về 0", S.thay_doi(_p(), _p(tai_quay=1)),
		["Cách nhận: Giao tận nơi thành Nhận tại quầy", "Phí giao: 20.000 đ thành 0 đ"])
	la("bỏ món", S.thay_doi(_p(), _p(mon=[])), ["Bỏ Bánh Thử (x2)"])
	la("hai dòng cùng món cộng lại", S.thay_doi(_p(mon=[{"ma": "M1", "sl": 1}, {"ma": "M1", "sl": 1}]), _p()), [])
	# Codex #722: mọi ô còn mở trên thẻ sửa đều được nhận là thay đổi.
	moi = _p(sales="sales2@thu", the=["Quà tặng"], ly_do_giam="Khách quen", phuong="Phường Mới", vat=1, mst="0300000000",
		ten_cty="Công ty Thử", dia_chi_cty="1 Đường Công Ty", email_hd="hd@thu.vn")
	la("ô Sales, thẻ, lý do giảm, phường, VAT", S.thay_doi(_p(), moi, {}, {"sales@thu": "Sales Thử", "sales2@thu": "Sales Hai"}), [
		"Lý do giảm: trống thành Khách quen", "Phường: trống thành Phường Mới", "Sales chốt đơn: Sales Thử thành Sales Hai",
		"Thẻ đơn: trống thành Quà tặng", "Xuất hoá đơn VAT: không thành có", "Mã số thuế: trống thành 0300000000",
		"Tên công ty: trống thành Công ty Thử", "Địa chỉ công ty: trống thành 1 Đường Công Ty", "Email nhận hoá đơn: trống thành hd@thu.vn"])
	la("chỉ đổi mã số thuế khi đã có VAT", S.thay_doi(_p(vat=1, mst="0300000000"), _p(vat=1, mst="0300000001")),
		["Mã số thuế: 0300000000 thành 0300000001"])


@ca("v780 lịch sử sửa giữ 20 lần gần nhất; dòng Update Items ghép đúng dòng cũ cùng món, dòng bỏ không gửi, dòng mới thêm")
def _ls_dong():
	p = {"sua": [{"luc": str(i)} for i in range(25)]}
	m = S.ghi_lich_su(_p(), p, "2026-12-10 23:00:00", "sales@thu", 820000, 1000000)
	la("tối đa 20, lần mới cuối", [len(m["sua"]), m["sua"][-1]], [20, {"luc": "2026-12-10 23:00:00", "boi": "sales@thu", "tong_cu": 820000, "tong_moi": 1000000}])
	cu = [{"name": "r1", "item_code": "M1"}, {"name": "r2", "item_code": "M2"}, {"name": "r3", "item_code": "M1"}, {"name": "r4", "item_code": "PHI"}]
	moi = [{"item_code": "M1", "qty": 3, "rate": 400000, "delivery_date": "2026-12-24"},
		{"item_code": "M1", "qty": 1, "rate": 400000, "delivery_date": "2026-12-24"},
		{"item_code": "M9", "qty": 1, "rate": 50000, "delivery_date": "2026-12-24"},
		{"item_code": "PHI", "qty": 1, "rate": 30000, "delivery_date": "2026-12-24"}]
	r = S.dong_cap_nhat(moi, cu)
	la("ghép docname", [x.get("docname") for x in r], ["r1", "r3", None, "r4"])
	dung("M2 không gửi (ERPNext xoá dòng)", all(x["item_code"] != "M2" for x in r))
	dung("mỗi dòng có hệ số quy đổi 1", all(x["conversion_factor"] == 1 for x in r))


@ca("v780 Pancake: tiền đã trả cộng mã đã trả và mã sao kê đã khớp; thân sửa bỏ trạng thái và mã cửa hàng; đọc lại so món và số lượng gộp theo món")
def _pancake_thuan():
	yc = [{"name": "Y1", "so_tien": 820000, "tinh_trang": "Da thanh toan"}, {"name": "Y2", "so_tien": 180000, "tinh_trang": "Cho thanh toan"},
		{"name": "Y3", "so_tien": 999, "tinh_trang": "Cho thanh toan"}]
	la("đã trả", S.da_tra_pancake(yc, ["Y2"]), 1000000)
	la("thân sửa", S.than_sua_pancake({"status": 0, "shop_id": 1, "items": [], "note": "x"}), {"items": [], "note": "x"})
	hang = [{"variation_id": "u1", "quantity": 2}, {"variation_id": "u2", "quantity": 1}]
	dung("khớp (khác thứ tự, tách dòng)", S.khop_pancake({"items": [{"variation_id": "u2", "quantity": 1}, {"variation_id": "u1", "quantity": 1},
		{"variation_id": "u1", "quantity": 1}]}, hang))
	dung("khớp theo variation_info", S.khop_pancake({"items": [{"variation_info": {"id": "u1"}, "quantity": 2},
		{"variation_info": {"id": "u2"}, "quantity": 1}]}, hang))
	mua = [{"variation_id": "u1", "quantity": 2}, {"variation_id": "u2", "quantity": 1}]
	dung("v1161 quà máy thêm, trùng mã món mua hay không: vẫn khớp", all(S.khop_pancake({"items": mua + [{"variation_id": v, "quantity": 1, "qua_cho": "KM"}]}, hang) for v in ("u1", "k9")))
	dung("món lạ không phải quà: không", not S.khop_pancake({"items": mua + [{"variation_id": "k9", "quantity": 1}]}, hang))
	dung("quà không bù cho món mua thiếu", not S.khop_pancake({"items": [mua[0], {"variation_id": "u2", "quantity": 1, "qua_cho": "KM"}]}, hang))
	dung("sai số lượng: không", not S.khop_pancake({"items": [{"variation_id": "u1", "quantity": 1}, {"variation_id": "u2", "quantity": 1}]}, hang))
	dung("không đọc được: không", not S.khop_pancake(None, hang))
	dung("đơn rỗng: không", not S.khop_pancake({"items": []}, hang))
	body = {"items": hang, "note": "Ghi chú", "shipping_fee": 30000, "shipping_address": {"address": "9 Đường Khác", "phone_number": "0900000001"},
		"bill_full_name": "Chị Thử"}
	ve = json.loads(json.dumps(body))
	ve["shipping_address"]["phone_number"] = "+84900000001"
	ve["note"] = " Ghi  chú "
	la("Sổ đơn nhận đủ (số điện thoại +84, khoảng trắng khác): không lệch", S.lech_pancake(200, ve, body, hang), [])
	la("Sổ đơn trả 422 dù đơn đọc về trùng: lệch", len(S.lech_pancake(422, ve, body, hang)), 1)
	la("mất mạng: lệch", S.lech_pancake(0, ve, body, hang), ["Sổ đơn trả mã mạng"])
	la("thiếu ô bắt buộc", S.lech_pancake(200, {k: v for k, v in ve.items() if k != "note"}, body, hang), ["note"])
	la("tên người đặt khác", S.lech_pancake(200, dict(ve, bill_full_name="Khác"), body, hang), ["bill_full_name"])
	la("Sổ đơn không trả ô không bắt buộc: bỏ qua", S.lech_pancake(200, {k: v for k, v in ve.items() if k != "bill_full_name"}, body, hang), [])


# ---------------------------------------------------------------- cửa máy chủ, frappe giả


class _Don(Doi):
	def as_dict(self):
		return dict(self)

	def get(self, k, d=None):
		return dict.get(self, k, d)

	def update(self, x):
		dict.update(self, x)

	def save(self, **k):
		self["_luu"] = self.get("_luu", 0) + 1
		self["modified"] = "2026-12-10 23:59:00"


class _Kho:
	def __init__(self, don, so=None, van_don="", wo=False, cong_tac=1, yc=None, khop=()):
		self.don, self.so, self.van_don, self.wo, self.cong_tac = don, so or {}, van_don, wo, cong_tac
		self.yc = yc or []
		self.khop = set(khop)
		self.ghi, self.noi_bo, self.binh, self.sql_ghi = [], [], [], []

	def sql(self, q, a=None, **k):
		if "tabSingles" in q:
			return [(str(self.cong_tac),)]
		if "for update" in q and "Vagabond Don Hop Thu" in q:
			return [(self.don.name,)]
		if "tabVan Don" in q:
			return [(self.van_don,)] if self.van_don else []
		if q.strip().startswith("update"):
			self.sql_ghi.append((q, a))
			return []
		raise AssertionError("câu lạ " + q)

	def get_value(self, dt, name, f=None, as_dict=False, **k):
		if dt == "Sales Order":
			return Doi(self.so)
		if dt == "User":
			return "Sales Thử"
		return None

	def exists(self, dt, f=None):
		if dt == "Work Order":
			return self.wo
		return dt == "Vagabond Don Hop Thu" and f == self.don.name

	def set_value(self, dt, name, k, v=None, **kw):
		self.ghi.append((dt, name, k if isinstance(k, dict) else {k: v}))
		for y in self.yc:
			if dt == "Vagabond Yeu Cau TT" and y["name"] == name:
				y.update(k if isinstance(k, dict) else {k: v})

	def get_all(self, dt, filters=None, **k):
		assert dt == "Vagabond Yeu Cau TT", dt
		tt = (filters or {}).get("tinh_trang")
		ra = [Doi(y) for y in self.yc if y["ma_don"] == filters["ma_don"]]
		if isinstance(tt, str):
			ra = [y for y in ra if y["tinh_trang"] == tt]
		elif tt:
			ra = [y for y in ra if y["tinh_trang"] != tt[1]]
		return ra


class _Phieu:
	"""Phiếu đặt giả: thuộc tính thường (Doi không có .items vì trùng hàm của dict)."""

	def __init__(self, **k):
		self._cmt, self._sau = [], {}
		self.__dict__.update(k)

	def add_comment(self, loai, chu):
		self._cmt.append(chu)

	def reload(self):
		self.__dict__.update(self._sau)


def _don(phieu="SO-1", tong=820000, p=None, **k):
	x = _Don(name="DHT-1", ma_don="VGB2612D0001", phieu_dat=phieu, don_pancake="" if phieu else "90001", tong=tong,
		trang_thai="Đã lên đơn", hoi_thoai="HT-1", modified="2026-12-10 22:00:00", du_lieu=json.dumps(p or _p()))
	x.update(k)
	return x


def _chay(kho, ham, *a, da_tra=0, khoa_pc=None, doc_pc=None, cap_erp=None, cap_pc=None, **kw):
	from vagabond import hop_thu_don as D
	from vagabond import hop_thu_khach as hk
	from vagabond import sua_don as sd

	def sach(du_lieu, *_a):
		p = json.loads(du_lieu) if isinstance(du_lieu, str) else dict(du_lieu)
		for o, v in (("phi_giao", 0), ("mien_phi", 0), ("giam", 0)):
			p.setdefault(o, v)
		for m in p.get("mon") or []:
			m.setdefault("gia", {"M1": 450000, "M2": 90000}.get(m["ma"], 1000))
			m.setdefault("ten", "Tên " + m["ma"])
		return p, []

	def get_doc(dt, name=None):
		if dt == "Sales Order":
			return kho.phieu
		return kho.don

	va = [um.patch.object(frappe.db, "sql", kho.sql), um.patch.object(frappe.db, "get_value", kho.get_value),
		um.patch.object(frappe.db, "exists", kho.exists), um.patch.object(frappe.db, "set_value", kho.set_value),
		um.patch.object(frappe, "get_all", kho.get_all), um.patch.object(frappe, "get_doc", get_doc),
		um.patch.object(hk, "_kiem", lambda *a, **k: None),
		um.patch.object(hk, "ds_sales", lambda: [{"ma": "sales@thu", "ten": "Sales Thử"}, {"ma": "sales2@thu", "ten": "Sales Hai"}]),
		um.patch.object(D, "_sach", sach), um.patch.object(D, "_gia_mon", lambda ds: {m: {"ten": "Tên " + m, "gia": 1000, "anh": ""} for m in ds}),
		um.patch.object(D, "_the_tao_don", lambda ht: {"ht": {"name": ht}, "p": {}, "ma": "", "da_len": [{"name": "DHT-1"}], "cua_hang": []}),
		um.patch.object(D, "_ten_cua_hang", lambda: {"D1": "9TCV"}),
		um.patch.object(D, "_ghi_noi_bo", lambda ht, chu: kho.noi_bo.append((ht, chu))),
		um.patch.object(D, "_sao_ke_khop", lambda y: "BT-1" if y.get("name") in kho.khop else None),
		um.patch.object(sd, "_doc_pancake", lambda d: doc_pc), um.patch.object(sd.cua_don, "qua", lambda m: m), um.patch.object(sd.cua_don, "doc_pancake", lambda: True),
		um.patch.object(sd, "now_datetime", lambda: datetime.datetime(2026, 12, 10, 23, 0)),
		um.patch.object(sd, "get_datetime", lambda v: v)]
	if da_tra is not None:
		va.append(um.patch.object(sd, "_da_tra", lambda d, p, n: da_tra))
	if cap_erp:
		va.append(um.patch.object(sd, "_cap_nhat_erp", cap_erp))
	if cap_pc:
		va.append(um.patch.object(sd, "_cap_nhat_pancake", cap_pc))
	for v in va:
		v.start()
	try:
		return ham(*a, **kw)
	finally:
		for v in reversed(va):
			v.stop()


def _loi(kho, ham, *a, **kw):
	try:
		_chay(kho, ham, *a, **kw)
	except frappe.ValidationError as e:
		return str(e)
	return None


SO_OK = {"docstatus": 1, "status": "To Deliver and Bill", "per_delivered": 0, "per_billed": 0}


@ca("v780 mở thẻ Sửa đơn: dữ liệu đúng đơn đã lên, giá lúc lên đơn, phiên bản; đơn ERP giữ giảm giá; khoá khi có vận đơn, đã xuất hoá đơn, có lệnh sản xuất, huỷ; Pancake tắt công tắc hay đã qua xác nhận thì báo")
def _mo():
	from vagabond import sua_don as sd

	kho = _Kho(_don(), SO_OK)
	kq = _chay(kho, sd.mo_sua_don, "DHT-1")
	la("chế độ sửa", kq["sua"], {"ma": "DHT-1", "ma_don": "VGB2612D0001", "nguon": "ERP", "tong_cu": 820000,
		"phien_ban": "2026-12-10 22:00:00", "giu_giam": 1, "trong_erp": 1, "tam": 0, "tt_cu": "chuyen_khoan"})
	la("giá đã lưu, không theo bảng giá", kq["p"]["mon"][0]["gia"], 400000)
	la("tổng của thẻ", kq["tong"]["tong"], 820000)
	la("thẻ không mang mã nháp", [kq["ma"], kq["trang_thai"]], ["", "Nháp"])
	dung("vận đơn khoá", "vận đơn" in (_loi(_Kho(_don(), SO_OK, van_don="Đã gọi xe"), sd.mo_sua_don, "DHT-1") or ""))
	dung("đã xuất hoá đơn khoá", "hoá đơn" in (_loi(_Kho(_don(), dict(SO_OK, per_billed=100)), sd.mo_sua_don, "DHT-1") or ""))
	dung("lệnh sản xuất khoá", "sản xuất" in (_loi(_Kho(_don(), SO_OK, wo=True), sd.mo_sua_don, "DHT-1") or ""))
	dung("phiếu huỷ khoá", "huỷ" in (_loi(_Kho(_don(), dict(SO_OK, docstatus=2)), sd.mo_sua_don, "DHT-1") or ""))
	dung("đơn web khoá", "form web" in (_loi(_Kho(_don(p=_p(don_web=1)), SO_OK), sd.mo_sua_don, "DHT-1") or ""))
	pc = _don(phieu="")
	dung("đơn cũ không có trong sổ: nói rõ không sửa được", "không có trong sổ đơn" in (_loi(_Kho(pc, cong_tac=0), sd.mo_sua_don, "DHT-1",
		doc_pc={"status": 0}) or ""))
	dung("sổ đơn đã gửi hàng: khoá", "qua bước xác nhận" in (_loi(_Kho(pc), sd.mo_sua_don, "DHT-1", doc_pc={"status": 2}) or ""))
	dung("Pancake huỷ: khoá", _loi(_Kho(pc), sd.mo_sua_don, "DHT-1", doc_pc={"status": 6}))
	kq = _chay(_Kho(pc), sd.mo_sua_don, "DHT-1", doc_pc={"status": 1})
	la("Pancake bật, Đã xác nhận: mở được, không giữ giảm", [kq["sua"]["nguon"], kq["sua"]["giu_giam"]], ["Pancake", 0])


@ca("v780 Cập nhật đơn ERP: kiểm lại khoá dưới khoá, hai máy sửa cùng lúc dừng, cấm đổi cách trả, không đổi thì không ghi; sửa được thì lưu tổng, lịch sử, dòng nội bộ; ERP không huỷ mã QR chờ")
def _cap_erp():
	from vagabond import sua_don as sd

	moi = _p(mon=[{"ma": "M1", "sl": 2}, {"ma": "M2", "sl": 2}])
	goi = []

	def cap(d, p):
		goi.append([(m["ma"], m["sl"], m["gia"]) for m in p["mon"]])
		return 1000000

	kho = _Kho(_don(), SO_OK, yc=[{"name": "Y1", "ma_don": "VGB2612D0001", "tinh_trang": "Cho thanh toan", "so_tien": 820000}])
	kq = _chay(kho, sd.cap_nhat_don, "DHT-1", json.dumps(moi), "2026-12-10 22:00:00", da_tra=820000, cap_erp=cap)
	la("gửi Update Items: món cũ giữ giá lúc lên đơn, món mới giá hiện hành", goi, [[("M1", 2, 400000), ("M2", 2, 90000)]])
	la("trả về", [kq["ok"], kq["tong"], kq["tong_cu"], kq["chenh"], kq["gui_qr"]], [1, 1000000, 820000, {"loai": "thu_them", "so": 180000}, 1])
	p = json.loads(kho.don.du_lieu)
	la("đơn lưu tổng mới, lịch sử một lần", [kho.don.tong, len(p["sua"]), p["sua"][0]["tong_moi"], kho.don["_luu"]], [1000000, 1, 1000000, 1])
	dung("dòng nội bộ nêu món thêm và số còn thiếu", kho.noi_bo and "Thêm Tên M2 x2" in kho.noi_bo[0][1] and "180.000 đ" in kho.noi_bo[0][1])
	la("ERP: không đụng mã QR chờ", [kho.yc[0]["tinh_trang"], kho.sql_ghi], ["Cho thanh toan", []])
	# Hai máy: phiên bản mở thẻ khác bản đang lưu thì dừng, không gọi Update Items.
	goi.clear()
	dung("phiên bản cũ: dừng", "máy khác" in (_loi(_Kho(_don(), SO_OK), sd.cap_nhat_don, "DHT-1", json.dumps(moi), "2026-12-10 21:00:00",
		cap_erp=cap) or ""))
	la("không gọi Update Items", goi, [])
	dung("có vận đơn lúc bấm (sau khi mở thẻ): dừng", "vận đơn" in (_loi(_Kho(_don(), SO_OK, van_don="Đang giao"), sd.cap_nhat_don, "DHT-1",
		json.dumps(moi), "2026-12-10 22:00:00", cap_erp=cap) or ""))
	dung("đổi cách trả: dừng", "cách thanh toán" in (_loi(_Kho(_don(), SO_OK), sd.cap_nhat_don, "DHT-1",
		json.dumps(_p(thanh_toan="tien_mat")), "", cap_erp=cap) or ""))
	dung("ERP đổi giảm: dừng", "giảm giá" in (_loi(_Kho(_don(), SO_OK), sd.cap_nhat_don, "DHT-1", json.dumps(_p(giam=10000)), "", cap_erp=cap) or ""))
	la("không gọi Update Items khi dừng", goi, [])
	kho = _Kho(_don(), SO_OK)
	kq = _chay(kho, sd.cap_nhat_don, "DHT-1", json.dumps(_p()), "", cap_erp=cap)
	la("không đổi gì: không ghi", [kq.get("khong_doi"), goi, kho.don.get("_luu"), kho.noi_bo], [1, [], None, []])


@ca("v780 Cập nhật đơn ERP giảm tổng mà khách đã trả: ghi trả dư lên phiếu đặt cho kế toán hoàn, không mời gửi QR")
def _tra_du():
	from vagabond import sua_don as sd

	kho = _Kho(_don(), SO_OK)
	kho.phieu = _Phieu(name="SO-1")
	kq = _chay(kho, sd.cap_nhat_don, "DHT-1", json.dumps(_p(mon=[{"ma": "M1", "sl": 1}])), "", da_tra=820000,
		cap_erp=lambda d, p: 420000)
	la("trả dư", [kq["chenh"], kq["gui_qr"]], [{"loai": "tra_du", "so": 400000}, 0])
	dung("bình luận phiếu đặt cho kế toán", kho.phieu._cmt and "400.000 đ" in kho.phieu._cmt[0] and "Kế toán hoàn" in kho.phieu._cmt[0])
	dung("dòng nội bộ nói kế toán hoàn", "kế toán hoàn" in kho.noi_bo[0][1])


@ca("v780 Update Items thật của ERPNext được gọi đúng: dòng ghép docname, ngày nhận, ô đầu phiếu; tổng phiếu lệch tổng thẻ thì dừng")
def _erp_that():
	from vagabond import sua_don as sd

	goi = {}

	def ucqr(dt, trans, name):
		goi["ucqr"] = (dt, json.loads(trans), name)

	ac = types.ModuleType("erpnext.controllers.accounts_controller")
	ac.update_child_qty_rate = ucqr
	mods = {"erpnext": types.ModuleType("erpnext"), "erpnext.controllers": types.ModuleType("erpnext.controllers"),
		"erpnext.controllers.accounts_controller": ac}
	# ban_hang kéo requests ở đầu tệp (CI không có): thay bằng mô đun giả chỉ có món phí giao.
	import vagabond

	ban_hang = types.ModuleType("vagabond.ban_hang")
	ban_hang._item_phi_giao = lambda: "PHI"
	mods["vagabond.ban_hang"] = ban_hang

	def chay(tong_sau):
		kho = _Kho(_don(), SO_OK)
		kho.phieu = _Phieu(name="SO-1", items=[Doi(name="r1", item_code="M1"), Doi(name="r2", item_code="PHI")],
			rounded_total=0, grand_total=0, _sau={"rounded_total": tong_sau})
		goi.clear()
		from vagabond import thu_tien

		class _Quyen:
			def __enter__(self):
				goi["quyen"] = 1

			def __exit__(self, *a):
				return False

		with um.patch.dict(sys.modules, mods), um.patch.object(vagabond, "ban_hang", ban_hang, create=True), \
			um.patch.object(thu_tien, "nang_quyen_lap_phieu", _Quyen):
			def lam():
				return sd._cap_nhat_erp(kho.don, _p(mon=[{"ma": "M1", "sl": 3, "gia": 400000, "ten": "Bánh Thử"}], ngay="2026-12-25",
					khung_gio="9h - 11h", cua_hang="d2", loi_chuc="Chúc mừng"))
			try:
				return kho, _chay(kho, lam), None
			except frappe.ValidationError as e:
				return kho, None, str(e)

	kho, tong, loi = chay(1220000)
	la("tổng, chạy dưới quyền lập phiếu", [tong, loi, goi.get("quyen")], [1220000, None, 1])
	dt, dong, ten = goi["ucqr"]
	la("Update Items", [dt, ten, [(x["item_code"], x["qty"], x["rate"], x.get("docname"), x["delivery_date"]) for x in dong]],
		["Sales Order", "SO-1", [("M1", 3, 400000, "r1", "2026-12-25"), ("PHI", 1, 20000, "r2", "2026-12-25")]])
	o = [g for g in kho.ghi if g[0] == "Sales Order"][0][2]
	la("ô đầu phiếu", [o["delivery_date"], o["vgb_cht_diem"], o["vgb_cht_khung"], o["vgb_cht_loi_chuc"], o["vgb_cht_tai_quay"]],
		["2026-12-25", "D2", "9h - 11h", "Chúc mừng", 0])
	dung("bình luận Sửa đơn trên phiếu", "Sửa đơn từ Chat tư vấn" in kho.phieu._cmt[0])
	kho, tong, loi = chay(999000)
	dung("tổng lệch: dừng", loi and "khác tổng trên thẻ" in loi)


@ca("v780 Cập nhật đơn: gửi thân không trạng thái, đọc lại đúng món và mọi ô vừa gửi (địa chỉ, phí, ghi chú) mới lưu, sổ đơn trả lỗi thì dừng; đọc lại sai thì báo kiểm trong sổ đơn và giữ bản cũ; mã QR chờ: sao kê đã khớp thành Đã thanh toán, còn lại huỷ")
def _cap_pc():
	from vagabond import sua_don as sd

	gui = []
	ma = [200]
	mods = {"vagabond.don_hang": types.SimpleNamespace(_uuid_tu_ma=lambda c, k, ma, don=None: "u-" + ma, _ngay_pancake=lambda m: "2026-12-24T06:00",
		_gan_giam_pancake=lambda *a: [])}
	req = types.SimpleNamespace(put=lambda url, params=None, json=None, timeout=None: gui.append((url, json)) or types.SimpleNamespace(status_code=ma[0]))

	def vong(**doi):
		"""Pancake nhận đủ bản sửa: đơn đọc về mang đúng các ô vừa gửi, trừ ô ghi trong doi."""
		def doc(c, k, x):
			b = json.loads(json.dumps(gui[-1][1])) if gui else {}
			b["status"] = 1
			for khoa, v in doi.items():
				if "." in khoa:
					a, z = khoa.split(".")
					b[a][z] = v
				elif v is None:
					b.pop(khoa, None)
				else:
					b[khoa] = v
			return b
		return doc

	def chay(doc_ve, kho, http=200, sua=None):
		from vagabond import lib, pickup, tang_qua_don

		gui.clear()
		ma[0] = http
		with um.patch.dict(sys.modules, dict(mods, requests=req)), \
			um.patch.object(lib, "cfg", lambda: Doi(pancake_shop_id="1001", get=lambda k: None)), \
			um.patch.object(lib, "key", lambda c, k: "k"), um.patch.object(pickup, "ds", lambda: [{"ma": "D1"}]), \
			um.patch.object(tang_qua_don, "_doc_don_pancake", doc_ve), \
			um.patch.object(tang_qua_don, "la_don_huy", lambda o: False):
			try:
				return _chay(kho, sd.cap_nhat_don, "DHT-1", json.dumps(sua or _p(mon=[{"ma": "M1", "sl": 3}])), "", da_tra=None,
					doc_pc={"status": 1}), None
			except frappe.ValidationError as e:
				return None, str(e)

	yc = lambda: [{"name": "Y1", "ma_don": "VGB2612D0001", "tinh_trang": "Da thanh toan", "so_tien": 820000},  # noqa: E731
		{"name": "Y2", "ma_don": "VGB2612D0001", "tinh_trang": "Cho thanh toan", "so_tien": 400000},
		{"name": "Y3", "ma_don": "VGB2612D0001", "tinh_trang": "Cho thanh toan", "so_tien": 820000}]
	kho = _Kho(_don(phieu=""), yc=yc(), khop=["Y2"])
	kq, loi = chay(vong(), kho)
	la("được", [loi, kq["tong"], kq["chenh"]], [None, 1220000, {"loai": "du", "so": 0}])
	la("PUT đúng đơn, không trạng thái", [gui[0][0].endswith("/shops/1001/orders/90001"), "status" in gui[0][1], "shop_id" in gui[0][1]], [True, False, False])
	la("mã QR chờ", {y["name"]: y["tinh_trang"] for y in kho.yc}, {"Y1": "Da thanh toan", "Y2": "Da thanh toan", "Y3": "Da huy"})
	kho = _Kho(_don(phieu=""), yc=yc())
	kq, loi = chay(vong(items=[{"variation_id": "u-M1", "quantity": 2}]), kho)
	dung("đọc lại sai món: báo kiểm trong sổ đơn", loi and "Chưa chắc sổ đơn" in loi)
	la("giữ bản cũ, không đụng mã QR", [kho.don.get("_luu"), kho.yc[2]["tinh_trang"], kho.noi_bo], [None, "Cho thanh toan", []])
	# Codex #722: chỉ đổi địa chỉ, phí giao: đơn cũ đọc về vẫn đúng món nên phải so cả các ô vừa sửa.
	chi_dc = _p(dia_chi="9 Đường Khác", phi_giao=30000)
	for nhan, doc in (("địa chỉ cũ", vong(**{"shipping_address.address": "5 Đường Thử"})), ("phí giao cũ", vong(shipping_fee=20000)),
			("ghi chú cũ", vong(note="ghi chú cũ")), ("Sổ đơn không trả ô địa chỉ", vong(shipping_address={}))):
		kho = _Kho(_don(phieu=""), yc=yc())
		kq, loi = chay(doc, kho, sua=chi_dc)
		la("chỉ đổi địa chỉ, phí; đọc về " + nhan + ": dừng, giữ bản cũ", [bool(loi and "Chưa chắc sổ đơn" in loi), kho.don.get("_luu"), kho.yc[2]["tinh_trang"]],
			[True, None, "Cho thanh toan"])
	kho = _Kho(_don(phieu=""), yc=yc())
	kq, loi = chay(vong(), kho, http=422, sua=chi_dc)
	la("Sổ đơn từ chối (422) dù đơn đọc về trùng: dừng", [bool(loi and "Sổ đơn trả lỗi" in loi), kho.don.get("_luu")], [True, None])
	kho = _Kho(_don(phieu=""), yc=yc())
	kq, loi = chay(vong(), kho, sua=chi_dc)
	la("chỉ đổi địa chỉ, phí; sổ đơn nhận đủ: được", [loi, kho.don.get("_luu")], [None, 1])
	kho = _Kho(_don(phieu=""), yc=[{"name": "Y1", "ma_don": "VGB2612D0001", "tinh_trang": "Da thanh toan", "so_tien": 820000}])
	kq, loi = chay(vong(), kho)
	la("Pancake khách đã trả một phần: không mời gửi QR tự động", [kq["chenh"]["loai"], kq["gui_qr"]], ["thu_them", 0])
	dung("câu nhắc kiểm tiền trong sổ đơn", "trong sổ đơn" in kq["loi_nhan"])


@ca("v780 tiền đơn đặt đã sửa tăng tổng: mã cũ đã trả chưa đủ thì còn Chờ khách trả; trả thêm mã mới đủ tổng thì Đã trả tiền")
def _tien_sua():
	from vagabond import hop_thu_don as D

	p = json.dumps({"thanh_toan": "chuyen_khoan", "mon": [{"ma": "M1", "sl": 1}], "sua": [{"luc": "x"}]})
	x = Doi(name="D1", ma_don="90001", tong=1000000, link_tt="/tt", phieu_dat="", du_lieu=p, _p=json.loads(p))
	def chay(yc, khop):
		with um.patch.object(frappe, "get_all", lambda dt, **k: [Doi(y) for y in yc]), \
			um.patch.object(D, "_sao_ke_khop", lambda y: "BT-1" if y.name in khop else None):
			return D.tien_cac_don([x])["D1"]["ma"]
	la("mã cũ đã trả 820k, tổng mới 1 triệu", chay([{"name": "Y1", "ma_don": "90001", "so_tien": 820000, "tinh_trang": "Da thanh toan"}], []), "cho_tra")
	la("thêm mã 180k sao kê khớp", chay([{"name": "Y1", "ma_don": "90001", "so_tien": 820000, "tinh_trang": "Da thanh toan"},
		{"name": "Y2", "ma_don": "90001", "so_tien": 180000, "tinh_trang": "Cho thanh toan"}], ["Y2"]), "da_tra")


@ca("v780 thẻ Sửa đơn tính tổng (xem_tong có ma_sua) giữ giá lúc lên đơn, cùng số với xem_sua; thẻ thường vẫn giá niêm yết")
def _tong_sua():
	from vagabond import hop_thu_don as D
	from vagabond import sua_don as sd

	kho = _Kho(_don(), SO_OK)
	gui = json.dumps(_p(mon=[{"ma": "M1", "sl": 2}]))
	sua = _chay(kho, D.xem_tong, gui, "DHT-1")
	xem = _chay(kho, sd.xem_sua, "DHT-1", gui)
	thuong = _chay(kho, D.xem_tong, gui)
	la("tổng thẻ sửa = tổng xem trước (giá cũ 400.000)", [sua["tong"]["tong"], xem["tong_moi"]], [820000, 820000])
	la("thẻ thường theo giá niêm yết (450.000)", thuong["tong"]["tong"], 920000)


@ca("v780 cửa Sửa đơn có trong cửa ngõ, cập nhật và xem trước chỉ nhận POST")
def _cua():
	from vagabond import sua_don as sd

	la("POST", [getattr(sd.cap_nhat_don, "__vgb_methods__", None), getattr(sd.xem_sua, "__vgb_methods__", None)], [["POST"], ["POST"]])


@ca("v780 màn hình chạy thật trong node: nút Sửa đơn trên bảng xem lại, thẻ chế độ sửa (dải Đang sửa, không Điền từ chat, khoá cách trả, giữ giảm ERP, nút Cập nhật đơn), Cập nhật đơn xem trước rồi gửi, mời gửi QR khi máy chủ báo")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "sua_don_780.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", [r.returncode, r.stderr.decode("utf-8")[-400:]], [0, ""])
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("bảng xem lại: nút Sửa đơn khi sửa được, không có khi không", k.get("nut_sua"), {"co": 1, "khong": 0, "bam_goi": "DHT-A"})
	la("thẻ thường gọi xem_tong không mã sửa, thẻ sửa gọi kèm mã đơn đang sửa (giữ giá cũ)", k.get("tong_sua"), 1)
	la("thẻ chế độ sửa", k.get("the_sua"), {"dai": 1, "dien_ai": 0, "da_len": 0, "chip_tra_khoa": 1, "giam_khoa": 1,
		"nut": ["Huỷ đơn", "Bỏ sửa", "Cập nhật đơn"], "goi_mo": "mo_sua_don"})
	la("Cập nhật đơn: xem trước, xác nhận, gửi phiên bản, mời QR chỉ khi máy chủ báo gửi", k.get("cap_nhat"), {"goi": ["xem_sua", "cap_nhat_don"],
		"phien_ban": "2026-12-10 22:00:00", "xac_nhan": 1, "qr": 1, "khong_qr": 1})
	la("Cập nhật đơn: máy chủ báo lỗi thì không gửi", k.get("cap_nhat_loi"), {"goi": ["xem_sua"], "toast": 1})
	la("mở sửa bị khoá: báo và mở thẻ thường", k.get("mo_khoa"), {"goi": ["mo_sua_don", "mo_tao_don"], "toast": 1, "dai": 0})
