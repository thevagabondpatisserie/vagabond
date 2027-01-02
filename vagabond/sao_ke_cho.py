# -*- coding: utf-8 -*-
"""Sao kê chưa có chứng từ: MỘT nguồn cho tin 08:00 và màn cùng tên (v718).

Trước bản này, tin "Tiền vào tài khoản công ty chưa gắn chứng từ" (tin_ban_hang)
và tin "Tiền ra khỏi tài khoản công ty chưa có chứng từ" (tin_tai_chinh) mỗi tin
tự đọc bảng sao kê trong thân hàm lịch. Màn "Sao kê chưa có chứng từ" phải bày
ĐÚNG những khoản tin đang nhắc, nên hai phép đọc dời về đây; tin và màn cùng gọi.
Khác nhau duy nhất là `gio`: tin chỉ nhắc khoản đã quá 24 giờ, màn bày cả khoản mới.

Chỉ ĐỌC. Lập bút toán đi cửa but_toan.tao, gắn sao kê đi cửa but_toan_sao_ke.gan.
"""

import frappe
from frappe.utils import cint, flt

from vagabond import tien_chua_chung_tu as tcc

VAO, RA = "vao", "ra"
TOI_DA_DONG = 200


def tk_cong_ty(cong_ty=None):
	from vagabond.tin_tai_chinh import _tk_cong_ty

	tk = _tk_cong_ty()
	return tk if cong_ty is None else tk & {r["name"] for r in bank_account_cong_ty(cong_ty, True)}


def _moc_tao(gio):
	# Đọc hàm ngày giờ lúc gọi (không nhập sẵn ở đầu tệp) để ca kiểm thay được đồng hồ.
	from frappe.utils import add_to_date, now_datetime

	return add_to_date(now_datetime(), hours=-cint(gio)) if cint(gio) > 0 else None


def tien_vao(gio=0, tk=None, cong_ty=None):
	"""Khoản tiền vào tài khoản chính công ty chưa thuộc chứng từ nào, lớn trước.

	Trả [{"ten","tien","ngay","mo_ta","tham_chieu","tk","con"}]. gio > 0: chỉ khoản đã
	vào hệ thống quá `gio` giờ (tin 08:00). Tài khoản ảo của điểm bán, quỹ tạm ứng,
	khoản đã có chủ ở bất kỳ luồng nào, và đơn Pancake đã có hoá đơn đều không tính."""
	from vagabond import ban_hang, doi_soat_ck
	from vagabond.tin_ban_hang import don_pancake_trong, loc_tien_chua_gan

	tk = tk_cong_ty() if tk is None else tk
	if not tk:
		return []
	moc = _moc_tao(gio)
	rows = frappe.db.sql(
		"""select name, description, reference_number, deposit, date, unallocated_amount, bank_account
		from `tabBank Transaction`
		where docstatus < 2 and deposit > 0 and date >= %s"""
		+ (" and creation <= %s" if moc else "")
		+ " and ifnull(unallocated_amount, deposit) > 1 and bank_account in %s",
		(tcc.MOC_NHAC,) + ((moc,) if moc else ()) + (tuple(tk),), as_dict=True)
	if not rows:
		return []
	bang = doi_soat_ck.bang_dau_he()
	gds = []
	for g in rows:
		mo_ta = "%s %s" % (g.description or "", g.reference_number or "")
		khoa, _nhan = doi_soat_ck.thuoc_tk(mo_ta, bang)
		gds.append({"ten": g.name, "tien": flt(g.deposit), "ngay": str(g.date), "mo_ta": g.description or "",
			"tham_chieu": (g.reference_number or "").strip(), "tk_cty": not khoa, "da_phan_bo": 0.0,
			"tk": g.bank_account,
			"con": flt(g.unallocated_amount) if g.unallocated_amount is not None else flt(g.deposit)})
	cty = [g for g in gds if g["tk_cty"]]
	if not cty:
		return []
	co_chu = ban_hang._gd_co_chu_toan_he([{"ten": g["ten"], "mo_ta": g["mo_ta"], "tham_chieu": g["tham_chieu"],
		"da_phan_bo": 0.0} for g in cty])
	don = sorted(set().union(*[don_pancake_trong(g["mo_ta"]) for g in cty]))
	don_co_bill = set()
	if don:
		for r in frappe.get_all("Sales Invoice", filters={"custom_pancake_display_id": ["in", don], "docstatus": ["<", 2], **({"company": cong_ty} if cong_ty is not None else {})},
				fields=["custom_pancake_display_id"], limit_page_length=0):
			don_co_bill.add(str(r.custom_pancake_display_id))
	return loc_tien_chua_gan(cty, co_chu or {}, don_co_bill)


