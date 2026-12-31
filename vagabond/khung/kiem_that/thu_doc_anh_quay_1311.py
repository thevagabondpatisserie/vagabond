"""v1315 ca TÍCH HỢP: danh sách món gửi AI khi chụp đơn app đọc đúng trên ERPNext thật.

Mặt hàng, hoá đơn GIẢ, của riêng ca, lùi lại sau ca. Không đụng mặt hàng thật trên site."""

import frappe
from frappe.utils import add_days, nowdate

from vagabond import doc_anh_quay as q
from vagabond.khung.kiem_that.nen import _mot, ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_hai_ma_bill_1190 import _bill


def _mon():
	d = frappe.get_doc({"doctype": "Item", "item_code": "KT1311-" + chu_thu().upper(), "item_name": "Món thử 1311", "item_group": _mot("Item Group", {"is_group": 0}),
		"stock_uom": _mot("UOM", {"enabled": 1}), "is_stock_item": 0, "is_sales_item": 1})
	d.flags.ignore_mandatory = d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	return d.name


@ca("v1315 thật: danh sách món chụp đơn có món vừa bán, món mới tạo; bỏ món đã tắt và món lâu không bán")
def _ds():
	def co():
		return ma in [m["ma"] for m in q.ds_mon()]
	# Lập bill trước: _bill lấy mặt hàng mới nhất trên site, lập sau thì bill dính luôn món của ca.
	hd = _bill()[0]
	ma = _mon()
	dung("món mới tạo, chưa bán lần nào", co())
	frappe.db.set_value("Item", ma, "creation", add_days(nowdate(), -300), update_modified=False)
	dung("món cũ lâu không bán thì không gửi", not co())
	frappe.db.set_value("Sales Invoice Item", {"parent": hd}, "item_code", ma, update_modified=False)
	frappe.db.set_value("Sales Invoice", hd, "posting_date", nowdate(), update_modified=False)
	dung("món cũ vừa có bill thì gửi", co())
	frappe.db.set_value("Sales Invoice", hd, "posting_date", add_days(nowdate(), -120), update_modified=False)
	dung("bill quá 90 ngày thì thôi", not co())
	frappe.db.set_value("Sales Invoice", hd, "posting_date", nowdate(), update_modified=False)
	frappe.db.set_value("Item", ma, "disabled", 1, update_modified=False)
	dung("đã tắt thì không gửi", not co())
	la("không có phí giao", [m for m in q.ds_mon() if m["ma"] == q.MA_PHI_GIAO], [])
