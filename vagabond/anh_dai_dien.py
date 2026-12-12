"""Ảnh đại diện nhân viên tự đổi (anh Việt 12/12/2026, như iPOS HRM).

Mọi tài khoản đã đăng nhập tự đổi ảnh của CHÍNH MÌNH ở màn Tài khoản (bấm biểu tượng người
góc trên). Máy cắt ảnh vuông giữa khung, thu về 400 x 400 JPEG, ghi vào ô ảnh của tài khoản
(User.user_image) và ô ảnh của hồ sơ Nhân viên (Employee.image) nếu tài khoản đã gắn hồ sơ
nhân sự. Ô Nhân viên đọc ảnh này thay cho chữ cái đầu tên.

Ảnh là tệp công khai, tên ngẫu nhiên (như ảnh đại diện mặc định của Frappe), để mọi màn có ảnh
người dùng đều mở được. Ảnh cũ do màn này tạo thì xoá khi đổi ảnh mới.
"""
import uuid

CANH = 400
KB_TOI_DA = 120
MB_GUI_TOI_DA = 8
O_ANH_USER = "user_image"


def khung_vuong(rong, cao):
	"""THUẦN: (trái, trên, phải, dưới) của khung vuông lớn nhất ở giữa ảnh."""
	rong, cao = int(rong or 0), int(cao or 0)
	c = min(rong, cao)
	if c <= 0:
		return 0, 0, 0, 0
	t = (rong - c) // 2
	tr = (cao - c) // 2
	return t, tr, t + c, tr + c


def ten_tep():
	"""THUẦN: tên tệp ngẫu nhiên, không chứa tên hay email người dùng."""
	return "anh-dai-dien-%s.jpg" % uuid.uuid4().hex[:16]


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402


def _cat_nen(du):
	"""Bytes ảnh gửi lên thành JPEG vuông CANH x CANH, không quá KB_TOI_DA."""
	import io

	from PIL import Image, ImageOps

	from vagabond import ho_so_nhan_su as hs_m
	if hs_m.loai_tep(du[:16]) not in ("jpg", "png", "webp"):
		frappe.throw("Ảnh đại diện chỉ nhận ảnh JPG, PNG hoặc WEBP.")
	try:
		anh = ImageOps.exif_transpose(Image.open(io.BytesIO(du)))
		anh = anh.convert("RGB")
	except Exception:
		frappe.throw("Không đọc được ảnh này. Chụp lại hoặc chọn ảnh khác.")
	anh = anh.crop(khung_vuong(anh.width, anh.height))
	if anh.width > CANH:
		anh = anh.resize((CANH, CANH), Image.LANCZOS)
	for cl in (85, 75, 65, 55):
		b = io.BytesIO()
		anh.save(b, "JPEG", quality=cl, optimize=True)
		if b.tell() <= KB_TOI_DA * 1024:
			return b.getvalue()
	return b.getvalue()


def doi_cho(nguoi, du):
	"""Phần làm của doi_anh (ca bench gọi thẳng với tài khoản giả của ca)."""
	if not nguoi or nguoi == "Guest":
		frappe.throw("Đăng nhập rồi mới đổi được ảnh đại diện.", frappe.PermissionError)
	if len(du or b"") > MB_GUI_TOI_DA * 1024 * 1024:
		frappe.throw("Ảnh lớn hơn %d MB. Chọn ảnh khác." % MB_GUI_TOI_DA)
	jpg = _cat_nen(du or b"")
	if not frappe.db.sql("select name from `tabUser` where name=%s for update", (nguoi,)):
		frappe.throw("Không thấy tài khoản.")
	cu = frappe.db.get_value("User", nguoi, O_ANH_USER) or ""
	f = frappe.get_doc({"doctype": "File", "file_name": ten_tep(), "content": jpg, "is_private": 0,
		"attached_to_doctype": "User", "attached_to_name": nguoi, "attached_to_field": O_ANH_USER})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	frappe.db.set_value("User", nguoi, O_ANH_USER, f.file_url, update_modified=False)
	from vagabond import ho_so_nhan_su as hs_m
	nv = frappe.db.get_value(hs_m.DT, {"nguoi_dung": nguoi}, "nhan_vien")
	if nv and frappe.get_meta("Employee").has_field("image") and frappe.db.exists("Employee", nv):
		frappe.db.set_value("Employee", nv, "image", f.file_url, update_modified=False)
	# Xoá ảnh cũ chỉ khi chính màn này tạo (tên anh-dai-dien-, gắn ô ảnh của đúng tài khoản).
	if cu and cu != f.file_url:
		for ten in frappe.get_all("File", filters={"file_url": cu, "attached_to_doctype": "User", "attached_to_name": nguoi,
				"file_name": ["like", "anh-dai-dien-%"]}, pluck="name"):
			frappe.delete_doc("File", ten, ignore_permissions=True, force=True)
	frappe.clear_cache(user=nguoi)
	return {"anh": f.file_url}


@frappe.whitelist(methods=["POST"])
def doi_anh():
	"""Đổi ảnh đại diện của chính người đang đăng nhập (tệp gửi kèm tên "file")."""
	f = frappe.request.files.get("file") if getattr(frappe, "request", None) and frappe.request.files else None
	if not f:
		frappe.throw("Chưa có ảnh.")
	return doi_cho(frappe.session.user, f.stream.read(MB_GUI_TOI_DA * 1024 * 1024 + 1))


@frappe.whitelist()
def anh_toi():
	"""Ảnh đại diện của người đang đăng nhập (chuỗi rỗng nếu chưa có)."""
	if frappe.session.user == "Guest":
		return {"anh": ""}
	return {"anh": frappe.db.get_value("User", frappe.session.user, O_ANH_USER) or ""}
