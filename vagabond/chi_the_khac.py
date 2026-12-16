# -*- coding: utf-8 -*-
"""v866: chứng từ chi cho khoản thẻ tín dụng KHÔNG thuộc Meta.

Quyết định (anh Việt chọn "Máy soạn, kế toán duyệt", 16/12/2026; chị Dung báo
TK 3411 chỉ có bút toán Meta, chi khác như Frappe Cloud, Zalo ZBS, nhà hàng,
siêu thị, phí thường niên chưa có chứng từ):
- Máy soạn sẵn chứng từ cho từng giao dịch thẻ: ngày giao dịch, số tiền, đơn vị
  chấp nhận thẻ, Có 3411 (phải trả thẻ tín dụng), gợi ý tài khoản chi theo lần
  ghi trước của cùng đơn vị. Kế toán CHỌN tài khoản chi rồi ghi sổ. Máy không tự
  ghi sổ khi chưa có người chọn tài khoản.
- Khoản hoàn tiền (refund) không thuộc Meta ghi ngược: Nợ 3411 / Có tài khoản kế
  toán chọn.
- Một giao dịch một Journal Entry. Khoá chống trùng là khoá giao dịch của
  chi_phi_meta.gop_giao_dich (cùng giao dịch ở bản gõ tay và bản từ thư là một),
  cất ở je.vgb_tu_lap = "THE:" + mã băm khoá. Lãi thẻ và trả nợ thẻ không thuộc
  luồng này (đối soát ghi Không áp dụng); dòng Meta đi luồng Chi phí Meta.
- Không sửa chứng từ đã ghi sổ. Bản nháp còn đó thì lập lại là cập nhật tại chỗ.
"""

import hashlib

from vagabond import but_toan_nhap as BN

TIEN_TO = "THE:"
LOAI_CHI = ("phat_sinh", "phi", "hoan")
KIEU_CAM = ("Receivable", "Payable", "Bank", "Cash")


# ------------------------------------------------------------ phép thuần

def ma_tu_lap(khoa):
	"""THUẦN. Mã cất ở je.vgb_tu_lap cho một giao dịch thẻ."""
	return TIEN_TO + hashlib.sha1(str(khoa).encode("utf-8")).hexdigest()[:20]


def cac_ma(g):
	"""THUẦN. Mọi mã chứng từ có thể thuộc giao dịch: khoá của nó và khoá các giao
	dịch đã gộp vào khi kế toán chọn Một giao dịch (Codex #811 P1)."""
	return [ma_tu_lap(k) for k in [g["khoa"]] + list(g.get("khoa_gop") or [])]  # cùng chi_phi_meta.cac_khoa


def la_chi_khac(loai, dv):
	"""THUẦN. Dòng sao kê thẻ thuộc luồng chứng từ chi không phải Meta."""
	from vagabond import chi_phi_meta as M

	return loai in LOAI_CHI and M.phan_loai(loai, dv) == "khong" and not M.la_meta(dv)


def chieu(loai, tien):
	"""THUẦN. "chi" (Nợ chi phí / Có thẻ) hay "hoan" (Nợ thẻ / Có chi phí)."""
	return "hoan" if loai == "hoan" or int(tien or 0) < 0 else "chi"


def dong_je(tien, loai, tk_chon, tk_the, cost_center):
	"""THUẦN. Hai dòng bút toán cho một giao dịch thẻ."""
	so = abs(BN.lam_tron_dong(tien))
	if so <= 0:
		raise ValueError("Số tiền giao dịch bằng 0.")
	no, co = (tk_chon, tk_the) if chieu(loai, tien) == "chi" else (tk_the, tk_chon)
	return [
		{"account": no, "debit_in_account_currency": so, "credit_in_account_currency": 0, "cost_center": cost_center},
		{"account": co, "debit_in_account_currency": 0, "credit_in_account_currency": so, "cost_center": cost_center},
	]


