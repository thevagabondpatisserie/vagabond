"""v1253 ca TÍCH HỢP: bật trả cuối kỳ thì đơn sỉ đang chờ chuyển khoản thành đơn công nợ, tới tận sổ cái.

Khách, món, đơn đều GIẢ, dựng qua đúng cửa của app, mọi thứ lùi về điểm lưu. Hàm nhịp quet() đọc
toàn hệ thống nên ca không gọi, chỉ gọi trên đơn và khách của ca. Đường ghi sổ không đổi: người bán
vẫn bấm Giao hàng và xuất hoá đơn, ca đối chiếu số tiền, chiều Nợ Có và tài khoản (H10.5).
"""

import frappe
from frappe.utils import add_days, flt, today

from vagabond import banh_si as bs, so_don
from vagabond.khung.kiem_that.nen import _DA_TAO, _mot, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _chot, _dong_giu, _lap, _nen
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_thiet_ke_rieng_630 import _sao_ke, _tien_mat


def _vd(so):
	return frappe.get_all("Van Don", filters={"don_si": so.name}, fields=["name", "trang_thai", "tien_thu_ho"])


def _tt(so):
	return frappe.db.get_value("Sales Order", so.name, "vgb_si_tt")


@ca("v1253 thật: đơn chờ chuyển khoản, bật cuối kỳ thì thành công nợ, có vận đơn, giữ chỗ Bếp; giao ra hoá đơn nợ đúng 131, 511, 3331, không cấn ứng trước của khách")
def _chuyen():
	cty, ma, kho, kh = _nen(0, "Khách sỉ kiểm 1253 A")
	so = _lap(kh, ma, 3)
	if not so:
		return
	_chot(so)
	la("trước khi bật: chờ chuyển khoản, chưa có vận đơn", (_tt(so), bs.tom_tat(so.name)["trang_thai"], _vd(so)), ("Trả trước", "cho_tt", []))
	# Khách có sẵn một khoản ứng trước không ghi đơn nào: không được tự cấn vào hoá đơn công nợ.
	khac = frappe.get_doc({"doctype": "Payment Entry", "payment_type": "Receive", "company": cty, "party_type": "Customer", "party": kh.name,
		"paid_amount": 300000, "received_amount": 300000, "posting_date": today(), "reference_no": "KT1253-KHAC", "reference_date": today(),
		"paid_to": _mot("Account", {"company": cty, "account_type": "Cash", "is_group": 0, "disabled": 0})})
	khac.setup_party_account_field()
	khac.set_missing_values()
	khac.insert(ignore_permissions=True)
	_DA_TAO.append((khac.doctype, khac.name))
	khac.submit()
	kq = khong_nem("bật trả cuối kỳ", lambda: bs.luu_khach(kh.name, cuoi_ky=1))
	la("báo đúng đơn", (kq or {}).get("don_cong_no"), [so.vgb_si_ma])
	x = bs.tom_tat(so.name)
	la("thành công nợ, chờ giao, vào Bếp từ hôm nay", (_tt(so), x["trang_thai"], x["con_lai"], x["vao_bep"]), ("Công nợ", "cho_giao", 0, today()))
	la("một vận đơn, không thu hộ", [(v.trang_thai, flt(v.tien_thu_ho)) for v in _vd(so)], [("Chờ giao", 0.0)])
	la("giữ chỗ ở ngày làm", sorted(_dong_giu(so, str(add_days(today(), 2)))), sorted(d.name for d in so.items))
	la("đổi cách trả không sinh bút toán", frappe.db.count("GL Entry", {"voucher_no": so.name}), 0)
	la("chạy lại không đổi gì", (khong_nem("lại", lambda: bs.sang_cong_no(so.name)), khong_nem("bật lại", lambda: bs.luu_khach(kh.name, cuoi_ky=1)).get("don_cong_no"), len(_vd(so))), ("", [], 1))
	r = [d for d in so_don._doc_si(today(), str(add_days(today(), 7))) if d["mo"] == so.name]
	la("màn Đơn hàng Madeleine: một dòng, chữ công nợ, phân công được", [(d["cong_no"], d["phan_cong"], d["cho_xep"]) for d in r], [(1, 1, 0)])
	g = khong_nem("giao hàng", lambda: bs.giao_hang(so.name, kho))
	if not g:
		return
	_DA_TAO.extend([("Delivery Note", g["phieu_giao"]), ("Sales Invoice", g["hoa_don"])])
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("hoá đơn công nợ hạn 15 ngày", (si.docstatus, si.vgb_pt_thanh_toan, str(si.due_date), flt(si.outstanding_amount), len(si.advances)),
		(1, "Công nợ", str(add_days(today(), 15)), 81000.0, 0))
	khac.reload()
	la("ứng trước khác còn nguyên", flt(khac.unallocated_amount), 300000.0)
	gl = frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0}, fields=["account", "party", "debit", "credit"])
	no = [(e.account, e.party, flt(e.debit)) for e in gl if flt(e.debit)]
	la("Nợ phải thu đúng khách, đúng số", no, [(si.debit_to, kh.name, 81000.0)])
	la("tài khoản phải thu", frappe.db.get_value("Account", si.debit_to, "account_type"), "Receivable")
	thue = {d.account_head for d in si.taxes}
	co_thue = sum(flt(e.credit) for e in gl if e.account in thue)
	co_dt = [e for e in gl if flt(e.credit) and e.account not in thue]
	la("Có thuế đúng số", co_thue, flt(si.total_taxes_and_charges))
	la("Có doanh thu đúng số", sum(flt(e.credit) for e in co_dt), 81000.0 - flt(si.total_taxes_and_charges))
	dung("có thuế", co_thue > 0)
	la("doanh thu vào tài khoản thu nhập của dòng hàng", ({e.account for e in co_dt}, {frappe.db.get_value("Account", e.account, "root_type") for e in co_dt}),
		({d.income_account for d in si.items}, {"Income"}))


