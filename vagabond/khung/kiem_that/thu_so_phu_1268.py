"""v1268 trên ERPNext thật: đối chiếu sổ phụ với sao kê và sổ cái (anh Việt 30/12/2026).

Đối chiếu số dư sổ cái đúng tài khoản, đúng kỳ, đúng chiều; bù đúng dòng thiếu; chốt số dư chỉ thêm một mốc,
KHÔNG sinh bút toán. Tài khoản, dòng sao kê, tệp đều là đồ GIẢ của riêng ca, không đọc bản ghi thật (#592)."""
import unittest.mock as um

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import nhap_sao_ke as N
from vagabond import so_phu as P
from vagabond import tai_chinh as TC
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _but_toan, _hai_tk, _nem


def _bt(ba, ngay, vao=0, ra=0, ref="", nd="KIEM THAT 1268"):
	g = frappe.get_doc({"doctype": "Bank Transaction", "date": ngay, "bank_account": ba.name, "deposit": vao, "withdrawal": ra,
		"currency": "VND", "description": nd, "reference_number": ref, "transaction_id": "KIEM-1268-" + frappe.generate_hash(length=12)})
	g.insert(ignore_permissions=True)
	_DA_TAO.append((g.doctype, g.name))
	g.submit()
	return g


def _tep(ba, dong, dau):
	so, ra = dau, []
	for ngay, ma, vao, tra, nd in dong:
		so += vao - tra
		ra.append([ngay, ma, tra or None, vao or None, so, nd])
	return [["Số tài khoản", ba.bank_account_no], ["Số dư đầu kỳ", dau],
		["Ngày giao dịch", "Số bút toán", "Phát sinh nợ", "Phát sinh có", "Số dư", "Nội dung"]] + ra


class _TepGia(object):
	"""Tệp giả thay _doc_tep; danh sách nguồn tiền chỉ còn tài khoản của ca, SePay không gọi ra ngoài."""

	def __init__(self, bang, cac_ba, bao=0):
		nguon = [{"nguon": "nh:" + b.bank_account_no, "loai": TC.LOAI_NH, "ten": "TK thử ···" + b.bank_account_no[-4:],
			"tam_ung": 0, "bank_account": b.name, "dong_bo": 1, "so_bao": bao} for b in cac_ba]
		cua = [n["nguon"] for n in nguon]
		self.va = [um.patch.object(N, "_doc_tep", lambda u: ([list(r) for r in bang], "")),
			um.patch.object(TC, "_cac_nguon", lambda *a: [dict(n) for n in nguon]),
			um.patch.object(TC, "_cac_moc", lambda: frappe.get_all(TC.DT_MOC, filters={"nguon": ["in", cua]},
				fields=["name", "nguon", "ten_nguon", "loai", "ngay_chot", "so_du", "ghi_chu", "nguoi", "luc"],
				order_by="ngay_chot desc, luc desc", limit_page_length=0)),
			um.patch.object(TC, "_sepay_so_bao", lambda: {}),
			um.patch("vagabond.de_nghi_chi.khi_co_giao_dich", lambda *a, **k: None)]

	def __enter__(self):
		for v in self.va:
			v.start()

	def __exit__(self, *a):
		for v in self.va:
			v.stop()