def dien_giai(the4, ngay_gd, dv, loai, tien):
	"""THUẦN. Diễn giải bút toán, chỉ bốn số cuối thẻ."""
	d = str(ngay_gd or "")
	ngay = "%s/%s/%s" % (d[8:10], d[5:7], d[:4]) if len(d) >= 10 else d
	viec = "Hoàn tiền thẻ tín dụng" if chieu(loai, tien) == "hoan" else "Chi bằng thẻ tín dụng"
	return "%s ...%s ngày %s: %s" % (viec, str(the4 or "")[-4:], ngay, str(dv or "").strip())


def goi_y_tai_khoan(dv, lich):
	"""THUẦN. Tài khoản đã dùng cho cùng đơn vị chấp nhận thẻ (mới nhất trước).

	lich: [{"dv", "tk"}] xếp mới nhất trước. Khớp cả chữ đơn vị (đã chuẩn hoá)
	trước, rồi khớp từ đầu tiên (ví dụ "GRAB*..." các chi nhánh khác nhau)."""
	from vagabond import chi_phi_meta as M

	c = M.chuan_dv(dv)
	dau = c.split(" ")[0] if c else ""
	for x in lich or []:
		if M.chuan_dv(x.get("dv")) == c and x.get("tk"):
			return x["tk"]
	for x in lich or []:
		xd = M.chuan_dv(x.get("dv"))
		if dau and len(dau) >= 4 and xd.split(" ")[0] == dau and x.get("tk"):
			return x["tk"]
	return ""


def tim_giao_dich(gd, ten_dong):
	"""THUẦN. Giao dịch (của gop_giao_dich) chứa dòng sao kê ten_dong."""
	return next((g for g in gd if ten_dong in (g.get("bang_chung") or [])), None)


def trang_thai_chung_tu(je):
	"""THUẦN. (trạng thái đối soát, ghi chú) của dòng chi khác theo chứng từ.
	je: None hoặc {"name", "docstatus"}."""
	if not je:
		return ("Chưa nối", "Chi không thuộc Meta: chưa có chứng từ chi. Kế toán bấm Soạn chứng từ chi trên dòng này.")
	if _so_nguyen(je.get("docstatus")) == 1:
		return ("Đã nối", "Chứng từ chi %s." % je["name"])
	return ("Chưa nối", "Đã có nháp %s: kế toán chọn tài khoản rồi ghi sổ." % je["name"])


def _so_nguyen(x):
	try:
		return int(x or 0)
	except (TypeError, ValueError):
		return 0


# ------------------------------------------------------------ phần chạm Frappe

import frappe  # noqa: E402
from frappe.utils import cint, getdate  # noqa: E402

def _dong(ten):
	r = frappe.db.sql(
		"""select d.name, d.nguon, d.loai, d.ma_su_kien, d.mo_ta, d.thuc_nhan, coalesce(d.thay_bang, '') thay_bang,
			n.company, n.nhom, n.trang_thai, coalesce(n.duong_vao, '') duong_vao
		from `tabVagabond Doi Soat Dong` d join `tabVagabond Doi Soat Nguon` n on n.name = d.nguon
		where d.name = %s for update""", (ten,), as_dict=True)
	if not r:
		frappe.throw("Không thấy dòng sao kê %s." % ten)
	r = r[0]
	# Codex #811 P1: cùng phép kiểm pháp nhân của màn Đối soát (User Permission
	# Company), TRƯỚC khi trả hay ghi gì; ghi sổ dưới đây bỏ qua quyền doctype.
	from vagabond import doi_soat_vendor as V

	V._chan_cong_ty(r.company)
	if r.nhom != "Thẻ tín dụng":
		frappe.throw("Dòng %s không phải sao kê thẻ tín dụng." % ten)
	if r.thay_bang or r.trang_thai == "Lỗi tệp" or r.duong_vao in ("Chờ duyệt", "Từ chối"):
		frappe.throw("Dòng %s thuộc bản sao kê đã bị thay, lỗi hoặc chưa duyệt. Mở bản sao kê đang dùng." % ten)
	return r


