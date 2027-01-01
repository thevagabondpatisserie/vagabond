"""v1332 trên Frappe THẬT: không ai tự đổi bộ phận, kho phụ trách của tài khoản mình qua frappe.client.set_value.

30/12/2026 một thủ kho lập phiếu, chọn bộ phận bếp, tài khoản thành người bếp và hết bị giữ Ra ca. Người trong ca là giả.
"""
import uuid

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


@ca("v1332 thật: tự đổi bộ phận hay kho phụ trách của mình bị chặn; sửa ô khác của mình vẫn được; quản trị đổi cho người khác được")
def _tu_doi():
	from frappe.client import set_value

	email = "kt1332-%s@example.invalid" % uuid.uuid4().hex[:8]
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người Thử", "enabled": 1, "send_welcome_email": 0,
		"roles": [{"role": "Stock User"}]}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	cu = frappe.session.user
	try:
		frappe.set_user(email)
		for o in ("custom_phong_ban", "custom_bo_phan", "custom_kho_phu_trach"):
			try:
				set_value("User", email, o, "Bộ phận thử 1332")
				dung("tự đổi %s phải bị chặn" % o, False)
			except frappe.PermissionError as e:
				frappe.clear_messages()
				dung("%s: %s" % (o, e), "Quản lý người dùng" in str(e))
		khong_nem("sửa tên của mình", lambda: set_value("User", email, "first_name", "Người Thử Hai"))
		la("tên đã lưu", frappe.db.get_value("User", email, "first_name"), "Người Thử Hai")
	finally:
		frappe.set_user(cu)
	khong_nem("quản trị lưu tài khoản người khác", lambda: set_value("User", email, "custom_kho_phu_trach", ""))
