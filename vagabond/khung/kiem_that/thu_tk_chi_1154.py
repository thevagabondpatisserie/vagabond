"""v1154: hồ sơ nhà cung cấp chi từ tài khoản kế toán chọn (ví dụ thấu chi), trên ERPNext thật.

Cổng kế toán H10.5. Cửa chon_tk_chi không ghi sổ, chỉ đổi nguồn chi; bút toán vẫn
từ nút Ghi nhận đã thanh toán của kế toán. Ca chứng minh:
  - trước khi chọn: dòng tiền ra từ tài khoản khác KHÔNG được lấy, ghi nhận bị từ
    chối, không có bút toán nào (đính UNC sớm không làm ghi nhầm tài khoản);
  - chọn xong, kế toán ghi nhận: Nợ 331 đúng hoá đơn, Có ĐÚNG tài khoản đã chọn,
    đủ tiền, không đụng tài khoản mặc định, sao kê đối chiếu lõi;
  - tài khoản của nhà cung cấp và hồ sơ đã trả thì không đổi được.

Cách ly như thu_tu_ghi_nhan_727: nhà cung cấp, sổ cái ngân hàng, sao kê GIẢ của ca.
"""
import frappe
from unittest.mock import patch

from vagabond import doi_chieu_app as dc
from vagabond import ho_so_tt as hs
from vagabond import tra_tien_app as tt
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_816 import _so_cai
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _cho_giam_doc, _dem_that, _luu, _ngan_hang_gia

DT = "Vagabond Ho So TT"


def _loi(ham):
	diem = "tk_chi_1154"
	frappe.db.savepoint(diem)
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point=diem)
		return str(e) or type(e).__name__
	return ""


@ca("v1154 chi từ tài khoản thấu chi: chưa chọn thì không ghi nhầm mặc định; chọn rồi ghi nhận thì Có đúng tài khoản đã chọn, đủ tiền")
def _thau_chi():
	tien = 5170000
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien)
	thau_chi = g.bank_account
	# Tài khoản mặc định GIẢ của ca, khác tài khoản có tiền ra.
	tk_md, ba_md = _ngan_hang_gia(cong_ty())
	frappe.db.set_value(DT, h.name, {"tk_chi": None, "trang_thai": hs.TT_DA_DUYET, "gd_boi": "gd-thu@example.com"}, update_modified=False)
	goc = tt.tk_tien_chi
	gia = lambda cty, pt=None, ba=None: goc(cty, pt, ba) if ba else (tk_md, ba_md)
	with patch.object(tt, "tk_tien_chi", gia), \
			patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		la("màn bày tài khoản mặc định", hs._nguon_chi_cho_man(frappe.get_doc(DT, h.name))["ma"], ba_md)
		la("chưa chọn: không lấy dòng tiền của tài khoản khác", dc.chon(frappe.get_doc(DT, h.name)), None)
		dung("chưa chọn: ghi nhận bị từ chối", _loi(lambda: hs.danh_dau_da_tra(h.name)))
		la("chưa chọn: không có bút toán", hs._but_toan_cua_ho_so(h.name), [])

		cua_ncc = _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 1154 " + frappe.generate_hash(length=8),
			"bank": frappe.db.get_value("Bank Account", ba_md, "bank"), "party_type": "Supplier", "party": hd.supplier,
			"bank_account_no": "154" + frappe.generate_hash(length=9)})).name
		dung("tài khoản của nhà cung cấp không chọn được", _loi(lambda: hs.chon_tk_chi(h.name, cua_ncc)))
		dung("danh sách chọn có tài khoản thấu chi", thau_chi in [x["ma"] for x in hs.ds_tk_chi(h.name)["tk"]])

		hs.chon_tk_chi(h.name, thau_chi)
		la("hồ sơ mang tài khoản đã chọn, vẫn Đã duyệt", tuple(frappe.db.get_value(DT, h.name, ["tk_chi", "trang_thai"])), (thau_chi, hs.TT_DA_DUYET))
		la("chọn xong chưa ghi sổ gì", hs._but_toan_cua_ho_so(h.name), [])
		la("nay thấy đúng dòng sao kê", dc.chon(frappe.get_doc(DT, h.name)).name, g.name)

		la("kế toán ghi nhận được", hs.danh_dau_da_tra(h.name).get("ok"), 1)
		_so_cai(h, g, hd, tien, "Thấu chi")
		la("tài khoản mặc định không bị trừ", frappe.db.count("GL Entry", {"account": tk_md}), 0)
		dung("đã trả thì không đổi được nữa", _loi(lambda: hs.chon_tk_chi(h.name, ba_md)))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
