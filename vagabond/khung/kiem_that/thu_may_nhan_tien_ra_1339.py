"""v1339 trên ERPNext thật: máy tự nhận thêm khoản tiền ra (anh Việt 01/01/2027).

Cổng kế toán (H10.5). Đối chiếu dòng sao kê nguồn tới số tiền, chiều Nợ/Có, đúng tài khoản, đúng nhà cung cấp:
  - phí ngân hàng (tham chiếu CHG): Nợ 331 ngân hàng, cấn đúng hoá đơn / Có ngân hàng; phí thẻ Visa cũng vậy;
  - tiền ra đúng số còn nợ của một hoá đơn mua: Nợ 331 đúng hoá đơn / Có ngân hàng, hoá đơn hết nợ;
  - bút toán ghi tay chưa gắn sao kê: chỉ gắn, không thêm bút toán, sổ cái giữ nguyên;
  - Meta tháng đã hết: lịch chỉ lập NHÁP, sổ cái không có dòng nào; kế toán ghi sổ thì phí vào 331 ngân hàng.
Thao tác duyệt: người có quyền ghi sổ bấm Duyệt (hay Ghi sổ bút toán). Lịch hằng ngày không ghi sổ.

Không đọc, không sửa bản ghi thật (luật bench #592): mọi tài khoản, dòng sao kê, nhà cung cấp, hoá đơn là đồ GIẢ
của riêng ca; hoá đơn mua còn nợ chỉ đọc trong tên của ca."""
import json
import unittest.mock as um

import frappe
from frappe.utils import flt, today

from vagabond import but_toan_nhap as BN
from vagabond import but_toan_sao_ke as bsk
from vagabond import chi_phi_meta as M
from vagabond import may_soan_sao_ke as S
from vagabond import sao_ke_duyet as skd
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_chi_phi_674 import _cach_ly, _tk
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua
from vagabond.khung.kiem_that.thu_lo_chi_848 import _ho_so_chung
from vagabond.khung.kiem_that.thu_may_soan_sao_ke_1230 import _man, _Nguon, _the
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _but_toan, _doi_chieu_khac, _hai_tk, _nem, _sao_ke, _so_cai
from vagabond.khung.kiem_that.thu_sao_ke_duyet_728 import _gan, _tk_cho
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _ncc_gia, _ngan_hang_gia


def _nguon_hd(ten):
	that = S._hoa_don_mua
	return um.patch.object(S, "_hoa_don_mua", lambda cty, tien: that(cty, tien, trong=ten))


def _phi(a, tien, ref=""):
	g = _sao_ke(a, ra=tien, noi_dung="BankAPINotify")
	frappe.db.set_value("Bank Transaction", g.name, "reference_number", ref or "CHG26001" + frappe.generate_hash(length=5).upper(), update_modified=False)
	return frappe.get_doc("Bank Transaction", g.name)


def _gl(ma):
	return sorted((r.account, flt(r.debit), flt(r.credit), r.party or "") for r in frappe.get_all("GL Entry",
		filters={"voucher_type": "Journal Entry", "voucher_no": ma, "is_cancelled": 0}, fields=["account", "debit", "credit", "party"]))


def _duyet(g):
	kq = skd.duyet_doi_tac(g.name)
	_DA_TAO.append(("Journal Entry", kq["ma"]))
	return kq


def _so_je(*ds):
	return frappe.db.count("Journal Entry", {"cheque_no": ["in", [g.name for g in ds]]})


def _ghi_tay_phi(a, tk, ncc, tien):
	"""Kế toán ghi tay khoản phí đầu tiên: Nợ 331 ngân hàng / Có tài khoản, rồi gắn sao kê."""
	g = _phi(a, tien)
	je = frappe.get_doc({"doctype": "Journal Entry", "voucher_type": "Journal Entry", "company": cong_ty(), "posting_date": today(),
		"user_remark": "Phí ngân hàng ghi tay KIEM THAT 1339", "accounts": [
			{"account": tk, "party_type": "Supplier", "party": ncc, "debit_in_account_currency": tien},
			{"account": a.account, "credit_in_account_currency": tien}]})
	je.insert(ignore_permissions=True)
	_DA_TAO.append((je.doctype, je.name))
	je.submit()
	bsk.gan(je.name, a.account, json.dumps([{"name": g.name, "phan_bo": tien}]))
	return g


