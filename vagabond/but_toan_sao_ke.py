# -*- coding: utf-8 -*-
"""Gắn dòng sao kê ngân hàng cho bút toán tay (v718, anh Việt 04/12/2026).

VÌ SAO CÓ TỆP NÀY
-----------------
Tin 08:00 "Tiền vào / tiền ra tài khoản công ty chưa có chứng từ" xét TỪNG DÒNG
SAO KÊ: dòng nào chưa đối chiếu với chứng từ thì sáng nào cũng nhắc. Kế toán
làm đúng câu nhắc, lập bút toán chuyển tiền giữa hai tài khoản và ghi sổ, mà
tin vẫn hiện lại: bút toán đứng riêng, không nối vào dòng sao kê, và màn Bút
toán trên app không có nút nào để nối. Phiếu chi, hồ sơ thanh toán, công nợ
đều có nút chọn sao kê; bút toán thì chưa.

Tệp này thêm đúng cái nút đó. KHÔNG sinh bút toán, KHÔNG đổi sổ cái: chỉ ghi
phần đối chiếu (Bank Transaction Payments) qua chính phép phân bổ của lõi
ERPNext, như Đối chiếu ngân hàng trên Desk vẫn làm. Thao tác do kế toán bấm.

MỘT "PHÍA NGÂN HÀNG" LÀ GÌ
--------------------------
Lõi tính theo (bút toán, tài khoản sổ cái ngân hàng): mọi dòng của bút toán
trên cùng một tài khoản ngân hàng gộp làm một số. Ở đây cũng vậy: mỗi tài
khoản ngân hàng của công ty xuất hiện trong bút toán là một phía, Nợ nhiều
hơn Có là tiền VÀO tài khoản, ngược lại là tiền RA. Bút toán chuyển tiền giữa
hai tài khoản có hai phía, gắn riêng từng phía.

SỐ TIỀN KHÔNG ĐỦ ĐỂ HỆ THỐNG TỰ GẮN
-----------------------------------
Hệ thống chỉ GỢI Ý khi có đúng một dòng cùng tài khoản, cùng số tiền, lệch tối
đa LECH_NGAY_GOI_Y ngày và chưa ai dùng. Người bấm mới gắn.
"""

import json
from datetime import date

from vagabond.tien_chua_chung_tu import tu_moc

LECH_NGAY_GOI_Y = 3

CHUA, MOT_PHAN, DU, KHONG = "chua", "mot_phan", "du", "khong_dong_bo"
NHAN_TRANG_THAI = {
	CHUA: "Chưa gắn sao kê",
	MOT_PHAN: "Gắn một phần",
	DU: "Đã gắn sao kê",
	KHONG: "Không cần gắn",
}
VAO, RA, HON_HOP = "vao", "ra", "hon_hop"


# ------------------------------------------------------------ phần thuần
# Trên mốc này KHÔNG chạm Frappe, để kiểm thử được mà không cần site.


def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def phia_ngan_hang(dong, tk_nh):
	"""Các phía ngân hàng của một bút toán. THUẦN.

	dong:  [{"tk", "no", "co"}] các dòng định khoản.
	tk_nh: {tài khoản sổ cái: {"bank_account": [...], "nhan": str, "dong_bo": 0/1}}
	       chỉ gồm tài khoản ngân hàng của công ty.
	Trả [{"tk", "nhan", "chieu", "tien", "bank_account", "dong_bo"}] theo thứ tự xuất hiện.

	Số tiền tính ĐÚNG như lõi ERPNext (get_related_bank_gl_entries): cộng trị tuyệt đối từng
	dòng trên tài khoản đó, không bù trừ Nợ với Có. Bút toán vừa ghi Nợ vừa ghi Có cùng một
	tài khoản ngân hàng (hiếm) có chiều "hon_hop": app không gắn, kế toán gắn ở Đối chiếu
	ngân hàng trên Desk, vì một phía như vậy ứng với cả dòng tiền vào lẫn dòng tiền ra.
	"""
	gom, thu_tu = {}, []
	for d in dong or []:
		tk = d.get("tk")
		if tk not in (tk_nh or {}):
			continue
		if tk not in gom:
			gom[tk] = [0.0, 0.0]
			thu_tu.append(tk)
		net = _f(d.get("no")) - _f(d.get("co"))
		gom[tk][0 if net > 0 else 1] += abs(net)
	ra = []
	for tk in thu_tu:
		no, co = round(gom[tk][0], 2), round(gom[tk][1], 2)
		if no + co < 0.5:
			continue
		o = tk_nh[tk]
		ra.append({
			"tk": tk, "nhan": o.get("nhan") or tk, "tien": no + co,
			"chieu": HON_HOP if (no >= 0.5 and co >= 0.5) else (VAO if no >= 0.5 else RA),
			"bank_account": list(o.get("bank_account") or []), "dong_bo": 1 if o.get("dong_bo") else 0,
		})
	return ra


