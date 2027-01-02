# -*- coding: utf-8 -*-
"""v1091 chạy THẬT: nhận bánh và in tem trên sổ Vagabond Nhan Banh.

Câu tầng khung không trả lời được: câu đọc Yêu cầu sản xuất có đúng cột, đúng kho, đúng ngày không; các ô tem
có sống sót khi sửa số, gỡ món không; hai người cùng ghi một món thì người sau có bị chặn không.

Mọi mã, kho dựng riêng trong ca, dữ liệu giả, tự lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, cint, nowdate

from vagabond import nhan_banh as nb
from vagabond.khung.kiem_that.nen import ca, cau_loi, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_sx_1015 import _luu, _mon
from vagabond.khung.kiem_that.thu_cong_thuc_hop_1073 import _nhom


def _kho(ten):
	return _luu(frappe.get_doc({"doctype": "Warehouse", "warehouse_name": "%s %s" % (ten, chu_thu()), "company": cong_ty()})).name


def _yeu_cau(dong, duyet=True):
	mr = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Manufacture", "company": cong_ty(),
		"transaction_date": nowdate(), "schedule_date": dong[0][3],
		"items": [{"item_code": m, "qty": sl, "warehouse": kho, "schedule_date": ngay} for m, sl, kho, ngay in dong]})
	_luu(mr)
	if duyet:
		mr.submit()
	return mr


@ca("v1091 nhận bánh theo yêu cầu sản xuất, chốt hạn dùng và số tem, sửa số vẫn giữ tem, ghi trùng bị chặn")
def _nhan_va_in():
	kho, khac = _kho("Kho nhận thử"), _kho("Kho khác thử")
	nhom = _nhom(nb.GOC_HANG)
	a, b, la_ma = [_mon("%s thử %s" % (t, chu_thu()), nhom) for t in ("Bánh một", "Bánh hai", "Bánh nháp")]
	frappe.db.set_value("Item", a, "shelf_life_in_days", 3)
	hn, mai = nowdate(), add_days(nowdate(), 1)
	# Hai phiếu cùng món phải cộng lại; kho khác, ngày khác, phiếu nháp thì không tính.
	_yeu_cau([(a, 4, kho, hn), (b, 6, kho, hn), (a, 9, khac, hn)])
	_yeu_cau([(a, 2, kho, hn)])
	_yeu_cau([(a, 50, kho, mai)])
	_yeu_cau([(la_ma, 7, kho, hn)], duyet=False)

	g = nb.bang(hn, kho)
	la("chờ nhận", {c["ma_hang"]: (c["so_luong"], c["dien_san"], c["han_ngay"]) for c in g["cho"]}, {a: (6, 6, 3), b: (6, 6, None)})
	dung("có khổ tem", cint(g["noi_in"]["kho_tem"]["rong"]) > 0)
	la("v1136 có tên máy in của điểm và danh sách máy nơi khác, không lẫn chính kho này",
		[isinstance(g["noi_in"]["may_tem"], str), [x for x in g["noi_in"]["noi_khac"] if x["kho"] == g["diem"]]], [True, []])

	kq = nb.ghi_nhan(hn, kho, cac_dong=json.dumps([{"ma_hang": a, "so_luong": 5, "so_tem": 5, "da_nhan": 0},
		{"ma_hang": b, "so_luong": 6, "so_tem": 1, "da_nhan": 0}]), ngay_dong_goi=add_days(hn, -1), da_in=1)
	la("tem trả về", {t["ma_hang"]: (t["n"], t["dong_goi"], t["han"]) for t in kq["tem"]},
		{a: (5, add_days(hn, -1), add_days(hn, 2)), b: (1, add_days(hn, -1), "")})
	la("còn thiếu một bánh, không điền sẵn", [(c["ma_hang"], c["da_nhan"], c["dien_san"]) for c in kq["cho"]], [(a, 5, 0)])

	try:
		nb.ghi_nhan(hn, kho, cac_dong=json.dumps([{"ma_hang": a, "so_luong": 5, "so_tem": 5, "da_nhan": 0}]))
		loi = ""
	except frappe.ValidationError as e:
		loi = cau_loi(e)
	dung("máy thứ hai ghi trùng thì bị chặn: " + loi, "Có người vừa ghi" in loi)

	nb.sua_so(hn, kho, a, 1, 4)
	d = {x.ma_hang: x for x in nb._ban_ghi(hn, kho).dong}
	la("sửa số: tem theo số bánh mới, ngày giữ nguyên", (cint(d[a].so_tem), cint(d[a].da_in), str(d[a].ngay_dong_goi), str(d[a].han_dung)),
		(4, 1, add_days(hn, -1), add_days(hn, 2)))
	la("món không sửa giữ tem", (cint(d[b].so_tem), cint(d[b].da_in)), (1, 1))


@ca("v1091 ghi trước in sau, in lại: tem chờ in ra đúng một lần, sổ đã chốt vẫn in lại được mà số bánh giữ nguyên")
def _in_sau():
	kho, nhom = _kho("Kho in sau thử"), _nhom(nb.GOC_HANG)
	a = _mon("Bánh in sau thử " + chu_thu(), nhom)
	frappe.db.set_value("Item", a, "shelf_life_in_days", 4)
	hn = nowdate()
	kq = nb.ghi_nhan(hn, kho, cac_dong=[{"ma_hang": a, "so_luong": 3, "so_tem": 2, "da_nhan": 0}])
	la("chờ in 2 tem", kq["dong"][0]["tem_cho"], 2)
	# Nhận thêm bằng đường cũ, không khai tem: lúc in máy tự tính.
	nb.ghi_nhan(hn, kho, cac_dong=[{"ma_hang": a, "so_luong": 8}])
	kq = nb.in_tem(hn, kho, json.dumps([a]), hn)
	la("in hai lần nhận", sorted(t["n"] for t in kq["tem"]), [1, 2])
	la("hạn dùng lần nhận cũ cũng được tính", {t["han"] for t in kq["tem"]}, {add_days(hn, 4)})
	la("hết tem chờ", kq["dong"][0]["tem_cho"], 0)
	try:
		nb.in_tem(hn, kho, [a])
		loi = ""
	except frappe.ValidationError as e:
		loi = cau_loi(e)
	dung("máy thứ hai cùng bấm in tem chờ thì không in lần nữa: " + loi, "vừa được in ở máy khác" in loi)
	nb.chot_ngay(hn, kho)
	kq = nb.in_tem(hn, kho, [a], in_lai=1)
	la("in lại đủ tem", sorted(t["n"] for t in kq["tem"]), [1, 2])
	la("số bánh giữ nguyên", kq["dong"][0]["tong_nhan"], 11)


@ca("v1091 lần nhận chọn 0 tem giữ nguyên 0 khi in tem chờ và khi in lại món đó")
def _khong_tem():
	kho, nhom = _kho("Kho không tem thử"), _nhom(nb.GOC_HANG)
	a, b = [_mon("%s thử %s" % (t, chu_thu()), nhom) for t in ("Bánh có tem", "Bánh không tem")]
	hn = nowdate()
	nb.ghi_nhan(hn, kho, cac_dong=[{"ma_hang": a, "so_luong": 5, "so_tem": 0, "da_nhan": 0},
		{"ma_hang": b, "so_luong": 2, "so_tem": 0, "da_nhan": 0}])
	nb.ghi_nhan(hn, kho, cac_dong=[{"ma_hang": a, "so_luong": 3, "so_tem": 2, "da_nhan": 5}])
	kq = nb.in_tem(hn, kho, [a])
	la("chỉ in đợt có tem", [t["n"] for t in kq["tem"]], [2])

	def so_tem():
		return [(x.ma_hang, cint(x.so_tem)) for x in nb._ban_ghi(hn, kho).dong]

	la("sổ giữ số 0", so_tem(), [(a, 0), (b, 0), (a, 2)])
	la("in lại cũng không thêm đợt 0 tem", [t["n"] for t in nb.in_tem(hn, kho, [a], in_lai=1)["tem"]], [2])
	la("cả món 0 tem mà cần tem thì bấm In lại vẫn ra", [t["n"] for t in nb.in_tem(hn, kho, [b], in_lai=1)["tem"]], [1])
	la("sổ vẫn giữ số 0", so_tem(), [(a, 0), (b, 0), (a, 2)])