@ca("v1339 bench phí ngân hàng: chưa từng ghi thì chỉ nói việc; kế toán ghi một lần thì lần sau máy soạn Nợ 331 ngân hàng cấn đúng hoá đơn / Có ngân hàng; phí thẻ Visa cũng vào 331; không quyền, kỳ khoá sổ thì không ghi; bấm lại không ghi đôi")
def _phi_ngan_hang():
	a, b = _hai_tk()
	nh = _ncc_gia()
	hd = _hoa_don_mua(300000, ncc=nh)
	with _Nguon([a], [a, b]), um.patch.object(S, "_tk_phi", lambda cty: _tk_cho(b.account)):
		g1 = _phi(a, 60000)
		r = _man(g1)
		dung("chưa biết ngân hàng: %s" % r["viec"], r["may_soan"] == 0 and "Nợ 331" in r["viec"])
		cu = _ghi_tay_phi(a, hd.credit_to, nh, 41000)
		khac = _doi_chieu_khac([cu.name, g1.name])
		r = _man(g1)
		la("màn: Nợ 331 ngân hàng, đúng hoá đơn, Có ngân hàng", (r.get("cach"), [(x["tk"], x["no"], x["co"], x.get("ncc") or "", x.get("hoa_don") or "") for x in r["soan"]]),
			("phi_nh", [(hd.credit_to, 60000, 0, nh, hd.name), (a.account, 0, 60000, "", "")]))
		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(g1.name), "không có quyền")
		with um.patch.object(BN, "chan_khoa_so", lambda *x, **k: frappe.throw("Kỳ này đã khoá sổ")):
			_nem("kỳ đã khoá", lambda: skd.duyet_doi_tac(g1.name), "khoá sổ")
		la("bị chặn: không ghi", (_so_je(g1), _gan(g1)), (0, (60000.0, [])))
		kq = _duyet(g1)
		la("sổ cái", _gl(kq["ma"]), sorted([(hd.credit_to, 60000.0, 0.0, nh), (a.account, 0.0, 60000.0, "")]))
		la("dòng sao kê gắn đủ, hoá đơn giảm nợ đúng số", (_gan(g1)[0], flt(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount"))), (0.0, 240000.0))
		la("bấm lại: bút toán cũ", (skd.duyet_doi_tac(g1.name).get("da_lam_roi"), _so_je(g1)), (1, 1))

		chinh = _sao_ke(a, ra=1000000, noi_dung=_the("800011", "600000000011", "PHAN MEM KIEM 1339"))
		phi = _sao_ke(a, ra=11000, noi_dung=_the("800011", "600000000011", "PHAN MEM KIEM 1339"))
		kq = _duyet(phi)
		la("phí thẻ: sổ cái Nợ 331 ngân hàng", _gl(kq["ma"]), sorted([(hd.credit_to, 11000.0, 0.0, nh), (a.account, 0.0, 11000.0, "")]))
		to = _phi(a, 500000)
		la("phí lớn hơn nợ của hoá đơn: không cấn, chờ hoá đơn", [x.get("hoa_don") or "" for x in _man(to)["soan"]], ["", ""])
		kq = _duyet(to)
		la("chưa có hoá đơn vẫn ghi đúng nhà cung cấp", _gl(kq["ma"]), sorted([(hd.credit_to, 500000.0, 0.0, nh), (a.account, 0.0, 500000.0, "")]))
		la("dòng ngoài ca giữ nguyên", _doi_chieu_khac([x.name for x in (cu, g1, chinh, phi, to)]), khac)


@ca("v1339 bench hoá đơn mua: duy nhất một tờ đúng số còn nợ thì ghi Nợ 331 đúng hoá đơn / Có ngân hàng, hết nợ; hai dòng sao kê cùng số chỉ dòng đầu ghi được; hai tờ cùng số, tờ nằm trong hồ sơ thanh toán thì không soạn")
def _hoa_don():
	a, b = _hai_tk()
	ncc = _ncc_gia()
	hd = _hoa_don_mua(2626000, ncc=ncc)
	ten = [hd.name]
	with _Nguon([a], [a, b]), _nguon_hd(ten):
		g, g2 = [_sao_ke(a, ra=2626000, noi_dung="S0000001 - Trace %d" % i) for i in (1, 2)]
		hd2 = _hoa_don_mua(2626000, ncc=_ncc_gia())
		ten.append(hd2.name)
		la("hai tờ cùng số: không đoán", _man(g)["may_soan"], 0)
		ten.remove(hd2.name)
		r = _man(g)
		la("màn", (r.get("cach"), r.get("hoa_don"), r["may_soan"]), ("hd_mua", hd.name, 1))
		kq = _duyet(g)
		la("sổ cái", _gl(kq["ma"]), sorted([(hd.credit_to, 2626000.0, 0.0, ncc), (a.account, 0.0, 2626000.0, "")]))
		la("hoá đơn hết nợ, sao kê gắn đủ", (flt(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), _gan(g)[0]), (0.0, 0.0))
		la("dòng thứ hai không còn hoá đơn để ghi", _man(g2)["may_soan"], 0)
		_nem("bấm dòng thứ hai", lambda: skd.duyet_doi_tac(g2.name), "")
		# Hai người bấm cùng lúc: người sau đã đọc hoá đơn trước khi người trước ghi.
		_nem("hoá đơn vừa được trả", lambda: S._khoa_hoa_don([{"hoa_don": hd.name, "no": 2626000}]), "vừa được trả")
		la("không ghi đôi", _so_je(g, g2), 1)

		tk, ba = _ngan_hang_gia(cong_ty())
		hd3, _h = _ho_so_chung((tk, ba), 1717000)
		ten.append(hd3.name)
		g3 = _sao_ke(a, ra=1717000, noi_dung="S0000003")
		la("hoá đơn nằm trong hồ sơ thanh toán: không soạn", _man(g3)["may_soan"], 0)


@ca("v1339 bench bút toán ghi tay chưa gắn: bấm Duyệt là gắn, không thêm bút toán, sổ cái giữ nguyên; hai dòng sao kê cùng số thì không đoán")
def _gan_san():
	a, b = _hai_tk()
	cp = _tk_cho(b.account)
	with _Nguon([a], [a, b]):
		g = _sao_ke(a, ra=2300000, noi_dung="CT KIEM THU")
		je = _but_toan(cp, a.account, 2300000, "Chi ghi tay KIEM THAT 1339")
		doi = _sao_ke(a, ra=2300000, noi_dung="CT KIEM THU LAN HAI")
		la("hai dòng cùng số: dừng", (_man(g)["may_soan"], _man(doi)["may_soan"]), (0, 0))
		doi.cancel()
		gl = _so_cai(je.name)
		r = _man(g)
		la("màn", (r.get("cach"), r.get("but_toan"), r["soan"]), ("gan", je.name, []))
		n = frappe.db.count("Journal Entry")
		kq = skd.duyet_doi_tac(g.name)
		dung("câu kết quả: %s" % kq["loi_nhan"], je.name in kq["loi_nhan"] and "không lập thêm" in kq["loi_nhan"])
		la("gắn đủ, không thêm bút toán, sổ cái giữ nguyên", (_gan(g), frappe.db.count("Journal Entry"), _so_cai(je.name)),
			((0.0, [("Journal Entry", je.name, 2300000.0)]), n, gl))


@ca("v1339 bench Meta: lịch soạn NHÁP tháng đã hết, phí thẻ Visa vào 331 ngân hàng, sổ cái trống tới khi kế toán ghi sổ; chạy lại không lập thêm; kế toán bỏ nháp thì máy không dựng lại")
@_cach_ly
def _meta():
	ct, ky = cong_ty(), "2026-11"
	qc = _tk(ct, "6417", "Expense", "KT674 Chi phí dịch vụ mua ngoài bán hàng")
	_tk(ct, "6427", "Expense", "KT674 Chi phí dịch vụ mua ngoài quản lý")
	_tk(ct, "3411", "Liability", "KT674 Các khoản đi vay")
	a, b = _hai_tk()
	nh = _ncc_gia()
	tk331 = _hoa_don_mua(50000, ncc=nh).credit_to
	with _Nguon([a], [a, b]):
		_ghi_tay_phi(a, tk331, nh, 41000)
		ds = [_sao_ke(a, ra=t, noi_dung=_the("800021", "600000000021", "FACEBK KT1339")) for t in (6000000, 66000)]
		dong = [{"name": g.name, "ngay": "2026-11-16", "tien": int(g.withdrawal), "mo_ta": g.description, "bank_account": a.name,
			"tk_gl": a.account, "da_doi_chieu": 0} for g in ds]
		with um.patch.object(M, "_doc_dong_mb", lambda c, k: [dict(d) for d in dong]), um.patch.object(M, "_doc_dong_the", lambda c: []), \
				um.patch.object(M, "_chung_tu_khac", lambda c, k, t: []), um.patch.object(M, "_cty", lambda cty=None: ct):
			with um.patch.object(M, "nowdate", lambda: "2026-11-20"):
				la("chưa hết tháng: không lập", M.tu_lap([ky], ct), {})
			with um.patch.object(M, "nowdate", lambda: "2026-12-05"):
				ma = M.tu_lap([ky], ct).get(ky)
				dung("lịch lập nháp", bool(ma))
				_DA_TAO.append(("Journal Entry", ma))
				la("là bản nháp, sổ cái trống", (frappe.db.get_value("Journal Entry", ma, "docstatus"), _gl(ma)), (0, []))
				la("chạy lại: không lập thêm", M.tu_lap([ky], ct), {})
				M.bo_nhap(ky, "kiểm thử")
				la("kế toán đã bỏ: máy để yên", M.tu_lap([ky], ct), {})
				ma = M.lap(ky)["journal_entry"]
				_DA_TAO.append(("Journal Entry", ma))
				M.ghi_so(ky)
				la("sổ cái sau khi kế toán ghi sổ", _gl(ma), sorted([(qc, 6000000.0, 0.0, ""), (tk331, 66000.0, 0.0, nh), (a.account, 0.0, 6066000.0, "")]))
				la("hai dòng sao kê gắn đủ", [_gan(g)[0] for g in ds], [0.0, 0.0])
				t = M.chi_tiet_thang(ky)
				la("màn: đã trừ bằng đã ghi sổ", (t["da_tru"], t["da_ghi_so"]), (6066000, 6066000))