def tien_ra(gio=0, tk=None):
	"""Khoản tiền ra khỏi tài khoản công ty còn tiền chưa gắn chứng từ, lớn trước.

	Trả [{"ten","tk","ra","con","ngay","mo_ta","tham_chieu"}]."""
	from vagabond.tin_tai_chinh import loc_tien_ra

	tk = tk_cong_ty() if tk is None else tk
	if not tk:
		return []
	moc = _moc_tao(gio)
	rows = frappe.db.sql(
		"""select name, bank_account, withdrawal, unallocated_amount, date, description, reference_number
		from `tabBank Transaction` where docstatus = 1 and withdrawal > 0 and date >= %s"""
		+ (" and creation <= %s" if moc else "")
		+ " and ifnull(unallocated_amount, withdrawal) > 1 and bank_account in %s",
		(tcc.MOC_NHAC,) + ((moc,) if moc else ()) + (tuple(tk),), as_dict=True)
	gds = [{"ten": r.name, "tk": r.bank_account, "ra": r.withdrawal,
		"con": r.unallocated_amount if r.unallocated_amount is not None else r.withdrawal,
		"ngay": str(r.date), "mo_ta": r.description, "tham_chieu": (r.reference_number or "").strip()} for r in rows]
	return loc_tien_ra(gds, tk)


def _quyen():
	from vagabond import but_toan as bt

	bt._kiem(bt.QUYEN_XEM, "xem sao kê chưa có chứng từ")


def bank_account_cong_ty(cong_ty=None, chi_doc=False):
	"""Mọi Bank Account của công ty (bảng này chứa cả tài khoản nhà cung cấp, khách).

	MỘT chỗ đọc cho khối Sao kê ngân hàng của bút toán, màn Sao kê chưa có chứng từ và mẫu
	Chuyển tiền giữa hai tài khoản ngân hàng. Ca bench thay hàm này bằng tài khoản của riêng ca
	(Codex #654), nên không nơi nào được tự đọc bảng Bank Account theo is_company_account."""
	return frappe.get_all("Bank Account", filters={"is_company_account": 1, **({"company": cong_ty} if cong_ty is not None else {})},
		fields=(["name", "account", "bank", "disabled", "company"] if chi_doc else ["name", "account", "bank", "bank_account_no", "disabled", "company"]),
		order_by="name", limit_page_length=0)


def _nhan_tk(cong_ty=None, chi_doc=False):
	"""{Bank Account: (nhãn gọn, tài khoản sổ cái)} của tài khoản công ty."""
	from vagabond import doi_soat_sepay as dss

	nhan, chip, _ = dss.nhan_tai_khoan(cong_ty, True) if chi_doc else dss.nhan_tai_khoan()
	gon = {t["ma"]: t["nhan"] for t in chip}
	ra = {}
	for r in (bank_account_cong_ty(cong_ty, True) if chi_doc else bank_account_cong_ty()):
		ra[r["name"]] = (gon.get(r["name"]) or nhan.get(r["name"]) or "Tài khoản công ty", r.get("account") or "")
	return ra


def tk_cho_doi_tac(cty):
	"""{khoá đối tác: (tài khoản chờ tiền về, nhãn, tên hình thức)} của một công ty (v728).

	Tài khoản đọc ĐÚNG chỗ phí đối tác đã dùng (can_tru_phi._tk_cho): tài khoản khai cho hình thức
	thanh toán của đối tác, chỉ khi không phải ngân hàng, tiền mặt, phải thu, phải trả. Chưa khai
	thì đối tác đó không có khoá, máy không soạn bút toán."""
	from vagabond import but_toan as bt
	from vagabond import can_tru_phi as ctp

	ra = {}
	for k, v in ctp.DOI_TAC.items():
		tk = ctp._tk_cho(cty, v[3]) if cty else None
		if tk:
			a = frappe.db.get_value("Account", tk, ["account_number", "account_name"], as_dict=True) or {}
			ra[k] = (tk, "Chờ tiền về %s · %s" % (v[0], bt.nhan_tk(a.get("account_number"), a.get("account_name")) or tk), v[3])
	return ra


def cong_ty_cua_tk(cong_ty=None):
	"""{Bank Account công ty: công ty}."""
	return {r["name"]: r.get("company") or "" for r in (bank_account_cong_ty(cong_ty, True) if cong_ty is not None else bank_account_cong_ty())}