def trang_thai(tien, da_gan, dong_bo, trong_moc=True):
	"""Trạng thái gắn sao kê của một phía. THUẦN.

	Tài khoản không đồng bộ sao kê, hoặc bút toán trước mốc nhắc (khoản cũ kế toán
	bỏ qua, cùng mốc với tin 08:00) thì không cần gắn."""
	if not dong_bo or not trong_moc:
		return KHONG
	if _f(da_gan) >= _f(tien) - 0.5:
		return DU
	return MOT_PHAN if _f(da_gan) > 0.5 else CHUA


def gop_da_gan(cac_phia, lien_ket, trong_moc=True):
	"""Điền phần đã gắn vào từng phía. THUẦN.

	lien_ket: [{"tk", "tien", ...}] các phần đối chiếu của bút toán, tk là tài
	khoản sổ cái của dòng sao kê. Trả danh sách phía mới, mỗi phía thêm
	"da_gan" (tiền), "con" (tiền còn chưa gắn), "trang_thai", "nhan_trang_thai",
	"gan" (các phần đối chiếu của phía đó). Phần đối chiếu ở tài khoản không
	thuộc phía nào thì bỏ qua, không cộng nhầm sang phía khác."""
	ra = []
	for p in cac_phia or []:
		cua = [dict(x) for x in lien_ket or [] if x.get("tk") == p["tk"]]
		da = round(sum(_f(x.get("tien")) for x in cua), 2)
		tt = trang_thai(p["tien"], da, p.get("dong_bo"), trong_moc)
		q = dict(p)
		q.update(da_gan=da, con=max(0.0, round(p["tien"] - da, 2)), trang_thai=tt,
			nhan_trang_thai=NHAN_TRANG_THAI[tt], gan=cua)
		ra.append(q)
	return ra


def tom_tat(cac_phia):
	"""Một chữ cho cả bút toán trên màn danh sách. THUẦN.

	"" khi bút toán không có phía nào cần gắn; "du" khi mọi phía cần gắn đã đủ;
	còn lại "chua" (gắn một phần vẫn là chưa xong việc)."""
	tt = [p.get("trang_thai") for p in cac_phia or [] if p.get("trang_thai") != KHONG]
	if not tt:
		return ""
	return DU if all(t == DU for t in tt) else CHUA


def _ngay(s):
	try:
		y, m, d = str(s or "")[:10].split("-")
		return date(int(y), int(m), int(d))
	except Exception:
		return None


def goi_y_duy_nhat(ung_vien, tien, ngay, lech_ngay=LECH_NGAY_GOI_Y):
	"""Dòng sao kê DUY NHẤT đáng gợi ý cho một phía, không thì None. THUẦN.

	ung_vien: [{"name", "con_lai", "ngay", "chu"}] cùng tài khoản và cùng chiều
	tiền với phía. Chỉ gợi ý khi đúng một dòng còn dùng được đúng bằng số cần gắn,
	lệch ngày tối đa lech_ngay và chưa chứng từ nào giữ. Hai dòng cùng đạt thì
	KHÔNG gợi ý: để người mở danh sách chọn, hệ thống không đoán."""
	moc = _ngay(ngay)
	if not moc or _f(tien) <= 0:
		return None
	dat = []
	for g in ung_vien or []:
		n = _ngay(g.get("ngay"))
		if g.get("chu") or not n or abs((n - moc).days) > lech_ngay:
			continue
		if abs(_f(g.get("con_lai")) - _f(tien)) >= 0.5:
			continue
		dat.append(g)
	return dat[0] if len(dat) == 1 else None


