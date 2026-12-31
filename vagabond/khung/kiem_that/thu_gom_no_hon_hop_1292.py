"""v1292 chạy thật trong điểm lưu: hoá đơn trả ngay một phần, còn lại công nợ, từ lúc gom tới lúc thu.

Cổng kế toán H10.5: hoá đơn 1.000.000 (chuyển khoản 700.000, công nợ 300.000) qua đúng cửa màn
Công nợ; đối chiếu phiếu đòi nợ, phiếu thu, sổ cái (Nợ ngân hàng, Có 131 của khách) và dư nợ.
Không đường ghi sổ mới: phiếu thu do KẾ TOÁN khớp tay kèm uỷ nhiệm chi (cn.khop_tay) như cũ.
"""
import json
from contextlib import nullcontext
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import cong_no as cn, thu_tien as tt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_ban_1266 import _dung, _gl, _hd, _khach, _moc
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_khop_tay_577 import _chuyen_khoan, _goi_bang, _ke_toan, _pe_cua
from vagabond.khung.kiem_that.thu_khop_tay_gop_571 import _gd, _sales
from vagabond.khung.kiem_that.thu_phieu_thu_unc_534 import _Tep
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _to(thieu=False):
	ct, _vat, mau, _tk, mon = _dung()
	_moc()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	acc = _chuyen_khoan(ct, ba)
	kh = _khach()
	# thieu: phiếu thu phần trả ngay không lập được; hook lúc ghi sổ chỉ ghi nhật ký, tờ vẫn vào sổ.
	with patch.object(tt, "ghi_thu_tien", side_effect=RuntimeError("kiểm 1292")) if thieu else nullcontext():
		hd = _hd(ct, mau, "Chuyển khoản", [(mon, 1000000)], khach=kh, vgb_thanh_toan_nhieu=[
			dict(pt="Chuyển khoản", so_tien=700000), dict(pt="Công nợ", so_tien=300000)])
	la("sổ cái còn nợ cả tờ, phiếu thu phần trả ngay nằm nháp chờ UNC", (flt(hd.outstanding_amount), len(_pe_cua([hd], 0))), (1000000.0, 0 if thieu else 1))
	return ba, acc, kh, hd


def _no(kh):
	return [(h["name"], h["tien"]) for k in cn.bang_khach_no(khach=kh)["khach"] for h in k["hd"]]


def _gom(kh, hd):
	la("màn Công nợ", _no(kh), [(hd.name, 300000.0)])
	p = _goi_bang(_sales(), lambda: cn.tao_phieu(kh, json.dumps([hd.name])))
	nen._DA_TAO.append(("Vagabond Cong No", p["name"]))
	la("phiếu đòi đúng phần còn nợ", p["tong_tien"], 300000.0)
	return p["name"]


@ca("v1292 tờ trả hỗn hợp: Sales gom được, kế toán khớp tay kèm UNC: Nợ ngân hàng 300.000, Có 131 của khách 300.000, không đòi lại phần trả ngay")
def _tay():
	ba, acc, kh, hd = _to()
	p = _gom(kh, hd)
	kt, truoc = _ke_toan(), frappe.session.user
	frappe.set_user(kt)
	try:
		with _Tep() as t:
			with patch.object(cn, "_gui_thu_da_nhan", lambda d, **k: (False, "kiem that")):
				cn.khop_tay(p, 300000, "", "KT1292", ma_lan="kt1292", unc=json.dumps([t.file_url]))
			frappe.set_user(truoc)
			pe = _pe_cua([hd], 1)
			la("một phiếu thu đã ghi sổ", len(pe), 1)
			la("sổ cái phiếu thu", _gl("Payment Entry", pe[0]), {(acc, ""): 300000.0, (hd.debit_to, kh): -300000.0})
	finally:
		frappe.set_user(truoc)
	la("phiếu đòi nợ đã thu đủ", frappe.db.get_value("Vagabond Cong No", p, "trang_thai"), "Da thu du")
	la("dư nợ sổ cái là phần trả ngay chưa ghi sổ", flt(frappe.db.get_value("Sales Invoice", hd.name, "outstanding_amount")), 700000.0)
	la("không hiện lại Đang nợ", _no(kh), [])
	la("màn hoá đơn cũng hết nợ", tt.tom_tat_thu(hd.name)["con_no"], 0.0)
	la("không báo thiếu phiếu thu", cn._hd_chua_co_phieu_thu([hd.name]), set())


