"""v848 Lô chi MB trên ERPNext thật: tên ngân hàng kèm chi nhánh và nút khai tài khoản.

Kế toán 16/12/2026: hồ sơ gõ tay tài khoản nhận "VCB TAN BINH-PGD BAU CAT"
(chưa khai cho nhà cung cấp) thì lệnh bị chặn hai lần: tài khoản không có trong
danh sách và tên ngân hàng không khớp danh mục MB. Ca chứng minh trên ERPNext thật:
  - lập lô: tên kèm chi nhánh KHÔNG còn bị chặn vì tên; tệp ghi đúng tên danh
    mục; lệnh mang cờ khai_tk;
  - khai_tk_ncc tạo đúng MỘT Bank Account cho nhà cung cấp của ca (đúng số,
    đúng ngân hàng danh mục, đúng người nhận), lô kiểm lại: hết Bị chặn, còn
    Cần xem "mới khai" (vẫn phải gọi xác nhận); bấm lần hai không tạo thêm;
  - số đang khai cho nhà cung cấp khác thì từ chối, không tạo gì;
  - hồ sơ đổi tài khoản sau khi kế toán mở lệnh thì từ chối (Codex #815).

Cách ly: nhà cung cấp, hoá đơn, ngân hàng, sao kê GIẢ của ca (theo ca v816);
dòng thời gian lô bị chặn trong ca; Bank Account vừa tạo ghi vào _DA_TAO; phép
kiểm cuối chứng minh Bank Account thật giữ nguyên.
"""
import contextlib

import frappe
from unittest.mock import patch

from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO
from vagabond.khung.kiem_that.thu_lo_chi_816 import _ho_so, _tao_lo
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _luu, _ncc_gia

DT = "Vagabond Ho So TT"
VCB = "VCB - Ngân hàng TMCP Ngoại thương Việt Nam"


def _ba_that():
	cua_ca = {n for d, n in _DA_TAO if d == "Bank Account"}
	return sorted(n for n in frappe.get_all("Bank Account", pluck="name", limit_page_length=0) if n not in cua_ca)


def _go_tay(h, so):
	"""Hồ sơ gõ tay tài khoản nhận như kế toán báo: chưa khai cho nhà cung cấp."""
	frappe.db.set_value(DT, h.name, {"stk_nhan": so, "ngan_hang_nhan": "VCB TAN BINH-PGD BAU CAT",
		"ten_nhan": "CONG TY GIA 848"}, update_modified=False)


def _khai(lo, ho_so, **doi):
	"""Bấm "+ Khai tài khoản này" như màn: gửi bản và tài khoản kế toán đang xem."""
	d = next(x for x in lo["dong"] if x["ho_so"] == ho_so)
	ts = dict({"ban": lo["ban"], "stk4": d["stk4"], "ngan_hang": d["ngan_hang"], "ten_nhan": d["ten_nhan"]}, **doi)
	with patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.khai_tk_ncc(lo["ma"], ho_so, **ts)


@contextlib.contextmanager
def _rieng_ca():
	"""Cách ly hai thứ không thuộc ca khỏi kết quả dòng:
	- số ngày "mới khai" lấy từ Cài đặt của site (bench có thể đang để 0): ca cố
	  định 30 ngày như mặc định;
	- _ho_so dựng sẵn một dòng sao kê tiền ra mang mã hồ sơ (cho ca ghi nhận
	  v816), làm dòng Bị chặn "đã chuyển": ca này chỉ xét tài khoản nhận."""
	cd = dict(lc.cai_dat(), lo_chi_tk_moi_ngay=30)
	with patch.object(lc, "cai_dat", return_value=cd), \
			patch.object(lc._hs(), "_sepay_theo_ma_app", return_value={}):
		yield


@ca("v848 lô chi: tên ngân hàng kèm chi nhánh không còn bị chặn; nút khai tài khoản tạo đúng một Bank Account, lô hết Bị chặn")
def _khai_tk():
	with _rieng_ca():
		_khai_tk_than()


