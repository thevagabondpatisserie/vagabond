"""v1338 Đơn hàng nằm hẳn trong ERP (anh Việt 01/01/2027: "pancake là dẹp rồi nha").

Công tắc "Bỏ Pancake" không còn trên màn nữa nên phải chắc nó đang bật, không kèm ngày bắt đầu: không ai lỡ tay đưa đơn mới
quay lại Pancake. Ô "Vẫn đọc đơn cũ" KHÔNG đụng ở đây: chuyen_pancake chép xong mọi đơn cũ rồi mới tự tắt ô đó."""

import frappe

CD = "Vagabond Cai Dat Hop Thu"


def execute():
	# Đọc, ghi thẳng bảng Singles: ô chưa lưu lần nào thì không có dòng.
	for o, v in (("bo_pancake", "1"), ("bo_pancake_tu", None)):
		frappe.db.sql("delete from `tabSingles` where doctype=%s and field=%s", (CD, o))
		if v is not None:
			frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", (CD, o, v))
	frappe.clear_document_cache(CD, CD)
	from vagabond import cua_don

	cua_don.quen()