def quyet_dinh_thang(cty, cac_ky):
	"""Quyết định nghi trùng, đếm lệch của kế toán, cất ở bản ghi tháng Meta (cùng
	chỗ màn Chi phí Meta ghi). Khoá quyết định là chuỗi duy nhất nên gộp nhiều tháng."""
	from vagabond import chi_phi_meta as M

	qd = {}
	for ky in sorted(set(cac_ky or [])):
		if BN.ky_hop_le(ky):
			qd.update(M._quyet_dinh(BN.doc_ban_ghi(BN.LOAI_META, cty, ky)))
	return qd


def giao_dich_the(cty, cac_ky):
	"""Giao dịch thẻ của công ty theo đúng phép gộp và quyết định của màn Chi phí
	Meta (một nguồn cho nút Soạn chứng từ chi và lượt đối chiếu mỗi giờ)."""
	from vagabond import chi_phi_meta as M

	return M.gop_giao_dich(M._doc_dong_the(cty), quyet_dinh_thang(cty, cac_ky))


def _giao_dich(r, cho_quyet=False):
	"""Giao dịch của dòng. Giao dịch còn nghi trùng hay lệch số dòng giữa hai bản
	sao kê (can_quyet) thì chặn lập và ghi sổ (Codex #811 P1): kế toán quyết trước
	bằng quyet_trung_the. cho_quyet=True trả giao dịch kèm can_quyet để soạn hỏi."""
	from vagabond import chi_phi_meta as M

	sk = M.tach_su_kien(r.ma_su_kien)
	if not sk:
		frappe.throw("Dòng %s thiếu căn cước giao dịch thẻ (ngày, đơn vị, số tiền)." % r.name)
	if not la_chi_khac(r.loai, sk["dv"]):
		frappe.throw("Dòng %s không phải chi thẻ ngoài Meta. Dòng Meta ghi ở màn Chi phí Meta." % r.name)
	g = tim_giao_dich(giao_dich_the(r.company, [str(sk["ngay_gd"])[:7]]), r.name)
	if not g:
		frappe.throw("Không ghép được dòng %s vào giao dịch thẻ. Bấm Đối chiếu lại ở nguồn rồi thử lại." % r.name)
	if g.get("can_quyet") and not cho_quyet:
		frappe.throw("Giao dịch này chưa rõ là một hay hai giao dịch giữa hai bản sao kê: %s Bấm Soạn chứng từ chi để "
			"trả lời trước." % g["can_quyet"].get("mo", ""))
	return g


def kiem_quyet(can_quyet, khoa_quyet, gia_tri):
	"""THUẦN. Quyết định gửi lên có đúng câu đang hỏi của giao dịch không, giá trị
	hợp lệ không. Trả câu lỗi hay rỗng."""
	if not can_quyet or can_quyet.get("khoa_quyet") != khoa_quyet:
		return "Giao dịch này không còn câu hỏi đó. Mở lại dòng."
	gia_tri = str(gia_tri or "").strip()
	if can_quyet.get("loai") == "trung":
		return "" if gia_tri in ("mot", "hai") else "Chọn một giao dịch hay hai giao dịch."
	if can_quyet.get("loai") == "dem":
		if not gia_tri.isdigit() or not int(can_quyet.get("it") or 0) <= int(gia_tri) <= int(can_quyet.get("nhieu") or 0):
			return "Số giao dịch phải từ %s tới %s." % (can_quyet.get("it"), can_quyet.get("nhieu"))
		return ""
	return "Loại câu hỏi không hợp lệ."


def _je_cua(cty, g):
	"""Chứng từ chi đã có của giao dịch g, tìm theo mọi khoá thành viên (cac_ma).
	Đã ghi sổ đứng trước nháp."""
	r = frappe.get_all("Journal Entry", filters={"company": cty, "vgb_tu_lap": ["in", cac_ma(g)], "docstatus": ["<", 2]},
		fields=["name", "docstatus", "posting_date"], order_by="docstatus desc, creation desc", limit_page_length=1)
	return r[0] if r else None


