# -*- coding: utf-8 -*-
"""v1394 bench: hết ngày, tờ còn thiếu thông tin vẫn ghi sổ THẬT.

Cổng kế toán H10.5. Chính sách tự động anh Việt chốt 02/01/2027: không phép kiểm nào được chặn xuất hoá đơn, sai thì
huỷ hoặc xuất bù. Đối chiếu từ tờ nháp tới sổ cái: Nợ phải thu đúng tổng, Có doanh thu, Có thuế đúng tài khoản, KHÔNG
tự sinh phiếu thu, KHÔNG giữ khoản tiền nào của ngân hàng. Chỉ chạm bill của ca, quầy KT1229, không phát hành
hoá đơn điện tử."""
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import ban_hang, xuat_khong_chan
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bill_quay_cu_1229 import _bill, _chay
from vagabond.khung.kiem_that.thu_don_hom_truoc_1132 import NAY, QUA, _don, _lam
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _ref():
	return "FTKT1391" + frappe.generate_hash(length=8).upper()


def _sao_ke(ba, ref, tien, mo_ta="tien kiem 1391"):
	gd = frappe.get_doc({"doctype": "Bank Transaction", "date": QUA, "bank_account": ba, "deposit": flt(tien), "withdrawal": 0,
		"currency": "VND", "description": mo_ta, "reference_number": ref, "transaction_id": ref})
	gd.insert(ignore_permissions=True)
	_DA_TAO.append((gd.doctype, gd.name))
	return gd.name


def _ghi(hd):
	"""Đi đúng đường của máy: chuyển ngày, xếp, rồi lượt riêng ghi sổ. Trả tờ đã đọc lại."""
	ket, xep = _chay([hd])
	la("chuyển và xếp", (ket and ket["keo"], ket and ket["loi"], len(xep)), ([hd.name], [], 1))
	la("ghi sổ xong", _lam(xep[0]), (1, 0, ""))
	hd.reload()
	return hd


def _so_dung(nhan, hd, thieu):
	la(nhan + ": đã ghi sổ hôm nay, giữ ngày bán", (hd.docstatus, str(hd.posting_date), str(hd.vgb_ngay_ban)), (1, str(NAY), str(QUA)))
	theo = {}
	for d in _gl(hd):
		theo[d.account] = round(theo.get(d.account, 0) + flt(d.debit) - flt(d.credit), 2)
	thue = round(sum(flt(t.base_tax_amount_after_discount_amount) for t in hd.taxes), 2)
	dt = round(sum(flt(i.base_net_amount) for i in hd.items), 2)
	tong = round(flt(hd.base_rounded_total or hd.base_grand_total), 2)
	mong = {hd.debit_to: tong, hd.items[0].income_account: -dt, hd.taxes[0].account_head: -thue}
	la(nhan + ": Nợ phải thu, Có doanh thu, Có thuế", {k: theo.get(k) for k in mong}, mong)
	dung(nhan + ": có thuế thật", thue > 0)
	la(nhan + ": tài khoản phải thu là tài khoản khách hàng", frappe.db.get_value("Account", hd.debit_to, "account_type"), "Receivable")
	la(nhan + ": sổ cái cân", round(sum(theo.values()), 2), 0)
	la(nhan + ": còn nợ đủ, không tự thu", flt(hd.outstanding_amount), tong)
	la(nhan + ": không phiếu thu nào", frappe.db.count("Payment Entry Reference", {"reference_name": hd.name}), 0)
	la(nhan + ": không giữ khoản ngân hàng nào", hd.get("vgb_gd_sepay") or "", "")
	la(nhan + ": ghi đúng điều còn thiếu", hd.get(xuat_khong_chan.O), ",".join(thieu))


