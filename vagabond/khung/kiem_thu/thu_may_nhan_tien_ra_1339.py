"""Ca kiểm v1339: máy tự nhận thêm khoản tiền ra và soạn sẵn bút toán Meta tháng đã hết (anh Việt 01/01/2027:
"rà kỹ xem có tự làm được hay không vậy. Xử lý hết đi").

Chốt phép thuần; ghi sổ thật kiểm ở tầng bench (kiem_that/thu_may_nhan_tien_ra_1339). Dữ liệu là dữ liệu giả."""

import sys
import types
import unittest.mock as um

from vagabond import but_toan_nhap as BN
from vagabond import chi_phi_meta as M
from vagabond import may_soan_sao_ke as S
from vagabond import tien_chua_chung_tu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _nap_danh_muc():
	"""Cùng cách thu_diem_ban_631: Frappe giả không có frappe.model.naming."""
	if "vagabond.danh_muc" not in sys.modules and "frappe.model.naming" not in sys.modules:
		sys.modules["frappe.model.naming"] = types.SimpleNamespace(getseries=lambda *a: "00001")


@ca("v1339: phí MB nhận theo số tham chiếu CHG; chữ BankAPINotify hay mã FT không đủ để coi là phí")
def _ref():
	la("nhận", [S.la_phi_ngan_hang(x) for x in ("CHG26001ABC2D", " chg26001abc2d ", "FT26001000000001", "1000000000001-20260101", "CHG", "", None)],
		[True, True, False, False, False, False, False])


@ca("v1339: gắn vào bút toán ghi tay chỉ khi đúng MỘT chứng từ đúng số tiền, đã ghi sổ, cách tối đa 10 ngày")
def _gan():
	d = lambda **k: dict({"ma": "JE-1", "ngay": "2026-12-20", "con": 1000000, "gan_duoc": 1}, **k)
	f = lambda *ds: S.but_toan_gan_duoc(list(ds), 1000000, "2026-12-22")
	la("đúng", f(d(), d(ma="JE-2", con=999000)), "JE-1")
	la("hai chứng từ cùng số, kể cả phiếu chi", [f(d(), d(ma="JE-2")), f(d(), {"ma": "PE-1", "ngay": "2026-12-01", "con": 1000000})], ["", ""])
	la("bản nháp, phiếu chi", [f(d(gan_duoc=0)), f({"ma": "PE-1", "ngay": "2026-12-20", "con": 1000000})], ["", ""])
	la("quá 10 ngày", [f(d(ngay="2026-12-12")), f(d(ngay="2026-12-11"))], ["JE-1", ""])


@ca("v1339: phí cấn vào hoá đơn ngân hàng xuất cùng ngày, không có thì trong 3 ngày sau; hai tờ thì để chờ, không đoán")
def _hd_phi():
	h = lambda n, ngay, con: {"name": n, "ngay": ngay, "con_no": con}
	f = lambda *ds: S.hoa_don_phi(list(ds), "2026-12-05", 60000)
	la("cùng ngày trước, gộp nhiều khoản phí", f(h("A", "2026-12-05", 96962), h("B", "2026-12-07", 181500)), "A")
	la("vài ngày sau", [f(h("A", "2026-12-08", 60000)), f(h("A", "2026-12-09", 60000)), f(h("A", "2026-12-04", 60000))], ["A", "", ""])
	la("còn nợ ít hơn, hai tờ cùng ngày, chưa về", [f(h("A", "2026-12-05", 59000)), f(h("A", "2026-12-05", 60000), h("B", "2026-12-05", 70000)), f()], ["", "", ""])