def _khai_tk_than():
	truoc = _ba_that()
	hd, h, g, ba = _ho_so("TK cong ty", 1484800)
	so = "848" + frappe.generate_hash(length=9).upper()
	_go_tay(h, so)
	lo = _tao_lo([h.name])
	d = lo["dong"][0]
	la("bị chặn vì tài khoản chưa khai", d["ket_qua"], lc.CHAN)
	la("lý do chặn duy nhất là tài khoản chưa khai", [x["cau"][:len(lc.CAU_TK_CHUA_KHAI)] for x in d["ly_do"] if x["muc"] == lc.CHAN],
		[lc.CAU_TK_CHUA_KHAI])
	dung("có cờ khai_tk", d["khai_tk"])
	dung("không còn chặn vì tên ngân hàng", not any("danh mục ngân hàng của MB" in x["cau"] for x in d["ly_do"]))
	la("tệp ghi đúng tên danh mục", d["ngan_hang"], VCB)
	dung("có lưu ý đã bỏ chi nhánh", any("VCB TAN BINH-PGD BAU CAT" in c for c in d["nhac"]))

	lo2 = _khai(lo, h.name)
	moi = frappe.get_all("Bank Account", filters={"party_type": "Supplier", "party": hd.supplier, "bank_account_no": so},
		fields=["name", "bank", "account_name"])
	_DA_TAO.extend(("Bank Account", m.name) for m in moi)
	la("đúng một Bank Account", len(moi), 1)
	la("ngân hàng theo danh mục", moi[0].bank, VCB)
	la("tên người nhận", moi[0].account_name, "CONG TY GIA 848")
	d = lo2["dong"][0]
	la("hết Bị chặn, còn Cần xem", (d["ket_qua"], [x["cau"] for x in d["ly_do"] if x["muc"] == lc.CHAN]), (lc.XEM, []))
	dung("Cần xem vì tài khoản mới khai", any("mới khai" in x["cau"] for x in d["ly_do"]))
	dung("hết cờ khai", not d["khai_tk"])
	la("hồ sơ giữ nguyên chữ ngân hàng gốc", frappe.db.get_value(DT, h.name, "ngan_hang_nhan"), "VCB TAN BINH-PGD BAU CAT")

	_khai(lo2, h.name)
	la("bấm lần hai không tạo thêm", frappe.db.count("Bank Account", {"party": hd.supplier, "bank_account_no": so}), 1)
	la("Bank Account thật giữ nguyên", _ba_that(), truoc)


@ca("v848 lô chi: số tài khoản đang khai cho nhà cung cấp khác thì nút khai từ chối, không tạo gì")
def _khai_trung():
	truoc = _ba_that()
	hd, h, g, ba = _ho_so("TK cong ty", 1484900)
	so = "849" + frappe.generate_hash(length=9).upper()
	khac = _ncc_gia()
	from vagabond.ngan_hang import chuan_hoa_hoac_bao
	_luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Khác 848 " + frappe.generate_hash(length=8),
		"bank": chuan_hoa_hoac_bao("VCB"), "party_type": "Supplier", "party": khac, "bank_account_no": so}))
	_go_tay(h, so)
	lo = _tao_lo([h.name])
	tu_choi = False
	try:
		_khai(lo, h.name)
	except frappe.ValidationError as e:
		tu_choi = "người nhận khác" in str(e)
	dung("từ chối, nói rõ trùng người nhận khác", tu_choi)
	la("không tạo cho nhà cung cấp của hồ sơ", frappe.db.count("Bank Account", {"party": hd.supplier, "bank_account_no": so}), 0)
	la("Bank Account thật giữ nguyên", _ba_that(), truoc)


@ca("v848 lô chi (Codex #815): hồ sơ đổi tài khoản sau khi kế toán mở lệnh thì nút khai từ chối, không tạo Bank Account cho số chưa xem, lô kiểm lại")
def _khai_lech():
	truoc = _ba_that()
	hd, h, g, ba = _ho_so("TK cong ty", 1485000)
	so = "850" + frappe.generate_hash(length=9).upper()
	_go_tay(h, so)
	lo = _tao_lo([h.name])
	moi = "851" + frappe.generate_hash(length=9).upper()
	frappe.db.set_value(DT, h.name, "stk_nhan", moi, update_modified=False)
	tu_choi = False
	try:
		_khai(lo, h.name)
	except frappe.ValidationError as e:
		tu_choi = "chưa khai gì" in str(e)
	dung("từ chối, nói rõ máy chưa khai", tu_choi)
	la("không tạo cho số mới", frappe.db.count("Bank Account", {"party": hd.supplier, "bank_account_no": moi}), 0)
	la("không tạo cho số cũ", frappe.db.count("Bank Account", {"party": hd.supplier, "bank_account_no": so}), 0)
	la("lô đã kiểm lại theo số mới", frappe.db.get_value(lc.DT_DONG, {"parent": lo["ma"], "ho_so": h.name}, "stk_nhan"), moi)
	tu_choi = False
	try:
		_khai(lo, h.name, ban=lo["ban"] + 5)
	except frappe.ValidationError as e:
		tu_choi = "bản" in str(e)
	dung("bản kế toán xem đã cũ thì từ chối", tu_choi)
	la("Bank Account thật giữ nguyên", _ba_that(), truoc)
