"""v1066: tệp của hoá đơn điện tử đầu vào lỡ mang loại giấy "Chứng từ khác" và thiếu tên đối tác, vì
bảng loại giấy chưa có MInvoice Invoice. Xoá tên hồ sơ của đúng các dòng đó để nhịp đặt tên làm lại.

Chỉ đụng hai ô tên hiển thị; tệp, tên gốc, chứng từ và sổ sách giữ nguyên. Chạy lại không đổi gì thêm."""

import frappe

from vagabond import ten_ho_so as th


def execute(chi=None):
	"""chi: chỉ xét các dòng File này (ca kiểm trên site thật)."""
	if not th.cot():
		return
	frappe.db.sql("""update `tabFile` set `{t}` = '', `{l}` = '' where attached_to_doctype = 'MInvoice Invoice'
		and `{l}` = 'chung-tu' {c}""".format(t=th.O_TEN, l=th.O_LOAI, c="and name in %(chi)s" if chi else ""),
		{"chi": tuple(chi or ())})
