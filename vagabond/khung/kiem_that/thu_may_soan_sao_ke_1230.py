"""v1230 trên ERPNext thật: máy soạn thêm cho màn Sao kê chưa có chứng từ (anh Việt chọn 30/12/2026).

Cổng kế toán (H10.5). Đối chiếu dòng sao kê nguồn tới số tiền, chiều Nợ/Có và đúng tài khoản:
  - thẻ Visa MB ngoài Meta: Nợ đúng tài khoản lần ghi trước / Có tài khoản ngân hàng của dòng; phí ngoại
    tệ vào tài khoản phí; đơn vị mới vào 3311 (phần mềm 6417); lần trước ghi hai nơi, chứng từ nghi trùng, kỳ đã khoá sổ thì KHÔNG sinh bút toán;
  - lãi tiền gửi: Nợ ngân hàng / Có 515;
  - lô chi: đi đúng cửa lo_chi.ghi_nhan_khop, Nợ 331 đúng hoá đơn / Có ngân hàng; hồ sơ chưa duyệt không ghi;
  - hồ sơ APP: đi đúng cửa tu_ghi_nhan_app; thiếu uỷ nhiệm chi thì không soạn, không ghi;
  - khách trả theo số hoá đơn: chỉ phiếu thu NHÁP, sổ cái không có dòng nào.
Thao tác duyệt: người có quyền ghi sổ bấm nút Duyệt trên màn; ca chốt người chỉ có quyền lập bị chặn.

Không đọc, không sửa bản ghi thật (luật bench #592): mọi tài khoản, dòng sao kê, hồ sơ, hoá đơn là đồ GIẢ
của riêng ca; nguồn toàn hệ thay qua _DongBo của ca v718. Dữ liệu là dữ liệu giả.
"""
import json
import unittest.mock as um

import frappe
from frappe.utils import flt

from vagabond import but_toan_nhap as BN
from vagabond import but_toan_sao_ke as bsk
from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond import may_soan_sao_ke as S
from vagabond import sao_ke_cho
from vagabond import sao_ke_duyet as skd
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_848 import _dong_gop_gia, _ho_so_chung, _tao_lo
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _DongBo, _but_toan, _doi_chieu_khac, _hai_tk, _nem, _sao_ke, _so_cai
from vagabond.khung.kiem_that.thu_sao_ke_duyet_728 import _gan, _tk_cho
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _cho_giam_doc, _ngan_hang_gia

DT = "Vagabond Ho So TT"


class _Nguon(_DongBo):
	"""_DongBo thêm ba nguồn đọc rộng của máy soạn: hồ sơ đã duyệt, hoá đơn còn nợ, lần quẹt thẻ tín dụng.
	Câu truy vấn thật vẫn chạy, chỉ trong tên của ca; câu nào quên giới hạn thì ca đỏ."""

	def __init__(self, dong_bo, cua_ca, ho_so=(), hoa_don=(), lich=()):
		super(_Nguon, self).__init__(dong_bo, cua_ca)
		hs_that, hd_that = S._ho_so_da_duyet, S._hoa_don_con_no
		self.nguon = [um.patch.object(S, "_ho_so_da_duyet", lambda: hs_that(trong=ho_so)),
			um.patch.object(S, "_hoa_don_con_no", lambda cty, ngay, tien: hd_that(cty, ngay, tien, trong=hoa_don)),
			um.patch.object(S, "_lich_the_tin_dung", lambda cty: list(lich))]

	def _get_all(self, doctype, *a, **k):
		loc = k.get("filters") if "filters" in k else (a[0] if a else None)
		if isinstance(loc, dict) and "name" not in loc and (loc == {"trang_thai": hs.TT_DA_DUYET} and doctype == DT
				or doctype == "Sales Invoice" and "custom_hddt_so" in loc):
			self.ngoai.append("đọc %s toàn hệ" % doctype)
		return super(_Nguon, self)._get_all(doctype, *a, **k)

	def __enter__(self):
		for v in self.nguon:
			v.start()
		return super(_Nguon, self).__enter__()

	def __exit__(self, *a):
		for v in self.nguon:
			v.stop()
		return super(_Nguon, self).__exit__(*a)


def _the(so, ma, dv):
	return "RetailVISADN-%s-1000000-VND-%s-%s-The 000000001" % (so, ma, dv)


