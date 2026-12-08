"""v740 ca TÍCH HỢP: tiền nộp thừa của khoản OnePay khách trả thẻ ngay trên web.

Codex #677 vòng 1: đường mới đọc bảng kê theo MÃ ĐƠN WEB (DW...-<lần>) rồi
quyết định số tiền được lập phiếu nộp thừa, tới phiếu chi. Tầng khung chốt
luật bằng DB giả; tầng này chạy trên MariaDB và ERPNext thật: câu đọc Don Web
theo số đơn Pancake, câu lọc "like DW...-%" của dòng bảng kê, xem tiền dư,
lập phiếu, sinh phiếu chi và ghi sổ phiếu chi để đối chiếu số tiền, chiều
Nợ/Có, đúng tài khoản.

Dữ liệu giả, cách ly (H8 loại 15): số đơn Pancake 7390001 (7 số, đơn thật
đang 5 số) nên không đọc trùng đơn web hay dòng bảng kê thật; mọi chứng từ
tạo trong điểm lưu và lùi lại (nen.py); Pancake không gọi thật.
"""

from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import hoan_tien
from vagabond import thanh_toan_web_thuan as ttt
from vagabond.doi_soat_vendor import DT_DONG
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.hang_tang_so_cai import tai_khoan

SO = "7390001"
DU = 220000


def _luu(d):
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d


def _khach():
	"""Khách riêng của ca: phiếu chi ghi sổ vào phải thu của khách này, không của khách thật."""
	return _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "Khách kiểm 740 " + frappe.generate_hash(length=6),
		"customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name


def _cau_hinh_thue(ct):
	"""Cấu hình thuế chung của site, để chứng minh ca không sửa (Codex #677 vòng 2)."""
	return (frappe.db.get_single_value("Accounts Settings", "add_taxes_from_taxes_and_charges_template"),
		frappe.db.get_single_value("Accounts Settings", "add_taxes_from_item_tax_template"),
		sorted(frappe.get_all("Sales Taxes and Charges Template", filters={"company": ct, "is_default": 1}, pluck="name")))


def _don():
	# Codex #677 vòng 2 (loại 15): không gọi _nen() của ca thuế 243 (sửa Accounts
	# Settings và mẫu thuế mặc định thật). Món, khách, hoá đơn đều của riêng ca.
	ct = nen.cong_ty()
	a = _mon(None)
	# Mẫu thuế riêng của ca, KHÔNG mặc định, chọn thẳng trên hoá đơn (luật thuế của app cho phép).
	tk = tai_khoan(ct, "33311", "Liability")
	mau = _luu(frappe.get_doc(dict(doctype="Sales Taxes and Charges Template", title="KIEM740-" + frappe.generate_hash(length=8),
		company=ct, is_default=0, taxes=[dict(charge_type="On Net Total", account_head=tk,
		description="VAT đã gồm giá", rate=8, included_in_print_rate=1)])))
	hd = frappe.get_doc(dict(
		doctype="Sales Invoice", company=ct, currency="VND", conversion_rate=1, customer=_khach(),
		taxes_and_charges=mau.name, taxes=[dict(charge_type="On Net Total", account_head=tk,
		description="VAT đã gồm giá", rate=8, included_in_print_rate=1)],
		custom_pancake_display_id=SO, remarks="Pancake #%s - Khách kiểm - 0900000739" % SO,
		items=[dict(item_code=a, qty=1, rate=934000)],
	))
	_luu(hd)
	hd.flags.ignore_permissions = True
	hd.submit()
	hd.reload()
	dw = frappe.new_doc("Vagabond Don Web")
	dw.trang_thai = "Dang gui"
	dw.pancake_display_id = SO
	dw.flags.ignore_permissions = True
	dw.flags.ignore_mandatory = True
	_luu(dw)
	d = _luu(frappe.get_doc(dict(doctype=DT_DONG, company=ct, vendor="OnePay", loai="ban", nhom="ban",
		ngay=today(), ma_tham_chieu=ttt.ma_dw(dw.name) + "-1", ma_don=ttt.ma_dw(dw.name) + "-1",
		tien_hang=flt(hd.grand_total) + DU, khoa="kiem-739-" + frappe.generate_hash(length=10),
		trang_thai_khop="Không thấy chứng từ")))
	return hd, dw, d


def _gia():
	return patch.multiple(hoan_tien, _sdt_don_pancake=lambda so: "0900000739",
		_don_cua_khach=lambda sdt: [SO],
		_khach_tren_don=lambda n, kh=None: {"ten": "Khách kiểm", "sdt": "0900000739"},
		_bao_ke_toan=lambda h, s: (0, []))


