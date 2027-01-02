"""v1421 chạy THẬT trên ERPNext: phiếu cửa hàng tự đếm, lệch dưới 2 triệu thì vào sổ luôn (anh Việt chọn 02/01/2027).

Cổng kế toán H10.5: đối chiếu từ phiếu đếm tới số tiền, chiều Nợ/Có, đúng tài khoản; và chứng minh phiếu từ mức trở lên
KHÔNG để lại phiếu điều chỉnh, sổ kho hay sổ cái nào. Kho, mã, người đều là bản ghi thử của ca; không gọi nhịp nền (đọc phiếu toàn site).
"""
import time
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import kiem_ke, viec_can_lam
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _phieu, _ton
from vagabond.khung.kiem_that.thu_dem_ngay_vao_so_1085 import _hai_tk, _nguoi_bep, _phieu_dem, _rong, _soi_loi
from vagabond.khung.kiem_that.thu_kho_dich_512 import _mon
from vagabond.tin_kho import ten_kho


def _lam(kho, hai, viec, giu=True):
	"""Chạy bằng người chỉ có vai đếm, kho thử đóng vai kho cửa hàng, `giu`: người đó giữ kho."""
	truoc, tk = frappe.session.user, dict(zip(("1381", "3381"), hai))
	with patch.object(kiem_ke, "KHO_CUA_HANG", (ten_kho(kho),)), patch.object(viec_can_lam, "_kho_cua", lambda *a: [kho] if giu else []), \
			patch("vagabond.but_toan._tim_tk", lambda so, cty=None: {"name": tk[so]}), _soi_loi():
		frappe.set_user(_nguoi_bep())
		try:
			return viec()
		finally:
			frappe.set_user(truoc)


def _chot(kho, hai, ten, giu=True, gui_dau=0):
	def viec():
		d = frappe.get_doc("Phieu Kiem Ke", ten)
		d.trang_thai, d.vgb_cua_hang_dem = "Chờ duyệt", gui_dau
		d.save(ignore_permissions=True)
		dau = int(frappe.db.get_value("Phieu Kiem Ke", ten, "vgb_cua_hang_dem") or 0)
		return dau, kiem_ke.vao_so_cua_hang(ten)
	dau, kq = _lam(kho, hai, viec, giu)
	if (kq or {}).get("name"):
		nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	return dau, kq


def _dem(kho, dong):
	return _phieu_dem(kho, dong, ghi_chu="Cửa hàng mẫu đếm tối", may_chia=0)


def _so_phieu(cac_ma):
	return frappe.db.count("Stock Reconciliation Item", {"item_code": ["in", cac_ma], "docstatus": ["<", 2]})


@ca("v1421 thật: người giữ kho cửa hàng chốt phiếu lệch dưới 2 triệu thì tồn đổi ngay, thiếu Nợ 1381, thừa Có 3381, không bù trừ; bấm lại không ghi lần hai")
def _duoi_muc():
	cty, hai = cong_ty(), _hai_tk()
	kho = _kho_rieng(cty, "1421A")[0]
	thieu, thua, khop = [_mon("NVLT-KT1421" + x) for x in "ABC"]
	for m, gia in ((thieu, 40000), (thua, 20000), (khop, 100)):
		if not khong_nem("nhập " + m, lambda m=m, gia=gia: _phieu(cty, kho, m, 100, "Material Receipt", gia)):
			return
	time.sleep(1.2)
	p = _dem(kho, [(thieu, 70, 1), (thua, 130, 1), (khop, 100, 1)])
	ra = khong_nem("chốt và vào sổ", lambda: _chot(kho, hai, p.name))
	if not ra or not ra[1].get("name"):
		dung("vào sổ được: %s" % (ra,), False)
		return
	dau, kq = ra
	p.reload()
	la("máy chủ đặt dấu, phiếu đã ghi sổ", (dau, kq["da_ghi"], p.trang_thai, p.stock_reconciliation), (1, 1, "Đã ghi sổ", kq["name"]))
	la("tồn theo số đếm", [_ton(m, kho) for m in (thieu, thua, khop)], [70, 130, 100])
	# Thiếu 30 x 40.000 = Nợ 1381 1.200.000. Thừa 30 x 20.000 = Có 3381 600.000. Kho giảm 600.000.
	so = _rong(kq["name"])
	la("Nợ hàng thiếu, Có hàng thừa", (so.pop(hai[0], 0), so.pop(hai[1], 0)), (1200000, -600000))
	la("đối ứng đúng một tài khoản kho", (list(so.values()), [frappe.db.get_value("Account", a, "account_type") for a in so]), ([-600000], ["Stock"]))
	la("chủ phiếu điều chỉnh là người đếm", frappe.db.get_value("Stock Reconciliation", kq["name"], "owner"), _nguoi_bep())
	lai = _lam(kho, hai, lambda: kiem_ke.vao_so_cua_hang(p.name))
	la("bấm lại trả kết quả cũ", (lai["name"], _so_phieu([thieu])), (kq["name"], 1))


