"""v1287 ca TÍCH HỢP: đơn sỉ có món ở hai kho, mỗi món trừ đúng kho của nó, tới tận sổ cái và sổ kho; hoá đơn đứng
tên công ty khai trong sổ của khách, tên quán giữ nguyên.

Khách, món, kho, tài khoản kho, đơn đều GIẢ, dựng qua đúng cửa của app, mọi thứ lùi về điểm lưu. Không gọi quet(). Đối
chiếu số tiền, chiều Nợ Có, đúng tài khoản (H10.5); hai kho hai tài khoản kho để thấy sai kho là sai sổ ngay.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import banh_si as bs
from vagabond import cong_ty_khach
from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cai_dat_rieng_cho_tep, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _chot, _khach, _nen_thue, _nhap_ton
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _gl, _luu, _sach, _so
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _nen as _nen_kho
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _bu, _sle_bu, _ton, _viec_sau_commit

GIA = (27000, 50000)


def _kho(ct, chu, tk_mau):
	"""Kho giả có tài khoản kho riêng."""
	m = frappe.db.get_value("Account", tk_mau, ["parent_account", "root_type"], as_dict=True)
	tk = _luu(frappe.get_doc(dict(doctype="Account", account_name="KT1287 kho %s %s" % (chu, frappe.generate_hash(length=6)), company=ct,
		parent_account=m.parent_account, root_type=m.root_type, account_type="Stock", is_group=0, account_currency="VND"))).name
	k = _luu(frappe.get_doc(dict(doctype="Warehouse", warehouse_name="KT1287%s-%s" % (chu, frappe.generate_hash(length=8)), company=ct,
		account=tk))).name
	return k, tk


def _dung_don(ten, sl):
	"""Hai món giả, món một khai kho A, món hai khai kho B; đơn công nợ đã chốt ngày."""
	ct, kho_diem, _a, _b, tk632 = _nen_kho("KT1287D-")
	tk_mau = frappe.db.get_value("Warehouse", kho_diem, "account")
	# Tạo kho TRƯỚC lần nhập tồn đầu tiên: ERPNext nhớ bản đồ kho, tài khoản suốt request.
	(ka, tka), (kb, tkb) = _kho(ct, "A", tk_mau), _kho(ct, "B", tk_mau)
	_nen_thue()
	kh = _khach(ten, 1)
	mon = []
	for kho, gia in zip((ka, kb), GIA):
		ma = _mon_thu("KT1287-" + frappe.generate_hash(length=8))
		it = frappe.get_doc("Item", ma)
		it.set("item_defaults", [{"company": ct, "default_warehouse": kho}])
		it.save(ignore_permissions=True)
		kq = khong_nem("khai giá riêng", lambda: bs.luu_gia(kh.name, ma, str(gia)))
		if kq and kq.get("trang_thai") == "Chờ Kế toán duyệt":
			from vagabond import gia_si
			khong_nem("Kế toán duyệt giá hợp đồng", lambda: gia_si.duyet_hd(kq["name"]))
		mon.append(ma)
	don = bs.chuan_don({"ngay": str(add_days(today(), 3)), "dong": [{"ma": m, "sl": s, "gia": 1} for m, s in zip(mon, sl)]},
		bs.gia_cua_khach(kh.name), today())
	so = khong_nem("lập phiếu đặt", lambda: bs._lap_don(kh, don, "kt1287si" + frappe.generate_hash(length=20)))
	if so:
		_DA_TAO.append(("Sales Order", so.name))
		so.reload()
		_chot(so)
	return frappe._dict(ct=ct, kho_diem=kho_diem, tk632=tk632, ka=ka, kb=kb, tka=tka, tkb=tkb, m1=mon[0], m2=mon[1], kh=kh, so=so)


def _kho_ca(x):
	from vagabond import xuat_kho
	return patch.object(xuat_kho, "_kho_that", lambda c: [frappe._dict(name=k, warehouse_name=k) for k in (x.ka, x.kb, x.kho_diem)])


def _giao(x, kho=""):
	with _kho_ca(x):
		g = khong_nem("giao hàng", lambda: bs.giao_hang(x.so.name, kho))
	if g:
		_DA_TAO.append(("Sales Invoice", g["hoa_don"]))
		if g["phieu_giao"]:
			_DA_TAO.append(("Delivery Note", g["phieu_giao"]))
	return g


def _khong_day():
	return patch.object(frappe, "enqueue", lambda *a, **k: None)


@ca("v1287 thật: hai món hai kho, kho B thiếu: không phải chọn kho, mỗi món trừ đúng kho; hàng về B trừ nốt ở B; Nợ 131, 632, Có 511, 3331 và Có đúng tài khoản từng kho")
@_sach
def _hai_kho():
	x = _dung_don("Quán kiểm 1287 A", (3, 4))
	if not x.so:
		return
	la("phiếu đặt ghi kho của món", [d.warehouse for d in x.so.items if d.item_code in (x.m1, x.m2)], [x.ka, x.kb])
	khong_nem("khai công ty", lambda: cong_ty_khach.luu(x.kh.name, json.dumps({"ten_cty": "HỘ KINH DOANH KIỂM THỬ", "mst": "079000000000",
		"dia_chi": "Số 1 Đường Giả", "email": "kiem@example.invalid", "mac_dinh": 1})))
	with _khong_day():
		_nhap_ton(x.ct, x.m1, x.ka, 3)
		_nhap_ton(x.ct, x.m2, x.ka, 9)  # hàng cùng mã ở kho khác không được đụng tới
		_nhap_ton(x.ct, x.m2, x.kb, 1)
		with _kho_ca(x):
			t = bs.xem_don(x.so.name)
		la("màn thấy trước món ở kho nào, hoá đơn đứng tên ai", (sorted((k["ten"], k["so"]) for k in t["kho_mon"]), t["xhd"]["ten_cty"]),
			(sorted([(x.ka, 1), (x.kb, 1)]), "HỘ KINH DOANH KIỂM THỬ"))
		g = _giao(x)
	if not g:
		return
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("hoá đơn từ phiếu đặt, dòng nào kho nấy", (g["phieu_giao"], si.docstatus, si.update_stock, [(d.item_code, d.warehouse) for d in si.items]),
		("", 1, 0, [(x.m1, x.ka), (x.m2, x.kb)]))
	from vagabond import hddt_cho_xuat as hx
	la("đọc lại từ hệ: vào lượt xuất hoá đơn điện tử của Sales Online", (si.vgb_quay or "", hx.nguon_con_thieu([si], ["Pancake"], ["@"]),
		hx.thuoc_diem_dang_xuat(si, ["Khách sỉ"], ["@"])), ("", ["Khách sỉ"], True))
	la("người mua là công ty, khách vẫn là quán", (si.vgb_xhd_ten, si.vgb_xhd_mst, si.customer, si.customer_name,
		frappe.db.get_value("Customer", x.kh.name, "customer_name")),
		("HỘ KINH DOANH KIỂM THỬ", "079000000000", x.kh.name, "Quán kiểm 1287 A", "Quán kiểm 1287 A"))
	bu = _bu(si.name)
	la("một phiếu, trừ 3 ở A và 1 ở B", [sorted((d.item_code, d.warehouse, d.actual_qty) for d in _sle_bu(b.name)) for b in bu],
		[sorted([(x.m1, x.ka, -3), (x.m2, x.kb, -1)])])
	la("tồn: A hết món một, món hai ở A còn nguyên, B về 0", (_ton(x.m1, x.ka), _ton(x.m2, x.ka), _ton(x.m2, x.kb)), (0, 9, 0))
	o = tb.tt_hoa_don(si.name)
	la("màn Hoá đơn chưa trừ kho nói đúng kho từng món", sorted((d["ma"], d["kho"], d["can"], d["da_tru"]) for d in o["dong"]),
		sorted([(x.m1, x.ka, 3, 3), (x.m2, x.kb, 4, 1)]))
	tong = 3 * GIA[0] + 4 * GIA[1]
	gl = _gl("Sales Invoice", si.name)
	thue = {d.account_head for d in si.taxes}
	la("Nợ phải thu, còn nợ đủ", (_so(gl, si.debit_to), flt(si.outstanding_amount)), (float(tong), float(tong)))
	co_dt = [d for d in gl if d.credit and d.account not in thue]
	la("Có thuế, Có doanh thu", (round(sum(d.credit for d in gl if d.account in thue), 2), round(sum(d.credit for d in co_dt), 2),
		{d.account for d in co_dt}), (flt(si.total_taxes_and_charges, 2), round(tong - flt(si.total_taxes_and_charges), 2),
		{d.income_account for d in si.items}))
	la("hàng về kho A không gọi nhầm", (x.kb in tb.kho_cho_rieng([x.kb]), si.name in tb._hd_cho(x.kb), si.name in tb._hd_cho(x.kho_diem)), (True, True, False))
	viec = []
	with patch.object(frappe, "enqueue", lambda *a, **k: viec.append((a, k))):
		with _viec_sau_commit() as sau:
			_nhap_ton(x.ct, x.m2, x.kb, 5)
		for fn in sau:
			fn()
	la("xếp trừ bù đúng kho B", [k.get("kho") for a, k in viec if a and a[0] == "vagabond.tru_kho_bu.tru_bu_kho"], [x.kb])
	tb.tru_bu_kho(kho=x.kb)
	tb.tru_bu_kho(kho=x.kb)
	si.reload()
	la("đủ, chạy lại không trừ thêm", (si.vgb_chua_tru_kho, si.vgb_tru_bu, _ton(x.m2, x.kb), _ton(x.m2, x.ka)), (0, "Đủ", 2, 9))
	so_cai = {x.tk632: 0.0, x.tka: 0.0, x.tkb: 0.0}
	von = {x.ka: 0.0, x.kb: 0.0}
	for b in _bu(si.name):
		g2 = _gl("Stock Entry", b.name)
		for tk in so_cai:
			so_cai[tk] = round(so_cai[tk] + _so(g2, tk), 2)
		for d in _sle_bu(b.name):
			von[d.warehouse] = round(von[d.warehouse] - d.stock_value_difference, 2)
	la("Nợ 632 tổng, Có tài khoản kho A và kho B đúng giá vốn từng kho", (so_cai[x.tk632], so_cai[x.tka], so_cai[x.tkb]),
		(round(von[x.ka] + von[x.kb], 2), -von[x.ka], -von[x.kb]))
	la("giá vốn theo số lượng", (von[x.ka], von[x.kb]), (30000.0, 40000.0))


@ca("v1287 thật: hai kho đều đủ: một phiếu giao trừ mỗi món đúng kho, hoá đơn không trừ lần hai, Có đúng tài khoản từng kho")
@_sach
def _du():
	x = _dung_don("Quán kiểm 1287 B", (2, 1))
	if not x.so:
		return
	with _khong_day():
		_nhap_ton(x.ct, x.m1, x.ka, 2)
		_nhap_ton(x.ct, x.m2, x.kb, 1)
		g = _giao(x)
	if not g:
		return
	dung("có phiếu giao", bool(g["phieu_giao"]))
	la("tồn", (_ton(x.m1, x.ka), _ton(x.m2, x.kb), _bu(g["hoa_don"]), g["cho_hang"]), (0, 0, [], []))
	gl = _gl("Delivery Note", g["phieu_giao"])
	la("Có kho A 2 cái, Có kho B 1 cái, Nợ bằng tổng", (_so(gl, x.tka), _so(gl, x.tkb), round(sum(d.debit for d in gl), 2)), (-20000.0, -10000.0, 30000.0))
	la("đơn xong", (bs.tom_tat(x.so.name)["trang_thai"], frappe.db.get_value("Sales Order", x.so.name, "status")), ("da_giao", "Completed"))


@ca("v1287 thật: người bán chọn hẳn một kho (cũng là cách ghi của hoá đơn sỉ cũ): mọi món trừ ở kho đó, kho khai trên món không bị đụng")
@_sach
def _mot_kho():
	x = _dung_don("Quán kiểm 1287 C", (2, 3))
	if not x.so:
		return
	with _khong_day():
		_nhap_ton(x.ct, x.m1, x.ka, 2)
		_nhap_ton(x.ct, x.m2, x.kb, 9)
		g = _giao(x, x.ka)
	if not g:
		return
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("mọi dòng kho A", ({d.warehouse for d in si.items}, si.vgb_kho_xuat), ({x.ka}, x.ka))
	la("chờ món hai ở A, B còn nguyên", (_ton(x.m1, x.ka), _ton(x.m2, x.kb), si.vgb_tru_bu), (0, 9, "Một phần"))
	la("hàng về B không gọi, về A thì gọi", (si.name in tb._hd_cho(x.kb), si.name in tb._hd_cho(x.ka)), (False, True))
	with _khong_day():
		_nhap_ton(x.ct, x.m2, x.ka, 3)
	tb.tru_bu_kho(kho=x.ka)
	si.reload()
	la("trừ nốt ở A", (si.vgb_tru_bu, _ton(x.m2, x.ka), _ton(x.m2, x.kb)), ("Đủ", 0, 9))



@ca("v1400 món chưa khai kho: mọi cửa lập phiếu đọc được kho mặc định chung trên nền đang chạy, không lỗi ô đã dời")
def _kho_chung():
	from vagabond import banh_si, bao_gia_mua, don_chat_erp, lib
	from vagabond.khung.kiem_that import nen

	ct = nen.cong_ty()
	ma = _mon_thu("KT1400-" + nen.chu_thu())
	frappe.db.delete("Item Default", {"parent": ma})
	frappe.db.set_value("Item", ma, "is_stock_item", 1, update_modified=False)
	chung = lib.kho_mac_dinh_chung(ct)
	for ten, ham in (("đơn sỉ", banh_si._kho_mac_dinh), ("đơn chat", don_chat_erp._kho_mac_dinh)):
		la(ten, ham(ma, ct), chung)
	with patch.object(bao_gia_mua, "KHO_MAC_DINH", "Kho không có 1400"):
		la("đơn mua từ báo giá", bao_gia_mua._kho_cua(ma, ct), chung)


# Ca đổi ngày bật, kho điểm bán và Stock Settings: dựng, chạy, dọn đều trên Cài đặt riêng.
cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings", "Accounts Settings")
