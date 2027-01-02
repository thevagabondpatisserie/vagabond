"""v1389 ca TÍCH HỢP: Đề xuất tháng của màn Quảng cáo Meta.

Hỏi điều bản giả không trả lời: doctype mới lưu, đọc lại được trên cơ sở dữ liệu thật;
mốc lúc lưu so đúng khi lưu lần hai; nhật ký Đã chỉnh gắn đúng việc; Desk không sửa,
không xoá được. Dùng tháng 2099-11 giả, lùi về điểm lưu (nen.py).
"""

from unittest.mock import patch

import frappe

from vagabond import quang_cao_meta_gio as X
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la

T = "2099-11"


def _nem(nhan, ham, loai=frappe.ValidationError):
	try:
		ham()
	except loai:
		return
	dung(nhan, False)


@ca("v1389 thật: lưu, đọc lại, đánh dấu, sửa lý do giữ trạng thái; bản cũ bị chặn; vai khác không lưu được; Desk không sửa, không xoá được")
def _dx():
	with patch.object(frappe, "get_roles", lambda *a, **k: ["Marketing"]):
		a = khong_nem("lưu lần đầu", lambda: X.luu_de_xuat_thang(T, "Giảm KT1389 | lý do cũ\nTăng KT1389", "")) or {}
		la("hai việc, chưa bấm", [(v["tieu_de"], v["trang_thai"]) for v in a.get("viec", [])], [("Giảm KT1389", None), ("Tăng KT1389", None)])
		khong_nem("Đã chỉnh", lambda: X.danh_dau(a["viec"][0]["ma"], "Đã chỉnh", "Giảm KT1389"))
		b = khong_nem("lưu lần hai", lambda: X.luu_de_xuat_thang(T, "Tăng KT1389\nGiảm KT1389 | lý do mới", a["luc"])) or {}
		la("giữ trạng thái", [(v["ly_do"], (v["trang_thai"] or {}).get("loai")) for v in b.get("viec", [])], [("", None), ("lý do mới", "Đã chỉnh")])
		_nem("bản cũ phải bị chặn", lambda: X.luu_de_xuat_thang(T, "Đè lên", a["luc"]))
		_nem("coi như chưa có phải bị chặn", lambda: X.luu_de_xuat_thang(T, "Đè lên", ""))
	with patch.object(frappe, "get_roles", lambda *a, **k: ["Sales User"]):
		_nem("vai khác phải bị chặn", lambda: X.luu_de_xuat_thang(T, "Đè lên", b.get("luc")), frappe.PermissionError)
	d = frappe.get_doc(X.DT_DX, T)
	la("nội dung trên sổ", d.noi_dung, "Tăng KT1389\nGiảm KT1389 | lý do mới")
	d.noi_dung = "Sửa tay"
	_nem("Desk sửa phải bị chặn", lambda: d.save(ignore_permissions=True), frappe.PermissionError)
	_nem("Desk xoá phải bị chặn", lambda: frappe.delete_doc(X.DT_DX, T, ignore_permissions=True), frappe.PermissionError)
