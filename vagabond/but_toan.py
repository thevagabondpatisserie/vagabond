# -*- coding: utf-8 -*-
"""Hach toan tay va dinh khoan mau, lam tren app cho chi Dung.

Anh Viet 14/08/2026: "chi Dung ke toan cung mong muon co the thao tac hach
toan, dinh khoan... (anh khong ranh nghiep vu nay)".

Do that truoc khi lam: cong ty co 174 tai khoan tieng Viet theo Thong tu
200 va 2.888 but toan so cai, nhung chi co DUNG HAI Journal Entry go tay.
Nghia la moi but toan trong so deu do may sinh ra tu hoa don va phieu kho;
nhung viec ke toan phai tu go - trich luong, trich bao hiem, phan bo chi
phi tra truoc, ket chuyen thue - chua tung duoc ghi lan nao.

Vi sao khong bao chi Dung mo Journal Entry ben Desk: mot but toan ben do
la bang trong voi cot Account, Debit, Credit, Party Type, Cost Center. Go
dung thi phai nho so hieu tai khoan doi ung. Man nay lam nguoc lai: chon
DINH KHOAN MAU theo viec that ("trich luong thang", "phan bo chi phi tra
truoc"), may bay san cap tai khoan No va Co, chi Dung chi dien so tien.

Van giu duong tu do: ai muon go tay tung dong van chon duoc tai khoan bat
ky. Mau chi la loi tat, khong phai hang rao.
"""

import json

import frappe
from frappe.utils import cint, flt, getdate, nowdate, today

QUYEN_XEM = {
	"System Manager", "Accounts Manager", "Accounts User",
	"AP Kiểm soát (FIN)", "AP Giám đốc", "Vagabond Bao cao",
}
QUYEN_LAP = {"System Manager", "Accounts Manager", "Accounts User", "AP Kiểm soát (FIN)"}
QUYEN_GHI = {"System Manager", "Accounts Manager", "AP Kiểm soát (FIN)"}