def _man(g):
	return [x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] == g.name][0]


def _soan(r):
	return r.get("cach"), r["may_soan"], [(x["tk"], x["no"], x["co"]) for x in r["soan"]]


def _so_bt(*ds):
	return frappe.db.count("Journal Entry", {"cheque_no": ["in", [g.name for g in ds]]})


def _im_thu():
	return um.patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"})


@ca("v1230 bench thẻ Visa: đơn vị đã ghi sổ thì soạn Nợ đúng tài khoản lần trước / Có ngân hàng, phí vào tài khoản phí; bấm lại không ghi thêm; đơn vị mới vào tài khoản chờ hoá đơn; người chỉ có quyền lập, chứng từ nghi trùng, kỳ khoá sổ đều không sinh bút toán")
def _the_visa():
	a, b = _hai_tk()
	cp, phi, pm, cho, lai = [_tk_cho(b.account) for _x in range(5)]
	bang = {"6417": pm, "3311": cho, "515": lai}
	with _Nguon([a], [a, b], lich=[{"dv": "PHAN MEM KIEM", "tk": pm}]), um.patch.object(S, "_tk_phi", lambda cty: phi), \
			um.patch.object(S, "_tk_so", lambda cty, so: bang.get(so, "")):
		cu = _sao_ke(a, ra=990000, noi_dung=_the("800001", "600000000001", "ZALO KIEM 1230"))
		moi = _sao_ke(a, ra=1000000, noi_dung=_the("800002", "600000000002", "ZALO KIEM 1230"))
		p = _sao_ke(a, ra=11000, noi_dung=_the("800002", "600000000002", "ZALO KIEM 1230"))
		la_ = _sao_ke(a, ra=500000, noi_dung=_the("800003", "600000000003", "DON VI MOI 1230"))
		khac = _doi_chieu_khac([cu.name, moi.name, p.name, la_.name])
		la("đơn vị chưa từng ghi: chờ hoá đơn", _soan(_man(moi)), ("the", 1, [(cho, 1000000, 0), (a.account, 0, 1000000)]))

		je0 = _but_toan(cp, a.account, 990000, "Chi quảng cáo KIEM THAT 1230")
		bsk.gan(je0.name, a.account, json.dumps([{"name": cu.name, "phan_bo": 990000}]))
		la("màn: theo tài khoản lần trước", _soan(_man(moi)), ("the", 1, [(cp, 1000000, 0), (a.account, 0, 1000000)]))
		la("màn: phí", _soan(_man(p)), ("the", 1, [(phi, 11000, 0), (a.account, 0, 11000)]))
		dung("đơn vị mới: nói rõ", "chưa từng ghi sổ" in _man(la_)["may_viec"])
		td = _sao_ke(a, ra=600000, noi_dung=_the("800006", "600000000006", "PHAN KIEM 1230"))
		la("theo lần quẹt thẻ tín dụng cùng chữ đầu", _soan(_man(td))[2][0][0], pm)

		nghi = _but_toan(cp, a.account, 1000000, "Chi quảng cáo ghi tay KIEM THAT 1230")
		r = _man(moi)
		# v1339: đúng một bút toán đúng số tiền thì máy mời gắn vào bút toán đó, không soạn bút toán mới.
		la("bút toán ghi tay chưa gắn: mời gắn đúng bút toán đó", (r.get("cach"), r.get("but_toan"), r["soan"]), ("gan", nghi.name, []))
		gop = _but_toan(cp, a.account, 1000000, "Chi quảng cáo ghi tay lần hai KIEM THAT 1230")
		r = _man(moi)
		dung("hai bút toán cùng số: dừng, không đoán", r["may_soan"] == 0 and "có thể đã ghi" in r["viec"])
		_nem("duyệt khi nghi trùng", lambda: skd.duyet_doi_tac(moi.name), "có thể đã ghi khoản này")
		gop.cancel()
		la("nghi trùng: không ghi", _so_bt(moi), 0)
		nghi.cancel()
		la("huỷ chứng từ đó thì soạn lại", _man(moi).get("cach"), "the")

		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(moi.name), "không có quyền")
		with um.patch.object(BN, "chan_khoa_so", lambda *x, **k: frappe.throw("Kỳ này đã khoá sổ")):
			_nem("kỳ đã khoá", lambda: skd.duyet_doi_tac(moi.name), "khoá sổ")
		la("bị chặn: không ghi, dòng còn nguyên", (_so_bt(moi), _gan(moi)), (0, (1000000.0, [])))

		lt = _sao_ke(a, vao=26008, noi_dung="DDA Interest Payment.")
		la("lãi: máy soạn Nợ ngân hàng, Có 515", _soan(_man(lt)), ("lai", 1, [(a.account, 26008, 0), (lai, 0, 26008)]))
		tay = _but_toan(a.account, lai, 26008, "Lãi tiền gửi ghi tay KIEM THAT 1230")
		r = _man(lt)
		dung("lãi đã ghi tay chưa gắn: dừng, chỉ đúng chứng từ", r["may_soan"] == 0 and tay.name in r["viec"])
		_nem("duyệt lãi khi nghi trùng", lambda: skd.duyet_doi_tac(lt.name), "có thể đã ghi khoản này")
		la("lãi nghi trùng: không ghi", _so_bt(lt), 0)
		tay.cancel()
		kq = skd.duyet_loat(json.dumps([moi.name, p.name, la_.name, lt.name]))
		ket = {x["name"]: x for x in kq["rows"]}
		for x in kq["rows"]:
			if x.get("ma"):
				_DA_TAO.append(("Journal Entry", x["ma"]))
		la("cả loạt ghi đủ", [ket[g.name]["ok"] for g in (moi, p, la_, lt)], [1, 1, 1, 1])
		la("sổ cái lãi: Nợ ngân hàng, Có 515", _so_cai(ket[lt.name]["ma"]), sorted([(a.account, 26008.0, 0.0), (lai, 0.0, 26008.0)]))
		la("dòng lãi gắn đủ", _gan(lt)[0], 0.0)
		for g, tk, t in ((moi, cp, 1000000.0), (p, phi, 11000.0), (la_, cho, 500000.0)):
			je = frappe.get_doc("Journal Entry", ket[g.name]["ma"])
			la("đã ghi sổ đúng ngày sao kê", (je.docstatus, str(je.posting_date), je.cheque_no), (1, str(g.date), g.name))
			la("sổ cái: Nợ chi phí, Có ngân hàng, đúng số", _so_cai(je.name), sorted([(tk, t, 0.0), (a.account, 0.0, t)]))
			la("dòng sao kê gắn đủ", _gan(g), (0.0, [("Journal Entry", je.name, t)]))
		la("bấm lại: trả bút toán cũ", skd.duyet_doi_tac(moi.name).get("da_lam_roi"), 1)
		la("vẫn ba bút toán", _so_bt(moi, p, la_), 3)

		je2 = _but_toan(phi, a.account, 700000, "Chi quảng cáo ghi nơi khác KIEM THAT 1230")
		g2 = _sao_ke(a, ra=700000, noi_dung=_the("800004", "600000000004", "ZALO KIEM 1230"))
		bsk.gan(je2.name, a.account, json.dumps([{"name": g2.name, "phan_bo": 700000}]))
		g3 = _sao_ke(a, ra=800000, noi_dung=_the("800005", "600000000005", "ZALO KIEM 1230"))
		dung("lần trước ghi hai tài khoản: không đoán", _man(g3)["may_soan"] == 0 and "nhiều tài khoản" in _man(g3)["viec"])
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên",
			_doi_chieu_khac([x.name for x in (cu, moi, p, la_, td, lt, g2, g3)]), khac)


