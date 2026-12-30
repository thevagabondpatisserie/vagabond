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
from frappe.utils import today
from unittest.mock import patch

from vagabond import lo_chi as lc
from vagabond import ho_so_tt as hs
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO, cong_ty
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua, _unc_gia
from vagabond.khung.kiem_that.thu_lo_chi_816 import _ghi, _ho_so, _tao_lo
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _luu, _ncc_gia, _ngan_hang_gia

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


# ---- dòng tiền ra gộp cả lô (anh Việt 16/12/2026) ---------------------------


def _ho_so_chung(tk_ba, tien, unc=True):
	"""Hồ sơ Chi từ TK công ty Đã duyệt, có UNC, chi từ Bank Account CHUNG của
	ca, KHÔNG có dòng sao kê riêng: tiền ra bằng một dòng gộp mang mã lô."""
	_tk, ba = tk_ba
	hd = _hoa_don_mua(tien, ncc=_ncc_gia())
	h = frappe.new_doc(DT)
	h.ma = hs._sinh_ma()
	h.loai, h.ngay, h.tk_chi = "TK cong ty", today(), ba
	h.nha_cung_cap, h.ten_ncc = hd.supplier, hd.supplier_name
	h.loai_cp_thue = "Chi phi hop le"
	h.trang_thai, h.da_tam_ung = hs.TT_DA_DUYET, 0
	h.append("dong", {"hoa_don": hd.name, "so_hd_ncc": hd.bill_no, "tong_hd": hd.grand_total,
		"con_no": hd.outstanding_amount, "so_tien": hd.outstanding_amount})
	so = "852" + frappe.generate_hash(length=9)
	from vagabond.ngan_hang import chuan_hoa_hoac_bao
	_luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 852 " + frappe.generate_hash(length=8),
		"bank": chuan_hoa_hoac_bao("MB"), "party_type": "Supplier", "party": hd.supplier, "bank_account_no": so}))
	h.stk_nhan, h.ngan_hang_nhan, h.ten_nhan = so, "MB", h.ten_ncc
	_luu(h)
	frappe.db.set_value(DT, h.name, {"nguoi_tao": "lap-thu@example.com", "fin_boi": "ketoan-thu@example.com",
		"gd_boi": "gd-thu@example.com"}, update_modified=False)
	if unc:
		_unc_gia(h)
	return hd, h


def _dong_gop_gia(ba, ma_lo, tien, so_gd):
	g = frappe.new_doc("Bank Transaction")
	g.date, g.bank_account, g.deposit, g.withdrawal = today(), ba, 0, tien
	g.description = "VAGABOND TT Lo %s %s GD 20261216%s" % (ma_lo, so_gd, frappe.generate_hash(length=6))
	g.reference_number = "FT-KIEM852-%s" % frappe.generate_hash(length=5)
	_luu(g)
	g.submit()
	return g


