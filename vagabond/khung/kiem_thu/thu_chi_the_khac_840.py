# -*- coding: utf-8 -*-
"""v866 (anh Việt chọn "Máy soạn, kế toán duyệt", 16/12/2026): chứng từ chi cho
khoản thẻ tín dụng không thuộc Meta. Máy soạn ngày, số tiền, đơn vị, Có 3411 và
gợi ý tài khoản; kế toán chọn tài khoản rồi ghi sổ. Một giao dịch một chứng từ,
khoá theo khoá giao dịch của màn Chi phí Meta. Dữ liệu trong ca là dữ liệu giả.
"""
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import chi_the_khac as CK
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem


@ca("v866 chi thẻ khác: khoá chứng từ ổn định theo khoá giao dịch, đủ ngắn cho ô vgb_tu_lap")
def _():
	a = CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1")
	la("cùng khoá cùng mã", a, CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1"))
	dung("khác thứ tự giao dịch thì khác mã", a != CK.ma_tu_lap("2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:2"))
	dung("tiền tố THE: và ngắn", a.startswith("THE:") and len(a) == 24)


@ca("v866 chi thẻ khác: chỉ chi, phí, hoàn không thuộc Meta; bỏ Meta, trả nợ, lãi")
def _():
	la("các loại", [CK.la_chi_khac(l, dv) for l, dv in (("phat_sinh", "FRAPPE CLOUD"), ("phi", "Annual Fee"),
		("hoan", "GRAB*REFUND"), ("phat_sinh", "FACEBK *AAA"), ("phi", "FACEBK FEE"), ("thanh_toan", "THANH TOAN"),
		("lai", "INTEREST"))], [True, True, True, False, False, False, False])


@ca("v866 chi thẻ khác: định khoản chi Nợ tài khoản chọn / Có 3411, hoàn ghi ngược, làm tròn đồng, tiền 0 thì chặn")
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


@ca("v866 chi thẻ khác: diễn giải chỉ bốn số cuối thẻ, ngày dd/mm/yyyy")
def _():
	la("chi", CK.dien_giai("4111222233332316", "2026-11-03", "FRAPPE CLOUD ", "phat_sinh", 100),
		"Chi bằng thẻ tín dụng ...2316 ngày 03/11/2026: FRAPPE CLOUD")
	dung("hoàn", CK.dien_giai("2316", "2026-11-03", "X", "hoan", 100).startswith("Hoàn tiền thẻ tín dụng"))


@ca("v866 chi thẻ khác: gợi ý tài khoản theo cùng đơn vị (mới nhất), rồi theo từ đầu đủ dài; không có thì rỗng")
def _():
	lich = [{"dv": "ZALO ZBS  HCM", "tk": "6418 - QC"}, {"dv": "GRAB*A-1", "tk": "6428 - DL"},
		{"dv": "zalo zbs hcm", "tk": "6427 - CU"}]
	la("khớp cả chữ, lấy mới nhất", CK.goi_y_tai_khoan("Zalo ZBS HCM", lich), "6418 - QC")
	la("khớp từ đầu (chi nhánh khác)", CK.goi_y_tai_khoan("GRAB*A-1 Q3", lich), "6428 - DL")
	la("từ đầu khớp", CK.goi_y_tai_khoan("ZALO OA", lich), "6418 - QC")
	la("không có", CK.goi_y_tai_khoan("SIEU THI", lich), "")
	la("từ đầu quá ngắn không đoán", CK.goi_y_tai_khoan("AB CD", [{"dv": "AB XY", "tk": "t"}]), "")


@ca("v866 chi thẻ khác: trạng thái đối soát theo chứng từ, và nối dòng thẻ dùng đúng chứng từ của dòng")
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


@ca("v866 chi thẻ khác: nút Soạn chứng từ chi chỉ ở dòng chi khác chưa ghi sổ, nguồn thẻ, người có quyền")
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


def _lap(je_co=None, ghi=0, quyen=("Accounts User",), tk="6427 - CP", g=None, je_cua=None):
	"""Chạy lap_chi_the với phần chạm hệ giả; trả nhật ký các lời gọi."""
	nk = {"khoa": [], "quyen": [], "doc": None, "set": {}, "insert": 0, "save": 0, "submit": 0}
	r = NS(name="F1", loai="phat_sinh", company="CT")
	g = g or {"khoa": "2316:2026-11-03:2026-11-05:FRAPPE CLOUD:1343742:1", "the4": "2316", "ngay_gd": "2026-11-03",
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
			patch.object(CK, "_je_cua", je_cua or (lambda cty, ma: je_co)), patch.object(CK, "_tk_the", lambda cty: "3411 - THE"), \
			patch.object(CK, "_kiem_tk", lambda cty, tk, the: None), patch.object(CK.BN, "chan_khoa_so", lambda n: None), \
			patch.object(CK.BN, "kiem_quyen", kiem_quyen), patch.object(CK.frappe.db, "sql", sql), \
			patch.object(CK.frappe.db, "get_value", lambda *a, **k: "CC - CT"), \
			patch.object(CK.frappe.db, "set_value", lambda dt, n, v, **k: nk["set"].__setitem__(n, v)), \
			patch.object(CK.frappe, "new_doc", new_doc, create=True), patch.object(CK.frappe, "get_doc", get_doc):
		nk["kq"] = CK.lap_chi_the("F1", tk, ghi)
	return nk


@ca("v866 chi thẻ khác: lập nháp đúng định khoản, ngày giao dịch, khoá giao dịch; khoá mọi dòng bằng chứng trước khi đọc chứng từ đã có")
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


@ca("v866 chi thẻ khác: ghi sổ ngay cần quyền ghi sổ; nháp cũ cập nhật tại chỗ; đã ghi sổ thì chặn; chưa chọn tài khoản thì chặn")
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


@ca("v866 chi thẻ khác: tài khoản chi phải là tài khoản chi tiết của đúng công ty, không công nợ, tiền, không trùng tài khoản thẻ")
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


@ca("v866 Codex #811: cả bốn API chi thẻ chặn dòng của pháp nhân người dùng không được xem, trước khi trả hay ghi gì")
def _():
	from vagabond import doi_soat_vendor as V
	hang = [NS(name="F1", nguon="N1", loai="phat_sinh", ma_su_kien="0000:2026-11-03:2026-11-05:FRAPPE:100:1", mo_ta="FRAPPE",
		thuc_nhan=100, thay_bang="", company="CT2", nhom="Thẻ tín dụng", trang_thai="Đã nhận", duong_vao="Từ thư")]
	ghi = []

	def khong_duoc(*a, **k):
		ghi.append(a)
		raise AssertionError("không được tới bước này")
	with patch.object(CK.frappe.db, "sql", lambda q, a=None, **k: hang if "tabVagabond Doi Soat Dong` d join" in q else []), \
			patch.object(V, "_cong_ty_xem", lambda: ["CT"]), patch.object(CK.BN, "kiem_quyen", lambda q, v: None), \
			patch.object(CK.frappe, "PermissionError", PermissionError, create=True), \
			patch.object(CK, "_giao_dich", khong_duoc), patch.object(CK.BN, "khoa_ban_ghi", khong_duoc):
		for ten, ham in (("soạn", lambda: CK.soan_chi_the("F1")), ("lập", lambda: CK.lap_chi_the("F1", "6427", 1)),
				("ghi sổ", lambda: CK.ghi_so_chi_the("F1")), ("trả lời nghi trùng", lambda: CK.quyet_trung_the("F1", "trung:x", "mot", "lý do"))):
			try:
				ham()
				dung("%s phải bị chặn" % ten, False)
			except AssertionError:
				dung("%s chặn trước khi đọc giao dịch" % ten, False)
			except Exception as e:
				dung("%s: chặn vì pháp nhân" % ten, "pháp nhân" in str(e))
	la("không bước nào chạy sau chặn", ghi, [])


def _hai_ban(dv2="FRAPPE CLOUD SG"):
	from vagabond.khung.kiem_thu.thu_doi_soat_giao_dien_836 import _dong_the
	return [_dong_the("A1", "TAY", "FRAPPE CLOUD", 1343742), _dong_the("B1", "THU", dv2, 1343742)]


@ca("v866 Codex #811: giao dịch nghi trùng (khác chữ giữa hai bản) bị chặn lập, soạn thì hỏi; trả lời Một giao dịch thì hai dòng ra MỘT khoá chứng từ")
def _():
	from vagabond import chi_phi_meta as M
	from vagabond.khung.kiem_thu.thu_doi_soat_giao_dien_836 import _gd_meta
	dong = _hai_ban()
	gd = _gd_meta(dong)
	la("chưa quyết: hai giao dịch, cả hai còn câu hỏi", [bool(g.get("can_quyet")) for g in gd], [True, True])
	r = NS(name="A1", loai="phat_sinh", ma_su_kien=dong[0]["ma_su_kien"], company="CT")
	with patch.object(CK, "giao_dich_the", lambda cty, ky: gd):
		nem("lập bị chặn khi còn nghi trùng", lambda: CK._giao_dich(r))
		la("soạn trả giao dịch kèm câu hỏi", bool(CK._giao_dich(r, cho_quyet=True).get("can_quyet")), True)
	kq = gd[0]["can_quyet"]["khoa_quyet"]
	sk = {"name": None}
	ra = []
	for d in dong:
		sk = M.tach_su_kien(d["ma_su_kien"])
		ra.append({"name": d["name"], "nguon": d["nguon"], "the4": sk["the4"], "ngay_gd": sk["ngay_gd"], "ngay_bt": sk["ngay_bt"],
			"dv": sk["dv"], "tien": sk["tien"], "n": sk["n"], "phan_loai": M.phan_loai(d["loai"], sk["dv"]), "purchase_invoice": ""})
	mot = M.gop_giao_dich(ra, {kq: {"gia_tri": "mot"}})
	la("Một giao dịch: một khoá, hai dòng bằng chứng", [(len(mot), sorted(mot[0]["bang_chung"]))], [(1, ["A1", "B1"])])
	la("hai dòng tìm ra cùng giao dịch", CK.tim_giao_dich(mot, "A1")["khoa"], CK.tim_giao_dich(mot, "B1")["khoa"])
	hai = M.gop_giao_dich(ra, {kq: {"gia_tri": "hai"}})
	la("Hai giao dịch: hết câu hỏi, hai khoá", ([bool(g.get("can_quyet")) for g in hai], len({g["khoa"] for g in hai})), ([False, False], 2))


@ca("v866 Codex #811: trả lời nghi trùng chỉ nhận đúng câu đang hỏi và giá trị hợp lệ; đếm lệch trong khoảng ít..nhiều")
def _():
	t = {"loai": "trung", "khoa_quyet": "trung:k"}
	d = {"loai": "dem", "khoa_quyet": "dem:k", "it": 1, "nhieu": 2}
	la("các trường hợp", [CK.kiem_quyet(*a) == "" for a in ((t, "trung:k", "mot"), (t, "trung:k", "hai"), (t, "trung:k", "ba"),
		(t, "trung:khac", "mot"), (None, "trung:k", "mot"), (d, "dem:k", "2"), (d, "dem:k", "3"), (d, "dem:k", "0"), (d, "dem:k", "x"))],
		[True, True, False, False, False, True, False, False, False])


@ca("v866 Codex #811: soạn chứng từ cho giao dịch còn nghi trùng trả câu hỏi, không đọc chứng từ hay gợi ý tài khoản")
def _():
	r = NS(name="A1", loai="phat_sinh", company="CT")
	g = {"khoa": "k", "ngay_gd": "2026-11-03", "dv": "FRAPPE", "tien": 100, "the4": "0000", "bang_chung": ["A1"],
		"can_quyet": {"loai": "dem", "khoa_quyet": "dem:k", "mo": "Bản này có 2 dòng", "it": 1, "nhieu": 2}}

	def khong(*a, **k):
		raise AssertionError("không được đọc")
	with patch.object(CK, "_dong", lambda ten: r), patch.object(CK, "_giao_dich", lambda r, cho_quyet=False: g), \
			patch.object(CK.BN, "kiem_quyen", lambda q, v: None), patch.object(CK, "_je_cua", khong), patch.object(CK, "_lich_tk", khong):
		s = CK.soan_chi_the("A1")
	la("câu hỏi", (s["can_quyet"]["khoa_quyet"], s["can_quyet"]["it"], s["can_quyet"]["nhieu"]), ("dem:k", 1, 2))
	dung("không có nút ghi", "ghi_duoc" not in s)


@ca("v866 Codex #811: đối chiếu mỗi giờ bỏ qua giao dịch còn nghi trùng (không gán chứng từ theo khoá chưa chốt) và đọc quyết định đúng tháng")
def _():
	from vagabond import doi_soat_vendor as V
	dong = [NS(**d) for d in _hai_ban()]
	bat = {}

	def gd(cty, ky):
		bat["ky"] = (cty, sorted(ky))
		return [{"khoa": "k1", "bang_chung": ["A1"], "can_quyet": {"loai": "trung"}}, {"khoa": "k2", "bang_chung": ["B1"]}]

	def je(cty, cac_gd):
		bat["khoa"] = sorted(g["khoa"] for g in cac_gd)
		return {"k2": {"name": "PKT-2", "docstatus": 1}}
	with patch.object(CK, "giao_dich_the", gd), patch.object(CK, "je_theo_gd", je):
		kq = V._chung_tu_chi_the("CT", dong)
	la("tháng giao dịch", bat["ky"], ("CT", ["2026-11"]))
	la("chỉ khoá đã chốt", bat["khoa"], ["k2"])
	la("dòng nghi trùng chưa có chứng từ", (kq["A1"], kq["B1"]["name"]), (None, "PKT-2"))


def _ra_gop(dong):
	from vagabond import chi_phi_meta as M
	ra = []
	for d in dong:
		sk = M.tach_su_kien(d["ma_su_kien"])
		ra.append({"name": d["name"], "nguon": d["nguon"], "the4": sk["the4"], "ngay_gd": sk["ngay_gd"], "ngay_bt": sk["ngay_bt"],
			"dv": sk["dv"], "tien": sk["tien"], "n": sk["n"], "phan_loai": M.phan_loai(d["loai"], sk["dv"]), "purchase_invoice": ""})
	return ra


def _get_all_je(da_lap):
	"""frappe.get_all giả cho Journal Entry: da_lap {mã vgb_tu_lap: (tên, docstatus)}."""
	def get_all(dt, filters=None, **k):
		ma = (filters or {}).get("vgb_tu_lap")
		ds = ma[1] if isinstance(ma, list) else [ma]
		return [NS(name=da_lap[m][0], docstatus=da_lap[m][1], vgb_tu_lap=m, posting_date="2026-11-03")
			for m in ds if m in da_lap]
	return get_all


@ca("v866 Codex #811 vòng 2: ghi sổ khi mới có một bản, bản thứ hai về khác chữ, chọn Một giao dịch: vẫn thấy chứng từ cũ, không ghi lần hai, dòng Đã nối")
def _():
	from vagabond import chi_phi_meta as M
	from vagabond import doi_soat_vendor as V
	dong = _hai_ban()
	# Lúc đầu chỉ có bản THU (chữ dài hơn): kế toán ghi sổ theo khoá giao dịch đó.
	mot_ban = M.gop_giao_dich(_ra_gop(dong[1:]), {})
	khoa_cu = mot_ban[0]["khoa"]
	da_lap = {CK.ma_tu_lap(khoa_cu): ("PKT-CU", 1)}
	# Bản gõ tay về sau, chữ ngắn hơn đứng trước theo thứ tự: giao dịch giữ lại mang khoá khác.
	ra = _ra_gop(dong)
	kq = M.gop_giao_dich(ra, {})[0]["can_quyet"]["khoa_quyet"]
	gop = M.gop_giao_dich(ra, {kq: {"gia_tri": "mot"}})
	g = gop[0]
	dung("khoá giữ lại khác khoá đã ghi sổ", g["khoa"] != khoa_cu)
	la("giữ khoá giao dịch bị gộp", g.get("khoa_gop"), [khoa_cu])
	la("mọi mã của giao dịch", CK.cac_ma(g), [CK.ma_tu_lap(g["khoa"]), CK.ma_tu_lap(khoa_cu)])
	with patch.object(CK.frappe, "get_all", _get_all_je(da_lap)):
		la("tìm ra chứng từ đã ghi sổ", (CK._je_cua("CT", g).name, CK._je_cua("CT", g).docstatus), ("PKT-CU", 1))
		la("đối chiếu nối theo khoá giữ lại", CK.je_theo_gd("CT", gop), {g["khoa"]: {"name": "PKT-CU", "docstatus": 1}})
		gg = dict(g, bang_chung=["F1", "G1"])
		nem("lập lần hai bị chặn", lambda: _lap(g=gg, je_cua=CK._je_cua))
		with patch.object(CK, "giao_dich_the", lambda cty, ky: gop):
			ct = V._chung_tu_chi_the("CT", [NS(**d) for d in dong])
	la("hai dòng nối cùng chứng từ", (ct["A1"]["name"], ct["B1"]["name"]), ("PKT-CU", "PKT-CU"))
	la("trạng thái Đã nối", CK.trang_thai_chung_tu(ct["A1"])[0], "Đã nối")


@ca("v866 Codex #811 vòng 2: tìm tài khoản chi theo pháp nhân của dòng, bỏ công nợ, tiền, tài khoản thẻ, ngoại tệ")
def _():
	from vagabond import but_toan as BT
	from vagabond import tim_kiem
	bat = {}
	r = NS(name="F1", company="CT-B")

	def get_all(dt, filters=None, **k):
		bat["loc"] = filters
		return [NS(name=n, account_name=n, account_number="", account_type=t, root_type="Expense", account_currency=c)
			for n, t, c in (("6427 - B", "", "VND"), ("131 - B", "Receivable", "VND"), ("1121 - B", "Bank", "VND"),
				("3411 - B", "", "VND"), ("6428 - B", "", "USD"))]
	with patch.object(CK, "_dong", lambda ten: r), patch.object(CK.BN, "kiem_quyen", lambda q, v: bat.setdefault("quyen", q)), \
			patch.object(CK, "_tk_the", lambda cty: "3411 - B"), patch.object(CK.frappe, "get_all", get_all), \
			patch.object(tim_kiem, "them_loc", lambda dk, *a: dk), patch.object(BT, "nhan_tk", lambda so, ten: ten):
		kq = CK.tim_tk_chi("F1", "64")
	la("lọc theo công ty của dòng", bat["loc"]["company"], "CT-B")
	la("chỉ tài khoản dùng được", [x["ma"] for x in kq["rows"]], ["6427 - B"])
	la("quyền lập", bat["quyen"], CK.BN.QUYEN_LAP)

	def chan(ten):
		raise PermissionError("pháp nhân")
	with patch.object(CK, "_dong", chan), patch.object(CK.BN, "kiem_quyen", lambda q, v: None), \
			patch.object(CK.frappe, "get_all", lambda *a, **k: (_ for _ in ()).throw(AssertionError("không được tìm"))):
		nem("dòng ngoài pháp nhân thì chặn trước khi tìm", lambda: CK.tim_tk_chi("F1", "64"), PermissionError)


@ca("v866 Codex #811 vòng 2 (cùng loại, màn Chi phí Meta): bút toán Meta đã ghi theo khoá cũ, chọn Một giao dịch thì vẫn Đã ghi sổ, không vào bút toán lần hai")
def _():
	from vagabond import chi_phi_meta as M
	g = {"khoa": "moi", "khoa_gop": ["cu"], "phan_loai": "quang_cao", "bang_chung": ["A1", "B1"]}
	vao = M.chon_giao_dich([g], {}, {"cu"})
	la("không vào bút toán", (vao, g["trang_thai"]), ([], M.GD_DA_GHI))
	kq = M.ket_qua_dong_the([g], [{"je": "PKT-META", "khoa": ["cu"]}], {}, "2026-11")
	dung("nối đúng bút toán đã ghi", "PKT-META" in kq["A1"][1] and kq["B1"][0] == "Đã nối")
	g2 = {"khoa": "moi", "phan_loai": "quang_cao", "bang_chung": ["A1"]}
	la("không có khoá gộp thì vẫn vào bút toán", len(M.chon_giao_dich([g2], {}, {"cu"})), 1)
