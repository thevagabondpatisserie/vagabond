# -*- coding: utf-8 -*-
"""v1358 (anh Việt 01/01/2027: "Quét những tin nào mà chưa rep ấy em"): bản cũ bỏ các tin máy xếp "để biết" dù giám đốc chưa đáp, và mốc đọc đã trôi qua.
Lùi mốc về lúc bật để lượt chạy kế tiếp đọc lại mọi cuộc một lần. Chỉ đọc: tin cũ không được soạn hay gửi lại (zalo_gd._ghi_cuoc)."""

import frappe

DT = "Vagabond Zalo Giam Doc"


def execute():
	if frappe.db.exists("DocType", DT):
		frappe.db.set_single_value(DT, "moc", 0, update_modified=False)
