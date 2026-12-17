"""v838 (anh Việt chọn A, B, C ngày 16/12/2026): chạy THẬT qua insert() và
submit() hai đường mới chạm tồn kho.

1. Hướng B: phiếu yêu cầu sản xuất (Manufacture) của kho nhận, lập phiếu điều
   chuyển bằng `xuat_kho.luu_dieu_chuyen(yeu_cau_ch=...)` như app gửi. ERPNext
   phải chấp thuận dòng nối material_request_item (validate_with_material_request
   chặn khác mã, khác kho nhận). Giao 4 trên 10 thì lần điền sau còn 6; giao
   thêm 9 thì 6 nối phiếu, 3 thành dòng không nối; lần điền sau không còn gì.
   Sổ kho: kho xuất trừ, kho nhận cộng đúng số.
2. Hướng A: hai phiếu nhập kho nháp cùng nhà cung cấp, `nhan_hang.ghi_nhieu_phieu`
   ghi cả hai một lần. Một phiếu hỏng (vừa bị sửa) thì lùi cả lô: phiếu kia vẫn
   nháp, kho không cộng.

Kho, mã hàng là bản ghi tạm của ca (tên KT838-...), không đọc hay sửa bản ghi
thật. Không commit: khung nen.py chạy trong điểm lưu.
"""
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import chuyen_nhanh, nhan_hang, xuat_kho
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu, _nhap, _ton


def _mr(ct, ma, so, kho_nhan):
	mr = frappe.get_doc(dict(doctype="Material Request", material_request_type="Manufacture", company=ct,
		transaction_date=today(), schedule_date=today(), set_warehouse=kho_nhan,
		items=[dict(item_code=ma, qty=so, warehouse=kho_nhan, schedule_date=today())]))
	_luu(mr)
	mr.submit()
	return mr


def _quyen(ct):
	return [patch.object(xuat_kho, "_duoc_xuat", lambda: True), patch.object(xuat_kho, "_cong_ty", lambda: ct)]


def _voi(ps, fn):
	for p in ps:
		p.start()
	try:
		return fn()
	finally:
		for p in ps:
			p.stop()


