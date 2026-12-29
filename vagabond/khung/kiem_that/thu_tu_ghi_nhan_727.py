"""v727: giám đốc duyệt hồ sơ APP mà tiền đã đi thì máy tự ghi nhận Đã thanh toán.

Cổng kế toán H10.5: bút toán sinh từ cú bấm Duyệt của giám đốc (chính sách anh
Việt chọn 07/12/2026) phải là Nợ 331 của đúng hoá đơn, Có đúng tài khoản ngân
hàng của dòng sao kê, đủ số tiền, và sao kê được đối chiếu lõi. Thiếu UNC hay
sao kê lệch tiền thì không có bút toán nào, hồ sơ giữ Đã duyệt.

Cách ly (luật bench #592, Codex #665 vòng 2): mỗi ca dựng nhà cung cấp GIẢ, một
tài khoản sổ cái ngân hàng GIẢ và một Bank Account GIẢ riêng, nên phép chọn sao
kê của hồ sơ chỉ thấy đúng dòng sao kê của ca. Mọi chứng từ hoàn nguyên bởi
điểm lưu; thư báo nhà cung cấp bị chặn trong ca.
"""
import frappe
from frappe.utils import add_days, getdate, today
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO, cong_ty
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua, _unc_gia

DT = "Vagabond Ho So TT"


def _luu(d):
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _ncc_gia():
	return _luu(frappe.get_doc(dict(doctype="Supplier", supplier_name="NCC kiểm 727 " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company"))).name


def _ngan_hang_gia(cty):
	"""Tài khoản sổ cái ngân hàng và Bank Account riêng của ca."""
	cha = frappe.db.get_value("Account", {"company": cty, "account_type": "Bank", "is_group": 0, "disabled": 0}, "parent_account")
	if not cha:
		frappe.throw("Công ty thử chưa có tài khoản sổ cái loại Bank. Dựng nền bench trước khi kiểm.")
	tk = _luu(frappe.get_doc(dict(doctype="Account", company=cty, parent_account=cha, is_group=0,
		account_name="Ngân hàng kiểm 727 " + frappe.generate_hash(length=6), account_type="Bank",
		account_currency=frappe.db.get_value("Company", cty, "default_currency")))).name
	from vagabond.ngan_hang import chuan_hoa_hoac_bao
	ba = _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Kiểm 727 " + frappe.generate_hash(length=8),
		"bank": chuan_hoa_hoac_bao("MB"), "company": cty, "is_company_account": 1,
		"account": tk, "bank_account_no": "727" + frappe.generate_hash(length=10)})).name
	return tk, ba


def _cho_giam_doc(tien, unc=True, tien_sao_ke=None, ngay_sao_ke=None, tk_ba=None):
	"""Hồ sơ Chờ giám đốc của ca, cùng một dòng sao kê riêng mang mã hồ sơ.

	tk_ba: (sổ cái, Bank Account) của ca để nhiều hồ sơ chi chung một tài khoản."""
	cty = cong_ty()
	tk, ba = tk_ba or _ngan_hang_gia(cty)
	la("chỉ Bank Account của ca nằm trên tài khoản sổ cái của ca",
		frappe.get_all("Bank Account", filters={"company": cty, "account": tk}, pluck="name"), [ba])
	hd = _hoa_don_mua(tien, ncc=_ncc_gia())
	h = frappe.new_doc(DT)
	h.ma = hs._sinh_ma()
	h.loai, h.ngay, h.tk_chi = "NCC", today(), ba
	h.nha_cung_cap, h.ten_ncc = hd.supplier, hd.supplier_name
	h.trang_thai, h.da_tam_ung = hs.TT_DA_DUYET, 0
	h.append("dong", {"hoa_don": hd.name, "so_hd_ncc": hd.bill_no, "tong_hd": hd.grand_total,
		"con_no": hd.outstanding_amount, "so_tien": hd.outstanding_amount})
	_luu(h)
	# Dựng như fixture v445 (lưu Đã duyệt) rồi đặt về Chờ giám đốc để gọi cửa duyệt thật.
	frappe.db.set_value(DT, h.name, {"trang_thai": hs.TT_CHO_GD, "nguoi_tao": "lap-thu@example.com",
		"fin_boi": "ketoan-thu@example.com"}, update_modified=False)
	if unc:
		_unc_gia(h)
	g = frappe.new_doc("Bank Transaction")
	g.date, g.bank_account, g.deposit = ngay_sao_ke or today(), ba, 0
	g.withdrawal = tien if tien_sao_ke is None else tien_sao_ke
	g.description = "CK %s KIEM 727" % h.name.replace(".", "")
	g.reference_number = "FT-KIEM727-%s" % frappe.generate_hash(length=5)
	_luu(g)
	g.submit()
	return hd, h, g


def _dem_that():
	"""Đếm bản ghi thật có thể bị đường ghi nhận chạm, trừ chứng từ của ca."""
	cua_ca = {(d, n) for d, n in _DA_TAO}
	ra = {}
	for dt in ("Bank Transaction", "Payment Entry"):
		ra[dt] = len([n for n in frappe.get_all(dt, filters={"docstatus": 1}, pluck="name", limit_page_length=0)
			if (dt, n) not in cua_ca])
	ra["Reconciled"] = len([n for n in frappe.get_all("Bank Transaction", filters={"status": "Reconciled"}, pluck="name",
		limit_page_length=0) if ("Bank Transaction", n) not in cua_ca])
	return ra


