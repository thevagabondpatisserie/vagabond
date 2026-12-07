"""Trang một bài /blog/<slug> (v728). Bài nháp, bài hẹn giờ chưa tới giờ trả 404 với khách và Google;
Marketing xem thử được bằng ?xem_thu=1 (trang mang noindex). Đường link cũ của bài chuyển 301 sang
link mới. Phép dựng trang ở blog.trang_bai."""
import frappe

from vagabond import blog, don_web, noi_dung_web, trang_khach

no_cache = 1
base_template_path = "www/vgb-blog-bai.html"


def nhan():
	"""Sổ nhãn đã xuất bản; đọc hỏng thì chữ mặc định, trang vẫn dựng."""
	try:
		return noi_dung_web.nhan_cong_khai()
	except Exception:
		frappe.log_error(title="Blog: không đọc được sổ nhãn", message=frappe.get_traceback())
		return {}


def gan(context, tr, loai, khong_index=False):
	"""Gắn phần chung của hai trang Blog: thẻ head (title, mô tả, canonical, og, phân trang), dữ liệu cấu
	trúc, nội dung in sẵn và chân trang. Chữ đã thoát ở blog.py; thẻ head thoát ở đây."""
	e = blog.e
	context.tieu_de = e(tr["title"])
	context.mo_ta = e(tr["description"])
	# Không đặt tên "canonical": Frappe tự ghi đè biến đó bằng địa chỉ của nó (bench #668 bắt được).
	context.duong_chuan = e(tr["canonical"])
	context.anh = e(tr.get("anh") or blog.GOC + "/assets/vagabond/web_order/og-banh.jpg")
	context.og_loai = loai
	context.truoc = e(tr.get("prev") or "")
	context.sau = e(tr.get("next") or "")
	context.ngay_dang = e(tr.get("ngay_dang") or "")
	context.ngay_sua = e(tr.get("ngay_sua") or "")
	context.khong_index = khong_index
	context.json_ld = tr["ld"]
	context.noi_dung = tr["html"]
	# v735: chân trang theo bản vẽ (logo, câu chân trang), kèm dòng pháp nhân và chính sách như mọi trang khách.
	try:
		phap_ly = trang_khach.chan_trang_html(don_web.PHAP_NHAN, {}, noi_dung_web.chinh_sach_dang_hien())
	except Exception:
		phap_ly = ""
	context.chan_trang = blog.chan_trang(blog._chu(nhan()), phap_ly)


def _co_quyen_xem_thu():
	return frappe.session.user != "Guest" and bool({"Marketing", "System Manager"} & set(frappe.get_roles()))


def get_context(context):
	frappe.local.no_cache = 1
	context.no_cache = 1
	slug = str(frappe.form_dict.get("vgb_slug") or "").strip()
	xem_thu = str(frappe.form_dict.get("xem_thu") or "") == "1" and _co_quyen_xem_thu()
	ds = blog.bai_cong_khai()
	bai = next((x for x in ds if x["slug"] == slug), None)
	if not bai and xem_thu:
		d = frappe.get_all(blog.DT_BAI, filters={"slug": slug}, fields=blog.O_BAI, limit_page_length=1, ignore_permissions=True)
		bai = blog.bai_tu_ban_ghi(d[0]) if d else None
	if not bai:
		moi = next((x for x in ds if slug in (x.get("slug_cu") or [])), None)
		if moi:
			frappe.local.flags.redirect_location = blog.duong_bai(moi["slug"])
			raise frappe.Redirect
		raise frappe.PageDoesNotExistError
	chu_de = {c.name: c for c in blog.chu_de_ds()}
	nh = nhan()
	try:
		zalo = don_web.lien_he().get("zalo") or ""
	except Exception:
		zalo = ""
	tr = blog.trang_bai(bai, chu_de.get(bai.get("chu_de")), blog.mon_cua_bai(bai.get("mon")), blog.doc_tiep(ds, bai), chu_de, nh, zalo)
	gan(context, tr, "article", khong_index=bai not in ds)
	return context
