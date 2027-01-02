"""v1186 (anh Việt giao 29/12/2026): ghi mốc bắt đầu gắn nhãn Chưa xem ở màn Đơn hàng.

Trước bản này chưa nơi nào ghi ai đã mở đơn. Không có mốc thì mọi đơn cũ bỗng dưng thành Chưa xem. Có mốc rồi thì giữ, chạy lại không đổi."""
import frappe
from frappe.utils import now_datetime


def execute():
	from vagabond.so_don import O_MOC_DON_MOI, moc_don_moi

	if not moc_don_moi():
		frappe.db.set_single_value("Vagabond Settings", O_MOC_DON_MOI, str(now_datetime())[:16])