def je_theo_gd(cty, cac_gd):
	"""{khoá giao dịch: {"name", "docstatus"}} cho đối soát nối dòng, tìm theo mọi
	khoá thành viên của giao dịch; chứng từ đã ghi sổ thắng nháp."""
	ma = {}
	for g in cac_gd or []:
		for m in cac_ma(g):
			ma[m] = g["khoa"]
	if not ma:
		return {}
	ra = {}
	for r in frappe.get_all("Journal Entry", filters={"company": cty, "vgb_tu_lap": ["in", list(ma)], "docstatus": ["<", 2]},
			fields=["name", "docstatus", "vgb_tu_lap"], order_by="docstatus asc, creation asc", limit_page_length=0):
		ra[ma[r.vgb_tu_lap]] = {"name": r.name, "docstatus": r.docstatus}
	return ra


def _lich_tk(cty):
	"""Tài khoản kế toán đã chọn cho các chứng từ chi thẻ đã ghi sổ (mới nhất trước)."""
	rows = frappe.db.sql(
		"""select je.user_remark, jea.account from `tabJournal Entry` je
		join `tabJournal Entry Account` jea on jea.parent = je.name
		where je.company = %s and je.docstatus = 1 and je.vgb_tu_lap like 'THE:%%' and jea.account != %s
		order by je.posting_date desc, je.creation desc limit 300""",
		(cty, _tk_the(cty)), as_dict=True)
	ra = []
	for r in rows:
		dv = (r.user_remark or "").split(": ", 1)[-1].split("\n")[0]
		ra.append({"dv": dv, "tk": r.account})
	return ra


def _danh_dau_dong(cac_dong, je):
	"""Cập nhật trạng thái đối soát các dòng bằng chứng ngay, không chờ lượt mỗi giờ."""
	tt, gc = trang_thai_chung_tu({"name": je.name, "docstatus": je.docstatus})
	for ten in cac_dong:
		frappe.db.set_value("Vagabond Doi Soat Dong", ten, {"trang_thai_khop": tt, "ghi_chu_khop": gc}, update_modified=False)


def _tk_the(cty):
	from vagabond import chi_phi_meta as M

	return M._tk(cty, M.TK_THE)


def _kiem_tk(cty, tk, tk_the):
	a = frappe.db.get_value("Account", tk, ["company", "is_group", "disabled", "account_type", "freeze_account",
		"account_currency"], as_dict=True)
	if not a or a.company != cty:
		frappe.throw("Tài khoản %s không thuộc công ty %s." % (tk, cty))
	if cint(a.is_group) or cint(a.disabled) or a.freeze_account == "Yes":
		frappe.throw("Tài khoản %s là tài khoản nhóm, đã tắt hoặc đóng băng. Chọn tài khoản chi tiết." % tk)
	if (a.account_type or "") in KIEU_CAM:
		frappe.throw("Tài khoản %s là công nợ hay tiền. Chi bằng thẻ ghi vào tài khoản chi phí, trả trước hay thuế." % tk)
	if tk == tk_the:
		frappe.throw("Tài khoản chi không được trùng tài khoản thẻ %s." % tk_the)
	if (a.account_currency or "VND") != "VND":
		frappe.throw("Tài khoản %s không phải tiền VND." % tk)