# Dinh khoan mau. Moi dong: (so hieu tai khoan, "no" hoac "co", nhan hien
# tren man, co bat buoc dien khong).
#
# So hieu ghi bang DAU CHUOI ten tai khoan trong bang he thong tai khoan cua
# cong ty, vi ben do ten day du la "3341 - Phai tra cong nhan vien".
MAU = [
	{
		"k": "luong",
		"ten": "Trích lương phải trả nhân viên",
		"icon": "💰",
		"mo_ta": "Ghi nhận lương tháng vào chi phí, chưa trả tiền.",
		"dong": [
			{"tk": "6271", "ben": "no", "nhan": "Lương bộ phận bếp và sản xuất"},
			{"tk": "6411", "ben": "no", "nhan": "Lương bộ phận bán hàng"},
			{"tk": "6421", "ben": "no", "nhan": "Lương bộ phận quản lý"},
			{"tk": "3341", "ben": "co", "nhan": "Phải trả công nhân viên", "tu_tinh": 1},
		],
	},
	{
		"k": "baohiem_dn",
		"ten": "Trích bảo hiểm phần công ty chịu",
		"icon": "🩺",
		"mo_ta": "Phần bảo hiểm doanh nghiệp đóng, tính vào chi phí.",
		"dong": [
			{"tk": "6421", "ben": "no", "nhan": "Chi phí bảo hiểm công ty chịu"},
			{"tk": "3383", "ben": "co", "nhan": "Bảo hiểm xã hội"},
			{"tk": "3384", "ben": "co", "nhan": "Bảo hiểm y tế"},
			{"tk": "3386", "ben": "co", "nhan": "Bảo hiểm thất nghiệp"},
		],
	},
	{
		"k": "baohiem_nld",
		"ten": "Khấu trừ bảo hiểm vào lương nhân viên",
		"icon": "✂️",
		"mo_ta": "Phần người lao động chịu, trừ thẳng vào lương phải trả.",
		"dong": [
			{"tk": "3341", "ben": "no", "nhan": "Trừ vào lương phải trả"},
			{"tk": "3383", "ben": "co", "nhan": "Bảo hiểm xã hội"},
			{"tk": "3384", "ben": "co", "nhan": "Bảo hiểm y tế"},
			{"tk": "3386", "ben": "co", "nhan": "Bảo hiểm thất nghiệp"},
		],
	},
	{
		"k": "tra_luong",
		"ten": "Chi trả lương",
		"icon": "🏦",
		"mo_ta": "Chuyển khoản hoặc chi tiền mặt trả lương đã trích.",
		"dong": [
			{"tk": "3341", "ben": "no", "nhan": "Trả lương công nhân viên"},
			{"tk": "1121", "ben": "co", "nhan": "Chuyển khoản ngân hàng"},
			{"tk": "1111", "ben": "co", "nhan": "Chi tiền mặt"},
		],
	},
	{
		"k": "tra_truoc_ghi",
		"ten": "Ghi nhận chi phí trả trước",
		"icon": "📅",
		"mo_ta": "Tiền thuê mặt bằng, bảo hiểm, phí trả một lần cho nhiều tháng.",
		"dong": [
			{"tk": "242", "ben": "no", "nhan": "Chi phí trả trước"},
			{"tk": "1121", "ben": "co", "nhan": "Chuyển khoản ngân hàng"},
			{"tk": "1111", "ben": "co", "nhan": "Chi tiền mặt"},
			{"tk": "331", "ben": "co", "nhan": "Còn nợ nhà cung cấp"},
		],
	},
	{
		"k": "tra_truoc_pb",
		"ten": "Phân bổ chi phí trả trước hàng tháng",
		"icon": "🧮",
		"mo_ta": "Mỗi tháng đưa một phần từ 242 vào chi phí.",
		"dong": [
			{"tk": "6271", "ben": "no", "nhan": "Phân bổ cho bếp và sản xuất"},
			{"tk": "6417", "ben": "no", "nhan": "Phân bổ cho bán hàng"},
			{"tk": "6427", "ben": "no", "nhan": "Phân bổ cho quản lý"},
			{"tk": "242", "ben": "co", "nhan": "Chi phí trả trước", "tu_tinh": 1},
		],
	},
	{
		"k": "khau_tru_gtgt",
		"ten": "Khấu trừ thuế GTGT cuối kỳ",
		"icon": "🏛️",
		"mo_ta": "Bù thuế đầu vào với thuế đầu ra trước khi nộp.",
		"dong": [
			{"tk": "33311", "ben": "no", "nhan": "Thuế GTGT đầu ra"},
			{"tk": "1331", "ben": "co", "nhan": "Thuế GTGT được khấu trừ"},
		],
	},
	{
		"k": "nop_thue",
		"ten": "Nộp thuế vào ngân sách",
		"icon": "🧾",
		"mo_ta": "Nộp GTGT, thuế thu nhập cá nhân, thuế môn bài.",
		"dong": [
			{"tk": "33311", "ben": "no", "nhan": "Thuế GTGT phải nộp"},
			{"tk": "3335", "ben": "no", "nhan": "Thuế thu nhập cá nhân"},
			{"tk": "3338", "ben": "no", "nhan": "Thuế môn bài và thuế khác"},
			{"tk": "1121", "ben": "co", "nhan": "Chuyển khoản ngân hàng", "tu_tinh": 1},
		],
	},
	{
		"k": "phi_ngan_hang",
		"ten": "Phí ngân hàng và phí dịch vụ nhỏ",
		"icon": "💳",
		"mo_ta": "Phí chuyển khoản, phí quản lý tài khoản, phí máy cà thẻ.",
		"dong": [
			{"tk": "6428", "ben": "no", "nhan": "Chi phí bằng tiền khác"},
			{"tk": "1121", "ben": "co", "nhan": "Trừ vào tài khoản ngân hàng"},
		],
	},
	{
		"k": "rut_tien",
		"ten": "Rút tiền gửi về quỹ tiền mặt",
		"icon": "🏧",
		"mo_ta": "Chuyển tiền từ ngân hàng về két.",
		"dong": [
			{"tk": "1111", "ben": "no", "nhan": "Nhập quỹ tiền mặt"},
			{"tk": "1121", "ben": "co", "nhan": "Rút từ ngân hàng"},
		],
	},
	{
		"k": "nop_tien",
		"ten": "Nộp tiền mặt vào ngân hàng",
		"icon": "🏦",
		"mo_ta": "Mang tiền quầy đi nộp vào tài khoản.",
		"dong": [
			{"tk": "1121", "ben": "no", "nhan": "Vào tài khoản ngân hàng"},
			{"tk": "1111", "ben": "co", "nhan": "Xuất quỹ tiền mặt"},
		],
	},
	{
		# v718: hai tai khoan do nguoi chon tu danh sach tai khoan ngan hang cong ty
		# (`chon_ngan_hang`), khong gan cung so hieu vi moi cong ty mot bo 112 khac nhau.
		"k": "chuyen_ngan_hang",
		"ten": "Chuyển tiền giữa hai tài khoản ngân hàng",
		"icon": "🔁",
		"mo_ta": "Chuyển từ tài khoản công ty này sang tài khoản công ty khác. Ghi sổ xong thì gắn sao kê.",
		"chon_ngan_hang": 1,
		"dong": [],
	},
	{
		"k": "ket_chuyen_gia_thanh",
		"ten": "Kết chuyển chi phí sản xuất vào giá thành",
		"icon": "🥐",
		"mo_ta": "Dồn nguyên liệu, nhân công, sản xuất chung vào 154 cuối kỳ.",
		"dong": [
			{"tk": "154", "ben": "no", "nhan": "Chi phí sản xuất dở dang", "tu_tinh": 1},
			{"tk": "621", "ben": "co", "nhan": "Chi phí nguyên vật liệu trực tiếp"},
			{"tk": "622", "ben": "co", "nhan": "Chi phí nhân công trực tiếp"},
			{"tk": "6271", "ben": "co", "nhan": "Chi phí sản xuất chung"},
		],
	},
]

