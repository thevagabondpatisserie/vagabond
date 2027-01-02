# -*- coding: utf-8 -*-
"""v1405 Gọi người soạn (Claude) ngay khi Zalo của giám đốc có tin nhân viên mà máy chưa trả lời được.

Anh Việt chọn 02/01/2027 trên thẻ "Làm luôn, có tin là gọi em". Trước đây người soạn chỉ vào mỗi giờ một lần, tin chờ tới 60 phút.

Lượt chạy mỗi phút của zalo_gd hỏi T.den_luot_goi; tới lượt thì gọi MỘT địa chỉ của Anthropic. Người soạn tự đọc tin qua zalo_gd_hen.tong_hop.
1. Lời gọi chỉ có một câu cố định (CAU), KHÔNG kèm nội dung tin, tên người, số điện thoại.
2. Mỗi tin gọi một lần. Bên kia không có khoá chống gọi trùng, nên dấu "đã gọi" được lưu TRƯỚC khi gọi; mất phản hồi thì không gọi lại.
3. Mã kết nối do giám đốc tự tạo trên claude.ai rồi tự dán, lưu như mã Pancake. Chưa có mã thì phần này không làm gì.
4. Gọi hỏng thì nghỉ (T.nghi_goi), ghi một dòng nhật ký. Lịch tổng hợp mỗi giờ vẫn chạy, không phụ thuộc phần này."""

import time

import frappe
from frappe.utils import cint, now_datetime

from vagabond import chat_rieng, zalo_gd as Z, zalo_gd_thuan as T

CAU = "Có tin nhân viên chờ trong Zalo của giám đốc."
CHO_GIAY = (5, 10)
DAU = {"anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01"}


def _ma(c):
	from vagabond.lib import key

	return chat_rieng.mo_chu(key(c, "goi_ma"), chat_rieng.CHU_KHOA) or ""


def _tt(c):
	return Z._mo(c.get("goi_tt"), c.chu)


def cho_man(c):
	"""Phần của tấm Cài đặt. Không bao giờ trả mã về màn."""
	tt = _tt(c)
	return {"co": 1 if c.get("goi_dia_chi") and _ma(c) else 0, "dia_chi": c.get("goi_dia_chi") or "", "luc": tt.get("gio") or "", "loi": tt.get("loi") or ""}


def dat(d, dia_chi=None, ma=None, bo=None):
	"""Chép phần khai vào bản ghi Cài đặt đang mở trong zalo_gd.luu (đã khoá, đã kiểm quyền). Người gọi lưu."""
	dia_chi, ma = str(dia_chi or "").strip(), str(ma or "").strip()
	if cint(bo):
		d.goi_dia_chi = d.goi_ma = d.goi_tt = ""
		return
	moi = bool(ma and ma.strip("*"))
	if not dia_chi and not moi:
		return
	if dia_chi:
		if not T.RE_GOI.match(dia_chi):
			frappe.throw("Địa chỉ gọi Claude phải chép nguyên từ ô Fire URL trên claude.ai, có dạng https://api.anthropic.com/.../fire.")
		cu = getattr(d, "goi_dia_chi", None)
		if cu and dia_chi != cu and not moi:
			frappe.throw("Mỗi địa chỉ gọi có mã riêng. Đổi địa chỉ thì dán cả mã kết nối mới.")
		d.goi_dia_chi = dia_chi
	if moi:
		if not T.RE_MA_GOI.match(ma):
			frappe.throw("Mã kết nối Claude không đúng dạng. Chép nguyên mã ở ô Token trên claude.ai, không có dấu cách.")
		d.goi_ma = chat_rieng.dong(ma, chat_rieng.CHU_KHOA)
	if not getattr(d, "goi_dia_chi", None) or not getattr(d, "goi_ma", None):
		frappe.throw("Muốn gọi Claude ngay khi có tin thì điền cả Địa chỉ gọi và Mã kết nối.")
	# Mã vừa dán thì thử lại ngay, không chờ hết hạn nghỉ của mã hỏng.
	tt = _tt(d)
	tt.update(nghi=0, loi="")
	d.goi_tt = Z._dong(tt, d.chu)


