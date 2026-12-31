"""Các ô thêm trên Phiếu giao hàng (Delivery Note) và dòng diễn giải của phiếu.

Phiếu giao hàng của đơn sỉ do banh_si._lap_phieu_giao lập. Màn Xuất bán sỉ (lập phiếu giao
rời, 02/09/2026) đã bỏ ở v1290: anh Việt chốt 31/12/2026, từ ngày có màn chưa lập phiếu nào.
"""

TRUONG_MOI = {
	"Delivery Note": [
		{
			"fieldname": "vgb_nguoi_nhan",
			"label": "Người nhận hàng",
			"fieldtype": "Data",
			"insert_after": "customer_name",
			"description": "Tên người ký nhận bên khách, để đối chiếu khi có tranh chấp.",
		},
		{
			"fieldname": "vgb_hop_dong",
			"label": "Hợp đồng",
			"fieldtype": "Link",
			"options": "Hop Dong Ban Hang",
			"insert_after": "vgb_nguoi_nhan",
			"description": "Đơn giao theo hợp đồng nào, để trống nếu là đơn lẻ.",
		},
		# O DIEN GIAI RIENG (sua 03/09/2026). Phieu giao hang cua ERPNext KHONG
		# co o `remarks` nhu Hoa don hay Phieu kho. Ban v387 ghi vao
		# `doc.remarks` - Frappe im lang bo qua nen ghi chu roi mat - va doc
		# `remarks` trong get_all - MariaDB nem "Unknown column", danh sach
		# phieu do ba lan hom 03/09 ma man chi hien "chua co phieu nao" vi
		# loi bi nuot. Loi cua phien v387, khong phai cua ai khac.
		{
			"fieldname": "vgb_dien_giai",
			"label": "Diễn giải",
			"fieldtype": "Small Text",
			"insert_after": "vgb_hop_dong",
			"description": "Máy ghép từ khách, người nhận và ghi chú lúc lập phiếu trên app.",
		},
	]
}

# Ten o dien giai, banh_si ghi vao day. Mot hang so de khong ai go
# "remarks" lai lan nua.
O_DIEN_GIAI = "vgb_dien_giai"


def dien_giai(ten_khach, nguoi_nhan, ghi_chu):
	"""Dong dien giai in tren phieu giao. Ham THUAN."""
	phan = ["Xuất bán sỉ"]
	if (ten_khach or "").strip():
		phan.append(ten_khach.strip())
	if (nguoi_nhan or "").strip():
		phan.append("Người nhận: %s" % nguoi_nhan.strip())
	dong = " - ".join(phan)
	if (ghi_chu or "").strip():
		dong += ". " + ghi_chu.strip()
	return dong
