"""v836 bench: cửa đọc tóm tắt cho GitHub Actions chạy trên Frappe và MariaDB thật.

Tầng khung đã kiểm phép làm sạch và cổng vai trên bản giả. Tầng này hỏi điều bản giả không trả lời
được: các cột method, error, reference_doctype (Error Log), patch, skipped (Patch Log),
scheduled_job_type, status (Scheduled Job Log) có thật trên doctype của v16; bộ lọc và frappe.db.count
chạy được; vai thật chặn đúng người.

Dữ liệu giả, riêng của ca (loại 15): ca tạo dòng Patch Log, Scheduled Job Log có nhãn riêng (Error Log thì không: Frappe ghi nó ngoài điểm lưu),
rồi khoá mọi lần đọc của bao_cao vào ĐÚNG tên các dòng đó (bọc _doc thêm bộ lọc name in ...), nên
không đọc dòng thật nào của site. Mọi dòng nằm trong điểm lưu của nen.py, biến mất sau ca."""
from unittest.mock import patch

import frappe

from vagabond import giam_sat_may as GS
from vagabond import vai_cua_hang
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

BI_MAT = ("0912345678", "khach.gia@example.com", "Trần Thị Giả")


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 836",
			"send_welcome_email": 0, "roles": [{"role": r} for r in vai if frappe.db.exists("Role", r)]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _tao(d):
	doc = frappe.get_doc(d)
	doc.flags.ignore_permissions = True
	doc.flags.ignore_links = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((d["doctype"], doc.name))
	return doc.name


@ca("v836 bench: bao_cao đọc đúng cột thật của ba bảng, chỉ dòng của ca, không lộ dữ liệu, vai thật chặn đúng")
def _():
	vai_cua_hang._dung_vai(GS.VAI_GIAM_SAT, 0)
	la("vai không vào Desk", frappe.db.get_value("Role", GS.VAI_GIAM_SAT, "desk_access"), 0)
	# Bench #813: mã băm toàn số (vd. 411034) bị bộ làm sạch che thành [so] nên ca đỏ ngẫu nhiên;
	# đổi chữ số sang chữ cái để nhãn của ca không bao giờ có dãy số dài.
	nhan = "kt836_" + frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijklmnop"))

	ten = {"Error Log": [], "Patch Log": [], "Scheduled Job Log": []}
	# Error Log của Frappe ghi qua kết nối riêng, không lùi theo điểm lưu (bench #805 lần 1 để sót 2 dòng):
	# ca KHÔNG tạo Error Log. Chốt cột thật bằng meta và một lần đọc thật khoá vào tên không tồn tại;
	# phép gom nhóm, làm sạch đã có ca tầng khung.
	meta = frappe.get_meta("Error Log")
	la("cột Error Log có thật", [c for c in ("method", "error", "reference_doctype") if not meta.has_field(c)], [])
	ten["Error Log"].append(nhan + "-khong-co")
	ten["Patch Log"].append(_tao({"doctype": "Patch Log", "patch": "vagabond.patches." + nhan + " #v836"}))
	ten["Scheduled Job Log"].append(_tao({"doctype": "Scheduled Job Log", "scheduled_job_type": nhan + ".quet",
		"status": "Failed", "details": "Trần Thị Giả 0912345678"}))

	goc = GS._doc

	def _chi_cua_ca(doctype, fields, moc, loc=None):
		return goc(doctype, fields, moc, list(loc or []) + [["name", "in", ten[doctype]]])

	cu = frappe.session.user
	may = _nguoi("kiem-836-may@example.invalid", [GS.VAI_GIAM_SAT])
	sales = _nguoi("kiem-836-sales@example.invalid", ["Sales User"])
	try:
		frappe.set_user(sales)
		try:
			GS.bao_cao()
			dung("Sales bị từ chối", False)
		except frappe.PermissionError:
			dung("Sales bị từ chối", True)
		frappe.set_user(may)
		with patch.object(GS, "_doc", _chi_cua_ca):
			kq = GS.bao_cao()
	finally:
		frappe.set_user(cu)

	la("Error Log đọc thật chạy được, khoá vào ca nên rỗng", (kq["loi"]["tong"], kq["loi"]["bi_cat"], kq["loi"]["nhom"]), (0, 0, []))
	la("Patch Log", [b["ban_va"] for b in kq["ban_va"]["ds"]], ["vagabond.patches." + nhan + " #v836"])
	la("tác vụ hỏng", [(t["tac_vu"], t["so_lan"]) for t in kq["tac_vu_hong"]["nhom"]], [(nhan + ".quet", 1)])
	s = frappe.as_json(kq)
	la("không lộ dữ liệu giả", [b for b in BI_MAT if b in s], [])
	dung("có phiên bản frappe", bool(kq["phien_ban"].get("frappe")))
