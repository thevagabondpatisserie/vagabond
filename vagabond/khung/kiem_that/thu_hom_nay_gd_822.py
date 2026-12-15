"""v822 bench: sổ chi phí AI trên doctype thật và quyền của màn Hôm nay của giám đốc, với vai thật.

Tầng khung đã kiểm phép tính tiền, trần và dựng thẻ. Tầng này hỏi điều tầng khung không trả lời được:
doctype Vagabond Chi Phi AI có thật, việc nền nhận đúng tham số ghi() xếp hàng, cột usd cộng bằng SQL
thật, người không chặn được ghi tay, và vai thật của Frappe bị từ chối đúng chỗ.

Dữ liệu giả, riêng của ca: các dòng chi phí đặt ngày 2099-01-02 (không bản ghi thật nào có ngày này),
commit bị chặn trong ca; không gọi tong_hop dưới vai giám đốc vì hàm đó đọc số thật của site; không
ghi Vagabond Settings thật."""
from unittest.mock import patch

import frappe

from vagabond import chi_phi_ai as C
from vagabond import hom_nay_gd as G
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

NGAY = "2099-01-02"


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 822",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai if frappe.db.exists("Role", r)]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _ghi_qua_hang_doi(viec, mo_hinh, usage):
	"""Đi đúng đường thật: ghi() xếp hàng, ca bắt tham số rồi chạy việc nền bằng chính các tham số đó."""
	xep = []
	with patch.object(frappe, "enqueue", lambda ham, **k: xep.append((ham, k))):
		C.ghi(viec, mo_hinh, usage)
	la("xếp đúng một việc nền", [x[0] for x in xep], ["vagabond.chi_phi_ai.ghi_dong"])
	k = dict(xep[0][1])
	for bo in ("queue", "enqueue_after_commit"):
		k.pop(bo, None)
	k["luc"] = NGAY + " 10:00:00"
	with patch.object(frappe.db, "commit", lambda *a, **kw: None):
		ten = C.ghi_dong(**k)
	nen._DA_TAO.append((C.DT, ten))
	return ten


@ca("v822 sổ chi phí AI: việc nền ghi dòng thật, tổng ngày cộng bằng SQL, mô hình chưa có giá để trống tiền")
def _so():
	a = _ghi_qua_hang_doi("soan_bai", "claude-sonnet-5-5", {"input_tokens": 1000000, "output_tokens": 100000})
	b = _ghi_qua_hang_doi("tra_loi_khach", "claude-haiku-5-5", {"input_tokens": 2000000, "output_tokens": 0})
	c = _ghi_qua_hang_doi("bo_de", "muse-ember-1.1", {"input_tokens": 10, "output_tokens": 10})
	r = frappe.db.get_value(C.DT, a, ["viec", "mo_hinh", "token_vao", "token_ra", "usd", "ngay"], as_dict=True)
	la("dòng soạn bài", (r.viec, r.mo_hinh, r.token_vao, r.token_ra, round(r.usd, 6), str(r.ngay)),
		("soan_bai", "claude-sonnet-5-5", 1000000, 100000, 3.0, NGAY))
	la("trả lời khách", round(frappe.db.get_value(C.DT, b, "usd"), 6), 0.2)
	# Frappe lưu ô Float trống thành 0 (bench 15/12 bắt): lượt chưa có giá phân biệt bằng ô Có giá.
	la("chưa có giá: USD 0 và Có giá bỏ trống", (frappe.db.get_value(C.DT, c, "usd"), frappe.db.get_value(C.DT, c, "co_gia")), (0, 0))
	la("có giá thì đánh dấu", frappe.db.get_value(C.DT, a, "co_gia"), 1)
	la("tổng ngày (dòng trống tiền không cộng)", round(C.da_chi(NGAY), 6), 3.2)
	la("đọc dòng của ngày, lượt chưa giá trả None cho tóm tắt", sorted((x["viec"], x["usd"] is None) for x in C.dong_ngay(NGAY)),
		[("bo_de", True), ("soan_bai", False), ("tra_loi_khach", False)])
	la("tóm tắt đếm lượt chưa giá", C.T.tom_tat(C.dong_ngay(NGAY), None)["chua_gia"], 1)


@ca("v822 không ghi tay dòng chi phí AI, kể cả quản trị")
def _ghi_tay():
	d = frappe.get_doc({"doctype": C.DT, "luc": NGAY + " 09:00:00", "ngay": NGAY, "viec": "khac", "mo_hinh": "x", "usd": 1})
	try:
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append((C.DT, d.name))
		dung("phải bị chặn", False)
	except frappe.PermissionError:
		dung("bị chặn", True)


@ca("v822 quyền với vai thật: Sales không mở màn, không xem chi phí; chỉ System Manager thì không đặt trần")
def _quyen():
	cu = frappe.session.user
	sales = _nguoi("kiem-822-sales@example.invalid", ["Sales User"])
	sm = _nguoi("kiem-822-sm@example.invalid", ["System Manager"])
	ghi = []
	try:
		frappe.set_user(sales)
		for nhan, ham in (("màn tổng hợp", G.tong_hop), ("chi phí hôm nay", C.hom_nay)):
			try:
				ham()
				dung("Sales bị từ chối " + nhan, False)
			except frappe.PermissionError:
				dung("Sales bị từ chối " + nhan, True)
		frappe.set_user(sm)
		with patch.object(frappe.db, "set_single_value", lambda *a, **k: ghi.append(a)):
			try:
				C.luu_tran(1, 5)
				dung("System Manager bị từ chối đặt trần", False)
			except frappe.PermissionError:
				dung("System Manager bị từ chối đặt trần", True)
	finally:
		frappe.set_user(cu)
	la("không ghi Cài đặt", ghi, [])
