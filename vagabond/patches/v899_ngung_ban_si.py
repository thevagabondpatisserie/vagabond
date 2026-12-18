"""v899: chuyển các món đã bấm "Thôi bán" cho khách sỉ trước v890 sang danh sách Ngừng bán.

Nút Thôi bán cũ khoá hạn dòng giá riêng của khách tới hôm qua (không xoá). Từ v890 khách sỉ
có bảng giá chung nên món đó lại hiện trên trang Bánh sỉ của quán (anh Việt góp ý PR 851,
18/12/2026). Bản vá ghi một dòng Vagabond Si Ngung Ban cho mỗi món như vậy (luật chọn ở
banh_si.thoi_ban_cu). Món đã có dòng Ngừng bán (kể cả đã Bán lại) thì không đụng, nên chạy
lại không đổi gì. Không sửa dòng giá, không commit giữa lượt cập nhật site."""
import frappe


def execute():
	try:
		return nang()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v899 chuyển Thôi bán cũ sang Ngừng bán")
		return 0


def nang(ds_khach=None):
	"""ds_khach: giới hạn vào danh sách khách (ca bench truyền khách của ca). Trả số dòng đã ghi."""
	from vagabond import banh_si, gia_si

	if not frappe.db.table_exists(banh_si.DT_NGUNG):
		return 0
	loc = {"price_list": banh_si.BANG_GIA, "selling": 1, "customer": ["is", "set"]}
	if ds_khach is not None:
		if not ds_khach:
			return 0
		loc["customer"] = ["in", list(ds_khach)]
	rows = frappe.get_all("Item Price", filters=loc,
		fields=["name", "customer", "item_code", "price_list_rate", "valid_from", "valid_upto", "modified"],
		limit_page_length=0)
	theo_khach = {}
	for r in rows:
		theo_khach.setdefault(r.customer, []).append(r)
	if not theo_khach:
		return 0
	den_hd = {}
	if frappe.db.table_exists(gia_si.DT_HD):
		for h in frappe.get_all(gia_si.DT_HD, filters={"khach": ["in", list(theo_khach)], "den_ngay": ["is", "set"]},
				fields=["khach", "mon", "den_ngay"], limit_page_length=0):
			den_hd.setdefault(h.khach, set()).add((h.mon, str(h.den_ngay)))
	da_co = {(r.khach, r.mon) for r in frappe.get_all(banh_si.DT_NGUNG, filters={"khach": ["in", list(theo_khach)]},
		fields=["khach", "mon"], limit_page_length=0)}
	hn = banh_si._hom_nay()
	# Từ v890 nút cũ thành "Bỏ giá hợp đồng" (quán về giá bảng, vẫn bán) và ghi hạn giống hệt:
	# chỉ chuyển dòng sửa trước lúc v890 chạy trên site.
	truoc = moc_v890()
	so = 0
	for kh, ds in theo_khach.items():
		for ma in sorted(banh_si.thoi_ban_cu(ds, hn, den_hd.get(kh, ()), truoc)):
			if (kh, ma) in da_co or not frappe.db.exists("Item", ma):
				continue
			het = max(str(r.valid_upto) for r in ds if r.item_code == ma)
			frappe.get_doc({"doctype": banh_si.DT_NGUNG, "khach": kh, "mon": ma, "dang_ngung": 1,
				"nguon": "Chuyển từ nút Thôi bán cũ (trước v890)", "luc_ngung": het + " 23:59:59"}).insert(ignore_permissions=True)
			so += 1
	return so


def moc_v890():
	"""Lúc bản v890 chạy trên site (dòng Patch Log của dong_bo_cau_truc #v890), None nếu chưa từng chạy."""
	r = frappe.get_all("Patch Log", filters={"patch": "vagabond.patches.dong_bo_cau_truc #v890"},
		fields=["creation"], order_by="creation asc", limit_page_length=1)
	return str(r[0].creation) if r else None
