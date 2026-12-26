"""v1076 trên ERPNext thật: ghi_moc.ghi đọc lại được bằng đường của Frappe và không xoá bộ nhớ đệm của site.

Chỉ dùng khoá mốc và khoá nhớ riêng của ca, không commit, tự dọn khoá nhớ. frappe.clear_cache được thay bằng
bản ghi vết nên ca không bao giờ xoá đệm của site đang chạy."""
from unittest.mock import patch

import frappe

from vagabond import ghi_moc
from vagabond.khung.kiem_that.nen import ca, dung, la


@ca("v1076: ghi mốc đọc lại đúng ngay, bộ nhớ đệm khác còn nguyên; đường cũ của Frappe thì xoá cả bộ đệm")
def _ghi():
	khoa = "ca1076_%s" % frappe.generate_hash(length=8)
	nho, xoa = khoa + "_nho", []
	frappe.cache().set_value(nho, "con", expires_in_sec=120)
	try:
		with patch.object(frappe, "clear_cache", lambda *a, **k: xoa.append((a, k))):
			for cha, doc in ((ghi_moc.CHUNG, frappe.db.get_global), (ghi_moc.MAC_DINH, frappe.db.get_default)):
				la("chưa có mốc", doc(khoa), None)
				for v in ("mot", "hai", "hai", 0):
					ghi_moc.ghi(khoa, v, cha)
					la("đọc lại bằng Frappe", doc(khoa), str(v))
				la("một dòng", frappe.db.count("DefaultValue", {"defkey": khoa, "parent": cha}), 1)
			la("không lần nào xoá đệm", xoa, [])
			la("khoá nhớ khác còn nguyên", frappe.cache().get_value(nho, expires=True), "con")
			frappe.db.set_global(khoa, "ba")
			dung("đường cũ gọi xoá cả bộ đệm", xoa == [((), {"user": None})])
	finally:
		frappe.cache().delete_value(nho)
		ghi_moc._quen(ghi_moc.CHUNG)
		ghi_moc._quen(ghi_moc.MAC_DINH)