def kiem_chon(phia, dong, thong_tin):
	"""Lỗi chặn một lượt gắn, "" là được. THUẦN.

	phia:      phía sau gop_da_gan (cần "con", "chieu", "bank_account").
	dong:      [{"name", "phan_bo"}] người chọn.
	thong_tin: {tên dòng sao kê: {"con_lai", "bank_account", "chieu", "xac_nhan",
	           "vnd", "chu", "da_gan"}} đọc SAU khoá.
	Tổng phần chọn phải đúng bằng phần còn chưa gắn của phía: thiếu thì tin vẫn
	nhắc, thừa thì lấy tiền của chứng từ khác."""
	if not phia:
		return "Bút toán không có dòng tài khoản ngân hàng này. Tải lại bút toán."
	if not phia.get("dong_bo"):
		return "Tài khoản này chưa đồng bộ sao kê nên không gắn được."
	if phia.get("chieu") == HON_HOP:
		return "Bút toán ghi cả Nợ và Có trên tài khoản ngân hàng này. Gắn sao kê ở Đối chiếu ngân hàng trên Desk."
	if _f(phia.get("con")) < 0.5:
		return "Phía này đã gắn đủ sao kê. Tải lại bút toán."
	if not dong:
		return "Chọn ít nhất một dòng sao kê."
	tong, da = 0.0, set()
	for d in dong:
		ten = d.get("name")
		if ten in da:
			return "Dòng sao kê %s bị chọn hai lần." % ten
		da.add(ten)
		g = (thong_tin or {}).get(ten)
		if not g:
			return "Không còn dòng sao kê %s. Tải lại để chọn." % ten
		if not g.get("xac_nhan"):
			return "Dòng sao kê %s chưa xác nhận hoặc đã huỷ." % ten
		if not g.get("vnd"):
			return "Dòng sao kê %s không phải tiền đồng." % ten
		if g.get("bank_account") not in (phia.get("bank_account") or []):
			return "Dòng sao kê %s thuộc tài khoản khác với dòng bút toán." % ten
		if g.get("chieu") != phia.get("chieu"):
			return "Dòng sao kê %s là tiền %s, dòng bút toán là tiền %s tài khoản." % (
				ten, "vào" if g.get("chieu") == VAO else "ra", "vào" if phia.get("chieu") == VAO else "ra khỏi")
		if g.get("da_gan"):
			return "Dòng sao kê %s đã gắn vào bút toán này rồi." % ten
		if g.get("chu"):
			return "Dòng sao kê %s đang thuộc %s. Kiểm chứng từ đó trước." % (ten, g["chu"])
		pb = _f(d.get("phan_bo"))
		if pb < 0.5:
			return "Phần tiền chọn trên dòng %s không hợp lệ." % ten
		if pb > _f(g.get("con_lai")) + 0.5:
			return "Dòng sao kê %s chỉ còn dùng được %s đ." % (ten, "{:,.0f}".format(_f(g.get("con_lai"))).replace(",", "."))
		tong += pb
	if abs(tong - _f(phia.get("con"))) >= 0.5:
		return "Các dòng đã chọn cộng %s đ, phía này cần gắn đúng %s đ." % (
			"{:,.0f}".format(tong).replace(",", "."), "{:,.0f}".format(_f(phia.get("con"))).replace(",", "."))
	return ""