@ca("v1394 bench: bill quầy thiếu phương thức, chuyển khoản chưa thấy tiền, thiếu số dư, công nợ chưa chọn khách vẫn ghi sổ; cả tiền nằm ở phải thu")
def _bon_kieu():
	for pt in ("Số dư trả trước", "Công nợ"):
		if not frappe.db.exists("Mode of Payment", pt):
			frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": pt, "type": "General"}).insert(ignore_permissions=True)
	hd = _bill(pt="", ma="")
	_so_dung("chưa chọn phương thức", _ghi(hd), ["chua_pt"])
	hd = _bill(pt="Chuyển khoản", ma=_ref())
	_so_dung("chưa thấy tiền", _ghi(hd), ["chua_ve_tien"])
	hd = _bill()
	frappe.db.set_value("Sales Invoice", hd.name, "vgb_pt_thanh_toan", "Số dư trả trước")
	dung("thiếu số dư: vẫn ghi sổ, có ghi lại", "thieu_so_du" in str(_ghi(hd).get(xuat_khong_chan.O)) and hd.docstatus == 1)
	# Site mới đặt mã khách theo số chạy nên tên khách lẻ khác mã; trên site thật hai thứ trùng nhau.
	le = ban_hang._khach_le()
	hd = _bill()
	frappe.db.set_value("Sales Invoice", hd.name, {"vgb_pt_thanh_toan": "Công nợ", "customer": le})
	with patch.object(ban_hang, "KHACH_LE", le):
		_ghi(hd)
	dung("công nợ khách lẻ: vẫn ghi sổ, có ghi lại", "thieu_khach_no" in str(hd.get(xuat_khong_chan.O)) and hd.docstatus == 1)


@ca("v1394 bench: tiền về sai ngân hàng, hai bill một khoản tiền, khoản ghi hai mã: bill nào cũng ghi sổ, khoản tiền chỉ một bill giữ hoặc không ai giữ")
def _tien():
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name
	r = _ref()
	sai = _bill(pt="Chuyển khoản - Shinhan", ma=r)
	_sao_ke(ba, r, sai.grand_total)
	_so_dung("sai ngân hàng", _ghi(sai), ["chua_ve_tien"])
	r = _ref()
	dau, sau = _bill(pt="Chuyển khoản", ma=r), _bill(pt="Chuyển khoản", ma=r)
	gd = _sao_ke(ba, r, dau.grand_total)
	_ghi(dau)
	la("bill đầu giữ khoản tiền, không thiếu gì", (gd in str(dau.vgb_gd_sepay), dau.get(xuat_khong_chan.O) or ""), (True, ""))
	_so_dung("bill sau", _ghi(sau), ["chua_ve_tien"])
	ma_a, ma_b = ("TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5)) for _ in range(2))
	dung("hai mã riêng, chưa bill nào dùng", ma_a != ma_b and not frappe.db.exists("Sales Invoice", {"vgb_ma_tham_chieu": ["in", [ma_a, ma_b]]}))
	a = _bill(pt="Chuyển khoản", ma=ma_a)
	_sao_ke(ba, _ref(), a.grand_total, "QR %s %s" % (ma_a, ma_b))
	_so_dung("khoản hai mã", _ghi(a), ["chua_ve_tien"])


@ca("v1394 bench: đơn Sales chưa chọn phương thức của hôm trước cũng đi; đơn đủ thông tin không bị ghi dấu thiếu")
def _sales():
	hd = _don(pt="", ma="")
	_ghi(hd)
	dung("ghi sổ, có ghi lại", hd.docstatus == 1 and "chua_pt" in str(hd.get(xuat_khong_chan.O)))
	la("sổ cái cân", round(sum(flt(d.debit) - flt(d.credit) for d in _gl(hd)), 2), 0)
	du = _ghi(_bill())
	la("đơn đủ", du.get(xuat_khong_chan.O) or "", "")


@ca("v1394 bench: nhân viên bấm Ghi sổ giữa ngày không bị chặn và được nhắc bổ sung; lưu đơn thiếu phương thức vẫn được nhắc như cũ")
def _bam_tay():
	hd = _bill(pt="", ma="", ngay=NAY)
	with patch.object(ban_hang, "_kiem_quyen_ghi_so", lambda *a, **k: None), patch.object(ban_hang, "_tu_xuat_hddt", lambda *a, **k: (0, None)):
		kq = ban_hang.pos_ghi_so(hd.name)
	hd.reload()
	la("đã ghi sổ", hd.docstatus, 1)
	dung("trả câu nhắc", "phương thức" in str(kq.get("thieu")))
