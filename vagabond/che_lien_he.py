"""Che liên hệ của khách cho người chỉ được thêm ô xem (bảng quyền theo bộ phận).

Che ở máy chủ, trước khi dữ liệu rời hệ: màn chỉ in ra chữ đã che. Ô trống giữ trống để màn còn
nói được "chưa có". THUẦN, không chạm Frappe.
"""

AN = "Đang ẩn. Chỉ Bán hàng và Kế toán xem được."
AN_TEP = "Tệp đang ẩn vì có thông tin liên hệ của khách. Chỉ Bán hàng và Kế toán mở được."

# Tên ô liên hệ trên báo giá, hợp đồng, phiếu thu hợp đồng, bản ghi khách sỉ, vận đơn, phiếu hoàn.
O_LIEN_HE = ("sdt", "sdt_khach", "sdt_nhan", "sdt_giao", "dien_thoai", "dt_ky_a", "vgb_si_sdt", "mobile_no",
	"email", "email_ky_a", "email_gui_toi", "dia_chi", "dia_diem_giao")
# Ghi chú gõ tay hay mang số điện thoại, địa chỉ: bỏ hẳn, không để chữ che.
O_GHI_CHU = ("ghi_chu", "ghi_chu_noi_bo", "ghi_chu_in", "ghi_chu_bep")


def che(d, them=(), bo=()):
	"""Che tại chỗ mọi ô liên hệ có trong `d`; `them`: ô che thêm, `bo`: ô bỏ trống thêm."""
	for k in O_LIEN_HE + tuple(them):
		if d.get(k):
			d[k] = AN
	for k in O_GHI_CHU + tuple(bo):
		if d.get(k):
			d[k] = ""
	return d


def che_khac_biet(ds):
	"""Nhật ký sửa hợp đồng: giá trị cũ, mới của ô liên hệ và ghi chú cũng là liên hệ."""
	for x in ds or []:
		if x.get("truong") in O_LIEN_HE + O_GHI_CHU:
			for k in ("tu", "den"):
				if x.get(k):
					x[k] = AN
	return ds