@ca("v838 hướng B thật: phiếu chuyển nối từng dòng phiếu yêu cầu sản xuất, lần điền sau trừ phần đã giao, phần vượt thành dòng không nối, sổ kho đúng")
def _theo_yeu_cau():
	frappe.db.set_single_value("Stock Settings", "allow_negative_stock", 0)
	frappe.clear_document_cache("Stock Settings")
	ct = cong_ty()
	kx, kn = _kho(ct, "838x"), _kho(ct, "838n")
	ma = _mon_thu("KT838-B-" + uuid.uuid4().hex[:8])
	_nhap(ct, ma, kx, 30)
	mr = khong_nem("lập phiếu yêu cầu sản xuất 10 cho kho nhận", lambda: _mr(ct, ma, 10, kn))
	if not mr:
		return
	ps = _quyen(ct)
	d1 = _voi(ps, lambda: chuyen_nhanh.dien_yeu_cau(kho_xuat=kx, kho_nhan=kn, ngay="hom_nay"))
	la("điền lần đầu: đúng phiếu, xin 10, tồn 30, điền 10", (d1["phieu"], [(x["ma"], x["xin"], x["ton"], x["sl"]) for x in d1["dong"]]),
		([mr.name], [(ma, 10.0, 30.0, 10.0)]))
	r1 = khong_nem("ghi sổ chuyển 4 nối phiếu", lambda: _voi(_quyen(ct), lambda: xuat_kho.luu_dieu_chuyen(
		kho_xuat=kx, kho_nhan=kn, dong=json.dumps([{"ma": ma, "sl": 4}]), yeu_cau_ch=json.dumps([mr.name]))))
	if not r1:
		return
	nen._DA_TAO.append(("Stock Entry", r1["name"]))
	se1 = frappe.get_doc("Stock Entry", r1["name"])
	la("phiếu 1: một dòng 4 nối đúng phiếu và dòng yêu cầu", [(x.qty, x.material_request, x.material_request_item) for x in se1.items],
		[(4.0, mr.name, mr.items[0].name)])
	la("sổ kho sau phiếu 1: kho xuất 26, kho nhận 4", (_ton(ma, kx), _ton(ma, kn)), (26.0, 4.0))
	d2 = _voi(_quyen(ct), lambda: chuyen_nhanh.dien_yeu_cau(kho_xuat=kx, kho_nhan=kn, ngay="hom_nay"))
	la("điền lần hai chỉ còn 6", [(x["xin"], x["sl"]) for x in d2["dong"]], [(6.0, 6.0)])
	r2 = khong_nem("ghi sổ chuyển 9: 6 nối, 3 không nối", lambda: _voi(_quyen(ct), lambda: xuat_kho.luu_dieu_chuyen(
		kho_xuat=kx, kho_nhan=kn, dong=json.dumps([{"ma": ma, "sl": 9}]), yeu_cau_ch=json.dumps([mr.name]))))
	if not r2:
		return
	nen._DA_TAO.append(("Stock Entry", r2["name"]))
	se2 = frappe.get_doc("Stock Entry", r2["name"])
	la("phiếu 2: 6 nối phiếu, 3 không nối", sorted((flt(x.qty), x.material_request or "", bool(x.material_request_item)) for x in se2.items),
		[(3.0, "", False), (6.0, mr.name, True)])
	la("sổ kho sau phiếu 2: kho xuất 17, kho nhận 13", (_ton(ma, kx), _ton(ma, kn)), (17.0, 13.0))
	d3 = _voi(_quyen(ct), lambda: chuyen_nhanh.dien_yeu_cau(kho_xuat=kx, kho_nhan=kn, ngay="hom_nay"))
	la("giao đủ thì không còn điền", (d3["phieu"], d3["dong"]), ([], []))
	g = _voi(_quyen(ct), lambda: chuyen_nhanh.goi_y(kho_xuat=kx, kho_nhan=kn))
	la("món chuyển hai lần giữa hai kho thành món hay chuyển", g["hay_chuyen"], 1)
	hc = _voi(_quyen(ct), lambda: chuyen_nhanh.dien_hay_chuyen(kho_xuat=kx, kho_nhan=kn))
	la("món hay chuyển: số 0 kèm tồn kho xuất", [(x["ma"], x["sl"], x["ton"], x["lan"]) for x in hc["dong"]], [(ma, 0, 17.0, 2)])
	# Phiếu yêu cầu của kho khác không được nối vào kho nhận này.
	kn2 = _kho(ct, "838k")
	try:
		_voi(_quyen(ct), lambda: xuat_kho.luu_dieu_chuyen(kho_xuat=kx, kho_nhan=kn2, dong=json.dumps([{"ma": ma, "sl": 1}]),
			yeu_cau_ch=json.dumps([mr.name])))
	except frappe.ValidationError as e:
		dung("phiếu yêu cầu khác kho nhận bị chặn có câu rõ: " + str(e)[:120], "không còn chờ giao cho kho nhận này" in str(e))
	else:
		raise AssertionError("Phiếu yêu cầu của kho khác phải bị chặn")
	la("chặn xong sổ kho không đổi", (_ton(ma, kx), _ton(ma, kn2)), (17.0, 0.0))
	frappe.clear_document_cache("Stock Settings")


def _pr_nhap(ct, ncc, ma, kho, so):
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
	po = _luu(frappe.get_doc(dict(doctype="Purchase Order", company=ct, supplier=ncc, currency="VND", conversion_rate=1,
		transaction_date=today(), schedule_date=today(),
		items=[dict(item_code=ma, qty=so, rate=1000, warehouse=kho, schedule_date=today())])))
	po.submit()
	pr = _luu(make_purchase_receipt(po.name))
	pr.reload()
	return pr


