"""v1398 máy tự ghi sổ mỗi sáng khoản giám đốc đã duyệt chi, trên ERPNext thật.

Cổng kế toán H10.5. Chính sách tự động: anh Việt chọn "Chỉ khoản anh đã duyệt chi" trên thẻ 02/01/2027 10:12.
Ca chứng minh: sao kê về SAU lúc duyệt và lúc đính uỷ nhiệm chi thì lượt sáng ghi đúng Nợ/Có, đúng số, một lần;
thiếu chữ ký giám đốc, bút toán từng bị huỷ, tiền ra trước 2027, lệch tiền, thiếu uỷ nhiệm chi thì KHÔNG ghi.

Cách ly (#592): mọi lượt gọi `chay` truyền đúng danh sách mã của ca; nhà cung cấp, ngân hàng, sao kê là giả."""
import json

import frappe
from frappe.utils import flt, today
from unittest.mock import patch

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond import may_ghi_khoan_duyet as M
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_816 import _so_cai, _tao_lo
from vagabond.khung.kiem_that.thu_lo_chi_848 import _dong_gop_gia
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _kiem_so_cai, _phieu, _workflow
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import _so_cai as _gl_phieu
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam, _dinh, _tien_ra
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import DT, _cho_giam_doc, _dem_that, _duyet, _ngan_hang_gia


def _chay(hsl=(), phieu=(), lo=()):
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		return M.chay(list(hsl), list(phieu), list(lo))


def _vet(ten, chu, dt=DT):
	return frappe.get_all("Comment", filters={"reference_doctype": dt, "reference_name": ten, "content": ["like", "%" + chu + "%"]}, pluck="content")


def _da_duyet(tien, tk_ba=None, unc=True, **k):
	"""Hồ sơ giám đốc đã ký, sao kê CHƯA về lúc ký. Trả thêm hàm cho sao kê về."""
	hd, h, g = _cho_giam_doc(tien, unc=unc, tk_ba=tk_ba, **k)
	frappe.db.set_value("Bank Transaction", g.name, {"description": "chưa về", "docstatus": 0}, update_modified=False)
	kq, bo = _duyet(h)
	la("lúc duyệt chưa ghi được", (kq["tu_ghi_nhan"]["ok"], bo), (0, []))

	def ve(noi_dung=None):
		frappe.db.set_value("Bank Transaction", g.name, {"description": noi_dung or "CK %s KIEM 1397" % h.name, "docstatus": 1}, update_modified=False)
		g.reload()
	return hd, h, g, ve


