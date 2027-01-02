"""v1266 chạy thật trong điểm lưu: doanh thu 5112, 5113 và phải thu ghi thẳng theo kênh.

Cổng kế toán H10.5: mỗi ca đối chiếu tổng hoá đơn tới số tiền, chiều Nợ/Có và đúng tài khoản trên GL Entry,
sổ công nợ khách (Payment Ledger Entry) và dư nợ hoá đơn. Chính sách tự động: anh Việt chọn 30/12/2026.
Không xuất HĐĐT. Cài đặt dùng bản riêng của ca (cuối tệp).
"""
import frappe
from frappe.utils import add_days, flt, today

from vagabond import can_tru_phi, hach_toan_ban as B, hoan_tien
from vagabond.khung.kiem_that import nen, thu_can_tru_phi_673 as phi673
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon, _nen
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _luu, _tk

ST = "Vagabond Settings"
SI = "Sales Invoice"


def _moc(dt=None, pt=None):
	frappe.db.set_single_value(ST, B.O_DT_TU, dt)
	frappe.db.set_single_value(ST, B.O_PT_TU, pt)


def _khai(ct, pt, tk):
	m = frappe.get_doc("Mode of Payment", pt)
	m.set("accounts", [d for d in m.accounts if d.company != ct])
	if tk:
		m.append("accounts", dict(company=ct, default_account=tk))
	# Dựng đúng tình trạng site: dòng tài khoản đã khai từ trước. ERPNext mới chỉ cho LƯU LẠI khi loại tài khoản là
	# Bank, Cash, Receivable; dòng đang có vẫn hạch toán như cũ, nên ca này không qua phép soát lúc lưu.
	m.flags.ignore_validate = True
	m.save(ignore_permissions=True)


def _khach():
	return _luu(frappe.get_doc(dict(doctype="Customer", customer_name="Khách kiểm 1266 " + frappe.generate_hash(length=8),
		customer_type="Individual", customer_group=frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		territory=frappe.db.get_value("Territory", {"is_group": 0}, "name")))).name


def _hd(ct, mau, pt, dong, ngay=None, ghi=True, khach=None, **them):
	d = frappe.get_doc(dict(doctype=SI, company=ct, currency="VND", conversion_rate=1, customer=khach or _khach(),
		set_posting_time=1, posting_date=ngay or today(), due_date=ngay or today(), taxes_and_charges=mau.name, ignore_pricing_rule=1,
		vgb_pt_thanh_toan=pt, items=[dict(item_code=m, qty=1, rate=g) for m, g in dong], **them))
	_luu(d)
	d.flags.ignore_permissions = True
	if ghi:
		d.submit()
		d.reload()
	return d


def _gl(dt, ten):
	ra = {}
	for x in frappe.get_all("GL Entry", filters={"voucher_type": dt, "voucher_no": ten, "is_cancelled": 0},
			fields=["account", "party", "debit", "credit"], limit_page_length=0):
		k = (x.account, x.party or "")
		ra[k] = round(ra.get(k, 0) + flt(x.debit) - flt(x.credit), 2)
	return {k: v for k, v in ra.items() if v}


def _ple(ten):
	return round(sum(flt(x) for x in frappe.get_all("Payment Ledger Entry", filters={"against_voucher_no": ten, "delinked": 0},
		pluck="amount", limit_page_length=0)), 2)


def _so_du(tk):
	return round(flt(frappe.db.sql("select sum(debit-credit) from `tabGL Entry` where account=%s and is_cancelled=0", tk)[0][0]), 2)


def _dung():
	ct, vat, mau = _nen()
	return ct, vat, mau, phi673._tk_cho(ct), _mon(vat)