MAU_THEO_KEY = {m["k"]: m for m in MAU}


def _cty():
	return frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
		"Global Defaults", "default_company"
	)


def _kiem(quyen, viec):
	if not quyen & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn không có quyền %s." % viec)


def loai_ben(kieu):
	"""THUAN: tai khoan cong no thi dong phai chon ai: phai thu (131) la khach hang, phai tra (331) la
	nha cung cap. Tai khoan khac khong chon. Mot nguon cho may chu ghi so va o chon tren man (v729)."""
	return {"Receivable": "Customer", "Payable": "Supplier"}.get(kieu or "", "")


def nhan_tk(so, ten):
	"""THUAN: nhan tai khoan kem so hieu, vi du "331 - Phai tra cho nguoi ban".

	v552 (chi Dung 02/10/2026): man But toan chi hien ten tai khoan, ke toan
	phai doan "Phai tra cho nguoi ban" la 331 hay 3388. So hieu nam o truong
	account_number, KHONG nam trong account_name, nen phai ghep."""
	so = (so or "").strip()
	ten = (ten or "").strip()
	if not so:
		return ten
	if not ten or ten == so or ten.startswith(so + " "):
		return ten or so
	return so + " - " + ten


def _tim_tk(so, cty=None):
	"""Tim Account theo so hieu. Tra ve None neu khong thay.

	v552: so hieu that nam o account_number (site 02/10/2026: "331", ten
	"Phai tra cho nguoi ban"); ban cu chi do account_name bat dau bang so hieu
	nen mau nao cung bao thieu tai khoan. Giu cach cu lam duong lui."""
	cty = cty or _cty()
	for dk in ({"account_number": so}, {"account_name": ["like", so + " %"]}):
		dk.update({"company": cty, "is_group": 0})
		ra = frappe.get_all(
			"Account", filters=dk,
			fields=["name", "account_name", "account_type", "account_number"],
			limit=1,
		)
		if ra:
			return ra[0]
	return None


@frappe.whitelist()
def danh_sach_mau():
	_kiem_cua_doc_chung()
	_kiem(QUYEN_XEM, "xem định khoản mẫu")
	return _doc_danh_sach_mau()


@frappe.whitelist()
def danh_sach_mau_bt():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BT", lambda: _kiem(QUYEN_XEM, "xem định khoản mẫu"))
	ct = _cong_ty_doc()
	return _doc_danh_sach_mau(cong_ty=ct, chi_doc=ct is not None)