@ca("v1339: trả hoá đơn mua: duy nhất một tờ đúng số còn nợ; chắc khi gần ngày hay nội dung nói đúng hoá đơn, nhà cung cấp; không chắc thì chỉ nhắc")
def _hd_mua():
	_nap_danh_muc()
	h = lambda n="A", ngay="2026-12-20", con=2626000, so="00105868", ten="Công ty Cổ phần Sao Mai Giả": {"name": n, "ngay": ngay, "con_no": con, "so": so, "ten_ncc": ten}
	f = lambda ds, mo="S0000001 - Trace 1", tien=2626000, ngay="2026-12-22": (lambda x: (x[0] and x[0]["name"], x[1]))(S.hoa_don_mua_khop(ds, mo, tien, ngay))
	la("gần ngày", f([h()]), ("A", True))
	la("hai tờ cùng số, tờ kia rất cũ", f([h(), h("B", "2026-02-01")]), (None, False))
	la("xa ngày, nội dung không nói gì: chỉ nhắc", f([h(ngay="2026-11-20")]), ("A", False))
	la("xa ngày mà ghi số hoá đơn, tên nhà cung cấp", [f([h(ngay="2026-11-20")], x) for x in ("TT HD 105868", "CK CTY SAO MAI GIA T11")], [("A", True)] * 2)
	la("số hoá đơn nằm trong số dài hơn không tính", f([h(ngay="2026-11-20")], "FT9910586877"), ("A", False))
	la("quá 90 ngày, hoá đơn sau khoản chi 4 ngày, khoản nhỏ", [f([h(ngay="2026-09-22")]), f([h(ngay="2026-12-26")]), f([h(con=90000)], tien=90000)], [(None, False)] * 3)


@ca("v1339: màn: phí ngân hàng ghi Nợ 331 ngân hàng; chưa từng ghi thì nói rõ việc; hoá đơn đang nằm trong hồ sơ thanh toán thì máy không đụng")
def _bo_sung():
	_nap_danh_muc()
	def chay(ref="", mo="BankAPINotify", ncc=None, hd=(), giu=False, nhom="khac", the=None, tien=2410000):
		r = {"name": "BT-1", "chieu": "ra", "nhom": nhom, "tk": "NH-GIA", "nhan_ngan_hang": "NH", "tien": tien, "ngay": "2026-12-22", "mo_ta": mo, "may_soan": 0, "viec": ""}
		with um.patch.object(S, "_chua_gan", lambda tk, chieu="ra": []), um.patch.object(S, "ncc_phi", lambda tk: ncc), \
				um.patch.object(S, "_hoa_don_ncc", lambda c, n: [{"name": "PI-NH", "ngay": "2026-12-22", "con_no": 2651000}]), \
				um.patch.object(S, "_hoa_don_mua", lambda c, t: list(hd)), um.patch.object(S, "_hd_dang_giu", lambda n: giu), \
				um.patch.object(S, "_so_the", lambda c: {"loai": the or {}, "lich": {("PHAN MEM", "phi"): {"6427"}}}), \
				um.patch.object(S, "_tk_chi_duoc", lambda c, t: True), um.patch.object(S.frappe.db, "get_value", lambda *a, **k: None):
			return S.bo_sung(r, "CTY-GIA", {}, ref)
	nh = {"tk": "331", "ncc": "NGAN HANG GIA"}
	r = chay("CHG26001ABC2D", ncc=nh)
	la("phí", (r["cach"], r["may_soan"], [(x["tk"], x["no"], x["co"], x.get("ncc"), x.get("hoa_don")) for x in r["soan"]]),
		("phi_nh", 1, [("331", 2410000, 0, "NGAN HANG GIA", "PI-NH"), ("NH-GIA", 0, 2410000, None, None)]))
	r = chay("CHG26001ABC2D")
	dung("chưa từng ghi: %s" % r["viec"], not r["may_soan"] and "Nợ 331" in r["viec"])
	the = {"BT-1": ("PHAN MEM", "phi")}
	la("phí thẻ: theo ngân hàng dù lần trước ghi 6427", chay(nhom="the", the=the, ncc=nh, tien=11000)["soan"][0]["tk"], "331")
	la("phí thẻ khi chưa biết ngân hàng: như cũ", chay(nhom="the", the=the, tien=11000)["soan"][0]["tk"], "6427")
	hd = [{"name": "PI-1", "ngay": "2026-12-21", "con_no": 2410000, "so": "77", "ten_ncc": "NCC GIA", "ncc": "NCC-1", "tk": "3311"}]
	r = chay(hd=hd)
	la("hoá đơn mua", (r["cach"], r["soan"][0]["tk"], r["soan"][0]["ncc"], r["soan"][0]["hoa_don"]), ("hd_mua", "3311", "NCC-1", "PI-1"))
	dung("việc cần làm, ngày đọc được: %s %s" % (r["viec"], r["may_viec"]), "Duyệt và ghi sổ" in r["viec"] and "21/12/2026" in r["may_viec"])
	la("đang nằm trong hồ sơ", (chay(hd=hd, giu=True)["may_soan"], chay(hd=hd, giu=True)["viec"]), (0, ""))
	r = chay(hd=[dict(hd[0], ngay="2026-11-01")])
	dung("không chắc: chỉ nhắc: %s" % r["viec"], not r["may_soan"] and "PI-1" in r["viec"])