@ca("v1421 thật: thiếu 1,6 triệu và thừa 0,6 triệu là lệch 2,2 triệu, chờ kế toán: không phiếu điều chỉnh, sổ kho, sổ cái nào còn lại")
def _tu_muc():
	cty, hai = cong_ty(), _hai_tk()
	kho = _kho_rieng(cty, "1421B")[0]
	thieu, thua = _mon("NVLT-KT1421D"), _mon("NVLT-KT1421E")
	for m, gia in ((thieu, 400000), (thua, 200000)):
		if not khong_nem("nhập " + m, lambda m=m, gia=gia: _phieu(cty, kho, m, 10, "Material Receipt", gia)):
			return
	time.sleep(1.2)
	p = _dem(kho, [(thieu, 6, 1), (thua, 13, 1)])
	loc = {"item_code": ["in", [thieu, thua]], "voucher_type": "Stock Reconciliation"}
	moc = frappe.utils.now()
	cai = lambda: frappe.db.count("GL Entry", {"account": ["in", list(hai)], "voucher_type": "Stock Reconciliation", "creation": [">=", moc]})
	ra = khong_nem("chốt", lambda: _chot(kho, hai, p.name))
	if not ra:
		return
	dau, kq = ra
	p.reload()
	la("chờ kế toán, nói rõ mức", (dau, kq["da_ghi"], "2 triệu" in kq["ly_do"], p.trang_thai, p.stock_reconciliation or ""), (1, 0, True, "Chờ duyệt", ""))
	la("bỏ dấu, nhịp nền không thử lại", (int(p.vgb_cua_hang_dem or 0), kiem_ke.may_vao_so_duoc(p)), (0, False))
	la("không sót phiếu điều chỉnh, sổ kho, sổ cái", (_so_phieu([thieu, thua]), frappe.db.count("Stock Ledger Entry", loc), cai()), (0, 0, 0))
	la("tồn và số đếm giữ nguyên", ([_ton(m, kho) for m in (thieu, thua)], [flt(r.so_luong) for r in p.items]), ([10, 10], [6, 13]))


@ca("v1421 thật: người không giữ kho chốt, hay màn gửi sẵn dấu, thì phiếu vẫn chờ duyệt, tồn không đổi")
def _khong_giu_kho():
	cty, hai = cong_ty(), _hai_tk()
	kho = _kho_rieng(cty, "1421C")[0]
	m = _mon("NVLT-KT1421F")
	khong_nem("nhập", lambda: _phieu(cty, kho, m, 100, "Material Receipt", 100))
	time.sleep(1.2)
	p = _dem(kho, [(m, 90, 1)])
	ra = khong_nem("chốt", lambda: _chot(kho, hai, p.name, giu=False, gui_dau=1))
	la("không có dấu, không ghi", ((ra or [None, {}])[0], (ra or [None, {}])[1].get("da_ghi"), _ton(m, kho), _so_phieu([m])), (0, 0, 100, 0))