def _doc_danh_sach_mau(cong_ty=None, chi_doc=False):
	cty = _cty() if cong_ty is None else cong_ty
	ra = []
	for m in MAU:
		dong = []
		thieu = []
		for d in m["dong"]:
			tk = _tim_tk(d["tk"], cty)
			if not tk:
				thieu.append(d["tk"])
			dong.append({
				"tk": d["tk"],
				"tk_day_du": tk["name"] if tk else None,
				"ten_tk": nhan_tk(tk.get("account_number"), tk["account_name"]) if tk else None,
				"ben": d["ben"],
				"nhan": d["nhan"],
				"tu_tinh": cint(d.get("tu_tinh")),
				"can_ben": 1 if tk and tk.get("account_type") in ("Receivable", "Payable") else 0,
				"loai_ben": loai_ben(tk.get("account_type") if tk else None),
			})
		ra.append({
			"k": m["k"], "ten": m["ten"], "icon": m["icon"], "mo_ta": m["mo_ta"],
			"dong": dong, "thieu_tk": thieu, "chon_ngan_hang": cint(m.get("chon_ngan_hang")),
		})
	return {"mau": ra, "lap_duoc": 1 if (QUYEN_LAP & set(frappe.get_roles())) else 0,
		"tk_ngan_hang": [] if chi_doc else _tk_ngan_hang_cty(cty)}


def _tk_ngan_hang_cty(cty):
	"""v718: tai khoan so cai cua cac tai khoan ngan hang CONG TY, cho mau "Chuyen tien giua
	hai tai khoan ngan hang". Bank Account chua ca tai khoan nha cung cap, khach: loc is_company_account."""
	from vagabond import sao_ke_cho

	ra, da = [], set()
	for r in sao_ke_cho.bank_account_cong_ty():
		tk = r.get("account")
		if r.get("disabled") or r.get("company") != cty or not tk or tk in da:
			continue
		a = frappe.db.get_value("Account", tk, ["account_number", "account_name", "is_group", "disabled"], as_dict=True)
		if not a or a.is_group or a.disabled:
			continue
		da.add(tk)
		ra.append({"tk": tk, "ten": nhan_tk(a.account_number, a.account_name),
			"mo_ta": "%s%s" % (r.get("bank") or "Ngân hàng", (" · " + str(r["bank_account_no"])[-4:]) if r.get("bank_account_no") else "")})
	return ra


@frappe.whitelist()
def tim_ncc(tu_khoa=""):
	"""v729: danh mục nhà cung cấp đang dùng cho ô chọn của dòng 331 trên màn Lập bút toán."""
	_kiem(QUYEN_LAP, "lập bút toán")
	from vagabond.gom_mua import loc_ncc

	ds = frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "supplier_name", "tax_id"],
		order_by="supplier_name asc", limit_page_length=0)
	return {"ds": loc_ncc(ds, tu_khoa)}


@frappe.whitelist()
def tim_tai_khoan(tu_khoa="", so_dong=40):
	"""Goi y tai khoan de go tay. Chi tra ve tai khoan chi tiet, khong nhom."""
	_kiem(QUYEN_XEM, "tra cứu tài khoản")
	cty = _cty()
	from vagabond import tim_kiem

	dk = {"company": cty, "is_group": 0, "disabled": 0}
	# v552: go "112" phai ra 1121, 11211 MB Bank: so hieu nam o
	# account_number chu khong nam trong ten. v583: tim theo tung tu, bo dau.
	ds = frappe.get_all(
		"Account",
		filters=tim_kiem.them_loc(dk, "Account", tu_khoa, ["name", "account_name", "account_number"]),
		fields=["name", "account_name", "account_type", "root_type", "account_number"],
		order_by="account_number asc, account_name asc", limit_page_length=cint(so_dong) or 40,
	)
	return {
		"rows": [
			{
				"ma": x["name"], "ten": nhan_tk(x.get("account_number"), x["account_name"]),
				"kieu": x["account_type"] or "", "loai": x["root_type"] or "",
				"can_ben": 1 if x["account_type"] in ("Receivable", "Payable") else 0,
				"loai_ben": loai_ben(x["account_type"]),
			}
			for x in ds
		]
	}


SO_NGAY = (30, 60, 90, 180)


def so_ngay_hop_le(v):
	"""THUAN: khoang ngay cua man danh sach, chi nhan cac moc co chip; la thi ve 60."""
	try:
		n = int(v)
	except (TypeError, ValueError):
		return 60
	return n if n in SO_NGAY else 60


