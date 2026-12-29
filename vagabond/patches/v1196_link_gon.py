"""v1196 (anh Việt 29/12/2026): bỏ /banh, /banh# trong link gửi khách.

Chữ dùng lại nhiều lần còn ghi link kiểu cũ thì đổi sang link gọn (link_gon.chu_gon): chân bài của
chủ đề bài đăng, câu mẫu của Chat tư vấn khách, câu mẫu trợ lý học. Chỉ đổi đúng phần link; bài đã đăng,
tin đã gửi, bài đang soạn không đụng. Link cũ vẫn mở được. Chạy lại không đổi gì.
"""

CD = "Vagabond Cai Dat Hop Thu"
BANG = (("Vagabond Chu De Bai", "cta"), ("Vagabond Cau Mau Tro Ly", "cau"), ("Vagabond Muc So Tay Tro Ly", "noi_dung"))


def execute(chi=None):
	"""chi: ca bench đưa {doctype: [tên bản ghi của ca]}, chỉ đọc và sửa đúng các bản đó; bản cập nhật để None."""
	import frappe
	from vagabond.link_gon import chu_gon

	for dt, o in BANG:
		if not frappe.db.table_exists(dt):
			continue
		loc = {o: ["like", "%thevagabondpatisserie.com%"]}
		if chi is not None:
			loc["name"] = ["in", chi.get(dt) or [""]]
		for r in frappe.get_all(dt, filters=loc, fields=["name", o], limit_page_length=0):
			moi = chu_gon(r[o])
			if moi != r[o]:
				frappe.db.set_value(dt, r["name"], o, moi, update_modified=False)
	if frappe.db.exists("DocType", CD):
		cu = frappe.db.get_single_value(CD, "so_tay") or ""
		moi = chu_gon(cu)
		if moi != cu:
			frappe.db.set_single_value(CD, "so_tay", moi, update_modified=False)
		frappe.clear_document_cache(CD, CD)