def dem_tom_tat(tom_tat_theo_ma):
	"""Đếm cho hàng chip của màn danh sách. THUẦN. {"chua": n, "du": n}."""
	ra = {CHUA: 0, DU: 0}
	for v in (tom_tat_theo_ma or {}).values():
		if v in ra:
			ra[v] += 1
	return ra


# ------------------------------------------------------------ phần chạm hệ

try:
	import frappe
	from frappe.utils import add_days, cint, flt
except ImportError:  # CI tay không: phép thuần vẫn kiểm được
	frappe = None

JE = "Journal Entry"
BT = "Bank Transaction"


def _quyen(viec):
	from vagabond import but_toan as bt

	bt._kiem(bt.QUYEN_LAP, viec)


def _tk_ngan_hang(cong_ty=None, chi_doc=False):
	"""{tài khoản sổ cái: {"bank_account", "nhan", "dong_bo"}} của tài khoản công ty.

	Chỉ tài khoản đang đồng bộ sao kê (cùng nguồn với mọi cửa gắn tiền:
	doi_soat_sepay.tai_khoan_duoc_khop) mới gắn được. Tài khoản ngân hàng của
	nhà cung cấp, khách nằm chung bảng Bank Account nên phải lọc is_company_account."""
	from vagabond import doi_soat_sepay as dss
	from vagabond import sao_ke_cho

	nhan, chip, _ = dss.nhan_tai_khoan(cong_ty=cong_ty, chi_doc=True) if chi_doc else dss.nhan_tai_khoan()
	gon = {t["ma"]: t["nhan"] for t in chip}
	ra = {}
	rows = sao_ke_cho.bank_account_cong_ty(cong_ty=cong_ty, chi_doc=True) if chi_doc else sao_ke_cho.bank_account_cong_ty()
	# Lõi chỉ đối chiếu chứng từ trên tài khoản sổ cái LOẠI Bank; tài khoản khai loại khác thì
	# coi như không đồng bộ, không mời gắn rồi để lõi từ chối bằng một câu tiếng Anh.
	la_bank = set(frappe.get_all("Account", filters={"name": ["in", sorted({r["account"] for r in rows if r.get("account")}) or [""]],
		"account_type": "Bank"}, pluck="name", limit_page_length=0))
	for r in rows:
		if not r.get("account"):
			continue
		o = ra.setdefault(r["account"], {"bank_account": [], "nhan": "", "dong_bo": 0})
		if r["name"] in gon and r["account"] in la_bank:
			o["bank_account"].append(r["name"])
			o["dong_bo"] = 1
			o["nhan"] = o["nhan"] or gon[r["name"]]
		elif not o["nhan"]:
			o["nhan"] = nhan.get(r["name"]) or ""
	return ra


def _lien_ket(ds_je, cong_ty=None, chi_doc=False):
	"""Các phần đối chiếu đang có của những bút toán này, kèm tài khoản sổ cái của dòng sao kê."""
	ds = sorted({x for x in ds_je or [] if x})
	if not ds:
		return []
	return frappe.db.sql("""select p.payment_entry as je, p.parent as name, p.allocated_amount as tien,
			p.reconciliation_type as loai, b.bank_account, b.date as ngay, b.description as mo_ta,
			a.account as tk
		from `tabBank Transaction Payments` p
		join `tabBank Transaction` b on b.name = p.parent
		left join `tabBank Account` a on a.name = b.bank_account
		where p.parenttype = 'Bank Transaction' and p.payment_document = 'Journal Entry'
			and p.payment_entry in %(ds)s and b.docstatus = 1""" +
		(" and a.company=%(ct)s" if cong_ty is not None else "") + """
		order by b.date, p.parent""", {"ds": tuple(ds), **({"ct": cong_ty} if cong_ty is not None else {})}, as_dict=True)


def _giu_bo(d):
	"""Bút toán đang giữ bộ sao kê của luồng khác (cấp quỹ tạm ứng): gắn và bỏ ở màn của luồng đó."""
	from vagabond import bo_sao_ke_db as bs

	try:
		return bool(d.get("vgb_cap_ung_bt") or bs.doc_hien_tai(d)["dong"])
	except Exception:
		return True