@ca("v848 lô chi (anh Việt 16/12): MB trừ cả lô MỘT dòng gộp mang mã lô; Ghi nhận các dòng đã khớp tách đúng số từng hồ sơ: Nợ 331 đúng hoá đơn, Có đúng ngân hàng, dòng gộp đối chiếu lõi đủ")
def _gop_ghi():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1320000, 2475000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	la("chưa có dòng gộp: màn chưa thấy tiền ra", [d["sau_chi"] for d in lo["dong"]], ["chua", "chua"])
	g = _dong_gop_gia(tk_ba[1], lo["ma"], sum(tien), len(tien))
	man = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("màn: dòng gộp đúng tổng", (man["gop"] or {}).get("ket_qua"), "khop")
	la("màn: mỗi dòng đã khớp", [d["sau_chi"] for d in man["dong"]], ["khop", "khop"])
	with patch.object(lc, "_vet", lambda *a, **k: None):
		lo2 = lc.kiem_lai(lo["ma"])
	dung("kiểm lại: mọi lệnh bị chặn chuyển lần hai vì dòng gộp",
		all(any("gộp của lô" in x["cau"] for x in d["ly_do"] if x["muc"] == lc.CHAN) for d in lo2["dong"]))
	kq = _ghi(lo)
	la("ghi nhận đủ hai hồ sơ", sorted((x["ho_so"], x["ok"]) for x in kq["ket_qua"]), sorted((h.name, 1) for _hd, h in cap))
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	for (hd, h), t in zip(cap, tien):
		la("%s Đã thanh toán" % h.name, frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331 đúng hoá đơn, đúng số" % h.name,
			[(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng ngân hàng, đúng số của hồ sơ (không phải cả dòng gộp)" % h.name,
			[(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(t))])
		la("%s hoá đơn hết nợ" % h.name, float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	g.reload()
	la("dòng gộp nối hai phiếu chi", sorted(float(r.allocated_amount) for r in g.payment_entries), sorted(float(t) for t in tien))
	la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
	la("lô thành Đã ghi nhận đủ", frappe.db.get_value(lc.DT, lo["ma"], "trang_thai"), lc.TT_XONG)
	kq2 = _ghi(lo)
	la("bấm lại không ghi thêm", [x["cau"] for x in kq2["ket_qua"]], ["Đã ghi nhận từ trước."] * 2)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


def _bam_ho_so(h):
	"""Bấm Ghi nhận đã thanh toán NGAY trong hồ sơ, đúng tham số màn gửi."""
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		return hs.danh_dau_da_tra(h.name, ma_giao_dich="", ly_do_som="")


@ca("v976 lô chi (kế toán 23/12): bấm Ghi nhận NGAY TRONG hồ sơ khi MB trừ gộp cả lô: đúng số từng hồ sơ, Nợ 331 đúng hoá đơn, Có đúng ngân hàng; giám đốc duyệt sau không tự ghi sổ; hồ sơ cuối đóng lô")
def _gop_tung_ho_so():
	from vagabond import tu_ghi_nhan_app as tg

	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1370000, 2515000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	g = _dong_gop_gia(tk_ba[1], lo["ma"], sum(tien), len(tien))
	do = hs.kiem_sepay(cap[0][1].name)["rows"][0]
	la("Dò SePay thấy đúng phần của hồ sơ", (do["da_chi"], do["du"], do["ma_gd"]), (float(tien[0]), 1, g.name))
	dung("giám đốc duyệt sau: máy không tự ghi, chỉ đúng lô", lo["ma"] in tg._xet(cap[0][1].name))
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	for i, ((hd, h), t) in enumerate(zip(cap, tien)):
		_bam_ho_so(h)
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s Đã thanh toán, một bút toán" % h.name, (frappe.db.get_value(DT, h.name, "trang_thai"), len(bo)), (hs.TT_DA_TRA, 1))
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331 đúng hoá đơn, đúng số" % h.name,
			[(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng ngân hàng, đúng số của hồ sơ" % h.name,
			[(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(t))])
		la("%s hoá đơn hết nợ" % h.name, float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
		la("lô sau hồ sơ thứ %d" % (i + 1), frappe.db.get_value(lc.DT, lo["ma"], "trang_thai") == lc.TT_XONG, i == len(cap) - 1)
	g.reload()
	la("dòng gộp nối hai phiếu chi", sorted(float(r.allocated_amount) for r in g.payment_entries), sorted(float(t) for t in tien))
	la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
	_bam_ho_so(cap[0][1])
	la("bấm lại không sinh thêm bút toán", len(hs._but_toan_cua_ho_so(cap[0][1].name)), 1)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1244 lô chi: ghi TỪNG hồ sơ trên một dòng gộp: sau mỗi lượt chỉ đúng hồ sơ đó có bút toán, Nợ 331 đúng hoá đơn, Có đúng ngân hàng, dòng gộp cộng dồn đúng; gửi lại không ghi thêm; hồ sơ cuối đóng lô")
def _gop_tung_luot():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1390000, 2535000, 3145000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	g = _dong_gop_gia(tk_ba[1], lo["ma"], sum(tien), len(tien))
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	for i, ((hd, h), t) in enumerate(zip(cap, tien)):
		r = _ghi(lo, ho_so=frappe.as_json([h.name]))
		la("lượt %d: chỉ báo đúng hồ sơ, không dựng lại màn" % (i + 1), ([(x["ho_so"], x["ok"]) for x in r["ket_qua"]], "lo" in r), ([(h.name, 1)], False))
		bo = [hs._but_toan_cua_ho_so(x.name) for _h, x in cap]
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo[i])
		la("lượt %d: số bút toán từng hồ sơ" % (i + 1), [len(x) for x in bo], [1] * (i + 1) + [0] * (len(cap) - i - 1))
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[i][0]["doctype"], "voucher_no": bo[i][0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331 đúng hoá đơn, đúng số" % h.name,
			[(x.account, float(x.debit), x.party) for x in gl if float(x.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng ngân hàng, đúng số của hồ sơ" % h.name,
			[(x.account, float(x.credit)) for x in gl if float(x.credit) > 0], [(tk_nh, float(t))])
		la("%s hoá đơn hết nợ" % h.name, float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
		g.reload()
		la("lượt %d: dòng gộp đã nối đúng số" % (i + 1), sorted(float(x.allocated_amount) for x in g.payment_entries), sorted(float(x) for x in tien[:i + 1]))
		la("lượt %d: lô đóng chưa" % (i + 1), frappe.db.get_value(lc.DT, lo["ma"], "trang_thai") == lc.TT_XONG, i == len(cap) - 1)
		la("gửi lại cùng hồ sơ", [x["cau"] for x in _ghi(lo, ho_so=frappe.as_json([h.name]))["ket_qua"]], ["Đã ghi nhận từ trước."])
		la("gửi lại không sinh thêm bút toán", len(hs._but_toan_cua_ho_so(h.name)), 1)
	la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v976 lô chi: dòng gộp lệch tổng lô thì bấm trong hồ sơ cũng bị từ chối, câu báo nói đúng lô lệch, không sinh bút toán")
def _gop_lech_tung_ho_so():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1380000, 2525000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	_dong_gop_gia(tk_ba[1], lo["ma"], sum(tien) + 11000, len(tien))
	h = cap[0][1]
	frappe.db.savepoint("ca976_lech")
	loi = ""
	try:
		_bam_ho_so(h)
	except frappe.ValidationError as e:
		loi = str(e)
	frappe.db.rollback(save_point="ca976_lech")
	dung("từ chối, nói dòng gộp khác tổng lô", "gộp của lô" in loi and "Chưa thấy giao dịch" in loi)
	la("giữ Đã duyệt, không bút toán", (frappe.db.get_value(DT, h.name, "trang_thai"), hs._but_toan_cua_ho_so(h.name)), (hs.TT_DA_DUYET, []))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1169 lô chi: lô chuyển làm HAI đợt, hai dòng sao kê: mỗi hồ sơ ghi đúng số vào đúng dòng của đợt nó, Nợ 331 đúng hoá đơn, Có đúng ngân hàng; bấm lại không ghi thêm")
def _hai_dot_ghi():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1340000, 2495000, 7125000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	g1 = _dong_gop_gia(tk_ba[1], lo["ma"], tien[0] + tien[1], 2)
	man = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("mới ra một đợt: chưa đủ tổng, máy không tách", (man["gop"]["ket_qua"], man["gop"]["du"]), ("lech", 0))
	g2 = _dong_gop_gia(tk_ba[1], lo["ma"] + " DOT 2", tien[2], 1)
	man = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("đủ hai đợt: khớp cả ba", (man["gop"]["ket_qua"], [d["sau_chi"] for d in man["dong"]]), ("khop", ["khop"] * 3))
	kq = _ghi(lo)
	la("ghi nhận đủ", sorted((x["ho_so"], x["ok"]) for x in kq["ket_qua"]), sorted((h.name, 1) for _hd, h in cap))
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	phieu = {}
	for (hd, h), t, g in zip(cap, tien, (g1, g1, g2)):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		phieu.setdefault(g.name, []).append((bo[0]["name"], float(t)))
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331 đúng hoá đơn" % h.name, [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng ngân hàng" % h.name, [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(t))])
		la("%s hoá đơn hết nợ" % h.name, float(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	for g in (g1, g2):
		g.reload()
		la("dòng %s nối đúng phiếu của đợt" % g.withdrawal, sorted((r.payment_entry, float(r.allocated_amount)) for r in g.payment_entries), sorted(phieu[g.name]))
		la("dòng %s đối chiếu lõi đủ" % g.withdrawal, g.status, "Reconciled")
	la("bấm lại không ghi thêm", [x["cau"] for x in _ghi(lo)["ket_qua"]], ["Đã ghi nhận từ trước."] * 3)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1180 lô chi: đợt hai chuyển từ tài khoản KHÁC (thấu chi): chưa đổi nguồn thì không ghi; chỉ đổi được sang đúng tài khoản có tiền ra; đổi xong kiểm lại không bị chặn, ghi Nợ 331, Có đúng hai tài khoản")
def _hai_dot_hai_tai_khoan():
	truoc = _dem_that()
	tk_ba, thau_chi = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
	tien = [1340000, 2495000, 7125000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lon = cap[2][1].name
	# Cửa chọn tài khoản chi chỉ nhận hồ sơ nhà cung cấp.
	frappe.db.set_value(DT, lon, {"loai": "NCC", "loai_cp_thue": None}, update_modified=False)
	lo = _tao_lo([h.name for _hd, h in cap])
	dung("sao kê chưa về: chưa đổi được trong lô", _loi_1180(lambda: hs.chon_tk_chi(lon, thau_chi[1])))
	_dong_gop_gia(tk_ba[1], lo["ma"], tien[0] + tien[1], 2)
	g2 = _dong_gop_gia(thau_chi[1], lo["ma"] + " DOT 2", tien[2], 1)
	kq = {x["ho_so"]: x["ok"] for x in _ghi(lo)["ket_qua"]}
	la("chưa đổi nguồn: hai hồ sơ đợt một ghi được, hồ sơ đợt hai thì không", kq, {cap[0][1].name: 1, cap[1][1].name: 1, lon: 0})
	la("hồ sơ đợt hai chưa có bút toán", hs._but_toan_cua_ho_so(lon), [])
	dung("hồ sơ đợt một đã trả thì không đổi được", _loi_1180(lambda: hs.chon_tk_chi(cap[0][1].name, thau_chi[1])))
	hs.chon_tk_chi(lon, thau_chi[1])
	la("hồ sơ vẫn trong lô", lc._lo_khac(lon), lo["ma"])
	with patch.object(lc, "_vet", lambda *a, **k: None):
		man = lc.kiem_lai(lo["ma"])
	d = next(x for x in man["dong"] if x["ho_so"] == lon)
	dung("kiểm lại: không còn câu khác tài khoản chi chung", "khác tài khoản chi chung" not in frappe.as_json(d["ly_do"]))
	la("ghi nhận đủ", [x["ok"] for x in _ghi(lo)["ket_qua"]], [1, 1, 1])
	for (hd, h), t, ba in zip(cap, tien, (tk_ba, tk_ba, thau_chi)):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331" % h.name, [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng tài khoản" % h.name, [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0],
			[(frappe.db.get_value("Bank Account", ba[1], "account"), float(t))])
	g2.reload()
	la("dòng thấu chi đối chiếu lõi đủ", g2.status, "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1181 lô chi: đợt hai đi từ thấu chi mà hồ sơ khai MB chính: màn nêu tài khoản cần đổi; kế toán đồng ý thì máy đổi theo sao kê và ghi Nợ 331, Có ĐÚNG tài khoản thấu chi; thiếu UNC thì tài khoản khai giữ nguyên")
def _may_dien_tk():
	truoc = _dem_that()
	tk_ba, thau_chi = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
	tien = [1345000, 2515000, 7135000, 9215000]
	cap = [_ho_so_chung(tk_ba, t, unc=i != 3) for i, t in enumerate(tien)]
	lon, thieu = cap[2][1].name, cap[3][1].name
	for ten in (lon, thieu):
		frappe.db.set_value(DT, ten, {"loai": "NCC", "loai_cp_thue": None}, update_modified=False)
	lo = _tao_lo([h.name for _hd, h in cap])
	g1 = _dong_gop_gia(tk_ba[1], lo["ma"], tien[0] + tien[1], 2)
	g2 = _dong_gop_gia(thau_chi[1], lo["ma"] + " DOT 2", tien[2] + tien[3], 2)
	man = {d["ho_so"]: d for d in lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))["dong"]}
	la("màn chỉ đề nghị đổi hai hồ sơ đợt hai", {k: (d["tk_doi"] or {}).get("sang") for k, d in man.items()},
		{cap[0][1].name: None, cap[1][1].name: None, lon: thau_chi[1], thieu: thau_chi[1]})
	kq = {x["ho_so"]: x["ok"] for x in _ghi(lo, frappe.as_json({lon: tk_ba[1]}))["ket_qua"]}
	la("đồng ý sang tài khoản khác sao kê: không ghi đợt hai", (kq[lon], kq[thieu]), (0, 0))
	la("chưa có bút toán", hs._but_toan_cua_ho_so(lon), [])
	kq = {x["ho_so"]: x["ok"] for x in _ghi(lo, frappe.as_json({lon: thau_chi[1], thieu: thau_chi[1]}))["ket_qua"]}
	la("đồng ý: ghi được, hồ sơ thiếu UNC thì chưa", (kq[lon], kq[thieu]), (1, 0))
	la("hồ sơ ghi được khai thấu chi, hồ sơ thiếu UNC giữ nguyên", [frappe.db.get_value(DT, x, "tk_chi") for x in (lon, thieu)], [thau_chi[1], tk_ba[1]])
	_unc_gia(cap[3][1])
	la("đính UNC xong ghi đủ", [x["ok"] for x in _ghi(lo, frappe.as_json({thieu: thau_chi[1]}))["ket_qua"]], [1] * 4)
	for (hd, h), t, ba in zip(cap, tien, (tk_ba, tk_ba, thau_chi, thau_chi)):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331 đúng hoá đơn" % h.name, [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng tài khoản tiền đã đi" % h.name, [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0],
			[(frappe.db.get_value("Bank Account", ba[1], "account"), float(t))])
	for g in (g1, g2):
		g.reload()
		la("dòng %s đối chiếu lõi đủ" % g.withdrawal, g.status, "Reconciled")
	la("bấm lại không ghi thêm", [x["cau"] for x in _ghi(lo)["ket_qua"]], ["Đã ghi nhận từ trước."] * 4)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


def _loi_1180(ham):
	diem = "lo_1180"
	frappe.db.savepoint(diem)
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point=diem)
		return str(e) or type(e).__name__
	return ""


@ca("v848 lô chi: dòng gộp lệch tổng lô (MB trừ kèm phí) thì máy không tách, không ghi sổ hồ sơ nào")
def _gop_lech():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1330000, 2485000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _tao_lo([h.name for _hd, h in cap])
	_dong_gop_gia(tk_ba[1], lo["ma"], sum(tien) + 11000, len(tien))
	man = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("màn: dòng gộp lệch", (man["gop"] or {}).get("ket_qua"), "lech")
	la("màn: cần đối chiếu", [d["sau_chi"] for d in man["dong"]], ["lech", "lech"])
	kq = _ghi(lo)
	la("không ghi nhận hồ sơ nào", [x["ok"] for x in kq["ket_qua"]], [0, 0])
	for _hd, h in cap:
		la("%s giữ Đã duyệt" % h.name, frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_DUYET)
		la("%s không có bút toán" % h.name, hs._but_toan_cua_ho_so(h.name), [])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


# ---- tệp kết quả lô tải từ BIZ MBBank (anh Việt 16/12/2026) -----------------


def _pdf_gia(khoa):
	"""Một tệp PDF thật (trang trắng) mang khoá riêng, để Frappe nhận như PDF.
	Chữ của tệp do ca cấp qua bản giả _chu_pdf (bench không dựng được PDF có chữ)."""
	import io

	from pypdf import PdfWriter

	w = PdfWriter()
	w.add_blank_page(width=200, height=200)
	w.add_metadata({"/Title": khoa})
	b = io.BytesIO()
	w.write(b)
	return b.getvalue()


def _khoa_pdf(b):
	"""Tiêu đề (khoá riêng của ca) ghi trong tệp PDF giả."""
	import io

	from pypdf import PdfReader

	try:
		return str((PdfReader(io.BytesIO(b)).metadata or {}).get("/Title") or "")
	except Exception:
		return ""


def _tep_gia(ten, b):
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "content": b, "is_private": 1})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	_DA_TAO.append(("File", f.name))
	return f.name


def _ref_gia():
	"""Số tham chiếu lô giả 18 chữ số, riêng cho từng ca."""
	import random

	return "2026121699%08d" % random.randint(0, 10 ** 8 - 1)


def _app_mb(ten):
	_a, ngay, so = ten.split("-")
	return "VAGABOND APP %s %s" % (ngay, so)


def _bang_chu(ref, dong):
	"""dong: [(ten hồ sơ, tiền, thành công, ft)]."""
	tong = sum(t for _h, t, _o, _f in dong)
	ra = ["THÔNG TIN CHI TIẾT GIAO DỊCH LÔ", "Detailed Statement of Bulk Transaction",
		" Số tham chiếu (Ref No.) %s" % ref, " (Total amount of bulk in number) {:,.2f}".format(tong),
		" (Corporate Maker user) NGUOI GIA Ngày khởi tạo (Date of creating",
		"transaction) %s 13:51:11  Tổng số tiền bằng chữ" % "-".join(reversed(today().split("-"))),
		" (The number of transactions in bulk) %d" % len(dong), " BÚT TOÁN", " (FT number)"]
	for i, (h, t, ok, ft) in enumerate(dong, 1):
		ra.append("%d 9990000%03d CONG TY GIA NGÂN HÀNG TMCP Á CHÂU {:,.2f} %s THANH TOAN HD%d".format(t) % (i, i, _app_mb(h), i))
		ra.append("0.00 Nhanh 247 %s FT%s" % ("Thành công Đã trừ tiền" if ok else "Không thành công Chưa trừ tiền", ft))
	return "\n".join(ra)


def _unc_chu(ref, h, t, ft):
	return "ỦY NHIỆM CHI\n(Payment Order)\n%s\n{:,.0f}\n0 VND\n%s THANH TOAN\n{:,.0f} VND\nFT%s".format(t, t) % (ref, _app_mb(h), ft)


def _nap(lo, tep, chu):
	"""Bấm Tải kết quả từ MB với các tệp của ca; _chu_pdf trả chữ theo tệp."""
	import json as _j

	# Frappe có thể viết lại tệp PDF lúc lưu File (gỡ mã nhúng), nên byte đọc
	# lại khác byte ca dựng. Tra chữ theo tiêu đề tệp (khoá riêng của ca).
	theo_khoa = {_khoa_pdf(b): c for b, c in chu.items()}
	with patch.object(lc, "_chu_pdf", lambda b: chu.get(b) or theo_khoa.get(_khoa_pdf(b), "")), patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.nap_ket_qua_mb(lo["ma"], _j.dumps(tep))


def _lo_da_xuat(ds):
	lo = _tao_lo(ds)
	frappe.db.set_value(lc.DT, lo["ma"], {"xuat_ban": lo["ban"], "trang_thai": lc.TT_DA_XUAT}, update_modified=False)
	return lo


@ca("v848 lô chi (anh Việt 16/12): tải bảng kết quả lô và zip UNC lẻ từ MB: máy đính đúng UNC vào từng hồ sơ, lưu trạng thái lệnh; dòng gộp mang số tham chiếu lô; ghi nhận đủ, bấm lại không đính thêm")
def _nap_mb():
	import io
	import zipfile

	from vagabond.tra_tien_app import dem_unc, ds_unc_tho

	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1340000, 2495000]
	cap = [_ho_so_chung(tk_ba, t, unc=False) for t in tien]
	lo = _lo_da_xuat([h.name for _hd, h in cap])
	ref = _ref_gia()
	ft = ["2635%010d" % (i + 1) for i in range(2)]
	chu = {}
	bang = _pdf_gia("bang-" + lo["ma"])
	chu[bang] = _bang_chu(ref, [(h.name, t, True, f) for (_hd, h), t, f in zip(cap, tien, ft)])
	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as zz:
		for (_hd, h), t, f in zip(cap, tien, ft):
			b = _pdf_gia("unc-" + h.name)
			chu[b] = _unc_chu(ref, h.name, t, f)
			zz.writestr("99990001_FT%s.pdf" % f, b)
	# v1180: chọn kèm bảng của lô khác, đọc sau bảng đúng: vẫn giữ bảng đúng, báo tệp nhầm.
	nham = _pdf_gia("nham-" + lo["ma"])
	chu[nham] = _bang_chu(_ref_gia(), [("APP-200101-%s" % ref[-6:], 5000, True, "26359999999999")])
	tep_nham = _tep_gia("Ket qua lo khac - gia.pdf", nham)
	tep = [_tep_gia("Ket qua giao dich - gia.pdf", bang), _tep_gia("unc-gia.zip", z.getvalue()), tep_nham]
	man = _nap(lo, tep, chu)
	la("báo đúng một tệp nhầm", (len(man["nap"]["bo_tep"]), "lo khac" in man["nap"]["bo_tep"][0]), (1, True))
	la("tệp nhầm không gắn vào lô", frappe.db.get_value("File", tep_nham, "attached_to_name") or "", "")
	la("đọc đủ lệnh thành công", (man["nap"]["co_bang"], man["nap"]["khong_doc"], man["nap"]["thanh_cong"], man["nap"]["so_dong"], man["nap"]["unc_moi"]), (True, 0, 2, 2, 2))
	for (_hd, h), f in zip(cap, ft):
		ds = [x.file_name or "" for x in ds_unc_tho(h.name)]
		la("%s có đúng một UNC của MB" % h.name, (len(ds), all(x.startswith("UNC-MB-FT%s-" % f) for x in ds)), (1, True))
	kq = lc._kq_mb(frappe.get_doc(lc.DT, lo["ma"]))
	la("lô lưu tham chiếu, ngày tạo lệnh và lệnh thành công", (kq["ref"], kq["ngay_tao"], sorted(kq["thanh_cong"])),
		(ref, today(), sorted(h.name for _hd, h in cap)))
	dung("lô không lưu số tài khoản người nhận", "9990000001" not in frappe.db.get_value(lc.DT, lo["ma"], "ket_qua_mb"))
	man2 = _nap(lo, [_tep_gia("unc-gia-2.zip", z.getvalue())], chu)
	la("tải lại zip không đính thêm", (man2["nap"]["unc_moi"], [dem_unc(h.name) for _hd, h in cap]), (0, [1, 1]))
	g = frappe.new_doc("Bank Transaction")
	g.date, g.bank_account, g.deposit, g.withdrawal = today(), tk_ba[1], 0, sum(tien)
	g.description = "CHUYEN TIEN THEO LO %s" % ref
	g.reference_number = "FT-KIEM852-%s" % frappe.generate_hash(length=5)
	_luu(g)
	g.submit()
	man3 = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("dòng gộp nhận theo số tham chiếu lô", (man3["gop"] or {}).get("ket_qua"), "khop")
	kq = _ghi(lo)
	la("ghi nhận đủ", sorted((x["ho_so"], x["ok"]) for x in kq["ket_qua"]), sorted((h.name, 1) for _hd, h in cap))
	_DA_TAO.extend((b["doctype"], b["name"]) for _hd, h in cap for b in hs._but_toan_cua_ho_so(h.name))
	for _hd, h in cap:
		la("%s ngày chi là ngày tạo lệnh MB" % h.name, str(frappe.db.get_value(DT, h.name, "ngay_thanh_toan")), today())
	g.reload()
	la("dòng gộp đối chiếu lõi đủ", g.status, "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v848 lô chi: MB báo một lệnh không thành công: lệnh đó không được gán tiền, không ghi sổ; lệnh thành công vẫn ghi nhận từ dòng gộp")