@ca("v1266 đơn GrabFood: Nợ thẳng tài khoản Grab đủ tổng tiền, không kèm khách, hết nợ khách; huỷ đảo về 0")
def _grab():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_moc(pt=today())
	hd = _hd(ct, mau, "GrabFood", [(mon, 108000)])
	la("tổng", hd.grand_total, 108000)
	gl = _gl(SI, hd.name)
	la("Nợ tài khoản đối tác, không đối tượng", gl.get((tk, "")), 108000)
	la("không Nợ khách", [k for k in gl if k[0] == hd.debit_to], [])
	la("Có thuế", gl.get((vat, "")), -8000)
	la("Có doanh thu", gl.get((hd.items[0].income_account, "")), -100000)
	la("cân sổ", round(sum(gl.values()), 2), 0)
	la("dư nợ, trạng thái", (flt(hd.outstanding_amount), hd.status), (0.0, "Paid"))
	la("sổ công nợ khách không có dòng", _ple(hd.name), 0)
	la("dấu trên hoá đơn", (hd.get(B.O_TK), flt(hd.get(B.O_TIEN))), (tk, 108000.0))
	moi = frappe.get_doc(SI, hd.name).get_gl_entries()
	la("tính lại bản đồ sổ vẫn một dòng đối tác", [(d.account, d.party, flt(d.debit)) for d in moi if d.account in (tk, hd.debit_to)],
		[(tk, None, 108000.0)])
	_moc()
	la("tắt ngày rồi tính lại: tờ cũ giữ nguyên", [d.account for d in frappe.get_doc(SI, hd.name).get_gl_entries() if d.account == hd.debit_to], [])
	hd.flags.ignore_permissions = True
	hd.cancel()
	la("huỷ: tài khoản đối tác về 0", _so_du(tk), 0)


@ca("v1266 tiền đối tác chuyển về: Nợ ngân hàng / Có tài khoản đối tác không đối tượng thì tài khoản hết dư")
def _tien_ve():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "OnePay", tk)
	_moc(pt=today())
	_hd(ct, mau, "OnePay", [(mon, 216000)])
	nh = _luu(frappe.get_doc(dict(doctype="Account", company=ct, account_name="KT1266 ngân hàng " + frappe.generate_hash(length=6),
		parent_account=frappe.db.get_value("Account", tk, "parent_account"), account_type="Bank", account_currency="VND", is_group=0))).name
	je = _luu(frappe.get_doc(dict(doctype="Journal Entry", voucher_type="Journal Entry", company=ct, posting_date=today(), accounts=[
		dict(account=nh, debit_in_account_currency=216000), dict(account=tk, credit_in_account_currency=216000)])))
	je.submit()
	la("tài khoản đối tác", _so_du(tk), 0)


@ca("v1266 đơn thẻ đã ứng trước một phần: ứng trước cấn nợ khách, phần còn lại mới ghi đối tác")
def _ung_truoc():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "Thẻ - ShinhanBank", tk)
	_moc(pt=today())
	khach = _khach()
	kho_tien = frappe.db.get_value("Account", {"company": ct, "account_type": "Cash", "is_group": 0, "disabled": 0}, "name")
	hd = _hd(ct, mau, "Thẻ - ShinhanBank", [(mon, 1080000)], ghi=False, khach=khach)
	je = _luu(frappe.get_doc(dict(doctype="Journal Entry", voucher_type="Journal Entry", company=ct, posting_date=today(), accounts=[
		dict(account=kho_tien, debit_in_account_currency=300000),
		dict(account=hd.debit_to, party_type="Customer", party=khach, credit_in_account_currency=300000, is_advance="Yes")])))
	je.submit()
	hd.set("advances", [])
	hd.append("advances", dict(reference_type="Journal Entry", reference_name=je.name, reference_row=je.accounts[1].name,
		advance_amount=300000, allocated_amount=300000, ref_exchange_rate=1))
	hd.save(ignore_permissions=True)
	la("còn phải thu trước khi ghi", flt(hd.outstanding_amount), 780000)
	hd.submit()
	hd.reload()
	gl = _gl(SI, hd.name)
	la("đối tác", gl.get((tk, "")), 780000)
	la("khách", gl.get((hd.debit_to, khach)), 300000)
	la("hết nợ", (flt(hd.outstanding_amount), _ple(hd.name)), (0.0, 0))


