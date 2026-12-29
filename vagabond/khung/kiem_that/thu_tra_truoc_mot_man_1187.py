"""v1187: phiếu trả trước nhà cung cấp làm việc trên màn Hồ sơ thanh toán, trên ERPNext thật.

Cổng kế toán H10.5: các cửa mới KHÔNG ghi sổ. Bút toán vẫn chỉ sinh ở nút "Xác nhận đã
chuyển tiền" của kế toán, sau chữ ký giám đốc, có uỷ nhiệm chi và sao kê. Ca chứng minh:
  - đính uỷ nhiệm chi trước khi giám đốc duyệt: phiếu đứng yên ở bước cũ, không bút toán;
  - đổi tài khoản chi rồi mới ghi sổ: Nợ phải trả đúng nhà cung cấp, Có ĐÚNG tài khoản mới;
  - đổi tài khoản nhận sau khi đã duyệt chi: phải ký lại mới ghi sổ được;
  - người duyệt nhìn bản cũ thì không ký được vào tài khoản mới; phiếu trong lô thì chặn đổi.

Cách ly như thu_lo_chi_tra_truoc_1020: mọi chứng từ là của ca.
"""
import frappe
from unittest.mock import patch

from frappe.utils import flt, today

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond import phieu_tra_truoc_app as ptt
from vagabond import tra_tien_app as tta
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_816 import _tao_lo
from vagabond.khung.kiem_that.thu_lo_chi_848 import _pdf_gia
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _duyet, _kiem_so_cai, _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _luu, _ngan_hang_gia


def _loi(ham):
	diem = "tra_truoc_1187"
	frappe.db.savepoint(diem)
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point=diem)
		return str(e) or type(e).__name__
	return ""


def _tep():
	khoa = "UNC1187" + frappe.generate_hash(length=8)
	return _luu(frappe.get_doc({"doctype": "File", "file_name": khoa + ".pdf", "is_private": 1, "content": _pdf_gia(khoa)})).name


def _dinh(ten):
	return tta.dinh_unc(ten, frappe.as_json([{"ma": _tep()}]))


def _tk_ncc(ncc):
	return _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 1187 " + frappe.generate_hash(length=8),
		"bank": frappe.db.get_value("Bank Account", {"party": ncc}, "bank"), "party_type": "Supplier", "party": ncc,
		"bank_account_no": "186" + frappe.generate_hash(length=9)})).name


def _tien_ra(pe, ba, tien):
	g = _luu(frappe.get_doc({"doctype": "Bank Transaction", "date": today(), "bank_account": ba, "deposit": 0, "withdrawal": tien,
		"description": "APP CK %s KIEM 1187" % pe.name, "reference_number": "FT-KIEM1187-" + frappe.generate_hash(length=5)}))
	g.submit()
	return g


def _o(ten, *o):
	r = frappe.db.get_value(PE, ten, list(o))
	return tuple(r) if isinstance(r, (list, tuple)) else (r,)  # một ô thì Frappe trả thẳng giá trị


def _bam(ten, nut, dau=None):
	return ptt.duyet(ten, nut, dau or hs.chi_tiet(ten)["ho_so"]["dau"])


