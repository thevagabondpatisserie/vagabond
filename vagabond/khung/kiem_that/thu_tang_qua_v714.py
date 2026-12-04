"""v714: đơn tặng khách VIP tự gắn Hàng tặng cho hoá đơn nháp, trên ERPNext thật (cổng kế toán H10.5).

Đường mới: đơn tặng lên Pancake, giao xong về app thành hoá đơn nháp, hệ thống tự chọn phương thức Hàng
tặng (lý do mang mã phiếu tặng quà). Ca chốt: tờ vẫn NHÁP, vào hàng Chờ duyệt, KHÔNG có bút toán nào. Ghi
sổ và hoá đơn điện tử chỉ chạy sau khi giám đốc bấm Duyệt (`hang_tang.duyet`), đường đó có ca #227.

Chạy trong điểm lưu của nen.py. Đợt, phiếu và hoá đơn đều tạo riêng cho ca, mã đơn giả; hàm cập nhật chỉ
đọc phiếu của đợt thử nên phiếu thật không bị đọc hay sửa.
"""

import frappe
from frappe.utils import add_days, random_string, today

from vagabond import hang_tang, tang_qua_don
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _mot, ca, cong_ty, la, mot_kho


def _hoa_don_nhap(ma_don):
	cty = cong_ty()
	mon = _mot("Item", {"is_sales_item": 1, "is_stock_item": 0, "disabled": 0, "is_fixed_asset": 0})
	khach = _mot("Customer", {"disabled": 0, "is_internal_customer": 0, "vgb_hang": ["!=", "OWNER"]})
	if not mon or not khach:
		frappe.throw("Cần món bán và khách hàng để dựng đơn thử v714.")
	hd = frappe.new_doc("Sales Invoice")
	hd.company = cty
	hd.customer = khach
	hd.posting_date = today()
	hd.due_date = today()
	hd.currency = "VND"
	hd.conversion_rate = 1
	hd.update_stock = 0
	hd.ignore_pricing_rule = 1
	# Khai VAT tường minh như fixture #227: bench cài mới không có mẫu thuế bán hàng mặc định.
	from vagabond.hang_tang_so_cai import tai_khoan
	hd.set("taxes", [])
	hd.taxes_and_charges = None
	hd.append("taxes", {"charge_type": "On Net Total", "account_head": tai_khoan(cty, "33311", "Liability"),
		"rate": 8, "description": "VAT ca kiểm v714", "included_in_print_rate": 1})
	hd.append("items", {"item_code": mon, "qty": 1, "rate": 650000, "warehouse": mot_kho(cty)})
	if hd.meta.has_field("custom_pancake_display_id"):
		hd.custom_pancake_display_id = ma_don
	hd.flags.ignore_permissions = True
	hd.insert(ignore_permissions=True)
	nen._DA_TAO.append((hd.doctype, hd.name))
	return hd, mon


def _phieu(ma_don, mon):
	nhom = _mot("Vagabond Nhom Khach VIP", {})
	if not nhom:
		frappe.throw("Cần một nhóm khách VIP để dựng phiếu thử v714.")
	dot = frappe.new_doc("Vagabond Dot Tang Qua")
	dot.ma_dot = "THU-V714-" + random_string(6).upper()
	dot.ten_dot = "Đợt thử v714"
	dot.insert(ignore_permissions=True)
	nen._DA_TAO.append((dot.doctype, dot.name))
	p = frappe.new_doc("Vagabond Tang Qua VIP")
	p.dot = dot.name
	p.phan_loai = nhom
	p.ten_khach = "Khách Giả V714"
	p.bo_phan_lam = "Sales"
	p.tt_tang = "Chua tang"
	p.tt_lien_he = "Chua lien he"
	p.ngay_giao = add_days(today(), 3)
	p.append("mon", {"mon": mon, "so_luong": 1})
	p.insert(ignore_permissions=True)
	nen._DA_TAO.append((p.doctype, p.name))
	# Gắn đơn giả thẳng vào sổ: đường lên đơn thật gọi Pancake, ca này chỉ kiểm bước sau khi đơn về.
	frappe.db.set_value(p.doctype, p.name, {"don_pancake": ma_don, "don_pancake_id": "id-" + ma_don,
		"don_trang_thai": tang_qua_don.TT_DON_DA_LEN, "tt_tang": "Dang xu ly"})
	return dot, frappe.get_doc(p.doctype, p.name)


@ca("v714 H10.5: đợt mới mặc định Đang chạy; cập nhật đợt gắn Hàng tặng cho hoá đơn nháp của đơn tặng, lý do mang mã phiếu, tờ vẫn nháp, Chờ duyệt, không bút toán")
def _gan_hang_tang():
	ma_don = "GIA714" + random_string(6).upper()
	hd, mon = _hoa_don_nhap(ma_don)
	dot, p = _phieu(ma_don, mon)
	that = lambda: frappe.get_all("Vagabond Tang Qua VIP", filters={"dot": ["!=", dot.name]},
		fields=["name", "modified", "tt_tang", "don_pancake"], order_by="name asc", limit_page_length=0)
	truoc = that()
	la("đợt mới không khai trạng thái thì là Đang chạy", frappe.db.get_value(dot.doctype, dot.name, "trang_thai_dot"), "Dang chay")
	kq = tang_qua_don._cap_nhat_dot(dot.name)
	hd.reload()
	la("một hoá đơn được gắn", kq.get("gan_tang"), 1)
	la("phương thức Hàng tặng, loại VIP", (hd.vgb_pt_thanh_toan, hd.vgb_tang_loai), ("Hàng tặng", "vip"))
	la("lý do mang mã phiếu tặng quà làm bằng chứng", p.name in (hd.vgb_tang_ly_do or ""), True)
	la("tờ vẫn nháp và đứng ở Chờ duyệt", (hd.docstatus, hd.get("vgb_tang_duyet")), (0, hang_tang.TT_CHO))
	la("không có bút toán nào trước khi giám đốc duyệt",
		frappe.db.count("GL Entry", {"voucher_type": "Sales Invoice", "voucher_no": hd.name}), 0)
	la("phiếu giữ đơn, chưa đổi trạng thái tặng (vận đơn chưa giao)",
		frappe.db.get_value(p.doctype, p.name, ["don_pancake", "tt_tang"]), (ma_don, "Dang xu ly"))
	kq2 = tang_qua_don._cap_nhat_dot(dot.name)
	la("chạy lại: không gắn lần hai", kq2.get("gan_tang"), 0)
	la("phiếu thật ngoài đợt thử giữ nguyên", that(), truoc)
