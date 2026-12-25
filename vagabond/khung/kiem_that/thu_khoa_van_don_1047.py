"""v1047 trên ERPNext thật: chỉ mục mã Pancake còn nguyên sau khi Frappe đồng bộ lại bảng, và lượt kéo đơn
nhả khoá trước từng đơn. Chỉ dùng vận đơn giả do ca tạo, không commit."""
from contextlib import ExitStack
from unittest.mock import patch

import frappe

from vagabond import van_don as vd
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_dong_bo_237 import don, tao


def _co_chi_muc(dt, cot):
	return len(frappe.db.sql("show index from `tab%s` where Column_name=%%s and Seq_in_index=1" % dt, cot))


@ca("v1047: bản vá tạo đúng một chỉ mục mã Pancake trên hoá đơn, chạy lại không thêm, Frappe đồng bộ lại bảng không gỡ")
def _chi_muc():
	# Nền bench đã chạy bản vá rồi updatedb trước khi vào ca; ở đây chạy lại phải yên.
	from vagabond.patches import v1047_chi_muc_ma_pancake as v

	dung("nền có ô mã Pancake", frappe.db.exists("Custom Field", {"dt": v.DT, "fieldname": v.O}))
	khong_nem("bản vá lần một", v.execute)
	khong_nem("bản vá lần hai", v.execute)
	la("một chỉ mục", _co_chi_muc(v.DT, v.O), 1)
	la("ô đã khai chỉ mục nên lần đồng bộ sau không gỡ", frappe.db.get_value("Custom Field", {"dt": v.DT, "fieldname": v.O}, "search_index"), 1)


@ca("v1047: vận đơn có chỉ mục mã Pancake và ngày giao")
def _chi_muc_van_don():
	la("đủ hai ô", [bool(_co_chi_muc("Van Don", c)) for c in ("pancake_id", "ngay_giao")], [True, True])


@ca("v1047: nhả khoá trước từng đơn, lúc nhả thì đơn trước đã lưu đủ ngày và món; đơn hỏng không kéo theo đơn khác")
def _nha_tung_don():
	a, b = tao(), tao()
	oa, ob = don(a), don(b)
	thay = []

	def nha():
		thay.append((str(frappe.db.get_value("Van Don", a.name, "ngay_giao")) != str(a.ngay_giao),
			frappe.db.count("Van Don Mon", {"parent": a.name})))

	with ExitStack() as st:
		st.enter_context(patch.object(vd, "cfg", lambda: frappe._dict(pancake_shop_id="THU")))
		st.enter_context(patch.object(vd, "key", lambda *x: "THU"))
		st.enter_context(patch.object(vd, "_keo_don_giao", lambda *x: [oa, ob]))
		st.enter_context(patch.object(vd, "_bo_sung_don_da_co", lambda ds, *x, **k: ds))
		ra = vd._dong_bo_pancake_ruot(str(a.ngay_giao), nha_khoa=nha)
	la("không lỗi", ra["loi"], [])
	la("trước đơn một chưa đổi, trước đơn hai đơn một đã trọn", thay, [(False, 2), (True, 1)])


@ca("v1053: bản vá tạo đúng một chỉ mục cho mã đơn hiển thị và mã tham chiếu, chạy lại không thêm")
def _chi_muc_1053():
	from vagabond.patches import v1053_chi_muc_hoa_don as v

	khong_nem("chạy lại bản vá", v.execute)
	la("mỗi ô một chỉ mục", [_co_chi_muc("Sales Invoice", o) for o in v.CAC_O], [1, 1])
	la("đã khai trên ô", [frappe.db.get_value("Custom Field", {"dt": "Sales Invoice", "fieldname": o}, "search_index") for o in v.CAC_O], [1, 1])
