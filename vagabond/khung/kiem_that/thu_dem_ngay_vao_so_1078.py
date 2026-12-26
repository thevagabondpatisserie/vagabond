"""v1078 chạy THẬT trên ERPNext: người bếp (chỉ có vai Manufacturing User, không có
quyền kho) bấm Chốt phiếu Đếm hôm nay thì tồn kho và sổ cái đổi ngay.

Chính sách tự động anh Việt duyệt 26/12/2026 (cổng kế toán H10.5). Đối chiếu tới số
tiền, chiều Nợ/Có và đúng tài khoản. Kho, mã, người đều là bản ghi thử của ca.
"""
import time
from unittest.mock import patch

import frappe
from frappe.utils import flt, nowdate

from vagabond import kiem_ke
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gia_von_kiem_ke_547 import _kho
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _phieu, _ton
from vagabond.khung.kiem_that.thu_kho_dich_512 import _mon


def _nguoi_bep():
	email = "bep-dem-1078@vi-du.vn"
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Bếp Mẫu", "send_welcome_email": 0,
			"roles": [{"role": "Manufacturing User"}]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _phieu_dem(kho, dong, ghi_chu=None, may_chia=1):
	d = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": nowdate(), "pham_vi": "Tất cả", "trang_thai": "Đang kiểm",
		"ghi_chu": ghi_chu or kiem_ke.GHI_CHU_LICH % nowdate(),
		"items": [{"item_code": m, "item_name": m, "dvt": "Gram", "so_luong": sl, "da_dem": da} for m, sl, da in dong]})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Phieu Kiem Ke", d.name))
	if may_chia:
		d.db_set("vgb_may_chia", 1, update_modified=False)
	return d


def _tk_thu():
	return frappe.db.get_value("Company", cong_ty(), "stock_adjustment_account")


def _chot(ten, da_chon=True, **k):
	"""Người bếp bấm Chốt phiếu, quyền thật của vai. Kho thử mang tên của ca nên
	khai là kho bếp trong lúc chạy. `da_chon`: kế toán đã từng chọn tài khoản."""
	truoc = frappe.session.user
	nho = {"chung": _tk_thu()} if da_chon else {}
	with patch.object(kiem_ke, "la_kho_bep_dem", lambda t: True), patch.object(kiem_ke, "_doc_nho", lambda: nho):
		frappe.set_user(_nguoi_bep())
		try:
			kq = kiem_ke.chot_dem_hang_ngay(ten, **k)
		finally:
			frappe.set_user(truoc)
	if (kq or {}).get("name"):
		nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	return kq


@ca("v1078 thật: bếp không có quyền kho chốt phiếu Đếm hôm nay thì tồn đổi ngay, sổ cái đúng tiền, đúng chiều, đúng tài khoản")
def _vao_so_ngay():
	cty = cong_ty()
	kho = _kho(cty)
	thieu, thua, het, chua = [_mon("NVLT-KT1078" + x) for x in "ABCD"]
	for m, gia in ((thieu, 400), (thua, 200), (het, 100), (chua, 50)):
		if not khong_nem("nhập " + m, lambda m=m, gia=gia: _phieu(cty, kho, m, 100, "Material Receipt", gia)):
			return
	time.sleep(1.2)
	dung("người bếp không có quyền lập phiếu điều chỉnh", not frappe.has_permission("Stock Reconciliation", "create", user=_nguoi_bep()))
	p = _phieu_dem(kho, [(thieu, 90, 1), (thua, 130, 1), (het, 0, 1), (chua, 0, 0)])
	kq = khong_nem("chốt phiếu", lambda: _chot(p.name))
	if not kq:
		return
	la("vào sổ luôn", (kq.get("da_ghi"), kq.get("ly_do")), (1, None))
	p.reload()
	la("phiếu đã ghi sổ, nối phiếu điều chỉnh", (p.trang_thai, p.stock_reconciliation), ("Đã ghi sổ", kq.get("name")))
	la("tồn theo số đếm, món chưa đếm giữ nguyên", [_ton(m, kho) for m in (thieu, thua, het, chua)], [90, 130, 0, 100])
	la("đơn giá không bị kéo lệch", [flt(frappe.db.get_value("Bin", {"item_code": m, "warehouse": kho}, "valuation_rate")) for m in (thieu, thua)], [400, 200])
	# Thiếu 10 x 400 + hết 100 x 100 - thừa 30 x 200 = thiếu ròng 8.000 đ
	tk = _tk_thu()
	gl = frappe.get_all("GL Entry", filters={"voucher_type": "Stock Reconciliation", "voucher_no": kq["name"], "is_cancelled": 0},
		fields=["account", "debit", "credit"])
	rong = {}
	for g in gl:
		rong[g.account] = rong.get(g.account, 0) + flt(g.debit) - flt(g.credit)
	la("Nợ tài khoản chênh lệch 8.000", round(rong.pop(tk, 0)), 8000)
	la("Có đúng một tài khoản kho 8.000", [round(v) for v in rong.values()], [-8000])
	dung("đối ứng là tài khoản kho", all(frappe.db.get_value("Account", a, "account_type") == "Stock" for a in rong))
	lai = _chot(p.name)
	la("bấm lại không sinh phiếu thứ hai", (lai.get("name"), frappe.db.count("Stock Reconciliation Item", {"item_code": thieu, "docstatus": 1})), (kq["name"], 1))


