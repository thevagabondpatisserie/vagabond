"""v1255 ca TÍCH HỢP: giao đơn sỉ khi kho thiếu bánh, tới tận sổ cái và sổ kho.

Khách, món, kho, đơn đều GIẢ, dựng qua đúng cửa của app, mọi thứ lùi về điểm lưu. Hàm nhịp quet()
đọc toàn hệ thống nên ca không gọi; trừ bù gọi theo kho riêng của ca. Đối chiếu số tiền, chiều Nợ Có,
đúng tài khoản (H10.5). Chính sách tự động: anh Việt chọn "Cho, làm như bán lẻ" 30/12/2026.
"""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import banh_si as bs
from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cai_dat_rieng_cho_tep, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _chot, _lap, _nen, _nhap_ton
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _gl, _luu, _sach, _so
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _nen as _nen_kho
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _bu, _sle_bu, _ton, _viec_sau_commit


def _dung_don(ten, cuoi_ky, sl):
	"""Đơn sỉ đã chốt ngày, kho xuất là kho MỚI của ca (không phải kho điểm bán, chưa có bánh)."""
	ct, kho_diem, _a, _b, tk632 = _nen_kho("KT1255D-")
	# Tạo kho TRƯỚC lần nhập tồn đầu tiên: ERPNext nhớ bản đồ kho, tài khoản suốt request (warehouse_account_map).
	kho = _luu(frappe.get_doc(dict(doctype="Warehouse", warehouse_name="KT1255-" + frappe.generate_hash(length=9), company=ct,
		account=frappe.db.get_value("Warehouse", kho_diem, "account")))).name
	cty, ma, _kho, kh = _nen(cuoi_ky, ten)
	la("cùng công ty", cty, ct)
	so = _lap(kh, ma, sl)
	if so:
		_chot(so)
	return ct, kho_diem, kho, tk632, ma, kh, so


def _giao(so, kho):
	from vagabond import xuat_kho
	with patch.object(xuat_kho, "_kho_that", lambda c: [frappe._dict(name=kho, warehouse_name=kho)]):
		return khong_nem("giao hàng", lambda: bs.giao_hang(so.name, kho))


@ca("v1255 thật: kho có 1, đơn sỉ 3: ra hoá đơn công nợ ngay, trừ 1, hàng về trừ nốt 2; 131, 511, 3331, 632 đúng số; tồn không âm")
@_sach
def _cong_no():
	ct, kho_diem, kho, tk632, ma, kh, so = _dung_don("Khách sỉ kiểm 1255 A", 1, 3)
	if not so:
		return
	ton_diem = _ton(ma, kho_diem)
	with patch.object(frappe, "enqueue", lambda *a, **k: None):
		_nhap_ton(ct, ma, kho, 1)
		g = _giao(so, kho)
	if not g:
		return
	_DA_TAO.append(("Sales Invoice", g["hoa_don"]))
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("không phiếu giao, hoá đơn không tự trừ kho", (g["phieu_giao"], si.docstatus, si.update_stock, si.vgb_kho_xuat), ("", 1, 0, kho))
	la("công nợ hạn 15 ngày, nợ đủ", (si.vgb_pt_thanh_toan, str(si.due_date), flt(si.outstanding_amount)), ("Công nợ", str(add_days(today(), 15)), 81000.0))
	la("còn chờ hàng", (si.vgb_chua_tru_kho, si.vgb_tru_bu, len(g["cho_hang"])), (1, "Một phần", 1))
	dung("nhắc đúng số thiếu", " 2 " in " %s " % g["cho_hang"][0])
	la("đơn đã giao, trang chi tiết báo món chờ", (bs.tom_tat(so.name)["trang_thai"], bs.xem_don(so.name)["cho_hang"]), ("da_giao", g["cho_hang"]))
	o = tb.tt_hoa_don(si.name)
	la("màn Hoá đơn chưa trừ kho đọc đúng kho đã chọn", (o["kho"], [(d["can"], d["da_tru"], d["ton"]) for d in o["dong"]]), (kho, [(3, 1, 0)]))
	bu = _bu(si.name)
	la("một phiếu xuất dùng, trừ đúng 1 ở kho đã chọn", [[(d.warehouse, d.actual_qty) for d in _sle_bu(b.name)] for b in bu], [[(kho, -1)]])
	la("kho về 0, kho điểm bán không bị đụng", (_ton(ma, kho), _ton(ma, kho_diem)), (0, ton_diem))
	gl = _gl("Sales Invoice", si.name)
	thue = {d.account_head for d in si.taxes}
	la("Nợ phải thu", _so(gl, si.debit_to), 81000.0)
	la("Có thuế", round(sum(d.credit for d in gl if d.account in thue), 2), flt(si.total_taxes_and_charges, 2))
	dung("có thuế", flt(si.total_taxes_and_charges) > 0)
	co_dt = [d for d in gl if d.credit and d.account not in thue]
	la("Có doanh thu", (round(sum(d.credit for d in co_dt), 2), {d.account for d in co_dt}),
		(round(81000.0 - flt(si.total_taxes_and_charges), 2), {d.income_account for d in si.items}))
	la("hoá đơn không ghi giá vốn", _so(gl, tk632), 0)
	# Bánh về kho đã chọn: phiếu nhập tự xếp việc cho đúng kho đó, việc nền trừ nốt.
	viec = []
	with patch.object(frappe, "enqueue", lambda *a, **k: viec.append((a, k))):
		with _viec_sau_commit() as sau:
			_nhap_ton(ct, ma, kho, 5)
		for fn in sau:
			fn()
	la("xếp trừ bù đúng kho sỉ", [k.get("kho") for a, k in viec if a and a[0] == "vagabond.tru_kho_bu.tru_bu_kho"], [kho])
	tb.tru_bu_kho(kho=kho)
	tb.tru_bu_kho(kho=kho)
	si.reload()
	la("đủ", (si.vgb_chua_tru_kho, si.vgb_tru_bu, bs.xem_don(so.name)["cho_hang"]), (0, "Đủ", []))
	la("trừ tổng cộng đúng 3, chạy lại không trừ thêm", _ton(ma, kho), 3)
	von, no632, co_kho = 0.0, 0.0, 0.0
	tk_kho = frappe.db.get_value("Warehouse", kho, "account")
	for b in _bu(si.name):
		von -= sum(d.stock_value_difference for d in _sle_bu(b.name))
		g2 = _gl("Stock Entry", b.name)
		no632 += _so(g2, tk632)
		co_kho -= _so(g2, tk_kho)
	la("Nợ 632, Có kho bằng giá vốn sổ kho của 3 bánh", (round(no632, 2), round(co_kho, 2)), (round(von, 2), round(von, 2)))
	dung("giá vốn dương", von > 0)
	la("phiếu đặt xong hẳn", frappe.db.get_value("Sales Order", so.name, "status"), "Completed")
	try:
		bs.giao_hang(so.name, kho)
	except frappe.ValidationError as e:
		dung("chặn giao lần hai", "đã giao" in str(e))
	else:
		dung("phải chặn giao lần hai", False)


