# -*- coding: utf-8 -*-
"""v1184 chạy THẬT: món máy tính cho bếp điền sẵn ở màn Lập phiếu điều chuyển, Kho ghi sổ không chọn
phiếu nào thì phiếu xin vẫn tự trừ. Phần giao dở của hôm trước thôi chờ, để hôm nay tính lại từ tồn thật.

Món, kho, phiếu đều của ca. Dọn phiếu cũ quét theo Kho tổng, ở đây trỏ về kho riêng của ca."""

from unittest import mock as um

import frappe
from frappe.utils import add_days, flt, today

from vagabond import chuyen_nhanh, phieu_xin
from vagabond import kho_san_xuat as ksx
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_kho_nen_1172 import _con, _giao, _giu_kho, _kho, _mon, _nhap, _ton, _tt, _xin
from vagabond.khung.kiem_that.thu_tu_chuyen_nvl_1170 import _khai_chai


def _hai_kho(ct):
	return _kho(ct, "TONG"), _kho(ct, "BEP")


def _may(ct, tong, bep, dong, hom_qua=0):
	mr = _xin(ct, tong, bep, dong)
	frappe.db.set_value("Material Request", mr, "vgb_may_soan", 1, update_modified=False)
	if hom_qua:
		_lui_ngay(mr)
	return mr


def _lui_ngay(mr):
	frappe.db.set_value("Material Request", mr, "transaction_date", add_days(today(), -1), update_modified=False)


def _san(tong, bep):
	kq = chuyen_nhanh.mon_may_tinh(tong, bep)
	return [(d["ma"], d["sl"], d.get("sl_dien"), d["ton"]) for d in kq["dong"]], kq["het"]


@ca("v1184 thật: bếp thiếu 260, Kho tổng còn 1000 (chai 300): điền sẵn một chai; ghi sổ không chọn phiếu thì phiếu máy hết chờ, bếp nhận đủ 300, món rời màn")
@_giu_kho
def _dien_san():
	ct = nen.cong_ty()
	tong, bep = _hai_kho(ct)
	chai, roi, het = _mon(), _mon(), _mon()
	_khai_chai(chai)
	_nhap(ct, chai, tong, 1000)
	_nhap(ct, roi, tong, 50)
	mr = _may(ct, tong, bep, [(chai, 260, None, 1), (roi, 12, None, 1), (het, 5, None, 1)])
	nguoi = _xin(ct, tong, bep, [(roi, 7, None, 1)])
	truoc = (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry"))
	with um.patch.object(ksx, "KHO_GOC", tong):
		dong, hang_het = _san(tong, bep)
		la("chai 300 tròn một chai", [d for d in dong if d[0] == chai], [(chai, 260.0, 300.0, 1000.0)])
		la("món kia đúng phần phiếu máy, không cộng phiếu người lập", [(d[0], d[1], d[3]) for d in dong if d[0] == roi], [(roi, 12.0, 50.0)])
		la("món hết để riêng", len(hang_het), 1)
		la("chỉ đọc, không ghi dòng sổ nào", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), truoc)
		kq = _giao(tong, bep, [(chai, 300), (roi, 12)])
		la("tự nối vào phiếu máy", mr in kq["noi"], True)
		la("tồn hai kho", (_ton(chai, tong), _ton(chai, bep), _ton(roi, bep)), (700.0, 300.0, 12.0))
		la("tổng còn chờ hai phiếu: món rời còn 7, món hết còn 5",
			(sum(_con(m).get(roi, 0) for m in (mr, nguoi)), _con(mr).get(chai), _con(mr).get(het)), (7.0, None, 5.0))
		la("món chai rời màn", [d[0] for d in _san(tong, bep)[0] if d[0] == chai], [])


@ca("v1184 thật CỔNG CHẶN: sang ngày mới, phần giao dở của phiếu máy thôi chờ; phiếu người lập, phiếu hôm nay, phiếu Kho đang soạn nháp giữ nguyên; phiếu chuyển cũ vẫn huỷ được")
@_giu_kho
def _phan_do():
	from erpnext.stock.doctype.material_request.material_request import make_stock_entry as tu_phieu

	ct = nen.cong_ty()
	tong, bep = _hai_kho(ct)
	a, b, c, d = _mon(), _mon(), _mon(), _mon()
	for m in (a, b, c, d):
		_nhap(ct, m, tong, 100)
	do = _may(ct, tong, bep, [(a, 10, None, 1)])
	g = _giao(tong, bep, [(a, 4)], yeu_cau=do)["name"]
	tay = _xin(ct, tong, bep, [(b, 10, None, 1)])
	_giao(tong, bep, [(b, 4)], yeu_cau=tay)
	nhap = _may(ct, tong, bep, [(c, 10, None, 1)])
	_giao(tong, bep, [(c, 4)], yeu_cau=nhap)
	se = tu_phieu(nhap)
	se.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Stock Entry", se.name))
	nay = _may(ct, tong, bep, [(d, 10, None, 1)])
	_giao(tong, bep, [(d, 4)], yeu_cau=nay)
	for m in (do, tay, nhap):
		_lui_ngay(m)
	so = frappe.db.count("Stock Ledger Entry")
	with um.patch.object(ksx, "KHO_GOC", tong):
		la("chỉ phiếu máy hôm trước giao dở", nlk.dong_phieu_cu(), [do])
		la("chạy lại không làm gì thêm", nlk.dong_phieu_cu(), [])
	la("phần chờ", [_con(m) for m in (do, tay, nhap, nay)], [{}, {b: 6.0}, {c: 6.0}, {d: 6.0}])
	la("ghi rõ thôi bao nhiêu", flt(frappe.db.get_value("Material Request Item", {"parent": do}, phieu_xin.O_BO)), 6.0)
	la("không đụng sổ kho, phiếu không bị đóng cứng", (frappe.db.count("Stock Ledger Entry"), _tt(do) in phieu_xin.TT_CON), (so, True))
	nen.khong_nem("huỷ phiếu chuyển cũ", lambda: frappe.get_doc("Stock Entry", g).cancel())
	la("hàng về lại Kho tổng", (_ton(a, tong), _ton(a, bep)), (100.0, 0.0))