def _tk_ca():
	"""Ngân hàng MB giả của ca, dạng dùng được cho cả hồ sơ thanh toán lẫn _DongBo."""
	tk, ba = _ngan_hang_gia(cong_ty())
	return (tk, ba), frappe.get_doc("Bank Account", ba)


@ca("v1230 bench lô chi: từ màn sao kê bấm một lần, hồ sơ đã duyệt ghi Nợ 331 đúng hoá đơn / Có ngân hàng đúng số, hồ sơ chờ giám đốc không ghi; duyệt nốt rồi bấm lại thì ghi nốt, không ghi đôi; bấm lần nữa không lỗi")
def _lo():
	tk_ba, a = _tk_ca()
	tien = [1410000, 2560000]
	cap = [_ho_so_chung(tk_ba, t) for t in tien]
	h1, h2 = cap[0][1], cap[1][1]
	frappe.db.set_value(DT, h2.name, "trang_thai", hs.TT_CHO_GD, update_modified=False)
	lo = _tao_lo([h1.name, h2.name])
	g = _dong_gop_gia(tk_ba[1], lo["ma"], sum(tien), 2)

	def so_cai(hd, h, t):
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((x["doctype"], x["name"]) for x in bo)
		la("%s một bút toán" % h.name, len(bo), 1)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("%s: Nợ 331 đúng hoá đơn, Có ngân hàng, đúng số" % h.name,
			sorted((r.account, flt(r.debit), flt(r.credit), r.party or "") for r in gl),
			sorted([(hd.credit_to, float(t), 0.0, hd.supplier), (tk_ba[0], 0.0, float(t), "")]))

	with _Nguon([a], [a], ho_so=[h1.name, h2.name]), _im_thu(), um.patch.object(lc, "_vet", lambda *x, **k: None):
		r = _man(g)
		la("màn: nhóm lô, máy soạn", (r["nhom"], r.get("cach"), r["may_soan"]), ("lo_chi", "lo", 1))
		dung("nói rõ một duyệt, một chờ: %s" % r["viec"], "1 hồ sơ đã duyệt" in r["viec"] and "1 hồ sơ còn chờ duyệt" in r["viec"])
		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.duyet_doi_tac(g.name), "không có quyền")
		la("bị chặn: chưa hồ sơ nào ghi", [len(hs._but_toan_cua_ho_so(h.name)) for h in (h1, h2)], [0, 0])

		kq = skd.duyet_doi_tac(g.name)
		dung("kết quả nói còn hồ sơ chưa ghi: %s" % kq["nhan"], "1 hồ sơ đã ghi nhận, 1 chưa" in kq["nhan"])
		so_cai(cap[0][0], h1, tien[0])
		la("hồ sơ chờ giám đốc giữ nguyên", (frappe.db.get_value(DT, h2.name, "trang_thai"), len(hs._but_toan_cua_ho_so(h2.name))), (hs.TT_CHO_GD, 0))
		la("dòng gộp còn đúng phần chưa ghi", _gan(g)[0], float(tien[1]))
		r = _man(g)
		la("hết hồ sơ ghi được: không mời duyệt nữa", r["may_soan"], 0)
		_nem("bấm khi chỉ còn hồ sơ chờ", lambda: skd.duyet_doi_tac(g.name), "chờ duyệt")

		frappe.db.set_value(DT, h2.name, "trang_thai", hs.TT_DA_DUYET, update_modified=False)
		kq = skd.duyet_doi_tac(g.name)
		dung("ghi nhận đủ: %s" % kq["nhan"], "đủ 2 hồ sơ" in kq["nhan"])
		so_cai(cap[1][0], h2, tien[1])
		la("hồ sơ đầu không ghi đôi", len(hs._but_toan_cua_ho_so(h1.name)), 1)
		la("dòng sao kê hết phần chưa có chứng từ", _gan(g)[0], 0.0)
		la("bấm lần nữa: báo đã làm, không lỗi", skd.duyet_doi_tac(g.name).get("da_lam_roi"), 1)