def goi(c):
	"""Bước cuối của lượt chạy mỗi phút. Trả 1 khi đã gọi được."""
	nay = now_datetime()
	if not (c.get("goi_dia_chi") and T.trong_gio(nay) and _ma(c)) or not T.duoc_goi(_tt(c), int(time.time()), str(nay)[:10]):
		return 0
	# Đọc lại dưới khoá: chủ có thể vừa tắt, đổi số, đổi mã trong lúc lượt này đọc tin.
	frappe.db.commit()
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (Z.DT,))
	c = Z._cd()
	ma, tt, giay, ngay = _ma(c), _tt(c), int(time.time()), str(nay)[:10]
	if not (cint(c.bat) and ma and T.RE_GOI.match(c.get("goi_dia_chi") or "") and T.duoc_goi(tt, giay, ngay)):
		frappe.db.commit()
		return 0
	from vagabond import zalo_gd_hen as H

	cu = tt.get("da") or {}
	da = T.den_luot_goi(H.dang_cho(c), cu, giay * 1000)
	if da == cu:
		frappe.db.commit()
		return 0
	tt.update(da=da, luc=giay, gio=str(nay)[:16], ngay=ngay, so=(cint(tt.get("so")) if tt.get("ngay") == ngay else 0) + 1)
	_luu(tt, c.chu)
	loi, nghi, chac = _gui(c.goi_dia_chi, ma)
	if not loi:
		if tt.get("loi"):
			_sau_goi(c, ma, giay, {"loi": "", "nghi": 0})
		return 1
	# Biết chắc lời gọi chưa tới thì trả dấu lại để lần sau gọi; không chắc thì coi như đã gọi.
	_sau_goi(c, ma, giay, {"loi": loi, "nghi": giay + nghi}, cu if chac else None)
	from vagabond import loi_gian

	loi_gian.ghi("Zalo giám đốc: chưa gọi được người soạn", loi, gio=12, fr=frappe)
	return 0


def _luu(tt, chu):
	frappe.db.set_single_value(Z.DT, "goi_tt", Z._dong(tt, chu), update_modified=False)
	frappe.db.commit()


def _sau_goi(c, ma, giay, doi, da=None):
	"""Ghi kết quả. ma là mã ĐÃ DÙNG để gọi, không đọc lại từ c: ô khoá luôn đọc từ bảng nên sẽ ra mã vừa dán. Chủ đổi mã trong lúc gọi thì lỗi,
	hạn nghỉ của mã cũ bỏ; dấu của tin chưa tới (da) vẫn trả lại để gọi bằng mã mới. Đổi số hay ngừng gọi thì bỏ hết."""
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (Z.DT,))
	m = Z._cd()
	tt = _tt(m)
	if m.chu != c.chu or not m.get("goi_dia_chi") or cint(tt.get("luc")) != giay:
		frappe.db.commit()
		return
	if da is not None:
		tt["da"] = da
	if m.goi_dia_chi == c.goi_dia_chi and _ma(m) == ma:
		tt.update(doi)
	_luu(tt, m.chu)


def _gui(dia_chi, ma):
	"""Trả (câu lỗi, số giây nghỉ, chắc chắn chưa tới). Câu lỗi do mình viết, không chép lời của thư viện mạng kẻo lẫn mã."""
	import requests

	try:
		r = requests.post(dia_chi, json={"text": CAU}, headers=dict(DAU, Authorization="Bearer " + ma), timeout=CHO_GIAY, allow_redirects=False)
	except requests.exceptions.ConnectTimeout:
		return T.loi_goi(None), T.nghi_goi(None), True
	except Exception:  # noqa: BLE001
		return T.loi_goi(None), T.nghi_goi(None), False
	if 200 <= r.status_code < 300:
		return "", 0, False
	return T.loi_goi(r.status_code), T.nghi_goi(r.status_code, r.headers.get("Retry-After")), r.status_code < 500 or r.status_code == 503