@ca("v1398 sao kê về sau khi giám đốc duyệt: lượt sáng ghi Nợ 331 đúng hoá đơn, Có đúng ngân hàng, đủ tiền, một lần; chạy lại không ghi thêm")
def _ve_sau():
	truoc = _dem_that()
	hd, h, g, ve = _da_duyet(3170000)
	la("sao kê chưa về: im", (_chay([h.name]), _vet(h.name, "lượt buổi sáng")), ({"rieng": 0, "lo": 0}, []))
	ve()
	la("ghi một khoản", _chay([h.name]), {"rieng": 1, "lo": 0})
	la("Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	_so_cai(h, g, hd, 3170000, "lượt sáng")
	la("dòng thời gian nói máy ghi", len(_vet(h.name, "Financier Kiểm Kế")), 1)
	la("chạy lại", (_chay([h.name]), len(hs._but_toan_cua_ho_so(h.name))), ({"rieng": 0, "lo": 0}, 1))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1398 cổng chặn: chưa có chữ ký giám đốc, bút toán từng bị huỷ, tiền ra trước 2027, lệch tiền, thiếu uỷ nhiệm chi thì KHÔNG ghi sổ và không ghi vết mỗi sáng")
def _chan():
	truoc = _dem_that()

	def khong(ten, h):
		la("%s: không ghi" % ten, _chay([h.name]), {"rieng": 0, "lo": 0})
		la("%s: giữ Đã duyệt, không bút toán, không vết" % ten, (frappe.db.get_value(DT, h.name, "trang_thai"),
			hs._but_toan_cua_ho_so(h.name), _vet(h.name, "lượt buổi sáng")), (hs.TT_DA_DUYET, [], []))

	_hd, h, _g, ve = _da_duyet(1110000)
	ve()
	frappe.db.set_value(DT, h.name, "gd_boi", "", update_modified=False)
	khong("Duyệt chi trước chỉ qua kế toán", h)
	frappe.db.set_value(DT, h.name, "gd_boi", "gd-thu@example.com", update_modified=False)
	frappe.db.set_value("Bank Transaction", _g.name, "date", "2026-12-31", update_modified=False)
	khong("tiền ra năm trước", h)
	frappe.db.set_value("Bank Transaction", _g.name, "date", today(), update_modified=False)
	la("đủ cả thì ghi", _chay([h.name])["rieng"], 1)
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)

	# Kế toán huỷ bút toán rồi mở lại hồ sơ: máy không ghi lại thứ người vừa gỡ.
	frappe.db.set_value("Payment Entry", bo[0]["name"], "docstatus", 2, update_modified=False)
	frappe.db.set_value(DT, h.name, "trang_thai", hs.TT_DA_DUYET, update_modified=False)
	la("bút toán từng bị huỷ: không ghi lại", (_chay([h.name]), hs._but_toan_cua_ho_so(h.name)), ({"rieng": 0, "lo": 0}, []))

	_hd, h, _g, ve = _da_duyet(1120000, tien_sao_ke=1119000)
	ve()
	khong("lệch tiền", h)
	_hd, h, _g, ve = _da_duyet(1130000, unc=False)
	ve()
	khong("thiếu uỷ nhiệm chi", h)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1398 ghi sổ bị ERPNext từ chối: lùi sạch, lý do ghi lên hồ sơ đúng một lần dù chạy nhiều sáng, khoản sau vẫn được ghi")
def _hong():
	truoc = _dem_that()
	_hd, h, _g, ve = _da_duyet(1210000)
	ve()
	hd2, h2, g2, ve2 = _da_duyet(1220000)
	ve2()
	goc = hs._tao_but_toan

	def tao(doc, *a, **k):
		if doc.name == h.name:
			frappe.throw("Kỳ kế toán đã khoá <b>trong ca kiểm</b>")
		return goc(doc, *a, **k)

	with patch.object(hs, "_tao_but_toan", tao):
		la("khoản hỏng không chặn khoản sau", _chay([h.name, h2.name]), {"rieng": 1, "lo": 0})
		_chay([h.name])
		_chay([h.name])
	la("khoản hỏng giữ nguyên", (frappe.db.get_value(DT, h.name, "trang_thai"), hs._but_toan_cua_ho_so(h.name)), (hs.TT_DA_DUYET, []))
	la("lý do ghi một lần", len(_vet(h.name, "Kỳ kế toán đã khoá")), 1)
	_so_cai(h2, g2, hd2, 1220000, "khoản sau")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1398 lô chi trừ một dòng gộp: lượt sáng ghi đúng phần của hồ sơ đã ký, hồ sơ chưa ký để nguyên; ký xong thì sáng sau ghi nốt và đóng lô")