def dong_cua(g, chieu, nhan=None, cty_tk=None, cho=None, bang_va=None, chi_doc=False):
	"""Một dòng của màn cho một khoản do tien_vao, tien_ra đọc: MỘT chỗ gọi tcc.dong_man, cho cả màn
	và cửa duyệt (sao_ke_duyet đọc lại bút toán máy soạn ở đây, không tự tính lần hai).

	cho: {công ty: tk_cho_doi_tac(công ty)} dùng chung trong một lượt, đọc thêm khi thiếu."""
	nhan = _nhan_tk() if nhan is None else nhan
	cty_tk = cong_ty_cua_tk() if cty_tk is None else cty_tk
	cho = {} if cho is None else cho
	cty = cty_tk.get(g.get("tk")) or ""
	if chieu == VAO and cty not in cho:
		cho[cty] = tk_cho_doi_tac(cty)
	if chieu == RA and ("no_the", cty) not in cho:
		cho[("no_the", cty)] = no_the_cong_ty(cty, chi_doc=True) if chi_doc else no_the_cong_ty(cty)
	r = tcc.dong_man(g, chieu, g["con"], nhan, cho.get(cty) if chieu == VAO else None, bang_va,
		no_the=cho.get(("no_the", cty)) if chieu == RA else None)
	if chi_doc:
		return r
	# v1230: lô chi, hồ sơ APP, thẻ Visa MB, khách trả theo số hoá đơn. Người chỉ xem thì không đọc thêm.
	from vagabond import may_soan_sao_ke

	return may_soan_sao_ke.bo_sung(r, cty, cho, g.get("tham_chieu") or "")


def danh_dau_may_soan(ds, chieu):
	"""Các khoản kèm cờ may_soan của đúng phép soạn trên màn, cho tin 08:00. Một khoản đọc lỗi thì coi như
	chưa soạn, không làm mất cả tin."""
	nhan, cty_tk, cho, ra = _nhan_tk(), cong_ty_cua_tk(), {}, []
	for g in ds:
		try:
			co = dong_cua(g, chieu, nhan, cty_tk, cho).get("may_soan")
		except Exception:
			co = 0
			frappe.log_error(frappe.get_traceback(), "sao_ke_cho: đếm khoản máy soạn sẵn")
		ra.append(dict(g, may_soan=1 if co else 0))
	return ra


NHOM_THE = "Thẻ tín dụng"


def ky_sao_ke_the(cty):
	"""Các kỳ sao kê thẻ tín dụng đã nhận của công ty, có số Đến hạn thanh toán (v925).

	Bản gõ tay không có ô Đến hạn nên không vào. Nguồn chờ duyệt hay bị từ chối không vào.
	Trả [{"ma","den_han","tu","den","nhan"}] cho tcc.ky_tra_no_khop."""
	import json

	ra = []
	for n in frappe.get_all("Vagabond Doi Soat Nguon", filters={"company": cty, "nhom": NHOM_THE, "trang_thai": "Đã nhận"},
			fields=["name", "du_lieu", "duong_vao"], limit_page_length=0):
		if (n.duong_vao or "") in ("Chờ duyệt", "Từ chối"):
			continue
		try:
			d = json.loads(n.du_lieu or "{}")
		except ValueError:
			continue
		them, tong = d.get("them") or {}, d.get("tong") or {}
		tu, den = tcc.cua_so_tra_no(them.get("ngay_sao_ke"), them.get("ngay_den_han"))
		if not tu or not tong.get("den_han"):
			continue
		ra.append({"ma": n.name, "den_han": tong.get("den_han"), "tu": tu, "den": den,
			"nhan": "Sao kê thẻ ngày %s, hạn %s" % (tcc.ngay_dm(them.get("ngay_sao_ke")), tcc.ngay_dm(them.get("ngay_den_han")))})
	return ra


def tk_phai_tra_the(cty):
	"""Tài khoản phải trả thẻ tín dụng (3411) của công ty, cùng nguồn với bút toán Chi phí Meta.
	Chưa có tài khoản dùng được thì None (máy không soạn, kế toán lập tay)."""
	from vagabond import chi_phi_meta as C

	try:
		return C._tk(cty, C.TK_THE)
	except Exception:
		frappe.clear_messages()
		return None