@ca("v1292 tờ trả hỗn hợp: khớp đúng giao dịch 300.000 thì phiếu thu nháp 300.000, hết đòi; bấm gom lần hai bị chặn")
def _giao_dich():
	ba, acc, kh, hd = _to()
	p = _gom(kh, hd)
	try:
		_goi_bang(_sales(), lambda: cn.tao_phieu(kh, json.dumps([hd.name])))
		loi = ""
	except frappe.ValidationError as e:
		loi = str(e)
	dung("lần hai bị chặn: " + loi, "đã nằm trong một phiếu" in loi)
	g = _gd(ba, 300000, "KT1292")
	_goi_bang(_ke_toan(), lambda: cn.khop_tay(p, 300000, g.name, "KT1292", ma_lan="kt1292b"))
	la("hai phiếu nháp, đúng số", sorted(flt(frappe.db.get_value("Payment Entry", x, "paid_amount")) for x in _pe_cua([hd], 0)), [300000.0, 700000.0])
	la("hết đòi", _no(kh), [])


@ca("v1292 kế toán gắn giao dịch cho phần trả ngay trước: màn vẫn đòi đủ 300.000")
def _tra_ngay_da_ve():
	ba, acc, kh, hd = _to()
	g = _gd(ba, 700000, "KT1292 tra ngay")
	pe = _pe_cua([hd], 0)[0]
	la("máy đã đánh dấu lúc ghi sổ", frappe.db.get_value("Payment Entry", pe, tt.O_GHI_SO), 1)
	# Bản nháp lập trước v1292 chưa có dấu: lần sửa đầu tiên trên Desk phải tự có.
	frappe.db.set_value("Payment Entry", pe, tt.O_GHI_SO, 0)
	d = frappe.get_doc("Payment Entry", pe)
	d.reference_no = g.reference_number
	d.save(ignore_permissions=True)
	la("đổi số tham chiếu vẫn giữ dấu", frappe.db.get_value("Payment Entry", pe, tt.O_GHI_SO), 1)
	la("đã xác minh tiền về", tt.gom_tien_da_ve(tt.phieu_thu_nhap(cac_si=[hd.name]))[hd.name]["phan_bo"], 700000.0)
	_gom(kh, hd)


@ca("v1292 phiếu thu phần trả ngay không lập được: khách trả xong khoản nợ thì hết đòi, cả khi nháp lẫn khi đã ghi sổ")
def _thieu_phieu():
	ba, acc, kh, hd = _to(thieu=True)
	p = _gom(kh, hd)
	g = _gd(ba, 300000, "KT1292 no")
	_goi_bang(_ke_toan(), lambda: cn.khop_tay(p, 300000, g.name, "KT1292", ma_lan="kt1292c"))
	la("nháp đã xác minh: hết đòi", _no(kh), [])
	pe = _pe_cua([hd], 0)
	la("một phiếu 300.000", [flt(frappe.db.get_value("Payment Entry", x, "paid_amount")) for x in pe], [300000.0])
	# Chỉ dựng trạng thái sau ghi sổ (đường ghi sổ kèm UNC đã đo ở ca đầu tệp).
	frappe.db.set_value("Payment Entry", pe[0], "docstatus", 1)
	frappe.db.sql("update `tabPayment Entry Reference` set docstatus=1 where parent=%s", pe[0])
	frappe.db.set_value("Sales Invoice", hd.name, "outstanding_amount", 700000)
	la("đã ghi sổ: không đòi lại", _no(kh), [])
	la("phiếu đòi nợ không báo thiếu phiếu thu, không báo chờ ghi sổ", (cn._hd_chua_co_phieu_thu([hd.name]),
		cn._hd_con_no_so_cai(frappe.get_doc("Vagabond Cong No", p))), (set(), []))


