# -*- coding: utf-8 -*-
"""Cửa đọc site cho GitHub Actions (anh Việt 16/12/2026).

Workflow `.github/workflows/kiem-site.yml` gọi `bao_cao` bằng khoá API của một
tài khoản riêng chỉ có vai VAI_GIAM_SAT. Hàm CHỈ ĐỌC: Error Log, Patch Log,
Scheduled Job Log từ một mốc giờ, trạng thái bộ hẹn giờ và phiên bản app. Mọi
chuỗi trả ra đều đi qua giam_sat_may_thuan (không nội dung lỗi thô, không tên
bản ghi, không dữ liệu khách), vì log job của repo công khai ai cũng đọc được.

Hàm không ghi gì lên site và không gửi tin nào.
"""

import frappe

from vagabond import giam_sat_may_thuan as T

# Tên khớp vai_cua_hang.BANG_VAI (ca thu_giam_sat_may chốt).
VAI_GIAM_SAT = "VGB - Giám sát máy"
VAI_DUOC_DOC = (VAI_GIAM_SAT, "System Manager")


def _duoc_doc():
	if frappe.session.user in (None, "", "Guest"):
		return False
	vai = set(frappe.get_roles(frappe.session.user) or [])
	return bool(vai.intersection(VAI_DUOC_DOC))


def _doc(doctype, fields, moc, loc=None):
	"""Đọc tối đa TRAN_DONG dòng từ mốc. Trả (dòng, tổng, bị cắt)."""
	dk = [["creation", ">=", moc]] + list(loc or [])
	tong = frappe.db.count(doctype, filters=dk)
	dong = frappe.get_all(
		doctype,
		filters=dk,
		fields=fields,
		order_by="creation desc",
		limit_page_length=T.TRAN_DONG,
	)
	return dong, tong, tong > len(dong)


def _phien_ban():
	kq = {"frappe": getattr(frappe, "__version__", "")}
	try:
		import erpnext

		kq["erpnext"] = getattr(erpnext, "__version__", "")
	except Exception:
		kq["erpnext"] = ""
	try:
		import vagabond

		kq["vagabond"] = getattr(vagabond, "__version__", "")
	except Exception:
		kq["vagabond"] = ""
	return {k: T.lam_sach(v) for k, v in kq.items()}


def _hen_gio_tat():
	try:
		from frappe.utils.scheduler import is_scheduler_disabled

		return 1 if is_scheduler_disabled() else 0
	except Exception:
		return None


@frappe.whitelist(methods=["GET"])
def bao_cao(tu_luc=None):
	"""Bản tóm tắt đã làm sạch cho GitHub Actions. CHỈ ĐỌC.

	tu_luc: mốc giờ site 'YYYY-MM-DD HH:MM' (giờ Việt Nam). Rỗng là 24 giờ qua.
	"""
	if not _duoc_doc():
		frappe.throw("Tài khoản này không có vai %s." % VAI_GIAM_SAT, frappe.PermissionError)

	from frappe.utils import now_datetime

	bay_gio = now_datetime()
	try:
		moc, bi_keo = T.doc_moc(tu_luc, bay_gio)
	except ValueError as e:
		frappe.throw(str(e))

	loi, tong_loi, cat_loi = _doc(
		"Error Log", ["method", "error", "reference_doctype", "creation"], moc
	)
	ban_va, tong_ban_va, cat_ban_va = _doc("Patch Log", ["patch", "skipped", "creation"], moc)
	hong, tong_hong, cat_hong = _doc(
		"Scheduled Job Log", ["scheduled_job_type", "creation"], moc, [["status", "=", "Failed"]]
	)

	return {
		"luc_site": bay_gio.strftime("%Y-%m-%d %H:%M:%S"),
		"tu_luc": moc.strftime("%Y-%m-%d %H:%M:%S"),
		"moc_bi_keo_ve_7_ngay": 1 if bi_keo else 0,
		"phien_ban": _phien_ban(),
		"hen_gio_tat": _hen_gio_tat(),
		"loi": {"tong": tong_loi, "bi_cat": 1 if cat_loi else 0, "nhom": T.gom_loi(loi)},
		"ban_va": {"tong": tong_ban_va, "bi_cat": 1 if cat_ban_va else 0, "ds": T.ds_ban_va(ban_va)},
		"tac_vu_hong": {"tong": tong_hong, "bi_cat": 1 if cat_hong else 0, "nhom": T.gom_tac_vu_hong(hong)},
	}