@ca("v1187 đính uỷ nhiệm chi trước khi giám đốc duyệt: không đổi bước, không ghi sổ; giám đốc duyệt, kế toán xác nhận thì ghi đúng Nợ/Có, không phải đính lại")
def _unc_truoc():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1730000)
		d = hs.chi_tiet(pe.name)
		h = d["ho_so"]
		la("màn đọc phiếu như hồ sơ", (h["la_phieu_chi"], h["loai"], h["trang_thai"], flt(h["tong_tien"]), h["don_mua"]),
			(1, "Tra truoc", "Cho giam doc", 1730000.0, [po.name]))
		dung("có nơi nhận và nguồn chi", h["stk_nhan"] and h["nguon_chi"]["ma"] == tk_ba[1] and h["nguon_chi"]["doi_duoc"])
		la("dòng đơn mua", [(x["don_mua"], flt(x["tong_don"])) for x in d["dong"]], [(po.name, 3460000.0)])
		dung("đủ sáu ô chép vào ngân hàng", not hs.noi_dung_chuyen_khoan(pe.name)["thieu"])

		la("đính được một tờ", len(_dinh(pe.name)["tep"]), 1)
		la("phiếu vẫn chờ giám đốc", _o(pe.name, "workflow_state", "docstatus"), (dc.TT_CHO_GD, 0))
		la("chưa có bút toán", _so_cai(pe.name), [])
		t2 = _dinh(pe.name)["tep"]
		la("đính tờ thứ hai giữ tờ đầu", len(t2), 2)
		la("gỡ tờ nhầm", len(tta.go_unc(pe.name, t2[0]["file"])["tep"]), 1)
		dung("tệp gỡ ra không bị xoá", frappe.db.exists("File", t2[0]["file"]))

		_bam(pe.name, "Duyệt chi")
		la("đã duyệt chi, chưa ghi sổ", (_o(pe.name, "workflow_state", "docstatus"), _so_cai(pe.name)), ((dc.TT_DA_DUYET_CHI, 0), []))
		_tien_ra(pe, tk_ba[1], 1730000)
		dc.xac_nhan_da_chuyen(pe.name)
		pe.reload()
		la("ghi sổ bằng tờ đã đính từ trước", (pe.docstatus, pe.workflow_state), (1, dc.TT_DA_GHI_SO))
		_kiem_so_cai(po, pe, tk_ba[0], 1730000)
		dung("đã ghi sổ thì không gỡ uỷ nhiệm chi", "đã ghi sổ" in _loi(lambda: tta.go_unc(pe.name, t2[1]["file"])))
		so = len(_so_cai(pe.name))
		la("vẫn đính bổ sung được", len(_dinh(pe.name)["tep"]), 2)
		la("không thêm bút toán", len(_so_cai(pe.name)), so)
		la("màn báo đã trả", hs.chi_tiet(pe.name)["ho_so"]["trang_thai"], "Da thanh toan")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1187 đổi tài khoản chi của phiếu trả trước: ghi sổ thì Có đúng tài khoản mới, tài khoản cũ không bị trừ; tiền đã ra từ tài khoản khác thì không cho chọn sai")
def _doi_tk_chi():
	truoc = _dem_that()
	with _workflow():
		cu, moi = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
		po, pe = _phieu(cu, 1840000)
		_bam(pe.name, "Duyệt chi")
		dung("danh sách có tài khoản mới", moi[1] in [x["ma"] for x in hs.ds_tk_chi(pe.name)["tk"]])
		nhan = frappe.db.get_value("Bank Account", {"party": po.supplier}, "name")
		dung("tài khoản của nhà cung cấp không chọn được", _loi(lambda: hs.chon_tk_chi(pe.name, nhan)))
		hs.chon_tk_chi(pe.name, moi[1])
		la("đổi cả sổ cái lẫn ngân hàng, giữ bước và chữ ký", _o(pe.name, "paid_from", "bank_account", "workflow_state", "docstatus"),
			(moi[0], moi[1], dc.TT_DA_DUYET_CHI, 0))
		la("số tiền, đơn mua giữ nguyên", (flt(frappe.db.get_value(PE, pe.name, "paid_amount")), hs.chi_tiet(pe.name)["ho_so"]["don_mua"]),
			(1840000.0, [po.name]))
		la("đổi xong chưa ghi sổ", _so_cai(pe.name), [])
		_dinh(pe.name)
		_tien_ra(pe, moi[1], 1840000)
		dung("sao kê nói tài khoản mới thì không đổi ngược được", "Sao kê" in _loi(lambda: hs.chon_tk_chi(pe.name, cu[1])))
		dc.xac_nhan_da_chuyen(pe.name)
		pe.reload()
		la("đã ghi sổ", pe.docstatus, 1)
		_kiem_so_cai(po, pe, moi[0], 1840000)
		la("tài khoản cũ không bị trừ", frappe.db.count("GL Entry", {"account": cu[0]}), 0)
		dung("ghi sổ rồi thì không đổi", "đã ghi sổ" in _loi(lambda: hs.chon_tk_chi(pe.name, cu[1])))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1187 đổi tài khoản nhận: đã duyệt chi thì về Chờ giám đốc duyệt, mất chữ ký cũ, chưa ký lại thì không ghi sổ; bấm duyệt trên bản cũ bị chặn")