@ca("v1266 không đổi: chuyển khoản, công nợ, hình thức chưa khai tài khoản, ghi trước ngày bật, ô ngày trống")
def _giu_131():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_khai(ct, "ShopeeFood", None)
	for nhan, moc, pt, ngay in (("chuyển khoản", today(), "Chuyển khoản", None), ("công nợ", today(), "Công nợ", None),
			("chưa khai", today(), "ShopeeFood", None), ("trước ngày bật", today(), "GrabFood", add_days(today(), -1)),
			("ô trống", None, "GrabFood", None)):
		_moc(pt=moc)
		hd = _hd(ct, mau, pt, [(mon, 108000)], ngay=ngay)
		gl = _gl(SI, hd.name)
		la(nhan + ": Nợ khách", gl.get((hd.debit_to, hd.customer)), 108000)
		la(nhan + ": còn nợ, không dấu", (flt(hd.outstanding_amount), hd.get(B.O_TK) or None), (108000.0, None))


@ca("v1266 đơn nhiều dòng thanh toán: phiếu thu đã ghi tài khoản đối tác, hoá đơn không ghi lần hai")
def _nhieu_dong():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "OnePay", tk)
	_khai(ct, "Tiền mặt", frappe.db.get_value("Account", {"company": ct, "account_type": "Cash", "is_group": 0, "disabled": 0}, "name"))
	_moc(pt=today())
	hd = _hd(ct, mau, "OnePay", [(mon, 1080000)], vgb_thanh_toan_nhieu=[dict(pt="OnePay", so_tien=700000), dict(pt="Tiền mặt", so_tien=380000)])
	for p in frappe.get_all("Payment Entry Reference", filters={"reference_name": hd.name}, pluck="parent"):
		nen._DA_TAO.append(("Payment Entry", p))
	la("hoá đơn Nợ khách đủ", _gl(SI, hd.name).get((hd.debit_to, hd.customer)), 1080000)
	la("đối tác đúng một lần", _so_du(tk), 700000)
	la("hết nợ", flt(frappe.db.get_value(SI, hd.name, "outstanding_amount")), 0)


@ca("v1266 trả hàng đơn OnePay: Có 131 của khách, lập được phiếu chi hoàn đúng tiền; tờ gốc giữ nguyên")
def _tra_the():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "OnePay", tk)
	_moc(pt=today())
	hd = _hd(ct, mau, "OnePay", [(mon, 1080000)])
	kho = frappe.db.get_value("Warehouse", {"company": ct, "is_group": 0}, "name")
	tra = hoan_tien._lap_hoa_don_tra(hd, kho, "Kiểm", "KT1266", so_tien=540000)
	nen._DA_TAO.append((SI, tra.name))
	tra.reload()
	la("Có khách", _gl(SI, tra.name).get((hd.debit_to, hd.customer)), -540000)
	la("dư tờ trả", flt(tra.outstanding_amount), -540000)
	la("đối tác còn nguyên", _so_du(tk), 1080000)
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
	pe = get_payment_entry(SI, tra.name)
	la("phiếu chi hoàn", (pe.payment_type, abs(flt(pe.paid_amount))), ("Pay", 540000.0))


