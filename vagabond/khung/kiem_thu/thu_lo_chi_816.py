# -*- coding: utf-8 -*-
"""v816 Lô chi MB nhận thêm hồ sơ chi từ TK công ty và hoàn ứng.

Anh Việt 14/12/2026: máy soát cả hồ sơ "Chi từ TK công ty" (trả thẳng nhà cung
cấp) và hồ sơ hoàn ứng (trả người ứng, người ứng cũng là một Supplier). Ca chốt:
  - TK công ty, hoàn ứng sạch là Đạt; loại lạ bị chặn; hoàn ứng soát tài khoản
    với chính người ứng, không nhắc email NCC;
  - nhận diện MB đúng (mã danh mục, "MB Bank", chữ Quân đội; không nhận MBV, CIMB);
  - một tệp lô MB trừ từ MỘT tài khoản: chọn tài khoản chung của lô, dòng chi
    từ tài khoản khác hay ngân hàng khác MB bị chặn, chưa xác định là Chưa kiểm;
  - khoản không hoá đơn kèm chứng từ của TK công ty chỉ nhắc, khoản chờ hoá đơn
    vẫn Cần xem;
  - Lập lô chi lọc đúng hai loại; _kiem_lai chọn tài khoản chung TRƯỚC rồi mới
    kiểm từng dòng; lỗi đọc nguồn không bật hộp thông báo.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402

D = dt.date
CD = dict(lc.MAC_DINH)
HOM = D(2026, 12, 14)
MB = {"tk": "112-GIA-MB", "ten": "MB-GIA-0001", "mb": True}


def _x(**doi):
	x = {
		"trang_thai": "Cho giam doc", "loai": "TK cong ty", "so_tien": 2500000, "phai_chuyen": 2500000,
		"hoa_don": [{"ten": "PI-GIA-9", "docstatus": 1, "con_no": 2500000, "so_tien": 2500000}],
		"khoan_khong_hd": 0, "khoan_chung_tu": 0, "nhap": [],
		"stk": "0009998887", "ds_tk_ncc": [{"so": "0009998887", "sua": D(2026, 5, 1), "nh": "NGAN HANG GIA - Chi nhanh gia"}],
		"ncc_khac": [], "ngan_hang_chuan": "NGAN HANG GIA - Chi nhanh gia", "da_chi": 0, "so_gd_chi": 0,
		"lo_khac": "", "trung": [], "nhac_mb": [], "ma_mat": False, "co_email": True, "hom_nay": HOM,
		"nguon": dict(MB), "nguon_lo": MB["tk"], "ten_nguon_lo": MB["ten"],
	}
	x.update(doi)
	return x


def _kq(**doi):
	return lc.kiem_dong(_x(**doi), CD)


@ca("v816 lô chi: hồ sơ chi từ TK công ty, hoàn ứng có và không HĐ sạch là Đạt; loại lạ, loại rỗng bị chặn")
def _loai():
	la("TK công ty sạch", _kq()["ket_qua"], lc.DAT)
	la("công nợ NCC sạch", _kq(loai="NCC")["ket_qua"], lc.DAT)
	la("hoàn ứng có HĐ sạch", _kq(loai="Hoan ung HD")["ket_qua"], lc.DAT)
	la("hoàn ứng không HĐ sạch", _kq(loai="Hoan ung", hoa_don=[], khoan_chung_tu=1)["ket_qua"], lc.DAT)
	la("loại lạ bị chặn", _kq(loai="Loai la gia")["ket_qua"], lc.CHAN)
	la("loại rỗng bị chặn", _kq(loai="")["ket_qua"], lc.CHAN)


@ca("v816 lô chi: hoàn ứng soát tài khoản với chính người ứng, câu lý do gọi đúng người ứng, không nhắc email NCC")
def _hoan_ung():
	kq = _kq(loai="Hoan ung HD", stk="0005554443", co_email=False)
	la("tài khoản không phải của người ứng bị chặn", kq["ket_qua"], lc.CHAN)
	dung("câu nói người ứng", any("người ứng" in c for _m, c in kq["ly_do"]))
	dung("không nhắc email NCC", not any("email" in c for c in kq["nhac"]))
	dung("NCC thiếu email vẫn nhắc", any("email" in c for c in _kq(loai="NCC", co_email=False)["nhac"]))
	dung("trùng số tiền gọi người ứng", any("Cùng người ứng" in c for _m, c in _kq(loai="Hoan ung", trung=["APP-GIA-0"])["ly_do"]))
	dung("nhắc tài khoản chi cho TK công ty", any("MB-GIA-0001" in c for c in _kq()["nhac"]))
	dung("NCC không nhắc dòng TK công ty", not any("TK công ty" in c for c in _kq(loai="NCC")["nhac"]))


@ca("v816 lô chi: nhận diện MB đúng, không nhận MBV, CIMB, rỗng")
def _la_mb():
	for t in ("MB - Ngân hàng TMCP Quân đội", "MB Bank", "MB", "mb bank", "Ngân hàng Quân đội", "MBBANK"):
		dung("nhận MB: %s" % t, lc.la_mb(t))
	for t in ("MBV - Ngân hàng TNHH MTV Việt Nam Hiện Đại (MBV)", "CIMB - Ngân hàng CIMB Việt Nam", "OCB", "", None,
			"SMBC - Sumitomo"):
		dung("không nhận: %r" % (t,), not lc.la_mb(t))


@ca("v816 lô chi: tài khoản chung của lô là tài khoản nhiều dòng nhất, bằng nhau lấy dòng trước, bỏ dòng chưa rõ")
def _nguon_chung():
	a, b = {"tk": "A"}, {"tk": "B"}
	la("nhiều nhất", lc.nguon_chung([a, b, b]), "B")
	la("bằng nhau lấy trước", lc.nguon_chung([b, a, a, b]), "B")
	la("bỏ None", lc.nguon_chung([None, a]), "A")
	la("rỗng", lc.nguon_chung([None, {}]), "")


@ca("v816 lô chi: dòng chi khác tài khoản chung hay ngoài MB bị chặn khi CHUYỂN và khi DUYỆT; chưa rõ nguồn là Chưa kiểm")
def _nguon():
	la("khác tài khoản chung", _kq(nguon_lo="112-KHAC")["ket_qua"], lc.CHAN)
	la("khác tài khoản chung, mức duyệt", _kq(nguon_lo="112-KHAC")["ket_qua_duyet"], lc.CHAN)
	la("ngân hàng khác MB", _kq(nguon={"tk": "112-OCB", "ten": "OCB-GIA", "mb": False}, nguon_lo="112-OCB")["ket_qua"], lc.CHAN)
	la("NCC ngoài MB cũng chặn", _kq(loai="NCC", nguon={"tk": "112-OCB", "ten": "OCB-GIA", "mb": False}, nguon_lo="112-OCB")["ket_qua"], lc.CHAN)
	kq = _kq(nguon=None, loi_nguon="Hồ sơ có nhiều nguồn chi")
	la("chưa rõ nguồn", kq["ket_qua"], lc.CHUA)
	dung("nói lý do đọc nguồn", any("nhiều nguồn chi" in c for _m, c in kq["ly_do"]))
	la("thiếu khoá nguồn cũng Chưa kiểm, không lặng lẽ Đạt", lc.kiem_dong({k: v for k, v in _x().items() if k != "nguon"}, CD)["ket_qua"], lc.CHUA)
	la("lô chưa có nguồn chung vẫn soát MB", _kq(nguon_lo="")["ket_qua"], lc.DAT)


@ca("v816 lô chi: TK công ty khoản kèm chứng từ chỉ nhắc; khoản chờ hoá đơn vẫn Cần xem")
def _chung_tu():
	kq = _kq(hoa_don=[], khoan_chung_tu=2)
	la("chứng từ là Đạt", kq["ket_qua"], lc.DAT)
	dung("có nhắc chứng từ", any("kèm chứng từ" in c for c in kq["nhac"]))
	la("chờ hoá đơn là Cần xem", _kq(hoa_don=[], khoan_khong_hd=1)["ket_qua"], lc.XEM)


def _doc(ten, loai, dong):
	return fr._dict(name=ten, loai=loai, trang_thai="Cho giam doc", nha_cung_cap="NCC-GIA", ten_ncc="NCC GIA",
		email_ncc="", tk_chi="MB-GIA-0001", dong=[fr._dict(x) for x in dong])


@ca("v816 lô chi: _doc_dong tách khoản chứng từ (TK công ty) với khoản chờ hoá đơn; NCC giữ như cũ")
def _doc_dong():
	tep = {"so_tien": 1, "phai": 1, "loi_phai": "", "so_tk": "1", "chuan": "", "nhac": [], "noi_dung": "VAGABOND APP-GIA-1"}
	vao = [{"hoa_don": None, "cho_hoa_don": 0, "so_tien": 1}, {"hoa_don": None, "cho_hoa_don": 1, "so_tien": 1}]
	with um.patch.object(lc, "_nhap_cua", lambda d: []), um.patch.object(lc, "_tk_ncc", lambda n: []), \
			um.patch.object(lc, "_ncc_khac", lambda s, n: []), um.patch.object(lc, "_lo_khac", lambda t, m: ""), \
			um.patch.object(lc, "_trung", lambda d, s: []):
		x = lc._doc_dong(_doc("APP-GIA-1", "TK cong ty", vao), tep, "LC-GIA", {}, MB, "", "112-GIA-MB", "MB-GIA-0001")
		y = lc._doc_dong(_doc("APP-GIA-2", "NCC", vao), tep, "LC-GIA", {})
		z = lc._doc_dong(_doc("APP-GIA-3", "Hoan ung", vao), tep, "LC-GIA", {})
	la("TK công ty: một khoản chứng từ", (x["khoan_chung_tu"], x["khoan_khong_hd"]), (1, 1))
	la("hoàn ứng: một khoản chứng từ", (z["khoan_chung_tu"], z["khoan_khong_hd"]), (1, 1))
	la("NCC: cả hai là chưa có hoá đơn", (y["khoan_chung_tu"], y["khoan_khong_hd"]), (0, 2))
	la("chuyển nguồn vào dòng", (x["nguon"], x["nguon_lo"]), (MB, "112-GIA-MB"))


class _Lo(types.SimpleNamespace):
	def set(self, k, v):
		setattr(self, k, list(v))

	def append(self, k, v):
		getattr(self, k).append(fr._dict(v))


@ca("v816 lô chi: _kiem_lai chọn tài khoản chung trước rồi mới kiểm; dòng lệch tài khoản bị chặn, dòng chung Đạt")
def _kiem_lai():
	docs = {t: _doc(t, "TK cong ty" if t != "APP-GIA-3" else "NCC", []) for t in ("APP-GIA-1", "APP-GIA-2", "APP-GIA-3")}
	nguon = {"APP-GIA-1": {"tk": "112-THAUCHI", "ten": "MB-THAUCHI-GIA", "mb": True}, "APP-GIA-2": MB, "APP-GIA-3": MB}
	lo = _Lo(name="LC-GIA-1", ban=1, dau_van_tay="", dong=[fr._dict(ho_so=t) for t in docs])
	vao = []

	def doc_dong(doc, tep, tru, sp, n=None, loi="", chung="", ten_chung=""):
		vao.append((doc.name, chung))
		return _x(loai=doc.loai, nguon=n, nguon_lo=chung, ten_nguon_lo=ten_chung, hoa_don=[])
	tep = {"so_tk": "0009998887", "ten_nhan": "NCC GIA", "ngan_hang": "NH", "so_tien": 2500000, "noi_dung": "VAGABOND",
		"chuan": "NH", "nhac": [], "phai": 2500000, "loi_phai": ""}
	with um.patch.object(lc, "_hs", lambda: types.SimpleNamespace(_sepay_theo_ma_app=lambda ds: {})), \
			um.patch.object(lc, "cai_dat", lambda: CD), um.patch.object(fr, "get_doc", lambda dt_, t: docs[t]), \
			um.patch.object(lc, "_nguon_cua", lambda d: (nguon[d.name], "")), \
			um.patch.object(lc, "_dong_tep", lambda d: dict(tep, ho_so=d.name)), \
			um.patch.object(lc, "_doc_dong", doc_dong), um.patch.object(lc, "giu_dau_dong", lambda c: {}):
		lc._kiem_lai(lo)
		# v1177: lô chuyển hai đợt từ hai tài khoản. Chỉ khi dòng sao kê của hồ sơ đúng tài
		# khoản chi của nó thì mới thôi so với tài khoản chung.
		sau = {}
		for ba in ("112-THAUCHI", "112-GIA-MB", None):
			lo2 = _Lo(name="LC-GIA-1", ban=1, dau_van_tay="", dong=[fr._dict(ho_so=t) for t in docs])
			with um.patch.object(lc, "_sepay_lo", lambda l, ds: ({}, {"bt_cua": {"APP-GIA-1": "BT-2"}})), \
					um.patch.object(fr.db, "get_value", lambda dt_, n, o: ba):
				lc._kiem_lai(lo2)
			sau[ba] = [d.ket_qua for d in lo2.dong]
	la("tiền ra đúng tài khoản chi: không chặn", sau["112-THAUCHI"], [lc.DAT] * 3)
	la("tiền ra từ tài khoản khác hồ sơ: vẫn chặn", sau["112-GIA-MB"][0], lc.CHAN)
	la("không đọc được tài khoản: vẫn chặn", sau[None][0], lc.CHAN)
	vao = vao[:3]
	la("mọi dòng kiểm với tài khoản chung đã chọn", vao, [(t, "112-GIA-MB") for t in docs])
	la("kết quả từng dòng", [(d.ho_so, d.ket_qua) for d in lo.dong],
		[("APP-GIA-1", lc.CHAN), ("APP-GIA-2", lc.DAT), ("APP-GIA-3", lc.DAT)])
	dung("lý do nói tài khoản chung", "khác tài khoản chi chung của lô (MB-GIA-0001)" in lo.dong[0].ly_do)


@ca("v816 lô chi: Lập lô chi lọc đúng bốn loại chuyển khoản, trả nhãn loại và tài khoản chi")
def _ung_vien():
	loc = []
	hang = [fr._dict(name="APP-GIA-5", ten_ncc="NCC GIA", nha_cung_cap="NCC-GIA", trang_thai="Cho giam doc", con_lai=10,
		tong_tien=10, ngay=HOM, stk_nhan="1", email_ncc="", loai="TK cong ty", tk_chi="MB-GIA-0001")]

	def get_all(dt_, filters=None, **k):
		loc.append(filters)
		return hang
	hs = types.SimpleNamespace(VAI_FIN={"Accounts User"}, NHAN={"Cho giam doc": "Chờ giám đốc"})
	with um.patch.object(lc, "_hs", lambda: hs), um.patch.object(lc, "_vai", lambda: {"Accounts User"}), \
			um.patch.object(lc, "_tt", lambda: types.SimpleNamespace(ung_vien=lambda: [])), \
			um.patch.object(fr, "get_all", get_all), um.patch.object(fr.db, "sql", lambda *a, **k: []):
		r = lc.ung_vien()["rows"]
	la("lọc loại", loc[0]["loai"], ["in", ["NCC", "TK cong ty", "Hoan ung HD", "Hoan ung"]])
	la("nhãn loại", (r[0]["loai"], r[0]["loai_nhan"], r[0]["nhom"], r[0]["tk_chi"]), ("TK cong ty", "Chi từ TK công ty", "tkct", "MB-GIA-0001"))
	dung("mọi loại vào lô có nhóm chip", all(lc.NHOM_LOAI.get(k) for k in lc.LOAI_VAO_LO))


@ca("v816 lô chi: lỗi đọc nguồn chi không để lại hộp thông báo; nguồn là Bank Account (tk_chi), không đoán khi sổ cái có nhiều Bank Account")
def _nguon_cua():
	from vagabond import doi_chieu_app as dca

	fr.local.message_log = ["cu"]

	def hong(doc):
		fr.local.message_log.append("Hồ sơ có nhiều nguồn chi")
		raise fr.ValidationError("Hồ sơ có nhiều nguồn chi")
	with um.patch.object(dca, "_nguon", hong):
		n, loi = lc._nguon_cua(_doc("APP-GIA-6", "TK cong ty", []))
	la("không có nguồn", n, None)
	dung("giữ lý do", "nhiều nguồn chi" in loi)
	la("xoá đúng thông báo vừa thêm", fr.local.message_log, ["cu"])
	loc = []
	ba = [fr._dict(name="MB-GIA-0001", bank="MB - Ngân hàng TMCP Quân đội"), fr._dict(name="OCB-GIA", bank="OCB")]

	def get_all(dt_, filters=None, **k):
		loc.append(filters)
		return ba
	with um.patch.object(dca, "_nguon", lambda d: ("CTY", "112-GIA", 1)), um.patch.object(fr, "get_all", get_all):
		n, _l = lc._nguon_cua(_doc("APP-GIA-7", "TK cong ty", []))
		la("tk_chi chọn đúng Bank Account, tk là tên Bank Account", (n["tk"], n["mb"], n["so_cai"]), ("MB-GIA-0001", True, "112-GIA"))
		la("lọc Bank Account đang dùng của đúng sổ cái", loc[-1], {"company": "CTY", "account": "112-GIA", "disabled": 0})
		d = _doc("APP-GIA-8", "TK cong ty", [])
		d["tk_chi"] = "OCB-GIA"
		n, _l = lc._nguon_cua(d)
		la("chọn OCB là ngoài MB", (n["tk"], n["mb"]), ("OCB-GIA", False))
		d["tk_chi"] = ""
		n, loi = lc._nguon_cua(d)
		la("hai Bank Account mà hồ sơ không chọn: không đoán", n, None)
		dung("lý do nói chưa chọn tài khoản chi", "chưa chọn tài khoản chi" in loi)
	del fr.local.message_log


@ca("v816 lô chi (Codex #776): hai Bank Account MB cùng một tài khoản sổ cái là hai tài khoản chi khác nhau, dòng lệch bị chặn")
def _cung_so_cai():
	from vagabond import doi_chieu_app as dca

	ba = [fr._dict(name="MB-GIA-0001", bank="MB - Ngân hàng TMCP Quân đội"), fr._dict(name="MB-GIA-0002", bank="MB Bank")]
	d1, d2 = _doc("APP-GIA-1", "TK cong ty", []), _doc("APP-GIA-2", "TK cong ty", [])
	d2["tk_chi"] = "MB-GIA-0002"
	with um.patch.object(dca, "_nguon", lambda d: ("CTY", "112-GIA", 1)), um.patch.object(fr, "get_all", lambda *a, **k: ba):
		n1, _a = lc._nguon_cua(d1)
		n2, _b = lc._nguon_cua(d2)
	dung("hai nguồn khác nhau", n1["tk"] != n2["tk"])
	chung = lc.nguon_chung([n1, n2])
	la("dòng đầu là tài khoản chung", chung, "MB-GIA-0001")
	la("dòng lệch bị chặn", _kq(nguon=n2, nguon_lo=chung)["ket_qua"], lc.CHAN)
	la("dòng chung Đạt", _kq(nguon=n1, nguon_lo=chung)["ket_qua"], lc.DAT)
	la("chọn Bank Account", [lc.chon_bank_account(["A", "B"], "B"), lc.chon_bank_account(["A"], ""), lc.chon_bank_account(["A", "B"], ""),
		lc.chon_bank_account(["A", "B"], "C"), lc.chon_bank_account([], "A")], ["B", "A", "", "", ""])


def _hoan_ung_cho_gd(ten="APP-GIA-9", trang_thai="Cho giam doc", loai="Hoan ung"):
	"""Đúng dạng hồ sơ ho_so_tt.tao_hoan_ung tạo: dòng chưa có hoá đơn, tk_no,
	tk_co; hồ sơ chưa có tk_chi (hoá đơn sinh lúc giám đốc duyệt)."""
	d = _doc(ten, loai, [{"hoa_don": None, "tk_no": None, "tk_co": None, "so_tien": 640000, "noi_dung": "Mua lẻ giả", "ma_giao_dich": "GD-GIA-1"}])
	d.update(tk_chi="", trang_thai=trang_thai, phuong_thuc=None)
	return d


@ca("v816 lô chi (Codex #776): hoàn ứng không HĐ chờ giám đốc lấy tài khoản chi mà thân ghi nhận sẽ dùng, không kẹt Chưa kiểm")
def _hoan_ung_cho_gd_nguon():
	from vagabond import doi_chieu_app as dca
	from vagabond import tra_tien_app as tt

	fr.local.message_log = []
	goi = []

	def hong(doc):
		raise fr.ValidationError("Hồ sơ chưa xác định được nguồn chi: thiếu tài khoản.")

	def tk_tien_chi(cty, pt=None, ba=None):
		goi.append((cty, pt, ba))
		return "112-GIA", "MB-GIA-0001"
	hs = types.SimpleNamespace(_cong_ty_chung_tu=lambda: "CTY")
	ba = [fr._dict(name="MB-GIA-0001", bank="MB - Ngân hàng TMCP Quân đội")]
	with um.patch.object(dca, "_nguon", hong), um.patch.object(tt, "tk_tien_chi", tk_tien_chi), \
			um.patch.object(lc, "_hs", lambda: hs), um.patch.object(fr, "get_all", lambda *a, **k: ba):
		n, loi = lc._nguon_cua(_hoan_ung_cho_gd())
		la("lấy được nguồn", (n or {}).get("tk"), "MB-GIA-0001")
		la("gọi đúng hàm của thân ghi nhận, hình thức mặc định Chuyển khoản như thân ghi nhận", goi, [("CTY", "Chuyển khoản", "")])
		la("đã duyệt mà vẫn thiếu hoá đơn thì không đoán", lc._nguon_cua(_hoan_ung_cho_gd(trang_thai="Da duyet"))[0], None)
		la("hoàn ứng có HĐ lỗi nguồn thì không đoán", lc._nguon_cua(_hoan_ung_cho_gd(loai="Hoan ung HD"))[0], None)
		la("TK công ty lỗi nguồn thì không đoán", lc._nguon_cua(_hoan_ung_cho_gd(loai="TK cong ty"))[0], None)
	la("chỉ một lần đoán theo thân ghi nhận", len(goi), 1)
	del fr.local.message_log


@ca("v816 lô chi (Codex #776 vòng 2): hoàn ứng chờ giám đốc chưa có hình thức lấy tài khoản của Chuyển khoản (MB), không lấy mặc định công ty (OCB)")
def _hoan_ung_cho_gd_hinh_thuc():
	from vagabond import doi_chieu_app as dca
	from vagabond import tra_tien_app as tt

	fr.local.message_log = []

	def hong(doc):
		raise fr.ValidationError("Hồ sơ chưa xác định được nguồn chi: thiếu tài khoản.")

	def tk_tien_chi(cty, pt=None, ba=None):
		# Mặc định công ty là OCB; hình thức Chuyển khoản trỏ MB.
		return ("112-GIA-MB", "MB-GIA-0001") if pt == "Chuyển khoản" else ("112-GIA-OCB", "OCB-GIA-0002")
	theo_tk = {"112-GIA-MB": [fr._dict(name="MB-GIA-0001", bank="MB - Ngân hàng TMCP Quân đội")],
		"112-GIA-OCB": [fr._dict(name="OCB-GIA-0002", bank="OCB - Ngân hàng Phương Đông")]}
	hs = types.SimpleNamespace(_cong_ty_chung_tu=lambda: "CTY")
	with um.patch.object(dca, "_nguon", hong), um.patch.object(tt, "tk_tien_chi", tk_tien_chi), \
			um.patch.object(lc, "_hs", lambda: hs), \
			um.patch.object(fr, "get_all", lambda *a, **k: theo_tk.get(k["filters"]["account"], [])):
		n, loi = lc._nguon_cua(_hoan_ung_cho_gd())
		la("nguồn là tài khoản của hình thức Chuyển khoản", (n or {}).get("tk"), "MB-GIA-0001")
		la("nhận là MB nên không bị chặn khỏi lô", (n or {}).get("mb"), True)
		d = _hoan_ung_cho_gd()
		d.update(phuong_thuc="Tiền mặt")
		la("hồ sơ đã chọn hình thức khác thì giữ hình thức đó", lc._nguon_cua(d)[0]["tk"], "OCB-GIA-0002")
	del fr.local.message_log