@frappe.whitelist()
def danh_sach(so_ngay=60, chip=None, tu_khoa=None, sao_ke=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BT", lambda: _kiem(QUYEN_XEM, "xem bút toán"))
	ct = _cong_ty_doc()
	return _doc_danh_sach(so_ngay=so_ngay, chip=chip, tu_khoa=tu_khoa, sao_ke=sao_ke, cong_ty=ct, chi_doc=ct is not None)


def _doc_danh_sach(so_ngay=60, chip=None, tu_khoa=None, sao_ke=None, cong_ty=None, chi_doc=False):
	"""Cac but toan go tay. Khong lay but toan may sinh tu hoa don.

	v718: `sao_ke` loc theo viec gan sao ke ngan hang ("chua", "du"); moi dong
	mang them o `sao_ke`. So dem cua ca hai hang chip tinh tren CUNG khoang ngay,
	truoc khi loc, de chip khong nhay so khi bam."""
	from frappe.utils import add_days

	so_ngay = so_ngay_hop_le(so_ngay)
	cty = _cty() if cong_ty is None else cong_ty
	rows = frappe.get_all(
		"Journal Entry",
		filters={
			"company": cty,
			"posting_date": [">=", add_days(nowdate(), -so_ngay)],
		},
		fields=["name", "posting_date", "voucher_type", "total_debit", "user_remark",
		        "docstatus", "title", "owner", "cheque_no"],
		order_by="posting_date desc, creation desc",
		limit_page_length=0,
	)
	dem = {
		"nhap": len([r for r in rows if r["docstatus"] == 0]),
		"da_ghi": len([r for r in rows if r["docstatus"] == 1]),
		"da_huy": len([r for r in rows if r["docstatus"] == 2]),
	}
	tat_ca = len(rows)
	# v718: bút toán đã ghi sổ có dòng tài khoản ngân hàng thì cho biết đã gắn sao kê chưa.
	# Hỏng phép đọc này không được làm mất cả danh sách: ghi lỗi, bỏ chip.
	try:
		from vagabond import but_toan_sao_ke as bsk

		tt_sk = bsk.tom_tat_ds(rows, cong_ty=cong_ty, chi_doc=True) if chi_doc else bsk.tom_tat_ds(rows)
		dem.update(chua_gan=bsk.dem_tom_tat(tt_sk)[bsk.CHUA], da_gan=bsk.dem_tom_tat(tt_sk)[bsk.DU])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "but_toan: doc trang thai gan sao ke")
		tt_sk = {}
		dem.update(chua_gan=0, da_gan=0, loi_sao_ke=1)
	for r in rows:
		r["sao_ke"] = tt_sk.get(r["name"]) or ""
		if chi_doc:
			r.update(user_remark="", cheque_no="", title="Bút toán")
	if chip == "nhap":
		rows = [r for r in rows if r["docstatus"] == 0]
	elif chip == "da_ghi":
		rows = [r for r in rows if r["docstatus"] == 1]
	elif chip == "da_huy":
		rows = [r for r in rows if r["docstatus"] == 2]
	if sao_ke in ("chua", "du"):
		rows = [r for r in rows if r["sao_ke"] == sao_ke]
	if tu_khoa:
		from vagabond import tim_kiem

		rows = [
			r for r in rows
			if tim_kiem.khop([r["user_remark"], r["name"], r["title"], r.get("cheque_no")], tu_khoa)
		]
	return {
		"rows": rows[:200],
		"dem": dem,
		"tat_ca": tat_ca,
		"so_ngay": so_ngay,
		"so_dong": len(rows),
		"con_nua": max(0, len(rows) - 200),
		"tong": sum(flt(r["total_debit"]) for r in rows if r["docstatus"] == 1),
		"lap_duoc": 1 if (QUYEN_LAP & set(frappe.get_roles())) else 0,
		"ghi_duoc": 1 if (QUYEN_GHI & set(frappe.get_roles())) else 0,
	}


@frappe.whitelist()
def xem(ma):
	_kiem_cua_doc_chung()
	_kiem(QUYEN_XEM, "xem bút toán")
	return _doc_xem(ma=ma)


@frappe.whitelist()
def xem_bt(ma):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BT", lambda: _kiem(QUYEN_XEM, "xem bút toán"))
	ct = _cong_ty_doc()
	return _doc_xem(ma=ma, cong_ty=ct, chi_doc=ct is not None)


