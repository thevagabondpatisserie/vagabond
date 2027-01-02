# -*- coding: utf-8 -*-
"""v1401: KHÔNG phép kiểm nào được giữ hoá đơn lại (anh Việt 23/12/2026, nhắc lại 02/01/2027).

Lời chê lặp lần hai nên thành phép kiểm máy. Ca chạy hàm thật của ban_hang, chỉ giả cửa ngoài. Ghi sổ thật:
kiem_that/thu_xuat_khong_chan_1391.py.

Bẫy: thêm một phép kiểm mới vào _chuan_bi_ghi_so mà quên bọc thì đơn lại nằm nháp; nuốt cả lỗi máy; đơn tặng chưa
duyệt lọt theo; trong ngày nhân viên không còn được nhắc điền cho đủ."""
import ast
from datetime import datetime
from types import SimpleNamespace as NS
from unittest.mock import patch

import frappe
from vagabond import chiem_sao_ke, hach_toan_ban, hddt_bu, minvoice_an_toan, thanh_toan_nhieu, xuat_khong_chan as xkc
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_luu_duyet_296 import don, nem, nen
from vagabond.khung.kiem_thu.thu_su_co_290 import D, GOC_BAN_HANG, nap as _nap


def nap(ten, g):
	return _nap("ban_hang.py", ten, g)


def _may():
	"""Cửa Frappe giả cho xuat_khong_chan.qua: đếm số lần lùi điểm lưu."""
	vet = []
	return vet, patch.multiple(frappe, create=True, ValidationError=ValueError, local=NS(message_log=[]),
		db=NS(savepoint=lambda t: vet.append("luu"), rollback=lambda save_point=None: vet.append("lui:%s" % save_point)))


def _ghi(si, gia, khong_chan=True):
	"""Chạy thật _chuan_bi_ghi_so. gia: thay hàm biên. Trả (mã thiếu, câu lỗi nếu bị chặn)."""
	g = nen(si, [])
	g.update({"_bo_khoan_gan_noi_khac": lambda s, x: (x, ""), "_kiem_tk_ck": lambda *a: None, "_chiem_gd_bill": lambda *a: None,
		"_sepay_cho_bill": lambda s: {"nhan": 0, "gd": []}, "chiem_sao_ke": chiem_sao_ke})
	g["frappe"].get_all = lambda *a, **k: []
	g.update(gia)
	nap("_soat_ck_quay", g)
	f = nap("_chuan_bi_ghi_so", g)
	if khong_chan:
		si.flags.vgb_thieu = []
	vet, may = _may()
	with may:
		try:
			f(si)
		except ValueError as e:
			return None, str(e)
	return list(si.flags.vgb_thieu or []), ""


def _nem(cau):
	return lambda *a, **k: nem(cau)


THIEU = (
	("chưa chọn phương thức", dict(vgb_pt_thanh_toan=""), {}, ["chua_pt"]),
	("phương thức không thuộc nguồn", {}, {"_nan_pt_theo_nguon": _nem("sai nguồn")}, ["pt_sai_nguon"]),
	("quầy chuyển khoản chưa thấy tiền", dict(vgb_pt_thanh_toan="Chuyển khoản"), {}, ["chua_ve_tien"]),
	("quầy chuyển khoản về sai ngân hàng", dict(vgb_pt_thanh_toan="Chuyển khoản"),
		{"_sepay_cho_bill": lambda s: {"nhan": 100000, "gd": ["G"]}, "_kiem_tk_ck": _nem("sai ngân hàng")}, ["chua_ve_tien"]),
	("khoản tiền đã của bill khác", dict(vgb_pt_thanh_toan="Chuyển khoản"),
		{"_sepay_cho_bill": lambda s: {"nhan": 100000, "gd": ["G"]}, "_chiem_gd_bill": _nem("đã có chủ")}, ["chua_ve_tien"]),
	("đơn Sales chưa thấy tiền", dict(vgb_quay="", vgb_pt_thanh_toan="Chuyển khoản"), {"_soat_sepay": _nem("chưa thấy tiền")}, ["chua_ve_tien"]),
	("thẻ thiếu mã", dict(vgb_pt_thanh_toan="Thẻ"), {"_chuan_ma_tham_chieu": _nem("thiếu mã")}, ["thieu_ma"]),
	("công nợ khách lẻ", dict(vgb_pt_thanh_toan="Công nợ", customer="LE"), {}, ["thieu_khach_no"]),
	("mã số thuế gõ sai", dict(vgb_xhd_ten="Công ty Giả Lập", vgb_xhd_mst="12345"), {}, ["nguoi_mua"]),
	("mã số thuế sai số kiểm tra", dict(vgb_xhd_ten="Công ty TNHH Giả Lập Xanh", vgb_xhd_mst="0100000004"), {}, ["nguoi_mua"]),
	("thiếu nhiều thứ cùng lúc", dict(vgb_pt_thanh_toan="", vgb_xhd_email="khong-phai-email", vgb_xhd_ten="Khách Giả"),
		{"_soat_sepay": _nem("x"), "_chuan_ma_tham_chieu": _nem("y")}, ["chua_pt", "chua_ve_tien", "thieu_ma", "nguoi_mua"]),
)


