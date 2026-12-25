"""v1043 (anh Việt 25/12/2026): tên hộp Tết trên web và quà cho 150 đơn đầu tiên.

Tên thẻ trên web đổi thành Hộp bánh dứa Tết 2027 "Eau de Mùi". Quà: khăn bandana cho 150 đơn đặt trước 30/12/2026,
đúng câu Marketing đang đăng ở banner. Chỉ áp cho mùa đang bán có hộp này; ô nào người đã đổi thì giữ nguyên.
Không chạm đơn hàng, sổ cái hay kho."""
import frappe

MA = "BASS00069"
TEN_CU, TEN_MOI = "Eau de Mùi", 'Hộp bánh dứa Tết 2027 "Eau de Mùi"'
QUA = {"qua_ten": "khăn bandana", "qua_ma_hang": MA, "qua_so_don": 150, "qua_truoc_ngay": "2026-12-30"}


def ap(ma, qua):
	dem = {"ten": 0, "qua": 0}
	for r in frappe.db.sql("""select d.name, d.parent, d.nhom_web, m.qua_ten from `tabVagabond Mua Vu Dong` d
		join `tabVagabond Mua Vu` m on m.name = d.parent
		where d.ma_hang = %s and m.tinh_trang = 'Dang ban'""", (ma,), as_dict=True):
		if " ".join((r.nhom_web or "").split()) == TEN_CU:
			frappe.db.set_value("Vagabond Mua Vu Dong", r.name, "nhom_web", TEN_MOI, update_modified=False)
			dem["ten"] += 1
		if not (r.qua_ten or "").strip():
			frappe.db.set_value("Vagabond Mua Vu", r.parent, qua, update_modified=False)
			dem["qua"] += 1
	return dem


def execute():
	print("v1043_hop_tet_eau_de_mui: %s" % ap(MA, QUA))