@frappe.whitelist()
def soan_chi_the(dong):
	"""Bản soạn sẵn cho một dòng sao kê thẻ: số tiền, ngày, đơn vị, chiều ghi,
	gợi ý tài khoản, chứng từ đã có. Chỉ đọc."""
	BN.kiem_quyen(BN.QUYEN_LAP, "soạn chứng từ chi thẻ")
	r = _dong(dong)
	g = _giao_dich(r, cho_quyet=True)
	if g.get("can_quyet"):
		cq = g["can_quyet"]
		return {"dong": r.name, "ngay": g["ngay_gd"], "dv": g["dv"], "tien": abs(int(g["tien"])),
			"can_quyet": {"loai": cq.get("loai"), "khoa_quyet": cq.get("khoa_quyet"), "mo": cq.get("mo"),
				"it": cq.get("it"), "nhieu": cq.get("nhieu")}}
	je = _je_cua(r.company, g)
	goi_y = goi_y_tai_khoan(g["dv"], _lich_tk(r.company))
	tk_nhap = ""
	if je and not je.docstatus:
		tk_the = _tk_the(r.company)
		tk_nhap = next((a for a in frappe.get_all("Journal Entry Account", filters={"parent": je.name},
			pluck="account") if a != tk_the), "")
	return {"dong": r.name, "ngay": g["ngay_gd"], "dv": g["dv"], "tien": abs(int(g["tien"])), "the4": g["the4"],
		"chieu": chieu(r.loai, g["tien"]), "dien_giai": dien_giai(g["the4"], g["ngay_gd"], g["dv"], r.loai, g["tien"]),
		"je": je.name if je else "", "docstatus": je.docstatus if je else None, "tk_nhap": tk_nhap,
		"goi_y": goi_y, "ten_goi_y": frappe.db.get_value("Account", goi_y, "account_name") if goi_y else "",
		"ghi_duoc": 1 if set(frappe.get_roles()) & set(BN.QUYEN_GHI) else 0}


@frappe.whitelist()
def tim_tk_chi(dong, tu_khoa="", so_dong=30):
	"""Tìm tài khoản chi cho dòng thẻ, theo đúng pháp nhân của dòng (Codex #811 P2:
	không dùng Company mặc định). Chỉ tài khoản chi tiết, còn dùng, VND, không phải
	công nợ hay tiền, khác tài khoản thẻ (cùng phép kiểm _kiem_tk lúc lập)."""
	BN.kiem_quyen(BN.QUYEN_LAP, "tìm tài khoản chi thẻ")
	r = _dong(dong)
	from vagabond import but_toan as BT
	from vagabond import tim_kiem

	tk_the = _tk_the(r.company)
	dk = {"company": r.company, "is_group": 0, "disabled": 0, "freeze_account": ["!=", "Yes"]}
	ds = frappe.get_all("Account",
		filters=tim_kiem.them_loc(dk, "Account", tu_khoa, ["name", "account_name", "account_number"]),
		fields=["name", "account_name", "account_type", "root_type", "account_number", "account_currency"],
		order_by="account_number asc, account_name asc", limit_page_length=(cint(so_dong) or 30) * 3)
	rows = [{"ma": x.name, "ten": BT.nhan_tk(x.account_number, x.account_name), "kieu": x.account_type or "",
		"loai": x.root_type or ""} for x in ds
		if (x.account_type or "") not in KIEU_CAM and x.name != tk_the and (x.account_currency or "VND") == "VND"]
	return {"rows": rows[:cint(so_dong) or 30], "company": r.company}


@frappe.whitelist()
def lap_chi_the(dong, tai_khoan, ghi=0):
	"""Kế toán chọn tài khoản: lập (hay cập nhật) nháp, ghi=1 thì ghi sổ luôn.
	Khoá dòng sao kê (for update) trước khi đọc chứng từ đã có: hai người bấm
	cùng lúc chỉ ra một chứng từ."""
	ghi = cint(ghi)
	BN.kiem_quyen(BN.QUYEN_GHI if ghi else BN.QUYEN_LAP, "ghi sổ chứng từ chi thẻ" if ghi else "lập chứng từ chi thẻ")
	r = _dong(dong)
	g = _giao_dich(r)
	cty = r.company
	ma = ma_tu_lap(g["khoa"])
	# Khoá mọi dòng bằng chứng của cùng giao dịch (bản gõ tay và bản từ thư).
	frappe.db.sql("select name from `tabVagabond Doi Soat Dong` where name in %s for update", (tuple(g["bang_chung"]),))
	je_co = _je_cua(cty, g)
	if je_co and je_co.docstatus == 1:
		frappe.throw("Giao dịch này đã có chứng từ chi %s ghi sổ rồi." % je_co.name)
	tk_the = _tk_the(cty)
	tai_khoan = str(tai_khoan or "").strip()
	if not tai_khoan:
		frappe.throw("Chọn tài khoản chi trước.")
	_kiem_tk(cty, tai_khoan, tk_the)
	BN.chan_khoa_so(g["ngay_gd"])
	cc = frappe.db.get_value("Company", cty, "cost_center") or ""
	dong_tk = dong_je(g["tien"], r.loai, tai_khoan, tk_the, cc)
	dg = dien_giai(g["the4"], g["ngay_gd"], g["dv"], r.loai, g["tien"])
	if je_co:
		je = frappe.get_doc("Journal Entry", je_co.name)
	else:
		je = frappe.new_doc("Journal Entry")
		je.company = cty
		je.voucher_type = "Journal Entry"
		je.vgb_tu_lap = ma
	je.set("accounts", [])
	je.posting_date = getdate(g["ngay_gd"])
	je.user_remark = dg
	for x in dong_tk:
		je.append("accounts", x)
	je.flags.ignore_permissions = True
	if je_co:
		je.save()
	else:
		je.insert()
	if ghi:
		je.submit()
	_danh_dau_dong(g["bang_chung"], je)
	return {"ok": 1, "journal_entry": je.name, "docstatus": je.docstatus, "tien": abs(int(g["tien"]))}