@ca("v1230 bench hồ sơ APP: tiền ra mang mã hồ sơ đã duyệt, đủ uỷ nhiệm chi: ghi Nợ 331 / Có ngân hàng; thiếu uỷ nhiệm chi thì không soạn, nói lý do, không ghi")
def _ho_so():
	tk_ba, a = _tk_ca()
	hd, h, g = _cho_giam_doc(1730000, tk_ba=tk_ba)
	_hd2, h2, g2 = _cho_giam_doc(1840000, unc=False, tk_ba=tk_ba)
	for x in (h, h2):
		frappe.db.set_value(DT, x.name, {"trang_thai": hs.TT_DA_DUYET, "gd_boi": "gd-thu@example.com"}, update_modified=False)
	with _Nguon([a], [a], ho_so=[h.name, h2.name]), _im_thu():
		r, r2 = _man(g), _man(g2)
		la("đủ điều kiện: máy soạn đúng hồ sơ", (r["nhom"], r.get("cach"), r["may_soan"], r.get("ho_so")), ("ncc", "ho_so", 1, h.name))
		dung("thiếu uỷ nhiệm chi: %s" % r2["viec"], r2["may_soan"] == 0 and "uỷ nhiệm chi" in r2["viec"])
		la("màn chỉ đọc: chưa ghi gì", len(hs._but_toan_cua_ho_so(h.name)), 0)
		kq = skd.duyet_loat(json.dumps([g.name, g2.name]))
		la("một ghi, một không", {x["name"]: x["ok"] for x in kq["rows"]}, {g.name: 1, g2.name: 0})
		bo = hs._but_toan_cua_ho_so(h.name)
		_DA_TAO.extend((x["doctype"], x["name"]) for x in bo)
		gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
			fields=["account", "debit", "credit", "party"])
		la("Nợ 331 đúng hoá đơn, Có ngân hàng", sorted((x.account, flt(x.debit), flt(x.credit), x.party or "") for x in gl),
			sorted([(hd.credit_to, 1730000.0, 0.0, hd.supplier), (tk_ba[0], 0.0, 1730000.0, "")]))
		la("hồ sơ Đã thanh toán, hồ sơ thiếu giữ nguyên", [frappe.db.get_value(DT, x.name, "trang_thai") for x in (h, h2)], [hs.TT_DA_TRA, hs.TT_DA_DUYET])
		la("hồ sơ thiếu không có bút toán", len(hs._but_toan_cua_ho_so(h2.name)), 0)