def _doc_xem(ma, cong_ty=None, chi_doc=False):
	if chi_doc and frappe.db.get_value("Journal Entry", ma, "company") != cong_ty:
		frappe.throw("Bút toán không thuộc công ty đang xem.", frappe.PermissionError)
	d = frappe.get_doc("Journal Entry", ma)
	ghi = 1 if (QUYEN_GHI & set(frappe.get_roles())) else 0
	# v552 (anh Viet 02/10/2026, "nhieu nut qua"): khoan tra truoc khi len ERP
	# chi duyet o MOT cho la the cho duyet ben Cong no phai tra; man nay chi
	# hien de tra cuu, khong ghi so, khong doi tai khoan.
	o_cong_no = 1 if _la_truoc_erp(d) else 0
	sua = 1 if (ghi and d.docstatus == 0 and not o_cong_no) else 0

	def _nhan(tk):
		r = frappe.db.get_value("Account", tk, ["account_number", "account_name"], as_dict=True) or {}
		return nhan_tk(r.get("account_number"), r.get("account_name") or tk)

	return {
		"ma": d.name,
		"ngay": d.posting_date,
		"dien_giai": "Bút toán" if chi_doc else (d.user_remark or d.title or ""),
		"trang_thai": {0: "Nháp", 1: "Đã ghi sổ", 2: "Đã huỷ"}.get(d.docstatus, ""),
		"nhap": 1 if d.docstatus == 0 else 0,
		"tong": flt(d.total_debit),
		"dong": [
			{
				"ma_dong": x.name,
				"tk": x.account,
				"ten_tk": _nhan(x.account),
				"no": flt(x.debit_in_account_currency),
				"co": flt(x.credit_in_account_currency),
				"ben": x.party or "",
				"dien_giai": "" if chi_doc else (x.user_remark or ""),
				"doi_duoc": 1 if (sua and dong_doi_duoc(x)) else 0,
			}
			for x in d.accounts
		],
		"ghi_duoc": 0 if o_cong_no else ghi,
		"sua_duoc": sua,
		"duyet_o_cong_no": o_cong_no,
		"sao_ke": _sao_ke(d, cong_ty=cong_ty, chi_doc=True) if chi_doc else _sao_ke(d),
	}


def _sao_ke(d, cong_ty=None, chi_doc=False):
	"""v718: khoi "Sao ke ngan hang" cua man mot but toan. Loi doc khong lam hong ca man."""
	try:
		from vagabond import but_toan_sao_ke as bsk

		return bsk.tinh(d, cong_ty=cong_ty, chi_doc=True) if chi_doc else bsk.tinh(d)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "but_toan: doc sao ke cua %s" % d.name)
		return {"loi": 1, "phia": []}


def _la_truoc_erp(d):
	from vagabond import cong_no_ncc
	return (d.user_remark or "").startswith(cong_no_ncc.DAU_TRUOC_ERP)


def dong_doi_duoc(x):
	"""THUAN: dong but toan nao doi tai khoan duoc ma khong pha lien ket.

	Dong gan doi tuong (NCC, khach) hoac gan chung tu (hoa don mua) la dong
	cong no: doi tai khoan la mat dau can tru hoa don. Chi doi dong thuan tai
	khoan, vi du ve Co tien gui ngan hang hay tai khoan tam."""
	g = (lambda k: x.get(k)) if isinstance(x, dict) else (lambda k: getattr(x, k, None))
	return not (g("party") or g("party_type") or g("reference_type") or g("reference_name"))


def kiem_tk_moi(tk, cty, tien_te_dong=None):
	"""THUAN: tk la dict Account (hoac None). Tra ve loi (chuoi) hoac None."""
	if not tk:
		return "Không thấy tài khoản này. Tìm lại theo số hiệu."
	if tk.get("company") != cty:
		return "Tài khoản %s không thuộc công ty của bút toán." % tk.get("name")
	if cint(tk.get("is_group")):
		return "Tài khoản %s là tài khoản nhóm, không hạch toán thẳng vào được." % tk.get("name")
	if cint(tk.get("disabled")):
		return "Tài khoản %s đã ngừng dùng." % tk.get("name")
	if tk.get("account_type") in ("Receivable", "Payable"):
		return "Tài khoản %s là tài khoản công nợ, phải gắn khách hoặc NCC; lập bút toán mới thay vì đổi." % tk.get("name")
	if tien_te_dong and tk.get("account_currency") and tk.get("account_currency") != tien_te_dong:
		return "Tài khoản %s dùng tiền %s, dòng này đang là %s." % (tk.get("name"), tk.get("account_currency"), tien_te_dong)
	return None


