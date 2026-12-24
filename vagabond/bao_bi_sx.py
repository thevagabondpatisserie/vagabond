# -*- coding: utf-8 -*-
"""v1023 (tên tệp ca kiểm giữ 1015) Bao bì trong công thức thành phẩm trừ ở KHO NHẬN BÁNH (anh Việt chốt 24/12/2026).

VÌ SAO
------
Công thức Bûche có hộp và túi (nhóm Bao bì, đúng QT-32: bao bì chỉ ở công thức bánh
thành phẩm). Pastry làm bánh nhập thẳng Kho Sales. ERPNext lấy MỌI dòng nguyên liệu
của lệnh từ cùng một kho của lệnh (WorkOrder.set_required_items ưu tiên
source_warehouse của lệnh trước kho ghi ở dòng công thức), tức kho nguyên liệu Pastry.
Nhưng hộp, túi không bao giờ về Pastry: Kho tổng 307 chuyển sang Sales giữ. Khải
phải xoá tay hai dòng bao bì trước khi ghi phiếu hoàn tất.

LUẬT: dòng bao bì của lệnh, của phiếu hoàn tất lấy từ kho nhập thành phẩm, khi kho đó
KHÔNG phải kho bếp (Kho Sales, kho điểm bán). Bánh nhập kho bếp thì giữ như cũ.

Hai chỗ, cùng một phép thuần `kho_bao_bi`:
- Lệnh sản xuất (validate): dòng bao bì của required_items đặt kho nguồn bằng kho
  thành phẩm, để phiếu hoàn tất dựng ra (Desk lẫn app) đã đúng kho từ đầu.
- Phiếu kho Manufacture (before_validate): lệnh mở trước bản này vẫn mang kho bếp ở
  dòng bao bì, nên phiếu đổi lại lần nữa. Chỉ đổi dòng đang ở KHO BẾP; lệnh đi qua kho
  dở dang (skip_transfer = 0, hoặc from_wip_warehouse = 1) thì cả lệnh lẫn phiếu không
  đụng, vì nguyên liệu lấy từ kho dở dang (`qua_kho_do_dang`, một nguồn với màn lệnh).
- Hook phiếu chạy TRƯỚC hai hook chọn lô, mã thay thế (lo_hang) để chúng đọc tồn ở
  kho nhận bánh, không ở kho bếp.
- `doc_lenh`: app /bep đọc lệnh qua hàm này (thay frappe.client.get). Lệnh đã nộp trước
  bản này vẫn ghi kho bếp ở dòng bao bì; hàm trả lệnh với dòng bao bì đã theo cùng luật,
  CHỈ trong bản đọc, không lưu gì, để bước kiểm tồn và phiếu xin kho tổng của app khớp
  với kho phiếu sẽ trừ (Codex PR 990 vòng 2).
"""

import frappe

from vagabond.kho_san_xuat import bep_cua_kho

NHOM_BAO_BI_GOC = "Bao bì"


# ------------------------------------------------------------ phần thuần


def kho_bao_bi(kho_thanh_pham):
	"""THUẦN: kho trừ bao bì của một lệnh. None là giữ kho đang có.

	Bánh nhập kho không phải kho bếp (Kho Sales, kho điểm bán) thì bao bì lấy ở đó.
	"""
	k = (kho_thanh_pham or "").strip()
	if not k or bep_cua_kho(k) is not None:
		return None
	return k


def qua_kho_do_dang(skip_transfer, from_wip_warehouse):
	"""THUẦN: lệnh lấy nguyên liệu từ kho dở dang (WIP) chứ không thẳng từ kho nguồn."""
	return not skip_transfer or bool(from_wip_warehouse)


def doi_dong(dong, la_bao_bi, kho, o_kho, chi_kho_bep=False):
	"""THUẦN: đặt `o_kho` của các dòng bao bì về `kho`. Trả [(mã, kho cũ)].

	dong: list dict-like có item_code và ô kho. la_bao_bi(mã) -> bool.
	chi_kho_bep: chỉ đổi dòng đang ở kho bếp (phiếu kho), không đụng kho khác.
	"""
	if not kho:
		return []
	doi = []
	for d in dong or []:
		ma = d.get("item_code")
		cu = d.get(o_kho) or ""
		if not ma or cu == kho or not la_bao_bi(ma):
			continue
		if chi_kho_bep and bep_cua_kho(cu) is None:
			continue
		# Dòng con của Frappe (Document) không nhận gán kiểu d[o] = ...; bản dict (phiếu dựng
		# từ make_stock_entry, frappe._dict hay dict thường) thì gán theo khoá.
		if isinstance(d, dict):
			d[o_kho] = kho
		else:
			setattr(d, o_kho, kho)
		doi.append((ma, cu))
	return doi