def _hai_to():
	"""Phiếu đòi 800.000: tờ hỗn hợp cũ hơn, thiếu phiếu thu phần trả ngay (nợ 300.000), và tờ nợ cả 500.000."""
	ct, _vat, mau, _tk, mon = _dung()
	_moc()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	acc, kh = _chuyen_khoan(ct, ba), _khach()
	with patch.object(tt, "ghi_thu_tien", side_effect=RuntimeError("kiểm 1292")):
		a = _hd(ct, mau, "Chuyển khoản", [(mon, 1000000)], ngay=add_days(today(), -1), khach=kh, vgb_thanh_toan_nhieu=[
			dict(pt="Chuyển khoản", so_tien=700000), dict(pt="Công nợ", so_tien=300000)])
	b = _hd(ct, mau, "Công nợ", [(mon, 500000)], khach=kh)
	p = _goi_bang(_sales(), lambda: cn.tao_phieu(kh, json.dumps([a.name, b.name])))
	nen._DA_TAO.append(("Vagabond Cong No", p["name"]))
	la("phiếu đòi 800.000", p["tong_tien"], 800000.0)
	return ba, acc, kh, a, b, p["name"]


def _phan_bo(a, b, ds):
	return {x.reference_name: flt(x.allocated_amount) for x in frappe.get_all("Payment Entry Reference",
		filters={"parent": ["in", _pe_cua([a, b], ds)]}, fields=["reference_name", "allocated_amount"], limit_page_length=0)}


@ca("v1292 gom hai tờ, một tờ thiếu phiếu thu phần trả ngay: khớp giao dịch 800.000 chia đúng 300.000 và 500.000")
def _hai_to_gd():
	ba, acc, kh, a, b, p = _hai_to()
	g = _gd(ba, 800000, "KT1292 hai to")
	_goi_bang(_ke_toan(), lambda: cn.khop_tay(p, 800000, g.name, "KT1292", ma_lan="kt1292d"))
	la("phân bổ phiếu thu nháp", _phan_bo(a, b, 0), {a.name: 300000.0, b.name: 500000.0})
	la("cả hai tờ hết đòi", _no(kh), [])


@ca("v1292 gom hai tờ như trên, kế toán khớp tay kèm UNC: sổ cái Nợ ngân hàng 800.000, Có 131 của khách 800.000, tờ nợ 500.000 về 0")
def _hai_to_tay():
	ba, acc, kh, a, b, p = _hai_to()
	kt, truoc = _ke_toan(), frappe.session.user
	frappe.set_user(kt)
	try:
		with _Tep() as t:
			with patch.object(cn, "_gui_thu_da_nhan", lambda d, **k: (False, "kiem that")):
				cn.khop_tay(p, 800000, "", "KT1292", ma_lan="kt1292e", unc=json.dumps([t.file_url]))
			frappe.set_user(truoc)
			la("phân bổ đã ghi sổ", _phan_bo(a, b, 1), {a.name: 300000.0, b.name: 500000.0})
			so = {}
			for pe in _pe_cua([a, b], 1):
				for k, v in _gl("Payment Entry", pe).items():
					so[k] = so.get(k, 0) + v
			la("sổ cái", so, {(acc, ""): 800000.0, (a.debit_to, kh): -800000.0})
			# Bản chép dòng File của phiếu thứ hai trỏ cùng tệp: xoá trước, rồi _Tep mới dọn được tệp trên đĩa.
			for f in frappe.get_all("File", filters={"file_url": t.file_url, "name": ["!=", t.name]}, pluck="name"):
				frappe.delete_doc("File", f, ignore_permissions=True)
	finally:
		frappe.set_user(truoc)
	la("dư nợ sổ cái", [flt(frappe.db.get_value("Sales Invoice", x.name, "outstanding_amount")) for x in (a, b)], [700000.0, 0.0])
	la("cả hai tờ hết đòi", _no(kh), [])


nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Accounts Settings")