@frappe.whitelist()
def ghi_so_chi_the(dong):
	"""Ghi sổ nháp đã có của giao dịch (không đổi tài khoản)."""
	BN.kiem_quyen(BN.QUYEN_GHI, "ghi sổ chứng từ chi thẻ")
	r = _dong(dong)
	g = _giao_dich(r)
	frappe.db.sql("select name from `tabVagabond Doi Soat Dong` where name in %s for update", (tuple(g["bang_chung"]),))
	je_co = _je_cua(r.company, g)
	if not je_co or je_co.docstatus != 0:
		frappe.throw("Giao dịch này không có nháp chờ ghi sổ.")
	je = frappe.get_doc("Journal Entry", je_co.name)
	BN.chan_khoa_so(je.posting_date)
	je.flags.ignore_permissions = True
	je.submit()
	_danh_dau_dong(g["bang_chung"], je)
	return {"ok": 1, "journal_entry": je.name, "docstatus": je.docstatus}


@frappe.whitelist()
def quyet_trung_the(dong, khoa_quyet, gia_tri, ly_do=None):
	"""Kế toán trả lời nghi trùng (một hay hai giao dịch) hoặc đếm lệch giữa hai
	bản sao kê cho giao dịch thẻ không thuộc Meta. Ghi vào bản ghi tháng Meta của
	đúng pháp nhân, đúng tháng giao dịch (cùng chỗ màn Chi phí Meta đọc), có khoá."""
	import json

	from frappe.utils import now_datetime

	BN.kiem_quyen(BN.QUYEN_LAP, "trả lời nghi trùng sao kê thẻ")
	if not (ly_do or "").strip():
		frappe.throw("Ghi lý do để người sau còn đối chiếu.")
	r = _dong(dong)
	g = _giao_dich(r, cho_quyet=True)
	ky = str(g["ngay_gd"])[:7]
	bg = BN.khoa_ban_ghi(BN.LOAI_META, r.company, ky)
	# Đọc lại sau khoá: người khác vừa trả lời thì câu hỏi đã hết.
	g = _giao_dich(r, cho_quyet=True)
	loi = kiem_quyet(g.get("can_quyet"), khoa_quyet, gia_tri)
	if loi:
		frappe.throw(loi)
	from vagabond import chi_phi_meta as M

	qd = M._quyet_dinh(bg)
	qd[khoa_quyet] = {"gia_tri": str(gia_tri).strip(), "ly_do": ly_do.strip()[:300], "boi": frappe.session.user,
		"luc": str(now_datetime())}
	bg.quyet_dinh = json.dumps(qd, ensure_ascii=False)
	bg.flags.vgb_tu_lap = True
	bg.flags.ignore_permissions = True
	bg.save(ignore_permissions=True)
	return {"ok": 1}