@ca("v1266 trả hàng đơn Grab trên Desk: Có tài khoản Grab, hai lần không quá tiền tờ gốc; luồng Hoàn tiền thì Có 131")
def _tra_grab():
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_moc(pt=today())
	hd = _hd(ct, mau, "GrabFood", [(mon, 1080000)])
	tra = make_sales_return(hd.name)
	_luu(tra)
	tra.flags.ignore_permissions = True
	tra.submit()
	tra.reload()
	gl = _gl(SI, tra.name)
	la("Có Grab", gl.get((tk, "")), -1080000)
	la("không đụng khách", [k for k in gl if k[0] == hd.debit_to], [])
	la("dư tờ trả, tờ gốc", (flt(tra.outstanding_amount), flt(frappe.db.get_value(SI, hd.name, "outstanding_amount"))), (0.0, 0.0))
	la("tài khoản Grab về 0", _so_du(tk), 0)
	hd2 = _hd(ct, mau, "GrabFood", [(mon, 1080000)])
	tra2 = hoan_tien._lap_hoa_don_tra(hd2, frappe.db.get_value("Warehouse", {"company": ct, "is_group": 0}, "name"), "Kiểm", "KT1266")
	nen._DA_TAO.append((SI, tra2.name))
	la("tiệm chi lại khách thì Có 131", _gl(SI, tra2.name).get((hd.debit_to, hd2.customer)), -1080000)


@ca("v1266 tờ gốc ghi 131 trước ngày bật: trả hàng sau ngày bật vẫn 131 và giữ tài khoản doanh thu tờ gốc")
def _tra_to_cu():
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_moc()
	hd = _hd(ct, mau, "GrabFood", [(mon, 108000)], ngay=add_days(today(), -1))
	tk5112 = _tk(ct, "5112", "Doanh thu thành phẩm", "Income")
	_luu(frappe.get_doc(dict(doctype="Item Default", parent=mon, parenttype="Item", parentfield="item_defaults", company=ct,
		income_account=tk5112)))
	_moc(dt=today(), pt=today())
	tra = make_sales_return(hd.name)
	_luu(tra)
	tra.flags.ignore_permissions = True
	tra.submit()
	gl = _gl(SI, tra.name)
	la("Có khách", gl.get((hd.debit_to, hd.customer)), -108000)
	la("Nợ đúng tài khoản doanh thu tờ gốc", gl.get((hd.items[0].income_account, "")), 100000)


@ca("v1266 tách doanh thu trên sổ: bánh 5112, dịch vụ 5113, hàng mua 5111, khai riêng ở Món thắng; trước ngày bật giữ mặc định")
def _doanh_thu():
	ct, vat, mau, tk, _x = _dung()
	so = {s: _tk(ct, s, "Doanh thu", "Income") for s in B.DT_QUAN_LY}
	frappe.db.set_value("Company", ct, "default_income_account", so["5111"])
	frappe.clear_document_cache("Company", ct)
	nhom = {}
	for ten in ("Thành phẩm Bánh", "Dịch vụ Bán hàng", "Nhóm mua bán lại KT1266"):
		if not frappe.db.exists("Item Group", ten):
			_luu(frappe.get_doc(dict(doctype="Item Group", item_group_name=ten, is_group=1,
				parent_item_group=frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["in", ["", None]]}, "name"))))
		con = "KT1266 " + frappe.generate_hash(length=8)
		if frappe.db.get_value("Item Group", ten, "is_group"):
			_luu(frappe.get_doc(dict(doctype="Item Group", item_group_name=con, parent_item_group=ten, is_group=0)))
			nhom[ten] = con
		else:
			nhom[ten] = ten
	mon = {}
	for ten, n in nhom.items():
		mon[ten] = _mon(vat)
		frappe.db.set_value("Item", mon[ten], "item_group", n)
		frappe.clear_document_cache("Item", mon[ten])
	rieng = _mon(vat)
	it = frappe.get_doc("Item", rieng)
	it.set("item_defaults", [dict(company=ct, income_account=so["5113"])])
	it.save(ignore_permissions=True)
	dong = [(mon["Thành phẩm Bánh"], 108000), (mon["Dịch vụ Bán hàng"], 216000), (mon["Nhóm mua bán lại KT1266"], 324000), (rieng, 432000)]
	_moc(dt=today())
	hd = _hd(ct, mau, "Công nợ", dong)
	gl = _gl(SI, hd.name)
	la("5112 bánh", gl.get((so["5112"], "")), -100000)
	la("5113 dịch vụ và món khai riêng", gl.get((so["5113"], "")), -600000)
	la("5111 hàng mua", gl.get((so["5111"], "")), -300000)
	la("thuế không đổi", gl.get((vat, "")), -80000)
	la("Nợ khách", gl.get((hd.debit_to, hd.customer)), 1080000)
	# Nháp lập cho ngày bật, kế toán lùi ngày về trước mốc: trả về tài khoản mặc định.
	nhap = _hd(ct, mau, "Công nợ", dong[:1], ghi=False)
	la("nháp 5112", nhap.items[0].income_account, so["5112"])
	nhap.posting_date = nhap.due_date = add_days(today(), -1)
	nhap.save(ignore_permissions=True)
	nhap.submit()
	la("lùi ngày về 5111", _gl(SI, nhap.name).get((so["5111"], "")), -100000)


