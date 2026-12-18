"""v889: "Bộ phận dùng máy" của sổ Thiết bị đổi từ 3 chữ cứng (Cửa hàng, Bếp, Kho) sang bộ phận
khai ở Nhân sự (Department, bo_phan_chung.py, PR #846). Máy khai trước bản này còn chữ cũ trong
bo_phan_dung: chép chữ cũ sang bo_phan_cu (tin Zalo vẫn đi đúng nhóm), rồi đặt bo_phan_dung là
Department có tên ngắn trùng đúng một dòng, không thì để trống cho Kho chọn lại. Chỉ đụng máy còn
chữ cũ và bo_phan_cu trống, nên chạy lại không đổi gì. Không commit giữa lượt cập nhật site."""
import frappe


def execute():
	try:
		return nang()
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v889 bộ phận dùng máy theo Nhân sự")
		return 0


def nang(ten_may=None):
	"""ten_may: giới hạn vào danh sách máy (ca bench truyền máy của ca). Trả số máy đã nâng."""
	from vagabond import bao_tri, bo_phan_chung

	if not frappe.db.table_exists("Vagabond Thiet Bi"):
		return 0
	meta = frappe.get_meta("Vagabond Thiet Bi")
	if not meta.has_field("bo_phan_cu"):
		return 0
	loc = {"bo_phan_dung": ["in", list(bao_tri.BO_PHAN_CU)]}
	if ten_may is not None:
		if not ten_may:
			return 0
		loc["name"] = ["in", list(ten_may)]
	rows = frappe.get_all("Vagabond Thiet Bi", filters=loc, fields=["name", "bo_phan_dung", "bo_phan_cu"],
		limit_page_length=0)
	if not rows:
		return 0
	ds = bo_phan_chung.ds_bo_phan()
	hop_le = {x["ma"] for x in ds}
	so = 0
	for r in rows:
		if r.bo_phan_dung in hop_le:
			# Department thật trùng tên chữ cũ (vd. "Kho"): giữ nguyên.
			continue
		if r.bo_phan_cu:
			continue
		moi = bao_tri.bo_phan_nang(r.bo_phan_dung, ds)
		frappe.db.set_value("Vagabond Thiet Bi", r.name, {"bo_phan_cu": r.bo_phan_dung, "bo_phan_dung": moi},
			update_modified=False)
		so += 1
	return so
