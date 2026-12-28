# -*- coding: utf-8 -*-
"""v1133 chạy THẬT: phiếu yêu cầu sản xuất còn mã đã gộp và tắt vẫn lập được kế hoạch sản xuất.

28/12/2026 nhịp 00:00 hỏng vì mã sỉ đã tắt còn trong phiếu yêu cầu mở (ERPNext để trống đơn vị tính).
Mọi món, công thức, phiếu yêu cầu, dòng ánh xạ là của ca, tự lùi về điểm lưu. Không đụng phiếu yêu
cầu thật nào của site.
"""

import uuid
from unittest import mock as um

import frappe
from frappe.utils import add_days, today

from vagabond import gop_ma_si as gms
from vagabond import ke_hoach_sx as khsx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _uom
from vagabond.khung.kiem_that.thu_tu_lam_cap_duoi_648 import _bom


def _ycsx(dong, ngay):
	kho = frappe.db.get_value("Warehouse", {"company": nen.cong_ty(), "is_group": 0, "disabled": 0}, "name")
	d = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Manufacture", "company": nen.cong_ty(),
		"transaction_date": today(), "schedule_date": ngay,
		"items": [{"item_code": ma, "qty": sl, "schedule_date": ngay, "warehouse": kho, "uom": _uom(),
			"conversion_factor": 1} for ma, sl in dong]})
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Material Request", d.name))
	d.submit()
	return d


@ca("v1133 thật CỔNG CHẶN: phiếu yêu cầu có mã sỉ đã gộp và tắt, mã tắt không ánh xạ, mã thường: kế hoạch lưu được, dòng gộp sang mã mới đủ đơn vị tính và công thức, giữ tham chiếu dòng phiếu, dòng không mã thay bỏ riêng")
def _ma_ngung():
	tag = uuid.uuid4().hex[:8]
	cty, uom = nen.cong_ty(), _uom()
	nvl = _mon_thu("KT1133-NVL-%s" % tag)
	cu, moi, tat, thuong = (_mon_thu("KT1133-%s-%s" % (x, tag)) for x in ("CU", "MOI", "TAT", "TP"))
	bom = {m: _bom(m, cty, [{"item_code": nvl, "qty": 1, "uom": uom, "rate": 1000}]).name for m in (cu, moi, tat, thuong)}
	ngay = add_days(today(), 1)
	mr = _ycsx([(thuong, 5), (cu, 20), (tat, 7)], ngay)
	ax = frappe.get_doc({"doctype": "Anh Xa Ma Si", "ma_si": cu, "ma_goc": moi, "hoat_dong": 1})
	ax.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Anh Xa Ma Si", ax.name))
	for m in (cu, tat):
		frappe.db.set_value("Item", m, "disabled", 1)
		frappe.clear_document_cache("Item", m)
	frappe.clear_cache(doctype="Item")
	dong_mr = {d.item_code: d.name for d in mr.items}
	# Đi đúng đường nút Lập kế hoạch và nhịp nửa đêm (lap), chỉ thu nguồn phiếu yêu cầu về phiếu của ca.
	goc = khsx.ycsx_can_lam
	with um.patch.object(khsx, "ycsx_can_lam", lambda *a, **k: [d for d in goc(*a, **k) if d.name == mr.name]), \
			um.patch.object(khsx, "_phieu_cua_ngay", lambda n: None):
		kq = khsx.lap(ngay, chay_that=1)
	la("lập được", kq.get("ok"), 1)
	nen._DA_TAO.append(("Production Plan", kq["ten"]))
	doc = frappe.get_doc("Production Plan", kq["ten"])
	r = sorted((d.item_code, d.stock_uom, d.bom_no, float(d.planned_qty), d.material_request_item) for d in doc.po_items)
	la("hai dòng: mã thường và mã mới, giữ dòng phiếu", r, sorted([
		(thuong, frappe.db.get_value("Item", thuong, "stock_uom"), bom[thuong], 5.0, dong_mr[thuong]),
		(moi, frappe.db.get_value("Item", moi, "stock_uom"), bom[moi], 20.0, dong_mr[cu])]))
	dung("câu trả lời nêu mã đổi và mã bỏ", cu in kq["ma_ngung"] and tat in kq["ma_ngung"] and kq["ma_ngung"] in kq["ghi_chu"])
	la("ghi chú trên phiếu kế hoạch", frappe.get_all("Comment", filters={"reference_doctype": "Production Plan",
		"reference_name": doc.name, "comment_type": "Comment"}, pluck="content"), [kq["ma_ngung"]])
	la("phiếu yêu cầu không bị sửa", sorted((d.item_code, float(d.qty)) for d in frappe.get_doc("Material Request", mr.name).items),
		sorted([(thuong, 5.0), (cu, 20.0), (tat, 7.0)]))


@ca("Codex PR 1116 thật: phiếu yêu cầu đơn vị hộp (1 hộp 6 cái), lệnh trước đã làm 6 cái, còn thiếu 6: mã vẫn là chứng từ mở, gộp mã không tắt")
def _quy_doi():
	tag = uuid.uuid4().hex[:8]
	ma = _mon_thu("KT1133-HOP-%s" % tag)
	hop = next((u for u in frappe.get_all("UOM", pluck="name", limit_page_length=50) if u != _uom()), None)
	dung("bench có đơn vị thứ hai", bool(hop))
	it = frappe.get_doc("Item", ma)
	it.append("uoms", {"uom": hop, "conversion_factor": 6})
	it.save(ignore_permissions=True)
	kho = frappe.db.get_value("Warehouse", {"company": nen.cong_ty(), "is_group": 0, "disabled": 0}, "name")
	ngay = add_days(today(), 1)
	mr = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Manufacture", "company": nen.cong_ty(),
		"transaction_date": today(), "schedule_date": ngay,
		"items": [{"item_code": ma, "qty": 2, "uom": hop, "conversion_factor": 6, "schedule_date": ngay, "warehouse": kho}]})
	mr.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Material Request", mr.name))
	mr.submit()
	dong = mr.items[0]
	la("ERPNext tính 12 cái theo đơn vị kho", float(frappe.db.get_value("Material Request Item", dong.name, "stock_qty")), 12.0)
	# Lệnh 6 cái đã hoàn tất: ERPNext cộng ordered_qty theo đơn vị kho (update_completed_qty).
	frappe.db.set_value("Material Request Item", dong.name, "ordered_qty", 6, update_modified=False)
	la("còn thiếu 6 cái: chưa tắt", gms._dang_mo({ma}), {ma})
	frappe.db.set_value("Material Request Item", dong.name, "ordered_qty", 12, update_modified=False)
	la("đủ 12 cái: tắt được", gms._dang_mo({ma}), set())