@frappe.whitelist(methods=["POST"])
def doi_tai_khoan(ma, ma_dong, tk):
	"""v552: ke toan doi tai khoan mot dong cua but toan tay NHAP tren app.

	Chi Dung 02/10/2026 xin sua duoc tai khoan tren app. Rieng khoan tra
	truoc khi len ERP thi chon ve Co o hop Duyet ben Cong no phai tra.
	Chi doi dong khong gan doi tuong, khong gan chung tu (xem dong_doi_duoc);
	so tien, ben No/Co giu nguyen nen but toan van can."""
	_kiem(QUYEN_GHI, "sửa bút toán")
	d = frappe.get_doc("Journal Entry", ma)
	if _la_truoc_erp(d):
		frappe.throw("Khoản trả trước khi lên ERP: chọn tài khoản Có khi bấm Duyệt ghi sổ ở Công nợ phải trả.")
	if d.docstatus != 0:
		frappe.throw("Chỉ sửa được bút toán còn nháp. Bút toán đã ghi sổ thì huỷ rồi lập lại.")
	dong = next((x for x in d.accounts if x.name == ma_dong), None)
	if not dong:
		frappe.throw("Không thấy dòng này trong bút toán %s. Tải lại rồi thử." % ma)
	if not dong_doi_duoc(dong):
		frappe.throw("Dòng công nợ gắn nhà cung cấp, khách hoặc hoá đơn thì không đổi tài khoản được.")
	moi = frappe.db.get_value("Account", tk,
		["name", "company", "is_group", "disabled", "account_type", "account_currency"], as_dict=True)
	loi = kiem_tk_moi(moi, d.company, dong.account_currency)
	if loi:
		frappe.throw(loi)
	cu = dong.account
	if cu == moi.name:
		return {"ok": 1, "loi_nhan": "Dòng này đã là %s." % cu}
	dong.account = moi.name
	d.flags.ignore_permissions = True
	d.save(ignore_permissions=True)
	d.add_comment("Comment", "Đổi tài khoản dòng %s: %s thành %s (trên app, %s)." % (
		dong.idx, cu, moi.name, frappe.session.user))
	return {"ok": 1, "loi_nhan": "Đã đổi %s thành %s. Soát lại rồi bấm Ghi sổ." % (cu, moi.name)}


