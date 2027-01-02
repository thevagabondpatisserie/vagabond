"""v1390 trên ERPNext thật: tiền khách chuyển khoản khớp vào hoá đơn bán còn nợ, từ màn Sao kê chưa có chứng từ.

Cổng kế toán (H10.5). Đối chiếu dòng sao kê nguồn tới phiếu thu, chiều Nợ/Có, đúng khách và đúng hoá đơn.
Không đường ghi sổ mới: máy và nút chọn hoá đơn chỉ lập phiếu thu NHÁP; kế toán ghi sổ ở cửa cũ
(thu_tien.ghi_so_phieu_thu) kèm ảnh chuyển khoản khách gửi.
Mọi hoá đơn, khách, dòng sao kê là đồ giả của riêng ca; nguồn toàn hệ thay qua _DongBo.
"""
import json

import frappe
from frappe.utils import flt

from vagabond import sao_ke_cho
from vagabond import sao_ke_duyet as skd
from vagabond import thu_tien as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_gom_no_hon_hop_1292 import _no, _to
from vagabond.khung.kiem_that.thu_hach_toan_ban_1266 import _dung, _gl, _hd, _khach
from vagabond.khung.kiem_that.thu_phieu_thu_unc_534 import _Tep
from vagabond.khung.kiem_that.thu_sao_ke_but_toan_718 import _DongBo, _but_toan, _hai_tk, _nem, _sao_ke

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