def _nap_mb_hong():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1350000, 2505000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _lo_da_xuat([h.name for _hd, h in cap])
	ref = _ref_gia()
	chu = {}
	bang = _pdf_gia("bang-hong-" + lo["ma"])
	chu[bang] = _bang_chu(ref, [(cap[0][1].name, tien[0], True, "2635%010d" % 11), (cap[1][1].name, tien[1], False, "2635%010d" % 12)])
	man = _nap(lo, [_tep_gia("Ket qua giao dich - hong.pdf", bang)], chu)
	la("một lệnh thành công", man["nap"]["thanh_cong"], 1)
	dung("báo lệnh hỏng", any(cap[1][1].name in x and "không thành công" in x for x in man["nap"]["loi"]))
	_dong_gop_gia(tk_ba[1], lo["ma"], tien[0], 1)
	man2 = lc._cho_man(frappe.get_doc(lc.DT, lo["ma"]))
	la("dòng gộp đúng tổng lệnh thành công", (man2["gop"] or {}).get("ket_qua"), "khop")
	la("màn: lệnh hỏng chưa thấy tiền ra", [d["sau_chi"] for d in man2["dong"]], ["khop", "chua"])
	kq = _ghi(lo)
	la("chỉ lệnh thành công được ghi nhận", [(x["ho_so"], x["ok"]) for x in kq["ket_qua"]], [(cap[0][1].name, 1), (cap[1][1].name, 0)])
	_DA_TAO.extend((b["doctype"], b["name"]) for _hd, h in cap for b in hs._but_toan_cua_ho_so(h.name))
	la("lệnh hỏng giữ Đã duyệt, không bút toán", (frappe.db.get_value(DT, cap[1][1].name, "trang_thai"),
		hs._but_toan_cua_ho_so(cap[1][1].name)), (hs.TT_DA_DUYET, []))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v861 lô chi (Codex #815): tải riêng zip UNC khi lô chưa có bảng kết quả MB thì từ chối, không đính tờ nào; tờ khác số tham chiếu lô cũng từ chối")
def _nap_unc_truoc_bang():
	import io
	import zipfile

	from vagabond.tra_tien_app import dem_unc

	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1360000]
	cap = [_ho_so_chung(tk_ba, t, unc=False) for t in tien]
	lo = _lo_da_xuat([h.name for _hd, h in cap])
	ref = _ref_gia()
	chu = {}
	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as zz:
		b = _pdf_gia("unc-truoc-" + cap[0][1].name)
		chu[b] = _unc_chu(ref, cap[0][1].name, tien[0], "2635%010d" % 21)
		zz.writestr("99990001_FT2635%010d.pdf" % 21, b)
	t1 = [_tep_gia("unc-truoc.zip", z.getvalue())]
	frappe.db.savepoint("ca852_unc")
	try:
		_nap(lo, t1, chu)
		dung("zip UNC khi chưa có bảng bị từ chối", False)
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="ca852_unc")
		dung("báo cần bảng kết quả lô", "bảng kết quả" in str(e))
	la("không đính tờ nào", dem_unc(cap[0][1].name), 0)
	bang = _pdf_gia("bang-khac-" + lo["ma"])
	chu[bang] = _bang_chu(_ref_gia(), [(cap[0][1].name, tien[0], True, "2635%010d" % 21)])
	t2 = [_tep_gia("Ket qua giao dich - khac.pdf", bang), _tep_gia("unc-truoc-2.zip", z.getvalue())]
	man = _nap(lo, t2, chu)
	la("bảng lưu, tờ UNC khác số tham chiếu không đính", (man["nap"]["thanh_cong"], man["nap"]["unc_moi"]), (1, 0))
	dung("báo tờ chưa có trên sao kê", any("số tham chiếu" in x for x in man["nap"]["bo_tep"]))
	la("vẫn không đính tờ nào", dem_unc(cap[0][1].name), 0)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1180 lô chi (kế toán báo 29/12): bảng kết quả hai đợt tải LẦN LƯỢT, giữ đủ lệnh cả hai; mỗi hồ sơ ghi đúng số vào đúng dòng của đợt nó")