@ca("v1253 thật: tiền chuyển khoản vừa về lúc bật cuối kỳ thì đơn giữ Trả trước, tiền khớp đúng đơn; đơn đặt sau đó là công nợ ngay")
def _co_tien():
	cty, ma, kho, kh = _nen(0, "Khách sỉ kiểm 1253 B")
	_tien_mat(cty)
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cty)).name
	a, b = _lap(kh, ma, 2), _lap(kh, ma, 1)
	if not (a and b):
		return
	_sao_ke(ba, 54000, "MBVCB.%s chuyen tien" % a.vgb_si_ma)
	kq = khong_nem("bật cuối kỳ", lambda: bs.luu_khach(kh.name, cuoi_ky=1))
	la("chỉ đơn chưa có tiền đổi", (kq or {}).get("don_cong_no"), [b.vgb_si_ma])
	la("cách trả hai đơn", (_tt(a), _tt(b)), ("Trả trước", "Công nợ"))
	pe = frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": a.name, "docstatus": 0}, fields=["name", "paid_amount"])
	la("tiền thành phiếu nháp của đúng đơn", [flt(p.paid_amount) for p in pe], [54000.0])
	_DA_TAO.extend([("Payment Entry", p.name) for p in pe])
	la("phiếu còn nháp, xét lại vẫn giữ", (khong_nem("xét lại", lambda: bs.sang_cong_no(a.name)), _tt(a)), ("", "Trả trước"))
	la("đơn chưa chốt ngày: chưa có vận đơn", (bs.tom_tat(b.name)["lich"], _vd(b)), ("cho_xep", []))
	c = _lap(dict_kh(kh), ma, 1)
	if c:
		la("đơn đặt sau khi bật là công nợ ngay", _tt(c), "Công nợ")


def dict_kh(kh):
	return frappe.db.get_value("Customer", kh.name, ["name", "customer_name", "vgb_si_cuoi_ky", "tax_id"], as_dict=True)
