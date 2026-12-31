"""v1300, trên ERPNext thật: giấy đề nghị thanh toán của phiếu trả trước. Chỉ ĐỌC, không thêm đường ghi sổ.

Đối chiếu số trên tờ với đơn mua, tài khoản nhận, chữ ký từng bước và phiếu chi nguồn."""
import re

import frappe
from frappe.utils import flt

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import phieu_tra_truoc_app as ptt
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam, _dinh, _loi, _tien_ra
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


def _chu(html):
	return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", html))


@ca("v1300 thật: phiếu trả trước in Giấy đề nghị thanh toán cùng mẫu; số tiền, đơn mua, tài khoản nhận, người ký đúng nguồn; in không đổi phiếu, không ghi sổ; ghi sổ xong vẫn in đúng")
def _in():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1870000)
		cu = frappe.db.get_value(PE, pe.name, ["modified", "workflow_state", "docstatus"])
		s = _chu(hs.xem_to_app(pe.name)["html"])
		stk = frappe.db.get_value("Bank Account", pe.party_bank_account, "bank_account_no")
		for x in ("GIẤY ĐỀ NGHỊ THANH TOÁN", pe.name, po.name, stk, "1.870.000", "3.740.000 đ", "Chưa có hoá đơn"):
			dung("trên tờ có " + str(x), str(x) in s)
		d = ptt.to_de_nghi(pe.name)
		la("tổng các dòng bằng số tiền phiếu", sum(x["so_tien"] for x in d["dong"]), flt(pe.paid_amount))
		h = d["ho_so"]
		la("có người lập, kế toán; giám đốc chưa ký", (bool(h["nguoi_tao_ten"]), bool(h["fin_ten"]), h["gd_ten"]), (True, True, ""))
		la("in không đổi phiếu", frappe.db.get_value(PE, pe.name, ["modified", "workflow_state", "docstatus"]), cu)
		la("in không ghi sổ", _so_cai(pe.name), [])
		la("cửa Hồ sơ thanh toán ra cùng tờ", _chu(hs.xem_to_app_apptt(pe.name)["html"]), s)

		_dinh(pe.name)
		_bam(pe.name, "Duyệt chi")
		dung("giám đốc ký thì có tên", ptt.to_de_nghi(pe.name)["ho_so"]["gd_ten"])
		_tien_ra(pe, tk_ba[1], 1870000)
		dc.xac_nhan_da_chuyen(pe.name)
		la("đã ghi sổ, tờ vẫn đúng số", [(x["so_ct"], x["so_tien"]) for x in ptt.to_de_nghi(pe.name)["dong"]], [(po.name, 1870000.0)])
		frappe.db.set_value(PE, pe.name, "party_bank_account", None, update_modified=False)
		la("đã ghi sổ mà không lưu tài khoản nhận: không điền tài khoản hôm nay", ptt.to_de_nghi(pe.name)["ho_so"]["stk_nhan"], "")
		thuong = _phieu_thuong()
		dung("phiếu chi không gắn đơn mua thì không ra tờ này", "không phải phiếu trả trước" in _loi(lambda: ptt.to_de_nghi(thuong)))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


def _phieu_thuong():
	"""Phiếu chi của ca, không gắn đơn mua nào, chưa lưu xuống sổ."""
	from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import _ncc_gia
	from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _luu

	tk, _ba = _ngan_hang_gia(cong_ty())
	return _luu(frappe.get_doc({"doctype": PE, "payment_type": "Pay", "party_type": "Supplier", "party": _ncc_gia(), "company": cong_ty(),
		"paid_from": tk, "paid_to": frappe.get_cached_value("Company", cong_ty(), "default_payable_account"), "paid_amount": 1000, "received_amount": 1000,
		"source_exchange_rate": 1, "target_exchange_rate": 1, "reference_no": "KIEM-1300", "reference_date": frappe.utils.today()})).name