def _tk_ngan_hang(ct):
	"""Bank Account công ty của riêng ca (tk chi của Cài đặt trên site thật không đụng)."""
	from vagabond.ngan_hang import chuan_hoa_hoac_bao

	# Tài khoản sổ cái riêng của ca: một tài khoản sổ cái chỉ gắn được một Bank Account.
	cha = (frappe.db.get_value("Account", {"company": ct, "account_type": "Bank", "is_group": 0}, "parent_account")
		or frappe.db.get_value("Account", {"company": ct, "root_type": "Asset", "is_group": 1}, "name", order_by="lft desc"))
	gl = _luu(frappe.get_doc(dict(doctype="Account", company=ct, account_name="KT739 Tiền gửi " + frappe.generate_hash(length=6),
		parent_account=cha, account_currency="VND", account_type="Bank", is_group=0))).name
	ba = _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "KT739 " + frappe.generate_hash(length=6),
		"bank": chuan_hoa_hoac_bao("MB"), "company": ct, "is_company_account": 1, "account": gl,
		"bank_account_no": "739" + frappe.generate_hash(length=9)}))
	return ba.name, gl


@ca("v740 thật: đơn web khách trả thẻ OnePay dư 220.000 (bảng kê mang mã đơn web): xem thấy dư, lập phiếu, phiếu chi ghi sổ Nợ phải thu khách, Có tiền gửi ngân hàng đúng 220.000")
def _tien_du_don_web():
	thue_truoc = _cau_hinh_thue(nen.cong_ty())
	kq_dung = khong_nem("dựng đơn, đơn web, dòng bảng kê", _don)
	if not kq_dung:
		return
	hd, dw, dong = kq_dung
	ba, gl = khong_nem("tài khoản ngân hàng của ca", lambda: _tk_ngan_hang(hd.company)) or (None, None)
	nh = frappe.db.get_value("Bank Account", ba, "bank") if ba else None
	with _gia():
		t = khong_nem("xem tiền dư", lambda: hoan_tien.xem_tien_du(hd.name)) or {}
		la("thấy dư ngay, không cần chọn đơn cũ", (t.get("duoc"), flt(t.get("tran")), flt(t.get("onepay"))),
			(1, float(DU), flt(hd.grand_total) + DU))
		kq = khong_nem("lập phiếu", lambda: hoan_tien.tao_tien_du(hd.name, ly_do="Khac", dien_giai="Ca kiểm v740",
			so_tien=DU, ten_tk="KHACH KIEM", so_tk="0123456789", ngan_hang=nh)) or {}
	if kq.get("ho_so"):
		nen._DA_TAO.append((hoan_tien.DT, kq["ho_so"]))
	la("phiếu đúng số tiền", flt(frappe.db.get_value(hoan_tien.DT, kq.get("ho_so"), "so_tien")), float(DU))
	if not (kq.get("ho_so") and ba):
		return
	ho_so = frappe.get_doc(hoan_tien.DT, kq["ho_so"])
	with patch.object(hoan_tien, "tk_chi", lambda cong_ty=None: ba):
		r = khong_nem("sinh phiếu chi", lambda: hoan_tien._sinh_chung_tu(ho_so)) or {}
	pe_ten = r.get("phieu_chi")
	dung("có phiếu chi", bool(pe_ten))
	if not pe_ten:
		return
	nen._DA_TAO.append(("Payment Entry", pe_ten))
	pe = frappe.get_doc("Payment Entry", pe_ten)
	la("phiếu chi nháp, trả khách, đúng số", (pe.docstatus, pe.payment_type, pe.party, flt(pe.paid_amount)),
		(0, "Pay", hd.customer, float(DU)))
	pe.flags.ignore_permissions = True
	try:
		pe.submit()
		loi = ""
	except frappe.ValidationError as e:
		loi = nen.cau_loi(e)
	dung("chưa đính kèm Uỷ nhiệm chi thì chưa ghi sổ được: " + loi, "Uỷ nhiệm chi" in loi)
	# Kế toán đính kèm UNC (tệp ngoài, không ghi đĩa; lùi cùng điểm lưu) rồi ghi sổ.
	khong_nem("đính kèm UNC", lambda: _luu(frappe.get_doc(dict(doctype="File", file_name="kiem-739-unc.pdf",
		file_url="https://example.com/kiem-739-unc.pdf", attached_to_doctype="Payment Entry", attached_to_name=pe.name))))
	pe = frappe.get_doc("Payment Entry", pe_ten)
	pe.flags.ignore_permissions = True
	khong_nem("kế toán ghi sổ phiếu chi", pe.submit)
	so = nen.so_cai_cua(pe)
	tk_phai_thu = hd.debit_to
	la("Nợ phải thu của khách", sorted((x.account, x.party, flt(x.debit), flt(x.credit)) for x in so if flt(x.debit)),
		[(tk_phai_thu, hd.customer, float(DU), 0.0)])
	la("Có tiền gửi ngân hàng", sorted((x.account, flt(x.debit), flt(x.credit)) for x in so if flt(x.credit)),
		[(gl, 0.0, float(DU))])
	# Loại 15: tiền khách đã trả chỉ đọc đúng dòng bảng kê của ca, không lẫn dòng thật nào trên site.
	la("chỉ đọc dòng của ca", hoan_tien._onepay_da_ve(hd)[1], [dong.ma_tham_chieu])
	la("cấu hình thuế chung và mẫu thuế mặc định của site giữ nguyên", _cau_hinh_thue(hd.company), thue_truoc)
