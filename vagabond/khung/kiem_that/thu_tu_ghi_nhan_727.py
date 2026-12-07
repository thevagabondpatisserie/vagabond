"""v727: giám đốc duyệt hồ sơ APP mà tiền đã đi thì máy tự ghi nhận Đã thanh toán.

Cổng kế toán H10.5: bút toán sinh từ cú bấm Duyệt của giám đốc (chính sách anh
Việt chọn 07/12/2026) phải là Nợ 331 của đúng hoá đơn, Có đúng tài khoản ngân
hàng của dòng sao kê, đủ số tiền, và sao kê được đối chiếu lõi. Thiếu UNC hay
sao kê lệch tiền thì không có bút toán nào, hồ sơ giữ Đã duyệt.

Mọi chứng từ là chứng từ thử của ca (nhà cung cấp, hoá đơn, sao kê giả),
hoàn nguyên bởi điểm lưu; thư báo nhà cung cấp bị chặn trong ca.
"""
import frappe
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO, cong_ty
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua, _ho_so_ncc, _unc_gia, _giao_dich_ngan_hang

DT = "Vagabond Ho So TT"


def _cho_giam_doc(tien, unc=True, tien_sao_ke=None):
	hd = _hoa_don_mua(tien)
	h = _ho_so_ncc([hd])
	frappe.db.set_value(DT, h.name, {"trang_thai": hs.TT_CHO_GD, "nguoi_tao": "lap-thu@example.com",
		"fin_boi": "ketoan-thu@example.com"}, update_modified=False)
	if unc:
		_unc_gia(h)
	g = _giao_dich_ngan_hang(h.name, tien if tien_sao_ke is None else tien_sao_ke, cong_ty())
	return hd, h, g


def _duyet(h):
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		kq = hs.duyet(h.name, "gd")
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	return kq, bo


@ca("v727 duyệt giám đốc tự ghi nhận: Nợ 331 đúng hoá đơn, Có đúng tài khoản ngân hàng, đủ tiền, sao kê đối chiếu lõi")
def _tu_ghi():
	tien = 4830000
	hd, h, g = _cho_giam_doc(tien)
	kq, bo = _duyet(h)
	la("tự ghi nhận", (kq.get("tu_ghi_nhan") or {}).get("ok"), 1)
	la("hồ sơ Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	la("một bút toán", len(bo), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	la("là phiếu chi", pe.doctype, "Payment Entry")
	la("đã ghi sổ", pe.docstatus, 1)
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	la("tiền ra từ tài khoản của dòng sao kê", pe.paid_from, tk_nh)
	la("đúng nhà cung cấp", pe.party, hd.supplier)
	la("trả vào đúng hoá đơn", [(r.reference_doctype, r.reference_name, float(r.allocated_amount)) for r in pe.references],
		[("Purchase Invoice", hd.name, float(tien))])
	gl = frappe.get_all("GL Entry", filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	no = [r for r in gl if float(r.debit) > 0]
	co = [r for r in gl if float(r.credit) > 0]
	la("Nợ đúng tài khoản phải trả của hoá đơn", [(r.account, float(r.debit), r.party) for r in no],
		[(hd.credit_to, float(tien), hd.supplier)])
	la("Có đúng tài khoản ngân hàng", [(r.account, float(r.credit)) for r in co], [(tk_nh, float(tien))])
	la("hoá đơn hết nợ", float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	g.reload()
	la("sao kê đã đối chiếu lõi", g.status, "Reconciled")
	la("sao kê không còn tiền chưa phân bổ", float(g.unallocated_amount), 0.0)


@ca("v727 duyệt giám đốc: thiếu UNC hoặc sao kê lệch tiền thì không bút toán, hồ sơ giữ Đã duyệt, sao kê chưa đối chiếu")
def _khong_tu_ghi():
	for ten, k, chu in [("thiếu UNC", dict(unc=False), "uỷ nhiệm chi"),
			("sao kê lệch 1.000 đ", dict(tien_sao_ke=4829000), None)]:
		hd, h, g = _cho_giam_doc(4830000, **k)
		kq, bo = _duyet(h)
		tu = kq.get("tu_ghi_nhan") or {}
		la("%s: không tự ghi nhận" % ten, tu.get("ok"), 0)
		if chu:
			dung("%s: lý do nói rõ, nhận '%s'" % (ten, tu.get("vi_sao")), chu in (tu.get("vi_sao") or ""))
		la("%s: hồ sơ giữ Đã duyệt" % ten, frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_DUYET)
		la("%s: không bút toán" % ten, bo, [])
		la("%s: hoá đơn còn nợ" % ten, float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 4830000.0)
		g.reload()
		dung("%s: sao kê chưa đối chiếu" % ten, g.status != "Reconciled")


GIAM_DOC_THU = "gd727@vagabond.test"


def _giam_doc_thu():
	"""Tài khoản GIẢ chỉ có vai AP Giám đốc (Codex #665 P1: vai thật trên site)."""
	if not frappe.db.exists("Role", "AP Giám đốc"):
		r = frappe.get_doc({"doctype": "Role", "role_name": "AP Giám đốc", "desk_access": 1})
		r.insert(ignore_permissions=True)
		_DA_TAO.append(("Role", r.name))
	if not frappe.db.exists("User", GIAM_DOC_THU):
		u = frappe.get_doc({"doctype": "User", "email": GIAM_DOC_THU, "first_name": "Giám đốc thử 727",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": "AP Giám đốc"}]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		_DA_TAO.append(("User", u.name))
	vai = set(frappe.get_roles(GIAM_DOC_THU))
	dung("tài khoản thử có vai giám đốc", "AP Giám đốc" in vai)
	dung("tài khoản thử không có vai kế toán", not (vai & hs.VAI_FIN))
	return GIAM_DOC_THU


@ca("v727 Codex #665: tài khoản chỉ có vai giám đốc duyệt thì không tự ghi sổ, giữ Đã duyệt; kế toán bấm tay thì ghi sổ đúng")
def _chi_vai_giam_doc():
	tien = 2650000
	hd, h, g = _cho_giam_doc(tien)
	ai = _giam_doc_thu()
	frappe.set_user(ai)
	try:
		kq, bo = _duyet(h)
	finally:
		frappe.set_user("Administrator")
	tu = kq.get("tu_ghi_nhan") or {}
	la("duyệt xong", kq.get("ok"), 1)
	la("không tự ghi nhận", tu.get("ok"), 0)
	dung("lý do nói quyền kế toán, nhận '%s'" % tu.get("vi_sao"), "quyền kế toán" in (tu.get("vi_sao") or ""))
	la("hồ sơ giữ Đã duyệt", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_DUYET)
	la("chữ ký giám đốc là tài khoản thử", frappe.db.get_value(DT, h.name, "gd_boi"), ai)
	la("không bút toán", bo, [])
	# Kế toán bấm tay sau đó: cùng hồ sơ ghi sổ đúng, chứng minh hồ sơ không kẹt.
	hs.danh_dau_da_tra(h.name, gui_thu=0)
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	la("kế toán ghi nhận được", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
		fields=["account", "debit", "credit"]) if bo else []
	la("Nợ 331 của hoá đơn", sorted((r.account, float(r.debit)) for r in gl if float(r.debit) > 0), [(hd.credit_to, float(tien))])
	la("Có tài khoản ngân hàng", sorted((r.account, float(r.credit)) for r in gl if float(r.credit) > 0), [(tk_nh, float(tien))])