@ca("v1255 thật: huỷ hoá đơn sỉ còn chờ hàng thì phiếu bù huỷ theo, đơn về chờ giao; kho đủ thì giao lại bằng phiếu giao, trừ đúng một lần")
@_sach
def _huy_lai():
	ct, kho_diem, kho, tk632, ma, kh, so = _dung_don("Khách sỉ kiểm 1255 B", 1, 3)
	if not so:
		return
	with patch.object(frappe, "enqueue", lambda *a, **k: None):
		_nhap_ton(ct, ma, kho, 1)
		g = _giao(so, kho)
		if not g:
			return
		si = frappe.get_doc("Sales Invoice", g["hoa_don"])
		_DA_TAO.append((si.doctype, si.name))
		si.flags.ignore_permissions = True
		khong_nem("huỷ hoá đơn", si.cancel)
		la("hàng về lại kho, hết phiếu bù, đơn chờ giao", (_ton(ma, kho), _bu(si.name), bs.tom_tat(so.name)["trang_thai"]), (1, [], "cho_giao"))
		_nhap_ton(ct, ma, kho, 4)
		g = _giao(so, kho)
	if not g:
		return
	_DA_TAO.extend([("Delivery Note", g["phieu_giao"]), ("Sales Invoice", g["hoa_don"])])
	dung("kho đủ thì có phiếu giao", bool(g["phieu_giao"]))
	la("trừ đúng một lần", (_ton(ma, kho), _bu(g["hoa_don"]), g["cho_hang"]), (2, [], []))
	la("đơn đã giao, phiếu đặt xong", (bs.tom_tat(so.name)["trang_thai"], frappe.db.get_value("Sales Order", so.name, "status")), ("da_giao", "Completed"))


@ca("v1255 thật: chưa bật bán trừ kho thì kho thiếu vẫn chặn như cũ, không để lại hoá đơn")
@_sach
def _chua_bat():
	from vagabond import hach_toan_kho as hk, xuat_kho
	ct, kho_diem, kho, tk632, ma, kh, so = _dung_don("Khách sỉ kiểm 1255 C", 1, 2)
	if not so:
		return
	frappe.db.set_single_value("Vagabond Settings", hk.O_BAN_TU, "2099-01-01")
	with patch.object(xuat_kho, "_kho_that", lambda c: [frappe._dict(name=kho, warehouse_name=kho)]):
		try:
			bs.giao_hang(so.name, kho)
		except frappe.ValidationError as e:
			dung("nói thiếu tồn", "vượt quá tồn kho" in str(e))
		else:
			dung("phải chặn", False)
	la("không có hoá đơn", bs.tom_tat(so.name)["hoa_don"], "")


# Ca đổi ngày bật, kho điểm bán và Stock Settings: cả dựng, chạy, dọn đều trên Cài đặt riêng, khung so dòng thật ngay sau từng ca.
cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
