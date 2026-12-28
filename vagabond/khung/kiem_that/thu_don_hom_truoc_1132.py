# -*- coding: utf-8 -*-
"""v1132 bench: đơn Sales hôm trước nay đã đủ điều kiện, máy chuyển sang hôm nay rồi ghi sổ THẬT.

Cổng kế toán H10.5: đối chiếu từ hoá đơn nháp tới sổ cái (số tiền, Nợ/Có, đúng tài khoản, đúng ngày).
Chính sách tự động: anh Việt chọn "Máy tự làm" 28/12/2026. Ca chỉ chạm đơn của chính ca qua chi_don,
Cài đặt đi sang tên giả, không phát hành hoá đơn điện tử."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, cint, flt, getdate, today

from vagabond import ban_hang, hddt_cho_xuat
from vagabond.khung.kiem_that.nen import ca, dung, la, singles_rieng
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl, _hoa_don

# Ngày 01/01 thì lùi "hôm nay" của ca một ngày, để hôm trước còn cùng năm.
NAY = add_days(today(), -1) if today().endswith("-01-01") else today()
QUA = add_days(NAY, -1)


def _don(ngay=QUA, pt="Chuyển khoản", ma="KT1132", **kw):
	if pt and not frappe.db.exists("Mode of Payment", pt):
		frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": pt, "type": "Bank"}).insert(ignore_permissions=True)
	hd = _hoa_don(False)
	khoa = "KT1132-" + frappe.generate_hash(length=10)
	hd.update({"set_posting_time": 1, "posting_date": ngay, "due_date": ngay, "payment_schedule": [], "custom_pancake_id": khoa,
		"custom_pancake_display_id": khoa, "custom_nguon": "Pancake", "vgb_quay": "", "vgb_pt_thanh_toan": pt, "vgb_ma_tham_chieu": ma})
	hd.update(kw)
	# Đơn chưa thấy tiền chỉ do nhịp đồng bộ tạo ra, đúng cờ của nhịp đó (ban_hang.kiem_truoc_khi_luu).
	frappe.local.vgb_dong_bo = not pt
	try:
		hd.save(ignore_permissions=True)
	finally:
		frappe.local.vgb_dong_bo = False
	hd.reload()
	return hd


def _chay(ds, bat=1):
	"""Một lượt lịch. Trả (kết quả, các lượt ghi sổ đã xếp)."""
	xep = []
	with singles_rieng("Vagabond Settings"), patch.object(ban_hang, "nowdate", lambda: NAY), \
			patch.object(hddt_cho_xuat, "xuat_ngay_cu_truoc", lambda: True), \
			patch.object(frappe, "enqueue", lambda ham, **kw: xep.append((ham, kw))):
		frappe.db.set_single_value("Vagabond Settings", "tu_ghi_so_bat", bat)
		return ban_hang.tu_keo_don_hom_truoc(chi_don=[d.name for d in ds]), xep


def _lam(viec):
	"""Làm đúng lượt đã xếp, như hàng đợi. Không phát hành hoá đơn điện tử."""
	ham, kw = viec
	la("đúng hàm ghi sổ từng đơn", ham, "vagabond.ban_hang.ghi_so_mot_don_nen")
	cu = cint(frappe.db.sql("SELECT @@SESSION.innodb_lock_wait_timeout")[0][0])
	try:
		with patch.object(ban_hang, "nowdate", lambda: NAY), \
				patch.object(ban_hang, "_tu_xuat_hddt", side_effect=AssertionError("Ca kiểm không phát hành HĐĐT")):
			return ban_hang.ghi_so_mot_don_nen(kw["ten"], kw["ngay"], cho_xuat=False, nguon=kw["nguon"])
	finally:
		frappe.db.sql("SET SESSION innodb_lock_wait_timeout = %s" % cu)


@ca("v1132 bench: đơn chuyển khoản hôm trước đã có tiền tự sang hôm nay, sổ cái đúng tiền, Nợ/Có, tài khoản, ngày; chạy lại không ghi đôi")
def _ghi_so_that():
	hd = _don()
	tong = flt(hd.grand_total)
	ket, xep = _chay([hd])
	la("chuyển và xếp đúng một đơn", (ket["keo"], ket["da_xep"], ket["loi"], len(xep)), ([hd.name], 1, [], 1))
	la("xếp cho hôm nay, được phát hành", (xep[0][1]["ten"], xep[0][1]["ngay"], xep[0][1]["cho_xuat"]), (hd.name, str(NAY), True))
	hd.reload()
	la("còn nháp tới khi lượt riêng chạy, mang ngày mới, giữ ngày bán", (hd.docstatus, str(hd.posting_date), str(hd.due_date), str(hd.vgb_ngay_ban)),
		(0, str(NAY), str(NAY), str(QUA)))
	la("đổi ngày không đổi số tiền", flt(hd.grand_total), tong)

	la("lượt riêng ghi sổ xong", _lam(xep[0]), (1, 0, ""))
	hd.reload()
	la("đã ghi sổ", hd.docstatus, 1)
	so = _gl(hd)
	theo = {}
	for d in so:
		theo[d.account] = round(theo.get(d.account, 0) + flt(d.debit) - flt(d.credit), 2)
	thue = round(sum(flt(t.base_tax_amount_after_discount_amount) for t in hd.taxes), 2)
	dt = round(sum(flt(i.base_net_amount) for i in hd.items), 2)
	mong = {hd.debit_to: round(flt(hd.base_rounded_total or hd.base_grand_total), 2),
		hd.items[0].income_account: -dt, hd.taxes[0].account_head: -thue}
	la("Nợ phải thu, Có doanh thu, Có thuế đúng tài khoản và số tiền", {k: theo.get(k) for k in mong}, mong)
	dung("có thuế thật", thue > 0)
	la("sổ cái cân", round(sum(theo.values()), 2), 0)
	la("sổ cái mang ngày mới", {str(x) for x in frappe.get_all("GL Entry", {"voucher_no": hd.name}, pluck="posting_date")}, {str(NAY)})

	ket, xep = _chay([hd])
	la("chạy lại: không còn gì để chuyển", (ket, xep), (None, []))
	la("không thêm dòng sổ cái", len(_gl(hd)), len(so))


@ca("v1132 bench: đơn ngoài phạm vi của ca không bị đọc, kể cả phần SePay (Codex #1113)")
def _pham_vi():
	trong, ngoai = _don(), _don()
	hoi, goc = [], ban_hang._sepay_theo_don
	with patch.object(ban_hang, "_sepay_theo_don", lambda shop, ds: hoi.append(list(ds)) or goc(shop, ds)):
		ket, _ = _chay([trong])
	la("chỉ hỏi SePay cho đơn của ca", hoi, [[trong.custom_pancake_display_id]])
	la("chỉ chuyển đơn của ca", ket["keo"], [trong.name])
	la("đơn ngoài đứng yên", str(frappe.db.get_value("Sales Invoice", ngoai.name, "posting_date")), str(QUA))


@ca("v1132 bench: đơn chưa thấy tiền, đơn hôm nay, đơn tạm tính, đơn huỷ, đơn bán quá 14 ngày và khi tắt tự ghi sổ thì đứng yên")
def _dung_yen():
	chua_tien, hom_nay, tam, huy, cu = _don(pt="", ma=""), _don(ngay=NAY), _don(vgb_tam_tinh=1), _don(), _don()
	frappe.db.set_value("Sales Invoice", huy.name, "vgb_huy", 1)
	frappe.db.set_value("Sales Invoice", cu.name, "vgb_ngay_ban", add_days(NAY, -20))
	ds = [chua_tien, hom_nay, tam, huy, cu]
	truoc = {d.name: str(frappe.db.get_value("Sales Invoice", d.name, "posting_date")) for d in ds}
	la("không chuyển, không xếp", _chay(ds), (None, []))
	du = _don()
	la("tắt tự ghi sổ: không làm", _chay([du], bat=0), (None, []))
	truoc[du.name] = str(QUA)
	la("ngày hoá đơn giữ nguyên", {t: str(frappe.db.get_value("Sales Invoice", t, "posting_date")) for t in truoc}, truoc)
	la("không có sổ cái", frappe.db.count("GL Entry", {"voucher_no": ["in", list(truoc)]}), 0)
	dung("ca chạy trong một năm", getdate(QUA).year == getdate(NAY).year)
