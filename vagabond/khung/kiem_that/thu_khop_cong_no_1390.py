"""v1390 trên ERPNext thật: tiền khách chuyển khoản khớp vào hoá đơn bán còn nợ, từ màn Sao kê chưa có chứng từ.

Cổng kế toán (H10.5). Đối chiếu dòng sao kê nguồn tới phiếu thu, chiều Nợ/Có, đúng khách và đúng hoá đơn.
Không đường ghi sổ mới: máy và nút chọn hoá đơn chỉ lập phiếu thu NHÁP; kế toán ghi sổ ở cửa cũ
(thu_tien.ghi_so_phieu_thu) kèm ảnh chuyển khoản khách gửi.
Mọi hoá đơn, khách, dòng sao kê là đồ giả của riêng ca; nguồn toàn hệ thay qua _DongBo.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import sao_ke_cho
from vagabond import sao_ke_duyet as skd
from vagabond import thu_tien as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_gom_no_hon_hop_1292 import _no, _to
from vagabond.khung.kiem_that.thu_hach_toan_ban_1266 import _dung, _gl, _hd, _khach, _moc
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_khop_tay_577 import _chuyen_khoan
from vagabond.khung.kiem_that.thu_phieu_thu_unc_534 import _Tep
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _DongBo, _but_toan, _hai_tk, _nem, _sao_ke
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi

PE, SI = "Payment Entry", "Sales Invoice"


def _so():
	return "98" + "".join(str(ord(c) % 10) for c in frappe.generate_hash(length=5))


def _man(g):
	return [x for x in sao_ke_cho.danh_sach()["rows"] if x["name"] == g.name][0]


def _phieu(g):
	ds = frappe.get_all(PE, filters={"reference_no": g.reference_number, "docstatus": ["<", 2]}, pluck="name", order_by="name")
	_DA_TAO.extend((PE, x) for x in ds)
	return [frappe.get_doc(PE, x) for x in ds]


@ca("v1390 bench tờ khách trả ngay một phần, dư sổ cái còn cả tờ: khách chuyển đúng phần công nợ kèm số hoá đơn thì máy soạn; phiếu thu nháp chưa vào sổ; ghi sổ: Nợ ngân hàng, Có 131 đúng khách, màn Công nợ hết đòi")
def _hon_hop():
	ba, _acc, kh, hd = _to(thieu=True)
	a, so = frappe.get_doc("Bank Account", ba), _so()
	frappe.db.set_value(SI, hd.name, "custom_hddt_so", so)
	la("màn Công nợ đòi phần công nợ", _no(kh), [(hd.name, 300000.0)])
	cl = _DongBo([a], [a])
	cl.hoa_don = (hd.name,)
	with cl:
		g = _sao_ke(a, vao=300000, noi_dung="KIEM THAT 1390 TT HD %s" % so)
		r = _man(g)
		la("màn: máy soạn đúng tờ", (r.get("cach"), r["may_soan"], r.get("cac_hoa_don")), ("thu", 1, [hd.name]))
		skd.duyet_doi_tac(g.name)
		ds = _phieu(g)
		la("một phiếu thu nháp đúng khách, đúng số, đúng tờ", [(p.docstatus, p.party, flt(p.paid_amount), [(x.reference_name, flt(x.allocated_amount)) for x in p.references]) for p in ds],
			[(0, kh, 300000.0, [(hd.name, 300000.0)])])
		la("máy đánh dấu phiếu trả công nợ", ds[0].get(tt.O_TRA_NO), 1)
		la("chưa vào sổ", (frappe.db.count("GL Entry", {"voucher_no": ds[0].name}), flt(frappe.db.get_value(SI, hd.name, "outstanding_amount"))), (0, 1000000.0))
		r = _man(g)
		dung("màn chỉ tới phiếu đã lập: %s" % r["viec"], r["may_soan"] == 0 and r.get("da_co_phieu") == ds[0].name and ds[0].name in r["viec"])
		_nem("lập lần hai", lambda: skd.lap_thu_hoa_don(g.name, json.dumps([hd.name])), "đã có phiếu thu")
		with _Tep() as t:
			la("kế toán ghi sổ kèm ảnh khách gửi", tt.ghi_so_phieu_thu(ds[0].name, unc=[t.file_url]).get("ok"), 1)
			la("sổ cái: Nợ ngân hàng, Có 131 của khách", _gl(PE, ds[0].name), {(a.account, ""): 300000.0, (hd.debit_to, kh): -300000.0})
			la("dư nợ hoá đơn", flt(frappe.db.get_value(SI, hd.name, "outstanding_amount")), 700000.0)
			la("màn Công nợ hết đòi tờ này", _no(kh), [])


def _to_hai_phan(ngay, no, ba=None):
	"""Tờ trả ngay `ngay` mà phiếu thu chưa lập được, còn nợ `no`."""
	ct, _vat, mau, _tk, mon = _dung()
	_moc()
	kh = _khach()
	if not ba:
		ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct))
		_chuyen_khoan(ct, ba.name)
	with patch.object(tt, "ghi_thu_tien", side_effect=RuntimeError("kiểm 1390")):
		hd = _hd(ct, mau, "Chuyển khoản", [(mon, ngay + no)], khach=kh, vgb_thanh_toan_nhieu=[
			dict(pt="Chuyển khoản", so_tien=ngay), dict(pt="Công nợ", so_tien=no)])
	so = _so()
	frappe.db.set_value(SI, hd.name, "custom_hddt_so", so)
	return ba, kh, hd, so


@ca("v1390 bench (Codex #1482) tờ thiếu phiếu thu phần trả ngay: khách chuyển đúng phần trả ngay nhỏ hơn công nợ, qua máy soạn lẫn kế toán chọn, ghi sổ xong màn Công nợ vẫn đòi đủ công nợ; hai phần bằng nhau thì phải nói phần nào")
def _phan_tra_ngay():
	# (trả ngay, công nợ, tiền, lối vào, phần kế toán chọn, (dấu trả ngay, dấu trả nợ), Công nợ còn đòi)
	for ngay, no, tien, loi_vao, phan, dau, con in (
			(300000, 700000, 300000, "may", "", (1, 0), 700000.0),
			(300000, 700000, 300000, "chon", "", (1, 0), 700000.0),
			(300000, 700000, 200000, "chon", "no", (0, 1), 500000.0),
			(500000, 500000, 500000, "chon", "ngay", (1, 0), 500000.0),
			(500000, 500000, 500000, "chon", "no", (0, 1), 0.0),
			(300000, 700000, 1000000, "may", "", (0, 0), 0.0)):
		nhan = "trả ngay %d, nợ %d, chuyển %d, %s %s: " % (ngay, no, tien, loi_vao, phan)
		ba, kh, hd, so = _to_hai_phan(ngay, no)
		cl = _DongBo([ba], [ba])
		cl.hoa_don = (hd.name,)
		with cl:
			g = _sao_ke(ba, vao=tien, noi_dung="KIEM THAT 1390 TT HD %s" % so)
			la(nhan + "máy soạn", _man(g)["may_soan"], 0 if phan else 1)
			if loi_vao == "may":
				skd.duyet_doi_tac(g.name)
			else:
				if phan:
					_nem(nhan + "chưa nói phần nào", lambda: skd.lap_thu_hoa_don(g.name, json.dumps([hd.name])), "phần nào")
				skd.lap_thu_hoa_don(g.name, json.dumps([hd.name]), phan)
			ds = _phieu(g)
			la(nhan + "một phiếu nháp, đúng số, đúng dấu", [(p.docstatus, flt(p.paid_amount), (p.get(tt.O_GHI_SO), p.get(tt.O_TRA_NO))) for p in ds], [(0, float(tien), dau)])
			mong = [(hd.name, con)] if con else []
			la(nhan + "Công nợ khi còn nháp", _no(kh), mong)
			with _Tep() as t:
				la(nhan + "ghi sổ", tt.ghi_so_phieu_thu(ds[0].name, unc=[t.file_url]).get("ok"), 1)
				la(nhan + "sổ cái", _gl(PE, ds[0].name), {(ba.account, ""): float(tien), (hd.debit_to, kh): -float(tien)})
				la(nhan + "dư hoá đơn", flt(frappe.db.get_value(SI, hd.name, "outstanding_amount")), float(ngay + no - tien))
				la(nhan + "Công nợ sau ghi sổ", _no(kh), mong)


@ca("v1390 bench (Codex #1482 vòng 3) một khoản trả cho hai mã khách, tờ nào cũng có hai phần: mọi phiếu thu đều mang đúng dấu, ghi sổ xong màn Công nợ của từng khách đúng")
def _hai_phan_hai_khach():
	for phan, moi_to, dau, con in (("no", 700000, (0, 1), 0.0), ("ngay", 300000, (1, 0), 700000.0)):
		ba, k1, h1, _s1 = _to_hai_phan(300000, 700000)
		_ba, k2, h2, _s2 = _to_hai_phan(300000, 700000, ba)
		cl = _DongBo([ba], [ba])
		cl.hoa_don = (h1.name, h2.name)
		with cl:
			g = _sao_ke(ba, vao=2 * moi_to, noi_dung="KIEM THAT 1390 HAI KHACH")
			skd.lap_thu_hoa_don(g.name, json.dumps([h1.name, h2.name]), phan)
			ds = _phieu(g)
			la(phan + ": mỗi khách một phiếu nháp, cùng một dấu", sorted((p.docstatus, p.party, flt(p.paid_amount), (p.get(tt.O_GHI_SO), p.get(tt.O_TRA_NO))) for p in ds),
				sorted((0, k, float(moi_to), dau) for k in (k1, k2)))
			for p in ds:
				with _Tep() as t:
					la(phan + ": ghi sổ", tt.ghi_so_phieu_thu(p.name, unc=[t.file_url]).get("ok"), 1)
				hd = h1 if p.party == k1 else h2
				la(phan + ": sổ cái", _gl(PE, p.name), {(ba.account, ""): float(moi_to), (hd.debit_to, p.party): -float(moi_to)})
			for k, h in ((k1, h1), (k2, h2)):
				la(phan + ": dư hoá đơn", flt(frappe.db.get_value(SI, h.name, "outstanding_amount")), 1000000.0 - moi_to)
				la(phan + ": Công nợ sau ghi sổ", _no(k), [(h.name, con)] if con else [])


@ca("v1390 bench (QA #1482) nội dung chỉ có tên công ty, một tờ nợ: máy soạn, duyệt xong tải lại thì màn chỉ tới phiếu nháp đã lập, không mời lập nữa")
def _chi_co_ten():
	_ct, _vat, mau, _tk, mon = _dung()
	hd = _hd(cong_ty(), mau, "Công nợ", [(mon, 410000)], khach=_khach())
	frappe.db.set_value(SI, hd.name, {"vgb_xhd_ten": "CÔNG TY TNHH KIỂM THẬT CHỈ GHI TÊN", "vgb_xhd_mst": ""})
	a, _b = _hai_tk()
	cl = _DongBo([a], [a])
	cl.hoa_don = (hd.name,)
	with cl:
		gan = _sao_ke(a, vao=410000, noi_dung="CONG TY TNHH KIEM THAT CHI GHI TEN KHAC CK")
		la("tên dài hơn là công ty khác: máy không soạn", _man(gan)["may_soan"], 0)
		g = _sao_ke(a, vao=410000, noi_dung="CONG TY TNHH KIEM THAT CHI GHI TEN CK")
		la("máy soạn", (_man(g)["may_soan"], _man(g).get("cac_hoa_don")), (1, [hd.name]))
		skd.duyet_doi_tac(g.name)
		ds, r = _phieu(g), _man(g)
		la("một phiếu nháp", [(p.docstatus, flt(p.paid_amount)) for p in ds], [(0, 410000.0)])
		dung("màn chỉ tới phiếu đã lập: %s" % r["viec"], r["may_soan"] == 0 and r.get("da_co_phieu") == ds[0].name and ds[0].name in r["viec"])
		_nem("lập lần hai", lambda: skd.lap_thu_hoa_don(g.name, json.dumps([hd.name])), "đã có phiếu thu")
		la("vẫn một phiếu", len(_phieu(g)), 1)


@ca("v1390 bench (Codex #1494) tờ được kế toán gán lại khách chịu nợ, không có tên xuất hoá đơn: khoản chuyển mang tên khách chịu nợ thì máy soạn, gõ tìm tên đó cũng ra")
def _gan_lai_khach_no():
	_ct, _vat, mau, _tk, mon = _dung()
	hd, no = _hd(cong_ty(), mau, "Công nợ", [(mon, 380000)], khach=_khach()), _khach()
	frappe.db.set_value("Customer", no, "customer_name", "Kiểm Thật Người Chịu Nợ")
	frappe.db.set_value(SI, hd.name, {"vgb_khach_no": no, "vgb_xhd_ten": "", "vgb_xhd_mst": ""})
	a, _b = _hai_tk()
	cl = _DongBo([a], [a])
	cl.hoa_don = (hd.name,)
	with cl:
		g = _sao_ke(a, vao=380000, noi_dung="KIEM THAT NGUOI CHIU NO CK")
		r = _man(g)
		la("máy soạn đúng tờ", (r["may_soan"], r.get("cac_hoa_don")), (1, [hd.name]))
		la("gõ tìm", [(x["name"], x["khach"]) for x in skd.hoa_don_cho(g.name, "người chịu nợ")["rows"]], [(hd.name, no)])


@ca("v1390 bench kế toán tự chọn hoá đơn: hai tờ hai mã khách cùng công ty thì mỗi khách một phiếu nháp; trả dư, tờ đã hết nợ, người không có quyền ghi sổ, chứng từ ghi tay nghi trùng đều không lập gì")
def _tu_chon():
	_ct, _vat, mau, _tk, mon = _dung()
	hd = [_hd(cong_ty(), mau, "Công nợ", [(mon, t)], khach=_khach()) for t in (400000, 250000)]
	tra = _hd(cong_ty(), mau, "Công nợ", [(mon, 90000)], khach=_khach())
	ten = [x.name for x in hd]
	for x in hd:
		frappe.db.set_value(SI, x.name, {"vgb_xhd_ten": "CÔNG TY TNHH KIỂM THẬT MỘT BA TÁM TÁM", "vgb_xhd_mst": ""})
	a, b = _hai_tk()
	cl = _DongBo([a], [a, b])
	cl.hoa_don = tuple(ten)
	with cl:
		g = _sao_ke(a, vao=650000, noi_dung="CONG TY TNHH KIEM THAT MOT BA TAM TAM CK")
		du = _sao_ke(a, vao=700000, noi_dung="CONG TY TNHH KIEM THAT MOT BA TAM TAM CK")
		la("hai mã khách: máy không tự soạn", _man(g)["may_soan"], 0)
		kq = skd.hoa_don_cho(g.name)
		la("máy bày đúng hai tờ kèm dấu hiệu tên", sorted((x["name"], x["dau"], x["no"]) for x in kq["rows"]),
			sorted([(ten[0], ["ten"], 400000.0), (ten[1], ["ten"], 250000.0)]))
		la("gõ tìm theo mã tờ", [x["name"] for x in skd.hoa_don_cho(g.name, ten[1])["rows"]], [ten[1]])
		_nem("trả dư", lambda: skd.lap_thu_hoa_don(du.name, json.dumps(ten)), "dư 50.000")
		_nem("tờ ngoài danh sách nợ", lambda: skd.lap_thu_hoa_don(g.name, json.dumps([tra.name])), "không còn nợ")
		import unittest.mock as um

		with um.patch.object(frappe, "get_roles", lambda *x, **k: ["Accounts User"]):
			_nem("người chỉ có quyền lập", lambda: skd.lap_thu_hoa_don(g.name, json.dumps(ten)), "không có quyền")
		tay = _but_toan(a.account, b.account, 650000, "Tiền vào ghi tay KIEM THAT 1390")
		_nem("nghi trùng", lambda: skd.lap_thu_hoa_don(g.name, json.dumps(ten)), "có thể đã ghi khoản này")
		tay.cancel()
		la("bị chặn: chưa phiếu nào", (_phieu(g), _phieu(du)), ([], []))

		skd.lap_thu_hoa_don(g.name, json.dumps(ten))
		ds = _phieu(g)
		la("mỗi khách một phiếu nháp, đúng tờ, đúng số", sorted((p.docstatus, p.party, [(x.reference_name, flt(x.allocated_amount)) for x in p.references]) for p in ds),
			sorted((0, x.customer, [(x.name, flt(x.grand_total))]) for x in hd))
		la("sổ cái chưa có dòng nào", frappe.db.count("GL Entry", {"voucher_no": ["in", [p.name for p in ds]]}), 0)
