# -*- coding: utf-8 -*-
"""Phiếu trả trước nhà cung cấp đi chung Lô chi MB (v1026).

Kế toán 24/12/2026: khoản trả trước nhà cung cấp (phiếu chi gắn đơn mua, lập ở
màn Thu mua) không vào được Lô chi, phải chuyển lẻ từng khoản. Khoản này là một
Payment Entry, còn Lô chi chỉ đọc "Vagabond Ho So TT". Tệp này dựng phiếu trả
trước thành đối tượng CÙNG DẠNG hồ sơ để `lo_chi` kiểm, xuất tệp, đối chiếu
bằng đúng các luật đang có, không viết bộ luật thứ hai.

CỔNG KẾ TOÁN (H10.5): tệp này không có đường ghi sổ mới.
- Giám đốc duyệt lô: phiếu đi đúng nút "Duyệt chi" của workflow "Duyet phieu
  chi APP" (chỉ ký); ký xong `lo_chi.gd_duyet` thử tự ghi như khi duyệt trên phiếu (v1199).
- Kế toán bấm "Ghi nhận các dòng đã khớp": đi đúng thân của nút "Xác nhận đã
  chuyển tiền" (`duyet_chi.ghi_so_da_chuyen`), chỉ CHẶT hơn: đủ uỷ nhiệm chi,
  đúng một dòng tiền ra, đúng số tiền, không có đường ghi sổ sớm.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

from vagabond import lo_chi as lc

PE = "Payment Entry"
PO = "Purchase Order"


def kiem_don_mua(ds, so_tien):
	"""Đơn mua của khoản trả trước còn nhận tiền không. THUẦN. Trả (ly, nhac).

	ds: list dict {ten, docstatus, status, tong, da_tra_truoc, da_lap_hd (phần
	trăm), tien_te, phieu_khac: [(mã, tiền)]}. da_tra_truoc là phần ĐÃ ghi sổ,
	chưa gồm phiếu này; phieu_khac là phiếu trả trước khác của đơn chưa ghi sổ."""
	ly, nhac = [], []
	if not ds:
		return [(lc.CHAN, "Phiếu không gắn đơn mua nào, không phải phiếu trả trước nhà cung cấp.")], nhac
	for d in ds:
		ten = d.get("ten")
		if d.get("docstatus") != 1 or d.get("status") in ("Closed", "Cancelled"):
			ly.append((lc.CHAN, "Đơn mua %s đã đóng, đã huỷ hoặc chưa duyệt. Không trả trước cho đơn này." % ten))
			continue
		hd = float(d.get("da_lap_hd") or 0)
		if hd > 0:
			ly.append((lc.XEM, "Đơn mua %s đã có hoá đơn (%s%% giá trị). Kiểm hoá đơn đó chưa trả qua hồ sơ công nợ, "
				"tránh trả hai lần." % (ten, lc._so(round(hd, 1)))))
		if (d.get("tien_te") or "VND") != "VND":
			ly.append((lc.XEM, "Đơn mua %s không phải tiền đồng, máy không so được với tổng đơn." % ten))
		elif len(ds) == 1 and float(d.get("da_tra_truoc") or 0) + float(so_tien or 0) > float(d.get("tong") or 0) + lc.DUNG_SAI:
			ly.append((lc.CHAN, "Đơn mua %s tổng %s đ, đã trả trước %s đ: thêm khoản này là vượt giá trị đơn." % (
				ten, lc.tien_vn(d.get("tong")), lc.tien_vn(d.get("da_tra_truoc")))))
		elif d.get("phieu_khac"):
			ly.append((lc.XEM, "Đơn mua %s còn phiếu trả trước khác chưa ghi sổ: %s. Kiểm có trả hai lần không." % (
				ten, ", ".join("%s (%s đ)" % (m, lc.tien_vn(t)) for m, t in d["phieu_khac"]))))
	nhac.append("Trả trước theo đơn mua %s, hoá đơn về sau thì cấn trừ." % ", ".join(str(d.get("ten")) for d in ds))
	return ly, nhac


def kiem_tk_phieu(so_phieu, so_hien_nay):
	"""Tài khoản nhận trên phiếu có phải tài khoản đang dùng không. THUẦN.

	Nhà cung cấp đổi tài khoản thì hệ thống tạo bản mới làm mặc định và giữ bản
	cũ cho phiếu đã lập (ncc.luu_tai_khoan): phiếu cũ vẫn trỏ số cũ."""
	if so_phieu and so_hien_nay and so_phieu != so_hien_nay:
		return [(lc.XEM, "Tài khoản trên phiếu (···%s) khác tài khoản mặc định hiện nay của nhà cung cấp (···%s). "
			"Gọi nhà cung cấp xác nhận số đang dùng." % (so_phieu[-4:], so_hien_nay[-4:]))]
	return []


def trang_thai(docstatus, buoc, huy=0):
	"""Trạng thái kiểu hồ sơ của một phiếu trả trước. THUẦN.

	Tin trạng thái ghi sổ trước, chữ của workflow sau: phiếu đã ghi sổ thì tiền
	đã đi dù ô bước ghi gì."""
	from vagabond.tra_truoc import dich_buoc

	if int(docstatus or 0) == 1:
		return lc.HS_DA_TRA
	if int(docstatus or 0) == 2 or int(huy or 0):
		return "Huy"
	tt = dich_buoc(buoc)
	# Chưa ghi sổ mà ô bước ghi "đã ghi sổ" là dữ liệu lệch: không cho vào lô.
	return "Nhap" if tt == lc.HS_DA_TRA else tt


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import add_days, cint, flt, nowdate  # noqa: E402

from vagabond import ten_ho_so as ths  # noqa: E402


def la_phieu(ten):
	"""Mã này là phiếu chi (Payment Entry) chứ không phải hồ sơ thanh toán.

	Hai loại chung một dãy mã APP-yymmdd-nnnnnn nên không trùng; mã cũ lỡ trùng
	thì hồ sơ thanh toán thắng, như trước khi lô nhận phiếu trả trước."""
	return bool(ten) and not frappe.db.exists(lc.DT_HS, ten) and bool(frappe.db.exists(PE, ten))


def _phieu_khac(ten_don, tru):
	"""Phiếu trả trước khác của cùng đơn mua còn đang chờ (chưa ghi sổ)."""
	return [(r[0], flt(r[1])) for r in frappe.db.sql("""select distinct p.name, p.paid_amount from `tabPayment Entry` p
		join `tabPayment Entry Reference` r on r.parent = p.name and r.parenttype = %s
		where r.reference_doctype = %s and r.reference_name = %s and p.name != %s and p.docstatus = 0
		and p.payment_type = 'Pay' and ifnull(p.vgb_huy, 0) = 0 and ifnull(p.workflow_state, '') != %s order by p.name""",
		(PE, PO, ten_don, tru, _tra_lai()))]


def _tra_lai():
	from vagabond.tra_truoc import TT_TRA_LAI

	return TT_TRA_LAI


def _don(ten_don, tru):
	if not ten_don:
		return []
	co = {r.name: r for r in frappe.get_all(PO, filters={"name": ["in", list(ten_don)]},
		fields=["name", "docstatus", "status", "grand_total", "rounded_total", "advance_paid", "per_billed", "currency", "vgb_huy"],
		limit_page_length=0)}
	from vagabond import don_mua_hoa_don

	hoa_don = don_mua_hoa_don.doc(list(co))
	ra = []
	for t in ten_don:
		r = co.get(t) or frappe._dict()
		ra.append({"ten": t, "docstatus": 2 if cint(r.vgb_huy) else r.docstatus, "phieu_khac": _phieu_khac(t, tru), "status": r.status,
			"tong": max(flt(r.grand_total), flt(r.rounded_total)), "da_tra_truoc": flt(r.advance_paid),
			"da_lap_hd": don_mua_hoa_don.phan_tram(r.per_billed, hoa_don.get(t)), "tien_te": r.currency})
	return ra


def _tk(ten):
	if not ten:
		return frappe._dict()
	return frappe.db.get_value("Bank Account", ten, ["account_name", "bank_account_no", "iban", "bank"], as_dict=True) or frappe._dict()


def doc(ten):
	"""Phiếu trả trước dưới dạng hồ sơ, cho mọi hàm của lo_chi đọc."""
	from vagabond import ncc as mncc
	from vagabond.ngan_hang import sach_so_tk
	from vagabond.tra_truoc import la_quy_tam_ung, neo_phieu

	pe = frappe.get_doc(PE, ten)
	so = lambda b: sach_so_tk(b.get("bank_account_no") or b.get("iban") or "")
	mac_dinh = mncc.tk_mac_dinh(pe.party) if pe.party_type == "Supplier" else ""
	tk = _tk(pe.get("party_bank_account") or mac_dinh)
	tien = flt(pe.paid_amount)
	don = _don((neo_phieu(pe) or {}).get("don") or [], pe.name)
	ly, nhac = kiem_don_mua(don, tien) if cint(pe.docstatus) == 0 else ([], [])
	ly += kiem_tk_phieu(so(tk), so(_tk(mac_dinh)))
	if la_quy_tam_ung(frappe.db.get_value("Account", pe.paid_from, "account_number")):
		ly.append((lc.CHAN, "Phiếu chi từ quỹ tạm ứng cá nhân, không phải tài khoản công ty. Bỏ khỏi lô, chuyển riêng."))
	if (pe.get("paid_from_account_currency") or "VND") != "VND":
		ly.append((lc.CHAN, "Phiếu không chi bằng tiền đồng, tệp lô MB không nhận."))
	return frappe._dict(
		doctype=PE, name=pe.name, loai=lc.LOAI_TRA_TRUOC, trang_thai=trang_thai(pe.docstatus, pe.get("workflow_state"), pe.get("vgb_huy")),
		nha_cung_cap=pe.party, ten_ncc=pe.party_name or pe.party, email_ncc="",
		ten_nhan=tk.get("account_name") or pe.party_name or pe.party, stk_nhan=so(tk), ngan_hang_nhan=tk.get("bank") or "",
		tong_tien=tien, con_lai=tien, ngay=pe.posting_date, tk_chi=pe.get("bank_account") or "",
		company=pe.company, paid_from=pe.paid_from, dong=[], ly_them=ly, nhac_them=nhac)


def chan_vao_lo(ten):
	"""Chỉ phiếu trả trước nhà cung cấp (có đơn mua, đi đường duyệt phiếu chi) vào lô."""
	from vagabond.duyet_chi import la_phieu_chi_app
	from vagabond.tra_truoc import neo_phieu

	pe = frappe.get_doc(PE, ten)
	if not neo_phieu(pe) or not la_phieu_chi_app(pe):
		frappe.throw("Phiếu %s không phải phiếu trả trước nhà cung cấp, không đưa vào lô chi." % ten)


def chan_doc_unc(ten):
	"""Uỷ nhiệm chi đọc được cả khi phiếu đã cấn hết vào hoá đơn.

	Lúc đó ERPNext bỏ dòng đơn mua, chỉ giữ dấu trên dòng hoá đơn: `neo_phieu`
	vẫn nhận ra, còn `la_phieu_chi_app` (luật cho phiếu vào lô) thì không."""
	from vagabond.tra_truoc import neo_phieu

	if not neo_phieu(frappe.get_doc(PE, ten)):
		frappe.throw("Phiếu %s không phải phiếu trả trước nhà cung cấp." % ten)


def cho_man(ds_ten):
	"""{mã: dòng kiểu hồ sơ} cho các phiếu chi trong danh sách mã của lô."""
	if not ds_ten:
		return {}
	from vagabond.thu_tra_truoc import da_gui

	thu = da_gui(ds_ten)
	return {r.name: frappe._dict(name=r.name, trang_thai=trang_thai(r.docstatus, r.workflow_state, r.vgb_huy), la_phieu_chi=1,
		nha_cung_cap=r.party, email_ncc="", email_da_gui=1 if r.name in thu else 0,
		email_gui_luc=(thu.get(r.name) or {}).get("luc")) for r in frappe.get_all(PE,
			filters={"name": ["in", list(ds_ten)]}, fields=["name", "docstatus", "workflow_state", "party", "vgb_huy"], limit_page_length=0)}


def ung_vien(trong=None):
	"""Phiếu trả trước kế toán đã kiểm (chờ giám đốc, hoặc đã duyệt chờ chuyển
	tiền). Không giới hạn ngày: phiếu cũ còn treo vẫn phải thấy.
	trong: chỉ đọc đúng các mã này (v1397); None là tất cả."""
	if trong is not None and not trong:
		return []
	from vagabond.tra_truoc import TT_CHO_GD, TT_DA_DUYET_CHI, neo_don_mua

	loc = {"payment_type": "Pay", "party_type": "Supplier", "docstatus": 0, "vgb_huy": 0, "workflow_state": ["in", [TT_CHO_GD, TT_DA_DUYET_CHI]]}
	if trong is not None:
		loc["name"] = ["in", list(trong)]
	ds = frappe.get_all(PE, filters=loc,
		fields=["name", "posting_date", "party", "party_name", "paid_amount", "workflow_state", "party_bank_account", "bank_account"],
		order_by="posting_date asc, name asc", limit_page_length=0)
	if not ds:
		return []
	neo = neo_don_mua(frappe.get_all("Payment Entry Reference", filters={"parenttype": PE, "parent": ["in", [x.name for x in ds]]},
		fields=["parent", "reference_doctype", "reference_name", "advance_voucher_type", "advance_voucher_no"], limit_page_length=0))
	from vagabond.ncc import tk_mac_dinh

	return [{"ho_so": x.name, "ten_ncc": x.party_name or x.party, "ncc": x.party,
		"trang_thai": trang_thai(0, x.workflow_state), "so_tien": flt(x.paid_amount), "ngay": str(x.posting_date or ""),
		"co_tk": bool(x.party_bank_account or tk_mac_dinh(x.party)), "co_email": False, "loai": lc.LOAI_TRA_TRUOC,
		"tk_chi": x.bank_account or "", "don_mua": neo[x.name]["don"]} for x in ds if neo.get(x.name)]


def trung(ncc, tru, so_tien):
	"""Phiếu chi khác của cùng nhà cung cấp, cùng số tiền, trong 30 ngày.

	Bỏ phiếu do hồ sơ thanh toán sinh ra (mang vgb_ho_so_tt): hồ sơ đó đã được
	`lo_chi._trung` so rồi."""
	return frappe.get_all(PE, filters={"payment_type": "Pay", "party_type": "Supplier", "party": ncc, "name": ["!=", tru],
		"docstatus": ["<", 2], "vgb_huy": 0, "workflow_state": ["!=", _tra_lai()], "vgb_ho_so_tt": ["is", "not set"],
		"posting_date": [">=", add_days(nowdate(), -lc.SO_NGAY_TRUNG)],
		"paid_amount": ["between", [flt(so_tien) - lc.DUNG_SAI, flt(so_tien) + lc.DUNG_SAI]]}, pluck="name", limit_page_length=0)


def unc_tho(ten):
	"""Tờ uỷ nhiệm chi trên phiếu, cùng dạng `tra_tien_app.ds_unc_tho`."""
	from vagabond import tep_dinh_kem

	ra = []
	for url in tep_dinh_kem.doc_ds(frappe.db.get_value(PE, ten, "vgb_chi_unc")):
		f = frappe.get_all("File", filters={"file_url": url, "attached_to_doctype": PE, "attached_to_name": ten},
			fields=["name", "file_name", "file_url", "file_size", "is_private"] + ths.cot(), limit_page_length=1)
		if f:
			ra.append(f[0])
	return ra


def dinh_unc(ten, f, cu):
	"""Ghi tờ UNC vừa lưu (File `f`) vào ô uỷ nhiệm chi của phiếu.

	Đọc lại ô dưới khoá: từ v1187 kế toán đính được trên phiếu ở mọi bước, cùng lúc
	với lô đính tờ từ zip MB thì không bên nào đè mất tờ của bên kia."""
	from vagabond import tep_dinh_kem

	cu = tep_dinh_kem.doc_ds(frappe.db.get_value(PE, ten, "vgb_chi_unc", for_update=True))
	frappe.db.set_value(PE, ten, "vgb_chi_unc", tep_dinh_kem.ghi_ds(cu + [f.file_url]), update_modified=False)


def vet(ten, cau):
	from vagabond.duyet_chi import _ghi_vet

	_ghi_vet(ten, cau)


def gd_duyet(ten):
	"""Giám đốc duyệt phiếu qua ĐÚNG nút "Duyệt chi" của workflow. Không ghi sổ."""
	from frappe.model.workflow import apply_workflow

	from vagabond.duyet_chi import TT_DA_DUYET_CHI

	pe = frappe.get_doc(PE, ten, for_update=True)
	apply_workflow(pe.as_json(), "Duyệt chi")
	if frappe.db.get_value(PE, ten, "workflow_state") != TT_DA_DUYET_CHI:
		frappe.throw("Phiếu chưa sang bước đã duyệt chi.")


def ghi_nhan(ten, so_tien=None, tu_dong=False, may_lo=False):
	"""Ghi sổ phiếu trả trước khi đủ bằng chứng. Trả câu lý do khi chưa được, "" khi xong.

	Cùng hàm điều kiện với hồ sơ (`tu_ghi_nhan_app.ly_do_chua_tu_ghi`), rồi đúng
	thân của nút "Xác nhận đã chuyển tiền".

	tu_dong (v1198, anh Việt chọn 29/12/2026): máy tự ghi khi giám đốc duyệt, chặt hơn
	lượt kế toán bấm ở lô: không nhận dòng gộp cả lô, dòng sao kê phải còn nguyên, và
	không nối được sao kê thì ném lỗi để nơi gọi lùi cả bút toán.

	may_lo (v1397): lượt máy mỗi sáng ghi phần của phiếu trên dòng gộp cả lô. Điều kiện như kế toán bấm ở lô,
	thêm đúng một điều: không nối được sao kê thì lùi cả bút toán."""
	from vagabond import duyet_chi as dc
	from vagabond.tu_ghi_nhan_app import ly_do_chua_tu_ghi

	pe = frappe.get_doc(PE, ten, for_update=True)
	if cint(pe.docstatus) == 1:
		return ""
	if not tu_dong and abs(flt(pe.paid_amount) - flt(so_tien)) > lc.DUNG_SAI:
		return "Số trên lô %s đ khác số trên phiếu %s đ. Bấm Kiểm lại." % (lc.tien_vn(so_tien), lc.tien_vn(pe.paid_amount))
	bc = dc.tien_ra(ten)
	con_lai = None
	if tu_dong and bc["so_gd"] == 1 and not bc["lo"]:
		con_lai = dc._con_cho_phieu(frappe.get_doc("Bank Transaction", bc["ma_gd"], for_update=True), True)
	ly = bc["vi_sao"] or ly_do_chua_tu_ghi(
		da_duyet=pe.get("workflow_state") == dc.TT_DA_DUYET_CHI, phai_chuyen=pe.paid_amount, tam_ung=0, co_can_ung=False,
		so_unc=dc._so_unc(pe), co_gd=bool(bc["so_gd"]), theo_mau=False, so_dong=bc["so_gd"], tien_gd=bc["chi"],
		theo_lo=bc["lo"] if tu_dong else "", tien_con_lai=con_lai,
		co_vai_ke_toan=bool(dc.VAI_FIN & set(frappe.get_roles())))
	if not ly and not bc["lo"]:
		ly = dc.ly_do_dong_rieng(pe, bc["ma_gd"])
	if ly:
		return ly
	if tu_dong or may_lo:
		pe.flags["vgb_may_tu_ghi"] = 1
	dc.ghi_so_da_chuyen(pe)
	if tu_dong or may_lo:
		ly = dc.noi_sao_ke(ten)
		if ly:
			frappe.throw("Chưa nối được dòng sao kê: %s." % ly)
	else:
		dc.noi_va_ghi_vet(ten)
	return ""