def _nap_lan_luot():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1345000, 2496000, 7126000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	lo = _lo_da_xuat([h.name for _hd, h in cap])
	refs, chu, mong = [_ref_gia(), _ref_gia()], {}, [2, 3]
	for i, (ref, ds) in enumerate(zip(refs, ([0, 1], [2]))):
		b = _pdf_gia("bang-dot-%d-%s" % (i, lo["ma"]))
		chu[b] = _bang_chu(ref, [(cap[j][1].name, tien[j], True, "2635%010d" % (31 + j)) for j in ds])
		man = _nap(lo, [_tep_gia("Ket qua dot %d - gia.pdf" % (i + 1), b)], chu)
		la("tải đợt %d: số lệnh thành công cộng dồn" % (i + 1), man["nap"]["thanh_cong"], mong[i])
	kq = lc._kq_mb(frappe.get_doc(lc.DT, lo["ma"]))
	la("lưu đủ hai số tham chiếu", kq["refs"], refs)
	g1 = _dong_gop_gia(tk_ba[1], lo["ma"], tien[0] + tien[1], 2)
	g2 = _dong_gop_gia(tk_ba[1], lo["ma"] + " DOT 2", tien[2], 1)
	la("ghi nhận đủ", sorted((x["ho_so"], x["ok"]) for x in _ghi(lo)["ket_qua"]), sorted((h.name, 1) for _hd, h in cap))
	for (_hd, h), t, g in zip(cap, tien, (g1, g1, g2)):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		g.reload()
		la("%s đúng dòng, đúng số" % h.name, [float(r.allocated_amount) for r in g.payment_entries if r.payment_entry == bo[0]["name"]], [float(t)])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