def no_the_cong_ty(cty, chi_doc=False):
	"""Số liệu để nhận khoản ngân hàng tự trừ nợ thẻ (v925): kỳ sao kê thẻ, tài khoản phải trả thẻ,
	và các bút toán đã ghi Nợ tài khoản đó (kế toán ghi tay) để không soạn trùng."""
	ky = ky_sao_ke_the(cty) if cty else []
	tk = tk_phai_tra_the(cty) if ky else None
	if not tk:
		return {"ky": ky, "tk_the": None, "nhan_the": "", "je": []}
	je = frappe.db.sql(
		"""select je.name ma, je.posting_date ngay, sum(a.debit_in_account_currency) tien
		from `tabJournal Entry Account` a join `tabJournal Entry` je on je.name = a.parent
		where je.docstatus = 1 and a.account = %s and a.debit_in_account_currency > 0 and je.posting_date >= %s
		""" + ("and je.company=%s " if chi_doc else "") + "group by je.name, je.posting_date",
		(tk, tcc.MOC_NHAC) + ((cty,) if chi_doc else ()), as_dict=True)
	return {"ky": ky, "tk_the": tk, "nhan_the": frappe.db.get_value("Account", tk, "account_name") or tk,
		"je": [{"ma": j.ma, "ngay": str(j.ngay), "tien": j.tien} for j in je]}


@frappe.whitelist()
def danh_sach(chieu="", nhom="", so_ngay=0, tu_khoa=""):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond import but_toan as bt

	kiem_doc_o("SKCHO", _quyen)
	ct = bt._cong_ty_doc()
	return _doc_danh_sach(chieu, nhom, so_ngay, tu_khoa, cong_ty=ct, chi_doc=ct is not None)


def moi_khoan(nhan=None, cty_tk=None, cho=None, tk=None):
	"""Mọi khoản chưa có chứng từ kèm việc máy soạn sẵn, CHƯA lọc, CHƯA cắt: một nguồn cho màn này và
	cho màn Việc cần làm của Kế toán (viec_ke_toan)."""
	nhan = _nhan_tk() if nhan is None else nhan
	cty_tk = cong_ty_cua_tk() if cty_tk is None else cty_tk
	cho = {} if cho is None else cho
	tk = tk_cong_ty() if tk is None else tk
	return [dong_cua(g, VAO, nhan, cty_tk, cho) for g in tien_vao(0, tk)] + \
		[dong_cua(g, RA, nhan, cty_tk, cho) for g in tien_ra(0, tk)]


def _doc_danh_sach(chieu="", nhom="", so_ngay=0, tu_khoa="", cong_ty=None, chi_doc=False):
	"""Màn "Sao kê chưa có chứng từ": đúng các khoản tin 08:00 nhắc, cộng khoản mới dưới 24 giờ."""
	from vagabond import but_toan as bt

	nhan = _nhan_tk(cong_ty, True) if chi_doc else _nhan_tk()
	cty_tk, cho = (cong_ty_cua_tk(cong_ty) if chi_doc else cong_ty_cua_tk()), {}
	tk = tk_cong_ty(cong_ty) if chi_doc else tk_cong_ty()
	# v839: khoản tiền vào mang mã đơn web DW ghi rõ "Đơn web DW-...". Codex #812: khoản vào tài
	# khoản ảo (VAGABOND1 và tài khoản ảo điểm bán) KHÔNG vào màn này (tien_vao chỉ lấy tài khoản
	# chính, các khoản đó đối chiếu theo đơn), nên không truyền bảng tài khoản ảo.
	tho = moi_khoan(nhan, cty_tk, cho, tk) if not chi_doc else []
	if chi_doc:
		tho = [dong_cua(g, VAO, nhan, cty_tk, cho, chi_doc=True) for g in tien_vao(0, tk, cong_ty)] + \
			[dong_cua(g, RA, nhan, cty_tk, cho, chi_doc=True) for g in tien_ra(0, tk)]
		for r in tho:
			r.update(mo_ta="(nội dung chỉ Kế toán xem)", bank_account="", nguon_tien="")
	from frappe.utils import nowdate

	kq = tcc.loc_man(tho, chieu, nhom, so_ngay, tu_khoa, nowdate())
	kq["rows"], kq["con_nua"] = kq["rows"][:TOI_DA_DONG], max(0, len(kq["rows"]) - TOI_DA_DONG)
	vai = set(frappe.get_roles())
	# v728: duyet_duoc là quyền ghi sổ (nút Duyệt và ghi sổ, duyệt cả loạt, ghi tiền khách trả trước).
	kq.update(moc=tcc.MOC_NHAC, lap_duoc=1 if (bt.QUYEN_LAP & vai) else 0,
		duyet_duoc=1 if (bt.QUYEN_GHI & vai) else 0)
	return kq