@ca("v1078 thật: món chưa có giá vốn thì không ghi nửa chừng, phiếu giữ số đếm; phiếu lập tay không vào sổ bằng cửa này")
def _khong_ghi_duoc():
	cty = cong_ty()
	kho = _kho(cty)
	co, moi = _mon("NVLT-KT1078E"), _mon("NVLT-KT1078F")
	khong_nem("nhập", lambda: _phieu(cty, kho, co, 100, "Material Receipt", 400))
	time.sleep(1.2)
	p = _phieu_dem(kho, [(co, 80, 1), (moi, 5, 1)])
	kq = khong_nem("chốt", lambda: _chot(p.name))
	p.reload()
	la("chưa vào sổ, có lý do", ((kq or {}).get("da_ghi"), "giá vốn" in str((kq or {}).get("ly_do"))), (0, True))
	la("số đếm còn, không đổi tồn", (p.trang_thai, flt(p.items[0].so_luong), _ton(co, kho)), ("Chờ duyệt", 80, 100))
	# Phiếu máy lập từ nút Đếm hôm nay mang dấu, người bếp lưu số vẫn còn dấu; gọi
	# thẳng cửa tạo phiếu theo lịch (không qua nút) thì không có dấu.
	for may_chia in (True, False):
		tao = khong_nem("máy lập phiếu", lambda: kiem_ke._tao_phieu_lich(kho, 10, may_chia=may_chia)) or {}
		nen._DA_TAO.append(("Phieu Kiem Ke", tao.get("name")))
		m = frappe.get_doc("Phieu Kiem Ke", tao.get("name"))
		m.items[0].so_luong = 80
		m.save(ignore_permissions=True)
		la("dấu máy chia còn sau khi lưu", int(frappe.db.get_value("Phieu Kiem Ke", m.name, "vgb_may_chia") or 0), int(may_chia))
	p = _phieu_dem(kho, [(co, 80, 1)])
	kq = khong_nem("chốt khi kế toán chưa chọn tài khoản", lambda: _chot(p.name, da_chon=False))
	la("chờ kế toán chọn tài khoản", ((kq or {}).get("da_ghi"), "tài khoản chênh lệch" in str((kq or {}).get("ly_do")), _ton(co, kho)), (0, True, 100))
	# Lập tay, gõ ghi chú giống phiếu máy chia và gửi kèm dấu: máy chủ xoá dấu.
	gia = _phieu_dem(kho, [(co, 80, 1)], may_chia=0)
	gia.reload()
	gia.vgb_may_chia = 1
	gia.save(ignore_permissions=True)
	gia.reload()
	la("dấu gửi kèm bị xoá", int(gia.vgb_may_chia or 0), 0)
	for ten in (gia.name, _phieu_dem(kho, [(co, 80, 1)], ghi_chu="Kiểm kê cuối tháng mẫu").name):
		try:
			_chot(ten)
			chan = False
		except frappe.ValidationError:
			chan = True
		la("phiếu lập tay bị từ chối, tồn giữ nguyên", (chan, _ton(co, kho)), (True, 100))
