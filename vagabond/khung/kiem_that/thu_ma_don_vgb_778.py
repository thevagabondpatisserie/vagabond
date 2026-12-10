"""v778 ca TÍCH HỢP: đơn chat mã mới VGB (anh Việt chọn 10/12/2026) khớp tiền sao kê.

Đi đúng cửa của app như ca v747 (don_chat_erp.lap_phieu_dat, khop_don), chỉ đổi
không gian mã: VGB0001D.... (năm 2000, tháng 01, không bao giờ là mã thật). Cổng
kế toán: dòng sao kê mang mã VGB lập ĐÚNG MỘT phiếu thu ứng trước NHÁP, đúng số
tiền, đúng khách, tiền vào đúng tài khoản sổ cái của tài khoản ngân hàng, chưa
có bút toán (kế toán ghi sổ). Dòng chỉ mang mã bill bán lẻ VGBxxxxx không bị
đơn chat chiếm. Mọi chứng từ nằm trong điểm lưu và lùi lại.
"""

from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import don_chat_erp as dce
from vagabond import hop_thu_thuan as t
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import (_ban_nhap, _cau_hinh_that, _cho_phep, _khach, _mau_thue,
	_mop_ck, _sao_ke)
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _ma_ca_vgb():
	"""Không gian mã riêng của ca (loại 15): VGB0001D.... không bao giờ là mã thật."""
	import secrets

	for _ in range(50):
		ma = "VGB0001D%04d" % secrets.randbelow(10000)
		if not frappe.db.exists("Sales Order", {"vgb_cht_ma": ma}):
			return ma
	raise AssertionError("không sinh được mã riêng của ca")


@ca("v778 đơn chat mã VGB: phiếu đặt mang mã VGB; dòng sao kê mang mã VGB lập một phiếu thu nháp đúng tiền, đúng khách, đúng tài khoản sổ cái, chưa bút toán; dòng chỉ có mã bill không bị chiếm; chạy lại không lập đôi")
def _vgb_khop_tien():
	truoc = _cau_hinh_that()
	ct = nen.cong_ty()
	_mop_ck()
	ma = _mon(None)
	phi = _mon(None)
	nap = _mau_thue(ct)
	khach = _khach()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	p = _ban_nhap(ma)
	with patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", nap), patch.object(dce, "_ma_moi", _ma_ca_vgb), \
			patch("vagabond.ban_hang._item_phi_giao", lambda: phi):
		so = khong_nem("lập phiếu đặt", lambda: dce.lap_phieu_dat("KT778-" + frappe.generate_hash(length=12), p, khach,
			"Sales Kiểm", "Facebook", {"nhan": "Điểm kiểm"}))
	if not so:
		return
	nen._DA_TAO.append(("Sales Order", so.name))
	so.reload()
	mong = t.tinh_tong(p["mon"], p["phi_giao"], p["mien_phi"], p["giam"], 0)["tong"]
	dung("mã VGB đúng dạng, trong không gian mã của ca", bool(dce.RE_MA.fullmatch(so.vgb_cht_ma or ""))
		and so.vgb_cht_ma.startswith("VGB0001D"))

	# Dòng chỉ mang mã bill bán lẻ (đúng bảng chữ của ma_bill) không phải của đơn chat.
	_sao_ke(ba, mong, "MBVCB.CK VGBK7M2P ban le")
	with _cho_phep(ba):
		la("dòng chỉ có mã bill không lập phiếu", khong_nem("khớp dòng bill", lambda: dce.khop_don(so.name)), 0)
	g = _sao_ke(ba, mong, "MBVCB.123 CK %s THE VAGABOND" % so.vgb_cht_ma)
	with _cho_phep(ba):
		la("dòng mang mã VGB lập một phiếu", khong_nem("khớp", lambda: dce.khop_don(so.name)), 1)
		la("chạy lại không lập đôi", khong_nem("khớp lại", lambda: dce.khop_don(so.name)), 0)
	pe = frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": so.name, "docstatus": ["<", 2]},
		fields=["name", "docstatus", "payment_type", "party_type", "party", "paid_amount", "paid_to", "vgb_gd_tkr",
			"mode_of_payment", "reference_no"])
	for x in pe:
		nen._DA_TAO.append(("Payment Entry", x.name))
	tk_so_cai = frappe.db.get_value("Bank Account", ba, "account")
	la("một phiếu thu NHÁP: nhận tiền của khách, đúng số, vào đúng tài khoản sổ cái của ngân hàng, chiếm đúng dòng",
		[(x.docstatus, x.payment_type, x.party_type, x.party, flt(x.paid_amount), x.paid_to, x.vgb_gd_tkr, x.mode_of_payment)
			for x in pe],
		[(0, "Receive", "Customer", khach, float(mong), tk_so_cai, g.name, dce.PT_CK)])
	dung("số tham chiếu phiếu thu mang tiền tố VGB", bool(pe) and str(pe[0].reference_no or "").startswith("VGB:"))
	la("chưa có bút toán (kế toán ghi sổ)", frappe.db.count("GL Entry", {"voucher_no": ["in", [x.name for x in pe] + [so.name]]}), 0)
	la("cấu hình thanh toán thật và SePay Settings giữ nguyên", _cau_hinh_that(), truoc)
