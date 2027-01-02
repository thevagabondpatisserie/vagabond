"""v751 ca TÍCH HỢP: đơn chat lên thẳng ERP trả Thẻ qua link (OnePay).

Đi đúng cửa của app trên ERPNext thật, cùng đường đơn đặt trước đã duyệt (v637):
  1. `don_chat_erp.lap_phieu_dat` lập phiếu đặt CHT, cách trả OnePay;
  2. trang khách `onepay.thong_tin_trang` đọc đúng số còn phải thu, `tao_gd`
     (phiên khách) tạo giao dịch CHT...-1;
  3. OnePay gọi `ipn` (phiên khách, chữ ký HMAC): một phiếu thu ĐÃ GHI SỔ,
     phương thức OnePay, đúng tài khoản, trỏ đúng phiếu đặt, có biên nhận đính
     kèm; sổ cái Nợ tài khoản OnePay, Có phải thu khách; IPN lặp không lập thêm;
     đơn hết phải thu.

Cách ly (H8 loại 15): cấu hình OnePay và tài khoản nhận tiền của phương thức
OnePay được THAY trong ca (patch), không ghi vào Vagabond Settings hay Mode of
Payment thật; phương thức OnePay chỉ TẠO MỚI khi site chưa có. Mã đơn trong không
gian riêng của ca (CHT0000D....). Mọi chứng từ nằm trong điểm lưu và lùi lại.
"""

from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import don_chat_erp as dce
from vagabond import onepay as op
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _ban_nhap, _cau_hinh_that, _khach, _lap, _luu, _mau_thue
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_onepay_633 import KHOA, _goi_ipn, _ket_qua
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _cau_hinh_gia():
	return {"bat": 1, "cong": op.chuan_cong(" mtf.onepay.vn/paygate/vpcpay.op "), "merchant": "KIEMTHU633",
		"access_code": "ABCD1234", "hash_code": KHOA, "query_user": "", "query_password": ""}


def _vgs_that():
	return frappe.db.sql("""select field, value from `tabSingles` where doctype='Vagabond Settings'
		and field like 'onepay%%' order by field""")


@ca("v751 đơn chat trả Thẻ qua link: phiếu đặt CHT cách trả OnePay; trang khách đúng số còn phải thu; IPN ghi sổ MỘT phiếu thu OnePay của đúng phiếu đặt, có biên nhận, sổ cái Nợ OnePay Có phải thu khách; gọi lại không lập thêm; cấu hình thật giữ nguyên")
def _vong_doi():
	truoc = (_cau_hinh_that(), _vgs_that())
	ct = nen.cong_ty()
	if not frappe.db.exists("Mode of Payment", op.PT):
		_luu(frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": op.PT, "type": "Bank"}))
	ma = _mon(None)
	phi = _mon(None)
	nap = _mau_thue(ct)
	khach = _khach()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	acc = frappe.db.get_value("Bank Account", ba, "account")
	p = _ban_nhap(ma, "the")
	so = _lap("KT751-" + frappe.generate_hash(length=12), p, khach, nap, phi)
	if not so:
		return
	tong = flt(so.rounded_total) or flt(so.grand_total)
	la("phiếu đặt ghi cách trả OnePay", (so.docstatus, so.vgb_cht_tt), (1, dce.PT_THE))
	ma_don = so.vgb_cht_ma

	from vagabond import thu_tien

	goc_tk = thu_tien.tk_tien_thu

	def tk_tien_thu(cty, pt):
		return (acc, ba) if pt == op.PT else goc_tk(cty, pt)
	with patch.object(op, "cau_hinh", _cau_hinh_gia), patch.object(thu_tien, "tk_tien_thu", tk_tien_thu):
		dung("cấu hình giả đủ", op.dung_duoc())
		k = op.khoa_phieu(ma_don)
		la("khoá sai thì không thấy đơn", op.thong_tin_trang(ma_don, "0" * 16), None)
		la("trang khách thấy đúng số còn phải thu", (op.thong_tin_trang(ma_don, k) or {}).get("con"), tong)
		nguoi = frappe.session.user
		try:
			frappe.set_user("Guest")
			url = op.tao_gd(ma_don, k)["url"]
		finally:
			frappe.set_user(nguoi)
		dung("chuyển sang cổng OnePay, chỉ nhận thẻ (v1258)", url.startswith("https://mtf.onepay.vn/paygate/vpcpay.op?") and "vpc_CardList=INTERNATIONAL" in url)
		nk = op.doc_nhat_ky(frappe.db.get_value("Sales Order", so.name, "vgb_onepay_gd"))
		la("một giao dịch chờ đúng số, mã CHT", [(g["trang_thai"], flt(g["so_tien"]), g["ma"]) for g in nk],
			[("cho", tong, op.ma_gd(ma_don, 1))])
		gd = nk[0]["ma"] if nk else ""
		la("IPN thành công: xác nhận", _goi_ipn(_ket_qua(gd, tong)), op.DAP_IPN_OK)
		da = frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": so.name, "docstatus": 1}, pluck="name")
		for x in da:
			nen._DA_TAO.append(("Payment Entry", x))
		la("một phiếu thu ĐÃ GHI SỔ, không phiếu nháp", (len(da), frappe.get_all("Payment Entry",
			filters={"vgb_phieu_dat": so.name, "docstatus": 0}, pluck="name")), (1, []))
		if not da:
			return
		pe = frappe.get_doc("Payment Entry", da[0])
		la("các ô phiếu thu", (pe.mode_of_payment, pe.paid_to, flt(pe.paid_amount), pe.party, pe.reference_no),
			(op.PT, acc, tong, khach, "onepay:" + gd))
		dung("có biên nhận OnePay đính kèm", frappe.db.count("File", {"attached_to_doctype": "Payment Entry",
			"attached_to_name": pe.name, "file_name": ["like", "onepay-%"]}) >= 1)

		def _gl():
			return sorted((r.account, flt(r.debit), flt(r.credit), r.party or "") for r in frappe.get_all("GL Entry",
				filters={"voucher_type": "Payment Entry", "voucher_no": ["in", da], "is_cancelled": 0},
				fields=["account", "debit", "credit", "party"], limit_page_length=0))
		gl = _gl()
		la("sổ cái: Nợ tài khoản OnePay, Có phải thu khách, đúng số", gl,
			sorted([(acc, tong, 0.0, ""), (pe.paid_from, 0.0, tong, khach)]))
		la("OnePay gọi lại: vẫn xác nhận", _goi_ipn(_ket_qua(gd, tong)), op.DAP_IPN_OK)
		la("không lập thêm", frappe.get_all("Payment Entry", filters={"vgb_phieu_dat": so.name, "docstatus": ["<", 2]},
			pluck="name"), da)
		la("sổ cái không ghi thêm", _gl(), gl)
		tt = dce.tom_tat(so.name)
		la("đơn hết phải thu", (tt["da_ghi_so"], tt["con_lai"]), (tong, 0.0))
		la("trang khách báo đã trả đủ", op.thong_tin_trang(ma_don, k)["con"], 0.0)
	la("cấu hình thanh toán, OnePay, SePay thật giữ nguyên", (_cau_hinh_that(), _vgs_that()), truoc)