@ca("v1230 bench khách trả theo số hoá đơn: chỉ lập phiếu thu nháp đúng khách, đúng số, đúng hoá đơn, sổ cái không có dòng nào; sai một đồng thì không soạn; bấm lại không lập phiếu hai")
def _thu():
	from vagabond.khung.kiem_that.thu_can_tru_phi_673 import _si

	si = _si(cong_ty())
	no, so = flt(si.outstanding_amount), "99" + "".join(str(ord(c) % 10) for c in frappe.generate_hash(length=5))
	dung("hoá đơn của ca còn nợ", no > 1000)
	frappe.db.set_value("Sales Invoice", si.name, "custom_hddt_so", so)
	a, b = _hai_tk()
	with _Nguon([a], [a, b], hoa_don=[si.name]):
		g = _sao_ke(a, vao=no, noi_dung="CTY KIEM THAT 1230 VAT %s T12 2026" % so)
		lech = _sao_ke(a, vao=no - 1000, noi_dung="CTY KIEM THAT 1230 VAT %s T12 2026" % so)
		r = _man(g)
		la("màn: đúng hoá đơn", (r.get("cach"), r["may_soan"], r.get("hoa_don"), r["soan"]), ("thu", 1, si.name, []))
		la("sai số tiền: không soạn", _man(lech)["may_soan"], 0)
		tay = _but_toan(a.account, b.account, no, "Tiền vào ghi tay KIEM THAT 1230")
		r = _man(g)
		dung("tiền vào đã có chứng từ ghi tay chưa gắn: dừng", r["may_soan"] == 0 and tay.name in r["viec"])
		_nem("duyệt khi nghi trùng", lambda: skd.duyet_doi_tac(g.name), "có thể đã ghi khoản này")
		la("nghi trùng: không lập phiếu", frappe.db.count("Payment Entry", {"reference_no": g.reference_number}), 0)
		tay.cancel()

		kq = skd.duyet_doi_tac(g.name)
		_DA_TAO.append(("Payment Entry", kq["ma"]))
		pe = frappe.get_doc("Payment Entry", kq["ma"])
		la("phiếu thu NHÁP đúng khách, đúng số, đúng tài khoản", (pe.docstatus, pe.payment_type, pe.party, flt(pe.paid_amount), pe.paid_to),
			(0, "Receive", si.customer, no, a.account))
		la("đúng hoá đơn", [(x.reference_name, flt(x.allocated_amount)) for x in pe.references], [(si.name, no)])
		la("sổ cái chưa có dòng nào", frappe.db.count("GL Entry", {"voucher_no": pe.name}), 0)
		la("hoá đơn vẫn còn nợ cho tới khi ghi sổ", flt(frappe.db.get_value("Sales Invoice", si.name, "outstanding_amount")), no)
		r = _man(g)
		dung("màn đọc lại: chỉ phiếu đã lập, không mời lập lần hai", r["may_soan"] == 0 and pe.name in r["viec"])
		_nem("bấm lại", lambda: skd.duyet_doi_tac(g.name), "")
		la("vẫn một phiếu", frappe.db.count("Payment Entry", {"reference_no": g.reference_number}), 1)
