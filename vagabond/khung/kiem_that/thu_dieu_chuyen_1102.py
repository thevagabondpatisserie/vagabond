"""v1102 ca TÍCH HỢP: phiếu điều chuyển kho không còn đi qua Sales.

Script, phiếu, vận đơn đều GIẢ, tên riêng của ca; script thật trên site không bị đụng. Mọi thứ
lùi về điểm lưu.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond import so_don, van_don, xep_tuyen
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that import thu_tra_thieu_639 as t639
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _don, _la_nguoi, _nguoi
from vagabond.patches import v1102_tat_van_don_noi_bo as ban_va

NGAY_XA = 3720


@ca("v1102 thật: bản vá tắt đoạn tự sinh vận đơn, phiếu điều chuyển ghi sổ sau đó không sinh gì; chạy lại không đổi thêm")
def _ban_va():
	ten = "KT1102-" + frappe.generate_hash(length=10)
	ct, kho_di, kho_nhan, a, _b = t639._nen()
	t639._nhap(ct, a, kho_di, 5)
	ma = """if doc.items and doc.items[0].item_code == %r:
    frappe.get_doc({"doctype": "Van Don", "ma_don": doc.name, "khach": "KT1102", "ngay_giao": doc.posting_date,
        "trang_thai": "Chờ giao", "kenh": "Shipper nội bộ"}).insert(ignore_permissions=True)
""" % a
	# Không đưa bảng tra chứa script chưa commit vào bộ nhớ đệm chung (cùng cách ca #243).
	cache = frappe.client_cache
	lay_goc, dat_goc, xoa_goc, da_xoa = cache.get_value, cache.set_value, cache.delete_value, []

	def lay(k, *x, **kw):
		return None if k == "server_script_map" else lay_goc(k, *x, **kw)

	def dat(k, *x, **kw):
		return None if k == "server_script_map" else dat_goc(k, *x, **kw)

	def xoa(k, *x, **kw):
		da_xoa.append(k)
		return xoa_goc(k, *x, **kw)

	def so_vd(phieu):
		return frappe.db.count("Van Don", {"ma_don": phieu.name})

	script = frappe.get_doc({"doctype": "Server Script", "name": ten, "script_type": "DocType Event", "reference_doctype": "Stock Entry",
		"doctype_event": "After Submit", "disabled": 0, "script": ma})
	try:
		with patch.object(cache, "get_value", lay), patch.object(cache, "set_value", dat), patch.object(cache, "delete_value", xoa), \
				patch.object(ban_va, "TEN", ten):
			script.insert(ignore_permissions=True)
			nen._DA_TAO.append((script.doctype, script.name))
			truoc = khong_nem("ghi sổ lúc còn đoạn tự sinh", lambda: t639._chuyen(ct, [(a, 1)], kho_di, kho_nhan))
			la("đang tự sinh vận đơn", so_vd(truoc), 1)
			da_xoa.clear()
			khong_nem("chạy bản vá", ban_va.execute)
			la("đã tắt", frappe.db.get_value("Server Script", ten, "disabled"), 1)
			la("nội dung giữ nguyên để bật lại được", frappe.db.get_value("Server Script", ten, "script").strip(), ma.strip())
			dung("xoá bảng tra trong bộ nhớ đệm", "server_script_map" in da_xoa)
			sau = khong_nem("ghi sổ sau bản vá", lambda: t639._chuyen(ct, [(a, 1)], kho_di, kho_nhan))
			la("không sinh vận đơn nữa", so_vd(sau), 0)
			la("vận đơn cũ còn nguyên", so_vd(truoc), 1)
			khong_nem("chạy lại", ban_va.execute)
			la("vẫn tắt", frappe.db.get_value("Server Script", ten, "disabled"), 1)
		with patch.object(ban_va, "TEN", ten + "-khong-co"):
			khong_nem("site không có script này", ban_va.execute)
	finally:
		if frappe.db.exists("Server Script", ten):
			frappe.db.set_value("Server Script", ten, "disabled", 1)
		cache.delete_value("server_script_map")


@ca("v1102 thật: vận đơn kho cũ ẩn khỏi mọi màn của Sales; nhân viên giao hàng đã nhận thì vẫn thấy; bản ghi giữ nguyên")
def _an_khoi_sales():
	ngay = str(add_days(nowdate(), NGAY_XA))
	giao, sales = _nguoi("Shipper"), _nguoi("Sales User")
	khach = _don("K1", ngay, trang_thai="Đang giao", shipper=giao, chuyen="KT1102-1")
	cho = _don("K2", ngay, trang_thai="Chờ giao")
	kho = _don("K3", ngay, trang_thai="Đang giao", la_dieu_chuyen=1, shipper=giao, chuyen="KT1102-2")
	kho_cho = _don("K4", ngay, trang_thai="Chờ giao", la_dieu_chuyen=1)

	def sales_xem():
		la("màn Đơn hàng Madeleine", sorted(r["vd"] for r in so_don.danh_sach(ngay, ngay)["rows"] if r.get("vd")), sorted([khach, cho]))
		la("màn Vận đơn", sorted(r["name"] for r in van_don.danh_sach(ngay)), sorted([khach, cho]))
		la("số đếm bộ lọc", van_don.bo_loc(ngay)["tong"], 2)
		la("chuyến đang chạy", [c["chuyen"] for c in van_don.chuyen_dang_chay(ngay)], ["KT1102-1"])
		with patch.object(xep_tuyen, "_toa_do", lambda d, c: None):
			la("xếp tuyến", [x["ma_don"] for x in xep_tuyen.de_xuat_tuyen(ngay)["bo_qua"]], ["KT942-K2"])

	_la_nguoi(sales, sales_xem)
	_la_nguoi(giao, lambda: la("người giao vẫn thấy tờ đã nhận", sorted(r["name"] for r in van_don.danh_sach(ngay)), sorted([khach, kho])))
	la("bản ghi cũ giữ nguyên", [frappe.db.get_value("Van Don", x, "trang_thai") for x in (kho, kho_cho)], ["Đang giao", "Chờ giao"])
	# Ô loai_van_don chỉ có trên site: kiểm trên một ô chữ trống khác rằng phép "khác" không bỏ dòng trống.
	la("ô trống không bị phép lọc khác bỏ mất", frappe.get_all("Van Don", filters={"name": cho, "chuyen": ["!=", "Nội bộ"]}, pluck="name"), [cho])
