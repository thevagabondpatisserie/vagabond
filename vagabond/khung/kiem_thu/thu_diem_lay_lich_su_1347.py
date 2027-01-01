# -*- coding: utf-8 -*-
"""v1357 (Loan Anh báo 01/01/2027): thẻ đơn ghi cửa hàng cũ sau khi khách đổi nơi lấy bánh; từng khoản khách trả kèm ngày giờ.
Dữ liệu giả, không đụng site."""

from vagabond import don_erp_thuan as E
from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, la

DS = [{"ma": "SALES", "ten": "Tiệm Giả Một", "ten_ngan": "Bếp Giả", "dia_chi": "11/1 Đường Giả, Quận A"},
	{"ma": "TCV", "ten": "Tiệm Giả Hai", "ten_ngan": "Quầy Giả", "dia_chi": "22 Đường Mẫu, Quận B"}]
LAY = {"cach_nhan": "Tự lấy", "trang_thai": "Chờ khách lấy", "diem_pickup": "TCV", "dia_chi": "22 Đường Mẫu, Phường B", "ghi_chu": ""}


@ca("v1357 khách đặt web rồi đổi cửa hàng lấy: dòng đơn theo đơn mới nhất; đơn giao tận nơi giữ điểm đã cài")
def _gop():
	def gop(tu_lay, diem_vd):
		goc = t.dong("web", "W1", "2027-01-02", "Khách Giả", [], diem="TCV", tu_lay=tu_lay, pancake_id="VGB2701E0001")
		vd = t.dong("tay", "W1", "2027-01-02", "Khách Giả", [], diem=diem_vd, tu_lay=tu_lay, pancake_id="VGB2701E0001")
		vd["vdo"] = {"name": "VD1", "trang_thai": "Chờ giao"}
		return t.gop_van_don([goc], [{"name": "VD1", "pancake_id": "VGB2701E0001", "trang_thai": "Chờ giao", "tien_thu_ho": 0, "dong": vd}])[0]["diem"]

	la("tự lấy đổi nơi, tự lấy chưa rõ nơi mới, giao", [gop(1, "SALES"), gop(1, ""), gop(0, "SALES")], ["SALES", "TCV", "TCV"])


@ca("v1357 điểm ghi trên đơn và điểm đã phân công: ghi chú trước, địa chỉ sau; lệch thì báo, khớp hay chưa phân công thì không")
def _lech():
	la("ghi chú thắng địa chỉ", t.diem_cua_don(dict(LAY, ghi_chu="Nhận tại quầy: Bếp Giả"), DS), "SALES")
	la("khớp, lệch, chưa phân công, đơn giao", [t.lech_diem(x, DS) for x in (LAY, dict(LAY, dia_chi="11/1 Đường Giả, P. C"), dict(LAY, diem_pickup="", dia_chi="11/1 Đường Giả"),
		dict(LAY, cach_nhan="Giao tận nơi", ghi_chu="Cửa hàng làm và giao: Bếp Giả"))], ["", "SALES", "", ""])


@ca("v1357 đổi cửa hàng sau khi phân công thì điểm đi theo; đang chở, Sales cố ý chọn nơi khác, đổi sang giao thì KHÔNG tự đổi")
def _theo():
	moi = {"dia_chi": "11/1 Đường Giả, Phường C"}
	la("đi theo", t.theo_diem_lay(LAY, moi, DS), {"diem_pickup": "SALES"})
	la("không đổi gì", t.theo_diem_lay(LAY, {"dia_chi": LAY["dia_chi"]}, DS), {})
	for ten, cu, m in (("đang chở", dict(LAY, shipper="a@vi-du.test"), moi), ("đã đặt xe", dict(LAY, booking_id="X"), moi), ("đang giao", dict(LAY, trang_thai="Đang giao"), moi),
			("cố ý chọn nơi khác", dict(LAY, diem_pickup="KHAC"), moi), ("chưa phân công", dict(LAY, diem_pickup=""), moi),
			("sang giao tận nơi", LAY, {"cach_nhan": "Giao tận nơi", "diem_pickup": "", "dia_chi": "3 Đường Khách"}), ("địa chỉ lạ", LAY, {"dia_chi": "99 Đường Lạ"})):
		la(ten, t.theo_diem_lay(cu, m, DS), {})


