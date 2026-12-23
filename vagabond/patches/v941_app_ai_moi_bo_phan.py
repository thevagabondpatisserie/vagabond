"""v941 (anh Việt 22/12/2026 "các bộ phận khác có làm được đâu mà em kêu là tự do"): App AI thuộc phân hệ
chung của mọi bộ phận. App AI lưu từ v917 tới v940 mang phân hệ thu_mua (lúc đó tạo app chỉ mở cho Thu mua):
chuyển sang chung để chia sẻ theo bộ phận dùng phép quyền mới, chủ app mất vai Thu mua vẫn dùng được.

Chỉ đổi dòng loai app_ai còn phân hệ thu_mua; app So giá, Theo dõi giá giữ thu_mua. Chạy lại không đổi gì.
Không commit giữa lượt cập nhật site (luật bản vá)."""
import frappe

DT = "Vagabond Atelier App"


def execute(ds_app=None):
	"""ds_app: ca bench truyền app của ca để không đụng app thật trên site."""
	try:
		if not frappe.db.table_exists(DT):
			return 0
		loc = {"loai": "app_ai", "phan_he": "thu_mua"}
		if ds_app is not None:
			if not ds_app:
				return 0
			loc["name"] = ["in", list(ds_app)]
		ten = frappe.get_all(DT, filters=loc, pluck="name", limit_page_length=0)
		for n in ten:
			frappe.db.set_value(DT, n, "phan_he", "chung", update_modified=False)
		return len(ten)
	except Exception:
		# Bản vá hỏng không được chặn cả lần migrate.
		frappe.log_error(frappe.get_traceback(), "patches: v941 App AI sang phân hệ chung")
		return 0