@frappe.whitelist()
def tao(dong, ngay=None, dien_giai=None, mau=None, ghi_so=0):
	"""Tao mot but toan tay.

	dong: [{tk, no, co, ben_loai, ben, dien_giai}]. Chi nhan dong co so tien.
	"""
	_kiem(QUYEN_LAP, "lập bút toán")
	if isinstance(dong, str):
		dong = json.loads(dong)
	dong = [d for d in (dong or []) if flt(d.get("no")) or flt(d.get("co"))]
	if len(dong) < 2:
		frappe.throw("Bút toán phải có ít nhất hai dòng có số tiền.")

	tong_no = sum(flt(d.get("no")) for d in dong)
	tong_co = sum(flt(d.get("co")) for d in dong)
	if abs(tong_no - tong_co) > 1:
		frappe.throw(
			"Bút toán chưa cân: bên Nợ %s đ, bên Có %s đ, lệch %s đ."
			% ("{:,.0f}".format(tong_no), "{:,.0f}".format(tong_co),
			   "{:,.0f}".format(abs(tong_no - tong_co)))
		)

	cty = _cty()
	d = frappe.get_doc({
		"doctype": "Journal Entry",
		"voucher_type": "Journal Entry",
		"company": cty,
		"posting_date": getdate(ngay or today()),
		"user_remark": (dien_giai or "").strip()
		or (MAU_THEO_KEY.get(mau or "", {}).get("ten") or "Bút toán tay"),
		"accounts": [],
	})
	for x in dong:
		tk = x.get("tk")
		if not tk or not frappe.db.exists("Account", tk):
			frappe.throw("Không thấy tài khoản %s." % tk)
		if frappe.db.get_value("Account", tk, "is_group"):
			frappe.throw("Tài khoản %s là tài khoản nhóm, không hạch toán thẳng vào được." % tk)
		hang = {
			"account": tk,
			"debit_in_account_currency": flt(x.get("no")),
			"credit_in_account_currency": flt(x.get("co")),
			"user_remark": (x.get("dien_giai") or "").strip() or None,
		}
		kieu = frappe.db.get_value("Account", tk, "account_type")
		if kieu in ("Receivable", "Payable"):
			bl = x.get("ben_loai") or loai_ben(kieu)
			ai = "khách hàng" if bl == "Customer" else "nhà cung cấp"
			if not x.get("ben"):
				frappe.throw("Tài khoản %s là tài khoản công nợ, phải chọn %s." % (tk, ai))
			# v729: mã chọn từ ô tìm vẫn kiểm lại ở máy chủ (luật mã danh mục, loại 12).
			if bl not in ("Customer", "Supplier", "Employee", "Shareholder") or not frappe.db.exists(bl, x.get("ben")):
				frappe.throw("Không thấy %s %s. Bấm ô chọn %s của dòng %s để chọn lại." % (ai, x.get("ben"), ai, tk))
			hang["party_type"] = bl
			hang["party"] = x.get("ben")
		d.append("accounts", hang)

	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	if cint(ghi_so):
		_kiem(QUYEN_GHI, "ghi sổ bút toán")
		d.submit()
	return {
		"ok": 1,
		"ma": d.name,
		"loi_nhan": "Đã lập bút toán %s, tổng %s đ.%s"
		% (d.name, "{:,.0f}".format(tong_no),
		   " Đã ghi sổ." if cint(ghi_so) else " Còn ở dạng nháp, bấm Ghi sổ khi soát xong."),
	}


@frappe.whitelist()
def ghi_so(ma):
	_kiem(QUYEN_GHI, "ghi sổ bút toán")
	d = frappe.get_doc("Journal Entry", ma)
	if d.docstatus != 0:
		frappe.throw("Bút toán này không còn ở dạng nháp.")
	# v552: bút toán "trả trước khi lên ERP" phải đi qua đường duyệt riêng
	# (khóa hóa đơn, kiểm lại dư sống, Codex #403). Ghi thẳng ở đây là bỏ
	# qua bước đó, có thể cấn quá dư nếu phiếu chi khác đã giảm dư.
	# Nút Ghi sổ đã ẩn cho loại này (duyệt ở Công nợ phải trả); vẫn giữ đường
	# vòng này phòng ai gọi thẳng API.
	from vagabond import cong_no_ncc
	if _la_truoc_erp(d):
		cong_no_ncc.duyet_truoc_erp(d.name)
		return {"ok": 1, "loi_nhan": "Đã ghi sổ bút toán %s. Dư hóa đơn đã giảm." % ma}
	d.submit()
	return {"ok": 1, "loi_nhan": "Đã ghi sổ bút toán %s." % ma}


@frappe.whitelist()
def huy(ma, ly_do=None):
	"""Huy but toan da ghi so. KHONG xoa - de nguyen dau vet trong so."""
	_kiem(QUYEN_GHI, "huỷ bút toán")
	d = frappe.get_doc("Journal Entry", ma)
	if d.docstatus != 1:
		frappe.throw("Chỉ huỷ được bút toán đã ghi sổ.")
	d.cancel()
	if (ly_do or "").strip():
		try:
			d.add_comment("Comment", "Huỷ: %s" % ly_do.strip())
		except Exception:
			pass
	return {"ok": 1, "loi_nhan": "Đã huỷ bút toán %s. Tờ vẫn nằm trong sổ ở trạng thái đã huỷ." % ma}


def _cong_ty_doc():
	if set(frappe.get_roles()) & QUYEN_XEM:
		return None
	from vagabond.ncc import _cong_ty_doc as cong_ty
	return cong_ty()


def _kiem_cua_doc_chung():
	from vagabond.quyen_vao import duoc_vao
	if all(duoc_vao(o) is False for o in ("BT", "SKCHO")):
		frappe.throw("Bạn chưa được vào mục này.", frappe.PermissionError)
