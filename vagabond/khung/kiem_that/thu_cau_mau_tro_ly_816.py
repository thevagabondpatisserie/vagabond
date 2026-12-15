"""v816 (Codex #778 vòng 2): quyền duyệt câu mẫu trợ lý chạy trên Frappe thật trong điểm lưu.

Tầng khung đã kiểm hàm thuần can_quyen_duyet và kiem_ban_ghi với vai giả. Tầng này hỏi điều tầng khung
không trả lời được: Frappe có thật sự áp quyền DocType (Sales User chỉ đọc) và chạy validate ở mọi
đường ghi (Desk, API tài nguyên, đường app bỏ qua quyền) không; quản lý Sales vẫn duyệt được; chữ được
che khi lưu thật.

Dữ liệu giả, riêng của ca: hai tài khoản @example.invalid và câu mẫu do ca tạo (số điện thoại giả
0900000816). Ca không đọc hay sửa câu mẫu thật nào; mọi bản ghi lùi theo điểm lưu.
"""

import frappe

from vagabond import tro_ly_hoc
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

DT = tro_ly_hoc.DT


def _ghi(doc):
	doc.insert(ignore_permissions=True)
	_DA_TAO.append((doc.doctype, doc.name))
	return doc


def _nguoi(vai):
	return _ghi(frappe.get_doc({"doctype": "User", "email": "kt816-%s@example.invalid" % frappe.generate_hash(length=8),
		"first_name": "Kiểm câu mẫu 816", "enabled": 1, "send_welcome_email": 0, "roles": [{"role": vai}]})).name


def _loi(ham):
	try:
		ham()
		return "ok"
	except frappe.PermissionError:
		return "PermissionError"
	except Exception as e:
		return "%s: %s" % (type(e).__name__, str(e)[:120])


@ca("816 câu mẫu trợ lý trên Frappe thật: Sales chỉ đọc, không tự duyệt qua Desk, API hay đường app; quản lý duyệt được; chữ che khi lưu")
def _():
	sales, ql = _nguoi("Sales User"), _nguoi("Sales Manager")
	# Mã ca chỉ có chữ: mã có dãy số dài bị máy che số khi lưu, làm ca đỏ ngẫu nhiên (bench #782).
	dau = "Kiểm câu mẫu " + frappe.generate_hash(length=8).translate(str.maketrans("0123456789", "ghijkmnpqr"))

	def moi(tt, cau):
		return frappe.get_doc({"doctype": DT, "chu_de": "hoi_gia", "cau": cau, "cau_khach": "Khách hỏi, số 0900000816",
			"nguon": "Sales gửi", "trang_thai": tt})

	frappe.set_user(sales)
	try:
		dung("Sales đọc được câu mẫu", frappe.has_permission(DT, "read"))
		dung("Sales không có quyền tạo, sửa", not frappe.has_permission(DT, "create") and not frappe.has_permission(DT, "write"))
		la("Desk/API: Sales tạo câu Chờ duyệt bị chặn bởi quyền DocType", _loi(lambda: moi("Chờ duyệt", dau + " Dạ chị ơi ạ").insert()),
			"PermissionError")
		la("đường bỏ qua quyền: Sales tạo thẳng Đã duyệt bị validate chặn",
			_loi(lambda: moi("Đã duyệt", dau + " Dạ duyệt luôn ạ").insert(ignore_permissions=True)), "PermissionError")
		d = moi("Chờ duyệt", dau + " Dạ chị cho số 0900000816 nha ạ")
		la("đường app (bỏ qua quyền): Sales tạo Chờ duyệt được", _loi(lambda: d.insert(ignore_permissions=True)), "ok")
		_DA_TAO.append((DT, d.name))
		luu = frappe.db.get_value(DT, d.name, ["cau", "cau_khach"], as_dict=True)
		dung("chữ đã che khi lưu thật (%s / %s)" % (luu.cau, luu.cau_khach),
			"0900000816" not in (luu.cau or "") and "0900000816" not in (luu.cau_khach or ""))

		def tu_duyet():
			x = frappe.get_doc(DT, d.name)
			x.trang_thai = "Đã duyệt"
			x.save()
		la("Desk/API: Sales chuyển sang Đã duyệt bị chặn", _loi(tu_duyet), "PermissionError")

		def tu_duyet_bo_quyen():
			x = frappe.get_doc(DT, d.name)
			x.trang_thai = "Đã duyệt"
			x.save(ignore_permissions=True)
		la("đường bỏ qua quyền: Sales chuyển sang Đã duyệt bị validate chặn", _loi(tu_duyet_bo_quyen), "PermissionError")
		la("hàm app duyet_cau_mau: Sales bị chặn", _loi(lambda: tro_ly_hoc.duyet_cau_mau(d.name, "Đã duyệt")), "PermissionError")
		la("câu vẫn Chờ duyệt", frappe.db.get_value(DT, d.name, "trang_thai"), "Chờ duyệt")
	finally:
		frappe.set_user("Administrator")

	frappe.set_user(ql)
	try:
		la("quản lý Sales duyệt qua hàm app", _loi(lambda: tro_ly_hoc.duyet_cau_mau(d.name, "Đã duyệt")), "ok")
		la("câu đã Đã duyệt, ghi người duyệt", tuple(frappe.db.get_value(DT, d.name, ["trang_thai", "duyet_boi"])), ("Đã duyệt", ql))

		def sua_desk():
			x = frappe.get_doc(DT, d.name)
			x.cau = dau + " Dạ chị nhận bánh ngày nào ạ?"
			x.save()
		la("quản lý sửa chữ câu đã duyệt qua Desk", _loi(sua_desk), "ok")
	finally:
		frappe.set_user("Administrator")

	frappe.set_user(sales)
	try:
		def sales_sua():
			x = frappe.get_doc(DT, d.name)
			x.cau = dau + " Dạ chữ Sales tự sửa ạ"
			x.save(ignore_permissions=True)
		la("đường bỏ qua quyền: Sales sửa chữ câu đã duyệt bị validate chặn", _loi(sales_sua), "PermissionError")
		la("chữ câu đã duyệt giữ bản quản lý", frappe.db.get_value(DT, d.name, "cau"), dau + " Dạ chị nhận bánh ngày nào ạ?")
	finally:
		frappe.set_user("Administrator")