@ca("v1401 LUẬT: hết ngày thì thiếu gì cũng ghi sổ được, chỉ để lại điều còn thiếu; trong ngày lưu đơn vẫn nhắc như cũ")
def _khong_chan():
	for nhan, o, gia, mong in THIEU:
		si = don()
		si.update(o)
		la(nhan, _ghi(si, gia), (mong, ""))
		if mong != ["nguoi_mua"]:  # thông tin người mua sai trước nay chỉ bị chặn lúc gửi m-invoice
			si = don()
			si.update(o)
			ds, loi = _ghi(si, gia, khong_chan=False)
			dung(nhan + ": trong ngày vẫn nhắc", ds is None and bool(loi))
	la("đơn đủ thì không để lại gì", _ghi(don(), {}), ([], ""))


@ca("v1401 đơn huỷ, tạm tính, đơn 0 đồng chưa có cách trả, đơn tặng chưa khai vẫn đứng lại")
def _van_giu():
	for nhan, o in (("huỷ", dict(vgb_huy=1)), ("tạm tính", dict(vgb_tam_tinh=1)), ("0 đồng", dict(vgb_pt_thanh_toan="", grand_total=0))):
		si = don()
		si.update(o)
		dung(nhan, _ghi(si, {})[0] is None)
	import vagabond
	ht = NS(thieu_gi=lambda *a, **k: ["ly_do"], _anh_cua_to=lambda t: [], THIEU={"ly_do": "lý do tặng"}, cau_thieu=lambda *a: "thiếu", chuoi=str)
	with patch.dict("sys.modules", {"vagabond.hang_tang": ht}), patch.object(vagabond, "hang_tang", ht, create=True):
		si = don()
		si.vgb_pt_thanh_toan = "Hàng tặng"
		dung("đơn tặng chưa khai", _ghi(si, {})[0] is None)


@ca("v1401 máy không nhận khoản tiền ghi hai mã cho bill nào: hoá đơn vẫn xuất, khoản tiền để người đối chiếu")
def _hai_ma():
	chiem = []
	for nhan, may_ghi, mo_ta, mong in (("máy ghi, hai mã", 1, "QR TCVAAAAA TCVCCCCC", (["chua_ve_tien"], [])),
			("máy ghi, một mã", 1, "QR TCVAAAAA", ([], [["G"]])), ("kế toán chốt tay", 0, "QR TCVAAAAA TCVCCCCC", ([], [["G"]]))):
		chiem.clear()
		si = don()
		si.update(dict(vgb_pt_thanh_toan="Chuyển khoản", vgb_ma_tham_chieu="TCVAAAAA"))
		si.flags.vgb_may_ghi = may_ghi
		g = nen(si, [])
		g["frappe"].get_all = lambda *a, **k: [D(description=mo_ta, reference_number="FT0")]
		ds, loi = _ghi(si, {"frappe": g["frappe"], "_sepay_cho_bill": lambda s: {"nhan": 100000, "gd": ["G"]}, "_chiem_gd_bill": lambda s, gd: chiem.append(gd)})
		la(nhan, (ds, list(chiem)), mong)


@ca("v1401 lỗi máy (khoá dòng, mất kết nối) không bị coi là thiếu thông tin; phép kiểm hỏng thì lùi phần đã ghi dở")
def _loi_may():
	si = D(flags=D(vgb_thieu=[]))
	vet, may = _may()

	def khoa():
		raise RuntimeError("khoá dòng")
	with may:
		try:
			xkc.qua(si, "chua_pt", khoa)
			dung("lỗi máy phải ném", False)
		except RuntimeError:
			pass
		la("không ghi mã thiếu", si.flags.vgb_thieu, [])
		la("phép kiểm đạt trả đúng giá trị", xkc.qua(si, "chua_pt", lambda a, b=0: a + b, 1, b=2), 3)
		vet.clear()
		xkc.qua(si, "chua_pt", nem, "x")
		xkc.qua(si, "chua_pt", nem, "x")
		la("lùi đúng điểm, không ghi trùng mã", (vet, si.flags.vgb_thieu), (["luu", "lui:qua_phep_kiem"] * 2, ["chua_pt"]))