def _phia(d, tk_nh=None, lien_ket=None, cong_ty=None, chi_doc=False):
	tk_nh = (_tk_ngan_hang(cong_ty=cong_ty, chi_doc=True) if chi_doc else _tk_ngan_hang()) if tk_nh is None else tk_nh
	dong = [{"tk": x.account, "no": x.debit_in_account_currency, "co": x.credit_in_account_currency}
		for x in d.accounts]
	lk = (_lien_ket([d.name], cong_ty=cong_ty) if chi_doc else _lien_ket([d.name])) if lien_ket is None else lien_ket
	return gop_da_gan(phia_ngan_hang(dong, tk_nh), lk, tu_moc(d.posting_date))


def _chu_toan_he(gds):
	"""{tên dòng: ai đang giữ}. Cùng nguồn với tin 08:00 (ban_hang._gd_co_chu_toan_he)."""
	from vagabond import ban_hang

	return ban_hang._gd_co_chu_toan_he([{"ten": g["name"], "mo_ta": g.get("description") or g.get("mo_ta") or "",
		"tham_chieu": (g.get("reference_number") or "").strip(), "da_phan_bo": 0.0} for g in gds]) or {}


def _goi_y(d, p):
	"""Dòng sao kê duy nhất đáng gợi ý cho phía p của bút toán d, không thì None."""
	from vagabond import bo_sao_ke_db as bs

	if p["trang_thai"] not in (CHUA, MOT_PHAN) or not p["bank_account"] or p["chieu"] == HON_HOP:
		return None
	cot = "deposit" if p["chieu"] == VAO else "withdrawal"
	rows = frappe.get_all(BT, filters=[
		["bank_account", "in", p["bank_account"]], ["docstatus", "=", 1], [cot, ">", 0],
		["date", "between", [add_days(d.posting_date, -LECH_NGAY_GOI_Y), add_days(d.posting_date, LECH_NGAY_GOI_Y)]],
		["unallocated_amount", "between", [p["con"] - 0.5, p["con"] + 0.5]],
	], fields=["name", "date", "description", "reference_number", "bank_account", cot + " as tien"],
		order_by="date desc, name", limit_page_length=0)
	# Codex #654: KHÔNG cắt số dòng ở đây. Bộ lọc đã hẹp (một tài khoản, đúng số tiền, 7 ngày);
	# cắt 20 dòng trước khi loại dòng đã có chủ thì "đúng một dòng" có thể là hai.
	if not rows:
		return None
	chu = _chu_toan_he(rows)
	uv = []
	for g in rows:
		try:
			con = float(bs.con_lai(frappe.get_doc(BT, g["name"]), d))
		except Exception:
			con = 0.0
		uv.append({"name": g["name"], "ngay": str(g["date"]), "con_lai": con, "chu": chu.get(g["name"]) or "",
			"tien": flt(g["tien"]), "mo_ta": (g.get("description") or "").strip()})
	g = goi_y_duy_nhat(uv, p["con"], d.posting_date)
	return {"name": g["name"], "ngay": g["ngay"], "tien": g["tien"], "mo_ta": g["mo_ta"]} if g else None


def tinh(d, cong_ty=None, chi_doc=False):
	"""Khối "Sao kê ngân hàng" của màn một bút toán. Chỉ bút toán đã ghi sổ mới có."""
	if d.docstatus != 1:
		return None
	from vagabond import but_toan as bt

	phia = _phia(d, cong_ty=cong_ty, chi_doc=True) if chi_doc else _phia(d)
	if not phia:
		return None
	giu_bo = _giu_bo(d)
	duoc = 1 if not chi_doc and (bt.QUYEN_LAP & set(frappe.get_roles())) and not giu_bo else 0
	for p in phia:
		p["gan"] = [{"name": x["name"], "ngay": str(x.get("ngay") or ""), "tien": flt(x.get("tien")),
			"mo_ta": "" if chi_doc else (x.get("mo_ta") or "").strip(), "bo_duoc": 1 if duoc and x.get("loai") != "Voucher Created" else 0}
			for x in p["gan"]]
		p["gan_duoc"] = 1 if duoc and p["trang_thai"] in (CHUA, MOT_PHAN) and p["chieu"] != HON_HOP else 0
		p["goi_y"] = _goi_y(d, p) if p["gan_duoc"] else None
	if chi_doc:
		for p in phia:
			p["bank_account"] = []
	return {"phia": phia, "tom_tat": tom_tat(phia),
		"ghi_chu": "Bút toán cấp quỹ tạm ứng: sao kê gắn và bỏ ở màn Tạm ứng." if giu_bo else ""}


