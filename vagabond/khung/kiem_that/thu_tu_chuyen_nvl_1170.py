"""v1170 chạy thật trong điểm lưu: lượt đêm tự chuyển nguyên liệu bếp thiếu (anh Việt 28/12/2026).

Cùng tiệm giả của v1134: một bánh ổ ăn 330 NVL giá 1.000 (4 ruột C1 ăn 200, 4 bánh khuôn C2 ăn
400, 2 bánh ổ ăn 60). Một chai NVL là 300. Phiếu chuyển là Stock Entry thật: đối chiếu tồn, sổ cái
hai kho, chi phí (cổng kế toán H10.5). Kho tổng, Lab trong ca là kho riêng của ca, không đọc kho thật.
"""
from unittest.mock import patch

import frappe
from frappe.utils import today

from vagabond import kho_san_xuat as ksx
from vagabond import may_ghi_sx as M
from vagabond import tu_chuyen_nvl as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _luu, _so
from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _ban, _dung, _phieu_may, _sach_may, _so_lenh
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _ton

CHAI = 300


def _khai_chai(ma):
	"""Khai trên món: mua theo chai 300. Ghi thẳng dòng quy đổi, không qua hook đặt mã, đặt tên."""
	u = _luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1170 chai " + frappe.generate_hash(length=6)})).name
	frappe.get_doc({"doctype": "UOM Conversion Detail", "parent": ma, "parenttype": "Item", "parentfield": "uoms",
		"uom": u, "conversion_factor": CHAI, "idx": 9}).db_insert()
	frappe.db.set_value("Item", ma, "purchase_uom", u, update_modified=False)
	frappe.clear_document_cache("Item", ma)


def _phieu_xin(w, kho_xuat, so):
	mr = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Material Transfer", "company": w.cty,
		"transaction_date": today(), "schedule_date": today(), "set_from_warehouse": kho_xuat, "set_warehouse": w.bep,
		"items": [{"item_code": w.nvl, "qty": so, "schedule_date": today(), "from_warehouse": kho_xuat, "warehouse": w.bep}]})
	mr.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Material Request", mr.name))
	mr.submit()
	return mr


def _phieu_chuyen(ma):
	return frappe.db.sql("""select s.name, s.vgb_may_ghi_sx may, sum(d.transfer_qty) sl from `tabStock Entry` s
		join `tabStock Entry Detail` d on d.parent = s.name
		where s.docstatus = 1 and s.purpose = 'Material Transfer' and d.item_code = %s group by s.name order by s.creation""",
		(ma,), as_dict=True)


def _dem(w, hd, tong=None, lab=None):
	"""Một lượt đêm, Kho tổng và Lab là kho của ca. Kho không có thì để tên không tồn tại."""
	_bat(M.O_TU)
	with patch.object(ksx, "KHO_GOC", tong or "KT1170 khong co"), patch.object(T, "_kho_nguon", lambda: [k for k in (tong, lab) if k]):
		return M.chay(chi_hd=[hd.name], dem={}, commit=False)