@ca("v1268 bench: sổ phụ chỉ đúng khoản SePay sót, bù một dòng, bấm lại không thêm; chênh sổ cái tách đúng; chốt số dư không sinh bút toán")
def _tron_luong():
	a, b = _hai_tk()
	a.reload()
	b.reload()
	h1, h2, h3 = add_days(nowdate(), -3), add_days(nowdate(), -2), add_days(nowdate(), -1)
	ma = "FT" + frappe.generate_hash(length=10).upper()
	bang = _tep(a, [(h1, ma + "1", 300000, 0, "KHACH A"), (h1, ma + "2", 300000, 0, "KHACH B"), (h3, ma + "3", 0, 100000, "TRA NCC")], 1000000)
	g1 = _bt(a, h1, vao=300000, ref=ma + "1", nd="KHACH A")
	_bt(a, h3, ra=100000, ref=ma + "3")
	# Cùng mã FT ở tài khoản KIA (chuyển nội bộ một ngân hàng) không được coi là đã có ở tài khoản này.
	_bt(b, h1, ra=300000, ref=ma + "2")
	gl = frappe.db.count("GL Entry")
	with _TepGia(bang, [a, b]):
		r = N.xem_truoc("x", b.name)
		p = r["so_phu"]
		la("máy tự chọn đúng tài khoản ghi trên tệp", (r["tai_khoan"], r["doi_tai_khoan"]), (a.name, 1))
		la("số dư, tự cân", (p["dau"], p["cuoi"], p["can"]), (1000000, 1500000, 1))
		la("thiếu đúng khách B", ([d["noi_dung"] for d in r["mau_them"]], p["so_thua"], p["so_khop"]), (["KHACH B"], 0, 2))
		dung("dòng đã có trỏ đúng", any(g1.name in d["vi_sao"] for d in r["mau_bo"]))
		_nem("nạp vào tài khoản khác tệp", lambda: N.nap("x", b.name), "tài khoản khác")
		with um.patch.object(frappe.db, "commit", lambda *x, **k: None):
			kq = N.nap("x", a.name)
		moi = frappe.get_all("Bank Transaction", filters={"bank_account": a.name, "reference_number": ma + "2"},
			fields=["name", "deposit", "docstatus", "date"])
		_DA_TAO.extend(("Bank Transaction", m.name) for m in moi)
		la("bù một dòng", (kq["da_them"], kq["hong"], [(flt(m.deposit), m.docstatus, str(m.date)) for m in moi]), (1, [], [(300000.0, 1, h1)]))
		r = N.xem_truoc("x", a.name)
		la("bấm lại không còn gì thêm", (r["se_them"], r["so_phu"]["so_thieu"]), (0, 0))
		la("đọc tệp, bù sao kê không ghi sổ cái", frappe.db.count("GL Entry"), gl)

		_but_toan(a.account, b.account, 300000)
		sc = N.xem_truoc("x", a.name)["so_phu"]["so_cai"]
		la("bút toán hôm nay ngoài kỳ sổ phụ, không tính", (sc["dau"], sc["no"], sc["co"]), (0.0, 0.0, 0.0))
		la("ba phần chênh", sc["lech"], {"dau": 1000000, "vao": 600000, "ra": 100000, "cuoi": 1500000})
		la("chờ gắn chứng từ", (sc["chua_gan"]["vao"], sc["chua_gan"]["ra"], sc["chua_gan"]["so"]), (600000.0, 100000.0, 3))

		gl = frappe.db.count("GL Entry")
		la("chốt", {k: v for k, v in N.chot_so_du("x", a.name).items() if k != "ok"}, {"da_co": 0, "ngay": h3, "so_du": 1500000})
		la("chốt lần hai không thêm mốc", N.chot_so_du("x", a.name)["da_co"], 1)
		moc = [m for m in TC._cac_moc()]
		_DA_TAO.extend((TC.DT_MOC, m["name"]) for m in moc)
		la("một mốc đúng số", [(str(m["ngay_chot"]), flt(m["so_du"])) for m in moc], [(h3, 1500000.0)])
		la("chốt không sinh bút toán", frappe.db.count("GL Entry"), gl)
		la("sau chốt, app khớp sổ phụ", N.xem_truoc("x", a.name)["so_phu"]["app"]["lech"], 0)

		x = {d["ma"]: d for d in N.bang_so_du(nowdate())["ds"]}
		la("bảng hôm nay: ngân hàng, sổ cái, lệch", (x[a.name]["that"], x[a.name]["so_cai"], x[a.name]["lech"]), (1500000, 300000.0, 1200000))
		la("tài khoản chưa có số thật thì không kết luận", (x[b.name]["that"], x[b.name]["tt"], x[b.name]["so_cai"]), (None, "cho", -300000.0))
		x = {d["ma"]: d for d in N.bang_so_du(h2)["ds"]}
		la("lùi về trước ngày chốt: không bịa số", (x[a.name]["that"], x[a.name]["tt"]), (None, "cho"))