@ca("v1266 cấn phí Grab sau khi tách kênh: Nợ 331 / Có thẳng tài khoản Grab, không đòi dư nợ khách")
def _can_phi():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_moc(pt=today())
	si = phi673._si(ct)
	la("đơn đã hết nợ khách", flt(si.outstanding_amount), 0)
	truoc = _so_du(tk)
	ca_ = phi673._Ca()
	ca_.nguon.add(phi673._nguon_dong(ct, [("ban", 200000, si.name)]))
	pi = phi673._hoa_don_mua(200000, phi673._ncc())
	phieu = None
	try:
		with phi673._cach_ly(ca_):
			kq = can_tru_phi.lap(hoa_don=pi.name, doi_tac="grab", loai="don", tu=str(frappe.utils.get_first_day(today())), den=today())
			phieu = frappe.get_doc(can_tru_phi.DT, kq["name"])
			nen._DA_TAO.append((phieu.doctype, phieu.name))
			ca_.phieu.add(phieu.name)
			kq = can_tru_phi.xac_nhan(phieu.name)
			nen._DA_TAO.append(("Journal Entry", kq["but_toan"]))
			la("đã cấn", kq["trang_thai"], "Đã cấn trừ")
			la("sổ cái", _gl("Journal Entry", kq["but_toan"]), {(pi.credit_to, pi.supplier): 200000.0, (tk, ""): -200000.0})
			la("Grab còn nợ tiệm đúng phần sau phí", _so_du(tk), truoc - 200000)
	finally:
		if phieu:
			phi673._don_tep(phieu)


@ca("v1266 Grab Dine-Out dùng chung tài khoản GrabFood dù hình thức khai tài khoản ngân hàng")
def _dine_out():
	ct, vat, mau, tk, mon = _dung()
	_khai(ct, "GrabFood", tk)
	_moc(pt=today())
	la("tài khoản", B.tk_kenh(ct, "Grab Dine-Out"), tk)
	hd = _hd(ct, mau, "Grab Dine-Out", [(mon, 108000)])
	la("Nợ Grab", _gl(SI, hd.name).get((tk, "")), 108000)


@ca("v1266 bản vá: điền hai ô ngày còn trống, giữ ngày kế toán đã đặt, chạy lại không đổi")
def _ban_va():
	from vagabond.patches import v1266_hach_toan_ban_2027 as v
	frappe.db.set_single_value(ST, B.O_PT_TU, "2027-02-01")
	la("điền một ô", v.execute(), 1)
	doc = lambda o: str(frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (ST, o))[0][0])
	la("ngày tách doanh thu", doc(B.O_DT_TU), "2027-01-01")
	la("giữ ngày đã đặt", doc(B.O_PT_TU), "2027-02-01")
	la("chạy lại", v.execute(), 0)


nen.cai_dat_rieng_cho_tep(__name__, ST)
