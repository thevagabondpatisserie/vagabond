"""Anh Việt 01/01/2027: "Vẫn có những link mà cái thumbnail nó còn bị cũ nè em. Rà soát đổi lại hết đi".

Trang đã trả hình mới từ v1318, nhưng Zalo lưu thẻ theo địa chỉ link: link từng gửi trước đó vẫn trỏ về tệp
/files/og-vagabond-app.jpg (nền xanh robin). Thay RUỘT tệp đó bằng "dare to know" mới, giữ nguyên địa chỉ.
Bản cũ cất ở private/files, chạy lại không đè lên bản cất. Không có tệp, không ghi được thì bỏ qua: thiếu một hình không được làm
hỏng lượt cập nhật site.
"""

import hashlib
import os
import shutil

import frappe

TEP = "og-vagabond-app.jpg"


def execute(tep=TEP):
	moi = frappe.get_app_path("vagabond", "public", "images", "xem_truoc", "cu", "dare-to-know.jpg")
	cu = frappe.get_site_path("public", "files", tep)
	cat = frappe.get_site_path("private", "files", "cu-v1334-" + tep)
	try:
		if not os.path.isfile(cu):
			return
		thay_ruot(cu, moi, cat)
	except OSError as loi:
		print("v1334: chưa thay được hình xem trước cũ:", loi)
		return
	with open(moi, "rb") as f:
		ruot = f.read()
	# Ghi cả khi tệp đã mang hình mới: lượt trước có thể đổi xong tệp rồi mới lỗi ở bước này.
	# Frappe nhận ra tệp trùng bằng mã băm: để mã cũ thì ai tải lại đúng hình cũ sẽ bị trỏ nhầm sang hình mới.
	for ten in frappe.get_all("File", filters={"file_url": "/files/" + tep}, pluck="name"):
		frappe.db.set_value("File", ten, {"content_hash": hashlib.md5(ruot, usedforsecurity=False).hexdigest(), "file_size": len(ruot)}, update_modified=False)


def thay_ruot(cu, moi, cat):
	"""THUẦN với Frappe: cất bản cũ rồi chép bản mới vào đúng địa chỉ cũ. Trả True khi có thay."""
	if not os.path.isfile(cu) or _doc(cu) == _doc(moi):
		return False
	if not os.path.exists(cat):
		_chep(cu, cat)
	_chep(moi, cu)
	return True


def _chep(tu, den):
	"""Chép ra tệp tạm rồi đổi tên: đứt giữa chừng không để lại tệp dở ở địa chỉ thật."""
	tam = den + ".v1334"
	shutil.copyfile(tu, tam)
	os.replace(tam, den)


def _doc(duong):
	with open(duong, "rb") as f:
		return f.read()