@ca("v1270 bench: hai khoản chung mã FT, kế toán huỷ khoản mang đuôi riêng rồi nhập lại cùng tệp: không sống lại (Codex #1324)")
def _huy_roi_nhap_lai():
	a, _b = _hai_tk()
	a.reload()
	h = add_days(nowdate(), -1)
	ma = "FT" + frappe.generate_hash(length=10).upper()
	bang = _tep(a, [(h, ma, 0, 100000, "TRA NCC"), (h, ma, 0, 2200, "PHI CHUYEN KHOAN")], 1000000)
	loc = {"bank_account": a.name, "reference_number": ma, "docstatus": ["<", 2]}
	with _TepGia(bang, [a]), um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		la("nhập đủ hai khoản", N.nap("x", a.name)["da_them"], 2)
		moi = frappe.get_all("Bank Transaction", filters=loc, fields=["name", "withdrawal", "transaction_id"])
		_DA_TAO.extend(("Bank Transaction", m.name) for m in moi)
		phi = [m for m in moi if flt(m.withdrawal) == 2200][0]
		dung("khoản phí mang đuôi riêng: %s" % phi.transaction_id, phi.transaction_id != N.TIEN_TO + ma)
		frappe.get_doc("Bank Transaction", phi.name).cancel()
		r = N.xem_truoc("x", a.name)
		la("xem trước không đưa vào rổ thêm", r["se_them"], 0)
		la("nói rõ khoản đã huỷ", (r["so_huy"], [phi.name in d["vi_sao"] and "đã huỷ" in d["vi_sao"] for d in r["mau_huy"]]), (1, [True]))
		la("nhập lại không thêm", N.nap("x", a.name)["da_them"], 0)
		la("trong sổ còn đúng một khoản", frappe.db.count("Bank Transaction", loc), 1)
	# Hai khoản cùng mã, cùng tiền, chỉ khác nội dung: huỷ PHI rồi thả tệp đảo thứ tự, chỉ được thêm CHUYEN.
	ma = "FT" + frappe.generate_hash(length=10).upper()
	loc["reference_number"] = ma
	phi, chuyen = (h, ma, 0, 3300, "PHI"), (h, ma, 0, 3300, "CHUYEN")
	with um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		with _TepGia(_tep(a, [phi], 500000), [a]):
			la("nhập riêng khoản phí", N.nap("x", a.name)["da_them"], 1)
		cu = frappe.get_all("Bank Transaction", filters=loc, pluck="name")
		_DA_TAO.extend(("Bank Transaction", x) for x in cu)
		frappe.get_doc("Bank Transaction", cu[0]).cancel()
		for dong in ([chuyen, phi], [phi, chuyen]):
			with _TepGia(_tep(a, dong, 500000), [a]):
				la("xem trước chỉ thêm CHUYEN", [d["noi_dung"] for d in N.xem_truoc("x", a.name)["mau_them"]], ["CHUYEN"])
		with _TepGia(_tep(a, [chuyen, phi], 500000), [a]):
			la("ghi một khoản", N.nap("x", a.name)["da_them"], 1)
		moi = frappe.get_all("Bank Transaction", filters=loc, fields=["name", "description"])
		_DA_TAO.extend(("Bank Transaction", m.name) for m in moi)
		la("đúng khoản CHUYEN", [m.description for m in moi], ["CHUYEN"])