def _doi_tk_nhan():
	truoc = _dem_that()
	with _workflow(), patch.object(dc, "_bao_app_cho_gd", lambda *a, **k: None):
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1950000)
		hai, ba = _tk_ncc(po.supplier), _tk_ncc(po.supplier)
		dau_cu = hs.chi_tiet(pe.name)["ho_so"]["dau"]
		la("chưa duyệt thì đổi không phải ký lại", hs.doi_tk_nhan(pe.name, hai)["ky_lai"], 0)
		dung("giám đốc đang nhìn bản cũ: không ký được", "vừa đổi" in _loi(lambda: _bam(pe.name, "Duyệt chi", dau_cu)))
		la("phiếu vẫn chờ giám đốc", _o(pe.name, "workflow_state"), (dc.TT_CHO_GD,))
		_bam(pe.name, "Duyệt chi")
		gd = lambda: next(x["xong"] for x in hs.chi_tiet(pe.name)["ho_so"]["chuoi"] if x["ma"] == "gd")
		la("có chữ ký giám đốc", gd(), 1)
		dung("tài khoản của nhà khác không chọn được", _loi(lambda: hs.doi_tk_nhan(pe.name, tk_ba[1])))
		la("đổi sau khi duyệt: phải ký lại", hs.doi_tk_nhan(pe.name, ba)["ky_lai"], 1)
		la("về Chờ giám đốc duyệt, đúng tài khoản mới", _o(pe.name, "workflow_state", "party_bank_account", "docstatus"), (dc.TT_CHO_GD, ba, 0))
		la("chữ ký cũ không còn", gd(), 0)
		_dinh(pe.name)
		_tien_ra(pe, tk_ba[1], 1950000)
		dung("đủ chứng từ, đủ tiền mà chưa ký lại thì không ghi sổ", _loi(lambda: dc.xac_nhan_da_chuyen(pe.name)))
		la("không có bút toán", _so_cai(pe.name), [])
		_bam(pe.name, "Duyệt chi")
		la("ký lại xong", gd(), 1)
		pe.reload()
		la("v1198: ký lại khi đã đủ chứng từ và tiền thì máy ghi sổ luôn", pe.docstatus, 1)
		_kiem_so_cai(po, pe, tk_ba[0], 1950000)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1187 phiếu đang trong lô chi: không đổi được tài khoản nhận, tài khoản chi; giám đốc duyệt lô vẫn đi đúng đường")
def _trong_lo():
	truoc = _dem_that()
	with _workflow():
		tk_ba, khac = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1210000)
		moi = _tk_ncc(po.supplier)
		lo = _tao_lo([pe.name])
		la("màn biết phiếu ở lô nào", hs.chi_tiet(pe.name)["ho_so"]["lo"], lo["ma"])
		dung("chặn đổi tài khoản nhận", lo["ma"] in _loi(lambda: hs.doi_tk_nhan(pe.name, moi)))
		dung("chặn đổi tài khoản chi", lo["ma"] in _loi(lambda: hs.chon_tk_chi(pe.name, khac[1])))
		la("đính uỷ nhiệm chi vẫn được", len(_dinh(pe.name)["tep"]), 1)
		_duyet(lo)
		la("duyệt lô: phiếu chờ chuyển tiền, chưa ghi sổ", (_o(pe.name, "workflow_state", "docstatus"), _so_cai(pe.name)), ((dc.TT_DA_DUYET_CHI, 0), []))
		la("lô giữ nguyên phiếu", [x.ho_so for x in frappe.get_doc(lc.DT, lo["ma"]).dong], [pe.name])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
