"""v1284 ca TÍCH HỢP: khách sỉ tách khỏi điểm, hạng; mã KS; đổi mã SI sang KS giữ nguyên chứng từ và sổ cái.

Khách, món, hoá đơn đều GIẢ của ca, lùi về điểm lưu. Không chạy xet_lai(ap=1) vì hàm đó đụng khách thật trên site.
"""
import frappe
from frappe.utils import flt, today

from vagabond import banh_si as bs
from vagabond import diem_otp, gia_si_don, khach_hang, ma_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_goi_mon_ban_638 import _tra


def _khach(ten, nhom):
	c = frappe.get_doc({"doctype": "Customer", "customer_name": ten, "customer_group": nhom, "customer_type": "Individual"})
	c.insert(ignore_permissions=True)
	_DA_TAO.append(("Customer", c.name))
	return c.name


def _hang():
	h = frappe.get_doc({"doctype": "Vagabond Hang Khach", "ten_hang": "KT1284" + frappe.generate_hash(length=6).upper(), "loai": "Gan tay",
		"bat": 1, "tich_diem": 5, "giam_gia": 10, "thu_tu": 99})
	h.insert(ignore_permissions=True)
	_DA_TAO.append((h.doctype, h.name))
	return h.name


def _hd(kh, cty, ma):
	si = frappe.get_doc({"doctype": "Sales Invoice", "company": cty, "customer": kh, "posting_date": today(), "set_posting_time": 1, "due_date": today(),
		"update_stock": 0, "currency": "VND", "conversion_rate": 1, "items": [{"item_code": ma, "qty": 2, "rate": 500000}]})
	si.flags.ignore_permissions = True
	si.insert()
	_DA_TAO.append(("Sales Invoice", si.name))
	si.submit()
	return si


def _diem(kh):
	return flt(frappe.db.sql("select sum(diem) from `tabVagabond So Diem` where khach = %s", (kh,))[0][0])


def _so_cai(hd):
	return sorted((r.account, r.party or "", flt(r.debit), flt(r.credit)) for r in frappe.get_all("GL Entry",
		filters={"voucher_no": hd, "is_cancelled": 0}, fields=["account", "party", "debit", "credit"], limit_page_length=0))


@ca("v1284 ghi sổ hai hoá đơn như nhau: khách lẻ được cộng điểm, khách sỉ cùng hạng thì không; điểm cũ của khách sỉ giữ nguyên và không dùng được")
def _tach():
	cty, _tk, _mau = _nen()
	bs.dam_bao()
	le_nhom = frappe.db.get_value("Customer Group", {"is_group": 0, "name": ["like", "%lẻ%"]}, "name")
	if not le_nhom:
		g = frappe.get_doc({"doctype": "Customer Group", "customer_group_name": "KT1284 khách lẻ", "is_group": 0,
			"parent_customer_group": frappe.db.get_value("Customer Group", {"is_group": 1}, "name")}).insert(ignore_permissions=True)
		_DA_TAO.append((g.doctype, g.name))
		le_nhom = g.name
	si, le = _khach("Quán Mẫu KT1284", bs.NHOM_KHACH), _khach("Khách Mẫu KT1284", le_nhom)
	la("mã theo nhóm", (si[:2], le[:2], len(si)), ("KS", "KL", 8))
	la("ai là khách sỉ", (gia_si_don.khach_si(si), gia_si_don.khach_si(le)), (True, False))
	hang, ma = _hang(), _tra(500000)
	for k in (si, le):
		frappe.db.set_value("Customer", k, "vgb_hang", hang)  # hạng máy đã xếp từ trước bản này
	khach_hang._ghi_so_diem(si, 700, "So du dau ky", ghi_chu="Ca kiểm v1284")
	for k in (si, le):
		khong_nem("ghi sổ hoá đơn của %s" % k, lambda k=k: _hd(k, cty, ma))
	la("điểm cũ của khách sỉ giữ nguyên", _diem(si), 700.0)
	dung("khách lẻ được cộng", _diem(le) > 0)
	tt = diem_otp.tinh_trang_quay(si, 1000000)
	la("khách sỉ không dùng được điểm", (tt["dung_duoc"], tt["vi_sao"]), (0, gia_si_don.LY_SI))
	la("thẻ trên đơn không hiện", khach_hang.the_tren_don(si, 1000000), {"co": 0})


@ca("v1284 đổi mã SI sang KS cho quán đã có hoá đơn ghi sổ: hoá đơn, sổ cái, công nợ trỏ mã mới, số tiền và tài khoản y nguyên; khách kế tiếp không trùng số")
def _doi_ma():
	cty, _tk, _mau = _nen()
	bs.dam_bao()
	moi = _khach("Quán Mẫu đổi mã KT1284", bs.NHOM_KHACH)
	cu = "SI9" + moi[3:]
	if frappe.db.exists("Customer", cu):
		return
	frappe.rename_doc("Customer", moi, cu, force=True, show_alert=False)
	_DA_TAO.append(("Customer", cu))
	hd = khong_nem("ghi sổ", lambda: _hd(cu, cty, _tra(500000)))
	if not hd:
		return
	truoc, no = _so_cai(hd.name), flt(hd.outstanding_amount)
	dung("có dòng phải thu đứng tên quán", any(r[1] == cu for r in truoc))
	khong_nem("đổi mã", lambda: frappe.rename_doc("Customer", cu, moi, force=True, show_alert=False))
	_DA_TAO.append(("Customer", moi))
	x = frappe.db.get_value("Sales Invoice", hd.name, ["customer", "outstanding_amount", "docstatus"], as_dict=True)
	la("hoá đơn", (x.customer, flt(x.outstanding_amount), x.docstatus), (moi, no, 1))
	la("sổ cái chỉ đổi mã khách", _so_cai(hd.name), sorted((a, moi if p == cu else p, d, c) for a, p, d, c in truoc))
	la("sổ thanh toán", frappe.get_all("Payment Ledger Entry", filters={"voucher_no": hd.name, "delinked": 0}, pluck="party"), [moi])
	# Bộ đếm lùi về trước số vừa đổi: mã kế tiếp phải nhảy qua, không trùng.
	frappe.db.sql("update `tabSeries` set current = %s where name = 'KS'", (int(moi[2:]) - 1,))
	dung("mã kế tiếp không trùng", ma_khach.ma_moi(bs.NHOM_KHACH) != moi)