def _bt_1180(ba, ma_lo, ref, tien, so_gd, ngay=None):
	g = frappe.new_doc("Bank Transaction")
	g.date, g.bank_account, g.deposit, g.withdrawal = ngay or today(), ba, 0, tien
	g.description = "VAGABOND TT Lo %s %s GD %s" % (ma_lo, so_gd, ref)
	g.reference_number = "FT-KIEM1180-%s" % frappe.generate_hash(length=5)
	_luu(g)
	g.submit()
	return g


def _zip_1180(ref, ds, chu):
	"""ds: [(hồ sơ, tiền, FT)]. Trả byte tệp zip UNC một lần chuyển."""
	import io
	import zipfile

	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as zz:
		for h, t, ft in ds:
			b = _pdf_gia("unc1180-%s-%s" % (ref, h))
			chu[b] = _unc_chu(ref, h, t, ft)
			zz.writestr("99990001_FT%s.pdf" % ft, b)
	return z.getvalue()


def _tha(tep, chu):
	import json as _j

	theo_khoa = {_khoa_pdf(b): c for b, c in chu.items()}
	with patch.object(lc, "_chu_pdf", lambda b: chu.get(b) or theo_khoa.get(_khoa_pdf(b), "")), patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.nap_tep_mb(_j.dumps(tep))