# ------------------------------------------------------------ phần chạm hệ


def _bo_loc_bao_bi(cac_ma):
	"""Hàm la_bao_bi cho một lượt: mã thuộc nhóm Bao bì hoặc nhóm con."""
	cac_ma = sorted({m for m in cac_ma if m})
	if not cac_ma:
		return lambda m: False
	goc = frappe.db.get_value("Item Group", NHOM_BAO_BI_GOC, ["lft", "rgt"], as_dict=True)
	if not goc:
		return lambda m: False
	nhom = set(frappe.get_all("Item Group", filters={"lft": [">=", goc.lft], "rgt": ["<=", goc.rgt]},
		pluck="name"))
	cua = dict(frappe.get_all("Item", filters={"name": ["in", cac_ma]}, fields=["name", "item_group"], as_list=1))
	return lambda m: cua.get(m) in nhom


def _dat_kho_lenh(doc, chi_kho_bep):
	"""Đặt kho dòng bao bì của một lệnh theo luật. Trả [(mã, kho cũ)]."""
	if qua_kho_do_dang(doc.get("skip_transfer"), doc.get("from_wip_warehouse")):
		return []
	kho = kho_bao_bi(doc.get("fg_warehouse"))
	dong = doc.get("required_items") or []
	if not kho or not dong:
		return []
	return doi_dong(dong, _bo_loc_bao_bi([d.get("item_code") for d in dong]), kho, "source_warehouse",
		chi_kho_bep=chi_kho_bep)


def lenh_dat_kho(doc, method=None):
	"""Hook validate Work Order: dòng bao bì lấy từ kho nhập thành phẩm."""
	if doc.docstatus != 0:
		return
	_dat_kho_lenh(doc, chi_kho_bep=False)


@frappe.whitelist()
def doc_lenh(ten):
	"""App /bep đọc một lệnh sản xuất. Như frappe.client.get (cùng kiểm quyền đọc), thêm:
	lệnh đã nộp mà dòng bao bì còn ở kho bếp thì bản trả về mang kho nhận bánh. Không lưu."""
	doc = frappe.get_doc("Work Order", ten)
	doc.check_permission("read")
	if doc.docstatus == 1:
		_dat_kho_lenh(doc, chi_kho_bep=True)
	return doc.as_dict()


def _dat_kho_phieu(doc):
	"""Đặt kho dòng bao bì của một phiếu Manufacture (Document hay dict). Trả (kho, [(mã, kho cũ)])."""
	if (doc.get("docstatus") or 0) != 0 or (doc.get("purpose") or "") != "Manufacture":
		return None, []
	dong = doc.get("items") or []
	tp = next((d.get("t_warehouse") for d in dong if d.get("is_finished_item") and d.get("t_warehouse")), None)
	kho = kho_bao_bi(tp)
	if not kho:
		return None, []
	lenh = doc.get("work_order")
	if lenh:
		w = frappe.db.get_value("Work Order", lenh, ["skip_transfer", "from_wip_warehouse"], as_dict=True) or {}
		if qua_kho_do_dang(w.get("skip_transfer"), w.get("from_wip_warehouse")):
			return None, []
	nl = [d for d in dong if d.get("s_warehouse") and not d.get("is_finished_item") and not d.get("is_scrap_item")]
	return kho, doi_dong(nl, _bo_loc_bao_bi([d.get("item_code") for d in nl]), kho, "s_warehouse", chi_kho_bep=True)


def phieu_dat_kho(doc, method=None):
	"""Hook before_validate Stock Entry Manufacture: dòng bao bì ở kho bếp về kho nhận bánh."""
	kho, doi = _dat_kho_phieu(doc)
	if doi:
		frappe.msgprint("Bao bì trừ ở kho nhận bánh %s: %s." % (kho, ", ".join(m for m, _ in doi)),
			title="Máy đặt kho bao bì", indicator="blue")


@frappe.whitelist()
def phieu_tu_lenh(work_order_id, qty=None):
	"""App /bep dựng phiếu hoàn tất từ lệnh (thay gọi thẳng make_stock_entry của ERPNext).

	Cùng make_stock_entry, thêm: dòng bao bì đã theo kho nhận bánh NGAY trong bản trả về,
	nên khi ghi hỏng vì thiếu hàng, dòng xin kho tổng app dựng từ bản này đúng kho phiếu trừ
	(Codex PR 990 vòng 3). Không lưu gì; quyền do make_stock_entry của ERPNext kiểm."""
	from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

	se = make_stock_entry(work_order_id, "Manufacture", qty)
	_dat_kho_phieu(se)
	return se