@ca("v1270 bench: kỳ ghi trên đầu tệp rộng hơn ngày có giao dịch: Ghi thêm đúng những dòng Xem trước đã báo (Codex #1324)")
def _cung_ky():
	a, _b = _hai_tk()
	a.reload()
	h, xa = add_days(nowdate(), -20), add_days(nowdate(), -5)
	ma = "FT" + frappe.generate_hash(length=10).upper()
	tep = _tep(a, [(h, ma + "1", 0, 100000, "KHOAN A"), (h, ma + "2", 0, 100000, "KHOAN B")], 1000000)
	tep.insert(1, ["Từ ngày %s đến ngày %s" % tuple("/".join(reversed(str(x).split("-"))) for x in (add_days(nowdate(), -25), add_days(nowdate(), -1)))])
	# SePay báo muộn: ghi ngày khác hẳn, mã tham chiếu riêng, mã FT chỉ nằm trong nội dung.
	sp = _bt(a, xa, ra=100000, ref="KIEM-" + ma, nd="KHOAN A " + ma + "1")
	loc = {"bank_account": a.name, "docstatus": ["<", 2]}
	with _TepGia(tep, [a]), um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		r = N.xem_truoc("x", a.name)
		la("đọc đúng kỳ trên đầu tệp", r["so_phu"]["co_ky"], 1)
		la("Xem trước chỉ thêm B", [d["noi_dung"] for d in r["mau_them"]], ["KHOAN B"])
		la("Ghi đúng một dòng", N.nap("x", a.name)["da_them"], 1)
	moi = frappe.get_all("Bank Transaction", filters=loc, fields=["name", "description"])
	_DA_TAO.extend(("Bank Transaction", m.name) for m in moi)
	la("sổ có hai dòng, A không nhân đôi", sorted(m.description.split(" FT")[0] for m in moi), ["KHOAN A", "KHOAN B"])
	# Kế toán huỷ cả hai: A chỉ mang mã FT trong nội dung cũng phải nhận ra (QA #1327).
	for ten in (sp.name, [m.name for m in moi if m.name != sp.name][0]):
		frappe.get_doc("Bank Transaction", ten).cancel()
	with _TepGia(tep, [a]), um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		r = N.xem_truoc("x", a.name)
		la("huỷ rồi: không đề nghị thêm, nêu lý do cả hai", (r["se_them"], r["so_huy"], sp.name in str(r["mau_huy"])), (0, 2, True))
		la("nhập lại không thêm", N.nap("x", a.name)["da_them"], 0)
	b = _hai_tk()[0]
	b.reload()
	tep[0][1] = b.bank_account_no
	sp = _bt(b, xa, ra=100000, ref="KIEM2-" + ma, nd="KHOAN A " + ma + "1")
	frappe.get_doc("Bank Transaction", sp.name).cancel()
	with _TepGia(tep, [b]), um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		r = N.xem_truoc("x", b.name)
		la("huỷ A trước khi thả tệp: chỉ thêm B, nêu lý do bỏ A", ([d["noi_dung"] for d in r["mau_them"]], [d["noi_dung"] for d in r["mau_huy"]]), (["KHOAN B"], ["KHOAN A"]))
		la("chỉ ghi B", N.nap("x", b.name)["da_them"], 1)
		_DA_TAO.extend(("Bank Transaction", x) for x in frappe.get_all("Bank Transaction", filters=dict(loc, bank_account=b.name), pluck="name"))
		la("lần sau không thêm gì", N.nap("x", b.name)["da_them"], 0)
	# Codex #1327: A đã huỷ, B còn trong sổ với tham chiếu riêng của SePay, hai dòng cùng ngày, tiền, nội dung.
	c = _hai_tk()[0]
	c.reload()
	ma3 = "FT" + frappe.generate_hash(length=10).upper()
	bo = _bt(c, h, ra=100000, ref=ma3 + "1", nd="TRA NCC")
	frappe.get_doc("Bank Transaction", bo.name).cancel()
	con = _bt(c, h, ra=100000, ref="KIEM3-" + ma3, nd="TRA NCC")
	with _TepGia(_tep(c, [(h, ma3 + "1", 0, 100000, "TRA NCC"), (h, ma3 + "2", 0, 100000, "TRA NCC")], 1000000), [c]), \
			um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		r = N.xem_truoc("x", c.name)
		la("B là đã có, A là đã huỷ, không thêm gì", (r["se_them"], r["so_huy"], con.name in str(r["mau_bo"])), (0, 1, True))
		la("Ghi không nhân đôi B", N.nap("x", c.name)["da_them"], 0)


