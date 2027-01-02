"""v1338: bản vá thay ruột hình xem trước cũ, chạy execute() thật trên tệp GIẢ của ca."""
import io
import os

import frappe

from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la
from vagabond.patches import v1334_hinh_xem_truoc_cu as V


def _jpeg_gia():
	"""File đọc ảnh .jpg thật bằng PIL lúc lưu, nên tệp giả phải là JPEG đúng khuôn; điểm ảnh ngẫu nhiên để không trùng tệp nào."""
	from PIL import Image
	ra = io.BytesIO()
	Image.frombytes("RGB", (16, 16), os.urandom(768)).save(ra, "JPEG")
	return ra.getvalue()


@ca("v1338 bản vá thay hình xem trước cũ: địa chỉ giữ nguyên, mã băm đúng tệp mới, bản cũ được cất, tệp thật của site không bị chạm")
def thay_hinh():
	that = frappe.get_site_path("public", "files", V.TEP)
	truoc = V._doc(that) if os.path.isfile(that) else None
	f = frappe.get_doc({"doctype": "File", "file_name": "og-thu-1334.jpg", "content": _jpeg_gia(), "is_private": 0})
	f.flags.ignore_permissions = True
	f.insert()
	_DA_TAO.append(("File", f.name))
	tep = f.file_url.rsplit("/", 1)[-1]
	cu, cat = frappe.get_site_path("public", "files", tep), frappe.get_site_path("private", "files", "cu-v1338-" + tep)
	goc, bam = V._doc(cu), f.content_hash
	try:
		V.execute(tep)
		V.execute(tep)
		moi = V._doc(frappe.get_app_path("vagabond", "public", "images", "xem_truoc", "cu", "dare-to-know.jpg"))
		d = frappe.db.get_value("File", f.name, ["file_url", "content_hash", "file_size"], as_dict=True)
		la("ruột mới, bản cũ cất nguyên", (V._doc(cu) == moi, V._doc(cat) == goc), (True, True))
		la("địa chỉ giữ, cỡ đúng, mã băm đổi", (d.file_url, d.file_size, d.content_hash != bam), (f.file_url, len(moi), True))
		frappe.db.set_value("File", f.name, {"content_hash": bam, "file_size": 1}, update_modified=False)
		V.execute(tep)
		la("tệp đã mới mà bản ghi còn cũ: chạy lại thì bản ghi đúng", tuple(frappe.db.get_value("File", f.name, ["content_hash", "file_size"])), (d.content_hash, len(moi)))
		V.execute("khong-co-1334.jpg")
		la("tệp thật của site nguyên vẹn", V._doc(that) if os.path.isfile(that) else None, truoc)
	finally:
		if os.path.exists(cat):
			os.remove(cat)