@ca("v1401 giờ phải đi: đơn ngày trước lúc nào cũng đi, đơn hôm nay từ giờ chuỗi; đặt đúng cờ trên tờ")
def _den_luc():
	for gio, chuoi, ngay, mong in (("08:00", "23:00", "2027-01-01", True), ("22:59", "23:00", "2027-01-02", False), ("23:00", "23:00", "2027-01-02", True),
			("23:30", "", "2027-01-02", True), ("22:00", "21:30", "2027-01-02", True), ("10:00", "23:00", "2027-01-03", False)):
		la("%s %s" % (gio, ngay), xkc.den_luc(gio, chuoi, ngay, "2027-01-02"), mong)
	for gio, ngay, mong in ((9, "2027-01-02", None), (23, "2027-01-02", []), (9, "2027-01-01", [])):
		si = D(posting_date=ngay, flags=D())
		g = dict(now_datetime=lambda: datetime(2027, 1, 2, gio, 5), nowdate=lambda: "2027-01-02", cfg=lambda: {"tu_ghi_so_gio": "23:00"}, _gio_hop_le=lambda x: x,
			_bo_chan_khi_het_ngay=None)
		nap("_bo_chan_khi_het_ngay", g)(si)
		la("cờ %s %s" % (gio, ngay), (si.flags.get("vgb_thieu"), si.flags.get("vgb_may_ghi")), (mong, 1 if mong is not None else None))


@ca("v1401 chọn đơn: trước giờ chuỗi bỏ đơn còn thiếu như cũ, từ giờ chuỗi chỉ chừa năm loại không được tự ghi")
def _chon():
	ma = ["", "chua_pt", "chua_ve_tien", "thieu_ma", "pt_sai_nguon", "thieu_khach_no", "chua_thay_tien", "tam_tinh", "tang_cho_duyet", "tang_tu_choi", "tang_chua_khai", "don_0_dong"]
	rows = [{"name": "D%d" % i, "m": m} for i, m in enumerate(ma)]
	la("hết ngày", [rows[int(t[1:])]["m"] for t in hddt_bu.chon_de_xep(rows, lambda r: r["m"], het_ngay=True)], ma[:7])
	dung("trong ngày không đổi", "D1" not in hddt_bu.chon_de_xep(rows, lambda r: r["m"]) or not hddt_bu.rai_bo_qua("chua_pt"))
	la("đúng năm loại", sorted(xkc.KHONG_GHI), ["don_0_dong", "tam_tinh", "tang_cho_duyet", "tang_chua_khai", "tang_tu_choi"])


@ca("v1401 dòng thanh toán lệch tổng: đường không chặn đi tiếp, không tự sinh phiếu thu; đường thường vẫn chặn")
def _lech():
	def to(co):
		d = D(name="S", grand_total=100000, flags=D(vgb_thieu=[]) if co else D(), vgb_thanh_toan_nhieu=[D(pt="Tiền mặt", so_tien=40000), D(pt="Thẻ", so_tien=50000)])
		return d
	with patch.object(thanh_toan_nhieu, "frappe", NS(throw=nem)):
		d = to(True)
		thanh_toan_nhieu.kiem_truoc_ghi_so(d)
		la("ghi lại", d.flags.vgb_thieu, ["lech_dong"])
		try:
			thanh_toan_nhieu.kiem_truoc_ghi_so(to(False))
			dung("phải chặn", False)
		except ValueError:
			pass
	with patch.object(thanh_toan_nhieu, "gom_dong", lambda *a: dung("không được đụng phiếu thu", False)):
		thanh_toan_nhieu.sau_khi_ghi_so(d)
	la("chỉ sai thông tin người mua thì phiếu thu vẫn sinh như thường", [xkc.tien_chua_chac(D(flags=D(vgb_thieu=t))) for t in (["nguoi_mua"], [], None, ["nguoi_mua", "chua_pt"])],
		[False, False, False, True])