@ca("v1268 bench: tài khoản ngân hàng báo số dư (Shinhan): lùi đúng về ngày cần xem; lệch thì báo Kế toán một lần, khớp thì im")
def _bao_so_du():
	a, _b = _hai_tk()
	a.reload()
	h1, h3 = add_days(nowdate(), -3), add_days(nowdate(), -1)
	_bt(a, nowdate(), vao=200000)
	bang = _tep(a, [(h1, "", 500000, 0, "MID 1"), (h3, "", 0, 100000, "PHI")], 0)
	tin, may = [], [0]

	def gia(*x, **k):
		tin.append(x[1:3])
		return {"gui": may[0]}
	with _TepGia(bang, [a], bao=700000), um.patch("vagabond.thong_bao.bao_cho_vai", gia):
		x = N.bang_so_du(h3)["ds"][0]
		la("700.000 hôm nay trừ 200.000 vào sau ngày xem", x["that"], 500000)
		la("chưa chốt thì chưa báo", P.soat_hang_ngay(), 0)
		_bt(a, h1, vao=500000)
		_bt(a, h3, ra=100000)
		N.chot_so_du("x", a.name)
		_DA_TAO.extend((TC.DT_MOC, m["name"]) for m in TC._cac_moc())
		k = "vgb_sp_lech_%s" % a.name
		frappe.cache().delete_value(k)
		la("chưa máy nào nhận thì hôm sau thử lại, không coi là đã báo", (P.soat_hang_ngay(), P.soat_hang_ngay(), len(tin)), (0, 0, 2))
		may[0] = 1
		del tin[:]
		la("app 600.000, ngân hàng 700.000", (P.soat_hang_ngay(), P.soat_hang_ngay()), (1, 0))
		dung("nói đúng chiều và số: %s" % (tin,), len(tin) == 1 and "thấp hơn" in tin[0][1] and "100.000" in tin[0][1])
		la("bảng nêu số lệch với ngân hàng báo", N.bang_so_du(nowdate())["ds"][0].get("lech_bao"), 100000)
		frappe.cache().delete_value(k)


@ca("v1268 bench: người chỉ có quyền Thu mua nhập được tệp nhưng không thấy số dư sổ cái, không chốt được")
def _quyen():
	a, _b = _hai_tk()
	a.reload()
	bang = _tep(a, [(add_days(nowdate(), -1), "", 500000, 0, "MID 1")], 0)
	with _TepGia(bang, [a]), um.patch.object(frappe, "get_roles", lambda *x: ["AP Officer"]):
		p = N.xem_truoc("x", a.name)["so_phu"]
		la("không có số sổ cái, mốc", ("so_cai" in p, "app" in p), (False, False))
		_nem("chốt", lambda: N.chot_so_du("x", a.name), "Kế toán và Giám đốc")
		_nem("bảng số dư", lambda: N.bang_so_du(), "Kế toán và Giám đốc")


@ca("v1328 bench: sao kê chỉ vào tài khoản của tiệm, tài khoản nhà cung cấp không có trong danh sách và bị chặn ở mọi cửa ghi")
def _khong_vao_tk_ncc():
	a, b = _hai_tk()
	a.reload()
	b.reload()
	h = add_days(nowdate(), -1)
	bang = _tep(b, [(h, "FT" + frappe.generate_hash(length=10).upper(), 300000, 0, "KHACH A")], 0)
	loc = {"bank_account": ["in", [a.name, b.name]]}
	# b đóng vai tài khoản nhà cung cấp: có trên Bank Account nhưng không phải nguồn tiền của tiệm.
	with _TepGia(bang, [a]), um.patch.object(frappe.db, "commit", lambda *x, **k: None):
		la("danh sách chỉ có tài khoản của tiệm", [x["ma"] for x in N.danh_sach_tai_khoan()["ds"]], [a.name])
		for ten, f in (("xem", N.xem_truoc), ("nạp", N.nap)):
			_nem(ten + " vào tài khoản ngoài", lambda f=f: f("x", b.name), "không phải tài khoản ngân hàng của công ty")
		_nem("chốt tài khoản ngoài", lambda: N.chot_so_du("x", b.name), "tài khoản khác")
		_nem("chưa chọn, tệp ghi số ngoài: không tự nhận", lambda: N.xem_truoc("x", ""), "Vui lòng chọn tài khoản")
		_nem("nạp khi chưa chọn", lambda: N.nap("x", ""), "Vui lòng chọn tài khoản")
	la("không sinh dòng nào", frappe.db.count("Bank Transaction", loc), 0)
	with _TepGia(bang, [a, b]):
		r = N.xem_truoc("x", "")
		la("chưa chọn mà tệp ghi số của tiệm thì tự nhận", (r["tai_khoan"], r["doi_tai_khoan"]), (b.name, 0))
		la("giữ thứ tự của màn Tiền hiện có", [x["ma"] for x in N.danh_sach_tai_khoan()["ds"]], [a.name, b.name])