@frappe.whitelist()
def but_toan_cho(giao_dich):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond import but_toan as bt, ncc

	kiem_doc_o("SKCHO", lambda: bt._kiem(bt.QUYEN_LAP, "gắn sao kê cho bút toán"))
	ct = None if bt.QUYEN_LAP & set(frappe.get_roles()) else ncc._cong_ty_doc()
	return _doc_but_toan_cho(giao_dich, cong_ty=ct, chi_doc=ct is not None)


def _doc_but_toan_cho(giao_dich, cong_ty=None, chi_doc=False):
	"""Các bút toán đã ghi sổ còn phía ngân hàng chưa gắn, cùng tài khoản và cùng chiều tiền với
	dòng sao kê này. Bút toán cần đúng số tiền còn lại của dòng đứng trước."""
	from vagabond import bo_sao_ke_db as bs
	from vagabond import but_toan_sao_ke as bsk

	if chi_doc:
		tks = tk_cong_ty(cong_ty)
		gd = tien_vao(0, tks, cong_ty) + tien_ra(0, tks)
		if giao_dich not in {r["ten"] for r in gd}:
			frappe.throw("Bạn chưa được đọc dòng sao kê này.", frappe.PermissionError)
	g = frappe.get_doc("Bank Transaction", giao_dich)
	tk = frappe.db.get_value("Bank Account", g.bank_account, "account")
	chieu = VAO if flt(g.deposit) > 0 else RA
	con = flt(g.unallocated_amount)
	if not tk or g.docstatus != 1:
		return {"rows": [], "con": con, "tk": tk or ""}
	# Codex #654 (cùng loại với trần 20 dòng của gợi ý): KHÔNG cắt số bút toán trước khi tính phần
	# còn chưa gắn, không thì bút toán cũ đúng số tiền rơi khỏi danh sách. Mỗi bảng đọc MỘT lần
	# cho cả danh sách, không mở từng bút toán.
	ten = frappe.db.sql_list("""select distinct a.parent from `tabJournal Entry Account` a
		join `tabJournal Entry` j on j.name = a.parent
		where a.account = %s and j.docstatus = 1 and j.posting_date >= %s
		""" + ("and j.company=%s " if chi_doc else "") + "order by j.posting_date desc, j.name desc",
		(tk, tcc.MOC_NHAC) + ((cong_ty,) if chi_doc else ()))
	rows = []
	if ten:
		tk_nh = {tk: ((bsk._tk_ngan_hang(cong_ty, True) if chi_doc else bsk._tk_ngan_hang()).get(tk) or {})}
		dong, lk = {}, {}
		# Từng dòng, không gộp trong SQL: phia_ngan_hang cộng trị tuyệt đối từng dòng như lõi.
		for r in frappe.db.sql("""select parent, account, debit_in_account_currency as no,
				credit_in_account_currency as co from `tabJournal Entry Account`
			where parenttype = 'Journal Entry' and parent in %(ten)s and account = %(tk)s
			order by parent, idx""", {"ten": tuple(ten), "tk": tk}, as_dict=True):
			dong.setdefault(r["parent"], []).append({"tk": r["account"], "no": r["no"], "co": r["co"]})
		for x in (bsk._lien_ket(ten, cong_ty) if chi_doc else bsk._lien_ket(ten)):
			lk.setdefault(x["je"], []).append(x)
		for j in frappe.get_all("Journal Entry", filters={"name": ["in", ten], **({"company": cong_ty} if chi_doc else {})},
				fields=["name", "posting_date", "user_remark", "title", "vgb_cap_ung_bt", bs.O_BO], limit_page_length=0):
			if j.get("vgb_cap_ung_bt") or j.get(bs.O_BO):
				continue
			for p in bsk.gop_da_gan(bsk.phia_ngan_hang(dong.get(j["name"]) or [], tk_nh), lk.get(j["name"]) or [], True):
				if p["tk"] == tk and p["chieu"] == chieu and p["trang_thai"] in (bsk.CHUA, bsk.MOT_PHAN):
					rows.append({"ma": j["name"], "ngay": str(j["posting_date"]), "con": p["con"],
						"dien_giai": j["name"] if chi_doc else (j.get("user_remark") or j.get("title") or j["name"]),
						"dung_tien": 1 if abs(p["con"] - con) < 0.5 else 0})
	rows.sort(key=lambda r: (-r["dung_tien"], abs((bsk._ngay(r["ngay"]) - bsk._ngay(g.date)).days) if bsk._ngay(r["ngay"]) and bsk._ngay(g.date) else 9999, r["ma"]))
	return {"rows": rows[:60], "con": con, "tk": tk, "con_nua": max(0, len(rows) - 60)}
