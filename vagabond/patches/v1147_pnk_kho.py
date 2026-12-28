"""v1147: tắt đoạn Client Script tự điền "Nhập vào kho" trên phiếu nhập, thay bằng public/js/purchase_receipt.js.

Đoạn cũ (23/07/2026) lấy kho của dòng đầu điền lên đầu phiếu, ERPNext chép xuống MỌI dòng: đơn mua có hàng
về hai kho thì mở phiếu nhập ra là cả phiếu về một kho (Thu mua báo 28/12/2026). Chỉ TẮT, không xoá. Lặp lại được."""

import frappe

DOAN_CU = "PR - Tự điền kho nhập"


def execute():
	if frappe.db.get_value("Client Script", DOAN_CU, "enabled"):
		frappe.db.set_value("Client Script", DOAN_CU, "enabled", 0)
		frappe.clear_cache(doctype="Purchase Receipt")