def _rut(ds):
	return [(x["cach"], x["tien"], x["luc"]) for x in ds]


@ca("v1357 lịch sử thanh toán: mỗi khoản một dòng theo giờ; tổng các dòng bằng Đã trả; không rõ ngày thì nói là không rõ")
def _lich_su():
	vet = [{"chu": "Ghi khách đã trả Tiền mặt: 100.000 đ", "luc": "2027-01-01 10:00"}, {"chu": "Đổi cách trả", "luc": "2027-01-01 10:05"},
		{"chu": "Ghi khách đã trả Tiền mặt: 250.000 đ", "luc": "2027-01-02 09:00"}]
	o = {"bank_payments": {"GD1": 300000}, "charged_by_onepay": 200000, "cash": 250000, "prepaid": 800000}
	the = [{"trang_thai": "that_bai", "so_tien": 9}, {"trang_thai": "da_ghi", "so_ghi": 200000, "ghi_luc": "2027-01-01 12:00:09"}]
	ds = E.lich_su_tra(o, {"GD1": "2026-12-31 08:30"}, the, None, vet)
	la("đủ dòng, đúng thứ tự", _rut(ds), [("Chuyển khoản", 300000, "2026-12-31 08:30"), ("Tiền mặt", 100000, "2027-01-01 10:00"),
		("Thẻ OnePay", 200000, "2027-01-01 12:00"), ("Tiền mặt", 150000, "2027-01-02 09:00"), ("Khoản khác", 50000, "")])
	la("tổng bằng đã trả", sum(x["tien"] for x in ds), 800000)
	la("ghi nhầm rồi sửa thấp xuống", _rut(E.lich_su_tra({"cash": 80000, "prepaid": 80000}, vet=vet + [{"chu": "Ghi khách đã trả Tiền mặt: 80.000 đ", "luc": "2027-01-03 09:00"}])),
		[("Tiền mặt", 80000, "2027-01-03 09:00")])
	la("số trên đơn khác vết thì không đoán", _rut(E.lich_su_tra({"cash": 90000, "prepaid": 90000}, vet=vet)), [("Tiền mặt", 90000, "2027-01-02 09:00")])
	la("ghi về 0", E.lich_su_tra({"cash": 0, "prepaid": 0}, vet=vet), [])
	la("quầy thu hộ là dòng riêng", [(x["cach"], x["tien"], x.get("quay")) for x in E.lich_su_tra({"prepaid": 0}, quay={"so": 70000, "luc": "2027-01-01 08:00:00"})], [("Quầy thu hộ", 70000, 1)])
	la("chưa trả gì", E.lich_su_tra({}), [])


@ca("v1381 đơn đặt trên web: giờ quẹt thẻ đọc ở nhật ký Don Web; đơn không từ web chỉ đọc nhật ký sổ đơn")
def _the_web():
	import json
	from types import SimpleNamespace as N
	from unittest.mock import patch

	from vagabond import don_erp, noi_tien_don, thanh_toan_web, thu_ho_quay

	nk = lambda luc: json.dumps([{"trang_thai": "da_ghi", "so_ghi": 200000, "ghi_luc": luc}])  # noqa: E731
	kho = {("Vagabond So Don", "WEB1"): None, ("Vagabond So Don", "CHAT1"): nk("2027-01-01 11:00:00"), (thanh_toan_web.DT, "DW1"): nk("2027-01-01 09:15:20")}
	gia = N(get_all=lambda *a, **k: [], db=N(get_value=lambda dt, ten, o: kho[(dt, ten)]))
	with patch.object(don_erp, "frappe", gia), patch.object(noi_tien_don, "gio_ve", lambda g: {}), patch.object(thu_ho_quay, "da_thu_theo_don", lambda ds: {}), \
			patch.object(thanh_toan_web, "ten_cua_don", lambda m: "DW1" if m == "WEB1" else ""):
		o = {"charged_by_onepay": 200000, "prepaid": 200000}
		la("web", _rut(don_erp._lich_su_tra(N(name="WEB1"), o)), [("Thẻ OnePay", 200000, "2027-01-01 09:15")])
		la("không từ web", _rut(don_erp._lich_su_tra(N(name="CHAT1"), o)), [("Thẻ OnePay", 200000, "2027-01-01 11:00")])