def tom_tat_ds(rows, cong_ty=None, chi_doc=False):
	"""{mã bút toán: "chua" | "du"} cho màn danh sách. Hai truy vấn cho cả danh sách.

	rows: [{"name", "posting_date", "docstatus"}]. Chỉ bút toán đã ghi sổ, từ mốc nhắc."""
	ten = [r["name"] for r in rows or [] if cint(r.get("docstatus")) == 1 and tu_moc(r.get("posting_date"))]
	tk_nh = _tk_ngan_hang(cong_ty=cong_ty, chi_doc=True) if chi_doc else _tk_ngan_hang()
	dong_bo = sorted(tk for tk, o in tk_nh.items() if o.get("dong_bo"))
	if not ten or not dong_bo:
		return {}
	theo = {}
	# Từng dòng, KHÔNG gộp trong SQL: phia_ngan_hang cộng trị tuyệt đối từng dòng như lõi.
	for r in frappe.db.sql("""select parent, account, debit_in_account_currency as no,
			credit_in_account_currency as co from `tabJournal Entry Account`
		where parenttype = 'Journal Entry' and parent in %(ten)s and account in %(tk)s
		order by parent, idx""", {"ten": tuple(ten), "tk": tuple(dong_bo)}, as_dict=True):
		theo.setdefault(r["parent"], []).append({"tk": r["account"], "no": r["no"], "co": r["co"]})
	if not theo:
		return {}
	lk = {}
	for x in (_lien_ket(list(theo), cong_ty=cong_ty) if chi_doc else _lien_ket(list(theo))):
		lk.setdefault(x["je"], []).append(x)
	ra = {}
	for ma, dong in theo.items():
		t = tom_tat(gop_da_gan(phia_ngan_hang(dong, tk_nh), lk.get(ma) or [], True))
		if t:
			ra[ma] = t
	return ra


def _doc_je(ma):
	d = frappe.get_doc(JE, ma)
	if d.docstatus != 1:
		frappe.throw("Chỉ gắn sao kê cho bút toán đã ghi sổ.")
	return d


def _phia_cua(d, tk):
	for p in _phia(d):
		if p["tk"] == tk:
			return p
	return None