def _lo():
	truoc = _dem_that()
	tk_ba = _ngan_hang_gia(cong_ty())
	hd, h, g1, _ve = _da_duyet(1310000, tk_ba)
	hd2, h2, g2 = _cho_giam_doc(2440000, tk_ba=tk_ba)
	for g in (g1, g2):
		frappe.db.set_value("Bank Transaction", g.name, {"description": "không dùng", "docstatus": 2}, update_modified=False)
	lo = _tao_lo([h.name, h2.name])["ma"]
	la("dòng gộp chưa về", _chay([h.name, h2.name], lo=[lo]), {"rieng": 0, "lo": 0})
	gop = _dong_gop_gia(tk_ba[1], lo, 3750000, 2)
	frappe.db.set_value(lc.DT, lo, "ket_qua_mb", json.dumps({"ngay_tao": "2026-12-31"}), update_modified=False)
	la("lệnh MB tạo năm trước, sao kê năm nay: không ghi lùi sổ", (_chay([h.name, h2.name], lo=[lo]), hs._but_toan_cua_ho_so(h.name)), ({"rieng": 0, "lo": 0}, []))
	frappe.db.set_value(lc.DT, lo, "ket_qua_mb", "", update_modified=False)
	la("chỉ hồ sơ đã ký", _chay([h.name, h2.name], lo=[lo]), {"rieng": 0, "lo": 1})
	la("hồ sơ chưa ký để nguyên", (frappe.db.get_value(DT, h2.name, "trang_thai"), hs._but_toan_cua_ho_so(h2.name)), (hs.TT_CHO_GD, []))
	dung("lô chưa đóng", frappe.db.get_value(lc.DT, lo, "trang_thai") != lc.TT_XONG)
	_duyet(h2)
	la("sáng sau ghi nốt", _chay([h.name, h2.name], lo=[lo]), {"rieng": 0, "lo": 1})
	tk_nh = frappe.db.get_value("Bank Account", tk_ba[1], "account")
	for x, d, t in ((h, hd, 1310000), (h2, hd2, 2440000)):
		bo = hs._but_toan_cua_ho_so(x.name)
		_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
		la("một bút toán", len(bo), 1)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("Nợ 331 đúng hoá đơn, đúng số", [(r.account, flt(r.debit), r.party) for r in gl if flt(r.debit) > 0], [(d.credit_to, flt(t), d.supplier)])
		la("Có đúng ngân hàng, đúng phần của hồ sơ", [(r.account, flt(r.credit)) for r in gl if flt(r.credit) > 0], [(tk_nh, flt(t))])
		dung("dòng thời gian nói máy ghi", _vet(x.name, "Financier Kiểm Kế tự ghi nhận"))
	gop.reload()
	la("dòng gộp nối đủ", (gop.status, flt(gop.unallocated_amount)), ("Reconciled", 0.0))
	la("lô đóng, chạy lại không thêm", (frappe.db.get_value(lc.DT, lo, "trang_thai"), _chay([h.name, h2.name], lo=[lo])), (lc.TT_XONG, {"rieng": 0, "lo": 0}))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1398 phiếu trả trước: sao kê về sau thì lượt sáng ghi đúng Nợ/Có; phiếu trong lô trừ gộp cũng ghi đúng phần; không nối được sao kê thì lùi cả bút toán")
def _tra_truoc():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1420000)
		_bam(pe.name, "Duyệt chi")
		_dinh(pe.name)
		la("sao kê chưa về", (_chay(phieu=[pe.name]), _gl_phieu(pe.name)), ({"rieng": 0, "lo": 0}, []))
		_tien_ra(pe, tk_ba[1], 1420000)
		la("sao kê về", _chay(phieu=[pe.name]), {"rieng": 1, "lo": 0})
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 1420000)
		la("chạy lại", _chay(phieu=[pe.name]), {"rieng": 0, "lo": 0})

		po, pe = _phieu(tk_ba, 1510000)
		lo = _tao_lo([pe.name])["ma"]
		_bam(pe.name, "Duyệt chi")
		_dinh(pe.name)
		_dong_gop_gia(tk_ba[1], lo, 1510000, 1)
		with patch.object(dc, "noi_sao_ke", return_value="dòng vừa bị người khác dùng"):
			la("không nối được: không ghi", _chay(phieu=[pe.name], lo=[lo]), {"rieng": 0, "lo": 0})
		la("lùi cả bút toán", (_gl_phieu(pe.name), frappe.db.get_value(PE, pe.name, ["workflow_state", "docstatus"])), ([], (dc.TT_DA_DUYET_CHI, 0)))
		la("lô ghi đúng phần", _chay(phieu=[pe.name], lo=[lo]), {"rieng": 0, "lo": 1})
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 1510000)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
