"""Ghi một mốc chung của máy (tabDefaultValue) mà KHÔNG xoá bộ nhớ đệm của cả site.

Vì sao: `frappe.db.set_global`, `frappe.db.set_default` và `frappe.defaults.set_global_default` ghi xong gọi
`frappe.clear_cache()`, tức xoá mọi khoá Redis của site. Tới 26/12/2026 hai việc nền 15 phút (suc_khoe.quet,
doi_soat_thu.doc_dinh_ky) ghi giờ chạy bằng cách đó, nên 8 lần mỗi giờ mọi màn phải tính lại từ đầu: người mở
Kiểm bánh chờ kéo Pancake 5-7 giây, trang khách 2-7 giây, cờ "đã báo, 6 giờ nữa mới báo lại" mất giữa chừng.

Dòng ghi và cách đọc (`frappe.db.get_global`, `frappe.db.get_default`) giữ nguyên. Chỉ xoá đúng bản nhớ của
bảng mốc đó.
"""

import frappe

CHUNG = "__global"
MAC_DINH = "__default"


def ghi(khoa, gia_tri, cha=CHUNG):
	"""Ghi mốc `khoa`. `cha`: CHUNG thay set_global, MAC_DINH thay set_default. Không commit."""
	gt = "" if gia_tri is None else str(gia_tri)
	co = frappe.db.sql("select name, defvalue from `tabDefaultValue` where defkey=%s and parent=%s for update",
		(khoa, cha))
	if len(co) == 1:
		if co[0][1] == gt:
			return
		frappe.db.sql("update `tabDefaultValue` set defvalue=%s, modified=%s where name=%s", (gt, frappe.utils.now(), co[0][0]))
	else:
		if co:
			frappe.db.sql("delete from `tabDefaultValue` where defkey=%s and parent=%s", (khoa, cha))
		frappe.get_doc({"doctype": "DefaultValue", "parent": cha, "parenttype": "__default",
			"parentfield": "system_defaults", "defkey": khoa, "defvalue": gt}).insert(ignore_permissions=True)
	_quen(cha)
	# Người khác đọc giữa lúc này và lúc commit sẽ nhớ lại giá trị cũ: xoá thêm lần nữa sau commit.
	frappe.db.after_commit.add(lambda: _quen(cha))
	frappe.db.after_rollback.add(lambda: _quen(cha))


def _quen(cha):
	frappe.client_cache.delete_value("defaults::%s" % cha)