@frappe.whitelist()
def ung_vien(ma, tk, so_ngay=45, tu_khoa="", tai_khoan="", thu_tu="goi_y", bat_dau=0):
	"""Các dòng sao kê để chọn cho một phía của bút toán. Dòng chưa dùng được hiện rõ lý do."""
	from vagabond import bo_sao_ke_db as bs
	from vagabond import doi_soat_sepay as dss

	from vagabond.but_toan import _kiem_cua_doc_chung
	_kiem_cua_doc_chung()
	_quyen("gắn sao kê cho bút toán")
	d = _doc_je(ma)
	p = _phia_cua(d, tk)
	if not p or not p["dong_bo"]:
		frappe.throw("Dòng tài khoản này chưa đồng bộ sao kê nên không gắn được.")
	if p["chieu"] == HON_HOP:
		frappe.throw("Bút toán ghi cả Nợ và Có trên tài khoản ngân hàng này. Gắn sao kê ở Đối chiếu ngân hàng trên Desk.")
	if p["con"] < 0.5:
		frappe.throw("Phía này đã gắn đủ sao kê.")
	cua_phia = set(p["bank_account"])
	tai_khoan = tai_khoan if tai_khoan in cua_phia else (p["bank_account"][0] if len(cua_phia) == 1 else "")
	chieu = dss.VAO if p["chieu"] == VAO else dss.RA
	gds = [g for g in dss.dong_sao_ke(chieu, so_ngay, tai_khoan=tai_khoan or None, gioi_han=0)
		if g.get("bank_account") in cua_phia]
	chu = _chu_toan_he(gds)

	def ly_do(g):
		if g.get("bank_account") not in cua_phia:
			return "Dòng này thuộc tài khoản khác với dòng bút toán."
		if cint(g.get("docstatus")) != 1:
			return "Dòng sao kê chưa xác nhận."
		return ""

	kq = dss.danh_sach_chon(chieu, "", p["con"], so_ngay, tu_khoa, tai_khoan, thu_tu, bat_dau, ly_do=ly_do, chiem=chu)
	for r in kq["rows"]:
		try:
			con = float(bs.con_lai(frappe.get_doc(BT, r["name"]), d))
		except Exception:
			con = 0.0
		r["con_lai"] = con
		if con <= 0 and r.get("dung_duoc"):
			r.update(dung_duoc=0, vi_sao_khong="Giao dịch đã được dùng hết; chọn dòng khác.")
	kq["chon_bo"] = 1
	kq["tai_khoan_sepay"] = [t for t in kq["tai_khoan_sepay"] if t["ma"] in cua_phia]
	kq.update(ten_man="bút toán", nhan_phia=p["nhan"], chieu=p["chieu"])
	return kq


def _khoa_bt(ds):
	for ten in sorted(set(ds)):
		if not frappe.db.get_value(BT, ten, "name", for_update=True):
			frappe.throw("Không còn dòng sao kê %s. Tải lại để chọn." % ten)


def _tien_vn(x):
	return "{:,.0f}".format(flt(x)).replace(",", ".")