@ca("v1181 lô chi: thả zip UNC ở danh sách, KHÔNG có bảng kết quả: máy xếp đúng lô, đúng lần chuyển kể cả hai hồ sơ cùng số tiền; đủ đợt nào ghi được đợt đó, Nợ 331, Có đúng ngân hàng, đúng ngày sao kê; thả lại không đính thêm")
def _tha_tep():
	from frappe.utils import add_days
	from vagabond.tra_tien_app import dem_unc

	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	tien = [1346000, 1346000, 7127000]
	cap = [_ho_so_chung(tk_ba, t, unc=False) for t in tien]
	ten = [h.name for _hd, h in cap]
	lo = _lo_da_xuat(ten)
	r1, r2, chu = _ref_gia(), _ref_gia(), {}
	hom_qua = str(add_days(today(), -1))
	# Lô lập hôm qua, đợt một trừ tiền hôm qua: tiền không ra trước khi có lô.
	frappe.db.set_value(lc.DT, lo["ma"], "creation", hom_qua + " 08:00:00", update_modified=False)
	g1 = _bt_1180(tk_ba[1], lo["ma"], r1, tien[0], 1, hom_qua)
	g2 = _bt_1180(tk_ba[1], lo["ma"] + " DOT 2", r2, tien[1] + tien[2], 2)
	# Lô giả thứ hai, cũng đã trừ tiền và thiếu UNC: việc của lô này không được đọc sang nó.
	_hd_b, h_b = _ho_so_chung(tk_ba, 1349000, unc=False)
	lo_b = _lo_da_xuat([h_b.name])
	g_b = _bt_1180(tk_ba[1], lo_b["ma"], _ref_gia(), 1349000, 1)
	da_doc, sao_ke = set(), set()
	unc_goc, sk_goc = lc._unc_cua, lc._sao_ke_gop

	def thieu(ma=None, bt=None):
		def doc_sk(*a, **k):
			hang = sk_goc(*a, **k)
			sao_ke.update(h.name for h in hang)
			return hang

		with patch.object(lc, "_unc_cua", lambda h, l=None: (da_doc.add(h), unc_goc(h, l))[1]), patch.object(lc, "_sao_ke_gop", doc_sk):
			return [x["thieu"] for x in lc.viec_thieu_unc([ma or lo["ma"]], bt or [g1.name, g2.name])]

	la("nhắc thiếu ba tờ", thieu(), [3])
	la("chỉ đọc hồ sơ và sao kê của ca", (sorted(da_doc), sorted(sao_ke)), (sorted(ten), sorted([g1.name, g2.name])))
	la("hỏi lô kia thì ra lô kia", thieu(lo_b["ma"], [g_b.name]), [1])
	# Sao kê chỉ ghi số tham chiếu, không ghi mã lô: nhận ra khi lô đã lưu số đó (Codex #1182).
	g_r = _bt_1180(tk_ba[1], "", _ref_gia(), 1349000, 1)
	r_r = next(iter(lc.ref_trong(g_r.description)))
	la("chưa lưu số thì chưa biết của lô nào", thieu(lo_b["ma"], [g_r.name]), [])
	frappe.db.set_value(lc.DT, lo_b["ma"], "ket_qua_mb", frappe.as_json({"ref": r_r, "refs": [r_r]}), update_modified=False)
	la("đã lưu số thì nhắc", thieu(lo_b["ma"], [g_r.name]), [1])
	da_doc.clear()
	sao_ke.clear()
	z1 = _zip_1180(r1, [(ten[0], tien[0], "2635%010d" % 41)], chu)
	z2 = _zip_1180(r2, [(ten[1], tien[1], "2635%010d" % 42), (ten[2], tien[2], "2635%010d" % 43)], chu)
	kq = _tha([_tep_gia("unc-1180-2.zip", z2)], chu)
	la("xếp đúng lô", ([(x["ma"], x["ok"]) for x in kq["lo"]], kq["bo"]), ([(lo["ma"], 1)], []))
	la("UNC vào đúng hai hồ sơ đợt hai, còn thiếu một", ([dem_unc(x) for x in ten], thieu()), ([0, 1, 1], [1]))
	la("đợt hai ghi được, hồ sơ chưa có UNC thì không", [x["ok"] for x in _ghi(lo)["ket_qua"]], [0, 1, 1])
	_tha([_tep_gia("unc-1180-1.zip", z1)], chu)
	_tha([_tep_gia("unc-1180-1b.zip", z1)], chu)
	la("đủ UNC, thả lại không đính thêm, hết nhắc", ([dem_unc(x) for x in ten], thieu()), ([1, 1, 1], []))
	la("vẫn không đọc sang lô kia", (sorted(da_doc), sorted(sao_ke)), (sorted(ten), sorted([g1.name, g2.name])))
	la("ghi nốt", [x["ok"] for x in _ghi(lo)["ket_qua"]], [1, 1, 1])
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	for (hd, h), t, g, ngay in zip(cap, tien, (g1, g2, g2), (hom_qua, today(), today())):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		g.reload()
		la("%s đúng dòng sao kê, đúng số" % h.name, [float(r.allocated_amount) for r in g.payment_entries if r.payment_entry == bo[0]["name"]], [float(t)])
		la("%s ngày chi theo sao kê" % h.name, str(frappe.db.get_value(DT, h.name, "ngay_thanh_toan")), str(ngay))
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0}, fields=["account", "debit", "credit", "party"])
		la("%s Nợ 331" % h.name, [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0], [(hd.credit_to, float(t), hd.supplier)])
		la("%s Có đúng ngân hàng" % h.name, [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(t))])
	la("hai dòng sao kê đối chiếu đủ", [g1.status, g2.status], ["Reconciled"] * 2)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1181 lô chi: UNC cũ của lô đã huỷ không vào lô mới dù trùng mã hồ sơ và số tiền; số tham chiếu chưa lên sao kê thì không đính, không lưu gì")
