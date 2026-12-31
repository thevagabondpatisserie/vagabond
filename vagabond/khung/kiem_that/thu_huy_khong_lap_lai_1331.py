"""v1331: người bấm Huỷ thì nhịp chạy sau không lập lại, chạy trên ERPNext thật.

1. Hoá đơn nháp từ đơn ERP: huỷ qua cửa thật, đồng bộ hai lượt không ra tờ mới;
   kế toán gỡ dấu huỷ thì đồng bộ dùng lại đúng tờ cũ. Không bút toán nào.
2. Phiếu thu nháp của đơn đặt trước: kế toán huỷ thì không còn là tiền đã nhận,
   dòng sao kê nhả ra, nhịp khớp không lập lại; khoản đã sang chứng từ khác thì
   không gỡ dấu huỷ được.

Mọi bản ghi do ca tự dựng, chạy trong điểm lưu của nen.py.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import chung_tu
from vagabond import thiet_ke_rieng as tkr
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_so_don_erp_965 import C, D, E, _banh, _canh, _khach, _len, _mau_thue, _p, _sales_moi, nem
from vagabond.khung.kiem_that import thu_thiet_ke_rieng_630 as tk630


def _so_cai(ds):
	return frappe.db.count("GL Entry", {"voucher_no": ["in", list(ds) or [""]]})


@ca("v1331 H10.5: huỷ hoá đơn nháp của đơn ERP rồi đồng bộ hai lượt KHÔNG có tờ mới, không bút toán; gỡ dấu huỷ thì đồng bộ dùng lại đúng tờ cũ; đơn dời ngày thì ngày mới lập tờ")
def _hoa_don():
	from vagabond import ban_hang

	ma, ct, sales = _banh(108000), nen.cong_ty(), _sales_moi()
	with _canh(), patch.object(D, "_sales_hop_le", lambda: {sales}):
		d = _len(_p(ma, phi_giao=0, giam=16000, sales=sales))["ma"]
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		khach = _khach()

		def dong_bo(ngay=None):
			with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
					patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
				return khong_nem("đồng bộ", lambda: ban_hang._upsert_hoa_don(C.doc(d), ngay or today(), ct, khach)) or ("", "")

		def cac_to():
			return frappe.get_all("Sales Invoice", or_filters={"custom_pancake_id": d, "vgb_ma_pancake_huy": d}, pluck="name", order_by="creation asc")

		la("lập tờ nháp", dong_bo()[0], "tao_moi")
		to = cac_to()
		la("một tờ", len(to), 1)
		if len(to) != 1:
			return
		khong_nem("huỷ qua cửa thật", lambda: chung_tu.huy_phieu_nhap("Sales Invoice", to[0], "ca kiểm: khách đổi món"))
		la("mã đơn đã nhả sang ô lưu", frappe.db.get_value("Sales Invoice", to[0], ["custom_pancake_id", "vgb_ma_pancake_huy", "vgb_huy", "docstatus"]), (None, d, 1, 0))
		la("hai lượt đồng bộ sau", [dong_bo(), dong_bo()], [("da_huy_si", to[0])] * 2)
		la("vẫn đúng một tờ", cac_to(), to)
		nem("tờ đã huỷ không ghi sổ được", lambda: frappe.get_doc("Sales Invoice", to[0]).submit())
		khong_nem("kế toán gỡ dấu huỷ", lambda: chung_tu.bo_danh_dau_huy("Sales Invoice", to[0]))
		la("đồng bộ dùng lại tờ cũ", dong_bo(), ("cap_nhat", to[0]))
		la("vẫn một tờ, đang sống", (cac_to(), frappe.db.get_value("Sales Invoice", to[0], ["custom_pancake_id", "vgb_huy"])), (to, (d, 0)))
		# Kế toán đổi ngày hoá đơn bằng đúng cửa thật rồi mới huỷ (Codex #1399).
		# Đơn đồng bộ chưa có cách trả thì người phải chọn trước mới lưu được, như trên màn.
		if not frappe.db.exists("Mode of Payment", "Chuyển khoản"):
			frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": "Chuyển khoản", "type": "Bank"}).insert(ignore_permissions=True)
		frappe.db.set_value("Sales Invoice", to[0], {"vgb_pt_thanh_toan": "Chuyển khoản", "vgb_ma_tham_chieu": "KT1331"}, update_modified=False)
		khong_nem("đổi ngày", lambda: ban_hang._doi_ngay_ban_nhap(frappe.get_doc("Sales Invoice", to[0]), str(add_days(today(), -1)), "ca kiểm", "ca kiểm"))
		la("ngày hoá đơn hôm qua, ngày bán gốc hôm nay", [str(x) for x in frappe.db.get_value("Sales Invoice", to[0], ["posting_date", "vgb_ngay_ban"])],
			[str(add_days(today(), -1)), today()])
		khong_nem("huỷ lại", lambda: chung_tu.huy_phieu_nhap("Sales Invoice", to[0], "ca kiểm: khách dời ngày"))
		la("đồng bộ ngày giao gốc không lập lại", (dong_bo(), cac_to()), (("da_huy_si", to[0]), to))
		frappe.db.set_value("Sales Invoice", to[0], "vgb_ngay_ban", None, update_modified=False)
		la("đơn dời sang ngày khác: ngày mới lập tờ", dong_bo()[0], "tao_moi")
		la("hai tờ, không bút toán", (len(cac_to()), _so_cai(cac_to())), (2, 0))


@ca("v1331 H10.5: kế toán huỷ phiếu thu nháp của đơn đặt trước: đơn về chờ cọc, dòng sao kê nhả ra, nhịp khớp KHÔNG lập lại, không bút toán; khoản đã sang chứng từ khác thì không gỡ dấu huỷ được, chưa ai nhận thì gỡ và tính lại đủ")
def _phieu_thu():
	from vagabond import doi_soat_sepay as dss
	from vagabond import noi_dung_web as nw

	cty, _tk, _mau = tk630._nen_thue()
	tk630._mon()
	tk630._tien_mat(cty)
	ba = tk630._tai_khoan_cong_ty_moi(tk630._tk_ngan_hang(cty)).name
	tp = nw.chuan_tkr(nw.TKR_MAU)
	sdt = "0909%06d" % (int(frappe.generate_hash(length=8), 36) % 10 ** 6)
	don = tkr.chuan_don({"tac_pham": tp["id"], "kich_co": "M", "trang_tri": ["Hoa lan trắng"], "ngay": str(add_days(today(), 10)),
		"ten": "Khách kiểm 1331", "sdt": sdt, "diem_nhan": "tcv", "tong": 1}, tp, today(),
		[{"id": "tcv", "n": "The Vagabond District 1", "a": "9 Trần Cao Vân"}])
	so = khong_nem("lập phiếu đặt", lambda: tkr._lap_phieu_dat(don, "kt1331" + frappe.generate_hash(length=20)))
	if not so:
		return
	_DA_TAO.append(("Sales Order", so.name))
	so.reload()
	coc = flt(so.vgb_tkr_coc)
	g = tk630._sao_ke(ba, coc, "MBVCB.%s coc banh" % so.vgb_tkr_ma)

	def phieu():
		return frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": so.name}, pluck="name", order_by="creation asc")

	def tt():
		return tkr.tom_tat(so.name)["trang_thai"]

	la("khớp lập một phiếu", khong_nem("khớp", lambda: tkr.khop_mot(so.name)), 1)
	pe = phieu()
	la("đã cọc", (len(pe), tt()), (1, "da_coc"))
	if len(pe) != 1:
		return
	_DA_TAO.append(("Payment Entry", pe[0]))
	khong_nem("kế toán huỷ phiếu nháp", lambda: chung_tu.huy_phieu_nhap("Payment Entry", pe[0], "ca kiểm: khoản này của đơn khác"))
	la("về chờ cọc", tt(), "cho_coc")
	dung("dòng sao kê nhả ra cho nơi khác", g.name not in dss.chu_cua_giao_dich([g.name]))
	la("hai nhịp khớp không lập lại", [khong_nem("khớp lại", lambda: tkr.khop_mot(so.name)) for _i in range(2)], [0, 0])
	la("vẫn một phiếu, không bút toán", (phieu(), _so_cai(pe)), (pe, 0))

	with patch("vagabond.ung_truoc_don.chu_trong_khoa", lambda *a, **k: {g.name: "hoá đơn bán THU-1331"}):
		nem("khoản đã sang chứng từ khác", lambda: chung_tu.bo_danh_dau_huy("Payment Entry", pe[0]))
	la("vẫn đang huỷ", frappe.db.get_value("Payment Entry", pe[0], "vgb_huy"), 1)
	khong_nem("chưa ai nhận thì gỡ được", lambda: chung_tu.bo_danh_dau_huy("Payment Entry", pe[0]))
	la("tính lại đã cọc, vẫn một phiếu", (tt(), khong_nem("khớp sau gỡ", lambda: tkr.khop_mot(so.name)), phieu()), ("da_coc", 0, pe))
	khong_nem("kế toán ghi sổ phiếu đã gỡ", lambda: tkr.ghi_so_phieu(so.name, pe[0], tk630.ANH))
	gl = frappe.get_all("GL Entry", filters={"voucher_no": pe[0], "is_cancelled": 0}, fields=["account", "debit", "credit", "party"])
	p = frappe.get_doc("Payment Entry", pe[0])
	la("Nợ ngân hàng, Có phải thu đúng tiền cọc", sorted((x.account, flt(x.debit), flt(x.credit)) for x in gl),
		sorted([(p.paid_to, coc, 0.0), (p.paid_from, 0.0, coc)]))
	# Huỷ cả phiếu ĐÃ GHI SỔ: nhịp khớp cũng không lập lại (Codex #1399).
	khong_nem("huỷ phiếu đã ghi sổ", lambda: frappe.get_doc("Payment Entry", pe[0]).cancel())
	la("về chờ cọc, nhịp khớp không lập lại", (tt(), khong_nem("khớp sau huỷ ghi sổ", lambda: tkr.khop_mot(so.name)), phieu()), ("cho_coc", 0, pe))
	con = frappe.get_all("GL Entry", filters={"voucher_no": pe[0], "is_cancelled": 0}, pluck="name")
	la("không còn bút toán sống", con, [])
