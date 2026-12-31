# -*- coding: utf-8 -*-
"""v1272 bench: đơn Sales giảm hết tiền kèm lý do tặng thì hoá đơn nháp là Hàng tặng, đúng giá bảng giá, chờ duyệt.

Cổng kế toán H10.5: không có đường ghi sổ mới. Tờ còn nháp, không bút toán, vẫn bị chặn ghi sổ tới khi được duyệt.
Món, khách, người bán của ca."""
from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import ban_hang, don_erp as E, cua_don as C, hang_tang, hop_thu_don as D
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _len, _p, _sales_moi

SI = "Sales Invoice"


@ca("v1272 bench: giảm hết tiền vì giveaway thì hoá đơn nháp là Hàng tặng đúng giá, chờ duyệt, chưa ghi sổ được; đồng bộ lại vẫn thế; giảm một phần thì giữ như cũ")
def _tang():
	ma, ct, sales, khach = _banh(108000), nen.cong_ty(), _sales_moi(), _khach()

	def nhap(giam, ly):
		d = _len(_p(ma, phi_giao=0, giam=giam, ly_do_giam=ly, sales=sales))["ma"]
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
			mot = frappe.get_doc(SI, {"custom_pancake_id": d})
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		return mot, frappe.get_doc(SI, mot.name)

	with _canh(), patch.object(D, "_sales_hop_le", lambda: {sales}):
		for si in nhap(216000, "Bánh giveaway"):
			la("nhận là hàng tặng", (si.vgb_pt_thanh_toan, si.vgb_tang_loai, si.vgb_tang_ma_ly_do), (hang_tang.PT_TANG, "marketing", "M2"))
			la("đúng giá, không giảm", (flt(si.discount_amount), [flt(x.rate) for x in si.items], flt(si.grand_total)), (0, [108000.0], 216000.0))
			la("chờ duyệt, còn nháp", (si.vgb_tang_duyet, si.docstatus), (hang_tang.TT_CHO, 0))
		try:
			hang_tang.truoc_khi_ghi_so(si)
			dung("phải chặn", False)
		except frappe.ValidationError:
			dung("chưa duyệt thì chưa ghi sổ", True)
		la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": si.name}), 0)
		thuong = nhap(16000, "Bánh giveaway")[1]
		dung("giảm một phần không phải đơn tặng", thuong.vgb_pt_thanh_toan != hang_tang.PT_TANG)
		la("giữ phần giảm", flt(thuong.rounded_total) or flt(thuong.grand_total), 200000.0)