@ca("v1170 bếp thiếu 260, Kho tổng còn 1000 (chai 300): đi đúng một chai, nối phiếu xin đang chờ, Nợ kho bếp / Có Kho tổng 300.000, không chạm chi phí; bánh ghi đủ")
@_sach_may
def _nguyen_chai():
	w = _dung(nvl=400, tong=1000)
	_khai_chai(w.nvl)
	mr = _phieu_xin(w, w.tong, 100)
	hd = _ban(w, 2)
	kq = _dem(w, hd, tong=w.tong)
	la("ghi đủ 2: %r" % kq.get("chua"), (kq.get("da"), kq.get("chua")), ({(w.tp, w.kho_tp): 2.0}, {}))
	pc = _phieu_chuyen(w.nvl)
	la("một phiếu, một chai, mang dấu máy", [(float(p.sl), p.may) for p in pc], [(300.0, 1)])
	la("Kho tổng 1000 - 300, bếp 400 + 300 - 660", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (700.0, 40.0))
	gl = _gl("Stock Entry", pc[0].name)
	tk_tong = frappe.db.get_value("Warehouse", w.tong, "account")
	la("Nợ kho bếp, Có Kho tổng", (_so(gl, w.tk_bep), _so(gl, tk_tong)), (300000.0, -300000.0))
	la("chỉ hai tài khoản kho", {d.account for d in gl}, {w.tk_bep, tk_tong})
	se = frappe.get_doc("Stock Entry", pc[0].name)
	la("100 nối phiếu xin, 200 dòng riêng", sorted((float(r.qty), r.get("material_request") or "") for r in se.items),
		[(100.0, mr.name), (200.0, "")])
	mr.reload()
	la("phiếu xin xong, kho không giao lần hai", (float(mr.per_ordered), mr.status), (100.0, "Transferred"))
	la("giá thành bánh đúng 2 x 330.000", _so(_gl("Stock Entry", _phieu_may(w.tp)[0]), w.tk_tp), 660000.0)
	r = M.cho_bao_cao(today(), today())
	la("báo cáo nêu phần chuyển", [(float(x["sl"]), x["tu"], x["den"]) for x in r["chuyen"] if x["ma"] == w.nvl], [(300.0, w.tong, w.bep)])
	dung("ghi chú nói máy chuyển", "Máy tự ghi đêm" in (se.remarks or "") and "Chuyển nguyên liệu" in (se.remarks or ""))


@ca("v1170 các kho cộng lại không đủ một bánh: không phiếu chuyển, không lệnh nào còn lại, tồn giữ nguyên, vẫn nêu lý do thiếu")
@_sach_may
def _khong_du():
	w = _dung(nvl=100, tong=150)
	_khai_chai(w.nvl)
	hd = _ban(w, 1)
	kq = _dem(w, hd, tong=w.tong)
	la("không ghi", kq.get("da"), {})
	dung("lý do: %r" % kq["chua"], "chưa đủ nguyên liệu" in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])
	la("không để lại phiếu, lệnh", (_phieu_chuyen(w.nvl), _so_lenh(w)), ([], [0, 0, 0]))
	la("tồn giữ nguyên", (_ton(w.nvl, w.bep), _ton(w.nvl, w.tong)), (100.0, 150.0))


@ca("v1170 hàng ở Lab: chuyển đúng số thiếu 260, không theo chai; phiếu xin Kho tổng 100 đang chờ được đối trừ")
@_sach_may
def _lab():
	w = _dung(nvl=400, tong=1000)
	_khai_chai(w.nvl)
	mr = _phieu_xin(w, w.kho_tp, 100)  # xin kho khác, hàng lấy từ "Lab" của ca
	hd = _ban(w, 2)
	kq = _dem(w, hd, lab=w.tong)
	mr.reload()
	la("phiếu xin kho khác cũng xong", (float(mr.per_ordered), mr.status), (100.0, "Transferred"))
	la("ghi đủ 2: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	la("tổng chuyển 260", sum(float(p.sl) for p in _phieu_chuyen(w.nvl)), 260.0)
	la("Lab còn 740, bếp hết", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (740.0, 0.0))


@ca("v1170 món chưa khai quy cách ở Kho tổng: máy không tự chuyển, bánh chờ")
@_sach_may
def _chua_khai():
	w = _dung(nvl=100, tong=1000)
	hd = _ban(w, 1)
	with patch.object(T, "_quy_cach_cua", lambda cac: {m: T.quy_cach({"dvt": "Gram", "he_so": 1}, "Gram") for m in cac}):
		kq = _dem(w, hd, tong=w.tong)
	la("không ghi, không chuyển", (kq.get("da"), _phieu_chuyen(w.nvl), _ton(w.nvl, w.tong)), ({}, [], 1000.0))


# Mọi ca đọc, ghi Cài đặt RIÊNG, không chạm Cài đặt của site thử (loại 15).
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
