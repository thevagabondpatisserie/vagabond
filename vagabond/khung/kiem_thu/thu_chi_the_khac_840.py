# -*- coding: utf-8 -*-
"""v840 (anh Việt chọn "Máy soạn, kế toán duyệt", 16/12/2026): chứng từ chi cho
khoản thẻ tín dụng không thuộc Meta. Máy soạn ngày, số tiền, đơn vị, Có 3411 và
gợi ý tài khoản; kế toán chọn tài khoản rồi ghi sổ. Một giao dịch một chứng từ,
khoá theo khoá giao dịch của màn Chi phí Meta. Dữ liệu trong ca là dữ liệu giả.
"""
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import chi_the_khac as CK
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem


@ca("v840 chi thẻ khác: khoá chứng từ ổn định theo khoá giao dịch, đủ ngắn cho ô vgb_tu_lap")
def _():
	a = CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1")
	la("cùng khoá cùng mã", a, CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1"))
	dung("khác thứ tự giao dịch thì khác mã", a != CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:2"))
	dung("tiền tố THE: và ngắn", a.startswith("THE:") and len(a) == 24)


@ca("v840 chi thẻ khác: chỉ chi, phí, hoàn không thuộc Meta; bỏ Meta, trả nợ, lãi")
def _():
	la("các loại", [CK.la_chi_khac(l, dv) for l, dv in (("phat_sinh", "FRAPPE CLOUD"), ("phi", "Annual Fee"),
		("hoan", "GRAB*REFUND"), ("phat_sinh", "FACEBK *AAA"), ("phi", "FACEBK FEE"), ("thanh_toan", "THANH TOAN"),
		("lai", "INTEREST"))], [True, True, True, False, False, False, False])


@ca("v840 chi thẻ khác: định khoản chi Nợ tài khoản chọn / Có 3411, hoàn ghi ngược, làm tròn đồng, tiền 0 thì chặn")
def _():
	d = CK.dong_je(1343742.4, "phat_sinh", "6427 - CP", "3411 - THE", "CC")
	la("chi", [(x["account"], x["debit_in_account_currency"], x["credit_in_account_currency"]) for x in d],
		[("6427 - CP", 1343742, 0), ("3411 - THE", 0, 1343742)])
	la("bộ phận", {x["cost_center"] for x in d}, {"CC"})
	h = CK.dong_je(-50000, "hoan", "6427 - CP", "3411 - THE", "CC")
	la("hoàn: Nợ thẻ, Có tài khoản chọn, tiền dương", [(x["account"], x["debit_in_account_currency"]) for x in h],
		[("3411 - THE", 50000), ("6427 - CP", 0)])
	la("số âm ở dòng chi cũng là hoàn", CK.chieu("phat_sinh", -1), "hoan")
	nem("tiền 0", lambda: CK.dong_je(0, "phat_sinh", "a", "b", "c"), ValueError)


@ca("v840 chi thẻ khác: diễn giải chỉ bốn số cuối thẻ, ngày dd/mm/yyyy")
def _():
	la("chi", CK.dien_giai("4111222233332316", "2026-11-03", "FRAPPE CLOUD ", "phat_sinh", 100),
		"Chi bằng thẻ tín dụng ...2316 ngày 03/11/2026: FRAPPE CLOUD")
	dung("hoàn", CK.dien_giai("2316", "2026-11-03", "X", "hoan", 100).startswith("Hoàn tiền thẻ tín dụng"))


@ca("v840 chi thẻ khác: gợi ý tài khoản theo cùng đơn vị (mới nhất), rồi theo từ đầu đủ dài; không có thì rỗng")
def _():
	lich = [{"dv": "ZALO ZBS  HCM", "tk": "6418 - QC"}, {"dv": "GRAB*A-1", "tk": "6428 - DL"},
		{"dv": "zalo zbs hcm", "tk": "6427 - CU"}]
	la("khớp cả chữ, lấy mới nhất", CK.goi_y_tai_khoan("Zalo ZBS HCM", lich), "6418 - QC")
	la("khớp từ đầu (chi nhánh khác)", CK.goi_y_tai_khoan("GRAB*A-1 Q3", lich), "6428 - DL")
	la("từ đầu khớp", CK.goi_y_tai_khoan("ZALO OA", lich), "6418 - QC")
	la("không có", CK.goi_y_tai_khoan("SIEU THI", lich), "")
	la("từ đầu quá ngắn không đoán", CK.goi_y_tai_khoan("AB CD", [{"dv": "AB XY", "tk": "t"}]), "")


@ca("v840 chi thẻ khác: trạng thái đối soát theo chứng từ, và nối dòng thẻ dùng đúng chứng từ của dòng")
def _():
	from vagabond import doi_soat_vendor as V
	la("chưa có", CK.trang_thai_chung_tu(None)[0], "Chưa nối")
	la("nháp", CK.trang_thai_chung_tu({"name": "PKT-9", "docstatus": 0}),
		("Chưa nối", "Đã có nháp PKT-9: kế toán chọn tài khoản rồi ghi sổ."))
	la("ghi sổ", CK.trang_thai_chung_tu({"name": "PKT-9", "docstatus": 1}), ("Đã nối", "Chứng từ chi PKT-9."))
	dong = [dict(name="F1", loai="phat_sinh", ma_su_kien="2316:2026-11-03:2026-11-05:FRAPPE CLOUD:100:1", mo_ta="FRAPPE CLOUD",
		trang_thai_khop="Chưa nối", ghi_chu_khop=""),
		dict(name="F2", loai="phat_sinh", ma_su_kien="2316:2026-11-04:2026-11-05:SIEU THI:50:1", mo_ta="SIEU THI",
		trang_thai_khop="Đã nối", ghi_chu_khop="Chứng từ chi PKT-1.")]
	kq = V.ket_qua_noi_the(dong, {}, {"F1": {"name": "PKT-9", "docstatus": 1}, "F2": None})
	la("dòng có chứng từ ghi sổ", kq["F1"][0], "Đã nối")
	la("chứng từ bị huỷ thì quay về Chưa nối", kq["F2"][0], "Chưa nối")


@ca("v840 chi thẻ khác: nút Soạn chứng từ chi chỉ ở dòng chi khác chưa ghi sổ, nguồn thẻ, người có quyền")
def _():
	from vagabond import doi_soat_vendor as V
	mk = "2316:2026-11-03:2026-11-05:%s:100:1"
	la("các trường hợp", [V.soan_chi_duoc(*a) for a in (
		("Thẻ tín dụng", "phat_sinh", mk % "FRAPPE", "", "Chưa nối", True),
		("Thẻ tín dụng", "phat_sinh", mk % "FRAPPE", "", "Đã nối", True),
		("Thẻ tín dụng", "phat_sinh", mk % "FRAPPE", "", "Đã thay", True),
		("Thẻ tín dụng", "phat_sinh", mk % "FRAPPE", "", "Chưa nối", False),
		("Thẻ tín dụng", "phat_sinh", mk % "FACEBK *A", "", "Chưa nối", True),
		("Tiền bán", "phat_sinh", mk % "FRAPPE", "", "Chưa nối", True),
		("Thẻ tín dụng", "thanh_toan", mk % "TT", "", "Chưa nối", True))],
		[True, False, False, False, False, False, False])


def _lap(je_co=None, ghi=0, quyen=("Accounts User",), tk="6427 - CP"):
	"""Chạy lap_chi_the với phần chạm hệ giả; trả nhật ký các lời gọi."""
	nk = {"khoa": [], "quyen": [], "doc": None, "set": {}, "insert": 0, "save": 0, "submit": 0}
	r = NS(name="F1", loai="phat_sinh", company="CT")
	g = {"khoa": "2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1", "the4": "2316", "ngay_gd": "2026-11-03",
		"dv": "FRAPPE CLOUD", "tien": 1343742, "bang_chung": ["F1", "G1"]}

	class Doc(NS):
		def __init__(self, **k):
			super().__init__(accounts=[{"account": "cu"}], flags=NS(), **k)

		def set(self, k, v):
			setattr(self, k, v)

		def append(self, k, v):
			getattr(self, k).append(v)

		def insert(self):
			nk["insert"] += 1
			self.name, self.docstatus = "PKT-MOI", 0

		def save(self):
			nk["save"] += 1

		def submit(self):
			nk["submit"] += 1
			self.docstatus = 1

	def kiem_quyen(q, viec):
		nk["quyen"].append(q)
		if not set(q) & set(quyen):
			raise PermissionError(viec)

	def sql(q, a=None, **k):
		if "for update" in q:
			nk["khoa"].append(a)
		return []

	def new_doc(dt):
		nk["doc"] = Doc(name=None, docstatus=0)
		return nk["doc"]

	def get_doc(dt, ten):
		nk["doc"] = Doc(name=ten, docstatus=0, vgb_tu_lap="cu")
		return nk["doc"]
	with patch.object(CK, "_dong", lambda ten: r), patch.object(CK, "_giao_dich", lambda r: g), \
			patch.object(CK, "_je_cua", lambda cty, ma: je_co), patch.object(CK, "_tk_the", lambda cty: "3411 - THE"), \
			patch.object(CK, "_kiem_tk", lambda cty, tk, the: None), patch.object(CK.BN, "chan_khoa_so", lambda n: None), \
			patch.object(CK.BN, "kiem_quyen", kiem_quyen), patch.object(CK.frappe.db, "sql", sql), \
			patch.object(CK.frappe.db, "get_value", lambda *a, **k: "CC - CT"), \
			patch.object(CK.frappe.db, "set_value", lambda dt, n, v, **k: nk["set"].__setitem__(n, v)), \
			patch.object(CK.frappe, "new_doc", new_doc, create=True), patch.object(CK.frappe, "get_doc", get_doc):
		nk["kq"] = CK.lap_chi_the("F1", tk, ghi)
	return nk


@ca("v840 chi thẻ khác: lập nháp đúng định khoản, ngày giao dịch, khoá giao dịch; khoá mọi dòng bằng chứng trước khi đọc chứng từ đã có")
def _():
	nk = _lap()
	d = nk["doc"]
	la("lập mới, chưa ghi sổ", (nk["insert"], nk["submit"], nk["kq"]["docstatus"]), (1, 0, 0))
	la("mã khoá", d.vgb_tu_lap, CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1"))
	la("ngày chứng từ là ngày giao dịch", str(d.posting_date), "2026-11-03")
	la("Nợ chi phí / Có thẻ đúng tiền", [(x.get("account"), x["debit_in_account_currency"], x["credit_in_account_currency"])
		for x in d.accounts if "debit_in_account_currency" in x], [("6427 - CP", 1343742, 0), ("3411 - THE", 0, 1343742)])
	la("không giữ dòng cũ", len(d.accounts), 2)
	dung("khoá cả hai dòng bằng chứng", ("F1", "G1") in [tuple(x[0]) for x in nk["khoa"] if x])
	la("quyền lập", nk["quyen"], [CK.BN.QUYEN_LAP])
	la("dòng đối soát thành Chưa nối, có nháp", sorted(nk["set"]), ["F1", "G1"])
	dung("ghi chú nháp", "Đã có nháp PKT-MOI" in nk["set"]["F1"]["ghi_chu_khop"])


@ca("v840 chi thẻ khác: ghi sổ ngay cần quyền ghi sổ; nháp cũ cập nhật tại chỗ; đã ghi sổ thì chặn; chưa chọn tài khoản thì chặn")
def _():
	nk = _lap(ghi=1, quyen=("Accounts Manager",))
	la("ghi sổ", (nk["submit"], nk["kq"]["docstatus"]), (1, 1))
	la("quyền ghi sổ", nk["quyen"], [CK.BN.QUYEN_GHI])
	la("dòng đối soát Đã nối", nk["set"]["G1"]["trang_thai_khop"], "Đã nối")
	nem("người chỉ có quyền lập không ghi sổ được", lambda: _lap(ghi=1, quyen=("Accounts User",)), PermissionError)
	nk = _lap(je_co=NS(name="PKT-CU", docstatus=0))
	la("nháp cũ: lưu lại, không lập mới", (nk["save"], nk["insert"], nk["doc"].name), (1, 0, "PKT-CU"))
	la("nháp cũ thay dòng", [x.get("account") for x in nk["doc"].accounts], ["6427 - CP", "3411 - THE"])
	nem("đã ghi sổ", lambda: _lap(je_co=NS(name="PKT-CU", docstatus=1)))
	nem("chưa chọn tài khoản", lambda: _lap(tk=" "))


@ca("v840 chi thẻ khác: tài khoản chi phải là tài khoản chi tiết của đúng công ty, không công nợ, tiền, không trùng tài khoản thẻ")
def _():
	def tk(**k):
		a = dict(company="CT", is_group=0, disabled=0, account_type="", freeze_account="No", account_currency="VND")
		a.update(k)
		return NS(**a)
	for nhan, a, ten in (("công ty khác", tk(company="CT2"), "x"), ("nhóm", tk(is_group=1), "x"), ("tắt", tk(disabled=1), "x"),
			("đóng băng", tk(freeze_account="Yes"), "x"), ("công nợ", tk(account_type="Payable"), "x"),
			("ngân hàng", tk(account_type="Bank"), "x"), ("ngoại tệ", tk(account_currency="USD"), "x"),
			("trùng thẻ", tk(), "3411 - THE"), ("không có", None, "x")):
		with patch.object(CK.frappe.db, "get_value", lambda *x, a=a, **k: a):
			nem(nhan, lambda ten=ten: CK._kiem_tk("CT", ten, "3411 - THE"))
	with patch.object(CK.frappe.db, "get_value", lambda *x, **k: tk(account_type="Expense Account")):
		CK._kiem_tk("CT", "6427 - CP", "3411 - THE")