def _unc_lo_huy():
	from vagabond.tra_tien_app import dem_unc

	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	_hd, h = _ho_so_chung(tk_ba, 1347000, unc=False)
	cu = _lo_da_xuat([h.name])
	frappe.db.set_value(lc.DT, cu["ma"], "trang_thai", lc.TT_HUY, update_modified=False)
	moi = _lo_da_xuat([h.name])
	r_cu, r_la, chu = _ref_gia(), _ref_gia(), {}
	_bt_1180(tk_ba[1], cu["ma"], r_cu, 1347000, 1)
	kq = _tha([_tep_gia("unc-1180-cu.zip", _zip_1180(r_cu, [(h.name, 1347000, "2635%010d" % 51)], chu))], chu)
	la("về lô cũ, bị từ chối vì đã huỷ", [(x["ma"], x["ok"]) for x in kq["lo"]], [(cu["ma"], 0)])
	frappe.db.savepoint("ca1180")
	try:
		_nap(moi, [_tep_gia("unc-1180-la.zip", _zip_1180(r_la, [(h.name, 1347000, "2635%010d" % 52)], chu))], chu)
		dung("số chưa có trên sao kê bị từ chối", False)
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="ca1180")
		dung("nói chưa có tiền ra trên sao kê", "chưa có tiền ra trên sao kê" in str(e))
	la("không tờ nào vào hồ sơ, lô mới không lưu gì", (dem_unc(h.name), frappe.db.get_value(lc.DT, moi["ma"], "ket_qua_mb") or ""), (0, ""))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