@ca("v1339: bút toán Meta: phí thẻ Visa vào 331 ngân hàng, không vào 6427 lần nữa; phí thẻ Shinhan giữ 6427; chưa biết ngân hàng thì như cũ; vẫn cân")
def _meta():
	mb = lambda pl, t: {"phan_loai": pl, "tien": t, "nguon": M.NGUON_MB, "tk_gl": "11211"}
	vao = [mb("meta", 6000000), mb("phi_meta", 66000), {"phan_loai": "meta", "tien": 1000000}, {"phan_loai": "phi_meta", "tien": 9000}]
	ban = lambda n: {(x["account"], x["debit"], x["credit"], x.get("party")) for x in M.dong_but_toan(vao, "6417", "6427", "3411", "MKT", "2026-12", n)[0]}
	d, qc, phi = M.dong_but_toan(vao, "6417", "6427", "3411", "MKT", "2026-12", {"11211": {"tk": "331", "ncc": "NGAN HANG GIA"}})
	la("dòng", ban({"11211": {"tk": "331", "ncc": "NGAN HANG GIA"}}), {("6417", 7000000, 0, None), ("6427", 9000, 0, None), ("331", 66000, 0, "NGAN HANG GIA"),
		("3411", 0, 1009000, None), ("11211", 0, 6066000, None)})
	la("tổng phí giữ nguyên, bút toán cân", (qc, phi, BN.kiem_can(d)), (7000000, 75000, ""))
	la("chưa biết ngân hàng", ban({"11211": None}), ban(None))
	la("dấu nháp cũ không đổi, đổi nhà cung cấp thì đổi dấu", (BN.dau_ban([{"account": "6417", "debit": 1}]) == BN.dau_ban([{"account": "6417", "debit": 1, "party": ""}]),
		BN.dau_ban([{"account": "331", "debit": 1, "party": "A"}]) == BN.dau_ban([{"account": "331", "debit": 1, "party": "B"}])), (True, False))


@ca("v1339: lịch soạn Meta chỉ xét hai tháng vừa hết từ 11/2026; nháp kế toán đã sửa hay đã bỏ thì để yên")
def _lich():
	la("kỳ", [M.ky_tu_lap(x) for x in ("2026-12-31", "2027-01-01", "2027-03-15")], [["2026-11"], ["2026-11", "2026-12"], ["2027-01", "2027-02"]])
	la("được lập", [M.may_lap_duoc(*x) for x in ((BN.TT_CHUA, ""), (BN.TT_GHI, ""), (BN.TT_NHAP, ""), (BN.TT_NHAP, "số tiền đổi"), (BN.TT_SUA_TAY, "số tiền đổi"), (BN.TT_BO, ""))],
		[True, True, False, True, False, False])


@ca("v1339: tin 08:00 tách khoản máy đã soạn thành một dòng bấm Duyệt, không liệt kê lại; Meta tháng đã hết chỉ đúng nút Ghi sổ bút toán")
def _tin():
	g = lambda t, mo, s=0: {"tien": t, "ngay": "2026-12-20", "mo_ta": mo, "may_soan": s}
	dong = T.soan_ra([g(2000000, "S0000001", 1), g(300000, "LA"), g(6000000, "RetailVISADN-800001-6000000-VND-600000000001-FACEBK KT-The 000000001")], hom_nay="2027-01-01")[1]
	dung("dòng đầu đếm đủ: %s" % dong[0], dong[0].startswith("3 khoản, tổng 8.300.000 đ"))
	la("dòng máy soạn", dong[1], "Máy đã soạn sẵn 1 khoản, 2.000.000 đ. Kế toán mở Sao kê chưa có chứng từ, bấm Duyệt 1 khoản máy soạn sẵn.")
	dung("không liệt kê lại", not any("S0000001" in x for x in dong) and any(x.startswith("Chưa rõ nội dung: 1 khoản") for x in dong))
	dung("Meta: %s" % dong[2], "Đối soát chi phí Meta" in dong[2] and "Ghi sổ bút toán" in dong[2])
