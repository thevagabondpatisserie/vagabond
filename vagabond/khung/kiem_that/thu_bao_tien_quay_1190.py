"""v1197 ca TÍCH HỢP: dòng sao kê thật của bill quầy thì báo đúng người, đúng số, bill còn nguyên bản nháp, không bút toán.

Bill, khách, người dùng, tài khoản ngân hàng đều của riêng ca và lùi lại; không gửi thông báo thật."""

from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import bao_tien_quay as B, chuong_chat, diem_ban, sepay, thong_bao
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don


def _nguoi():
	"""Hai người dùng của riêng ca: một đang làm, một đã khoá."""
	ra = []
	for bat in (1, 0):
		u = frappe.get_doc({"doctype": "User", "email": "quay-%s@vi-du.test" % frappe.generate_hash(length=10), "first_name": "Kiểm 1189",
			"send_welcome_email": 0, "enabled": bat}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
		ra.append(u.name)
	return ra


def _ma():
	while True:
		m = "TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5))
		if not frappe.db.exists(B.SI, {"custom_pancake_display_id": m}):
			return m


@ca("v1197 thật: khách trả một phần rồi trả đủ thì báo đúng người của điểm, đúng còn thiếu; ghi hai mã thì không đoán; tiền thẻ kết toán không báo; bill không đổi, không bút toán")
def _bao():
	(lam, khoa), ba, m = _nguoi(), tai_khoan(), _ma()
	diem = [{"ma": "TCV", "quay": "TCV", "ten_ngan": "Điểm kiểm", "nhan_vien": [lam, khoa]}]
	hd = _hoa_don(False)
	frappe.db.set_value(B.SI, hd.name, {"custom_pancake_display_id": m, "vgb_quay": "TCV"}, update_modified=False)
	truoc = frappe.db.get_value(B.SI, hd.name, ["docstatus", "modified", "grand_total", "outstanding_amount"])
	tong, tin, xep = truoc[2], [], []
	with patch.object(diem_ban, "ds", lambda *a, **k: diem), patch.object(chuong_chat, "_dang_lam", lambda *a: {lam, khoa}), \
		patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}), patch.object(frappe, "enqueue", lambda f, **k: xep.append((f, k["ma_bt"]))):
		mot = _sao_ke(ba, 100000, "QR " + m)
		khong_nem("webhook xếp việc", lambda: B.khi_co_giao_dich(mot.name))
		la("một việc", [x for x in xep if x[0] == "vagabond.bao_tien_quay.bao"], [("vagabond.bao_tien_quay.bao", mot.name)])
		la("trả một phần, chỉ người còn làm việc", (B.bao(mot.name), tin), (1, [(lam,) + B.chu(m, 100000, "Điểm kiểm", tong, 100000) + (B.DUONG, "tien-quay-" + mot.name)]))
		hai = _sao_ke(ba, tong - 100000, "QR " + m)
		la("trả đủ", (B.bao(hai.name), tin[-1][1:3]), (1, B.chu(m, tong - 100000, "Điểm kiểm", tong, tong)))
		lan = _sao_ke(ba, 50000, "%s va %s" % (m, _ma()))
		la("một lần chuyển ghi hai mã bill: không nói đủ hay thiếu", (B.bao(lan.name), len(tin), "đủ" in tin[-1][2]), (1, 3, True))
		n = len(tin)
		la("tiền thẻ kết toán không báo", (B.bao(_sao_ke(ba, 5000000, "THE KET TOAN GIA 1189").name), len(tin)), (0, n))
	la("bill không đổi", frappe.db.get_value(B.SI, hd.name, ["docstatus", "modified", "grand_total", "outstanding_amount"]), truoc)
	la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": hd.name}), 0)


@ca("v1197 thật: nhịp kéo lấy sao kê về trước rồi webhook SePay mới tới và gửi lại: đúng một tin cho quầy, không thêm dòng tiền; giao dịch cũ thì không báo; không chốt bill, không bút toán")
def _keo_truoc():
	(lam, _), ba, m = _nguoi(), tai_khoan(), _ma()
	diem = [{"ma": "TCV", "quay": "TCV", "ten_ngan": "Điểm kiểm", "nhan_vien": [lam]}]
	hd = _hoa_don(False)
	frappe.db.set_value(B.SI, hd.name, {"custom_pancake_display_id": m, "vgb_quay": "TCV", "vgb_tam_tinh": 1}, update_modified=False)
	tong, tin, xep = frappe.db.get_value(B.SI, hd.name, "grand_total"), [], []

	def cho(phut):
		"""Dòng tiền do nhịp kéo ghi: chưa có giờ, chưa gọi báo. Trả (dòng, gói tin webhook)."""
		tid, bt = "K1190" + frappe.generate_hash(length=8), _sao_ke(ba, tong, "QR " + m)
		frappe.db.set_value(B.BT, bt.name, {"transaction_id": sepay.TIEN_TO + tid, "vgb_gio_gd": None}, update_modified=False)
		return bt.name, {"id": tid, "transactionDate": str(add_to_date(now_datetime(), minutes=-phut))[:19], "transferType": "in", "transferAmount": tong, "content": "QR " + m}

	def toi(goi):
		with patch.object(frappe.local, "form_dict", frappe._dict(goi)), patch.object(frappe.local, "request", None, create=True), patch.object(sepay, "cfg", lambda: {"sepay_bat": 1}), \
			patch.object(sepay, "_kiem_hmac", lambda: (True, True)), patch.object(frappe.db, "commit", lambda *a, **k: None):
			la("webhook nhận", sepay._webhook().get("success"), True)
		while xep:
			B.bao(xep.pop())
	with patch.object(diem_ban, "ds", lambda *a, **k: diem), patch.object(chuong_chat, "_dang_lam", lambda *a: {lam}), patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}), \
		patch.object(frappe, "enqueue", lambda f, **k: xep.append(k["ma_bt"]) if f == "vagabond.bao_tien_quay.bao" else None):
		moi, goi = cho(2)
		n = frappe.db.count(B.BT)
		toi(goi)
		toi(goi)
		la("đúng một tin", tin, [(lam,) + B.chu(m, tong, "Điểm kiểm", tong, tong) + (B.DUONG, "tien-quay-" + moi)])
		la("không thêm dòng tiền", frappe.db.count(B.BT), n)
		toi(cho(B.GIU_PHUT + 5)[1])
		la("giao dịch cũ không báo", len(tin), 1)
	la("bill còn tạm tính", frappe.db.get_value(B.SI, hd.name, ["docstatus", "vgb_tam_tinh"]), (0, 1))
	la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": hd.name}), 0)