def _goi(pr, so):
	return {"doc": {"doctype": "Purchase Receipt", "name": pr.name, "modified": str(pr.modified),
		"custom_hinh_nhan_hang_1": "", "custom_hinh_nhan_hang_2": "", "custom_scan_bien_ban": ""},
		"dong": [{"dong": pr.items[0].name, "sl": so, "hsd": "", "giu": 0}]}


@ca("v838 hướng A thật: hai phiếu nháp cùng nhà cung cấp ghi sổ một lần; một phiếu hỏng thì lùi cả lô, phiếu kia vẫn nháp, kho không cộng")
def _nhan_gop():
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "838-NHAN")
	# Codex #807: nhà cung cấp GIẢ của ca, không dùng nhà cung cấp thật trên site.
	ncc = _luu(frappe.get_doc(dict(doctype="Supplier", supplier_name="KT838 NCC giả " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company"))).name
	a = _mon_thu("KT838-A-" + uuid.uuid4().hex[:8])
	b = _mon_thu("KT838-B-" + uuid.uuid4().hex[:8])
	p1, p2 = _pr_nhap(ct, ncc, a, kho, 5), _pr_nhap(ct, ncc, b, kho, 3)
	# Lô hỏng: phiếu sau bị người khác sửa (modified cũ) nên ghi_phieu_nhap chặn.
	hong = _goi(p2, 3)
	hong["doc"]["modified"] = "2000-01-01 00:00:00"
	try:
		nhan_hang.ghi_nhieu_phieu(json.dumps([_goi(p1, 5), hong]))
	except frappe.ValidationError as e:
		dung("lỗi gốc giữ nguyên lớp và câu: " + str(e)[:100], "Phiếu vừa được sửa" in str(e))
	else:
		raise AssertionError("Một phiếu hỏng thì cả lô phải ngã")
	la("lùi cả lô: hai phiếu vẫn nháp", (frappe.db.get_value("Purchase Receipt", p1.name, "docstatus"),
		frappe.db.get_value("Purchase Receipt", p2.name, "docstatus")), (0, 0))
	la("lùi cả lô: kho không cộng", (_ton(a, kho), _ton(b, kho)), (0.0, 0.0))
	ra = khong_nem("ghi gộp hai phiếu", lambda: nhan_hang.ghi_nhieu_phieu(json.dumps([_goi(p2, 2), _goi(p1, 5)])))
	if not ra:
		return
	la("trả đủ hai phiếu theo thứ tự tên", ra["phieu"], sorted([p1.name, p2.name]))
	la("hai phiếu đã ghi sổ", (frappe.db.get_value("Purchase Receipt", p1.name, "docstatus"),
		frappe.db.get_value("Purchase Receipt", p2.name, "docstatus")), (1, 1))
	la("kho cộng đúng số thực nhận (B nhận thiếu 2/3)", (_ton(a, kho), _ton(b, kho)), (5.0, 2.0))
	sle = frappe.db.count("Stock Ledger Entry", {"voucher_type": "Purchase Receipt", "voucher_no": ["in", [p1.name, p2.name]], "is_cancelled": 0})
	lai = nhan_hang.ghi_nhieu_phieu(json.dumps([_goi(p1, 5), _goi(p2, 2)]))
	la("bấm lại sau khi mất phản hồi: trả lại hai phiếu, không ghi lần hai", (lai["phieu"],
		frappe.db.count("Stock Ledger Entry", {"voucher_type": "Purchase Receipt", "voucher_no": ["in", [p1.name, p2.name]], "is_cancelled": 0})),
		(sorted([p1.name, p2.name]), sle))
	for p in (p1, p2):
		frappe.get_doc("Purchase Receipt", p.name).cancel()
	la("huỷ trả tồn", (_ton(a, kho), _ton(b, kho)), (0.0, 0.0))


# Cách ly Cài đặt kho (Codex #840 P1, loại 15): ca hướng B đặt allow_negative_stock; mọi ca
# của tệp chỉ đọc, ghi Stock Settings giả, không chạm dòng thật trong tabSingles.
nen.cai_dat_rieng_cho_tep(__name__, "Stock Settings")
