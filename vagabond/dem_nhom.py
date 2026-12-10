"""Đếm bản ghi theo nhóm bằng frappe.get_all, một nguồn cho cả app (v769).

Sự cố 10/12/2026: Frappe v16 trên site chặn hàm SQL viết dạng chuỗi trong fields
("count(name) as so"), nút Gửi món của Chat tư vấn khách báo "Chưa tải được món".
Bench CI lúc đó vẫn cho qua nên không bắt được. Mọi chỗ đếm theo nhóm gọi hàm này,
viết đếm bằng cú pháp dict {"COUNT": "name", "as": ...} mà Frappe v16 yêu cầu.
Ca thu_dem_nhom_769 chốt không còn chỗ nào viết hàm SQL dạng chuỗi trong fields.
"""

import frappe


def truong_dem(ten="so"):
	"""Ô đếm số bản ghi theo cú pháp dict của Frappe v16. THUẦN."""
	return {"COUNT": "name", "as": ten}


def dem_theo(doctype, cot, filters=None, or_filters=None):
	"""{giá trị cột: số bản ghi} trong phạm vi lọc, đếm ở máy chủ cơ sở dữ liệu."""
	kw = {}
	if or_filters:
		kw["or_filters"] = or_filters
	ra = {}
	for r in frappe.get_all(doctype, filters=filters or {}, fields=[cot, truong_dem("so")], group_by=cot,
			limit_page_length=0, **kw):
		ra[r.get(cot)] = int(r.get("so") or 0)
	return ra
