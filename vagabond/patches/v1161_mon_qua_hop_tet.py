"""v1161 (anh Việt 28/12/2026): khăn tặng hộp Tết là một món trong đơn, không phải dòng ghi chú.

Khai Món quà trong kho cho mùa đang bán có tặng khăn, rồi xếp các đơn ERP đang giữ suất vào hàng chờ để việc nền
đổi dòng ghi chú thành món quà 0 đ. Tiền khách phải trả của các đơn không đổi. Không chạm đơn Pancake, hoá đơn, sổ cái, kho."""
import frappe

MA, MON = "BASS00069", "BPKG00054"


def ap(ma, mon):
	dem = {"mua": 0, "don": 0}
	if not frappe.db.exists("Item", {"name": mon, "disabled": 0, "is_sales_item": 1}):
		return dem
	for m in frappe.db.sql("select name from `tabVagabond Mua Vu` where qua_ma_hang = %s and ifnull(qua_ten, '') != '' "
		"and ifnull(qua_mon, '') = '' and tinh_trang = 'Dang ban'", (ma,), pluck=True):
		frappe.db.set_value("Vagabond Mua Vu", m, "qua_mon", mon, update_modified=False)
		dem["mua"] += 1
		for s in frappe.get_all("Vagabond Suat Qua", filters={"mua": m, "trang_thai": "Đang giữ suất", "ghi_chu": "Đã ghi",
			"pancake_id": ["like", "VGB%"]}, pluck="name", limit_page_length=0):
			frappe.db.set_value("Vagabond Suat Qua", s, {"ghi_chu": "Chờ ghi", "lan_loi": 0}, update_modified=False)
			dem["don"] += 1
	return dem


def execute():
	print("v1161_mon_qua_hop_tet: %s" % ap(MA, MON))