@ca("v1401 chưa chắc ai giữ tiền thì hoá đơn để ở phải thu khách hàng, không ghi Nợ đối tác")
def _phai_thu():
	with patch.object(hach_toan_ban, "tk_kenh", lambda *a: dung("không được hỏi tài khoản đối tác", False)), \
			patch.object(hach_toan_ban, "ap_dung_pt", lambda *a: True, create=True):
		for ma in ("chua_pt", "pt_sai_nguon"):
			d = D(docstatus=0, flags=D(vgb_thieu=[ma]), vgb_pt_thanh_toan="Grab", posting_date="2027-01-02", company="C", grand_total=1, outstanding_amount=1)
			la(ma, hach_toan_ban._xet_phai_thu(d), (None, 0))


@ca("v1401 để lại điều còn thiếu trên tờ; giá trị gửi từ ngoài vào bị bỏ; kế toán bổ sung xong thì hết nhắc")
def _dau():
	def to(**kw):
		d = D(flags=D(), **kw)
		d["set"] = lambda k, v: d.__setitem__(k, v)
		return d
	d = to(vgb_thieu_khi_ghi="nguoi_mua", vgb_ghi_chu_doi_soat="cũ")
	xkc.ghi_dau(d)
	la("đường thường: xoá giá trị lạ, không thêm ghi chú", (d.vgb_thieu_khi_ghi, d.vgb_ghi_chu_doi_soat), (None, "cũ"))
	d.flags.vgb_thieu = ["chua_pt", "thieu_ma"]
	xkc.ghi_dau(d)
	la("ghi mã", d.vgb_thieu_khi_ghi, "chua_pt,thieu_ma")
	dung("ghi chú nói bằng lời", d.vgb_ghi_chu_doi_soat.startswith("cũ | ") and "chưa có phương thức thanh toán" in d.vgb_ghi_chu_doi_soat)
	r = dict(outstanding_amount=100, grand_total=100, customer="LE")
	for nhan, ma, them, mong in (("còn nợ, chưa có cách trả", "chua_pt", {}, ["chua_pt"]), ("đã chọn cách trả", "chua_pt", dict(vgb_pt_thanh_toan="Tiền mặt"), []),
			("đã thu hết", "chua_pt,chua_ve_tien,lech_dong", dict(outstanding_amount=0), []), ("công nợ vẫn khách lẻ", "thieu_khach_no", {}, ["thieu_khach_no"]),
			("đã gắn khách", "thieu_khach_no", dict(vgb_khach_no="KH"), []), ("đã thu nhưng người mua sai", "nguoi_mua", dict(outstanding_amount=0), ["nguoi_mua"]),
			("tờ thường", "", {}, [])):
		la(nhan, xkc.con_thieu(dict(r, vgb_thieu_khi_ghi=ma, **them), "LE"), mong)
	la("tiền đã về", xkc.con_thieu(dict(r, vgb_thieu_khi_ghi="chua_ve_tien"), "LE", tien_ve=100), [])
	# v1415 (Codex #1510): người mua đọc lại bằng đúng phép lúc xuất, sửa đúng thì hết nhắc dù chưa phát hành.
	mua = {"vgb_xhd_ten": "Công ty TNHH Giả Lập Xanh", "vgb_xhd_mst": "0100000003", "vgb_xhd_dia_chi": "1 Đường Thử, TP Giả", "vgb_xhd_email": "ke@gia-lap.test"}
	for nhan, them, mong in (("đã sửa đúng", {}, []), ("bỏ hết, xuất khách lẻ", dict.fromkeys(mua), []), ("email sai", dict(vgb_xhd_email="ke@@sai"), ["nguoi_mua"]),
			("mã số thuế sai số kiểm", dict(vgb_xhd_mst="0100000004"), ["nguoi_mua"]), ("tên cụt", dict(vgb_xhd_ten="Công ty TNHH"), ["nguoi_mua"])):
		la(nhan, xkc.con_thieu(dict(r, vgb_thieu_khi_ghi="nguoi_mua", **dict(mua, **them)), "LE", mua_dung=minvoice_an_toan.nguoi_mua_dung), mong)
	# Codex #1489: ô có chữ chưa phải là đã sửa. Chạy phép kiểm dạng mã thật của ban_hang.
	import ast
	import re
	from pathlib import Path
	from vagabond import luat_thanh_toan
	cay = ast.parse((Path(xkc.__file__).parent / "ban_hang.py").read_text(encoding="utf-8"))
	cay.body = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_ma_dung_dang"]
	g = {"re": re, "luat_thanh_toan": luat_thanh_toan, "pt_thanh_toan": D(theo_ten=lambda t: {"GrabFood": {"bat": 1, "mau": r"^GF-\d+$"}, "Tiền mặt": {}}.get(t))}
	exec(compile(cay, "ban_hang.py", "exec"), g)
	for nhan, pt, ma, mong in (("sai dạng", "GrabFood", "INVALID", ["thieu_ma"]), ("trống", "GrabFood", "", ["thieu_ma"]), ("đúng dạng", "GrabFood", "GF-583", []),
			("đổi sang cách trả không đòi mã", "Tiền mặt", "", [])):
		la(nhan, xkc.con_thieu(dict(r, vgb_thieu_khi_ghi="thieu_ma", vgb_pt_thanh_toan=pt, vgb_ma_tham_chieu=ma), "LE", 0, g["_ma_dung_dang"]), mong)


