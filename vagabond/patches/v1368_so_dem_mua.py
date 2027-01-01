"""v1368 (anh Việt 01/01/2027: "cứ kiểm kê thì nhập luôn mà. Đâu cần duyệt"): số đếm bánh mùa đang nằm chờ quản lý nhận thì cho
vào số luôn. Món lệch hẳn để nguyên, app báo cần đếm lại. Không chạm sổ kho, sổ cái. Không commit (luật bản vá)."""
import frappe


def execute(cac_mua=None):
	"""cac_mua: danh sách mùa của ca kiểm; trống là các mùa đang bán."""
	from vagabond import mua_vu, mua_vu_dem

	ra = []
	for ten in mua_vu.mua_dang_chay(frappe.utils.getdate()) if cac_mua is None else cac_mua:
		frappe.db.savepoint("v1368")
		try:
			ra += mua_vu_dem.nhan_so_cho(frappe.get_doc(mua_vu.DT, ten, for_update=True))
		except Exception:
			# Bản vá hỏng không được chặn cả lần migrate.
			frappe.db.rollback(save_point="v1368")
			frappe.log_error(frappe.get_traceback(), "patches: v1368 số đếm bánh mùa đang chờ")
	return ra