@frappe.whitelist(methods=["POST"])
def gan(ma, tk, dong):
	"""Gắn các dòng sao kê đã chọn vào một phía của bút toán đã ghi sổ.

	Thứ tự khoá: dòng sao kê theo tên, rồi bút toán (cùng thứ tự với cấp quỹ).
	Mọi phép kiểm đọc SAU khoá. Phân bổ do lõi tính; lệch phần đã chọn thì dừng cả lượt."""
	from vagabond import bo_sao_ke_db as bs
	from vagabond.bo_sao_ke import doc_bo

	_quyen("gắn sao kê cho bút toán")
	try:
		dong = doc_bo({"dong": json.loads(dong) if isinstance(dong, str) else dong, "chung_tu": []})["dong"]
	except Exception:
		frappe.throw("Danh sách dòng sao kê không hợp lệ. Tải lại rồi chọn lại.")
	sp = "bt_sk_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(sp)
	try:
		_khoa_bt([x["name"] for x in dong])
		d = frappe.get_doc(JE, ma, for_update=True)
		if d.docstatus != 1:
			frappe.throw("Chỉ gắn sao kê cho bút toán đã ghi sổ.")
		if _giu_bo(d):
			frappe.throw("Bút toán cấp quỹ tạm ứng: sao kê gắn và bỏ ở màn Tạm ứng.")
		p = _phia_cua(d, tk)
		gs = {x["name"]: frappe.get_doc(BT, x["name"]) for x in dong}
		chu = _chu_toan_he([{"name": g.name, "description": g.description, "reference_number": g.reference_number}
			for g in gs.values()])
		tt = {}
		for ten, g in gs.items():
			ra_, vao_ = flt(g.withdrawal), flt(g.deposit)
			try:
				con = float(bs.con_lai(g, d, khoa=True))
			except ValueError as e:
				frappe.throw("Dòng sao kê %s: %s" % (ten, str(e)))
			tt[ten] = {
				"con_lai": con, "bank_account": g.bank_account,
				"chieu": VAO if vao_ > 0 and not ra_ else (RA if ra_ > 0 and not vao_ else ""),
				"xac_nhan": 1 if g.docstatus == 1 else 0, "vnd": 1 if g.currency == "VND" else 0,
				"chu": chu.get(ten) or "",
				"da_gan": 1 if any(r.payment_document == JE and r.payment_entry == d.name for r in g.payment_entries) else 0,
			}
		loi = kiem_chon(p, dong, tt)
		if loi:
			frappe.throw(loi)
		for x in sorted(dong, key=lambda x: x["name"]):
			g, pb = gs[x["name"]], flt(x["phan_bo"])
			g.flags.ignore_permissions = True
			g.add_payment_entries([{"payment_doctype": JE, "payment_name": d.name}])
			# Hạn mức của lượt này là phần người chọn, không phải cả số dư dòng sao kê
			# (cùng cách với bo_sao_ke_db.noi). Lõi tự tính allocated_amount từ sổ cái.
			g.unallocated_amount = min(flt(g.unallocated_amount), pb)
			g.allocate_payment_entries()
			g.save(ignore_permissions=True)
			that = sum(flt(r.tien) for r in bs._loi(g.name) if r.doctype == JE and r.name == d.name)
			if abs(that - pb) >= 0.5:
				frappe.throw("Đối chiếu chỉ nhận %s trên %s đ của dòng %s. Đã dừng cả lượt, chưa gắn dòng nào." % (
					_tien_vn(that), _tien_vn(pb), g.name))
		d.add_comment("Comment", "Gắn sao kê %s: %s" % (p["nhan"], "; ".join(
			"%s %s đ" % (x["name"], _tien_vn(x["phan_bo"])) for x in dong)))
	except Exception:
		frappe.db.rollback(save_point=sp)
		raise
	return {"ok": 1, "loi_nhan": "Đã gắn %d dòng sao kê, %s đ, vào bút toán %s." % (
		len(dong), _tien_vn(sum(flt(x["phan_bo"]) for x in dong)), ma)}


@frappe.whitelist(methods=["POST"])
def bo_gan(ma, giao_dich):
	"""Bỏ gắn một dòng sao kê khỏi bút toán (gắn nhầm). Không huỷ, không sửa bút toán.

	Bấm lại khi đã bỏ rồi thì trả lời đã bỏ, không báo lỗi."""
	_quyen("bỏ gắn sao kê của bút toán")
	sp = "bt_sk_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(sp)
	try:
		_khoa_bt([giao_dich])
		d = frappe.get_doc(JE, ma, for_update=True)
		if _giu_bo(d):
			frappe.throw("Bút toán cấp quỹ tạm ứng: sao kê gắn và bỏ ở màn Tạm ứng.")
		g = frappe.get_doc(BT, giao_dich)
		dong = [r for r in g.payment_entries if r.payment_document == JE and r.payment_entry == d.name]
		if not dong:
			return {"ok": 1, "da_lam_roi": 1, "loi_nhan": "Dòng sao kê này không còn gắn với bút toán %s." % ma}
		if any(r.reconciliation_type == "Voucher Created" for r in dong):
			frappe.throw("Bút toán này do Đối chiếu ngân hàng lập ra từ chính dòng sao kê. Bỏ đối chiếu ở Đối chiếu ngân hàng trên Desk.")
		tien = sum(flt(r.allocated_amount) for r in dong)
		g.flags.ignore_permissions = True
		for r in dong:
			g.remove_payment_entry(r)
		g.save(ignore_permissions=True)
		d.add_comment("Comment", "Bỏ gắn sao kê %s: %s đ" % (g.name, _tien_vn(tien)))
	except Exception:
		frappe.db.rollback(save_point=sp)
		raise
	return {"ok": 1, "loi_nhan": "Đã bỏ gắn dòng sao kê %s đ khỏi bút toán %s. Dòng này trở lại danh sách chưa có chứng từ." % (
		_tien_vn(tien), ma)}