@ca("v1401 người mua sai thông tin: chỉ bỏ phần sai rồi xuất; tờ thường vẫn báo sửa; đã sửa đúng thì giữ đủ")
def _nguoi_mua():
	def goi(co=True, **o):
		return minvoice_an_toan.nguoi_mua(D(dict({"vgb_xhd_ten": "Công ty TNHH Giả Lập Xanh", "vgb_xhd_mst": "0100000003", "vgb_xhd_dia_chi": "1 Đường Thử, TP Giả",
			"vgb_xhd_email": "ke@gia-lap.test", "vgb_thieu_khi_ghi": "chua_pt,nguoi_mua" if co else "chua_pt"}, **o)))

	def o(r):
		return r["inv_buyerTaxCode"], r["inv_buyerLegalName"] or r["inv_buyerDisplayName"], bool(r["inv_buyerAddressLine"]), r["inv_buyerEmail"]
	ten = "Công ty TNHH Giả Lập Xanh"
	la("đủ và đúng", o(goi()), ("0100000003", ten, True, "ke@gia-lap.test"))
	la("email sai: giữ mã số thuế", o(goi(vgb_xhd_email="ke@@sai")), ("0100000003", ten, True, ""))
	la("mã số thuế sai: giữ tên, địa chỉ, email", o(goi(vgb_xhd_mst="12345")), ("", ten, True, "ke@gia-lap.test"))
	la("cả hai sai", o(goi(vgb_xhd_mst="12345", vgb_xhd_email="sai")), ("", ten, True, ""))
	la("có mã mà không tên", o(goi(vgb_xhd_ten=""))[:2], ("", "Bán cho người tiêu dùng"))
	la("mã số thuế sai số kiểm tra: m-invoice sẽ từ chối nên bỏ mã, giữ tên", o(goi(vgb_xhd_mst="0100000000"))[:2], ("", ten))
	la("tờ thường không tự bỏ mã của khách", o(goi(co=False, vgb_xhd_mst="0100000000"))[0], "0100000000")
	for ma, sai in (("0100000003", False), ("0100000003-001", False), ("0100000004", True), ("001099000001", False), ("12345", False), ("", False)):
		la("số kiểm tra " + ma, xkc.mst_sai_so_kiem(ma), sai)
	try:
		goi(co=False, vgb_xhd_mst="12345")
		dung("tờ thường phải báo sửa", False)
	except ValueError:
		pass


@ca("v1401 CHỐT: mọi phép kiểm trong cửa ghi sổ đều đi qua đường không chặn; thêm phép mới mà quên bọc thì ca này đỏ")
def _chot():
	cay = ast.parse(GOC_BAN_HANG.read_text(encoding="utf-8"))
	ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "_chuan_bi_ghi_so")
	nem_ra = [ast.unparse(n) for n in ast.walk(ham) if isinstance(n, ast.Call) and ast.unparse(n.func) == "frappe.throw"]
	cau = ("Đơn đã huỷ hoặc còn tạm tính", "chưa chọn phương thức thanh toán", "bán công nợ nên phải chọn khách", "hang_tang.", "gửi giám đốc duyệt")
	la("không có chỗ ném lỗi mới", [x[:80] for x in nem_ra if not any(c in x for c in cau)], [])
	for ten in ("_nan_pt_theo_nguon", "_soat_ck_quay", "_soat_sepay", "_chuan_ma_tham_chieu"):
		goi = [n for n in ast.walk(ham) if isinstance(n, ast.Call) and ast.unparse(n.func) == ten]
		la(ten + " không gọi trần", goi, [])
	s = GOC_BAN_HANG.read_text(encoding="utf-8")
	for ten in ("chot_doanh_so", "ghi_so_mot_don_nen"):
		dung(ten + " đặt cờ", "_bo_chan_khi_het_ngay(si)" in s.split("def %s(" % ten)[1].split("\ndef ")[0])
	for ten in ("chot_mot_don", "pos_ghi_so"):
		dung(ten + " đặt cờ", "si.flags.vgb_thieu = []" in s.split("def %s(" % ten)[1].split("\ndef ")[0])
	dung("dấu ghi sau mọi phép kiểm", _thu_tu_hook())