def _duyet(h):
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		kq = hs.duyet(h.name, "gd")
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	return kq, bo


@ca("v727 duyệt giám đốc tự ghi nhận: Nợ 331 đúng hoá đơn, Có đúng tài khoản ngân hàng, đủ tiền, sao kê đối chiếu lõi")
def _tu_ghi():
	tien = 4830000
	truoc = _dem_that()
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
	la("bản ghi thật giữ nguyên số lượng và trạng thái đối chiếu", _dem_that(), truoc)


@ca("v858 tiền ra trước ngày giám đốc duyệt: phiếu chi, sổ cái và ngày thanh toán của hồ sơ mang ngày sao kê, không mang ngày bấm")
def _ngay_sao_ke():
	tien = 3912000
	ngay = add_days(today(), -2)
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien, ngay_sao_ke=ngay)
	kq, bo = _duyet(h)
	la("tự ghi nhận", (kq.get("tu_ghi_nhan") or {}).get("ok"), 1)
	la("một bút toán", len(bo), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	la("phiếu chi mang ngày sao kê", getdate(pe.posting_date), getdate(ngay))
	gl = frappe.get_all("GL Entry", filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		pluck="posting_date")
	la("sổ cái mang ngày sao kê", sorted({getdate(x) for x in gl}), [getdate(ngay)])
	la("ngày thanh toán của hồ sơ là ngày sao kê", getdate(frappe.db.get_value(DT, h.name, "ngay_thanh_toan")), getdate(ngay))
	la("hoá đơn hết nợ", float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v858 bản vá hồ sơ cũ: ngày thanh toán về ngày sao kê, phiếu chi và sổ cái giữ nguyên, chạy lại không đổi, chỉ đụng hồ sơ của ca")
def _sua_ngay_cu():
	from vagabond import tu_ghi_nhan_app as tg
	from vagabond.patches import v858_ngay_thanh_toan_sao_ke as vp
	tien = 2717000
	ngay = add_days(today(), -3)
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien, ngay_sao_ke=ngay)
	kq, bo = _duyet(h)
	la("tự ghi nhận", (kq.get("tu_ghi_nhan") or {}).get("ok"), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	# Dựng lại hồ sơ cũ trước v858: ô ngày mang ngày bấm.
	frappe.db.set_value(DT, h.name, "ngay_thanh_toan", today(), update_modified=False)
	gl_truoc = sorted((str(r.posting_date), r.account, r.debit, r.credit) for r in frappe.get_all("GL Entry",
		filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["posting_date", "account", "debit", "credit"]))
	# Gọi thật execute() của bản vá, giới hạn vào hồ sơ của ca để không đụng hồ sơ thật trên site.
	goc = tg.sua_ngay_thanh_toan_cu
	tg.sua_ngay_thanh_toan_cu = lambda ds_ho_so=None: goc([h.name])
	try:
		la("bản vá sửa đúng một hồ sơ", vp.execute(), 1)
	finally:
		tg.sua_ngay_thanh_toan_cu = goc
	la("ngày thanh toán về ngày sao kê", getdate(frappe.db.get_value(DT, h.name, "ngay_thanh_toan")), getdate(ngay))
	la("phiếu chi giữ ngày", getdate(frappe.db.get_value(pe.doctype, pe.name, "posting_date")), getdate(pe.posting_date))
	gl_sau = sorted((str(r.posting_date), r.account, r.debit, r.credit) for r in frappe.get_all("GL Entry",
		filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["posting_date", "account", "debit", "credit"]))
	la("sổ cái giữ nguyên", gl_sau, gl_truoc)
	dung("có ghi vết trên hồ sơ", frappe.db.exists("Comment", {"reference_doctype": DT, "reference_name": h.name,
		"content": ["like", "%v858%"]}))
	la("chạy lại không đổi gì", goc([h.name]), [])
	la("danh sách rỗng không đụng gì", goc([]), [])
	# Codex #818: hồ sơ cũ không có bộ sao kê, ô mã lưu SỐ THAM CHIẾU thay vì tên dòng sao kê.
	g.reload()
	cot = {"ma_giao_dich": g.reference_number, "ngay_thanh_toan": today()}
	if frappe.db.has_column(DT, "vgb_bo_sao_ke"):
		cot["vgb_bo_sao_ke"] = ""
	frappe.db.set_value(DT, h.name, cot, update_modified=False)
	la("mã là số tham chiếu: vẫn sửa đúng một hồ sơ", [x[0] for x in goc([h.name])], [h.name])
	la("mã là số tham chiếu: ngày về ngày sao kê", getdate(frappe.db.get_value(DT, h.name, "ngay_thanh_toan")), getdate(ngay))
	frappe.db.set_value(DT, h.name, {"ma_giao_dich": "FT-KHONG-CO-727", "ngay_thanh_toan": today()}, update_modified=False)
	la("mã không ra dòng nào: không đoán", goc([h.name]), [])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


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