def _thu_tu_hook():
	from vagabond import hooks

	ds = hooks.doc_events["Sales Invoice"]["before_submit"]
	return ds.index("vagabond.xuat_khong_chan.ghi_dau") > max(i for i, x in enumerate(ds) if "can_tru_khi_ghi_so" in x or "kiem_truoc_ghi_so" in x)


@ca("v1401 cửa phát hành đọc đúng bản người mua đã bỏ phần sai: tên cụt, địa chỉ lẫn ghi chú, hai yêu cầu xuất vẫn gửi được; tờ thường sai thông tin vẫn báo sửa")
def _cua_phat_hanh():
	import ast
	from pathlib import Path
	from unittest.mock import MagicMock

	from vagabond import hoa_don_vat

	class Loi(Exception):
		pass

	class Gui(Exception):
		pass

	class To(D):
		items = ()
	cay = ast.parse((Path(xkc.__file__).parent / "ban_hang.py").read_text(encoding="utf-8"))
	cay.body = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "xuat_hoa_don_dien_tu"]
	cay.body[0].decorator_list = []

	def nem(cau, *a, **k):
		raise Loi(cau)

	def chay(yeu_cau=lambda m: None, **o):
		si = To(dict({"name": "HD1", "docstatus": 1, "posting_date": "2027-01-02", "vgb_xhd_ten": "Công ty TNHH", "vgb_xhd_mst": "0100000003", "vgb_xhd_dia_chi": "1 Đường Thử",
			"vgb_xhd_email": "", "vgb_thieu_khi_ghi": "nguoi_mua"}, **o))
		fr = MagicMock(get_doc=lambda *a: si, throw=nem, ValidationError=Loi)
		g = dict(frappe=fr, _kiem_quyen_doc_luu_don=lambda: None, noi_bo=MagicMock(), _yeu_cau_xhd_dung_don=yeu_cau, _chuan_mst=lambda m: (m or "").strip(), hoa_don_vat=hoa_don_vat,
			cfg=lambda: MagicMock(minvoice_ma_thue=10), flt=float, cint=lambda x: int(x or 0), _minvoice_login=lambda c: ("h", "t"), pt_thanh_toan=MagicMock())
		exec(compile(cay, "ban_hang.py", "exec"), g)
		gui = []

		def kiem(ten, than, giu_cho=0):
			gui.append(than["data"][0])
			raise Gui()
		with patch.object(minvoice_an_toan, "kiem_goi", kiem):
			try:
				g["xuat_hoa_don_dien_tu"]("HD1")
			except Gui:
				return gui[0]
			except Loi as e:
				return str(e)
	k = chay()
	la("tên cụt: bỏ mã số thuế, vẫn gửi", (k["inv_buyerTaxCode"], k["inv_buyerLegalName"], k["inv_buyerDisplayName"]), ("", "", "Công ty TNHH"))
	xau = "[HOÁ ĐƠN] MST 0100000003 · mail ke@gia-lap.test"
	dung("địa chỉ này đúng là loại bị chặn", hoa_don_vat.dia_chi_lan_ghi_chu(xau))
	k = chay(vgb_xhd_ten="Công ty TNHH Giả Lập Xanh", vgb_xhd_dia_chi=xau)
	la("địa chỉ lẫn ghi chú: bỏ địa chỉ, giữ mã số thuế", (k["inv_buyerAddressLine"], k["inv_buyerTaxCode"]), ("", "0100000003"))
	dung("tờ thường vẫn báo sửa", "tên riêng" in chay(vgb_thieu_khi_ghi=""))

	def hai(m):
		raise Loi("nhiều yêu cầu")
	k = chay(hai, vgb_xhd_ten="Công ty TNHH Giả Lập Xanh", vgb_thieu_khi_ghi="")
	la("hai yêu cầu xuất: người mua lấy từ chính tờ", k["inv_buyerLegalName"], "Công ty TNHH Giả Lập Xanh")
